<script setup>
import { useRouter } from 'vue-router'
import IconBadge from '@/components/IconBadge.vue'

const router = useRouter()

const CATEGORIES = [
  { emoji: '🏠', name: '월세 세액공제', desc: '무주택 세대주가 낸 월세, 최대 17% 돌려받아요' },
  { emoji: '👓', name: '의료비 세액공제', desc: '안경·렌즈 같은 시력교정 비용도 대상이에요' },
  { emoji: '💳', name: '신용카드 소득공제', desc: '카드 쓴 만큼 소득공제, 비율만 확인하면 돼요' },
]

function startChat() {
  router.push({ name: 'chat' })
}
</script>

<template>
  <div class="home">
    <div class="hero">
      <h1>
        연말정산 혜택,<br />
        대화 한 번이면 충분해요
      </h1>
      <p class="lede">
        상황을 말씀해 주시면 조건을 하나씩 확인해서<br />
        받을 수 있는 혜택과 이유를 알려드려요.
      </p>
      <button class="cta" type="button" @click="startChat">대화 시작하기</button>
      <p class="hero-hint">아직 계정이 없어도 바로 시작할 수 있어요</p>
    </div>

    <div class="home-body">
      <h2 class="section-title">이런 혜택부터 확인해보세요</h2>
      <div class="category-grid">
        <div v-for="c in CATEGORIES" :key="c.name" class="category-card">
          <IconBadge shape="square" tone="blue" :size="44" class="category-icon">
            <span aria-hidden="true">{{ c.emoji }}</span>
          </IconBadge>
          <div class="category-name">{{ c.name }}</div>
          <div class="category-desc">{{ c.desc }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.home {
  height: 100%;
  overflow-y: auto;
  background: var(--bg);
}

.hero {
  padding: 40px var(--page-padding-x) 32px;
  background: linear-gradient(135deg, var(--blue), var(--blue-strong));
  border-radius: 0 0 28px 28px;
  color: #fff;
}

h1 {
  font-size: var(--font-size-display);
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.35;
  margin: 0 0 14px;
  text-wrap: balance;
}

.lede {
  font-size: var(--font-size-body);
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.6;
  margin: 0 0 28px;
}

.cta {
  width: 100%;
  appearance: none;
  border: none;
  border-radius: var(--radius-pill);
  background: #fff;
  color: var(--blue-strong);
  font-family: inherit;
  font-size: var(--font-size-button);
  font-weight: 700;
  padding: 16px;
  cursor: pointer;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
  transition: transform 60ms ease;
}

.cta:active {
  transform: scale(0.98);
}

.cta:focus-visible {
  outline: 2px solid #fff;
  outline-offset: 2px;
}

.hero-hint {
  text-align: center;
  font-size: var(--font-size-micro);
  color: rgba(255, 255, 255, 0.75);
  margin: 12px 0 0;
}

.home-body {
  padding: 28px var(--page-padding-x) 32px;
}

.section-title {
  font-size: var(--font-size-caption);
  font-weight: 700;
  color: var(--text-muted);
  margin: 0 0 14px;
}

.category-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.category-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 18px 14px;
  background: var(--surface);
  border: var(--elevation-border);
  box-shadow: var(--elevation-shadow);
  border-radius: var(--radius-lg);
}

.category-icon {
  font-size: 21px;
}

.category-name {
  font-size: var(--font-size-body);
  font-weight: 700;
}

.category-desc {
  font-size: var(--font-size-micro);
  color: var(--text-muted);
  line-height: 1.45;
}

@media (max-width: 400px) {
  .hero {
    padding-top: 36px;
    padding-bottom: 28px;
  }
  h1 {
    font-size: 25px;
  }
  .home-body {
    padding-top: 24px;
    padding-bottom: 28px;
  }
}
</style>
