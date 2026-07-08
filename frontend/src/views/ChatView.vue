<script setup>
import { nextTick, ref, watch } from 'vue'
import ChatBubble from '@/components/ChatBubble.vue'
import ChatInput from '@/components/ChatInput.vue'
import RecommendationCard from '@/components/RecommendationCard.vue'

const messages = ref([
  { id: 1, type: 'bubble', role: 'user', content: '월세 살아' },
  {
    id: 2,
    type: 'bubble',
    role: 'assistant',
    content: '집 크기가 85제곱미터 이하인가요, 아니면 기준시가가 4억원 이하인가요?',
  },
  { id: 3, type: 'bubble', role: 'user', content: '70제곱미터쯤 돼요' },
  {
    id: 4,
    type: 'card',
    benefitName: '월세 세액공제',
    summary: '무주택 세대주로서 총급여 8,000만원 이하이며 국민주택규모 요건을 충족했어요.',
    conditions: [
      { name: '무주택 세대주', status: '충족' },
      { name: '총급여 8,000만원 이하', status: '충족' },
      { name: '국민주택규모 85㎡ 이하', status: '충족' },
    ],
    legalBasis: '조세특례제한법 제95조의2',
    benefitValue: '월세액의 15%',
  },
])

const scrollEl = ref(null)

function scrollToBottom() {
  nextTick(() => {
    if (scrollEl.value) scrollEl.value.scrollTop = scrollEl.value.scrollHeight
  })
}

watch(messages, scrollToBottom, { deep: true, flush: 'post' })

function handleSend(text) {
  const nextId = messages.value.length + 1
  messages.value.push({ id: nextId, type: 'bubble', role: 'user', content: text })
  // TODO(backend 연동): Spring /api/chat/message 호출로 교체
  messages.value.push({
    id: nextId + 1,
    type: 'bubble',
    role: 'assistant',
    content: '아직 백엔드 연동 전이라 예시 응답이에요. 실제로는 여기에 추천 결과가 표시돼요.',
  })
}
</script>

<template>
  <div class="chat-view">
    <header class="chat-header">
      <span class="brand">한입</span>
      <span class="brand-sub">연말정산 혜택 챗봇</span>
    </header>

    <div ref="scrollEl" class="chat-scroll">
      <template v-for="m in messages" :key="m.id">
        <ChatBubble v-if="m.type === 'bubble'" :role="m.role" :content="m.content" />
        <div v-else class="bubble-row">
          <RecommendationCard
            :benefit-name="m.benefitName"
            :summary="m.summary"
            :conditions="m.conditions"
            :legal-basis="m.legalBasis"
            :benefit-value="m.benefitValue"
          />
        </div>
      </template>
    </div>

    <div class="chat-input-wrap">
      <ChatInput @send="handleSend" />
    </div>
  </div>
</template>

<style scoped>
.chat-view {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  max-width: 560px;
  margin: 0 auto;
  background: var(--surface);
}

.chat-header {
  flex: 0 0 auto;
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 18px 20px;
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}

.brand {
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.brand-sub {
  font-size: 13px;
  color: var(--text-muted);
}

.chat-scroll {
  flex: 1 1 auto;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px;
}

.bubble-row {
  display: flex;
}

.chat-input-wrap {
  flex: 0 0 auto;
  padding: 12px 16px calc(16px + env(safe-area-inset-bottom));
  background: var(--bg);
  border-top: 1px solid var(--border);
}
</style>
