<script setup>
import logo from '@/assets/icons/hanIp-logo2.png'

defineProps({
  title: { type: String, required: true },
})

// TODO: 알림 기능(백엔드) 구현되면 배지 카운트 + 클릭 시 알림 목록으로 연결
</script>

<template>
  <header class="top-bar">
    <span class="title-group">
      <img class="logo" :src="logo" alt="" />
      <span class="title">{{ title }}</span>
    </span>
    <button type="button" class="bell" aria-label="알림">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
        <path
          d="M12 3C9.5 3 7.5 5 7.5 7.5V11L5.5 14.5C5.2 15 5.6 15.6 6.2 15.6H17.8C18.4 15.6 18.8 15 18.5 14.5L16.5 11V7.5C16.5 5 14.5 3 12 3Z"
          stroke="currentColor"
          stroke-width="1.7"
          stroke-linejoin="round"
        />
        <path
          d="M10 18.5C10 19.6 10.9 20.5 12 20.5C13.1 20.5 14 19.6 14 18.5"
          stroke="currentColor"
          stroke-width="1.7"
          stroke-linecap="round"
        />
      </svg>
    </button>
  </header>
</template>

<style scoped>
.top-bar {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}

.title-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo {
  width: 22px;
  height: 22px;
  flex: 0 0 auto;
}

.title {
  font-size: var(--font-size-title);
  font-weight: 600;
  letter-spacing: -0.01em;
}

.bell {
  appearance: none;
  border: none;
  background: transparent;
  color: var(--text);
  padding: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
}

.bell:hover {
  background: var(--surface);
}
</style>
