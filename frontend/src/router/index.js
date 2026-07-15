import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue')
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/images',
    name: 'Images',
    component: () => import('@/views/Images.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/History.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/verify-email',
    name: 'VerifyEmail',
    component: () => import('@/views/VerifyEmail.vue')
  },
  {
    path: '/idphoto',
    name: 'IDPhoto',
    component: () => import('@/views/IDPhoto.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth) {
    if (!token) {
      next('/login')
    }else{
      // 验证 token 是否仍然有效
      const isValid = await authStore.validateToken()
      if (isValid) {
        next()
      }else{
        next('/login')
      }
    }
  } else if ((to.path === '/login' || to.path === '/register') && token) {
    // 如果已登录， 尝试验证token后再决定跳转
    const isValid = await authStore.validateToken()
    if (isValid){
      next('/')
    }else{
      next()
    }
  } else {
    next()
  }
})

export default router