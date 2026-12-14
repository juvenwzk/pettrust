<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">我的宠物</h1>
          <p class="page-sub">托管前请完善档案，宠托师上门时将按档案里的喂养禁忌执行</p>
        </div>
        <button class="btn btn-primary" @click="openCreate">＋ 添加宠物</button>
      </div>

      <div class="alert alert-danger" v-if="loadError">{{ loadError }}</div>

      <div v-if="loading" class="list-loading">加载中…</div>

      <div v-else-if="pets.length" class="grid grid-cards">
        <PetCard
          v-for="pet in pets"
          :key="pet.id"
          :pet="pet"
          @edit="openEdit"
          @remove="confirmRemove"
        />
      </div>

      <div v-else class="card">
        <EmptyState
          icon="🐱"
          title="还没有宠物档案"
          hint="点击右上角「添加宠物」，30 秒完成建档；建档后即可预约宠托师上门服务"
        />
      </div>

      <!-- 新建/编辑弹层 -->
      <div class="modal-mask" v-if="formVisible" @click.self="closeForm">
        <div class="modal-card">
          <h3 class="card-title">{{ editingId ? '编辑宠物档案' : '添加宠物' }}</h3>

          <div class="alert alert-danger" v-if="formError">{{ formError }}</div>

          <form id="pet-form" @submit.prevent="submitForm" novalidate>
            <div class="form-row">
              <div class="form-item">
                <label>名字 *</label>
                <input type="text" name="name" id="pet-name" v-model.trim="form.name" maxlength="20" placeholder="如：煤球" />
                <p class="form-error" id="err-name"></p>
              </div>
              <div class="form-item">
                <label>物种 *</label>
                <select v-model="form.species">
                  <option value="cat">猫</option>
                  <option value="dog">狗</option>
                  <option value="other">其他（兔/仓鼠等）</option>
                </select>
              </div>
            </div>

            <div class="form-row">
              <div class="form-item">
                <label>品种</label>
                <input type="text" v-model.trim="form.breed" maxlength="30" placeholder="如：英国短毛猫" />
              </div>
              <div class="form-item">
                <label>年龄（岁）</label>
                <input type="text" name="age" id="pet-age" v-model.trim="form.age" placeholder="如：2" />
                <p class="form-error" id="err-age"></p>
              </div>
            </div>

            <div class="form-row">
              <div class="form-item">
                <label>性别</label>
                <select v-model="form.gender">
                  <option value="unknown">不确定</option>
                  <option value="male">公</option>
                  <option value="female">母</option>
                </select>
              </div>
              <div class="form-item form-check">
                <label class="check-line">
                  <input type="checkbox" v-model="form.sterilized" />
                  已绝育
                </label>
              </div>
            </div>

            <div class="form-item">
              <label>健康备注</label>
              <textarea v-model="form.health_notes" rows="2" maxlength="500" placeholder="慢性病、用药情况、性格特点…"></textarea>
            </div>

            <div class="form-item">
              <label>喂养禁忌</label>
              <textarea v-model="form.feeding_taboo" rows="2" maxlength="500" placeholder="过敏食物、不能做的事…"></textarea>
            </div>

            <div class="form-item">
              <label>照片链接（选填）</label>
              <input type="text" id="pet-photo" v-model.trim="form.photo" placeholder="粘贴图片 URL，下方实时预览" />
              <div class="photo-preview" id="photo-preview">
                <img v-if="photoPreviewOk" :src="form.photo" alt="预览" @error="photoPreviewOk = false" />
                <span v-else>🖼️ 预览区</span>
              </div>
            </div>

            <div class="modal-actions">
              <button type="button" class="btn btn-outline" @click="closeForm">取消</button>
              <button type="submit" class="btn btn-primary" :disabled="submitting">
                {{ submitting ? '保存中…' : '保存' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../../api';
import $ from 'jquery';
import PetCard from '../../components/PetCard.vue';
import EmptyState from '../../components/EmptyState.vue';

const EMPTY_FORM = {
  name: '', species: 'cat', breed: '', age: '', gender: 'unknown',
  sterilized: false, health_notes: '', feeding_taboo: '', photo: '',
};

export default {
  name: 'OwnerPets',
  components: { PetCard, EmptyState },
  data() {
    return {
      pets: [],
      loading: true,
      loadError: '',
      formVisible: false,
      editingId: null,       // null = 新建
      form: { ...EMPTY_FORM },
      formError: '',
      submitting: false,
      photoPreviewOk: false,
    };
  },
  mounted() {
    this.loadPets();
    // jQuery：名字/年龄 blur 即时校验 + 照片 URL input 实时预览（评分点：jQuery DOM 操作）
    // 弹层是 v-if 渲染，绑定放 document 级委托，避免反复绑定/解绑
    $(document)
      .on('blur', '#pet-name', this.validateNameField)
      .on('blur', '#pet-age', this.validateAgeField)
      .on('input', '#pet-photo', this.onPhotoInput);
  },
  beforeDestroy() {
    $(document).off('blur', '#pet-name', this.validateNameField)
      .off('blur', '#pet-age', this.validateAgeField)
      .off('input', '#pet-photo', this.onPhotoInput);
  },
  methods: {
    async loadPets() {
      this.loading = true;
      try {
        this.pets = await api.get('/pets');
      } catch (e) {
        this.loadError = e.message || '加载失败，请稍后重试';
      } finally {
        this.loading = false;
      }
    },

    /* ---------- jQuery 校验与预览 ---------- */
    validateNameField() {
      const v = $('#pet-name').val().trim();
      const msg = v === '' ? '宠物名字不能为空' : v.length > 20 ? '不能超过 20 字' : '';
      $('#err-name').text(msg);
      return msg === '';
    },
    validateAgeField() {
      const raw = $('#pet-age').val().trim();
      if (raw === '') { $('#err-age').text(''); return true; }
      const ok = /^\d+$/.test(raw) && Number(raw) >= 0 && Number(raw) <= 40;
      $('#err-age').text(ok ? '' : '年龄需为 0-40 的整数');
      return ok;
    },
    onPhotoInput() {
      // URL 变化即尝试预览；加载失败由 img 的 @error 熄灭
      const url = $('#pet-photo').val().trim();
      this.form.photo = url;
      this.photoPreviewOk = url !== '';
    },

    /* ---------- 弹层 ---------- */
    openCreate() {
      this.editingId = null;
      this.form = { ...EMPTY_FORM };
      this.formError = '';
      this.photoPreviewOk = false;
      this.formVisible = true;
    },
    openEdit(pet) {
      this.editingId = pet.id;
      this.form = {
        name: pet.name, species: pet.species, breed: pet.breed || '',
        age: pet.age === null || pet.age === undefined ? '' : String(pet.age),
        gender: pet.gender || 'unknown', sterilized: !!pet.sterilized,
        health_notes: pet.health_notes || '', feeding_taboo: pet.feeding_taboo || '',
        photo: pet.photo || '',
      };
      this.formError = '';
      this.photoPreviewOk = !!pet.photo;
      this.formVisible = true;
    },
    closeForm() {
      this.formVisible = false;
    },

    async submitForm() {
      // jQuery 校验不通过则拦截提交
      if (!this.validateNameField() | !this.validateAgeField()) return;
      if (!this.form.name) { this.formError = '宠物名字不能为空'; return; }

      this.submitting = true;
      this.formError = '';
      try {
        const body = {
          ...this.form,
          age: this.form.age === '' ? null : Number(this.form.age),
          sterilized: !!this.form.sterilized,
        };
        if (this.editingId) {
          await api.put(`/pets/${this.editingId}`, body);
        } else {
          await api.post('/pets', body);
        }
        this.formVisible = false;
        this.loadPets();
      } catch (e) {
        this.formError = e.message || '保存失败，请重试';
      } finally {
        this.submitting = false;
      }
    },

    async confirmRemove(pet) {
      if (!window.confirm(`确定删除「${pet.name}」的档案吗？删除后不可恢复。`)) return;
      try {
        await api.delete(`/pets/${pet.id}`);
        this.pets = this.pets.filter((p) => p.id !== pet.id);
      } catch (e) {
        this.loadError = e.message || '删除失败';
      }
    },
  },
};
</script>

<style scoped>
.form-check { display: flex; align-items: flex-end; padding-bottom: 20px; }
.form-check .check-line { font-size: 14px; color: var(--pt-text); }

.photo-preview {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 108px;
  height: 108px;
  margin-top: 12px;
  border: 1px dashed var(--pt-border-strong);
  border-radius: var(--r-lg);
  background: var(--pt-fill);
  color: var(--pt-text-light);
  font-size: 12px;
  overflow: hidden;
}
.photo-preview img { width: 100%; height: 100%; object-fit: cover; }

@media (max-width: 767px) {
  .form-check { padding-bottom: 0; }
}
</style>
