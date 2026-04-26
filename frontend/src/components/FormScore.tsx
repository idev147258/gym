import './FormScore.css'

interface Props {
  score: number
  phase: string
  repCount: number
}

export default function FormScore({ score, phase, repCount }: Props) {
  const getScoreColor = (score: number) => {
    if (score >= 85) return '#00ff88' // green
    if (score >= 70) return '#ffaa00' // orange
    return '#ff4444' // red
  }

  return (
    <div className="form-score">
      <div className="score-display">
        <div className="score-number" style={{ color: getScoreColor(score) }}>
          {Math.round(score)}
        </div>
        <div className="score-label">Form Score</div>
      </div>

      <div className="rep-counter">
        <div className="rep-number">{repCount}</div>
        <div className="rep-label">Reps</div>
      </div>

      <div className="phase-indicator">
        <div className="phase-name">{phase}</div>
        <div className="phase-bar">
          <div className={`phase-dot ${phase}`} />
        </div>
      </div>

      <div className="score-ranges">
        <div className="range good">
          <span className="dot" style={{ backgroundColor: '#00ff88' }} />
          Good: 85+
        </div>
        <div className="range fair">
          <span className="dot" style={{ backgroundColor: '#ffaa00' }} />
          Fair: 70-84
        </div>
        <div className="range poor">
          <span className="dot" style={{ backgroundColor: '#ff4444' }} />
          Poor: 0-69
        </div>
      </div>
    </div>
  )
}
