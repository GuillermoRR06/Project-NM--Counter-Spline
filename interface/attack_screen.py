from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QDialog, QLabel, QPushButton, QListWidget, QHBoxLayout, QVBoxLayout)
from interface.graph_widget import GraphWidget, LIMIT
from logic.combat import simulate_shot
from logic.interpolation import build_trajectory

class AttackScreen(QDialog):

    def __init__(self, shots, target, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ataque")
        self.resize(900, 560)

        self.shots = shots
        self.target = target
        self.hit = False
        self.fired = False

        self.shot_list = QListWidget()
        for n, shot in enumerate(shots, 1):
            self.shot_list.addItem(
                f"{n}. {shot['method']} ({len(shot['points'])} puntos)")

        self.message = QLabel(
            "Elige una función y dispara." if shots
            else "Primero guarda una función con Interpolar.")
        self.message.setWordWrap(True)

        self.fire_button = QPushButton("DISPARAR")
        self.fire_button.setEnabled(False)
        self.fire_button.clicked.connect(self.fire)
        self.close_button = QPushButton("Cancelar")
        self.close_button.clicked.connect(self.reject)

        controls = QVBoxLayout()
        for widget in (self.shot_list, self.message,
                       self.fire_button, self.close_button):
            controls.addWidget(widget)

        self.graph = GraphWidget()
        layout = QHBoxLayout(self)
        layout.addLayout(controls, stretch=1)
        layout.addWidget(self.graph, stretch=3)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)

        self.shot_list.currentRowChanged.connect(self.preview)
        if shots:
            self.shot_list.setCurrentRow(len(shots) - 1)

    def preview(self, row):
        shot = self.shots[row]
        xs, ys = build_trajectory(*zip(*shot["points"]), shot["method"])
        self.graph.plot_trajectory(shot["points"], xs, ys)
        self.fire_button.setEnabled(True)

    def fire(self):
        shot = self.shots[self.shot_list.currentRow()]
        shot["fired"] = True
        self.origin = shot["points"][0]
        self.xs, self.ys, self.hit, self.distance = simulate_shot(
            shot["points"], shot["method"], self.target, LIMIT)
        self.fired = True
        self.frame = 0
        for widget in (self.shot_list, self.fire_button, self.close_button):
            widget.setEnabled(False)
        self.timer.start(30)

    def advance(self):
        self.frame += 8
        self.graph.plot_trajectory(
            [self.origin], self.xs[:self.frame], self.ys[:self.frame])
        if self.frame >= len(self.xs):
            self.timer.stop()
            self.show_result()

    def show_result(self):
        if self.hit:
            self.message.setText("¡Impacto! El rival perdió vida.")
        else:
            self.message.setText(
                f"Fallaste. El proyectil pasó a {self.distance:.2f} "
                "unidades del rival.")
        self.close_button.setText("Terminar turno")
        self.close_button.setEnabled(True)

    def reject(self):
        # Después de disparar, cerrar la ventana no devuelve el turno
        if self.fired:
            self.timer.stop()
            self.accept()
        else:
            super().reject()