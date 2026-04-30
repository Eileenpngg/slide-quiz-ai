export default function Header({ mode, onModeChange }) {
  return (
    <header className="header">
      <div className="logo">
        <div className="logo-icon">🎓</div>
        SlideQuiz AI
      </div>

      <div className="mode-toggle">
        <button
          className={`mode-btn ${mode === 'student' ? 'active' : ''}`}
          onClick={() => onModeChange('student')}
        >
          🎓 Student
        </button>
        <button
          className={`mode-btn ${mode === 'teacher' ? 'active' : ''}`}
          onClick={() => onModeChange('teacher')}
        >
          🏫 Teacher
        </button>
      </div>
    </header>
  )
}
