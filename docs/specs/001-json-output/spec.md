---
status: ready
---

# 001: JSON output

## Why

A script that uses `readtime` has to take `name: 3 min` apart, which is fragile (a file name can hold a colon).
`readtime --json` prints the same result as JSON.

## In

- A `--json` flag on the command.
- A line about it in `README.md`.

## Not in

- More fields than the file and its minutes, such as the word count or the speed.
- Errors as JSON. They stay text on standard error.
- Reading from standard input.
- File names whose bytes are not valid text.

## Slices

1. [001-01: `--json`](slice-01-json-flag.md)
