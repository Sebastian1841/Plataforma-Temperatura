<template>
  <div>
    <!-- Overlay móvil -->
    <div
      v-if="isOpen"
      class="fixed inset-0 bg-black/50 z-40 md:hidden"
      @click="$emit('update:isOpen', false)"
    />

    <aside
      :class="[
        'fixed md:relative top-0 left-0 h-full bg-[#162d38] text-white flex flex-col',
        'transform transition-transform duration-300 z-50 w-64',
        isOpen ? 'translate-x-0' : '-translate-x-full',
        'md:translate-x-0'
      ]"
    >
      <!-- Header -->
      <header class="p-4 flex items-center justify-between border-b border-gray-700">
        <button
          class="md:hidden w-8 h-8 flex items-center justify-center rounded hover:bg-gray-700"
          @click="$emit('update:isOpen', false)"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="w-5 h-5"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            stroke-width="2"
          >
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
          </svg>
        </button>

        <div class="text-sm font-semibold text-center flex-1 truncate">
          {{ title }}
        </div>

        <div class="w-8"></div>
      </header>

      <!-- Menú -->
      <nav class="flex-1 overflow-y-auto px-2 py-4">
        <ul class="space-y-1">
          <li v-for="item in menu" :key="item.path">
            <RouterLink
              :to="item.path"
              class="flex items-center gap-3 py-2 px-3 rounded-md transition
                     hover:bg-[#ff6600]/90"
              active-class="bg-[#ff6600] font-semibold"
              @click="$emit('update:isOpen', false)"
            >
              <SvgIcon :name="item.icon" class="w-5 h-5 shrink-0" />
              <span class="truncate">{{ item.text }}</span>
            </RouterLink>
          </li>
        </ul>
      </nav>
    </aside>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { useRoute } from "vue-router"
import SvgIcon from "@/components/icons/SvgIcon.vue"
import { authStore } from "@/stores/authStore"

defineProps({
  isOpen: { type: Boolean, default: false }
})

defineEmits(["update:isOpen"])

const route = useRoute()

const user = computed(() =>
  authStore.state.user ||
  JSON.parse(localStorage.getItem("user") || "null")
)

const roleKey = computed(() => user.value?.role?.key)
const empresaId = computed(() => route.params.empresaId)

// ======================
// TÍTULO
// ======================
const title = computed(() => {
  if (route.path.startsWith("/admin")) return "Sistema Admin"
  if (empresaId.value) return user.value?.empresa?.razon_social || "Sistema"
  return "Menú"
})

// ======================
// MENÚ DINÁMICO
// ======================
const menu = computed(() => {
  // 🛠 ADMIN
  if (route.path.startsWith("/admin") && roleKey.value === "admin") {
    return [
      { text: "Dashboard", path: "/admin", icon: "dashboard" },
      { text: "Empresas", path: "/admin/empresas", icon: "empresas" },
      { text: "Usuarios", path: "/admin/usuarios", icon: "usuarios" },

      // 🌡️ TEMPERATURAS
      { text: "Temperaturas", path: "/admin/temperaturas", icon: "temperatura" }
    ]
  }

  // 👤 USUARIO EMPRESA
  if (empresaId.value) {
    return [
      {
        text: "Dashboard",
        path: `/app/${empresaId.value}/dashboard`,
        icon: "dashboard"
      },

      // 🌡️ TEMPERATURAS
      {
        text: "Temperaturas",
        path: `/app/${empresaId.value}/temperaturas`,
        icon: "temperatura"
      }
    ]
  }

  return []
})
</script>
