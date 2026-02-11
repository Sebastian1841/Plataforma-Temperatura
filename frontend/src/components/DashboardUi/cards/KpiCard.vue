<template>
  <div class="relative rounded-xl border p-6 bg-white shadow-md
           flex flex-col justify-between min-h-[190px]" :class="borderClass">
    <!-- 🔧 ICONO LLAVE (solo mantenciones) -->
    <div v-if="showWrench" class="absolute top-3 right-3">
      <svg width="22" height="22" viewBox="0 0 24 24" :fill="loaderColor" aria-hidden="true">
        <!-- Spanner / llave de tuercas (pro, legible, simétrica visualmente) -->
        <path
          d="M21.7 6.3a6.5 6.5 0 0 1-8.8 8.8l-6.8 6.8a2 2 0 0 1-2.8-2.8l6.8-6.8a6.5 6.5 0 0 1 8.8-8.8l-2.8 2.8 2.6 2.6 2.8-2.8z" />
        <!-- hueco del mango -->
        <circle cx="5.2" cy="18.8" r="1.2" fill="#ffffff" opacity="0.9" />
      </svg>
    </div>


    <!-- LABEL -->
    <p class="text-sm font-medium text-gray-600 mb-2">
      {{ label }}
    </p>

    <!-- CONTENIDO CENTRAL -->
    <div class="flex-1 flex items-center justify-center">
      <!-- LOADER -->
      <TruckLoader v-if="loading" :color="loaderColor" class="my-4" />

      <!-- VALOR -->
      <p v-else class="text-4xl font-bold" :class="textClass">
        {{ value }}
      </p>
    </div>

    <!-- DESCRIPCIÓN -->
    <p class="text-sm text-gray-400 mt-3">
      {{ description }}
    </p>
  </div>
</template>

<script setup>
import { computed } from "vue"
import TruckLoader from "@/components/DashboardUi/cards/TruckLoader.vue"

const props = defineProps({
  label: String,
  value: Number,
  description: String,
  tone: String,
  loading: Boolean
})

const colors = {
  success: "#16a34a", // verde
  warning: "#eab308", // amarillo
  danger: "#dc2626",  // rojo
  neutral: "#6b7280"
}

const styles = {
  neutral: {
    text: "text-gray-900",
    border: "border-gray-300"
  },
  success: {
    text: "text-green-600",
    border: "border-green-400"
  },
  warning: {
    text: "text-yellow-600",
    border: "border-yellow-400"
  },
  danger: {
    text: "text-red-600",
    border: "border-red-400"
  }
}

const textClass = computed(() => styles[props.tone].text)
const borderClass = computed(() => styles[props.tone].border)
const loaderColor = computed(() => colors[props.tone])

/* 🔧 mostrar llave solo en mantenciones */
const showWrench = computed(() =>
  ["success", "warning", "danger"].includes(props.tone)
)
</script>