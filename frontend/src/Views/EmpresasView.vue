<template>
  <div class="p-6 space-y-6 bg-slate-50 min-h-screen">

    <EmpresasToolbar :selected-count="selectedEmpresas.length" @search="search = $event" @add="openCreateEmpresa"
      @edit="openEditEmpresa" @delete="confirmDelete" />

    <div class="bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden">
      <EmpresaTable :empresas="empresasFiltradas" :loading="loading" @ver-vehiculos="openVehiculosModal"
        @selection-change="selectedEmpresas = $event" @toggle-status="onToggleEmpresaStatus" />
    </div>

    <!-- MODAL VEHÍCULOS -->
    <EmpresaVehiculosModal v-if="showVehiculosModal" :empresa="empresaSeleccionada" :vehiculos="vehiculos"
      @close="showVehiculosModal = false" />

    <!-- CREAR -->
    <EmpresaCreateModal v-if="showCreateModal" mode="create" @close="showCreateModal = false"
      @created="onEmpresaCreated" />

    <!-- EDITAR -->
    <EmpresaCreateModal v-if="showEditModal" mode="edit" :empresa="empresaSeleccionada" @close="closeEditModal"
      @updated="onEmpresaUpdated" />
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from "vue"

import EmpresasToolbar from "@/components/EmpresasUi/EmpresasToolbar.vue"
import EmpresaTable from "@/components/EmpresasUi/EmpresaTable.vue"
import EmpresaVehiculosModal from "@/components/EmpresasUi/EmpresaVehiculosModal.vue"
import EmpresaCreateModal from "@/components/EmpresasUi/EmpresaCreateModal.vue"

// 🔗 SERVICES
import {
  getEmpresas,
  createEmpresa,
  updateEmpresa,
  deleteEmpresa
} from "@/services/empresaService"

/* =========================
   STATE
========================= */
const empresas = ref([])
const loading = ref(false)
const search = ref("")
const selectedEmpresas = ref([])

/* =========================
   MODALS STATE
========================= */
const showVehiculosModal = ref(false)
const showCreateModal = ref(false)
const showEditModal = ref(false)

const empresaSeleccionada = ref(null)
const vehiculos = ref([])

/* =========================
   COMPUTED
========================= */
const empresasFiltradas = computed(() => {
  if (!search.value) return empresas.value
  const q = search.value.toLowerCase()
  return empresas.value.filter(e =>
    e.razon_social.toLowerCase().includes(q) ||
    e.rut.toLowerCase().includes(q) ||
    e.app_id.toLowerCase().includes(q) ||
    (e.direccion_casa_matriz || "").toLowerCase().includes(q)
  )
})

const empresaSeleccionadaUnica = computed(() =>
  empresas.value.find(e => e.id === selectedEmpresas.value[0])
)

/* =========================
   HANDLERS
========================= */
function openVehiculosModal(empresa) {
  empresaSeleccionada.value = empresa
  vehiculos.value = empresa.vehiculos || []
  showVehiculosModal.value = true
}

function openCreateEmpresa() {
  showCreateModal.value = true
}

function openEditEmpresa() {
  if (selectedEmpresas.value.length !== 1) return
  empresaSeleccionada.value = { ...empresaSeleccionadaUnica.value }
  showEditModal.value = true
}

function closeEditModal() {
  showEditModal.value = false
  empresaSeleccionada.value = null
}

/* =========================
   CREATE / UPDATE (BACKEND REAL)
========================= */
async function onEmpresaCreated(form) {
  const empresa = await createEmpresa(form)
  empresas.value.unshift(empresa)
  showCreateModal.value = false
}

async function onEmpresaUpdated(form) {
  const empresa = await updateEmpresa(form.id, form)

  const index = empresas.value.findIndex(e => e.id === empresa.id)
  if (index !== -1) {
    empresas.value[index] = empresa
  }

  closeEditModal()
}

/* =========================
   STATUS
========================= */
async function onToggleEmpresaStatus({ id, value }) {
  await updateEmpresa(id, { is_active: value })

  const empresa = empresas.value.find(e => e.id === id)
  if (empresa) empresa.is_active = value
}

/* =========================
   DELETE (BACKEND REAL)
========================= */
function confirmDelete() {
  const count = selectedEmpresas.value.length
  if (
    confirm(
      `¿Estás seguro de que deseas eliminar ${count} empresa(s)? Esta acción no se puede deshacer.`
    )
  ) {
    deleteSelected()
  }
}

async function deleteSelected() {
  for (const id of selectedEmpresas.value) {
    await deleteEmpresa(id)
  }

  empresas.value = empresas.value.filter(
    e => !selectedEmpresas.value.includes(e.id)
  )
  selectedEmpresas.value = []
}

/* =========================
   DATA LOAD (BACKEND REAL)
========================= */
async function loadEmpresas() {
  loading.value = true
  try {
    empresas.value = await getEmpresas()
  } finally {
    loading.value = false
  }
}

onMounted(loadEmpresas)
</script>
