from __future__ import annotations
from typing import List, Optional, Literal, Dict
from pydantic import BaseModel, Field, ConfigDict, field_validator

class Target(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    xyz: List[float] = Field(..., min_length=3, max_length=3)

class NoGoZone(BaseModel):
    model_config = ConfigDict(extra="forbid")
    shape: Literal["sphere"] = "sphere"
    center: List[float] = Field(..., min_length=3, max_length=3)
    radius: float = Field(..., gt=0.0)

class SceneState(BaseModel):
    model_config = ConfigDict(extra="forbid")
    arm: str = "PSM1"
    observation_pose: List[float] = Field(default_factory=lambda: [0.04, 0.0, -0.01])
    targets: List[Target] = Field(default_factory=list)
    no_go_zones: List[NoGoZone] = Field(default_factory=list)

    @field_validator("observation_pose")
    @classmethod
    def _pose_len(cls, v):
        if len(v) != 3:
            raise ValueError("observation_pose must be [x,y,z]")
        return v
