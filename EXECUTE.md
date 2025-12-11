# How to Execute taskii

## Quick Start (3 Methods)

### Method 1: Run as Python Module (No Installation Required)

```bash
# From the project directory
python3 -m tasks_app.main --help
python3 -m tasks_app.main add "My first task"
python3 -m tasks_app.main list
python3 -m tasks_app.main tui
```

### Method 2: Install as Package (Recommended)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install the package in development mode
pip install -e .

# 3. Now use the 'taskii' command anywhere
taskii --help
taskii add "My first task"
taskii list
taskii tui
```

### Method 3: Direct Python Execution

```bash
# From the project directory
python3 tasks_app/main.py --help
python3 tasks_app/main.py add "My first task"
python3 tasks_app/main.py list
```

## Example Commands

```bash
# Add a task
taskii add "Buy groceries" -c "Personal" -u "2024-12-20"

# List all tasks
taskii list

# List only pending tasks (default)
taskii list --pending

# List all including completed
taskii list --all

# View a specific task
taskii view 1

# Mark task as complete
taskii done 1

# Launch the TUI
taskii tui
```

## Troubleshooting

If you get "command not found" after installation:
- Make sure your Python scripts directory is in your PATH
- Try: `python3 -m pip install -e .` instead
- Or use Method 1 (Python module) which always works

If you get import errors:
- Make sure dependencies are installed: `pip install -r requirements.txt`

