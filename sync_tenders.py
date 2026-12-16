"""Refresh public notice records without authentication or guessing dates.
Scheduled on GitHub Actions. Fail closed on robots, parsing and network errors.
Never remove a record merely because a source is unavailable.
"""
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from database import load_database, merge_rows, canonical_url, PATH
from collector import relevance

AGENT = "UnisellTenderAI"
SESSION = requests.Session()
SESSION.headers["User-Agent"] = AGENT + "/1.0 (public procurement notices)"
ROBOTS = {}
MONTHS = {m:i for i,m in enumerate("yanvar fevral mart aprel may iyun iyul avqust sentyabr oktyabr noyabr dekabr".split(),1)}
MONTHS.update({m:i for i,m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(),1)})
DATE_EN = r"[A-Z][a-z]{2}\s+\d{1,2},\s+20\d{2}"
DATE_AZ = r"\d{1,2}\s+[a-zəğıöşçü]+\s+20\d{2}"
DATE_NUM = r"\d{1,2}\.\d{1,2}\.20\d{2}"
CLOCK = r"(?:[01]\d|2[0-3]):[0-5]\d"

def clean(text):
    return re.sub(r"\s+", " ", text.translate(dict.fromkeys(map(ord,"\u2066\u2067\u2068\u2069\u200e\u200f\u202a\u202b\u202c"), None))).strip()

def parse_date(value):
    value = clean(value).casefold()
    try:
        if "." in value:
            return datetime.strptime(value,"%d.%m.%Y").date().isoformat()
        match = re.fullmatch(r"([a-z]+) (\d{1,2}), (20\d{2})",value)
        if match:
            m,d,y = match.groups()
        else:
            d,m,y = value.split()
        return datetime(int(y),MONTHS[m],int(d)).date().isoformat()
    except (ValueError, KeyError, TypeError):
        return ""

def fetch(url):
    p = urlsplit(url)
    if p.scheme != "https":
        raise ValueError("HTTPS required")
    origin = p.scheme + "://" + p.netloc
    if origin not in ROBOTS:
        response = SESSION.get(origin+"/robots.txt",timeout=10,allow_redirects=False)
        if response.status_code in (404,410):
            ROBOTS[origin] = None
        elif response.status_code == 200:
            bot = RobotFileParser()
            bot.parse(response.text.splitlines())
            ROBOTS[origin] = bot
        else:
            raise ValueError("robots.txt unavailable")
    bot = ROBOTS[origin]
    if bot and not bot.can_fetch(AGENT,url):
        raise ValueError("robots.txt disallows URL")
    time.sleep(max(0.5, bot.crawl_delay(AGENT) or 0) if bot else 0.5)
    response = SESSION.get(url, timeout=12, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200 or "html" not in response.headers.get("Content-Type","").lower():
        raise ValueError("Not a direct public HTML page")
    soup = BeautifulSoup(response.text,"html.parser")
    for el in soup(["script","style","noscript"]):
        el.decompose()
    return soup

def listing_links(soup, root, pattern):
    links = {}
    for a in soup.select("a[href]"):
        url = urljoin(root,a["href"])
        if urlsplit(url).netloc == urlsplit(root).netloc and re.fullmatch(pattern,urlsplit(url).path):
            links.setdefault(url,clean(a.get_text(" ",strip=True)))
    return links

def record(title, org, sector, url, pub, due, clock, kind, status, id=None, interest=""):
    cats = relevance(title)
    if not cats:
        return None
    return {"ID":id or hashlib.sha256(canonical_url(url).encode()).hexdigest()[:16],
        "Başlıq":title,"Qurum/Mənbə":org,"Sektor":sector,"Kateqoriya":", ".join(cats),
        "Uyğunluq":"Uyğundur","Status":status,"Dərc tarixi":pub,"Son tarix":due,
        "Son saat":clock,"İştirak son tarixi":interest,"URL":url,
        "Məlumat növü":kind,"Aşkar edilib (UTC)":datetime.now(timezone.utc).date().isoformat()}

def parse_gbaru(soup,url):
    s = clean(soup.get_text(" ",strip=True))
    h = soup.find("h1")
    ident = re.search(r"ETENDER\s+Active\s+(\d{4}/[A-Z]+/\d+/V\d+)",s,re.I)
    deadline = re.search(r"Bids close in.{0,60}?("+DATE_EN+r")\s*·\s*("+CLOCK+r")",s)
    pub = re.search(r"Published\s*("+DATE_EN+r")",s)
    if not all((h,ident,deadline,pub)):
        return None
    title = clean(h.get_text(" ",strip=True))
    after_id = s[ident.end():]
    if title not in after_id:
        return None
    org = after_id.split(title,1)[1].split("Bids close in",1)[0].split("·",1)[0].strip()
    if not org or len(org)>300 or "ETENDER Active" in org:
        return None
    out = record(title,org,"Dövlət",url,parse_date(pub[1]),parse_date(deadline[1]),deadline[2],"İkinci mənbə","İkinci mənbədə aktiv; eTender-də yoxlayın",ident[1])
    if out:
        for a in soup.select("a[href]"):
            official = urlsplit(a["href"])
            if official.scheme == "https" and official.hostname == "etender.gov.az" and "/competition/detail/" in official.path:
                out["Rəsmi portal keçidi"] = a["href"]
                break
    return out

def parse_abb(soup,url):
    s=clean(soup.get_text(" ",strip=True))
    pub=re.search(r"elan tarixi:\s*("+DATE_NUM+r")",s,re.I)
    due=re.search(r"təkliflərini təqdim etmələri üçün son tarix\s*("+DATE_AZ+r")(?:-c[ıiuü])?\s*il\s+saat\s*("+CLOCK+r")",s,re.I)
    # The date is parsed only from the explicit offer submission sentence.
    if not (pub and due):
        return None
    headline=soup.find(["h1","h2"])
    # The procurement detail slug is not used as a title; find the actual announcement title.
    titles=[clean(x.get_text(" ",strip=True)) for x in soup.find_all(["h1","h2","h3"])]
    title=next((t for t in titles if relevance(t) and len(t)>15), "")
    if not title:
        return None
    return record(title,"ABB","Özəl sektor",url,parse_date(pub[1]),parse_date(due[1]),due[2],"Rəsmi elan","Rəsmi dərc və son tarix; son vəziyyəti mənbədə yoxlayın")

def parse_card(soup,url):
    s=clean(soup.get_text(" ",strip=True))
    h=soup.find("h1")
    pub=re.search(r"Elan tarixi:\s*("+DATE_AZ+r")",s,re.I)
    due=re.search(r"(Yeni son tarix|Son müraciət tarixi):\s*("+DATE_AZ+r")",s,re.I)
    if not (h and pub and due):
        return None
    title=clean(h.get_text(" ",strip=True))
    status=s[s.find(title)+len(title):pub.start()]
    if not re.search(r"\b(Açıq|Uzadılmış|Bağlı|Ləğv edilmiş)\b",status,re.I):
        return None
    closing=re.search(r"təkliflərini təqdim etmələri üçün son tarix\s*("+DATE_NUM+r")(?:-c[ıiuü])?\s*il\s+saat\s*("+CLOCK+r")",s,re.I)
    deadline=parse_date(due[2])
    clock=closing[2] if closing and parse_date(closing[1]) == deadline else ""
    interestmatch=re.search(r"iştirakımı təsdiq edirəm.{0,80}?("+DATE_NUM+r")(?:-c[ıiuü])?\s*il,?\s*saat\s*("+CLOCK+r")",s,re.I)
    interest= (parse_date(interestmatch[1])+" "+interestmatch[2]) if interestmatch and due[1].casefold()!="yeni son tarix" else ""
    kind="Rəsmi elan"
    note="Rəsmi açıq elan; iştirak şərtlərini yoxlayın"
    if "bağlı" in status.casefold() or "ləğv edilmiş" in status.casefold():
        kind,note="Bağlı","Rəsmi mənbə: bağlı və ya ləğv edilib"
    elif due[1].casefold()=="yeni son tarix" and not clock:
        kind,note="Yoxlanmalıdır","Uzadılmış tarix; yeni saat və iştirak şərtləri dəqiqləşdirilməlidir"
    return record(title,"Azərikard","Özəl sektor",url,parse_date(pub[1]),deadline,clock,kind,note,interest=interest)

def parse_accessbank(soup,url):
    s=clean(soup.get_text(" ",strip=True))
    h=soup.find("h1")
    if not h:
        return None
    title=clean(h.get_text(" ",strip=True))
    body=s.split(title,1)[-1]
    pub=re.search(r"^\s*("+DATE_AZ+r")",body,re.I)
    due=re.search(r"qəbul müddəti\s*(20\d{2})-ci il\s+([a-zəğıöşçü]+)\s+ayının\s+(\d{1,2})-d[əa]\s+saat\s*("+CLOCK+r")",body,re.I)
    if not (pub and due):
        return None
    return record(title,"AccessBank","Özəl sektor",url,parse_date(pub[1]),parse_date(due[3]+" "+due[2]+" "+due[1]),due[4],"Rəsmi elan","Rəsmi dərc və son tarix; son vəziyyəti mənbədə yoxlayın")

def scan():
    rows=[]
    jobs=[
        ("Gbaru","https://gbaru.com/en/etender",r"/en/etender/\d+",parse_gbaru),
        ("ABB","https://abb-bank.az/haqqimizda/satinalmalar/musabiqelerin-elani",r"/(?:az/|en/)?haqqimizda/satinalmalar/musabiqelerin-elani/[^/]+",parse_abb),
        ("Azərikard","https://www.azericard.com/az/satinalma/elanlar/kotirovka",r"/az/satinalma/(?!elanlar|bildirisler)[^/]+",parse_card),
        ("AccessBank","https://www.accessbank.az/az/biznes/announcements/",r"/az/biznes/announcements/\d+/?",parse_accessbank),
    ]
    for name,root,pattern,parser in jobs:
        try:
            links=listing_links(fetch(root),root,pattern)
            if name=="Gbaru":
                # Bound the number of requests; inspect at most 12 public list pages.
                for page in range(2,13):
                    more=listing_links(fetch(root+"?page="+str(page)),root,pattern)
                    if not set(more)-set(links):
                        break
                    links.update(more)
            relevant={u:t for u,t in links.items() if relevance(t) or "disk" in t.casefold()}
            if name=="Azərikard":
                relevant=links
            count=0
            for url in list(relevant)[:35]:
                try:
                    item=parser(fetch(url),url)
                    if item and item["Dərc tarixi"] and item["Son tarix"]:
                        rows.append(item)
                        count+=1
                except (requests.RequestException, ValueError) as exc:
                    print(f"{name}: skipped detail {type(exc).__name__}")
            print(f"{name}: {count} notices parsed from {len(links)} links")
        except (requests.RequestException, ValueError) as exc:
            print(f"{name}: unavailable: {type(exc).__name__}: {exc}")
    return rows

def main():
    data=load_database()
    old=data["records"]
    fresh=scan()
    # Keep discovery timestamps and curated descriptions; accept explicit dates/status updates.
    index={canonical_url(r["URL"]):r for r in old if r.get("URL")}
    byid={r["ID"]:r for r in old}
    modified=[]
    for row in fresh:
        previous=byid.get(row["ID"]) or index.get(canonical_url(row["URL"]))
        if previous:
            if previous.get("Məlumat növü")=="Rəsmi elan" and row["Məlumat növü"]=="İkinci mənbə":
                continue
            row={**previous, **{k:row[k] for k in ("Dərc tarixi","Son tarix","Son saat","İştirak son tarixi","Məlumat növü","Status")}}
            if previous.get("Son tarix") == row["Son tarix"]:
                for key in ("Son saat","İştirak son tarixi"):
                    if previous.get(key) and not row.get(key):
                        row[key]=previous[key]
            if previous.get("Rəsmi portal keçidi"):
                row["Rəsmi portal keçidi"]=previous["Rəsmi portal keçidi"]
        modified.append(row)
    # Closed notices must supersede earlier dates from the same official source.
    replacement={r["ID"]:r for r in modified}
    merged=merge_rows([replacement.get(r["ID"],r) for r in old],modified)
    if merged==old:
        print("No material changes")
        return
    data["records"]=merged
    data["updated_at"]=datetime.now(timezone.utc).isoformat(timespec="minutes")
    temp=PATH.with_suffix(".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(PATH)
    print(f"Updated {len(merged)} records")

if __name__=="__main__":
    main()
