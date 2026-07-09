import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { login as apiLogin, signup as apiSignup } from '@/api/client'

const TOKEN_KEY = 'hanip.token'

// 토큰은 localStorage에 저장해 새로고침해도 로그인이 유지되게 한다.
// 리프레시 토큰이 없으므로(access token만 발급, 만료 24시간) 만료 시 재로그인 외
// 복구 수단이 없다 — api/client.js의 401 인터셉터가 이를 전제로 자동 로그아웃한다.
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

  async function login(email, password) {
    const data = await apiLogin(email, password)
    setToken(data.token)
  }

  // 회원가입만 수행하고 로그인은 하지 않는다 — 성공 직후 자동 로그인 호출 여부/실패
  // 시 폴백은 화면단(SignupView)의 흐름 제어 몫이다.
  async function signup(payload) {
    return apiSignup(payload)
  }

  function logout() {
    setToken('')
  }

  return { token, isAuthenticated, login, signup, logout }
})
