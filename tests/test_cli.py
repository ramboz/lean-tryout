from readtime.cli import main


def test_each_file_on_a_line(tmp_path, capsys):
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_text("word " * 250)
    b.write_text("word")
    assert main([str(a), str(b)]) == 0
    assert capsys.readouterr().out == f"{a}: 2 min\n{b}: 1 min\n"


def test_speed(tmp_path, capsys):
    a = tmp_path / "a.txt"
    a.write_text("word " * 250)
    main(["--speed", "50", str(a)])
    assert capsys.readouterr().out.endswith(": 5 min\n")


def test_a_missing_file(tmp_path, capsys):
    assert main([str(tmp_path / "gone.txt")]) == 1
    assert "gone.txt" in capsys.readouterr().err
