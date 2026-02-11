<template>
    <div class="fixed inset-0 z-[60] flex items-center justify-center
       bg-black/60 backdrop-blur-sm p-3 sm:p-4">
        <div class="w-full max-w-xl max-h-[90vh]
       bg-white rounded-2xl shadow-2xl
       border border-gray-200
       overflow-hidden flex flex-col">

            <!-- HEADER -->
            <div class="px-6 py-5 border-b border-gray-200
           flex items-start justify-between
           bg-gray-50 shrink-0">
                <div class="flex gap-3">
                    <div class="h-10 w-10 rounded-xl
               bg-[#102372]/10
               flex items-center justify-center">
                        <span class="text-[#102372] font-bold text-sm">VEH</span>
                    </div>

                    <div>
                        <h3 class="text-base font-semibold text-gray-900">
                            Gestionar vehículos
                        </h3>
                        <p class="text-xs text-gray-500">
                            Agrega y administra los vehículos de la empresa
                        </p>
                    </div>
                </div>

                <button @click="$emit('close')" class="text-gray-400 hover:text-gray-700 cursor-pointer
                       transition text-xl leading-none">
                    ×
                </button>
            </div>

            <!-- BODY -->
            <div class="px-6 py-5 space-y-5">

                <!-- FORM -->
                <div class="grid grid-cols-1 sm:grid-cols-4 gap-3">

                    <!-- ID VEHÍCULO -->
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-medium text-gray-600 mb-1">
                            ID de vehículo
                        </label>
                        <input v-model="vehicleId" inputmode="numeric" placeholder="Ej: 12345" @input="onVehicleIdInput"
                            :class="inputClass(vehicleId)" />
                    </div>

                    <!-- PATENTE -->
                    <div>
                        <label class="block text-xs font-medium text-gray-600 mb-1">
                            Patente
                        </label>
                        <input :value="patente" @input="onPatenteInput" maxlength="8" placeholder="AB-CD-12"
                            :class="inputClass(patente)" />
                    </div>

                    <!-- TIPO -->
                    <div>
                        <label class="block text-xs font-medium text-gray-600 mb-1">
                            Tipo
                        </label>
                        <select v-model="tipo" class="w-full rounded-lg border border-gray-300 cursor-pointer
                           px-3 py-2 text-sm
                           focus:border-[#102372]
                           focus:ring-1 focus:ring-[#102372]/30
                           outline-none">
                            <option value="Camión">Camión</option>
                            <option value="Camioneta">Camioneta</option>
                            <option value="Bus">Bus</option>
                            <option value="Otro">Otro</option>
                        </select>
                    </div>
                </div>

                <!-- WARNING -->
                <div v-if="errorMsg" class="flex items-center gap-2
                    rounded-lg border border-yellow-200
                    bg-yellow-50 px-4 py-2
                    text-sm text-yellow-800">
                    ⚠ {{ errorMsg }}
                </div>

                <!-- ACTION -->
                <div class="flex justify-end">
                    <button @click="addVehiculo" class="px-4 py-2 rounded-lg cursor-pointer
                         text-sm font-medium
                         bg-[#102372] text-white
                         hover:bg-[#0c1c5a] transition">
                        Agregar vehículo
                    </button>
                </div>

                <!-- LIST -->
                <div class="border-t border-gray-200 pt-4">
                    <div v-if="vehiculos.length" class="space-y-2 max-h-[180px] overflow-y-auto pr-1">
                        <div v-for="v in vehiculos" :key="v.id" class="flex items-center justify-between
                        rounded-xl border border-gray-200
                        px-4 py-3 bg-white">

                            <div class="flex flex-col">
                                <span class="text-xs font-mono text-gray-500">
                                    {{ v.vehicle_id }}
                                </span>
                                <span class="text-sm font-medium text-gray-900">
                                    {{ v.patente }}
                                </span>
                                <span class="text-xs text-gray-500">
                                    {{ v.tipo }}
                                </span>
                            </div>

                            <div class="flex items-center gap-4">
                                <button @click="v.activo = !v.activo"
                                    class="relative inline-flex h-6 w-11 items-center rounded-full cursor-pointer"
                                    :class="v.activo ? 'bg-green-500' : 'bg-gray-300'">
                                    <span class="inline-block h-4 w-4 rounded-full bg-white
                               transition-transform" :class="v.activo ? 'translate-x-6' : 'translate-x-1'" />
                                </button>

                                <button @click="removeVehiculo(v.id)"
                                    class="text-red-500 hover:text-red-700 font-semibold cursor-pointer">
                                    ✕
                                </button>
                            </div>
                        </div>
                    </div>

                    <div v-else class="text-sm text-gray-400 text-center py-6">
                        No hay vehículos agregados
                    </div>
                </div>
            </div>

            <!-- FOOTER -->
            <div class="px-6 py-4 border-t border-gray-200
           bg-gray-50 flex justify-end">
                <button @click="$emit('close')" class="px-4 py-2 rounded-lg cursor-pointer
                       bg-gray-100 hover:bg-gray-200">
                    Listo
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
    vehiculos: {
        type: Array,
        required: true
    }
})

const vehicleId = ref('')
const patente = ref('')
const tipo = ref('Camión')
const errorMsg = ref('')

function inputClass(value) {
    return [
        'w-full rounded-lg border px-3 py-2 text-sm outline-none',
        errorMsg.value && !value ? 'border-red-400' : 'border-gray-300',
        'focus:border-[#102372] focus:ring-1 focus:ring-[#102372]/30'
    ]
}

function onVehicleIdInput(e) {
    vehicleId.value = e.target.value.replace(/[^0-9]/g, '')
    errorMsg.value = ''
}

function onPatenteInput(e) {
    let value = e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '')

    if (value.length > 2) value = value.slice(0, 2) + '-' + value.slice(2)
    if (value.length > 5) value = value.slice(0, 5) + '-' + value.slice(5)

    patente.value = value.slice(0, 8)
    errorMsg.value = ''
}

function addVehiculo() {
    if (!vehicleId.value || !patente.value) {
        errorMsg.value = 'Debes completar el ID del vehículo y la patente.'
        return
    }

    props.vehiculos.push({
        id: Date.now(),
        vehicle_id: vehicleId.value,
        patente: patente.value,
        tipo: tipo.value,
        activo: true
    })

    vehicleId.value = ''
    patente.value = ''
    tipo.value = 'Camión'
    errorMsg.value = ''
}

function removeVehiculo(id) {
    const index = props.vehiculos.findIndex(v => v.id === id)
    if (index !== -1) props.vehiculos.splice(index, 1)
}
</script>
