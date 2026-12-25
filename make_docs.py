"""올린 데이터 파일 주소로 대시보드의 datasets/<이름> 문서에 덮어쓸 내용(docs/ds_<이름>.json)을 만든다.

사용   python3 make_docs.py summary=/_blob/xxx indicators=... zones=... history=... analogs=... coins=...
"""
import sys, os, json, datetime
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("docs", exist_ok=True)
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
names = {"summary", "indicators", "zones", "history", "analogs", "coins"}; got = dict(a.split("=", 1) for a in sys.argv[1:])
if set(got) != names or not all(u.startswith("/_blob/") for u in got.values()): sys.exit(f"여섯 개의 /_blob/ 주소가 모두 필요함: {sorted(names)}")
for k, u in got.items():
    json.dump({"source": {"kind": "file", "url": u, "name": k + ".json", "format": "json"}, "updated": {"at": now, "by": "Claude"}}, open(f"docs/ds_{k}.json", "w"), ensure_ascii=False)
    print(os.path.abspath(f"docs/ds_{k}.json"))
