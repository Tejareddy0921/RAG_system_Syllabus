import { useState } from 'react'
import '../CSS/register.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function Register({ onRegistered, onSignIn }) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('student')
  const [facultyCode, setFacultyCode] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    const registration = { name, email, password, role }
    if (role === 'faculty') registration.faculty_code = facultyCode

    try {
      const response = await fetch(`${API_URL}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(registration),
      })
      const data = await response.json()

      if (!response.ok) {
        if (response.status === 400 && data.detail === 'Email already exists') {
          throw new Error('This email already has an account. Sign in instead, or register with a different email.')
        }
        if (response.status === 403 && role === 'faculty') {
          throw new Error('The faculty code does not match the code configured by your administrator. Contact your administrator for the current code, or register as a student if that applies.')
        }
        const detail = Array.isArray(data.detail)
          ? data.detail.map((item) => item.msg).join(', ')
          : data.detail
        throw new Error(detail || 'Unable to create your account.')
      }

      onRegistered(email)
    } catch (requestError) {
      setError(requestError.message || 'Could not connect to the server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="register-page">
      <section className="register-card" aria-labelledby="register-title">
        <div className="register-mark" aria-hidden="true">M</div>
        <p className="register-eyebrow">MCA STUDENT PORTAL</p>
        <h1 id="register-title">Create your account</h1>
        <p className="register-intro">Join to explore your syllabus and study smarter.</p>

        <form className="register-form" onSubmit={handleSubmit}>
          <label htmlFor="register-name">Full name</label>
          <input
            id="register-name"
            type="text"
            autoComplete="name"
            minLength={2}
            maxLength={100}
            placeholder="Your name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            required
          />

          <label htmlFor="register-email">Email address</label>
          <input
            id="register-email"
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />

          <label htmlFor="register-role">Account type</label>
          <select
            id="register-role"
            value={role}
            onChange={(event) => {
              setRole(event.target.value)
              setFacultyCode('')
            }}
          >
            <option value="student">Student</option>
            <option value="faculty">Faculty</option>
          </select>

          {role === 'faculty' && (
            <div className="register-faculty-fields">
              <label htmlFor="register-faculty-code">Faculty code</label>
              <input
                id="register-faculty-code"
                type="password"
                autoComplete="off"
                placeholder="Enter your faculty code"
                value={facultyCode}
                onChange={(event) => setFacultyCode(event.target.value)}
                required
              />
              <p className="register-help">
                Use the current code provided by your administrator. It is not necessarily the example/default code.
              </p>
            </div>
          )}

          <label htmlFor="register-password">Password</label>
          <input
            id="register-password"
            type="password"
            autoComplete="new-password"
            minLength={8}
            maxLength={100}
            placeholder="At least 8 characters"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />

          {error && <p className="register-error" role="alert">{error}</p>}

          <button type="submit" disabled={loading}>
            {loading ? 'Creating account…' : 'Create account'}
          </button>
        </form>

        <p className="register-footer">
          Already have an account?{' '}
          <button type="button" onClick={onSignIn}>Sign in</button>
        </p>
      </section>
    </main>
  )
}

export default Register