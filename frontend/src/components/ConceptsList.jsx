import { useState } from 'react'

function ConceptCard({ concept }) {
  const badgeClass = {
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
  }[concept.importance] ?? 'badge-low'

  return (
    <div className="concept-card">
      <div className="concept-header">
        <span className="concept-title">{concept.title}</span>
        <span className={`badge ${badgeClass}`}>{concept.importance}</span>
      </div>
      <div className="concept-desc">{concept.description}</div>
      {concept.slide_refs?.length > 0 && (
        <div className="concept-refs">
          📍 Slides: {concept.slide_refs.join(', ')}
        </div>
      )}
    </div>
  )
}

/**
 * Shows extracted concepts and lets the user configure + launch quiz generation.
 */
export default function ConceptsList({ concepts, filename, onGenerate, onReset, loading }) {
  const [numQuestions, setNumQuestions] = useState(5)

  return (
    <div className="card">
      <div className="file-pill">
        📎 {filename} · {concepts.length} concepts found
      </div>

      <div className="card-title">Key Concepts</div>
      <div className="card-sub">
        Claude has analysed your slides. Review the concepts, then generate a quiz.
      </div>

      <div className="concept-grid">
        {concepts.map(c => <ConceptCard key={c.id} concept={c} />)}
      </div>

      <div style={{ marginTop: '1.5rem' }}>
        <div className="num-input-wrap">
          <label htmlFor="num-q">Number of questions:</label>
          <input
            id="num-q"
            type="number"
            min={3}
            max={20}
            value={numQuestions}
            onChange={e => setNumQuestions(Number(e.target.value))}
          />
        </div>
      </div>

      <div className="action-row">
        <button
          className="btn btn-primary"
          disabled={loading}
          onClick={() => onGenerate(numQuestions)}
        >
          {loading
            ? <><span className="spinner" /> Generating quiz…</>
            : 'Generate Quiz →'}
        </button>
        <button className="btn btn-outline btn-sm" onClick={onReset}>
          Start Over
        </button>
      </div>
    </div>
  )
}
