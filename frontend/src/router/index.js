import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import BenefitsView from '@/views/BenefitsView.vue'
import ChatView from '@/views/ChatView.vue'
import ComingSoonView from '@/views/ComingSoonView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/benefits', name: 'benefits', component: BenefitsView },
    { path: '/chat', name: 'chat', component: ChatView },
    {
      path: '/policy',
      name: 'policy',
      component: ComingSoonView,
      props: { title: '정책' },
    },
    {
      path: '/mypage',
      name: 'mypage',
      component: ComingSoonView,
      props: { title: '마이페이지' },
    },
  ],
})

export default router
