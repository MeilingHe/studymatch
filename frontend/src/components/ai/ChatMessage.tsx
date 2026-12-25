
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import type { ChatMessageData } from '../../types/ai'

import SourceList from './SourceList'
import ToolTrace from './ToolTrace'

interface Props {
  message: ChatMessageData
}

export default function ChatMessage({
  message,
}: Props) {
  if (message.role === 'user') {
    return (
      <article className="ai-message ai-message-user">
        <strong>You</strong>
        <p>{message.content}</p>
      </article>
    )
  }

  const response = message.response

  return (
    <article className="ai-message ai-message-assistant">
      <strong>StudyMatch AI</strong>

      {response.status === 'insufficient_evidence' && (
        <p className="ai-status">
          Limited information available
        </p>
      )}

      <div className="ai-answer">
        <Markdown
          remarkPlugins={[remarkGfm]}
          skipHtml
          disallowedElements={['a', 'img']}
          unwrapDisallowed
        >
          {response.answer}
        </Markdown>
      </div>

      <SourceList sources={response.sources} />

      <ToolTrace
        toolsUsed={response.tools_used}
        trace={response.tool_trace}
      />
    </article>
  )
}
