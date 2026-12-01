import pytest
from pathlib import Path

from studymatch.pipeline.kit import parse_program


def test_parse_kit_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "kit_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.sle.kit.edu/vorstudium/"
        "master-informatik.php"
    )

    program = parse_program(html, source_url)

    assert program.university == (
        "Karlsruher Institut für Technologie"
    )
    assert program.university_short_name == "KIT"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "German"
    assert (
        program.admission_type
        == "zulassungsbeschränkt"
    )
    assert (
        program.application_deadline
        == (
            "Wintersemester: 15. Juli; "
            "Sommersemester: 15. Januar"
        )
    )
    assert program.source_url == source_url

def test_parse_kit_computational_data_science():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "kit_computational_data_science_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.sle.kit.edu/vorstudium/"
        "master-computational-data-science.php"
    )

    program = parse_program(html, source_url)

    assert program.university == (
        "Karlsruher Institut für Technologie"
    )
    assert program.university_short_name == "KIT"
    assert program.program_name == "Computational and Data Science"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert (
        program.start_semester
        == "Sommer- und Wintersemester"
    )
    assert program.language == "English"
    assert (
        program.admission_type
        == "zulassungsfrei"
    )
    assert (
        program.application_deadline
        == (
            "Wintersemester: 15. Juli; "
            "Sommersemester: 15. Januar"
        )
    )
    assert program.source_url == source_url

def test_parse_kit_without_title():
    html = "<html><body></body></html>"

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )