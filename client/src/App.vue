<template>
  <div id="pettrust-app">
    <NavBar />
    <router-view />
    <footer class="site-footer">
      <div class="container footer-grid">
        <div class="footer-brand">
          <p class="footer-wordmark">宠信</p>
          <p class="footer-wordmark-sub">PETTRUST</p>
          <p class="footer-desc">
            宠信（PetTrust）是宠物上门托管的信息展示与预约撮合平台，
            服务由平台内独立宠托师提供，每一次上门都留证可查。
          </p>
        </div>

        <div class="footer-col">
          <h2>了解宠信</h2>
          <router-link to="/">平台首页</router-link>
          <router-link to="/sitters">找宠托师</router-link>
          <router-link to="/register">成为宠托师</router-link>
        </div>

        <div class="footer-col">
          <h2>信任机制</h2>
          <router-link to="/">实名档案</router-link>
          <router-link to="/">电子协议</router-link>
          <router-link to="/">打卡留证</router-link>
          <router-link to="/">双向评价</router-link>
        </div>

        <div class="footer-col">
          <h2>联系我们</h2>
          <p>课程项目：《Web开发技术项目设计》</p>
          <p>技术栈：Vue 2 + FastAPI + MySQL</p>
          <p>版本：v1.0 · 2026-12</p>
        </div>
      </div>

      <div class="container footer-legal">
        <p>© 2026 宠信 PetTrust ｜ 让每一次上门喂养，都有据可查、有约可依</p>
        <p class="legal-links">
          <span>隐私说明</span>
          <span>服务协议</span>
          <span>平台规则</span>
        </p>
      </div>
    </footer>
  </div>
</template>

<script>
import NavBar from './components/NavBar.vue';

export default {
  name: 'App',
  components: { NavBar },
};
</script>

<style scoped>
.site-footer {
  margin-top: 40px;
  padding: 72px 0 0;
  background: #3a2e26;
  color: #cdbeb4;
}
.footer-grid {
  display: grid;
  grid-template-columns: 1.4fr repeat(3, 1fr);
  gap: 50px;
  padding-bottom: 56px;
}

.footer-wordmark {
  margin: 0;
  color: #f0a35e;
  font-size: 40px;
  font-weight: 800;
  letter-spacing: 0.16em;
  line-height: 1.1;
}
.footer-wordmark-sub {
  margin: 6px 0 0;
  color: #b98d67;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.34em;
}
.footer-desc {
  margin: 20px 0 0;
  max-width: 330px;
  color: #cdbeb4;
  font-size: 13px;
  line-height: 1.85;
}

.footer-col { display: flex; flex-direction: column; align-items: flex-start; gap: 9px; }
.footer-col h2 {
  margin: 4px 0 18px;
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.footer-col a, .footer-col p {
  margin: 0;
  color: #cdbeb4;
  font-size: 12.5px;
  line-height: 1.8;
  transition: color 0.2s ease;
}
.footer-col a:hover { color: #f0a35e; }

.footer-legal {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding: 22px 0 26px;
  border-top: 1px solid rgba(255, 255, 255, 0.09);
  color: #9b8b80;
  font-size: 12px;
}
.legal-links { display: flex; gap: 20px; }

@media (max-width: 900px) {
  .site-footer { padding-top: 52px; }
  .footer-grid { grid-template-columns: 1fr 1fr; gap: 34px; padding-bottom: 40px; }
  .footer-wordmark { font-size: 32px; }
}
@media (max-width: 600px) {
  .footer-grid { grid-template-columns: 1fr; }
  .footer-legal { flex-direction: column; align-items: flex-start; }
}
</style>
