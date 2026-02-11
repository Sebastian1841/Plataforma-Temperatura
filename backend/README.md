# Backend - API de temperaturas (Flask)

API en Flask para consultar temperaturas desde GPSGate y generar reportes
(vista HTML y PDF) para el frontend.

## Requisitos
- Python 3.10+ y pip
- Token valido de GPSGate

## Configuracion
Crea un archivo `.env` en `backend/`:

```
GPSGATE_TOKEN=tu_token_aqui
FLASK_ENV=development
```

## Librerias y uso en el proyecto
- `flask`: servidor web y enrutamiento de la API.
- `flask-cors`: habilita CORS para que el frontend consuma `/api`.
- `requests`: cliente HTTP para consumir la API de GPSGate.
- `pytz`: zonas horarias y conversiones de fecha (utilidades).
- `python-dotenv`: carga variables de entorno desde `.env`.
- `matplotlib`: backend `Agg` para renderizar en entorno server (reportes).
- `playwright`: genera PDF con Chromium headless a partir de la vista HTML.

## Estructura y modulos
```
backend/
  app.py
  routes/
    temperature.py
    reports.py
  services/
    gpsgate.py
    reports/
      temperature_report.py
  utils/
  templates/
  static/
```

### Diagrama de modulos
```
app.py
  -> routes/temperature.py
       -> services/gpsgate.py
       -> utils/*
  -> routes/reports.py
       -> services/reports/temperature_report.py
            -> services/gpsgate.py
            -> templates/reports/*
       -> playwright (PDF)
```

### Flujo de datos (resumen)
```
Frontend -> /api -> Flask -> GPSGate API -> Flask -> JSON
Frontend -> /api/reports/... -> Flask -> HTML -> Playwright -> PDF
```

## Instalacion
```
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Ejecucion local
```
python app.py
```
Servidor en `http://localhost:5000`.

## Endpoints
- `GET /health` -> health check
- `GET /api/patentes` -> lista de dispositivos (user_id, surname)
- `GET /api/temperaturas?user_id=ID&from_date=YYYY-MM-DD&to_date=YYYY-MM-DD`
- `GET /api/temperaturas/actual` -> ultima lectura por patente
- `GET /api/reports/temperatures/view?user_ids=ID&from_date=YYYY-MM-DD&to_date=YYYY-MM-DD`
- `GET /api/reports/temperatures/pdf?user_ids=ID&from_date=YYYY-MM-DD&to_date=YYYY-MM-DD`

Nota: el PDF usa Playwright y genera el reporte tomando la URL del propio
backend en `http://127.0.0.1:5000`.

## Docker
Desde la raiz del repo:
```
docker compose up --build
```
