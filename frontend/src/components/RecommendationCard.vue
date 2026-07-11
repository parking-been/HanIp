<script setup>
import StatusChip from '@/components/StatusChip.vue'

defineProps({
  benefitName: { type: String, default: '' },
  reason: { type: String, required: true },
  metSummary: { type: String, default: '' },
  unresolvedSummary: { type: String, default: '' },
  nextAction: { type: String, required: true },
  legalBasis: { type: String, required: true },
})
</script>

<template>
  <div class="card">
    <div v-if="benefitName" class="card-title">{{ benefitName }}</div>

    <p class="card-reason">{{ reason }}</p>

    <div v-if="metSummary" class="card-row">
      <StatusChip status="met" />
      <p class="row-text">{{ metSummary }}</p>
    </div>

    <div v-if="unresolvedSummary" class="card-row">
      <StatusChip status="unknown" />
      <p class="row-text">{{ unresolvedSummary }}</p>
    </div>

    <div class="card-action">
      <p class="row-text">{{ nextAction }}</p>
    </div>

    <div class="card-footer">{{ legalBasis }}</div>
  </div>
</template>

<style scoped>
/* 채팅 배경(--surface)과 대비되는 배경색만으로 "떠 있는 카드"임을
   드러낸다 — 테두리·그림자는 쓰지 않는다(ChatBubble도 동일 원칙). */
.card {
  background: var(--bg);
  border-radius: var(--radius-lg) var(--radius-lg) var(--radius-lg) 4px;
  padding: 18px 18px 14px;
  max-width: 84%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card-title {
  font-size: var(--font-size-title);
  font-weight: 600;
  color: var(--text);
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}

.card-reason {
  font-size: var(--font-size-body);
  color: var(--text);
  line-height: 1.55;
  margin: 0;
}

.card-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.card-row :deep(.status) {
  flex: 0 0 auto;
  margin-top: 3px;
}

.row-text {
  flex: 1 1 auto;
  font-size: var(--font-size-body);
  color: var(--text);
  line-height: 1.55;
  margin: 0;
}

.card-action {
  background: var(--blue-wash);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
}

.card-action .row-text {
  color: var(--blue-strong);
  font-weight: 600;
}

.card-footer {
  padding-top: 12px;
  border-top: 1px solid var(--border);
  font-size: var(--font-size-caption);
  color: var(--text-muted);
}
</style>
