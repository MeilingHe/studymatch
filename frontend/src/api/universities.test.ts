import { describe, it, expect, vi, afterEach } from 'vitest'

import { getUniversities } from './universities'
import { mockUniversities } from '../test/fixtures'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('getUniversities', () => {

  // API-11: Get all universities
  it('returns universities when the request succeeds', async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockUniversities), {
        status: 200,
        headers: {
          'Content-Type': 'application/json',
        },
      }),
    )

    vi.stubGlobal('fetch', mockFetch)

    const result = await getUniversities()

    expect(result).toEqual(mockUniversities)
    expect(mockFetch).toHaveBeenCalledTimes(1)

    const requestUrl = mockFetch.mock.calls[0][0]
    const url = new URL(requestUrl, 'http://localhost')

    expect(url.pathname).toContain('/universities')
  })
})