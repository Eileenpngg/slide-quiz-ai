const STEPS = ['Upload', 'Concepts', 'Quiz', 'Results']

/**
 * step prop: 1-indexed current step
 * Steps before current are "done"; current is "active"; rest are pending.
 */
export default function StepBar({ step, mode }) {
  const labels = ['Upload', 'Concepts', 'Quiz', mode === 'teacher' ? 'Answer Key' : 'Results']

  return (
    <div className="steps">
      {labels.map((label, i) => {
        const n = i + 1
        const isDone   = n < step
        const isActive = n === step

        return (
          <div key={label} style={{ display: 'flex', alignItems: 'center', flex: 1 }}>
            <div className={`step ${isDone ? 'done' : isActive ? 'active' : ''}`}>
              <div className="step-num">{isDone ? '✓' : n}</div>
              <div className="step-label">{label}</div>
            </div>
            {i < labels.length - 1 && (
              <div className={`step-line ${isDone ? 'done' : ''}`} />
            )}
          </div>
        )
      })}
    </div>
  )
}
