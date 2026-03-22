import json
from rich.console import Console
from rich.panel import Panel

from llm.ollama_client import OllamaClient
from llm.prompts import PLANNER_SYSTEM, PLANNER_USER
from tools.scraper import scrape_professor_page
from tools.scholar import search_scholar
from tools.matcher import match_professors
from tools.emailer import draft_email
from tools.web_search import search_faculty_pages, search_research_labs
from tools.crawler import crawl_professors
from agent.memory import Memory
from utils.logger import log

console = Console()


class Orchestrator:
    def __init__(self, client: OllamaClient, config: dict):
        self.client = client
        self.config = config
        self.memory = Memory()
        self.interests = config["interests"]
        self.target = config["target"]

    def run(self, goal: str):
        university = self.target["university"]
        departments = self.target["departments"]

        console.print(Panel(
            f"[bold green]🕳 Burrow Agent Starting[/bold green]\n[dim]{goal}[/dim]"
        ))

        all_professors = []

        # ── step 1: web search for faculty + lab pages ──────────────────────
        console.rule("[cyan]Step 1: Discovering Faculty & Lab Pages[/cyan]")
        faculty_urls = search_faculty_pages(university, departments)
        lab_urls = search_research_labs(university, self.interests)
        all_urls = list(set(faculty_urls + lab_urls))
        log("orchestrator", f"Total URLs to crawl: {len(all_urls)}")

        # ── step 2: deep crawl all discovered pages ──────────────────────────
        console.rule("[cyan]Step 2: Deep Crawling Pages[/cyan]")
        if all_urls:
            crawled_profs = crawl_professors(all_urls, config=self.config, client=self.client)
            all_professors.extend(crawled_profs)
            self.memory.professor_pool.extend(crawled_profs)
            log("orchestrator", f"Crawl found {len(crawled_profs)} professors")
        else:
            log("orchestrator", "No URLs found from web search", level="warn")

        # ── step 3: semantic scholar as supplementary source ─────────────────
        console.rule("[cyan]Step 3: Supplementing with Semantic Scholar[/cyan]")
        for dept in departments[:2]:
            query = f"{university} {dept}"
            scholar_profs = search_scholar(query, config=self.config, client=self.client)
            # dedupe by name
            existing_names = {p.get("name", "").lower() for p in all_professors}
            new_profs = [p for p in scholar_profs if p.get("name", "").lower() not in existing_names]
            all_professors.extend(new_profs)
            log("orchestrator", f"Scholar added {len(new_profs)} new professors")

        log("orchestrator", f"Total professor pool: {len(all_professors)}")

        # ── step 4: match ────────────────────────────────────────────────────
        console.rule("[cyan]Step 4: Matching to Your Interests[/cyan]")
        matched = match_professors("all", config=self.config, client=self.client, professors=all_professors)

        # ── step 5: draft emails ─────────────────────────────────────────────
        console.rule("[cyan]Step 5: Drafting Cold Emails[/cyan]")
        final = draft_email("top", config=self.config, client=self.client, professors=matched)

        console.print(Panel(
            f"[bold green]✓ Burrow finished.[/bold green]\n"
            f"[dim]Professors found:[/dim] {len(matched)}\n"
            f"[dim]Emails drafted:[/dim] {len(final)}\n"
            f"Check [bold]data/[/bold] and [bold]reports/[/bold] for output."
        ))
        return matched
