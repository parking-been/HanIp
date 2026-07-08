import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import BenefitsView from '@/views/BenefitsView.vue'
import ChatView from '@/views/ChatView.vue'
import ComingSoonView from '@/views/ComingSoonView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView, meta: { title: '한입' } },
    { path: '/benefits', name: 'benefits', component: BenefitsView, meta: { title: '절세추천' } },
    { path: '/chat', name: 'chat', component: ChatView, meta: { title: 'AI도우미' } },
    { path: '/policy', name: 'policy', component: ComingSoonView, meta: { title: '정책' } },
    { path: '/mypage', name: 'mypage', component: ComingSoonView, meta: { title: '마이페이지' } },
  ],
})

export default router
