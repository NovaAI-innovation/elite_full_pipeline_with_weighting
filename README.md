# Elite Full Pipeline (with Scoring & Weighting)

End-to-end:
1) Discover (optional) → Brave search + scrape
2) Scrape (direct) → HTML + metadata
3) Synthesize (scoring + weighting) → single PDF input JSON
4) Render → branded PDF

## Install
pip install -r requirements.txt

## Keys
export OPENAI_API_KEY=YOUR_KEY
export BRAVE_SEARCH_API_KEY=YOUR_KEY

## Quickstart (from scraped pages)
python3 scoring_and_weighting_synthesizer.py --in-dir output/raw_pages --out-json output/guide.json
python3 generate_pdf.py single output/guide.json output/guide.pdf

See AGENT_PIPELINE_INSTRUCTIONS.md for full details.
