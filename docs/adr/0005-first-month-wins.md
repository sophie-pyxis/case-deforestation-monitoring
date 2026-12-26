**English** | [Português](../pt-BR/adr/0005-first-month-wins.md)

# 0005: Give each hectare to its first month

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Two months can report the same ground. Version 1 joined alerts only inside one month, so a place seen in two months was ranked with 200% of its own territory. Its README listed this as a limit.

## Decision

Go through the months in order. Ground that an earlier month reported is not new. Months can then be added.

## Options refused

- Count per month and warn the reader: the warning is lost in the first copy of the table.
- Give the hectare to the last month: every new image would then change the past.

## Consequences

- A late alert goes to the month in which it was seen, not to the month of the cut. In this study 33.1% of the seen ground lands in a later month.
- A month depends on the months before it, so a correction in August needs a new run from August.

## Time to change

Regrowth and second cuts must be counted. Then the unit is an event, and not a hectare.

## Sources

- Diniz, C. G. et al. (2015). DETER-B: the new Amazon near real-time deforestation detection system. *IEEE JSTARS*, 8(7). [Link](https://doi.org/10.1109/JSTARS.2015.2437075)
