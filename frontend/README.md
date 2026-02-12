# Frontend - Modulo de Temperaturas (Vue 3 + Vite)

Este proyecto es el frontend web del sistema. Incluye:
- login y control de acceso por rol,
- vistas admin (empresas, usuarios, dashboard),
- modulo de temperaturas (tabla, filtros, reporte).

Este README esta pensado para entrega tecnica: instalacion rapida, flujo funcional y conexion con backend.

## 1. Stack
- Vue 3
- Vite
- Vue Router
- Tailwind CSS
- Axios + Fetch

## 2. Estructura principal
```text
frontend/
|-- src/
|   |-- Views/            # pantallas principales
|   |-- components/       # componentes UI
|   |-- router/           # rutas y guardias
|   |-- services/         # servicios para backend users/auth
|   |-- api/              # servicios para backend temperaturas
|   |-- stores/           # estado (auth)
|   `-- composables/      # logica reutilizable
|-- public/
|-- package.json
|-- vite.config.js
`-- README.md
```

## 3. Requisitos
- Node.js 20+
- npm

## 4. Variables de entorno
Crear `.env` o `.env.local` en `frontend/`.

```env
# Backend usuarios/auth/admin
VITE_API_URL=http://localhost:5000

# Backend temperaturas/reportes
VITE_API_TEMPERATURAS_URL=http://localhost:5001
```

Importante:
- Este frontend usa DOS backends, no uno solo.
- Si falta `VITE_API_TEMPERATURAS_URL`, el modulo de temperaturas no funcionara.

## 5. Ejecucion local
Desde `frontend/`:

```bash
npm install
npm run dev
```

Servidor frontend:
- `http://localhost:5173`

## 6. Ejecucion con Docker
Desde `frontend/`:

```bash
docker build -t temperaturas-frontend .
docker run --rm -p 5173:5173 temperaturas-frontend
```

En entorno completo se recomienda levantar desde la raiz del repo:

```bash
docker compose up --build
```

## 7. Conexion con backend (explicacion clara)

### 7.1 Backend de usuarios/auth (usersBackend)
Base URL: `VITE_API_URL` (ejemplo `http://localhost:5000`)

Archivo principal de conexion:
- `src/services/api.js`

Servicios que lo usan:
- `src/services/authService.js`
  - `POST /auth/login`
- `src/services/dashboard.service.js`
  - `GET /dashboard/kpis`
- `src/services/empresaService.js`
  - `GET /empresas/`
  - `POST /empresas/`
  - `PUT /empresas/:id`
  - `DELETE /empresas/:id`
- `src/services/usersService.js`
  - `GET /users`
  - `POST /users`
  - `PUT /users/:id`
  - `DELETE /users/:id`

Detalle tecnico:
- `api.js` usa `fetch`.
- Incluye header `Content-Type: application/json`.
- Si existe usuario en `localStorage`, agrega `X-User` con `username`.

### 7.2 Backend de temperaturas (backend)
Base URL: `VITE_API_TEMPERATURAS_URL` (ejemplo `http://localhost:5001`)

Archivo principal de conexion:
- `src/api/temperatureApi.js`

Endpoints usados:
- `GET /api/patentes`
- `GET /api/temperaturas/variables`
- `GET /api/temperaturas`
- `GET /api/reports/temperatures/view`
- `GET /api/reports/temperatures/pdf`

Vista que consume este modulo:
- `src/Views/TemperaturasView.vue`

Detalle tecnico:
- `temperatureApi.js` usa `axios`.
- Serializa arreglos como query repetida:
  - `user_ids=965&user_ids=966`
- El reporte abre una URL HTML en nueva pestana y puede descargar PDF.

### 7.3 Resumen visual de integracion
```text
Navegador (Vue)
  -> VITE_API_URL (http://localhost:5000)
     -> usersBackend (auth, usuarios, empresas, dashboard)

Navegador (Vue)
  -> VITE_API_TEMPERATURAS_URL (http://localhost:5001)
     -> backend temperaturas (patentes, historico, reportes)
```

## 8. Rutas del frontend y control de acceso
Archivo: `src/router/index.js`

Publica:
- `/` (login)

Usuario empresa:
- `/app/:empresaId/dashboard`
- `/app/:empresaId/temperaturas`

Admin:
- `/admin`
- `/admin/empresas`
- `/admin/usuarios`
- `/admin/temperaturas`

Reglas del guard:
- Si requiere auth y no hay `user` en localStorage -> redirige a `/`.
- Si es admin, no puede entrar a rutas `/app`.
- Si la ruta lleva `:empresaId`, debe coincidir con `user.empresa.id`.
- Si la ruta exige rol admin, usuarios normales no pueden entrar.

## 9. Flujo de login (resumen)
1. Usuario inicia sesion en `/`.
2. Frontend llama `POST /auth/login` a `VITE_API_URL`.
3. Guarda `user` en `localStorage`.
4. Router redirige segun rol:
   - admin -> `/admin`
   - usuario empresa -> `/app/:empresaId/dashboard`

## 10. Problemas comunes
- Error de conexion al backend:
  - Revisar puertos y `.env`.
  - Verificar que corran ambos servicios (`5000` y `5001`).
- Login funciona pero temperaturas no:
  - Revisar `VITE_API_TEMPERATURAS_URL`.
- Temperaturas sin datos:
  - Validar que el backend de temperaturas tenga `.env` correcto y token GPSGate valido.

## 11. Referencias utiles
- Config de Vite y alias `@`: `vite.config.js`
- Config de rutas y guardias: `src/router/index.js`
- Cliente base users/auth: `src/services/api.js`
- Cliente temperaturas: `src/api/temperatureApi.js`

