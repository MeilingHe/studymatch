import { describe, it, expect, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import type { ComponentProps } from 'react'

import ProgramFilters from './ProgramFilters'
import { mockUniversities } from '../test/fixtures'

function renderProgramFilters(
  overrides: Partial<ComponentProps<typeof ProgramFilters>> = {},
) {
  const props: ComponentProps<typeof ProgramFilters> = {
    universities: mockUniversities,
    search: '',
    onSearchChange: vi.fn(),
    selectedUniversity: '',
    onUniversityChange: vi.fn(),
    language: '',
    onLanguageChange: vi.fn(),
    sortOrder: 'asc',
    onSortOrderChange: vi.fn(),
    onSearch: vi.fn(),
    onReset: vi.fn(),
    ...overrides,
  }

  return render(<ProgramFilters {...props} />)
}

describe('ProgramFilters', () => {

  // FILTER-01: Render filter controls
  it('displays all filter controls and action buttons', () => {
    renderProgramFilters()

    expect(
      screen.getByRole('textbox', { name: 'Search' }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('combobox', { name: 'University' }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('combobox', { name: 'Language' }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('combobox', { name: 'Sort order' }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('button', { name: 'Search' }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('button', { name: 'Reset filters' }),
    ).toBeInTheDocument()
  })

  // FILTER-02: Render university options
  it('displays all university options', () => {
    renderProgramFilters()

    const universitySelect = screen.getByRole('combobox', {
      name: 'University',
    })

    expect(
      within(universitySelect).getByRole('option', {
        name: 'All universities',
      }),
    ).toBeInTheDocument()

    for (const university of mockUniversities) {
      expect(
        within(universitySelect).getByRole('option', {
          name: university.short_name,
        }),
      ).toHaveValue(university.short_name)
    }

    expect(
      within(universitySelect).getAllByRole('option'),
    ).toHaveLength(mockUniversities.length + 1)
  })

  // FILTER-03: Search input
  it('calls the search change handler when the user types', async () => {
    const user = userEvent.setup()
    const onSearchChange = vi.fn()

    function ControlledFilters() {
      const [search, setSearch] = useState('')

      return (
        <ProgramFilters
          universities={mockUniversities}
          search={search}
          onSearchChange={(value) => {
            setSearch(value)
            onSearchChange(value)
          }}
          selectedUniversity=""
          onUniversityChange={vi.fn()}
          language=""
          onLanguageChange={vi.fn()}
          sortOrder="asc"
          onSortOrderChange={vi.fn()}
          onSearch={vi.fn()}
          onReset={vi.fn()}
        />
      )
    }

    render(<ControlledFilters />)

    const searchInput = screen.getByRole('textbox', {
      name: 'Search',
    })

    await user.type(searchInput, 'data')

    expect(onSearchChange).toHaveBeenLastCalledWith('data')
    expect(searchInput).toHaveValue('data')
  })

  // FILTER-04: Change university
  it('calls the university change handler with the short name', async () => {
    const user = userEvent.setup()
    const onUniversityChange = vi.fn()

    renderProgramFilters({
      onUniversityChange,
    })

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'University',
      }),
      'KIT',
    )

    expect(onUniversityChange).toHaveBeenCalledTimes(1)
    expect(onUniversityChange).toHaveBeenCalledWith('KIT')
  })

  // FILTER-05: Change language
  it('calls the language change handler with the selected language', async () => {
    const user = userEvent.setup()
    const onLanguageChange = vi.fn()

    renderProgramFilters({
      onLanguageChange,
    })

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'Language',
      }),
      'English',
    )

    expect(onLanguageChange).toHaveBeenCalledTimes(1)
    expect(onLanguageChange).toHaveBeenCalledWith('English')
  })

  // FILTER-06: Change sorting
  it('calls the sort order change handler with desc', async () => {
    const user = userEvent.setup()
    const onSortOrderChange = vi.fn()

    renderProgramFilters({
      onSortOrderChange,
    })

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'Sort order',
      }),
      'desc',
    )

    expect(onSortOrderChange).toHaveBeenCalledTimes(1)
    expect(onSortOrderChange).toHaveBeenCalledWith('desc')
  })

  // FILTER-07: Submit search
  it('calls the search handler when the Search button is clicked', async () => {
    const user = userEvent.setup()
    const onSearch = vi.fn()

    renderProgramFilters({
      onSearch,
    })

    await user.click(
      screen.getByRole('button', {
        name: 'Search',
      }),
    )

    expect(onSearch).toHaveBeenCalledTimes(1)
  })

  // FILTER-08: Submit search using Enter
  it('calls the search handler when Enter is pressed', async () => {
    const user = userEvent.setup()
    const onSearch = vi.fn()

    renderProgramFilters({
      search: 'data',
      onSearch,
    })

    await user.click(
      screen.getByRole('textbox', {
        name: 'Search',
      }),
    )

    await user.keyboard('{Enter}')

    expect(onSearch).toHaveBeenCalledTimes(1)
  })

  // FILTER-09: Reset filters
  it('calls the reset handler without submitting the form', async () => {
    const user = userEvent.setup()
    const onReset = vi.fn()
    const onSearch = vi.fn()

    renderProgramFilters({
      onReset,
      onSearch,
    })

    await user.click(
      screen.getByRole('button', {
        name: 'Reset filters',
      }),
    )

    expect(onReset).toHaveBeenCalledTimes(1)
    expect(onSearch).not.toHaveBeenCalled()
  })

  // FILTER-10: Display current filter values
  it('displays the filter values received through props', () => {
    renderProgramFilters({
      search: 'data',
      selectedUniversity: 'KIT',
      language: 'English',
      sortOrder: 'desc',
    })

    expect(
      screen.getByRole('textbox', { name: 'Search' }),
    ).toHaveValue('data')

    expect(
      screen.getByRole('combobox', { name: 'University' }),
    ).toHaveValue('KIT')

    expect(
      screen.getByRole('combobox', { name: 'Language' }),
    ).toHaveValue('English')

    expect(
      screen.getByRole('combobox', { name: 'Sort order' }),
    ).toHaveValue('desc')
  })

  // FILTER-11: Clear university filter
  it('calls the university handler with an empty value when All universities is selected', async () => {
    const user = userEvent.setup()
    const onUniversityChange = vi.fn()

    renderProgramFilters({
      selectedUniversity: 'KIT',
      onUniversityChange,
    })

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'University',
      }),
      '',
    )

    expect(onUniversityChange).toHaveBeenCalledWith('')
  })

  // FILTER-12: Empty university list
  it('displays All universities when no universities are available', () => {
    renderProgramFilters({
      universities: [],
    })

    const universitySelect = screen.getByRole('combobox', {
      name: 'University',
    })

    expect(
      within(universitySelect).getByRole('option', {
        name: 'All universities',
      }),
    ).toBeInTheDocument()

    expect(
      within(universitySelect).getAllByRole('option'),
    ).toHaveLength(1)
  })
})