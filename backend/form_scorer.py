import numpy as np
from typing import List, Dict, Tuple
from collections import deque

class FormScorer:
    """
    Scores form based on angle triplets (joint1-pivot-joint2).
    Tracks rep phases and calculates penalties.
    """

    def __init__(self, ideal_angle_range: Tuple[float, float], visibility_threshold: float = 0.6):
        self.ideal_angle_range = ideal_angle_range  # (min, max)
        self.visibility_threshold = visibility_threshold
        self.angle_history = deque(maxlen=30)  # Track last 30 frames
        self.phase = 'standing'  # standing, descending, bottom, ascending

    def calculate_angle(self, landmark1: Dict, pivot: Dict, landmark2: Dict) -> float:
        """
        Calculate angle at pivot using three landmarks.
        Returns angle in degrees, or None if visibility insufficient.
        """
        vis1, vis2, vis_pivot = landmark1['visibility'], landmark2['visibility'], pivot['visibility']

        if vis1 < self.visibility_threshold or vis2 < self.visibility_threshold or vis_pivot < self.visibility_threshold:
            return None

        p1 = np.array([landmark1['x'], landmark1['y'], landmark1['z']])
        p_pivot = np.array([pivot['x'], pivot['y'], pivot['z']])
        p2 = np.array([landmark2['x'], landmark2['y'], landmark2['z']])

        v1 = p1 - p_pivot
        v2 = p2 - p_pivot

        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
        cos_angle = np.clip(cos_angle, -1, 1)
        angle = np.degrees(np.arccos(cos_angle))

        return angle

    def detect_phase(self, current_angle: float, rep_trigger_angle: float) -> str:
        """
        Track rep phases: standing → descending → bottom → ascending.
        rep_trigger_angle: the threshold where "bottom" is reached (e.g., 100° for squat knee).
        """
        if len(self.angle_history) > 0:
            prev_angle = self.angle_history[-1]

            if self.phase == 'standing' and current_angle < rep_trigger_angle:
                self.phase = 'descending'
            elif self.phase == 'descending' and current_angle < rep_trigger_angle:
                self.phase = 'bottom'
            elif self.phase == 'bottom' and current_angle > rep_trigger_angle:
                self.phase = 'ascending'
            elif self.phase == 'ascending' and current_angle > rep_trigger_angle + 10:
                self.phase = 'standing'

        self.angle_history.append(current_angle)
        return self.phase

    def score_frame(self, current_angle: float) -> Dict:
        """
        Score a single frame based on how well the angle matches the ideal range.
        Returns: {'score': 0-100, 'deviation': float, 'phase': str, 'in_range': bool}
        """
        if current_angle is None:
            return {'score': 0, 'deviation': float('inf'), 'phase': self.phase, 'in_range': False}

        deviation = 0
        in_range = self.ideal_angle_range[0] <= current_angle <= self.ideal_angle_range[1]

        if not in_range:
            if current_angle < self.ideal_angle_range[0]:
                deviation = self.ideal_angle_range[0] - current_angle
            else:
                deviation = current_angle - self.ideal_angle_range[1]

        penalty = min(deviation * 2, 50)  # Max 50 point penalty
        score = max(0, 100 - penalty)

        return {
            'score': round(score, 1),
            'deviation': round(deviation, 1),
            'phase': self.phase,
            'in_range': in_range
        }

    def reset(self):
        """Reset for a new rep."""
        self.angle_history.clear()
        self.phase = 'standing'
