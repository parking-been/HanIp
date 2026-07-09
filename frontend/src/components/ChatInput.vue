<script setup>
import { ref } from 'vue'

const emit = defineEmits(['send'])
const text = ref('')

function submit() {
  const value = text.value.trim()
  if (!value) return
  emit('send', value)
  text.value = ''
}
</script>

<template>
  <form class="chat-input-bar" @submit.prevent="submit">
    <input v-model="text" type="text" placeholder="메시지를 입력하세요" />
    <button class="send-btn" type="submit" :disabled="!text.trim()" aria-label="전송">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
        <path d="M4 12L20 4L14 20L11 13L4 12Z" fill="currentColor" />
      </svg>
    </button>
  </form>
</template>

<style scoped>
.chat-input-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  background: var(--bg);
  border: var(--elevation-border);
  box-shadow: var(--elevation-shadow);
  border-radius: var(--radius-pill);
  padding: 6px 6px 6px 18px;
}

.chat-input-bar input {
  flex: 1;
  border: none;
  background: transparent;
  font-family: inherit;
  font-size: var(--font-size-body);
  color: var(--text);
  outline: none;
}

.chat-input-bar input::placeholder {
  color: var(--text-muted);
}

.send-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-pill);
  border: none;
  background: var(--blue);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex: 0 0 40px;
  transition: background-color 120ms ease;
}

.send-btn:hover:not(:disabled) {
  background: var(--blue-strong);
}

.send-btn:disabled {
  background: var(--border);
  color: var(--text-muted);
  cursor: not-allowed;
}
</style>
