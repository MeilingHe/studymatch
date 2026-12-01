import pytest

from pathlib import Path

from studymatch.pipeline.tu_berlin import parse_program


def test_parse_tu_berlin_computer_science():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_berlin_computer_science_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu.berlin/studieren/studienangebot/"
        "gesamtes-studienangebot/studiengang/"
        "computer-science-informatik-m-sc"
    )

    program = parse_program(html, source_url)

    assert program.university == "Technische Universität Berlin"
    assert program.university_short_name == "TU Berlin"
    assert program.program_name == "Computer Science (Informatik)"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Sommer- und Wintersemester"
    assert program.language == "English"
    assert program.admission_type == "zulassungsfrei"
    assert program.source_url == source_url

def test_parse_tu_berlin_computer_engineering():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tu_berlin_computer_engineering_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tu.berlin/studieren/studienangebot/"
        "gesamtes-studienangebot/studiengang/"
        "computer-engineering-m-sc"
    )

    program = parse_program(html, source_url)

    assert program.university == "Technische Universität Berlin"
    assert program.university_short_name == "TU Berlin"
    assert program.program_name == "Computer Engineering"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Sommer- und Wintersemester"
    assert program.language == "German"
    assert program.admission_type == "zulassungsfrei"
    assert program.source_url == source_url

def test_parse_tu_berlin_program_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(ValueError, match="Program title not found"):
        parse_program(html, "https://example.com")