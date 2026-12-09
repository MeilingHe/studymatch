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
        cells = row.find_all("td")

        if len(cells) < 2:
            continue

        label_element = cells[0].find("strong")

        if label_element is None:
            continue

        label = clean_text(
            label_element.get_text(" ", strip=True)
        )

        value = clean_text(
            cells[1].get_text(" ", strip=True)
        )

        if label is not None and value is not None:
            info[label] = value

    return info

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.find(
        "h1",
        class_="serif-h2",
    )

    if title_element is None:
        raise ValueError("Program title not found")

    program_name = clean_text(
        title_element.get_text(" ", strip=True)
    )

    degree_element = soup.select_one(
        "div.sans-lead strong"
    )

    if degree_element is None:
        raise ValueError("Program degree not found")

    degree = normalize_degree(
        clean_text(
            degree_element.get_text(" ", strip=True)
        )
    )

    info = extract_info(soup)

    return Program(
        university="Technische Universität Darmstadt",
        university_short_name="TU Darmstadt",
        program_name=program_name,
        degree=degree,
        duration_semesters=parse_integer(
            info.get("Semester")
        ),
        credits=None,
        start_semester=normalize_start_semester(
            info.get("Studienbeginn")
        ),
        language=normalize_language(
            info.get("Sprache")
        ),
        admission_type=normalize_admission_type(
            info.get("Zulassungsverfahren")
        ),
        application_deadline=None,
        source_url=source_url,
    )

TU_DARMSTADT_PROGRAMS = [
    {
        "source_url": (
            "https://www.tu-darmstadt.de/studieren/studieninteressierte/"
            "studienangebot_studiengaenge/studiengang_184129.de.jsp"
        ),
        "html_filename": "tu_darmstadt_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.tu-darmstadt.de/studieren/studieninteressierte/"
            "studienangebot_studiengaenge/studiengang_341504.de.jsp"
        ),
        "html_filename": "tu_darmstadt_it_security_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in TU_DARMSTADT_PROGRAMS:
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



