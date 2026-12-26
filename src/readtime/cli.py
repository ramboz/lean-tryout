"""The command readtime."""
import argparse
import sys

from readtime.count import WORDS_PER_MINUTE, minutes


def main(argv=None):
    parser = argparse.ArgumentParser(prog="readtime", description="Says how long a text takes to read.")
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("--speed", type=int, default=WORDS_PER_MINUTE, help="words per minute (default: %(default)s)")
    args = parser.parse_args(argv)
    if args.speed < 1:
        parser.error("--speed has to be at least 1")
    failed = False
    for name in args.files:
        try:
            with open(name, encoding="utf-8") as file:
                print(f"{name}: {minutes(file.read(), args.speed)} min")
        except (OSError, UnicodeDecodeError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed = True
    return int(failed)
