<template>
  <footer class="site-footer">
    <div class="container">
      <div class="foot-grid">
        <div>
          <div class="foot-brand">
            <span class="brand-mark">
              <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <ellipse cx="7" cy="9" rx="2.1" ry="2.6" /><ellipse cx="12" cy="6.6" rx="2.1" ry="2.7" />
                <ellipse cx="17" cy="9" rx="2.1" ry="2.6" /><ellipse cx="19.4" cy="13.4" rx="2" ry="2.2" />
                <path d="M12 10.6c2.7 0 5 2.2 5 4.9 0 2-1.6 3.5-3.6 3.5-.9 0-1.3-.3-1.4-.3s-.5.3-1.4.3c-2 0-3.6-1.5-3.6-3.5 0-2.7 2.3-4.9 5-4.9z" />
              </svg>
            </span>
            <b>宠信 PETTRUST</b>
          </div>
          <p class="foot-about">专注宠物托运与托付服务，覆盖 46 座城市、328 家认证寄养家庭。言而有信，宠有所托。</p>
          <div class="foot-contact">
            <span>服务热线：400-826-1919</span>
            <span>总部：广州市天河区科韵路 16 号</span>
          </div>
        </div>
        <div class="foot-col">
          <h4>服务项目</h4>
          <router-link to="/services/ride">宠物专车托运</router-link>
          <router-link to="/services/foster">家庭式寄养</router-link>
          <router-link to="/services/feed">上门喂养</router-link>
          <router-link to="/services/escort">门到门接送</router-link>
        </div>
        <div class="foot-col">
          <h4>帮助中心</h4>
          <router-link to="/price">价格查询</router-link>
          <router-link to="/records">托付记录</router-link>
          <router-link to="/contact">常见问题</router-link>
          <router-link to="/order">在线预约</router-link>
        </div>
        <div class="foot-col">
          <h4>关于</h4>
          <router-link to="/about">公司简介</router-link>
          <router-link to="/about">团队与资质</router-link>
          <router-link to="/contact">联系我们</router-link>
          <router-link to="/login">账号登录</router-link>
        </div>
      </div>
      <div class="foot-bottom">
        <span>© 2026 宠信 PetTrust · v2.0 · Spring Boot 2.7 (JDK 8) + MySQL 8 + Vue 3 课程作业演示站点</span>
        <span class="api-state" :class="{ 'is-ok': appStore.apiOk }">
          <i class="api-dot"></i><span>{{ appStore.apiText }}</span>
        </span>
        <span>粤 ICP 备 0000000 号 · 演示用途，不作商业宣传</span>
      </div>
    </div>
  </footer>
</template>

<script>
import { useAppStore } from '@/stores/app'

export default {
  name: 'PtFooter',
  setup() {
    return { appStore: useAppStore() }
  }
}
</script>