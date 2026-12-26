# 0002: Cut at the border, then measure

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

An alert that crosses a border appears in two municipalities. Measured before the cut, each one receives the whole alert.

## Decision

Merge alerts per month, cut by municipality, and measure the pieces. Compare the total with the input.

## Options refused

- Give the alert to the municipality of its centre: fast, and unfair to neighbours.

## Consequences

- Totals always reconcile.
- The merge is the slowest step. At national scale, split by grid cell.

## Sources

- Olofsson, P., Foody, G. M., Herold, M., Stehman, S. V., Woodcock, C. E. and Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment*, 148. [Link](https://doi.org/10.1016/j.rse.2014.02.015)
