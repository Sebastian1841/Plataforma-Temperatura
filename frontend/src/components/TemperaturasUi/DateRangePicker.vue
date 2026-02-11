<template>
  <div class="w-full space-y-3">

    <!-- DESDE -->
    <div>
      <label class="block text-xs font-semibold text-gray-600 mb-1">
        Desde
      </label>

      <input
        type="date"
        class="w-full border border-gray-300 rounded-xl px-3 h-[40px]
               text-gray-800 bg-white shadow-sm
               focus:outline-none focus:ring-2 focus:ring-[#102372]
               transition"
        :value="from"
        @input="$emit('update:from', $event.target.value)"
      />
    </div>

    <!-- HASTA -->
    <div>
      <label class="block text-xs font-semibold text-gray-600 mb-1">
        Hasta
      </label>

      <input
        type="date"
        class="w-full border border-gray-300 rounded-xl px-3 h-[40px]
               text-gray-800 bg-white shadow-sm
               focus:outline-none focus:ring-2 focus:ring-[#102372]
               transition"
        :value="to"
        @input="$emit('update:to', $event.target.value)"
      />
    </div>

  </div>
</template>

<script setup>
defineProps({
  from: String,
  to: String
})
</script>
