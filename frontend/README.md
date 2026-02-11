# Mantenciones Frontend (Vue 3 + Vite)

Frontend de la plataforma de mantenciones. Este README explica la estructura, el flujo de autenticacion y, sobre todo, a que endpoints del backend apunta cada modulo para que puedas entender el sistema sin revisar archivo por archivo.

## Stack
- Vue 3 (SFC + script setup)
- Vite
- Vue Router
- Tailwind CSS

## Requisitos
- Node.js 20+
- npm

## Como ejecutar
```bash
npm install
npm run dev
```
El servidor se levanta en `0.0.0.0:5173` (ver `frontend/package.json`).

## Docker
```bash
docker build -t mantenciones-frontend .
docker run --rm -p 5173:5173 mantenciones-frontend
```
El `Dockerfile` ejecuta `npm run dev` y expone el puerto 5173.

## Variables de entorno
El cliente usa una URL base para el backend a traves de Vite:

- `VITE_API_URL`: base para `fetch` en `frontend/src/services/api.js`.

Ejemplo recomendado en `.env.local`:
```
VITE_API_URL=http://localhost:5000/api
```

## Integracion con Backend (mapa claro)
La comunicacion con el backend se concentra en `frontend/src/services/`.

### Base HTTP comun (fetch)
Archivo: `frontend/src/services/api.js`
- Usa `VITE_API_URL` como base.
- Agrega `Content-Type: application/json`.
- Si existe `localStorage.user.username`, agrega header `X-User` (el backend lo puede usar para identificar al usuario).

### Autenticacion
Archivo: `frontend/src/services/authService.js`
- `POST /auth/login`
- Body: `{ username, password }`
- Respuesta esperada (segun el frontend): `response.user` y `response.permissions`.
- Normalizacion: si `response.user.empresa` no existe, se usa `response.user.empresa_id`.
- Al autenticar se guarda `user` en `localStorage` via `authStore`.

### Dashboard (KPIs)
Archivo: `frontend/src/services/dashboard.service.js`
- `GET /dashboard/kpis`

### Empresas (admin)
Archivo: `frontend/src/services/empresaService.js`
- `GET /empresas/`
- `POST /empresas/`
- `PUT /empresas/:id`
- `DELETE /empresas/:id`

### Usuarios (admin)
Archivo: `frontend/src/services/usersService.js`
- `GET /users`
- `POST /users`
- `PUT /users/:id`
- `DELETE /users/:id`

### Mantenciones (servicio aislado, no conectado en UI)
Archivo: `frontend/src/services/mantenciones.service.js`
- BaseURL fija: `http://localhost:5000/api`
- `GET /empresas/:empresaId/mantenciones`
- `POST /empresas/:empresaId/mantenciones`
- `DELETE /empresas/:empresaId/mantenciones/:patente/:index`

Nota: La vista `frontend/src/Views/MantencionesView.vue` actualmente usa datos locales simulados y no llama a este servicio. Si quieres backend real, aqui se debe reemplazar la logica local por llamadas a `mantenciones.service.js` (y alinear la baseURL con `VITE_API_URL`).

## Rutas y control de acceso
Archivo: `frontend/src/router/index.js`

Rutas publicas:
- `/` Login

Rutas usuario empresa:
- `/app/:empresaId/dashboard`
- `/app/:empresaId/mantenciones`

Rutas admin:
- `/admin`
- `/admin/empresas`
- `/admin/usuarios`
- `/admin/mantenciones`

Guardias principales:
- Si la ruta requiere auth y no hay `localStorage.user` -> redirige a `/`.
- Si el rol es `admin`, no puede entrar a rutas `/app`.
- Si la ruta tiene `:empresaId` y no coincide con `user.empresa.id`, redirige a la ruta por rol.
- Si la ruta exige rol `admin` y el usuario no lo es, redirige a la ruta por rol.

## Estado de autenticacion y permisos
Archivo: `frontend/src/stores/authStore.js`
- El usuario se persiste en `localStorage` con la key `user`.
- `authStore.isAdmin()` usa `user.role.key === "admin"`.

Permisos:
Archivo: `frontend/src/composables/usePermissions.js`
- Lee `user.permissions` desde `localStorage`.
- Se usa en UI de usuarios para habilitar acciones.

## Estructura principal del proyecto
```
frontend/
  src/
    Views/                 # Pantallas principales (Login, Dashboard, Admin, etc.)
    components/            # UI modular (layout, tablas, modales)
    services/              # Llamadas al backend (fetch/axios)
    stores/                # Estado global (auth)
    composables/           # Hooks (dashboard, permisos)
    router/                # Rutas y guardias
```

## Puntos de configuracion rapida
1. `VITE_API_URL` en `.env.local` para apuntar al backend real.
2. `frontend/src/services/mantenciones.service.js` si quieres que las mantenciones dejen de ser simuladas.
3. `frontend/src/router/index.js` si cambian rutas o roles.

## Notas adicionales
- Se cargan imagenes externas en varios componentes (logo y fondos), por ejemplo en `frontend/src/Views/LoginAdmin.vue` y `frontend/src/components/Layout/AppHeader.vue`.
- Alias `@` apunta a `frontend/src` (ver `frontend/vite.config.js`).
