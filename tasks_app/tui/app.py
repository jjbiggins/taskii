"""Main Textual TUI application."""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Label, ListView, Static

from ..storage import load_tasks
from .views import AddTaskModal, SearchInput, TaskDetailModal, TaskListView


class TaskApp(App):
    """Main TUI application."""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #sidebar {
        width: 20;
        background: $panel;
        border-right: wide $primary;
    }
    
    #main {
        width: 1fr;
        background: $surface;
    }
    
    #task-list {
        height: 1fr;
    }
    
    .task-item {
        height: 1;
        padding: 1;
    }
    
    .task-status {
        width: 3;
    }
    
    .task-name {
        width: 1fr;
    }
    
    .task-category {
        width: 15;
        color: $text-muted;
    }
    
    .task-due {
        width: 12;
        color: $text-muted;
    }
    
    .sidebar-item {
        width: 100%;
        padding: 1;
        margin: 1;
    }
    
    .sidebar-item:hover {
        background: $primary 20%;
    }
    
    .sidebar-item.selected {
        background: $primary;
        color: $text;
    }
    
    #search-container {
        height: 3;
        padding: 1;
        border-bottom: wide $primary;
    }
    
    .modal-container {
        align: center middle;
        width: 100%;
        height: 100%;
    }
    
    .modal-content {
        width: 60;
        height: auto;
        max-height: 80vh;
        background: $panel;
        border: wide $primary;
        padding: 1;
    }
    
    .modal-title {
        text-align: center;
        text-style: bold;
        margin: 1;
    }
    """
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("a", "add_task", "Add Task"),
        Binding("x", "complete_task", "Complete"),
        Binding("/", "search", "Search"),
        Binding("enter", "view_task", "View Details"),
    ]
    
    def compose(self) -> ComposeResult:
        """Compose the application."""
        yield Header(show_clock=True)
        
        with Container(id="app-container"):
            with Vertical(id="sidebar"):
                yield Label("Views", classes="sidebar-label")
                yield Button("All Tasks", id="filter-all", classes="sidebar-item")
                yield Button("Pending", id="filter-pending", classes="sidebar-item")
                yield Button("Completed", id="filter-completed", classes="sidebar-item")
                yield Static("")
                yield Label("Categories", classes="sidebar-label")
                # Categories will be populated dynamically
                yield Static(id="categories-list")
            
            with Vertical(id="main"):
                with Container(id="search-container"):
                    yield SearchInput()
                
                yield TaskListView(filter_type="pending", id="task-list")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Called when app is mounted."""
        # Set initial selection
        self.query_one("#filter-pending", Button).variant = "primary"
        self.refresh_categories()
    
    def refresh_categories(self) -> None:
        """Refresh the categories list."""
        tasks = load_tasks()
        categories = sorted(set(task.category for task in tasks))
        
        categories_container = self.query_one("#categories-list", Static)
        categories_container.remove_children()
        
        for category in categories:
            btn = Button(
                category,
                id=f"filter-category-{category}",
                classes="sidebar-item",
            )
            categories_container.mount(btn)
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        button_id = event.button.id
        
        if button_id == "filter-all":
            self.set_filter("all")
            self.update_sidebar_selection(event.button)
        elif button_id == "filter-pending":
            self.set_filter("pending")
            self.update_sidebar_selection(event.button)
        elif button_id == "filter-completed":
            self.set_filter("completed")
            self.update_sidebar_selection(event.button)
        elif button_id and button_id.startswith("filter-category-"):
            category = button_id.replace("filter-category-", "")
            self.set_filter(f"category:{category}")
            self.update_sidebar_selection(event.button)
    
    def update_sidebar_selection(self, selected_button: Button) -> None:
        """Update sidebar button selection."""
        # Reset all sidebar buttons
        for btn in self.query(".sidebar-item"):
            if isinstance(btn, Button):
                btn.variant = "default"
        
        # Set selected button
        selected_button.variant = "primary"
    
    def set_filter(self, filter_type: str) -> None:
        """Set the task list filter."""
        task_list = self.query_one("TaskListView", TaskListView)
        task_list.set_filter(filter_type)
        self.refresh_categories()
    
    def action_add_task(self) -> None:
        """Add a new task."""
        self.push_screen(AddTaskModal())
    
    def action_view_task(self) -> None:
        """View task details."""
        task_list = self.query_one("TaskListView", TaskListView)
        task = task_list.get_selected_task()
        
        if task:
            self.push_screen(TaskDetailModal(task))
    
    def on_add_task_modal_task_added(self, message: "AddTaskModal.TaskAdded") -> None:
        """Handle task added message."""
        self.refresh_task_list()
    
    def on_task_detail_modal_task_updated(self, message: "TaskDetailModal.TaskUpdated") -> None:
        """Handle task updated message."""
        self.refresh_task_list()
    
    def refresh_task_list(self) -> None:
        """Refresh the task list and categories."""
        try:
            task_list = self.query_one("TaskListView", TaskListView)
            task_list.refresh_tasks()
            self.refresh_categories()
        except:
            pass
    
    def action_complete_task(self) -> None:
        """Complete the selected task."""
        task_list = self.query_one("TaskListView", TaskListView)
        task = task_list.get_selected_task()
        
        if task and not task.completed:
            from ..storage import update_task
            task.completed = True
            update_task(task)
            task_list.refresh_tasks()
            self.refresh_categories()
    
    def action_search(self) -> None:
        """Focus search input."""
        search_input = self.query_one("SearchInput", SearchInput)
        search_input.focus()
    
    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

