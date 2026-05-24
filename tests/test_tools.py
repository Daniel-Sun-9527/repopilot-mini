import pytest

from repopilot.tools import MAX_FILE_SIZE_BYTES, list_files, read_file, search_code


def test_read_file_reads_project_file(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "README.md").write_text("# Demo", encoding="utf-8")

    assert read_file("README.md", root=str(root)) == "# Demo"


def test_read_file_rejects_outside_root(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("secret", encoding="utf-8")

    with pytest.raises(ValueError, match="outside project root"):
        read_file("../secret.txt", root=str(root))


def test_read_file_rejects_non_text_file(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "image.png").write_bytes(b"\x89PNG")

    with pytest.raises(ValueError, match="non-text file"):
        read_file("image.png", root=str(root))


def test_read_file_rejects_large_file(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "large.txt").write_text("x" * (MAX_FILE_SIZE_BYTES + 1), encoding="utf-8")

    with pytest.raises(ValueError, match="larger than"):
        read_file("large.txt", root=str(root))


def test_list_files_skips_ignored_dirs_and_non_text_files(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "README.md").write_text("# Demo", encoding="utf-8")
    (root / "src").mkdir()
    (root / "src" / "main.py").write_text("print('ok')", encoding="utf-8")
    (root / ".git").mkdir()
    (root / ".git" / "HEAD").write_text("ref", encoding="utf-8")
    (root / "node_modules").mkdir()
    (root / "node_modules" / "pkg.js").write_text("module", encoding="utf-8")
    (root / "image.png").write_bytes(b"\x89PNG")

    assert sorted(list_files(root=str(root))) == ["README.md", "src\\main.py"]


def test_search_code_returns_path_line_and_content(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "src").mkdir()
    (root / "src" / "main.py").write_text("def target():\n    return 1\n", encoding="utf-8")
    (root / "README.md").write_text("target appears here\n", encoding="utf-8")

    matches = search_code("target", root=str(root))

    assert "src\\main.py:1: def target():" in matches
    assert "README.md:1: target appears here" in matches


def test_search_code_rejects_outside_root(tmp_path):
    root = tmp_path / "project"
    root.mkdir()

    with pytest.raises(ValueError, match="outside project root"):
        search_code("secret", path="..", root=str(root))

