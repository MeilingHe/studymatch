import { describe, it, expect, vi, afterEach } from 'vitest'

import { getPrograms, getProgram, comparePrograms } from './programs'
import { mockPrograms } from '../test/fixtures'

afterEach(() => {
  vi.unstubAllGlobals()
})

function mockJsonResponse(data: unknown, status = 200) {
  const mockFetch = vi.fn().mockResolvedValue(
    new Response(JSON.stringify(data), {
      status,
      headers: {
        'Content-Type': 'application/json',
      },
    }),
  )

  vi.stubGlobal('fetch', mockFetch)

  return mockFetch
}

describe('getPrograms', () => {

  // API-01: Get all programs
  it('returns programs when the request succeeds', async () => {
    const mockFetch = mockJsonResponse(mockPrograms)

    const result = await getPrograms()

    expect(result).toEqual(mockPrograms)
    expect(mockFetch).toHaveBeenCalledTimes(1)
  })

  // API-02: Search query
  it('includes the search query parameter', async () => {
    const mockFetch = mockJsonResponse(mockPrograms)

    await getPrograms({
      search: 'data',
    })

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.searchParams.get('search')).toBe('data')
  })

  // API-03: Multiple filters
  it('includes multiple filter parameters', async () => {
    const mockFetch = mockJsonResponse(mockPrograms)

    await getPrograms({
      search: 'data',
      language: 'English',
      degree: 'Master of Science',
    })

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.searchParams.get('search')).toBe('data')
    expect(url.searchParams.get('language')).toBe('English')
    expect(url.searchParams.get('degree')).toBe('Master of Science')
  })

  // API-04: Sorting
  it('includes the sort_order parameter', async () => {
    const mockFetch = mockJsonResponse(mockPrograms)

    await getPrograms({
      sort_order: 'desc',
    })

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.searchParams.get('sort_order')).toBe('desc')
  })

  // API-05: Empty filter values
  it('omits empty filter values', async () => {
    const mockFetch = mockJsonResponse(mockPrograms)

    await getPrograms({
      search: '',
      language: '',
    })

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.searchParams.has('search')).toBe(false)
    expect(url.searchParams.has('language')).toBe(false)
  })

  // API-06: Server error
  it('throws an error when the server returns 500', async () => {
    mockJsonResponse(null, 500)

    await expect(getPrograms()).rejects.toThrow()
  })

  // API-07: Network failure
  it('throws an error when the network request fails', async () => {
    const mockFetch = vi.fn().mockRejectedValue(
      new Error('Network error'),
    )

    vi.stubGlobal('fetch', mockFetch)

    await expect(getPrograms()).rejects.toThrow()
  })
})

describe('getProgram', () => {

  // API-08: Get program by ID
  it('returns the requested program', async () => {
    const program = mockPrograms[0]
    const mockFetch = mockJsonResponse(program)

    const result = await getProgram(program.id)

    expect(result).toEqual(program)

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.pathname).toContain(`/programs/${program.id}`)
  })

  // API-09: Program not found
  it('throws NOT_FOUND when the program does not exist', async () => {
    mockJsonResponse(null, 404)

    await expect(getProgram(99999)).rejects.toThrow('NOT_FOUND')
  })
})

describe('comparePrograms', () => {

  // API-10: Compare programs
  it('sends the correct program IDs', async () => {
    const selectedPrograms = mockPrograms.slice(0, 3)
    const ids = selectedPrograms.map(program => program.id)

    const mockFetch = mockJsonResponse({
      programs: selectedPrograms,
    })

    const result = await comparePrograms(ids)

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.pathname).toContain('/programs/compare')
    expect(url.searchParams.getAll('ids')).toEqual(ids.map(String))
    expect(result).toEqual(selectedPrograms)
  })
})