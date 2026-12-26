"""001-01: readtime --json"""
import json

import pytest

from readtime.cli import main


@pytest.fixture(autouse=True)
def in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def write(tmp_path, name, number):
    (tmp_path / name).write_text("word " * number, encoding="utf-8")
    return name


def run(capsys, *args):
    code = main(list(args))
    out, err = capsys.readouterr()
    return code, out, err


def one_line(out):
    return out.endswith("\n") and out.count("\n") == 1


def test_one_file_is_an_array(tmp_path, capsys):
    code, out, err = run(capsys, "--json", write(tmp_path, "a.txt", 250))
    result = json.loads(out)
    assert result == [{"file": "a.txt", "minutes": 2}]
    assert type(result[0]["minutes"]) is int
    assert one_line(out)
    assert (code, err) == (0, "")


def test_order_and_repeats(tmp_path, capsys):
    write(tmp_path, "a.txt", 250)
    write(tmp_path, "b.txt", 1)
    code, out, _ = run(capsys, "--json", "b.txt", "a.txt", "b.txt")
    assert one_line(out)
    b = {"file": "b.txt", "minutes": 1}
    assert json.loads(out) == [b, {"file": "a.txt", "minutes": 2}, b]
    assert code == 0


@pytest.mark.parametrize("number, expected", [(0, 0), (1, 1), (200, 1), (201, 2)])
def test_minutes(tmp_path, capsys, number, expected):
    _, out, _ = run(capsys, "--json", write(tmp_path, "a.txt", number))
    assert json.loads(out) == [{"file": "a.txt", "minutes": expected}]


def test_speed(tmp_path, capsys):
    _, out, _ = run(capsys, "--json", "--speed", "50", write(tmp_path, "a.txt", 250))
    assert json.loads(out) == [{"file": "a.txt", "minutes": 5}]


# A double quote or a backslash can't be in a file name everywhere, but can on Linux and macOS.
@pytest.mark.parametrize("name", ['my "notes".txt', "a\\b.txt", "a: 3 min.txt", "été.txt", "./a.txt"])
def test_the_name_as_given(tmp_path, capsys, name):
    _, out, _ = run(capsys, "--json", write(tmp_path, name, 1))
    assert json.loads(out) == [{"file": name, "minutes": 1}]


# The hex digits of an escape may be in either case.
@pytest.mark.parametrize("name, written", [("été.txt", r"\u00e9t\u00e9.txt"), ("😀.txt", r"\ud83d\ude00.txt")])
def test_the_output_is_plain_ascii(tmp_path, capsys, name, written):
    _, out, _ = run(capsys, "--json", write(tmp_path, name, 1))
    assert out.isascii()
    assert written in out.lower()
    assert json.loads(out) == [{"file": name, "minutes": 1}]


@pytest.mark.parametrize("bad", ["gone.txt", "folder", "latin1.txt"])
def test_a_file_that_cannot_be_read(tmp_path, capsys, bad):
    (tmp_path / "folder").mkdir()
    (tmp_path / "latin1.txt").write_bytes(b"\xe9t\xe9")
    code, out, err = run(capsys, "--json", bad, write(tmp_path, "a.txt", 1))
    assert json.loads(out) == [{"file": "a.txt", "minutes": 1}]
    assert err.startswith(f"{bad}: ")
    assert code == 1


def test_no_file_can_be_read(capsys):
    code, out, err = run(capsys, "--json", "gone.txt")
    assert json.loads(out) == []
    assert one_line(out)
    assert "gone.txt" in err
    assert code == 1


@pytest.mark.parametrize("args, message", [(["--json"], "required"), (["--json", "--speed", "0", "a.txt"], "at least 1")])
def test_a_wrong_call(capsys, args, message):
    with pytest.raises(SystemExit) as stop:
        main(args)
    out, err = capsys.readouterr()
    assert stop.value.code == 2
    assert out == ""
    assert message in err


def test_without_json_nothing_changes(tmp_path, capsys):
    code, out, err = run(capsys, write(tmp_path, "a.txt", 250))
    assert (code, out, err) == (0, "a.txt: 2 min\n", "")
