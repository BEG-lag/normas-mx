"""Cliente mínimo y cortés de la API pública de SIDOF, solo para leer el texto de una nota.

Una petición a la vez, pausa fija entre peticiones, reintentos con espera creciente ante
errores de red, 429 y 5xx, y un User-Agent que dice quién pregunta.
"""

from __future__ import annotations

import random
import time
from typing import Any

import httpx

from . import __version__

BASE_URL = "https://sidof.segob.gob.mx/dof/sidof"
USER_AGENT = f"normas-mx/{__version__} (+https://github.com/BEG-lag/normas-mx)"
RETRY_STATUS = {429, 500, 502, 503, 504}


class SidofError(RuntimeError):
    pass


class Sidof:
    def __init__(
        self,
        *,
        base_url: str = BASE_URL,
        delay: float = 1.0,
        timeout: float = 90.0,
        max_retries: int = 3,
        backoff: float = 3.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.delay = delay
        self.max_retries = max_retries
        self.backoff = backoff
        self.requests = 0
        self._last = 0.0
        self._http = httpx.Client(
            timeout=httpx.Timeout(timeout, connect=15.0),
            # SIDOF contesta 406 a un "Accept: application/json" a secas.
            headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*;q=0.8"},
            transport=transport,
            follow_redirects=True,
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Sidof:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _pause(self) -> None:
        wait = self._last + self.delay - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()

    def get_json(self, path: str) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        error = "error desconocido"
        for attempt in range(self.max_retries + 1):
            if attempt:
                time.sleep(self.backoff * 2 ** (attempt - 1) + random.uniform(0, self.backoff))
            self._pause()
            try:
                response = self._http.get(url)
                self.requests += 1
            except httpx.TransportError as exc:
                error = f"{type(exc).__name__}: {exc}"
                continue
            if response.status_code in RETRY_STATUS:
                error = f"HTTP {response.status_code}"
                continue
            if response.status_code >= 400:
                raise SidofError(f"HTTP {response.status_code} en {url}")
            try:
                payload = response.json()
            except ValueError as exc:
                raise SidofError(f"JSON inválido en {url}") from exc
            if not isinstance(payload, dict):
                raise SidofError(f"Respuesta inesperada en {url}")
            return payload
        raise SidofError(f"Sin respuesta de {url} tras {self.max_retries + 1} intentos ({error})")

    def contenido(self, nota: int) -> str:
        """HTML del texto completo de una nota (``cadenaContenido``); vacío si no lo hay."""
        payload = self.get_json(f"notas/nota/{nota}")
        detalle = payload.get("Nota") or {}
        return str(detalle.get("cadenaContenido") or "")
