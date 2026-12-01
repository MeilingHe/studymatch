import pytest
from pathlib import Path

from studymatch.pipeline.rwth_aachen import parse_program


def test_parse_rwth_aachen_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "rwth_aachen_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/"
        "studiengaenge/liste-aktuelle-studiengaenge/"
        "studiengangbeschreibung/~bcfg/informatik-m-sc/"
    )

    program = parse_program(html, source_url)

    assert program.university == "RWTH Aachen University"
    assert program.university_short_name == "RWTH Aachen"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Sommer- und Wintersemester"
    assert program.language == "German and English"
    assert program.admission_type == "zulassungsfrei"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_rwth_aachen_software_systems_engineering():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "rwth_aachen_software_systems_engineering_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/"
        "studiengaenge/liste-aktuelle-studiengaenge/"
        "studiengangbeschreibung/~bnhr/"
        "software-systems-engineering-m-sc/"
    )

    program = parse_program(html, source_url)

    assert program.university == "RWTH Aachen University"
    assert program.university_short_name == "RWTH Aachen"
    assert program.program_name == "Software Systems Engineering"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Wintersemester"
    assert program.language == "English"
    assert program.admission_type == "zulassungsfrei"
    assert program.application_deadline is None
    assert program.source_url == source_url

def test_parse_rwth_aachen_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )