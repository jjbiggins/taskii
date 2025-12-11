# Task List Manager

A terminal-based task list application with both CLI and TUI interfaces, built with Python, Typer, Rich, and Textual.

## Features

- **CLI Interface**: Unix-style command-line interface using Typer
- **TUI Interface**: Interactive terminal UI using Textual
- **Rich Output**: Beautiful tables and formatted output
- **Local Storage**: JSON-based storage in `~/.tasks.json`
- **CRUD Operations**: Create, read, update, and delete tasks
- **Task Properties**: Name, description, category, due date
- **Filtering**: Filter by status, category, and due date
- **Search**: Search tasks in TUI mode

## Installation

### Option 1: Install as a package (Recommended)

```bash
# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .

# Or install directly
pip install .
```

After installation, the `taskii` command will be available globally.

### Option 2: Run directly

```bash
# Install dependencies
pip install -r requirements.txt

# Run using Python module
python -m tasks_app.main

# Or use the installed command
taskii --help
```

## Usage

### CLI Commands

#### Add a task

```bash
taskii add "Complete project" -d "Finish the MVP" -c "Work" -u "2024-12-31"
```

Flags:
- `-d, --description`: Task description
- `-c, --category`: Task category (default: "Uncategorized")
- `-u, --due`: Due date in YYYY-MM-DD format

#### List tasks

```bash
# List pending tasks (default)
taskii list

# List all tasks including completed
taskii list --all

# Filter by category
taskii list --category "Work"

# Filter by due date
taskii list --due "2024-12-31"

# JSON output
taskii list --json
```

#### View task details

```bash
taskii view <id>
```

#### Mark task as complete

```bash
taskii done <id>
```

#### Launch TUI

```bash
taskii tui
```

### TUI Interface

The TUI provides an interactive interface with:

- **Sidebar**: Filter views (All, Pending, Completed, Categories)
- **Task List**: Main panel showing tasks
- **Search**: Press `/` to search tasks
- **Keybindings**:
  - `Enter`: View task details
  - `a`: Add new task
  - `x`: Mark selected task as complete
  - `/`: Focus search
  - `q`: Quit

#### Task Detail Modal

When viewing a task, you can:
- See all task details
- Mark task as complete (if pending)
- Close the modal

#### Add Task Modal

When adding a task:
- Enter task name (required)
- Enter description (optional)
- Enter category (optional, defaults to "Uncategorized")
- Enter due date in YYYY-MM-DD format (optional)

## Data Storage

Tasks are stored in `~/.tasks.json` with the following schema:

```json
{
  "id": 1,
  "name": "Task name",
  "description": "Task description",
  "category": "Category",
  "due_date": "2024-12-31",
  "completed": false,
  "created_at": "2024-01-01T12:00:00"
}
```

## Examples

### Basic workflow

```bash
# Add some tasks
taskii add "Buy groceries" -c "Personal" -u "2024-12-20"
taskii add "Write documentation" -c "Work" -d "Complete API docs"
taskii add "Call dentist" -c "Health" -u "2024-12-15"

# List pending tasks
taskii list

# View a specific task
taskii view 1

# Mark a task as complete
taskii done 1

# Launch TUI for interactive management
taskii tui
```

### Filtering examples

```bash
# List all work tasks
taskii list --category "Work"

# List tasks due on a specific date
taskii list --due "2024-12-31"

# List all tasks including completed
taskii list --all
```

## Project Structure

```
tasks_app/
├── __init__.py
├── cli.py           # Typer CLI commands
├── main.py          # Entry point
├── models.py        # Task data model
├── storage.py       # JSON storage operations
├── utils.py         # Utility functions
└── tui/
    ├── __init__.py
    ├── app.py       # Main TUI application
    ├── views.py     # TUI widgets and views
    └── components/
        └── __init__.py
```

## Requirements

- Python 3.10+
- typer>=0.9.0
- rich>=13.0.0
- textual>=0.40.0

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run with module
python -m tasks_app.main
```

## License

MIT

