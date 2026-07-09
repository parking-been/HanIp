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
.card {
  background: var(--bg);
  border: var(--elevation-border);
  border-radius: var(--radius-lg) var(--radius-lg) var(--radius-lg) 4px;
  padding: 18px 18px 14px;
  max-width: 82%;
  box-shadow: var(--elevation-shadow);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card-title {
  font-size: var(--font-size-body);
  font-weight: 700;
  color: var(--text);
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}

.card-reason {
  font-size: var(--font-size-caption);
  color: var(--text);
  line-height: 1.55;
  margin: 0;
}

.card-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.row-text {
  flex: 1 1 auto;
  font-size: var(--font-size-caption);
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
  font-size: var(--font-size-micro);
  color: var(--text-muted);
}
</style>
