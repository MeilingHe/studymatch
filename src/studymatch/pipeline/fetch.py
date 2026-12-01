import requests

def fetch(url: str) -> str:
    response = requests.get(
        url,
        timeout=10,
        headers={
            "User-Agent":(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/151.0 Safari/537.36"
            )
        },
    )

    response.raise_for_status()

    return response.text