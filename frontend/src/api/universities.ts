import {
  getApiErrorMessage,
  fetchWithNetworkError,
} from '../utils/errors'

import type { University } from '../types/university'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  'http://localhost:8000/api/v1'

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