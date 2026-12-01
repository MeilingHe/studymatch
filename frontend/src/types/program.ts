export interface Program {
  id: number
  university_id: number
  program_name: string
  degree: string
  duration_semesters: number | null
  credits: number | null
  start_semester: string | null
  language: string | null
  admission_type: string | null
  application_deadline: string | null
  source_url: string | null
  last_checked: string | null
}