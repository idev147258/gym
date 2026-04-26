import { useState, useEffect } from 'react'
import CameraFeed from './components/CameraFeed'
import FormScore from './components/FormScore'
import ExerciseSelector from './components/ExerciseSelector'
import './App.css'

export default function App() {
  const [exercise, setExercise] = useState('Squat')
  const [exercises, setExercises] = useState<string[]>([])
  const [currentScore, setCurrentScore] = useState(0)
  const [currentPhase, setCurrentPhase] = useState('standing')
  const [repCount, setRepCount] = useState(0)
  const [isConnected, setIsConnected] = useState(false)

  useEffect(() => {
    fetch('/api/exercises')
      .then(r => r.json())
      .then(data => {
        const names = data.exercises.map((e: any) => e.name)
        setExercises(names)
      })
      .catch(e => console.error('Failed to load exercises:', e))
  }, [])

  const handleScoreUpdate = (score: number, phase: string) => {
    setCurrentScore(score)
    if (phase === 'ascending' && currentPhase === 'bottom') {
      setRepCount(c => c + 1)
    }
    setCurrentPhase(phase)
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>GymVision AI</h1>
        <div className="status">
          <span className={`connection ${isConnected ? 'connected' : 'disconnected'}`}>
            {isConnected ? '🟢 Connected' : '🔴 Offline'}
          </span>
        </div>
      </header>

      <div className="app-layout">
        <div className="video-section">
          <CameraFeed
            exercise={exercise}
            onScoreUpdate={handleScoreUpdate}
            onConnectionChange={setIsConnected}
          />
        </div>

        <div className="sidebar">
          <ExerciseSelector
            exercises={exercises}
            selected={exercise}
            onChange={setExercise}
          />

          <FormScore
            score={currentScore}
            phase={currentPhase}
            repCount={repCount}
          />
        </div>
      </div>
    </div>
  )
}
