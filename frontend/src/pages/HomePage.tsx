
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Search,
  SlidersHorizontal,
  Columns3,
  Bot,
} from 'lucide-react'

function HomePage() {
  return (
    <main className="home-page">
      <section className="home-hero">
        <p className="hero-eyebrow">
          Explore. Compare. Decide.
        </p>

        <h1>
          Find your next Computer Science master's program
        </h1>

        <p className="hero-description">
          Discover and compare master's programs across
          Germany's nine leading technical universities.
        </p>

        <div className="hero-actions">
          <Link
            to="/programs"
            className="button-primary hero-button"
          >
            Browse programs
            <ArrowRight size={20} />
          </Link>

          <Link
            to="/ai-assistant"
            className="hero-ai-button"
          >
            <Bot size={20} aria-hidden="true" />
            Ask the AI Assistant
          </Link>
        </div>
      </section>

      <section className="home-stats">
        <article className="stat-card">
          <h2>9</h2>
          <p>Universities</p>
        </article>

        <article className="stat-card">
          <h2>18</h2>
          <p>Master's programs</p>
        </article>

        <article className="stat-card">
          <h2>TU9</h2>
          <p>University network</p>
        </article>
      </section>

      <section className="home-features">
        <h2>How StudyMatch works</h2>

        <div className="feature-grid">
          <article className="feature-card">
            <Search className="feature-icon" size={28} />
            <h3>Explore</h3>
            <p>Find relevant master's programs.</p>
          </article>

          <article className="feature-card">
            <SlidersHorizontal
              className="feature-icon"
              size={28}
            />
            <h3>Filter</h3>
            <p>Narrow down your options.</p>
          </article>

          <article className="feature-card">
            <Columns3 className="feature-icon" size={28} />
            <h3>Compare</h3>
            <p>Compare up to three programs.</p>
          </article>
        </div>
      </section>

      <footer className="home-footer">
        An independent university program exploration project.
      </footer>
    </main>
  )
}

export default HomePage
