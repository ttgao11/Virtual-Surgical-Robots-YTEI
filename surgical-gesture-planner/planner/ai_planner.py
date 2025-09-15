from __future__ import annotations
import os, json
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential_jitter
from pydantic import ValidationError
from openai import OpenAI
from planner.schemas import ActionPlan, openai_tool_spec, PLAN_SCHEMA_VERSION
from planner.scene import SceneState

SYSTEM_PROMPT = """You are a surgical AI Task Planner operating in AMBF.
Return conservative, safe, deterministic plans using ONLY these skills:
- move_linear({target:[x,y,z], speed})
- orient_tool({rpy:[r,p,y]})
- open_gripper({})
- close_gripper({})
- clamp({})
- retract({direction:[x,y,z], distance})
- cut({path:[{x,y,z}...]})

Hard constraints:
- Max joint-space equivalent speed: 0.8 rad/s.
- Maintain >=10 mm clearance from no-go zones and soft tissue unless retracted.
- If target is uncertain, first move to observation_pose then reassess.

Return a JSON ActionPlan via the tool with fields:
schema_version, rationale, steps[], safety_checks[].
"""

MODEL_NAME = os.getenv("PLANNER_MODEL", "gpt-4o-mini-2024-08")  # example model
USE_OFFLINE_FALLBACK = True

class AIPlanner:
    def __init__(self, api_key: str | None = None):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.tool = openai_tool_spec()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential_jitter(0.5, 2.0))
    def _call_openai(self, canonical_intent: Dict[str, Any], scene_state: SceneState) -> Dict[str, Any]:
        # Structured Outputs: set 'strict' True on the tool; some SDKs expose
        # this via tool schema or 'response_format'. See OpenAI docs. 
        # If your SDK needs response_format: {"type":"json_schema", "json_schema":{...}},
        # adapt accordingly. The key is to require schema-conformant output. 
        # Refs: Structured Outputs announcement & help. 
        #  - Introducing Structured Outputs (Aug 6, 2024)
        #  - Help: Function calling & Structured Outputs
        #  - Cookbook: function calling examples
        #  - In the Playground, structured outputs are enforced with 'strict' mode.
        # 
        # We’ll pass `tools=[self.tool]` and select it via tool_choice.
        resp = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps({
                    "intent": canonical_intent,
                    "scene_state": scene_state.model_dump(),
                    "skill_library": ["move_linear","orient_tool","open_gripper",
                                      "close_gripper","clamp","retract","cut"]
                })}
            ],
            tools=[self.tool],
            tool_choice={"type": "function", "function": {"name": "return_action_plan"}},
            # Some SDKs also accept response_format for strict schemas. If available,
            # uncomment and supply your schema here.
            # response_format={"type": "json_object"}  # JSON mode is always on for function calling
        )
        tool_calls = resp.choices[0].message.tool_calls
        if not tool_calls:
            raise RuntimeError("Planner returned no tool call.")
        args = json.loads(tool_calls[0].function.arguments)
        return args

    def _offline_fallback(self, canonical_intent: Dict[str, Any], scene_state: SceneState) -> Dict[str, Any]:
        action = canonical_intent.get("action", "noop")
        target_hint = canonical_intent.get("target_hint", "none")
        tgt = next((t for t in scene_state.targets if t.name == target_hint or target_hint in t.name), None)
        plan = {
            "schema_version": PLAN_SCHEMA_VERSION,
            "rationale": f"Deterministic fallback for action '{action}'",
            "steps": [],
            "safety_checks": ["offline_fallback_used"]
        }
        if action in ("clamp", "cut", "retract", "move_to"):
            # Always visit observation pose first
            plan["steps"].append({"skill":"move_linear", "params":{"target": scene_state.observation_pose, "speed": 0.02}})
        if tgt:
            if action == "clamp":
                plan["steps"] += [
                    {"skill":"move_linear", "params":{"target": tgt.xyz, "speed": 0.015}},
                    {"skill":"clamp", "params":{}}
                ]
            elif action == "cut":
                path = [
                    {"x": tgt.xyz[0], "y": tgt.xyz[1], "z": tgt.xyz[2]},
                    {"x": tgt.xyz[0]+0.005, "y": tgt.xyz[1], "z": tgt.xyz[2]}
                ]
                plan["steps"] += [{"skill":"cut", "params":{"path": path}}]
            elif action == "retract":
                plan["steps"] += [{"skill":"retract", "params":{"direction":[0,0,1], "distance":0.01}}]
            elif action == "move_to":
                plan["steps"] += [{"skill":"move_linear", "params":{"target": tgt.xyz, "speed": 0.02}}]
        return plan

    def plan(self, canonical_intent: Dict[str, Any], scene_state_dict: Dict[str, Any]) -> ActionPlan:
        scene_state = SceneState(**scene_state_dict)
        try:
            args = self._call_openai(canonical_intent, scene_state)
        except Exception as e:
            if not USE_OFFLINE_FALLBACK:
                raise
            args = self._offline_fallback(canonical_intent, scene_state)

        # Validate strictly with pydantic
        try:
            plan = ActionPlan(**args)
        except ValidationError as ve:
            if not USE_OFFLINE_FALLBACK:
                raise
            # Last resort: coerce via fallback
            args = self._offline_fallback(canonical_intent, scene_state)
            plan = ActionPlan(**args)
        return plan
