<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ChatBubble from '@/components/ChatBubble.vue'
import ChatInput from '@/components/ChatInput.vue'
import RecommendationCard from '@/components/RecommendationCard.vue'
import { sendMessage, startChat } from '@/api/client'

// 조건을 하나씩 순회하며 물어보던 로직은 이제 서버(ChatOrchestrationService +
// chat_graph.py)에 있다 — 프론트는 메시지를 보내고 응답을 그리기만 한다
// (.claude/plan/14-frontend-spring-migration.md §6).

const route = useRoute()

const messages = ref([])
const scrollEl = ref(null)
const sending = ref(false)
let nextId = 1

function pushMessage(msg) {
  messages.value.push({ id: nextId++, ...msg })
  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    if (scrollEl.value) scrollEl.value.scrollTop = scrollEl.value.scrollHeight
  })
}

function renderReply(res) {
  if (res.reply_type === 'card') {
    pushMessage({ type: 'card', card: res.card, benefitName: route.query.benefit_name })
  } else {
    pushMessage({ type: 'bubble', role: 'assistant', content: res.message })
  }
}

function pushErrorBubble() {
  pushMessage({
    type: 'bubble',
    role: 'assistant',
    content: '메시지를 처리하지 못했어요. 잠시 후 다시 시도해 주세요.',
  })
}

async function startFromTag(tagName) {
  sending.value = true
  try {
    const res = await startChat(tagName)
    renderReply(res)
  } catch {
    pushErrorBubble()
  } finally {
    sending.value = false
  }
}

async function handleSend(text) {
  pushMessage({ type: 'bubble', role: 'user', content: text })
  sending.value = true
  try {
    // 질문에 대한 답이든 자유 텍스트든 구분 없이 동일 호출 — 분기는 서버가 처리
    const res = await sendMessage(text)
    renderReply(res)
  } catch {
    pushErrorBubble()
  } finally {
    sending.value = false
  }
}

onMounted(() => {
  if (route.query.benefit) {
    startFromTag(route.query.benefit)
  }
})
</script>

<template>
  <div class="chat-view">
    <div ref="scrollEl" class="chat-scroll">
      <template v-for="m in messages" :key="m.id">
        <ChatBubble v-if="m.type === 'bubble'" :role="m.role" :content="m.content" />
        <div v-else class="bubble-row">
          <RecommendationCard
            :benefit-name="m.benefitName"
            :reason="m.card.reason"
            :met-summary="m.card.met_summary"
            :unresolved-summary="m.card.unresolved_summary"
            :next-action="m.card.next_action"
            :legal-basis="m.card.legal_basis"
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
  height: 100%;
  background: var(--surface);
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
  padding: 12px 16px;
  background: var(--bg);
  border-top: 1px solid var(--border);
}
</style>
