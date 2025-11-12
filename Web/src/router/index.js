import Vue from 'vue'
import Router from 'vue-router'

Vue.use(Router)

/* Layout */
import Layout from '@/layout'

/**
 * Note: sub-menu only appear when route children.length >= 1
 * Detail see: https://panjiachen.github.io/vue-element-admin-site/guide/essentials/router-and-nav.html
 *
 * hidden: true                   if set true, item will not show in the sidebar(default is false)
 * alwaysShow: true               if set true, will always show the root menu
 *                                if not set alwaysShow, when item has more than one children route,
 *                                it will becomes nested mode, otherwise not show the root menu
 * redirect: noRedirect           if set noRedirect will no redirect in the breadcrumb
 * name:'router-name'             the name is used by <keep-alive> (must set!!!)
 * meta : {
 roles: ['admin','editor']    control the page roles (you can set multiple roles)
 title: 'title'               the name show in sidebar and breadcrumb (recommend set)
 icon: 'svg-name'/'el-icon-x' the icon show in the sidebar
 breadcrumb: false            if set false, the item will hidden in breadcrumb(default is true)
 activeMenu: '/example/list'  if set path, the sidebar will highlight the path you set
 }
 */

/**
 * constantRoutes
 * 没有权限要求的基本页面，任何角色均可访问
 */
export const constantRoutes = [
  {
    path: '/login',
    component: () => import('@/views/login/index'),
    name: 'login',
    hidden: true
  },

  {
    path: '/register',
    component: () => import('@/views/register/index'),
    name: 'register',
    hidden: true
  },

  {
    path: '/oauth',
    component: () => import('@/views/oauth/index'),
    name: 'oauth',
    hidden: true
  },

  {
    path: '/404',
    component: () => import('@/views/404'),
    name: '404',
    hidden: true
  },

  {
    path: '/',
    component: Layout,
    redirect: '/projects',
    children: [{
      path: 'dashboard',
      name: 'Dashboard',
      component: () => import('@/views/dashboard/index'),
      meta: {title: 'Dashboard', icon: 'dashboard'}
    }]
  },

  {
    path: '/projects',
    component: Layout,
    redirect: '/projects/list',
    children: [
      {
        path: 'list',
        name: 'Projects',
        component: () => import('@/views/project/index'),
        meta: {title: 'Project', icon: 'el-icon-menu'}
      },
      {
        path: ':project_code/version/list',
        name: 'Versions',
        hidden: true,
        component: () => import('@/views/version/index'),
        meta: {title: 'Versions', icon: 'table'}
      }
    ]
  },

  {
    path: '/users',
    component: Layout,
    roles: ['admin'],
    redirect: '/users/list',
    children: [
      {
        path: 'list',
        name: 'Users',
        component: () => import('@/views/user/index'),
        meta: {title: 'Users', icon: 'el-icon-s-custom'}
      },
    ]
  },

  {
    path: '/msg_sync',
    component: Layout,
    roles: ['admin'],
    redirect: '/msg_sync/list',
    children: [
      {
        path: 'list',
        name: 'msgSync',
        component: () => import('@/views/msgSync/index'),
        meta: {title: 'MsgSync', icon: 'el-icon-s-comment'}
      }
    ]
  },

  // 404页必须放在最后!!
  {path: '*', redirect: '/404', hidden: true}
]

const createRouter = () => new Router({
  mode: 'history', // require service support
  scrollBehavior: () => ({y: 0}),
  routes: constantRoutes
})

const router = createRouter()

// Detail see: https://github.com/vuejs/vue-router/issues/1234#issuecomment-357941465
export function resetRouter() {
  const newRouter = createRouter()
  router.matcher = newRouter.matcher // reset router
}

export default router
