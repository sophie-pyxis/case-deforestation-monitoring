# 0003: Refuse a layer with no coordinate system

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Files arrive with no coordinate system, and it is tempting to assume one.

## Decision

Raise an error and ask the source.

## Options refused

- Assume WGS84: often right, and invisible when wrong.

## Consequences

- Loads stop more often in the first weeks, and the source gets fixed.

## Sources

- ISO 19111:2019. *Geographic information: referencing by coordinates*. [Link](https://www.iso.org/standard/74039.html)
