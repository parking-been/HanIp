<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import logo from '@/assets/icons/hanIp-logo2.png'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const errorMessage = ref('')
const googleButtonHost = ref(null)

const noticeMessage = computed(() => {
  if (route.query.expired) return '세션이 만료됐어요. 다시 로그인해 주세요.'
  return ''
})

let pollTimer = null
let resizeTimer = null

async function handleCredentialResponse(response) {
  errorMessage.value = ''
  try {
    // isNewUser는 현재 라우팅에 쓰지 않는다 — 신규/기존 사용자 모두 '/'로 이동
    // (온보딩 화면 .claude/plan/18은 아직 없어서 이번 범위 밖).
    await authStore.loginWithGoogle(response.credential)
    router.push('/')
  } catch {
    errorMessage.value = 'Google 로그인에 실패했어요. 잠시 후 다시 시도해 주세요.'
  }
}

function renderGoogleButton() {
  if (!window.google?.accounts?.id || !googleButtonHost.value) return false

  window.google.accounts.id.initialize({
    client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
    callback: handleCredentialResponse,
  })

  googleButtonHost.value.innerHTML = ''
  window.google.accounts.id.renderButton(googleButtonHost.value, {
    type: 'standard',
    theme: 'filled_blue',
    size: 'large',
    shape: 'pill',
    text: 'continue_with',
    logo_alignment: 'left',
    locale: 'ko',
    width: Math.min(400, Math.max(200, googleButtonHost.value.clientWidth || 336)),
  })
  return true
}

function handleResize() {
  window.clearTimeout(resizeTimer)
  resizeTimer = window.setTimeout(renderGoogleButton, 150)
}

onMounted(async () => {
  await nextTick()
  if (!renderGoogleButton()) {
    pollTimer = window.setInterval(() => {
      if (renderGoogleButton()) {
        window.clearInterval(pollTimer)
        pollTimer = null
      }
    }, 200)
  }
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  if (pollTimer) window.clearInterval(pollTimer)
  window.clearTimeout(resizeTimer)
  window.removeEventListener('resize', handleResize)
})
</script>

<template>
  <div class="login">
    <div class="login-hero">
      <img class="logo" :src="logo" alt="" />
      <h1>한입</h1>
      <p class="lede">
        연말정산 혜택,<br />
        대화 한 번이면 충분해요
      </p>
    </div>

    <div class="login-action">
      <p v-if="noticeMessage" class="notice">{{ noticeMessage }}</p>

      <div ref="googleButtonHost" class="google-button-host"></div>

      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    </div>
  </div>
</template>

<style scoped>
.login {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  overflow-y: auto;
  padding: 40px var(--page-padding-x-loose);
  background: var(--bg);
}

.login-hero {
  text-align: center;
  margin-bottom: 40px;
}

.logo {
  width: 44px;
  height: 44px;
  margin-bottom: 12px;
}

h1 {
  font-size: var(--font-size-heading);
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 0 0 14px;
}

.lede {
  font-size: var(--font-size-body);
  color: var(--text-muted);
  line-height: 1.6;
  margin: 0;
}

.login-action {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.notice {
  font-size: var(--font-size-caption);
  color: var(--blue);
  background: var(--blue-wash);
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  margin: 0;
}

.google-button-host {
  display: flex;
  justify-content: center;
  /* GSI가 렌더링하는 iframe 버튼은 자체 높이(약 40px)를 가지므로, 기존
     .submit 버튼과 비슷한 존재감을 주기 위해 최소 높이를 맞춰 세로 중앙 정렬한다. */
  min-height: 48px;
  align-items: center;
}

.error {
  font-size: var(--font-size-caption);
  color: var(--danger);
  margin: 0;
  text-align: center;
}
</style>
