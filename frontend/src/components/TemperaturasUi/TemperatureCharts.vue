<template>
  <div class="space-y-6">

    <!-- SIN DATOS / LOADING -->
    <div
      v-if="!data.length"
      class="text-gray-600 text-sm bg-gray-50 border rounded-xl p-6 text-center shadow-sm
             flex flex-col items-center justify-center gap-3"
    >
      <template v-if="loading">
        <span class="w-7 h-7 border-2 border-gray-400 border-t-transparent rounded-full animate-spin"></span>
        <span class="font-medium">Cargando datos...</span>
      </template>

      <template v-else>
        <span class="italic">
          Seleccione patentes y rango de fechas para visualizar gráficos.
        </span>
      </template>
    </div>

    <!-- TARJETAS -->
    <div
      v-for="group in grouped"
      :key="group.dispositivo"
      class="rounded-2xl border border-gray-200 shadow-lg bg-white overflow-hidden"
    >

      <!-- HEADER -->
      <div class="bg-[#102372] text-white px-6 py-4 flex items-center justify-between">
        <h3 class="font-bold tracking-wide uppercase text-sm">
          {{ group.dispositivo }}
        </h3>

        <span class="text-xs bg-white/20 px-3 py-1 rounded-full">
          {{ group.rows.length }} registros
        </span>
      </div>

      <!-- BODY -->
      <div class="p-5">

        <!-- LEYENDA (UNA SOLA) -->
        <div class="flex gap-4 mb-4 text-sm select-none">
          <button
            class="flex items-center gap-2 cursor-pointer px-3 py-2 rounded-lg border transition shadow-sm
                   hover:bg-gray-100 active:scale-[.98]"
            @click="toggle(group.dispositivo)"
          >
            <span class="w-4 h-4 rounded-full border" style="background:#0B3C8C"></span>
            <span class="text-gray-700 font-medium">Temperatura</span>
          </button>
        </div>

        <!-- CANVAS -->
        <div class="bg-gray-50 border rounded-xl p-4">
          <canvas :id="`chart-${group.dispositivo}`" height="250"></canvas>
        </div>

      </div>

    </div>

  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted, shallowRef } from "vue"
import Chart from "chart.js/auto"

const props = defineProps({
  data: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false }
})

const grouped = ref([])
const charts = shallowRef({}) // no reactivo profundo

// =========================
// AGRUPAR
// =========================
const buildGroups = () => {
  const map = {}

  props.data.forEach(r => {
    if (!r?.dispositivo) return
    if (!map[r.dispositivo]) map[r.dispositivo] = []
    map[r.dispositivo].push(r)
  })

  grouped.value = Object.keys(map).map(k => ({
    dispositivo: k,
    rows: map[k].sort(
      (a, b) => new Date(a.fecha_hora) - new Date(b.fecha_hora)
    )
  }))
}

// =========================
// RENDER CHARTS
// =========================
const renderCharts = async () => {
  await nextTick()

  grouped.value.forEach(g => {
    const id = `chart-${g.dispositivo}`
    const canvas = document.getElementById(id)
    if (!canvas) return

    if (charts.value[id]) {
      charts.value[id].destroy()
      delete charts.value[id]
    }

    const labels = g.rows.map(r => String(r.fecha_hora || ""))

    const t1 = g.rows.map(r =>
      r.temperatura_1 == null ? null : Number(r.temperatura_1)
    )

    charts.value[id] = new Chart(canvas, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Temperatura",
            data: t1,
            borderColor: "#0B3C8C",
            backgroundColor: "#0B3C8C",
            borderWidth: 2,
            tension: 0,
            pointRadius: 0,
            pointHoverRadius: 3
          }
        ]
      },
      options: {
        responsive: true,
        animation: false,
        interaction: { mode: "nearest", intersect: false },

        plugins: {
          legend: { display: false },
          tooltip: {
            enabled: true,
            callbacks: {
              title: ctx => `Fecha: ${ctx[0].label}`,
              label: ctx =>
                `Temperatura: ${ctx.formattedValue} °C`
            }
          }
        },

        scales: {
          x: {
            ticks: {
              autoSkip: true,
              maxTicksLimit: 25,
              maxRotation: 45,
              minRotation: 45
            }
          },
          y: {
            beginAtZero: false,
            ticks: {
              callback: v => `${v} °C`
            }
          }
        }
      }
    })
  })
}

// =========================
// TOGGLE (UNA SOLA SERIE)
// =========================
const toggle = device => {
  const chart = charts.value[`chart-${device}`]
  if (!chart) return

  const ds = chart.data.datasets[0]
  ds.hidden = !ds.hidden
  chart.update("none")
}

// =========================
// WATCHERS
// =========================
watch(
  () => props.data,
  () => {
    buildGroups()
    renderCharts()
  }
)

onMounted(() => {
  buildGroups()
  renderCharts()
})
</script>
