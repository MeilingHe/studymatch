import { describe, it, expect } from 'vitest'

import { getPrograms, comparePrograms } from '../api/programs'
import { mockPrograms } from './fixtures'

describe('Testing environment', () => {

  it('should run a simple test', () => {
    expect(1 + 1).toBe(2)
  })

  it('intercepts program requests using MSW', async () => {
    const result = await getPrograms()

    expect(result).toEqual(mockPrograms)
  })

  it('intercepts comparison requests using MSW', async () => {
    const selectedPrograms = mockPrograms.slice(0, 3)
    const ids = selectedPrograms.map(program => program.id)

    const result = await comparePrograms(ids)

    expect(result).toEqual(selectedPrograms)
  })
})