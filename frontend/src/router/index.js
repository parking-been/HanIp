import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import BenefitsView from '@/views/BenefitsView.vue'
import ChatView from '@/views/ChatView.vue'
import ComingSoonView from '@/views/ComingSoonView.vue'
import LoginView from '@/views/LoginView.vue'
import SignupView from '@/views/SignupView.vue'
import { useAuthStore } from '@/stores/auth'

const PUBLIC_ROUTE_NAMES = ['login', 'signup']

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/login', name: 'login', component: LoginView, meta: { title: '로그인', bare: true } },
    {
      path: '/signup',
      name: 'signup',
      component: SignupView,
      meta: { title: '회원가입', bare: true },
    },
    { path: '/', name: 'home', component: HomeView, meta: { title: '한입' } },
    { path: '/benefits', name: 'benefits', component: BenefitsView, meta: { title: '절세추천' } },
    { path: '/chat', name: 'chat', component: ChatView, meta: { title: 'AI도우미' } },
    { path: '/policy', name: 'policy', component: ComingSoonView, meta: { title: '정책' } },
    {
      path: '/mypage',
      name: 'mypage',
      component: ComingSoonView,
      props: { showLogout: true },
      meta: { title: '마이페이지' },
    },
  ],
})

router.beforeEach((to) => {
  if (PUBLIC_ROUTE_NAMES.includes(to.name)) return true

  const authStore = useAuthStore()
  if (!authStore.isAuthenticated) {
    return { name: 'login' }
  }
  return true
})

export default router
