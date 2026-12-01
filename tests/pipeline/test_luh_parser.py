from pathlib import Path

import pytest

from studymatch.pipeline.luh import parse_program


def test_parse_luh_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "luh_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.uni-hannover.de/studium/"
        "studienangebot/info/studiengang/detail/informatik-1"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Leibniz Universität Hannover"
    )
    assert program.university_short_name == "LUH"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German and English"
    assert program.admission_type == "zulassungsbeschränkt"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_luh_technische_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "luh_technische_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.uni-hannover.de/studium/"
        "studienangebot/info/studiengang/detail/technische-informatik-1"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Leibniz Universität Hannover"
    )
    assert program.university_short_name == "LUH"
    assert program.program_name == "Technische Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German and English"
    assert program.admission_type == "zulassungsfrei"
    assert program.application_deadline is None
    assert program.source_url == source_url


def test_parse_luh_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )