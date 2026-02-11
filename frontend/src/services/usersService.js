import { apiFetch } from "./api"

// ==========================
// OBTENER USUARIOS
// ==========================
export async function getUsers() {
  const res = await apiFetch("/users")

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "No autorizado")
  }

  return res.json()
}

// ==========================
// CREAR USUARIO
// ==========================
export async function createUser(payload) {
  const res = await apiFetch("/users", {
    method: "POST",
    body: JSON.stringify(payload)
  })

  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    throw new Error(data.error || "Error al crear usuario")
  }

  return data
}

// ==========================
// EDITAR USUARIO
// ==========================
export async function updateUser(userId, payload) {
  const res = await apiFetch(`/users/${userId}`, {
    method: "PUT",
    body: JSON.stringify(payload)
  })

  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    throw new Error(data.error || "Error al actualizar usuario")
  }

  return data
}

// ==========================
// ELIMINAR USUARIO 🔥
// ==========================
export async function deleteUser(userId) {
  const res = await apiFetch(`/users/${userId}`, {
    method: "DELETE"
  })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "Error al eliminar usuario")
  }

  return true
}
