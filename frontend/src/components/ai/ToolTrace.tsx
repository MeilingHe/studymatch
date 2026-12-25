
import type { AIToolTrace } from '../../types/ai'

interface Props {
  toolsUsed: string[]
  trace: AIToolTrace[]
}

export default function ToolTrace({
  toolsUsed,
  trace,
}: Props) {
  if (toolsUsed.length === 0 && trace.length === 0) {
    return null
  }

  return (
    <details className="ai-tool-trace">
      <summary>AI tools used</summary>

      {toolsUsed.length > 0 && (
        <ul>
          {toolsUsed.map((tool) => (
            <li key={tool}>
              <code>{tool}</code>
            </li>
          ))}
        </ul>
      )}

      {trace.length > 0 && (
        <ol>
          {trace.map((step, index) => (
            <li key={`${step.name}-${index}`}>
              <code>{step.name}</code>
              {' — '}
              {step.ok ? 'Success' : 'Failed'}
            </li>
          ))}
        </ol>
      )}
    </details>
  )
}