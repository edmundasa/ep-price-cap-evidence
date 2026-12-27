# Evidence: Energy Pilot caps guessed prices at the dearest known price, so it never charges at 0.08 EUR/kWh before a dearer Monday

2026-12-27 (Sunday), 11:45 local = 09:45Z, all times **UTC** here. No addresses, serial numbers, tokens or location.

## What happened
- Battery 19 %, Energy Pilot v1.52.2 in Control, minimum level 20 %, grid charging allowed, learned round trip 75 %, wear 0.011 EUR/kWh.
- Weekend price 0.080-0.095 EUR/kWh until Monday 07:00 local; Monday, after the step to the day tariff, 0.14-0.19 (Energy Pilot's own guess, the day-ahead prices were not out yet; the price sensor had nothing after Sunday 22:45Z).
- Energy Pilot: `AT_MIN - Battery at its minimum - charging doesn't pay right now`, plan flat at 19 % for 37 hours, `saving 0.0`.
- Reason: the planner does not see 0.14-0.19 for Monday. `engine.py known_first()` (v1.52.2 lines 115-121, used at line 3051) caps every guessed ("est") price at the dearest KNOWN price ahead. On a Sunday the dearest known price is a weekend price (0.095), so Monday is planned at a flat 0.095.

## Files
| File | |
|---|---|
| `figures/fig1_price_cap_and_plans.png` | Top: the price the app shows vs. the price the plan counts on. Bottom: the plan with each. |
| `data/planner_inputs_2026-12-27.json` | The 145 quarter-hour rows the live plan was made from (price the plan used, price the app showed, house and sun kWh), the battery parameters, what Energy Pilot reported. Taken from `/api/diagnostics` (`engine.battery`, `engine.result.battery.steps`) and `/api/overview`. |
| `repro/repro_cheap_no_charge.py` + `repro_output_v1.52.2.txt` | Runs `known_first()` and `plan_battery()` from the repository on those inputs. |

## Result of the script
With the capped prices: 0 grid-charge steps, highest level 19 %, saving 0.00 (what ran). With the prices the app shows for Monday (not capped): 36 grid-charge steps at 0.08-0.09, level 100 % before Monday 07:00, saving +0.38 EUR for the 37 hours, whatever end value between 0.068 and 0.093 is used.
