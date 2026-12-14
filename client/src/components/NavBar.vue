<template>
  <header class="navbar">
    <div class="container nav-inner">
      <router-link to="/" class="brand">
        <span class="brand-logo">宠</span>
        <span class="brand-text">
          <span class="brand-mark">宠信 PetTrust</span>
          <span class="brand-sub">有据可查的上门托管</span>
        </span>
      </router-link>

      <nav class="nav-links">
        <router-link to="/">首页</router-link>
        <router-link to="/sitters">找宠托师</router-link>
        <router-link v-if="user && user.role === 'owner'" to="/owner/dashboard">我的工作台</router-link>
        <router-link v-if="user && user.role === 'owner'" to="/owner/pets">我的宠物</router-link>
        <router-link v-if="user && user.role === 'owner'" to="/owner/orders">我的订单</router-link>
        <router-link v-if="user && user.role === 'sitter'" to="/sitter/dashboard">宠托师工作台</router-link>
        <router-link v-if="user && user.role === 'sitter'" to="/sitter/orders">订单管理</router-link>
        <router-link v-if="user && user.role === 'sitter'" to="/sitter/profile">接单档案</router-link>
      </nav>

      <div class="nav-user">
        <template v-if="user">
          <span class="welcome">
            <span class="avatar">{{ user.nickname.slice(0, 1) }}</span>
            {{ user.nickname }}
          </span>
          <button class="btn btn-outline btn-sm" @click="logout">退出</button>
        </template>
        <template v-else>
          <router-link class="btn btn-outline btn-sm" to="/login">登录</router-link>
          <router-link class="btn btn-primary btn-sm" to="/register">免费注册</router-link>
        </template>
      </div>

      <button class="nav-toggle" :class="{ open: menuOpen }" @click="menuOpen = !menuOpen" aria-label="菜单">
        <span></span><span></span><span></span>
      </button>
    </div>

    <!-- 移动端展开导航 -->
    <nav class="nav-mobile" v-show="menuOpen">
      <router-link to="/" @click.native="menuOpen = false">首页</router-link>
      <router-link to="/sitters" @click.native="menuOpen = false">找宠托师</router-link>
      <template v-if="user && user.role === 'owner'">
        <router-link to="/owner/dashboard" @click.native="menuOpen = false">我的工作台</router-link>
        <router-link to="/owner/pets" @click.native="menuOpen = false">我的宠物</router-link>
        <router-link to="/owner/orders" @click.native="menuOpen = false">我的订单</router-link>
      </template>
      <template v-if="user && user.role === 'sitter'">
        <router-link to="/sitter/dashboard" @click.native="menuOpen = false">宠托师工作台</router-link>
        <router-link to="/sitter/orders" @click.native="menuOpen = false">订单管理</router-link>
        <router-link to="/sitter/profile" @click.native="menuOpen = false">接单档案</router-link>
      </template>
      <router-link v-if="!user" to="/login" @click.native="menuOpen = false">登录</router-link>
      <router-link v-if="!user" to="/register" @click.native="menuOpen = false">免费注册</router-link>
    </nav>
  </header>
</template>

<script>
import { currentUser, clearSession, dashboardPath } from '../store/auth';

export default {
  name: 'NavBar',
  data() {
    return { user: currentUser(), menuOpen: false };
  },
  methods: {
    logout() {
      clearSession();
      this.user = null;
      this.menuOpen = false;
      this.$router.push('/');
    },
  },
  watch: {
    // 路由切换时刷新登录态（登录/退出后导航栏即时更新）
    $route() {
      this.user = currentUser();
      this.menuOpen = false;
    },
  },
};
</script>

<style scoped>
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: #fff;
  box-shadow: 0 2px 8px rgba(16, 32, 48, 0.08);
}
.nav-inner {
  display: flex;
  align-items: center;
  height: 68px;
  gap: 32px;
}

/* ---- 品牌 ---- */
.brand { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.brand-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--pt-primary) 0%, #35b3a3 100%);
  color: #fff;
  font-size: 19px;
  font-weight: 700;
  box-shadow: 0 4px 10px rgba(42, 157, 143, 0.28);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.25; }
.brand-mark { color: var(--pt-ink); font-size: 17px; font-weight: 700; letter-spacing: -0.2px; }
.brand-sub { font-size: 11px; color: var(--pt-text-light); letter-spacing: 0.5px; }

/* ---- 导航 ---- */
.nav-links { display: flex; align-items: center; gap: 28px; flex: 1; }
.nav-links a {
  position: relative;
  color: var(--pt-text);
  font-size: 15px;
  font-weight: 500;
  white-space: nowrap;
  transition: color 0.25s ease;
}
.nav-links a:hover { color: var(--pt-primary); }
.nav-links a.router-link-exact-active { color: var(--pt-primary); font-weight: 600; }
.nav-links a.router-link-exact-active::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -22px;
  height: 2px;
  border-radius: 2px;
  background: var(--pt-primary);
}

/* ---- 右侧用户区 ---- */
.nav-user { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.welcome {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--pt-text);
}
.avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 13px;
  font-weight: 700;
}

/* ---- 移动端 ---- */
.nav-toggle { display: none; }
.nav-mobile { display: none; }

@media (max-width: 900px) {
  .nav-links { display: none; }
  .nav-user { margin-left: auto; }
  .nav-toggle {
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
    width: 38px;
    height: 38px;
    padding: 0 8px;
    border: 1px solid var(--pt-border);
    border-radius: 8px;
    background: #fff;
    cursor: pointer;
  }
  .nav-toggle span {
    display: block;
    height: 2px;
    border-radius: 2px;
    background: var(--pt-text);
    transition: transform 0.25s ease, opacity 0.25s ease;
  }
  .nav-toggle.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); }
  .nav-toggle.open span:nth-child(2) { opacity: 0; }
  .nav-toggle.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

  .nav-mobile {
    display: flex;
    flex-direction: column;
    padding: 8px 20px 16px;
    border-top: 1px solid var(--pt-border);
    background: #fff;
  }
  .nav-mobile a {
    padding: 12px 0;
    color: var(--pt-text);
    font-size: 15px;
    border-bottom: 1px solid var(--pt-bg);
  }
  .nav-mobile a.router-link-exact-active { color: var(--pt-primary); font-weight: 600; }
}
@media (max-width: 480px) {
  .brand-sub { display: none; }
  .welcome { display: none; }
}
</style>
