**English** | [Português](../pt-BR/adr/0006-report-shared-ground.md)

# 0006: Report shared ground instead of stopping

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Property registries contain overlapping claims. Version 1 stopped with a reconciliation error when two places overlapped, and gave the reader no way forward.

## Decision

Count the ground once in the total. Give it to both places in the table, and report the difference as `shared`.

## Options refused

- Split the area in halves: looks fair, and invents a border.
- Give it to the first place in the file: the order of a file would decide.
- Stop: right for municipalities, useless for registries.

## Consequences

- The rows can add up to more than the total. The report says by how much: 39.9 ha in this study.
- A reader who needs an exact partition checks that `shared` is zero.

## Time to change

An authority decides which claim is valid. Then the input changes, not the rule.

## Sources

- ISO/IEC/IEEE 42010 working group site, on stakeholders and concerns. [Link](http://www.iso-architecture.org/42010/)
