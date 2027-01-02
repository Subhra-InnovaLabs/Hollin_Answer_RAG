import json
import pathlib

def export(path, rows):
    """Write a system's export: one JSON object per line, text and permissions included."""
    p = pathlib.Path("raw", path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

EVERYONE, PARTNERS_STAFF = ["Everyone"], ["All partners", "Hollin staff"]
export("help-centre/articles.jsonl", [
    {"id": "pol-warranty-2026", "type": "policy", "title": "Warranty terms (2026)", "updated": "2026-03-01", "family": "warranty-terms", "permissions": EVERYONE,
     "text": "Every Hollin appliance has a 2-year warranty from the date of purchase. Blender motors on the X200 and X300 Pro are covered for 5 years. The warranty covers manufacturing faults. It does not cover blade wear, cracked jars, limescale damage or accidental damage. You need proof of purchase to claim."},
    {"id": "pol-warranty-2024", "type": "policy", "title": "Warranty terms (2024, archived)", "updated": "2024-02-10", "family": "warranty-terms", "status": "archived", "permissions": EVERYONE,
     "text": "Every Hollin appliance has a 1-year warranty from the date of purchase. Blender motors are covered for 2 years. The warranty covers manufacturing faults and cracked jars. You need proof of purchase to claim."},
    {"id": "pol-repairs", "type": "policy", "title": "Repairs and turnaround", "updated": "2026-05-12", "permissions": EVERYONE,
     "text": "We aim to repair and return an appliance within 10 working days of receiving it. Collection by courier is free for appliances under warranty. Out-of-warranty repairs carry a £25 inspection fee, which is deducted from the repair price if you go ahead."},
    {"id": "faq-warranty-claim", "type": "faq", "title": "How do I make a warranty claim?", "updated": "2026-03-01", "permissions": EVERYONE,
     "text": "Book a repair at hollin.example/repair with your model number and proof of purchase. A courier collects the appliance from your door. Most repairs are back with you within 10 working days."},
    {"id": "faq-warranty-claim-copy", "type": "faq", "title": "Making a warranty claim", "updated": "2026-03-01", "authority": 0.6, "permissions": EVERYONE,
     "text": "Book a repair at hollin.example/repair with your model number and proof of purchase. A courier collects the appliance from your door. Most repairs are back with you within 10 working days!"},
    {"id": "ntc-x200-recall", "type": "notice", "title": "Safety notice: X200 jar recall", "updated": "2026-09-14", "products": ["X200"], "permissions": EVERYONE,
     "text": "X200 jars from batch B-2291 may crack when used with hot liquids. Stop using the jar and order a free replacement at hollin.example/recall. The batch number is printed on the base of the jar."},
])
print(len(pathlib.Path("raw/help-centre/articles.jsonl").read_text().splitlines()), "help-centre articles")

export("service-portal/bulletins.jsonl", [
    {"id": "sb-112", "type": "bulletin", "title": "SB-112: X300 Pro pump replacement", "updated": "2026-06-30", "products": ["X300"], "permissions": PARTNERS_STAFF,
     "text": "If E12 returns after the seal has been reseated, replace the vacuum pump, part PMP-X300. Allow 35 minutes of labour."}])
export("partner-portal/agreements.jsonl", [
    {"id": "ptn-brook-rates", "type": "partner", "title": "Brook Street Repairs: partner agreement", "updated": "2026-04-01", "permissions": ["Brook Street Repairs", "Hollin staff"],
     "text": "Hollin pays Brook Street Repairs £42 per hour of warranty labour and £18 per home visit. The agreement runs to 31 March 2027."},
    {"id": "ptn-calder-rates", "type": "partner", "title": "Calder Fix: partner agreement", "updated": "2026-07-01", "permissions": ["Calder Fix", "Hollin staff"],
     "text": "Hollin pays Calder Fix £39 per hour of warranty labour and £20 per home visit. The agreement runs to 30 June 2027."}])
export("ticket-system/tickets.jsonl", [
    {"id": "tkt-30412", "type": "ticket", "title": "Case 30412: X200 stopped mid-blend", "updated": "2026-09-05", "products": ["X200"], "permissions": ["Hollin staff"],
     "text": "Case 30412. Customer Ellie Shaw reports her X200 stopped mid-blend showing E7. Agent advised unplugging for 20 minutes; the blender worked afterwards."}])
export("community-forum/posts.jsonl", [
    {"id": "frm-c70-vinegar", "type": "forum", "title": "Community forum: descaling the C70 with vinegar", "updated": "2026-08-14", "products": ["C70"], "permissions": EVERYONE,
     "text": "Posted by coffeecat: I descale my C70 with white vinegar instead of the Hollin tablets and it seems fine."}])

pathlib.Path("raw/finance-share").mkdir(exist_ok=True)
pathlib.Path("raw/finance-share/int-parts-cost.txt").write_bytes(      # an old Windows export: cp1252, CRLF
    "Internal cost prices: X200 jar £6.10, BLD-X200 blade assembly £3.40, PMP-X300 pump £11.80, "
    "FLT-P9-HEPA filter £7.25. Do not share outside Finance.\r\n".encode("cp1252"))
pathlib.Path("raw/finance-share/wsh-cost-notes.txt").write_text("Workshop margin on X300 pump jobs.\n")
print(sorted(str(p.relative_to("raw")) for p in pathlib.Path("raw").rglob("*.*")))

RAW_HTML = """<!DOCTYPE html><html lang="en"><head><title>Courier collection for repairs | Hollin Help</title></head>
<body>
<div class="cookie-banner">We use cookies to improve your experience. <a href="/cookies">Accept all</a></div>
<nav><a href="/">Home</a> | <a href="/repairs">Repairs</a> | <a href="/parts">Spare parts</a> | <a href="/contact">Contact</a></nav>
<main>
<h1>Courier collection for repairs</h1>
<p>Collections run Monday to Friday. When you book, choose a morning slot (8am&nbsp;to&nbsp;1pm) or an afternoon slot (1pm to 6pm).</p>
<p>Pack the appliance in any sturdy box; the courier brings the label. If you miss the collection, rebook online at no cost.</p>
</main>
<aside>Popular: <a href="/x200-recall">X200 jar recall</a> | <a href="/register">Register your appliance</a></aside>
<footer>&copy; 2026 Hollin Home Appliances Ltd. Registered in England and Wales. All rights reserved. <a href="/terms">Terms</a> | <a href="/privacy">Privacy</a></footer>
</body></html>"""
PARTS_CSV = """part,product,description,price_gbp
JAR-X200,X200,Replacement 2-litre jar,24.99
BLD-X200,X200,Blade assembly,14.99
CPL-X200,X200,Motor coupling kit,6.50
SEAL-X300,X300,Vacuum lid seal,8.99
PMP-X300,X300,Vacuum pump,39.00
FLT-P9-HEPA,P9,HEPA filter,29.99
DSC-1,C70,Descaling tablets (pack of 6),7.99"""
EML = """From: Hollin Partner Support <partners@hollin.example>
To: Dan Mercer <dan@calderfix.example>
Date: Wed, 30 Sep 2026 10:12:00 +0100
Subject: RE: Claim for case 30533, X300 Pro pump

Yes, claim 50 minutes and add a note quoting SB-112 and the split seal. Fit seal SEAL-X300 as well and claim it as a part.

Kind regards,
Hollin Partner Support
This email and any attachments are confidential and intended solely for the addressee.

> On Tue, 29 Sep 2026 at 16:40, Dan Mercer <dan@calderfix.example> wrote:
> We replaced the vacuum pump on case 30533 under SB-112. Labour was 50 minutes, not 35, because the lid seal had also split. Can we claim the full 50 minutes?
> Dan
> Calder Fix | Unit 4, Mill Yard, Halifax"""

C70_GUIDE = """# C70 Coffee Machine: User Guide

## 1. Before first use
Rinse the water tank and fill it to the MAX line. Run two cups of hot water through the machine and pour them away.

## 2. Drink programmes
| Programme | Water | Strength |
|---|---|---|
| Espresso | 40 ml | Strong |
| Lungo | 110 ml | Medium |
| Americano | 150 ml | Medium |
| Hot water | 200 ml | None |

## 3. Error codes
| Code | Meaning | What to do |
|---|---|---|
| F2 | Water tank empty or not seated | Fill the tank and push it down until it clicks |
| F5 | Descaling overdue | Run the descaling programme |
| F8 | Grinder blocked | Contact Hollin support |

## 4. Descaling
Descale every 300 cups, or when F5 shows. Use one Hollin DSC-1 descaling tablet in a full tank. Do not use vinegar: it damages the seals and is not covered by the warranty.
It takes about 25 minutes."""
for path, text in {"help-centre/web-repair-collection.html": RAW_HTML, "parts-shop/parts.csv": PARTS_CSV,
                   "partner-portal/calder-pump-thread.eml": EML, "manuals/c70-user-guide.md": C70_GUIDE}.items():
    pathlib.Path("raw", path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path("raw", path).write_text(text, encoding="utf-8")
pathlib.Path("raw/partner-portal/claim-photo.heic").write_bytes(b"\x00\x00\x00\x18ftypheic")

from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(False)   # keep the footer on this page
pdf.add_page()
pdf.set_font("Helvetica", size=8)
pdf.cell(0, 6, "Hollin Home Appliances  |  P9 Air Purifier", new_x="LMARGIN", new_y="NEXT")   # running header
pdf.set_font("Helvetica", "B", 14)
pdf.cell(0, 10, "P9 Air Purifier: Quick-Start Guide, page 2", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 8, "Fan settings", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", size=10)
with pdf.table(col_widths=(40, 40, 40), width=120, align="LEFT") as table:
    for row in [("Setting", "Air flow", "Noise"), ("Night", "60 m3/h", "24 dB"), ("Low", "120 m3/h", "33 dB"),
                ("Medium", "210 m3/h", "41 dB"), ("Turbo", "320 m3/h", "52 dB")]:
        table.row(row)
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 10, "Filter", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", size=10)
pdf.multi_cell(80, 5, "Replace the HEPA filter, part FLT-P9-HEPA, every 6 months. A red filter light means "
               "the filter is due. After fitting a new fil-\nter, hold the light button for 3 seconds to reset the light.")
pdf.set_y(-15)
pdf.set_font("Helvetica", size=8)
pdf.cell(0, 6, "HL-P9-UK   |   Page 2 of 4", align="C")                                   # page footer
pdf.output("raw/manuals/p9-quick-start.pdf")

scan = FPDF(); scan.add_page()                   # a stand-in for a scanned page: shapes, no text layer
scan.set_fill_color(120, 120, 120); scan.rect(20, 30, 170, 120, style="F")
scan.output("raw/manuals/p9-scanned.pdf")

LISTING = {
    "help-centre/web-repair-collection.html": {"id": "web-repair-collection", "type": "faq", "title": "Courier collection for repairs", "updated": "2026-05-12", "permissions": EVERYONE},
    "manuals/c70-user-guide.md": {"id": "guide-c70", "type": "manual", "title": "C70 Coffee Machine: User Guide", "updated": "2026-02-15", "products": ["C70"], "permissions": EVERYONE},
    "manuals/p9-quick-start.pdf": {"id": "pdf-p9-guide", "type": "manual", "title": "P9 Air Purifier: Quick-Start Guide (PDF, page 2)", "updated": "2026-07-07", "products": ["P9"], "first_page": 2, "permissions": EVERYONE},
    "manuals/p9-scanned.pdf": {"id": "pdf-p9-scan", "type": "manual", "title": "P9 Air Purifier: scanned guide", "updated": "2026-07-07", "products": ["P9"], "permissions": EVERYONE},
    "parts-shop/parts.csv": {"id": "parts-price-list", "type": "policy", "title": "Spare parts price list", "updated": "2026-04-20", "permissions": EVERYONE},
    "partner-portal/calder-pump-thread.eml": {"id": "eml-calder-pump", "type": "partner", "title": "Email: Calder Fix pump claim (case 30533)", "updated": "2026-09-30", "products": ["X300"], "permissions": ["Calder Fix", "Hollin staff"]},
    "partner-portal/claim-photo.heic": {"id": "claim-photo", "type": "partner", "title": "Photo attached to case 30533", "updated": "2026-09-29", "permissions": ["Calder Fix", "Hollin staff"]},
    "finance-share/int-parts-cost.txt": {"id": "int-parts-cost", "type": "internal", "title": "Parts cost prices (internal)", "updated": "2026-08-01", "permissions": ["Finance team"]},
    "finance-share/wsh-cost-notes.txt": {"id": "wsh-cost-notes", "type": "internal", "title": "Workshop cost notes", "updated": "2026-10-07", "permissions": ["Workshop leads"]},
}
pathlib.Path("raw/listing.json").write_text(json.dumps(LISTING, indent=1))
print(len(LISTING), "listed files;", sum(1 for _ in pathlib.Path("raw").rglob("*.*")), "files in raw/")

