<script setup>
import BottomNav from '@/components/BottomNav.vue'
</script>

<template>
  <div class="app-shell">
    <div class="app-outlet">
      <RouterView />
    </div>
    <BottomNav />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  max-width: 560px;
  margin: 0 auto;
  background: var(--bg);
}

.app-outlet {
  flex: 1 1 auto;
  min-height: 0;
}
</style>
