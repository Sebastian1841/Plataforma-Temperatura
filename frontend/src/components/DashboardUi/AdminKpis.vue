<template>
  <section
    class="bg-white border border-gray-200 rounded-2xl
           shadow-sm w-full overflow-hidden"
  >
    <!-- HEADER DEL MÓDULO -->
    <header class="px-6 py-5 border-b border-gray-100">
      <div class="flex items-center gap-3">
        <div class="h-10 w-10 rounded-xl bg-[#102372]/10
                    flex items-center justify-center">
          <span class="text-[#102372] font-bold text-sm">ADM</span>
        </div>

        <div>
          <h3 class="text-base font-semibold text-gray-900">
            Panel Administrador
          </h3>
          <p class="text-xs text-gray-500">
            Resumen general del sistema
          </p>
        </div>
      </div>
    </header>

    <!-- CONTENIDO -->
    <div class="p-6 bg-gray-50">
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">

        <KpiCard
          label="Empresas"
          :value="kpis.empresas"
          description="Empresas registradas"
          tone="neutral"
          :loading="loading"
        />

        <KpiCard
          label="Usuarios"
          :value="kpis.usuarios"
          description="Usuarios activos"
          tone="success"
          :loading="loading"
        />

      </div>
    </div>
  </section>
</template>

<script setup>
import KpiCard from "./cards/KpiCard.vue"

const kpis = {
  empresas: 12,
  usuarios: 45
}

const loading = false
</script>
