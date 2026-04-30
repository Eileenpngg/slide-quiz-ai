/**
 * Score summary + per-question breakdown shown after the student submits.
 */
export default function ResultsView({ results, onRetake, onReset }) {
  const { score, total, percentage, results: items } = results

  const bannerClass =
    percentage >= 80 ? 'score-banner great'
    : percentage >= 60 ? 'score-banner ok'
    : 'score-banner retry'

  const message =
    percentage >= 80 ? '🎉 Excellent work!'
    : percentage >= 60 ? '👍 Good effort — review the explanations below.'
    : '📚 Keep studying — check the explanations to improve.'

  return (
    <div className="card">
      <div className={bannerClass}>
        <div className="score-pct">{percentage}%</div>
        <div className="score-label">{score} / {total} correct</div>
        <div className="score-msg">{message}</div>
      </div>

      {items.map((r, i) => (
        <div key={r.question_id} className={`result-item ${r.is_correct ? 'correct' : 'wrong'}`}>
          <div className="result-q">Q{i + 1}: {r.question}</div>
          <div className="result-meta">
            Your answer: <strong>{r.user_answer ?? '—'}</strong>
            &nbsp;|&nbsp; Correct: <strong>{r.correct_answer}</strong>
            &nbsp;{r.is_correct ? '✅' : '❌'}
          </div>
          <div className="explanation-box">{r.explanation}</div>
        </div>
      ))}

      <div className="action-row">
        <button className="btn btn-primary" onClick={onRetake}>
          Retake Quiz
        </button>
        <button className="btn btn-outline btn-sm" onClick={onReset}>
          New Slides
        </button>
      </div>
    </div>
  )
}
