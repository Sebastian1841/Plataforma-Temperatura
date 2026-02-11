<template>
    <div class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
        <div class="fixed inset-0 bg-slate-900/60 backdrop-blur-md transition-opacity" @click="$emit('close')"></div>

        <div
            class="relative w-full max-w-2xl bg-white rounded-3xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">

            <!-- HEADER -->
            <div class="px-8 py-6 border-b border-slate-100 flex items-center justify-between 
                        bg-gradient-to-b from-white to-slate-50/50 sticky top-0 z-10">

                <div class="flex items-center gap-4">
                    <div class="hidden sm:flex h-12 w-12 items-center justify-center rounded-2xl
                               bg-indigo-600 shadow-lg shadow-indigo-200 text-white">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24"
                            stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
                        </svg>
                    </div>

                    <div class="flex flex-col">
                        <h3 class="text-xl font-bold text-slate-900 tracking-tight leading-tight">
                            Vehículos asociados
                        </h3>

                        <div class="flex items-center gap-2 mt-1">
                            <span class="text-sm font-medium text-slate-500 max-w-[180px] truncate sm:max-w-none">
                                {{ empresa.razon_social }}
                            </span>
                            <span class="h-1 w-1 rounded-full bg-slate-300"></span>
                            <div class="flex items-center bg-indigo-50 px-2 py-0.5 rounded-md">
                                <span class="text-[11px] font-bold text-indigo-700 uppercase tracking-wide">
                                    {{ vehiculos.length }} {{ vehiculos.length === 1 ? 'Unidad' : 'Unidades' }}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- ACCIONES HEADER (NUEVO BOTÓN + CERRAR) -->
                <div class="flex items-center gap-2">
                    <button @click="showVehiculosForm = true" class="px-3 py-2 rounded-lg text-sm font-medium
                               bg-indigo-600 text-white
                               hover:bg-indigo-700 transition">
                        + Agregar vehículo
                    </button>

                    <button @click="$emit('close')" class="group p-2.5 rounded-xl border border-slate-200 bg-white text-slate-400 
                               hover:border-slate-300 hover:text-slate-700 hover:shadow-sm 
                               transition-all duration-200 active:scale-90">
                        <svg xmlns="http://www.w3.org/2000/svg"
                            class="h-5 w-5 group-hover:rotate-90 transition-transform duration-300" fill="none"
                            viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
            </div>

            <!-- BODY -->
            <div class="flex-1 overflow-y-auto p-6 bg-slate-50/30">
                <div v-if="vehiculos.length" class="space-y-3">
                    <div v-for="v in vehiculos" :key="v.id" class="group relative bg-white border border-slate-200 p-4 rounded-2xl shadow-sm
                                hover:shadow-md hover:border-indigo-200 transition-all duration-200
                                flex items-center justify-between">

                        <div class="flex items-center gap-4">
                            <div class="h-12 w-12 rounded-xl bg-slate-100 flex items-center justify-center text-slate-500
                                        group-hover:bg-indigo-50 group-hover:text-indigo-600 transition-colors">
                                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24"
                                    stroke="currentColor">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M9 17a2 2 0 11-4 0 2 2 0 014 0zM19 17a2 2 0 11-4 0 2 2 0 014 0z" />
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M13 16V6a1 1 0 00-1-1H4a1 1 0 00-1 1v10a1 1 0 001 1h1m8-1a1 1 0 01-1 1H9m4-1V8a1 1 0 011-1h2.586a1 1 0 01.707.293l3.414 3.414a1 1 0 01.293.707V16a1 1 0 01-1 1h-1m-6-1a1 1 0 001 1h1" />
                                </svg>
                            </div>

                            <div>
                                <div class="flex items-center gap-2">
                                    <span class="font-mono text-base font-bold text-slate-900 tracking-tight">
                                        {{ v.patente }}
                                    </span>
                                    <span
                                        class="text-[10px] bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded font-bold uppercase tracking-wider">
                                        {{ v.tipo }}
                                    </span>
                                </div>
                                <p class="text-xs text-slate-500 mt-0.5 font-medium">
                                    ID de flota: {{ v.vehicle_id }}
                                </p>
                            </div>
                        </div>

                        <span
                            class="inline-flex items-center px-2.5 py-1 rounded-full text-[11px] font-bold uppercase tracking-wider shadow-sm"
                            :class="v.activo
                                ? 'bg-emerald-50 text-emerald-700 border border-emerald-100'
                                : 'bg-rose-50 text-rose-700 border border-rose-100'">
                            <span class="w-1.5 h-1.5 rounded-full mr-1.5"
                                :class="v.activo ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'"></span>
                            {{ v.activo ? 'En línea' : 'Inactivo' }}
                        </span>
                    </div>
                </div>

                <div v-else class="flex flex-col items-center justify-center py-20 text-center">
                    <div
                        class="h-16 w-16 bg-slate-100 rounded-full flex items-center justify-center mb-4 text-slate-300">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" fill="none" viewBox="0 0 24 24"
                            stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M9 13h6m-3-3v6m-9 1V7a2 2 0 012-2h6l2 2h6a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
                        </svg>
                    </div>
                    <h4 class="text-slate-900 font-bold">Sin flota registrada</h4>
                    <p class="text-slate-500 text-sm mt-1 max-w-[240px]">
                        No se encontraron vehículos vinculados a la empresa <b>{{ empresa.razon_social }}</b>.
                    </p>
                </div>
            </div>

            <!-- FOOTER (SIN CAMBIOS) -->
            <div class="px-8 py-5 bg-white border-t border-slate-100 flex justify-end">
                <button @click="$emit('close')" class="w-full sm:w-auto px-6 py-2 rounded-lg
                       text-sm font-medium cursor-pointer
                       text-slate-700 bg-slate-100
                       hover:bg-slate-200 transition active:scale-95">
                    Cerrar
                </button>
            </div>
        </div>

        <!-- MODAL GESTIÓN VEHÍCULOS -->
        <EmpresaVehiculosFormModal v-if="showVehiculosForm" :vehiculos="vehiculos" @close="showVehiculosForm = false" />
    </div>
</template>

<script setup>
import { ref } from 'vue'
import EmpresaVehiculosFormModal from '@/components/EmpresasUi/EmpresaVehiculosFormModal.vue'

defineProps({
    empresa: {
        type: Object,
        required: true
    },
    vehiculos: {
        type: Array,
        default: () => []
    }
})

defineEmits(['close'])

const showVehiculosForm = ref(false)
</script>
