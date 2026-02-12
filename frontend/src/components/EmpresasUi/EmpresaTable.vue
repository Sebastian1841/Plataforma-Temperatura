<template>
    <div class="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">

        <!-- TOP BAR: SELECT ALL -->
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between bg-white">
            <!-- LEFT -->
            <label class="inline-flex items-center gap-2 cursor-pointer select-none">
                <input ref="checkAll" type="checkbox" :checked="allSelected" @change="toggleAll"
                    class="h-4 w-4 rounded border-gray-300 text-[#102372] focus:ring-[#102372]" />
                <span class="text-sm font-medium text-gray-700">Seleccionar todos</span>
            </label>

            <!-- RIGHT -->
            <span v-if="selectedIds.length" class="text-sm font-medium text-gray-500">
                {{ selectedIds.length }}
                seleccionada{{ selectedIds.length > 1 ? "s" : "" }}
            </span>
        </div>

        <!-- TABLE -->
        <div class="overflow-x-auto">
            <table class="w-full text-sm">

                <!-- HEAD -->
                <thead class="bg-gray-50 text-[11px] uppercase tracking-wide text-gray-500">
                    <tr>
                        <th class="px-6 py-3 w-12"></th>
                        <th class="px-6 py-3 text-left font-semibold">Empresa</th>
                        <th class="px-6 py-3 text-left font-semibold">RUT</th>
                        <th class="px-6 py-3 text-left font-semibold">Tag</th>
                        <th class="px-6 py-3 text-left font-semibold">Vehículos</th>
                        <th class="px-6 py-3 text-left font-semibold">Estado</th>
                    </tr>
                </thead>

                <!-- BODY -->
                <tbody v-if="!loading">
                    <tr v-for="e in empresas" :key="e.id"
                        class="border-t border-gray-100 transition hover:bg-gray-50/70"
                        :class="selectedIds.includes(e.id) && 'bg-[#102372]/5'">
                        <!-- CHECK (por ID ✅) -->
                        <td class="px-6 py-4 align-middle">
                            <input type="checkbox" :value="e.id" v-model="selectedIds"
                                class="h-4 w-4 rounded border-gray-300 text-[#102372] focus:ring-[#102372]" />
                        </td>

                        <!-- EMPRESA -->
                        <td class="px-6 py-4">
                            <div class="flex flex-col gap-0.5 max-w-[360px]">
                                <span class="font-medium text-gray-900">
                                    {{ e.razon_social }}
                                </span>

                                <span class="text-xs text-gray-500">
                                    {{ e.email || "Sin correo" }}
                                </span>

                                <!-- DIRECCIÓN CASA MATRIZ -->
                                <span v-if="e.direccion_casa_matriz"
                                    class="text-xs text-gray-400 flex items-center gap-1 truncate"
                                    :title="e.direccion_casa_matriz">
                                    <span>📍</span>
                                    <span class="truncate">{{ e.direccion_casa_matriz }}</span>
                                </span>
                            </div>
                        </td>

                        <!-- RUT -->
                        <td class="px-6 py-4 text-gray-700">
                            {{ e.rut }}
                        </td>

                        <!-- TAG (solo visual ✅) -->
                        <td class="px-6 py-4">
                            <span v-if="hasTag(e)"
                                class="inline-block rounded-md bg-[#102372]/10 px-2 py-1 font-mono text-xs text-[#102372]">
                                {{ e.tag }}
                            </span>
                            <span v-else class="text-xs text-gray-400 italic">
                                Sin tag
                            </span>
                        </td>

                        <!-- VEHÍCULOS (se mantiene) -->
                        <td class="px-6 py-4">
                            <button @click="$emit('ver-vehiculos', e)" class="px-3 py-1.5 rounded-lg text-xs font-medium
                       bg-[#102372]/10 text-[#102372]
                       hover:bg-[#102372]/20 transition">
                                Vehículos ({{ e.vehiculos?.length ?? 0 }})
                            </button>
                        </td>

                        <!-- ESTADO -->
                        <td class="px-6 py-4">
                            <div class="flex items-center gap-3">
                                <!-- TOGGLE -->
                                <button @click="toggleStatus(e)" class="relative inline-flex h-6 w-11 items-center rounded-full
                         transition-colors focus:outline-none focus:ring-2 focus:ring-[#102372]/40"
                                    :class="e.is_active ? 'bg-green-500' : 'bg-gray-300'" role="switch"
                                    :aria-checked="e.is_active">
                                    <span class="inline-block h-4 w-4 rounded-full bg-white shadow transition-transform"
                                        :class="e.is_active ? 'translate-x-6' : 'translate-x-1'" />
                                </button>

                                <!-- BADGE -->
                                <span class="inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium"
                                    :class="e.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">
                                    {{ e.is_active ? "Activa" : "Inactiva" }}
                                </span>
                            </div>
                        </td>
                    </tr>
                </tbody>

                <!-- LOADING -->
                <tbody v-else>
                    <tr>
                        <td colspan="6" class="py-12 text-center text-sm text-gray-400">
                            Cargando empresas…
                        </td>
                    </tr>
                </tbody>

            </table>
        </div>
    </div>
</template>

<script setup>
import { computed, ref, watch } from "vue"

const props = defineProps({
    empresas: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false }
})

const emit = defineEmits([
    "ver-vehiculos",
    "selection-change",
    "toggle-status"
])

/* =========================
   SELECTION STATE (ID ✅)
========================= */
const selectedIds = ref([])
const checkAll = ref(null)

/* =========================
   HELPERS
========================= */
const hasTag = (e) =>
    e && e.tag !== null && e.tag !== undefined && String(e.tag).trim() !== ""

/* (Opcional) tags seleccionados, si te sirven para otra cosa */
const selectedTags = computed(() => {
    const map = new Map((props.empresas || []).map(e => [e.id, e]))
    return selectedIds.value
        .map(id => map.get(id))
        .filter(e => e && hasTag(e))
        .map(e => String(e.tag))
})

/* =========================
   COMPUTED
========================= */
const allSelected = computed(() =>
    props.empresas.length > 0 &&
    selectedIds.value.length === props.empresas.length
)

const isIndeterminate = computed(() =>
    selectedIds.value.length > 0 &&
    selectedIds.value.length < props.empresas.length
)

/* =========================
   METHODS
========================= */
function toggleAll(e) {
    selectedIds.value = e.target.checked ? props.empresas.map(e => e.id) : []
}

function toggleStatus(empresa) {
    empresa.is_active = !empresa.is_active
    emit("toggle-status", { id: empresa.id, value: empresa.is_active })
}

/* =========================
   WATCHERS
========================= */
watch(selectedIds, (value) => {
    // ✅ esto hace que editar/eliminar funcione como siempre (por ID)
    emit("selection-change", value)

    // Si quieres emitir ambos:
    // emit("selection-change", { ids: value, tags: selectedTags.value })

    if (checkAll.value) {
        checkAll.value.indeterminate = isIndeterminate.value
    }
})

watch(
    () => props.empresas,
    () => {
        selectedIds.value = []
    }
)
</script>
