/**
 * API client — centralises all fetch calls to the FastAPI backend.
 * Swap the BASE_URL to point at a deployed server without touching components.
 */

const BASE_URL = '/api'

async function request(path, options = {}) {
  const isFormData = options.body instanceof FormData
  const headers = isFormData ? {} : { 'Content-Type': 'application/json' }

  const res = await fetch(`${BASE_URL}${path}`, { ...options, headers })
  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    throw new Error(data.detail || `Request failed (HTTP ${res.status})`)
  }

  return data
}

/** Upload a PDF/PPTX file. Returns { session_id, filename, slide_count } */
export function uploadFile(file) {
  const fd = new FormData()
  fd.append('file', file)
  return request('/upload', { method: 'POST', body: fd })
}

/** Extract key concepts from the session's slides. */
export function extractConcepts(sessionId) {
  return request('/concepts', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId }),
  })
}

/** Generate quiz questions from the session's concepts. */
export function generateQuiz(sessionId, numQuestions = 5) {
  return request('/quiz/generate', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId, num_questions: numQuestions }),
  })
}

/** Submit student answers and get a scored result. */
export function checkAnswers(sessionId, answers) {
  return request('/quiz/check', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId, answers }),
  })
}
