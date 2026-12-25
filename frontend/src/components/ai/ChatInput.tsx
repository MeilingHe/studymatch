
import type { FormEvent } from 'react'

const MAX_MESSAGE_LENGTH = 2000

interface Props {
  value: string
  loading: boolean
  onChange: (value: string) => void
  onSubmit: () => void
}

export default function ChatInput({
  value,
  loading,
  onChange,
  onSubmit,
}: Props) {
  const cannotSubmit =
    loading ||
    value.trim().length === 0 ||
    value.length > MAX_MESSAGE_LENGTH

  function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault()

    if (cannotSubmit) {
      return
    }

    onSubmit()
  }

  return (
    <form
      className="ai-chat-form"
      onSubmit={handleSubmit}
    >
      <label htmlFor="ai-question">
        Your question
      </label>

      <textarea
        id="ai-question"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Ask about a master's program..."
        maxLength={MAX_MESSAGE_LENGTH}
        rows={3}
        disabled={loading}
        aria-describedby="ai-question-count"
        required
      />

      <div className="ai-input-actions">
        <small id="ai-question-count">
          {value.length}/{MAX_MESSAGE_LENGTH}
        </small>

        <button
          type="submit"
          disabled={cannotSubmit}
        >
          {loading ? 'Processing...' : 'Send'}
        </button>
      </div>
    </form>
  )
}
