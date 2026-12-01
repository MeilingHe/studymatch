from pathlib import Path
from studymatch.pipeline.tum import parse_program
import pytest

def test_parse_tum_informatik():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tum_informatik_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tum.de/studium/studienangebot/detail/"
        "informatik-master-of-science-msc"
    )

    program = parse_program(html, source_url)

    assert program.university == "Technische Universität München"
    assert program.university_short_name == "TUM"
    assert program.program_name == "Informatik"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Sommer- und Wintersemester"
    assert program.language == "English"
    assert (
        program.admission_type
        == "eignungsverfahren"
    )
    assert (
        program.application_deadline
        == "Wintersemester: 01.02. – 31.05. "
           "Sommersemester: 01.10. – 30.11."
    )
    assert program.source_url == source_url

def test_parse_tum_data_engineering_analytics():
    fixture_path = (
        Path(__file__).parent.parent
        / "fixtures"
        / "tum_data_engineering_analytics_msc.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    source_url = (
        "https://www.tum.de/studium/studienangebot/detail/"
        "data-engineering-and-analytics-master-of-science-msc"
    )

    program = parse_program(html, source_url)

    assert program.university == "Technische Universität München"
    assert program.university_short_name == "TUM"
    assert program.program_name == "Data Engineering and Analytics"
    assert program.degree == "Master of Science"
    assert program.duration_semesters == 4
    assert program.credits == 120
    assert program.start_semester == "Sommer- und Wintersemester"
    assert program.language == "English"
    assert (
        program.admission_type
        == "eignungsverfahren"
    )
    assert (
        program.application_deadline
        == "Wintersemester: 01.02. – 31.05. "
           "Sommersemester: 01.10. – 30.11."
    )
    assert program.source_url == source_url

def test_parse_tum_program_without_title():
    html = """
    <html>
        <body>
            <p class="roofline">
                Master of Science (M.Sc.)
            </p>
        </body>
    </html>
    """

    with pytest.raises(
        ValueError,
        match="Program title not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )

def test_parse_tum_program_without_degree():
    html = """
    <html>
        <body>
            <h1 class="h-display">Informatik</h1>
        </body>
    </html>
    """

    with pytest.raises(
        ValueError,
        match="Program degree not found",
    ):
        parse_program(
            html,
            "https://example.com",
        )