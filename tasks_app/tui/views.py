"""TUI views and widgets."""

from datetime import datetime
from typing import Optional

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.message import Message
from textual.screen import Screen
from textual.widgets import Button, Input, Label, ListItem, ListView, Static

from ..models import Task
from ..storage import add_task, get_next_id, get_task_by_id, load_tasks, update_task
from ..utils import format_date, validate_date


class TaskListItem(ListItem):
    """List item for a task."""
    
    def __init__(self, task: Task):
        super().__init__()
        self.task = task
    
    def compose(self) -> ComposeResult:
        """Compose the task item."""
        status = "✓" if self.task.completed else "○"
        status_style = "green" if self.task.completed else "yellow"
        
        if not self.task.completed and self.task.is_overdue():
            status = "!"
            status_style = "bold red"
        
        due_display = format_date(self.task.due_date)
        if not self.task.due_date:
            due_display = ""
        
        yield Horizontal(
            Static(f"[{status_style}]{status}[/{status_style}]", classes="task-status"),
            Static(self.task.name, classes="task-name"),
            Static(self.task.category, classes="task-category"),
            Static(due_display, classes="task-due"),
            classes="task-item",
        )


class TaskListView(ListView):
    """List view for tasks."""
    
    def __init__(self, filter_type: str = "pending"):
        super().__init__()
        self.filter_type = filter_type
        self.tasks: list[Task] = []
        self.refresh_tasks()
    
    def refresh_tasks(self) -> None:
        """Refresh the task list."""
        all_tasks = load_tasks()
        
        # Filter tasks
        if self.filter_type == "pending":
            self.tasks = [t for t in all_tasks if not t.completed]
        elif self.filter_type == "completed":
            self.tasks = [t for t in all_tasks if t.completed]
        elif self.filter_type == "all":
            self.tasks = all_tasks
        elif self.filter_type.startswith("category:"):
            category = self.filter_type.split(":", 1)[1]
            self.tasks = [t for t in all_tasks if t.category == category]
        else:
            self.tasks = all_tasks
        
        # Update list items
        self.clear()
        for task in self.tasks:
            self.append(TaskListItem(task))
    
    def set_filter(self, filter_type: str) -> None:
        """Set the filter type."""
        self.filter_type = filter_type
        self.refresh_tasks()
    
    def get_selected_task(self) -> Optional[Task]:
        """Get the currently selected task."""
        if self.highlighted_child is None:
            return None
        index = self.highlighted_child_index
        if index is None or index >= len(self.tasks):
            return None
        return self.tasks[index]


class TaskDetailModal(Screen):
    """Modal showing task details."""
    
    BINDINGS = [
        Binding("escape", "dismiss", "Close"),
    ]
    
    def __init__(self, task: Task):
        super().__init__()
        self.task = task
    
    def compose(self) -> ComposeResult:
        """Compose the detail modal."""
        with Container(classes="modal-container"):
            with Vertical(classes="modal-content"):
                yield Label(f"Task #{self.task.id}", classes="modal-title")
                yield Static("")
                
                yield Static(f"[cyan]Name:[/cyan] {self.task.name}")
                yield Static(f"[cyan]Description:[/cyan] {self.task.description or '(no description)'}")
                yield Static(f"[cyan]Category:[/cyan] {self.task.category}")
                yield Static(f"[cyan]Due Date:[/cyan] {format_date(self.task.due_date)}")
                
                status = "[green]Completed[/green]" if self.task.completed else "[red]Pending[/red]"
                if not self.task.completed and self.task.is_overdue():
                    status = "[bold red]Overdue[/bold red]"
                yield Static(f"[cyan]Status:[/cyan] {status}")
                
                if self.task.due_date and not self.task.completed:
                    days = self.task.days_until_due()
                    if days is not None:
                        if days < 0:
                            yield Static(f"[yellow]Days Overdue:[/yellow] {abs(days)}")
                        elif days == 0:
                            yield Static("[yellow]Due Today![/yellow]")
                        else:
                            yield Static(f"[yellow]Days Until Due:[/yellow] {days}")
                
                yield Static("")
                
                with Horizontal():
                    if not self.task.completed:
                        yield Button("Mark Complete", id="complete-btn", variant="success")
                    yield Button("Close", id="close-btn", variant="default")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        if event.button.id == "complete-btn":
            self.task.completed = True
            update_task(self.task)
            # Post message to app to refresh task list
            self.app.post_message(self.TaskUpdated())
            self.dismiss()
        elif event.button.id == "close-btn":
            self.dismiss()
    
    class TaskUpdated(Message):
        """Message sent when a task is updated."""
        pass
    
    def action_dismiss(self) -> None:
        """Dismiss the modal."""
        self.dismiss()


class AddTaskModal(Screen):
    """Modal for adding a new task."""
    
    BINDINGS = [
        Binding("escape", "dismiss", "Cancel"),
    ]
    
    def compose(self) -> ComposeResult:
        """Compose the add task modal."""
        with Container(classes="modal-container"):
            with Vertical(classes="modal-content"):
                yield Label("Add New Task", classes="modal-title")
                yield Static("")
                
                yield Label("Name:")
                yield Input(placeholder="Task name", id="name-input")
                
                yield Label("Description:")
                yield Input(placeholder="Task description (optional)", id="desc-input")
                
                yield Label("Category:")
                yield Input(placeholder="Category (default: Uncategorized)", id="cat-input")
                
                yield Label("Due Date (YYYY-MM-DD):")
                yield Input(placeholder="YYYY-MM-DD (optional)", id="due-input")
                
                yield Static("")
                
                with Horizontal():
                    yield Button("Add", id="add-btn", variant="success")
                    yield Button("Cancel", id="cancel-btn", variant="default")
    
    def on_mount(self) -> None:
        """Focus name input on mount."""
        self.query_one("#name-input", Input).focus()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        if event.button.id == "add-btn":
            name_input = self.query_one("#name-input", Input)
            desc_input = self.query_one("#desc-input", Input)
            cat_input = self.query_one("#cat-input", Input)
            due_input = self.query_one("#due-input", Input)
            
            name = name_input.value.strip()
            if not name:
                return  # Can't add task without name
            
            description = desc_input.value.strip()
            category = cat_input.value.strip() or "Uncategorized"
            due = due_input.value.strip() or None
            
            if due and not validate_date(due):
                # Could show error message here
                return
            
            task = Task(
                id=get_next_id(),
                name=name,
                description=description,
                category=category,
                due_date=due,
                completed=False,
                created_at=datetime.now().isoformat(),
            )
            
            add_task(task)
            # Post message to app to refresh task list
            self.app.post_message(self.TaskAdded())
            self.dismiss()
        
        elif event.button.id == "cancel-btn":
            self.dismiss()
    
    class TaskAdded(Message):
        """Message sent when a task is added."""
        pass
    
    def action_dismiss(self) -> None:
        """Dismiss the modal."""
        self.dismiss()


class SearchInput(Input):
    """Search input widget."""
    
    def __init__(self):
        super().__init__(placeholder="Search tasks...", id="search-input")
        self.search_term = ""
    
    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input change."""
        self.search_term = event.value.lower()
        # Filter the task list
        task_list = self.app.query_one("TaskListView")
        if self.search_term:
            # Filter tasks by search term
            all_tasks = load_tasks()
            filtered = [
                t for t in all_tasks
                if self.search_term in t.name.lower()
                or self.search_term in t.description.lower()
                or self.search_term in t.category.lower()
            ]
            task_list.tasks = filtered
            task_list.clear()
            for task in filtered:
                task_list.append(TaskListItem(task))
        else:
            task_list.refresh_tasks()

