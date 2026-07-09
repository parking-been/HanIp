<script setup>
import { useRoute } from 'vue-router'
import TopBar from '@/components/TopBar.vue'
import BottomNav from '@/components/BottomNav.vue'

const route = useRoute()
</script>

<template>
  <div class="app-shell">
    <TopBar v-if="!route.meta.bare" :title="route.meta.title" />
    <div class="app-outlet">
      <RouterView />
    </div>
    <BottomNav v-if="!route.meta.bare" />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  width: 100%;
  max-width: 560px;
  margin: 0 auto;
  background: var(--bg);
}

.app-outlet {
  flex: 1 1 auto;
  min-height: 0;
}

/* 데스크톱 폭에서는 배경(--shell-backdrop)과 분리된 카드형 프레임으로
   보이도록 둥근 모서리 + 그림자 + 위아래 여백을 준다. */
@media (min-width: 561px) {
  .app-shell {
    height: calc(100dvh - 64px);
    margin: 32px auto;
    border-radius: 28px;
    box-shadow: var(--shadow-md);
    overflow: hidden;
  }
}
</style>
