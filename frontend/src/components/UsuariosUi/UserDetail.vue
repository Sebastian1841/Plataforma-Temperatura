<template>
  <div
    class="bg-white rounded-xl border border-gray-200 shadow-sm
           h-full max-h-[calc(100vh-180px)]
           flex flex-col"
  >
    <!-- SIN USUARIO -->
    <div
      v-if="!user"
      class="flex-1 flex flex-col items-center justify-center
             text-center text-sm text-gray-400 gap-2"
    >
      <div class="h-12 w-12 rounded-xl bg-gray-100 flex items-center justify-center text-lg">
        👤
      </div>
      <p>Selecciona un usuario para ver el detalle</p>
    </div>

    <!-- CON USUARIO -->
    <template v-else>
      <!-- HEADER -->
      <div class="p-6 border-b border-gray-200 bg-white sticky top-0 z-10">
        <div class="flex items-start justify-between gap-4">
          <div class="flex items-start gap-4">
            <div
              class="h-11 w-11 rounded-xl
                     bg-[#102372]/10 text-[#102372]
                     flex items-center justify-center
                     font-semibold"
            >
              {{ initials }}
            </div>

            <div>
              <h2 class="text-lg font-semibold text-gray-900 leading-tight">
                {{ fullName }}
              </h2>
              <p class="text-sm text-gray-500">
                {{ user.email }}
              </p>
            </div>
          </div>

          <!-- ✏️ EDITAR -->
          <button
            v-if="canEditUser"
            @click="$emit('edit', user)"
            class="px-4 py-2 rounded-lg
                   bg-[#102372] text-white
                   text-sm font-medium
                   hover:bg-[#0d1f5a]
                   active:scale-[0.98]
                   transition"
          >
            Editar
          </button>
        </div>
      </div>

      <!-- CONTENIDO -->
      <div class="flex-1 overflow-y-auto p-6 space-y-6 bg-gray-50">

        <!-- DATOS PERSONALES -->
        <section class="bg-white rounded-xl border border-gray-200 p-5">
          <h3 class="text-sm font-semibold text-gray-800 mb-3">
            Datos personales
          </h3>
          <DetailRow label="Nombre" :value="user.nombre" />
          <DetailRow label="Apellido" :value="user.apellido" />
        </section>

        <!-- CONTACTO -->
        <section class="bg-white rounded-xl border border-gray-200 p-5">
          <h3 class="text-sm font-semibold text-gray-800 mb-3">
            Contacto
          </h3>
          <DetailRow label="Correo electrónico" :value="user.email" />
          <DetailRow label="Teléfono" :value="user.telefono || '—'" />
          <DetailRow label="Ciudad" :value="user.ciudad || '—'" />
          <DetailRow label="Comuna" :value="user.comuna || '—'" />
        </section>

        <!-- ORGANIZACIÓN -->
        <section class="bg-white rounded-xl border border-gray-200 p-5">
          <h3 class="text-sm font-semibold text-gray-800 mb-3">
            Organización
          </h3>
          <DetailRow label="Empresa" :value="empresaNombre" />
          <DetailRow label="Rol" :value="user.role?.key || '—'" />
        </section>

        <!-- PERMISOS -->
        <section class="bg-white rounded-xl border border-gray-200 p-5 space-y-3">
          <h3 class="text-sm font-semibold text-gray-800">
            Permisos
          </h3>

          <div v-if="allPermissions.length" class="flex flex-wrap gap-2">
            <span
              v-for="permiso in allPermissions"
              :key="permiso"
              class="inline-flex items-center gap-2
                     px-3 py-1 rounded-full
                     text-xs font-medium
                     bg-white text-gray-700
                     border border-gray-200"
            >
              <span class="h-1.5 w-1.5 rounded-full bg-[#102372]"></span>
              {{ permiso }}
            </span>
          </div>

          <p v-else class="text-sm text-gray-400">
            Sin permisos asignados
          </p>
        </section>

      </div>
    </template>
  </div>
</template>

<script setup>
import { computed } from "vue"
import DetailRow from "./DetailRow.vue"
import { usePermissions } from "@/composables/usePermissions"

const props = defineProps({
  user: { type: Object, default: null }
})

const { canModule } = usePermissions()

const canEditUser = computed(() =>
  canModule("usuarios.editar")
)

const EMPRESAS = [
  { id: 1, nombre: "Sinergy Group" },
  { id: 2, nombre: "SAFCO" },
  { id: 3, nombre: "Mataquito Temperature" },
  { id: 4, nombre: "Plagafin" }
]

const fullName = computed(() =>
  [props.user?.nombre, props.user?.apellido].filter(Boolean).join(" ")
)

const initials = computed(() => {
  const n = props.user?.nombre?.[0] || ""
  const a = props.user?.apellido?.[0] || ""
  return (n + a).toUpperCase() || "U"
})

const empresaNombre = computed(() => {
  if (!props.user?.empresa_id) return "—"
  return EMPRESAS.find(e => e.id === props.user.empresa_id)?.nombre || "—"
})

const allPermissions = computed(() => {
  if (!props.user) return []

  const rolePerms = props.user.role?.permissions || []
  const extras = props.user.extra_permissions || []

  return [...new Set([...rolePerms, ...extras])]
})
</script>
