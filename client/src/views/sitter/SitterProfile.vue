<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">我的接单档案</h1>
          <p class="page-sub">完善的档案会被更多宠主看到：填清区域、经验和报价，接单率更高</p>
        </div>
      </div>

      <div class="profile-grid">
        <div class="card profile-card">
          <div class="alert alert-danger" v-if="loadError">{{ loadError }}</div>
          <div class="alert alert-success" v-if="savedTip">{{ savedTip }}</div>

          <form @submit.prevent="save" novalidate>
            <div class="form-item">
              <label>昵称</label>
              <input type="text" :value="user.nickname" disabled />
              <p class="form-hint">昵称在注册时设定，如需修改请联系管理员</p>
            </div>

            <div class="form-item">
              <label>所在区域（宠主按此搜索到你）</label>
              <input type="text" id="profile-region" v-model.trim="form.region" maxlength="50" placeholder="如：广州市白云区" />
            </div>

            <div class="form-row">
              <div class="form-item">
                <label>基础报价（元/次上门）</label>
                <input type="text" name="price_base" id="profile-price-base" v-model.trim="form.price_base" placeholder="如：35" />
                <p class="form-error" id="err-price-base"></p>
              </div>
              <div class="form-item">
                <label>每公里加价（元）</label>
                <input type="text" name="price_per_km" id="profile-price-km" v-model.trim="form.price_per_km" placeholder="如：5" />
                <p class="form-error" id="err-price-km"></p>
              </div>
            </div>

            <div class="form-item">
              <label>接单经验（年）</label>
              <input type="text" name="experience_years" id="profile-exp" v-model.trim="form.experience_years" placeholder="如：3" />
              <p class="form-error" id="err-exp"></p>
            </div>

            <div class="form-item">
              <label>自我介绍</label>
              <textarea v-model="form.bio" rows="5" maxlength="300" placeholder="养宠经历、擅长照顾的宠物类型、可提供的服务（喂养/遛弯/给药/陪玩）、节假日是否接单…"></textarea>
              <p class="form-hint">{{ form.bio.length }}/300 字</p>
            </div>

            <div class="form-item">
              <label>头像链接（选填）</label>
              <input type="text" v-model.trim="form.avatar" placeholder="http(s)://… 图片 URL" />
            </div>

            <button type="submit" class="btn btn-primary btn-lg" :disabled="saving">
              {{ saving ? '保存中…' : '保存档案' }}
            </button>
          </form>
        </div>

        <aside class="profile-aside">
          <p class="aside-label">宠主眼中的你（实时预览）</p>
          <SitterCard :sitter="previewSitter" @open="() => {}" />
        </aside>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../../api';
import $ from 'jquery';
import { currentUser } from '../../store/auth';
import SitterCard from '../../components/SitterCard.vue';

export default {
  name: 'SitterProfile',
  components: { SitterCard },
  data() {
    return {
      user: currentUser() || {},
      form: { region: '', price_base: '', price_per_km: '', experience_years: '', bio: '', avatar: '' },
      saving: false,
      loadError: '',
      savedTip: '',
    };
  },
  computed: {
    previewSitter() {
      return {
        id: 0,
        nickname: this.user.nickname || '宠托师',
        avatar: this.form.avatar || null,
        region: this.form.region,
        bio: this.form.bio,
        price_base: this.form.price_base === '' ? null : Number(this.form.price_base),
        price_per_km: this.form.price_per_km === '' ? null : Number(this.form.price_per_km),
        experience_years: this.form.experience_years === '' ? null : Number(this.form.experience_years),
        avg_rating: null,
        review_count: 0,
      };
    },
  },
  mounted() {
    this.load();
    // jQuery：三个数字字段 blur 即时校验（评分点）
    $(document)
      .on('blur', '#profile-price-base', () => this.validateNumber('#profile-price-base', '#err-price-base', 0, 9999, '基础报价'))
      .on('blur', '#profile-price-km', () => this.validateNumber('#profile-price-km', '#err-price-km', 0, 999, '每公里加价'))
      .on('blur', '#profile-exp', () => this.validateNumber('#profile-exp', '#err-exp', 0, 50, '接单经验'));
  },
  beforeDestroy() {
    $(document).off('blur', '#profile-price-base').off('blur', '#profile-price-km').off('blur', '#profile-exp');
  },
  methods: {
    async load() {
      // /auth/me 返回含档案字段在内的公开列（见 services/auth.PUBLIC_COLUMNS）
      try {
        const me = await api.get('/auth/me');
        this.fillForm(me);
      } catch (e) {
        this.loadError = e.message || '档案加载失败';
      }
    },
    fillForm(me) {
      this.form = {
        region: me.region || '',
        price_base: me.price_base ?? '',
        price_per_km: me.price_per_km ?? '',
        experience_years: me.experience_years ?? '',
        bio: me.bio || '',
        avatar: me.avatar || '',
      };
    },
    validateNumber(inputSel, errSel, min, max, label) {
      const raw = $(inputSel).val().trim();
      if (raw === '') { $(errSel).text(''); return true; }
      const n = Number(raw);
      const ok = raw !== '' && !Number.isNaN(n) && n >= min && n <= max;
      $(errSel).text(ok ? '' : `${label}需为 ${min}-${max} 的数字`);
      return ok;
    },
    async save() {
      const okAll =
        this.validateNumber('#profile-price-base', '#err-price-base', 0, 9999, '基础报价') &
        this.validateNumber('#profile-price-km', '#err-price-km', 0, 999, '每公里加价') &
        this.validateNumber('#profile-exp', '#err-exp', 0, 50, '接单经验');
      if (!okAll) return;

      this.saving = true;
      this.savedTip = '';
      try {
        await api.put('/sitters/profile', this.form);
        this.savedTip = '档案已保存，立即对宠主可见';
      } catch (e) {
        this.loadError = e.message || '保存失败，请重试';
      } finally {
        this.saving = false;
      }
    },
  },
};
</script>

<style scoped>
.profile-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 24px;
  align-items: start;
}
.profile-card { padding: 28px; }
.aside-label {
  margin: 0 0 12px;
  color: var(--pt-text-light);
  font-size: 13px;
  font-weight: 500;
}
.profile-aside { position: sticky; top: 92px; }

.form-hint { margin: 6px 0 0; color: var(--pt-text-light); font-size: 12px; }

/* 预览卡不参与 hover 上浮 */
.profile-aside :deep(.card--hover) { cursor: default; }
.profile-aside :deep(.card--hover:hover) { transform: none; box-shadow: var(--sh-card); }

@media (max-width: 900px) {
  .profile-grid { grid-template-columns: 1fr; }
  .profile-aside { position: static; }
  .profile-card { padding: 20px; }
}
</style>
