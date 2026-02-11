from flask import Blueprint, request, jsonify, make_response, url_for
from services.reports.temperature_report import TemperatureReportService
from playwright.sync_api import sync_playwright

bp = Blueprint("reports", __name__)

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

        # Validación
        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # Convertir IDs a int
        user_ids = [int(u) for u in user_ids]

        report_service = TemperatureReportService()

        return report_service.generate_html_view(
            user_ids=user_ids,
            from_date=from_date,
            to_date=to_date,
            export_mode=export_mode   # 👈 CLAVE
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
        # (misma vista HTML, pero en modo exportación)
        # =======================================================
        preview_url = (
            "http://127.0.0.1:5000"
            + url_for(
                "reports.view_temperature_report",
                user_ids=user_ids,
                from_date=from_date,
                to_date=to_date,
                export_mode=1,   # 👈 ACTIVA MODO PDF
                _external=False
            )
        )

        # ============================
        #  HEADLESS CHROMIUM
        # ============================
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Cargar la página
            page.goto(preview_url)

            # Esperar que termine completamente
            page.wait_for_load_state("networkidle")

            # Asegurar render de gráficos / imágenes
            page.wait_for_timeout(1200)

            # Generar PDF
            pdf_bytes = page.pdf(
                format="A4",
                print_background=True,
                margin={
                    "top": "10mm",
                    "right": "10mm",
                    "bottom": "10mm",
                    "left": "10mm"
                }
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
