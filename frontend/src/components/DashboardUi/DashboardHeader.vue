<template>
  <header
    class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between
           bg-white border border-gray-200 rounded-2xl
           px-5 py-4 shadow-sm"
  >
    <!-- TÍTULO -->
    <div class="space-y-0.5">
      <h1 class="text-lg sm:text-xl font-bold text-[#102372]">
        Dashboard de Mantención
      </h1>
      <p class="text-xs sm:text-sm text-gray-500">
        Estado general de los vehículos y alertas activas
      </p>
    </div>

    <!-- ACCIONES (placeholder futuro) -->
    <div class="flex items-center gap-2">
      <!-- Ejemplo: fecha / filtros / selector -->
      <span
        class="inline-flex items-center
               px-3 py-1.5 rounded-lg
               bg-[#102372]/10 text-[#102372]
               text-xs font-semibold"
      >
        Vista general
      </span>
    </div>
  </header>
</template>

<script setup>
/* Header puramente presentacional */
</script>
