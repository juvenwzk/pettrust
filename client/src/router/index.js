import Vue from 'vue';
import VueRouter from 'vue-router';
import HomeView from '../views/HomeView.vue';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import OwnerDashboard from '../views/owner/OwnerDashboard.vue';
import OwnerPets from '../views/owner/OwnerPets.vue';
import SitterDashboard from '../views/sitter/SitterDashboard.vue';
import SitterProfile from '../views/sitter/SitterProfile.vue';
import SitterListView from '../views/SitterListView.vue';
import SitterDetailView from '../views/SitterDetailView.vue';
import OrderCreateView from '../views/OrderCreateView.vue';
import OrderDetailView from '../views/OrderDetailView.vue';
import OwnerOrders from '../views/owner/OwnerOrders.vue';
import SitterOrders from '../views/sitter/SitterOrders.vue';

Vue.use(VueRouter);

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/register', name: 'register', component: RegisterView },
  // 公开页：宠托师广场与详情（未登录可浏览，获客入口）
  { path: '/sitters', name: 'sitterList', component: SitterListView },
  { path: '/sitters/:id', name: 'sitterDetail', component: SitterDetailView },
  {
    path: '/owner/dashboard',
    name: 'ownerDashboard',
    component: OwnerDashboard,
    meta: { requiresAuth: true, roles: ['owner'] },
  },
  {
    path: '/owner/pets',
    name: 'ownerPets',
    component: OwnerPets,
    meta: { requiresAuth: true, roles: ['owner'] },
  },
  {
    path: '/owner/orders',
    name: 'ownerOrders',
    component: OwnerOrders,
    meta: { requiresAuth: true, roles: ['owner'] },
  },
  {
    path: '/owner/orders/new',
    name: 'orderCreate',
    component: OrderCreateView,
    meta: { requiresAuth: true, roles: ['owner'] },
  },
  {
    path: '/sitter/dashboard',
    name: 'sitterDashboard',
    component: SitterDashboard,
    meta: { requiresAuth: true, roles: ['sitter'] },
  },
  {
    path: '/sitter/profile',
    name: 'sitterProfile',
    component: SitterProfile,
    meta: { requiresAuth: true, roles: ['sitter'] },
  },
  {
    path: '/sitter/orders',
    name: 'sitterOrders',
    component: SitterOrders,
    meta: { requiresAuth: true, roles: ['sitter'] },
  },
  // 订单详情：owner/sitter 双视角共用，后端按订单双方鉴权
  {
    path: '/orders/:id',
    name: 'orderDetail',
    component: OrderDetailView,
    meta: { requiresAuth: true },
  },
  { path: '*', redirect: '/' },
];

const router = new VueRouter({ mode: 'history', routes });

/**
 * 路由守卫：
 * 1. meta.requiresAuth 页面未登录一律去 /login，并记住来源
 * 2. 已登录但角色不匹配，重定向到自己角色的工作台
 */
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('pt_token');
  const user = JSON.parse(localStorage.getItem('pt_user') || 'null');

  if (to.matched.some((r) => r.meta.requiresAuth)) {
    if (!token || !user) {
      return next({ path: '/login', query: { redirect: to.fullPath } });
    }
    if (to.meta.roles && !to.meta.roles.includes(user.role)) {
      return next({ path: `/${user.role}/dashboard` });
    }
  }
  // 已登录用户访问登录/注册页 → 直接进工作台
  if ((to.name === 'login' || to.name === 'register') && token && user) {
    return next({ path: `/${user.role}/dashboard` });
  }
  next();
});

export default router;
