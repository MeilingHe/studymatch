
import { Search } from 'lucide-react'
import type { University } from '../types/university'

interface ProgramFiltersProps {
  universities: University[]
  search: string
  onSearchChange: (value: string) => void
  selectedUniversity: string
  onUniversityChange: (value: string) => void
  language: string
  onLanguageChange: (value: string) => void
  sortOrder: 'asc' | 'desc'
  onSortOrderChange: (value: 'asc' | 'desc') => void
  onSearch: () => void
  onReset: () => void
}

function ProgramFilters({
  universities,
  search,
  onSearchChange,
  selectedUniversity,
  onUniversityChange,
  language,
  onLanguageChange,
  sortOrder,
  onSortOrderChange,
  onSearch,
  onReset,
}: ProgramFiltersProps) {
  return (
    <form
      className="program-filters"
      onSubmit={(event) => {
        event.preventDefault()
        onSearch()
      }}
    >
      {/* Search */}

      <div className="filter-field">
        <label htmlFor="program-search">Search</label>

        <div className="filter-search">
          <Search
            className="filter-search-icon"
            size={18}
            aria-hidden="true"
          />

          <input
            id="program-search"
            type="text"
            placeholder="Search programs..."
            value={search}
            onChange={(event) =>
              onSearchChange(event.target.value)
            }
          />
        </div>
      </div>

      {/* University */}

      <div className="filter-field">
        <label htmlFor="university">University</label>

        <select
          id="university"
          value={selectedUniversity}
          onChange={(event) =>
            onUniversityChange(event.target.value)
          }
        >
          <option value="">All universities</option>

          {universities.map((university) => (
            <option
              key={university.id}
              value={university.short_name}
            >
              {university.short_name}
            </option>
          ))}
        </select>
      </div>

      {/* Language */}

      <div className="filter-field">
        <label htmlFor="language">Language</label>

        <select
          id="language"
          value={language}
          onChange={(event) =>
            onLanguageChange(event.target.value)
          }
        >
          <option value="">All languages</option>
          <option value="English">English</option>
          <option value="German">German</option>
        </select>
      </div>

      {/* Sort Order */}

      <div className="filter-field">
        <label htmlFor="sort-order">Sort order</label>

        <select
          id="sort-order"
          value={sortOrder}
          onChange={(event) =>
            onSortOrderChange(
              event.target.value as 'asc' | 'desc'
            )
          }
        >
          <option value="asc">Name: A–Z</option>
          <option value="desc">Name: Z–A</option>
        </select>
      </div>

      {/* Filter Actions */}

      <div className="filter-actions">
        <button
          type="submit"
          className="button-primary"
        >
          Search
        </button>

        <button
          type="button"
          className="button-secondary"
          onClick={onReset}
        >
          Reset filters
        </button>
      </div>
    </form>
  )
}

export default ProgramFilters
