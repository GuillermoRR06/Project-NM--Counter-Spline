from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

# El campo de juego va de -LIMIT a LIMIT en ambos ejes
LIMIT = 10


class GraphWidget(FigureCanvasQTAgg):

    def __init__(self):
        self.figure = Figure(figsize=(6, 4))
        super().__init__(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.plot_trajectory()

    def plot_trajectory(self, points=(), xs=None, ys=None):
        """Dibuja los puntos (el primero es el origen) y la curva."""
        self.figure.patch.set_facecolor("#151F32")
        self.ax.clear()
        self.ax.set_facecolor("#0B1120")

        if xs is not None:
            self.ax.plot(xs, ys, color="#00D9FF", linewidth=2)

        if points:
            px, py = zip(*points)
            self.ax.scatter(px[1:], py[1:], color="#EAF2FF", zorder=3)
            self.ax.scatter(px[0], py[0], color="#00E6A0", s=90, zorder=4)

        self.ax.set_xlim(-LIMIT, LIMIT)
        self.ax.set_ylim(-LIMIT, LIMIT)
        self.ax.axhline(0, color="#52647D", linewidth=0.8)
        self.ax.axvline(0, color="#52647D", linewidth=0.8)
        self.ax.grid(True, color="#293B55", linestyle="--", alpha=0.7)
        self.ax.tick_params(colors="#91A4BD")

        for spine in self.ax.spines.values():
            spine.set_color("#293B55")

        self.figure.tight_layout()
        self.draw_idle()