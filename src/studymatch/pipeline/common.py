def clean_text(value: str | None) -> str | None:
    if value is None:
        return None

    return " ".join(value.split())

def normalize_degree(value: str | None) -> str | None:
    if value is None:
        return None

    if value.startswith("Master of Science"):
        return "Master of Science"

    if value.startswith("Bachelor of Science"):
        return "Bachelor of Science"

    return value


def parse_integer(value: str | None) -> int | None:
    if value is None:
        return None

    digits = "".join(
        char for char in value if char.isdigit()
    )

    if not digits:
        return None

    return int(digits)


def normalize_language(value: str | None) -> str | None:
    if value is None:
        return None

    value = clean_text(value)

    if value is None:
        return None

    mapping = {
        "Englisch": "English",
        "Deutsch": "German",
        "Deutsch und Englisch": "German and English",
        "Deutsch, Englisch": "German and English",
        "Deutsch (in einzelnen Veranstaltungen Englisch)": (
            "German (some courses in English)"
        ),
    }

    if value in mapping:
        return mapping[value]

    if (
        value.startswith("Englisch C1")
        and "deutscher Sprache" in value
    ):
        return "English (some courses in German)"

    return value

def normalize_admission_type(
        value: str | None,
) -> str | None:
    if value is None:
        return None

    normalized = value.lower()

    if "keine zahlenmäßige zulassungsbeschränkung" in normalized:
        return "zulassungsfrei"

    if (
        "zulassungsfrei"
        in normalized
        and "eignungsfeststellung"
        in normalized
    ):
        return "zulassungsfrei mit Eignungsfeststellung"

    if "frei" in normalized or "kein nc" in normalized:
        return "zulassungsfrei"

    if "zulassungsbeschränkt" in normalized:
        return "zulassungsbeschränkt"

    if "eignungsverfahren" in normalized:
        return "eignungsverfahren"

    if "1. fachsemester:" in normalized and "ja" in normalized:
        return "zulassungsbeschränkt"

    if "1. fachsemester:" in normalized and "nein" in normalized:
        return "zulassungsfrei"

    return value


    return value

def normalize_start_semester(
    value: str | None,
) -> str | None:
    if value is None:
        return None

    normalized = value.lower()

    if "winter" in normalized and "sommer" in normalized:
        return "Sommer- und Wintersemester"

    if "winter" in normalized:
        return "Wintersemester"

    if "sommer" in normalized:
        return "Sommersemester"

    return value