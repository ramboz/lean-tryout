"""The command readtime."""
import argparse
import json
import sys

from readtime.count import WORDS_PER_MINUTE, minutes


def main(argv=None):
    parser = argparse.ArgumentParser(prog="readtime", description="Says how long a text takes to read.")
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("--speed", type=int, default=WORDS_PER_MINUTE, help="words per minute (default: %(default)s)")
    parser.add_argument("--json", action="store_true", help="print one JSON array, with an object for each file")
    args = parser.parse_args(argv)
    if args.speed < 1:
        parser.error("--speed has to be at least 1")
    failed = False
    results = []
    for name in args.files:
        try:
            with open(name, encoding="utf-8") as file:
                result = minutes(file.read(), args.speed)
            if args.json:
                results.append({"file": name, "minutes": result})
            else:
                print(f"{name}: {result} min")
        except (OSError, UnicodeDecodeError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed = True
    if args.json:
        print(json.dumps(results))  # escapes all but ASCII, so that any terminal or pipe can take it
    return int(failed)
