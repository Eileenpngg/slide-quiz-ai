import { useState } from 'react'
import * as api from './api/client'
import Header       from './components/Header'
import StepBar      from './components/StepBar'
import UploadZone   from './components/UploadZone'
import ConceptsList from './components/ConceptsList'
import QuizView     from './components/QuizView'
import ResultsView  from './components/ResultsView'

/**
 * App — top-level state machine.
 *
 * Steps:  1=upload  2=concepts  3=quiz  4=results
 * The mode (student / teacher) is stored here and passed down.
 * All API calls happen here; child components receive data + callbacks.
 */
export default function App() {
  const [mode,      setMode]      = useState('student')
  const [step,      setStep]      = useState(1)
  const [sessionId, setSessionId] = useState(null)
  const [filename,  setFilename]  = useState('')
  const [concepts,  setConcepts]  = useState([])
  const [questions, setQuestions] = useState([])
  const [results,   setResults]   = useState(null)
  const [loading,   setLoading]   = useState(false)
  const [error,     setError]     = useState(null)

  // ── Helpers ─────────────────────────────────────────────────────────────

  function clearError() { setError(null) }

  async function run(fn) {
    clearError()
    setLoading(true)
    try {
      await fn()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function reset() {
    setStep(1)
    setSessionId(null)
    setFilename('')
    setConcepts([])
    setQuestions([])
    setResults(null)
    clearError()
  }

  // ── Step handlers ────────────────────────────────────────────────────────

  async function handleUpload(file) {
    await run(async () => {
      const res = await api.uploadFile(file)
      setSessionId(res.session_id)
      setFilename(res.filename)

      // Auto-extract concepts immediately after upload
      const c = await api.extractConcepts(res.session_id)
      setConcepts(c.concepts)
      setStep(2)
    })
  }

  async function handleGenerateQuiz(numQuestions) {
    await run(async () => {
      const res = await api.generateQuiz(sessionId, numQuestions)
      setQuestions(res.questions)
      setResults(null)
      setStep(3)
    })
  }

  async function handleSubmitAnswers(answers) {
    await run(async () => {
      const res = await api.checkAnswers(sessionId, answers)
      setResults(res)
      setStep(4)
    })
  }

  function handleRetake() {
    setResults(null)
    setStep(3)
  }

  function handleBack(from) {
    if (from === 'quiz') setStep(2)
  }

  function handleModeChange(newMode) {
    setMode(newMode)
    if (newMode === 'teacher' && step === 4) {
      setStep(3)
    } else if (newMode === 'student' && step === 3 && results) {
      setStep(4)
    }
  }

  // ── Render ───────────────────────────────────────────────────────────────

  return (
    <>
      <Header mode={mode} onModeChange={handleModeChange} />

      <main className="main">
        <StepBar step={step} mode={mode} />

        {error && (
          <div className="alert alert-error">
            <span>⚠️</span>
            <span>{error}</span>
          </div>
        )}

        {step === 1 && (
          <UploadZone onUpload={handleUpload} loading={loading} />
        )}

        {step === 2 && (
          <ConceptsList
            concepts={concepts}
            filename={filename}
            onGenerate={handleGenerateQuiz}
            onReset={reset}
            loading={loading}
          />
        )}

        {step === 3 && (
          <QuizView
            questions={questions}
            mode={mode}
            onSubmit={handleSubmitAnswers}
            onBack={() => handleBack('quiz')}
            results={results}
            loading={loading}
          />
        )}

        {step === 4 && results && (
          <ResultsView
            results={results}
            onRetake={handleRetake}
            onReset={reset}
          />
        )}
      </main>
    </>
  )
}
