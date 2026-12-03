"""Collect baseline + tiled + afss into the report's table-4 layout."""
import csv
import json
from pathlib import Path

ROOT = Path(r"E:\CitrusDetection")
OUT = ROOT / "runs" / "report" / "table4_full.csv"

ROWS = [
    ("Baseline (YOLO26m 全图)", ROOT / "runs" / "eval" / "test" / "yolo26m_baseline_test" / "metrics.json"),
    ("+A 3x3切片 (YOLO26m)", ROOT / "runs" / "eval" / "test" / "yolo26m_tiled_test" / "metrics.json"),
    ("+B AFSS采样 (YOLO26m)", ROOT / "runs" / "eval" / "test" / "yolo26m_afss_test" / "metrics.json"),
]

def label(row):
    if str(row.get("class_id")) == "all" or str(row.get("category", "")).startswith("All"):
        return "All"
    return "Tree" if row["category"] == "fruit_on_tree" else "Ground"

def main():
    print(f"{'method':24s} {'cls':7s} {'P':>7s} {'R':>7s} {'F1':>7s} {'mAP50':>7s} {'mAP50-95':>9s}")
    print("-" * 74)
    out = []
    for method, path in ROWS:
        d = json.load(open(path, encoding="utf-8"))
        for r in d["rows"]:
            cls = label(r)
            out.append(dict(method=method, cls=cls,
                            precision=round(r["precision"], 4), recall=round(r["recall"], 4),
                            f1=round(r["f1"], 4), map50=round(r["map50"], 4),
                            map50_95=round(r["map50_95"], 4),
                            confidence=d.get("confidence"), mode=d["metadata"].get("mode")))
            print(f"{method:24s} {cls:7s} {r['precision']:7.4f} {r['recall']:7.4f} "
                  f"{r['f1']:7.4f} {r['map50']:7.4f} {r['map50_95']:9.4f}")
    if out:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
            w.writeheader()
            w.writerows(out)
        print(f"\nSaved: {OUT}")
    print("\n=== All 行对比 ===")
    for r in out:
        if r["cls"] == "All":
            print(f"{r['method']:24s} mAP50={r['map50']:.4f}  mAP50-95={r['map50_95']:.4f}")

if __name__ == "__main__":
    main()
