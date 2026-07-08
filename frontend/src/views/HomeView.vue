<script setup>
import { useRouter } from 'vue-router'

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
    <div class="home-content">
      <div class="brand-mark">한입</div>

      <h1>
        연말정산 혜택,<br />
        대화 한 번이면 충분해요
      </h1>
      <p class="lede">
        상황을 말씀해 주시면 조건을 하나씩 확인해서<br />
        받을 수 있는 혜택과 이유를 알려드려요.
      </p>

      <div class="category-list">
        <div v-for="c in CATEGORIES" :key="c.name" class="category-card">
          <span class="category-emoji" aria-hidden="true">{{ c.emoji }}</span>
          <div class="category-text">
            <div class="category-name">{{ c.name }}</div>
            <div class="category-desc">{{ c.desc }}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="home-footer">
      <button class="cta" type="button" @click="startChat">대화 시작하기</button>
      <p class="footer-hint">아직 계정이 없어도 바로 시작할 수 있어요</p>
    </div>
  </div>
</template>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100dvh;
  max-width: 560px;
  margin: 0 auto;
  padding: 56px 28px 28px;
  background: var(--bg);
}

.brand-mark {
  display: inline-block;
  font-size: 15px;
  font-weight: 700;
  color: var(--blue);
  background: var(--blue-wash);
  padding: 6px 12px;
  border-radius: 10px;
  margin-bottom: 28px;
}

h1 {
  font-size: 30px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.35;
  margin: 0 0 14px;
  text-wrap: balance;
}

.lede {
  font-size: 16px;
  color: var(--text-muted);
  line-height: 1.6;
  margin: 0 0 36px;
}

.category-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.category-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  background: var(--surface);
  border-radius: 16px;
}

.category-emoji {
  flex: 0 0 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  background: var(--bg);
  border-radius: 12px;
}

.category-name {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 2px;
}

.category-desc {
  font-size: 13px;
  color: var(--text-muted);
  line-height: 1.4;
}

.home-footer {
  flex: 0 0 auto;
  padding-top: 24px;
}

.cta {
  width: 100%;
  appearance: none;
  border: none;
  border-radius: 14px;
  background: var(--blue);
  color: #fff;
  font-family: inherit;
  font-size: 16px;
  font-weight: 700;
  padding: 17px;
  cursor: pointer;
  transition:
    background-color 120ms ease,
    transform 60ms ease;
}

.cta:hover {
  background: var(--blue-strong);
}

.cta:active {
  transform: scale(0.98);
}

.cta:focus-visible {
  outline: 2px solid var(--blue);
  outline-offset: 2px;
}

.footer-hint {
  text-align: center;
  font-size: 12.5px;
  color: var(--text-muted);
  margin: 12px 0 0;
}

@media (max-width: 400px) {
  .home {
    padding: 40px 20px 20px;
  }
  h1 {
    font-size: 26px;
  }
}
</style>
