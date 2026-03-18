#!/usr/bin/env python3
import argparse, json, sys
from pathlib import Path
from renderer import build_pdf
from validate_input import validate_document, validate_manifest

def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def single(input_json, output_pdf):
    data = load_json(input_json)
    validate_document(data)
    Path(output_pdf).parent.mkdir(parents=True, exist_ok=True)
    build_pdf(data, output_pdf)
    print(f"OK: {output_pdf}")

def batch(manifest_json, output_dir):
    m = load_json(manifest_json)
    validate_manifest(m)
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    for item in m["documents"]:
        inp = Path(item["input"]).resolve()
        outp = out / item["output"]
        data = load_json(inp)
        validate_document(data)
        build_pdf(data, str(outp))
        print(f"OK: {outp}")

def main():
    p = argparse.ArgumentParser(description="Elite PDF Factory")
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("single"); s.add_argument("input_json"); s.add_argument("output_pdf")
    b = sub.add_parser("batch"); b.add_argument("manifest_json"); b.add_argument("output_dir")
    a = p.parse_args()
    try:
        if a.mode=="single": single(a.input_json, a.output_pdf)
        else: batch(a.manifest_json, a.output_dir)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr); sys.exit(1)

if __name__ == "__main__":
    main()
