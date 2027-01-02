
"""The typed document record, its provenance, access rules and the rejection report (Lessons 1 and 5)."""
from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, Field

GROUP_MAP = {"Everyone": "public", "Hollin staff": "staff", "All partners": "partners",
             "Brook Street Repairs": "partner:brook-street", "Calder Fix": "partner:calder-fix",
             "Finance team": "finance"}
AUTHORITY = {"policy": 1.0, "notice": 1.0, "manual": 0.9, "bulletin": 0.9, "partner": 0.8,
             "internal": 0.8, "faq": 0.7, "ticket": 0.3, "forum": 0.1}

def capture_acl(native):
    """Source group names to Hollin Answers groups. Unknown names are dropped, never widened."""
    return sorted({GROUP_MAP[g] for g in native if g in GROUP_MAP}), [g for g in native if g not in GROUP_MAP]

class Provenance(BaseModel):
    system: str                     # the source system
    uri: str                        # where the original lives
    page: Optional[int] = None      # printed page, for paged files
    parser: str                     # parser tier, version and normaliser
    content_hash: str               # fingerprint of the text as ingested
    fetched: str                    # when it was ingested


class DocumentRecord(BaseModel):
    id: str
    type: Literal["policy", "faq", "notice", "manual", "bulletin", "ticket", "partner", "internal", "forum"]
    title: str = Field(min_length=1)
    updated: date
    text: str = Field(min_length=1)
    acl: list[str] = Field(min_length=1)            # nobody-may-see is a bug, not a record
    products: list[str] = []
    status: Literal["current", "archived", "withdrawn"] = "current"
    source: str
    authority: float = Field(ge=0, le=1)
    language: str = "en"
    family: str
    revision: int = Field(ge=1, default=1)
    canonical_id: Optional[str] = None               # set on a near-duplicate: cite this id instead
    provenance: Provenance

class Rejection(BaseModel):
    item: str
    stage: Literal["load", "validate", "dedupe", "sync"]
    reason: str
    action: str                                      # what a person should do about it