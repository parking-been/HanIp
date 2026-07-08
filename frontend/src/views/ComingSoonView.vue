<script setup>
defineProps({
  title: { type: String, required: true },
  description: { type: String, default: '준비 중이에요. 곧 만나요!' },
})
</script>

<template>
  <div class="coming-soon">
    <header class="page-header">
      <h1>{{ title }}</h1>
    </header>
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

h1 {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.01em;
  margin: 0;
}

.empty-state {
  height: calc(100% - 48px);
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
