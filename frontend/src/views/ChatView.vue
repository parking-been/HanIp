<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ChatBubble from '@/components/ChatBubble.vue'
import ChatInput from '@/components/ChatInput.vue'
import RecommendationCard from '@/components/RecommendationCard.vue'
import { sendMessage, startChat } from '@/api/client'

// 조건을 하나씩 순회하며 물어보던 로직은 이제 서버(ChatOrchestrationService +
// chat_graph.py)에 있다 — 프론트는 메시지를 보내고 응답을 그리기만 한다
// (.claude/plan/14-frontend-spring-migration.md §6).

const EXAMPLE_QUESTIONS = [
  '월세 세액공제 받을 수 있어요?',
  '의료비 공제 조건이 뭐예요?',
  '신용카드 소득공제는 얼마나 돼요?',
]

const route = useRoute()

const messages = ref([])
const scrollEl = ref(null)
const sending = ref(false)
let nextId = 1

// benefit 쿼리로 진입했거나 이미 대화가 시작됐으면 온보딩을 보여주지 않는다
const showOnboarding = computed(() => !route.query.benefit && messages.value.length === 0)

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
      <div v-if="showOnboarding" class="onboarding">
        <ChatBubble
          role="assistant"
          content="안녕하세요! 세금·복지 관련 궁금한 점을 무엇이든 물어보세요."
        />
        <div class="example-chips">
          <button
            v-for="q in EXAMPLE_QUESTIONS"
            :key="q"
            type="button"
            class="example-chip"
            @click="handleSend(q)"
          >
            <span>{{ q }}</span>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path
                d="M9 6L15 12L9 18"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </button>
        </div>
      </div>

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
  padding: 20px var(--page-padding-x);
}

.bubble-row {
  display: flex;
}

.onboarding {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.example-chips {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-left: 4px;
}

.example-chip {
  appearance: none;
  border: var(--elevation-border);
  background: var(--bg);
  color: var(--text);
  border-radius: var(--radius-md);
  padding: 13px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-family: inherit;
  font-size: var(--font-size-body);
  text-align: left;
  cursor: pointer;
  box-shadow: var(--elevation-shadow);
  transition:
    border-color 120ms ease,
    box-shadow 120ms ease;
}

.example-chip:hover {
  box-shadow: var(--shadow-md);
}

@media (prefers-color-scheme: dark) {
  .example-chip:hover {
    border-color: var(--blue);
  }
}
:root[data-theme='dark'] .example-chip:hover {
  border-color: var(--blue);
}

.example-chip svg {
  flex: 0 0 auto;
  color: var(--text-muted);
}

.chat-input-wrap {
  flex: 0 0 auto;
  padding: 12px var(--page-padding-x);
  background: var(--bg);
  border-top: 1px solid var(--border);
}
</style>
