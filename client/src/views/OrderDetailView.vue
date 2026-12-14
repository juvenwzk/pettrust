<template>
  <div class="page">
    <div class="container detail-container">
      <div class="detail-head">
        <button class="btn btn-ghost btn-sm" @click="$router.back()">← 返回</button>
      </div>

      <div v-if="loading" class="list-loading">加载中…</div>
      <div class="alert alert-danger" v-else-if="loadError">{{ loadError }}</div>

      <template v-else-if="order">
        <div class="card main-card">
          <div class="main-top">
            <div class="main-title">
              <p class="order-code">订单号 {{ order.code }}</p>
              <h1 class="order-title">{{ order.pet_name }} 的上门托管</h1>
            </div>
            <StatusBadge :status="order.status" />
          </div>

          <!-- 摘要条 -->
          <div class="summary-strip">
            <div class="summary-cell">
              <p class="cell-label">服务日期</p>
              <p class="cell-value">{{ order.service_date }}</p>
            </div>
            <div class="summary-cell">
              <p class="cell-label">时段</p>
              <p class="cell-value">{{ order.time_slot_label }}</p>
            </div>
            <div class="summary-cell">
              <p class="cell-label">订单金额</p>
              <p class="cell-value price">¥{{ order.price }}</p>
            </div>
          </div>

          <div class="info-grid">
            <div class="info-item">
              <p class="info-label">宠托师</p>
              <p class="info-value">{{ order.sitter_nickname }}</p>
            </div>
            <div class="info-item">
              <p class="info-label">上门地址</p>
              <p class="info-value">{{ order.address }}</p>
            </div>
            <div class="info-item">
              <p class="info-label">进门方式</p>
              <p class="info-value">{{ order.door_method }}</p>
            </div>
            <div class="info-item" v-if="order.cancel_reason">
              <p class="info-label">取消/违约原因</p>
              <p class="info-value warn">{{ order.cancel_reason }}</p>
            </div>
          </div>

          <!-- 角色操作区：按状态机与登录角色渲染 -->
          <div class="actions" v-if="actions.length">
            <button
              v-for="a in actions"
              :key="a.key"
              class="btn"
              :class="a.cls"
              :disabled="acting === a.key"
              @click="doAction(a)"
            >
              {{ acting === a.key ? '处理中…' : a.label }}
            </button>
          </div>
        </div>

        <!-- M4 信任闭环：打卡凭证 + 完结 + 双向互评 -->
        <TrustPanel :order="order" @changed="load" />

        <!-- 状态时间线（order_status_log 全程留痕的可视化） -->
        <div class="card timeline-card">
          <h3 class="section-title">状态时间线</h3>
          <ol class="timeline">
            <li v-for="(log, i) in order.status_log" :key="i" class="tl-item">
              <span class="tl-dot" :class="{ first: i === 0 }"></span>
              <div class="tl-body">
                <p class="tl-title">{{ log.note }}</p>
                <p class="tl-meta">
                  {{ log.created_at }} ｜ {{ log.operator_name || '系统' }}（{{ log.operator_role === 'owner' ? '宠主' : log.operator_role === 'sitter' ? '宠托师' : log.operator_role }}）
                  <template v-if="log.from_status">：{{ log.from_status }} → {{ log.to_status }}</template>
                  <template v-else>：创建订单</template>
                </p>
              </div>
            </li>
          </ol>
        </div>

        <!-- 协议快照 -->
        <div class="card agree-card">
          <div class="agree-head" @click="agreeOpen = !agreeOpen">
            <h3 class="section-title agree-title">电子服务协议（下单时快照固化）</h3>
            <span class="toggle-mark">{{ agreeOpen ? '收起 ▲' : '展开 ▼' }}</span>
          </div>
          <div v-show="agreeOpen">
            <p class="agree-meta">
              快照版本 {{ order.agreement.version }} ｜ 生成于 {{ order.agreement.generated_at.slice(0, 19).replace('T', ' ') }}
              —— 历史订单协议不随模板更新而变更
            </p>
            <div class="snapshot-grid">
              <div class="snap-block">
                <p class="snap-label">宠物健康快照</p>
                <p class="snap-value">
                  {{ order.agreement.pet.name }}（{{ order.agreement.pet.breed || '品种未填' }}）
                  <template v-if="order.agreement.pet.health_notes">｜健康：{{ order.agreement.pet.health_notes }}</template>
                  <template v-if="order.agreement.pet.feeding_taboo">｜禁忌：{{ order.agreement.pet.feeding_taboo }}</template>
                </p>
              </div>
            </div>
            <ol class="terms">
              <li v-for="(t, i) in order.agreement.terms" :key="i">{{ t }}</li>
            </ol>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script>
import api from '../api';
import { currentUser } from '../store/auth';
import StatusBadge from '../components/StatusBadge.vue';
import TrustPanel from '../components/TrustPanel.vue';

export default {
  name: 'OrderDetailView',
  components: { StatusBadge, TrustPanel },
  data() {
    return {
      order: null,
      loading: true,
      loadError: '',
      agreeOpen: false,
      acting: '',
    };
  },
  computed: {
    role() {
      return (currentUser() || {}).role;
    },
    /** 可执行操作 = 状态机允许流 x 当前角色 */
    actions() {
      if (!this.order || this.acting) return [];
      const s = this.order.status;
      const list = [];
      if (this.role === 'sitter' && s === 'pending') {
        list.push({ key: 'accept', label: '接单', cls: 'btn-primary' });
      }
      if (s === 'pending' && (this.role === 'owner' || this.role === 'sitter')) {
        list.push({ key: 'cancel', label: '取消订单', cls: 'btn-outline' });
      }
      if (s === 'accepted' && this.role === 'owner') {
        list.push({ key: 'cancel', label: '取消订单（已接单）', cls: 'btn-outline' });
      }
      return list;
    },
  },
  watch: {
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
        this.order = await api.get(`/orders/${this.$route.params.id}`);
      } catch (e) {
        this.loadError = e.message || '订单加载失败';
      } finally {
        this.loading = false;
      }
    },
    async doAction(a) {
      const confirmText = {
        accept: '确认接下这一单？接单后请准时上门并完成打卡留证。',
        cancel: '确认取消该订单？取消将写入状态日志并留痕。',
      }[a.key];
      if (a.key === 'cancel' && !window.confirm(confirmText)) return;

      this.acting = a.key;
      try {
        await api.post(`/orders/${this.order.id}/${a.key}`);
        await this.load();
      } catch (e) {
        alert(e.message || '操作失败');
      } finally {
        this.acting = '';
      }
    },
  },
};
</script>

<style scoped>
.detail-container { max-width: 860px; }
.detail-head { margin-bottom: 18px; }
.main-card { margin-bottom: 20px; padding: 28px; }

.main-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
}
.order-code {
  margin: 0 0 8px;
  color: var(--pt-text-light);
  font-family: Consolas, 'SF Mono', monospace;
  font-size: 12px;
  letter-spacing: 0.3px;
}
.order-title { margin: 0; font-size: 26px; font-weight: 700; letter-spacing: -0.4px; }

/* ---- 摘要条 ---- */
.summary-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1px;
  margin: 22px 0;
  border-radius: var(--r-lg);
  background: var(--pt-border);
  overflow: hidden;
}
.summary-cell { padding: 14px 18px; background: var(--pt-fill); }
.cell-label { margin: 0 0 2px; color: var(--pt-text-light); font-size: 12px; }
.cell-value { margin: 0; color: var(--pt-ink); font-size: 16px; font-weight: 600; }
.cell-value.price { color: var(--pt-primary-dark); font-size: 20px; }

/* ---- 信息网格 ---- */
.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px 24px;
  padding-top: 20px;
  border-top: 1px solid var(--pt-border);
}
.info-label { margin: 0 0 4px; color: var(--pt-text-light); font-size: 12px; }
.info-value { margin: 0; color: var(--pt-text); font-size: 14px; line-height: 1.6; }
.info-value.warn { color: var(--pt-danger); }

.actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px dashed var(--pt-border);
}

/* ---- 时间线 ---- */
.timeline-card { margin-bottom: 20px; }
.timeline { list-style: none; margin: 0; padding: 0 0 0 6px; }
.tl-item { display: flex; gap: 14px; padding: 10px 0 10px 6px; position: relative; }
.tl-item:not(:last-child)::before {
  content: '';
  position: absolute;
  left: 12px;
  top: 30px;
  bottom: -10px;
  width: 2px;
  background: var(--pt-border);
}
.tl-dot {
  width: 12px;
  height: 12px;
  flex-shrink: 0;
  margin-top: 6px;
  border-radius: 50%;
  background: var(--pt-border-strong);
  box-shadow: 0 0 0 3px #fff;
}
.tl-dot.first { background: var(--pt-primary); box-shadow: 0 0 0 3px var(--pt-primary-light); }
.tl-title { margin: 0; color: var(--pt-ink); font-size: 14px; font-weight: 500; }
.tl-meta { margin: 3px 0 0; color: var(--pt-text-light); font-size: 12px; line-height: 1.6; }

/* ---- 协议 ---- */
.agree-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; cursor: pointer; }
.agree-title { margin-bottom: 0; }
.toggle-mark { flex-shrink: 0; color: var(--pt-primary); font-size: 13px; }
.agree-meta { margin: 14px 0 12px; color: var(--pt-text-light); font-size: 12px; line-height: 1.6; }
.snapshot-grid { margin-bottom: 14px; }
.snap-block { padding: 14px 18px; border-radius: var(--r-md); background: var(--pt-primary-50); }
.snap-label { margin: 0 0 4px; color: var(--pt-primary-dark); font-size: 12px; font-weight: 600; }
.snap-value { margin: 0; font-size: 13px; line-height: 1.7; color: var(--pt-text); }
.terms { margin: 0; padding-left: 20px; }
.terms li { margin: 9px 0; font-size: 13px; line-height: 1.75; color: var(--pt-text); }

@media (max-width: 767px) {
  .main-card { padding: 20px; }
  .order-title { font-size: 20px; }
  .summary-strip { grid-template-columns: 1fr; }
  .info-grid { grid-template-columns: 1fr; }
}
</style>
