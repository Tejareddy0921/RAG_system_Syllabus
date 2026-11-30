function Siderbar({
  role = 'student',
  activeView = 'dashboard',
  onNavigate,
  onLogout,
  children,
  className = '',
}) {
  if (children) {
    return <aside className={`siderbar ${className}`.trim()}>{children}</aside>
  }

  if (role === 'faculty') {
    return (
      <aside className={`faculty-sidebar ${className}`.trim()}>
        <a className="faculty-brand" href="#faculty-home">
          <span className="faculty-brand-mark" aria-hidden="true">M</span>
          <span>MCA <small>LEARNING PORTAL</small></span>
        </a>

        <p className="faculty-nav-label">WORKSPACE</p>
        <button
          className={`faculty-nav-link${activeView === 'overview' ? ' faculty-nav-link-active' : ''}`}
          type="button"
          onClick={() => onNavigate?.('overview')}
        >
          <span aria-hidden="true">⌂</span> Faculty dashboard
        </button>
        <button
          className={`faculty-nav-link${activeView === 'overview' ? ' faculty-nav-link-active' : ''}`}
          type="button"
          onClick={() => onNavigate?.('overview')}
        >
          <span aria-hidden="true">↑</span> Upload syllabus
        </button>
        <button
          className={`faculty-nav-link${activeView === 'uploaded' ? ' faculty-nav-link-active' : ''}`}
          type="button"
          onClick={() => onNavigate?.('uploaded')}
        >
          <span aria-hidden="true">▦</span> Manage files
        </button>

        <div className="faculty-sidebar-bottom">
          <div className="faculty-help-card">
            <span className="faculty-help-icon" aria-hidden="true">?</span>
            <strong>PDF indexing</strong>
            <p>Uploaded PDFs are indexed automatically for student chat.</p>
          </div>
          <button className="faculty-signout" type="button" onClick={onLogout}>
            <span aria-hidden="true">↪</span> Sign out
          </button>
        </div>
      </aside>
    )
  }

  return (
    <aside className={`dashboard-sidebar ${className}`.trim()}>
      <a className="dashboard-brand" href="#dashboard" aria-label="MCA Syllabus home">
        <span className="dashboard-brand-mark">M</span>
        <span>MCA <small>LEARNING PORTAL</small></span>
      </a>

      <p className="dashboard-nav-label">WORKSPACE</p>
      <button
        className={`dashboard-nav-link${activeView === 'dashboard' ? ' dashboard-nav-link-active' : ''}`}
        type="button"
        onClick={() => onNavigate?.('dashboard')}
      >
        <span aria-hidden="true">⌂</span> Dashboard
      </button>
      <button
        className={`dashboard-nav-link${activeView === 'assistant' ? ' dashboard-nav-link-active' : ''}`}
        type="button"
        onClick={() => onNavigate?.('assistant')}
      >
        <span aria-hidden="true">✦</span> Syllabus assistant
      </button>

      <div className="dashboard-sidebar-bottom">
        <div className="dashboard-help-card">
          <span className="dashboard-help-icon" aria-hidden="true">?</span>
          <strong>Need a hand?</strong>
          <p>Ask the syllabus assistant anything about your course.</p>
          <button type="button" onClick={() => onNavigate?.('assistant')}>
            Ask a question <span aria-hidden="true">→</span>
          </button>
        </div>
        <button className="dashboard-signout" type="button" onClick={onLogout}>
          <span aria-hidden="true">↪</span> Sign out
        </button>
      </div>
    </aside>
  )
}

export default Siderbar
export { Siderbar }
