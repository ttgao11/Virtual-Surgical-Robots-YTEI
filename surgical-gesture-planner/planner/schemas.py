from __future__ import annotations
from typing import List, Dict, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict

PLAN_SCHEMA_VERSION = "1.0.0"

# ---- Canonical skill names (deterministic set) ----
SkillName = Literal[
    "move_linear", "orient_tool", "open_gripper", "close_gripper",
    "clamp", "retract", "cut"
]

class PlanStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    skill: SkillName = Field(..., description="Low-level deterministic skill.")
    params: Dict = Field(default_factory=dict, description="Skill parameters.")

class ActionPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = Field(default=PLAN_SCHEMA_VERSION)
    rationale: str = Field(..., min_length=3)
    steps: List[PlanStep] = Field(default_factory=list)
    safety_checks: List[str] = Field(default_factory=list)

# ---- OpenAI tool/function JSON Schema (strict) ----
def openai_tool_spec() -> Dict:
    """
    Returns an OpenAI tool spec with a strict JSON Schema that must be matched.
    """
    return {
      "type": "function",
      "function": {
        "name": "return_action_plan",
        "description": "Return a safe, deterministic JSON plan for surgical robot given intent + scene.",
        "parameters": {
          "type": "object",
          "properties": {
            "schema_version": { "type": "string", "const": PLAN_SCHEMA_VERSION },
            "rationale": { "type": "string", "minLength": 3 },
            "steps": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "skill": {
                    "type": "string",
                    "enum": [
                      "move_linear","orient_tool","open_gripper",
                      "close_gripper","clamp","retract","cut"
                    ]
                  },
                  "params": { "type": "object" }
                },
                "required": ["skill"],
                "additionalProperties": False
              }
            },
            "safety_checks": {
              "type": "array",
              "items": { "type": "string" }
            }
          },
          "required": ["schema_version","rationale","steps"],
          "additionalProperties": False
        },
        # Turn on Structured Outputs (strict schema conformance).
        # See OpenAI docs on structured outputs & function calls.
        # (When strict mode is enabled, arguments match the schema.)
        # Ref: Structured Outputs intro & help article. 
        # Note: Your SDK may require setting 'strict': True on the tool itself
        # or setting response_format/schema in the call — example below.
      }
    }
