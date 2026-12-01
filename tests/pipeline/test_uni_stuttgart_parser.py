from pathlib import Path

import pytest

from studymatch.pipeline.uni_stuttgart import parse_program


def test_parse_uni_stuttgart_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "uni_stuttgart_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.uni-stuttgart.de/"
        "studium/studienangebot/Informatik-M.Sc./"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Universität Stuttgart"
    )
    assert program.university_short_name == "Uni Stuttgart"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German"
    assert program.admission_type is None
    assert program.application_deadline == "Wintersemester: 15. Mai – 15. Juli; Sommersemester: 1. Dezember – 15. Januar"
    assert program.source_url == source_url

def test_parse_uni_stuttgart_software_engineering():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "uni_stuttgart_software_engineering_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.uni-stuttgart.de/"
        "studium/studienangebot/Software-Engineering-M.Sc.-00001/"
    )

    program = parse_program(
        html,
        source_url,
    )

    assert program.university == (
        "Universität Stuttgart"
    )
    assert program.university_short_name == "Uni Stuttgart"
    assert program.program_name == "Software Engineering"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits is None
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German"
    assert program.admission_type is None
    assert program.application_deadline == "Wintersemester: 15. Mai – 15. Juli; Sommersemester: 1. Dezember – 15. Januar"
    assert program.source_url == source_url

def test_parse_uni_stuttgart_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )