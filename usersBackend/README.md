# Backend – Documentación Técnica para Desarrolladores

Este documento es la **documentación técnica oficial del backend**, pensada **exclusivamente para que otro desarrollador pueda entender, levantar y trabajar en el proyecto sin contexto previo**.

Aquí se explica:

* Qué hace el backend y a qué apunta
* Cómo está organizado el proyecto
* Cómo fluye una request de punta a punta
* Qué endpoints existen y cómo usarlos
* Qué reglas de negocio ya están implementadas
* Qué partes son definitivas y cuáles son temporales

No es documentación académica. Es **documentación de trabajo**.

---

## 🎯 ¿Qué es este backend?

Este backend es una **API REST en Flask** que centraliza:

* Autenticación de usuarios
* Autorización por roles y permisos
* Gestión de usuarios
* Gestión de empresas
* Un módulo inicial de mantenciones

El frontend **no toma decisiones críticas**.
Toda validación, seguridad y lógica vive aquí.

---

## 🧭 ¿A qué apunta el sistema?

El sistema apunta a:

* Tener control total de accesos desde backend
* Evitar lógica de permisos en frontend
* Ser escalable (más módulos, más roles, más reglas)
* Servir como backend base para aplicaciones empresariales

El frontend solo:

* Consume datos
* Muestra UI
* Respeta permisos entregados por la API

---

## 🧱 Estructura del proyecto

```
app.py                → entrypoint / app factory
config.py             → configuración por entorno
extensions.py         → extensiones compartidas (db)

models/               → modelos SQLAlchemy
repositories/         → acceso a datos (DAL)
services/             → lógica de negocio
middlewares/          → auth y permisos
routes/               → endpoints HTTP (Flask Blueprints)
seed/                 → inicialización de datos base
```

### Regla clave

* `routes` NO contiene lógica de negocio
* `services` NO sabe nada de HTTP
* `repositories` NO valida reglas

---

## 🔄 Flujo de una request

Ejemplo: `GET /users`

```
Frontend
  → /users
    → middleware (auth / permisos)
      → user_service
        → user_repo
          → DB
```

La respuesta vuelve en el orden inverso.

---

## 🔐 Autenticación

### Endpoint

```
POST /auth/login
```

### Qué hace

* Valida username y password
* Verifica hash
* Retorna usuario + permisos efectivos

### Nota para devs

No hay tokens todavía.
La autenticación actual se basa en el header:

```
X-User: username
```

Esto es intencional y fácil de cambiar luego.

---

## 🔑 Autorización por permisos

El acceso se controla por **permisos explícitos**.

Ejemplo:

```python
@require_permission("usuarios.crear")
def create_user():
    ...
```

Si el permiso no existe → 403.

Los permisos efectivos se calculan en:

* `User.get_effective_permissions()`

---

## 👤 Usuarios

### Usuario autenticado

```
GET /users/me
```

Endpoint clave para frontend.

Devuelve:

* Datos personales
* Empresa
* Rol
* Permisos efectivos

---

### CRUD de usuarios

```
GET    /users
POST   /users
PUT    /users/<id>
DELETE /users/<id>
```

### Reglas ya implementadas

* Username único
* Email único
* Rol validado
* No auto-eliminación

---

## 🏢 Empresas

### ¿Para qué sirve `empresa_id`?

El campo `empresa_id` es **clave en todo el sistema** y cumple varias funciones críticas:

#### 🎯 Propósito principal

`empresa_id` permite **asociar usuarios y datos a una empresa específica**, habilitando un modelo **multi‑empresa (multi‑tenant)** dentro del mismo backend.

Esto significa que:

* Un mismo sistema puede manejar **varias empresas**
* Cada usuario pertenece (o no) a una empresa
* Los datos pueden **aislarse por empresa**

---

#### 👤 En usuarios

En el modelo `User`:

* `empresa_id` indica **a qué empresa pertenece el usuario**
* Un usuario **admin** puede tener `empresa_id = NULL`
* Un usuario normal **siempre pertenece a una empresa**

Esto se usa para:

* Limitar qué empresa puede ver un usuario
* Filtrar datos automáticamente
* Aplicar reglas de acceso por contexto

---

#### 🔐 En autorización

`empresa_id` se utiliza para reglas como:

* Un usuario NO admin solo puede acceder a **su propia empresa**
* Un admin puede acceder a **todas las empresas**

Ejemplo de regla real:

* Si `current_user.empresa_id == empresa.id` → acceso permitido

Esto evita que un usuario vea información de otra empresa.

---

#### 🧱 En diseño del sistema

Gracias a `empresa_id`, el sistema queda preparado para:

* Múltiples clientes
* Escalamiento futuro
* Separación lógica de datos

En módulos futuros (ej: mantenciones reales, reportes, dispositivos),
**todos los datos deberían colgar de una empresa**.

---

#### 📌 Resumen

`empresa_id` es el **eje organizador del sistema**:

* Define contexto
* Controla acceso
* Permite multi‑empresa
* Evita fugas de información

Sin `empresa_id`, el sistema no podría escalar de forma segura.

---

### Endpoints de empresas

```
GET    /empresas
GET    /empresas/<id>
POST   /empresas
PUT    /empresas/<id>
DELETE /empresas/<id>
```

### Reglas

* Solo `admin` puede modificar
* Usuarios normales solo ven su empresa
* `app_id` se genera solo en backend

---

## 🛠 Mantenciones

### Estado actual

Módulo funcional **pero temporal**.

```
GET  /empresas/<empresa_id>/mantenciones
POST /empresas/<empresa_id>/mantenciones
```

* Persistencia en memoria
* Preparado para migrar a DB

---

## 🌱 Seed automático

Al iniciar la app:

* Se crean roles
* Se crea empresa SYSTEM
* Se crea usuario admin

Usuario inicial:

```
admin / admin123
```

---

## ⚙️ Configuración

Variables requeridas:

```
DATABASE_URL
SECRET_KEY
FLASK_DEBUG
```

---

## 🐳 Docker

```
docker build -t backend .
docker run -p 5000:5000 backend
```

---

## 📌 Para el próximo dev

Cosas listas:

* Seguridad
* Arquitectura
* CRUD base

Cosas pendientes:

* Tokens (JWT)
* Persistencia real de mantenciones
* Tests

Este backend está pensado para **seguir creciendo**, no para rehacerse.
