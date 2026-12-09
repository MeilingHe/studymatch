import { describe, it, expect, vi } from 'vitest'

import {
  render,
  screen,
} from '@testing-library/react'

import {
  MemoryRouter,
  Routes,
  Route,
} from 'react-router-dom'

import { http, HttpResponse } from 'msw'

import ProgramDetailPage from './ProgramDetailPage'

import { server } from '../test/mocks/server'

import {
  mockPrograms,
  mockUniversities,
} from '../test/fixtures'


const program = mockPrograms[0]

const university = mockUniversities.find(
  item => item.id === program.university_id,
)


function renderProgramDetailPage(
  id: string | number = program.id,
) {
  return render(
    <MemoryRouter initialEntries={[`/programs/${id}`]}>
      <Routes>
        <Route
          path="/programs/:id"
          element={<ProgramDetailPage />}
        />
      </Routes>
    </MemoryRouter>,
  )
}


async function waitForProgram(
  programName = program.program_name,
) {
  return screen.findByRole('heading', {
    name: programName,
    level: 1,
  })
}


describe('ProgramDetailPage', () => {

  // DETAIL-01: Valid program ID
  it('displays the requested program information', async () => {
    renderProgramDetailPage()

    expect(
      await waitForProgram(),
    ).toBeInTheDocument()

    expect(
      screen.getByText('Master of Science'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('English'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('120 ECTS'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('4 semesters'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('Sommer- und Wintersemester'),
    ).toBeInTheDocument()
  })


  // DETAIL-02: University information
  it('displays the correct university name and short name', async () => {
    renderProgramDetailPage()

    await waitForProgram()

    expect(university).toBeDefined()

    expect(
      await screen.findByText(
        `${university!.name} (${university!.short_name})`,
      ),
    ).toBeInTheDocument()
  })


  // DETAIL-03: Admission information
  it('displays the admission type and application deadline', async () => {
    renderProgramDetailPage()

    await waitForProgram()

    expect(
      screen.getByText('zulassungsfrei'),
    ).toBeInTheDocument()

    expect(
      screen.getByText(
        'Wintersemester: 15. Juli; Sommersemester: 15. Januar',
      ),
    ).toBeInTheDocument()
  })


  // DETAIL-04: Missing application deadline
  it('displays Not available when the application deadline is missing', async () => {
    const programWithoutDeadline = mockPrograms[1]

    renderProgramDetailPage(programWithoutDeadline.id)

    await waitForProgram(
      programWithoutDeadline.program_name,
    )

    expect(
      screen.getByText('Not available'),
    ).toBeInTheDocument()
  })


  // DETAIL-05: Official source link
  it('displays the correct official program link', async () => {
    renderProgramDetailPage()

    await waitForProgram()

    const sourceLink = screen.getByRole('link', {
      name: 'Official program page',
    })

    expect(sourceLink).toHaveAttribute(
      'href',
      program.source_url!,
    )

    expect(sourceLink).toHaveAttribute(
      'target',
      '_blank',
    )

    expect(sourceLink).toHaveAttribute(
      'rel',
      'noopener noreferrer',
    )
  })


  // DETAIL-06: Back navigation
  it('provides a link back to the program list', async () => {
    renderProgramDetailPage()

    await waitForProgram()

    expect(
      screen.getByRole('link', {
        name: 'Back to programs',
      }),
    ).toHaveAttribute('href', '/programs')
  })


  // DETAIL-07: Nonexistent program ID
  it('displays Program not found when the API returns 404', async () => {
    renderProgramDetailPage(99999)

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent('Program not found.')

    expect(
      screen.getByRole('heading', {
        name: 'Unable to display program',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('link', {
        name: 'Back to programs',
      }),
    ).toHaveAttribute('href', '/programs')
  })


  // DETAIL-08: Invalid program IDs
  it.each(['abc', '0', '-1', '1.5'])(
    'displays an invalid ID error for %s',
    async (invalidId) => {
      renderProgramDetailPage(invalidId)

      expect(
        await screen.findByRole('alert'),
      ).toHaveTextContent('Invalid program ID.')
    },
  )


  // DETAIL-09: Backend failure
  it('displays a general error when the API returns 500', async () => {
    server.use(
      http.get('*/programs/:id', () => {
        return new HttpResponse(null, {
          status: 500,
        })
      }),
    )

    renderProgramDetailPage()

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'Something went wrong on the server.',
    )

    expect(
      screen.getByRole('link', {
        name: 'Back to programs',
      }),
    ).toBeInTheDocument()
  })


  // DETAIL-10: Loading state
  it('displays a loading state while retrieving the program', async () => {
    let releaseResponse!: () => void

    const pendingResponse = new Promise<void>(
      resolve => {
        releaseResponse = resolve
      },
    )

    server.use(
      http.get('*/programs/:id', async () => {
        await pendingResponse

        return HttpResponse.json(program)
      }),
    )

    renderProgramDetailPage()

    try {
      expect(
        screen.getByRole('status'),
      ).toBeInTheDocument()

      expect(
        screen.getByRole('heading', {
          name: 'Loading program...',
        }),
      ).toBeInTheDocument()

      expect(
        screen.queryByRole('heading', {
          name: program.program_name,
        }),
      ).not.toBeInTheDocument()
    } finally {
      releaseResponse()
    }

    expect(
      await waitForProgram(),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('status'),
    ).not.toBeInTheDocument()
  })


  // DETAIL-11: Missing credits and admission type
  it('displays fallback values when credits and admission type are missing', async () => {
    const incompleteProgram = mockPrograms[3]

    renderProgramDetailPage(incompleteProgram.id)

    await waitForProgram(
      incompleteProgram.program_name,
    )

    expect(
      screen.getAllByText('Not specified'),
    ).toHaveLength(2)
  })


  // DETAIL-12: Missing official source
  it('displays a fallback when the official source is unavailable', async () => {
    server.use(
      http.get('*/programs/:id', () => {
        return HttpResponse.json({
          ...program,
          source_url: null,
        })
      }),
    )

    renderProgramDetailPage()

    await waitForProgram()

    expect(
      screen.getByText('Official source not available'),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('link', {
        name: 'Official program page',
      }),
    ).not.toBeInTheDocument()
  })


  // DETAIL-13: Unknown university
  it('displays Unknown university when no matching university exists', async () => {
    server.use(
      http.get('*/universities', () => {
        return HttpResponse.json([])
      }),
    )

    renderProgramDetailPage()

    await waitForProgram()

    expect(
      screen.getByText('Unknown university'),
    ).toBeInTheDocument()
  })


  // DETAIL-14: University API failure
  it('still displays the program when the university API fails', async () => {
    server.use(
      http.get('*/universities', () => {
        return new HttpResponse(null, {
          status: 500,
        })
      }),
    )

    renderProgramDetailPage()

    expect(
      await waitForProgram(),
    ).toBeInTheDocument()

    expect(
      screen.getByText('120 ECTS'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('Unknown university'),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('alert'),
    ).not.toBeInTheDocument()
  })


  // DETAIL-15: Invalid ID does not request program details
  it('does not request program details when the ID is invalid', async () => {
    const receivedRequest = vi.fn()

    server.use(
      http.get('*/programs/:id', () => {
        receivedRequest()

        return HttpResponse.json(program)
      }),
    )

    renderProgramDetailPage('abc')

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent('Invalid program ID.')

    expect(receivedRequest).not.toHaveBeenCalled()
  })
})