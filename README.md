**English** | [Português](README.pt-BR.md)

![A satellite scans the edge of a clearing in a forest at night](docs/img/hero.svg)

# Deforestation by municipality

Measuring deforested area without counting a hectare twice, and knowing the size of each mistake.

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/case-deforestation-monitoring/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/case-deforestation-monitoring/pt/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-deforestation-monitoring/ci.yml?branch=main&style=for-the-badge&label=tests&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-deforestation-monitoring/actions/workflows/ci.yml)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the geospatial technology sector. Rewritten from scratch with synthetic data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

> **Why this repository was rebuilt.** It replaces an earlier version of mine. In 2026 I rebuilt the architecture, code, tests and documentation with the standards I learned in practice and now teach as a mentor. The result is a case to study, present and discuss.

**[Open the interactive page](https://sophie-pyxis.github.io/case-deforestation-monitoring/)**: figures, the code explained line by line, and a simulator in which you publish the number.

## In one minute

Satellite alerts must become one number per municipality, so that inspectors know where to go. The number is easy to get and easy to get wrong. Two satellites report the same clearing. A border cuts an alert in two. The map stretches the area. Clouds hide a cut for weeks.

This repository grows a synthetic forest in which every cut is known. It then makes each mistake on purpose and measures it in hectares.

**The largest mistake** is to add alerts without joining them: +85.5%. **The most dangerous one** is quieter. With a minimum alert size of 7 ha, the report is only 11.0 ha (0.7%) away from the truth, while 101.8 ha of real clearing are missing and 112.8 ha were never cleared. The total looks right because two errors cancel each other. Ten other synthetic forests show the same trap, each at its own size.

**An alert is not proof.** The program measures shapes. It cannot know who cut, why, or with which permission.

![Bars with the size of each measurement mistake in hectares](docs/img/budget.svg)

## Run it

You need Python 3.12 or newer. The first run downloads the locked packages; after that, nothing needs the internet, an account or Docker.

```sh
git clone https://github.com/sophie-pyxis/case-deforestation-monitoring.git
cd case-deforestation-monitoring
make up            # or: python3 tasks.py up
```

It prints the main numbers and serves the page at `http://127.0.0.1:8150`, until you press Ctrl+C. The other tasks:

| Task | Without make | What it does |
|---|---|---|
| `make test` | `python3 tasks.py test` | All tests, offline |
| `make demo` | `python3 tasks.py demo` | Runs the study again and writes `docs/results.json` |
| `make docs` | `python3 tasks.py docs` | Draws the figures and both pages again |
| `make lint` | `python3 tasks.py lint` | Style, types, and one explanation for every line of code |

Measure your own GeoJSON files. Alerts need `id` and `seen` (a date), places need `id`:

```sh
.venv/bin/python -m deforestation measure alerts.geojson places.geojson --min-ha 3
```

On Windows the first part is `.venv\Scripts\python`.

## How it works

![Seven steps from files to report, with four places where the run can stop](docs/img/pipeline.svg)

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-equal-area-projection.md) | Measure in an equal-area projection | One UTM zone bends a wide country |
| [0002](docs/adr/0002-cut-then-measure.md) | Cut at the border, then measure | The other order pays border alerts twice |
| [0003](docs/adr/0003-refuse-unknown-crs.md) | Refuse a layer with no coordinate system | A guess moves the map in silence |
| [0004](docs/adr/0004-published-projection-code.md) | Use EPSG:10857 and check the location | A private text ignored the datum of old maps |
| [0005](docs/adr/0005-first-month-wins.md) | Give each hectare to its first month | A place cannot lose 200% of itself |
| [0006](docs/adr/0006-report-shared-ground.md) | Report shared ground instead of stopping | Property registries do overlap |
| [0007](docs/adr/0007-few-dependencies.md) | Three libraries, and no spatial database | The others were measured and refused |
| [0008](docs/adr/0008-public-clip.md) | Include a small public clip | An outside number checks the ruler |

## Results

`make demo` writes every number below to [docs/results.json](docs/results.json), and a test compares this page with that file.

| Measure | Result |
|---|---|
| Really cleared | 1,588.1 ha |
| Reported by the rules here (alerts of 3 ha or more) | 1,699.0 ha |
| Middle wait for an alert, dry and wet months | 6.5 and 13 days |
| Cuts never half seen at that size | 16 of 64 |
| Seen ground that lands in a later month than its cut | 33.4% |
| Hidden by clouds on 2026-01-02 | 63.5 ha |
| Ground claimed by two properties | 39.9 ha |
| River sand that looks like a clearing | 20.5 ha |
| Ten other forests: minimum size with the best total | 3 to 8 ha |
| Ten other forests: wrong ground behind that total | 14.3% to 18.4% of the truth |
| PRODES clip: official area and ours | 694.57 and 694.58 ha |
| The same clip with swapped axes | 404.36 ha |

One wrong choice at a time, against the reference:

| Choice | Reported | Against the reference |
|---|---|---|
| Every alert added | 3,151.7 ha | +1,452.7 ha (+85.5%) |
| Whole alert to each neighbour | 2,120.9 ha | +421.9 ha (+24.8%) |
| No minimum size | 1,818.4 ha | +119.4 ha (+7.0%) |
| Minimum of 25 ha | 1,207.5 ha | -491.5 ha (-28.9%) |
| Measured on: UTM zone 22 | 1,702.2 ha | +3.2 ha (+0.2%) |
| Measured on: UTM zone 23 | 1,738.9 ha | +39.9 ha (+2.3%) |
| Measured on: Web Mercator | 1,786.7 ha | +87.7 ha (+5.2%) |
| Measured on: Square degrees | 1,747.7 ha | +48.7 ha (+2.9%) |

![Missed and false hectares cross near 7 hectares](docs/img/minimum.svg)

The minimum size, in hectares:

| Smallest alert | Reported | Missed | Never cleared |
|---|---|---|---|
| 0 | 1,818.4 | 20.1 | 250.4 |
| 0.5 | 1,797.7 | 22.7 | 232.4 |
| 1 | 1,769.9 | 30.0 | 211.8 |
| 2 | 1,734.9 | 37.9 | 184.7 |
| 3 | 1,699.0 | 49.3 | 160.2 |
| 5 | 1,634.7 | 77.3 | 123.8 |
| 6.25 | 1,617.6 | 89.4 | 118.9 |
| 7 | 1,599.1 | 101.8 | 112.8 |
| 8 | 1,569.0 | 111.5 | 92.5 |
| 10 | 1,559.2 | 121.0 | 92.1 |
| 15 | 1,499.2 | 168.7 | 79.8 |
| 20 | 1,361.3 | 297.2 | 70.4 |
| 25 | 1,207.5 | 435.7 | 55.1 |

## What version 1 got wrong

Version 1 promised to fail if area was lost. A second reading found that it did not. Each line below is now a test.

| Input | What version 1 did |
|---|---|
| An alert with no month | Left it out of the total, with no message |
| The same place in two months | Ranked it with 200% of its territory |
| Two municipalities with one name | Added them together, then crashed in the ranking |
| Neighbours with different points on one border | Stopped: 23,688.56 ha in, 33,563.19 ha out |
| A long border along a parallel | Gave 84% of a clearing to the wrong side |
| A map in the old SAD69 system | Gave 48.7 ha to the wrong municipality |
| Latitude before longitude | Returned an empty table, with no message |
| A shape across the 180 degree meridian | Reported 23,575.5 ha outside, with no message |
| A missing shape | Left it out, with no message |
| A line, or an outline with a spike | Crashed inside a library |
| Two places that overlap | Stopped, with no way forward |
| Ten times more alerts | Took 100 times longer |

## Limits

- Forest, satellites, clouds and properties are invented. The percentages belong to this forest, not to Brazil. Another seed gives other numbers and the same lesson.
- The last digit can differ between processors. Shapes are kept on a grid of one millimetre to prevent it, and the test accepts 0.1 ha of difference in measured results; counts must be equal.
- The public clip checks the ruler, not the alerts: 57 polygons in one small box.
- Whether a cut inside a reserve is legal depends on facts that are not in a map.
- With real data the truth is unknown. Accuracy then needs reference samples from the ground or from finer images (Olofsson et al., 2014).
- The projection and the location check cover Brazil on land.
- Months follow the date of the image, not the date of the cut.

## Reading order of the code

1. [measure.py](src/deforestation/measure.py): the rules, with no files and no network
2. [projection.py](src/deforestation/projection.py): coordinate systems and the location check
3. [errors.py](src/deforestation/errors.py) and [geojson.py](src/deforestation/geojson.py): refusals and input
4. [world.py](src/deforestation/world.py) and [satellite.py](src/deforestation/satellite.py): the forest and those who watch it
5. [experiments.py](src/deforestation/experiments.py): each mistake, made on purpose
6. [test_measure.py](tests/test_measure.py): the defects of version 1

## Study it

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, quality attributes and their evidence |
| [Decisions](docs/adr) | Context, decision, refused options, and when to change |
| [Mentoring guide](docs/mentoring.md) | Questions for seniors, principal engineers and architects, and the same ideas in other repositories |
| [Sources](docs/references.md) | Papers, a thesis, standards and official documentation |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/IAG_USP-GRARED-v2"><img src="https://raw.githubusercontent.com/sophie-pyxis/IAG_USP-GRARED-v2/main/docs/img/hero.svg" width="100%" alt="A gravity meter on a hill at night: the Moon pulls at the reading, and a heavy body hides under the rock"></a><br><b><a href="https://github.com/sophie-pyxis/IAG_USP-GRARED-v2">GRARED</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-beverage-sales-lakehouse/main/docs/img/hero.svg" width="100%" alt="Bottles pass a lit gate and leave on three lanes beside a lake"></a><br><b><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse">Beverage sales lakehouse</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-promotion-experiment"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-promotion-experiment/main/docs/img/hero.svg" width="100%" alt="Two market stalls at dusk; the busy one loses coins through a hole while a curtain hides the scales"></a><br><b><a href="https://github.com/sophie-pyxis/case-promotion-experiment">Which discount pays?</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence and credits

Code and texts: [MIT](LICENSE). Written by Sophie Pyxis. The file `data/prodes_clip.geojson` is adapted from PRODES, by INPE, under [CC BY-SA 4.0](data/README.md). Work goes straight to `main` in small commits, and CI checks each one.
