import sys
import asyncio
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import QThread, pyqtSignal, pyqtSlot
from gaze.utils.config import ConfigLoader
from gaze.core.state import AutonomousExecutionEngine

class AutonomousAgentWorker(QThread):
    log_signal = pyqtSignal(str, str)
    finished_signal = pyqtSignal()

    def __init__(self, objective: str, repo_slug: str):
        super().__init__()
        self.objective = objective
        self.repo_slug = repo_slug if repo_slug.strip() else None

    def run(self):
        def forward_logs(cat: str, msg: str):
            self.log_signal.emit(cat, msg)

        config = ConfigLoader.load()
        if not config.api_key:
            self.log_signal.emit("engine", "Critical Error: GAZE_API_KEY environment configuration parameter missing.")
            self.finished_signal.emit()
            return

        engine = AutonomousExecutionEngine(config, forward_logs)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(engine.execute_mission(self.objective, self.repo_slug))
        self.finished_signal.emit()

class GazeDesktopApplication(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Project Gaze - Autonomous Workspace Management Panel")
        self.resize(1200, 800)
        self._build_ui_components()
        self.worker = None

    def _build_ui_components(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Upper Control Configuration Strip
        input_panel = QHBoxLayout()
        self.obj_input = QLineEdit()
        self.obj_input.setPlaceholderText("Define autonomous engineering target statement... (e.g., 'Fix the failing test inside tests/test_core.py')")
        
        self.repo_input = QLineEdit()
        self.repo_input.setPlaceholderText("GitHub Repo Slug (owner/repo) [Optional]")
        self.repo_input.setFixedWidth(250)

        self.run_btn = QPushButton("Launch Core Agent")
        self.run_btn.clicked.connect(self._launch_agent_session)

        input_panel.addWidget(self.obj_input)
        input_panel.addWidget(self.repo_input)
        input_panel.addWidget(self.run_btn)
        main_layout.addLayout(input_panel)

        # Main Data Split Windows Presentation Views Layout
        display_split = QHBoxLayout()
        
        left_box = QVBoxLayout()
        left_box.addWidget(QLabel("Agent AI Reasoning & Introspection Matrix Stream"))
        self.thought_area = QTextEdit()
        self.thought_area.setReadOnly(True)
        self.thought_area.setStyleSheet("background-color: #1c1c1c; color: #ffcb6b; font-family: Menlo, Monaco, monospace;")
        left_box.addWidget(self.thought_area)

        right_box = QVBoxLayout()
        right_box.addWidget(QLabel("Terminal Tool Call Execution Interceptors & Subprocess Outputs"))
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setStyleSheet("background-color: #0f0f0f; color: #c3e88d; font-family: Menlo, Monaco, monospace;")
        right_box.addWidget(self.log_area)

        display_split.addLayout(left_box, stretch=1)
        display_split.addLayout(right_box, stretch=1)
        main_layout.addLayout(display_split)

    @pyqtSlot(str, str)
    def append_incoming_log_event(self, category: str, message: str):
        formatted = f"[{category.upper()}] {message}\n"
        if category == "thought":
            self.thought_area.append(formatted)
        else:
            self.log_area.append(formatted)

    @pyqtSlot()
    def handle_session_completion(self):
        self.log_area.append("\n[GAZE CORE LOG]: Operational loop finalized. Thread exited successfully.\n")
        self.run_btn.setEnabled(True)
        self.obj_input.setReadOnly(False)
        self.repo_input.setReadOnly(False)

    def _launch_agent_session(self):
        goal = self.obj_input.text().strip()
        slug = self.repo_input.text().strip()
        if not goal:
            return

        self.run_btn.setEnabled(False)
        self.obj_input.setReadOnly(True)
        self.repo_input.setReadOnly(True)
        self.thought_area.clear()
        self.log_area.clear()

        self.worker = AutonomousAgentWorker(goal, slug)
        self.worker.log_signal.connect(self.append_incoming_log_event)
        self.worker.finished_signal.connect(self.handle_session_completion)
        self.worker.start()

def main():
    app = QApplication(sys.argv)
    window = GazeDesktopApplication()
    window.show()
    sys.argv = [sys.argv[0]]
    sys.exit(app.exec())
