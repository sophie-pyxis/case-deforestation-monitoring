**English** | [Português](pt-BR/architecture.md)

# Architecture: Deforestation by municipality

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern, and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Inspector | What does the number mean for me? | [Context](#context) and [the life of an alert](#the-life-of-an-alert) |
| GIS analyst | Is the area right? | [Map errors](#map-errors) and [the minimum size](#the-trap-of-the-minimum-size) |
| Data engineer | When does it stop, and why? | [Steps and refusals](#steps-and-refusals) and [failure and recovery](#failure-and-recovery) |
| Architect | What is the contract? | [Data model](#data-model) and the [decisions](adr) |
| Manager | Which mistake costs most? | [README, results](../README.md#results) |

### Context

![Alert systems and registries feed the measurement; an analyst reads it and asks a field team](img/context.svg)

The program ends at a number. Confirmation belongs to people with evidence from the ground.

### Steps and refusals

![Seven steps from files to report, with four places where the run can stop](img/pipeline.svg)

The rules in `measure.py` know nothing about files, pages or the synthetic forest. That separation pays off here: the same function serves the command line, the study and the tests. There is no further layer, because there is no database and no service to replace.

### Data model

![Alerts and places feed the report](img/model.svg)

`total` counts each hectare once. The rows add up to `total - outside + shared`. A reader who adds the rows can always explain the difference.

### Failure and recovery

![Swapped axes are refused, corrected, and then give the official area](img/axes.svg)

A run writes nothing until the end, so a refused run leaves nothing to clean. Correct the file and run again.

### Map errors

![UTM zone 22 and Web Mercator against the ellipsoid](img/maps.svg)

### The trap of the minimum size

![Missed and false hectares cross near 7 hectares](img/minimum.svg)

### The life of an alert

![States of an alert, from seen to confirmed or not a clearing](img/life.svg)

## Quality attributes

An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Correct total | Whole, pieces and rest are measured in three ways, on a map and on the ellipsoid | `ReconciliationError`; `test_our_area_equals_the_area_that_inpe_publishes` |
| Nothing lost in silence | Bad input is refused by name; small alerts are listed | `test_an_alert_without_a_day_is_refused_by_name`, `test_the_minimum_size_says_what_it_dropped` |
| Correct place | Borders bend, old datums move, axes are checked | `test_a_long_border_stays_on_its_parallel`, `test_an_old_datum_is_moved_and_not_ignored`, `test_swapped_axes_are_refused` |
| No double counting | Alerts are joined, and the first month wins | `test_overlapping_alerts_count_once`, `test_ground_seen_in_two_months_belongs_to_the_first` |
| Speed | Spatial index and small parts | 6,000 alerts and 99 places in under 2 s on an Apple M4; version 1 took 30.7 s |
| Repeatable | Fixed seeds, locked packages, and shapes on a grid of one millimetre | `test_the_committed_results_are_what_the_study_gives`; ARM and x86 gave identical files on macOS |
| Privacy | No owner, no register, no identifiable property | `test_the_public_clip_has_no_owner_or_property_fields` |
| Isolation | No network in the package; tests refuse other hosts | `test_the_suite_cannot_leave_this_computer` |

## Cost and scale

It costs nothing to run, because it runs on one computer. Memory is the limit: all shapes are held at once. At national scale, split by grid cell, reconcile each cell, and reconcile the sum. [ADR 0007](adr/0007-few-dependencies.md) says when GeoParquet and a spatial database begin to pay.

## What this study does not reproduce

- **Real satellites.** Clouds, position errors and passes are invented and simpler than nature. There is no smoke, shadow, regrowth or slow degradation.
- **A running service.** There is no schedule, no access control, no audit trail and no storage of old reports. A public number needs all four.
- **Validation.** The truth is known here. In real life it must be estimated with reference samples.
- **A cloud.** There is no cloud version, and none is claimed.

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |
| *Time to change* in each decision | H, Architecture Change Management |
