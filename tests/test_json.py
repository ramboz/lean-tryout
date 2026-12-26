import json
import os
import subprocess
import sys

import pytest

from readtime.cli import main


@pytest.fixture(autouse=True)
def in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def write(name, number):
    with open(name, "w", encoding="utf-8") as file:
        file.write("word " * number)
    return name


def test_one_file_is_an_array_on_one_line(capsys):
    assert main(["--json", write("a.txt", 250)]) == 0
    assert capsys.readouterr() == ('[{"file": "a.txt", "minutes": 2}]\n', "")


def test_the_order_given_and_repeats(capsys):
    write("a.txt", 250)
    write("b.txt", 1)
    assert main(["--json", "b.txt", "a.txt", "b.txt"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert [entry["file"] for entry in result] == ["b.txt", "a.txt", "b.txt"]


@pytest.mark.parametrize("number, expected", [(0, 0), (1, 1), (200, 1), (201, 2)])
def test_the_same_minutes_as_without_json(capsys, number, expected):
    write("a.txt", number)
    main(["a.txt"])
    assert capsys.readouterr().out == f"a.txt: {expected} min\n"
    main(["--json", "a.txt"])
    assert json.loads(capsys.readouterr().out) == [{"file": "a.txt", "minutes": expected}]


def test_speed_applies(capsys):
    main(["--json", "--speed", "50", write("a.txt", 250)])
    assert json.loads(capsys.readouterr().out) == [{"file": "a.txt", "minutes": 5}]


@pytest.mark.parametrize("name", ["my notes.txt", 'a "b".txt', "it's.txt", "a\\b.txt", "a: 3 min.txt", "./a.txt"])
def test_the_name_comes_back_unchanged(capsys, name):
    main(["--json", write(name, 1)])
    assert json.loads(capsys.readouterr().out) == [{"file": name, "minutes": 1}]


@pytest.mark.parametrize("encoding", ["ascii", "latin-1", "utf-8"])
@pytest.mark.parametrize("name, written", [("été.txt", rb"\u00e9t\u00e9.txt"), ("😀.txt", rb"\ud83d\ude00.txt")])
def test_plain_ascii_whatever_the_encoding_of_the_pipe(name, written, encoding):
    write(name, 1)
    code = "import sys; from readtime.cli import main; sys.exit(main())"
    env = {**os.environ, "PYTHONIOENCODING": encoding, "PYTHONUTF8": "1"}
    done = subprocess.run([sys.executable, "-c", code, "--json", name], capture_output=True, env=env)
    assert done.returncode == 0, done.stderr
    assert done.stdout.rstrip(b"\r\n") == b'[{"file": "' + written + b'", "minutes": 1}]'


@pytest.mark.parametrize("bad", ["gone.txt", "folder", "latin1.txt"])
def test_an_unreadable_file_has_no_object(capsys, bad):
    os.mkdir("folder")
    with open("latin1.txt", "wb") as file:
        file.write(b"\xe9t\xe9")
    write("a.txt", 1)
    write("b.txt", 1)
    assert main([bad]) == 1
    message = capsys.readouterr().err
    assert main(["--json", "a.txt", bad, "b.txt"]) == 1
    out, err = capsys.readouterr()
    assert json.loads(out) == [{"file": "a.txt", "minutes": 1}, {"file": "b.txt", "minutes": 1}]
    assert err == message


def test_no_readable_file_gives_an_empty_array(capsys):
    assert main(["--json", "gone.txt"]) == 1
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize("args, message", [(["--json"], "required: FILE"), (["--json", "--speed", "0", "a.txt"], "at least 1")])
def test_a_wrong_call_prints_no_json(capsys, args, message):
    with pytest.raises(SystemExit) as stop:
        main(args)
    out, err = capsys.readouterr()
    assert (stop.value.code, out) == (2, "")
    assert message in err
