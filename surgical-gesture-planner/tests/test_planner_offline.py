from __future__ import annotations
from planner.ai_planner import AIPlanner
from tests.fixtures import sample_scene, sample_intent

def test_offline_fallback_produces_valid_plan(monkeypatch):
    # Force fallback path by making _call_openai raise
    planner = AIPlanner()
    monkeypatch.setattr(planner, "_call_openai", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    plan = planner.plan(sample_intent(), sample_scene())
    d = plan.model_dump()
    assert d["schema_version"] == "1.0.0"
    assert len(d["steps"]) >= 1
