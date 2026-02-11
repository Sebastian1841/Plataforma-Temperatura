<template>
  <div class="space-y-6">
    <div
      v-for="section in filteredModules"
      :key="section.section"
      class="group"
    >
      <div class="flex items-center gap-3 mb-3">
        <h4 class="text-[10px] font-black uppercase tracking-[1.5px] text-slate-400">
          {{ section.section }}
        </h4>
        <div class="h-[1px] flex-1 bg-slate-100 group-hover:bg-slate-200 transition-colors"></div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <label
          v-for="item in section.items"
          :key="item.permission"
          :class="[
            isChecked(item.permission) 
              ? 'border-[#102372]/20 bg-blue-50/30 ring-1 ring-[#102372]/5' 
              : 'border-slate-200 bg-white opacity-70 hover:opacity-100 hover:border-slate-300'
          ]"
          class="flex items-center justify-between p-3 rounded-xl border cursor-pointer transition-all duration-200"
        >
          <div class="flex items-center gap-3">
            <div class="relative flex items-center">
              <input
                type="checkbox"
                class="peer absolute h-5 w-5 opacity-0 cursor-pointer"
                :checked="isChecked(item.permission)"
                @change="toggle(item.permission)"
              />
              <div 
                :class="[
                  isChecked(item.permission) 
                    ? 'bg-[#102372] border-[#102372]' 
                    : 'bg-white border-slate-300'
                ]"
                class="h-5 w-5 rounded-md border-2 transition-all flex items-center justify-center"
              >
                <svg
                  v-if="isChecked(item.permission)"
                  class="h-3 w-3 text-white"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="3"
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              </div>
            </div>

            <div class="flex flex-col">
              <span 
                :class="isChecked(item.permission) ? 'text-slate-900 font-semibold' : 'text-slate-600'"
                class="text-xs transition-colors"
              >
                {{ item.label }}
              </span>
            </div>
          </div>

          <div class="flex items-center gap-1.5">
            <span
              v-if="isFromRole(item.permission)"
              class="text-[9px] font-bold px-2 py-0.5 rounded-full bg-slate-200 text-slate-600 border border-slate-300 uppercase tracking-tighter"
            >
              Rol
            </span>

            <span
              v-else-if="modelValue.extra.includes(item.permission)"
              class="text-[9px] font-bold px-2 py-0.5 rounded-full bg-[#102372]/10 text-[#102372] border border-[#102372]/20 uppercase tracking-tighter"
            >
              Extra
            </span>
            
            <span
              v-if="isFromRole(item.permission) && modelValue.hidden.includes(item.permission)"
              class="text-[9px] font-bold px-2 py-0.5 rounded-full bg-red-50 text-red-500 border border-red-100 uppercase tracking-tighter"
            >
              Excluido
            </span>
          </div>
        </label>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
  modelValue: { type: Object, required: true },
  rolePermissions: { type: Array, required: true },
  modules: { type: Array, required: true }
})

const emit = defineEmits(["update:modelValue"])

/**
 * ⛔ Se excluye dashboard.temperatura del render
 */
const filteredModules = computed(() =>
  props.modules
    .map(section => ({
      ...section,
      items: section.items.filter(
        item => item.permission !== "dashboard.temperatura"
      )
    }))
    .filter(section => section.items.length > 0)
)

function isChecked(permission) {
  if (props.modelValue.hidden.includes(permission)) return false
  if (props.modelValue.extra.includes(permission)) return true
  return props.rolePermissions.includes(permission)
}

function isFromRole(permission) {
  return props.rolePermissions.includes(permission)
}

function toggle(permission) {
  const extra = new Set(props.modelValue.extra)
  const hidden = new Set(props.modelValue.hidden)

  if (isFromRole(permission)) {
    hidden.has(permission) ? hidden.delete(permission) : hidden.add(permission)
  } else {
    extra.has(permission) ? extra.delete(permission) : extra.add(permission)
  }

  emit("update:modelValue", {
    extra: [...extra],
    hidden: [...hidden]
  })
}
</script>
