#!/usr/bin/env python3
from __future__ import annotations
import json, os, sys
import typer
from rich import print as rprint
from planner.ai_planner import AIPlanner
from planner.schemas import ActionPlan

app = typer.Typer(add_completion=False)

@app.command()
def plan(intent_json: str, scene_json: str):
    """
    INTENT_JSON: e.g. '{"action":"clamp","target_hint":"nearest_vessel","extras":{}}'
    SCENE_JSON:  path to a JSON file with SceneState dict
    """
    planner = AIPlanner(api_key=os.getenv("OPENAI_API_KEY"))
    with open(scene_json, "r") as f:
        scene = json.load(f)
    intent = json.loads(intent_json)
    ap: ActionPlan = planner.plan(intent, scene)
    rprint("[bold green]ActionPlan:[/bold green]")
    rprint(json.dumps(ap.model_dump(), indent=2))

if __name__ == "__main__":
    app()
