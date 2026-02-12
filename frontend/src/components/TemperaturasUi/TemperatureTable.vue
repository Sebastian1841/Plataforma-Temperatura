<template>
  <div class="space-y-2">

    <!-- ✅ CONTROLES + PAGINACIÓN EN 1 SOLA FILA -->
    <div v-if="data.length" class="sticky top-0 z-20
             bg-white/90 backdrop-blur
             border border-gray-200 rounded-lg
             px-2.5 sm:px-3 py-2">
      <div class="flex items-center justify-between gap-2 text-[12px] text-gray-700">

        <!-- IZQ: page size -->
        <div class="flex items-center gap-2">
          <span class="text-gray-500">Mostrar</span>

          <select v-model.number="pageSize" class="h-7 px-2 rounded-md bg-white
                   border border-gray-200
                   text-[12px]
                   focus:outline-none focus:ring-1 focus:ring-[#102372]">
            <option :value="10">10</option>
            <option :value="25">25</option>
            <option :value="50">50</option>
            <option :value="100">100</option>
          </select>

          <span class="text-gray-500">reg.</span>
        </div>

        <!-- CENTRO: paginación -->
        <div v-if="totalPages > 1 && hasSelectedTemps" class="flex items-center justify-center gap-1 select-none">
          <button class="h-7 px-2 rounded-md text-[12px]
                   border border-gray-200 bg-white
                   hover:bg-gray-50 transition
                   disabled:opacity-40 disabled:cursor-not-allowed" :disabled="currentPage === 1"
            @click="currentPage--">
            ‹
          </button>

          <button v-for="page in visiblePages" :key="page" @click="currentPage = page" class="h-7 min-w-[28px] px-2 rounded-md text-[12px]
                   border border-gray-200 transition" :class="page === currentPage
                    ? 'bg-[#102372] text-white border-[#102372]'
                    : 'bg-white text-gray-700 hover:bg-gray-50'">
            {{ page }}
          </button>

          <button class="h-7 px-2 rounded-md text-[12px]
                   border border-gray-200 bg-white
                   hover:bg-gray-50 transition
                   disabled:opacity-40 disabled:cursor-not-allowed" :disabled="currentPage === totalPages"
            @click="currentPage++">
            ›
          </button>
        </div>

        <!-- DER: total -->
        <span class="text-gray-500 whitespace-nowrap">
          Total:
          <span class="text-gray-800 font-semibold">
            {{ sortedData.length }}
          </span>
        </span>

      </div>
    </div>

    <!-- ✅ SI HAY DATA PERO NO HAY VARIABLES SELECCIONADAS -->
    <div v-if="data.length && !hasSelectedTemps && !loading" class="text-center py-8 border border-dashed rounded-lg
             text-gray-600 bg-gray-50
             flex flex-col items-center gap-2">
      <span class="text-[12px] font-medium">
        Seleccione una variable para poder observar datos.
      </span>
    </div>

    <!-- TABLA (solo si hay temps seleccionadas) -->
    <div v-else-if="paginatedData.length && hasSelectedTemps"
      class="border border-gray-200 rounded-xl shadow-none overflow-hidden">
      <!-- ✅ Header de tabla + botón expandir -->
      <div class="flex items-center justify-end px-2.5 sm:px-3 py-2 bg-white border-b border-gray-100">
        <button type="button" v-if="hasSelectedTemps" @click="openExpand()" class="h-7 px-2.5 rounded-md text-[12px]
                 border border-gray-200 bg-white
                 hover:bg-gray-50 transition
                 flex items-center gap-1.5" title="Expandir tabla">
          <span class="text-gray-600">⤢</span>
          <span class="text-gray-700 font-medium">Expandir</span>
        </button>
      </div>

      <div class="max-h-[40vh] overflow-y-auto scroll-area">
        <table class="w-full bg-white">

          <thead class="text-[12px] uppercase tracking-wide sticky top-0 z-10">
            <tr class="bg-[#102372] text-white">

              <!-- ✅ CENTRADO -->
              <th v-if="showDevice" class="p-2.5 text-center font-semibold cursor-pointer select-none group"
                @click="setSort('dispositivo')">
                Dispositivo
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === 'dispositivo'
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

              <!-- ✅ CENTRADO -->
              <th class="p-2.5 text-center font-semibold cursor-pointer select-none group"
                @click="setSort('fecha_hora')">
                Fecha / Hora
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === 'fecha_hora'
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

              <!-- ✅ TEMPS DINÁMICAS (CENTRADO) -->
              <th v-for="k in tempKeys" :key="`th-${k}`"
                class="p-2.5 text-center font-semibold cursor-pointer select-none group whitespace-nowrap"
                @click="setSort(k)">
                {{ prettyTempLabel(k) }}
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === k
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

            </tr>
          </thead>

          <tbody>
            <tr v-for="(r, i) in paginatedData" :key="i"
              class="transition select-none even:bg-gray-50 hover:bg-[#102372]/5">

              <!-- ✅ CENTRADO -->
              <td v-if="showDevice" class="p-2.5 border-b border-gray-100 text-center">
                <span class="px-2 py-1 bg-[#102372] text-white rounded-md text-[11px] font-semibold inline-block">
                  {{ r.dispositivo }}
                </span>
              </td>

              <!-- ✅ CENTRADO -->
              <td class="p-2.5 border-b border-gray-100 text-center">
                <span class="px-2 py-1 bg-gray-100 rounded-md text-[11px] font-medium text-gray-700 inline-block">
                  {{ r.fecha_hora }}
                </span>
              </td>

              <!-- ✅ TEMPS DINÁMICAS (CENTRADO) -->
              <td v-for="k in tempKeys" :key="`td-${i}-${k}`" class="p-2.5 border-b border-gray-100 text-center">
                <span class="px-2.5 py-1 rounded-full text-[11px] font-semibold inline-block" :class="r[k] !== null && r[k] !== undefined
                  ? 'bg-[#102372]/10 text-[#102372]'
                  : 'bg-gray-100 text-gray-500'">
                  {{ (r[k] !== null && r[k] !== undefined) ? r[k] : 'Sin dato' }}
                </span>
              </td>

            </tr>
          </tbody>

        </table>
      </div>
    </div>

    <!-- ✅ MODAL EXPANDIDA (solo si hay temps seleccionadas) -->
    <teleport to="body">
      <div v-if="isExpanded && hasSelectedTemps"
        class="fixed inset-0 z-[9999] bg-black/40 backdrop-blur-sm flex items-center justify-center p-3 sm:p-6"
        @click.self="closeExpand()">
        <div
          class="w-full max-w-[1200px] h-[85vh] bg-white rounded-2xl border border-gray-200 shadow-xl overflow-hidden flex flex-col">
          <!-- Header modal -->
          <div class="flex items-center justify-between px-4 py-3 border-b border-gray-100 bg-white">
            <div class="flex items-center gap-2">
              <span class="h-2 w-2 rounded-full bg-[#102372]"></span>
              <p class="text-sm font-bold text-gray-800">Tabla de Temperaturas</p>
              <span class="text-[12px] text-gray-500">({{ sortedData.length }} registros)</span>
            </div>

            <button type="button" @click="closeExpand()" class="h-8 px-3 rounded-lg text-[12px]
                     border border-gray-200 bg-white
                     hover:bg-gray-50 transition font-semibold text-gray-700">
              Cerrar ✕
            </button>
          </div>

          <div class="flex-1 min-h-0 overflow-y-auto scroll-area">
            <table class="w-full bg-white">

              <thead class="text-[12px] uppercase tracking-wide sticky top-0 z-10">
                <tr class="bg-[#102372] text-white">

                  <!-- ✅ CENTRADO -->
                  <th v-if="showDevice" class="p-2.5 text-center font-semibold cursor-pointer select-none group"
                    @click="setSort('dispositivo')">
                    Dispositivo
                    <span class="ml-1 opacity-0 group-hover:opacity-100">
                      {{ sortKey === 'dispositivo'
                        ? (sortDirection === 'asc' ? '▲' : '▼')
                        : '▲' }}
                    </span>
                  </th>

                  <!-- ✅ CENTRADO -->
                  <th class="p-2.5 text-center font-semibold cursor-pointer select-none group"
                    @click="setSort('fecha_hora')">
                    Fecha / Hora
                    <span class="ml-1 opacity-0 group-hover:opacity-100">
                      {{ sortKey === 'fecha_hora'
                        ? (sortDirection === 'asc' ? '▲' : '▼')
                        : '▲' }}
                    </span>
                  </th>

                  <!-- ✅ TEMPS DINÁMICAS (CENTRADO) -->
                  <th v-for="k in tempKeys" :key="`th-expanded-${k}`"
                    class="p-2.5 text-center font-semibold cursor-pointer select-none group whitespace-nowrap"
                    @click="setSort(k)">
                    {{ prettyTempLabel(k) }}
                    <span class="ml-1 opacity-0 group-hover:opacity-100">
                      {{ sortKey === k
                        ? (sortDirection === 'asc' ? '▲' : '▼')
                        : '▲' }}
                    </span>
                  </th>

                </tr>
              </thead>

              <tbody>
                <tr v-for="(r, i) in sortedData" :key="`expanded-${i}`"
                  class="transition select-none even:bg-gray-50 hover:bg-[#102372]/5">

                  <!-- ✅ CENTRADO -->
                  <td v-if="showDevice" class="p-2.5 border-b border-gray-100 text-center">
                    <span class="px-2 py-1 bg-[#102372] text-white rounded-md text-[11px] font-semibold inline-block">
                      {{ r.dispositivo }}
                    </span>
                  </td>

                  <!-- ✅ CENTRADO -->
                  <td class="p-2.5 border-b border-gray-100 text-center">
                    <span class="px-2 py-1 bg-gray-100 rounded-md text-[11px] font-medium text-gray-700 inline-block">
                      {{ r.fecha_hora }}
                    </span>
                  </td>

                  <!-- ✅ TEMPS DINÁMICAS (CENTRADO) -->
                  <td v-for="k in tempKeys" :key="`td-expanded-${i}-${k}`"
                    class="p-2.5 border-b border-gray-100 text-center">
                    <span class="px-2.5 py-1 rounded-full text-[11px] font-semibold inline-block" :class="r[k] !== null && r[k] !== undefined
                      ? 'bg-[#102372]/10 text-[#102372]'
                      : 'bg-gray-100 text-gray-500'">
                      {{ (r[k] !== null && r[k] !== undefined) ? r[k] : 'Sin dato' }}
                    </span>
                  </td>

                </tr>
              </tbody>

            </table>
          </div>
        </div>
      </div>
    </teleport>

    <!-- SIN DATOS / LOADING -->
    <div v-if="!data.length" class="text-center py-6 border border-dashed rounded-lg
             text-gray-500 bg-gray-50
             flex flex-col items-center gap-2">
      <template v-if="loading">
        <span class="w-7 h-7 border-2 border-gray-400 border-t-transparent rounded-full animate-spin"></span>
        <span class="text-[12px] font-medium text-gray-600">Cargando datos...</span>
      </template>
      <template v-else>
        <span class="text-[12px]">Sin resultados disponibles</span>
      </template>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue"

const props = defineProps({
  data: { type: Array, default: () => [] },
  showDevice: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },

  // ✅ compat (modo antiguo)
  tempType: { type: String, default: "" },

  // ✅ NUEVO: checklist real (ej: ["temperatura_1","temperatura_2"])
  // si viene [] => no mostrar tabla y mostrar mensaje
  tempTypes: { type: Array, default: null },

  // ✅ opcional: si quieres forzar "mostrar todas"
  showAllTemps: { type: Boolean, default: false }
})

/* ===== EXPAND ===== */
const isExpanded = ref(false)

const openExpand = () => {
  currentPage.value = 1
  isExpanded.value = true
}

const closeExpand = () => {
  isExpanded.value = false
}

/* ===== TEMPS DINÁMICAS ===== */
const allTempKeys = computed(() => {
  const set = new Set()
  for (const row of props.data || []) {
    if (!row) continue
    for (const k of Object.keys(row)) {
      if (typeof k === "string" && k.startsWith("temperatura_")) set.add(k)
    }
  }
  return [...set].sort((a, b) => {
    const na = Number(a.split("_")[1] || 0)
    const nb = Number(b.split("_")[1] || 0)
    return na - nb
  })
})

const tempKeys = computed(() => {
  if (props.showAllTemps) return allTempKeys.value

  // ✅ modo checklist (nuevo)
  if (Array.isArray(props.tempTypes)) {
    if (props.tempTypes.length === 0) return []
    const selected = new Set(props.tempTypes)
    return allTempKeys.value.filter((k) => selected.has(k))
  }

  // ✅ modo antiguo (string)
  if (typeof props.tempType === "string" && props.tempType && allTempKeys.value.includes(props.tempType)) {
    return [props.tempType]
  }

  return allTempKeys.value
})

const hasSelectedTemps = computed(() => {
  // si existen columnas temperatura_*
  if (allTempKeys.value.length) return tempKeys.value.length > 0
  // si no hay columnas de temps en data, no bloqueamos render
  return true
})

const prettyTempLabel = (key) => {
  const n = String(key).split("_")[1]
  return n ? `Temperatura ${n}` : "Temperatura"
}

/* ===== SORT ===== */
const sortKey = ref("fecha_hora")
const sortDirection = ref("asc")

const setSort = (key) => {
  if (sortKey.value === key) {
    sortDirection.value = sortDirection.value === "asc" ? "desc" : "asc"
  } else {
    sortKey.value = key
    sortDirection.value = "asc"
  }
}

// ✅ si cambia checklist: si queda 1 sola => ordena por esa; si no => fecha
watch(
  () => props.tempTypes,
  (arr) => {
    if (props.showAllTemps) return
    if (!Array.isArray(arr)) return

    if (arr.length === 1) {
      sortKey.value = arr[0]
      sortDirection.value = "asc"
    } else {
      sortKey.value = "fecha_hora"
      sortDirection.value = "asc"
    }
  },
  { deep: true, immediate: true }
)

// ✅ mantener comportamiento antiguo con tempType (solo si no hay checklist)
watch(
  () => props.tempType,
  (v) => {
    if (props.showAllTemps) return
    if (Array.isArray(props.tempTypes)) return

    const s = typeof v === "string" ? v : ""
    if (s && s.startsWith("temperatura_")) {
      sortKey.value = s
      sortDirection.value = "asc"
    } else {
      sortKey.value = "fecha_hora"
      sortDirection.value = "asc"
    }
  },
  { immediate: true }
)

/* ===== DATA ORDENADA ===== */
const sortedData = computed(() => {
  const key = sortKey.value
  const dir = sortDirection.value === "asc" ? 1 : -1

  return [...(props.data || [])].sort((a, b) => {
    let A = a?.[key]
    let B = b?.[key]

    if (key === "fecha_hora") {
      A = new Date(A).getTime()
      B = new Date(B).getTime()
    }

    if (typeof key === "string" && key.startsWith("temperatura_")) {
      A = A == null ? null : Number(A)
      B = B == null ? null : Number(B)
    }

    if (A == null && B == null) return 0
    if (A == null) return 1
    if (B == null) return -1

    if (A > B) return 1 * dir
    if (A < B) return -1 * dir
    return 0
  })
})

/* ===== PAGINACIÓN ===== */
const currentPage = ref(1)
const pageSize = ref(10)

const totalPages = computed(() =>
  Math.ceil(sortedData.value.length / pageSize.value)
)

const paginatedData = computed(() => {
  if (!hasSelectedTemps.value) return []
  const start = (currentPage.value - 1) * pageSize.value
  return sortedData.value.slice(start, start + pageSize.value)
})

const visiblePages = computed(() => {
  const pages = []
  const maxVisible = 5

  let start = Math.max(1, currentPage.value - 2)
  let end = Math.min(totalPages.value, start + maxVisible - 1)

  if (end - start < maxVisible - 1) {
    start = Math.max(1, end - maxVisible + 1)
  }

  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

watch(pageSize, () => (currentPage.value = 1))
watch(() => props.data, () => (currentPage.value = 1))
</script>

<style scoped>
.scroll-area::-webkit-scrollbar {
  width: 8px;
}

.scroll-area::-webkit-scrollbar-thumb {
  background: #c7d2fe;
  border-radius: 999px;
}

.scroll-area::-webkit-scrollbar-track {
  background: transparent;
}
</style>
