<template>
  <div class="w-full min-h-screen bg-gray-100/80
           px-1 sm:px-2 lg:px-2 py-2
           overflow-y-auto">
    <div class="w-full max-w-none mx-auto flex flex-col gap-2">

      <!-- FILTROS -->
      <TemperatureDashboardFilters :patentes="patentes" :selectedPatentes="selectedPatentes" :fromDate="fromDate"
        :toDate="toDate" :tempType="tempType" :tempTypes="tempTypes" :tempOptions="tempOptions" :loading="loading"
        @update:selectedPatentes="selectedPatentes = $event" @update:fromDate="fromDate = $event"
        @update:toDate="toDate = $event" @update:tempType="tempType = $event" @update:tempTypes="tempTypes = $event"
        @buscar="buscar" @verInforme="verInforme" @limpiar="limpiar" />

      <!-- ✅ GRÁFICO GRANDE
           IMPORTANTE:
           - PASAMOS resultados COMPLETOS (sin borrar columnas)
           - El componente del chart decide qué variables dibujar según tempType/tempTypes
      -->
      <TemperatureDashboardChart :data="resultados" :tempType="tempType"
        :tempTypes="tempType === 'all' ? tempTypes : null" :loading="loading" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue"

import TemperatureDashboardFilters from "@/components/DashboardUi/TemperatureDashboardFilters.vue"
import TemperatureDashboardChart from "@/components/DashboardUi/TemperatureDashboardChart.vue"

import { getPatentes, getTemperaturas } from "@/api/temperatureApi"

const patentes = ref([])
const selectedPatentes = ref([])

const fromDate = ref("")
const toDate = ref("")

/**
 * ✅ tempType (string)
 * - "all" para modo checklist
 * - "temperatura_1", "temperatura_2", etc para single
 */
const tempType = ref("all")

/**
 * ✅ tempTypes (array) checklist multi
 * - cuando tempType === "all" manda cuáles están activas
 * - por defecto: se setea a todas las disponibles después de buscar()
 */
const tempTypes = ref([])

/**
 * ✅ opciones dinámicas (siempre incluye Todas)
 */
const tempOptions = ref([{ value: "all", label: "Todas" }])

const resultados = ref([])
const loading = ref(false)

onMounted(async () => {
  patentes.value = await getPatentes()
})

/* =========================
   UTIL: detectar keys temperatura_* en filas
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
   ✅ aplana row.temperaturas a root
   ✅ construye tempOptions dinámico
   ✅ checklist por defecto: todas activas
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

    // ✅ detecta keys reales que llegaron
    const keys = detectTempKeysFromRows(flat)

    // ✅ actualiza opciones
    tempOptions.value = [
      { value: "all", label: "Todas" },
      ...keys.map((k) => {
        const n = k.split("_")[1]
        return { value: k, label: n ? `Temperatura ${n}` : k }
      })
    ]

    // ✅ checklist: respeta selección previa si sigue vigente; si no, activa todas
    const current = Array.isArray(tempTypes.value) ? tempTypes.value : []
    const valid = current.filter((k) => keys.includes(k))
    tempTypes.value = valid.length ? valid : [...keys]

    // ✅ si estaba en single y esa ya no existe, vuelve a all
    if (tempType.value !== "all" && !keys.includes(tempType.value)) {
      tempType.value = "all"
    }
  } finally {
    loading.value = false
  }
}

/* =========================
   INFORME
   - single: manda temp_type
   - all: opcional mandar temp_types (si tu backend lo soporta)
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

  // ✅ single
  if (tempType.value && tempType.value !== "all") {
    params.append("temp_type", tempType.value)
  }

  // ✅ all (si el backend lo soporta)
  // if (tempType.value === "all") {
  //   (tempTypes.value || []).forEach((k) => params.append("temp_types", k))
  // }

  const baseUrl = import.meta.env.VITE_API_TEMPERATURAS_URL
  window.open(`${baseUrl}/api/reports/temperatures/view?${params.toString()}`, "_blank")
}

/* =========================
   LIMPIAR
========================= */
const limpiar = () => {
  selectedPatentes.value = []
  fromDate.value = ""
  toDate.value = ""
  tempType.value = "all"
  tempTypes.value = []
  resultados.value = []
  tempOptions.value = [{ value: "all", label: "Todas" }]
}

/**
 * ✅ OPCIONAL (recomendado): si cambias filtros manualmente,
 * puedes limpiar resultados para evitar mostrar datos viejos.
 * Lo dejo comentado por seguridad.
 */
watch([selectedPatentes, fromDate, toDate], () => {
  // resultados.value = []
})

/**
 * ✅ OPCIONAL (seguro): si estás en "all" y cambias a single,
 * NO tocamos tempTypes para no romper tu checklist.
 * Si quieres que al elegir single se “sincronice” tempTypes, descomenta:
 */
// watch(tempType, (v) => {
//   if (v && v !== "all" && typeof v === "string" && v.startsWith("temperatura_")) {
//     tempTypes.value = [v]
//   }
// })
</script>
