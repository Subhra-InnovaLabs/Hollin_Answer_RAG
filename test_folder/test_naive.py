
import pytest
from langchain_core.messages import AIMessage
from hollin.data import DOCS, can_see
from hollin.naive import SOURCES, answer, build_index, case_status, check_citations, decide, retrieve

STANDALONE = "Is a repeated E7 motor overheating fault on the X200 blender covered by the warranty?"

class Scripted:
    """A stand-in model: returns a fixed reply, or raises like a provider that refuses."""
    def __init__(self, reply=None):
        self.reply = reply
    def invoke(self, messages):
        if self.reply is None:
            raise RuntimeError("refused")
        return AIMessage(content=self.reply)

@pytest.fixture(scope="module")
def index():
    return build_index(DOCS)

def test_retrieval_respects_permissions(index):
    hits = [d for _, d in retrieve(STANDALONE, "ellie", index, k=len(DOCS))]
    assert hits and all(can_see("ellie", d) for d in hits)



def test_grounded_reply_passes(index):
    result = answer(STANDALONE, "ellie", index, Scripted("Yes, X200 motors are covered for 5 years. [pol-warranty-2026]"))
    assert check_citations(result) == []

@pytest.mark.parametrize("reply, problem", [
    ("Covered for 2 years. [pol-warranty-2024]", "never retrieved"),
    ("Yes, motors are covered for 5 years.", "no citation"),
    (None, "provider_error"),
])
def test_bad_replies_are_caught(index, reply, problem):
    result = answer(STANDALONE, "ellie", index, Scripted(reply))
    assert any(problem in p for p in check_citations(result))

def test_cases_are_looked_up_not_retrieved():
    assert decide(*SOURCES["case-database"]) == "tool call"
    assert "in workshop" in case_status("ellie", 30540)
    assert case_status("ellie", 30533).startswith("No case")