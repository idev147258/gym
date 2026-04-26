from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import base64
import cv2
import numpy as np
import json
from io import BytesIO

from pose_detector import PoseDetector
from form_scorer import FormScorer
from exercise_config import ExerciseLibrary

app = FastAPI(title="GymVision Backend")

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
detector = PoseDetector()
exercise_library = ExerciseLibrary()
active_scorers = {}  # {exercise_name: FormScorer}

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}

@app.get("/exercises")
async def list_exercises():
    """List all available exercises."""
    exercises = []
    for name in exercise_library.list_all():
        config = exercise_library.get(name)
        exercises.append({
            "name": config.name,
            "camera_view": config.camera_view,
            "reference_video_url": config.reference_video_url
        })
    return {"exercises": exercises}

@app.websocket("/ws/pose/{exercise_name}")
async def websocket_endpoint(websocket: WebSocket, exercise_name: str):
    """
    WebSocket endpoint for real-time pose detection.
    Client sends: {"type": "frame", "data": "base64_jpeg"}
    Server responds: {"landmarks": [...], "angle": float, "score": float, "phase": str}
    """
    await websocket.accept()

    try:
        config = exercise_library.get(exercise_name)
        scorer = FormScorer(
            ideal_angle_range=tuple(config.primary_angle.ideal_range),
            visibility_threshold=config.primary_angle.visibility_threshold
        )
        active_scorers[exercise_name] = scorer

        while True:
            data = await websocket.receive_json()

            if data.get("type") == "frame":
                # Decode JPEG
                jpeg_data = base64.b64decode(data.get("data", ""))
                nparr = np.frombuffer(jpeg_data, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                if frame is None:
                    await websocket.send_json({"error": "Invalid frame"})
                    continue

                # Detect pose
                pose_result = detector.detect(frame)

                if not pose_result['success']:
                    await websocket.send_json({
                        "landmarks": [],
                        "angle": None,
                        "score": 0,
                        "phase": "standing"
                    })
                    continue

                landmarks = pose_result['landmarks']
                lm1 = landmarks[config.primary_angle.joint1]
                pivot = landmarks[config.primary_angle.pivot]
                lm2 = landmarks[config.primary_angle.joint2]

                # Calculate angle
                current_angle = scorer.calculate_angle(lm1, pivot, lm2)

                # Update phase
                phase = scorer.detect_phase(current_angle, config.primary_angle.rep_trigger)

                # Score frame
                frame_score = scorer.score_frame(current_angle) if current_angle else {"score": 0, "phase": phase}

                # Send response
                await websocket.send_json({
                    "landmarks": landmarks,
                    "angle": round(current_angle, 1) if current_angle else None,
                    "score": frame_score.get("score", 0),
                    "deviation": frame_score.get("deviation", 0),
                    "phase": phase,
                    "in_range": frame_score.get("in_range", False)
                })

            elif data.get("type") == "reset":
                scorer.reset()
                await websocket.send_json({"status": "reset"})

    except ValueError as e:
        await websocket.send_json({"error": str(e)})
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()

@app.on_event("shutdown")
def shutdown_event():
    """Cleanup on shutdown."""
    detector.close()
