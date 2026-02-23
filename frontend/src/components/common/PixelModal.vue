<script setup lang="ts">
const props = defineProps<{
  show: boolean
  title?: string
  closable?: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

function handleOverlayClick() {
  if (props.closable !== false) {
    emit('close')
  }
}
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="pixel-modal-overlay" @click.self="handleOverlayClick">
        <div class="pixel-modal pixel-slide-up">
          <div class="pixel-modal__header">
            <h3 v-if="title">{{ title }}</h3>
            <slot name="header" />
            <button
              v-if="closable !== false"
              class="pixel-modal__close"
              @click="$emit('close')"
            >
              &times;
            </button>
          </div>
          <div class="pixel-modal__body">
            <slot />
          </div>
          <div v-if="$slots.footer" class="pixel-modal__footer">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .pixel-modal,
.modal-leave-active .pixel-modal {
  transition: transform 0.2s ease;
}

.modal-enter-from .pixel-modal,
.modal-leave-to .pixel-modal {
  transform: translateY(20px);
}

.pixel-modal__header h3 {
  margin: 0;
  color: var(--pixel-primary);
  font-size: 12px;
}

.pixel-modal__footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 2px solid var(--pixel-border);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>
