#!/usr/bin/env python3
import argparse, json, math
from pathlib import Path
from urllib.parse import urlparse
from openai import OpenAI

client = OpenAI()

# Heuristic scoring weights (0-1)
def score_source(meta: dict, html: str) -> float:
    url = (meta.get("final_url") or meta.get("source_url") or "")
    netloc = urlparse(url).netloc.lower()
    status = 1.0 if meta.get("status_code")==200 else 0.5
    length = min(len(html)/50000.0, 1.0)  # cap
    # domain prior
    good = ("docs.", "readthedocs", "developer.", "learn.", "w3schools", "mozilla.org", "python.org")
    bad = ("medium.com", "dev.to", "towardsdatascience.com")
    dom = 0.8
    if any(g in netloc for g in good): dom = 1.0
    if any(b in netloc for b in bad): dom = 0.6
    # combine
    return round(0.4*dom + 0.3*length + 0.3*status, 4)

def clean_html_to_text(html: str) -> str:
    # light stripping
    return html.replace("<"," ").replace(">"," ")

SYSTEM_CLUSTER = """Group the following weighted texts into logical topics.
Prefer content from higher-weight sources when conflicts occur.
Return JSON:
{
 "topics": [
   {"name":"...", "content":"...", "sources":[{"url":"...","weight":0.0}, ...]},
   ...
 ]
}
"""

SYSTEM_SYNTH = """Synthesize a comprehensive guide from weighted, topic-organized content.
Rules:
- Prefer higher-weight sources on conflicts
- Deduplicate
- Be concise and accurate
Return JSON:
{
 "title":"...",
 "overview":"...",
 "core_concepts":["..."],
 "steps":["..."],
 "advanced":["..."],
 "examples":["..."],
 "best_practices":["..."],
 "pitfalls":["..."],
 "summary":"..."
}
"""

def load_sources(in_dir: Path):
    items=[]
    for mp in sorted(in_dir.glob("*.json")):
        if mp.name.startswith("_"): continue
        try:
            meta=json.loads(mp.read_text(encoding="utf-8"))
        except Exception:
            continue
        html_name = meta.get("saved_html")
        if not html_name: continue
        hp = mp.parent / html_name
        if not hp.exists(): continue
        html = hp.read_text(encoding="utf-8", errors="ignore")
        w = score_source(meta, html)
        items.append({"url": meta.get("final_url") or meta.get("source_url") or "",
                      "weight": w,
                      "text": clean_html_to_text(html)})
    return items

def chunk(s, n=8000):
    return [s[i:i+n] for i in range(0, len(s), n)]

def cluster_weighted(items):
    # build a weighted concatenation, annotate each block
    blocks=[]
    for it in items:
        header=f"[URL]={it['url']} [WEIGHT]={it['weight']}\n"
        blocks.append(header + it["text"][:12000])
    combined = "\n\n---\n\n".join(blocks)
    parts = chunk(combined, 18000)
    clusters=[]
    for p in parts:
        res = client.chat.completions.create(
            model="gpt-5-nano",
            temperature=0.2,
            messages=[{"role":"system","content":SYSTEM_CLUSTER},
                      {"role":"user","content":p}]
        )
        clusters.append(json.loads(res.choices[0].message.content))
    # merge topics lists
    merged={"topics":[]}
    for c in clusters:
        merged["topics"].extend(c.get("topics",[]))
    return merged

def synthesize(merged):
    res = client.chat.completions.create(
        model="gpt-5-nano",
        temperature=0.2,
        messages=[{"role":"system","content":SYSTEM_SYNTH},
                  {"role":"user","content":json.dumps(merged)[:20000]}]
    )
    return json.loads(res.choices[0].message.content)

def to_pdf_json(structured, items):
    urls = [it["url"] for it in items if it["url"]]
    secs=[]
    secs.append({"heading":"Overview","type":"text","text":structured["overview"]})
    secs.append({"heading":"Core Concepts","type":"callout","callout":" | ".join(structured["core_concepts"][:6])})
    secs.append({"heading":"Step-by-Step Guide","type":"text","text":"\n\n".join(structured["steps"])})
    secs.append({"heading":"Advanced Insights","type":"text","text":"\n\n".join(structured["advanced"])})
    if structured.get("examples"):
        secs.append({"heading":"Examples / Code","type":"code","code":"\n\n".join(structured["examples"])})
    secs.append({"heading":"Best Practices","type":"callout","callout":" | ".join(structured["best_practices"][:6])})
    secs.append({"heading":"Common Pitfalls","type":"callout","callout":" | ".join(structured["pitfalls"][:6])})
    secs.append({"heading":"Summary","type":"text","text":structured["summary"]})
    if urls:
        secs.append({"heading":"Sources","type":"callout","callout":" | ".join(urls[:12])})
    return {"title": structured.get("title","Comprehensive Guide"),
            "subtitle":"Multi-source synthesized (weighted)",
            "creator_name":"Agent Gen",
            "sections": secs}

def main():
    ap=argparse.ArgumentParser(description="Scoring + weighting multi-source synthesizer")
    ap.add_argument("--in-dir", required=True, help="dir with scraper metadata + html")
    ap.add_argument("--out-json", required=True, help="pdf input json output")
    ap.add_argument("--out-debug", help="optional debug json with scores/clusters")
    a=ap.parse_args()
    items = load_sources(Path(a.in_dir))
    if not items: raise SystemExit("No valid sources found")
    merged = cluster_weighted(items)
    final = synthesize(merged)
    pdf = to_pdf_json(final, items)
    Path(a.out_json).write_text(json.dumps(pdf, indent=2), encoding="utf-8")
    if a.out_debug:
        Path(a.out_debug).write_text(json.dumps({"items":items, "merged":merged}, indent=2), encoding="utf-8")
    print("OK: synthesized", a.out_json)

if __name__=="__main__": main()
