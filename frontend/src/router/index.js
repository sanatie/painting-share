import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import Settings from '@/views/Settings.vue'
import Messages from '@/views/Messages.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册', guest: true }
  },
  {
    path: '/paintings',
    name: 'Paintings',
    component: () => import('@/views/Paintings.vue'),
    meta: { title: '作品广场' }
  },
  {
    path: '/videos',
    name: 'Videos',
    component: () => import('@/views/Videos.vue'),
    meta: { title: '展示视频' }
  },
  {
    path: '/videos/:id',
    name: 'VideoDetail',
    component: () => import('@/views/VideoDetail.vue'),
    meta: { title: '视频详情' }
  },
  {
    path: '/create-video',
    name: 'CreateVideo',
    component: () => import('@/views/CreateVideo.vue'),
    meta: { title: '发布视频', requiresAuth: true }
  },
  {
    path: '/paintings/:id/edit',
    name: 'EditPainting',
    component: () => import('@/views/EditPainting.vue'),
    meta: { title: '编辑作品', requiresAuth: true }
  },
  {
    path: '/paintings/:id',
    name: 'PaintingDetail',
    component: () => import('@/views/PaintingDetail.vue'),
    meta: { title: '作品详情' }
  },
  {
    path: '/create',
    name: 'CreatePainting',
    component: () => import('@/views/CreatePainting.vue'),
    meta: { title: '发布作品', requiresAuth: true }
  },
  {
    path: '/my-paintings',
    name: 'MyPaintings',
    component: () => import('@/views/MyPaintings.vue'),
    meta: { title: '我的作品', requiresAuth: true }
  },
  {
    path: '/my-works',
    name: 'MyWorks',
    component: () => import('@/views/MyPaintings.vue'),
    meta: { title: '我的作品', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
  path: '/achievements',
  name: 'Achievements',
  component: () => import('@/views/Achievements.vue'),
  meta: { title: '我的成就', requiresAuth: true }
  },
  {
    path: '/admin/support',
    name: 'SupportAdmin',
    component: () => import('@/views/SupportAdmin.vue'),
    meta: { title: '客服管理', requiresAuth: true, requiresRole: ['admin', 'support'] }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: { title: '设置', requiresAuth: true }
  },
  {
    path: '/favorites',
    name: 'Favorites',
    component: () => import('@/views/Favorites.vue'),
    meta: { title: '我的收藏', requiresAuth: true }
  },
  {
    path: '/messages',
    name: 'Messages',
    component: Messages,
    meta: { title: '消息通知', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || '涂装分享'} - 涂装分享平台`

  const userStore = useUserStore()
  const isAuthenticated = userStore.isAuthenticated
  const userRole = userStore.user?.role || 'user'

  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.meta.guest && isAuthenticated) {
    next({ name: 'Home' })
  } else if (to.meta.requiresRole && !to.meta.requiresRole.includes(userRole)) {
    next({ name: 'Home' })
  } else {
    next()
  }
})

export default router