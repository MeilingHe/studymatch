import { test, expect } from '@playwright/test'


// E2E-DETAIL-01: Open program details
test('user can open program details', async ({ page }) => {
  await page.goto('/programs')

  const firstCard = page.getByRole('article').first()

  await expect(firstCard).toBeVisible()

  const programName = await firstCard
    .getByRole('heading')
    .innerText()

  await firstCard.getByRole('link', {
    name: /view details/i,
  }).click()

  await expect(page).toHaveURL(/\/programs\/\d+$/)

  await expect(
    page.getByRole('heading', {
      name: programName,
      exact: true,
      level: 1,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Program Information',
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Admission & Application',
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('heading', {
      name: 'Source Information',
    }),
  ).toBeVisible()
})


// E2E-DETAIL-02: Official program link
test('program details contain the official source link', async ({ page }) => {
  await page.goto('/programs')

  const programCard = page.getByRole('article').filter({
    has: page.getByRole('heading', {
      name: 'Computational and Data Science',
      exact: true,
    }),
  })

  await expect(programCard).toBeVisible()

  await programCard.getByRole('link', {
    name: /view details/i,
  }).click()

  await expect(page).toHaveURL(/\/programs\/\d+$/)

  await expect(
    page.getByRole('heading', {
      name: 'Computational and Data Science',
      exact: true,
      level: 1,
    }),
  ).toBeVisible()

  const sourceLink = page.getByRole('link', {
    name: 'Official program page',
  })

  await expect(sourceLink).toHaveAttribute(
    'href',
    'https://www.sle.kit.edu/vorstudium/master-computational-data-science.php',
  )

  await expect(sourceLink).toHaveAttribute(
    'target',
    '_blank',
  )
})


// E2E-DETAIL-03: Back navigation
test('user can return to the program list', async ({ page }) => {
  await page.goto('/programs')

  const firstCard = page.getByRole('article').first()

  await expect(firstCard).toBeVisible()

  await firstCard.getByRole('link', {
    name: /view details/i,
  }).click()

  await expect(page).toHaveURL(/\/programs\/\d+$/)

  await page.getByRole('link', {
    name: 'Back to programs',
  }).click()

  await expect(page).toHaveURL(/\/programs$/)

  await expect(
    page.getByRole('article').first(),
  ).toBeVisible()
})


// E2E-DETAIL-04: Nonexistent program
test('user sees an error for a nonexistent program', async ({ page }) => {
  await page.goto('/programs/99999')

  await expect(
    page.getByRole('alert'),
  ).toHaveText('Program not found.')

  await expect(
    page.getByRole('link', {
      name: 'Back to programs',
    }),
  ).toBeVisible()
})