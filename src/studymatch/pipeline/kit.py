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

def extract_simple_info(
    soup: BeautifulSoup,
) -> dict[str, str]:
    info = {}

    labels = soup.select(
        "span.nowrap-steckbrief > span.steckbrief"
    )

    for label_element in labels:
        parent = label_element.parent

        label = clean_text(
            label_element.get_text(" ", strip=True)
        )

        if label is None:
            continue

        label = label.removesuffix(":").strip()

        full_text = clean_text(
            parent.get_text(" ", strip=True)
        )

        if full_text is None:
            continue

        value = full_text.removeprefix(
            label_element.get_text(" ", strip=True)
        ).strip()

        info[label] = value

    return info

def extract_grid_value(
    soup: BeautifulSoup,
    label: str,
) -> str | None:
    label_elements = soup.select(
        ".grid-steckbrief .steckbrief"
    )

    for label_element in label_elements:
        label_text = clean_text(
            label_element.get_text(" ", strip=True)
        )

        if label_text is None:
            continue

        if label_text.removesuffix(":") != label:
            continue

        label_container = label_element.find_parent(
            ["div"]
        )

        if label_container is None:
            return None

        value_container = label_container.find_next_sibling(
            "div"
        )

        if value_container is None:
            return None

        return clean_text(
            value_container.get_text(" ", strip=True)
        )

    return None

def extract_application_deadline(
    soup: BeautifulSoup,
) -> str | None:
    text = soup.get_text(" ", strip=True)

    if (
        "15. Juli" in text
        and "15. Januar" in text
    ):
        return (
            "Wintersemester: 15. Juli; "
            "Sommersemester: 15. Januar"
        )

    return None

def parse_program(
    html: str,
    source_url: str,
) -> Program:
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.select_one(
        "div.banner h2.headline"
    )

    if title_element is None:
        raise ValueError("Program title not found")

    program_name = clean_text(
        title_element.get_text(" ", strip=True)
    )

    if(
        program_name is not None
        and program_name.endswith(" Master of Science (M.Sc.)")
    ):
        program_name = program_name.removesuffix(
            " Master of Science (M.Sc.)"
        ).strip()

    simple_info = extract_simple_info(soup)

    admission_raw = extract_grid_value(
        soup,
        "Zulassungsbeschränkung",
    )

    semester_raw = extract_grid_value(
        soup,
        "Studienbeginn",
    )

    return Program(
        university="Karlsruher Institut für Technologie",
        university_short_name="KIT",
        program_name=program_name,
        degree=normalize_degree(
            simple_info.get("Abschlussart")
        ),
        duration_semesters=parse_integer(
            simple_info.get("Regelstudienzeit")
        ),
        credits=parse_integer(
            simple_info.get(
                "Leistungspunkte (ECTS)"
            )
        ),
        start_semester=normalize_start_semester(
            semester_raw
        ),
        language=normalize_language(
            simple_info.get("Unterrichtssprache")
        ),
        admission_type=normalize_admission_type(
            admission_raw
        ),
        application_deadline=extract_application_deadline(
            soup
        ),
        source_url=source_url,
    )

KIT_PROGRAMS = [
    {
        "source_url": (
            "https://www.sle.kit.edu/vorstudium/"
            "master-informatik.php"
        ),
        "html_filename": "kit_informatik_msc.html",
    },
    {
        "source_url": (
            "https://www.sle.kit.edu/vorstudium/"
            "master-computational-data-science.php"
        ),
        "html_filename": "kit_computational_data_science_msc.html",
    },
]

if __name__ == "__main__":
    configure_logging()

    project_root = Path(__file__).resolve().parents[3]

    for config in KIT_PROGRAMS:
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



