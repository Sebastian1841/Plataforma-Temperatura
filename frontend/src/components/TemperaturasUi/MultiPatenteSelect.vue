<template>
  <div class="relative w-full select-none" ref="wrapper">

    <!-- LABEL -->
    <label class="block text-sm font-semibold text-gray-700 mb-1">
      Patentes
    </label>

    <!-- CAMPO -->
    <button
      @click="toggle"
      class="w-full h-[42px] bg-white rounded-xl px-3
             border border-gray-200 shadow-[0_1px_0_rgba(0,0,0,0.02)]
             hover:bg-[#102372]/[0.04] hover:border-gray-300 transition
             flex items-center justify-between overflow-hidden"
      type="button"
    >
      <div class="flex items-center w-full gap-3 min-w-0">
        <!-- CONTADOR -->
        <span class="text-[11px] text-gray-500 whitespace-nowrap flex-none">
          Seleccionadas:
          <span class="font-semibold text-[#102372]">
            {{ modelValue.length }}
          </span>
        </span>

        <!-- SCROLL REAL -->
        <div
          class="flex-1 min-w-0 max-w-full
                 overflow-x-auto whitespace-nowrap flex gap-1.5 pr-2 scroll-area"
        >
          <span
            v-if="!modelValue.length"
            class="text-gray-400 text-[12px] select-none"
          >
            Buscar patente...
          </span>

          <span
            v-for="p in modelValue"
            :key="p.user_id"
            class="bg-[#102372]/90 text-white text-[11px] px-2.5 py-1
                   rounded-lg whitespace-nowrap cursor-default"
          >
            {{ p.surname }}
          </span>
        </div>
      </div>

      <span class="text-gray-500 pl-2 flex-none text-[12px]">▾</span>
    </button>

    <!-- DROPDOWN (más minimal + compacto) -->
    <transition name="fadeDown">
      <div
        v-if="open"
        ref="dropdown"
        class="absolute z-30 mt-2 w-full
               bg-white rounded-xl border border-gray-200
               shadow-[0_12px_24px_rgba(15,23,42,0.10)]
               overflow-hidden"
        style="top: calc(100% + 6px); left: 0;"
      >
        <!-- BUSCADOR -->
        <div class="p-2">
          <input
            v-model="search"
            placeholder="Filtrar..."
            class="w-full h-8 text-[12px] px-2.5 rounded-lg
                   bg-gray-50 border border-gray-200
                   focus:bg-white focus:border-[#102372]/40 focus:ring-2 focus:ring-[#102372]/20
                   outline-none"
          />
        </div>

        <!-- LISTA -->
        <div class="max-h-48 overflow-y-auto">
          <button
            v-for="p in filtered"
            :key="p.user_id"
            type="button"
            class="w-full px-3 py-1.5 flex justify-between items-center
                   text-left text-[12px]
                   hover:bg-[#102372]/[0.06] transition"
            @click="toggleSelect(p)"
          >
            <span class="text-gray-800 truncate">
              {{ p.surname }}
            </span>

            <!-- check minimal -->
            <span
              v-if="isSelected(p)"
              class="h-4 w-4 rounded-md bg-[#102372] text-white
                     flex items-center justify-center text-[11px] font-bold flex-none"
              aria-label="seleccionado"
            >
              ✓
            </span>
            <span v-else class="h-4 w-4 flex-none"></span>
          </button>

          <div
            v-if="!filtered.length"
            class="px-3 py-2 text-[12px] text-gray-400"
          >
            No se encontraron resultados
          </div>
        </div>

        <!-- FOOTER (compacto) -->
        <div class="px-2.5 py-2 bg-gray-50 border-t border-gray-200 flex justify-between items-center">
          <button
            type="button"
            class="text-[12px] text-gray-500 hover:text-red-600 transition font-medium"
            @click="clear"
          >
            Limpiar
          </button>

          <button
            type="button"
            class="h-8 px-3 text-[12px] rounded-lg text-white font-semibold
                   bg-[#102372] hover:bg-[#0b1a55]
                   shadow-sm transition"
            @click="apply"
          >
            OK
          </button>
        </div>
      </div>
    </transition>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue"

const props = defineProps({
  patentes: Array,
  modelValue: Array
})

const emit = defineEmits(["update:modelValue"])

const wrapper = ref(null)
const open = ref(false)
const search = ref("")
const temp = ref([])

const toggle = () => {
  temp.value = [...props.modelValue]
  open.value = !open.value
}

const onClickOutside = e => {
  if (wrapper.value && !wrapper.value.contains(e.target)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener("mousedown", onClickOutside))
onBeforeUnmount(() => document.removeEventListener("mousedown", onClickOutside))

const filtered = computed(() =>
  props.patentes.filter(p =>
    (p.surname || "").toLowerCase().includes(search.value.toLowerCase())
  )
)

const isSelected = p =>
  temp.value.some(x => x.user_id === p.user_id)

const toggleSelect = p => {
  if (isSelected(p)) {
    temp.value = temp.value.filter(x => x.user_id !== p.user_id)
  } else {
    temp.value.push(p)
  }
}

const clear = () => {
  temp.value = []
  emit("update:modelValue", [])
}

const apply = () => {
  emit("update:modelValue", [...temp.value])
  open.value = false
}
</script>

<style scoped>
.fadeDown-enter-active,
.fadeDown-leave-active {
  transition: all .16s ease;
}

.fadeDown-enter-from,
.fadeDown-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* ===== Scroll horizontal elegante ===== */
.scroll-area {
  scrollbar-width: thin;
  scrollbar-color: #7a90d6 transparent;
}

.scroll-area::-webkit-scrollbar {
  height: 6px;
}

.scroll-area::-webkit-scrollbar-thumb {
  background: #7a90d6;
  border-radius: 50px;
}

.scroll-area::-webkit-scrollbar-track {
  background: transparent;
}
</style>
