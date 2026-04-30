import { useRef, useState } from 'react'

/**
 * Handles file selection (click + drag-and-drop) and triggers upload.
 */
export default function UploadZone({ onUpload, loading }) {
  const inputRef = useRef(null)
  const [file, setFile]         = useState(null)
  const [dragging, setDragging] = useState(false)

  function handleFile(f) {
    if (!f) return
    const ext = f.name.split('.').pop().toLowerCase()
    if (!['pdf', 'ppt', 'pptx'].includes(ext)) {
      alert('Please upload a PDF or PPTX file.')
      return
    }
    setFile(f)
  }

  function onDrop(e) {
    e.preventDefault()
    setDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  return (
    <div className="card">
      <div className="card-title">Upload your slides</div>
      <div className="card-sub">Drag & drop a PDF or PPTX file, or click to browse.</div>

      <div
        className={`upload-zone ${dragging ? 'drag-over' : ''}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={e => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <div className="upload-icon">📄</div>
        {file
          ? <strong>{file.name}</strong>
          : <strong>Click or drag a file here</strong>}
        <p>Supported: .pdf, .pptx, .ppt</p>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.ppt,.pptx"
        style={{ display: 'none' }}
        onChange={e => handleFile(e.target.files[0])}
      />

      <div className="action-row">
        <button
          className="btn btn-primary"
          disabled={!file || loading}
          onClick={() => onUpload(file)}
        >
          {loading
            ? <><span className="spinner" /> Extracting text…</>
            : 'Upload & Extract Text'}
        </button>
      </div>
    </div>
  )
}
