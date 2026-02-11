<template>
  <div
    class="flex flex-col gap-3
           sm:flex-row sm:items-center sm:justify-between"
  >
    <!-- FILTROS -->
    <div class="flex flex-col gap-2 sm:flex-row sm:items-center">

      <!-- BUSCADOR -->
      <div class="relative w-full sm:w-[420px]">
        <!-- ICONO BUSCAR -->
        <SvgIcon
          name="search"
          class="absolute left-3 top-1/2 -translate-y-1/2
                 w-4 h-4 text-gray-400 pointer-events-none"
        />

        <!-- INPUT -->
        <input
          :value="search"
          @input="$emit('update:search', $event.target.value)"
          type="text"
          placeholder="Buscar por nombre o correo…"
          class="w-full pl-10 pr-20 py-2
                 rounded-md border border-gray-300
                 text-sm
                 focus:outline-none
                 focus:ring-2 focus:ring-[#102372]/30
                 focus:border-[#102372]"
        />

        <!-- BOTÓN LIMPIAR -->
        <button
          v-if="search"
          type="button"
          @click="$emit('update:search', '')"
          class="absolute right-2 top-1/2 -translate-y-1/2
                 text-xs font-medium
                 text-gray-500 hover:text-[#102372]
                 px-2 py-1 rounded
                 hover:bg-gray-100 transition"
        >
          Limpiar
        </button>
      </div>

      <!-- EMPRESA -->
      <select
        :value="empresa"
        @change="$emit('update:empresa', $event.target.value)"
        class="px-3 py-2 rounded-md border border-gray-300
               text-sm bg-white
               focus:outline-none
               focus:ring-2 focus:ring-[#102372]/30
               focus:border-[#102372]"
      >
        <option value="">Todas las empresas</option>
        <option
          v-for="e in empresas"
          :key="e"
          :value="e"
        >
          {{ e }}
        </option>
      </select>
    </div>

    <!-- ACCIONES -->
    <slot />
  </div>
</template>

<script setup>
import SvgIcon from "@/components/icons/SvgIcon.vue"

defineProps({
  search: {
    type: String,
    default: ""
  },
  empresa: {
    type: String,
    default: ""
  },
  empresas: {
    type: Array,
    default: () => []
  }
})

defineEmits([
  "update:search",
  "update:empresa"
])
</script>
