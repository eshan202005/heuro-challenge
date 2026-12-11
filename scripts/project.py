"""Small shared helpers. Read the # comments as a plain-language walkthrough."""

from datetime import date, datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import unicodedata

# Every script locates the project from its own address, not the terminal's folder.
ROOT = Path(__file__).resolve().parents[1]
PARCEL_ID = "P_118661_798"
NEAR_METRES = 5000.0


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def json_default(value):
    # PostgreSQL returns decimal/date objects; convert them for readable reports.
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def dump_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=json_default) + "\n", encoding="utf-8")


def clean_text(value):
    # Keep Hindi text. Standardize equivalent Unicode forms, invisible joiners,
    # and whitespace. Original strings are retained separately as evidence.
    text = unicodedata.normalize("NFC", str(value))
    text = "".join(c for c in text if c not in "\u200b\u200c\u200d\ufeff")
    return " ".join(text.split())


def clean_identifier(value):
    # Codes are labels, not numbers: do not lose zeros or a subdivision such as /1.
    text = clean_text(value)
    text = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)
    return re.sub(r"\s*/\s*", "/", text)


def canonical_road_ref(value):
    text = clean_text(value)
    match = re.fullmatch(r"NH\s*-?\s*(\d+[A-Za-z]?)", text, re.I)
    return "NH-" + match.group(1).upper() if match else text


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_id(relative_path):
    # This is our stable internal label, not an official government identifier.
    return "SRC_" + hashlib.sha256(relative_path.encode("utf-8")).hexdigest()[:12]


def latest_capture(folder, prefix, suffix):
    # Receipts are not source measurements; exclude them when selecting data.
    paths = sorted(p for p in (ROOT / "data/raw" / folder).glob(prefix + "*" + suffix)
                   if not p.name.endswith(".metadata.json"))
    if not paths:
        raise FileNotFoundError(f"No captured {folder}/{prefix}*{suffix}")
    return paths[-1]
