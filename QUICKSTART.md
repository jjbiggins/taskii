# Quick Start Guide

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install the CLI tool:**
   ```bash
   pip install -e .
   ```

   This will make the `taskii` command available globally.

## Basic Usage

### CLI Commands

```bash
# Add a task
taskii add "Buy groceries" -c "Personal" -u "2024-12-20"

# List pending tasks
taskii list

# View task details
taskii view 1

# Mark task as complete
taskii done 1

# Launch TUI
taskii tui
```

### TUI Interface

Press `taskii tui` to launch the interactive interface:

- **Navigation**: Use arrow keys to navigate tasks
- **Enter**: View task details
- **a**: Add new task
- **x**: Mark selected task as complete
- **/**: Search tasks
- **q**: Quit

## Example Workflow

```bash
# 1. Add some tasks
taskii add "Write documentation" -c "Work" -d "Complete API docs"
taskii add "Call dentist" -c "Health" -u "2024-12-15"
taskii add "Buy groceries" -c "Personal"

# 2. List tasks
taskii list

# 3. View a specific task
taskii view 1

# 4. Mark a task complete
taskii done 1

# 5. Launch TUI for interactive management
taskii tui
```

## Data Storage

Tasks are automatically saved to `~/.tasks.json`. This file is created automatically when you add your first task.

