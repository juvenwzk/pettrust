<template>
  <div class="site-top">
    <!-- 公告条（参考站顶部的暖棕细条） -->
    <div class="announcement">
      <span class="ann-heart">❤</span>
      <span class="ann-text">每一次上门喂养，都有据可查、有约可依</span>
      <span class="ann-divider">·</span>
      <span class="ann-brand">宠信 PetTrust</span>
    </div>

    <header class="navbar">
      <div class="container nav-inner">
        <router-link to="/" class="brand">
          <span class="brand-logo">
            <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true">
              <circle cx="6.8" cy="9.2" r="2.1" />
              <circle cx="12" cy="7.2" r="2.2" />
              <circle cx="17.2" cy="9.2" r="2.1" />
              <path d="M12 12.1c2.7 0 4.9 2 4.9 4.2 0 1.8-1.5 2.8-3.4 2.8-.9 0-1.5-.3-1.5-.3s-.6.3-1.5.3c-1.9 0-3.4-1-3.4-2.8 0-2.2 2.2-4.2 4.9-4.2z" />
            </svg>
          </span>
          <span class="brand-text">
            <span class="brand-mark">宠信</span>
            <span class="brand-sub">PETTRUST</span>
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
            <router-link class="nav-login" to="/login">登录</router-link>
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
  </div>
</template>

<script>
import { currentUser, clearSession } from '../store/auth';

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
.site-top { position: sticky; top: 0; z-index: 100; }

/* ---- 公告条 ---- */
.announcement {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  min-height: 38px;
  padding: 8px 16px;
  background: #44352c;
  color: #fff9ef;
  font-size: 12.5px;
  letter-spacing: 0.02em;
}
.ann-heart { color: #ffb45f; font-size: 12px; }
.ann-divider { opacity: 0.45; }
.ann-brand { color: #f6d3ad; font-weight: 600; }

/* ---- 顶栏 ---- */
.navbar {
  background: rgba(255, 250, 244, 0.88);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(242, 230, 218, 0.9);
}
.nav-inner { display: flex; align-items: center; height: 76px; gap: 34px; }

/* ---- 品牌 ---- */
.brand { display: flex; align-items: center; gap: 11px; flex-shrink: 0; }
.brand-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffb45f, #f47b2f);
  box-shadow: 0 8px 18px rgba(244, 123, 47, 0.3);
  font-size: 20px;
}
.brand-logo { color: #fff; }
.brand-text { display: flex; flex-direction: column; line-height: 1.2; }
.brand-mark { color: var(--pt-ink); font-size: 19px; font-weight: 800; letter-spacing: 0.06em; }
.brand-sub { color: var(--pt-text-muted); font-size: 10px; font-weight: 700; letter-spacing: 0.22em; }

/* ---- 导航 ---- */
.nav-links { display: flex; align-items: center; gap: 30px; flex: 1; }
.nav-links a {
  position: relative;
  color: var(--pt-ink);
  font-size: 15px;
  font-weight: 600;
  white-space: nowrap;
  transition: color 0.25s ease;
}
.nav-links a:hover { color: var(--pt-primary); }
.nav-links a.router-link-exact-active { color: var(--pt-primary); }
.nav-links a.router-link-exact-active::after {
  content: '';
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  bottom: -28px;
  width: 18px;
  height: 3px;
  border-radius: 3px;
  background: #f47b2f;
}

/* ---- 右侧 ---- */
.nav-user { display: flex; align-items: center; gap: 14px; flex-shrink: 0; }
.nav-login { color: var(--pt-ink); font-size: 15px; font-weight: 600; }
.nav-login:hover { color: var(--pt-primary); }
.welcome { display: flex; align-items: center; gap: 8px; font-size: 14px; color: var(--pt-text); }
.avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 13px;
  font-weight: 700;
}

/* ---- 移动端 ---- */
.nav-toggle { display: none; }
.nav-mobile { display: none; }

@media (max-width: 980px) {
  .nav-links { display: none; }
  .nav-user { margin-left: auto; }
  .nav-toggle {
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
    width: 40px;
    height: 40px;
    padding: 0 9px;
    border: 1px solid var(--pt-border-strong);
    border-radius: 12px;
    background: #fff;
    cursor: pointer;
  }
  .nav-toggle span {
    display: block;
    height: 2px;
    border-radius: 2px;
    background: var(--pt-ink);
    transition: transform 0.25s ease, opacity 0.25s ease;
  }
  .nav-toggle.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); }
  .nav-toggle.open span:nth-child(2) { opacity: 0; }
  .nav-toggle.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

  .nav-mobile {
    display: flex;
    flex-direction: column;
    padding: 8px 20px 18px;
    border-top: 1px solid var(--pt-border);
    background: #fffdf9;
  }
  .nav-mobile a {
    padding: 13px 0;
    color: var(--pt-ink);
    font-size: 15px;
    border-bottom: 1px solid var(--pt-bg-deep);
  }
  .nav-mobile a.router-link-exact-active { color: var(--pt-primary); font-weight: 700; }
}
@media (max-width: 560px) {
  .nav-inner { height: 66px; gap: 12px; }
  .brand-sub { display: none; }
  .welcome { display: none; }
  .ann-text { display: none; }
  .ann-divider { display: none; }
}
</style>

