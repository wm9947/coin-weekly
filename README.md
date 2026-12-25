# coin-weekly

Weekly crypto market report. It scores the overall market and five lead coins (Bitcoin, Ethereum, BNB, XRP, Solana) on a 0 (fear) to 100 (overheated) scale, and compares 38 surveyed coins.

This week's report: [REPORT.md](REPORT.md) (Korean)

## Layout

| Path | Contents |
|---|---|
| `config.json`, `config.py` | Title, lead coins and surveyed coins, and the check that reads them |
| `fetch.py` | Price download (Yahoo Finance, Upbit, alternative.me) |
| `coin_state.py` | Indicators, scores, and returns after past days in the same position |
| `render.py`, `templates/` | Report and dashboard templates, and the code that fills them |
| `refresh.py` | Runs the whole weekly calculation |
| `publish.py`, `make_docs.py` | Copy the results into this layout, and prepare the dashboard's data links |
| `REPORT.md`, `coin_*.json` | Latest weekly report and data (overwritten every Wednesday) |
| `results/YYYY/MM/` | Past weekly results, one set per week, named by the last closed day |

## Scores

- **Coin score**: the average percentile of five price indicators (distance from the 1-year high, distance from the 200-day average, 30-day and 90-day returns, 14-day RSI) within that coin's own history, turned into a percentile again.
- **Overall market score**: the same five-indicator average, taken across all surveyed coins with equal weight, as a percentile since 2018.
- Zones: below 10 fear, below 30 weak, below 70 neutral, below 90 strong, 90 and above overheated.
- Shown separately: Fear & Greed Index, kimchi premium, altcoin breadth, dollar index, Nasdaq correlation, US 10-year yield, USD/KRW.

## Weekly refresh

```
pip install -r requirements.txt
python3 refresh.py
python3 publish.py
```

`refresh.py` downloads prices from scratch and writes the results to `state/`. It connects to `query1`/`query2.finance.yahoo.com`, `api.upbit.com` and `api.alternative.me`. No API key is needed. It exits with an error if required prices are missing or out of date. If Upbit or the Fear & Greed Index cannot be reached, only that indicator is left out.

## Weekly results

Results are recalculated every Wednesday through the last closed day (days close at 00:00 UTC, 9 a.m. in Korea) and committed here.

- Latest: `REPORT.md` and `coin_{summary,indicators,zones,history,analogs,coins}.json` in the repository root.
- Archive: `results/YYYY/MM/<last closed day>_{report.md,summary,indicators,zones,analogs,coins}`. `history` is left out of the archive because each week's file already holds the last three years.

## Templates

The layout and wording stay the same every week, and only the data changes. Edit `config.json` to change the title or the coins, `templates/report.md.j2` for the report, and `templates/page.*` for the dashboard.

## Notes

These are statistics computed from past prices, not investment advice. Only coins that still trade are surveyed, so there is survivorship bias, and crypto history is short, so independent cases are few. KRW prices are overseas prices converted at the exchange rate. The Fear & Greed Index is published by [alternative.me](https://alternative.me/crypto/fear-and-greed-index/). Downloaded prices (`data/`) are not stored in the repository.

## Support

If the code or data here is useful to you, you can support its upkeep with a coffee. Support is for maintaining the code and data, not for investment advice.

<a href="https://buymeacoffee.com/dan.park"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="48"></a>

---

# coin-weekly (한국어)

매주 발행하는 코인 시황입니다. 전체 장세와 대표 코인 5개(비트코인, 이더리움, 비앤비, 리플, 솔라나)를 0(공포)~100(과열) 점수로 평가하고, 조사 코인 38개를 비교합니다.

이번 주 시황: [REPORT.md](REPORT.md)

## 구성

| 경로 | 내용 |
|---|---|
| `config.json`, `config.py` | 제목, 대표 코인, 조사 코인 설정과 이를 읽고 확인하는 코드 |
| `fetch.py` | 시세 수집(Yahoo Finance, 업비트, alternative.me) |
| `coin_state.py` | 지표, 점수, 과거 같은 위치 이후의 수익률 계산 |
| `render.py`, `templates/` | 시황 글과 대시보드의 템플릿, 템플릿을 채우는 코드 |
| `refresh.py` | 주간 계산 전체 실행 |
| `publish.py`, `make_docs.py` | 결과를 이 구조로 정리, 대시보드 데이터 연결 정보 생성 |
| `REPORT.md`, `coin_*.json` | 최신 주간 시황과 데이터(매주 수요일에 덮어씀) |
| `results/YYYY/MM/` | 지난 주간 결과. 주마다 한 묶음이며 파일 이름은 마지막 마감일 |

## 점수

- **코인별 종합 점수**: 가격 지표 5개(1년 고점 대비, 200일선 대비, 30일·90일 수익률, RSI 14일)가 그 코인의 과거에서 어느 위치(백분위)인지 평균한 뒤, 다시 백분위로 바꾼 값입니다.
- **전체 장세 점수**: 같은 다섯 지표 평균을 조사 코인 전체에서 같은 비중으로 합쳐, 2018년 이후의 백분위로 나타낸 값입니다.
- 구간: 10 미만 공포, 30 미만 약세, 70 미만 중립, 90 미만 강세, 90 이상 과열.
- 따로 보여 주는 지표: 공포·탐욕 지수, 김치 프리미엄, 알트코인 비율, 달러 지수, 나스닥 상관계수, 미국 10년 금리, 원/달러 환율.

## 주간 갱신

```
pip install -r requirements.txt
python3 refresh.py
python3 publish.py
```

`refresh.py`는 시세를 처음부터 새로 받아 `state/`에 결과를 만듭니다. `query1`/`query2.finance.yahoo.com`, `api.upbit.com`, `api.alternative.me`에 접속하며 API 키는 필요 없습니다. 필수 시세가 없거나 오래되면 실패로 끝납니다. 업비트나 공포·탐욕 지수에 접속하지 못하면 그 지표만 빠집니다.

## 주간 결과

매주 수요일, 마지막으로 마감된 날(UTC 자정, 한국 시각 오전 9시 마감)까지의 시세로 다시 계산해 이 저장소에 커밋합니다.

- 최신: 저장소 루트의 `REPORT.md`와 `coin_{summary,indicators,zones,history,analogs,coins}.json`.
- 보관: `results/YYYY/MM/<마지막 마감일>_{report.md,summary,indicators,zones,analogs,coins}`. `history`는 매주 파일에 최근 3년치가 통째로 들어 있어 보관본에서 뺍니다.

## 템플릿

배치와 문장은 매주 같고 데이터만 바뀝니다. 제목이나 코인은 `config.json`, 시황 글은 `templates/report.md.j2`, 대시보드는 `templates/page.*`에서 고칩니다.

## 주의

과거 시세로 계산한 통계이며 투자 권유가 아닙니다. 지금 거래되는 코인만 담아 생존 편향이 있고, 코인의 역사가 짧아 독립적인 사례가 적습니다. 원화 가격은 해외 시세를 환율로 환산한 값입니다. 공포·탐욕 지수의 출처는 [alternative.me](https://alternative.me/crypto/fear-and-greed-index/)입니다. 내려받은 시세(`data/`)는 저장소에 넣지 않습니다.

## 후원

이 코드와 데이터가 도움이 되었다면 커피 한 잔으로 유지 작업을 후원하실 수 있습니다. 후원은 코드와 데이터 유지에 대한 것이며 투자 조언의 대가가 아닙니다.

<a href="https://buymeacoffee.com/dan.park"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="48"></a>
