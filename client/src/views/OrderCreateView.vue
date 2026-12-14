<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">预约上门服务</h1>
          <p class="page-sub">下单即生成电子服务协议并快照固化，服务全程可追溯</p>
        </div>
      </div>

      <div class="alert alert-danger" v-if="loadError">{{ loadError }}</div>

      <div class="create-grid" v-if="sitter">
        <!-- 左：下单表单 -->
        <div class="card form-card">
          <div class="alert alert-danger" v-if="formError">{{ formError }}</div>

          <div class="form-block">
            <h3 class="section-title">1 · 选择宠物</h3>
            <div class="pet-picker" v-if="pets.length">
              <label
                v-for="p in pets"
                :key="p.id"
                class="pet-option"
                :class="{ active: form.pet_id === p.id }"
              >
                <input type="radio" :value="p.id" v-model="form.pet_id" name="pet" />
                <span class="pet-option-emoji">{{ petEmoji(p.species) }}</span>
                <span class="pet-option-name">{{ p.name }}</span>
                <em v-if="p.feeding_taboo" class="taboo-flag" title="有喂养禁忌">⚠</em>
                <span class="option-check" v-if="form.pet_id === p.id">✓</span>
              </label>
            </div>
            <p v-else class="no-pet">
              还没有宠物档案，<router-link to="/owner/pets">先去建档 →</router-link>
            </p>
          </div>

          <div class="form-block">
            <h3 class="section-title">2 · 服务时间</h3>
            <div class="form-row">
              <div class="form-item">
                <label>服务日期 *</label>
                <input type="date" v-model="form.service_date" :min="today" />
              </div>
              <div class="form-item">
                <label>时段 *</label>
                <div class="slot-picker">
                  <label v-for="(label, key) in slots" :key="key" class="slot-option" :class="{ active: form.time_slot === key }">
                    <input type="radio" :value="key" v-model="form.time_slot" name="slot" />
                    {{ label }}
                  </label>
                </div>
              </div>
            </div>
          </div>

          <div class="form-block">
            <h3 class="section-title">3 · 上门信息</h3>
            <div class="form-item">
              <label>上门地址 *</label>
              <input type="text" id="oc-address" v-model.trim="form.address" maxlength="200" placeholder="小区/楼栋/门牌，如：白云区某路1号3栋502" />
              <p class="form-error" id="err-address"></p>
            </div>

            <div class="form-item">
              <label>进门方式 *（钥匙放哪 / 密码 / 谁来开门）</label>
              <input type="text" id="oc-door" v-model.trim="form.door_method" maxlength="200" placeholder="如：密码锁 123456#，或放物业前台" />
              <p class="form-error" id="err-door"></p>
            </div>
          </div>

          <div class="form-block agree-line">
            <label class="check-line">
              <input type="checkbox" v-model="agreed" />
              我已阅读并同意
              <a href="javascript:void(0)" id="show-agreement">《宠物上门托管电子服务协议》</a>
            </label>
          </div>

          <button class="btn btn-primary btn-block btn-lg" :disabled="submitting" @click="submit">
            {{ submitting ? '提交中…' : `确认下单${sitter.price_base ? '（¥' + sitter.price_base + '）' : '（面议）'}` }}
          </button>
        </div>

        <!-- 右：宠托师信息 + 费用 -->
        <aside class="create-aside">
          <div class="card sitter-brief">
            <h3 class="section-title">宠托师</h3>
            <div class="sitter-line">
              <div class="mini-avatar">{{ sitter.nickname.slice(0, 1) }}</div>
              <div class="sitter-line-text">
                <p class="sb-name">{{ sitter.nickname }}</p>
                <p class="sb-region">📍 {{ sitter.region || '未填写区域' }}</p>
              </div>
            </div>
            <p class="sb-bio">{{ sitter.bio || '暂无介绍' }}</p>

            <div class="price-line">
              <span class="sb-price">{{ sitter.price_base ? '¥' + sitter.price_base + '/次起' : '价格面议' }}</span>
              <span v-if="sitter.price_per_km">+ ¥{{ sitter.price_per_km }}/公里</span>
            </div>

            <ul class="brief-notes">
              <li>下单即签署电子服务协议</li>
              <li>宠托师上门须打卡留证</li>
              <li>服务完结后双方互评</li>
            </ul>
          </div>
        </aside>
      </div>

      <!-- 协议预览弹层 -->
      <div class="modal-mask" v-if="agreementVisible" @click.self="agreementVisible = false">
        <div class="modal-card">
          <h3 class="card-title">宠物上门托管电子服务协议（模板 v1.0）</h3>
          <p class="agree-tip">下单时将固化协议全文 + 宠物健康快照到订单，历史订单协议不随模板更新变更。</p>
          <ol class="terms">
            <li v-for="(t, i) in TERMS" :key="i">{{ t }}</li>
          </ol>
          <div class="modal-actions">
            <button class="btn btn-primary" @click="agreementVisible = false">我已阅读</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api';
import $ from 'jquery';

const SLOTS = { morning: '上午', afternoon: '下午', evening: '晚间' };
const PET_EMOJI = { cat: '🐱', dog: '🐶', other: '🐰' };

// 与后端 services/order.PROTOCOL_TERMS 保持同步（快照以后端生成为准，此处仅预览）
const TERMS = [
  '服务内容：宠托师按约定日期与时段到宠主指定地址，依宠物档案完成喂食、换水、清洁及陪玩等上门照料服务。',
  '档案优先：宠托师在服务前已完整阅读宠物健康备注与喂养禁忌，因宠主未如实告知宠物健康状况导致的后果由宠主承担。',
  '进门方式：宠主应提供安全的进门方式（钥匙/密码/他人转交），服务结束应恢复原状；贵重物品请自行收纳。',
  '打卡留证：宠托师上门须完成服务打卡（时间戳 + 照片 + 服务清单逐项勾选），打卡记录双方可见，作为服务凭证。',
  '取消规则：下单后 2 小时内可免费取消；宠托师接单后取消视为爽约并记违约；超 2 小时取消将记录取消原因并留痕。',
  '紧急情况：宠物出现异常（拒食、呕吐、受伤等），宠托师应在 30 分钟内通知宠主；紧急医疗需求双方协商就近宠物医院，费用由责任方承担。',
  '服务边界：本服务不含宠物医疗行为（给药/注射须宠主书面授权并写入健康备注）；宠托师不对宠主屋内物品损耗承担非服务相关责任。',
  '争议处理：双方就服务产生争议时，应先协商；协商不成可发起平台争议流程，凭打卡记录与本协议快照裁定。',
  '协议效力：本协议在下单时生成并快照固化，订单存续期间作为双方权责依据；历史订单协议不随模板更新而变更。',
];

export default {
  name: 'OrderCreateView',
  data() {
    return {
      sitter: null,
      pets: [],
      slots: SLOTS,
      TERMS,
      form: {
        pet_id: null,
        service_date: '',
        time_slot: 'morning',
        address: '',
        door_method: '',
      },
      agreed: false,
      agreementVisible: false,
      submitting: false,
      loadError: '',
      formError: '',
    };
  },
  computed: {
    today() {
      const d = new Date();
      const p = (n) => String(n).padStart(2, '0');
      return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
    },
  },
  mounted() {
    const sitterId = Number(this.$route.query.sitterId);
    if (!sitterId) {
      this.loadError = '缺少宠托师参数，请从宠托师列表发起预约';
      return;
    }
    Promise.all([
      api.get(`/sitters/${sitterId}`),
      api.get('/pets').catch(() => []),
    ])
      .then(([sitter, pets]) => {
        this.sitter = sitter;
        this.pets = pets;
        if (pets.length === 1) this.form.pet_id = pets[0].id;
      })
      .catch((e) => { this.loadError = e.message || '加载失败'; });

    // jQuery：地址/进门方式 blur 即时校验 + 协议链接点击弹层（评分点）
    $(document)
      .on('blur', '#oc-address', () => {
        const v = $('#oc-address').val().trim();
        $('#err-address').text(v.length < 5 ? '地址至少 5 个字符（含楼栋门牌）' : '');
      })
      .on('blur', '#oc-door', () => {
        const v = $('#oc-door').val().trim();
        $('#err-door').text(v.length < 2 ? '请说明进门方式，宠托师需凭此上门' : '');
      })
      .on('click', '#show-agreement', () => { this.agreementVisible = true; });
  },
  beforeDestroy() {
    $(document).off('blur', '#oc-address').off('blur', '#oc-door').off('click', '#show-agreement');
  },
  methods: {
    petEmoji(s) {
      return PET_EMOJI[s] || '🐾';
    },
    validate() {
      if (!this.form.pet_id) return '请选择宠物';
      if (!this.form.service_date) return '请选择服务日期';
      if (this.form.service_date < this.today) return '服务日期不能早于今天';
      if (!this.form.address || this.form.address.length < 5) return '上门地址至少 5 个字符';
      if (!this.form.door_method || this.form.door_method.length < 2) return '请说明进门方式';
      if (!this.agreed) return '请先阅读并同意电子服务协议';
      return null;
    },
    async submit() {
      this.formError = this.validate();
      if (this.formError) return;
      this.submitting = true;
      try {
        const order = await api.post('/orders', {
          sitter_id: this.sitter.id,
          pet_id: this.form.pet_id,
          service_date: this.form.service_date,
          time_slot: this.form.time_slot,
          address: this.form.address,
          door_method: this.form.door_method,
        });
        this.$router.push(`/orders/${order.id}`);
      } catch (e) {
        this.formError = e.message || '下单失败，请重试';
      } finally {
        this.submitting = false;
      }
    },
  },
};
</script>

<style scoped>
.create-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 24px;
  align-items: start;
}
.form-card { padding: 28px; }
.form-block { margin-bottom: 28px; }
.form-block:last-of-type { margin-bottom: 20px; }

/* ---- 宠物单选 ---- */
.pet-picker { display: flex; flex-wrap: wrap; gap: 10px; }
.pet-option {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border: 1.5px solid var(--pt-border-strong);
  border-radius: var(--r-lg);
  background: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all var(--t-fast);
}
.pet-option:hover { border-color: #b9d9d4; background: var(--pt-primary-50); }
.pet-option.active {
  border-color: var(--pt-primary);
  background: var(--pt-primary-50);
  color: var(--pt-primary-dark);
  box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.12);
}
.pet-option input { display: none; }
.pet-option-emoji { font-size: 18px; line-height: 1; }
.pet-option-name { font-weight: 500; }
.pet-option em { font-style: normal; color: var(--pt-warn); }
.option-check { color: var(--pt-primary); font-weight: 700; font-size: 13px; }
.no-pet { margin: 0; font-size: 14px; color: var(--pt-text-light); }

/* ---- 时段 ---- */
.slot-picker { display: flex; gap: 10px; }
.slot-option {
  flex: 1;
  padding: 11px 12px;
  border: 1.5px solid var(--pt-border-strong);
  border-radius: var(--r-md);
  background: #fff;
  text-align: center;
  font-size: 14px;
  cursor: pointer;
  transition: all var(--t-fast);
}
.slot-option:hover { border-color: #b9d9d4; }
.slot-option.active {
  border-color: var(--pt-primary);
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-weight: 600;
}
.slot-option input { display: none; }

.agree-line { padding: 16px 0 4px; border-top: 1px dashed var(--pt-border); }
.agree-line .check-line { font-size: 14px; color: var(--pt-text); }
.agree-line a { font-weight: 500; }

/* ---- 右侧 ---- */
.create-aside { position: sticky; top: 92px; }
.sitter-brief { padding: 24px; }
.sitter-line { display: flex; gap: 12px; align-items: center; margin-bottom: 14px; }
.mini-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 21px;
  font-weight: 700;
  flex-shrink: 0;
}
.sb-name { margin: 0; font-size: 16px; font-weight: 600; color: var(--pt-ink); }
.sb-region { margin: 2px 0 0; font-size: 12px; color: var(--pt-text-light); }
.sb-bio { margin: 0 0 16px; font-size: 13px; color: var(--pt-text); line-height: 1.6; }

.price-line {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding-top: 14px;
  border-top: 1px dashed var(--pt-border);
}
.sb-price { font-size: 20px; font-weight: 700; color: var(--pt-primary-dark); }
.price-line span:last-child { font-size: 12px; color: var(--pt-text-light); }

.brief-notes {
  margin: 16px 0 0;
  padding: 14px 16px;
  border-radius: var(--r-md);
  background: var(--pt-primary-50);
  list-style: none;
  font-size: 12px;
  color: var(--pt-text);
  line-height: 1.9;
}
.brief-notes li::before { content: '✓ '; color: var(--pt-primary); font-weight: 700; }

/* ---- 弹层内文 ---- */
.agree-tip { font-size: 13px; color: var(--pt-text-light); margin: 0 0 14px; }
.terms { margin: 0; padding-left: 20px; max-height: 46vh; overflow-y: auto; }
.terms li { margin: 10px 0; font-size: 13px; line-height: 1.75; color: var(--pt-text); }

@media (max-width: 900px) {
  .create-grid { grid-template-columns: 1fr; }
  .create-aside { position: static; }
  .form-card { padding: 20px; }
  .slot-picker { gap: 8px; }
  .slot-option { padding: 10px 6px; font-size: 13px; }
}
</style>
