"""
utils/datetime_utils.py

Utilidades de fechas/horas para normalizar timestamps del backend.

Este módulo convierte timestamps UTC (ISO 8601) a hora local de Chile
(America/Santiago), respetando horario de verano/invierno.
"""

from datetime import datetime
import pytz

# Timezone oficial para Chile (maneja DST según calendario IANA)
CHILE_TZ = pytz.timezone("America/Santiago")


def utc_to_chile(utc_str: str) -> str:
    """
    Convierte un timestamp UTC ISO 8601 a hora de Chile (America/Santiago).

    Acepta típicamente strings como:
      - "2026-02-12T15:30:00Z"
      - "2026-02-12T15:30:00+00:00"

    Args:
        utc_str (str): Fecha/hora en formato ISO 8601 en UTC.

    Returns:
        str: Fecha/hora convertida a Chile en formato "YYYY-MM-DD HH:MM:SS".

    Raises:
        ValueError: si utc_str no es ISO 8601 válido para datetime.fromisoformat().
    """
    # Normaliza el sufijo "Z" (UTC) a "+00:00" para que fromisoformat lo entienda.
    utc_dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))

    # Convierte a timezone Chile (incluye horario de verano/invierno).
    return utc_dt.astimezone(CHILE_TZ).strftime("%Y-%m-%d %H:%M:%S")
