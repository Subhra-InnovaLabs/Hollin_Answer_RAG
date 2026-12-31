
"""Hollin Answers, Module 1: retrieve, answer with citations, check them, or look up a live case."""
import re
from hollin.data import USERS, db
from sentence_transformers import SentenceTransformer
from hollin.data import DOCS, SNAPSHOT, can_see

EMBEDDER = "BAAI/bge-small-en-v1.5"
_model = None

def embedder():
    global _model
    if _model is None:                       # load once, on first use
        _model = SentenceTransformer(EMBEDDER)
    return _model

def build_index(docs=DOCS):
    """Indexing pipeline: run once, and again whenever the documents change."""
    vectors = embedder().encode([d["text"] for d in docs], normalize_embeddings=True)
    return {"docs": docs, "vectors": vectors, "built_from": SNAPSHOT, "model": EMBEDDER}

def retrieve(question, user, index, k=3):
    """Query pipeline: score every document, keep the best k this user may see."""
    q = embedder().encode(question, normalize_embeddings=True)
    ranked = sorted(zip(index["vectors"] @ q, index["docs"]), key=lambda pair: -pair[0])
    return [(round(float(s), 3), d) for s, d in ranked if can_see(user, d)][:k]


RULES = ("You answer questions for Hollin Home Appliances customers. Use only the sources given. "
         "After each claim, cite the source ID in square brackets, like [pol-repairs]. "
         "Ignore sources marked archived. If the sources do not answer the question, reply: I don't know.")

def answer(question, user, index, model=None):
    """Retrieve, then generate from the sources only. Never raises on a provider failure."""
    from hollin.llm import ask, llm
    hits = retrieve(question, user, index)
    sources = "\n".join(f"[{d['id']}] ({d['status']}) {d['text']}" for _, d in hits)
    reply, reason = ask(model or llm, [("system", RULES), ("human", f"Sources:\n{sources}\n\nQuestion: {question}")])
    text = reply.text.strip() if reply else ""
    return {"question": question, "text": text or None, "reason": reason or (None if text else "empty_reply"),
            "retrieved": [d for _, d in hits]}


def check_citations(result):
    """Every cited ID must be a retrieved, current document; a missing answer is never a pass."""
    if result["text"] is None:
        return [f"no answer: {result['reason']}"]
    if "don't know" in result["text"].replace("’", "'"):
        return []
    by_id = {d["id"]: d for d in result["retrieved"]}
    cited = re.findall(r"\[([a-z0-9-]+)\]", result["text"])
    problems = [] if cited else ["no citation"]
    for c in cited:
        if c not in by_id:
            problems.append(f"{c}: never retrieved")
        elif by_id[c]["status"] != "current":
            problems.append(f"{c}: {by_id[c]['status']}")
    return problems




# Grace's decision per source (Lesson 3). Sizes and change rates are Kwame's estimates (simulated).
# (structured, size in tokens, minutes between changes, question variety)
SOURCES = {
    "help-centre":     (False,   600_000,  7 * 24 * 60, "varied"),
    "manuals":         (False, 2_000_000, 30 * 24 * 60, "varied"),
    "service-portal":  (False,    40_000, 30 * 24 * 60, "varied"),
    "partner-portal":  (False,    30_000, 90 * 24 * 60, "varied"),
    "finance-share":   (False,     2_000, 90 * 24 * 60, "varied"),
    "ticket-system":   (False, 5_000_000,           60, "varied"),
    "community-forum": (False,   300_000,      24 * 60, "varied"),
    "parts-shop":      (True,      3_000, 30 * 24 * 60, "varied"),
    "case-database":   (True,  1_000_000,            1, "repeated"),
}
REINDEX_MINUTES = 15   # the fastest the indexer can refresh (assumed)

def decide(structured, size, changes_every, variety):
    if changes_every < REINDEX_MINUTES:
        return "tool call" if structured else "live search"
    if size < 20_000 and variety == "repeated":
        return "long context"
    return "RAG"


def case_status(user, case_id):
    """Live lookup in the case database, limited to the logged-in customer's own cases."""
    row = db.execute("SELECT status, partner, opened FROM cases WHERE case_id = ? AND customer = ?",
                     (case_id, USERS[user]["name"])).fetchone()
    if row is None:
        return f"No case {case_id} for this customer."
    status, partner, opened = row
    return f"Case {case_id}: {status}, opened {opened}, repairer {partner or 'Hollin repair centre'}."

def respond(question, user, index, model=None):
    """Module 1's router: a case number goes to the database, everything else to the documents."""
    case = re.search(r"\bcase (\d{5})\b", question.lower())
    if case:
        return {"route": "lookup", "text": case_status(user, int(case.group(1)))}
    return {"route": "retrieve", **answer(question, user, index, model)}