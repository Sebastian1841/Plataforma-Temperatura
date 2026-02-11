<template>
  <div class="flex justify-between items-start gap-4 text-sm">
    <span class="text-gray-500">
      {{ label }}
    </span>

    <span class="font-medium text-gray-800 text-right break-all">
      {{ value || "—" }}
    </span>
  </div>
</template>

<script setup>
defineProps({
  label: {
    type: String,
    required: true
  },
  value: {
    type: [String, Number],
    default: ""
  }
})
</script>
