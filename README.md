# 🕳 burrow

A fully local, agentic AI research opportunity hunter. Give it a goal — it finds professors across 50 top research universities, ranks them by fit, and drafts cold outreach emails. No cloud APIs. No data leaving your machine.

---

## What it does

- **Crawls** verified faculty directory pages across 50 major AI research universities
- **Extracts** structured professor profiles (name, email, lab, research areas, recent papers)
- **Matches** professors to your interests using local embeddings + LLM re-ranking
- **Drafts** personalized cold outreach emails for top matches
- **Chat interface** — talk to it naturally, ask questions, filter results, request emails
- **Checkpoint system** — saves progress after every university so crashes don't lose work

---

## Setup

**Requirements:** Python 3.10+, [Ollama](https://ollama.com) installed and running
```bash
git clone https://github.com/yourusername/burrow
cd burrow
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
crawl4ai-setup
ollama pull qwen3:8b
```

Edit `config.yaml` with your interests and target university.

---

## Usage
```bash
# interactive chat mode
python main.py --chat

# auto search all 50 universities (no chat)
python main.py --all

# scrape a specific URL
python main.py --scrape https://cs.rutgers.edu/people/faculty
```

**In chat mode:**
```
you: search all universities
you: filter GNN
you: show top 10
you: email Chelsea Finn
you: rerank by citations
you: save
```

---

## Stack

| Component | Library |
|---|---|
| Local LLM | `ollama` + `qwen3:8b` |
| Web crawling | `crawl4ai` |
| Scholar search | `semanticscholar` |
| Embeddings | `sentence-transformers` |
| Similarity | `scikit-learn` |
| CLI | `rich` |

---

## Roadmap

- [ ] Email sending via SMTP
- [ ] Scheduled weekly runs
- [ ] MCP server wrapper for use in larger agent pipelines
- [ ] Web UI