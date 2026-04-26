import json
from pathlib import Path
from typing import Dict, List
from pydantic import BaseModel, Field

class LandmarkIndex:
    """MediaPipe BlazePose landmark indices."""
    NOSE = 0
    LEFT_EYE = 2
    RIGHT_EYE = 5
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28

class AngleTriplet(BaseModel):
    name: str = Field(..., description="e.g., 'knee_angle'")
    joint1: int = Field(..., description="First joint index")
    pivot: int = Field(..., description="Pivot joint index")
    joint2: int = Field(..., description="Second joint index")
    ideal_range: List[float] = Field(..., description="[min, max] angles in degrees")
    rep_trigger: float = Field(..., description="Angle threshold for rep detection")
    visibility_threshold: float = Field(default=0.6, description="Min visibility to use landmark")

class ExerciseConfig(BaseModel):
    name: str
    camera_view: str = Field(..., description="'front' or 'side'")
    primary_angle: AngleTriplet
    secondary_angles: List[AngleTriplet] = Field(default_factory=list)
    preferred_side_only: bool = Field(default=False, description="Ignore far-side joints")
    reference_video_url: str = Field(default="", description="Example form video")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Squat",
                "camera_view": "side",
                "primary_angle": {
                    "name": "knee_angle",
                    "joint1": 23,
                    "pivot": 25,
                    "joint2": 27,
                    "ideal_range": [80, 130],
                    "rep_trigger": 100,
                    "visibility_threshold": 0.6
                },
                "secondary_angles": [],
                "preferred_side_only": False
            }
        }

class ExerciseLibrary:
    def __init__(self, exercises_dir: str = "backend/exercises"):
        self.exercises_dir = Path(exercises_dir)
        self.exercises = {}
        self._load_all()

    def _load_all(self):
        """Hot-reload all exercise configs from JSON files."""
        if not self.exercises_dir.exists():
            self.exercises_dir.mkdir(parents=True, exist_ok=True)
            return

        for json_file in self.exercises_dir.glob("*.json"):
            try:
                with open(json_file) as f:
                    data = json.load(f)
                    config = ExerciseConfig(**data)
                    self.exercises[config.name.lower()] = config
                    print(f"✓ Loaded exercise: {config.name}")
            except Exception as e:
                print(f"✗ Failed to load {json_file.name}: {e}")

    def get(self, exercise_name: str) -> ExerciseConfig:
        """Get exercise config by name."""
        key = exercise_name.lower()
        if key not in self.exercises:
            raise ValueError(f"Exercise '{exercise_name}' not found. Available: {list(self.exercises.keys())}")
        return self.exercises[key]

    def list_all(self) -> List[str]:
        """List all available exercises."""
        return list(self.exercises.keys())
