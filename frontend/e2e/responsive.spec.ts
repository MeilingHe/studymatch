import { test, expect } from '@playwright/test'

const viewports = [
  {
    name: 'mobile',
    width: 375,
    height: 812,
  },
  {
    name: 'tablet',
    width: 768,
    height: 1024,
  },
  {
    name: 'desktop',
    width: 1440,
    height: 900,
  },
]


// E2E-RESPONSIVE-01 to 03
for (const viewport of viewports) {
  test(`program list works on ${viewport.name}`, async ({ page }) => {
    await page.setViewportSize({
      width: viewport.width,
      height: viewport.height,
    })

    await page.goto('/programs')

    await expect(
      page.getByRole('heading', {
        name: 'Programs',
        exact: true,
      }),
    ).toBeVisible()

    await expect(
      page.getByRole('article').first(),
    ).toBeVisible()

    await expect(
      page.getByRole('textbox', {
        name: 'Search',
      }),
    ).toBeVisible()

    await expect.poll(async () => {
      return page.evaluate(() => {
        return document.documentElement.scrollWidth >
          window.innerWidth
      })
    }).toBe(false)
  })
}


// E2E-RESPONSIVE-04: Mobile comparison table
test('comparison table works on mobile', async ({ page }) => {
  await page.setViewportSize({
    width: 375,
    height: 812,
  })

  await page.goto('/compare?ids=8,9,7')

  await expect(
    page.getByRole('table'),
  ).toBeVisible()

  const tableRegion = page.getByRole('region', {
    name: 'Program comparison table',
  })

  await expect(tableRegion).toBeVisible()

  await expect.poll(async () => {
    return tableRegion.evaluate(element => {
      return element.scrollWidth > element.clientWidth
    })
  }).toBe(true)

  await expect.poll(async () => {
    return page.evaluate(() => {
      return document.documentElement.scrollWidth >
        window.innerWidth
    })
  }).toBe(false)
})