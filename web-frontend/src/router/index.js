import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Home', component: () => import('@/views/Home.vue') },
  { path: '/chat', name: 'Chat', component: () => import('@/views/Chat.vue') },
  { path: '/detect', name: 'Detect', component: () => import('@/views/Detect.vue') }
]

export default createRouter({
  history: createWebHistory(),
  routes
})
