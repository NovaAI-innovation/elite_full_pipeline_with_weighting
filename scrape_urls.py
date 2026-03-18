#!/usr/bin/env python3
import argparse, hashlib, json, time
from pathlib import Path
from urllib.parse import urlparse
import requests

HEADERS = {"User-Agent":"Mozilla/5.0","Accept":"text/html,application/xhtml+xml"}

def slug(u):
    p=urlparse(u); host=p.netloc.replace(":","_"); path=p.path.strip("/").replace("/","_") or "root"
    h=hashlib.md5(u.encode()).hexdigest()[:10]; return f"{host}__{path}__{h}"

def scrape(u, out, timeout, delay):
    out.mkdir(parents=True, exist_ok=True)
    s=slug(u); hp=out/f"{s}.html"; mp=out/f"{s}.json"
    try:
        r=requests.get(u, headers=HEADERS, timeout=timeout, allow_redirects=True); r.raise_for_status()
        hp.write_text(r.text, encoding=r.encoding or "utf-8", errors="ignore")
        meta={"source_url":u,"final_url":r.url,"status_code":r.status_code,"content_type":r.headers.get("Content-Type",""),"saved_html":hp.name}
        mp.write_text(json.dumps(meta, indent=2))
        time.sleep(delay); return {"url":u,"ok":True}
    except Exception as e:
        mp.write_text(json.dumps({"source_url":u,"ok":False,"error":str(e)}, indent=2))
        time.sleep(delay); return {"url":u,"ok":False,"error":str(e)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--urls", nargs="*")
    ap.add_argument("--url-file")
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--delay", type=float, default=1.0)
    a=ap.parse_args()
    urls=[]
    if a.urls: urls+=a.urls
    if a.url_file:
        for l in open(a.url_file, encoding="utf-8"):
            l=l.strip()
            if l and not l.startswith("#"): urls.append(l)
    if not urls: raise SystemExit("No URLs provided")
    seen=set(); dedup=[u for u in urls if not (u in seen or seen.add(u))]
    out=Path(a.out_dir)
    res=[scrape(u,out,a.timeout,a.delay) for u in dedup]
    summ={"total":len(res),"ok":sum(1 for r in res if r["ok"]),"failed":sum(1 for r in res if not r["ok"]),"results":res}
    (out/"_summary.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=2))

if __name__=="__main__": main()
