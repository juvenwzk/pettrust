<template>
  <div class="page">
    <div class="container">
      <div class="detail-head">
        <button class="btn btn-ghost btn-sm" @click="$router.back()">← 返回</button>
      </div>

      <div v-if="loading" class="list-loading">加载中…</div>

      <div class="alert alert-danger" v-else-if="loadError">{{ loadError }}</div>

      <template v-else-if="sitter">
        <div class="detail-grid">
          <!-- 左侧主体 -->
          <div class="detail-main">
            <div class="profile-card">
              <div class="profile-cover">
                <span class="cover-pattern"></span>
                <span class="cover-tag">实名宠托师</span>
              </div>

              <div class="profile-body">
                <div class="profile-avatar" :class="{ 'has-avatar': !!sitter.avatar }">
                  <img v-if="sitter.avatar" :src="sitter.avatar" :alt="sitter.nickname" />
                  <span v-else class="avatar-fallback">{{ sitter.nickname.slice(0, 1) }}</span>
                </div>

                <h1 class="detail-name">{{ sitter.nickname }}</h1>
                <p class="detail-region">📍 {{ sitter.region || '区域未填写' }} · 注册于 {{ joinDate }}</p>

                <div class="detail-tags">
                  <span class="tag tag-success" v-if="sitter.experience_years">{{ sitter.experience_years }} 年接单经验</span>
                  <span class="tag tag-amber" v-if="sitter.avg_rating !== null">★ {{ sitter.avg_rating }}（{{ sitter.review_count }} 条评价）</span>
                  <span class="tag tag-gray" v-else>评价体系即将开放</span>
                  <span class="tag tag-primary">上门服务</span>
                </div>
              </div>
            </div>

            <div class="card section-card">
              <h3 class="section-title">自我介绍</h3>
              <p class="detail-bio">{{ sitter.bio || '暂无介绍' }}</p>
            </div>

            <div class="card section-card">
              <h3 class="section-title">服务承诺</h3>
              <ul class="promise-list">
                <li v-for="p in promises" :key="p.title">
                  <span class="promise-icon">{{ p.icon }}</span>
                  <span><b>{{ p.title }}</b>{{ p.desc }}</span>
                </li>
              </ul>
            </div>
          </div>

          <!-- 右侧预约卡 -->
          <aside class="detail-aside">
            <div class="card booking-card">
              <p class="booking-label">服务报价</p>
              <p class="price-main">
                {{ sitter.price_base ? '¥' + sitter.price_base : '面议' }}
                <span class="price-sub" v-if="sitter.price_base">/次起</span>
              </p>
              <p class="booking-note">
                <template v-if="sitter.price_base">
                  每次上门起<span v-if="sitter.price_per_km"> · 超出 3 公里 + ¥{{ sitter.price_per_km }}/公里</span>
                </template>
                <template v-else>与宠托师协商确定</template>
              </p>

              <div class="booking-actions">
                <template v-if="user && user.role === 'owner'">
                  <router-link class="btn btn-primary btn-block btn-lg" :to="{ path: '/owner/orders/new', query: { sitterId: String(sitter.id) } }">
                    立即预约上门
                  </router-link>
                  <p class="action-hint">下单即生成电子服务协议并快照固化，服务全程留痕可追溯</p>
                </template>
                <template v-else-if="!user">
                  <router-link class="btn btn-primary btn-block btn-lg" :to="{ path: '/login', query: { redirect: $route.fullPath } }">登录后预约</router-link>
                  <p class="action-hint">宠主登录后即可发起预约</p>
                </template>
                <template v-else>
                  <p class="action-hint">您当前是宠托师身份，仅宠主账号可发起预约</p>
                </template>
              </div>
            </div>
          </aside>
        </div>
      </template>
    </div>
  </div>
</template>

<script>
import api from '../api';
import { currentUser } from '../store/auth';

export default {
  name: 'SitterDetailView',
  data() {
    return {
      sitter: null,
      loading: true,
      loadError: '',
      user: currentUser(),
      promises: [
        { icon: '🪪', title: '实名注册：', desc: '平台手机号实名验证' },
        { icon: '📸', title: '全程留证：', desc: '上门服务照片打卡，服务记录可追溯' },
        { icon: '📝', title: '电子协议：', desc: '下单即生成电子服务协议，权责清晰' },
        { icon: '⏱️', title: '双向评价：', desc: '服务完成后宠主与宠托师互评，信用公开' },
      ],
    };
  },
  computed: {
    joinDate() {
      if (!this.sitter || !this.sitter.created_at) return '';
      return this.sitter.created_at.slice(0, 10);
    },
  },
  watch: {
    // 详情页之间跳转（点击"找宠托师"侧栏推荐）时重载
    '$route.params.id'() {
      this.load();
    },
  },
  mounted() {
    this.load();
  },
  methods: {
    async load() {
      this.loading = true;
      this.loadError = '';
      try {
        this.sitter = await api.get(`/sitters/${this.$route.params.id}`);
      } catch (e) {
        this.loadError = e.message || '宠托师信息加载失败';
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.detail-head { margin-bottom: 18px; }
.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 24px;
  align-items: start;
}
.detail-main { display: flex; flex-direction: column; gap: 20px; }

/* ---- 档案头卡 ---- */
.profile-card {
  overflow: hidden;
  border-radius: var(--r-card);
  background: #fff;
  box-shadow: var(--sh-card);
}
.profile-cover {
  position: relative;
  height: 116px;
  background: linear-gradient(120deg, #ffd9ae 0%, #ffbf80 50%, #f29d55 100%);
}
.cover-pattern {
  position: absolute;
  inset: 0;
  opacity: 0.35;
  background-image: radial-gradient(circle at 20% 120%, rgba(255, 255, 255, 0.6) 0, transparent 45%),
    radial-gradient(circle at 85% -30%, rgba(255, 255, 255, 0.5) 0, transparent 50%);
}
.cover-tag {
  position: absolute;
  top: 16px;
  right: 16px;
  padding: 4px 12px;
  border-radius: var(--r-pill);
  background: rgba(255, 255, 255, 0.92);
  color: var(--pt-primary-dark);
  font-size: 12px;
  font-weight: 600;
}
.profile-body {
  position: relative;
  padding: 0 28px 26px;
}
.profile-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 92px;
  height: 92px;
  margin-top: -46px;
  margin-bottom: 14px;
  border-radius: 50%;
  border: 4px solid #fff;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 36px;
  font-weight: 700;
  overflow: hidden;
  box-shadow: 0 6px 16px rgba(16, 32, 48, 0.14);
}
.profile-avatar img { width: 100%; height: 100%; object-fit: cover; }
.detail-name { margin: 0 0 6px; font-size: 27px; font-weight: 700; }
.detail-region { margin: 0 0 14px; color: var(--pt-text-light); font-size: 14px; }
.detail-tags { display: flex; gap: 8px; flex-wrap: wrap; }

/* ---- 分节卡 ---- */
.section-card { padding: 26px 28px; }
.detail-bio { margin: 0; color: var(--pt-text); font-size: 15px; line-height: 1.8; }
.promise-list { margin: 0; padding: 0; list-style: none; }
.promise-list li {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 0;
  color: var(--pt-text);
  font-size: 15px;
  line-height: 1.65;
  border-bottom: 1px dashed var(--pt-border);
}
.promise-list li:last-child { border-bottom: 0; padding-bottom: 0; }
.promise-list b { color: var(--pt-ink); font-weight: 600; margin-right: 2px; }
.promise-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--pt-primary-50);
  font-size: 16px;
}

/* ---- 右侧预约卡 ---- */
.detail-aside { position: sticky; top: 92px; }
.booking-card { padding: 26px 24px; }
.booking-label { margin: 0 0 6px; color: var(--pt-text-light); font-size: 13px; }
.price-main {
  display: flex;
  align-items: baseline;
  gap: 4px;
  margin: 0;
  color: var(--pt-primary-dark);
  font-size: 34px;
  font-weight: 700;
  letter-spacing: -0.5px;
}
.price-main .price-sub { font-size: 14px; font-weight: 400; color: var(--pt-text-light); }
.booking-note {
  margin: 8px 0 20px;
  padding-bottom: 20px;
  border-bottom: 1px dashed var(--pt-border);
  color: var(--pt-text-light);
  font-size: 13px;
  line-height: 1.6;
}
.booking-actions { text-align: center; }
.action-hint { margin: 12px 0 0; color: var(--pt-text-light); font-size: 12px; line-height: 1.6; }

@media (max-width: 900px) {
  .detail-grid { grid-template-columns: 1fr; }
  .detail-aside { position: static; }
  .profile-body { padding: 0 20px 22px; }
  .section-card { padding: 20px; }
  .detail-name { font-size: 23px; }
}
</style>

