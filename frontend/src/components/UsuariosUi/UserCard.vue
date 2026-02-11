<template>
  <div
    class="flex items-start gap-3 rounded-lg border p-3 cursor-pointer
           transition
           hover:bg-gray-50"
    :class="[
      selected
        ? 'border-[#102372] bg-[#102372]/5 shadow-sm'
        : 'border-gray-200 bg-white'
    ]"
    @click="$emit('select', user)"
  >
    <!-- CHECK -->
    <input
      type="checkbox"
      :checked="checked"
      @click.stop
      @change="$emit('toggle', user.id)"
      class="mt-1 h-4 w-4 rounded border-gray-300
             text-[#102372] focus:ring-[#102372]/40"
    />

    <!-- AVATAR -->
    <div
      class="h-9 w-9 rounded-lg
             bg-[#102372]/10 text-[#102372]
             flex items-center justify-center
             text-sm font-semibold shrink-0"
    >
      {{ initials }}
    </div>

    <!-- INFO -->
    <div class="flex-1 min-w-0">
      <p class="text-sm font-semibold text-gray-800 truncate">
        {{ user.nombre }} {{ user.apellido }}
      </p>

      <p class="text-xs text-gray-500 truncate">
        {{ user.email }}
      </p>

      <div class="mt-1 flex items-center gap-2">
        <span
          v-if="user.rol"
          class="inline-flex items-center px-2 py-0.5 rounded-full
                 text-[11px] font-medium
                 bg-gray-100 text-gray-600"
        >
          {{ user.rol }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
  user: {
    type: Object,
    required: true
  },
  selected: {
    type: Boolean,
    default: false
  },
  checked: {
    type: Boolean,
    default: false
  }
})

defineEmits(["select", "toggle"])

const initials = computed(() => {
  const n = props.user?.nombre?.[0] || ""
  const a = props.user?.apellido?.[0] || ""
  return (n + a).toUpperCase() || "U"
})
</script>
