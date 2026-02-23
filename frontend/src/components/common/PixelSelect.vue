<script setup lang="ts">
const modelValue = defineModel<string>()

defineProps<{
  options: { value: string; label: string }[]
  placeholder?: string
  disabled?: boolean
}>()
</script>

<template>
  <select
    v-model="modelValue"
    :disabled="disabled"
    class="pixel-select"
  >
    <option v-if="placeholder" value="" disabled>{{ placeholder }}</option>
    <option
      v-for="option in options"
      :key="option.value"
      :value="option.value"
    >
      {{ option.label }}
    </option>
  </select>
</template>
