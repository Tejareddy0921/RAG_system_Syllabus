import { useState } from 'react'
import Login from './mca/login.jsx'
import Register from './mca/Register.jsx'
import StudentHome from './mca/StudentHome.jsx'
import FacultyDashboard from './mca/FacultyDashboard.jsx'

function App() {
  const [session, setSession] = useState(localStorage.getItem('session_id') || '')
  const [role, setRole] = useState(localStorage.getItem('user_role') || 'student')
  const [page, setPage] = useState('login')
  const [registrationMessage, setRegistrationMessage] = useState('')

  function handleLogin(sessionId, userRole) {
    localStorage.setItem('session_id', sessionId)
    localStorage.setItem('user_role', userRole)
    setSession(sessionId)
    setRole(userRole)
    setRegistrationMessage('')
  }

  function handleRegistered(email) {
    setRegistrationMessage(`Account created for ${email}. Please sign in.`)
    setPage('login')
  }

  function handleLogout() {
    localStorage.removeItem('session_id')
    localStorage.removeItem('user_role')
    setSession('')
    setRole('student')
  }

  if (!session) {
    if (page === 'register') {
      return (
        <Register
          onRegistered={handleRegistered}
          onSignIn={() => setPage('login')}
        />
      )
    }
    return (
      <Login
        onLogin={handleLogin}
        onRegister={() => {
          setRegistrationMessage('')
          setPage('register')
        }}
        successMessage={registrationMessage}
      />
    )
  }

  if (role === 'faculty') {
    return <FacultyDashboard session={session} onLogout={handleLogout} />
  }
  return <StudentHome session={session} onLogout={handleLogout} />
}

export default App
