import { http, HttpResponse } from 'msw'

import {
  mockPrograms,
  mockUniversities,
} from '../fixtures'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  'http://localhost:8000/api/v1'

export const handlers = [

  // GET all programs
  http.get(`${API_BASE_URL}/programs`, ({ request }) => {
    const url = new URL(request.url)

    const search = url.searchParams.get('search') ?? ''
    const university = url.searchParams.get('university') ?? ''
    const language = url.searchParams.get('language') ?? ''
    const sortOrder = url.searchParams.get('sort_order') ?? 'asc'

    let programs = [...mockPrograms]

    // Search filter
    if (search) {
      programs = programs.filter(program =>
        program.program_name
          .toLowerCase()
          .includes(search.toLowerCase()),
      )
    }

    // University filter
    if (university) {
      const matchedUniversity = mockUniversities.find(
        item => item.short_name === university,
      )

      programs = programs.filter(
        program => program.university_id === matchedUniversity?.id,
      )
    }

    // Language filter
    if (language) {
      programs = programs.filter(
        program => program.language === language,
      )
    }

    // Sorting
    programs.sort((a, b) => {
      const comparison = a.program_name.localeCompare(b.program_name)

      return sortOrder === 'desc'
        ? -comparison
        : comparison
    })

    return HttpResponse.json(programs)
  }),

  // GET all universities
  http.get(`${API_BASE_URL}/universities`, () => {
    return HttpResponse.json(mockUniversities)
  }),

  // GET programs for comparison
  http.get(`${API_BASE_URL}/programs/compare`, ({ request }) => {
    const url = new URL(request.url)

    const ids = url.searchParams
      .getAll('ids')
      .map(Number)

    const programs = mockPrograms.filter(
      program => ids.includes(program.id),
    )

    return HttpResponse.json({
      programs,
    })
  }),

  // GET individual program
  http.get(`${API_BASE_URL}/programs/:id`, ({ params }) => {
    const program = mockPrograms.find(
      program => program.id === Number(params.id),
    )

    if (!program) {
      return new HttpResponse(null, {
        status: 404,
      })
    }

    return HttpResponse.json(program)
  }),
]