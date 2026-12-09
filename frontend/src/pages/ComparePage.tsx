
import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import {
  ArrowLeft,
  ArrowRight,
  ExternalLink,
  LoaderCircle,
  AlertCircle,
  SearchX
} from 'lucide-react'

import type { Program } from '../types/program'
import type { University } from '../types/university'

import { comparePrograms } from '../api/programs'
import { getUniversities } from '../api/universities'

function ComparePage() {
  const [searchParams] = useSearchParams()

  const idsParam = searchParams.get('ids')

  const programIds = useMemo(() => {
    return [
      ...new Set(
        (idsParam ?? '')
          .split(',')
          .map(Number)
          .filter((id) => Number.isInteger(id) && id > 0)
      ),
    ]
  }, [idsParam])

  const [programs, setPrograms] = useState<Program[]>([])
  const [universities, setUniversities] = useState<University[]>([])
  const [error, setError] = useState('')
  const [completedRequest, setCompletedRequest] =
    useState<number[] | null>(null)

  const loading = completedRequest !== programIds


  useEffect(() => {
    if (programIds.length < 2 || programIds.length > 3) {
      return
    }

    let cancelled = false

    Promise.all([
      comparePrograms(programIds),
      getUniversities(),
    ])
      .then(([programData, universityData]) => {
        if (cancelled) return

        setPrograms(programData)
        setUniversities(universityData)
        setError('')
        setCompletedRequest(programIds)
      })
      .catch((error) => {
        if (cancelled) return

        console.error(error)
        setPrograms([])
        setError(
          error instanceof Error
            ? error.message
            : 'Could not load the comparison.',
        )
        setCompletedRequest(programIds)
      })

    return () => {
      cancelled = true
    }
  }, [programIds])


  // Find university by ID

  const findUniversity = (universityId: number) =>
    universities.find(
      (university) => university.id === universityId
    )

  // Invalid selection: fewer than two programs

  if (programIds.length < 2) {
    return (
      <main className="compare-page">
        <h1>Compare Programs</h1>

        <div className="state-panel state-empty">
          <SearchX
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Not enough programs selected</h2>

          <p>
            Please select at least two programs to compare.
          </p>

          <Link to="/programs" className="button-secondary">
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }


  // Invalid selection: more than three programs

  if (programIds.length > 3) {
    return (
      <main className="compare-page">
        <h1>Compare Programs</h1>

        <div className="state-panel state-error">
          <AlertCircle
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Too many programs selected</h2>

          <p>
            You can compare up to three programs at a time.
          </p>

          <Link to="/programs" className="button-secondary">
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }


  // Loading state

  if (loading) {
    return (
      <main className="compare-page">
        <h1>Compare Programs</h1>

        <div
          className="state-panel state-loading"
          role="status"
        >
          <LoaderCircle
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Loading comparison...</h2>

          <p>Retrieving your selected programs.</p>
        </div>
      </main>
    )
  }


  // Error state

  if (error) {
    return (
      <main className="compare-page">
        <h1>Compare Programs</h1>

        <div className="state-panel state-error">
          <AlertCircle
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Could not load comparison</h2>

          <p role="alert">{error}</p>

          <Link to="/programs" className="button-secondary">
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }


  // Empty or missing programs

  if (
    programs.length !== programIds.length ||
    !programIds.every((id) =>
      programs.some((program) => program.id === id)
    )
  ) {
    return (
      <main className="compare-page">
        <h1>Compare Programs</h1>

        <div className="state-panel state-empty">
          <SearchX
            className="state-icon"
            size={36}
            aria-hidden="true"
          />

          <h2>Selected programs not found</h2>

          <p>
            One or more selected programs could not be found.
          </p>

          <Link to="/programs" className="button-secondary">
            <ArrowLeft size={16} aria-hidden="true" />
            Back to programs
          </Link>
        </div>
      </main>
    )
  }


  // Comparison page

  return (
    <main className="compare-page">

      {/* Back Navigation */}

      <Link to="/programs" className="back-link">
        <ArrowLeft size={18} aria-hidden="true" />
        Back to programs
      </Link>

      {/* Page Heading */}

      <header className="page-heading">
        <h1>Compare Programs</h1>

        <p>
          Compare your {programs.length} selected programs side by side.
        </p>
      </header>

      {/* Comparison Table */}

      <section className="comparison-results">

        <div
          className="comparison-table-wrapper"
          role="region"
          aria-label="Program comparison table"
          tabIndex={0}
        >
          <table
            className="comparison-table"
            style={{
              minWidth: 180 + programs.length * 235,
            }}
          >
            <thead>
              <tr>
                <th scope="col">Attribute</th>

                {programs.map((program) => (
                  <th scope="col" key={program.id}>
                    {program.program_name}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>

              {/* University */}

              <tr>
                <th scope="row">University</th>

                {programs.map((program) => {
                  const university = findUniversity(
                    program.university_id
                  )

                  return (
                    <td key={program.id}>
                      {university
                        ? `${university.name} (${university.short_name})`
                        : 'Not specified'}
                    </td>
                  )
                })}
              </tr>

              {/* Degree */}

              <tr>
                <th scope="row">Degree</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.degree ?? 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Language */}

              <tr>
                <th scope="row">Language</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.language ?? 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Credits */}

              <tr>
                <th scope="row">Credits</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.credits != null
                      ? `${program.credits} ECTS`
                      : 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Duration */}

              <tr>
                <th scope="row">Duration</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.duration_semesters != null
                      ? `${program.duration_semesters} semesters`
                      : 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Start Semester */}

              <tr>
                <th scope="row">Start semester</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.start_semester ?? 'Not available'}
                  </td>
                ))}
              </tr>

              {/* Admission */}

              <tr>
                <th scope="row">Admission type</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.admission_type ?? 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Application Deadline */}

              <tr>
                <th scope="row">Application deadline</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.application_deadline ?? 'Not specified'}
                  </td>
                ))}
              </tr>

              {/* Official University Website */}

              <tr>
                <th scope="row">Official program page</th>

                {programs.map((program) => (
                  <td key={program.id}>
                    {program.source_url ? (
                      <a
                        href={program.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="source-link"
                      >
                        Visit official website
                        <ExternalLink
                          size={15}
                          aria-hidden="true"
                        />
                      </a>
                    ) : (
                      'Not available'
                    )}
                  </td>
                ))}
              </tr>

            </tbody>

            {/* Program Detail Links */}

            <tfoot>
              <tr>
                <td></td>

                {programs.map((program) => (
                  <td key={program.id}>
                    <Link
                      to={`/programs/${program.id}`}
                      className="button-secondary comparison-detail-button"
                      aria-label={`View details for ${program.program_name}`}
                    >
                      View details
                      <ArrowRight
                        size={16}
                        aria-hidden="true"
                      />
                    </Link>
                  </td>
                ))}
              </tr>
            </tfoot>

          </table>
        </div>
      </section>
    </main>
  )
}

export default ComparePage
