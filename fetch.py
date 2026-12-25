"""시세 수집. 필수는 Yahoo Finance, 나머지(업비트·공포탐욕지수)는 받으면 쓰고 못 받으면 그 지표만 뺀다.

코인은 UTC 자정(한국 시각 오전 9시)에 하루가 끝난다. 아직 끝나지 않은 오늘 일봉은 버린다.
"""
import time, datetime
import pandas as pd, requests
from config import CONFIG

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36", "Accept": "application/json"})

COINS = [(c["yahoo"], c["sym"], c["name"]) for c in CONFIG["coins"]]
MACRO = ["KRW=X", "^IXIC", "DX-Y.NYB", "^TNX"]


def today_utc():
    return pd.Timestamp(datetime.datetime.now(datetime.timezone.utc).date())


def get(url, tries=4, **params):
    err = None
    for a in range(tries):
        try:
            r = S.get(url, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            err = f"HTTP {r.status_code}"
            if r.status_code in (400, 403, 404, 451): break
        except requests.exceptions.ProxyError as e: err = "프록시가 접속을 막음 " + str(e)[-80:]; break
        except Exception as e: err = repr(e)[:120]
        time.sleep(1.5 * (a + 1))
    raise RuntimeError(f"{url} -> {err}")


def yahoo(sym):
    """일봉 DataFrame(C 종가, V 거래대금). 날짜는 거래소 현지 날짜(코인은 UTC)이며 오늘(UTC) 일봉은 뺀다."""
    err = None
    for host in ("query1", "query2"):
        try:
            j = get(f"https://{host}.finance.yahoo.com/v8/finance/chart/{sym}", period1=0, period2=4000000000, interval="1d"); break
        except RuntimeError as e: err = e
    else: raise err
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]; off = r["meta"].get("gmtoffset", 0)
    idx = (pd.to_datetime(r["timestamp"], unit="s") + pd.Timedelta(seconds=off)).normalize()
    d = pd.DataFrame({"C": q["close"], "V": q["volume"]}, index=idx, dtype="float64").dropna(subset=["C"])
    d = d[~d.index.duplicated(keep="last")]
    return d[(d.index < today_utc()) & (d.C > 0)]


def upbit_btc():
    """업비트 KRW-BTC 일봉 종가(원). 업비트 일봉도 UTC 자정 기준이다."""
    out, to = {}, None
    for _ in range(40):
        p = dict(market="KRW-BTC", count=200)
        if to: p["to"] = to
        rows = get("https://api.upbit.com/v1/candles/days", **p)
        if not rows: break
        for r in rows: out[pd.Timestamp(r["candle_date_time_utc"][:10])] = float(r["trade_price"])
        to = rows[-1]["candle_date_time_utc"] + "Z"; time.sleep(.15)
        if len(rows) < 200: break
    s = pd.Series(out).sort_index(); return s[s.index < today_utc()]


def fear_greed():
    d = get("https://api.alternative.me/fng/", limit=0)["data"]
    s = pd.Series({pd.Timestamp(int(r["timestamp"]), unit="s").normalize(): float(r["value"]) for r in d}).sort_index()
    return s[s.index < today_utc()]


OPTIONAL = {"kimchi": ("업비트", upbit_btc), "fng": ("공포·탐욕 지수", fear_greed)}
