# Kawayr ⚡

**Cable Engineering Toolkit | v0.2.0 | Early development**

Open-source Python tools for preliminary low-voltage cable calculations and comparison of user-supplied manufacturer data. No safety approval or standards compliance claim.

## Quick start

Python 3.9+; run from the repository root. The core has no third-party dependencies.

```sh
python -m kawayr --power 5000 --voltage 230 --length 30 --system single --limit 3
python -m kawayr.design families
python -m unittest discover -s tests -v
```

The first command estimates **only** the voltage-drop criterion, using approximate bulk resistivity and a generic list of sizes. No family or current capacity is implied. The list now includes illustrative metric areas 0.5–1000 mm²; actual product availability differs.

### Optional browser interface

```sh
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
```

Upload a CSV of verified product data, select system and circuit conditions, and compare candidates. The interface also offers a clearly labelled synthetic demo, family index and CSV export. The optional UI is not a hosted service.

### Advanced model: demo only

```sh
python -m kawayr.design screen examples/synthetic_catalog.csv --voltage 230 --current 20 --length 30 --method demo --factor 0.9 --limit 3 --breaker 25 --overload-i2 36 --fault-i2t 100000 --min-area 1.5 --csv-output comparison.csv
```

All sample product values are **invented for software testing, not manufacturer ratings**. Replace them with verified data using `examples/catalog_template.csv`. Each row is one specific product, section, installation method and loaded-conductor configuration. The 39-family index contains names and general classifications, not electrical ratings. Solar, medium voltage, signal/data, EV and optical types are listed for reference but not accepted by the advanced LV model. Custom LV products can be entered as `custom-lv`.

## Input data contract

- `product`, `family`, `material` (copper/aluminium), `area_mm2`, `source` (traceable datasheet/version/page).
- `method`: exact installation method matching the circuit; `loaded_cores`: 2 for DC/single phase, 3 for balanced three-phase.
- `ampacity_a`: reference current rating for the exact product and configuration. Enter verified, non-duplicated correction factors for temperature, grouping, soil, etc. Circuit factors must be in (0,1]; enter 1 only if no reduction is verified. No automatic factor tables are bundled.
- `resistance_20_ohm_km`: actual conductor resistance at 20°C; `reactance_ohm_km`: appropriate AC value for arrangement/frequency; DC ignores reactance.
- `max_temp_c`: applicable maximum conductor temperature including installation/termination restrictions; `k`: verified adiabatic factor in A√s/mm² for the actual conductor/insulation/initial and final temperatures.
- `max_system_voltage_v`: verified allowable **system voltage** for that application, not an unexamined U0/U cable marking.
- Circuit: one-way length m, current A, system voltage V (line-to-line in balanced three-phase), lagging power factor, assumed conductor temperature, total drop limit, upstream drop, verified minimum section, breaker rating, conventional operating current I2 and device let-through I²t. `--power` is electrical input W unless efficiency is explicitly set for useful output; demand and efficiency default to 1.

## Calculation model

R(T) = R20 × [1 + α(T−20)]. Voltage drop approximated by 2IL(R cosφ + X sinφ) in DC/single phase and √3 IL(R cosφ + X sinφ) in balanced three phase (R/X per metre). DC uses PF=1 and X=0. Resistive loss = nI²RL. Upstream drop adds to circuit drop. Corrected ampacity = reference ampacity × product of verified factors. Current coordination screens Ib ≤ In ≤ Iz and I2 ≤ 1.45 Iz. Adiabatic thermal check compares verified I²t to (kS)². `fault_energy` provides constant-RMS approximation for durations ≤5 s; use device let-through data where relevant. Sort by status then area and resistive loss. Missing required inputs produce `unknown` / `incomplete`, never a passing status.

References: [Voltage drop](https://www.electrical-installation.org/enwiki/Calculation_of_voltage_drop_in_steady_load_conditions), [cable sizing method](https://www.electrical-installation.org/enwiki/General_method_for_cable_sizing), [overcurrent protection](https://www.electrical-installation.org/enwiki/Overcurrent_protection_principles), [adiabatic thermal withstand](https://www.electrical-installation.org/enwiki/Verification_of_the_withstand_capabilities_of_cables_under_short-circuit_conditions), [example cable families](https://emtakablo.com/power-cables/low-voltage-cables/). These references explain methods; they are not a compliance certification or a bundled manufacturer database.

## Safety and limits

**Even `passes_model_checks` does not mean safe, compliant or suitable.** User data and its source label are not independently verified by this software. The resistance model is approximate; AC skin/proximity effect, mutual impedance, harmonics, unbalance, starting transients, neutral/PE sizing, earth-fault loop impedance, disconnection time, breaker breaking capacity, mechanical constraints, cable fire classification, parallel cables, and local rules are not fully assessed. Use verified manufacturer/standard data and qualified engineering review before actual installation. No automatic IEC/TS/NEC compliance, no exhaustive worldwide catalog, no field validation. Model supports balanced LV circuits only. Correction factors and minimum section must be independently determined. Do not use synthetic sample data for installation design.

[Turkish documentation](reference.tr.md) · MIT license
