
import type { AISource } from '../../types/ai'

interface Props {
  sources: AISource[]
}

function isSafeUrl(value: string): boolean {
  try {
    const url = new URL(value)

    return (
      url.protocol === 'https:' ||
      url.protocol === 'http:'
    )
  } catch {
    return false
  }
}

export default function SourceList({
  sources,
}: Props) {
  if (sources.length === 0) {
    return null
  }

  return (
    <section className="ai-sources">
      <h3>Sources</h3>

      <ol>
        {sources.map((source) => (
          <li key={source.source_id}>
            {isSafeUrl(source.source_url) ? (
              <a
                href={source.source_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                [{source.source_id}] {source.title}
              </a>
            ) : (
              <span>
                [{source.source_id}] {source.title}
              </span>
            )}

            <div className="ai-source-meta">
              {source.university}
            </div>

            {source.last_checked && (
              <div className="ai-source-meta">
                Last checked: {source.last_checked}
              </div>
            )}
          </li>
        ))}
      </ol>
    </section>
  )
}