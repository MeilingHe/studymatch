
import { test, expect } from '@playwright/test'

import type { Page } from '@playwright/test'

const MOCK_RESPONSE = {
  status: 'answered',
  answer: "Example master's program [S1].",
  sources: [
    {
      source_id: 'S1',
      program_id: 4,
      university: 'TUM',
      program_name: 'Informatik',
      title: 'Test university source',
      source_url: 'https://example.com/program',
      last_checked: null,
      chunk_id: null,
      similarity: null,
    },
  ],
  tools_used: ['search_programs'],
  tool_trace: [
    {
      name: 'search_programs',
      ok: true,
    },
  ],
}

async function mockAIResponse(
  page: Page,
  status = 200,
) {
  await page.route(
    '**/api/v1/ai/chat',
    async (route) => {
      const headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
      }

      if (route.request().method() === 'OPTIONS') {
        await route.fulfill({
          status: 204,
          headers,
        })

        return
      }

      expect(route.request().method()).toBe('POST')

      expect(route.request().postDataJSON()).toEqual({
        message: 'Find TUM programs',
      })

      await route.fulfill({
        status,
        headers,
        json:
          status === 200
            ? MOCK_RESPONSE
            : { detail: 'AI service unavailable' },
      })
    },
  )
}

test('opens the AI Assistant from the homepage', async ({
  page,
}) => {
  await page.goto('/')

  await page.getByRole('link', {
    name: 'Ask the AI Assistant',
    exact: true,
  }).click()

  await expect(page).toHaveURL(/\/ai-assistant$/)

  await expect(
    page.getByRole('heading', {
      name: 'StudyMatch AI Assistant',
    }),
  ).toBeVisible()
})

test('displays an AI answer and its sources', async ({
  page,
}) => {
  await mockAIResponse(page)

  await page.goto('/ai-assistant')

  await page.getByLabel('Your question').fill(
    'Find TUM programs',
  )

  await page.getByRole('button', {
    name: 'Send',
    exact: true,
  }).click()

  await expect(
    page.getByText(MOCK_RESPONSE.answer),
  ).toBeVisible()

  await expect(
    page.getByRole('link', {
      name: '[S1] Test university source',
    }),
  ).toHaveAttribute(
    'href',
    'https://example.com/program',
  )

  await page.getByText('AI tools used', {
    exact: true,
  }).click()

  await expect(
    page.locator('.ai-tool-trace')
      .getByRole('listitem')
      .filter({ hasText: 'Success' }),
  ).toBeVisible()
})

test('handles AI backend failure', async ({ page }) => {
  await mockAIResponse(page, 503)

  await page.goto('/ai-assistant')

  await page.getByLabel('Your question').fill(
    'Find TUM programs',
  )

  await page.getByRole('button', {
    name: 'Send',
    exact: true,
  }).click()

  await expect(
    page.getByRole('alert'),
  ).toContainText(
    'The AI assistant is temporarily unavailable.',
  )

  await expect(
    page.getByLabel('Your question'),
  ).toHaveValue('Find TUM programs')

  await expect(
    page.getByRole('button', {
      name: 'Send',
      exact: true,
    }),
  ).toBeEnabled()
})

test('disables sending an empty question', async ({
  page,
}) => {
  await page.goto('/ai-assistant')

  await expect(
    page.getByRole('button', {
      name: 'Send',
      exact: true,
    }),
  ).toBeDisabled()
})

test('supports chat interaction on a mobile viewport', async ({
  page,
}) => {
  await page.setViewportSize({
    width: 390,
    height: 844,
  })

  await mockAIResponse(page)

  await page.goto('/ai-assistant')

  await page.getByLabel('Your question').fill(
    'Find TUM programs',
  )

  await page.getByRole('button', {
    name: 'Send',
    exact: true,
  }).click()

  await expect(
    page.getByText(MOCK_RESPONSE.answer),
  ).toBeVisible()

  await expect(
    page.getByRole('link', {
      name: '[S1] Test university source',
    }),
  ).toBeVisible()

  await page.getByRole('button', {
    name: 'New chat',
  }).click()

  await expect(
    page.getByText('How can I help you?'),
  ).toBeVisible()

  await expect(
    page.getByText(MOCK_RESPONSE.answer),
  ).toHaveCount(0)

  const hasHorizontalOverflow = await page.evaluate(
    () =>
      document.documentElement.scrollWidth >
      window.innerWidth,
  )

  expect(hasHorizontalOverflow).toBe(false)
})
