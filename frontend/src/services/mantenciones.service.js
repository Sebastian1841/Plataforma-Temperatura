import axios from "axios"

const api = axios.create({
  baseURL: "http://localhost:5000/api",
  headers: {
    "Content-Type": "application/json"
  }
})

// ===============================
// GET mantenciones por empresa
// ===============================
export function getMantenciones(empresaId) {
  return api.get(`/empresas/${empresaId}/mantenciones`)
}

// ===============================
// POST nueva mantención
// ===============================
export function createMantencion(empresaId, payload) {
  return api.post(`/empresas/${empresaId}/mantenciones`, payload)
}

// ===============================
// DELETE mantención
// ===============================
export function deleteMantencion(empresaId, patente, index) {
  return api.delete(
    `/empresas/${empresaId}/mantenciones/${patente}/${index}`
  )
}
