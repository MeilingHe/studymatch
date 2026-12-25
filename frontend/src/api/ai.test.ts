
import {
  afterEach,
  describe,
  expect,
  it,
  vi,
} from 'vitest'

import { env } from '../config/env'
import { sendAIMessage } from './ai'

import type { AIChatResponse } from '../types/ai'

const AI_CHAT_URL = `${env.apiBaseUrl}/ai/chat`

const MOCK_RESPONSE: AIChatResponse = {
  status: 'answered',
  answer: 'TUM offers an Informatics MSc. [S1]',
  sources: [
    {
      source_id: 'S1',
      program_id: 4,
      university: 'TUM',
      program_name: 'Informatik',
      title: 'Official program information',
      source_url: 'https://example.com/program',
      last_checked: null,
      chunk_id: null,
      similarity: null,
    },
  ],
  tools_used: ['search_programs'],
  tool_trace: [
    {
      name: 'search_programs',
      ok: true,
    },
  ],
}

describe('AI API client', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.useRealTimers()
  })

  it('sends a trimmed question to the AI endpoint', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(MOCK_RESPONSE), {
        status: 200,
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    const result = await sendAIMessage(
      '  Find TUM programs  ',
    )

    expect(fetchMock).toHaveBeenCalledTimes(1)

    expect(fetchMock).toHaveBeenCalledWith(
      AI_CHAT_URL,
      expect.objectContaining({
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: 'Find TUM programs',
        }),
        signal: expect.anything(),
      }),
    )

    expect(result).toEqual(MOCK_RESPONSE)
  })

  it.each([
    [422, 'Please enter a valid question.'],
    [429, 'The AI assistant is busy. Please try again later.'],
    [502, 'The AI service could not complete your request.'],
    [503, 'The AI assistant is temporarily unavailable.'],
    [504, 'The AI service took too long to respond.'],
    [500, 'Something went wrong. Please try again.'],
  ])(
    'handles HTTP %i with a safe error message',
    async (status, message) => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response(null, { status }),
      )

      vi.stubGlobal('fetch', fetchMock)

      await expect(
        sendAIMessage('Find TUM programs'),
      ).rejects.toThrow(message)

      expect(fetchMock).toHaveBeenCalledTimes(1)
    },
  )

  it('handles network errors', async () => {
    const originalError = new TypeError('Failed to fetch')

    vi.stubGlobal(
      'fetch',
      vi.fn().mockRejectedValue(originalError),
    )

    await expect(
      sendAIMessage('Find TUM programs'),
    ).rejects.toMatchObject({
      message: 'Unable to connect to the AI assistant.',
      cause: originalError,
    })
  })

  it('aborts the request after the configured timeout', async () => {
    vi.useFakeTimers()

    const fetchMock = vi.fn<typeof fetch>()

    fetchMock.mockImplementation((_input, init) => {
      return new Promise<Response>((_resolve, reject) => {
        init?.signal?.addEventListener(
          'abort',
          () => {
            reject(
              new DOMException('Aborted', 'AbortError'),
            )
          },
          { once: true },
        )
      })
    })

    vi.stubGlobal('fetch', fetchMock)

    const request = sendAIMessage('Find TUM programs')

    const assertion = expect(request).rejects.toThrow(
      'The request timed out. Please try again later.',
    )

    await vi.advanceTimersByTimeAsync(180_000)

    await assertion

    expect(fetchMock).toHaveBeenCalledTimes(1)
  })
})
