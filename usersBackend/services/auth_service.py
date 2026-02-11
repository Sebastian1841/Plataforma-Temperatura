"""
services/auth_service.py

Este servicio se encarga exclusivamente de la AUTENTICACIÓN de usuarios.

Responsabilidad:
- Validar credenciales (username + password).
- Retornar el usuario autenticado o `None` si las credenciales son inválidas.

⚠️ Importante:
- Este archivo NO maneja permisos.
- NO maneja tokens.
- NO maneja sesiones.
Eso se delega a middlewares y otros servicios.
"""

# Repositorio de usuarios
# Se utiliza para acceder a los datos persistidos
from repositories.user_repo import find_by_username


def authenticate(username: str, password: str):
    """
    Autentica a un usuario usando username y password.

    Flujo:
    1. Busca el usuario en la base de datos por username.
    2. Si no existe → retorna None.
    3. Si existe, valida la contraseña usando el método del modelo User.
    4. Si la contraseña es incorrecta → retorna None.
    5. Si todo es correcto → retorna el objeto User.
    """

    # 🔍 Buscar usuario por username
    # Delegación completa al repositorio
    user = find_by_username(username)

    # ❌ El usuario no existe en el sistema
    if not user:
        return None

    # ❌ La contraseña no coincide con el hash almacenado
    # La validación se realiza mediante el método del modelo User
    if not user.check_password(password):
        return None

    # ✅ Autenticación exitosa
    # Se retorna el usuario autenticado
    return user
