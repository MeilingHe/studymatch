import { test, expect } from '@playwright/test'

test('user can browse programs from the home page', async ({ page }) => {
  await page.goto('/')

  await page.getByRole('link', {
    name: 'Browse programs',
  }).click()

  await expect(page).toHaveURL(/\/programs$/)

  await expect(
    page.getByRole('heading', {
      name: 'Programs',
      exact: true,
    }),
  ).toBeVisible()

  await expect(
    page.getByRole('article').first(),
  ).toBeVisible()
})