/* =========================================================
   视图：关于宠信
   ========================================================= */
var AboutView = {
  data: function () {
    return {
      team: [
        { icon: 'user', name: '调度中心', text: '26 名专职调度，负责路线排布、在途跟进与突发处理，7×24 轮班。' },
        { icon: 'heart', name: '喂养师', text: '持宠物护理与急救培训证书，入职前完成 40 小时实操考核。' },
        { icon: 'truck', name: '专车司机', text: '五年以上驾龄、无重大事故记录，随车配备航空箱、水碗与应急药品。' }
      ]
    };
  },
  computed: {
    icons: function () { return ICONS; }
  },
  template: `
  <div>
    <pt-page-head title="关于宠信 PetTrust"
      sub="一家把「托付」当成合同来做的宠物服务公司。2018 年在广州成立，做的是宠物托运与寄养里最容易被省略掉的那部分细节。"
      :crumb="[{label:'首页', to:'/'}, {label:'关于宠信'}]"></pt-page-head>

    <section class="section">
      <div class="container about-grid">
        <div class="about-copy" v-reveal>
          <h2>先把话说清楚<br>再把宠物接走</h2>
          <p>宠信最早只做一件事：把宠物从 A 城送到 B 城。做着做着发现，主人真正担心的不是价格，而是「它现在怎么样」——于是我们把每一个环节都做成了可查的记录：接宠前的体检照片、在途的位置与喂水时间、寄养家庭每日的吃喝拉撒、送达时的健康复核。</p>
          <p>到今天，宠信覆盖 46 座城市，328 家通过面审与家访的寄养家庭，累计完成 12.8 万次托付。我们没有把宠物当货物，也没有把自己当中介——每一单都有明确的负责人、明确的赔付条款和明确的交接标准。</p>
          <div class="tagline">言而有信，宠有所托。<br>能写进协议的承诺，我们才敢说出口。</div>
        </div>
        <div v-reveal>
          <img src="https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/H63jbhCvGoqQsUxZ4blcecWbnkf"
               alt="寄养家庭主人与狗狗在客厅" loading="lazy">
        </div>
      </div>

      <div class="container">
        <div class="value-grid">
          <div class="value" v-reveal><b>一宠一档</b><p>疫苗、驱虫、体检、既往病史、性格标签全部归档，跨门店、跨医院可查，接宠前先看病历再动手。</p></div>
          <div class="value" v-reveal><b>全链路留痕</b><p>接宠、在途、寄养、送达四个节点的照片与时间戳自动归档，出问题时可倒查每一分钟。</p></div>
          <div class="value" v-reveal><b>先行赔付</b><p>运输与寄养期间发生意外，平台先赔后追责，48 小时内启动理赔流程，不让主人自己去找人。</p></div>
        </div>
      </div>
    </section>

    <section class="section section--soft section--tight">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>团队与资质</h2>
          <p>调度、喂养师、司机三条线各自持证，不是临时拼凑的人手。</p>
        </div>
        <div class="svc-grid">
          <div class="svc-card" v-for="(t, i) in team" :key="i" v-reveal>
            <span class="svc-ico" v-html="icons[t.icon]"></span>
            <div class="svc-body"><h3>{{ t.name }}</h3><p>{{ t.text }}</p></div>
          </div>
        </div>
      </div>
    </section>

    <section class="cta-band">
      <div class="container cta-inner">
        <div class="cta-text">
          <span class="cta-ico">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 10.5 12 4l8 6.5V19a1 1 0 0 1-1 1h-4v-5H9v5H5a1 1 0 0 1-1-1z"/></svg>
          </span>
          <div>
            <h2>想实地看一次再决定？</h2>
            <p>广州、深圳、东莞的寄养家庭支持预约上门参观，客服会陪同讲解。</p>
          </div>
        </div>
        <router-link class="btn btn--ghost" to="/order">预约参观</router-link>
      </div>
    </section>
  </div>`
};
