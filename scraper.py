"""UMM ZU RECORDS new arrivals snapshot; published_at is the listing date in JST."""
import json, time, re, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urljoin, quote, unquote
from datetime import datetime, timezone, timedelta
from html import unescape
from concurrent.futures import ThreadPoolExecutor

BASE = "https://ummzurecords.com"
COLLECTION = BASE + "/collections/new-arrivals"
JST = timezone(timedelta(hours=9))
ROOT = Path(__file__).resolve().parent

def get(url):
    for i in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent":"UMMZU-checklist/1.0 (personal record checklist)"}), timeout=25) as r:
                return r.read().decode()
        except Exception:
            if i == 2: raise
            time.sleep(2 ** i)

def products():
    result = {}
    for page in range(1, 51):
        batch = json.loads(get(COLLECTION + "/products.json?" + urlencode({"limit":250,"page":page})))["products"]
        if not batch: break
        for p in batch: result[str(p["id"])] = p
        if len(batch) < 250: break
    else: raise RuntimeError("Pagination limit reached")
    if not result: raise RuntimeError("No products returned")
    return result

def metadata(html):
    result = {}
    for tag in re.findall(r'<[^>]+\bdata-product-url="[^"]+"[^>]*>', html, re.S):
        attrs = dict((k,unescape(v)) for k,v in re.findall(r'([\w-]+)="([^"]*)"',tag))
        if attrs.get("data-artist"):
            result[unquote(attrs["data-product-url"])] = (attrs["data-artist"],attrs.get("data-label",""))
    return result

def detail(p):
    path = "/products/" + p["handle"]
    html = get(BASE + quote(path, safe="/"))
    m = metadata(html).get(path)
    if m: return m
    artist = re.search(r'class="umm-zu-product-artist"[^>]*>(.*?)</p>',html,re.S)
    label = re.search(r'class="umm-zu-card-meta"[^>]*>(.*?)</p>',html,re.S)
    return (unescape(re.sub('<[^>]*>','',artist[1])).strip() if artist else "",
            unescape(label[1].split(" / ")[0]).strip() if label else "")

def record(p, pair):
    artist,label = pair
    return {"id":str(p["id"]), "artist":artist, "title":p["title"], "label":label,
            "format":p.get("product_type",""), "genre":", ".join(p.get("tags",[])),
            "img":urljoin(BASE, p["images"][0]["src"]) if p.get("images") else "",
            "url":BASE+"/products/"+quote(p["handle"],safe=""), "used":False,"preorder":False,
            "inStock":any(v.get("available") for v in p["variants"])}

def run():
    path=ROOT/"data.json"
    old=json.loads(path.read_text()) if path.exists() else []
    seen={r["id"] for g in old for r in g["records"]}
    all_products=products()
    candidates=[p for k,p in all_products.items() if k not in seen]
    print(f"Collection: {len(all_products)}; unseen: {len(candidates)}",flush=True)
    if not candidates: return
    # Collection cards contain artist and label, avoiding a request per item where possible.
    cards={}
    for page in range(1,51):
        html=get(COLLECTION+"?page="+str(page))
        cards.update(metadata(html))
        if not re.search(r'pagination__item--next|href="[^"]*page='+str(page+1)+r'(?:&|")',html): break
    def enrich(p):
        key="/products/"+p["handle"]
        return record(p,cards[key] if key in cards else detail(p))
    groups={g["date"]:g for g in old}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for p,r in zip(candidates,pool.map(enrich,candidates)):
            date=datetime.fromisoformat(p["published_at"]).astimezone(JST).date().isoformat()
            groups.setdefault(date,{"date":date,"category":"new","records":[]})["records"].append(r)
    result=sorted(groups.values(),key=lambda g:g["date"],reverse=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    tmp.replace(path)
    print(f"Saved {len(result)} days / {sum(len(g['records']) for g in result)} records",flush=True)

if __name__=="__main__": run()
