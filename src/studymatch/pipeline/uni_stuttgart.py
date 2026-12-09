import logging

from studymatch.core.logging_config import configure_logging

from pathlib import Path

from bs4 import BeautifulSoup

from studymatch.models import Program
from studymatch.pipeline.fetch import fetch
from studymatch.pipeline.load import save_program
from studymatch.pipeline.common import (
    clean_text,
    normalize_degree,
    normalize_language,
    parse_integer,
    normalize_admission_type,
    normalize_start_semester,
)

from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def extract_intro_info(
    soup: BeautifulSoup,
) -> dict[str, str]:
    info = {}

    content = soup.select_one(
        "div.intro-teaser__content"
    )

    if content is None:
        return info

    paragraphs = content.find_all(
        "p",
        recursive=False,
    )

    for paragraph in paragraphs:
        text = paragraph.get_text(
            "\n",
            strip=True,
        )

        if "Studienbeginn:" not in text:
            continue

        for line in text.splitlines():
            line = clean_text(line)

            if line is None or ":" not in line:
                continue

            label, value = line.split(":", 1)

            info[label.strip()] = value.strip()

    return info

def extract_program_name(
    soup: BeautifulSoup,
) -> str:
    title_element = soup.select_one(
        "h1.intro-teaser__headline"
    )

    if title_element is None:
        raise ValueError(
            "Program title not found"
        )

    program_name = clean_text(
        title_element.get_text(
            " ",
            strip=True,
        )
    )

    if program_name is None:
        raise ValueError(
            "Program title not found"
        )

    return program_name

def extract_degree(
    soup: BeautifulSoup,
) -> str:
    degree_element = soup.select_one(
        "p.intro-teaser__kicker"
    )

    if degree_element is None:
        raise ValueError(
            "Program degree not found"
        )

    degree = clean_text(
        degree_element.get_text(
            " ",
            strip=True,
        )
    )

    if degree is None:
        raise ValueError(
            "Program degree not found"
        )

    return degree

def extract_application_deadline(
    soup: BeautifulSoup,
) -> str | None:
    section = soup.select_one(
        "div.sgbw-bewerbungszeitraum"
    )

    if section is None:
        return None

    rows = section.find_all("tr")

    deadlines = {}

    for row in rows:
        cells = row.find_all("td")

        if len(cells) < 2:
            continue

        semester = clean_text(
            cells[0].get_text(
                " ",
                strip=True,
            )
        )

        deadline = clean_text(
            cells[1].get_text(
                " ",
                strip=True,
            )
        )

        if semester is None or deadline is None:
            continue

        semester = semester.removesuffix(
            ":"
        ).strip()

        deadlines[semester] = deadline

    winter = deadlines.get(
        "Wintersemester"
    )
    summer = deadlines.get(
        "Sommersemester"
    )

    if winter and summer:
        return (
            f"Wintersemester: {winter}; "
            f"Sommersemester: {summer}"
        )

    return None

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    program_name = extract_program_name(
        soup
    )

    degree = normalize_degree(
        extract_degree(soup)
    )

    info = extract_intro_info(soup)

    return Program(
        university="Universität Stuttgart",
        university_short_name="Uni Stuttgart",
        program_name=program_name,
        degree=degree,
        duration_semesters=parse_integer(
            info.get("Regelstudienzeit")
        ),
        credits=None,
        start_semester=normalize_start_semester(
            info.get("Studienbeginn")
        ),
        language=normalize_language(
            info.get("Unterrichtssprache")
        ),
        admission_type=None,
        application_deadline=extract_application_deadline(
            soup
        ),
        source_url=source_url,
    )

UNI_STUTTGART_PROGRAMS = [
    {
        "source_url": (
            "https://www.uni-stuttgart.de/"
            "studium/studienangebot/Informatik-M.Sc./"
        ),
        "html_filename": "uni_stuttgart_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.uni-stuttgart.de/"
            "studium/studienangebot/Software-Engineering-M.Sc.-00001/"
        ),
        "html_filename": "uni_stuttgart_software_engineering_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in UNI_STUTTGART_PROGRAMS:
        source_url = config["source_url"]

        html = fetch(source_url)

        html_path = (
            project_root
            / "data"
            / "raw"
            / config["html_filename"]
        )

        html_path.write_text(html, encoding="utf-8")


        program = parse_program(html, source_url)

        program.last_checked = datetime.now(timezone.utc)

        save_program(program)

        logger.debug("Parsed program: %s", program)
        logger.info("Saved HTML to: %s", html_path)
        logger.info("Program saved successfully.")



