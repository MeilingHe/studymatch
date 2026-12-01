import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'

import ProgramCard from './ProgramCard'

import {
  mockPrograms,
  mockUniversities,
} from '../test/fixtures'

import type { ComponentProps } from 'react'

const program = mockPrograms[0]

const university = mockUniversities.find(
  university => university.id === program.university_id,
)

function renderProgramCard(
  overrides: Partial<ComponentProps<typeof ProgramCard>> = {},
) {
  const props = {
    program,
    university,
    selected: false,
    comparisonDisabled: false,
    onToggleSelection: vi.fn(),
    ...overrides,
  }

  return render(
    <MemoryRouter>
      <ProgramCard {...props} />
    </MemoryRouter>,
  )
}

describe('ProgramCard', () => {

  // CARD-01: Render program name
  it('displays the program name', () => {
    renderProgramCard()

    expect(
      screen.getByRole('heading', {
        name: program.program_name,
      }),
    ).toBeInTheDocument()
  })

  // CARD-02: Render university
  it('displays the university name and short name', () => {
    renderProgramCard()

    expect(university).toBeDefined()

    expect(
      screen.getByText(
        `${university!.name} (${university!.short_name})`,
      ),
    ).toBeInTheDocument()
  })

  // CARD-03: Render degree and language
  it('displays the degree and language', () => {
    renderProgramCard()

    expect(
      screen.getByText('Master of Science'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('English'),
    ).toBeInTheDocument()
  })

  // CARD-04: View details link
  it('links to the correct program detail page', () => {
    renderProgramCard()

    expect(
      screen.getByRole('link', {
        name: `View details for ${program.program_name}`,
      }),
    ).toHaveAttribute('href', `/programs/${program.id}`)
  })

  // CARD-05: Click Compare
  it('calls the selection handler with the correct program ID', async () => {
    const user = userEvent.setup()
    const onToggleSelection = vi.fn()

    renderProgramCard({
      onToggleSelection,
    })

    await user.click(
      screen.getByRole('checkbox', {
        name: /compare/i,
      }),
    )

    expect(onToggleSelection).toHaveBeenCalledTimes(1)
    expect(onToggleSelection).toHaveBeenCalledWith(program.id)
  })

  // CARD-06: Selected program
  it('checks the checkbox when the program is selected', () => {
    renderProgramCard({
      selected: true,
    })

    expect(
      screen.getByRole('checkbox', {
        name: /compare/i,
      }),
    ).toBeChecked()
  })

  // CARD-07: Comparison limit reached
  it('disables an unselected checkbox when the comparison limit is reached', () => {
    renderProgramCard({
      selected: false,
      comparisonDisabled: true,
    })

    expect(
      screen.getByRole('checkbox', {
        name: /compare/i,
      }),
    ).toBeDisabled()
  })

  // CARD-08: Missing language
  it('displays Not specified when the language is missing', () => {
    renderProgramCard({
      program: {
        ...program,
        language: null,
      },
    })

    expect(
      screen.getByText('Not specified'),
    ).toBeInTheDocument()
  })

  // CARD-09: Missing university
  it('displays Unknown university when the university is missing', () => {
    renderProgramCard({
      university: undefined,
    })

    expect(
      screen.getByText('Unknown university'),
    ).toBeInTheDocument()
  })

  // CARD-10: Allow deselection at the comparison limit
  it('allows a selected program to be deselected when the comparison limit is reached', async () => {
    const user = userEvent.setup()
    const onToggleSelection = vi.fn()

    renderProgramCard({
      selected: true,
      comparisonDisabled: true,
      onToggleSelection,
    })

    const checkbox = screen.getByRole('checkbox', {
      name: /compare/i,
    })

    expect(checkbox).toBeEnabled()

    await user.click(checkbox)

    expect(onToggleSelection).toHaveBeenCalledTimes(1)
    expect(onToggleSelection).toHaveBeenCalledWith(program.id)
  })

  // CARD-11: Disabled checkbox interaction
  it('does not call the selection handler when the checkbox is disabled', async () => {
    const user = userEvent.setup()
    const onToggleSelection = vi.fn()

    renderProgramCard({
      selected: false,
      comparisonDisabled: true,
      onToggleSelection,
    })

    await user.click(
      screen.getByRole('checkbox', {
        name: /compare/i,
      }),
    )

    expect(onToggleSelection).not.toHaveBeenCalled()
  })
})