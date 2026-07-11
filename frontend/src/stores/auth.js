import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { googleLogin as apiGoogleLogin } from '@/api/client'

const TOKEN_KEY = 'hanip.token'

// 토큰은 localStorage에 저장해 새로고침해도 로그인이 유지되게 한다.
// 리프레시 토큰이 없으므로(access token만 발급, 만료 24시간) 만료 시 재로그인 외
// 복구 수단이 없다 — api/client.js의 401 인터셉터가 이를 전제로 자동 로그아웃한다.
// 로그인 수단은 Google(GSI) 단일 체제 — 기존 이메일/비밀번호 로그인·회원가입은
// 완전히 폐기됐다(.claude/plan/17).
export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')

  const isAuthenticated = computed(() => !!token.value)

  function setToken(newToken) {
    token.value = newToken || ''
    if (newToken) {
      localStorage.setItem(TOKEN_KEY, newToken)
    } else {
      localStorage.removeItem(TOKEN_KEY)
    }
  }

  // Google ID Token으로 로그인/회원가입(find-or-create)을 한 번에 처리한다.
  // 반환하는 isNewUser는 이번 요청이 최초 가입이었는지 나타낸다 — 현재는 라우팅에
  // 쓰지 않고(신규/기존 사용자 모두 '/'로 이동, .claude/plan/18 온보딩 화면이
  // 아직 없어서) 값만 넘겨준다.
  async function loginWithGoogle(idToken) {
    const data = await apiGoogleLogin(idToken)
    setToken(data.token)
    return data.isNewUser
  }

  function logout() {
    setToken('')
  }

  return { token, isAuthenticated, loginWithGoogle, logout }
})
