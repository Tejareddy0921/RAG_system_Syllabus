import '../CSS/navbar.css'

function Navbar({
  brand = 'MCA Syllabus',
  brandSubtitle = 'LEARNING PORTAL',
  pageTitle,
  userName,
  userDescription,
  userInitial,
  onLogout,
}) {
  return (
    <header className="app-navbar">
      <a className="app-navbar-brand" href="#home">
        <span className="app-navbar-brand-mark" aria-hidden="true">M</span>
        <span>
          {brand}
          <small>{brandSubtitle}</small>
        </span>
      </a>

      {pageTitle && <p className="app-navbar-page-title">{pageTitle}</p>}

      <div className="app-navbar-account">
        {userName && (
          <>
            <span className="app-navbar-avatar" aria-hidden="true">
              {userInitial || userName.charAt(0)}
            </span>
            <span className="app-navbar-user">
              <strong>{userName}</strong>
              {userDescription && <small>{userDescription}</small>}
            </span>
          </>
        )}
        {onLogout && (
          <button className="app-navbar-logout" type="button" onClick={onLogout}>
            Sign out
          </button>
        )}
      </div>
    </header>
  )
}

export default Navbar
