<template>
  <header class="site-header">
    <div class="container nav-wrap">
      <router-link class="brand" to="/" aria-label="宠信 PetTrust 首页">
        <span class="brand-mark">
          <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <ellipse cx="7" cy="9" rx="2.1" ry="2.6" /><ellipse cx="12" cy="6.6" rx="2.1" ry="2.7" />
            <ellipse cx="17" cy="9" rx="2.1" ry="2.6" /><ellipse cx="19.4" cy="13.4" rx="2" ry="2.2" />
            <path d="M12 10.6c2.7 0 5 2.2 5 4.9 0 2-1.6 3.5-3.6 3.5-.9 0-1.3-.3-1.4-.3s-.5.3-1.4.3c-2 0-3.6-1.5-3.6-3.5 0-2.7 2.3-4.9 5-4.9z" />
          </svg>
        </span>
        <span class="brand-text"><b>宠信</b><em>PETTRUST</em></span>
      </router-link>

      <nav aria-label="主导航">
        <ul class="main-nav" :class="{ 'is-open': navOpen }">
          <li><router-link to="/" active-class="is-active">首页</router-link></li>
          <li><router-link to="/about" active-class="is-active">关于宠信</router-link></li>
          <li :class="{ 'is-open': subOpen }">
            <router-link to="/services" active-class="is-active" @click="onServicesClick">
              服务项目<span class="caret">▾</span>
            </router-link>
            <ul class="dropdown">
              <li v-for="s in services" :key="s.key">
                <router-link :to="'/services/' + s.key">{{ s.name }}</router-link>
              </li>
            </ul>
          </li>
          <li><router-link to="/price" active-class="is-active">价格查询</router-link></li>
          <li><router-link to="/order" active-class="is-active">在线预约</router-link></li>
          <li><router-link to="/records" active-class="is-active">托付记录</router-link></li>
          <li><router-link to="/contact" active-class="is-active">联系我们</router-link></li>
          <li v-if="auth.isAdmin"><router-link to="/admin" active-class="is-active">调度后台</router-link></li>
        </ul>
      </nav>

      <div class="nav-right">
        <span class="nav-phone">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
            <path d="M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6 6l1.5-2 4 1.5v3c0 1.1-.9 2-2 2A16.5 16.5 0 0 1 4.5 5.5c0-1.1.9-2 2-2z" />
          </svg>
          <span>400-826-1919</span>
        </span>

        <div class="nav-user" v-if="auth.user">
          <span class="who">
            <span class="dot">{{ auth.user.nickname ? auth.user.nickname.slice(0, 1) : '宠' }}</span>
            <span class="name">{{ auth.user.nickname || auth.user.username }}</span>
            <span v-if="auth.isAdmin" class="chip chip--muted" style="padding:2px 8px;font-size:11px">调度</span>
          </span>
          <router-link v-if="auth.isAdmin" class="btn btn--ghost-line btn--sm" to="/admin">后台</router-link>
          <button class="btn btn--ghost-line btn--sm" type="button" @click="logout">退出</button>
        </div>
        <div class="nav-user" v-else>
          <router-link class="btn btn--ghost-line btn--sm" to="/login">登录</router-link>
          <router-link class="btn btn--line btn--sm" to="/register">注册</router-link>
        </div>

        <router-link class="nav-cta" to="/order">立即预约</router-link>

        <button class="nav-toggle" aria-label="展开菜单" :aria-expanded="navOpen ? 'true' : 'false'"
                @click="navOpen = !navOpen">
          <span></span><span></span><span></span>
        </button>
      </div>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '@/stores/auth'
import { toast } from '@/utils/toast'
import { SERVICES } from '@/data/siteData'

export default {
  name: 'PtHeader',
  setup() {
    return { auth: useAuthStore() }
  },
  data() {
    return { navOpen: false, subOpen: false, services: SERVICES }
  },
  watch: {
    $route() {
      this.navOpen = false
      this.subOpen = false
    }
  },
  methods: {
    onServicesClick() {
      if (window.innerWidth <= 880) {
        this.subOpen = !this.subOpen
      }
    },
    async logout() {
      await this.auth.logout()
      toast('已退出登录')
      if (this.$route.path.indexOf('/records') === 0 || this.$route.path.indexOf('/admin') === 0) {
        this.$router.push('/')
      }
    }
  }
}
</script>