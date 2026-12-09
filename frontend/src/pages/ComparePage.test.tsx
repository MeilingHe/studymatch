import { describe, it, expect, vi } from 'vitest'

import {
  render,
  screen,
  within,
} from '@testing-library/react'

import { MemoryRouter } from 'react-router-dom'
import { http, HttpResponse } from 'msw'

import ComparePage from './ComparePage'

import { server } from '../test/mocks/server'

import {
  mockPrograms,
  mockUniversities,
} from '../test/fixtures'


function renderComparePage(
  path = '/compare?ids=8,9',
) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <ComparePage />
    </MemoryRouter>,
  )
}


async function waitForComparison() {
  return screen.findByRole('table')
}


function getComparisonRow(attribute: string) {
  const rowHeader = screen.getByRole('rowheader', {
    name: attribute,
  })

  const row = rowHeader.closest('tr')

  if (!row) {
    throw new Error('Comparison row not found')
  }

  return within(row)
}


describe('ComparePage', () => {

  // COMPARE-01: No selection
  it('displays a validation message when no programs are selected', () => {
    renderComparePage('/compare')

    expect(
      screen.getByRole('heading', {
        name: 'Not enough programs selected',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByText(
        'Please select at least two programs to compare.',
      ),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('table'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-02: Below minimum
  it('rejects a selection containing only one program', () => {
    renderComparePage('/compare?ids=8')

    expect(
      screen.getByRole('heading', {
        name: 'Not enough programs selected',
      }),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('table'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-03: Valid minimum
  it('displays a comparison table for two programs', async () => {
    renderComparePage('/compare?ids=8,9')

    const table = await waitForComparison()

    expect(table).toBeInTheDocument()

    expect(
      within(table).getByRole('columnheader', {
        name: 'Computational and Data Science',
      }),
    ).toBeInTheDocument()

    expect(
      within(table).getByRole('columnheader', {
        name: 'Computer Engineering',
      }),
    ).toBeInTheDocument()

    expect(
      within(table).getAllByRole('columnheader'),
    ).toHaveLength(3)

    expect(
      screen.getByText(
        'Compare your 2 selected programs side by side.',
      ),
    ).toBeInTheDocument()
  })


  // COMPARE-04: Valid maximum
  it('displays a comparison table for three programs', async () => {
    renderComparePage('/compare?ids=8,9,7')

    const table = await waitForComparison()

    for (const program of mockPrograms.slice(0, 3)) {
      expect(
        within(table).getByRole('columnheader', {
          name: program.program_name,
        }),
      ).toBeInTheDocument()
    }

    expect(
      within(table).getAllByRole('columnheader'),
    ).toHaveLength(4)

    expect(
      screen.getByText(
        'Compare your 3 selected programs side by side.',
      ),
    ).toBeInTheDocument()
  })


  // COMPARE-05: Above maximum
  it('rejects a selection containing four programs', () => {
    renderComparePage('/compare?ids=8,9,7,17')

    expect(
      screen.getByRole('heading', {
        name: 'Too many programs selected',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByText(
        'You can compare up to three programs at a time.',
      ),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('table'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-06: Missing program
  it('displays a missing-program message when a program does not exist', async () => {
    renderComparePage('/compare?ids=8,99999')

    expect(
      await screen.findByRole('heading', {
        name: 'Selected programs not found',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByText(
        'One or more selected programs could not be found.',
      ),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('table'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-07: Duplicate IDs below minimum
  it('removes duplicate IDs and rejects insufficient selections', () => {
    renderComparePage('/compare?ids=8,8')

    expect(
      screen.getByRole('heading', {
        name: 'Not enough programs selected',
      }),
    ).toBeInTheDocument()
  })


  // COMPARE-08: Duplicate IDs with valid selection
  it('compares two unique programs when duplicate IDs are provided', async () => {
    renderComparePage('/compare?ids=8,8,9')

    const table = await waitForComparison()

    expect(
      within(table).getAllByRole('columnheader'),
    ).toHaveLength(3)

    expect(
      screen.getByText(
        'Compare your 2 selected programs side by side.',
      ),
    ).toBeInTheDocument()
  })


  // COMPARE-09: Invalid IDs
  it.each([
    '8,abc',
    '8,0',
    '8,-1',
    '8,1.5',
  ])(
    'rejects insufficient valid program IDs for %s',
    (ids) => {
      renderComparePage(`/compare?ids=${ids}`)

      expect(
        screen.getByRole('heading', {
          name: 'Not enough programs selected',
        }),
      ).toBeInTheDocument()
    },
  )


  // COMPARE-10: Invalid ID ignored
  it('ignores invalid IDs when two valid programs remain', async () => {
    renderComparePage('/compare?ids=8,9,abc')

    const table = await waitForComparison()

    expect(
      within(table).getAllByRole('columnheader'),
    ).toHaveLength(3)

    expect(
      screen.getByText(
        'Compare your 2 selected programs side by side.',
      ),
    ).toBeInTheDocument()
  })


  // COMPARE-11: Backend failure
  it('displays an error when the comparison API returns 500', async () => {
    server.use(
      http.get('*/programs/compare', () => {
        return new HttpResponse(null, {
          status: 500,
        })
      }),
    )

    renderComparePage()

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'Something went wrong on the server.',
    )

    expect(
      screen.getByRole('heading', {
        name: 'Could not load comparison',
      }),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('table'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-12: Loading state
  it('displays a loading state while retrieving comparison data', async () => {
    let releaseResponse!: () => void

    const pendingResponse = new Promise<void>(
      resolve => {
        releaseResponse = resolve
      },
    )

    server.use(
      http.get('*/programs/compare', async () => {
        await pendingResponse

        return HttpResponse.json({
          programs: mockPrograms.slice(0, 2),
        })
      }),
    )

    renderComparePage()

    try {
      expect(
        screen.getByRole('status'),
      ).toBeInTheDocument()

      expect(
        screen.getByRole('heading', {
          name: 'Loading comparison...',
        }),
      ).toBeInTheDocument()

      expect(
        screen.queryByRole('table'),
      ).not.toBeInTheDocument()
    } finally {
      releaseResponse()
    }

    expect(
      await waitForComparison(),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('status'),
    ).not.toBeInTheDocument()
  })


  // COMPARE-13: Comparison table values
  it('displays the correct program information in comparison rows', async () => {
    renderComparePage()

    await waitForComparison()

    const degreeCells = getComparisonRow('Degree')
      .getAllByRole('cell')

    expect(degreeCells[0]).toHaveTextContent(
      'Master of Science',
    )

    expect(degreeCells[1]).toHaveTextContent(
      'Master of Science',
    )

    const languageCells = getComparisonRow('Language')
      .getAllByRole('cell')

    expect(languageCells[0]).toHaveTextContent('English')
    expect(languageCells[1]).toHaveTextContent('German')

    const creditCells = getComparisonRow('Credits')
      .getAllByRole('cell')

    expect(creditCells[0]).toHaveTextContent('120 ECTS')
    expect(creditCells[1]).toHaveTextContent('120 ECTS')

    const durationCells = getComparisonRow('Duration')
      .getAllByRole('cell')

    expect(durationCells[0]).toHaveTextContent('4 semesters')
    expect(durationCells[1]).toHaveTextContent('4 semesters')

    const universityCells = getComparisonRow('University')
      .getAllByRole('cell')

    const selectedPrograms = mockPrograms.slice(0, 2)

    selectedPrograms.forEach((program, index) => {
      const university = mockUniversities.find(
        item => item.id === program.university_id,
      )

      expect(university).toBeDefined()

      expect(universityCells[index]).toHaveTextContent(
        `${university!.name} (${university!.short_name})`,
      )
    })

    const semesterCells = getComparisonRow('Start semester')
      .getAllByRole('cell')

    expect(semesterCells[0]).toHaveTextContent(
      'Sommer- und Wintersemester',
    )

    expect(semesterCells[1]).toHaveTextContent(
      'Sommer- und Wintersemester',
    )
  })


  // COMPARE-14: Missing program information
  it('displays fallback values for missing program information', async () => {
    renderComparePage('/compare?ids=8,17')

    await waitForComparison()

    const creditCells = getComparisonRow('Credits')
      .getAllByRole('cell')

    expect(creditCells[0]).toHaveTextContent('120 ECTS')
    expect(creditCells[1]).toHaveTextContent('Not specified')

    const admissionCells = getComparisonRow('Admission type')
      .getAllByRole('cell')

    expect(admissionCells[0]).toHaveTextContent(
      'zulassungsfrei',
    )

    expect(admissionCells[1]).toHaveTextContent(
      'Not specified',
    )
  })


  // COMPARE-15: Missing application deadline
  it('displays Not specified when an application deadline is missing', async () => {
    renderComparePage('/compare?ids=8,9')

    await waitForComparison()

    const deadlineCells = getComparisonRow(
      'Application deadline',
    ).getAllByRole('cell')

    expect(deadlineCells[0]).toHaveTextContent(
      'Wintersemester: 15. Juli; Sommersemester: 15. Januar',
    )

    expect(deadlineCells[1]).toHaveTextContent(
      'Not specified',
    )
  })


  // COMPARE-16: Official source links
  it('displays the correct official website links', async () => {
    renderComparePage()

    await waitForComparison()

    const sourceLinks = getComparisonRow(
      'Official program page',
    ).getAllByRole('link', {
      name: 'Visit official website',
    })

    expect(sourceLinks).toHaveLength(2)

    mockPrograms.slice(0, 2).forEach((program, index) => {
      expect(sourceLinks[index]).toHaveAttribute(
        'href',
        program.source_url!,
      )

      expect(sourceLinks[index]).toHaveAttribute(
        'target',
        '_blank',
      )

      expect(sourceLinks[index]).toHaveAttribute(
        'rel',
        'noopener noreferrer',
      )
    })
  })


  // COMPARE-17: Navigation links
  it('provides correct detail page and back navigation links', async () => {
    renderComparePage()

    await waitForComparison()

    for (const program of mockPrograms.slice(0, 2)) {
      expect(
        screen.getByRole('link', {
          name: `View details for ${program.program_name}`,
        }),
      ).toHaveAttribute(
        'href',
        `/programs/${program.id}`,
      )
    }

    expect(
      screen.getByRole('link', {
        name: 'Back to programs',
      }),
    ).toHaveAttribute('href', '/programs')
  })


  // COMPARE-18: Correct API query parameters
  it('sends only unique valid program IDs to the comparison API', async () => {
    const receivedIds = vi.fn()

    server.use(
      http.get('*/programs/compare', ({ request }) => {
        const url = new URL(request.url)

        const ids = url.searchParams
          .getAll('ids')
          .map(Number)

        receivedIds(ids)

        return HttpResponse.json({
          programs: mockPrograms.filter(
            program => ids.includes(program.id),
          ),
        })
      }),
    )

    renderComparePage('/compare?ids=8,8,9,abc')

    await waitForComparison()

    expect(receivedIds).toHaveBeenCalledTimes(1)

    expect(receivedIds).toHaveBeenCalledWith([8, 9])
  })
})