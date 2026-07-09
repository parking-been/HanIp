<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

defineProps({
  description: { type: String, default: '준비 중이에요. 곧 만나요!' },
  showLogout: { type: Boolean, default: false },
})

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="coming-soon">
    <div class="empty-state">
      <span class="empty-icon" aria-hidden="true">🛠️</span>
      <p class="empty-text">{{ description }}</p>
      <button
        v-if="showLogout && route.name === 'mypage'"
        class="logout-btn"
        type="button"
        @click="handleLogout"
      >
        로그아웃
      </button>
    </div>
  </div>
</template>

<style scoped>
.coming-soon {
  height: 100%;
  overflow-y: auto;
  padding: 24px var(--page-padding-x);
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
  font-size: var(--font-size-caption);
  color: var(--text-muted);
  margin: 0;
}

.logout-btn {
  appearance: none;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--bg);
  color: var(--danger);
  font-family: inherit;
  font-size: var(--font-size-caption);
  font-weight: 600;
  padding: 12px 24px;
  margin-top: 8px;
  cursor: pointer;
  transition: background-color 120ms ease;
}

.logout-btn:hover {
  background: var(--danger-wash);
}
</style>
