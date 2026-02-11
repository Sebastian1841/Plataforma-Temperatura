<template>
  <!-- PANEL PRINCIPAL -->
  <section class="bg-gray-50 border border-gray-200 rounded-2xl
           p-6 shadow-sm w-full">

    <!-- ========================= -->
    <!-- KPIs USUARIO NORMAL -->
    <!-- ========================= -->
    <div v-if="!isAdmin" class="bg-gray-100 rounded-xl p-4
             grid grid-cols-1 md:grid-cols-2 gap-6">
      <KpiCard label="Vehículos totales" :value="kpis.total" description="Registrados en la empresa" tone="neutral"
        :loading="loading" />

      <KpiCard label="Mantención OK" :value="kpis.ok" description="Operativos sin observaciones" tone="success"
        :loading="loading" />

      <KpiCard label="Mantención próxima" :value="kpis.proxima" description="Próximos a vencer" tone="warning"
        :loading="loading" />

      <KpiCard label="Mantención vencida" :value="kpis.vencida" description="Requieren acción inmediata" tone="danger"
        :loading="loading" />
    </div>


  </section>
</template>

<script setup>
import { computed } from "vue"
import { useDashboard } from "@/composables/useDashboard"
import { authStore } from "@/stores/authStore"
import KpiCard from "./cards/KpiCard.vue"

const { kpis, loading } = useDashboard()

// 🔐 Rol desde store manual reactivo
const isAdmin = computed(() => authStore.isAdmin())
</script>
