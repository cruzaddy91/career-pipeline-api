"""Client for the USAJOBS Search API (https://developer.usajobs.gov/).

USAJOBS authenticates with two request headers rather than a query parameter or OAuth token:

- ``Authorization-Key``: the API key issued to your account.
- ``User-Agent``: the email address you registered with USAJOBS.
- ``Host``: must be ``data.usajobs.gov``.

This client keeps the raw HTTP details in one place and returns plain, normalized dictionaries
so the rest of the application never depends on USAJOBS' response shape.

AWS analog: the credentials this client reads come from configuration (Secrets Manager / SSM in
the cloud). The client itself is just an outbound HTTPS call; no AWS service is involved.
"""

from typing import Any

import httpx

from career_pipeline.config import get_settings

USAJOBS_SEARCH_URL = "https://data.usajobs.gov/api/search"


class USAJOBSConfigError(RuntimeError):
    """Raised when the USAJOBS credentials are not configured."""


def _headers() -> dict[str, str]:
    """Build the required auth headers, failing clearly if credentials are missing."""

    settings = get_settings()
    if not settings.usajobs_api_key or not settings.usajobs_user_agent:
        raise USAJOBSConfigError(
            "USAJOBS_API_KEY and USAJOBS_USER_AGENT must be set in .env. "
            "Request a free key at https://developer.usajobs.gov/."
        )
    return {
        "Authorization-Key": settings.usajobs_api_key,
        "User-Agent": settings.usajobs_user_agent,
        "Host": "data.usajobs.gov",
    }


def _normalize(item: dict[str, Any]) -> dict[str, Any]:
    """Reduce a USAJOBS result item to the fields this application stores.

    The USAJOBS payload nests the useful fields under ``MatchedObjectDescriptor``. We pull out
    only what maps to our JobPosting model and ignore the rest.
    """

    descriptor = item.get("MatchedObjectDescriptor", {})
    locations = descriptor.get("PositionLocationDisplay")
    return {
        "source": "usajobs",
        "source_id": str(item.get("MatchedObjectId", "")),
        "title": descriptor.get("PositionTitle", ""),
        "organization": descriptor.get("OrganizationName"),
        "location": locations,
        "url": descriptor.get("PositionURI"),
        "posted_at": descriptor.get("PublicationStartDate"),
    }


def search(keyword: str, location: str | None = None, results_per_page: int = 25) -> list[dict]:
    """Search USAJOBS and return a list of normalized posting dictionaries.

    A synchronous httpx call keeps this simple and correct; callers run it from a threadpool
    endpoint so the event loop is never blocked.
    """

    params: dict[str, str | int] = {
        "Keyword": keyword,
        "ResultsPerPage": results_per_page,
    }
    if location:
        params["LocationName"] = location

    with httpx.Client(timeout=15.0) as client:
        response = client.get(USAJOBS_SEARCH_URL, headers=_headers(), params=params)
        response.raise_for_status()
        payload = response.json()

    items = payload.get("SearchResult", {}).get("SearchResultItems", [])
    return [_normalize(item) for item in items]
