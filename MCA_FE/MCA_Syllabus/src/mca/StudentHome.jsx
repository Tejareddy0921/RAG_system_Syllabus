import { useEffect, useRef, useState } from 'react'
import '../CSS/student-home.css'
import Navbar from './navbar.jsx'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function StudentHome({ session, onLogout }) {
  const [semester, setSemester] = useState('')
  const [semesters, setSemesters] = useState([])
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [error, setError] = useState('')
  const [loadingSemesters, setLoadingSemesters] = useState(true)
  const [sending, setSending] = useState(false)
  const conversationRef = useRef(null)

  useEffect(() => {
    let active = true

    async function loadSemesters() {
      setLoadingSemesters(true)
      setError('')
      try {
        const response = await fetch(`${API_URL}/syllabus/semesters`, {
          headers: { 'x-session-id': session },
        })
        const data = await response.json()
        if (!response.ok) {
          throw new Error(data.detail || 'Could not load semesters.')
        }
        if (active) setSemesters(data.semesters || [])
      } catch (requestError) {
        if (active) setError(requestError.message || 'Could not connect to the server.')
      } finally {
        if (active) setLoadingSemesters(false)
      }
    }

    loadSemesters()
    return () => {
      active = false
    }
  }, [session])

  useEffect(() => {
    conversationRef.current?.scrollTo({
      top: conversationRef.current.scrollHeight,
      behavior: 'smooth',
    })
  }, [messages, sending])

  async function sendQuestion(event) {
    event.preventDefault()
    const cleanQuestion = question.trim()
    if (!cleanQuestion || sending) return

    setQuestion('')
    setError('')
    setSending(true)
    setMessages((current) => [...current, { role: 'user', text: cleanQuestion }])

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'x-session-id': session,
        },
        body: JSON.stringify({
          question: cleanQuestion,
          semester: semester || null,
        }),
      })
      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.detail || 'Could not get an answer.')
      }
      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          text: data.answer,
          sources: data.sources || [],
        },
      ])
    } catch (requestError) {
      setError(requestError.message || 'Could not connect to the server.')
    } finally {
      setSending(false)
    }
  }

  return (
    <main className="student-home">
      <Navbar
        brandSubtitle="STUDENT ASSISTANT"
        pageTitle="Syllabus assistant"
        userName="Student"
        userDescription="MCA learner"
        userInitial="S"
        onLogout={onLogout}
      />

      <section className="student-chat-layout" id="student-chat">
        <aside className="student-chat-sidebar">
          <p className="student-chat-overline">YOUR STUDY SPACE</p>
          <h1>Ask your syllabus</h1>
          <p className="student-chat-description">
            Get answers from your course material. Choose a semester to narrow your search.
          </p>

          <label className="student-semester-label" htmlFor="student-semester">
            Filter by semester
          </label>
          <select
            id="student-semester"
            value={semester}
            onChange={(event) => setSemester(event.target.value)}
            disabled={loadingSemesters}
          >
            <option value="">
              {loadingSemesters ? 'Loading semesters…' : 'All semesters'}
            </option>
            {semesters.map((item) => (
              <option key={item} value={item}>
                {item.replace(/^sem/i, 'Semester ')}
              </option>
            ))}
          </select>

          {error && <p className="student-chat-error" role="alert">{error}</p>}

          <div className="student-chat-tip">
            <span aria-hidden="true">✦</span>
            <div>
              <strong>Study tip</strong>
              <p>Ask a specific question for a clearer answer with syllabus sources.</p>
            </div>
          </div>
        </aside>

        <section className="student-chat-panel" aria-label="Syllabus chat">
          <div className="student-chat-panel-heading">
            <div>
              <span className="student-chat-status-dot" />
              <strong>Syllabus assistant</strong>
            </div>
            <span>
              {semester ? semester.replace(/^sem/i, 'Semester ') : 'All semesters'}
            </span>
          </div>

          <div className="student-chat-messages" ref={conversationRef} aria-live="polite">
            {messages.length === 0 ? (
              <div className="student-chat-welcome">
                <span className="student-chat-welcome-icon" aria-hidden="true">✦</span>
                <h2>What would you like to learn?</h2>
                <p>
                  Ask a question about your syllabus. Choose a semester on the left,
                  or search across all semesters.
                </p>
                <div className="student-chat-suggestion">
                  “Explain normalization in DBMS”
                </div>
              </div>
            ) : (
              messages.map((message, index) => (
                <article
                  className={`student-chat-message student-chat-message-${message.role}`}
                  key={`${message.role}-${index}`}
                >
                  {message.role === 'assistant' && (
                    <span className="student-message-avatar" aria-hidden="true">✦</span>
                  )}
                  <div className="student-message-content">
                    <span className="student-message-author">
                      {message.role === 'user' ? 'You' : 'Syllabus assistant'}
                    </span>
                    <p>{message.text}</p>
                    {message.sources?.length > 0 && (
                      <div className="student-message-sources">
                        <strong>Sources</strong>
                        {message.sources.map((source, sourceIndex) => (
                          <article key={`${source.subject}-${source.page}-${sourceIndex}`}>
                            <span>
                              {source.subject} · {source.semester} · page {source.page}
                            </span>
                            <p>{source.snippet}</p>
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                </article>
              ))
            )}
            {sending && (
              <div className="student-chat-thinking" role="status">
                <span className="student-message-avatar" aria-hidden="true">✦</span>
                <span>Looking through your syllabus…</span>
              </div>
            )}
          </div>

          <form className="student-chat-composer" onSubmit={sendQuestion}>
            <label className="student-chat-sr-only" htmlFor="student-question">
              Ask a syllabus question
            </label>
            <textarea
              id="student-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey) {
                  event.preventDefault()
                  event.currentTarget.form.requestSubmit()
                }
              }}
              placeholder="Ask anything about your syllabus…"
              rows="2"
            />
            <button type="submit" disabled={sending || !question.trim()} aria-label="Send question">
              {sending ? '…' : '↑'}
            </button>
            <p>Enter to send · Shift + Enter for a new line</p>
          </form>
        </section>
      </section>
    </main>
  )
}

export default StudentHome