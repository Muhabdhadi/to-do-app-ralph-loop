"""Tests for the command-line todo app."""
import json

import pytest

import todo


@pytest.fixture
def todos_path(tmp_path, monkeypatch):
    """Point the app at a temporary todos file for each test."""
    path = tmp_path / "todos.json"
    monkeypatch.setattr(todo, "TODOS_FILE", str(path))
    return str(path)


def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# --- add ---

def test_add_creates_item(todos_path):
    item = todo.add_todo("Buy milk")
    assert item == {"id": 1, "text": "Buy milk", "done": False}
    saved = read_file(todos_path)
    assert saved == [{"id": 1, "text": "Buy milk", "done": False}]


def test_add_increments_ids(todos_path):
    todo.add_todo("first")
    second = todo.add_todo("second")
    assert second["id"] == 2
    assert len(todo.load_todos()) == 2


def test_add_via_main(todos_path, capsys):
    assert todo.main(["add", "Buy milk"]) == 0
    out = capsys.readouterr().out
    assert "Buy milk" in out
    assert read_file(todos_path)[0]["text"] == "Buy milk"


# --- list ---

def test_list_empty_message(todos_path, capsys):
    assert todo.main(["list"]) == 0
    assert "No todos" in capsys.readouterr().out


def test_list_shows_items_with_status(todos_path, capsys):
    todo.add_todo("Buy milk")
    todo.add_todo("Walk dog")
    todo.mark_done(1)
    capsys.readouterr()  # clear
    assert todo.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "Buy milk" in out and "Walk dog" in out
    assert "done" in out and "pending" in out
    assert "1." in out and "2." in out


# --- done ---

def test_done_marks_item(todos_path):
    todo.add_todo("Buy milk")
    assert todo.mark_done(1) is True
    assert read_file(todos_path)[0]["done"] is True


def test_done_unknown_id(todos_path, capsys):
    todo.add_todo("Buy milk")
    capsys.readouterr()
    assert todo.main(["done", "99"]) == 1
    assert "no todo found" in capsys.readouterr().out.lower()


# --- delete ---

def test_delete_removes_item(todos_path):
    todo.add_todo("Buy milk")
    todo.add_todo("Walk dog")
    assert todo.delete_todo(1) is True
    remaining = read_file(todos_path)
    assert len(remaining) == 1
    assert remaining[0]["id"] == 2


def test_delete_unknown_id_errors(todos_path, capsys):
    assert todo.main(["delete", "5"]) == 1
    assert "no todo found" in capsys.readouterr().out.lower()


def test_delete_via_main(todos_path, capsys):
    todo.add_todo("Buy milk")
    capsys.readouterr()
    assert todo.main(["delete", "1"]) == 0
    assert read_file(todos_path) == []
