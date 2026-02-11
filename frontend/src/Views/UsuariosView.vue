<template>
  <div class="h-full w-full bg-gray-100 p-2">

    <!-- HEADER -->
    <UsersFilters :search="filters.search" @update:search="filters.search = $event" class="mb-6">
      <div class="flex items-center gap-2 justify-end">

        <!-- ELIMINAR -->
        <button v-if="checkedIds.length && canModule('usuarios.eliminar')" @click="deleteSelectedUsers" class="px-4 py-2 rounded-md
                 bg-red-600 text-white text-sm font-medium
                 hover:bg-red-700 transition">
          Eliminar ({{ checkedIds.length }})
        </button>

        <!-- CREAR -->
        <button v-if="canModule('usuarios.crear')" @click="openCreate" class="px-4 py-2 rounded-md
                 bg-[#102372] text-white text-sm font-medium
                 hover:bg-[#0d1f5a]">
          Crear usuario
        </button>

      </div>
    </UsersFilters>

    <!-- LAYOUT -->
    <div class="grid grid-cols-1 md:grid-cols-[320px_1fr] gap-6">

      <!-- LISTA -->
      <div class="bg-white border border-gray-200 rounded-md p-4 h-full">
        <UserList :users="filteredUsers" :selected-id="selectedUser?.id" :selected-ids="checkedIds" @select="selectUser"
          @toggle="toggleSelection" />

        <!-- Empty state lista -->
        <div v-if="!filteredUsers.length"
          class="mt-4 text-center text-sm text-gray-500 border border-dashed rounded-md p-4 bg-gray-50">
          <template v-if="filters.search">
            No hay usuarios que coincidan con “{{ filters.search }}”.
          </template>
          <template v-else>
            No hay usuarios cargados.
          </template>
        </div>
      </div>

      <!-- DETALLE -->
      <UserDetail :user="selectedUser" @edit="editUser" />
    </div>

    <!-- MODAL -->
    <transition name="fade">
      <div v-if="showCreateModal" class="fixed inset-0 z-50
               flex items-center justify-center
               bg-black/40 backdrop-blur-sm
               px-4">
        <div class="w-full max-w-3xl
                 bg-white
                 rounded-xl
                 border border-gray-200
                 shadow-xl
                 overflow-hidden
                 flex flex-col">
          <!-- HEADER -->
          <div class="flex items-center justify-between
                   px-6 py-4
                   border-b border-gray-100
                   bg-gray-50">
            <div class="flex items-center gap-2">
              <span class="h-2 w-2 rounded-full bg-[#102372]"></span>
              <h2 class="text-sm font-semibold text-gray-900">
                {{ editingUser ? "Editar usuario" : "Crear usuario" }}
              </h2>
            </div>

            <button @click="closeModal" class="h-8 w-8 flex items-center justify-center
                     rounded-lg
                     text-gray-500
                     hover:bg-gray-200 hover:text-gray-700
                     transition" aria-label="Cerrar">
              ✕
            </button>
          </div>

          <!-- BODY -->
          <div class="flex-1 overflow-y-auto max-h-[75vh]">
            <CreateUserForm :key="editingUser?.id || 'new'" :user="editingUser" :roles="roles" :empresas="empresas"
              @cancel="closeModal" @submit="handleSubmit" />
          </div>
        </div>
      </div>
    </transition>

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue"

// 🔗 SERVICES
import { getUsers, createUser, updateUser, deleteUser } from "@/services/usersService"
import { fetchEmpresas } from "@/services/empresaService"

// 🔐 PERMISOS
import { usePermissions } from "@/composables/usePermissions"

// COMPONENTES
import UserList from "@/components/UsuariosUi/UserList.vue"
import UserDetail from "@/components/UsuariosUi/UserDetail.vue"
import CreateUserForm from "@/components/UsuariosUi/CreateUserForm.vue"
import UsersFilters from "@/components/UsuariosUi/UsersFilters.vue"

// --------------------
// ESTADO
// --------------------
const users = ref([])
const empresas = ref([])

const selectedUser = ref(null)
const checkedIds = ref([])
const showCreateModal = ref(false)
const editingUser = ref(null)

const filters = ref({ search: "" })

const { canModule } = usePermissions()

// --------------------
// ROLES REALES (alineados backend)
// --------------------
const roles = ref([
  {
    key: "admin",
    name: "Administrador",
    permissions: [
      "dashboard.ver",
      "mantenciones.ver",
      "mantenciones.crear",
      "mantenciones.editar",
      "mantenciones.eliminar",
      "usuarios.ver",
      "usuarios.crear",
      "usuarios.editar",
      "usuarios.eliminar",
      "empresas.ver",
      "empresas.crear",
      "empresas.editar",
      "empresas.eliminar"
    ]
  },
  {
    key: "user",
    name: "Usuario",
    permissions: [
      "dashboard.ver",
      "mantenciones.ver",
      "mantenciones.crear",
      "mantenciones.editar",
      "mantenciones.eliminar"
    ]
  }
])

// --------------------
// CARGA INICIAL
// --------------------
onMounted(async () => {
  await Promise.all([loadUsers(), loadEmpresas()])
})

async function loadUsers() {
  try {
    const data = await getUsers()
    users.value = Array.isArray(data) ? data : []

    // ✅ si el selectedUser ya no existe, lo limpiamos
    if (selectedUser.value?.id) {
      const still = users.value.find(u => u?.id === selectedUser.value.id)
      selectedUser.value = still || null
    }

    // ✅ si hay checkedIds que ya no existen, los limpiamos
    if (checkedIds.value.length) {
      const idsSet = new Set(users.value.map(u => u?.id))
      checkedIds.value = checkedIds.value.filter(id => idsSet.has(id))
    }
  } catch (e) {
    users.value = []
    console.error("❌ loadUsers:", e)
    alert(e?.message || "Error cargando usuarios")
  }
}

async function loadEmpresas() {
  try {
    const data = await fetchEmpresas()
    empresas.value = Array.isArray(data) ? data : []
  } catch (e) {
    empresas.value = []
    console.error("❌ loadEmpresas:", e)
    alert(e?.message || "Error cargando empresas")
  }
}

// --------------------
// COMPUTEDS
// --------------------
const filteredUsers = computed(() => {
  const q = (filters.value.search || "").trim().toLowerCase()
  if (!q) return users.value

  return (users.value || []).filter((u) => {
    const nombre = u?.nombre ?? ""
    const apellido = u?.apellido ?? ""
    const email = u?.email ?? ""
    return `${nombre} ${apellido} ${email}`.toLowerCase().includes(q)
  })
})

// --------------------
// MÉTODOS UI
// --------------------
function selectUser(user) {
  selectedUser.value = user
}

function toggleSelection(id) {
  if (id == null) return
  const idx = checkedIds.value.indexOf(id)
  if (idx >= 0) checkedIds.value.splice(idx, 1)
  else checkedIds.value.push(id)
}

function openCreate() {
  editingUser.value = null
  showCreateModal.value = true
}

function editUser(user) {
  editingUser.value = user ? { ...user } : null
  showCreateModal.value = true
}

function closeModal() {
  showCreateModal.value = false
  editingUser.value = null
}

// --------------------
// ELIMINAR
// --------------------
async function deleteSelectedUsers() {
  const count = checkedIds.value.length
  if (!count) return

  const ok = confirm(`¿Eliminar ${count} usuario(s)?`)
  if (!ok) return

  try {
    // ✅ más rápido: paralelo
    await Promise.all(checkedIds.value.map((id) => deleteUser(id)))

    checkedIds.value = []
    selectedUser.value = null
    await loadUsers()
  } catch (e) {
    console.error("❌ deleteSelectedUsers:", e)
    alert(e?.message || "Error al eliminar usuarios")
  }
}

// --------------------
// SUBMIT
// --------------------
async function handleSubmit(payload) {
  try {
    if (editingUser.value?.id) {
      await updateUser(editingUser.value.id, payload)
    } else {
      await createUser(payload)
    }

    await loadUsers()
    closeModal()
  } catch (e) {
    console.error("❌ handleSubmit:", e)
    alert(e?.message || "Error al guardar usuario")
  }
}
</script>

<style>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
