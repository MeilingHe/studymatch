
import { env } from '../config/env'

import type {
  AIChatRequest,
  AIChatResponse,
} from '../types/ai'

const AI_CHAT_URL = `${env.apiBaseUrl}/ai/chat`

const REQUEST_TIMEOUT_MS = 180_000

function getAIErrorMessage(status: number): string {
  switch (status) {
    case 422:
      return 'Please enter a valid question.'

    case 429:
      return 'The AI assistant is busy. Please try again later.'

    case 502:
      return 'The AI service could not complete your request.'

    case 503:
      return 'The AI assistant is temporarily unavailable.'

    case 504:
      return 'The AI service took too long to respond.'

    default:
      return 'Something went wrong. Please try again.'
  }
}

export async function sendAIMessage(
  message: string,
): Promise<AIChatResponse> {
  const request: AIChatRequest = {
    message: message.trim(),
  }

  const controller = new AbortController()

  const timeout = setTimeout(
    () => controller.abort(),
    REQUEST_TIMEOUT_MS,
  )

  try {
    const response = await fetch(AI_CHAT_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
      signal: controller.signal,
    })

    if (!response.ok) {
      throw new Error(
        getAIErrorMessage(response.status),
      )
    }

    return (await response.json()) as AIChatResponse
  } catch (error) {
    if (controller.signal.aborted) {
      throw new Error(
        'The request timed out. Please try again later.',
        { cause: error },
      )
    }

    if (error instanceof TypeError) {
      throw new Error(
        'Unable to connect to the AI assistant.',
        { cause: error },
      )
    }

    throw error
  } finally {
    clearTimeout(timeout)
  }
}
