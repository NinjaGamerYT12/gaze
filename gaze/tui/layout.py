import sys
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.live import Live

class TerminalMonitorDashboard:
    def __init__(self, objective_statement: str):
        self.console = Console()
        self.objective = objective_statement
        self.thought_buffer = ""
        self.log_buffer = ""
        self.layout = self._create_base_layout()

    def _create_base_layout(self) -> Layout:
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body", ratio=1),
            Layout(name="footer", size=3)
        )
        layout["body"].split_row(
            Layout(name="left_pane", ratio=1),
            Layout(name="right_pane", ratio=1)
        )
        return layout

    def update_state(self, category: str, message: str):
        if category == "thought":
            self.thought_buffer += f"• {message}\n"
        else:
            self.log_buffer += f"[{category.upper()}] {message}\n"
        self._refresh_renderings()

    def _refresh_renderings(self):
        self.layout["header"].update(
            Panel(Text(f"👁️ GAZE RUNTIME CONTROL CENTRE  //  TASK: {self.objective}", style="bold white on blue", justify="center"), border_style="blue")
        )
        self.layout["left_pane"].update(
            Panel(Text(self.thought_buffer, style="italic yellow"), title="Agent Cognitive Processing Stream", border_style="yellow")
        )
        self.layout["right_pane"].update(
            Panel(Text(self.log_buffer, style="green"), title="System Execution Logs & Tool Outputs", border_style="green")
        )
        self.layout["footer"].update(
            Panel(Text("Status: Autonomous Mode Enabled  │  Monitoring Workspace Realtime  │  Press Ctrl+C to Force Terminate", justify="center", style="bold white on black"), border_style="white")
        )
