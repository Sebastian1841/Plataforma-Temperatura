"""
services/reports/temperature_report.py

Servicio encargado de construir la vista HTML del reporte de temperaturas.

Responsabilidad
- Consultar datos por dispositivo/user_id (GPS Gate)
- Detectar variables de temperatura disponibles (temperatura_1..temperatura_N)
- Aplicar filtro opcional de variables seleccionadas por UI
- Preparar estructura lista para template Jinja:
    graficos = [
      {
        "dispositivo": "ABC123",
        "fechas": ["2026-02-01 10:00", ...],
        "series": [
          {"key":"temperatura_1","label":"Temperatura 1","color":"#...","data":[...]},
          ...
        ]
      },
      ...
    ]

Notas de rendimiento
- Se usa ThreadPoolExecutor para consultar varios user_ids en paralelo.
- max_workers=6 está pensado para no saturar el servidor ni GPS Gate.

Notas PDF
- El logo se embebe como base64 para que el PDF (Playwright) no dependa
  de rutas estáticas accesibles externamente.
"""

from flask import render_template, make_response
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64

from services.gpsgate import GpsGateService


class TemperatureReportService:
    """
    TemperatureReportService

    Genera HTML para el reporte de temperaturas, reutilizable tanto para:
    - Vista normal (preview web)
    - Vista en modo exportación (PDF), controlado por export_mode

    Dependencias:
    - GpsGateService: encapsula llamadas a GPS Gate.

    Uso típico:
        svc = TemperatureReportService()
        return svc.generate_html_view(
            user_ids=[965, 966],
            from_date="2026-02-01",
            to_date="2026-02-12",
            export_mode=False,
            temp_keys=["temperatura_1", "temperatura_3"],  # opcional
        )
    """

    def __init__(self):
        # OJO: se instancia sin parámetros; se asume que GpsGateService
        # toma configuración desde env (token, app_id, group_id, etc.).
        self.gpsgate = GpsGateService()

    # =============================================================
    # 🔹 CARGAR LOGO EN BASE64 (ROBUSTO PARA PDF / SERVIDOR)
    # =============================================================
    def _load_logo_base64(self):
        """
        Lee un logo desde static y lo retorna en base64 (string sin prefijo data:).

        ¿Por qué base64?
        - Para evitar problemas de rutas / acceso a archivos estáticos cuando el HTML
          se renderiza para PDF usando Playwright (Chromium headless).
        - El template puede hacer: <img src="data:image/png;base64,{{ logo }}">

        Returns:
            str: contenido base64 del PNG.

        Raises:
            FileNotFoundError: si la ruta no existe.
        """
        logo_path = Path("static/imgs/logo4.png")
        return base64.b64encode(logo_path.read_bytes()).decode("utf-8")

    # =============================================================
    # HELPERS
    # =============================================================
    def _temp_key_sort(self, k: str) -> int:
        """
        Extrae el número N desde 'temperatura_N' para ordenar.

        Si no puede parsear, retorna un número grande para mandarlo al final.

        Args:
            k (str): key, idealmente "temperatura_1", "temperatura_2", ...

        Returns:
            int: índice de ordenamiento.
        """
        try:
            return int(str(k).split("_")[1])
        except Exception:
            return 999999

    def _present_temp_keys(self, rows):
        """
        Detecta keys 'temperatura_*' realmente presentes en una lista de rows.

        Args:
            rows (list[dict]): filas devueltas por gpsgate.get_temperaturas_rango()

        Returns:
            list[str]: keys detectadas (sin duplicados), ordenadas por N.
                       Puede retornar [] si no hay columnas 'temperatura_'.
        """
        keys = set()
        for r in rows or []:
            if not isinstance(r, dict):
                continue
            for k in r.keys():
                if isinstance(k, str) and k.startswith("temperatura_"):
                    keys.add(k)

        if not keys:
            return []

        return sorted(keys, key=self._temp_key_sort)

    def _slice_list(self, arr, base_len):
        """
        Protege contra desalineación de longitudes en data de series.

        Args:
            arr (any): se espera list, pero puede venir otra cosa
            base_len (int): largo objetivo

        Returns:
            list: arr truncado a base_len, o [] si no era lista.
        """
        if isinstance(arr, list):
            return arr[:base_len]
        return []

    def _normalize_filter(self, temp_keys, allowed_prefix="temperatura_"):
        """
        Normaliza el filtro de variables enviado por UI.

        Entradas soportadas:
        - None / [] => [] (no filtrar, usar "present keys")
        - "temperatura_3" => ["temperatura_3"]
        - ["temperatura_1", "temperatura_3"] => se limpia y ordena

        Reglas:
        - trim strings
        - elimina vacíos
        - elimina duplicados
        - solo permite keys que empiecen con allowed_prefix (default "temperatura_")
        - ordena por N asc

        Args:
            temp_keys (None|str|list[str]): filtro opcional
            allowed_prefix (str): prefijo permitido

        Returns:
            list[str]: filtro limpio y ordenado.
        """
        if not temp_keys:
            return []

        if isinstance(temp_keys, str):
            temp_keys = [temp_keys]

        cleaned = []
        seen = set()
        for k in temp_keys:
            if not k or not isinstance(k, str):
                continue
            k = k.strip()
            if not k:
                continue
            if not k.startswith(allowed_prefix):
                continue
            if k not in seen:
                seen.add(k)
                cleaned.append(k)

        return sorted(cleaned, key=self._temp_key_sort)

    def _build_series(self, data_rows, keys_ordered):
        """
        Construye las series para el template a partir de rows y keys.

        Output para template:
            [
              {"key": "...", "label": "...", "color": "...", "data": [...]},
              ...
            ]

        Reglas:
        - Solo incluye keys que tengan al menos un valor "útil" (no None / no vacío)
          para evitar gráficas/columnas completamente vacías.

        Args:
            data_rows (list[dict]): filas del histórico
            keys_ordered (list[str]): keys a incluir (ya ordenadas)

        Returns:
            list[dict]: series lista para renderizar.
        """
        # Paleta (se cicla si hay más sensores)
        palette = [
            "#EF4444",  # rojo
            "#3B82F6",  # azul
            "#22C55E",  # verde
            "#F97316",  # naranjo
            "#A855F7",  # morado
            "#06B6D4",  # cyan
            "#F59E0B",  # ámbar
            "#64748B",  # slate
        ]

        series_list = []
        for i, k in enumerate(keys_ordered):
            values = [r.get(k) for r in data_rows]

            # Si TODO es None o vacío, no la mostramos (evita series sin datos)
            if not any(v is not None and v != "" for v in values):
                continue

            label = f"Temperatura {self._temp_key_sort(k)}"
            series_list.append(
                {
                    "key": k,
                    "label": label,
                    "color": palette[i % len(palette)],
                    "data": values,
                }
            )

        return series_list

    # =============================================================
    # 🔵 VISTA HTML (WEB o PDF SEGÚN export_mode)
    # =============================================================
    def generate_html_view(
        self,
        user_ids,
        from_date,
        to_date,
        export_mode=False,
        temp_keys=None,  # filtro opcional
    ):
        """
        Genera HTML del reporte (vista normal o modo exportación PDF).

        Args:
            user_ids (list[int]): IDs GPS Gate a consultar.
            from_date (str): inicio de rango (formato esperado por gpsgate service).
            to_date (str): fin de rango.
            export_mode (bool): cuando True, el template puede ocultar UI/ajustar estilos.
            temp_keys (None|str|list[str]): filtro opcional de variables a incluir.
                - Si None o [] => se usan todas las variables presentes detectadas.
                - Si viene con valores => se respeta el orden indicado por UI, pero solo
                  se incluyen las keys realmente presentes en cada dispositivo.

        Returns:
            Response: HTML (text/html; charset=utf-8).
                      Si no hay datos, retorna un HTML simple de aviso (no JSON).

        Comportamiento importante:
        - Si un dispositivo no tiene datos => se omite.
        - Si se aplica filtro y el dispositivo no tiene esas variables => se omite.
        - El resultado final (graficos) solo contiene dispositivos con series útiles.
        """

        # Normalizar filtro (list limpia, ordenada)
        temp_keys = self._normalize_filter(temp_keys)

        # Mapa user_id -> patente (surname) para UI
        patentes = self.gpsgate.get_patentes()
        patente_map = {p["user_id"]: p["surname"] for p in patentes}

        def fetch(user_id):
            """
            Worker por user_id para ejecución paralela.

            Return:
                dict|None:
                  - dict con estructura para template si hay datos útiles
                  - None si no hay datos / no aplica filtro / no hay series
            """
            dispositivo = patente_map.get(user_id, f"ID {user_id}")

            data = self.gpsgate.get_temperaturas_rango(
                user_id,
                from_date,
                to_date,
                order="asc",
            )

            if not data:
                return None

            # Fechas alineadas con el orden de data (asc)
            fechas = [
                str(r.get("fecha_hora", ""))[:16] for r in data if r.get("fecha_hora")
            ]

            # Seguridad: si por alguna razón fechas quedó distinta a data, alineamos
            min_len = min(len(fechas), len(data)) if fechas else len(data)
            data = data[:min_len]
            fechas = fechas[:min_len]

            # 1) Keys reales presentes (según las columnas de data)
            present_keys = self._present_temp_keys(data)

            # 2) Aplicar filtro (si viene):
            #    si el usuario eligió temp_keys, respetamos ese orden.
            if temp_keys:
                keys_to_use = [k for k in temp_keys if k in present_keys]
            else:
                keys_to_use = present_keys

            # Puede pasar con filtro: el dispositivo no tiene esas variables.
            if not keys_to_use:
                return None

            # 3) Construir series dinámicas (evita series/columnas vacías)
            series = self._build_series(data, keys_to_use)
            if not series:
                return None

            # 4) Asegurar longitudes para template (extra-safety)
            base_len = len(fechas)
            for s in series:
                s["data"] = self._slice_list(s.get("data", []), base_len)

            return {
                "dispositivo": dispositivo,
                "fechas": fechas,
                "series": series,  # clave para el template
            }

        # Paraleliza la consulta por user_id
        with ThreadPoolExecutor(max_workers=6) as executor:
            results = executor.map(fetch, user_ids)

        graficos = [r for r in results if r]

        # Si no hay datos útiles, devolvemos HTML mínimo (para preview/PDF)
        if not graficos:
            html = "<h2>No hay datos disponibles para el rango solicitado</h2>"
            response = make_response(html)
            response.headers["Content-Type"] = "text/html; charset=utf-8"
            return response

        # Render template Jinja
        html = render_template(
            "reports/temperature_report_download.html",
            desde=from_date,
            hasta=to_date,
            graficos=graficos,
            export_mode=export_mode,
            logo=self._load_logo_base64(),
        )

        response = make_response(html)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        return response
