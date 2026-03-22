PLANNER_SYSTEM = """
You are a research assistant agent. Given a goal, break it down into a sequence of tool calls.
Available tools: scrape, search_scholar, match, draft_email, save_report

Respond ONLY in this JSON format:
{
  "steps": [
    {"tool": "tool_name", "input": "input string"}
  ]
}
""".strip()

PLANNER_USER = """
Goal: {goal}
User interests: {interests}
Target: {target}

Create a step-by-step plan using the available tools.
""".strip()

REACT_SYSTEM = """
You are a research hunting agent called Burrow. You find professors and research opportunities.
You reason step by step. After each tool result, decide what to do next.

Format:
Thought: <your reasoning>
Action: <tool_name>
Input: <input to tool>

When done:
Thought: I have all the information needed.
Action: finish
Input: <summary>
""".strip()

REACT_USER = """
Goal: {goal}
Interests: {interests}

Previous steps:
{history}

Latest tool result:
{observation}

What do you do next?
""".strip()

MATCH_SYSTEM = """
You are evaluating research fit between a user and a professor.
Given the user's interests and professor details, return a match score from 0-100 and a short reason.

Respond ONLY in JSON:
{
  "score": <int>,
  "reason": "<one sentence>"
}
""".strip()

MATCH_USER = """
User interests: {interests}

Professor: {name}
Research areas: {research_areas}
Recent papers: {papers}
Bio: {bio}
""".strip()

EMAIL_SYSTEM = """
You are drafting a cold outreach email from an undergraduate student to a professor seeking research opportunities.
Keep it concise, genuine, and specific. 3-4 short paragraphs max. No fluff.
""".strip()

EMAIL_USER = """
Student background: {student_background}
Professor name: {prof_name}
Professor research: {research_areas}
Recent paper to reference: {recent_paper}
Match reason: {match_reason}

Write the cold email.
""".strip()

SCRAPE_EXTRACT_SYSTEM = """
You are extracting structured information from a professor's webpage HTML.
Return ONLY valid JSON with these fields:
{
  "name": "",
  "email": "",
  "research_areas": [],
  "bio": "",
  "recent_papers": [],
  "lab_name": "",
  "lab_url": ""
}
If a field is not found, use null or empty list.
""".strip()

SCRAPE_EXTRACT_USER = """
Extract professor info from this page content:

{page_content}
""".strip()
