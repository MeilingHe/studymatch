import type { Program } from '../types/program'
import type { University } from '../types/university'

export const mockUniversities: University[] = [
  {
    id: 1,
    name: 'Technische Universität Berlin',
    short_name: 'TU Berlin',
  },
  {
    id: 4,
    name: 'Karlsruher Institut für Technologie',
    short_name: 'KIT',
  },
  {
    id: 8,
    name: 'Universität Stuttgart',
    short_name: 'Uni Stuttgart',
  },
]

export const mockPrograms: Program[] = [
  {
    id: 8,
    university_id: 4,
    program_name: 'Computational and Data Science',
    degree: 'Master of Science',
    duration_semesters: 4,
    credits: 120,
    start_semester: 'Sommer- und Wintersemester',
    language: 'English',
    admission_type: 'zulassungsfrei',
    application_deadline: 'Wintersemester: 15. Juli; Sommersemester: 15. Januar',
    source_url: 'https://www.sle.kit.edu/vorstudium/master-computational-data-science.php',
    last_checked: '2026-09-02T13:53:20.096895Z',
  },
  {
    id: 9,
    university_id: 1,
    program_name: 'Computer Engineering',
    degree: 'Master of Science',
    duration_semesters: 4,
    credits: 120,
    start_semester: 'Sommer- und Wintersemester',
    language: 'German',
    admission_type: 'zulassungsfrei',
    application_deadline: null,
    source_url: 'https://www.tu.berlin/studieren/studienangebot/gesamtes-studienangebot/studiengang/computer-engineering-m-sc',
    last_checked: '2026-09-02T14:47:01.931603Z',
  },
  {
    id: 7,
    university_id: 4,
    program_name: 'Informatik',
    degree: 'Master of Science',
    duration_semesters: 4,
    credits: 120,
    start_semester: 'Sommer- und Wintersemester',
    language: 'German',
    admission_type: 'zulassungsbeschränkt',
    application_deadline: 'Wintersemester: 15. Juli; Sommersemester: 15. Januar',
    source_url: 'https://www.sle.kit.edu/vorstudium/master-informatik.php',
    last_checked: '2026-09-02T13:53:19.877766Z',
  },
  {
    id: 17,
    university_id: 8,
    program_name: 'Software Engineering',
    degree: 'Master of Science',
    duration_semesters: 4,
    credits: null,
    start_semester: 'Sommer- und Wintersemester',
    language: 'German',
    admission_type: null,
    application_deadline: 'Wintersemester: 15. Mai – 15. Juli; Sommersemester: 1. Dezember – 15. Januar',
    source_url: 'https://www.uni-stuttgart.de/studium/studienangebot/Software-Engineering-M.Sc.-00001/',
    last_checked: '2026-09-04T09:34:35.560256Z',
  },
]