<template>
  <div id="pettrust-app">
    <NavBar />
    <router-view />
    <footer class="site-footer">
      <div class="container">
        <div class="footer-main">
          <div class="footer-brand">
            <span class="brand-logo">宠</span>
            <div>
              <p class="footer-name">宠信 PetTrust</p>
              <p class="footer-tagline">让每一次上门喂养，都有据可查、有约可依</p>
            </div>
          </div>
          <nav class="footer-links">
            <router-link to="/">首页</router-link>
            <router-link to="/sitters">找宠托师</router-link>
            <router-link to="/register">免费注册</router-link>
          </nav>
        </div>
        <p class="footer-copy">© 2026 宠信 PetTrust ｜《Web开发技术项目设计》期末作品</p>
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
  background: #2b3138;
  color: #b7c0c9;
  padding: 40px 0 28px;
  font-size: 13px;
}
.footer-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
  padding-bottom: 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}
.footer-brand { display: flex; align-items: center; gap: 12px; }
.brand-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--pt-primary) 0%, #35b3a3 100%);
  color: #fff;
  font-size: 20px;
  font-weight: 700;
}
.footer-name { margin: 0 0 2px; color: #fff; font-size: 15px; font-weight: 600; }
.footer-tagline { margin: 0; color: #8d99a5; font-size: 13px; }

.footer-links { display: flex; gap: 26px; flex-wrap: wrap; }
.footer-links a { color: #b7c0c9; font-size: 14px; transition: color 0.2s ease; }
.footer-links a:hover { color: #fff; }

.footer-copy {
  margin: 20px 0 0;
  text-align: center;
  color: #7c8792;
  font-size: 12px;
}
@media (max-width: 767px) {
  .site-footer { padding: 28px 0 20px; }
  .footer-main { flex-direction: column; gap: 18px; }
  .footer-links { gap: 18px; }
}
</style>
