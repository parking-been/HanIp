<script setup>
// 상태/태그 라벨을 나타내는 작은 알약형 배지. BenefitsView의 상태 배지(badge-met/
// badge-warn)와 태그 칩(tag-chip)이 각자 CSS를 들고 있던 걸 하나로 합친 것.
// 텍스트에 이미 의미가 담겨 있는 라벨용이라 dot 표시는 없다 — met/not_met/unknown
// 3단 상태를 dot과 함께 보여줘야 하면 StatusChip을 대신 쓴다.
defineProps({
  tone: {
    type: String,
    default: 'neutral',
    validator: (v) => ['met', 'warn', 'danger', 'info', 'neutral'].includes(v),
  },
})
</script>

<template>
  <span class="badge" :class="`tone-${tone}`"><slot /></span>
</template>

<style scoped>
.badge {
  display: inline-flex;
  align-items: center;
  font-size: var(--font-size-micro);
  font-weight: 600;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  white-space: nowrap;
}

.tone-met {
  background: var(--met-wash);
  color: var(--met);
}

.tone-warn {
  background: var(--warn-wash);
  color: #a66a00;
}

.tone-danger {
  background: var(--danger-wash);
  color: var(--danger);
}

.tone-info {
  background: var(--blue-wash);
  color: var(--blue-strong);
}

.tone-neutral {
  background: var(--surface);
  color: var(--text-muted);
}

@media (prefers-color-scheme: dark) {
  .tone-warn {
    color: var(--warn);
  }
}
:root[data-theme='dark'] .tone-warn {
  color: var(--warn);
}
</style>
