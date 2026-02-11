import { apiFetch } from "./api"

// ==========================
// OBTENER EMPRESAS
// ==========================
export async function fetchEmpresas() {
  const res = await apiFetch("/empresas/")

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "Error al obtener empresas")
  }

  return res.json()
}

// 👉 Alias para compatibilidad (FIX DEL ERROR)
export const getEmpresas = fetchEmpresas

// ==========================
// CREAR EMPRESA
// ==========================
export async function createEmpresa(payload) {
  const res = await apiFetch("/empresas/", {
    method: "POST",
    body: JSON.stringify(payload),
  })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "Error al crear empresa")
  }

  return res.json()
}

// ==========================
// EDITAR EMPRESA
// ==========================
export async function updateEmpresa(id, payload) {
  const res = await apiFetch(`/empresas/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "Error al actualizar empresa")
  }

  return res.json()
}

// ==========================
// ELIMINAR EMPRESA
// ==========================
export async function deleteEmpresa(id) {
  const res = await apiFetch(`/empresas/${id}`, {
    method: "DELETE",
  })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || "Error al eliminar empresa")
  }

  return res.json()
}

// ==========================
// TOGGLE ESTADO
// ==========================
export async function toggleEmpresaEstado(id, is_active) {
  return updateEmpresa(id, { is_active })
}
