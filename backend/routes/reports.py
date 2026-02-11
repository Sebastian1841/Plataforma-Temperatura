from flask import Blueprint, request, jsonify, make_response, url_for
from services.reports.temperature_report import TemperatureReportService
from playwright.sync_api import sync_playwright

bp = Blueprint("reports", __name__)


# ============================================================
# HELPERS
# ============================================================
def _get_temp_keys_from_request():
    """
    Soporta:
      - temp_key=temperatura_3 (single)
      - temp_keys=temperatura_1&temp_keys=temperatura_3 (multi)
      - temp_keys[]=temperatura_1&temp_keys[]=temperatura_3 (multi - axios)
      - variables=temperatura_1&variables=temperatura_3 (alias UI)
      - variables[]=temperatura_1&variables[]=temperatura_3 (alias UI - axios)

    Retorna lista (puede ser []).
    """

    # multi (distintos nombres posibles)
    temp_keys = (
        request.args.getlist("temp_keys")
        or request.args.getlist("temp_keys[]")
        or request.args.getlist("variables")
        or request.args.getlist("variables[]")
        or []
    )

    # single (lo agregamos si venía)
    temp_key = request.args.get("temp_key") or request.args.get("variable")
    if temp_key:
        temp_keys.append(temp_key)

    # normalizar: strings limpias, sin vacíos, sin duplicados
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
    Devuelve un dict "multi" listo para url_for, preservando listas.
    Ej:
      {'user_ids': ['1','2'], 'temp_keys': ['temperatura_1','temperatura_2'], ...}
    """
    out = {}
    for key in request.args.keys():
        vals = request.args.getlist(key)
        # si viene una vez, deja string; si viene múltiple, deja lista
        out[key] = vals if len(vals) > 1 else vals[0]
    return out


# ============================================================
# 🔵 VISTA HTML (Pestaña emergente / Preview)
# ============================================================
@bp.route("/reports/temperatures/view", methods=["GET"])
def view_temperature_report():
    try:
        user_ids = request.args.getlist("user_ids")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        # export_mode viene SOLO cuando se llama desde el PDF
        export_mode = request.args.get("export_mode", "0") == "1"

        # ✅ NUEVO: filtro de variables
        temp_keys = _get_temp_keys_from_request()

        # Validación
        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # Convertir IDs a int
        user_ids = [int(u) for u in user_ids]

        report_service = TemperatureReportService()

        # ✅ IMPORTANTE:
        # Si temp_keys viene vacío => el service debe asumir "todas"
        return report_service.generate_html_view(
            user_ids=user_ids,
            from_date=from_date,
            to_date=to_date,
            export_mode=export_mode,
            temp_keys=temp_keys,  # ✅ NUEVO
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
        query["export_mode"] = 1  # 👈 ACTIVA MODO PDF

        preview_url = "http://127.0.0.1:5000" + url_for(
            "reports.view_temperature_report",
            **query,  # ✅ CLAVE: preserva temp_keys/temp_keys[]/variables etc.
            _external=False,
        )

        # ============================
        #  HEADLESS CHROMIUM
        # ============================
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto(preview_url)
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1200)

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
