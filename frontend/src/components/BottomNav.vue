<script setup>
const TABS = [
  { name: 'home', label: '홈', icon: 'M4 11L12 4L20 11V20H14V14H10V20H4V11Z' },
  { name: 'benefits', label: '절세추천', icon: 'M12 3L14.5 9L21 9.5L16 14L17.5 20.5L12 17L6.5 20.5L8 14L3 9.5L9.5 9L12 3Z' },
  { name: 'chat', label: 'AI도우미', icon: 'M4 5H20V16H8L4 20V5Z' },
  { name: 'policy', label: '정책', icon: 'M6 3H15L19 7V21H6V3Z M14 3V8H19' },
  { name: 'mypage', label: '마이페이지', icon: 'M12 12C14.2 12 16 10.2 16 8S14.2 4 12 4S8 5.8 8 8S9.8 12 12 12ZM12 14C8.7 14 4 15.5 4 18.5V20H20V18.5C20 15.5 15.3 14 12 14Z' },
]
</script>

<template>
  <nav class="bottom-nav">
    <RouterLink
      v-for="tab in TABS"
      :key="tab.name"
      :to="{ name: tab.name }"
      class="nav-item"
      :class="{ 'is-primary': tab.name === 'chat' }"
      custom
      v-slot="{ isActive, navigate }"
    >
      <button
        type="button"
        class="nav-item"
        :class="{ 'is-primary': tab.name === 'chat', 'is-active': isActive }"
        @click="navigate"
      >
        <span class="nav-icon">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path :d="tab.icon" fill="currentColor" />
          </svg>
        </span>
        <span class="nav-label">{{ tab.label }}</span>
      </button>
    </RouterLink>
  </nav>
</template>

<style scoped>
.bottom-nav {
  flex: 0 0 auto;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  align-items: end;
  gap: 4px;
  padding: 8px 6px calc(8px + env(safe-area-inset-bottom));
  background: var(--bg);
  border-top: 1px solid var(--border);
}

.nav-item {
  appearance: none;
  border: none;
  background: transparent;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 6px 2px;
  color: var(--text-muted);
  font-family: inherit;
  cursor: pointer;
  border-radius: var(--radius-sm);
  width: 100%;
}

.nav-item.is-active {
  color: var(--blue);
}

.nav-label {
  font-size: 11px;
  font-weight: 600;
}

.nav-item.is-primary {
  color: #fff;
  margin-top: -22px;
}

.nav-item.is-primary .nav-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-pill);
  background: var(--blue);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-md);
}

.nav-item.is-primary .nav-label {
  color: var(--text-muted);
}

.nav-item.is-primary.is-active .nav-icon {
  background: var(--blue-strong);
}
</style>
