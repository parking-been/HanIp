<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const BENEFITS = [
  {
    emoji: '🏠',
    name: '월세 세액공제',
    headline: '최대 17%',
    tag: '#월세환급',
    prompt: '월세 살아',
  },
  {
    emoji: '👓',
    name: '의료비 세액공제',
    headline: '연 50만원',
    tag: '#안경·렌즈',
    prompt: '안경 샀어요',
  },
  {
    emoji: '💳',
    name: '신용카드 소득공제',
    headline: '최대 30%',
    tag: '#카드공제',
    prompt: '신용카드 많이 썼어요',
  },
]

function openChat() {
  // TODO: prompt를 초기 메시지로 넘겨서 바로 상담 시작하도록 연결
  router.push({ name: 'chat' })
}
</script>

<template>
  <div class="benefits">
    <header class="benefits-header">
      <h1>절세추천</h1>
      <p class="lede">지금 받을 수 있는 혜택을 찾아보세요</p>
    </header>

    <div class="benefit-grid">
      <button
        v-for="b in BENEFITS"
        :key="b.name"
        type="button"
        class="benefit-card"
        @click="openChat"
      >
        <span class="benefit-emoji" aria-hidden="true">{{ b.emoji }}</span>
        <span class="benefit-name">{{ b.name }}</span>
        <span class="benefit-headline">{{ b.headline }}</span>
        <span class="benefit-tag">{{ b.tag }}</span>
      </button>
    </div>

    <div class="more-card">
      <div class="more-text">
        <div class="more-title">더 많은 혜택 찾기</div>
        <div class="more-desc">AI도우미에게 상황을 말씀해 주시면 바로 확인해드려요</div>
      </div>
      <span class="more-icon" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
          <circle cx="10.5" cy="10.5" r="6.5" stroke="currentColor" stroke-width="2" />
          <path d="M20 20L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
        </svg>
      </span>
    </div>
  </div>
</template>

<style scoped>
.benefits {
  height: 100%;
  overflow-y: auto;
  padding: 24px 20px 32px;
  background: var(--bg);
}

.benefits-header {
  margin-bottom: 20px;
}

h1 {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.01em;
  margin: 0 0 6px;
}

.lede {
  font-size: 14px;
  color: var(--text-muted);
  margin: 0;
}

.benefit-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 14px;
}

.benefit-card {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--bg);
  border-radius: 18px;
  padding: 18px 16px;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 8px;
  cursor: pointer;
  font-family: inherit;
  transition: border-color 120ms ease;
}

.benefit-card:hover {
  border-color: var(--blue);
}

.benefit-card:nth-child(3) {
  grid-column: 1 / -1;
}

.benefit-emoji {
  font-size: 22px;
}

.benefit-name {
  font-size: 13.5px;
  color: var(--text-muted);
  font-weight: 600;
}

.benefit-headline {
  font-size: 19px;
  font-weight: 700;
  color: var(--text);
}

.benefit-tag {
  font-size: 12px;
  color: var(--blue);
  font-weight: 600;
}

.more-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: var(--blue);
  color: #fff;
  border-radius: 18px;
  padding: 18px 20px;
}

.more-title {
  font-size: 15px;
  font-weight: 700;
  margin-bottom: 4px;
}

.more-desc {
  font-size: 12.5px;
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.4;
}

.more-icon {
  flex: 0 0 auto;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
