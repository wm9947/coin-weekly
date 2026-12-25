"""코인 시황 지표: 현재 값, 과거 분포에서의 위치, 같은 위치였던 날 이후의 수익률.

입력  data/raw.pkl (refresh.py 가 만든다): 코인 38종 일봉과 거시 지표(Yahoo Finance), 선택 자료(업비트·공포탐욕지수)
출력  state/{summary,indicators,zones,history,analogs,coins}.json  ({rows, meta})
정의  하루 = UTC 자정 마감(한국 시각 오전 9시). 기간은 모두 달력일이다.
      백분위 = 그 지표의 전체 기간 값 가운데 현재 값 이하인 날의 비율(0~100)
      점수 = 백분위를 낮을수록 공포, 높을수록 과열이 되도록 방향을 맞춘 값
      종합 점수 = 가격 지표 5개(1년 고점 대비, 200일선 대비, 30일·90일 수익률, RSI 14) 점수 평균의 백분위
      장세 점수 = 조사한 코인 전체의 "가격 지표 5개 점수 평균"을 그날 거래되던 코인끼리 똑같은 비중으로 평균한 값의 백분위.
                 점수 기록이 1년 이상인 코인만, 그런 코인이 10개 이상인 날부터 계산한다
      같은 위치 = 현재 백분위 ±5포인트(양 끝에서는 하위·상위 10%) 안에 있던 과거 날
      이후 수익률 = 그날 종가에서 30·90·180일 뒤 종가까지. 코인은 몇 번의 폭등이 평균을 끌어올려서 평균 대신 중앙값을 쓴다
      시기 수 = 해당하는 날을 30일 넘게 떨어진 묶음으로 센 수
"""
import json, pickle, datetime
import numpy as np, pandas as pd
from config import LEADERS

ZONES = [("공포", 0, 10), ("약세", 10, 30), ("중립", 30, 70), ("강세", 70, 90), ("과열", 90, 100.001)]
CORE = ("dd365", "d200", "ret30", "ret90", "rsi14")
EASY = {
    "dd365": ("1년 고점 대비", "최근 365일 종가 최고치보다 얼마나 내려와 있는지입니다. 낙폭이 클수록 공포 쪽입니다."),
    "d200": ("200일 이동평균 대비", "최근 200일 종가 평균보다 가격이 몇 % 위나 아래에 있는지입니다. 아래에 있으면 장기 하락 추세로 봅니다."),
    "ret30": ("최근 30일 수익률", "30일 전과 비교한 등락률로, 단기 흐름을 나타냅니다."),
    "ret90": ("최근 90일 수익률", "90일 전과 비교한 등락률로, 중기 흐름을 나타냅니다."),
    "rsi14": ("RSI(14일)", "최근 14일의 상승폭과 하락폭을 비교해 0~100으로 나타낸 값입니다. 통상 70 이상은 단기 과열, 30 이하는 단기 침체로 해석합니다."),
    "w200": ("200주 이동평균 대비", "최근 1,400일(200주) 종가 평균과 비교한 위치입니다. 몇 년 단위 흐름에서 싼지 비싼지를 볼 때 씁니다."),
    "rv30": ("30일 변동성(연율)", "최근 30일 일간 등락률의 표준편차를 1년 기준으로 환산한 값입니다. 코인은 급등할 때도 커지므로 방향을 정하지 않은 참고 지표입니다."),
    "vol": ("거래대금(90일 평균 대비)", "최근 7일 평균 거래대금을 90일 평균으로 나눈 값입니다. 1보다 크면 평소보다 거래가 활발합니다. 방향을 정하지 않은 참고 지표입니다."),
    "vsbtc": ("비트코인 대비(90일 변화)", "이 코인이 비트코인보다 90일 동안 얼마나 더 올랐는지입니다. 양수면 비트코인 밖으로 자금이 퍼지는 분위기로 봅니다."),
    "b50": ("50일선 위 알트코인 비율", "가격이 자신의 50일 평균보다 높은 알트코인의 비율입니다. 비트코인만 오르는지, 시장 전반이 함께 오르는지를 봅니다."),
    "b200": ("200일선 위 알트코인 비율", "가격이 자신의 200일 평균보다 높은 알트코인의 비율입니다. 장기 상승 추세인 코인이 얼마나 많은지를 나타냅니다."),
    "alt": ("비트코인을 이긴 알트코인 비율", "최근 90일 수익률이 비트코인보다 높은 알트코인의 비율입니다. 75%를 넘으면 흔히 '알트 시즌'이라고 부릅니다."),
    "kimchi": ("김치 프리미엄", "업비트 비트코인 가격이 해외 가격(원/달러 환율로 환산)보다 몇 % 비싼지입니다. 높을수록 국내 매수세가 과열된 상태로 봅니다."),
    "fng": ("공포·탐욕 지수", "alternative.me가 변동성, 거래량, 소셜 미디어 등을 합쳐 매일 발표하는 0~100 지수입니다. 낮을수록 공포입니다."),
    "corr": ("나스닥과의 상관계수(90일)", "최근 90거래일 동안 비트코인과 나스닥 지수가 함께 움직인 정도입니다. 1에 가까울수록 주식과 같이 움직입니다. 참고 지표입니다."),
    "dxy": ("달러 지수(60일 변화)", "주요 통화 대비 달러 가치가 60일 동안 얼마나 올랐는지입니다. 달러 강세는 대개 위험자산에 부담이어서 공포 쪽으로 봅니다."),
    "t10": ("미국 10년 국채 금리", "여러 자산 가격의 기준이 되는 금리입니다. 방향을 정하지 않은 참고 지표입니다."),
    "fx": ("원/달러 환율", "원화로 코인을 살 때 가격에 그대로 반영되는 환율입니다. 방향을 정하지 않은 참고 지표입니다."),
}
SIGNED = {"dd365", "d200", "ret30", "ret90", "w200", "vsbtc", "kimchi", "dxy", "corr"}


def zone(s): return next(z for z, lo, hi in ZONES if lo <= s < hi)
def r2(x, d=2): return None if x is None or not np.isfinite(x) else round(float(x), d)
def price(x): return None if not np.isfinite(x) else float(f"{x:.6g}") if abs(x) < 1 else round(float(x), 2)


def rsi(s, n=14):
    d = s.diff(); w = lambda x: x.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(); up, dn = w(d.clip(lower=0)), w(-d.clip(upper=0))
    return 100 * up / (up + dn)


def episodes(mask, gap=30):
    pos = np.flatnonzero(np.asarray(mask)); return int(1 + (np.diff(pos) > gap).sum()) if len(pos) else 0


def score_of(pct, orient, n):
    """방향이 -1 인 지표는 뒤집는다. 가장 낮은 값이 100 이 되도록 100/n 을 더한다."""
    return pct if orient == 1 else 100 - pct + 100 / n


class Market:
    """한 묶음의 지표를 px(이후 수익률을 재는 가격) 기준으로 평가한다."""
    def __init__(self, code, px, inds):
        self.code, self.px, self.inds = code, px, inds   # inds: (키, 묶음, 값 Series, 단위, 방향)
        self.fwd = {h: (px.shift(-h) / px - 1) * 100 for h in (30, 90, 180)}
        self.F = pd.DataFrame({k: s.reindex(px.index) for k, g, s, u, o in inds}); self.PCT = self.F.rank(pct=True) * 100
        self.S = pd.DataFrame({k: score_of(self.PCT[k], o, self.PCT[k].notna().sum()) for k, g, s, u, o in inds if o})

    def after(self, mask):
        mk = mask & self.fwd[90].notna(); o = dict(days=int(mk.sum()), episodes=episodes(mk))
        for h in (30, 90):
            x = self.fwd[h][mask & self.fwd[h].notna()]; o[f"f{h}"] = r2(x.median()); o[f"w{h}"] = r2((x > 0).mean() * 100, 1)
        x = self.fwd[90][mk]; o["p10_90"] = r2(x.quantile(.1)); o["p90_90"] = r2(x.quantile(.9)); return o

    def rows(self):
        out = []
        for j, (k, g, s, u, o) in enumerate(self.inds):
            p = self.PCT[k].iloc[-1]
            if not np.isfinite(p): raise ValueError(f"{self.code} {k}: 기준일 값이 없음")
            lo, hi = max(0, min(90, p - 5)), min(100, max(10, p + 5)); sc = float(self.S[k].iloc[-1]) if o else None
            w = self.F[k].iloc[-8]
            out.append(dict(id=f"{self.code}_{k}", market=self.code, ord=j, grp=g, easy=EASY[k][0], what=EASY[k][1], value=r2(self.F[k].iloc[-1]), prev=r2(w), unit=u, signed="Y" if k in SIGNED else "",
                            pct=r2(p, 1), score=r2(sc, 1), zone=zone(min(sc, 100)) if o else "참고 지표", in_comp="포함" if k in CORE else "", since=int(self.F[k].first_valid_index().year), **self.after((self.PCT[k] >= lo) & (self.PCT[k] <= hi))))
        return out


def price_inds(c, v):
    g = "추세·낙폭"; roll = lambda n: c.rolling(n).mean()
    return [("dd365", g, (c / c.rolling(365).max() - 1) * 100, "%", 1), ("d200", g, (c / roll(200) - 1) * 100, "%", 1), ("ret30", g, (c / c.shift(30) - 1) * 100, "%", 1),
            ("ret90", g, (c / c.shift(90) - 1) * 100, "%", 1), ("rsi14", g, rsi(c), "", 1), ("w200", "장기 위치·변동성", (c / roll(1400) - 1) * 100, "%", 1),
            ("rv30", "장기 위치·변동성", c.pct_change().rolling(30).std() * np.sqrt(365) * 100, "%", 0), ("vol", "장기 위치·변동성", v.rolling(7).mean() / v.rolling(90).mean(), "배", 0)]


def frames(raw):
    """코인 종가 표를 비트코인 날짜에 맞춘다. 며칠 빠진 날은 앞 값으로 3일까지만 채운다."""
    asof = raw["coins"]["BTC"].index[-1]; idx = pd.date_range(raw["coins"]["BTC"].index[0], asof)
    C = pd.DataFrame({k: d.C.reindex(idx).ffill(limit=3) for k, d in raw["coins"].items()}); V = pd.DataFrame({k: d.V.reindex(idx) for k, d in raw["coins"].items()})
    M = pd.DataFrame({k: d.C.reindex(d.index.union(idx)).ffill(limit=7).reindex(idx) for k, d in raw["macro"].items()})
    return C, V, M


def breadth(alts, n):
    ma = alts.rolling(n).mean(); ok = ma.notna() & alts.notna(); cnt = ok.sum(axis=1)
    return (((alts > ma) & ok).sum(axis=1) / cnt * 100).where(cnt >= 10)


def env_inds(C, M, raw):
    btc = C.BTC; alts = C.drop(columns="BTC"); r90 = alts / alts.shift(90); ok = r90.notna(); cnt = ok.sum(axis=1); idx = C.index
    beat = (r90.gt(btc / btc.shift(90), axis=0) & ok).sum(axis=1) / cnt * 100
    ix = raw["macro"]["^IXIC"].C; ix = ix[ix.index >= idx[0]]; b = btc.reindex(ix.index)
    corr = b.pct_change(fill_method=None).rolling(90, min_periods=80).corr(ix.pct_change()).reindex(idx).ffill(limit=7)
    al = lambda s, n=3: s.reindex(idx).ffill(limit=n); o = raw.get("optional", {}); I = []
    if "fng" in o: I.append(("fng", "투자 심리·수급", al(o["fng"]), "", 1))
    if "kimchi" in o: I.append(("kimchi", "투자 심리·수급", (al(o["kimchi"]) / (btc * M["KRW=X"]) - 1) * 100, "%", 1))
    a = "알트코인 전반"; e = "거시 환경"; dx = M["DX-Y.NYB"]
    return I + [("b50", a, breadth(alts, 50), "%", 1), ("b200", a, breadth(alts, 200), "%", 1), ("alt", a, beat.where(cnt >= 10), "%", 1),
                ("dxy", e, (dx / dx.shift(60) - 1) * 100, "%", -1), ("corr", e, corr, "", 0), ("t10", e, M["^TNX"], "%", 0), ("fx", e, M["KRW=X"], "원", 0)]


def composite(c):
    """가격 지표 5개 점수의 평균(원점수)과 그 백분위(종합 점수)."""
    m = Market("", c, price_inds(c, c)[:len(CORE)]); raw = m.S[list(CORE)].mean(axis=1, skipna=False); return raw, raw.rank(pct=True) * 100


def zone_rows(m, cp):
    cz = zone(cp.iloc[-1])
    return [dict(id=f"{m.code}_{z}", market=m.code, zone=z, lo=lo, hi=min(hi, 100), **m.after((cp >= lo) & (cp < hi)), current="현재" if z == cz else "") for z, lo, hi in ZONES]


def score_fields(m, cp, zr):
    now = next(r for r in zr if r["current"]); base = m.after(cp.notna())
    return dict(comp_pct=r2(cp.iloc[-1], 1), zone=zone(cp.iloc[-1]), prev_pct=r2(cp.iloc[-8], 1), prev_zone=zone(cp.iloc[-8]), z_f90=now["f90"], z_w90=now["w90"], z_p10=now["p10_90"], z_p90=now["p90_90"], z_days=now["days"], z_eps=now["episodes"],
                base30=base["f30"], bw30=base["w30"], base90=base["f90"], bw90=base["w90"], since=int(cp.first_valid_index().year))


def hist_rows(code, c, cp):
    H = pd.DataFrame(dict(close=c, ma200=c.rolling(200).mean(), comp=cp)).iloc[-1095:]
    return [dict(id=f"{code}_{d.date()}", market=code, date=str(d.date()), close=price(r.close), ma200=price(r.ma200), comp_pct=r2(r.comp, 1)) for d, r in H.iterrows()]


def asset(code, name, c, v, extra, fx):
    first = c.first_valid_index(); c = c[first:]; v = v[first:]; m = Market(code, c, price_inds(c, v) + extra)
    cp = composite(c)[1]; t = c.index[-1]; rows = m.rows(); zr = zone_rows(m, cp); y = c.iloc[-365:]
    s = dict(market=code, name=name, asof=str(t.date()), level=price(c.iloc[-1]), level_krw=price(c.iloc[-1] * fx), chg7=r2((c.iloc[-1] / c.iloc[-8] - 1) * 100), chg30=r2((c.iloc[-1] / c.iloc[-31] - 1) * 100),
             high365=price(y.max()), high_date=str(y.idxmax().date()), dd365=r2(m.F.dd365.iloc[-1]), **score_fields(m, cp, zr))
    hist = hist_rows(code, c, cp)
    # 가장 비슷했던 과거: 점수 5개의 거리가 가까운 날. 180일 뒤 수익률이 있는 날만, 서로 90일 넘게 떨어진 것만
    A = m.S[list(CORE)]; cand = A[m.fwd[180].notna()].dropna(); dist = np.sqrt(((cand - A.iloc[-1]) ** 2).mean(axis=1)).sort_values(); pick = []
    for d in dist.index:
        if all(abs((d - q).days) > 90 for q in pick): pick.append(d)
        if len(pick) == 6: break
    ana = [dict(id=f"{code}_{i + 1}", market=code, rank=i + 1, date=str(d.date()), level=price(c[d]), dd365=r2(m.F.dd365[d]), comp_pct=r2(cp[d], 1), dist=r2(dist[d], 1), **{f"f{h}": r2(m.fwd[h][d]) for h in m.fwd}) for i, d in enumerate(pick)]
    return s, rows, zr, hist, ana


MIN_SCORE_DAYS = 365


def coin_rows(C, names, fx, scores):
    lead = {k for k, nm in LEADERS}
    out = []
    for i, k in enumerate(C.columns):
        c = C[k]; n = int(c.notna().sum()); p = c.iloc[-1]; q = scores[k]; has = int(q.notna().sum()) >= MIN_SCORE_DAYS; now = q.iloc[-1] if has else np.nan; chg = lambda h: r2((p / c.iloc[-1 - h] - 1) * 100) if n > h else None
        out.append(dict(id=k, ord=i, sym=k, name=names[k], leader="대표" if k in lead else "", comp_pct=r2(now, 1), prev_pct=r2(q.iloc[-8], 1) if has else None, zone=zone(now) if has else "기록 부족", since=str(q.first_valid_index().date())[:7] if has else None, short="Y" if has and q.notna().sum() < 1095 else "", price=price(p), krw=price(p * fx), chg7=chg(7), chg30=chg(30), chg90=chg(90), dd365=r2((p / c.iloc[-365:].max() - 1) * 100),
                        d200=r2((p / c.iloc[-200:].mean() - 1) * 100) if n >= 200 else None))
    if any(r["price"] is None or r["chg7"] is None for r in out): raise ValueError("기준일 시세가 없는 코인: " + ", ".join(r["id"] for r in out if r["price"] is None or r["chg7"] is None))
    return out


def build(raw):
    C, V, M = frames(raw); C = C[[k for k in C if np.isfinite(C[k].iloc[-1]) and np.isfinite(C[k].iloc[-8])]]; fx = float(M["KRW=X"].iloc[-1]); out = {k: [] for k in ("summary", "indicators", "zones", "history", "analogs", "coins")}
    for k, nm in LEADERS:
        rel = C[k] / C.BTC; extra = [] if k == "BTC" else [("vsbtc", "장기 위치·변동성", (rel / rel.shift(90) - 1) * 100, "%", 1)]
        s, r, z, h, a = asset(k, nm, C[k], V[k], extra, fx); out["summary"].append(s); out["indicators"] += r; out["zones"] += z; out["history"] += h; out["analogs"] += a
    comps = {k: composite(C[k][C[k].first_valid_index():]) for k in C}; scores = {k: x[1].reindex(C.index) for k, x in comps.items()}
    R = pd.DataFrame({k: x[0] for k, x in comps.items() if x[0].notna().sum() >= MIN_SCORE_DAYS}).reindex(C.index)
    mk = R.mean(axis=1).where(R.notna().sum(axis=1) >= 10); cp = mk.rank(pct=True) * 100
    env = Market("ENV", C.BTC, env_inds(C, M, raw)); er = env.rows(); zr = zone_rows(env, cp); out["indicators"] += er; out["zones"] += zr; out["history"] += hist_rows("ENV", C.BTC, cp); out["coins"] = coin_rows(C, raw["names"], fx, scores)
    w = [r["chg7"] for r in out["coins"]]; alt = sorted(out["coins"], key=lambda r: r["chg7"]); nz = lambda z: sum(r["zone"] == z for r in out["coins"])
    out["summary"].insert(0, dict(market="ENV", name="전체 장세", asof=out["summary"][0]["asof"], **score_fields(env, cp, zr), n_coins=len(w), n_scored=int(R.shape[1]), n_up=sum(x > 0 for x in w), n_down=sum(x <= 0 for x in w), med7=r2(float(np.median(w))),
                                  best=alt[-1]["name"], best7=alt[-1]["chg7"], worst=alt[0]["name"], worst7=alt[0]["chg7"], n_fear=nz("공포"), n_weak=nz("약세"), n_mid=nz("중립"), n_strong=nz("강세"), n_hot=nz("과열"), fx=r2(fx), missing=", ".join(raw.get("missing", []))))
    return out


def main():
    raw = pickle.load(open("data/raw.pkl", "rb")); out = build(raw); asof = out["summary"][0]["asof"]
    src = "Yahoo Finance" + "".join(" · " + s for s in raw["used"]); now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta = [dict(label="coin_state.py", value=open(__file__, encoding="utf-8").read(), type="code", lang="python"), dict(label="입력", value=f"{src} 일봉 ({asof} UTC 마감까지)"), dict(label="계산 시각", value=now)]
    for k, rows in out.items(): json.dump(dict(rows=rows, meta=meta), open(f"state/{k}.json", "w", encoding="utf-8"), ensure_ascii=False, allow_nan=False)


if __name__ == "__main__": main()
