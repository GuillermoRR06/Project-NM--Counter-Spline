from PySide6.QtWidgets import (
    QDialog, QLabel, QPushButton, QListWidget, QComboBox,
    QDoubleSpinBox, QFormLayout, QHBoxLayout, QVBoxLayout)
from interface.graph_widget import GraphWidget, LIMIT
from logic.interpolation import build_trajectory, METHODS


class InterpolationScreen(QDialog):

    def __init__(self, origin, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Interpolación")
        self.resize(900, 560)

        # El primer punto es la posición del jugador y no se puede quitar
        self.points = [origin]
        self.result_data = None

        self.x_input = self.create_input()
        self.y_input = self.create_input()
        form = QFormLayout()
        form.addRow("X", self.x_input)
        form.addRow("Y", self.y_input)

        add_button = QPushButton("Agregar punto")
        add_button.clicked.connect(self.add_point)
        remove_button = QPushButton("Quitar punto")
        remove_button.clicked.connect(self.remove_point)

        self.points_list = QListWidget()
        self.method_box = QComboBox()
        self.method_box.addItems(list(METHODS))
        self.method_box.currentTextChanged.connect(self.update_preview)

        self.message = QLabel()
        self.message.setWordWrap(True)

        self.save_button = QPushButton("Guardar función")
        self.save_button.clicked.connect(self.save)
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)

        controls = QVBoxLayout()
        controls.addLayout(form)
        for widget in (add_button, self.points_list, remove_button,
                       self.method_box, self.message,
                       self.save_button, cancel_button):
            controls.addWidget(widget)

        self.graph = GraphWidget()
        layout = QHBoxLayout(self)
        layout.addLayout(controls, stretch=1)
        layout.addWidget(self.graph, stretch=3)

        self.update_preview()

    def create_input(self):
        box = QDoubleSpinBox()
        box.setRange(-LIMIT, LIMIT)
        box.setDecimals(2)
        box.setSingleStep(0.5)
        return box

    def add_point(self):
        x, y = self.x_input.value(), self.y_input.value()
        origin_x = self.points[0][0]
        if any(x == px for px, _ in self.points):
            self.message.setText("Ya hay un punto con esa X.")
            return
        # La trayectoria debe salir del jugador hacia un solo lado
        if len(self.points) > 1:
            if (x - origin_x) * (self.points[1][0] - origin_x) < 0:
                self.message.setText(
                    "Todos los puntos deben estar al mismo lado de tu posición.")
                return
        self.points.append((x, y))
        self.message.clear()
        self.update_preview()

    def remove_point(self):
        row = self.points_list.currentRow()
        if row <= 0:
            self.message.setText("Selecciona un punto que no sea tu posición.")
            return
        self.points.pop(row)
        self.message.clear()
        self.update_preview()

    def update_preview(self):
        self.points_list.clear()
        for i, (x, y) in enumerate(self.points):
            name = "Tu posición" if i == 0 else f"Punto {i}"
            self.points_list.addItem(f"{name}: ({x:g}, {y:g})")

        ready = len(self.points) >= 2
        self.save_button.setEnabled(ready)
        if ready:
            xs, ys = build_trajectory(
                *zip(*self.points), self.method_box.currentText())
            self.graph.plot_trajectory(self.points, xs, ys)
        else:
            self.graph.plot_trajectory(self.points)

    def save(self):
        self.result_data = {
            "method": self.method_box.currentText(),
            "points": list(self.points),
        }
        self.accept()