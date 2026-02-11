import axios from "axios"

const baseURL = (import.meta.env.VITE_API_TEMPERATURAS_URL || "").replace(/\/$/, "")

if (!baseURL) {
  console.error(
    "❌ VITE_API_TEMPERATURAS_URL está vacío. Crea frontend/.env(.local) con VITE_API_TEMPERATURAS_URL=http://localhost:5001 y reinicia Vite."
  )
}

const api = axios.create({
  baseURL,
  timeout: 10000,
  headers: { Accept: "application/json" }
})

/**
 * ✅ Serializa arrays como:
 * user_ids=965&user_ids=966
 * (sin brackets, sin comas)
 */
const paramsSerializer = (params = {}) => {
  const sp = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") return

    if (Array.isArray(value)) {
      value
        .filter((v) => v !== undefined && v !== null && v !== "")
        .forEach((v) => sp.append(key, String(v)))
      return
    }

    sp.append(key, String(value))
  })

  return sp.toString()
}

// =======================
// PATENTES
// =======================
export const getPatentes = async () => {
  try {
    const res = await api.get("/api/patentes", { params: { ts: Date.now() } })
    return Array.isArray(res.data) ? res.data : []
  } catch (err) {
    console.error("❌ getPatentes error:", {
      baseURL: api.defaults.baseURL,
      urlTried: `${api.defaults.baseURL}/api/patentes`,
      message: err?.message,
      status: err?.response?.status,
      data: err?.response?.data
    })
    return []
  }
}

/**
 * Helper: arma params de variables a partir de selección + rango
 * - selectedPatentes puede ser:
 *   a) [{user_id: 1}, {user_id: 2}]
 *   b) [1,2]
 *   c) ["1","2"]
 */
const buildVariablesParams = ({ selectedPatentes, fromDate, toDate } = {}) => {
  const list = Array.isArray(selectedPatentes) ? selectedPatentes : []
  const ids = list
    .map((p) => (typeof p === "object" ? p?.user_id : p))
    .filter((v) => v !== undefined && v !== null && String(v).length > 0)
    .map((v) => Number(v))
    .filter((n) => Number.isFinite(n))

  // ✅ si no hay selección o no hay rango, NO pedimos variables
  if (!ids.length || !fromDate || !toDate) return null

  // ✅ 1 patente => user_id
  if (ids.length === 1) return { user_id: ids[0], from_date: fromDate, to_date: toDate }

  // ✅ varias patentes => user_ids (repetido)
  return { user_ids: ids, from_date: fromDate, to_date: toDate }
}

// =======================
// VARIABLES (para dropdown dinámico)
// =======================
// ✅ Soporta 2 modos:
// 1) ctx: { selectedPatentes, fromDate, toDate }
// 2) directo: { user_ids, user_id, from_date, to_date }
export const getTemperaturasVariables = async (input = {}) => {
  // --- MODO DIRECTO (como tu componente) ---
  const hasDirect =
    (Object.prototype.hasOwnProperty.call(input, "user_ids") ||
      Object.prototype.hasOwnProperty.call(input, "user_id")) &&
    Object.prototype.hasOwnProperty.call(input, "from_date") &&
    Object.prototype.hasOwnProperty.call(input, "to_date")

  let query = null

  if (hasDirect) {
    const userIds = Array.isArray(input.user_ids) ? input.user_ids : null
    query = {
      ...(userIds ? { user_ids: userIds } : {}),
      ...(input.user_id ? { user_id: input.user_id } : {}),
      from_date: input.from_date,
      to_date: input.to_date
    }
  } else {
    // --- MODO ctx (como lo tenías) ---
    query = buildVariablesParams(input)
  }

  // ✅ sin selección/rango => dropdown vacío
  if (!query) return []

  // ✅ dejamos 1 ruta (tu backend es /api/temperaturas/variables)
  const path = "/api/temperaturas/variables"

  try {
    const params = { ts: Date.now(), ...query }

    console.log("🔎 getTemperaturasVariables", {
      baseURL: api.defaults.baseURL,
      path,
      params
    })

    const res = await api.get(path, { params, paramsSerializer })
    return Array.isArray(res.data) ? res.data : []
  } catch (err) {
    console.error("❌ getTemperaturasVariables error:", {
      baseURL: api.defaults.baseURL,
      fullUrl: `${api.defaults.baseURL}${path}`,
      message: err?.message,
      status: err?.response?.status,
      data: err?.response?.data
    })
    return []
  }
}

// =======================
// TEMPERATURAS
// =======================
export const getTemperaturas = async (userId, fromDate, toDate, opts = {}) => {
  const res = await api.get("/api/temperaturas", {
    params: {
      user_id: userId,
      from_date: fromDate,
      to_date: toDate,
      ...(opts.order ? { order: opts.order } : {}),
      ...(opts.include_keys ? { include_keys: 1 } : {})
    },
    paramsSerializer
  })
  return res.data
}

// =======================
// INFORME (VIEW HTML) - URL para abrir en nueva pestaña
// =======================
export const buildInformeTemperaturasViewUrl = (userIds, fromDate, toDate) => {
  const params = new URLSearchParams()
  userIds.forEach((id) => params.append("user_ids", id))
  params.append("from_date", fromDate)
  params.append("to_date", toDate)

  return `${baseURL}/api/reports/temperatures/view?${params.toString()}`
}

// =======================
// INFORME PDF - GET (NO POST)
// =======================
export const generarInformeTemperaturasPdf = async (userIds, fromDate, toDate) => {
  const res = await api.get("/api/reports/temperatures/pdf", {
    params: {
      user_ids: userIds,
      from_date: fromDate,
      to_date: toDate
    },
    paramsSerializer,
    responseType: "blob"
  })
  return res.data
}
