# GymVision AI MVP Specification

## Vision
Real-time form coaching with skeleton animation. Privacy-first: no video stored. Only JSON pose data → form score. Deploy locally on gym hardware.

## MVP Scope (3-4 weeks)
- [ ] MediaPipe BlazePose pose detection + 33-keypoint extraction
- [ ] Form scoring for 4 exercises (Squat, Deadlift, Push-up, Bicep Curl)
- [ ] Real-time WebSocket + JPEG polling (15fps)
- [ ] React Canvas skeleton overlay + live form score
- [ ] Rule-based angle thresholds (no ML models)
- [ ] Config-driven exercise system (JSON, hot-reload)
- [ ] Gym owner dashboard (minimal: live score + phase tracking)
- [ ] Local deployment ready (Python + static frontend)

## Not in MVP (but architected for it)
- Cloud sync / analytics
- Multi-gym dashboard
- Video archive
- Coaching AI feedback engine
- Mobile app (web-first)

---

## Technical Stack
**Backend:** FastAPI + MediaPipe + Python 3.11+
**Frontend:** React 18 + Canvas 2D + TypeScript
**Communication:** WebSocket (JPEG → JSON pose)
**Config:** JSON files (exercises/ directory)
**Deployment:** Docker (local edge device ready)

---

## Three Layers (Minimum Viable Implementation)

### Layer 1: Data Pipeline
```
Raw JPEG (15fps) 
  → MediaPipe BlazePose (33 keypoints + visibility)
  → Filter by visibility (>0.6)
  → Angle extraction (triplet: joint1-pivot-joint2)
  → JSON response (angles + visibility + phase)
```

### Layer 2: Form Score Algorithm
```
Per rep:
  1. Detect phase (standing → descending → bottom → ascending)
  2. Check if each keyframe angle ∈ ideal_range
  3. Penalize bad posture (>5° deviation per keyframe)
  4. Penalize form breaks (visibility < 0.6 on key joints)
  → Final score = 100 - penalties
```

### Layer 3: Rendering
```
Video stream + Canvas overlay:
  - Draw 33-point skeleton (lines + circles)
  - Fade joints with visibility < 0.6
  - Show live angle triplet
  - Display real-time form score + rep counter
  - Highlight good/bad form (green/red)
```

---

## File Structure (Initial)
```
gym/
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── pose_detector.py        # MediaPipe wrapper
│   ├── form_scorer.py          # Angle extraction + scoring
│   ├── exercise_config.py      # Load/validate exercise JSONs
│   ├── exercises/
│   │   ├── squat.json
│   │   ├── deadlift.json
│   │   ├── pushup.json
│   │   └── bicep_curl.json
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── CameraFeed.tsx  # Video + Canvas overlay
│   │   │   ├── FormScore.tsx   # Live score display
│   │   │   └── ExerciseSelector.tsx
│   │   ├── lib/
│   │   │   └── websocket.ts    # JPEG polling + pose receiver
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── CLAUDE.md
```

---

## MVP Milestones
1. **Week 1:** Backend setup + MediaPipe pose extraction + test with video file
2. **Week 2:** Form score algorithm + exercise config loader + 2 exercises working
3. **Week 3:** WebSocket + React skeleton overlay + live scoring UI
4. **Week 4:** 4 exercises validated + Docker build + local deployment test

---

## Key MVP Decisions
- **Rule-based scoring:** No ML models. Angle thresholds tuned on real form videos.
- **JPEG over video:** 15fps JPEG via WebSocket = low bandwidth, no codec overhead.
- **Visibility filtering:** Skip landmarks with visibility < 0.6; use preferred_side_only for lateral exercises.
- **Config-driven:** New exercise = new JSON file. No code changes.
- **Local-first:** All pose detection runs on device. Cloud sync in v2.
