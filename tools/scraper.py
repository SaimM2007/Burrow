import httpx
import json
from bs4 import BeautifulSoup
from llm.prompts import SCRAPE_EXTRACT_SYSTEM, SCRAPE_EXTRACT_USER
from utils.logger import log


def scrape_professor_page(url: str, config: dict, client) -> list[dict]:
    """Scrape a professor or lab page and extract structured info via LLM."""
    log("scraper", f"Scraping: {url}")

    headers = {"User-Agent": config["scraping"]["user_agent"]}
    timeout = config["scraping"]["timeout"]

    try:
        response = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
    except Exception as e:
        log("scraper", f"Failed to fetch {url}: {e}", level="error")
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    # strip scripts/styles
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    text = "\n".join(line for line in text.splitlines() if line.strip())
    text = text[:4000]  # keep within context

    prompt = SCRAPE_EXTRACT_USER.format(page_content=text)
    raw = client.generate(prompt, system=SCRAPE_EXTRACT_SYSTEM)

    try:
        clean = raw.strip().strip("```json").strip("```").strip()
        prof = json.loads(clean)
        prof["source_url"] = url
        log("scraper", f"Extracted: {prof.get('name', 'Unknown')}")
        return [prof]
    except Exception as e:
        log("scraper", f"LLM extraction failed: {e}", level="warn")
        return []


def scrape_department_page(dept_url: str, config: dict, client) -> list[dict]:
    """Scrape a department faculty listing and extract all professor profile links."""
    log("scraper", f"Scraping department page: {dept_url}")

    headers = {"User-Agent": config["scraping"]["user_agent"]}
    timeout = config["scraping"]["timeout"]

    try:
        response = httpx.get(dept_url, headers=headers, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
    except Exception as e:
        log("scraper", f"Failed to fetch department page: {e}", level="error")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.find_all("a", href=True)

    # heuristic: find links likely to be faculty profile pages
    prof_links = []
    for link in links:
        href = link["href"]
        text = link.get_text(strip=True)
        if any(kw in href.lower() for kw in ["faculty", "people", "profile", "~", "homepage"]):
            if href.startswith("http"):
                prof_links.append(href)
            elif href.startswith("/"):
                from urllib.parse import urlparse
                base = urlparse(dept_url)
                prof_links.append(f"{base.scheme}://{base.netloc}{href}")

    prof_links = list(set(prof_links))[:20]  # cap at 20
    log("scraper", f"Found {len(prof_links)} potential profile links")

    all_profs = []
    for link in prof_links:
        profs = scrape_professor_page(link, config, client)
        all_profs.extend(profs)

    return all_profs
