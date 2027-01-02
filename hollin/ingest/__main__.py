"""python -m hollin.ingest [raw] [out]: run ingestion and write records.jsonl and rejections.jsonl."""
import sys, pathlib
from collections import Counter
from . import ingest

args = sys.argv[1:]
raw, out = (args[0] if args else "raw"), (args[1] if len(args) > 1 else "out")
records, rejected = ingest(raw)
pathlib.Path(out).mkdir(exist_ok=True)
pathlib.Path(out, "records.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in records), encoding="utf-8")
pathlib.Path(out, "rejections.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in rejected), encoding="utf-8")
to_chunk = [r for r in records if r.canonical_id is None and r.status != "withdrawn"]
print(f"{len(records)} records, {len(to_chunk)} to chunk, {len(rejected)} rejected")
print("records by system:", dict(sorted(Counter(r.source for r in records).items())))
for r in rejected:
    print(f"  {r.stage:8} {r.item.removeprefix('hollin://'):36} {r.reason}")