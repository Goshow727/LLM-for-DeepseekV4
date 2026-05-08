import pytest
from tools import TOOL_SCHEMAS, TOOL_HANDLERS


def test_tool_schemas_contains_three_tools():
    names = [s["function"]["name"] for s in TOOL_SCHEMAS]
    assert "read_file" in names
    assert "write_file" in names
    assert "list_directory" in names


def test_tool_handlers_keys_match_schemas():
    schema_names = {s["function"]["name"] for s in TOOL_SCHEMAS}
    assert set(TOOL_HANDLERS.keys()) == schema_names


def test_read_file(tmp_path):
    f = tmp_path / "hello.txt"
    f.write_text("hello world", encoding="utf-8")
    result = TOOL_HANDLERS["read_file"]({"path": str(f)})
    assert result == "hello world"


def test_read_file_not_found():
    with pytest.raises(FileNotFoundError):
        TOOL_HANDLERS["read_file"]({"path": "/nonexistent/file.txt"})


def test_write_file(tmp_path):
    path = str(tmp_path / "out.txt")
    result = TOOL_HANDLERS["write_file"]({"path": path, "content": "test content"})
    assert "Wrote" in result
    assert open(path, encoding="utf-8").read() == "test content"


def test_write_file_overwrites_existing(tmp_path):
    f = tmp_path / "existing.txt"
    f.write_text("old content", encoding="utf-8")
    TOOL_HANDLERS["write_file"]({"path": str(f), "content": "new content"})
    assert f.read_text(encoding="utf-8") == "new content"


def test_list_directory(tmp_path):
    (tmp_path / "a.txt").touch()
    (tmp_path / "b.txt").touch()
    result = TOOL_HANDLERS["list_directory"]({"path": str(tmp_path)})
    assert "a.txt" in result
    assert "b.txt" in result


def test_list_directory_sorted(tmp_path):
    (tmp_path / "z.txt").touch()
    (tmp_path / "a.txt").touch()
    lines = TOOL_HANDLERS["list_directory"]({"path": str(tmp_path)}).splitlines()
    assert lines == sorted(lines)


def test_list_directory_not_found():
    with pytest.raises(FileNotFoundError):
        TOOL_HANDLERS["list_directory"]({"path": "/nonexistent/dir"})
