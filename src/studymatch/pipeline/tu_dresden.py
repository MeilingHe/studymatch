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

def extract_field(
    soup: BeautifulSoup,
    label: str,
) -> str | None:
    labels = soup.find_all("dt")

    for label_element in labels:
        label_text = clean_text(
            label_element.get_text(" ", strip=True)
        )

        if label_text is None:
            continue

        if not label_text.startswith(label):
            continue

        value_element = label_element.find_next_sibling("dd")

        if value_element is None:
            return None

        primary_value = value_element.find(
            ["div", "span"]
        )

        if primary_value is not None:
            return clean_text(
                primary_value.get_text(" ", strip=True)
            )

        return clean_text(
            value_element.get_text(" ", strip=True)
        )

    return None

def extract_program_name(
    soup: BeautifulSoup,
) -> str:
    title_element = soup.find("h1")

    if title_element is None:
        raise ValueError("Program title not found")

    program_name = clean_text(
        title_element.get_text(" ", strip=True)
    )

    if program_name is None:
        raise ValueError("Program title not found")

    program_name = (
        program_name
        .replace("(Master)", "")
        .replace("Studiengang", "")
        .replace("akkreditiert", "")
        .strip()
    )

    return program_name

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    program_name = extract_program_name(soup)

    degree = normalize_degree(
        extract_field(
            soup,
            "Abschluss",
        )
    )

    return Program(
        university="Technische Universität Dresden",
        university_short_name="TU Dresden",
        program_name=program_name,
        degree=degree,
        duration_semesters=parse_integer(
            extract_field(
                soup,
                "Regelstudienzeit",
            )
        ),
        credits=None,
        start_semester=normalize_start_semester(
            extract_field(
                soup,
                "Studienbeginn",
            )
        ),
        language=normalize_language(
            extract_field(
                soup,
                "Unterrichtssprache",
            )
        ),
        admission_type=normalize_admission_type(
            extract_field(
                soup,
                "Zulassung 1. Fachsemester",
            )
        ),
        application_deadline=None,
        source_url=source_url,
    )


TU_DRESDEN_PROGRAMS = [
    {
        "source_url": (
            "https://tu-dresden.de/studium/vor-dem-studium/"
            "studienangebot/sins/sins_studiengang"
            "?autoid=73&set_language=de"
        ),
        "html_filename": "tu_dresden_computer_science_msc.html",
    },
    {
        "source_url": (
            "https://tu-dresden.de/studium/vor-dem-studium/"
            "studienangebot/sins/sins_studiengang"
            "?autoid=85&set_language=de"
        ),
        "html_filename": "tu_dresden_medieninformatik_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in TU_DRESDEN_PROGRAMS:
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



