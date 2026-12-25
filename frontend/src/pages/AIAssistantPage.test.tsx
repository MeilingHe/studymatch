
import {
  fireEvent,
  render,
  screen,
} from '@testing-library/react'

import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from 'vitest'

import AIAssistantPage from './AIAssistantPage'
import { sendAIMessage } from '../api/ai'

import type { AIChatResponse } from '../types/ai'

vi.mock('../api/ai', () => ({
  sendAIMessage: vi.fn(),
}))

const MOCK_RESPONSE: AIChatResponse = {
  status: 'answered',
  answer: 'TUM offers an Informatics MSc. [S1]',
  sources: [
    {
      source_id: 'S1',
      program_id: 4,
      university: 'TUM',
      program_name: 'Informatik',
      title: 'Official program information',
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

function enterQuestion(question: string) {
  fireEvent.change(
    screen.getByLabelText('Your question'),
    {
      target: { value: question },
    },
  )
}

function submitQuestion(question: string) {
  enterQuestion(question)

  fireEvent.click(
    screen.getByRole('button', { name: 'Send' }),
  )
}

describe('AI Assistant page', () => {
  beforeEach(() => {
    vi.resetAllMocks()
  })

  it('renders the AI Assistant page', () => {
    render(<AIAssistantPage />)

    expect(
      screen.getByRole('heading', {
        name: 'StudyMatch AI Assistant',
      }),
    ).toBeInTheDocument()

    expect(
      screen.getByText('How can I help you?'),
    ).toBeInTheDocument()
  })

  it('disables sending an empty question', () => {
    render(<AIAssistantPage />)

    expect(
      screen.getByRole('button', { name: 'Send' }),
    ).toBeDisabled()
  })

  it('disables sending a whitespace-only question', () => {
    render(<AIAssistantPage />)

    enterQuestion('   ')

    expect(
      screen.getByRole('button', { name: 'Send' }),
    ).toBeDisabled()

    expect(sendAIMessage).not.toHaveBeenCalled()
  })

  it('fills the input when selecting an example question', () => {
    render(<AIAssistantPage />)

    fireEvent.click(
      screen.getByRole('button', {
        name: 'Which programs are taught in English?',
      }),
    )

    expect(
      screen.getByLabelText('Your question'),
    ).toHaveValue('Which programs are taught in English?')

    expect(sendAIMessage).not.toHaveBeenCalled()
  })

  it('displays the user message, answer and source link', async () => {
    vi.mocked(sendAIMessage).mockResolvedValue(
      MOCK_RESPONSE,
    )

    render(<AIAssistantPage />)

    submitQuestion('Find TUM programs')

    expect(
      await screen.findByText(MOCK_RESPONSE.answer),
    ).toBeInTheDocument()

    expect(
      screen.getByText('Find TUM programs'),
    ).toBeInTheDocument()

    expect(
      screen.getByRole('link', {
        name: '[S1] Official program information',
      }),
    ).toHaveAttribute(
      'href',
      'https://example.com/program',
    )

    expect(
      screen.getByText('AI tools used'),
    ).toBeInTheDocument()

    expect(sendAIMessage).toHaveBeenCalledWith(
      'Find TUM programs',
    )

    expect(sendAIMessage).toHaveBeenCalledTimes(1)
  })

  it('displays an API error and restores the question', async () => {
    vi.mocked(sendAIMessage).mockRejectedValue(
      new Error('The AI assistant is unavailable.'),
    )

    render(<AIAssistantPage />)

    submitQuestion('Find TUM programs')

    expect(
      await screen.findByRole('alert'),
    ).toHaveTextContent(
      'The AI assistant is unavailable.',
    )

    expect(
      screen.getByLabelText('Your question'),
    ).toHaveValue('Find TUM programs')

    expect(
      screen.getByRole('button', { name: 'Send' }),
    ).toBeEnabled()
  })

  it('disables submission while a request is pending', async () => {
    let resolveResponse!: (value: AIChatResponse) => void

    vi.mocked(sendAIMessage).mockImplementation(
      () =>
        new Promise<AIChatResponse>((resolve) => {
          resolveResponse = resolve
        }),
    )

    render(<AIAssistantPage />)

    submitQuestion('Find TUM programs')

    const processingButton = screen.getByRole(
      'button',
      { name: 'Processing...' },
    )

    expect(processingButton).toBeDisabled()

    expect(
      screen.getByLabelText('Your question'),
    ).toBeDisabled()

    expect(
      screen.getByRole('button', { name: 'New chat' }),
    ).toBeDisabled()

    expect(
      screen.getByRole('status'),
    ).toHaveTextContent(/generating an answer/i)

    fireEvent.click(processingButton)

    expect(sendAIMessage).toHaveBeenCalledTimes(1)

    resolveResponse(MOCK_RESPONSE)

    expect(
      await screen.findByText(MOCK_RESPONSE.answer),
    ).toBeInTheDocument()

    expect(
      screen.getByLabelText('Your question'),
    ).toBeEnabled()
  })

  it('displays insufficient evidence responses', async () => {
    vi.mocked(sendAIMessage).mockResolvedValue({
      status: 'insufficient_evidence',
      answer: 'Not enough verified information is available.',
      sources: [],
      tools_used: [],
      tool_trace: [],
    })

    render(<AIAssistantPage />)

    submitQuestion('Find an unknown program')

    expect(
      await screen.findByText(
        'Not enough verified information is available.',
      ),
    ).toBeInTheDocument()

    expect(
      screen.getByText('Limited information available'),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('heading', { name: 'Sources' }),
    ).not.toBeInTheDocument()
  })

  it('displays a refusal without source references', async () => {
    vi.mocked(sendAIMessage).mockResolvedValue({
      status: 'insufficient_evidence',
      answer: 'I cannot modify the StudyMatch database.',
      sources: [],
      tools_used: [],
      tool_trace: [],
    })

    render(<AIAssistantPage />)

    submitQuestion('Delete all programs')

    expect(
      await screen.findByText(
        'I cannot modify the StudyMatch database.',
      ),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('alert'),
    ).not.toBeInTheDocument()
  })

  it('clears the conversation when starting a new chat', async () => {
    vi.mocked(sendAIMessage).mockResolvedValue(
      MOCK_RESPONSE,
    )

    render(<AIAssistantPage />)

    submitQuestion('Find TUM programs')

    await screen.findByText(MOCK_RESPONSE.answer)

    fireEvent.click(
      screen.getByRole('button', { name: 'New chat' }),
    )

    expect(
      screen.queryByText(MOCK_RESPONSE.answer),
    ).not.toBeInTheDocument()

    expect(
      screen.queryByText('Find TUM programs'),
    ).not.toBeInTheDocument()

    expect(
      screen.getByText('How can I help you?'),
    ).toBeInTheDocument()
  })

  it('does not render unsafe source URLs as links', async () => {
    vi.mocked(sendAIMessage).mockResolvedValue({
      ...MOCK_RESPONSE,
      sources: [
        {
          ...MOCK_RESPONSE.sources[0],
          source_url: 'javascript:alert(1)',
        },
      ],
    })

    render(<AIAssistantPage />)

    submitQuestion('Find TUM programs')

    expect(
      await screen.findByText(
        '[S1] Official program information',
      ),
    ).toBeInTheDocument()

    expect(
      screen.queryByRole('link', {
        name: '[S1] Official program information',
      }),
    ).not.toBeInTheDocument()
  })

  it('enforces the question length limit', () => {
    render(<AIAssistantPage />)

    const input = screen.getByLabelText('Your question')

    expect(input).toHaveAttribute('maxlength', '2000')

    enterQuestion('a'.repeat(2001))

    expect(
      screen.getByRole('button', { name: 'Send' }),
    ).toBeDisabled()
  })
})
