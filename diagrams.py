from pathlib import Path
import hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def _path(chart):
    key = repr(sorted(chart.items())).encode("utf-8")
    h = hashlib.md5(key).hexdigest()
    d = Path("/tmp/elite_pdf_factory_cache"); d.mkdir(parents=True, exist_ok=True)
    return d / f"chart_{h}.png"

def generate_chart(chart):
    p = _path(chart)
    if p.exists(): return str(p)
    plt.figure(figsize=(6,3.2))
    if chart.get("type","line")=="bar":
        plt.bar(chart["x"], chart["y"])
    else:
        plt.plot(chart["x"], chart["y"], marker="o")
    plt.title(chart.get("title",""))
    if chart.get("x_label"): plt.xlabel(chart["x_label"])
    if chart.get("y_label"): plt.ylabel(chart["y_label"])
    plt.tight_layout(); plt.savefig(p, dpi=160); plt.close()
    return str(p)
