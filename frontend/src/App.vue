<script setup>
import { useRoute } from 'vue-router'
import TopBar from '@/components/TopBar.vue'
import BottomNav from '@/components/BottomNav.vue'

const route = useRoute()
</script>

<template>
  <div class="app-shell">
    <TopBar :title="route.meta.title" />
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
