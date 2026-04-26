import './ExerciseSelector.css'

interface Props {
  exercises: string[]
  selected: string
  onChange: (exercise: string) => void
}

export default function ExerciseSelector({ exercises, selected, onChange }: Props) {
  return (
    <div className="exercise-selector">
      <h3>Exercise</h3>
      <div className="exercise-buttons">
        {exercises.map(exercise => (
          <button
            key={exercise}
            className={`exercise-btn ${selected === exercise ? 'active' : ''}`}
            onClick={() => onChange(exercise)}
          >
            {exercise}
          </button>
        ))}
      </div>
    </div>
  )
}
