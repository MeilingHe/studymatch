import {
  getApiErrorMessage,
  fetchWithNetworkError,
} from '../utils/errors'

import type { Program } from '../types/program'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  'http://localhost:8000/api/v1'

export interface ProgramQueryParams {
  search?: string
  university?: string
  degree?: string
  language?: string
  credits?: number
  start_semester?: string
  admission_type?: string
  sort_order?: 'asc' | 'desc'
  limit?: number
  offset?: number
}

export async function getPrograms(
  params: ProgramQueryParams = {},
): Promise<Program[]> {
  const query = new URLSearchParams()

  if (params.search) {
    query.set('search', params.search)
  }

  if (params.university) {
    query.set('university', params.university)
  }

  if (params.degree) {
    query.set('degree', params.degree)
  }

  if (params.language) {
    query.set('language', params.language)
  }

  if (params.credits !== undefined) {
    query.set('credits', String(params.credits))
  }

  if (params.start_semester) {
    query.set('start_semester', params.start_semester)
  }

  if (params.admission_type) {
    query.set('admission_type', params.admission_type)
  }

  if (params.sort_order) {
    query.set('sort_order', params.sort_order)
  }

  if (params.limit !== undefined) {
    query.set('limit', String(params.limit))
  }

  if (params.offset !== undefined) {
    query.set('offset', String(params.offset))
  }

  const queryString = query.toString()

  const url = queryString
    ? `${API_BASE_URL}/programs?${queryString}`
    : `${API_BASE_URL}/programs`

  const response = await fetchWithNetworkError(url)

  if (!response.ok) {
    throw new Error(
      getApiErrorMessage(response.status),
    )
  }

  return response.json()
}

export async function getProgram(
  id: number,
): Promise<Program> {
  const response = await fetchWithNetworkError(
    `${API_BASE_URL}/programs/${id}`,
  )

  if (response.status === 404) {
    throw new Error('NOT_FOUND')
  }

  if (!response.ok) {
    throw new Error(
      getApiErrorMessage(response.status),
    )
  }

  return response.json()
}

export async function comparePrograms(
  ids: number[],
): Promise<Program[]> {
  const params = new URLSearchParams()

  ids.forEach((id) => {
    params.append('ids', String(id))
  })

  const response = await fetchWithNetworkError(
    `${API_BASE_URL}/programs/compare?${params.toString()}`,
  )

  if (!response.ok) {
    throw new Error(
      getApiErrorMessage(response.status),
    )
  }

  const data: { programs: Program[] } =
    await response.json()

  return data.programs
}