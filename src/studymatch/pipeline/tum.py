import logging

from studymatch.core.logging_config import configure_logging

from bs4 import BeautifulSoup
from pathlib import Path

from studymatch.models import Program
from studymatch.pipeline.fetch import fetch
from studymatch.pipeline.load import save_program

from studymatch.pipeline.common import (
    clean_text,
    normalize_degree,
    normalize_language,
    parse_integer,
    normalize_start_semester,
    normalize_admission_type,
)

from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def extract_block_value(block) -> str | None:
    value_element = block.find(["ul", "p"])

    if value_element is None:
        return None

    value = value_element.get_text(" ", strip=True)

    return clean_text(value)

def extract_info(soup: BeautifulSoup) -> dict[str, str]:
    info = {}

    blocks = soup.select("div.flex__md-6.flex__xl-4")

    for block in blocks:
        label_element = block.find("strong")

        if label_element is None:
            continue

        label = label_element.get_text(" ", strip=True)
        value = extract_block_value(block)

        if value is not None:
            info[label] = value

    return info

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.find("h1", class_="h-display")

    if title_element is None:
        raise ValueError("Program title not found")

    program_name = clean_text(
        title_element.get_text(" ", strip=True)
    )

    degree_element = soup.find("p", class_="roofline")

    if degree_element is None:
        raise ValueError("Program degree not found")

    degree = normalize_degree(
        degree_element.get_text(" ", strip=True)
    )

    info = extract_info(soup)

    return Program(
        university="Technische Universität München",
        university_short_name="TUM",
        program_name=program_name,
        degree=degree,
        duration_semesters=parse_integer(
            info.get("Regelstudienzeit")
        ),
        credits=parse_integer(
            info.get("Credits")
        ),
        start_semester=normalize_start_semester(
            info.get("Beginn des Studiums")
        ),
        language=normalize_language(
            info.get("Erforderlicher Sprachnachweis")
        ),
        admission_type=normalize_admission_type(
            info.get("Art der Zulassung")
        ),
        application_deadline=info.get(
            "Bewerbungszeitraum"
        ),
        source_url=source_url,
    )

TUM_PROGRAMS = [
    {
        "source_url": (
            "https://www.tum.de/studium/studienangebot/detail/"
            "informatik-master-of-science-msc"
        ),
        "html_filename": "tum_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.tum.de/studium/studienangebot/detail/"
            "data-engineering-and-analytics-master-of-science-msc"
        ),
        "html_filename": "tum_data_engineering_analytics_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in TUM_PROGRAMS:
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


