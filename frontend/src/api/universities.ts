import { env } from '../config/env'

import {
  getApiErrorMessage,
  fetchWithNetworkError,
} from '../utils/errors'

import type { University } from '../types/university'

const API_BASE_URL = env.apiBaseUrl

export async function getUniversities(): Promise<University[]> {
  const response = await fetchWithNetworkError(
    `${API_BASE_URL}/universities`,
  )

  if (!response.ok) {
    throw new Error(
      getApiErrorMessage(response.status),
    )
  }

  return response.json()
}