<template>
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-3 sm:p-4">
        <div
            class="w-full max-w-xl max-h-[90vh] bg-white rounded-2xl shadow-2xl border border-gray-200 overflow-hidden flex flex-col">

            <!-- HEADER -->
            <div class="px-6 py-5 border-b border-gray-200 flex items-start justify-between bg-gray-50">
                <div class="flex gap-3">
                    <div class="h-10 w-10 rounded-xl bg-[#102372]/10 flex items-center justify-center">
                        <span class="text-[#102372] font-bold text-sm">EMP</span>
                    </div>

                    <div>
                        <h3 class="text-base font-semibold text-gray-900">
                            {{ isEdit ? 'Editar empresa' : 'Agregar empresa' }}
                        </h3>
                        <p class="text-xs text-gray-500">
                            {{ isEdit ? 'Modificar información del cliente' : 'Registrar un nuevo cliente en la plataforma' }}
                        </p>
                    </div>
                </div>

                <button @click="$emit('close')"
                    class="text-gray-400 hover:text-gray-700 transition text-xl leading-none" aria-label="Cerrar">
                    ×
                </button>
            </div>

            <!-- FORM -->
            <form class="px-6 py-5 space-y-5 overflow-y-auto" @submit.prevent="submit">
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">

                    <!-- RAZÓN SOCIAL -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">Razón social</label>
                        <input v-model="form.razon_social" type="text" required class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm
                     focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30 outline-none" />
                    </div>
                    <!-- RUT -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">RUT</label>
                        <input :value="form.rut" @keydown="onRutKeydown" @input="onRutInput" type="text" required
                            maxlength="12" placeholder="76.123.456-7" class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm
           focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30 outline-none" />
                    </div>

                    <!-- EMAIL -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">Correo electrónico</label>
                        <input v-model="form.email" type="email" placeholder="contacto@empresa.cl" class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm
           focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30 outline-none" />
                    </div>

                    <!-- DIRECCIÓN -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">Dirección casa matriz</label>
                        <input v-model="form.direccion_casa_matriz" type="text" required
                            placeholder="Av. Alemania 1234, Temuco" class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm
                     focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30 outline-none" />
                    </div>

                    <!-- TAG (AL FINAL ✅ SOLO NÚMEROS) -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">
                            Tag de empresa (solo números)
                        </label>

                        <input :value="form.tag" @keydown="onTagKeydown" @input="onTagInput" type="text"
                            inputmode="numeric" pattern="[0-9]*" maxlength="20" required placeholder="Ej: 100200300"
                            class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm font-mono
                     focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30 outline-none" />

                        <p class="mt-1 text-[11px] text-gray-500">
                            Este tag identifica la empresa. Solo se permiten números.
                        </p>
                    </div>
                </div>

                <!-- ACTIONS -->
                <div class="pt-4 flex justify-end gap-2">
                    <button type="button" @click="$emit('close')"
                        class="px-4 py-2 rounded-lg text-sm font-medium bg-gray-100 text-gray-700 hover:bg-gray-200 transition">
                        Cancelar
                    </button>

                    <button type="submit"
                        class="px-4 py-2 rounded-lg text-sm font-medium bg-[#102372] text-white hover:bg-[#0c1c5a] transition">
                        {{ isEdit ? 'Guardar cambios' : 'Guardar empresa' }}
                    </button>
                </div>
            </form>

        </div>
    </div>
</template>

<script setup>
import { reactive, watch, computed } from "vue"

const props = defineProps({
    mode: { type: String, default: "create" },
    empresa: { type: Object, default: null }
})

const emit = defineEmits(["close", "created", "updated"])
const isEdit = computed(() => props.mode === "edit")

const initialForm = () => ({
    razon_social: "",
    rut: "",
    email: "",
    direccion_casa_matriz: "",
    tag: "",
    is_active: true
})

const form = reactive(initialForm())

function resetForm() {
    Object.assign(form, initialForm())
}

// ✅ resetea al entrar a CREATE, y carga datos al EDIT
watch(
    [() => props.mode, () => props.empresa],
    ([mode, empresa]) => {
        if (mode !== "edit") {
            resetForm()
            return
        }

        if (empresa) {
            Object.assign(form, {
                razon_social: empresa.razon_social || "",
                rut: empresa.rut || "",
                email: empresa.email || "",
                direccion_casa_matriz: empresa.direccion_casa_matriz || "",
                tag: String(empresa.tag || "").replace(/[^0-9]/g, ""),
                is_active: empresa.is_active ?? true
            })
        } else {
            resetForm()
        }
    },
    { immediate: true }
)

/* ===== RUT ===== */
function onRutKeydown(e) {
    const key = e.key.toUpperCase()
    const allowed = ["BACKSPACE", "DELETE", "TAB", "ARROWLEFT", "ARROWRIGHT", "HOME", "END"]
    if (allowed.includes(key)) return

    const raw = form.rut.replace(/[.\-]/g, "")
    if (raw.length >= 9) {
        e.preventDefault()
        return
    }

    if (/^[0-9]$/.test(key)) return
    if (key === "K") return

    e.preventDefault()
}

function onRutInput(e) {
    let input = e.target.value.toUpperCase()
    input = input.replace(/[^0-9K]/g, "").slice(0, 9)

    let cuerpo = input.slice(0, -1)
    let dv = input.slice(-1)

    cuerpo = cuerpo.replace(/\B(?=(\d{3})+(?!\d))/g, ".")
    form.rut = dv ? `${cuerpo}-${dv}` : cuerpo
}

/* ===== TAG SOLO NÚMEROS ===== */
function onTagKeydown(e) {
    const key = e.key
    const allowed = ["Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight", "Home", "End"]
    if (allowed.includes(key)) return
    if (e.ctrlKey || e.metaKey) return
    if (/^[0-9]$/.test(key)) return
    e.preventDefault()
}

function onTagInput(e) {
    form.tag = String(e.target.value || "").replace(/[^0-9]/g, "")
}

/* ===== SUBMIT ===== */
function submit() {
    const payload = {
        ...form,
        tag: String(form.tag || "").replace(/[^0-9]/g, "")
    }

    if (isEdit.value) {
        emit("updated", { id: props.empresa.id, ...payload })
    } else {
        emit("created", payload)
    }

    emit("close")
}
</script>
