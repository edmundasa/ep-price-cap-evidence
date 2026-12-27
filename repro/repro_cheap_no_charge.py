"""Energy Pilot's own planner, fed with the live inputs of a Sunday at 0.08 EUR/kWh before a dearer Monday.

Usage:  python repro_cheap_no_charge.py <path to Energy-pilot/energy_pilot> ../data/planner_inputs_2026-12-27.json
Shows (1) engine.known_first() capping the guessed prices of the next day at the dearest KNOWN price (here a weekend price),
(2) what plan_battery() then does with the capped prices (no grid charge at all) and with the prices the app shows (charges).
"""
import json
import sys
from datetime import datetime

sys.path.insert(0, sys.argv[1])
from energy_pilot.engine import Battery, Hour, known_first, plan_battery, end_price  # noqa: E402

d = json.load(open(sys.argv[2]))
rows = d["rows"]
b = d["battery"]
bat = Battery(**{**b, "taper": tuple(tuple(x) for x in b["taper"]), "quiet": frozenset()})
t = [datetime.strptime(r["t_utc"], "%Y-%m-%dT%H:%MZ") for r in rows]

# 1) the cap: rows after the last published price are guesses ("est")
src = [{"price": r["price_app_shows"], "est": r["t_utc"] > "2026-12-27T22:45Z"} for r in rows]
capped = known_first(src)
print("1) known_first(): Monday 05:00, 07:00, 09:00 UTC, price shown in the app -> price the plan counts on")
for i, r in enumerate(rows):
    if r["t_utc"] in ("2026-12-28T05:00Z", "2026-12-28T07:00Z", "2026-12-28T09:00Z"):
        print(f"   {r['t_utc']}: app {r['price_app_shows']:.3f} -> plan {capped[i]:.3f}   (dearest known price: {max(s['price'] for s in src if not s['est']):.3f})")


def run(label, prices, end_value):
    H = [Hour(t[i].replace(tzinfo=None), float(prices[i]), 0.0, rows[i]["house_kwh"], rows[i]["sun_kwh"], 0.25) for i in range(len(rows))]
    p = plan_battery(H, d["start_soc"], bat, end_value=end_value)
    ch = [s for s in p.steps if s.action == "charge_grid"]
    print(f"   {label:46s} end value {end_value:.3f}: grid-charge steps {len(ch):3d}, highest level {max(round(s.soc_end) for s in p.steps):3d} %, saving vs no battery {p.cost_without - p.cost:+.2f}")


print("2) plan_battery() from 19 % (min 20 %), grid charging allowed")
for ev in (0.0677, 0.093):
    run("prices the plan counted on (capped)", [r["price_plan_uses"] for r in rows], ev)
for ev in (0.0677, 0.093):
    run("prices the app shows for tomorrow (not capped)", [r["price_app_shows"] for r in rows], ev)
