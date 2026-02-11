<template>
    <section class="bg-white rounded-lg border border-gray-200 shadow-none">
        <div class="px-3 sm:px-4 py-3">
            <div class="grid grid-cols-1 gap-2 xl:grid-cols-12">

                <!-- IZQUIERDA -->
                <div class="xl:col-span-9">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-2 items-start">

                        <!-- PATENTES -->
                        <div class="md:col-span-2 min-w-0">
                            <div class="border border-gray-200 rounded-lg bg-white p-1.5 patentes-wrap min-h-[44px]">
                                <MultiPatenteSelect :patentes="patentes" :modelValue="selectedPatentes"
                                    @update:modelValue="$emit('update:selectedPatentes', $event)" class="w-full" />
                            </div>
                        </div>

                        <!-- FECHAS -->
                        <div class="relative min-w-0">
                            <label class="block text-[11px] font-semibold text-gray-600 mb-1">Fechas</label>

                            <button ref="dateBtn" @click="toggleDates" class="w-full px-2.5 h-9 flex items-center justify-between gap-2
                       border border-gray-200 rounded-md bg-white
                       hover:bg-gray-50 transition text-[12px] font-medium cursor-pointer">
                                <span class="truncate">
                                    {{ fromDate && toDate ? `${fromDate} → ${toDate}` : "Seleccionar rango de fechas" }}
                                </span>
                                <span class="text-gray-400 flex-none text-[11px]">▾</span>
                            </button>

                            <transition name="fadeDown">
                                <div v-if="showDates" ref="dateDropdown" class="absolute z-30 w-full sm:w-[240px]
                         bg-white rounded-lg border border-gray-200 shadow-md" style="top: calc(100% + 6px); left: 0;">
                                    <div class="p-2.5 space-y-2.5">
                                        <div>
                                            <label class="text-[10px] font-semibold text-gray-600">Desde</label>
                                            <input type="date" class="w-full border border-gray-200 rounded-md px-2 h-8
                               text-[12px] text-gray-800 focus:ring-2 focus:ring-[#102372]" :value="fromDate"
                                                @input="$emit('update:fromDate', $event.target.value)" />
                                        </div>

                                        <div>
                                            <label class="text-[10px] font-semibold text-gray-600">Hasta</label>
                                            <input type="date" class="w-full border border-gray-200 rounded-md px-2 h-8
                               text-[12px] text-gray-800 focus:ring-2 focus:ring-[#102372]" :value="toDate"
                                                @input="$emit('update:toDate', $event.target.value)" />
                                        </div>
                                    </div>

                                    <div class="px-2.5 py-2 border-t bg-gray-50 rounded-b-lg flex justify-end">
                                        <button class="px-3 py-1 text-[12px] bg-[#102372] text-white rounded-md
                             hover:bg-[#0b1a55] transition cursor-pointer" @click="showDates = false">
                                            Aplicar
                                        </button>
                                    </div>
                                </div>
                            </transition>
                        </div>

                        <!-- TIPO (CHECKLIST) -->
                        <div class="relative min-w-0">
                            <label class="block text-[11px] font-semibold text-gray-600 mb-1">Tipo</label>

                            <button ref="typeBtn" @click="toggleTypes" class="w-full px-2.5 h-9 flex items-center justify-between gap-2
                       border border-gray-200 rounded-md bg-white
                       hover:bg-gray-50 transition text-[12px] font-medium cursor-pointer
                       disabled:opacity-60 disabled:cursor-not-allowed"
                                :disabled="loadingTempKeys || !canQuery || tempOptionsDynamic.length === 0">
                                <span class="truncate">
                                    <template v-if="loadingTempKeys">Cargando tipos...</template>
                                    <template v-else-if="!canQuery">Selecciona patente(s) y fechas</template>
                                    <template v-else-if="tempOptionsDynamic.length === 0">Sin variables
                                        disponibles</template>
                                    <template v-else>
                                        {{ selectedTempTypesLabel }}
                                    </template>
                                </span>
                                <span class="text-gray-400 flex-none text-[11px]">▾</span>
                            </button>

                            <transition name="fadeDown">
                                <div v-if="showTypes" ref="typeDropdown" class="absolute z-30 w-full
                         bg-white rounded-lg border border-gray-200 shadow-md" style="top: calc(100% + 6px); left: 0;">
                                    <div class="p-2.5">
                                        <div class="flex items-center justify-between mb-2">
                                            <p class="text-[10px] font-semibold text-gray-600">
                                                Variables activas (por defecto: todas)
                                            </p>

                                            <button type="button"
                                                class="text-[10px] font-bold text-[#102372] hover:underline disabled:opacity-60"
                                                @click="toggleSelectAll" :disabled="tempOptionsDynamic.length === 0">
                                                {{ isAllSelected ? "Quitar todas" : "Seleccionar todas" }}
                                            </button>
                                        </div>

                                        <div class="max-h-[220px] overflow-auto space-y-1 pr-1">
                                            <label v-for="opt in tempOptionsDynamic" :key="opt.value"
                                                class="flex items-center gap-2 px-2 py-1 rounded-md hover:bg-gray-50 cursor-pointer">
                                                <input type="checkbox" class="w-4 h-4 accent-[#102372]"
                                                    :checked="selectedTempTypes.includes(opt.value)"
                                                    @change="onToggleTempType(opt.value, $event.target.checked)" />
                                                <span class="text-[12px] text-gray-800">{{ opt.label }}</span>
                                            </label>
                                        </div>

                                        <div class="mt-2 pt-2 border-t flex items-center justify-end">
                                            <button type="button" class="px-3 py-1 text-[12px] bg-[#102372] text-white rounded-md
                               hover:bg-[#0b1a55] transition cursor-pointer" @click="showTypes = false">
                                                OK
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            </transition>

                            <p v-if="tempKeysError" class="text-[10px] text-red-600 mt-1">
                                No se pudieron cargar las variables.
                            </p>

                            <p v-if="debugMsg" class="text-[10px] text-gray-500 mt-1">
                                {{ debugMsg }}
                            </p>
                        </div>

                    </div>
                </div>

                <!-- DERECHA: BOTONES -->
                <div class="xl:col-span-3">
                    <div class="border border-gray-200 rounded-lg p-1.5 flex flex-col gap-1.5 bg-gray-50/50">

                        <button @click="$emit('buscar')" :disabled="loading || !canQuery" class="h-[38px] w-full flex items-center justify-center gap-2
                     bg-[#102372] text-white rounded-md
                     hover:bg-[#0b1a55] transition text-[12px] font-semibold cursor-pointer
                     disabled:opacity-60 disabled:cursor-not-allowed">
                            <template v-if="!loading">Consultar</template>
                            <template v-else>
                                <span
                                    class="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                                Cargando
                            </template>
                        </button>

                        <button @click="$emit('verInforme')" :disabled="loading || !canQuery" class="h-[38px] w-full flex items-center justify-center
                     border border-[#102372] text-[#102372]
                     rounded-md hover:bg-[#102372] hover:text-white
                     transition text-[12px] font-semibold cursor-pointer
                     disabled:opacity-60 disabled:cursor-not-allowed">
                            Ver informe
                        </button>

                        <button @click="$emit('limpiar')" class="h-[38px] w-full flex items-center justify-center
                     border border-gray-200 text-gray-700
                     rounded-md hover:bg-gray-100 transition text-[12px] font-semibold cursor-pointer">
                            Limpiar
                        </button>

                    </div>
                </div>

            </div>
        </div>
    </section>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, watch } from "vue"
import MultiPatenteSelect from "@/components/TemperaturasUi/MultiPatenteSelect.vue"
import { getTemperaturasVariables } from "@/api/temperatureApi"

const props = defineProps({
    patentes: { type: Array, default: () => [] },
    selectedPatentes: { type: Array, default: () => [] },
    fromDate: { type: String, default: "" },
    toDate: { type: String, default: "" },

    // ✅ SINGLE SIEMPRE string ("all" o "temperatura_1"...)
    tempType: { type: String, default: "all" },

    // ✅ MULTI checklist (array)
    tempTypes: { type: Array, default: () => [] },

    loading: { type: Boolean, default: false }
})

const emit = defineEmits([
    "update:selectedPatentes",
    "update:fromDate",
    "update:toDate",
    "update:tempType",
    "update:tempTypes", // ✅ NUEVO
    "buscar",
    "verInforme",
    "limpiar"
])

/* ===== DROPDOWNS ===== */
const showDates = ref(false)
const dateBtn = ref(null)
const dateDropdown = ref(null)
const toggleDates = () => (showDates.value = !showDates.value)

const showTypes = ref(false)
const typeBtn = ref(null)
const typeDropdown = ref(null)
const toggleTypes = () => {
    if (loadingTempKeys.value || !canQuery.value || tempOptionsDynamic.value.length === 0) return
    showTypes.value = !showTypes.value
}

const handleClickOutside = (e) => {
    if (dateBtn.value && dateDropdown.value) {
        if (!dateBtn.value.contains(e.target) && !dateDropdown.value.contains(e.target)) showDates.value = false
    }
    if (typeBtn.value && typeDropdown.value) {
        if (!typeBtn.value.contains(e.target) && !typeDropdown.value.contains(e.target)) showTypes.value = false
    }
}

onMounted(() => document.addEventListener("mousedown", handleClickOutside))
onBeforeUnmount(() => document.removeEventListener("mousedown", handleClickOutside))

/* ===== CAN QUERY ===== */
const canQuery = computed(() =>
    props.selectedPatentes.length > 0 && !!props.fromDate && !!props.toDate
)

/* ===== VARS ===== */
const loadingTempKeys = ref(false)
const tempKeysError = ref(false)
const tempKeys = ref([])
const debugMsg = ref("")

function labelFromKey(k) {
    const m = String(k).match(/(\d+)/)
    const n = m ? m[1] : ""
    const base = String(k).replace(/_/g, " ").replace(/([a-z])([A-Z])/g, "$1 $2")
    if (base.toLowerCase().includes("temperatura") && n) return `Temperatura ${n}`
    return base.charAt(0).toUpperCase() + base.slice(1)
}

const tempOptionsDynamic = computed(() =>
    (tempKeys.value || []).map((k) => ({ value: k, label: labelFromKey(k) }))
)

/* ===== MULTI SELECCION (CHECKLIST) ===== */
const selectedTempTypes = computed(() => Array.isArray(props.tempTypes) ? props.tempTypes : [])

const selectedTempTypesLabel = computed(() => {
    const total = tempOptionsDynamic.value.length
    const selected = selectedTempTypes.value.length
    if (!total) return "Sin variables disponibles"
    if (!selected) return "Ninguna seleccionada"
    if (selected === total) return `Todas (${total})`

    const map = new Map(tempOptionsDynamic.value.map((o) => [o.value, o.label]))
    const labels = selectedTempTypes.value.map((v) => map.get(v) || v)
    return labels.length <= 2 ? labels.join(", ") : `${labels.slice(0, 2).join(", ")} +${labels.length - 2}`
})

const isAllSelected = computed(() => {
    if (!tempOptionsDynamic.value.length) return false
    const all = tempOptionsDynamic.value.map((o) => o.value)
    return all.every((v) => selectedTempTypes.value.includes(v))
})

function onToggleTempType(value, checked) {
    const current = [...selectedTempTypes.value]
    const next = checked
        ? Array.from(new Set([...current, value]))
        : current.filter((v) => v !== value)

    emit("update:tempTypes", next) // ✅ OJO: esto emite tempTypes, NO tempType
}

function toggleSelectAll() {
    if (isAllSelected.value) emit("update:tempTypes", [])
    else emit("update:tempTypes", tempOptionsDynamic.value.map((o) => o.value))
}

/**
 * ✅ CARGA VARIABLES:
 * - por defecto activa TODAS en tempTypes
 * - NO cambia tempType, salvo que tempType ya no exista y sea != "all"
 */
async function loadTempKeys() {
    if (!canQuery.value) {
        loadingTempKeys.value = false
        tempKeysError.value = false
        tempKeys.value = []
        debugMsg.value = props.selectedPatentes?.length
            ? "Selecciona un rango de fechas para cargar variables..."
            : "Selecciona patente(s) y rango de fechas..."

        emit("update:tempTypes", [])
        emit("update:tempType", "all")
        return
    }

    loadingTempKeys.value = true
    tempKeysError.value = false
    debugMsg.value = ""

    try {
        const selected = props.selectedPatentes || []
        const userIds = selected.map((p) => p?.user_id).filter((v) => v !== undefined && v !== null)

        const params = { user_ids: userIds, from_date: props.fromDate, to_date: props.toDate }
        debugMsg.value = `Cargando variables (${userIds.length} patente(s))...`

        const keys = await getTemperaturasVariables(params)
        tempKeys.value = Array.isArray(keys) ? keys : []

        if (tempKeys.value.length) {
            // ✅ tempTypes default: todas (o conserva las válidas)
            const current = selectedTempTypes.value
            const valid = current.filter((v) => tempKeys.value.includes(v))
            emit("update:tempTypes", valid.length ? valid : [...tempKeys.value])

            // ✅ tempType single: si estaba en una específica que ya no existe => all
            if (props.tempType !== "all" && !tempKeys.value.includes(props.tempType)) {
                emit("update:tempType", "all")
            }

            debugMsg.value = `OK: ${tempKeys.value.length} variable(s)`
        } else {
            emit("update:tempTypes", [])
            emit("update:tempType", "all")
            debugMsg.value = "Sin variables disponibles para ese rango"
        }
    } catch (e) {
        tempKeysError.value = true
        tempKeys.value = []
        emit("update:tempTypes", [])
        emit("update:tempType", "all")
        debugMsg.value = "Error cargando variables (revisa endpoint/URL/CORS)"
        console.error("❌ loadTempKeys error:", e)
    } finally {
        loadingTempKeys.value = false
    }
}

watch(
    () => [props.selectedPatentes, props.fromDate, props.toDate],
    () => loadTempKeys(),
    { deep: true, immediate: false }
)
</script>


<style scoped>
.patentes-wrap :deep(label) {
    font-size: 11px;
    font-weight: 600;
    color: rgb(75 85 99);
    margin-bottom: 0.25rem;
}

.fadeDown-enter-active,
.fadeDown-leave-active {
    transition: all 0.14s ease;
}

.fadeDown-enter-from,
.fadeDown-leave-to {
    opacity: 0;
    transform: translateY(-4px);
}
</style>
