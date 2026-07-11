<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { scanBenefits } from '@/api/client'
import StatusChip from '@/components/StatusChip.vue'
import IconBadge from '@/components/IconBadge.vue'

const router = useRouter()

const candidates = ref([])
const loading = ref(true)
const errorMessage = ref('')

// BenefitsView 행에서 상태를 나타내는 유일한 신호 — StatusChip(점 + 텍스트)에
// 얹을 상태색과 문맥에 맞는 라벨. 배경 pill이나 태그 칩은 더 이상 쓰지 않는다.
const STATUS_MAP = {
  '신청 가능': { tone: 'met', label: '지금 신청 가능' },
  '확인 필요': { tone: 'unknown', label: '확인 필요' },
}

async function loadCandidates() {
  loading.value = true
  errorMessage.value = ''
  try {
    const data = await scanBenefits()
    candidates.value = data.candidates
  } catch {
    errorMessage.value = '혜택을 불러오지 못했어요. 잠시 후 다시 시도해 주세요.'
  } finally {
    loading.value = false
  }
}

onMounted(loadCandidates)

function openCoaching(candidate) {
  router.push({
    name: 'chat',
    query: { benefit: candidate.tag_name, benefit_name: candidate.benefit_name },
  })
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

    <!-- 행마다 각자 카드(테두리·그림자)를 두지 않고, 하나의 평평한 리스트
         표면 위에서 헤어라인 구분선으로만 나눈다 — 은행 앱 거래내역/설정
         목록처럼, 반복되는 항목은 개별 박스가 아니라 하나의 목록으로 읽혀야
         한다는 원칙(리디자인 근거는 CLAUDE.md 참고). -->
    <div v-else class="benefit-list">
      <button
        v-for="c in candidates"
        :key="c.tag_name"
        type="button"
        class="benefit-row"
        @click="openCoaching(c)"
      >
        <div class="row-top">
          <span class="benefit-name">{{ c.benefit_name }}</span>
          <StatusChip :status="STATUS_MAP[c.status].tone" :label="STATUS_MAP[c.status].label" />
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
      <IconBadge shape="circle" tone="inverse" :size="30" class="more-icon">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <circle cx="10.5" cy="10.5" r="6.5" stroke="currentColor" stroke-width="2" />
          <path d="M20 20L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
        </svg>
      </IconBadge>
    </div>
  </div>
</template>

<style scoped>
.benefits {
  height: 100%;
  overflow-y: auto;
  padding: 24px var(--page-padding-x) 32px;
  background: var(--bg);
}

.lede {
  font-size: var(--font-size-caption);
  color: var(--text-muted);
  margin: 0 0 16px;
}

.status-text {
  font-size: var(--font-size-caption);
  color: var(--text-muted);
  padding: 24px 0;
  text-align: center;
}

.status-text.error {
  color: var(--danger);
}

/* 리스트 전체가 하나의 평평한 표면 — 배경색 대비만으로 페이지와
   구분하고, 테두리·그림자는 쓰지 않는다. */
.benefit-list {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border-radius: var(--radius-lg);
  overflow: hidden;
  margin-bottom: 14px;
}

.benefit-row {
  appearance: none;
  border: none;
  border-bottom: 1px solid var(--border);
  background: transparent;
  padding: 16px 18px;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 5px;
  cursor: pointer;
  font-family: inherit;
  transition: background-color 120ms ease;
}

.benefit-row:last-child {
  border-bottom: none;
}

.benefit-row:hover {
  background: var(--bg);
}

.row-top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
}

.benefit-name {
  font-size: var(--font-size-title);
  font-weight: 600;
  color: var(--text);
}

.benefit-summary {
  font-size: var(--font-size-caption);
  color: var(--text-muted);
  line-height: 1.5;
  margin: 0;
}

.benefit-value {
  font-size: var(--font-size-caption);
  color: var(--blue-strong);
  font-weight: 600;
  line-height: 1.5;
  margin: 0;
}

.more-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: var(--blue);
  color: #fff;
  border-radius: var(--radius-lg);
  padding: 18px 20px;
}

.more-title {
  font-size: var(--font-size-body);
  font-weight: 600;
  margin-bottom: 4px;
}

.more-desc {
  font-size: var(--font-size-caption);
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.4;
}
</style>
