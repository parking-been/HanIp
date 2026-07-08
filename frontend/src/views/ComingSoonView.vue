<script setup>
defineProps({
  description: { type: String, default: '준비 중이에요. 곧 만나요!' },
})
</script>

<template>
  <div class="coming-soon">
    <div class="empty-state">
      <span class="empty-icon" aria-hidden="true">🛠️</span>
      <p class="empty-text">{{ description }}</p>
    </div>
  </div>
</template>

<style scoped>
.coming-soon {
  height: 100%;
  overflow-y: auto;
  padding: 24px 20px;
}

.empty-state {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  text-align: center;
}

.empty-icon {
  font-size: 32px;
}

.empty-text {
  font-size: 14px;
  color: var(--text-muted);
  margin: 0;
}
</style>
