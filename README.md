# Kawayr

[![Tests](https://github.com/kamerozdemirs/kawayr/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/kamerozdemirs/kawayr/actions/workflows/tests.yml)

A small Python tool for preliminary cable sizing and voltage-drop calculations. The goal is to make it easier to compare cable options while learning electrical installation design.

[ Türkçe ](README.tr.md) | [Calculation methods and data format](docs/reference.md)

## Try it

Python 3.9 or newer. Run from the project folder:

```bash
python -m kawayr --power 5000 --voltage 230 --length 30 --system single --limit 3
python -m kawayr.design families
```

The first command estimates a candidate cross-section using only voltage drop. The family index lists 39 cable families, not verified product ratings.

The advanced module compares low-voltage candidates with user-supplied product ratings, correction factors, power factor, temperature, voltage drop, resistive losses and basic protection checks. See the [data format](docs/reference.md) before entering data.

An optional local interface is available:

```bash
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
```

## Important limitations

This is an educational preliminary-design tool, not an installation approval or a standards-compliant cable selector. Synthetic demo data must never be used for a real installation. Use verified product ratings, applicable local rules and qualified engineering review. Missing safety inputs remain incomplete. Medium-voltage and special-purpose cables are indexed for reference, not supported by the advanced LV calculation model. See the detailed documentation for excluded checks.

## Development

Next steps include verified catalog examples, additional installation cases and interface testing.

```bash
python -m unittest discover -s tests -v
```

MIT license.

[Development notes](CONTRIBUTION_NOTES.md)
