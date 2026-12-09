import { describe, it, expect, vi } from 'vitest'

import {
  render,
  screen,
  within,
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'

import {
  MemoryRouter,
  useLocation,
} from 'react-router-dom'

import { http, HttpResponse } from 'msw'

import ProgramListPage from './ProgramListPage'

import { server } from '../test/mocks/server'
import { mockPrograms } from '../test/fixtures'


function renderProgramListPage() {
  return render(
    <MemoryRouter initialEntries={['/programs']}>
      <ProgramListPage />
    </MemoryRouter>,
  )
}


async function waitForPrograms() {
  await screen.findByText(
    `${mockPrograms.length} programs found`,
  )
}


function getCompareCheckbox(programName: string) {
  const heading = screen.getByRole('heading', {
    name: programName,
  })

  const card = heading.closest('article')

  if (!card) {
    throw new Error('Program card not found')
  }

  return within(card).getByRole('checkbox', {
    name: 'Compare',
  })
}


describe('ProgramListPage', () => {

  // LIST-01: Successful API response
  it('loads and displays all programs', async () => {
    renderProgramListPage()

    await waitForPrograms()

    for (const program of mockPrograms) {
      expect(
        screen.getByRole('heading', {
          name: program.program_name,
        }),
      ).toBeInTheDocument()
    }

    expect(
      screen.getAllByRole('article'),
    ).toHaveLength(mockPrograms.length)

    expect(
      screen.queryByRole('status'),
    ).not.toBeInTheDocument()
  })


  // LIST-02: Loading state
  it('displays a loading state while programs are being retrieved', async () => {
    let releaseResponse!: () => void

    const pendingResponse = new Promise<void>(resolve => {
      releaseResponse = resolve
    })

    server.use(
      http.get('*/programs', async () => {
        await pendingResponse

        return HttpResponse.json(mockPrograms)
      }),
    )

    renderProgramListPage()

    try {
      expect(
        screen.getByRole('status'),
      ).toBeInTheDocument()

      expect(
        screen.getByRole('heading', {
          name: 'Loading programs...',
        }),
      ).toBeInTheDocument()

      expect(
        screen.queryByRole('article'),
      ).not.toBeInTheDocument()
    } finally {
      releaseResponse()
    }

    await waitForPrograms()

    expect(
      screen.queryByRole('status'),
    ).not.toBeInTheDocument()
  })


  // LIST-03: Empty API response
  it('displays an empty state when no programs match', async () => {
    server.use(
      http.get('*/programs', () => {
        return HttpResponse.json([])
      }),
    )

    renderProgramListPage()

    expect(
      await screen.findByRole('heading', {
        name: 'No matching programs',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByText('0 programs found'),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('article'),
    ).not.toBeInTheDocument()
  })


  // LIST-04: Server error
  it('displays an error state when the API fails', async () => {
    server.use(
      http.get('*/programs', () => {
        return new HttpResponse(null, {
          status: 500,
        })
      }),
    )

    renderProgramListPage()

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'Something went wrong on the server.',
    )

    expect(
      screen.getByRole('button', {
        name: 'Try again',
      }),
    ).toBeInTheDocument()
  })


  // LIST-05: Retry after failure
  it('loads programs successfully after clicking Try again', async () => {
    const user = userEvent.setup()

    server.use(
      http.get('*/programs', () => {
        return new HttpResponse(null, {
          status: 500,
        })
      }),
    )

    renderProgramListPage()

    const retryButton = await screen.findByRole('button', {
      name: 'Try again',
    })

    // Restore the original successful MSW handlers
    server.resetHandlers()

    await user.click(retryButton)

    await waitForPrograms()

    expect(
      screen.queryByRole('alert'),
    ).not.toBeInTheDocument()

    expect(
      screen.getAllByRole('article'),
    ).toHaveLength(mockPrograms.length)
  })


  // LIST-06: Search submitted
  it('sends the search query and displays matching programs', async () => {
    const user = userEvent.setup()
    const receivedSearch = vi.fn()

    server.use(
      http.get('*/programs', ({ request }) => {
        const url = new URL(request.url)
        const search = url.searchParams.get('search') ?? ''

        receivedSearch(search)

        const programs = mockPrograms.filter(program =>
          program.program_name
            .toLowerCase()
            .includes(search.toLowerCase()),
        )

        return HttpResponse.json(programs)
      }),
    )

    renderProgramListPage()

    await waitForPrograms()

    await user.type(
      screen.getByRole('textbox', {
        name: 'Search',
      }),
      'data',
    )

    // Typing alone should not apply the search
    expect(
      screen.getAllByRole('article'),
    ).toHaveLength(mockPrograms.length)

    expect(receivedSearch).not.toHaveBeenCalledWith('data')

    await user.click(
      screen.getByRole('button', {
        name: 'Search',
      }),
    )

    expect(
      await screen.findByText('1 programs found'),
    ).toBeInTheDocument()

    expect(receivedSearch).toHaveBeenLastCalledWith('data')

    expect(
      screen.getByRole('heading', {
        name: 'Computational and Data Science',
      }),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('heading', {
        name: 'Computer Engineering',
      }),
    ).not.toBeInTheDocument()
  })


  // LIST-07: University filter
  it('updates the results when the university filter changes', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'University',
      }),
      'KIT',
    )

    expect(
      await screen.findByText('2 programs found'),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('heading', {
        name: 'Computational and Data Science',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('heading', {
        name: 'Informatik',
      }),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('heading', {
        name: 'Computer Engineering',
      }),
    ).not.toBeInTheDocument()
  })


  // LIST-08: Reset filters
  it('restores the default results when filters are reset', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    const searchInput = screen.getByRole('textbox', {
      name: 'Search',
    })

    await user.type(searchInput, 'data')

    await user.click(
      screen.getByRole('button', {
        name: 'Search',
      }),
    )

    await screen.findByText('1 programs found')

    await user.click(
      screen.getByRole('button', {
        name: 'Reset filters',
      }),
    )

    await waitForPrograms()

    expect(searchInput).toHaveValue('')

    expect(
      screen.getByRole('combobox', {
        name: 'University',
      }),
    ).toHaveValue('')

    expect(
      screen.getByRole('combobox', {
        name: 'Language',
      }),
    ).toHaveValue('')

    expect(
      screen.getByRole('combobox', {
        name: 'Sort order',
      }),
    ).toHaveValue('asc')

    expect(
      screen.getAllByRole('article'),
    ).toHaveLength(mockPrograms.length)
  })


  // LIST-09: Select one program
  it('keeps the Compare button disabled when one program is selected', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    const checkbox = getCompareCheckbox(
      mockPrograms[0].program_name,
    )

    await user.click(checkbox)

    expect(checkbox).toBeChecked()

    expect(
      screen.getByText('1 of 3 programs selected'),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('button', {
        name: 'Compare (1)',
      }),
    ).toBeDisabled()
  })


  // LIST-10: Select two programs
  it('enables the Compare button when two programs are selected', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    await user.click(
      getCompareCheckbox(mockPrograms[0].program_name),
    )

    await user.click(
      getCompareCheckbox(mockPrograms[1].program_name),
    )

    expect(
      screen.getByText('2 of 3 programs selected'),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('button', {
        name: 'Compare (2)',
      }),
    ).toBeEnabled()
  })


  // LIST-11: Maximum comparison limit
  it('prevents a fourth selection when three programs are selected', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    const selectedPrograms = mockPrograms.slice(0, 3)

    for (const program of selectedPrograms) {
      await user.click(
        getCompareCheckbox(program.program_name),
      )
    }

    expect(
      screen.getByText('3 of 3 programs selected'),
    ).toBeInTheDocument()

    const fourthCheckbox = getCompareCheckbox(
      mockPrograms[3].program_name,
    )

    expect(fourthCheckbox).toBeDisabled()
    expect(fourthCheckbox).not.toBeChecked()

    await user.click(fourthCheckbox)

    expect(
      screen.getByText('3 of 3 programs selected'),
    ).toBeInTheDocument()

    // Deselect one program
    await user.click(
      getCompareCheckbox(mockPrograms[0].program_name),
    )

    expect(fourthCheckbox).toBeEnabled()

    expect(
      screen.getByText('2 of 3 programs selected'),
    ).toBeInTheDocument()
  })


  // LIST-12: Clear selection
  it('clears all selected programs', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    await user.click(
      getCompareCheckbox(mockPrograms[0].program_name),
    )

    await user.click(
      getCompareCheckbox(mockPrograms[1].program_name),
    )

    await user.click(
      screen.getByRole('button', {
        name: 'Clear',
      }),
    )

    expect(
      screen.getByText('0 of 3 programs selected'),
    ).toBeInTheDocument()

    for (const checkbox of screen.getAllByRole('checkbox')) {
      expect(checkbox).not.toBeChecked()
      expect(checkbox).toBeEnabled()
    }

    expect(
      screen.getByRole('button', {
        name: 'Compare (0)',
      }),
    ).toBeDisabled()

    expect(
      screen.getByRole('button', {
        name: 'Clear',
      }),
    ).toBeDisabled()
  })


  // LIST-13: Language filter
  it('updates the results when the language filter changes', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'Language',
      }),
      'English',
    )

    expect(
      await screen.findByText('1 programs found'),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('heading', {
        name: 'Computational and Data Science',
      }),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('heading', {
        name: 'Computer Engineering',
      }),
    ).not.toBeInTheDocument()
  })


  // LIST-14: Sorting
  it('displays programs in descending order when sorting changes', async () => {
    const user = userEvent.setup()

    renderProgramListPage()

    await waitForPrograms()

    await user.selectOptions(
      screen.getByRole('combobox', {
        name: 'Sort order',
      }),
      'desc',
    )

    await waitForPrograms()

    const cards = screen.getAllByRole('article')

    const displayedNames = cards.map(card =>
      within(card).getByRole('heading').textContent,
    )

    expect(displayedNames).toEqual([
      'Software Engineering',
      'Informatik',
      'Computer Engineering',
      'Computational and Data Science',
    ])
  })


  // LIST-15: Comparison navigation
  it('navigates to the comparison page with the selected IDs', async () => {
    const user = userEvent.setup()

    function LocationDisplay() {
      const location = useLocation()

      return (
        <div data-testid="current-location">
          {location.pathname}{location.search}
        </div>
      )
    }

    render(
      <MemoryRouter initialEntries={['/programs']}>
        <ProgramListPage />
        <LocationDisplay />
      </MemoryRouter>,
    )

    await waitForPrograms()

    await user.click(
      getCompareCheckbox(mockPrograms[0].program_name),
    )

    await user.click(
      getCompareCheckbox(mockPrograms[1].program_name),
    )

    await user.click(
      screen.getByRole('button', {
        name: 'Compare (2)',
      }),
    )

    const expectedIds = mockPrograms
      .slice(0, 2)
      .map(program => program.id)
      .join(',')

    expect(
      screen.getByTestId('current-location'),
    ).toHaveTextContent(`/compare?ids=${expectedIds}`)
  })


  // LIST-16: Service unavailable
  it('displays a service unavailable message when the API returns 503', async () => {
    server.use(
      http.get('*/programs', () => {
        return HttpResponse.json(
          { detail: 'Database temporarily unavailable' },
          { status: 503 },
        )
      }),
    )

    renderProgramListPage()

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'The service is temporarily unavailable.',
    )

    expect(
      screen.getByRole('button', {
        name: 'Try again',
      }),
    ).toBeInTheDocument()
  })


  // LIST-17: Network connection failure
  it('displays a connection error when the network fails', async () => {
    server.use(
      http.get('*/programs', () => {
        return HttpResponse.error()
      }),
    )

    renderProgramListPage()

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'Unable to connect to the server. Please try again.',
    )

    expect(
      screen.getByRole('button', {
        name: 'Try again',
      }),
    ).toBeInTheDocument()
  })
})
