import sys
from io import BytesIO

import requests
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ChartCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(5, 3))
        super().__init__(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.setParent(parent)

    def plot_distribution(self, distribution):
        self.ax.clear()
        labels = list(distribution.keys())
        values = list(distribution.values())
        self.ax.bar(labels, values, color="#5B8DEF")
        self.ax.set_title("Equipment Type Distribution")
        self.ax.set_ylabel("Count")
        self.ax.tick_params(axis="x", rotation=30)
        self.figure.tight_layout()
        self.draw()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Parameter Visualizer")
        self.resize(1100, 700)

        self.base_url_input = QLineEdit("http://127.0.0.1:8000")
        self.token_input = QLineEdit()
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.status_label = QLabel("Ready.")

        self.history_list = QListWidget()
        self.history_list.clicked.connect(self.on_history_clicked)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Type", "Flowrate", "Pressure", "Temperature"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)

        self.summary_total = QLabel("0")
        self.summary_flow = QLabel("0")
        self.summary_pressure = QLabel("0")
        self.summary_temp = QLabel("0")

        self.chart = ChartCanvas(self)

        upload_button = QPushButton("Upload CSV")
        upload_button.clicked.connect(self.upload_csv)

        token_button = QPushButton("Get Token")
        token_button.clicked.connect(self.get_token)

        self.report_button = QPushButton("Download PDF Report")
        self.report_button.clicked.connect(self.download_report)
        self.report_button.setEnabled(False)

        auth_layout = QFormLayout()
        auth_layout.addRow("API Base URL", self.base_url_input)
        auth_layout.addRow("API Token", self.token_input)
        auth_layout.addRow("Username", self.username_input)
        auth_layout.addRow("Password", self.password_input)
        auth_layout.addRow(token_button)

        upload_layout = QHBoxLayout()
        upload_layout.addWidget(upload_button)
        upload_layout.addWidget(self.report_button)

        summary_layout = QFormLayout()
        summary_layout.addRow("Total Equipment", self.summary_total)
        summary_layout.addRow("Avg Flowrate", self.summary_flow)
        summary_layout.addRow("Avg Pressure", self.summary_pressure)
        summary_layout.addRow("Avg Temperature", self.summary_temp)

        left_layout = QVBoxLayout()
        left_layout.addLayout(auth_layout)
        left_layout.addLayout(upload_layout)
        left_layout.addWidget(QLabel("Recent Datasets"))
        left_layout.addWidget(self.history_list)
        left_layout.addWidget(QLabel("Summary"))
        left_layout.addLayout(summary_layout)
        left_layout.addWidget(self.status_label)

        left_widget = QWidget()
        left_widget.setLayout(left_layout)

        right_layout = QVBoxLayout()
        right_layout.addWidget(self.chart)
        right_layout.addWidget(self.table)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(1, 2)

        container = QWidget()
        container_layout = QVBoxLayout()
        container_layout.addWidget(splitter)
        container.setLayout(container_layout)
        self.setCentralWidget(container)

        self.current_dataset_id = None

    def api_headers(self):
        token = self.token_input.text().strip()
        if not token:
            return {}
        return {"Authorization": f"Token {token}"}

    def set_status(self, message):
        self.status_label.setText(message)

    def get_token(self):
        base_url = self.base_url_input.text().rstrip("/")
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            self.set_status("Enter username and password to obtain a token.")
            return
        try:
            response = requests.post(
                f"{base_url}/api/token/",
                data={"username": username, "password": password},
                timeout=10,
            )
            response.raise_for_status()
            token = response.json().get("token", "")
            self.token_input.setText(token)
            self.set_status("Token updated.")
            self.load_history()
            self.load_latest()
        except Exception as exc:
            self.set_status(f"Token request failed: {exc}")

    def upload_csv(self):
        base_url = self.base_url_input.text().rstrip("/")
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)"
        )
        if not file_path:
            return
        try:
            with open(file_path, "rb") as handle:
                files = {"file": handle}
                response = requests.post(
                    f"{base_url}/api/upload/",
                    headers=self.api_headers(),
                    files=files,
                    timeout=30,
                )
            response.raise_for_status()
            data = response.json()
            self.apply_summary(data)
            self.load_equipment(data["id"])
            self.load_history()
            self.set_status("Upload complete.")
        except Exception as exc:
            self.set_status(f"Upload failed: {exc}")

    def load_latest(self):
        base_url = self.base_url_input.text().rstrip("/")
        try:
            response = requests.get(
                f"{base_url}/api/summary/latest/",
                headers=self.api_headers(),
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            self.apply_summary(data)
            self.load_equipment(data["id"])
        except Exception as exc:
            self.set_status(f"Latest summary failed: {exc}")

    def load_history(self):
        base_url = self.base_url_input.text().rstrip("/")
        try:
            response = requests.get(
                f"{base_url}/api/summary/history/",
                headers=self.api_headers(),
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            self.history_list.clear()
            for item in data:
                self.history_list.addItem(f"{item['id']} | {item['original_name']}")
            self.history_list.setProperty("history_data", data)
        except Exception as exc:
            self.set_status(f"History failed: {exc}")

    def on_history_clicked(self):
        data = self.history_list.property("history_data") or []
        row = self.history_list.currentRow()
        if row < 0 or row >= len(data):
            return
        item = data[row]
        self.apply_summary(item)
        self.load_equipment(item["id"])

    def apply_summary(self, summary_payload):
        summary = summary_payload.get("summary", {})
        averages = summary.get("averages", {})
        self.current_dataset_id = summary_payload.get("id")
        self.summary_total.setText(str(summary.get("total_count", 0)))
        self.summary_flow.setText(f"{averages.get('flowrate', 0):.2f}")
        self.summary_pressure.setText(f"{averages.get('pressure', 0):.2f}")
        self.summary_temp.setText(f"{averages.get('temperature', 0):.2f}")
        self.chart.plot_distribution(summary.get("type_distribution", {}))
        self.report_button.setEnabled(self.current_dataset_id is not None)

    def load_equipment(self, dataset_id):
        base_url = self.base_url_input.text().rstrip("/")
        try:
            response = requests.get(
                f"{base_url}/api/equipment/{dataset_id}/",
                headers=self.api_headers(),
                timeout=10,
            )
            response.raise_for_status()
            rows = response.json()
            self.table.setRowCount(len(rows))
            for row_idx, item in enumerate(rows):
                self.table.setItem(row_idx, 0, QTableWidgetItem(item["name"]))
                self.table.setItem(row_idx, 1, QTableWidgetItem(item["equipment_type"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(str(item["flowrate"])))
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(item["pressure"])))
                self.table.setItem(row_idx, 4, QTableWidgetItem(str(item["temperature"])))
        except Exception as exc:
            self.set_status(f"Equipment load failed: {exc}")

    def download_report(self):
        if not self.current_dataset_id:
            return
        base_url = self.base_url_input.text().rstrip("/")
        try:
            response = requests.get(
                f"{base_url}/api/report/{self.current_dataset_id}/",
                headers=self.api_headers(),
                timeout=10,
            )
            response.raise_for_status()
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"equipment_report_{self.current_dataset_id}.pdf",
                "PDF Files (*.pdf)",
            )
            if not file_path:
                return
            with open(file_path, "wb") as handle:
                handle.write(response.content)
            self.set_status("Report saved.")
        except Exception as exc:
            self.set_status(f"Report download failed: {exc}")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
