---
status: ready
tests: acceptance/test_001_01.py
---

# 001-01: `readtime --json`

## Acceptance Criteria

1. With `--json`, standard output is one JSON array and nothing else, on one line that ends with one newline, with an object for each file that has exactly the keys
   `file` (string) and `minutes` (integer). One file of 250 words named `a.txt` gives `[{"file": "a.txt", "minutes": 2}]`.
   One file still gives an array. The exit code is 0.
2. The objects are in the order the files were given; a file given twice appears twice.
3. `minutes` is the same as without `--json`: 0 words give 0, 1 word gives 1, 200 words give 1, 201 words give 2.
4. `--speed` applies: 250 words with `--speed 50` give 5.
5. `file` is the name as it was given on the command line. A name with spaces, quotes, a backslash, a colon or non-ASCII
   letters comes back unchanged when the output is parsed. The raw output is plain ASCII, whatever the encoding of the
   terminal or pipe: a non-ASCII character is written as a `\u` escape, so `été.txt` is written `\u00e9t\u00e9.txt`, and
   one beyond U+FFFF as two (`😀.txt` is written `\ud83d\ude00.txt`).
6. A file that can't be read (missing, a directory, or not UTF-8) has no object. Its message goes to standard error as it does
   now, the other files are still in the array, and the exit code is 1.
7. If no file can be read, standard output is `[]` and the exit code is 1.
8. A wrong call (no file, or `--speed 0`) exits with 2, with a message on standard error and nothing on standard output.
9. Without `--json`, the output is what it was: `a.txt: 2 min`.

`README.md` says what `--json` prints.
