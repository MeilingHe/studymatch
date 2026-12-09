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
        label_element = row.find("th")
        value_element = row.find("td")

        if label_element is None or value_element is None:
            continue

        label = clean_text(
            label_element.get_text(" ", strip=True)
        )

        value = clean_text(
            value_element.get_text(" ", strip=True)
        )

        if label is not None and value is not None:
            info[label] = value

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
        program_name = (
            program_name
            .replace("(Master)", "")
            .strip()
        )

    info = extract_info(soup)

    return Program(
        university="Technische Universität Braunschweig",
        university_short_name="TU Braunschweig",
        program_name=program_name,
        degree=normalize_degree(
            info.get("Abschluss")
        ),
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
        admission_type=normalize_admission_type(
            info.get("Zulassung")
        ),
        application_deadline=None,
        source_url=source_url,
    )

TU_BRAUNSCHWEIG_PROGRAMS = [
    {
        "source_url": (
            "https://www.tu-braunschweig.de/"
            "studienangebot/informatik-master"
        ),
        "html_filename": "tu_braunschweig_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.tu-braunschweig.de/"
            "studienangebot/data-science-master"
        ),
        "html_filename": "tu_braunschweig_data_science_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in TU_BRAUNSCHWEIG_PROGRAMS:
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



