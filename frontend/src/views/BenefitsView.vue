<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { scanBenefits } from '@/api/client'
import { useProfileStore } from '@/stores/profile'
import { useCoachingStore } from '@/stores/coaching'

const router = useRouter()
const profileStore = useProfileStore()
const coachingStore = useCoachingStore()

const candidates = ref([])
const loading = ref(true)
const errorMessage = ref('')

const STATUS_BADGE = {
  '신청 가능': { label: '지금 신청 가능', class: 'badge-met' },
  '확인 필요': { label: '확인 필요', class: 'badge-warn' },
}

async function loadCandidates() {
  loading.value = true
  errorMessage.value = ''
  try {
    const data = await scanBenefits(profileStore.profile)
    candidates.value = data.candidates
  } catch {
    errorMessage.value = '혜택을 불러오지 못했어요. FastAPI 서버가 켜져 있는지 확인해 주세요.'
  } finally {
    loading.value = false
  }
}

onMounted(loadCandidates)

function openCoaching(candidate) {
  coachingStore.start(candidate)
  router.push({ name: 'chat', query: { benefit: candidate.tag_name } })
}
</script>

<template>
  <div class="benefits">
    <p class="lede">지금 받을 수 있는 혜택을 찾아보세요</p>

    <p v-if="loading" class="status-text">스캔 중이에요...</p>
    <p v-else-if="errorMessage" class="status-text error">{{ errorMessage }}</p>
    <p v-else-if="candidates.length === 0" class="status-text">
      지금 조건에 맞는 혜택이 없어요.
    </p>

    <div v-else class="benefit-list">
      <button
        v-for="c in candidates"
        :key="c.tag_name"
        type="button"
        class="benefit-card"
        @click="openCoaching(c)"
      >
        <div class="benefit-top">
          <span class="benefit-name">{{ c.benefit_name }}</span>
          <span class="badge" :class="STATUS_BADGE[c.status].class">
            {{ STATUS_BADGE[c.status].label }}
          </span>
        </div>
        <p class="benefit-summary">{{ c.summary }}</p>
        <p class="benefit-value">{{ c.benefit_value }}</p>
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

.lede {
  font-size: 14px;
  color: var(--text-muted);
  margin: 0 0 20px;
}

.status-text {
  font-size: 14px;
  color: var(--text-muted);
  padding: 24px 0;
  text-align: center;
}

.status-text.error {
  color: var(--danger);
}

.benefit-list {
  display: flex;
  flex-direction: column;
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
  gap: 6px;
  cursor: pointer;
  font-family: inherit;
  transition: border-color 120ms ease;
}

.benefit-card:hover {
  border-color: var(--blue);
}

.benefit-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.benefit-name {
  font-size: 15px;
  font-weight: 700;
  color: var(--text);
}

.badge {
  flex: 0 0 auto;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 999px;
}

.badge-met {
  background: var(--met-wash);
  color: var(--met);
}

.badge-warn {
  background: var(--warn-wash);
  color: #a66a00;
}

@media (prefers-color-scheme: dark) {
  .badge-warn {
    color: var(--warn);
  }
}
:root[data-theme='dark'] .badge-warn {
  color: var(--warn);
}

.benefit-summary {
  font-size: 13px;
  color: var(--text-muted);
  line-height: 1.4;
  margin: 0;
}

.benefit-value {
  font-size: 13px;
  color: var(--blue);
  font-weight: 600;
  margin: 0;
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
