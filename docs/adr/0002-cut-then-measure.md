**English** | [Português](../pt-BR/adr/0002-cut-then-measure.md)

# 0002: Cut at the border, then measure

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

An alert that crosses a border touches two municipalities. Measured before the cut, each one receives the whole alert. In this study that adds 24.8% to the reference.

## Decision

Join the alerts, cut them by place, and measure the pieces. Measure the ground outside every place on its own. The three numbers must agree with the whole.

## Options refused

- Give the alert to the municipality of its centre: fast, and unfair to the neighbour.
- Calculate the outside part as a remainder: then the check is always true and finds nothing.

## Consequences

- Totals always reconcile, or there is no total.
- The join was the slowest step. Small separate parts and a spatial index made 6,000 alerts take under 2 seconds; version 1 needed about 30 (Apple M4, December 2026).

## Time to change

One run no longer fits in memory. Then split by grid cell, and reconcile each cell and the sum.

## Sources

- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment*, 148. [Link](https://doi.org/10.1016/j.rse.2014.02.015)
