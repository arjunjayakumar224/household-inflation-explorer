# Household Inflation Explorer: PyQt app
# Run from the EPPS Project folder:  python app.py

import sys
import webbrowser
from pathlib import Path
import matplotlib
matplotlib.use("Agg")                     # charts are drawn into the app, not separate windows
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
import pandas as pd
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                             QFormLayout, QComboBox, QPushButton, QLabel, QTabWidget,
                             QCheckBox, QDoubleSpinBox, QGroupBox, QFileDialog, QMessageBox)
from PyQt6.QtCore import QUrl

# The interactive map needs PyQt6-WebEngine. If it isn't installed, the app falls back to the tile map.
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWebEngineCore import QWebEngineSettings
except ImportError:
    QWebEngineView = None

import analysis as a
import charts
import maps


class ChartCanvas(FigureCanvasQTAgg):
    """Chart area that re-fits its labels whenever the window is resized."""
    def resizeEvent(self, event):
        super().resizeEvent(event)
        try:
            self.figure.tight_layout()
        except Exception:
            pass
        self.draw_idle()


class InflationApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Household Inflation Explorer")
        self.resize(1250, 760)

        # ----- Inputs (left side) -----
        self.group = QComboBox()
        self.group.addItems(a.INCOME_GROUPS)
        self.group.setCurrentText("Lowest 20%")
        self.region = QComboBox()
        self.region.addItems(a.REGIONS)
        self.start = QComboBox()
        self.start.addItems([str(y) for y in range(2016, a.latest_month().year + 1)])
        self.start.setCurrentText("2019")

        form = QFormLayout()
        form.addRow("Income group", self.group)
        form.addRow("Region", self.region)
        form.addRow("Start year", self.start)

        # Optional: the user's own monthly budget
        self.use_budget = QCheckBox("Use my own monthly budget")
        self.budget = {}
        budget_form = QFormLayout()
        for cat in a.CATEGORIES:
            box = QDoubleSpinBox()
            box.setRange(0, 100000)
            box.setDecimals(0)
            box.setSingleStep(50)
            box.setPrefix("$")
            self.budget[cat] = box
            budget_form.addRow(cat, box)
        budget_box = QGroupBox("Monthly spending")
        budget_box.setLayout(budget_form)

        update_btn = QPushButton("Update")
        csv_btn = QPushButton("Export results (CSV)")
        png_btn = QPushButton("Save current chart (PNG)")
        map_btn = QPushButton("Open map in browser")
        update_btn.clicked.connect(self.refresh)
        csv_btn.clicked.connect(self.export_csv)
        png_btn.clicked.connect(self.save_png)
        map_btn.clicked.connect(self.open_map)

        left = QVBoxLayout()
        left.addLayout(form)
        left.addWidget(self.use_budget)
        left.addWidget(budget_box)
        left.addWidget(update_btn)
        left.addWidget(csv_btn)
        left.addWidget(png_btn)
        left.addWidget(map_btn)
        left.addStretch()
        left_panel = QWidget()
        left_panel.setLayout(left)
        left_panel.setFixedWidth(310)

        # ----- Results (right side) -----
        self.summary = QLabel()
        self.summary.setStyleSheet("font-size: 15px; padding: 6px;")
        self.summary.setWordWrap(True)
        self.tabs = QTabWidget()
        right = QVBoxLayout()
        right.addWidget(self.summary)
        right.addWidget(self.tabs)

        main = QHBoxLayout()
        main.addWidget(left_panel)
        main.addLayout(right)
        central = QWidget()
        central.setLayout(main)
        self.setCentralWidget(central)

        self.figs = []
        self.refresh()

    def custom_weights(self):
        """The user's budget as a dict, or None if the box is unchecked."""
        if not self.use_budget.isChecked():
            return None
        w = {cat: box.value() for cat, box in self.budget.items()}
        if sum(w.values()) == 0:
            QMessageBox.warning(self, "Budget", "Enter at least one spending amount.")
            return None
        return w

    def selections(self):
        return (self.group.currentText(), self.region.currentText(),
                f"{self.start.currentText()}-01-01", self.custom_weights())

    def refresh(self):
        g, r, start, cw = self.selections()
        label = "Your budget" if cw else g

        hh = a.household_inflation(g, r, cw)
        base = a.household_inflation("All households", r)
        off = a.official_inflation(r)
        end = a.latest_month(r)
        self.summary.setText(
            f"<b>{label}, {r}, {end:%b %Y}</b><br>"
            f"Household rate: <b>{hh.get(end):.2f}%</b> &nbsp;|&nbsp; "
            f"All households: {base.get(end):.2f}% &nbsp;|&nbsp; "
            f"Official CPI: {off.get(end):.2f}% &nbsp;|&nbsp; "
            f"Gap vs. all households: <b>{round(hh.get(end) - base.get(end), 2) + 0.0:+.2f} points</b>")

        for _, fig in self.figs:
            plt.close(fig)
        self.figs = [
            ("Over time", charts.line_chart(g, r, start=start, custom_weights=cw)),
            ("Categories", charts.contribution_chart(g, r, custom_weights=cw)),
            ("By region", charts.regional_gap_chart(since=start)),
        ]
        if QWebEngineView is None:
            # Fallback: static tile map if the web viewer isn't installed
            self.figs.append(("Map", maps.region_map(g, since=start)))

        current = self.tabs.currentIndex()
        self.tabs.clear()
        for name, fig in self.figs:
            self.tabs.addTab(ChartCanvas(fig), name)

        if QWebEngineView is not None:
            # Interactive map shown inside the app
            out = self.write_map(g, start)
            view = QWebEngineView()
            # let the local map file download the state outlines from the internet
            view.settings().setAttribute(
                QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            view.load(QUrl.fromLocalFile(str(out)))
            self.tabs.addTab(view, "Map")
        self.tabs.setCurrentIndex(max(current, 0))

    def export_csv(self):
        g, r, start, cw = self.selections()
        df = pd.DataFrame({
            "household": a.household_inflation(g, r, cw),
            "all_households": a.household_inflation("All households", r),
            "official_cpi": a.official_inflation(r),
        }).loc[start:].dropna(how="all")
        df["gap_vs_all_households"] = df["household"] - df["all_households"]
        path, _ = QFileDialog.getSaveFileName(self, "Save results", "inflation_results.csv",
                                              "CSV files (*.csv)")
        if path:
            df.round(3).to_csv(path, index_label="date")

    def save_png(self):
        i = self.tabs.currentIndex()
        if i >= len(self.figs):
            QMessageBox.information(self, "Save map",
                                    "Use the camera icon at the top right of the map to save it as an image.")
            return
        name, fig = self.figs[i]
        path, _ = QFileDialog.getSaveFileName(self, "Save chart", f"{name}.png", "PNG images (*.png)")
        if path:
            fig.savefig(path, dpi=200)

    def write_map(self, g, start):
        """Save the interactive map as a web page and return its path."""
        out = Path(__file__).parent / "figures" / "interactive_map.html"
        out.parent.mkdir(exist_ok=True)
        maps.interactive_map(g, since=start).write_html(out, default_height="100%", default_width="100%")
        return out

    def open_map(self):
        """Open the interactive map in the web browser (bigger view)."""
        g, r, start, cw = self.selections()
        webbrowser.open(self.write_map(g, start).as_uri())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InflationApp()
    window.show()
    sys.exit(app.exec())
