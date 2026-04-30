import { useState } from 'react'

/** Derive the answer key for an option (A/B/C/D for MCQ, the text for T/F) */
function optKey(question, option) {
  return question.type === 'true_false' ? option : option.charAt(0)
}

/** A single question in student (interactive) mode */
function StudentQuestion({ question, index, selected, onSelect, result }) {
  const isSubmitted = result !== undefined

  function btnClass(opt) {
    const key = optKey(question, opt)
    if (!isSubmitted) return selected === key ? 'option-btn selected' : 'option-btn'
    if (key === result.correct_answer) return 'option-btn correct'
    if (key === result.user_answer && !result.is_correct) return 'option-btn wrong'
    return 'option-btn'
  }

  return (
    <div className="quiz-q">
      <div className="q-header">
        <span className="q-num">Q{index + 1}</span>
        <span className="q-type">{question.type === 'mcq' ? 'Multiple Choice' : 'True / False'}</span>
      </div>
      <div className="q-text">{question.question}</div>
      <div className="options-grid">
        {question.options.map(opt => (
          <button
            key={opt}
            className={btnClass(opt)}
            disabled={isSubmitted}
            onClick={() => onSelect(String(question.id), optKey(question, opt))}
          >
            {opt}
          </button>
        ))}
      </div>
      {isSubmitted && (
        <div className="explanation-box">{result.explanation}</div>
      )}
    </div>
  )
}

/** A single question in teacher (answer key) mode */
function TeacherQuestion({ question, index }) {
  return (
    <div className="quiz-q">
      <div className="q-header">
        <span className="q-num">Q{index + 1}</span>
        <span className="q-type">{question.type === 'mcq' ? 'Multiple Choice' : 'True / False'}</span>
      </div>
      <div className="q-text">{question.question}</div>
      <div className="teacher-options">
        {question.options.map(opt => (
          <div key={opt} className="teacher-option">{opt}</div>
        ))}
      </div>
      <div className="answer-key">✅ Answer: {question.correct_answer}</div>
      <div className="explanation-box">{question.explanation}</div>
    </div>
  )
}

/**
 * Quiz view — renders questions in student or teacher mode.
 * Student: interactive options, submit button, per-question results after submission.
 * Teacher: all answers and explanations visible immediately.
 */
export default function QuizView({ questions, mode, onSubmit, onBack, results, loading }) {
  const [answers, setAnswers] = useState({})

  function handleSelect(qId, key) {
    setAnswers(prev => ({ ...prev, [qId]: key }))
  }

  function handleSubmit() {
    const unanswered = questions.filter(q => !answers[String(q.id)])
    if (unanswered.length) {
      alert(`Please answer all questions. ${unanswered.length} remaining.`)
      return
    }
    onSubmit(answers)
  }

  const resultMap = results
    ? Object.fromEntries(results.results.map(r => [String(r.question_id), r]))
    : {}

  return (
    <div className="card">
      <div className="card-title">
        {mode === 'teacher' ? 'Quiz — Answer Key' : 'Take the Quiz'}
      </div>
      <div className="card-sub">
        {mode === 'teacher'
          ? `${questions.length} questions with answers and explanations.`
          : `${questions.length} questions. Select an answer for each, then submit.`}
      </div>

      {questions.map((q, i) =>
        mode === 'teacher'
          ? <TeacherQuestion key={q.id} question={q} index={i} />
          : (
            <StudentQuestion
              key={q.id}
              question={q}
              index={i}
              selected={answers[String(q.id)]}
              onSelect={handleSelect}
              result={resultMap[String(q.id)]}
            />
          )
      )}

      {mode === 'student' && !results && (
        <div className="action-row">
          <button
            className="btn btn-primary"
            disabled={loading}
            onClick={handleSubmit}
          >
            {loading
              ? <><span className="spinner" /> Checking answers…</>
              : 'Submit Answers'}
          </button>
          <button className="btn btn-outline btn-sm" onClick={onBack}>
            ← Concepts
          </button>
        </div>
      )}

      {mode === 'teacher' && (
        <div className="action-row">
          <button className="btn btn-outline btn-sm" onClick={onBack}>
            ← Concepts
          </button>
        </div>
      )}
    </div>
  )
}
