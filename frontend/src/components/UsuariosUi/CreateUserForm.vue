<template>
  <form class="w-full bg-gray-50 py-6" @submit.prevent="handleSubmit">
    <div class="mx-auto max-w-4xl space-y-6 px-4">

      <!-- ================= CREDENCIALES ================= -->
      <section class="bg-white rounded-xl border border-gray-200">
        <div class="px-5 py-4 border-b border-gray-100">
          <h3 class="text-sm font-semibold text-gray-900 flex items-center gap-2">
            <span class="h-2 w-2 rounded-full bg-[#102372]"></span>
            Credenciales
          </h3>
        </div>

        <div class="px-5 py-5 grid grid-cols-1 sm:grid-cols-2 gap-5">
          <div>
            <label class="text-xs font-medium text-gray-500">
              Usuario
            </label>
            <input v-model.trim="form.username" :disabled="!!user" required placeholder="Nombre de usuario" class="mt-1 h-10 w-full rounded-lg border border-gray-300 px-3 text-sm
                     bg-white disabled:bg-gray-100 disabled:text-gray-500
                     placeholder:text-gray-400
                     focus:outline-none focus:ring-2 focus:ring-[#102372]/25" />
          </div>

          <div>
            <label class="text-xs font-medium text-gray-500">
              {{ user ? "Nueva contraseña (opcional)" : "Contraseña" }}
            </label>
            <input v-model.trim="form.password" type="password" :required="!user" placeholder="Contraseña" class="mt-1 h-10 w-full rounded-lg border border-gray-300 px-3 text-sm
                     placeholder:text-gray-400
                     focus:outline-none focus:ring-2 focus:ring-[#102372]/25" />
          </div>
        </div>
      </section>

      <!-- ================= DATOS PERSONALES ================= -->
      <section class="bg-white rounded-xl border border-gray-200">
        <div class="px-5 py-4 border-b border-gray-100">
          <h3 class="text-sm font-semibold text-gray-900">
            Datos personales
          </h3>
        </div>

        <div class="px-5 py-5 grid grid-cols-1 sm:grid-cols-2 gap-5">
          <input v-model.trim="form.nombre" placeholder="Nombre"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
          <input v-model.trim="form.apellido" placeholder="Apellido"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
          <input v-model.trim="form.email" type="email" placeholder="Correo electrónico"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
          <input v-model.trim="form.telefono" placeholder="Teléfono"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
          <input v-model.trim="form.ciudad" placeholder="Ciudad"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
          <input v-model.trim="form.comuna" placeholder="Comuna"
            class="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20" />
        </div>
      </section>

      <!-- ================= ORGANIZACIÓN ================= -->
      <section class="bg-white rounded-xl border border-gray-200">
        <div class="px-5 py-4 border-b border-gray-100">
          <h3 class="text-sm font-semibold text-gray-900">
            Organización
          </h3>
        </div>

        <div class="px-5 py-5 grid grid-cols-1 sm:grid-cols-2 gap-5">
          <div>
            <label class="text-xs font-medium text-gray-500">
              Empresa
            </label>
            <select v-model.number="form.empresa_id" required
              class="mt-1 h-10 w-full rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20">
              <option disabled value="">Selecciona una empresa</option>
              <option v-for="e in empresasList" :key="e.id" :value="e.id">
                {{ e.razon_social }}
              </option>
            </select>
          </div>

          <div>
            <label class="text-xs font-medium text-gray-500">
              Rol
            </label>
            <select v-model="form.role" required
              class="mt-1 h-10 w-full rounded-lg border border-gray-300 px-3 text-sm focus:ring-2 focus:ring-[#102372]/20">
              <option disabled value="">Selecciona rol</option>
              <option value="admin">Administrador</option>
              <option value="user">Usuario</option>
            </select>
          </div>
        </div>
      </section>

      <!-- ================= PERMISOS ================= -->
      <section class="bg-white rounded-xl border border-gray-200">
        <div class="px-5 py-4 border-b border-gray-100">
          <h3 class="text-sm font-semibold text-gray-900">
            Permisos
          </h3>
        </div>

        <div class="px-5 py-5">
          <UserModulesSelect v-model="form.modules" :role-permissions="rolePermissions" :modules="modulesCatalog" />
        </div>
      </section>

      <!-- ================= ACCIONES ================= -->
      <div class="flex justify-end gap-3 pt-2">
        <button type="button" @click="onCancel"
          class="h-10 px-5 rounded-lg border border-gray-300 text-sm text-gray-600 hover:bg-gray-100 transition">
          Cancelar
        </button>

        <button type="submit"
          class="h-10 px-6 rounded-lg bg-[#102372] text-white text-sm font-semibold hover:bg-[#102372]/90 transition shadow-sm">
          {{ user ? "Guardar cambios" : "Crear usuario" }}
        </button>
      </div>

    </div>
  </form>
</template>

<script setup>
import { reactive, watch, computed } from "vue"
import UserModulesSelect from "@/components/UsuariosUi/UserModulesSelect.vue"

const props = defineProps({
  user: { type: Object, default: null },
  empresas: { type: Array, default: () => [] }
})

const emit = defineEmits(["submit", "cancel"])

const empresasList = computed(() => props.empresas)

/* 🔐 permisos BASE por rol */
const ROLE_PERMISSIONS = {
  admin: [
    "dashboard.ver",
    "empresas.ver",
    "usuarios.ver",
    "temperaturas.ver",
    "temperaturas.exportar"
  ],
  user: [
    "dashboard.ver",
    "temperaturas.ver",
    "temperaturas.exportar"
  ]
}

const rolePermissions = computed(
  () => ROLE_PERMISSIONS[form.role] ?? []
)

/* 📦 catálogo de módulos */
const modulesCatalog = [
  {
    section: "General",
    items: [
      { permission: "dashboard.ver", label: "Dashboard" }
    ]
  },
  {
    section: "Gestión",
    items: [
      { permission: "empresas.ver", label: "Empresas" },
      { permission: "temperaturas.ver", label: "Temperaturas" },
      { permission: "temperaturas.exportar", label: "Exportar temperaturas" }
    ]
  },
  {
    section: "Administración",
    items: [
      { permission: "usuarios.ver", label: "Usuarios" }
    ]
  }
]

const form = reactive({
  username: "",
  password: "",
  nombre: "",
  apellido: "",
  email: "",
  telefono: "",
  ciudad: "",
  comuna: "",
  empresa_id: null,
  role: "",
  modules: {
    extra: [],
    hidden: []
  }
})

watch(
  () => props.user,
  (u) => {
    if (!u) return
    Object.assign(form, {
      ...u,
      password: "",
      modules: u.modules ?? { extra: [], hidden: [] }
    })
  },
  { immediate: true }
)

function handleSubmit() {
  const payload = { ...form }

  payload.role_key = payload.role
  delete payload.role

  if (!payload.password) delete payload.password

  emit("submit", payload)
}

function onCancel() {
  emit("cancel")
}
</script>
