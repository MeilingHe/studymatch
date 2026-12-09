
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import type { Program } from '../types/program'
import type { University } from '../types/university'

import { getPrograms } from '../api/programs'
import { getUniversities } from '../api/universities'
import ProgramCard from '../components/ProgramCard'
import ProgramFilters from '../components/ProgramFilters'

import {
  LoaderCircle,
  AlertCircle,
  SearchX
} from 'lucide-react'

function ProgramListPage() {
  const navigate = useNavigate()

  const [programs, setPrograms] = useState<Program[]>([])
  const [universities, setUniversities] = useState<University[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [appliedSearch, setAppliedSearch] = useState('')
  const [selectedUniversity, setSelectedUniversity] = useState('')
  const [language, setLanguage] = useState('')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [selectedProgramIds, setSelectedProgramIds] = useState<number[]>([])
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let cancelled = false

    async function loadData() {
      setLoading(true)
      setError(null)

      try {
        const [programData, universityData] = await Promise.all([
          getPrograms({
            search: appliedSearch,
            university: selectedUniversity,
            language: language || undefined,
            sort_order: sortOrder,
          }),
          getUniversities(),
        ])

        if (!cancelled) {
          setPrograms(programData)
          setUniversities(universityData)
        }
      } catch (err) {
        if (!cancelled) {
          console.error(err)
          setError(
            err instanceof Error
              ? err.message
              : 'Could not load programs. Please try again.',
          )
          setPrograms([])
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    loadData()

    return () => {
      cancelled = true
    }
  }, [appliedSearch, selectedUniversity, language, sortOrder, reloadKey])

  function resetFilters() {
    setSearch('')
    setAppliedSearch('')
    setSelectedUniversity('')
    setLanguage('')
    setSortOrder('asc')
  }

  function toggleProgramSelection(id: number) {
    setSelectedProgramIds((currentIds) => {
      if (currentIds.includes(id)) {
        return currentIds.filter(
          (programId) => programId !== id
        )
      }

      if (currentIds.length >= 3) {
        return currentIds
      }

      return [...currentIds, id]
    })
  }

  function compareSelectedPrograms() {
    const ids = selectedProgramIds.join(',')

    navigate(`/compare?ids=${ids}`)
  }

  return (
    <main className="programs-page">

      {/* Page Heading */}
      <header className="page-heading">
        <h1>Programs</h1>
        <p>Search and compare university programs.</p>
      </header>

      <div className="programs-layout">

        {/* Left Column: Filters */}
        <aside className="filters-panel">
          <h2>Filters</h2>

          <ProgramFilters
            universities={universities}
            search={search}
            onSearchChange={setSearch}
            selectedUniversity={selectedUniversity}
            onUniversityChange={setSelectedUniversity}
            language={language}
            onLanguageChange={setLanguage}
            sortOrder={sortOrder}
            onSortOrderChange={setSortOrder}
            onSearch={() => setAppliedSearch(search)}
            onReset={resetFilters}
          />
        </aside>

        {/* Right Column: Results */}
        <section className="programs-results">

          {/* Comparison Controls */}
          <div className="comparison-panel">
            <p>
              {selectedProgramIds.length} of 3 programs selected
            </p>

            <div className="comparison-actions">
              <button
                type="button"
                className="button-primary"
                onClick={compareSelectedPrograms}
                disabled={selectedProgramIds.length < 2}
              >
                Compare ({selectedProgramIds.length})
              </button>

              <button
                type="button"
                className="button-secondary"
                onClick={() => setSelectedProgramIds([])}
                disabled={selectedProgramIds.length === 0}
              >
                Clear
              </button>
            </div>
          </div>

          {/* Loading State */}
          {loading ? (
            <div
              className="state-panel state-loading"
              role="status"
            >
              <LoaderCircle
                className="state-icon"
                size={36}
                aria-hidden="true"
              />

              <h2>Loading programs...</h2>

              <p>Retrieving university programs.</p>
            </div>
          ) : error ? (

            /* Error State */
            <div className="state-panel state-error">
              <AlertCircle
                className="state-icon"
                size={36}
                aria-hidden="true"
              />

              <h2>Could not load programs</h2>

              <p role="alert">{error}</p>

              <button
                type="button"
                className="button-primary"
                onClick={() => setReloadKey((value) => value + 1)}
              >
                Try again
              </button>
            </div>

          ) : (
            <>
              {/* Result Count */}
              <p className="result-count">
                {programs.length} programs found
              </p>

              {/* Empty State */}
              {programs.length === 0 ? (
                <div className="state-panel state-empty">
                  <SearchX
                    className="state-icon"
                    size={36}
                    aria-hidden="true"
                  />

                  <h2>No matching programs</h2>

                  <p>
                    Try adjusting your search or resetting the filters.
                  </p>

                  <button
                    type="button"
                    className="button-secondary"
                    onClick={resetFilters}
                  >
                    Reset filters
                  </button>
                </div>
              ) : (

                /* Program Cards */
                <section className="program-list">
                  {programs.map((program) => {
                    const university = universities.find(
                      (u) => u.id === program.university_id
                    )

                    return (
                      <ProgramCard
                        key={program.id}
                        program={program}
                        university={university}
                        selected={selectedProgramIds.includes(program.id)}
                        comparisonDisabled={selectedProgramIds.length >= 3}
                        onToggleSelection={toggleProgramSelection}
                      />
                    )
                  })}
                </section>
              )}
            </>
          )}
        </section>
      </div>
    </main>
  )
}

export default ProgramListPage
