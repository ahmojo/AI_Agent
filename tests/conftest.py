import pytest


@pytest.fixture
def sandbox(tmp_path):
    """Isolated working directory used by the sandboxed file helpers."""
    (tmp_path / "pkg").mkdir()
    (tmp_path / "readme.txt").write_text("hello sandbox\n", encoding="utf-8")
    (tmp_path / "pkg" / "notes.txt").write_text("nested file\n", encoding="utf-8")
    (tmp_path / "hello.py").write_text(
        "import sys\nprint('args:' + ','.join(sys.argv[1:]))\n",
        encoding="utf-8",
    )
    return tmp_path
