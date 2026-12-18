import { createRouter, createWebHashHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { toast } from '@/utils/toast'

import HomeView from '@/views/HomeView.vue'
import AboutView from '@/views/AboutView.vue'
import ServicesView from '@/views/ServicesView.vue'
import PriceView from '@/views/PriceView.vue'
import OrderView from '@/views/OrderView.vue'
import RecordsView from '@/views/RecordsView.vue'
import RecordView from '@/views/RecordView.vue'
import ContactView from '@/views/ContactView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import AdminView from '@/views/AdminView.vue'
import NotFoundView from '@/views/NotFoundView.vue'

const SITE_NAME = '宠信 PetTrust | 宠物托运与寄养'

const routes = [
  { path: '/', component: HomeView, meta: { title: '首页' } },
  { path: '/about', component: AboutView, meta: { title: '关于宠信' } },
  { path: '/services', component: ServicesView, meta: { title: '服务项目' } },
  { path: '/services/:key', component: ServicesView, meta: { title: '服务项目' } },
  { path: '/price', component: PriceView, meta: { title: '价格查询' } },
  { path: '/order', component: OrderView, meta: { title: '在线预约' } },
  { path: '/records', component: RecordsView, meta: { title: '托付记录' } },
  { path: '/record/:id', component: RecordView, meta: { title: '托付详情' } },
  { path: '/contact', component: ContactView, meta: { title: '联系我们' } },
  { path: '/login', component: LoginView, meta: { title: '登录' } },
  { path: '/register', component: RegisterView, meta: { title: '注册' } },
  { path: '/admin', component: AdminView, meta: { title: '调度后台', requiresAdmin: true } },
  { path: '/:pathMatch(.*)*', component: NotFoundView, meta: { title: '页面未找到' } }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, top: 76, behavior: 'smooth' }
    return { top: 0 }
  }
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    toast(auth.isLogin ? '仅调度管理员可以进入后台' : '请先登录调度管理员账号')
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresLogin && !auth.isLogin) {
    toast('请先登录后再继续操作')
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  return true
})

router.afterEach((to) => {
  const t = to.meta && to.meta.title
  document.title = (t ? t + ' · ' : '') + SITE_NAME
})

export default router