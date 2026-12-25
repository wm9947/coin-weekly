"""템플릿(templates/)에 설정과 결과를 채운다.

page()    대시보드 페이지. 설정만 들어가고 숫자는 들어가지 않으므로, 템플릿이나 config.json 을 바꿨을 때만 다시 올리면 된다.
report()  주간 시황 글. 매주 state/*.json 의 숫자로 채운다.
"""
import hashlib, json, os
import jinja2
from config import CONFIG, LEADERS
ROOT = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(ROOT, "templates")
pc = lambda x: "—" if x is None else f"{x:+.2f}%"
num = lambda x: "—" if x is None else f"{x:,.2f}" if abs(x) >= 1 else f"{x:.6g}"
val = lambda r, k="value": "—" if r[k] is None else (f"{r[k]:+,.2f}" if r["signed"] else f"{r[k]:,.2f}") + r["unit"]


def env():
    # 빠진 이름은 빈칸으로 넘기지 않고 오류로 멈춘다
    e = jinja2.Environment(loader=jinja2.FileSystemLoader(T), undefined=jinja2.StrictUndefined, trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)
    e.filters.update(pc=pc, num=num, val=val); return e


def context(): return dict(CONFIG, leaders=[dict(sym=k, name=n) for k, n in LEADERS])


def page():
    rd = lambda f: open(os.path.join(T, f), encoding="utf-8").read()
    return env().get_template("page.html.j2").render(css=rd("page.css"), js=rd("page.js"), **context())


def report(data):
    s = {r["market"]: r for r in data["summary"]}
    return env().get_template("report.md.j2").render(env=s["ENV"], s=s, indicators=data["indicators"], zones=data["zones"], coins=sorted(data["coins"], key=lambda r: -r["chg7"]), **{k: v for k, v in context().items() if k != "coins"})


def main():
    os.chdir(ROOT); d = {k: json.load(open(f"state/{k}.json", encoding="utf-8"))["rows"] for k in ("summary", "indicators", "zones", "coins")}
    open("state/report.md", "w", encoding="utf-8").write(report(d)); h = page()
    json.dump({"text": h}, open("state/page_doc.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("PAGE sha256", hashlib.sha256(h.encode()).hexdigest()[:16])


if __name__ == "__main__": main()
