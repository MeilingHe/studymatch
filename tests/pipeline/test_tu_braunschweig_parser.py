from pathlib import Path

import pytest

from studymatch.pipeline.tu_braunschweig import parse_program


def test_parse_tu_braunschweig_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_braunschweig_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu-braunschweig.de/"
        "studienangebot/informatik-master"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Technische Universität Braunschweig"
    )
    assert program.university_short_name == "TU Braunschweig"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German"
    assert program.admission_type == "zulassungsfrei"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_tu_braunschweig_data_science():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_braunschweig_data_science_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu-braunschweig.de/"
        "studienangebot/data-science-master"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Technische Universität Braunschweig"
    )
    assert program.university_short_name == "TU Braunschweig"
    assert program.program_name == "Data Science"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "English"
    assert program.admission_type == "zulassungsbeschränkt"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_tu_braunschweig_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )