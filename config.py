"""config.json 을 읽고 확인한다. 제목, 발행 요일, 대표 코인, 조사 코인은 config.json 에서만 바꾼다.

조사 코인에는 스테이블코인, 래핑 토큰, 시세가 끊긴 코인(MKR, EOS), 야후 시세의 자릿수가 모자란 코인(SHIB)을 넣지 않는다.
"""
import json, os
CONFIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8"))
_n = {c["sym"]: c["name"] for c in CONFIG["coins"]}
if len(_n) != len(CONFIG["coins"]): raise ValueError("config.json: 코인 기호가 겹침")
if "BTC" not in _n or [k for k in CONFIG["leaders"] if k not in _n]: raise ValueError("config.json: BTC 와 대표 코인은 모두 coins 목록에 있어야 함")
LEADERS = [(k, _n[k]) for k in CONFIG["leaders"]]
