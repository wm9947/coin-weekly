"""매주 수요일 갱신: 시세를 새로 받아 state/*.json 여섯 개와 state/report.md 를 만든다.

사용   python3 refresh.py
실패   필수 시세가 없거나 오래되면 0 이 아닌 코드와 "REFRESH FAILED" 로 끝난다. 그때는 발행하지 않는다.
       선택 자료(업비트·공포탐욕지수)는 못 받으면 그 지표만 빼고 "MISSING" 으로 알린다.
"""
import os, sys, json, pickle
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import fetch as X, coin_state, render


def fail(msg): print("REFRESH FAILED:", msg, flush=True); sys.exit(2)


def attempt(fn, *a):
    try: return fn(*a), None
    except Exception as e: return None, str(e)[:200]


def main():
    for d in ("data", "state"): os.makedirs(d, exist_ok=True)
    today = X.today_utc(); syms = [c[0] for c in X.COINS] + X.MACRO
    with ThreadPoolExecutor(6) as ex: got = dict(zip(syms, ex.map(lambda s: attempt(X.yahoo, s), syms)))
    coins, macro, bad = {}, {}, []
    btc = got["BTC-USD"][0]
    if btc is None: fail("비트코인 시세를 받지 못함: " + got["BTC-USD"][1])
    asof = btc.index[-1]
    if (today - asof).days > 2: fail(f"비트코인 마지막 일봉 {asof.date()} 이 너무 오래됨")
    for s, k, nm in X.COINS:
        d, err = got[s]
        if d is None or (asof - d.index[-1]).days > 2: bad.append(f"{k}({err or '마지막 ' + str(d.index[-1].date())})")
        else: coins[k] = d
    if any(k not in coins for k, nm in coin_state.LEADERS) or len(coins) < 32: fail("대표 코인 또는 코인 수 부족: " + ", ".join(bad))
    for s in X.MACRO:
        d, err = got[s]
        if d is None or (asof - d.index[-1]).days > 6: fail(f"{s} 시세 문제: {err or '마지막 ' + str(d.index[-1].date())}")
        macro[s] = d
    opt, used, missing = {}, [], []
    for k, (nm, fn) in X.OPTIONAL.items():
        s, err = attempt(fn)
        if s is not None and len(s) > 400 and (asof - s.index[-1]).days <= 2: opt[k] = s; used.append(nm)
        else: missing.append(nm); print("MISSING", nm, err or "자료가 짧거나 오래됨", flush=True)
    if bad: print("SKIPPED COINS", ", ".join(bad))
    pickle.dump(dict(coins=coins, macro=macro, optional=opt, used=used, missing=missing, names={k: nm for s, k, nm in X.COINS}), open("data/raw.pkl", "wb"))
    try: coin_state.main(); render.main()
    except Exception as e: import traceback; traceback.print_exc(); fail(repr(e))
    for s in json.load(open("state/summary.json", encoding="utf-8"))["rows"]: print("RESULT", json.dumps(s, ensure_ascii=False))
    print("REFRESH OK asof", asof.date(), "| 코인", len(coins), "| 빠진 선택 자료:", ", ".join(missing) or "없음")


if __name__ == "__main__": main()
