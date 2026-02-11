<template>
  <div class="bg-white flex flex-col h-[calc(100vh-64px)]">
    <div class="flex-1 min-h-0">
      <div class="grid grid-cols-1 h-full min-h-0">
        <div class="flex flex-col min-h-0 overflow-y-auto">

          <!-- ✅ FILTROS (Tipo single + checklist multi sin romper TemperatureTable) -->
          <div class="px-4 sm:px-6 pb-4 pt-6 sm:pt-8 flex-none">
            <TemperatureFiltersCompact :patentes="patentes" :selectedPatentes="selectedPatentes" :fromDate="fromDate"
              :toDate="toDate" :loading="loading" :showType="true" :tempType="tempType" :tempTypes="tempTypes"
              :tempOptions="tempOptions" @update:selectedPatentes="selectedPatentes = $event"
              @update:fromDate="fromDate = $event" @update:toDate="toDate = $event" @update:tempType="tempType = $event"
              @update:tempTypes="tempTypes = $event" @buscar="buscar" @verInforme="verInforme"
              @limpiar="limpiarFiltros" />
          </div>

          <!-- TABLA -->
          <div class="p-4 sm:p-6 pt-0 flex-1 min-h-0">
            <TemperatureTable :data="resultadosFiltrados" :showDevice="selectedPatentes.length > 1" :loading="loading"
              :tempType="tempType" :tempTypes="tempType === 'all' ? tempTypes : null" />
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from "vue"
import { getPatentes, getTemperaturas } from "../api/temperatureApi"

import TemperatureFiltersCompact from "../components/DashboardUi/TemperatureDashboardFilters.vue"
import TemperatureTable from "../components/TemperaturasUi/TemperatureTable.vue"

const patentes = ref([])
const selectedPatentes = ref([])

const fromDate = ref("")
const toDate = ref("")

const resultados = ref([])
const loading = ref(false)

/**
 * ✅ tempType se mantiene STRING para no romper TemperatureTable
 * - "all" => todas (pero filtradas por checklist tempTypes)
 * - "temperatura_1" / "temperatura_2" / ...
 */
const tempType = ref("all")

/**
 * ✅ tempTypes = checklist multi (variables activas cuando tempType === "all")
 * - Por defecto: todas activas
 */
const tempTypes = ref([])

/**
 * ✅ Opciones del dropdown (dinámicas según lo que llega desde la API)
 * Siempre incluye "Todas".
 */
const tempOptions = ref([{ value: "all", label: "Todas" }])

onMounted(async () => {
  patentes.value = await getPatentes()
})

/* =========================
   UTIL: detectar keys temp en data
========================= */
const detectTempKeysFromRows = (rows) => {
  const set = new Set()
  for (const r of rows || []) {
    if (!r) continue
    for (const k of Object.keys(r)) {
      if (typeof k === "string" && k.startsWith("temperatura_")) set.add(k)
    }
  }
  return [...set].sort((a, b) => {
    const na = Number(a.split("_")[1] || 0)
    const nb = Number(b.split("_")[1] || 0)
    return na - nb
  })
}

/* =========================
   BUSCAR
   ✅ aplanar row.temperaturas => root
   ✅ setea dropdown + checklist (todas activas)
========================= */
const buscar = async () => {
  if (!selectedPatentes.value.length || !fromDate.value || !toDate.value) return

  loading.value = true
  try {
    const responses = await Promise.all(
      selectedPatentes.value.map((p) =>
        getTemperaturas(p.user_id, fromDate.value, toDate.value).then((data) =>
          (data || []).map((row) => {
            const dyn =
              row?.temperaturas && typeof row.temperaturas === "object"
                ? row.temperaturas
                : {}

            return {
              ...row,
              ...dyn, // ✅ temperatura_1/2/3... quedan en root
              dispositivo: p.surname
            }
          })
        )
      )
    )

    const flat = responses.flat()
    resultados.value = flat

    // ✅ opciones dinámicas
    const keys = detectTempKeysFromRows(flat)
    tempOptions.value = [
      { value: "all", label: "Todas" },
      ...keys.map((k) => {
        const n = k.split("_")[1]
        return { value: k, label: n ? `Temperatura ${n}` : k }
      })
    ]

    // ✅ checklist por defecto: todas activas
    // si ya había selección, la respetamos SOLO si sigue existiendo; si no, activa todas.
    const current = Array.isArray(tempTypes.value) ? tempTypes.value : []
    const valid = current.filter((k) => keys.includes(k))
    tempTypes.value = valid.length ? valid : [...keys]

    // ✅ si el usuario tenía una temp seleccionada que ya no existe => vuelve a all
    if (tempType.value !== "all" && !keys.includes(tempType.value)) {
      tempType.value = "all"
    }
  } finally {
    loading.value = false
  }
}

/* =========================
   FILTRAR RESULTADOS
   - Si tempType === "all": aplica checklist tempTypes (oculta columnas no activas)
   - Si tempType !== "all": deja SOLO esa columna
   ✅ FIX: si tempType === "all" y tempTypes está vacío => eliminar TODAS las temperaturas
========================= */
const resultadosFiltrados = computed(() => {
  const t = tempType.value

  // ✅ "all" => aplica checklist
  if (!t || t === "all") {
    const enabledArr = Array.isArray(tempTypes.value) ? tempTypes.value : []
    const enabled = new Set(enabledArr)

    return (resultados.value || []).map((r) => {
      const out = { ...r }
      Object.keys(out).forEach((k) => {
        if (!String(k).startsWith("temperatura_")) return

        // ✅ si no hay ninguna seleccionada => borra TODAS
        if (enabledArr.length === 0) {
          delete out[k]
          return
        }

        // ✅ si hay seleccion => borra las no seleccionadas
        if (!enabled.has(k)) delete out[k]
      })
      return out
    })
  }

  // ✅ específica => deja solo esa
  return (resultados.value || []).map((r) => {
    const out = { ...r }
    Object.keys(out).forEach((k) => {
      if (String(k).startsWith("temperatura_") && k !== t) delete out[k]
    })
    return out
  })
})

/* =========================
   INFORME
   ✅ FIX: enviar params que el backend SÍ lee:
   - single: temp_key
   - multi:  temp_keys (repetido)
========================= */
const verInforme = () => {
  if (!selectedPatentes.value.length || !fromDate.value || !toDate.value) {
    alert("Debes seleccionar al menos una patente y un rango de fechas.")
    return
  }

  const params = new URLSearchParams()
  selectedPatentes.value.forEach((p) => params.append("user_ids", p.user_id))
  params.append("from_date", fromDate.value)
  params.append("to_date", toDate.value)

  // ✅ single => temp_key (ANTES: temp_type)
  if (tempType.value && tempType.value !== "all") {
    params.append("temp_key", tempType.value)
  }

  // ✅ multi => temp_keys (ANTES estaba comentado como temp_types)
  if (tempType.value === "all") {
    ; (tempTypes.value || []).forEach((k) => params.append("temp_keys", k))
    // Si prefieres estilo axios: params.append("temp_keys[]", k)
  }

  const baseUrl = import.meta.env.VITE_API_TEMPERATURAS_URL
  window.open(
    `${baseUrl}/api/reports/temperatures/view?${params.toString()}`,
    "_blank"
  )
}

/* =========================
   LIMPIAR
========================= */
const limpiarFiltros = () => {
  selectedPatentes.value = []
  fromDate.value = ""
  toDate.value = ""
  resultados.value = []
  tempType.value = "all"
  tempTypes.value = []
  tempOptions.value = [{ value: "all", label: "Todas" }]
}

watch([selectedPatentes, fromDate, toDate], () => {
  // opcional
})
</script>
