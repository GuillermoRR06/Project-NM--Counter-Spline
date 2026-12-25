from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QListWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QMessageBox, QSizePolicy)
from PySide6.QtCore import Qt
from interface.graph_widget import GraphWidget
from interface.interpolation_screen import InterpolationScreen
from interface.attack_screen import AttackScreen
from interface.move_screen import MoveScreen
from logic.interpolation import build_trajectory
from logic.game_state import GameState, REGIONS


# Pantalla Principal
class GameScreen(QWidget):

    def __init__(self):
        super().__init__()
        self.state = GameState()
        self.data_visible = False
        self.create_interface()
        self.new_game()

    def create_interface(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        # Parte superior
        top_layout = QHBoxLayout()
        self.reveal_button = self.create_button("REVELAR DATOS", self.reveal_data)
        new_button = self.create_button("NUEVA PARTIDA", self.new_game)
        self.turn_label = QLabel()
        self.turn_label.setObjectName("turnLabel")
        top_layout.addWidget(self.reveal_button)
        top_layout.addStretch()
        top_layout.addWidget(self.turn_label)
        top_layout.addStretch()
        top_layout.addWidget(new_button)
        main_layout.addLayout(top_layout)

        # Parte central
        center_layout = QGridLayout()
        center_layout.setSpacing(12)

        data_panel = self.create_panel("DATOS")
        data_panel.setMinimumWidth(190)
        self.data_label = QLabel()
        self.data_label.setObjectName("dataLabel")
        self.data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        data_panel.layout().addWidget(self.data_label)

        graph_panel = self.create_panel("MAPEO DE FUNCIONES")
        graph_panel.setMinimumHeight(340)
        self.graph = GraphWidget()
        self.graph.setMinimumHeight(280)
        self.graph.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        graph_panel.layout().addWidget(self.graph)

        action_panel = self.create_panel("ACCIÓN DEL TURNO")
        action_panel.setMinimumWidth(190)
        self.attack_button = self.create_button("DISPARAR", self.attack)
        self.move_button = self.create_button("MOVERSE", self.move)
        action_panel.layout().addWidget(self.attack_button)
        action_panel.layout().addWidget(self.move_button)

        for column, (panel, stretch) in enumerate(
                ((data_panel, 1), (graph_panel, 3), (action_panel, 1))):
            center_layout.addWidget(panel, 0, column)
            center_layout.setColumnStretch(column, stretch)
        main_layout.addLayout(center_layout, stretch=3)

        # Parte inferior
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(12)

        history_panel = self.create_panel("MIS FUNCIONES Y DISPAROS")
        history_panel.setMinimumSize(300, 160)
        self.history_list = QListWidget()
        self.history_list.currentRowChanged.connect(self.show_selected_function)
        history_panel.layout().addWidget(self.history_list)

        health_panel = self.create_panel("VIDA")
        self.health_label = QLabel()
        self.health_label.setObjectName("playersLabel")
        self.health_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        health_panel.layout().addWidget(self.health_label)

        interpolation_panel = self.create_panel("INTERPOLACION")
        self.interpolate_button = self.create_button(
            "INTERPOLAR", self.interpolate)
        interpolation_panel.layout().addWidget(self.interpolate_button)

        bottom_layout.addWidget(history_panel, stretch=2)
        bottom_layout.addWidget(health_panel, stretch=1)
        bottom_layout.addWidget(interpolation_panel, stretch=1)
        main_layout.addLayout(bottom_layout, stretch=1)

    # Funciones auxiliares
    def create_button(self, text, action):
        button = QPushButton(text)
        button.clicked.connect(action)
        return button

    def create_panel(self, title):
        panel = QFrame()
        panel.setObjectName("gamePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        title_label = QLabel(title)
        title_label.setObjectName("panelTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        return panel

    def set_actions_enabled(self, enabled):
        for button in (self.reveal_button, self.attack_button,
                       self.move_button, self.interpolate_button):
            button.setEnabled(enabled)

    def update_displays(self):
        self.turn_label.setText(f"TURNO: JUGADOR {self.state.current}")
        self.health_label.setText("\n".join(
            f"Jugador {p}: {hp}" for p, hp in self.state.health.items()))

    def new_game(self):
        self.state = GameState()
        self.hide_data()
        self.set_actions_enabled(True)
        self.update_displays()

    # Información privada del jugador actual
    def hide_data(self):
        self.data_visible = False
        self.data_label.setText("Datos ocultos.\nPresiona Revelar datos.")
        self.reveal_button.setText("REVELAR DATOS")
        self.history_list.clear()
        self.graph.plot_trajectory()

    def reveal_data(self):
        if self.data_visible:
            self.hide_data()
            return
        self.data_visible = True
        player = self.state.current
        x, y = self.state.positions[player]
        self.data_label.setText(f"JUGADOR {player}\n\nX: {x}\nY: {y}")
        self.reveal_button.setText("OCULTAR DATOS")
        self.graph.plot_trajectory([(x, y)])
        self.refresh_history()

    def refresh_history(self):
        self.history_list.clear()
        for n, shot in enumerate(self.state.histories[self.state.current], 1):
            text = f"{n}. {shot['method']} ({len(shot['points'])} puntos)"
            if shot.get("fired"):
                text += " - disparada"
            if not self.state.is_usable(shot):
                text += " - posición anterior"
            self.history_list.addItem(text)
        self.history_list.setCurrentRow(self.history_list.count() - 1)

    def show_selected_function(self, row):
        if row < 0 or not self.data_visible:
            return
        shot = self.state.histories[self.state.current][row]
        xs, ys = build_trajectory(*zip(*shot["points"]), shot["method"])
        self.graph.plot_trajectory(shot["points"], xs, ys)

    # Acciones
    def interpolate(self):
        position = self.state.positions[self.state.current]
        dialog = InterpolationScreen(position, self)
        if not dialog.exec():
            return
        self.state.histories[self.state.current].append(dialog.result_data)
        if self.data_visible:
            self.refresh_history()

    def attack(self):
        self.hide_data()
        target = self.state.positions[self.state.rival]
        dialog = AttackScreen(self.state.usable_functions(), target, self)
        if not dialog.exec():
            return
        if dialog.hit:
            self.state.apply_hit()
        self.finish_turn()

    def move(self):
        self.hide_data()
        player = self.state.current
        dialog = MoveScreen(
            self.state.positions[player], REGIONS[player], self)
        if dialog.exec():
            self.state.positions[player] = dialog.new_position()
            self.finish_turn()

    def finish_turn(self):
        self.update_displays()
        if self.state.winner:
            self.turn_label.setText(f"GANA EL JUGADOR {self.state.winner}")
            self.set_actions_enabled(False)
            return
        self.state.end_turn()
        self.update_displays()
        QMessageBox.information(
            self, "Cambio de turno",
            f"Turno del jugador {self.state.current}. Pásenle el equipo.")