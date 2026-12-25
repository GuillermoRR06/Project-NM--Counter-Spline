from matplotlib.patches import Rectangle
from PySide6.QtWidgets import (
    QDialog, QLabel, QPushButton, QDoubleSpinBox,
    QFormLayout, QHBoxLayout, QVBoxLayout)
from interface.graph_widget import GraphWidget


class MoveScreen(QDialog):

    def __init__(self, position, region, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Moverse")
        self.resize(900, 560)
        self.position = position
        self.region = region

        x_min, x_max, y_min, y_max = region
        self.x_input = self.create_input(x_min, x_max, position[0])
        self.y_input = self.create_input(y_min, y_max, position[1])
        form = QFormLayout()
        form.addRow("X", self.x_input)
        form.addRow("Y", self.y_input)

        help_label = QLabel(
            "Verde: dónde estás. Blanco: destino.\n"
            "La zona sombreada es tu región.")
        help_label.setWordWrap(True)

        self.confirm_button = QPushButton("MOVERSE")
        self.confirm_button.clicked.connect(self.accept)
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)

        controls = QVBoxLayout()
        controls.addLayout(form)
        controls.addWidget(help_label)
        controls.addStretch()
        controls.addWidget(self.confirm_button)
        controls.addWidget(cancel_button)

        self.graph = GraphWidget()
        layout = QHBoxLayout(self)
        layout.addLayout(controls, stretch=1)
        layout.addWidget(self.graph, stretch=3)

        self.x_input.valueChanged.connect(self.preview)
        self.y_input.valueChanged.connect(self.preview)
        self.preview()

    def create_input(self, low, high, value):
        box = QDoubleSpinBox()
        box.setRange(low, high)
        box.setDecimals(1)
        box.setSingleStep(0.5)
        box.setValue(value)
        return box

    def new_position(self):
        return (round(self.x_input.value(), 1), round(self.y_input.value(), 1))

    def preview(self):
        new = self.new_position()
        self.graph.plot_trajectory([self.position, new])
        x_min, x_max, y_min, y_max = self.region
        self.graph.ax.add_patch(Rectangle(
            (x_min, y_min), x_max - x_min, y_max - y_min,
            color="#00E6A0", alpha=0.12))
        self.graph.draw_idle()
        self.confirm_button.setEnabled(new != self.position)