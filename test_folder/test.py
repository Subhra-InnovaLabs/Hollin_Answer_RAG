import importlib, hollin
import hollin.llm
importlib.reload(hollin.llm)                            # pick up the file just written, even on a rerun
from hollin.llm import MODELS, PROVIDER
#print("provider:", PROVIDER, "->", MODELS[PROVIDER])
import hollin.naive as naive
from hollin.data import STANDALONE
importlib.reload(naive)
INDEX = naive.build_index()
#print(INDEX["vectors"].shape, "built from", INDEX["built_from"], "with", INDEX["model"])
for user in ("ellie", "grace"):
    print(user, [(s, d["id"]) for s, d in naive.retrieve(STANDALONE, user, INDEX)])
#print("4th for Ellie:", [(s, d["id"], d["status"]) for s, d in naive.retrieve(STANDALONE, "ellie", INDEX, k=4)][3])



result = naive.answer(STANDALONE, "ellie", INDEX)
# print(result["text"] or f"no answer: {result['reason']}")
# print("citation check:", naive.check_citations(result) or "passed")

importlib.reload(naive)
for name, variables in naive.SOURCES.items():
    print(f"{name:16} {naive.decide(*variables)}")
INDEX = naive.build_index()
print(naive.respond("Where is my repair, case 30540?", "ellie", INDEX))
print(naive.respond("Where is my repair, case 30533?", "ellie", INDEX))
print("documents would offer:", [d["id"] for _, d in naive.retrieve("Where is my repair, case 30540?", "ellie", INDEX)])