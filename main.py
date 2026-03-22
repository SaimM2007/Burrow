import yaml
import argparse
from rich.console import Console
from rich.panel import Panel

from llm.ollama_client import OllamaClient
from agent.orchestrator import Orchestrator
from agent.chat import BurrowChat
from tools.scraper import scrape_professor_page
from tools.matcher import match_professors
from tools.emailer import draft_email
from tools.web_search import search_faculty_pages, search_research_labs
from tools.crawler import crawl_professors
from tools.scholar import search_scholar
from utils.reporter import save_report
from utils.logger import log
from data.ai_universe import AI_SUBFIELDS, AI_RESEARCH_UNIVERSITIES

console = Console()


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def run_full_pipeline(config: dict, client: OllamaClient, target_unis: list[dict] = None):
    """Auto pipeline — searches all unis, matches, drafts emails, saves report."""
    unis = target_unis or [config["target"]]

    # expand interests to include all AI subfields for broader coverage
    all_interests = list(set(config["interests"] + AI_SUBFIELDS))
    config_expanded = {**config, "interests": all_interests}

    all_professors = []

    for uni_info in unis:
        uni_name = uni_info["name"] if isinstance(uni_info, dict) else uni_info
        depts = uni_info.get("departments", config["target"]["departments"]) if isinstance(uni_info, dict) else config["target"]["departments"]

        console.rule(f"[cyan]Searching: {uni_name}[/cyan]")

        faculty_urls = search_faculty_pages(uni_name, depts)
        lab_urls = search_research_labs(uni_name, config["interests"])
        all_urls = list(set(faculty_urls + lab_urls))

        if all_urls:
            crawled = crawl_professors(all_urls, config=config, client=client)
            all_professors.extend(crawled)

        for dept in depts[:2]:
            scholar_profs = search_scholar(f"{uni_name} {dept}", config=config, client=client)
            existing = {p.get("name", "").lower() for p in all_professors}
            all_professors.extend([p for p in scholar_profs if p.get("name", "").lower() not in existing])

    log("main", f"Total professors found: {len(all_professors)}")

    console.rule("[cyan]Matching to Your Interests[/cyan]")
    matched = match_professors("all", config=config, client=client, professors=all_professors)

    console.rule("[cyan]Drafting Cold Emails[/cyan]")
    draft_email("top", config=config, client=client, professors=matched)

    console.rule("[cyan]Saving Report[/cyan]")
    report_path = save_report(matched, config)

    console.print(Panel(
        f"[bold green]✓ Done![/bold green]\n"
        f"[dim]Professors:[/dim] {len(matched)}\n"
        f"[dim]Report:[/dim] {report_path}",
        expand=False
    ))
    return matched


def main():
    parser = argparse.ArgumentParser(description="🕳 Burrow — local AI research opportunity agent")
    parser.add_argument("--chat", action="store_true", help="Start interactive chat mode")
    parser.add_argument("--all", action="store_true", help="Search ALL major AI research universities")
    parser.add_argument("--goal", type=str, default="Find AI/ML professors for undergraduate research")
    parser.add_argument("--scrape", type=str, default=None, help="Manually scrape a specific URL")
    parser.add_argument("--config", type=str, default="config.yaml")
    args = parser.parse_args()

    config = load_config(args.config)
    client = OllamaClient(
        model=config["ollama"]["model"],
        base_url=config["ollama"]["base_url"],
        temperature=config["ollama"]["temperature"],
    )

    if args.chat:
        # interactive chat mode
        chat = BurrowChat(client=client, config=config)
        chat.run()

    elif args.scrape:
        profs = crawl_professors([args.scrape], config=config, client=client)
        if not profs:
            profs = scrape_professor_page(args.scrape, config=config, client=client)
        matched = match_professors("all", config=config, client=client, professors=profs)
        draft_email("top", config=config, client=client, professors=matched)
        save_report(matched, config)

    elif args.all or config.get("search_all_ai_unis"):
        # search every major AI research university
        log("main", f"Searching {len(AI_RESEARCH_UNIVERSITIES)} universities")
        run_full_pipeline(config, client, target_unis=AI_RESEARCH_UNIVERSITIES)

    else:
        # just search the university in config
        orchestrator = Orchestrator(client=client, config=config)
        matched = orchestrator.run(args.goal)
        save_report(matched, config)


if __name__ == "__main__":
    main()
