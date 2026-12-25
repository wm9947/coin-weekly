"""refresh.py 결과를 저장소에 정리한다 (커밋과 푸시는 하지 않는다).

최신   REPORT.md, coin_{summary,indicators,zones,history,analogs,coins}.json      (매주 덮어씀)
보관   results/YYYY/MM/<기준일>_{report.md,summary,indicators,zones,analogs,coins}  (history 는 매주 3년치가 통째로 들어 있어 뺀다)
계산 코드는 저장소에 따로 있으므로 결과 파일에 딸린 코드 사본(meta 의 code)은 빼고 저장한다.
"""
import os, sys, json, shutil
root = os.path.dirname(os.path.abspath(__file__)); st = lambda f: os.path.join(root, "state", f)
names = ("summary", "indicators", "zones", "history", "analogs", "coins")
data = {k: json.load(open(st(k + ".json"), encoding="utf-8")) for k in names}
if not all(d["rows"] for d in data.values()): sys.exit("PUBLISH FAILED: 빈 결과가 있음")
asof = data["summary"]["rows"][0]["asof"]; arch = os.path.join(root, "results", asof[:4], asof[5:7]); os.makedirs(arch, exist_ok=True)
for k, d in data.items():
    d["meta"] = [m for m in d["meta"] if m.get("type") != "code"]
    for p in [os.path.join(root, f"coin_{k}.json")] + ([os.path.join(arch, f"{asof}_{k}.json")] if k != "history" else []):
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, allow_nan=False)
shutil.copyfile(st("report.md"), os.path.join(root, "REPORT.md")); shutil.copyfile(st("report.md"), os.path.join(arch, f"{asof}_report.md"))
print("PUBLISH OK asof", asof, "| archive:", os.path.relpath(arch, root))
