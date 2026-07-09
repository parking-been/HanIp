<script setup>
defineProps({
  role: {
    type: String,
    required: true,
    validator: (v) => ['user', 'assistant'].includes(v),
  },
  content: { type: String, required: true },
})
</script>

<template>
  <div class="bubble-row" :class="{ 'from-user': role === 'user' }">
    <div class="bubble" :class="role">{{ content }}</div>
  </div>
</template>

<style scoped>
.bubble-row {
  display: flex;
}
.bubble-row.from-user {
  justify-content: flex-end;
}

.bubble {
  max-width: 78%;
  padding: 12px 16px;
  font-size: var(--font-size-body);
  line-height: 1.5;
}

.bubble.user {
  background: var(--blue);
  color: #fff;
  border-radius: var(--radius-lg) var(--radius-lg) 4px var(--radius-lg);
}

.bubble.assistant {
  background: var(--bg);
  color: var(--text);
  border: var(--elevation-border);
  box-shadow: var(--elevation-shadow);
  border-radius: var(--radius-lg) var(--radius-lg) var(--radius-lg) 4px;
}
</style>
