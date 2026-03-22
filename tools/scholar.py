import semanticscholar as sch
import nest_asyncio
from utils.logger import log

def search_scholar(query: str, config: dict, client=None) -> list[dict]:
    """Search Semantic Scholar for professors/papers matching query."""
    log("scholar", f"Searching: {query}")

    try:
        import nest_asyncio
        nest_asyncio.apply()
        api = sch.SemanticScholar(timeout=10)
        results = api.search_paper(query, limit=10, fields=[
            "title", "authors", "year", "abstract", "url", "venue"
        ])
    except Exception as e:
        log("scholar", f"Search failed, skipping: {e}", level="warn")
        return []

    professors = {}
    for paper in results:
        if not paper.authors:
            continue
        for author in paper.authors:
            author_id = author.authorId
            if not author_id or author_id in professors:
                continue
            try:
                author_details = api.get_author(author_id, fields=[
                    "name", "affiliations", "paperCount",
                    "citationCount", "hIndex", "papers"
                ])
            except Exception:
                continue

            target_uni = config["target"]["university"].lower()
            affiliations = [a.lower() for a in (author_details.affiliations or [])]
            if not any(target_uni in aff for aff in affiliations):
                continue

            recent_papers = []
            if author_details.papers:
                for p in author_details.papers[:5]:
                    recent_papers.append(p.get("title", ""))

            professors[author_id] = {
                "name": author_details.name,
                "affiliations": author_details.affiliations or [],
                "paper_count": author_details.paperCount,
                "citation_count": author_details.citationCount,
                "h_index": author_details.hIndex,
                "recent_papers": recent_papers,
                "research_areas": [],
                "bio": "",
                "email": None,
                "lab_name": None,
                "lab_url": None,
                "source": "semantic_scholar",
                "scholar_id": author_id,
            }
            log("scholar", f"Found: {author_details.name}")

    result = list(professors.values())
    log("scholar", f"Total professors found: {len(result)}")
    return result