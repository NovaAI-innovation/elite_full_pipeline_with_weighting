# AGENT PIPELINE INSTRUCTIONS

End-to-end pipeline for creating a single comprehensive PDF from multiple web sources with scoring & weighting.

## Prerequisites
- Linux shell
- Python 3.10+
- Install deps:
  pip install -r requirements.txt
- Set keys:
  export OPENAI_API_KEY="YOUR_KEY"
  export BRAVE_SEARCH_API_KEY="YOUR_KEY"   # optional (for discovery)

## PHASE 1 — DISCOVER (optional)
Use Brave to find sources and scrape them:
python3 brave_search_and_scrape.py \
  --out-dir output/brave_job \
  --query-file sample_queries.txt

Outputs:
- output/brave_job/search_*.json
- output/brave_job/scraped_pages/*.html + *.json

If you already have URLs, skip discovery and go to PHASE 2.

## PHASE 2 — SCRAPE (direct)
python3 scrape_urls.py \
  --out-dir output/raw_pages \
  --url-file urls.txt

Outputs:
- output/raw_pages/*.html + *.json

## PHASE 3 — SYNTHESIZE (SCORING + WEIGHTING)
Choose the directory that contains scraper metadata + HTML:
- direct: output/raw_pages
- brave:  output/brave_job/scraped_pages

python3 scoring_and_weighting_synthesizer.py \
  --in-dir <SCRAPED_DIR> \
  --out-json output/guide.json \
  --out-debug output/debug.json

What it does:
- Scores each source (domain prior, length, status)
- Injects weights into clustering
- Clusters topics (LLM pass)
- Synthesizes final guide preferring higher-weight sources (LLM pass)
- Produces PDF-ready JSON

## PHASE 4 — RENDER PDF
Single:
python3 generate_pdf.py single output/guide.json output/guide.pdf

Batch (if you have many):
Create a manifest and run:
python3 generate_pdf.py batch manifest.json output/pdfs

## Notes
- Always pass explicit output directories.
- Prefer high-signal queries to reduce noise.
- Inspect output/debug.json if quality needs tuning.
- System is deterministic in structure; LLM variability is minimized (low temperature).

## JSON SCHEMA (PDF INPUT)
{
  "title": "string",
  "subtitle": "string",
  "creator_name": "Agent Gen",
  "sections": [
    {"heading":"...", "type":"text|callout|table|code|chart|image|text_image|text_chart",
     "text":"...", "callout":"...", "table":[["..."]], "code":"...", "chart":{...}}
  ]
}
