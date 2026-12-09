import {
  afterEach,
  describe,
  expect,
  it,
  vi,
} from 'vitest'

import {
  getApiErrorMessage,
  fetchWithNetworkError,
} from './errors'

describe('getApiErrorMessage', () => {
  it('handles invalid requests', () => {
    expect(getApiErrorMessage(400)).toBe(
      'Invalid request.',
    )
  })

  it('handles a missing resource', () => {
    expect(getApiErrorMessage(404)).toBe(
      'The requested resource was not found.',
    )
  })

  it('handles validation errors', () => {
    expect(getApiErrorMessage(422)).toBe(
      'Please check your input and try again.',
    )
  })

  it('handles internal server errors', () => {
    expect(getApiErrorMessage(500)).toBe(
      'Something went wrong on the server.',
    )
  })

  it('handles service unavailability', () => {
    expect(getApiErrorMessage(503)).toBe(
      'The service is temporarily unavailable.',
    )
  })

  it('handles other server errors', () => {
    expect(getApiErrorMessage(502)).toBe(
      'Something went wrong on the server.',
    )
  })

  it('handles other client errors', () => {
    expect(getApiErrorMessage(403)).toBe(
      'Unable to complete the request.',
    )
  })
})

describe('fetchWithNetworkError', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('returns a successful HTTP response', async () => {
    const response = new Response(null, {
      status: 200,
    })

    const mockFetch = vi.fn().mockResolvedValue(response)

    vi.stubGlobal('fetch', mockFetch)

    const result = await fetchWithNetworkError('/test')

    expect(result).toBe(response)
    expect(mockFetch).toHaveBeenCalledWith('/test')
  })

  it('returns an unsuccessful HTTP response without throwing', async () => {
    const response = new Response(null, {
      status: 503,
    })

    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(response),
    )

    const result = await fetchWithNetworkError('/test')

    expect(result.status).toBe(503)
  })

  it('handles network connection failures', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockRejectedValue(
        new TypeError('Failed to fetch'),
      ),
    )

    await expect(
      fetchWithNetworkError('/test'),
    ).rejects.toThrow(
      'Unable to connect to the server. Please try again.',
    )
  })
})