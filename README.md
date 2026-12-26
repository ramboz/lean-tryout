# readtime

Says how long a text takes to read.

```
$ readtime notes.txt
notes.txt: 3 min
```

With `--json` it prints one JSON array on one line, in plain ASCII, with an object for each file it could read:

```
$ readtime --json notes.txt
[{"file": "notes.txt", "minutes": 3}]
```

A file that can't be read is left out: its message goes to standard error, and the exit code is 1.

A throwaway project for trying the tools of github.com/ramboz/jig, servo and hopper. Nobody depends on it.

## Working on it

```
python3 -m venv .venv
.venv/bin/pip install -e . pytest
.venv/bin/pytest
```
