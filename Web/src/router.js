import {createRouter, createWebHistory} from 'vue-router'
import HomeView from "@/views/HomeView.vue"
import OAuthView from "@/views/OAuthView.vue"
import LoginView from "@/views/Account/LoginView.vue"
import RegView from '@/views/Account/RegView.vue'
import FindPasswordView from '@/views/Account/FindPasswordView.vue'
import ConsoleView from '@/views/Console/ConsoleView.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            name: 'home',
            component: HomeView
        },
        {
            path: '/oauth',
            name: 'oauth',
            component: OAuthView
        },
        {
            path: '/account',
            name: 'account',
            children: [
                {
                    path: 'reg',
                    name: 'reg',
                    component: RegView
                },
                {
                    path: 'login',
                    name: 'login',
                    component: LoginView
                },
                {
                    path: 'find_password',
                    name: 'find_password',
                    component: FindPasswordView
                },

            ]
        },
        {
            path: '/console',
            name: 'console',
            component: ConsoleView
        },
        {
            path: '/console1',
            name: 'console1',
            component: ConsoleView
        }
    ]
})

export default router
