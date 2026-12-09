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

def extract_info(soup: BeautifulSoup) -> dict[str, str]:
    info = {}

    labels = soup.find_all("dt")

    for label_element in labels:
        value_element = label_element.find_next_sibling("dd")

        if value_element is None:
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

def extract_admission_type(
    soup: BeautifulSoup,
) -> str | None:
    headings = soup.find_all("h3", class_="h5")

    for heading in headings:
        heading_text = clean_text(
            heading.get_text(" ", strip=True)
        )

        if heading_text == "Zulassung für Erstsemester":
            parent_group = heading.find_parent(
                "div",
                class_="group",
            )

            if parent_group is None:
                return None

            list_item = parent_group.find("li")

            if list_item is None:
                return None

            return clean_text(
                list_item.get_text(" ", strip=True)
            )

    return None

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

    if program_name is not None and program_name.endswith(" M.Sc."):
        program_name = program_name.removesuffix(" M.Sc.").strip()

    info = extract_info(soup)

    return Program(
        university="RWTH Aachen University",
        university_short_name="RWTH Aachen",
        program_name=program_name,
        degree=normalize_degree(
            info.get("Abschluss")
        ),
        duration_semesters=parse_integer(
            info.get("Regelstudienzeit")
        ),
        credits=parse_integer(
            info.get("ECTS-Punkte")
        ),
        start_semester=normalize_start_semester(
            info.get("Studienbeginn")
        ),
        language=normalize_language(
            info.get("Sprache")
        ),
        admission_type=normalize_admission_type(
            extract_admission_type(soup)
        ),
        application_deadline=None,
        source_url=source_url,
    )

RWTH_AACHEN_PROGRAMS = [
    {
        "source_url": (
            "https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/"
            "studiengaenge/liste-aktuelle-studiengaenge/"
            "studiengangbeschreibung/~bcfg/informatik-m-sc/"
        ),
        "html_filename": "rwth_aachen_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/"
            "studiengaenge/liste-aktuelle-studiengaenge/"
            "studiengangbeschreibung/~bnhr/"
            "software-systems-engineering-m-sc/"
        ),
        "html_filename": "rwth_aachen_software_systems_engineering_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in RWTH_AACHEN_PROGRAMS:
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



