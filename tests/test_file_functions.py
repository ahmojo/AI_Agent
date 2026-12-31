from functions.get_files_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file


def test_get_files_info_lists_sandbox_entries(sandbox):
    result = get_files_info(str(sandbox), ".")

    assert "readme.txt: file_size=" in result
    assert "pkg: file_size=" in result
    assert "is_dir=True" in result
    assert "is_dir=False" in result


def test_get_files_info_lists_nested_directory(sandbox):
    result = get_files_info(str(sandbox), "pkg")

    assert "notes.txt: file_size=" in result
    assert "is_dir=False" in result


def test_get_files_info_rejects_paths_outside_sandbox(sandbox):
    parent_result = get_files_info(str(sandbox), "../")
    absolute_result = get_files_info(str(sandbox), "/bin")

    assert parent_result.startswith("Error: Cannot list")
    assert "outside the permitted working directory" in parent_result
    assert absolute_result.startswith("Error: Cannot list")
    assert "outside the permitted working directory" in absolute_result


def test_get_files_info_rejects_missing_directory(sandbox):
    result = get_files_info(str(sandbox), "missing")

    assert result == 'Error: "missing" is not a directory'


def test_get_file_content_reads_file_inside_sandbox(sandbox):
    result = get_file_content(str(sandbox), "readme.txt")

    assert result == "hello sandbox\n"


def test_get_file_content_reads_nested_file(sandbox):
    result = get_file_content(str(sandbox), "pkg/notes.txt")

    assert result == "nested file\n"


def test_get_file_content_truncates_long_files(sandbox):
    long_path = sandbox / "long.txt"
    long_path.write_text("a" * 10050, encoding="utf-8")

    result = get_file_content(str(sandbox), "long.txt")

    assert result.startswith("a" * 10000)
    assert result.endswith('[...File "long.txt" truncated at 10000 characters]')
    assert len(result) == 10000 + len('[...File "long.txt" truncated at 10000 characters]')


def test_get_file_content_rejects_paths_outside_sandbox(sandbox):
    result = get_file_content(str(sandbox), "../secret.txt")

    assert result.startswith("Error: Cannot read")
    assert "outside the permitted working directory" in result


def test_get_file_content_rejects_missing_file(sandbox):
    result = get_file_content(str(sandbox), "missing.txt")

    assert result == 'Error: File not found or is not a regular file: "missing.txt"'


def test_write_file_creates_and_overwrites_files(sandbox):
    first = write_file(str(sandbox), "pkg/new.txt", "first version")
    second = write_file(str(sandbox), "pkg/new.txt", "second version")

    assert first == 'Successfully wrote to "pkg/new.txt" (13 characters written)'
    assert second == 'Successfully wrote to "pkg/new.txt" (14 characters written)'
    assert (sandbox / "pkg" / "new.txt").read_text(encoding="utf-8") == "second version"


def test_write_file_creates_missing_parent_directories(sandbox):
    result = write_file(str(sandbox), "nested/dir/file.txt", "created")

    assert result == 'Successfully wrote to "nested/dir/file.txt" (7 characters written)'
    assert (sandbox / "nested" / "dir" / "file.txt").read_text(encoding="utf-8") == "created"


def test_write_file_rejects_paths_outside_sandbox(sandbox, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside") / "blocked.txt"
    result = write_file(str(sandbox), str(outside), "nope")

    assert result.startswith("Error: Cannot write to")
    assert "outside the permitted working directory" in result
    assert not outside.exists()


def test_write_file_rejects_directory_targets(sandbox):
    result = write_file(str(sandbox), "pkg", "nope")

    assert result == 'Error: Cannot write to "pkg" as it is a directory'


def test_run_python_file_executes_script_with_args(sandbox):
    result = run_python_file(str(sandbox), "hello.py", ["one", "two"])

    assert "STDOUT:" in result
    assert "args:one,two" in result


def test_run_python_file_reports_nonzero_exit(sandbox):
    (sandbox / "fail.py").write_text("raise SystemExit(3)\n", encoding="utf-8")

    result = run_python_file(str(sandbox), "fail.py")

    assert "Process exited with code 3" in result


def test_run_python_file_rejects_paths_outside_sandbox(sandbox):
    result = run_python_file(str(sandbox), "../main.py")

    assert result.startswith("Error: Cannot execute")
    assert "outside the permitted working directory" in result


def test_run_python_file_rejects_missing_and_non_python_files(sandbox):
    missing = run_python_file(str(sandbox), "missing.py")
    not_python = run_python_file(str(sandbox), "readme.txt")

    assert missing == 'Error: "missing.py" does not exist or is not a regular file'
    assert not_python == 'Error: "readme.txt" is not a Python file'
