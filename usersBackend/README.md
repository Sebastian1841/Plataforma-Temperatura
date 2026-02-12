# Users Backend - API de Autenticacion, Usuarios y Empresas (Flask)

Backend Flask que gestiona:
- login,
- permisos por rol,
- CRUD de usuarios,
- CRUD de empresas,
- modulo temporal de mantenciones.

Esta documentacion esta orientada a la persona que recibe el codigo para que pueda levantarlo y entenderlo rapido.

## 1. Que hace este backend
- Expone APIs para autenticacion y administracion.
- Persiste datos en PostgreSQL usando SQLAlchemy.
- Inicializa automaticamente roles base y usuario admin al arrancar.
- Aplica seguridad por permisos en cada endpoint protegido.

## 2. Estructura de la carpeta
```text
usersBackend/
|-- app.py
|-- config.py
|-- extensions.py
|-- routes/
|   |-- auth.py
|   |-- users.py
|   |-- empresas.py
|   `-- mantenciones.py
|-- middlewares/
|   `-- auth_middleware.py
|-- services/
|   |-- auth_service.py
|   |-- user_service.py
|   |-- empresa_service.py
|   |-- permission_service.py
|   `-- seed_service.py
|-- repositories/
|-- models/
|-- requirements.txt
|-- Dockerfile
`-- README.md
```

## 3. Requisitos
- Python 3.10+
- pip
- PostgreSQL

## 4. Variables de entorno
Definir en entorno o archivo `.env` (si usas tu propio loader):

```env
DATABASE_URL=postgresql://roles_user:roles_pass@localhost:5432/users_auth_db
SECRET_KEY=tu_clave
FLASK_DEBUG=true
```

Notas:
- `DATABASE_URL` es obligatoria.
- En Docker Compose del repo ya viene configurada para contenedores.

## 5. Instalacion y ejecucion local
Desde `usersBackend/`:

```powershell
py -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
py app.py
```

Servidor:
- `http://localhost:5000`

## 6. Ejecucion con Docker
Desde la raiz del repo:

```powershell
docker compose up --build
```

Servicio esperado:
- `usersbackend` expuesto en `http://localhost:5000`

## 7. Flujo de autenticacion y permisos

### 7.1 Login
Endpoint:
- `POST /auth/login`

Body:
```json
{
  "username": "admin",
  "password": "admin123"
}
```

Respuesta:
- `user`
- `permissions` (permisos efectivos)

### 7.2 Autenticacion en requests protegidas
Este backend usa autenticacion por header:
- `X-User: <username>`

Middlewares:
- `require_auth`: valida usuario.
- `require_permission("permiso")`: valida usuario + permiso.

Importante:
- No usa JWT por ahora.
- Si no se envia `X-User`, responde `401`.

### 7.3 Permisos efectivos
Se calculan en `models/user.py`:
- permisos del rol
- mas `extra_permissions`
- menos `hidden_permissions`

Formula:
```text
(role.permissions + extra_permissions) - hidden_permissions
```

## 8. Endpoints principales

### Auth
- `POST /auth/login`

### Usuarios
- `GET /users/me`
- `GET /users`
- `POST /users`
- `PUT /users/<id>`
- `DELETE /users/<id>`

Permisos usados:
- `usuarios.ver`
- `usuarios.crear`
- `usuarios.editar`
- `usuarios.eliminar`

Reglas relevantes:
- username unico
- email unico
- rol valido
- un usuario no puede eliminarse a si mismo

### Empresas
- `GET /empresas/`
- `GET /empresas/<id>`
- `GET /empresas/tag/<tag>`
- `POST /empresas/`
- `PUT /empresas/<id>`
- `DELETE /empresas/<id>`

Permisos usados:
- `empresas.ver`
- `empresas.crear`
- `empresas.editar`
- `empresas.eliminar`

Reglas relevantes:
- `tag` solo numerico
- `tag` unico
- solo admin puede listar/crear/editar/eliminar globalmente

Nota tecnica importante:
- En el codigo actual, `empresas_bp` tiene `url_prefix="/empresas"` y ademas se registra con `url_prefix="/empresas"` en `app.py`.
- Si aparecen 404 en empresas, revisar si el prefijo efectivo queda duplicado (`/empresas/empresas/...`) segun tu configuracion final.

### Mantenciones (temporal/mock)
- `GET /empresas/<empresa_id>/mantenciones`
- `POST /empresas/<empresa_id>/mantenciones`

Estado:
- usa diccionario en memoria
- no persiste en base de datos
- se pierde al reiniciar

## 9. Seed automatico al iniciar
Al iniciar la app se ejecuta `seed_roles_and_admin()` y deja:
- Rol `admin`
- Rol `user`
- Empresa interna con `tag = "0"`
- Usuario administrador:
  - usuario: `admin`
  - password: `admin123`

## 10. Conexion con frontend
Frontend usa este backend para:
- login,
- dashboard,
- usuarios,
- empresas.

Variable esperada en frontend:
- `VITE_API_URL=http://localhost:5000`

El frontend envia `X-User` en requests autenticadas (archivo `frontend/src/services/api.js`).

## 11. Problemas comunes
- `ModuleNotFoundError`:
  - instalar dependencias con `pip install -r requirements.txt`.
- Error de DB al iniciar:
  - revisar `DATABASE_URL` y que PostgreSQL este levantado.
- `401 No autenticado`:
  - falta header `X-User` o username inexistente.
- `403 No autorizado`:
  - el usuario no tiene el permiso requerido.

## 12. Mejoras pendientes sugeridas
- Migrar autenticacion a JWT.
- Migrar mantenciones mock a persistencia real.
- Agregar tests automatizados (unitarios e integracion).
