
import type { Program } from '../types/program'
import type { University } from '../types/university'
import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'

interface ProgramCardProps {
  program: Program
  university: University | undefined
  selected: boolean
  comparisonDisabled: boolean
  onToggleSelection: (id: number) => void
}

function ProgramCard({
  program,
  university,
  selected,
  comparisonDisabled,
  onToggleSelection,
}: ProgramCardProps) {
  return (
    <article
      className={`program-card ${selected ? 'selected' : ''}`}
    >
      <h2>{program.program_name}</h2>

      <p className="program-card-university">
        {university
          ? `${university.name} (${university.short_name})`
          : 'Unknown university'}
      </p>

      <div className="program-tags">
        <span className="program-tag">
          {program.degree}
        </span>

        <span className="program-tag language-tag">
          {program.language ?? 'Not specified'}
        </span>
      </div>

      <div className="program-card-actions">
        <label className="compare-checkbox">
          <input
            type="checkbox"
            checked={selected}
            disabled={comparisonDisabled && !selected}
            onChange={() => onToggleSelection(program.id)}
          />
          Compare
        </label>

        <Link
          to={`/programs/${program.id}`}
          className="program-details-link"
          aria-label={`View details for ${program.program_name}`}
        >
          View details
          <ArrowRight size={16} aria-hidden="true" />
        </Link>
      </div>
    </article>
  )
}

export default ProgramCard
