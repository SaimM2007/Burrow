import asyncio
import json
import re
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from llm.prompts import SCRAPE_EXTRACT_SYSTEM
from utils.logger import log


# broad patterns for individual prof profile links
PROF_LINK_PATTERNS = [
    r"/people/[^/]+/?$",     # /people/john-doe
    r"/faculty/[^/]+/?$",    # /faculty/john-doe
    r"/person/[^/]+/?$",     # /person/john-doe
    r"/profile/[^/]+/?$",    # /profile/john-doe
    r"/user/[^/]+/?$",       # /user/john-doe
    r"/~[^/]+/?$",           # /~jdoe
    r"/researcher/[^/]+/?$",
    r"/staff/[^/]+/?$",
    r"/member/[^/]+/?$",
    r"/directory/[^/]+/?$",
]

# fallback: any URL with a name-like slug after a known keyword
NAME_SLUG_PATTERN = re.compile(
    r"/(people|faculty|person|profile|staff|researcher|member|directory)/([a-z0-9\-_]+)/?$",
    re.IGNORECASE
)

SKIP_PATTERNS = [
    "login", "logout", "signin", "signup", "search", "news",
    "events", "calendar", "donate", "giving", "apply", "admission",
    ".pdf", ".jpg", ".png", ".docx", "mailto:", "javascript:",
    "?", "#", "twitter.com", "linkedin.com", "facebook.com",
]


def is_prof_link(url: str) -> bool:
    url_lower = url.lower()
    if any(skip in url_lower for skip in SKIP_PATTERNS):
        return False
    # check explicit patterns
    for pat in PROF_LINK_PATTERNS:
        if re.search(pat, url_lower):
            return True
    # check name slug fallback
    if NAME_SLUG_PATTERN.search(url):
        return True
    return False


def is_listing_page(url: str) -> bool:
    url_lower = url.lower()
    return any(kw in url_lower for kw in [
        "faculty", "people", "directory", "staff", "researchers", "members", "person"
    ])


async def crawl_page(url: str, config: dict) -> tuple[str, list[str]]:
    crawl_config = CrawlerRunConfig(
        word_count_threshold=5,
        excluded_tags=["nav", "footer", "script", "style"],
        exclude_external_links=False,
        process_iframes=False,
    )

    try:
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url, config=crawl_config)
            if not result.success:
                log("crawler", f"Failed: {url}", level="warn")
                return "", []

            content = result.markdown or ""
            links = []
            if result.links:
                # get both internal and external links
                for link_type in ("internal", "external"):
                    for link in result.links.get(link_type, []):
                        href = link.get("href", "")
                        if href and not any(s in href.lower() for s in SKIP_PATTERNS):
                            links.append(href)

            return content[:6000], links
    except Exception as e:
        log("crawler", f"Error crawling {url}: {e}", level="error")
        return "", []


async def deep_crawl_faculty(urls: list[str], config: dict, client, max_pages: int = 40) -> list[dict]:
    visited = set()
    prof_urls = set()
    all_professors = []

    log("crawler", f"Starting deep crawl of {len(urls)} seed URLs")

    # pass 1: crawl listing pages to find individual prof links
    for url in urls[:15]:
        if url in visited:
            continue
        visited.add(url)

        log("crawler", f"Crawling listing page: {url}")
        content, links = await crawl_page(url, config)

        for link in links:
            if link not in visited and is_prof_link(link):
                prof_urls.add(link)
                log("crawler", f"Found prof link: {link}")

        # if seed URL itself looks like a prof page
        if is_prof_link(url):
            prof_urls.add(url)

    log("crawler", f"Discovered {len(prof_urls)} professor profile URLs")

    if not prof_urls:
        log("crawler", "No prof links found — trying to extract directly from listing pages", level="warn")
        # fallback: extract from the listing pages directly
        for url in list(visited)[:5]:
            content, _ = await crawl_page(url, config)
            if content.strip():
                from llm.prompts import SCRAPE_EXTRACT_USER
                prompt = SCRAPE_EXTRACT_USER.format(page_content=content[:4000])
                raw = client.generate(prompt, system=SCRAPE_EXTRACT_SYSTEM)
                try:
                    clean = raw.strip().strip("```json").strip("```").strip()
                    prof = json.loads(clean)
                    if prof.get("name"):
                        prof["source_url"] = url
                        all_professors.append(prof)
                        log("crawler", f"Extracted from listing: {prof.get('name')}")
                except Exception:
                    pass
        return all_professors

    # pass 2: crawl individual prof pages
    sem = asyncio.Semaphore(config["scraping"]["max_concurrent"])

    async def extract_prof(url: str) -> dict | None:
        async with sem:
            if url in visited:
                return None
            visited.add(url)

            log("crawler", f"Extracting prof: {url}")
            content, _ = await crawl_page(url, config)
            if not content.strip():
                return None

            from llm.prompts import SCRAPE_EXTRACT_USER
            prompt = SCRAPE_EXTRACT_USER.format(page_content=content[:4000])
            raw = client.generate(prompt, system=SCRAPE_EXTRACT_SYSTEM)

            try:
                clean = raw.strip().strip("```json").strip("```").strip()
                prof = json.loads(clean)
                if prof.get("name"):
                    prof["source_url"] = url
                    log("crawler", f"Extracted: {prof.get('name')}")
                    return prof
            except Exception:
                pass
            return None

    tasks = [extract_prof(url) for url in list(prof_urls)[:max_pages]]
    results = await asyncio.gather(*tasks)

    for r in results:
        if r and r.get("name"):
            all_professors.append(r)

    log("crawler", f"Extracted {len(all_professors)} professors from crawl")
    return all_professors


def crawl_professors(urls: list[str], config: dict, client) -> list[dict]:
    return asyncio.run(deep_crawl_faculty(urls, config, client))