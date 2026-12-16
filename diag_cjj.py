"""One-off diagnostic: one SerpApi call for CJJ departures, printing every deal."""
import os
from datetime import timedelta
from config import BASE_SEARCH_PARAMS, ACCESS_COST, TIER_HARD_CAP, HARD_CAP_DEFAULT, _now_kst
from search import fetch_raw_flight_deals
from valuation import resolve_tier

start = _now_kst() + timedelta(days=1)
params = {
    **BASE_SEARCH_PARAMS,
    "outbound_date": f"{start:%Y-%m-%d},{start + timedelta(days=150):%Y-%m-%d}",
    "trip_length": "2,7",
}
deals = fetch_raw_flight_deals(os.environ["SERPAPI_KEY"], params, "CJJ")
print(f"CJJ deals: {len(deals)} (window {params['outbound_date']}, 2-7 nights, no max_price)")
for d in sorted(deals, key=lambda d: d.get("price", 0)):
    tier = resolve_tier(d.get("destination_id", ""), d.get("country", ""), d.get("name", ""))
    cap = TIER_HARD_CAP.get(tier, HARD_CAP_DEFAULT)
    eff = d.get("price", 0) + ACCESS_COST["CJJ"]
    print(f"{d.get('name')} ({d.get('country')}) {d.get('outbound_date')}~{d.get('return_date')} "
          f"price={d.get('price'):,} +access={eff:,} tier={tier} cap={cap:,} "
          f"{'PASS' if eff <= cap else 'OVER_CAP'} avg={d.get('average_price')}")
