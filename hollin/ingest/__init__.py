"""Hollin Answers ingestion: raw exports in; DocumentRecords and a rejection report out."""
import hashlib, json, pathlib
from pydantic import ValidationError
from . import loaders
from .dedupe import find_copies
from .normalise import NORMALISER, normalise
from .records import AUTHORITY, DocumentRecord, Provenance, Rejection, capture_acl

FETCHED = "2026-10-02T06:00:00+01:00"            # the snapshot export (time of day simulated)

def to_record(item, text, page, parser):
    m = item.meta
    acl, _ = capture_acl(m.get("permissions", []))
    return DocumentRecord(
        id=m["id"], type=m["type"], title=m["title"], updated=m["updated"], text=text, acl=acl,
        products=m.get("products", []), status=m.get("status", "current"), source=item.system,
        authority=m.get("authority", AUTHORITY.get(m["type"], 0)), family=m.get("family", m["id"]),
        provenance=Provenance(system=item.system, uri=item.uri, page=page, parser=f"{parser} + {NORMALISER}",
                              content_hash=hashlib.sha256(text.encode()).hexdigest()[:12], fetched=FETCHED))



def ingest(raw="raw"):
    records, rejected = [], []
    for item in loaders.connect(raw):
        try:
            parts = loaders.load(item)
        except loaders.LoadError as err:
            rejected.append(Rejection(item=item.uri, stage="load", reason=str(err), action=err.action)); continue
        for text, page, parser in parts:
            try:
                records.append(to_record(item, normalise(text), page, parser))
            except ValidationError as err:
                rejected.append(Rejection(item=item.uri, stage="validate", action="fix the export or GROUP_MAP; nothing is indexed until then",
                                          reason="; ".join(f"{p['loc'][0]}: {p['msg']}" for p in err.errors())))
    copies = find_copies(records)
    for copy, (keep, similarity) in copies.items():
        rejected.append(Rejection(item=copy, stage="dedupe", reason=f"near-duplicate of {keep} (Jaccard {similarity})",
                                  action=f"cite {keep}; ask the owner to remove the copy"))
    families = {}
    for r in sorted(records, key=lambda r: r.updated):
        families.setdefault(r.family, []).append(r.id)
    records = [r.model_copy(update={"canonical_id": copies.get(r.id, (None,))[0],
                                    "revision": families[r.family].index(r.id) + 1}) for r in records]
    return records, rejected