"""CLI commands using Typer."""

import json
from datetime import datetime
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from .models import Task
from .storage import add_task, get_next_id, get_task_by_id, load_tasks, update_task
from .utils import format_date, format_datetime, validate_date

app = typer.Typer(help="Terminal task list manager")
console = Console()


@app.command()
def add(
    name: str = typer.Argument(..., help="Task name"),
    description: str = typer.Option("", "-d", "--description", help="Task description"),
    category: str = typer.Option("", "-c", "--category", help="Task category"),
    due: Optional[str] = typer.Option(None, "-u", "--due", help="Due date (YYYY-MM-DD)"),
):
    """Add a new task."""
    if due and not validate_date(due):
        console.print("[red]Error:[/red] Invalid date format. Use YYYY-MM-DD")
        raise typer.Exit(1)
    
    task = Task(
        id=get_next_id(),
        name=name,
        description=description or "",
        category=category or "Uncategorized",
        due_date=due,
        completed=False,
        created_at=datetime.now().isoformat(),
    )
    
    add_task(task)
    console.print(f"[green]✓[/green] Added task #{task.id}: {name}")


@app.command()
def list(
    all: bool = typer.Option(False, "-a", "--all", help="Include completed tasks"),
    category: Optional[str] = typer.Option(None, "-c", "--category", help="Filter by category"),
    due: Optional[str] = typer.Option(None, "-d", "--due", help="Filter by due date (YYYY-MM-DD)"),
    pending: bool = typer.Option(True, "-p", "--pending", help="Show pending tasks (default)"),
    json_output: bool = typer.Option(False, "-j", "--json", help="Output as JSON"),
):
    """List tasks."""
    tasks = load_tasks()
    
    # Filter tasks
    filtered = []
    for task in tasks:
        # Status filter
        if not all and task.completed:
            continue
        if pending and task.completed:
            continue
        
        # Category filter
        if category and task.category != category:
            continue
        
        # Due date filter
        if due and task.due_date != due:
            continue
        
        filtered.append(task)
    
    if json_output:
        # Machine-readable JSON output
        data = [task.to_dict() for task in filtered]
        console.print(json.dumps(data, indent=2))
        return
    
    # Human-readable table output
    if not filtered:
        console.print("[yellow]No tasks found.[/yellow]")
        return
    
    table = Table(title="Tasks", show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan", width=6)
    table.add_column("Name", style="white", width=30)
    table.add_column("Category", style="blue", width=15)
    table.add_column("Due Date", style="yellow", width=12)
    table.add_column("Status", style="green", width=10)
    
    for task in filtered:
        status = "[green]✓ Done[/green]" if task.completed else "[red]Pending[/red]"
        if not task.completed and task.is_overdue():
            status = "[bold red]Overdue[/bold red]"
        
        due_display = format_date(task.due_date)
        table.add_row(
            str(task.id),
            task.name,
            task.category,
            due_display,
            status,
        )
    
    console.print(table)


@app.command()
def view(
    task_id: int = typer.Argument(..., help="Task ID"),
):
    """View task details."""
    task = get_task_by_id(task_id)
    
    if not task:
        console.print(f"[red]Error:[/red] Task #{task_id} not found")
        raise typer.Exit(1)
    
    # Create a detailed view
    table = Table(title=f"Task #{task.id}", show_header=False, box=None)
    table.add_column("Field", style="cyan", width=15)
    table.add_column("Value", style="white", width=50)
    
    status = "[green]Completed[/green]" if task.completed else "[red]Pending[/red]"
    if not task.completed and task.is_overdue():
        status = "[bold red]Overdue[/bold red]"
    
    table.add_row("ID", str(task.id))
    table.add_row("Name", task.name)
    table.add_row("Description", task.description or "(no description)")
    table.add_row("Category", task.category)
    table.add_row("Due Date", format_date(task.due_date))
    table.add_row("Status", status)
    table.add_row("Created", format_datetime(task.created_at))
    
    if task.due_date and not task.completed:
        days = task.days_until_due()
        if days is not None:
            if days < 0:
                table.add_row("Days Overdue", str(abs(days)))
            elif days == 0:
                table.add_row("Due Today", "[yellow]Today![/yellow]")
            else:
                table.add_row("Days Until Due", str(days))
    
    console.print(table)


@app.command()
def done(
    task_id: int = typer.Argument(..., help="Task ID"),
):
    """Mark task as complete."""
    task = get_task_by_id(task_id)
    
    if not task:
        console.print(f"[red]Error:[/red] Task #{task_id} not found")
        raise typer.Exit(1)
    
    if task.completed:
        console.print(f"[yellow]Task #{task_id} is already completed.[/yellow]")
        return
    
    task.completed = True
    update_task(task)
    console.print(f"[green]✓[/green] Marked task #{task_id} as complete: {task.name}")


@app.command()
def tui():
    """Launch the Textual TUI."""
    try:
        from .tui.app import TaskApp
        app = TaskApp()
        app.run()
    except ImportError:
        console.print("[red]Error:[/red] Textual is not installed. Install it with: pip install textual")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error launching TUI:[/red] {e}")
        raise typer.Exit(1)

