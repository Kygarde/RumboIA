"""Rate limit de ventana deslizante en memoria (por instancia del gateway).
Suficiente para el MVP con una instancia. Con varias instancias se movería a Redis."""
from __future__ import annotations

import time
from collections import defaultdict, deque


class LimitadorVentana:
    def __init__(self, maximo: int = 60, ventana_s: float = 60.0, reloj=time.monotonic) -> None:
        self.maximo, self.ventana, self.reloj = maximo, ventana_s, reloj
        self._hits: dict[str, deque] = defaultdict(deque)

    def permitir(self, clave: str) -> tuple[bool, int]:
        """Devuelve (permitido, segundos hasta poder reintentar)."""
        ahora = self.reloj()
        q = self._hits[clave]
        while q and ahora - q[0] >= self.ventana:
            q.popleft()
        if len(q) >= self.maximo:
            return False, max(1, int(self.ventana - (ahora - q[0])))
        q.append(ahora)
        return True, 0

    def _limpiar(self, clave: str) -> deque:
        ahora, q = self.reloj(), self._hits[clave]
        while q and ahora - q[0] >= self.ventana:
            q.popleft()
        return q

    def lleno(self, clave: str) -> tuple[bool, int]:
        """Consulta sin contar: para límites que solo cuentan lo que salió bien (cuentas creadas, análisis iniciados)."""
        q = self._limpiar(clave)
        if len(q) >= self.maximo:
            return True, max(1, int(self.ventana - (self.reloj() - q[0])))
        return False, 0

    def anotar(self, clave: str) -> None:
        self._limpiar(clave).append(self.reloj())
