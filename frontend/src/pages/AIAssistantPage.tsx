
import { useEffect, useRef, useState } from 'react'

import { sendAIMessage } from '../api/ai'
import ChatInput from '../components/ai/ChatInput'
import ChatMessage from '../components/ai/ChatMessage'

import type { ChatMessageData } from '../types/ai'

import '../styles/ai-chat.css'

const MAX_MESSAGE_LENGTH = 2000

const EXAMPLE_QUESTIONS = [
  "Which computer science master's programs are available at TUM?",
  'Compare the Informatics programs at TUM and RWTH Aachen.',
  'Which programs are taught in English?',
  "What are the admission requirements for TUM's Informatics master's program?",
]

export default function AIAssistantPage() {
  const [messages, setMessages] = useState<ChatMessageData[]>([])
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const pendingRef = useRef(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const nextMessageId = useRef(0)

  useEffect(() => {
    if (messages.length > 0 || loading || error) {
      bottomRef.current?.scrollIntoView?.({
        behavior: 'smooth',
        block: 'nearest',
      })
    }
  }, [messages, loading, error])

  async function handleSend() {
    const message = question.trim()

    if (
      !message ||
      question.length > MAX_MESSAGE_LENGTH ||
      pendingRef.current
    ) {
      return
    }

    pendingRef.current = true
    setLoading(true)
    setError(null)
    setQuestion('')

    const userMessageId = String(++nextMessageId.current)

    setMessages((previous) => [
      ...previous,
      {
        id: userMessageId,
        role: 'user',
        content: message,
      },
    ])

    try {
      const response = await sendAIMessage(message)

      const assistantMessageId = String(
        ++nextMessageId.current,
      )

      setMessages((previous) => [
        ...previous,
        {
          id: assistantMessageId,
          role: 'assistant',
          response,
        },
      ])
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : 'An unexpected error occurred.',
      )

      setMessages((previous) =>
        previous.filter(
          (item) => item.id !== userMessageId,
        ),
      )

      setQuestion(message)
    } finally {
      pendingRef.current = false
      setLoading(false)
    }
  }

  function handleClear() {
    if (pendingRef.current) {
      return
    }

    setMessages([])
    setQuestion('')
    setError(null)
  }

  return (
    <main className="ai-page">
      <header className="ai-page-header">
        <div>
          <h1>StudyMatch AI Assistant</h1>

          <p>
            Ask questions about TU9 master's programs,
            admission requirements and program comparisons.
          </p>
        </div>

        <button
          type="button"
          className="ai-clear-button"
          onClick={handleClear}
          disabled={
            loading ||
            (
              messages.length === 0 &&
              question.length === 0 &&
              error === null
            )
          }
        >
          New chat
        </button>
      </header>

      <section
        className="ai-chat-history"
        aria-label="Conversation"
        role="log"
        aria-live="polite"
      >
        {messages.length === 0 && (
          <div className="ai-welcome">
            <h2>How can I help you?</h2>

            <div className="ai-example-questions">
              {EXAMPLE_QUESTIONS.map((example) => (
                <button
                  type="button"
                  key={example}
                  onClick={() => setQuestion(example)}
                  disabled={loading}
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <ChatMessage
            key={message.id}
            message={message}
          />
        ))}

        {loading && (
          <div
            className="ai-loading"
            role="status"
          >
            <span
              className="ai-spinner"
              aria-hidden="true"
            />
            Searching StudyMatch and generating an answer...
          </div>
        )}

        {error && (
          <div
            className="ai-error"
            role="alert"
          >
            {error}
          </div>
        )}

        <div ref={bottomRef} />
      </section>

      <ChatInput
        value={question}
        loading={loading}
        onChange={setQuestion}
        onSubmit={handleSend}
      />

      <p className="ai-disclaimer">
        Each question is processed independently.
        AI-generated information may be incomplete.
        Always verify admission details with official
        university sources.
      </p>
    </main>
  )
}
