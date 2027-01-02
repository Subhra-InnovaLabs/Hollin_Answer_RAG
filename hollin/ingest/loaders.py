"""One connector for every system's export, one loader per format, and the PDF parser tiers (Lessons 1 to 3)."""
import csv, io, json, pathlib, re
from dataclasses import dataclass
from email import message_from_string, policy
from html.parser import HTMLParser
from itertools import groupby, takewhile
from pypdf import PdfReader, __version__ as PYPDF

@dataclass
class RawItem:
    system: str       # the source system (its folder)
    uri: str          # where the original lives
    fmt: str          # file extension, which picks the loader
    content: object   # bytes for files, text for exported records
    meta: dict        # id, type, title, updated, permissions ... from the export or the listing

class LoadError(Exception):
    def __init__(self, reason, action):
        super().__init__(reason); self.action = action

def connect(raw="raw"):
    root = pathlib.Path(raw)
    listing = json.loads((root / "listing.json").read_text())
    for path in sorted(root.glob("*/*")):
        rel = f"{path.parent.name}/{path.name}"
        if path.suffix == ".jsonl":
            for line in path.read_text(encoding="utf-8").splitlines():
                row = json.loads(line)
                yield RawItem(path.parent.name, f"hollin://{rel}#{row['id']}", ".txt", row.pop("text"), row)
        else:
            yield RawItem(path.parent.name, f"hollin://{rel}", path.suffix, path.read_bytes(), listing.get(rel, {}))



def read_text(raw):
    """Bytes to text: UTF-8 first (with or without a BOM), then the old Windows encoding (Lesson 1)."""
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(encoding).replace("\r\n", "\n"), encoding
        except UnicodeDecodeError:
            continue
    raise LoadError("unknown encoding", "ask the source owner for a UTF-8 export")

def load_text(item):
    if isinstance(item.content, str):
        return [(item.content, None, "export text v1")]
    text, encoding = read_text(item.content)
    return [(text, None, f"text v1 ({encoding})")]

class MainContent(HTMLParser):
    """Keep the text inside <main>; headings become Markdown headings (Lesson 1)."""
    def __init__(self):
        super().__init__(); self.depth, self.blocks, self.prefix = 0, [], ""
    def handle_starttag(self, tag, attrs):
        if tag == "main": self.depth += 1
        if self.depth and tag in ("h1", "h2", "h3"): self.prefix = "#" * int(tag[1]) + " "
    def handle_endtag(self, tag):
        if tag == "main": self.depth -= 1
    def handle_data(self, data):
        text = " ".join(data.replace("\xa0", " ").split())
        if self.depth and text:
            self.blocks.append(self.prefix + text); self.prefix = ""

def load_html(item):
    parser = MainContent(); parser.feed(read_text(item.content)[0])
    if not parser.blocks:
        raise LoadError("no <main> element", "add a site rule or use an extractor such as trafilatura")
    return [("\n\n".join(parser.blocks), None, "html main-content v1")]


def load_email(item):
    """A reply becomes a thread: the quoted message first, without signatures or footers (Lesson 2)."""
    msg = message_from_string(read_text(item.content)[0], policy=policy.default)
    body = msg.get_body(preferencelist=("plain",)).get_content()
    new, _, quoted = body.partition("\n> ")
    new = new.split("\n\nKind regards")[0].strip()
    messages = []
    if quoted:
        lines = [l.lstrip("> ").strip() for l in ("> " + quoted).splitlines()]
        sent, sender = re.match(r"On (.+), (.+?) <[^>]+> wrote:", lines[0]).groups()
        text = " ".join(takewhile(lambda l: len(l.split()) > 3, lines[1:]))
        messages.append(f"From: {sender}. Sent: {sent}.\n{text}")
    messages.append(f"From: {msg['From'].addresses[0].display_name}. Sent: {msg['Date']}.\n{new}")
    return [("\n\n".join(messages), None, "email thread v1")]

def load_csv(item):
    """The price export becomes one Markdown table, as the course guide builds parts-price-list."""
    rows = list(csv.DictReader(io.StringIO(read_text(item.content)[0])))
    table = "| Part | Product | Description | Price |\n|---|---|---|---|\n" + "\n".join(
        f"| {r['part']} | {r['product']} | {r['description']} | £{r['price_gbp']} |" for r in rows)
    return [("Spare parts price list (prices include VAT)\n" + table, None, "csv table v1")]


HEADER_BAND = 0.06                                       # top and bottom 6% hold running headers and footers
FURNITURE = re.compile(r"\bpage \d+ of \d+\b", re.I)

def page_runs(pg):
    found = []
    pg.extract_text(visitor_text=lambda t, cm, tm, font, size: found.append(
        {"x": round(tm[4]), "y": round(tm[5]), "text": t.strip()}) if t.strip() else None)
    return found

def rebuild(runs, height, band):
    """Rows by position: drop header and footer bands; runs side by side become a table row (Lesson 2)."""
    body = [r for r in runs if band * height < r["y"] < (1 - band) * height]
    lines, in_table = [], False
    for y, group in groupby(sorted(body, key=lambda r: (-r["y"], r["x"])), key=lambda r: r["y"]):
        cells = [r["text"] for r in group]
        if len(cells) > 1:
            lines.append("| " + " | ".join(cells) + " |")
            if not in_table:
                lines.append("|" + "---|" * len(cells))
            in_table = True
        else:
            lines.append(cells[0]); in_table = False
    return "\n".join(lines)



def tier1_problems(text):
    """Checks a tier 1 parse must pass before it is trusted. No answer key needed."""
    rows = [l for l in text.splitlines() if l.startswith("|") and not l.startswith("|---")]
    problems = []
    if len({l.count("|") for l in rows}) > 1:
        problems.append("table rows have different cell counts")
    if FURNITURE.search(text):
        problems.append("page header or footer left in the text")
    return problems

def load_pdf(item):
    out = []
    for n, pg in enumerate(PdfReader(io.BytesIO(item.content)).pages):
        page = item.meta.get("first_page", 1) + n
        runs = page_runs(pg)
        if sum(len(r["text"]) for r in runs) < 20:
            raise LoadError(f"page {page} has no text layer", "tier 3: run OCR (Lesson 2), check it, re-ingest")
        text = rebuild(runs, float(pg.mediabox.height), HEADER_BAND)
        if problems := tier1_problems(text):
            raise LoadError(f"page {page} failed tier 1: {'; '.join(problems)}", "tier 2: parse with the layout model (Lesson 3)")
        out.append((text, page, f"tier 1: pypdf {PYPDF} positions"))
    return out

LOADERS = {".txt": load_text, ".md": load_text, ".html": load_html, ".eml": load_email, ".csv": load_csv, ".pdf": load_pdf}

def load(item):
    if not item.meta:
        raise LoadError("not in the source listing: permissions unknown", "add it to the listing with its permissions")
    if item.fmt not in LOADERS:
        raise LoadError(f"no loader for {item.fmt}", "attach to the case, do not index")
    return LOADERS[item.fmt](item)