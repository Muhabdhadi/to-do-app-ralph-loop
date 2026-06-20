#!/usr/bin/env python
"""A simple command-line todo app with JSON file persistence."""
import json
import os
import sys

TODOS_FILE = os.environ.get("TODOS_FILE", "todos.json")


def _resolve(path):
    """Use the explicit path if given, else the current TODOS_FILE."""
    return TODOS_FILE if path is None else path


def load_todos(path=None):
    """Load the list of todos from the JSON file, or return an empty list."""
    path = _resolve(path)
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return data


def save_todos(todos, path=None):
    """Persist the list of todos to the JSON file."""
    path = _resolve(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(todos, f, indent=2)


def next_id(todos):
    """Return the next available ID (max existing ID + 1)."""
    if not todos:
        return 1
    return max(t["id"] for t in todos) + 1


def add_todo(text, path=None):
    """Add a new todo item and return it."""
    todos = load_todos(path)
    item = {"id": next_id(todos), "text": text, "done": False}
    todos.append(item)
    save_todos(todos, path)
    print(f"Added todo #{item['id']}: {text}")
    return item


def list_todos(path=None):
    """Print all todo items with their status."""
    todos = load_todos(path)
    if not todos:
        print("No todos yet. Add one with: todo.py add 'your task'")
        return todos
    for t in todos:
        status = "done" if t.get("done") else "pending"
        mark = "x" if t.get("done") else " "
        print(f"[{mark}] {t['id']}. ({status}) {t['text']}")
    return todos


def mark_done(todo_id, path=None):
    """Mark the todo with the given ID as done."""
    todos = load_todos(path)
    for t in todos:
        if t["id"] == todo_id:
            t["done"] = True
            save_todos(todos, path)
            print(f"Marked todo #{todo_id} as done: {t['text']}")
            return True
    print(f"Error: no todo found with ID {todo_id}")
    return False


def delete_todo(todo_id, path=None):
    """Delete the todo with the given ID."""
    todos = load_todos(path)
    for t in todos:
        if t["id"] == todo_id:
            todos.remove(t)
            save_todos(todos, path)
            print(f"Deleted todo #{todo_id}: {t['text']}")
            return True
    print(f"Error: no todo found with ID {todo_id}")
    return False


def usage():
    print("Usage:")
    print("  todo.py add '<text>'   Add a new todo")
    print("  todo.py list           List all todos")
    print("  todo.py done <id>      Mark a todo as done")
    print("  todo.py delete <id>    Delete a todo")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        usage()
        return 1

    command = argv[0]

    if command == "add":
        if len(argv) < 2:
            print("Error: 'add' requires text. Example: todo.py add 'Buy milk'")
            return 1
        add_todo(argv[1])
        return 0

    if command == "list":
        list_todos()
        return 0

    if command in ("done", "delete"):
        if len(argv) < 2:
            print(f"Error: '{command}' requires an ID. Example: todo.py {command} 1")
            return 1
        try:
            todo_id = int(argv[1])
        except ValueError:
            print(f"Error: ID must be a number, got '{argv[1]}'")
            return 1
        if command == "done":
            return 0 if mark_done(todo_id) else 1
        return 0 if delete_todo(todo_id) else 1

    print(f"Error: unknown command '{command}'")
    usage()
    return 1


if __name__ == "__main__":
    sys.exit(main())
