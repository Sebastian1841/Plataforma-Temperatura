from flask import render_template, make_response
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64

from services.gpsgate import GpsGateService


class TemperatureReportService:
    def __init__(self):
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
    def _temp_key_sort(self, k: str) -> int:
        try:
            return int(str(k).split("_")[1])
        except Exception:
            return 999999

    def _present_temp_keys(self, rows):
        """
        Detecta keys presentes en los rows:
        temperatura_1..temperatura_N (sin límite).
        Ordenadas por N.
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
        if isinstance(arr, list):
            return arr[:base_len]
        return []

    def _normalize_filter(self, temp_keys, allowed_prefix="temperatura_"):
        """
        Normaliza filtro:
        - temp_keys puede venir None, [], string, list
        - devuelve list limpia sin duplicados y solo temperatura_N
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

        # ordenar por el N
        return sorted(cleaned, key=self._temp_key_sort)

    def _build_series(self, data_rows, keys_ordered):
        """
        Devuelve lista de series para el template:
        [{ key, label, color, data }, ...]
        Solo incluye keys que tengan al menos un valor NO None.
        """
        # paleta (se cicla si hay más sensores)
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
            # si TODO es None, no la mostramos (evita columnas vacías)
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
        temp_keys=None,  # ✅ filtro opcional
    ):
        # ✅ normalizar filtro
        temp_keys = self._normalize_filter(temp_keys)

        patentes = self.gpsgate.get_patentes()
        patente_map = {p["user_id"]: p["surname"] for p in patentes}

        def fetch(user_id):
            dispositivo = patente_map.get(user_id, f"ID {user_id}")

            data = self.gpsgate.get_temperaturas_rango(
                user_id,
                from_date,
                to_date,
                order="asc",
            )

            if not data:
                return None

            # ✅ Fechas (misma cantidad que data, en el mismo orden)
            fechas = [
                str(r.get("fecha_hora", ""))[:16] for r in data if r.get("fecha_hora")
            ]

            # si por alguna razón fechas quedó distinta a data, alineamos
            min_len = min(len(fechas), len(data)) if fechas else len(data)
            data = data[:min_len]
            fechas = fechas[:min_len]

            # 1) keys presentes reales
            present_keys = self._present_temp_keys(data)

            # 2) aplicar filtro (si viene)
            #    - si el usuario eligió temp_keys, respetamos ese orden
            if temp_keys:
                keys_to_use = [k for k in temp_keys if k in present_keys]
            else:
                keys_to_use = present_keys

            if not keys_to_use:
                # con filtro puede pasar que el dispositivo no tenga esas variables
                return None

            # 3) construir series dinámicas para el template nuevo
            series = self._build_series(data, keys_to_use)

            if not series:
                return None

            # 4) asegurar longitudes (extra seguridad)
            base_len = len(fechas)
            for s in series:
                s["data"] = self._slice_list(s.get("data", []), base_len)

            return {
                "dispositivo": dispositivo,
                "fechas": fechas,
                "series": series,  # ✅ CLAVE PARA TU TEMPLATE NUEVO
            }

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
