
export interface AIChatRequest {
  message: string
}

export type AIChatStatus =
  | "answered"
  | "insufficient_evidence"

export interface AISource {
  source_id: string
  program_id: number
  university: string
  program_name: string
  title: string
  source_url: string
  last_checked: string | null
  chunk_id: string | null
  similarity: number | null
}

export interface AIToolTrace {
  name: string
  ok: boolean
}

export interface AIChatResponse {
  status: AIChatStatus
  answer: string
  sources: AISource[]
  tools_used: string[]
  tool_trace: AIToolTrace[]
}

export type ChatMessageData =
  | {
      id: string
      role: "user"
      content: string
    }
  | {
      id: string
      role: "assistant"
      response: AIChatResponse
    }
