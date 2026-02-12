# Backend - API de Temperaturas (Flask)

Backend en Flask que consulta datos de GPSGate y expone endpoints para:
- temperaturas historicas por rango,
- temperaturas actuales,
- reporte HTML y descarga de reporte en PDF.

## 1. Que hace este servicio
- Se conecta a la API de GPSGate usando token.
- Obtiene dispositivos (patentes) de un grupo.
- Normaliza sensores de temperatura a formato `temperatura_1`, `temperatura_2`, ..., `temperatura_N`.
- Entrega datos JSON para el frontend.
- Genera reportes HTML y PDF (con Playwright + Chromium).

## 2. Estructura de la carpeta
```text
backend/
|-- app.py
|-- routes/
|   |-- temperature.py
|   `-- reports.py
|-- services/
|   |-- gpsgate.py
|   `-- reports/
|       `-- temperature_report.py
|-- templates/
|   `-- reports/
|       `-- temperature_report_download.html
|-- static/
|   `-- imgs/
|       `-- logo4.png
|-- utils/
|   `-- datetime_utils.py
|-- requirements.txt
|-- Dockerfile
`-- README.md
```

## 3. Requisitos
- Python 3.10 o superior.
- `pip`.
- Token valido de GPSGate.
- Para exportar PDF: navegador Chromium de Playwright instalado.

## 4. Variables de entorno
Crear archivo `.env` dentro de `backend/`.

### Minimas requeridas
```env
GPSGATE_TOKEN=tu_token_aqui
GPSGATE_APP_ID=176
GPSGATE_GROUP_ID=6870
```

### Opcionales
```env
PORT=5000
FLASK_ENV=development
GPSGATE_TOKEN_ENV=GPSGATE_TOKEN
TEMP_API_DEBUG=0
```

Notas:
- `GPSGATE_TOKEN_ENV` indica el nombre de la variable donde esta el token.
- Si no defines `GPSGATE_APP_ID` o `GPSGATE_GROUP_ID`, el servicio falla al iniciar.

## 5. Instalacion local
Desde `backend/`:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

## 6. Ejecucion local
Desde `backend/`:

```powershell
python app.py
```

Servidor por defecto:
- `http://localhost:5000`

Healthcheck:
- `GET http://localhost:5000/health`

## 7. Ejecucion con Docker Compose
Desde la raiz del repo (`TEMPERATURA/`):

```powershell
docker compose up --build
```

## 8. Endpoints principales
Base URL local: `http://localhost:5000`

### Salud del servicio
- `GET /health`

Respuesta esperada:
```json
{"status":"ok"}
```

### Patentes/dispositivos
- `GET /api/patentes`

Retorna lista tipo:
```json
[
  {"user_id": 123, "surname": "ABC123"}
]
```

### Variables de temperatura disponibles
- `GET /api/temperaturas/variables`

Ejemplos:
- Usuario unico por rango:
  - `/api/temperaturas/variables?user_id=123&from_date=2026-02-01&to_date=2026-02-12`
- Varios usuarios por rango:
  - `/api/temperaturas/variables?user_ids=123&user_ids=456&from_date=2026-02-01&to_date=2026-02-12`

### Historico de temperaturas por rango
- `GET /api/temperaturas?user_id=123&from_date=2026-02-01&to_date=2026-02-12`

Opcionales:
- `order=asc|desc`
- `include_keys=1` (agrega `variables` en la respuesta)

### Temperaturas actuales
- `GET /api/temperaturas/actual`

Opcional:
- `include_keys=1`

### Reporte HTML (preview)
- `GET /api/reports/temperatures/view?user_ids=123&from_date=2026-02-01&to_date=2026-02-12`

Filtros opcionales de variables:
- `temp_key`, `temp_keys`, `temp_keys[]`, `variables`, `variables[]`

### Reporte PDF (descarga)
- `GET /api/reports/temperatures/pdf?user_ids=123&from_date=2026-02-01&to_date=2026-02-12`

Importante:
- El endpoint PDF usa internamente `http://127.0.0.1:5000` para renderizar la vista antes de exportar.
- Si cambias host/puerto o corres en contenedores con red distinta, puede requerir ajuste.

## 9. Dependencias principales
- `flask`: API HTTP.
- `flask-cors`: CORS para frontend.
- `requests`: consumo API GPSGate.
- `python-dotenv`: carga `.env`.
- `pytz`: conversion de zonas horarias.
- `matplotlib`: modo servidor (`Agg`) para render headless.
- `playwright`: generacion de PDF con Chromium.

## 10. Problemas comunes
- Error de token/app/group al iniciar:
  - Verifica `.env` y que el token tenga permisos en GPSGate.
- PDF falla:
  - Ejecuta `python -m playwright install chromium`.
  - Revisa que el backend este accesible en `127.0.0.1:5000`.
- Respuestas vacias:
  - Verifica `user_id`, rango de fechas y existencia de tracks en GPSGate.

## 11. Flujo resumido
```text
Frontend -> /api/* -> Flask -> GPSGate API -> Flask -> JSON
Frontend -> /api/reports/temperatures/pdf -> Flask -> Playwright -> PDF
```
