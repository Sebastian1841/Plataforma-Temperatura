<template>
  <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between bg-transparent py-2">

    <!-- SEARCH -->
    <div class="w-full sm:max-w-sm">
      <div class="group flex w-full border border-gray-300 rounded-lg overflow-hidden
               shadow-inner bg-white focus-within:border-[#102372]
               focus-within:ring-1 focus-within:ring-[#102372]/30 transition-all duration-200">
        <div class="flex items-center justify-center px-3 bg-gray-100 text-gray-500">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>

        <input v-model="search" type="text" placeholder="Buscar empresa…"
          class="flex-1 p-2 text-sm text-gray-900 placeholder-gray-400 focus:outline-none" />

        <button v-if="search" @click="clearSearch" class="flex-none px-3 py-2 bg-[#102372] hover:bg-[#0c1c5a]
                 text-white font-semibold text-xs transition cursor-pointer whitespace-nowrap">
          Limpiar
        </button>
      </div>
    </div>

    <!-- ACTIONS -->
    <div class="flex flex-col-reverse gap-2 sm:flex-row sm:items-center">

      <!-- EDITAR -->
      <transition name="pop">
        <button v-if="selectedCount > 0" @click="$emit('edit')" class="inline-flex items-center gap-2 px-3 py-2 rounded-lg
           text-sm font-medium cursor-pointer
           bg-indigo-50 text-indigo-600 border border-indigo-100
           hover:bg-indigo-100 hover:text-indigo-700
           transition-all active:scale-95 shadow-sm">
          <SvgIcon name="pencil" class="w-4 h-4" />
          Editar
        </button>
      </transition>


      <!-- ELIMINAR -->
      <transition name="pop">
        <button v-if="selectedCount > 0" @click="$emit('delete')" class="inline-flex items-center gap-2 px-3 py-2 rounded-lg
                 text-sm font-medium cursor-pointer
                 bg-rose-50 text-rose-600 border border-rose-100
                 hover:bg-rose-100 hover:text-rose-700
                 transition-all active:scale-95 shadow-sm">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Eliminar
          <span class="inline-flex items-center justify-center min-w-[20px] h-[20px]
                       rounded-full bg-rose-600 text-white text-[10px] font-bold">
            {{ selectedCount }}
          </span>
        </button>
      </transition>

      <!-- AGREGAR -->
      <button @click="$emit('add')" class="inline-flex items-center justify-center
               rounded-lg px-4 py-2 cursor-pointer
               text-sm font-medium
               bg-[#102372] text-white
               hover:bg-[#0c1c5a]
               transition active:scale-95 shadow-sm">
        Agregar empresa
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import SvgIcon from '@/components/icons/SvgIcon.vue'


defineProps({
  selectedCount: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['search', 'add', 'delete', 'edit'])
const search = ref('')

watch(search, value => {
  emit('search', value)
})

function clearSearch() {
  search.value = ''
}
</script>

<style scoped>
.pop-enter-active {
  transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.pop-leave-active {
  transition: all 0.2s ease;
}

.pop-enter-from {
  opacity: 0;
  transform: scale(0.9) translateY(5px);
}

.pop-leave-to {
  opacity: 0;
  transform: scale(0.9);
}
</style>
