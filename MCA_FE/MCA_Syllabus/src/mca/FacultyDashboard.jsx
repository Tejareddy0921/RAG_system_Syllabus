import { useCallback, useEffect, useState } from 'react'
import '../CSS/faculty-dashboard.css'
import UploadedSyllabus from './uploaded syllabus.jsx'
import Siderbar from './siderbar.jsx'
import Navbar from './navbar.jsx'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const MAX_FILE_SIZE = 20 * 1024 * 1024

async function readResponse(response) {
  const data = await response.json()
  if (!response.ok) {
    throw new Error(data.detail || 'Request failed. Please try again.')
  }
  return data
}

async function fetchSyllabus(session) {
  const response = await fetch(`${API_URL}/syllabus/subjects`, {
    headers: { 'x-session-id': session },
  })
  return readResponse(response)
}

function FacultyDashboard({ session, onLogout }) {
  const [semester, setSemester] = useState('')
  const [subject, setSubject] = useState('')
  const [file, setFile] = useState(null)
  const [syllabus, setSyllabus] = useState([])
  const [loadingList, setLoadingList] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [deleting, setDeleting] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [activeView, setActiveView] = useState('overview')

  const loadSyllabus = useCallback(async () => {
    try {
      const data = await fetchSyllabus(session)
      setSyllabus(data.syllabus || [])
    } catch (requestError) {
      setError(requestError.message || 'Could not load the syllabus list.')
    } finally {
      setLoadingList(false)
    }
  }, [session])

  useEffect(() => {
    let active = true
    fetchSyllabus(session)
      .then((data) => {
        if (active) setSyllabus(data.syllabus || [])
      })
      .catch((requestError) => {
        if (active) setError(requestError.message || 'Could not load the syllabus list.')
      })
      .finally(() => {
        if (active) setLoadingList(false)
      })
    return () => {
      active = false
    }
  }, [session])

  function refreshSyllabus() {
    setLoadingList(true)
    setError('')
    loadSyllabus()
  }

  async function handleUpload(event) {
    event.preventDefault()
    const form = event.currentTarget
    if (!file) {
      setError('Choose a PDF file to upload.')
      return
    }
    if (!/^sem\d+$/i.test(semester.trim())) {
      setError('Semester must use a format like sem1 or sem2.')
      return
    }
    if (file.size > MAX_FILE_SIZE) {
      setError('PDF file must be 20 MB or smaller.')
      return
    }
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are allowed.')
      return
    }

    const formData = new FormData()
    formData.append('semester', semester.trim().toLowerCase())
    formData.append('subject', subject.trim())
    formData.append('file', file)

    setUploading(true)
    setError('')
    setNotice('')
    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        headers: { 'x-session-id': session },
        body: formData,
      })
      const data = await readResponse(response)
      setNotice(`${data.message} (${data.chunks} text chunks indexed).`)
      setSubject('')
      setFile(null)
      form.reset()
      await loadSyllabus()
      setActiveView('uploaded')
    } catch (requestError) {
      setError(requestError.message || 'Could not upload the PDF.')
    } finally {
      setUploading(false)
    }
  }

  async function handleDelete(itemSemester, itemSubject) {
    const key = `${itemSemester}:${itemSubject}`
    if (!window.confirm(`Delete "${itemSubject}" from ${itemSemester}? This also removes it from chat search.`)) {
      return
    }

    setDeleting(key)
    setError('')
    setNotice('')
    try {
      const response = await fetch(
        `${API_URL}/upload/${encodeURIComponent(itemSemester)}/${encodeURIComponent(itemSubject)}`,
        {
          method: 'DELETE',
          headers: { 'x-session-id': session },
        },
      )
      const data = await readResponse(response)
      setNotice(data.message || 'Syllabus deleted.')
      await loadSyllabus()
    } catch (requestError) {
      setError(requestError.message || 'Could not delete the syllabus.')
    } finally {
      setDeleting('')
    }
  }

  const subjectCount = syllabus.reduce((count, item) => count + item.subjects.length, 0)

  return (
    <main className="faculty-dashboard">
      <Siderbar
        role="faculty"
        activeView={activeView}
        onNavigate={setActiveView}
        onLogout={onLogout}
      />

      <div className="faculty-main">
        <Navbar
          brandSubtitle="FACULTY PORTAL"
          pageTitle={activeView === 'uploaded' ? 'Uploaded syllabus' : 'Faculty dashboard'}
          userName="Faculty"
          userDescription="Syllabus manager"
          userInitial="F"
        />

        <div className="faculty-content" id="faculty-home">
          {activeView === 'overview' && (
            <>
          <section className="faculty-welcome">
            <div>
              <p className="faculty-eyebrow">FACULTY WORKSPACE</p>
              <h1>Manage your syllabus</h1>
              <p>Upload course PDFs to make them searchable in the student assistant.</p>
            </div>
            <span className="faculty-welcome-icon" aria-hidden="true">▤</span>
          </section>

          <section className="faculty-summary" aria-label="Syllabus summary">
            <article>
              <span className="faculty-summary-icon" aria-hidden="true">▤</span>
              <div><p>UPLOADED SYLLABI</p><strong>{loadingList ? '…' : subjectCount}</strong></div>
            </article>
            <article>
              <span className="faculty-summary-icon faculty-summary-icon-purple" aria-hidden="true">▦</span>
              <div><p>SEMESTERS WITH FILES</p><strong>{loadingList ? '…' : syllabus.length}</strong></div>
            </article>
          </section>

          <section className="faculty-card faculty-upload-card" id="faculty-upload" aria-labelledby="faculty-upload-heading">
            <div className="faculty-section-heading">
              <span className="faculty-section-icon" aria-hidden="true">↑</span>
              <div>
                <h2 id="faculty-upload-heading">Upload syllabus PDF</h2>
                <p>PDF only · maximum file size 20 MB</p>
              </div>
            </div>

            <form className="faculty-upload-form" onSubmit={handleUpload}>
              <div className="faculty-form-row">
                <label>
                  Semester
                  <input
                    type="text"
                    value={semester}
                    onChange={(event) => setSemester(event.target.value)}
                    placeholder="e.g. sem1"
                    title="Use a semester name like sem1"
                    required
                  />
                </label>
                <label>
                  Subject name
                  <input
                    type="text"
                    value={subject}
                    onChange={(event) => setSubject(event.target.value)}
                    placeholder="e.g. Database Management Systems"
                    maxLength={100}
                    required
                  />
                </label>
              </div>
              <label className="faculty-file-label">
                PDF file
                <input
                  type="file"
                  accept="application/pdf,.pdf"
                  onChange={(event) => setFile(event.target.files?.[0] || null)}
                  required
                />
              </label>
              {file && <p className="faculty-file-selected">Selected: {file.name}</p>}
              <button className="faculty-primary-button" type="submit" disabled={uploading}>
                {uploading ? 'Uploading and indexing…' : 'Upload and index PDF'}
              </button>
            </form>

            {error && <p className="faculty-message faculty-message-error" role="alert">{error}</p>}
            {notice && <p className="faculty-message faculty-message-success" role="status">{notice}</p>}
          </section>
            </>
          )}

          {activeView === 'uploaded' && (
            <UploadedSyllabus
              syllabus={syllabus}
              loading={loadingList}
              error={error}
              notice={notice}
              deleting={deleting}
              onRefresh={refreshSyllabus}
              onDelete={handleDelete}
            />
          )}
        </div>
      </div>
    </main>
  )
}

export default FacultyDashboard