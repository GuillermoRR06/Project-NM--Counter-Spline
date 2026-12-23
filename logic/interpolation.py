"""
Métodos de interpolación del juego.
Solo usa NumPy: no depende de la interfaz y se puede probar por separado.
"""
import numpy as np


def prepare_nodes(x_nodes, y_nodes):
    """Valida los puntos y los devuelve ordenados según x."""
    x = np.asarray(x_nodes, dtype=float)
    y = np.asarray(y_nodes, dtype=float)
    if x.ndim != 1 or x.shape != y.shape or x.size < 2:
        raise ValueError("Se necesitan al menos 2 puntos (x, y).")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Las coordenadas deben ser números finitos.")
    order = np.argsort(x)
    x, y = x[order], y[order]
    if np.any(np.diff(x) == 0):
        raise ValueError("No puede haber dos puntos con la misma x.")
    return x, y


def newton(x_nodes, y_nodes, x_eval):
    """Polinomio de interpolación en la forma de Newton."""
    x, y = prepare_nodes(x_nodes, y_nodes)

    # Diferencias divididas, calculadas sobre un solo arreglo
    coef = y.copy()
    for k in range(1, x.size):
        coef[k:] = (coef[k:] - coef[k - 1:-1]) / (x[k:] - x[:-k])

    # Evaluación por multiplicación anidada
    x_eval = np.asarray(x_eval, dtype=float)
    result = np.full_like(x_eval, coef[-1])
    for k in range(x.size - 2, -1, -1):
        result = result * (x_eval - x[k]) + coef[k]
    return result


def solve_tridiagonal(sub, diag, sup, rhs):
    """Eliminación de Gauss para sistemas tridiagonales."""
    diag, rhs = diag.copy(), rhs.copy()
    n = diag.size
    for i in range(1, n):
        m = sub[i - 1] / diag[i - 1]
        diag[i] -= m * sup[i - 1]
        rhs[i] -= m * rhs[i - 1]
    sol = np.empty(n)
    sol[-1] = rhs[-1] / diag[-1]
    for i in range(n - 2, -1, -1):
        sol[i] = (rhs[i] - sup[i] * sol[i + 1]) / diag[i]
    return sol


def natural_spline(x_nodes, y_nodes, x_eval):
    """Spline cúbico natural: S''(x0) = S''(xn) = 0."""
    x, y = prepare_nodes(x_nodes, y_nodes)
    h = np.diff(x)
    slopes = np.diff(y) / h

    # t[i] = S''(x[i]); en los extremos vale 0
    t = np.zeros(x.size)
    if x.size > 2:
        t[1:-1] = solve_tridiagonal(
            h[1:-1],
            2 * (h[:-1] + h[1:]),
            h[1:-1],
            6 * np.diff(slopes),
        )

    # S_i(x) = a(x-x_i)^3 + b(x-x_i)^2 + c(x-x_i) + d
    a = np.diff(t) / (6 * h)
    b = t[1:] / 2
    c = slopes + (2 * t[1:] + t[:-1]) * h / 6
    d = y[1:]

    # Elegir el tramo que corresponde a cada punto
    x_eval = np.asarray(x_eval, dtype=float)
    i = np.clip(np.searchsorted(x, x_eval) - 1, 0, h.size - 1)
    dx = x_eval - x[i + 1]
    return ((a[i] * dx + b[i]) * dx + c[i]) * dx + d[i]


METHODS = {
    "Newton": newton,
    "Spline cúbico natural": natural_spline,
}


def build_trajectory(x_nodes, y_nodes, method, samples=400):
    """Devuelve (x, y) de la trayectoria entre el primer y el último nodo."""
    x, y = prepare_nodes(x_nodes, y_nodes)
    xs = np.linspace(x[0], x[-1], samples)
    return xs, METHODS[method](x, y, xs)