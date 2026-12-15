"""Best-effort discovery of notice-like links on permitted public HTML pages.
This is NOT a verified feed of live/active tenders. Each link must be checked at source.
"""
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
import hashlib
import requests
from bs4 import BeautifulSoup
from sources import SOURCES, KEYWORDS

HEADERS = {"User-Agent": "UnisellTenderAI/0.1 (public-announcement-research; contact site administrator for exclusion)"}
NOTICE_TERMS = ("tender", "satınalma", "satinalma", "kotirov", "procurement", "rfq", "rfp", "bid", "quotation", "müsabiq", "musabiq", "elan", "competition")

def relevance(text):
    t = text.casefold()
    categories = [name for name, words in KEYWORDS.items() if any(word.casefold() in t for word in words)]
    return categories

def collect(source):
    """Return (rows, status). Never infer open/active status or invent publication/deadline dates."""
    if source["mode"] != "html":
        return [], "Linklə əl ilə yoxlama tələb olunur (dinamik səhifə və ya xüsusi portal)."
    try:
        response = requests.get(source["url"], headers=HEADERS, timeout=12, allow_redirects=True)
        response.raise_for_status()
        typ = response.headers.get("Content-Type","").lower()
        if "html" not in typ:
            return [], "HTML olmayan cavab; avtomatik oxunmadı."
        soup = BeautifulSoup(response.text, "html.parser")
        for x in soup(["script","style","nav","footer","header"]):
            x.decompose()
        rows, seen = [], set()
        root_host = urlparse(source["url"]).hostname
        for a in soup.select("a[href]")[:600]:
            title = a.get_text(" ", strip=True)
            href = urljoin(response.url, a.get("href",""))
            p = urlparse(href)
            if p.scheme not in ("https","http") or p.hostname != root_host:
                continue
            if not title or len(title) < 12 or len(title) > 250:
                continue
            context = a.parent.get_text(" ", strip=True)[:450] if a.parent else title
            if not any(term in (title+" "+href).casefold() for term in NOTICE_TERMS):
                continue
            if href in seen or href.rstrip("/") == source["url"].rstrip("/"):
                continue
            seen.add(href)
            categories = relevance(title+" "+context)
            rows.append({
                "ID": hashlib.sha256(href.encode()).hexdigest()[:12],
                "Başlıq": title,
                "Qurum/Mənbə": source["name"],
                "Sektor": source["sector"],
                "Kateqoriya": ", ".join(categories) if categories else "Digər",
                "Uyğunluq": "Uyğundur" if categories else "Yoxlanmalıdır",
                "Status": "Təsdiqlənməyib",
                "Dərc tarixi": "",
                "Son tarix": "",
                "URL": href,
                "Aşkar edilib (UTC)": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            })
            if len(rows) >= 80: break
        return rows, f"{len(rows)} namizəd keçid tapıldı; aktual status və tarixlər təsdiqlənməyib."
    except requests.RequestException as exc:
        return [], f"Oxunmadı: {type(exc).__name__}. Mənbəni birbaşa yoxlayın."

def collect_all():
    records, statuses = [], []
    for source in SOURCES:
        rows, status = collect(source)
        records.extend(rows)
        statuses.append({"Mənbə":source["name"],"Nəticə":status,"Keçid":source["url"]})
    dedup = {r["URL"]:r for r in records}
    return list(dedup.values()), statuses
