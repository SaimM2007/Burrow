import json
import os
from datetime import datetime
from utils.logger import log


def save_report(professors: list[dict], config: dict):
    """Save full professor data as JSON and a readable markdown report."""
    os.makedirs(config["output"]["reports_dir"], exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # save raw JSON
    json_path = config["output"]["professors_json"]
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w") as f:
        json.dump(professors, f, indent=2)
    log("report", f"Saved JSON: {json_path}")

    # save markdown report
    md_path = os.path.join(config["output"]["reports_dir"], f"results_{timestamp}.md")
    with open(md_path, "w") as f:
        f.write(f"# Burrow — Research Opportunity Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"**Total professors found:** {len(professors)}\n\n")
        f.write("---\n\n")

        for i, prof in enumerate(professors, 1):
            score = prof.get("match_score", 0)
            f.write(f"## {i}. {prof.get('name', 'Unknown')} — Score: {score}/100\n\n")

            if prof.get("affiliations"):
                f.write(f"**Affiliation:** {', '.join(prof['affiliations'])}\n\n")
            if prof.get("email"):
                f.write(f"**Email:** {prof['email']}\n\n")
            if prof.get("lab_name"):
                f.write(f"**Lab:** {prof['lab_name']}\n\n")
            if prof.get("lab_url"):
                f.write(f"**Lab URL:** {prof['lab_url']}\n\n")
            if prof.get("source_url"):
                f.write(f"**Profile URL:** {prof['source_url']}\n\n")
            if prof.get("research_areas"):
                f.write(f"**Research Areas:** {', '.join(prof['research_areas'])}\n\n")
            if prof.get("recent_papers"):
                f.write(f"**Recent Papers:**\n")
                for paper in prof["recent_papers"][:5]:
                    f.write(f"- {paper}\n")
                f.write("\n")
            if prof.get("h_index"):
                f.write(f"**h-index:** {prof['h_index']} | **Citations:** {prof.get('citation_count', 'N/A')}\n\n")
            if prof.get("match_reason"):
                f.write(f"**Why it fits:** {prof['match_reason']}\n\n")
            if prof.get("email_draft_path"):
                f.write(f"**Email draft:** `{prof['email_draft_path']}`\n\n")
            f.write("---\n\n")

    log("report", f"Saved markdown report: {md_path}")
    return md_path
