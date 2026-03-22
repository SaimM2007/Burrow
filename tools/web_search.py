from utils.logger import log


def search_faculty_pages(university: str, departments: list[str]) -> list[str]:
    """Return hardcoded verified faculty directory URLs for the given university."""
    from data.ai_universe import AI_RESEARCH_UNIVERSITIES

    uni_lower = university.lower()
    for uni in AI_RESEARCH_UNIVERSITIES:
        if uni["name"].lower() in uni_lower or uni_lower in uni["name"].lower():
            urls = uni.get("faculty_urls", [])
            log("web_search", f"Found {len(urls)} hardcoded faculty URLs for {uni['name']}")
            return urls

    log("web_search", f"No hardcoded URLs for {university}, skipping", level="warn")
    return []


def search_research_labs(university: str, interests: list[str]) -> list[str]:
    return []


def search_professor(name: str, university: str) -> dict:
    return {}


def web_search(query: str, config: dict, client=None) -> list[str]:
    return []