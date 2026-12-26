**English** | [Português](../pt-BR/adr/0003-refuse-unknown-crs.md)

# 0003: Refuse a layer with no coordinate system

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Files arrive with no coordinate system, and it is tempting to assume one.

## Decision

Raise an error and ask the source. One exception is not a guess: a GeoJSON file without a `crs` entry is WGS 84, because the standard says so.

## Options refused

- Assume WGS 84 for every format: often right, and invisible when wrong.

## Consequences

- Loads stop more often in the first weeks, and the source gets corrected.
- Two layers with different systems are refused as well; the program does not choose for the reader.

## Time to change

A supplier signs a contract that fixes the system. Then the contract, and not the file, gives the answer.

## Sources

- Butler, H. et al. (2016). *The GeoJSON format*, RFC 7946. IETF. [Link](https://www.rfc-editor.org/rfc/rfc7946.html)
