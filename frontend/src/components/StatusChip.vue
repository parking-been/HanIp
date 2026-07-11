<script setup>
// 상태를 나타내는 유일한 방식 — 점(dot) + 색이 입혀진 텍스트, 배경 채움 없음.
// 이전엔 배경색이 채워진 pill이었는데, 리스트 행에서도 같은 상태 표현을 쓰게
// 되면서(BenefitsView) 배경 pill을 쓰면 "색 배경 + 아이콘 + 텍스트"가 겹치는
// 행이 다시 생긴다 — 점 하나 + 텍스트 색만으로 충분하다는 원칙을 앱 전체
// 상태 표현의 기본값으로 삼는다.
defineProps({
  status: {
    type: String,
    required: true,
    validator: (v) => ['met', 'not_met', 'unknown'].includes(v),
  },
  // 기본 라벨(충족/미충족/미확인) 대신 문맥에 맞는 문구가 필요할 때 덮어쓴다
  // (예: BenefitsView의 "지금 신청 가능"/"확인 필요").
  label: { type: String, default: '' },
})

const DEFAULT_LABEL = { met: '충족', not_met: '미충족', unknown: '미확인' }
</script>

<template>
  <span class="status" :class="`status-${status}`">
    <span class="status-dot" />
    {{ label || DEFAULT_LABEL[status] }}
  </span>
</template>

<style scoped>
.status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: var(--font-size-caption);
  font-weight: 600;
  white-space: nowrap;
}

.status-dot {
  flex: 0 0 auto;
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.status-met {
  color: var(--met);
}
.status-met .status-dot {
  background: var(--met);
}

.status-not_met {
  color: var(--danger);
}
.status-not_met .status-dot {
  background: var(--danger);
}

.status-unknown {
  color: #a66a00;
}
.status-unknown .status-dot {
  background: var(--warn);
}

@media (prefers-color-scheme: dark) {
  .status-unknown {
    color: var(--warn);
  }
}
:root[data-theme='dark'] .status-unknown {
  color: var(--warn);
}
</style>
