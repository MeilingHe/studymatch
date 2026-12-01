from pathlib import Path

import pytest

from studymatch.pipeline.tu_dresden import parse_program


def test_parse_tu_dresden_computer_science():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_dresden_computer_science_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://tu-dresden.de/studium/vor-dem-studium/"
        "studienangebot/sins/sins_studiengang"
        "?autoid=73&set_language=de"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Technische Universität Dresden"
    )
    assert program.university_short_name == "TU Dresden"
    assert program.program_name == "Computer Science"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "English"
    assert program.admission_type == "zulassungsfrei mit Eignungsfeststellung"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_tu_dresden_medieninformatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_dresden_medieninformatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://tu-dresden.de/studium/vor-dem-studium/"
        "studienangebot/sins/sins_studiengang"
        "?autoid=85&set_language=de"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Technische Universität Dresden"
    )
    assert program.university_short_name == "TU Dresden"
    assert program.program_name == "Medieninformatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German"
    assert program.admission_type == "zulassungsfrei mit Eignungsfeststellung"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_tu_dresden_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )