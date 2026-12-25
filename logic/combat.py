"""Reglas del disparo"""
import numpy as np
from logic.interpolation import build_trajectory

HIT_RADIUS = 0.3

def simulate_shot(points, method, target, limit):
    """Devuelve (xs, ys, impacto, distancia mínima al objetivo)."""
    xs, ys = build_trajectory(*zip(*points), method)

    # El proyectil sale siempre desde el jugador (primer punto)
    if points[0][0] > points[1][0]:
        xs, ys = xs[::-1], ys[::-1]

    # El proyectil se destruye al salir del campo
    outside = np.nonzero(np.abs(ys) > limit)[0]
    if outside.size:
        xs, ys = xs[:outside[0] + 1], ys[:outside[0] + 1]

    # Distancia del objetivo a cada segmento de la trayectoria
    path = np.column_stack((xs, ys))
    start, step = path[:-1], np.diff(path, axis=0)
    t = ((target - start) * step).sum(axis=1) / (step ** 2).sum(axis=1)
    closest = start + np.clip(t, 0, 1)[:, None] * step
    distances = np.linalg.norm(closest - target, axis=1)

    hits = np.nonzero(distances <= HIT_RADIUS)[0]
    if hits.size:
        end = hits[0] + 2
        return xs[:end], ys[:end], True, distances[hits[0]]
    return xs, ys, False, distances.min()