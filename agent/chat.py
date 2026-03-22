import json
import os
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt

from llm.ollama_client import OllamaClient
from tools.matcher import match_professors
from tools.emailer import draft_email
from tools.web_search import search_faculty_pages, search_research_labs
from tools.crawler import crawl_professors
from tools.scholar import search_scholar
from utils.reporter import save_report
from utils.logger import log

console = Console()

# heavy tools that require confirmation before running
HEAVY_TOOLS = {"search", "add_uni"}

CHAT_SYSTEM = """
You are Burrow, a local AI research opportunity agent. You help users find professors and research opportunities.

You have access to these tools:
- search: search for professors at a specific university (input: university name)
- search_all: search ALL universities in the built-in list at once (use when user says 'all unis', 'every university', 'search everything', etc)
- filter: filter current results by keyword (input: keyword like "NLP", "CV", "GNN")
- show: show current ranked professor list
- email: draft email for a professor (input: professor name)
- rerank: rerank results (input: "recency", "citations", or "match")
- save: save current results to report
- add_uni: add another university to search (input: university name)
- help: show available commands

IMPORTANT RULES:
- If the user wants to search ALL universities or everything, use: ACTION: search_all | INPUT: all
- For normal conversation, questions, or anything that doesn't need a tool: just reply normally, NO ACTION line
- Only output ACTION lines when the user is clearly asking you to DO something with a tool
- Never output an ACTION line for greetings, questions about yourself, or general chat
- Be casual and direct, like a smart assistant

Format when tool IS needed:
<your reply>
ACTION: <tool_name> | INPUT: <input>

Format when NO tool needed:
<just reply normally>
""".strip()


def parse_actions(response: str) -> tuple[str, list[dict]]:
    lines = response.strip().split("\n")
    reply_lines = []
    actions = []

    for line in lines:
        if line.strip().startswith("ACTION:"):
            try:
                parts = line.split("|")
                tool = parts[0].replace("ACTION:", "").strip()
                inp = parts[1].replace("INPUT:", "").strip() if len(parts) > 1 else ""
                actions.append({"tool": tool, "input": inp})
            except Exception:
                pass
        else:
            reply_lines.append(line)

    reply = "\n".join(reply_lines).strip()
    return reply, actions


def display_professors(professors: list[dict], limit: int = 10):
    if not professors:
        console.print("[yellow]No professors loaded yet. Try: search MIT[/yellow]")
        return

    table = Table(title=f"Top {min(limit, len(professors))} Professors", show_lines=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Name", style="bold cyan")
    table.add_column("Affiliation", style="white")
    table.add_column("Research Areas", style="green")
    table.add_column("Score", style="yellow", width=6)
    table.add_column("Email", style="dim")

    for i, prof in enumerate(professors[:limit], 1):
        areas = ", ".join((prof.get("research_areas") or [])[:3])
        affil = ", ".join((prof.get("affiliations") or []))[:40]
        table.add_row(
            str(i),
            prof.get("name", "Unknown"),
            affil or "N/A",
            areas or "N/A",
            str(prof.get("match_score", "?")),
            prof.get("email") or "not found",
        )

    console.print(table)


class BurrowChat:
    def __init__(self, client: OllamaClient, config: dict):
        self.client = client
        self.config = config
        self.professors: list[dict] = []
        self.filtered: list[dict] = []
        self.history: list[dict] = []
        self.searched_unis: list[str] = []

    CHECKPOINT_FILE = "data/checkpoint.json"

    def save_checkpoint(self):
        os.makedirs("data", exist_ok=True)
        with open(self.CHECKPOINT_FILE, "w") as f:
            json.dump({
                "professors": self.professors,
                "searched_unis": self.searched_unis,
            }, f)
        log("checkpoint", f"Saved {len(self.professors)} professors, {len(self.searched_unis)} unis done")

    def load_checkpoint(self) -> bool:
        if not os.path.exists(self.CHECKPOINT_FILE):
            return False
        try:
            with open(self.CHECKPOINT_FILE) as f:
                data = json.load(f)
            self.professors = data.get("professors", [])
            self.searched_unis = data.get("searched_unis", [])
            log("checkpoint", f"Resumed: {len(self.professors)} professors, {len(self.searched_unis)} unis already done")
            return True
        except Exception as e:
            log("checkpoint", f"Failed to load checkpoint: {e}", level="warn")
            return False

    def _current(self) -> list[dict]:
        return self.filtered if self.filtered else self.professors

    def handle_action(self, tool: str, inp: str):
        tool = tool.lower().strip()

        if tool == "search_all":
            from data.ai_universe import AI_RESEARCH_UNIVERSITIES
            console.print(f"\n[cyan]Searching all {len(AI_RESEARCH_UNIVERSITIES)} universities... this will take a while[/cyan]")
            for uni_info in AI_RESEARCH_UNIVERSITIES:
                if uni_info["name"] in self.searched_unis:
                    log("checkpoint", f"Skipping {uni_info['name']} (already done)")
                    continue
                self.handle_action("search", uni_info["name"])
            console.print(f"\n[bold green]Done. Total professors: {len(self.professors)}[/bold green]")
            display_professors(self._current())

        elif tool in ("search", "add_uni"):
            uni = inp.strip() or self.config["target"]["university"]
            console.print(f"\n[cyan]Searching {uni}... this may take a few minutes[/cyan]")
            depts = self.config["target"]["departments"]

            urls = search_faculty_pages(uni, depts)
            lab_urls = search_research_labs(uni, self.config["interests"])
            all_urls = list(set(urls + lab_urls))

            new_profs = []
            if all_urls:
                crawled = crawl_professors(all_urls, config=self.config, client=self.client)
                new_profs.extend(crawled)

            scholar_profs = {}
            # search_scholar(f"{uni} {depts[0]}", config=self.config, client=self.client)
            existing_names = {p.get("name", "").lower() for p in new_profs}
            new_profs.extend([p for p in scholar_profs if p.get("name", "").lower() not in existing_names])

            existing = {p.get("name", "").lower() for p in self.professors}
            added = [p for p in new_profs if p.get("name", "").lower() not in existing]
            self.professors.extend(added)
            self.searched_unis.append(uni)

            if self.professors:
                self.professors = match_professors("all", config=self.config, client=self.client, professors=self.professors)

            console.print(f"[green]Added {len(added)} professors from {uni}. Total: {len(self.professors)}[/green]")
            self.save_checkpoint()
            display_professors(self._current())

        elif tool == "filter":
            keyword = inp.lower().strip()
            self.filtered = [
                p for p in self.professors
                if keyword in " ".join(p.get("research_areas") or []).lower()
                or keyword in " ".join(p.get("recent_papers") or []).lower()
                or keyword in (p.get("bio") or "").lower()
                or keyword in (p.get("match_reason") or "").lower()
            ]
            console.print(f"[green]Filtered to {len(self.filtered)} professors matching '{keyword}'[/green]")
            display_professors(self.filtered)

        elif tool == "show":
            display_professors(self._current())

        elif tool == "email":
            name = inp.strip().lower()
            target = next((p for p in self._current() if name in p.get("name", "").lower()), None)
            if not target:
                console.print(f"[yellow]Can't find '{inp}'. Type 'show' to see names.[/yellow]")
                return
            drafted = draft_email("one", config=self.config, client=self.client, professors=[target])
            if drafted and drafted[0].get("email_draft_path"):
                with open(drafted[0]["email_draft_path"]) as f:
                    console.print(Panel(f.read(), title=f"Email — {target['name']}"))

        elif tool == "rerank":
            criterion = inp.lower().strip()
            if criterion == "recency":
                self.professors.sort(key=lambda p: len(p.get("recent_papers") or []), reverse=True)
            elif criterion == "citations":
                self.professors.sort(key=lambda p: p.get("citation_count") or 0, reverse=True)
            else:
                self.professors.sort(key=lambda p: p.get("match_score") or 0, reverse=True)
            self.filtered = []
            console.print(f"[green]Reranked by {criterion}[/green]")
            display_professors(self._current())

        elif tool == "save":
            path = save_report(self._current(), self.config)
            console.print(f"[green]Saved: {path}[/green]")

        elif tool == "help":
            console.print(Panel(
                "[bold]Commands:[/bold]\n\n"
                "• [cyan]search <uni>[/cyan] — search a university\n"
                "• [cyan]filter <keyword>[/cyan] — filter by topic\n"
                "• [cyan]show[/cyan] — show current results\n"
                "• [cyan]email <name>[/cyan] — draft cold email\n"
                "• [cyan]rerank recency|citations|match[/cyan]\n"
                "• [cyan]save[/cyan] — save report\n"
                "• [cyan]exit[/cyan] — quit\n\n"
                "Or just talk naturally.",
                title="Help"
            ))

    def chat(self, user_msg: str):
        # build messages with history for context
        messages = [{"role": "system", "content": CHAT_SYSTEM}]

        # add recent history (last 6 turns max to keep it fast)
        for h in self.history[-6:]:
            messages.append(h)

        # inject state context + current message
        state = (
            f"[State: {len(self.professors)} professors loaded, "
            f"searched: {', '.join(self.searched_unis) or 'none'}]\n"
            f"{user_msg}"
        )
        messages.append({"role": "user", "content": state})

        # stream the reply so it feels instant
        console.print(f"\n[bold green]Burrow:[/bold green] ", end="")
        full_response = ""
        try:
            for chunk in self.client.stream_generate(user_msg, system=CHAT_SYSTEM):
                token = chunk["message"]["content"]
                # don't print ACTION lines to terminal
                if "ACTION:" not in token:
                    console.print(token, end="")
                full_response += token
        except Exception:
            # fallback to non-streaming
            full_response = self.client.chat(messages)
            reply, _ = parse_actions(full_response)
            console.print(reply)

        console.print()  # newline after streamed response

        # now parse and run actions
        _, actions = parse_actions(full_response)
        for action in actions:
            self.handle_action(action["tool"], action["input"])

        self.history.append({"role": "user", "content": user_msg})
        self.history.append({"role": "assistant", "content": full_response})

    def run(self):
        console.print(Panel(
            "[bold green]🕳 Burrow[/bold green]\n"
            "[dim]Your local AI research agent. Talk naturally or type 'help'.\n"
            "Type 'exit' to quit.[/dim]",
            expand=False
        ))
        # auto-load checkpoint if exists
        if self.load_checkpoint():
            console.print(f"[green]Resumed from checkpoint: {len(self.professors)} professors across {len(self.searched_unis)} universities[/green]")

        while True:
            try:
                user_input = Prompt.ask("\n[bold cyan]you[/bold cyan]").strip()
            except (KeyboardInterrupt, EOFError):
                console.print("\n[dim]Later.[/dim]")
                break

            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "q"):
                console.print("[dim]Later.[/dim]")
                break

            self.chat(user_input)