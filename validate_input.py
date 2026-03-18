ALLOWED_TYPES = {"text","callout","table","code","chart","image","text_image","text_chart"}
ALLOWED_CALLOUT = {"auto","box","border","highlight"}

def _req(cond, msg):
    if not cond: raise ValueError(msg)

def validate_document(d):
    _req(isinstance(d, dict), "doc must be object")
    _req(isinstance(d.get("title"), str) and d["title"].strip(), "title required")
    _req(isinstance(d.get("sections"), list) and d["sections"], "sections list required")
    for i, s in enumerate(d["sections"]):
        _req(isinstance(s.get("heading"), str) and s["heading"].strip(), f"sections[{i}].heading required")
        if "type" in s: _req(s["type"] in ALLOWED_TYPES, f"sections[{i}].type invalid")
        if "callout_style" in s: _req(s["callout_style"] in ALLOWED_CALLOUT, f"sections[{i}].callout_style invalid")
    return True

def validate_manifest(m):
    _req(isinstance(m, dict), "manifest must be object")
    _req(isinstance(m.get("documents"), list) and m["documents"], "documents required")
    for i, it in enumerate(m["documents"]):
        _req(isinstance(it.get("input"), str) and it["input"], f"documents[{i}].input required")
        _req(isinstance(it.get("output"), str) and it["output"], f"documents[{i}].output required")
    return True
