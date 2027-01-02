"""Near-duplicates with shingles, MinHash and LSH, and the canonical copy (Lesson 5)."""
import re
from datasketch import MinHash, MinHashLSH

def shingles(text, k=3):
    w = re.findall(r"[a-z0-9£]+(?:[-.,][a-z0-9]+)*", text.lower())
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}

def sketch(text, num_perm=128):
    m = MinHash(num_perm=num_perm, seed=1)
    for s in shingles(text):
        m.update(s.encode("utf-8"))
    return m

def canonical_key(r):
    """Larger wins: current, then authority, then the older original, then the shorter id."""
    return (r.status == "current", r.authority, -r.updated.toordinal(), -len(r.id))

def find_copies(records, threshold=0.8):
    """{copy id: (canonical id, estimated Jaccard)}. Never pairs items with different access lists."""
    sk = {r.id: sketch(r.text) for r in records}
    lsh = MinHashLSH(threshold=threshold, num_perm=128)
    for doc_id, m in sk.items():
        lsh.insert(doc_id, m)
    by_id, copies = {r.id: r for r in records}, {}
    for doc_id, m in sk.items():
        for other in lsh.query(m):
            a, b = by_id[doc_id], by_id[other]
            if doc_id < other and a.acl == b.acl:
                keep, copy = sorted([a, b], key=canonical_key, reverse=True)
                copies[copy.id] = (keep.id, round(m.jaccard(sk[other]), 2))
    return copies