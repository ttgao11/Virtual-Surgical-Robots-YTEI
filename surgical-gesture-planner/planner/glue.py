from __future__ import annotations
from typing import Dict, Any
from planner.schemas import ActionPlan
from robot.safety_supervisor import SafetySupervisor
from robot.skills import SkillExecutor

class PlannerGlue:
    """
    Bridges the ActionPlan to the deterministic SkillExecutor, passing through
    the SafetySupervisor for plan vetting/adjustment.
    """
    def __init__(self, skills: SkillExecutor, safety: SafetySupervisor):
        self.skills = skills
        self.safety = safety

    def execute_plan(self, plan: ActionPlan):
        # Convert to dict to reuse existing SafetySupervisor.vet_plan()
        plan_dict: Dict[str, Any] = plan.model_dump()
        safe = self.safety.vet_plan(plan_dict)
        for step in safe["steps"]:
            self.skills.execute_step(step)
