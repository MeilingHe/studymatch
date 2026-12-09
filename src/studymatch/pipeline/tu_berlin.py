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

def extract_info(
    soup: BeautifulSoup,
) -> dict[str, str]:
    info = {}

    rows = soup.find_all("tr")

    for row in rows:
        key = row.find("th")
        value = row.find("td")

        if key is None or value is None:
            continue

        key_text = clean_text(
            key.get_text(" ", strip=True)
        )

        value_text = clean_text(
            value.get_text(" ", strip=True)
        )

        if key_text is not None and value_text is not None:
            info[key_text] = value_text

    return info

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.find("h1")

    if title_element is None:
        raise ValueError("Program title not found")

    program_name = clean_text(
        title_element.get_text(" ", strip=True)
    )

    if program_name is not None:
        program_name = program_name.rsplit(",", 1)[0].strip()

    info = extract_info(soup)

    return Program(
        university="Technische Universität Berlin",
        university_short_name="TU Berlin",
        program_name=program_name,
        degree=normalize_degree(
            info.get("Abschluss")
        ),
        duration_semesters=parse_integer(
            info.get("Regelstudienzeit")
        ),
        credits=parse_integer(
            info.get("Leistungspunkte")
        ),
        start_semester=normalize_start_semester(
            info.get("Studienbeginn")
        ),
        admission_type=normalize_admission_type(
            info.get("Zulassung")
        ),
        language=normalize_language(
            info.get("Lehrsprache")
        ),
        source_url=source_url,
    )

TU_BERLIN_PROGRAMS = [
    {
        "source_url": (
            "https://www.tu.berlin/studieren/studienangebot/"
            "gesamtes-studienangebot/studiengang/"
            "computer-science-informatik-m-sc"
        ),
        "html_filename": "tu_berlin_computer_science_msc.html",
    },
    {
        "source_url": (
            "https://www.tu.berlin/studieren/studienangebot/"
            "gesamtes-studienangebot/studiengang/"
            "computer-engineering-m-sc"
        ),
        "html_filename": "tu_berlin_computer_engineering_msc.html",
    },
]


if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in TU_BERLIN_PROGRAMS:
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