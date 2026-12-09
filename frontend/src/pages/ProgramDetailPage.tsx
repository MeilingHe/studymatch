
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  ExternalLink,
  LoaderCircle,
  AlertCircle,
  SearchX
} from 'lucide-react'

import { getProgram } from '../api/programs'
import type { Program } from '../types/program'

import { getUniversities } from '../api/universities'
import type { University } from '../types/university'

function ProgramDetailPage() {
  const { id } = useParams()

  const [program, setProgram] = useState<Program | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const [universities, setUniversities] = useState<University[]>([])

  useEffect(() => {
    let cancelled = false

    async function loadProgram() {
      setLoading(true)
      setError('')
      setProgram(null)

      if (!id || !Number.isSafeInteger(Number(id)) || Number(id) <= 0) {
        setError('Invalid program ID.')
        setLoading(false)
        return
      }

      try {
        const data = await getProgram(Number(id))

        if (!cancelled) {
          setProgram(data)
        }
      } catch (err) {
        if (!cancelled) {
          console.error(err)

          if (err instanceof Error && err.message === 'NOT_FOUND') {
            setError('Program not found.')
          } else {
            setError(
              err instanceof Error
                ? err.message
                : 'Could not load program.',
            )
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    loadProgram()

    return () => {
      cancelled = true
    }
  }, [id])

  useEffect(() => {
    getUniversities()
      .then((data) => {
        setUniversities(data)
      })
      .catch((error) => {
        console.error(error)
      })
  }, [])


  if (loading) {
    return (
      <main className="program-detail">
        <div
          className="state-panel state-loading"
          role="status"
        >
          <LoaderCircle
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Loading program...</h2>

          <p>Retrieving program information.</p>
        </div>
      </main>
    )
  }

  if (error) {
    return (
      <main className="program-detail">
        <div className="state-panel state-error">
          <AlertCircle
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Unable to display program</h2>

          <p role="alert">{error}</p>

          <Link
            to="/programs"
            className="button-secondary"
          >
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }

  if (!program) {
    return (
      <main className="program-detail">
        <div className="state-panel state-empty">
          <SearchX
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Program not found</h2>

          <p>
            The requested program could not be found.
          </p>

          <Link
            to="/programs"
            className="button-secondary"
          >
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }

  const university = universities.find(
    (u) => u.id === program.university_id
  )

  return (
    <main className="program-detail">

      {/* Back Navigation */}

      <Link to="/programs" className="back-link">
        <ArrowLeft size={18} aria-hidden="true" />
        Back to programs
      </Link>

      {/* Program Heading */}

      <header className="detail-heading">
        <h1>{program.program_name}</h1>

        <p className="program-university">
          {university
            ? `${university.name} (${university.short_name})`
            : 'Unknown university'}
        </p>
      </header>

      {/* Program Information */}

      <section className="detail-section">
        <h2>Program Information</h2>

        <dl className="program-details">
          <dt>Degree</dt>
          <dd>{program.degree}</dd>

          <dt>Language</dt>
          <dd>{program.language ?? 'Not specified'}</dd>

          <dt>Credits</dt>
          <dd>
            {program.credits != null
              ? `${program.credits} ECTS`
              : 'Not specified'}
          </dd>

          <dt>Duration</dt>
          <dd>
            {program.duration_semesters != null
              ? `${program.duration_semesters} semesters`
              : 'Not specified'}
          </dd>

          <dt>Start semester</dt>
          <dd>{program.start_semester ?? 'Not specified'}</dd>
        </dl>
      </section>

      {/* Admission & Application */}

      <section className="detail-section">
        <h2>Admission & Application</h2>

        <dl className="program-details">
          <dt>Admission type</dt>
          <dd>
            {program.admission_type ?? 'Not specified'}
          </dd>

          <dt>Application deadline</dt>
          <dd>
            {program.application_deadline ?? 'Not available'}
          </dd>
        </dl>
      </section>

      {/* Source Information */}

      <section className="detail-section">
        <h2>Source Information</h2>

        {program.source_url ? (
          <p>
            <a
              href={program.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="source-link"
            >
              Official program page
              <ExternalLink size={16} aria-hidden="true" />
            </a>
          </p>
        ) : (
          <p className="source-unavailable">
            Official source not available
          </p>
        )}
      </section>

    </main>
  )
}

export default ProgramDetailPage
