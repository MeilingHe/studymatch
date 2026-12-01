import { test, expect } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  await page.goto('/programs')

  await expect(
    page.getByRole('article').first(),
  ).toBeVisible()
})


// E2E-SEARCH-01: Search programs
test('user can search for programs', async ({ page }) => {
  await page.getByRole('textbox', {
    name: 'Search',
  }).fill('data')

  await page.getByRole('button', {
    name: 'Search',
    exact: true,
  }).click()

  await expect(
    page.getByRole('heading', {
      name: 'Computational and Data Science',
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Computer Engineering',
      exact: true,
    }),
  ).toHaveCount(0)

  const programNames = page
    .getByRole('article')
    .getByRole('heading')

  await expect(programNames.first()).toBeVisible()

  const names = await programNames.allTextContents()

  for (const name of names) {
    expect(name.toLowerCase()).toContain('data')
  }
})


// E2E-SEARCH-02: University filter
test('user can filter programs by university', async ({ page }) => {
  await page.getByRole('combobox', {
    name: 'University',
  }).selectOption('KIT')

  await expect(
    page.getByText('2 programs found', {
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Computational and Data Science',
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Informatik',
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Computer Engineering',
      exact: true,
    }),
  ).toHaveCount(0)
})


// E2E-SEARCH-03: Language filter
test('user can filter programs by language', async ({ page }) => {
  await page.getByRole('combobox', {
    name: 'Language',
  }).selectOption('English')

  await expect(
    page.getByRole('heading', {
      name: 'Computational and Data Science',
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Computer Engineering',
      exact: true,
    }),
  ).toHaveCount(0)

  await expect(
    page.getByRole('article').first(),
  ).toBeVisible()
})


// E2E-SEARCH-04: Sorting
test('user can sort programs in descending order', async ({ page }) => {
  const responsePromise = page.waitForResponse(response => {
    const url = new URL(response.url())

    return (
      url.pathname.endsWith('/programs') &&
      url.searchParams.get('sort_order') === 'desc' &&
      response.ok()
    )
  })

  await page.getByRole('combobox', {
    name: 'Sort order',
  }).selectOption('desc')

  await responsePromise

  await expect(
    page.getByRole('article').first().getByRole('heading'),
  ).toHaveText('Technische Informatik')

  await expect(
    page.getByRole('article').last().getByRole('heading'),
  ).toHaveText('Computational and Data Science')
})


// E2E-SEARCH-05: Reset filters
test('user can reset the filters', async ({ page }) => {
  const cards = page.getByRole('article')
  const initialCount = await cards.count()

  const searchInput = page.getByRole('textbox', {
    name: 'Search',
  })

  await searchInput.fill('data')

  await page.getByRole('button', {
    name: 'Search',
    exact: true,
  }).click()

  await expect(
    page.getByRole('heading', {
      name: 'Computer Engineering',
      exact: true,
    }),
  ).toHaveCount(0)

  await page.getByRole('button', {
    name: 'Reset filters',
    exact: true,
  }).click()

  await expect(searchInput).toHaveValue('')

  await expect(
    page.getByRole('combobox', {
      name: 'University',
    }),
  ).toHaveValue('')

  await expect(
    page.getByRole('combobox', {
      name: 'Language',
    }),
  ).toHaveValue('')

  await expect(
    page.getByRole('combobox', {
      name: 'Sort order',
    }),
  ).toHaveValue('asc')

  await expect(cards).toHaveCount(initialCount)
})