import type { University } from '../types/university'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export async function getUniversities(): Promise<University[]> {
  const response = await fetch(`${API_BASE_URL}/universities`)

  if (!response.ok) {
    throw new Error('Failed to fetch universities')
  }

  return response.json()
}