<template>
  <!-- CONTENEDOR PRINCIPAL CON ALTURA -->
  <div class="flex flex-col overflow-hidden
         max-h-[calc(100vh-220px)]">

    <!-- LISTA SCROLLEABLE -->
    <div class="flex-1 overflow-y-auto space-y-2 pr-1">

      <UserCard v-for="u in users" :key="u.id" :user="u" :selected="u.id === selectedId"
        :checked="checkedIds.includes(u.id)" @select="$emit('select', u)" @toggle="$emit('toggle', u.id)" />

      <div v-if="!users.length" class="text-sm text-gray-400 text-center py-6">
        No hay usuarios registrados
      </div>

    </div>
  </div>
</template>

<script setup>
import UserCard from "./UserCard.vue"

defineProps({
  users: {
    type: Array,
    required: true
  },
  selectedId: {
    type: Number,
    default: null
  },
  checkedIds: {
    type: Array,
    default: () => []
  }
})

defineEmits(["select", "toggle"])
</script>
