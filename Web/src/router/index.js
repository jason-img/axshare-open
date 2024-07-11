import { createRouter, createWebHistory } from 'vue-router'
import LoginView from "@/views/LoginView.vue"
import OAuthView from "@/views/OAuthView.vue"

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login.html',
      name: 'login',
      component: LoginView
    },
    {
      path: '/oauth.html',
      name: 'oauth',
      component: OAuthView
    }
  ]
})

export default router
