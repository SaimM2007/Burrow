import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from llm.prompts import MATCH_SYSTEM, MATCH_USER
from utils.logger import log

_model = None

def _get_model():
    global _model
    if _model is None:
        log("matcher", "Loading sentence-transformers model...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def match_professors(input_str: str, config: dict, client, professors: list[dict] = None) -> list[dict]:
    """Rank professors by similarity to user interests using embeddings + LLM scoring."""
    interests = config["interests"]
    interests_text = " ".join(interests)

    if professors is None:
        log("matcher", "No professors passed in, nothing to match", level="warn")
        return []

    log("matcher", f"Matching {len(professors)} professors against interests")
    model = _get_model()

    interest_vec = model.encode([interests_text])

    scored = []
    for prof in professors:
        # build prof text for embedding
        raw_areas = prof.get("research_areas") or []
        areas = " ".join([a if isinstance(a, str) else str(a) for a in raw_areas])
        raw_papers = prof.get("recent_papers") or []
        papers = " ".join([p if isinstance(p, str) else str(p) for p in raw_papers])
        bio = prof.get("bio") or ""
        prof_text = f"{areas} {papers} {bio}".strip()

        if not prof_text:
            prof["match_score"] = 0
            prof["match_reason"] = "No research info available"
            scored.append(prof)
            continue

        prof_vec = model.encode([prof_text])
        score = float(cosine_similarity(interest_vec, prof_vec)[0][0])
        prof["embed_score"] = round(score * 100, 2)

        # LLM re-rank for top candidates
        if score > 0.3:
            prompt = MATCH_USER.format(
                interests=", ".join(interests),
                name=prof.get("name", "Unknown"),
                research_areas=areas or "N/A",
                papers=papers or "N/A",
                bio=bio[:500] or "N/A",
            )
            raw = client.generate(prompt, system=MATCH_SYSTEM)
            try:
                clean = raw.strip().strip("```json").strip("```").strip()
                parsed = json.loads(clean)
                prof["match_score"] = parsed.get("score", prof["embed_score"])
                prof["match_reason"] = parsed.get("reason", "")
            except Exception:
                prof["match_score"] = prof["embed_score"]
                prof["match_reason"] = "Embedding match"
        else:
            prof["match_score"] = round(score * 100, 2)
            prof["match_reason"] = "Low similarity"

        scored.append(prof)

    scored.sort(key=lambda x: x.get("match_score", 0), reverse=True)
    log("matcher", f"Top match: {scored[0]['name']} ({scored[0]['match_score']}) " if scored else "No matches")
    return scored