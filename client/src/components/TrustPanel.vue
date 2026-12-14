<template>
  <div class="trust-panel">
    <!-- ============ 服务中：宠托师打卡面板 ============ -->
    <div v-if="isSitter && order.status === 'accepted'" class="card checkin-card">
      <h3>📍 上门打卡留证</h3>
      <p class="hint">打卡后服务正式开始。照片地址与清单勾选将固化到订单，双方可查、争议可追溯。</p>

      <div class="task-grid">
        <label v-for="t in tasks" :key="t.key" class="task-item">
          <input type="checkbox" :value="t.key" v-model="checked" />
          <span>{{ t.label }}</span>
        </label>
      </div>

      <div class="photo-row">
        <input
          type="text"
          class="input photo-input"
          placeholder="照片地址URL（选填，演示可填 http:// 开头示例）"
          v-model="photoDraft"
          @keydown.enter.prevent="addPhoto"
        />
        <button class="btn btn-outline btn-sm" @click="addPhoto">添加照片</button>
      </div>
      <div class="photo-list" v-if="photos.length">
        <span class="photo-chip" v-for="(p, i) in photos" :key="i">
          📷 {{ p.slice(0, 40) }}<button class="chip-x" @click="photos.splice(i, 1)">×</button>
        </span>
      </div>

      <input type="text" class="input" placeholder="地点说明（选填）" v-model="locationText" />
      <textarea class="input" rows="2" placeholder="服务备注（选填，如宠物状态）" v-model="note"></textarea>
      <div class="panel-actions">
        <button class="btn btn-primary" :disabled="acting" @click="doCheckin">
          {{ acting ? '提交中…' : '确认打卡并开始服务' }}
        </button>
        <span class="action-hint">共 {{ checked.length }} 项清单 / {{ photos.length }} 张照片</span>
      </div>
    </div>

    <!-- ============ 打卡凭证展示（双方可见） ============ -->
    <div v-if="checkin" class="card proof-card">
      <div class="proof-head">
        <h3>✅ 打卡凭证</h3>
        <span class="proof-time">{{ checkin.created_at }}</span>
      </div>
      <div class="proof-body">
        <p class="proof-line"><strong>服务清单：</strong>{{ checkin.tasks_label.join('、') || '未勾选' }}</p>
        <p class="proof-line" v-if="checkin.location_text"><strong>打卡地点：</strong>{{ checkin.location_text }}</p>
        <p class="proof-line" v-if="checkin.note"><strong>服务备注：</strong>{{ checkin.note }}</p>
        <div class="proof-photos" v-if="checkin.photos.length">
          <span class="photo-chip" v-for="(p, i) in checkin.photos" :key="i">📷 凭证照片 {{ i + 1 }}</span>
        </div>
        <p class="proof-foot">打卡人：{{ checkin.sitter_nickname }} ｜ 记录已固化，双方可见，作为争议裁定凭证</p>
      </div>
    </div>

    <!-- ============ 完结服务：宠托师 ============ -->
    <div v-if="isSitter && order.status === 'servicing'" class="card finish-card">
      <h3>服务已开始</h3>
      <p class="hint">服务完成后点击完结，订单进入双方互评阶段。无打卡记录不可完结。</p>
      <button class="btn btn-primary" :disabled="acting" @click="doFinish">
        {{ acting ? '处理中…' : '完结服务，等待互评' }}
      </button>
    </div>

    <!-- ============ 双方互评 ============ -->
    <div v-if="(order.status === 'pending_review' || order.status === 'completed') && review" class="card review-card">
      <h3>⭐ 双方互评</h3>
      <p class="hint">互评完成前双方评价内容互不可见（防报复性差评）；双方均提交后自动解锁并结束订单。</p>

      <div v-if="!review.my_review" class="review-form">
        <p class="form-label">给你的{{ isOwner ? '宠托师' : '宠主' }}打分</p>
        <div class="star-row">
          <button
            v-for="n in 5"
            :key="n"
            type="button"
            class="star-btn"
            :class="{ on: n <= draftRating }"
            @click="draftRating = n"
          >★</button>
          <span class="star-label">{{ draftRating ? draftRating + ' 分' : '点击星星评分' }}</span>
        </div>
        <textarea class="input" rows="2" placeholder="评价内容（选填）" v-model="draftContent"></textarea>
        <button class="btn btn-primary" :disabled="acting || !draftRating" @click="doReview">
          {{ acting ? '提交中…' : '提交评价' }}
        </button>
      </div>
      <div v-else class="my-reviewed">
        <p class="reviewed-mark">✓ 你已提交评价（{{ review.my_review.rating }} 分）</p>
        <p class="reviewed-content" v-if="review.my_review.content">“{{ review.my_review.content }}”</p>
      </div>

      <div class="other-block">
        <p class="form-label">对方的评价</p>
        <template v-if="review.other_review && review.other_review.revealed && review.other_review.rating">
          <p class="other-rating">{{ '★'.repeat(review.other_review.rating) }} {{ review.other_review.rating }} 分</p>
          <p class="reviewed-content" v-if="review.other_review.content">“{{ review.other_review.content }}”</p>
        </template>
        <p v-else class="other-hidden">🔒 {{ review.both_submitted ? '已解锁' : '对方提交评价后，双方内容同时解锁' }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api';
import { currentUser } from '../store/auth';

const DEFAULT_TASKS = [
  { key: 'feeding', label: '喂食' },
  { key: 'water', label: '换水' },
  { key: 'cleaning', label: '清洁猫砂/犬舍' },
  { key: 'play', label: '陪玩互动' },
  { key: 'health_check', label: '健康状况观察' },
];

export default {
  name: 'TrustPanel',
  props: { order: { type: Object, required: true } },
  data() {
    return {
      tasks: DEFAULT_TASKS,
      checked: [],
      photos: [],
      photoDraft: '',
      locationText: '',
      note: '',
      draftRating: 0,
      draftContent: '',
      acting: false,
      // 子组件内独立维护的凭证/评价，随 order prop 变化刷新
      checkin: this.order.checkin || null,
      review: this.order.review || null,
    };
  },
  computed: {
    role() { return (currentUser() || {}).role; },
    isSitter() { return this.role === 'sitter'; },
    isOwner() { return this.role === 'owner'; },
  },
  watch: {
    order: {
      handler(next) {
        this.checkin = next.checkin || null;
        this.review = next.review || null;
        this.draftRating = 0;
        this.draftContent = '';
      },
      deep: false,
    },
  },
  methods: {
    addPhoto() {
      const v = this.photoDraft.trim();
      if (!v) return;
      if (!/^https?:\/\//.test(v)) { this.$toast ? this.$toast('照片地址需以 http(s):// 开头') : alert('照片地址需以 http(s):// 开头'); return; }
      if (this.photos.length >= 9) { alert('最多 9 张照片'); return; }
      this.photos.push(v);
      this.photoDraft = '';
    },
    async doCheckin() {
      this.acting = true;
      try {
        const r = await api.post(`/orders/${this.order.id}/checkin`, {
          photos: this.photos,
          tasks_checked: this.checked,
          note: this.note,
          location_text: this.locationText,
        });
        this.checkin = r.checkin;
        this.$emit('changed');
      } catch (e) {
        alert(e.message || '打卡失败');
      } finally {
        this.acting = false;
      }
    },
    async doFinish() {
      this.acting = true;
      try {
        await api.post(`/orders/${this.order.id}/finish`);
        this.$emit('changed');
      } catch (e) {
        alert(e.message || '完结失败');
      } finally {
        this.acting = false;
      }
    },
    async doReview() {
      if (!this.draftRating) return;
      this.acting = true;
      try {
        const r = await api.post(`/orders/${this.order.id}/review`, {
          rating: this.draftRating,
          content: this.draftContent,
        });
        this.review = r.review;
        this.$emit('changed');
      } catch (e) {
        alert(e.message || '评价失败');
      } finally {
        this.acting = false;
      }
    },
  },
};
</script>

<style scoped>
.trust-panel :deep(.card) { margin-bottom: 20px; }
.trust-panel h3 {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 8px;
  font-size: 17px;
  font-weight: 600;
  color: var(--pt-ink);
}
.trust-panel h3::before {
  content: '';
  width: 3px;
  height: 16px;
  border-radius: 2px;
  background: var(--pt-primary);
}
.hint { margin: 0 0 18px; color: var(--pt-text-light); font-size: 13px; line-height: 1.7; }

/* ---- 打卡清单 ---- */
.task-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 18px; }
.task-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  border: 1px solid var(--pt-border);
  border-radius: var(--r-md);
  background: var(--pt-fill);
  font-size: 14px;
  color: var(--pt-text);
  cursor: pointer;
  transition: all var(--t-fast);
}
.task-item:hover { border-color: #b9d9d4; background: var(--pt-primary-50); }
.task-item input { width: auto; min-height: 0; accent-color: var(--pt-primary); }

.photo-row { display: flex; gap: 10px; margin-bottom: 10px; }
.photo-input { flex: 1; }
.photo-list, .proof-photos { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.photo-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border: 1px solid var(--pt-border);
  border-radius: var(--r-sm);
  background: var(--pt-fill);
  font-size: 12px;
  color: var(--pt-text);
}
.chip-x {
  border: 0;
  background: transparent;
  color: var(--pt-danger);
  font-size: 14px;
  cursor: pointer;
  line-height: 1;
}
.input {
  width: 100%;
  box-sizing: border-box;
  margin-bottom: 10px;
  padding: 10px 14px;
  border: 1px solid var(--pt-border-strong);
  border-radius: var(--r-md);
  font-size: 14px;
  font-family: inherit;
  transition: border-color var(--t-fast), box-shadow var(--t-fast);
}
.input:focus { outline: none; border-color: var(--pt-primary); box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.14); }

.panel-actions { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.action-hint { font-size: 12px; color: var(--pt-text-light); }

/* ---- 打卡凭证 ---- */
.proof-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.proof-time { font-size: 12px; color: var(--pt-text-light); font-variant-numeric: tabular-nums; }
.proof-line { margin: 8px 0; font-size: 14px; line-height: 1.65; color: var(--pt-text); }
.proof-line strong { color: var(--pt-ink); font-weight: 600; }
.proof-foot {
  margin: 16px 0 0;
  padding-top: 12px;
  border-top: 1px dashed var(--pt-border);
  color: var(--pt-text-light);
  font-size: 12px;
  line-height: 1.6;
}

/* ---- 评价 ---- */
.form-label { margin: 0 0 10px; color: var(--pt-text-light); font-size: 13px; }
.star-row { display: flex; align-items: center; gap: 4px; margin-bottom: 12px; }
.star-btn {
  border: 0;
  background: transparent;
  padding: 0 2px;
  color: var(--pt-border-strong);
  font-size: 30px;
  line-height: 1;
  cursor: pointer;
  transition: color var(--t-fast), transform var(--t-fast);
}
.star-btn:hover { transform: scale(1.1); }
.star-btn.on { color: #f5a623; }
.star-label { margin-left: 10px; color: var(--pt-text-light); font-size: 13px; }
.my-reviewed { margin-bottom: 14px; padding: 14px 16px; border-radius: var(--r-md); background: var(--pt-primary-50); }
.reviewed-mark { margin: 0; color: var(--pt-primary-dark); font-size: 13px; font-weight: 600; }
.reviewed-content { margin: 6px 0 0; color: var(--pt-text); font-size: 14px; line-height: 1.7; }
.other-block { padding-top: 14px; border-top: 1px dashed var(--pt-border); }
.other-rating { margin: 0 0 6px; color: #d98324; font-size: 15px; letter-spacing: 1px; }
.other-hidden { margin: 0; color: var(--pt-text-light); font-size: 13px; }

@media (max-width: 767px) {
  .task-grid { grid-template-columns: 1fr; }
}
</style>
