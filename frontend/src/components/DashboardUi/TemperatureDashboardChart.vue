<template>
    <section
        class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden transition-all hover:shadow-md">
        <header
            class="px-6 py-4 bg-slate-50/50 border-b border-slate-100 flex flex-wrap items-center justify-between gap-4">
            <div>
                <h2 class="text-sm font-bold text-slate-800 flex items-center gap-2">
                    <span class="w-2 h-4 bg-blue-600 rounded-full"></span>
                    Monitoreo Térmico
                </h2>
                <p class="text-[11px] text-slate-500 font-medium mt-0.5">
                    {{ devices.length }} unidades activas • {{ totalPoints }} registros
                </p>
            </div>

            <div class="flex items-center gap-1.5 bg-white p-1 rounded-lg border border-slate-200">
                <span
                    class="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-50 rounded-md">
                    {{ prettyType }}
                </span>
            </div>
        </header>

        <div class="p-6">
            <!-- LOADING / SIN DATA / SIN VARIABLES -->
            <div v-if="loading || !data.length || !hasSelectedTemps"
                class="h-[400px] flex flex-col items-center justify-center border-2 border-dashed border-slate-100 rounded-2xl bg-slate-50/30">
                <template v-if="loading">
                    <div class="relative">
                        <div class="w-10 h-10 border-4 border-blue-100 border-t-blue-600 rounded-full animate-spin">
                        </div>
                    </div>
                    <p class="text-sm font-semibold text-slate-600 mt-4">Sincronizando telemetría...</p>
                </template>

                <template v-else-if="!data.length">
                    <div class="text-center">
                        <div
                            class="bg-slate-100 p-4 rounded-full w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 text-slate-400" fill="none"
                                viewBox="0 0 24 24" stroke="currentColor">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                            </svg>
                        </div>
                        <p class="text-sm font-bold text-slate-700">No hay lecturas disponibles</p>
                        <p class="text-xs text-slate-500 mt-1">Ajusta los filtros para visualizar la serie temporal.</p>
                    </div>
                </template>

                <template v-else>
                    <div class="text-center">
                        <div
                            class="bg-slate-100 p-4 rounded-full w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 text-slate-400" fill="none"
                                viewBox="0 0 24 24" stroke="currentColor">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                        </div>
                        <p class="text-sm font-bold text-slate-700">Seleccione una variable</p>
                        <p class="text-xs text-slate-500 mt-1">Seleccione una variable para poder observar datos.</p>
                    </div>
                </template>
            </div>

            <!-- CHART + CARRUSEL -->
            <div v-else class="space-y-4">
                <!-- Carrusel header -->
                <div v-if="devices.length > 1" class="flex items-center justify-between gap-2">
                    <button type="button" class="h-9 px-3 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 transition text-[12px] font-semibold text-slate-700
                   disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer" :disabled="currentIndex === 0"
                        @click="prevSlide">
                        ‹ Anterior
                    </button>

                    <div class="text-center">
                        <p class="text-[12px] font-bold text-slate-800">
                            {{ currentDeviceLabel }}
                        </p>
                        <p class="text-[11px] text-slate-500">
                            {{ currentIndex + 1 }} / {{ devices.length }}
                        </p>
                    </div>

                    <button type="button" class="h-9 px-3 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 transition text-[12px] font-semibold text-slate-700
                   disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
                        :disabled="currentIndex === devices.length - 1" @click="nextSlide">
                        Siguiente ›
                    </button>
                </div>

                <!-- Canvas -->
                <div class="relative w-full h-[400px]">
                    <canvas ref="canvasEl"></canvas>
                </div>

                <!-- Dots -->
                <div v-if="devices.length > 1" class="flex items-center justify-center gap-1.5">
                    <button v-for="(d, i) in devices" :key="`dot-${i}`" type="button"
                        class="h-2.5 w-2.5 rounded-full transition cursor-pointer"
                        :class="i === currentIndex ? 'bg-blue-600' : 'bg-slate-300 hover:bg-slate-400'" @click="goTo(i)"
                        :title="d" />
                </div>


            </div>
        </div>
    </section>
</template>

<script setup>
import { ref, watch, onBeforeUnmount, nextTick, computed } from "vue"
import Chart from "chart.js/auto"

const props = defineProps({
    data: { type: Array, default: () => [] },
    tempType: { type: String, default: "temperatura_1" }, // single o "all"
    tempTypes: { type: Array, default: null },            // checklist cuando tempType === "all"
    loading: { type: Boolean, default: false }
})

const MAX_TEMPS = 4

const canvasEl = ref(null)
let chart = null

const totalPoints = computed(() => (props.data || []).length)

/* =========================
   Devices (carrusel)
========================= */
const devices = computed(() => {
    const set = new Set()
    for (const r of props.data || []) {
        const d = r?.dispositivo
        if (d) set.add(d)
    }
    return [...set]
})

const currentIndex = ref(0)
const currentDevice = computed(() => devices.value[currentIndex.value] || "")
const currentDeviceLabel = computed(() => currentDevice.value || "Desconocido")

function prevSlide() {
    currentIndex.value = Math.max(0, currentIndex.value - 1)
}
function nextSlide() {
    currentIndex.value = Math.min(devices.value.length - 1, currentIndex.value + 1)
}
function goTo(i) {
    currentIndex.value = i
}

/* =========================
   Keys seleccionadas (MAX 4)
========================= */
const selectedTempKeys = computed(() => {
    const t = props.tempType

    // single
    if (typeof t === "string" && t.startsWith("temperatura_")) return [t].slice(0, MAX_TEMPS)

    // all + checklist
    if (t === "all" && Array.isArray(props.tempTypes)) return props.tempTypes.slice(0, MAX_TEMPS)

    // fallback
    if (typeof t === "string" && t) return [t].slice(0, MAX_TEMPS)

    return []
})

const hasSelectedTemps = computed(() => selectedTempKeys.value.length > 0)

/* ✅ label: Temperatura N */
const mapLabel = (k) => {
    const s = String(k || "")
    const n = s.startsWith("temperatura_") ? s.split("_")[1] : ""
    return n ? `Temperatura ${n}` : s
}

const prettyType = computed(() => {
    if (!hasSelectedTemps.value) return "Sin variable"
    if (selectedTempKeys.value.length === 1) return mapLabel(selectedTempKeys.value[0])
    return `Varias (${selectedTempKeys.value.length})`
})

/* =========================
   Colores MUY distintos (solo 4)
   ✅ cada temperatura color distinto SIEMPRE
========================= */
const COLOR_BY_KEY = {
    temperatura_1: { border: "#EF4444", bg: "rgba(239, 68, 68, 0.12)" },   // rojo
    temperatura_2: { border: "#3B82F6", bg: "rgba(59, 130, 246, 0.12)" },  // azul
    temperatura_3: { border: "#22C55E", bg: "rgba(34, 197, 94, 0.12)" },   // verde
    temperatura_4: { border: "#F97316", bg: "rgba(249, 115, 22, 0.12)" }   // naranjo
}

function colorForKey(key, i) {
    // si llega temperatura_5+, cae a un color de los 4 (pero igual NO se graficará si respetas MAX_TEMPS)
    const fallback = Object.values(COLOR_BY_KEY)
    return COLOR_BY_KEY[key] || fallback[i % fallback.length]
}

/* =========================
   Helpers performance
========================= */
function buildIndexByFecha(rows) {
    const m = new Map()
    for (const r of rows) {
        const f = r?.fecha_hora
        if (!f) continue
        m.set(f, r) // si dup: último gana
    }
    return m
}

function toNumber(v) {
    if (v === null || v === undefined || v === "") return null
    const n = typeof v === "string" ? Number(v.replace(",", ".")) : Number(v)
    return Number.isFinite(n) ? n : null
}

/* =========================
   Create chart once
========================= */
async function ensureChart() {
    await nextTick()
    if (!canvasEl.value) return false

    if (!chart) {
        const ctx = canvasEl.value.getContext("2d")
        chart = new Chart(ctx, {
            type: "line",
            data: { labels: [], datasets: [] },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                normalized: true,
                animation: { duration: 180 },
                interaction: { mode: "index", intersect: false },
                plugins: {
                    legend: {
                        position: "top",
                        align: "end",
                        labels: {
                            usePointStyle: true,
                            pointStyle: "circle",
                            padding: 18,
                            font: { size: 11, weight: "600", family: "'Inter', sans-serif" },
                            color: "#475569"
                        }
                    },
                    tooltip: {
                        mode: "index",
                        intersect: false,
                        backgroundColor: "#1e293b",
                        titleFont: { size: 12, weight: "bold" },
                        bodyFont: { size: 12 },
                        padding: 12,
                        cornerRadius: 10,
                        displayColors: true,
                        callbacks: {
                            label: (item) => ` ${item.dataset.label}: ${item.raw}°C`
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { maxTicksLimit: 8, color: "#94a3b8", font: { size: 10, weight: "500" } }
                    },
                    y: {
                        border: { display: false },
                        grid: { color: "#f1f5f9" },
                        ticks: {
                            color: "#94a3b8",
                            font: { size: 10, weight: "500" },
                            callback: (v) => v + "°"
                        }
                    }
                }
            }
        })
    }

    return true
}

/* =========================
   Update chart (sin recrear)
========================= */
async function render() {
    if (!props.data?.length || !hasSelectedTemps.value || !currentDevice.value) {
        if (chart) {
            chart.data.labels = []
            chart.data.datasets = []
            chart.update("none")
        }
        return
    }

    const ok = await ensureChart()
    if (!ok || !chart) return

    const rows = (props.data || [])
        .filter((r) => (r?.dispositivo || "") === currentDevice.value)
        .slice()
        .sort((a, b) => new Date(a?.fecha_hora) - new Date(b?.fecha_hora))

    const labels = rows.map((r) => r?.fecha_hora).filter(Boolean)

    const uniqLabels = []
    let last = null
    for (const l of labels) {
        if (l !== last) uniqLabels.push(l)
        last = l
    }

    const index = buildIndexByFecha(rows)
    const keys = selectedTempKeys.value.slice(0, MAX_TEMPS)

    const datasets = keys.map((key, i) => {
        const color = colorForKey(key, i)

        const points = uniqLabels.map((l) => {
            const row = index.get(l)
            return row ? toNumber(row?.[key]) : null
        })

        return {
            label: mapLabel(key),
            data: points,
            showLine: true,
            borderColor: color.border,
            backgroundColor: color.bg,
            fill: false,          // ✅ líneas más claras con varias curvas
            borderWidth: 3,       // ✅ más visible
            tension: 0.35,
            spanGaps: true,
            pointRadius: 0,
            pointHoverRadius: 6,
            pointHoverBackgroundColor: color.border,
            pointHoverBorderColor: "#fff",
            pointHoverBorderWidth: 3
        }
    })

    chart.data.labels = uniqLabels
    chart.data.datasets = datasets
    chart.update("none")
}

/* =========================
   Watchers
========================= */
watch(
    () => [props.data, props.tempType, props.tempTypes, currentIndex.value],
    render,
    { deep: true, immediate: true }
)

watch(
    () => devices.value.join("|"),
    () => {
        currentIndex.value = 0
    }
)

onBeforeUnmount(() => chart?.destroy())
</script>
