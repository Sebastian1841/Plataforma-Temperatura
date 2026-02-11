from flask import render_template, make_response
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64

from services.gpsgate import GpsGateService


class TemperatureReportService:
    def __init__(self):
        # ✅ ahora GpsGateService() funciona leyendo GPSGATE_APP_ID / GPSGATE_GROUP_ID del .env
        self.gpsgate = GpsGateService()

    # =============================================================
    # 🔹 CARGAR LOGO EN BASE64 (ROBUSTO PARA PDF / SERVIDOR)
    # =============================================================
    def _load_logo_base64(self):
        logo_path = Path("static/imgs/logo4.png")
        return base64.b64encode(logo_path.read_bytes()).decode("utf-8")

    # =============================================================
    # HELPERS
    # =============================================================
    def _present_temp_keys(self, rows, max_keys=4):
        """
        Devuelve lista ordenada de keys presentes en los rows:
        ["temperatura_1","temperatura_2",...]
        Limitado a max_keys (4).
        """
        keys = set()
        for r in rows or []:
            if not isinstance(r, dict):
                continue
            for k in r.keys():
                if isinstance(k, str) and k.startswith("temperatura_"):
                    keys.add(k)

        def key_sort(k):
            try:
                return int(k.split("_")[1])
            except Exception:
                return 999999

        ordered = sorted(keys, key=key_sort)
        return ordered[: max_keys]

    def _slice_all(self, base_len, *arrays):
        """
        Corta todas las arrays al mismo largo base_len.
        Si una es None, la deja None.
        """
        out = []
        for arr in arrays:
            out.append(arr[:base_len] if isinstance(arr, list) else None)
        return out

    # =============================================================
    # 🔵 VISTA HTML (WEB o PDF SEGÚN export_mode)
    # =============================================================
    def generate_html_view(self, user_ids, from_date, to_date, export_mode=False):
        patentes = self.gpsgate.get_patentes()
        patente_map = {p["user_id"]: p["surname"] for p in patentes}

        def fetch(user_id):
            dispositivo = patente_map.get(user_id, f"ID {user_id}")

            data = self.gpsgate.get_temperaturas_rango(
                user_id,
                from_date,
                to_date,
                order="asc"
            )

            if not data:
                return None

            # ✅ Fechas
            fechas = [str(r.get("fecha_hora", ""))[:16] for r in data if r.get("fecha_hora")]

            # ✅ Detectar qué temperaturas existen realmente (hasta 4)
            present_keys = self._present_temp_keys(data, max_keys=4)

            # Construir series (si no existe key, queda None)
            series = {}
            for k in present_keys:
                series[k] = [r.get(k) for r in data]

            # Mapear a t1..t4 según índice del sensor
            # (si falta alguna, no se incluye en el dict final)
            t1 = series.get("temperatura_1")
            t2 = series.get("temperatura_2")
            t3 = series.get("temperatura_3")
            t4 = series.get("temperatura_4")

            # ✅ Alinear longitudes (por seguridad)
            lengths = [len(fechas)]
            for arr in (t1, t2, t3, t4):
                if isinstance(arr, list):
                    lengths.append(len(arr))

            min_len = min(lengths) if lengths else 0
            fechas = fechas[:min_len]
            t1, t2, t3, t4 = self._slice_all(min_len, t1, t2, t3, t4)

            payload = {
                "dispositivo": dispositivo,
                "fechas": fechas,
            }

            # ✅ Solo incluir las que realmente existan (esto hace que tu template use "is defined")
            if isinstance(t1, list):
                payload["t1"] = t1
            if isinstance(t2, list):
                payload["t2"] = t2
            if isinstance(t3, list):
                payload["t3"] = t3
            if isinstance(t4, list):
                payload["t4"] = t4

            return payload

        with ThreadPoolExecutor(max_workers=6) as executor:
            results = executor.map(fetch, user_ids)

        graficos = [r for r in results if r]

        if not graficos:
            html = "<h2>No hay datos disponibles para el rango solicitado</h2>"
            response = make_response(html)
            response.headers["Content-Type"] = "text/html; charset=utf-8"
            return response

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
