import { test, expect } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  await page.goto('/programs')

  await expect(
    page.getByRole('article').first(),
  ).toBeVisible()
})


// E2E-COMPARE-01: Compare two programs
test('user can compare two programs', async ({ page }) => {
  const cards = page.getByRole('article')

  const firstProgramName = await cards.nth(0)
    .getByRole('heading')
    .innerText()

  const secondProgramName = await cards.nth(1)
    .getByRole('heading')
    .innerText()

  const checkboxes = page.getByRole('checkbox', {
    name: 'Compare',
  })

  await checkboxes.nth(0).check()
  await checkboxes.nth(1).check()

  await page.getByRole('button', {
    name: 'Compare (2)',
    exact: true,
  }).click()

  await expect(page).toHaveURL(/\/compare\?ids=/)

  const table = page.getByRole('table')

  await expect(table).toBeVisible()

  await expect(
    table.getByRole('columnheader'),
  ).toHaveCount(3)

  await expect(
    table.getByRole('columnheader', {
      name: firstProgramName,
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    table.getByRole('columnheader', {
      name: secondProgramName,
      exact: true,
    }),
  ).toBeVisible()
})


// E2E-COMPARE-02: Compare three programs
test('user can compare three programs', async ({ page }) => {
  const checkboxes = page.getByRole('checkbox', {
    name: 'Compare',
  })

  await checkboxes.nth(0).check()
  await checkboxes.nth(1).check()
  await checkboxes.nth(2).check()

  await page.getByRole('button', {
    name: 'Compare (3)',
    exact: true,
  }).click()

  await expect(page).toHaveURL(/\/compare\?ids=/)

  await expect(
    page.getByRole('table'),
  ).toBeVisible()

  await expect(
    page.getByRole('columnheader'),
  ).toHaveCount(4)
})


// E2E-COMPARE-03: Minimum selection
test('user cannot compare only one program', async ({ page }) => {
  await page.getByRole('checkbox', {
    name: 'Compare',
  }).first().check()

  await expect(
    page.getByRole('button', {
      name: 'Compare (1)',
      exact: true,
    }),
  ).toBeDisabled()
})


// E2E-COMPARE-04: Maximum selection
test('user cannot select more than three programs', async ({ page }) => {
  const checkboxes = page.getByRole('checkbox', {
    name: 'Compare',
  })

  await checkboxes.nth(0).check()
  await checkboxes.nth(1).check()
  await checkboxes.nth(2).check()

  await expect(
    page.getByText('3 of 3 programs selected'),
  ).toBeVisible()

  await expect(
    checkboxes.nth(3),
  ).toBeDisabled()

  await expect(
    checkboxes.nth(3),
  ).not.toBeChecked()

  await checkboxes.nth(0).uncheck()

  await expect(
    checkboxes.nth(3),
  ).toBeEnabled()
})


// E2E-COMPARE-05: Clear comparison selection
test('user can clear the comparison selection', async ({ page }) => {
  const checkboxes = page.getByRole('checkbox', {
    name: 'Compare',
  })

  await checkboxes.nth(0).check()
  await checkboxes.nth(1).check()

  await page.getByRole('button', {
    name: 'Clear',
    exact: true,
  }).click()

  await expect(
    page.getByText('0 of 3 programs selected'),
  ).toBeVisible()

  await expect(
    page.getByRole('checkbox', {
      name: 'Compare',
      checked: true,
    }),
  ).toHaveCount(0)

  await expect(
    page.getByRole('button', {
      name: 'Compare (0)',
      exact: true,
    }),
  ).toBeDisabled()

  await expect(
    page.getByRole('button', {
      name: 'Clear',
      exact: true,
    }),
  ).toBeDisabled()
})