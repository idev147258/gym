# GymVision AI - Developer Guide

## Overview
Real-time form coaching using MediaPipe BlazePose. Privacy-first architecture: skeleton detection only, no video storage.

## Quick Start

### Backend (Python FastAPI + MediaPipe)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend runs on `http://localhost:8000`. Endpoints:
- `GET /health` - Health check
- `GET /exercises` - List available exercises
- `WS /ws/pose/{exercise_name}` - Real-time pose streaming

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`. Proxies to backend for API calls.

### Docker Compose (Production-like)
```bash
docker-compose up --build
# Backend: http://localhost:8000
# Frontend: http://localhost
```

---

## Architecture

### Three Layers

**Layer 1: Data Pipeline** (`backend/pose_detector.py`)
- MediaPipe BlazePose extracts 33 landmarks + visibility scores
- Returns JSON: `[{x, y, z, visibility}, ...]`

**Layer 2: Form Scoring** (`backend/form_scorer.py`)
- Calculates angles from landmark triplets
- Detects rep phases (standing → descending → bottom → ascending)
- Scores frames 0-100 based on ideal angle range
- Filters low-visibility landmarks (< 0.6)

**Layer 3: Rendering** (`frontend/src/components/CameraFeed.tsx`)
- Canvas overlay draws skeleton + joints
- Real-time score + phase display
- Green/red feedback on form quality

### Config-Driven Exercises

New exercises are added as JSON files in `backend/exercises/`.

Schema:
```json
{
  "name": "Exercise Name",
  "camera_view": "side|front",
  "primary_angle": {
    "name": "angle_name",
    "joint1": 23,
    "pivot": 25,
    "joint2": 27,
    "ideal_range": [70, 110],
    "rep_trigger": 100,
    "visibility_threshold": 0.6
  },
  "secondary_angles": [],
  "preferred_side_only": false,
  "reference_video_url": ""
}
```

Key decision: All exercises are defined as JSON. The scoring engine is generic and reusable.

---

## Landmark Indices (MediaPipe BlazePose)

| Name | Index | Name | Index |
|------|-------|------|-------|
| Nose | 0 | Left Shoulder | 11 |
| Left Eye | 2 | Right Shoulder | 12 |
| Right Eye | 5 | Left Elbow | 13 |
| Left Ear | 7 | Right Elbow | 14 |
| Right Ear | 8 | Left Wrist | 15 |
| Left Hip | 23 | Right Wrist | 16 |
| Right Hip | 24 | Left Knee | 25 |
| Right Knee | 26 | Left Ankle | 27 |
| Right Ankle | 28 | - | - |

Use these indices when creating exercise configs.

---

## Development Guide

### Adding a New Exercise

1. **Record 10-second video** of perfect form (side or front view)
2. **Run Score Simulator** (coming in v2):
   ```bash
   python backend/score_simulator.py exercises/your_exercise.json perfect_form.mp4
   ```
3. **Create `backend/exercises/your_exercise.json`** with ideal ranges from step 2
4. **Test via frontend** - switch to your exercise and verify scoring
5. **No backend redeploy needed** - hot-loaded!

### Tuning Angle Ranges

The `ideal_range` is the sweet spot for perfect form. Find it by:
1. Analyzing 3-5 real form videos of the exercise
2. Taking the 80th percentile of the primary angle across all reps
3. Setting `ideal_range` to ±5% of that value

Example: If knee angle averages 95° ± 8° in good form, set `ideal_range: [87, 103]`.

### Visibility Filtering

- Joints with `visibility < 0.6` are excluded from angle calculation
- Set `visibility_threshold` higher (e.g., 0.7) for lateral exercises
- `preferred_side_only: true` for exercises where far-side joints matter less (e.g., lateral raises)

### Phase Detection

Phases track rep progression:
- **standing** → initial posture
- **descending** → moving toward bottom
- **bottom** → below `rep_trigger` angle
- **ascending** → returning to standing

Rep count increments when transitioning from bottom → ascending.

---

## WebSocket Protocol

### Client → Server
```json
{"type": "frame", "data": "base64_jpeg_string"}
{"type": "reset"}
```

### Server → Client
```json
{
  "landmarks": [{x, y, z, visibility}, ...],
  "angle": 95.2,
  "score": 87,
  "deviation": 2.1,
  "phase": "ascending",
  "in_range": true
}
```

---

## Performance Notes

- **Frame rate:** 15fps (66ms per frame) — sustainable on mobile
- **Latency:** ~200ms pose detection + network (acceptable for real-time feedback)
- **Bandwidth:** JPEG is ~30KB at quality 0.7 → ~450KB/s at 15fps (fits on LTE)
- **Edge deployment:** All heavy lifting (pose detection) happens locally; cloud is only for analytics in v2

---

## Testing

### Unit Tests (Backend)
```bash
cd backend
pytest
```

### Manual Testing
1. Start backend + frontend
2. Allow camera access
3. Select exercise
4. Perform exercise in front of camera
5. Watch form score + skeleton animation

### Form Video Testing
Record yourself doing an exercise in good form, then:
```bash
# Coming in v2: Score the video against the exercise config
python backend/score_simulator.py exercises/squat.json my_form.mp4
```

---

## Deployment

### Local Edge Device (Android Box)
1. Build Docker image: `docker build -t gymvision-edge backend/`
2. Push to device or mount volume
3. Run: `docker run -p 8000:8000 gymvision-edge`
4. Serve frontend via nginx or simple HTTP server

### Cloud (for analytics, not processing)
- Backend stays on edge device (local network)
- v2 will sync anonymized scores to cloud dashboard
- No video or keypoint data leaves the device

---

## Common Issues

**"Camera access denied"**
- Check browser permissions
- Must use HTTPS in production (camera requires secure context)

**"No pose detected"**
- Ensure good lighting and full-body visibility
- MediaPipe needs at least 3-5 key joints visible

**WebSocket connection fails**
- Check backend is running on port 8000
- Verify CORS headers (FastAPI middleware allows all origins in dev)
- In production, restrict CORS to frontend domain

**Slow pose detection**
- Model complexity is set to 1 (lite) by default
- For better accuracy on edge devices, use model_complexity=2 (slower)
- Reduce fps if needed

---

## Next Steps (v2 Roadmap)

- [ ] Score Simulator tool (batch process + calibration)
- [ ] Cloud analytics dashboard (gym owner stats)
- [ ] AI coaching feedback engine
- [ ] Mobile app (native React Native)
- [ ] Multi-exercise workout sequences
- [ ] Video archive + form history (encrypted)
- [ ] Leaderboards + gamification
- [ ] Form video reference library (Netflix-style)
