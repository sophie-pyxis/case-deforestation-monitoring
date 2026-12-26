![A satellite over a forest lights a clearing that lies across a municipal border](docs/img/hero.svg)

# Deforestation by municipality

Measuring deforested area without counting a hectare twice.

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the geospatial technology sector. Rewritten from scratch with synthetic data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

## In one minute

Satellite alerts must become one number per municipality, so that inspectors know where to go. Three quiet mistakes change that number: measuring an alert before cutting it at the border, adding alerts that overlap, and using one UTM zone for a state that spans three. This pipeline prevents the three and **fails if area in and area out differ**.

### From alert to priority

![Cut at the border first, and only then measure](docs/img/pipeline.svg)

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-equal-area-projection.md) | Measure in an equal-area projection | One UTM zone distorts a wide state |
| [0002](docs/adr/0002-cut-then-measure.md) | Cut at the border, then measure | The other order doubles border alerts |
| [0003](docs/adr/0003-refuse-unknown-crs.md) | Refuse a layer with no coordinate system | A guess moves the map in silence |

### Three mistakes and their fix

![Three quiet mistakes, and the step that prevents each](docs/img/mistakes.svg)

## Results

Six tests cover the three mistakes with small shapes that can be checked by hand:

| Case | Expected |
|---|---|
| Alert split by a border | Half to each side, and the sum equals the alert |
| Same alert sent twice | Counted once |
| Far west of the state | Within 0.1% of the ellipsoid, where zone 23 misses by over 0.5% |

## Run it

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
deforestation-monitoring
pytest
```

## Limits

- Shapes are synthetic squares and circles, not real municipalities or alerts.
- An area reported in two months counts in both. Decide with the user if that is a new event.
- The pipeline adds up alerts. It does not judge if an alert is right, which needs field or image samples (Olofsson et al., 2014).

## Study it

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, C4 levels and quality attributes |
| [Decisions](docs/adr) | Context, decision, options refused and consequences |
| [Mentoring guide](docs/mentoring.md) | Questions for engineers and architects |
| [Sources](docs/references.md) | Papers, theses, books and standards behind the choices |

## Licence and credits

[MIT](LICENSE). Written by Sophie Pyxis. Work goes straight to `main` in small commits, and CI checks each one.
