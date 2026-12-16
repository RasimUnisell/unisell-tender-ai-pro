
"""Local, persistent tender database; time and evidence-aware display."""
import json
from pathlib import Path
from datetime import datetime, date
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit, urlunsplit

PATH = Path(__file__).resolve().with_name("tenders.json")
BAKU = ZoneInfo("Asia/Baku")
REQUIRED = ("ID", "Başlıq", "Qurum/Mənbə", "Sektor", "Kateqoriya", "Uyğunluq", "Status", "Dərc tarixi", "Son tarix", "URL")
def load_database():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if not isinstance(data.get("records"), list):
        raise ValueError("records must be a list")
    for row in data["records"]:
        if not all(k in row for k in REQUIRED):
            raise ValueError("Incomplete tender record")
    return data

def canonical_url(url):
    p = urlsplit(url or "")
    path = p.path.rstrip("/")
    if p.hostname == "gbaru.com":
        path = path.replace("/az/etender/", "/etender/").replace("/en/etender/", "/etender/").replace("/ru/etender/", "/etender/")
    if p.hostname == "abb-bank.az":
        path = path.removeprefix("/en").removeprefix("/az")
    return urlunsplit((p.scheme, p.netloc.lower(), path, p.query, ""))

def merge_rows(*groups):
    result = []
    for group in groups:
        for raw in group:
            r = dict(raw)
            for key in ("Son saat", "İştirak son tarixi", "Məlumat növü"):
                r.setdefault(key, "")
            matches = [i for i, old in enumerate(result) if old["ID"] == r["ID"] or (canonical_url(old.get("URL")) == canonical_url(r.get("URL")) and old.get("Məlumat növü") != "Yoxlanmalıdır" and r.get("Məlumat növü") != "Yoxlanmalıdır")]
            if not matches:
                result.append(r)
            else:
                i = matches[0]
                strength = {"Rəsmi elan":3, "İkinci mənbə":2, "Yoxlanmalıdır":1}
                if strength.get(r.get("Məlumat növü"), 0) >= strength.get(result[i].get("Məlumat növü"), 0):
                    result[i] = {**result[i], **r}
    return result

def phase(row, now=None):
    now = now or datetime.now(BAKU)
    if row.get("Məlumat növü") == "Bağlı":
        return "Arxiv"
    try:
        due = date.fromisoformat(row.get("Son tarix", ""))
    except (ValueError, TypeError):
        return "Yoxlanmalıdır"
    if due < now.date():
        return "Arxiv"
    if row.get("Son saat"):
        try:
            cutoff = datetime.fromisoformat(due.isoformat() + "T" + row["Son saat"]).replace(tzinfo=BAKU)
            if cutoff <= now:
                return "Arxiv"
        except ValueError:
            return "Yoxlanmalıdır"
    if row.get("İştirak son tarixi"):
        try:
            if datetime.fromisoformat(row["İştirak son tarixi"]).replace(tzinfo=BAKU) <= now:
                return "Yoxlanmalıdır"
        except ValueError:
            return "Yoxlanmalıdır"
    if row.get("Məlumat növü") not in ("Rəsmi elan", "İkinci mənbə"):
        return "Yoxlanmalıdır"
    if due == now.date() and not row.get("Son saat"):
        return "Yoxlanmalıdır"
    return "Aktual — dərc edilmiş müddət"
