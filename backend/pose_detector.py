import cv2
import mediapipe as mp
import numpy as np
from typing import Optional

class PoseDetector:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def detect(self, frame: np.ndarray) -> Optional[dict]:
        """
        Detect pose landmarks in a frame.
        Returns: {
            'landmarks': [{'x': float, 'y': float, 'z': float, 'visibility': float}, ...],
            'success': bool
        }
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)

        if not results.pose_landmarks:
            return {'landmarks': [], 'success': False}

        landmarks = []
        for lm in results.pose_landmarks.landmark:
            landmarks.append({
                'x': float(lm.x),
                'y': float(lm.y),
                'z': float(lm.z),
                'visibility': float(lm.visibility)
            })

        return {
            'landmarks': landmarks,
            'success': True
        }

    def close(self):
        self.pose.close()
