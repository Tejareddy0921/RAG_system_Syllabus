import { useState } from 'react'
import '../CSS/login.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function Login({ onLogin, onRegister, successMessage = '' }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to sign in. Please try again.')
      }

      onLogin(data.session_id, data.role)
    } catch (requestError) {
      setError(requestError.message || 'Could not connect to the server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-page">
      <section className="login-card" aria-labelledby="login-title">
        <div className="login-mark" aria-hidden="true">M</div>
        <p className="login-eyebrow">MCA STUDENT PORTAL</p>
        <h1 id="login-title">Welcome back</h1>
        <p className="login-intro">Sign in to ask questions about your syllabus.</p>
        {successMessage && <p className="login-success" role="status">{successMessage}</p>}

        <form className="login-form" onSubmit={handleSubmit}>
          <label htmlFor="login-email">Email address</label>
          <input
            id="login-email"
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />

          <label htmlFor="login-password">Password</label>
          <input
            id="login-password"
            type="password"
            autoComplete="current-password"
            placeholder="Enter your password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />

          {error && <p className="login-error" role="alert">{error}</p>}

          <button type="submit" disabled={loading}>
            {loading ? 'Signing in…' : 'Sign in'}
          </button>
        </form>

        <p className="login-register-link">
          New here? <button type="button" onClick={onRegister}>Create an account</button>
        </p>
        <p className="login-footer">MCA Syllabus Assistant</p>
      </section>
    </main>
  )
}

export default Login
