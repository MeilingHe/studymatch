import pytest
from pathlib import Path

from studymatch.pipeline.tu_darmstadt import parse_program


def test_parse_tu_darmstadt_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_darmstadt_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu-darmstadt.de/studieren/studieninteressierte/"
        "studienangebot_studiengaenge/studiengang_184129.de.jsp"
    )

    program = parse_program(html, source_url)

    assert program.university == (
        "Technische Universität Darmstadt"
    )
    assert program.university_short_name == "TU Darmstadt"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German (some courses in English)"
    assert (
        program.admission_type
        == "zulassungsfrei"
    )
    assert program.application_deadline is None

    assert program.source_url == source_url

def test_parse_tu_darmstadt_it_security():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_darmstadt_it_security_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu-darmstadt.de/studieren/studieninteressierte/"
        "studienangebot_studiengaenge/studiengang_341504.de.jsp"
    )

    program = parse_program(html, source_url)

    assert program.university == (
        "Technische Universität Darmstadt"
    )
    assert program.university_short_name == "TU Darmstadt"
    assert program.program_name == "IT Security"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "English (some courses in German)"
    assert (
        program.admission_type
        == "zulassungsfrei"
    )
    assert program.application_deadline is None

    assert program.source_url == source_url

def test_parse_tu_darmstadt_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )