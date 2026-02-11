<template>
  <div
    class="w-full min-h-screen bg-gray-100
           px-3 sm:px-4 lg:px-6 py-4"
  >
    <div
      class="w-full max-w-[1400px] mx-auto
             flex flex-col gap-6"
    >
      <!-- HEADER -->
      <DashboardHeader />

      <!-- KPIs ADMIN -->
      <AdminKpis />

      <!-- =========================
           ACCESOS RÁPIDOS ADMIN
      ========================== -->
      <section
        class="relative grid grid-cols-1 md:grid-cols-2 gap-6"
      >

        <!-- EMPRESAS -->
        <router-link
          to="/admin/empresas"
          class="group relative bg-white rounded-2xl border border-gray-200
                 p-6 shadow-sm hover:shadow-md
                 transition cursor-pointer"
        >
          <div class="flex items-start gap-4">
            <div
              class="h-12 w-12 rounded-xl bg-[#102372]/10
                     flex items-center justify-center
                     group-hover:bg-[#102372]/20 transition"
            >
              <span class="text-[#102372] font-bold">EMP</span>
            </div>

            <div class="flex-1">
              <h3 class="text-sm font-semibold text-gray-900">
                Gestión de empresas
              </h3>
              <p class="text-xs text-gray-500 mt-1">
                Ver, crear y administrar empresas del sistema
              </p>
            </div>
          </div>
        </router-link>

        <!-- USUARIOS -->
        <router-link
          to="/admin/usuarios"
          class="group relative bg-white rounded-2xl border border-gray-200
                 p-6 shadow-sm hover:shadow-md
                 transition cursor-pointer"
        >
          <div class="flex items-start gap-4">
            <div
              class="h-12 w-12 rounded-xl bg-[#ff6600]/10
                     flex items-center justify-center
                     group-hover:bg-[#ff6600]/20 transition"
            >
              <span class="text-[#ff6600] font-bold">USR</span>
            </div>

            <div class="flex-1">
              <h3 class="text-sm font-semibold text-gray-900">
                Gestión de usuarios
              </h3>
              <p class="text-xs text-gray-500 mt-1">
                Control de accesos, roles y permisos
              </p>
            </div>
          </div>
        </router-link>

      </section>
    </div>
  </div>
</template>

<script setup>
import DashboardHeader from "@/components/DashboardUi/DashboardHeader.vue"
import AdminKpis from "@/components/DashboardUi/AdminKpis.vue"
</script>
