"""
routes/reports.py

Endpoints del módulo de reportes de temperatura:
- /reports/temperatures/view : Renderiza la vista HTML del reporte (preview en pestaña / iframe).
- /reports/temperatures/pdf  : Genera y descarga el PDF usando Chromium headless (Playwright).

Conceptos clave
- Variables/temperaturas seleccionadas:
  El frontend puede enviar 1 o varias variables con distintos nombres de querystring
  (temp_key, temp_keys, temp_keys[], variables, variables[]). Este archivo normaliza
  todo eso a una lista única y limpia.

- export_mode:
  Bandera que SOLO se usa cuando la vista HTML se abre para imprimir en PDF.
  La vista puede ajustar estilos (ej: ocultar controles, compactar layout, etc.)
  cuando export_mode=1.

Notas operacionales
- En /pdf se abre la URL local http://127.0.0.1:5000 + url_for(...)
  Esto asume que el backend es accesible desde el contenedor/host donde corre Playwright.
  Si se ejecuta dentro de Docker, normalmente se debe reemplazar el host por el nombre
  del servicio (ej: http://backend:5000) o configurar un BASE_URL por entorno.
"""

from flask import Blueprint, request, jsonify, make_response, url_for
from services.reports.temperature_report import TemperatureReportService
from playwright.sync_api import sync_playwright

bp = Blueprint("reports", __name__)


# ============================================================
# HELPERS
# ============================================================
def _get_temp_keys_from_request():
    """
    Extrae y normaliza las variables/keys de temperatura desde la querystring.

    Soporta formatos comunes de UI y librerías HTTP:
      - temp_key=temperatura_3                      (single)
      - temp_keys=temperatura_1&temp_keys=...       (multi)
      - temp_keys[]=temperatura_1&temp_keys[]=...   (multi - axios)
      - variables=temperatura_1&variables=...       (alias usado por UI)
      - variables[]=temperatura_1&variables[]=...   (alias UI - axios)
      - variable=temperatura_1                      (single - alias)

    Normalización aplicada:
      - strip() de strings
      - se eliminan vacíos
      - se eliminan duplicados preservando orden

    Returns:
        list[str]: Lista de keys seleccionadas. Puede ser [].

    Importante:
        Si retorna [], el service debe interpretar "todas las variables disponibles"
        (comportamiento por defecto).
    """

    # Multi (distintos nombres posibles)
    temp_keys = (
        request.args.getlist("temp_keys")
        or request.args.getlist("temp_keys[]")
        or request.args.getlist("variables")
        or request.args.getlist("variables[]")
        or []
    )

    # Single (lo agregamos si venía)
    temp_key = request.args.get("temp_key") or request.args.get("variable")
    if temp_key:
        temp_keys.append(temp_key)

    # Normalizar: strings limpias, sin vacíos, sin duplicados
    cleaned = []
    seen = set()
    for k in temp_keys:
        if not k or not isinstance(k, str):
            continue
        k = k.strip()
        if not k:
            continue
        if k not in seen:
            seen.add(k)
            cleaned.append(k)

    return cleaned


def _clone_query_args():
    """
    Clona request.args en un dict listo para url_for, preservando arrays.

    Flask `url_for()` soporta pasar:
      - key="x" (string) para parámetros únicos
      - key=["a","b"] (lista) para parámetros repetidos

    Ejemplo de salida:
      {
        "user_ids": ["1", "2"],
        "temp_keys[]": ["temperatura_1", "temperatura_2"],
        "from_date": "2026-02-01",
        "to_date": "2026-02-12"
      }

    ¿Por qué existe?
      Para no perder parámetros que vienen repetidos (listas), especialmente cuando
      el frontend envía temp_keys[] / variables[] con axios.

    Returns:
        dict: Copia "multi-aware" de la querystring actual.
    """
    out = {}
    for key in request.args.keys():
        vals = request.args.getlist(key)
        # Si viene una vez, deja string; si viene múltiple, deja lista
        out[key] = vals if len(vals) > 1 else vals[0]
    return out


# ============================================================
# 🔵 VISTA HTML (Preview)
# ============================================================
@bp.route("/reports/temperatures/view", methods=["GET"])
def view_temperature_report():
    """
    Renderiza el reporte de temperaturas como HTML.

    Query params requeridos:
      - user_ids (repetible): ?user_ids=1&user_ids=2
      - from_date (str)
      - to_date (str)

    Query params opcionales:
      - export_mode=1 : la vista se renderiza en modo "listo para imprimir"
      - temp_key / temp_keys / temp_keys[] / variables / variables[] :
        filtro de variables a incluir en el reporte

    Returns:
        Response: HTML generado por TemperatureReportService.generate_html_view()

    Errors:
        400: Si faltan parámetros requeridos o user_ids no son numéricos
        500: Error interno
    """
    try:
        user_ids = request.args.getlist("user_ids")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        # export_mode viene SOLO cuando se llama desde el PDF
        export_mode = request.args.get("export_mode", "0") == "1"

        # Filtro de variables seleccionado por UI (puede ser [])
        temp_keys = _get_temp_keys_from_request()

        # Validación
        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # Convertir IDs a int (fallará con ValueError si hay texto)
        user_ids = [int(u) for u in user_ids]

        report_service = TemperatureReportService()

        # Si temp_keys viene vacío => el service debe asumir "todas"
        return report_service.generate_html_view(
            user_ids=user_ids,
            from_date=from_date,
            to_date=to_date,
            export_mode=export_mode,
            temp_keys=temp_keys,
        )

    except ValueError:
        return jsonify({"error": "user_ids deben ser numéricos"}), 400
    except Exception as e:
        print("ERROR VIEW REPORT:", e)
        return jsonify({"error": "Error interno en el servidor"}), 500


# ============================================================
# 🔥 DESCARGA PDF CON CHROME HEADLESS (Playwright)
# ============================================================
@bp.route("/reports/temperatures/pdf", methods=["GET"])
def download_temperature_pdf():
    """
    Genera y descarga el reporte como PDF usando Playwright (Chromium headless).

    Flujo:
      1) Reutiliza la vista HTML (/view) como "fuente" del PDF.
      2) Clona la querystring actual para preservar listas (temp_keys[] etc.).
      3) Fuerza export_mode=1 para que la vista se renderice optimizada para impresión.
      4) Playwright abre la URL y genera el PDF.

    Query params requeridos:
      - user_ids (repetible)
      - from_date
      - to_date

    Query params opcionales:
      - mismos filtros de variables que /view (temp_keys/variables/etc.)

    Returns:
        Response: application/pdf con Content-Disposition attachment

    Consideraciones:
      - `preview_url` usa http://127.0.0.1:5000 (entorno local).
        En Docker podría necesitarse una base URL distinta.
      - `wait_for_load_state("networkidle")` espera a que no haya requests en curso.
        Si la vista hace polling o requests constantes, podría no estabilizar.
    """
    try:
        user_ids = request.args.getlist("user_ids")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # =======================================================
        # 🔗 URL REAL que Playwright puede abrir
        # Clonamos la query para NO perder arrays (temp_keys[])
        # y solo forzamos export_mode=1
        # =======================================================
        query = _clone_query_args()
        query["export_mode"] = 1  # Activa modo PDF en la vista HTML

        preview_url = "http://127.0.0.1:5000" + url_for(
            "reports.view_temperature_report",
            **query,  # clave: preserva temp_keys/temp_keys[]/variables/etc.
            _external=False,
        )

        # ============================
        # HEADLESS CHROMIUM
        # ============================
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto(preview_url)
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1200)  # buffer por si hay render/charts

            pdf_bytes = page.pdf(
                format="A4",
                print_background=True,
                margin={
                    "top": "10mm",
                    "right": "10mm",
                    "bottom": "10mm",
                    "left": "10mm",
                },
            )

            browser.close()

        response = make_response(pdf_bytes)
        response.headers["Content-Type"] = "application/pdf"
        response.headers["Content-Disposition"] = (
            "attachment; filename=reporte_temperaturas.pdf"
        )
        return response

    except Exception as e:
        print("ERROR PDF REPORT:", e)
        return jsonify({"error": "Error interno al generar PDF"}), 500
