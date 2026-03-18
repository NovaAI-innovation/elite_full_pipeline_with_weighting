#!/usr/bin/env python3
import argparse, json, os, time
from pathlib import Path
import requests
from scrape_urls import scrape

ENDPOINT="https://api.search.brave.com/res/v1/web/search"

def search(key,q,count,country,lang):
    h={"Accept":"application/json","Accept-Encoding":"gzip","X-Subscription-Token":key}
    r=requests.get(ENDPOINT, headers=h, params={"q":q,"count":count,"country":country,"search_lang":lang}, timeout=30)
    r.raise_for_status(); return r.json()

def urls(payload):
    return [it.get("url") for it in payload.get("web",{}).get("results",[]) if it.get("url")]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--api-key", default=os.environ.get("BRAVE_SEARCH_API_KEY"))
    ap.add_argument("--queries", nargs="*")
    ap.add_argument("--query-file")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--country", default="us")
    ap.add_argument("--search-lang", default="en")
    ap.add_argument("--search-delay", type=float, default=1.0)
    ap.add_argument("--scrape-delay", type=float, default=1.0)
    ap.add_argument("--timeout", type=int, default=20)
    a=ap.parse_args()
    if not a.api_key: raise SystemExit("Missing Brave API key")
    qs=[]
    if a.queries: qs+=a.queries
    if a.query_file:
        for l in open(a.query_file, encoding="utf-8"):
            l=l.strip()
            if l and not l.startswith("#"): qs.append(l)
    qs=qs[:5]
    if not qs: raise SystemExit("No queries")
    out=Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    allu=[]; searches=[]
    for i,q in enumerate(qs,1):
        p=search(a.api_key,q,a.count,a.country,a.search_lang)
        us=urls(p)
        (out/f"search_{i}.json").write_text(json.dumps(p, indent=2))
        searches.append({"query_index":i,"query":q,"url_count":len(us),"urls":us})
        allu+=us; time.sleep(a.search_delay)
    seen=set(); dedup=[u for u in allu if not (u in seen or seen.add(u))]
    sp=out/"scraped_pages"; sp.mkdir(parents=True, exist_ok=True)
    scraped=[scrape(u, sp, a.timeout, a.scrape_delay) for u in dedup]
    summ={"query_count":len(qs),"unique_url_count":len(dedup),"searches":searches,
          "scraped_ok":sum(1 for r in scraped if r["ok"]),"scraped_failed":sum(1 for r in scraped if not r["ok"])}
    (out/"_summary.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=2))

if __name__=="__main__": main()
