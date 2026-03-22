import os
from llm.prompts import EMAIL_SYSTEM, EMAIL_USER
from utils.logger import log


STUDENT_BACKGROUND = """
First-year undergraduate student at Rutgers University pursuing dual B.S. degrees in Computer Science 
and Data Science. Experience includes building MCP servers for LLM tool-calling, ETL pipelines with 
PostgreSQL, graph neural networks (GraphSAGE), computer vision (YOLOv8), and agentic AI systems. 
Participated in multiple hackathons building real ML systems under time pressure.
"""


def draft_email(input_str: str, config: dict, client, professors: list[dict] = None) -> list[dict]:
    """Draft personalized cold outreach emails for top matched professors."""
    if not professors:
        log("emailer", "No professors to draft emails for", level="warn")
        return []

    emails_dir = config["output"]["emails_dir"]
    os.makedirs(emails_dir, exist_ok=True)

    # only draft for top matches
    top_profs = [p for p in professors if p.get("match_score", 0) >= 40][:5]
    log("emailer", f"Drafting emails for {len(top_profs)} professors")

    drafted = []
    for prof in top_profs:
        name = prof.get("name", "Professor")
        areas = ", ".join(prof.get("research_areas") or [])
        recent_paper = (prof.get("recent_papers") or ["your recent work"])[0]
        match_reason = prof.get("match_reason", "shared research interests")

        prompt = EMAIL_USER.format(
            student_background=STUDENT_BACKGROUND.strip(),
            prof_name=name,
            research_areas=areas or "your research area",
            recent_paper=recent_paper,
            match_reason=match_reason,
        )

        log("emailer", f"Drafting email for {name}...")
        email_body = client.generate(prompt, system=EMAIL_SYSTEM)

        # save to file
        safe_name = name.replace(" ", "_").replace("/", "_")
        filepath = os.path.join(emails_dir, f"{safe_name}.txt")
        with open(filepath, "w") as f:
            f.write(f"To: {prof.get('email') or '[email not found]'}\n")
            f.write(f"Subject: Undergraduate Research Opportunity Inquiry\n\n")
            f.write(email_body)

        prof["email_draft_path"] = filepath
        drafted.append(prof)
        log("emailer", f"Saved: {filepath}")

    return drafted
