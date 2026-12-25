import { Link, NavLink } from 'react-router-dom'

function Navbar() {
  return (
    <header className="navbar">
      <nav className="navbar-content">
        <Link to="/" className="navbar-brand">
          StudyMatch
        </Link>

        <div className="navbar-links">
          <NavLink to="/" end>
            Home
          </NavLink>

          <NavLink to="/programs">
            Programs
          </NavLink>

          <NavLink to="/ai-assistant">
            AI Assistant
          </NavLink>
        </div>
      </nav>
    </header>
  )
}

export default Navbar