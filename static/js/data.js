/* =========================================================
   静态数据：图标、服务项目、城市里程、状态映射、演示订单
   ========================================================= */
var ICONS = {
  van: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 16V7a1 1 0 0 1 1-1h9l4 4h3a1 1 0 0 1 1 1v5"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/><path d="M9.5 16.5h5.5"/></svg>',
  home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10.5 12 4l8 6.5V19a1 1 0 0 1-1 1h-4v-5H9v5H5a1 1 0 0 1-1-1z"/></svg>',
  bowl: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 12h17l-1.7 6.2a2 2 0 0 1-1.9 1.5H7.1a2 2 0 0 1-1.9-1.5z"/><path d="M8 8.5c0-1.3.9-1.7.9-3M12 8.5c0-1.3.9-1.7.9-3M16 8.5c0-1.3.9-1.7.9-3"/></svg>',
  heart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7-4.3-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 4.7-7 9-7 9z"/></svg>',
  pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5.5c0 4.3-2.9 7.6-7 9.5-4.1-1.9-7-5.2-7-9.5V6z"/><path d="m9.2 12 2.1 2.1 3.6-3.9"/></svg>',
  user: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="8" r="3.4"/><path d="M5 20c0-3.6 3.1-6 7-6s7 2.4 7 6"/></svg>',
  phone: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6 6l1.5-2 4 1.5v3c0 1.1-.9 2-2 2A16.5 16.5 0 0 1 4.5 5.5c0-1.1.9-2 2-2z"/></svg>',
  paw: '<svg viewBox="0 0 24 24" fill="currentColor"><ellipse cx="7" cy="9" rx="2.1" ry="2.6"/><ellipse cx="12" cy="6.6" rx="2.1" ry="2.7"/><ellipse cx="17" cy="9" rx="2.1" ry="2.6"/><ellipse cx="19.4" cy="13.4" rx="2" ry="2.2"/><path d="M12 10.6c2.7 0 5 2.2 5 4.9 0 2-1.6 3.5-3.6 3.5-.9 0-1.3-.3-1.4-.3s-.5.3-1.4.3c-2 0-3.6-1.5-3.6-3.5 0-2.7 2.3-4.9 5-4.9z"/></svg>',
  truck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M3 16V7a1 1 0 0 1 1-1h9l4 4h3a1 1 0 0 1 1 1v5"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/><path d="M9.5 16.5h5.5"/></svg>'
};

var SERVICES = [
  {key:'ride', name:'宠物专车托运', en:'PET RIDE', icon:'van', price:'168 元起 + 里程',
   short:'全程空调商务专车，一宠一隔间，专人跟车，GPS 全程可视，中途每两小时喂水查看。',
   desc:'不做混装、不转手给货运。每辆车只装同一批次的宠物，配有固定隔间、饮水器与应急药箱；调度每两小时反馈一次状态，夜间改为文字记录，不打扰宠物休息。',
   points:['全程空调 24℃，车内温湿度实时记录','一宠一隔间，犬猫分层不混放','两小时一次状态反馈，照片或视频','随车药箱与急救培训司机']},
  {key:'foster', name:'家庭式寄养', en:'HOME FOSTER', icon:'home', price:'78 元/天起',
   short:'只接面审与家访通过的寄养家庭，一屋一宠，每日照片视频日报，猫犬分开安置。',
   desc:'寄养不是把宠物塞进笼子。所有寄养家庭必须通过居住证明核验、养宠经历面谈与两次家访，独立房间、门窗防护、消毒记录缺一不可，通过后仍按季度复核。',
   points:['一屋只接一只，避免打架与应激','每日两次日报：吃饭、排泄、精神状态','猫单独房间，避免与犬只接触','支持预约上门参观，先看环境再下单']},
  {key:'feed', name:'上门喂养', en:'HOME VISIT', icon:'bowl', price:'58 元/次起',
   short:'喂养师持证上门，喂食换水、铲屎清洁、陪玩遛弯，全程录像上传，猫咪不必换环境。',
   desc:'绝大多数猫不适合频繁换环境。上门喂养让宠物留在自己家里，喂养师按约定时间上门，完成喂食、换水、铲屎、通风与陪玩，并回传照片与视频。',
   points:['持宠物护理与急救培训证书上岗','每次服务全程录像，结束后上传','可加购浇花、收快递、开关灯','连续多天服务享受单价折扣']},
  {key:'health', name:'宠物健康档案', en:'HEALTH PROFILE', icon:'heart', price:'免费建档',
   short:'疫苗、驱虫、体检、既往病史统一托管，跨门店跨医院可查，接宠前先看病历。',
   desc:'每次托付前后都会更新档案：疫苗批次、驱虫时间、体重曲线、过敏与用药记录。档案跟着宠物走，换城市、换医院、换服务人员都能直接调阅。',
   points:['托付前后自动生成健康快照','过敏原与用药禁忌标红提示','支持导出 PDF 交给宠物医院','档案仅主人与授权服务人员可见']},
  {key:'escort', name:'门到门接送', en:'DOOR TO DOOR', icon:'pin', price:'168 元起',
   short:'医院、美容、机场、车站门到门接送，固定司机与固定路线，接送全程可追踪。',
   desc:'不放心让宠物单独上路时的折中方案。固定司机熟悉小区与医院动线，接送前后各拍一次状态照片，途中不接其他单，送到后当面交给对接人。',
   points:['固定司机，不临时换人','接送前后各一次状态留影','可代排队挂号、代取报告','支持半小时内加急派车']},
  {key:'trust', name:'托付保障', en:'TRUST PLAN', icon:'shield', price:'按单计费',
   short:'平台先行赔付、全程保险、协议留痕，出险 48 小时内启动理赔，责任可追溯。',
   desc:'托运与寄养最大的风险是出事后没人认。宠信把责任写进协议：节点留痕、责任到人、先行赔付，再向责任方追偿，不让主人自己去扯皮。',
   points:['订单确认即生成电子托付协议','意外医疗与走失均在保障范围内','平台先行赔付，48 小时启动理赔','争议可申请平台仲裁与第三方复核']}
];

var CITIES = {广州:0,佛山:28,东莞:68,深圳:135,珠海:155,中山:88,惠州:145,汕头:390,厦门:640,南昌:780,长沙:690,武汉:980,杭州:1330,上海:1440,成都:1850,西安:1980,北京:2120};
var CITY_LIST = Object.keys(CITIES);
var WEIGHT_FACTOR = [1,1.15,1.32,1.55];
var WEIGHT_LABEL = ['5 公斤以内','5 - 15 公斤','15 - 30 公斤','30 公斤以上'];

var STATUS_CLASS = {'已预约':'booked','已接宠':'picked','运输中':'moving','寄养中':'foster','已送达':'arrived','已完成':'done'};
var STATUS_ORDER = ['已预约','已接宠','运输中','已送达','已完成'];
var TIMELINE = [
  {key:'已预约', title:'预约受理', note:'客服已确认信息，等待接宠'},
  {key:'已接宠', title:'上门接宠', note:'完成健康检查与协议签署'},
  {key:'运输中', title:'在途 / 在舍', note:'每两小时反馈状态'},
  {key:'已送达', title:'送宠到家', note:'当面交接并复核健康'},
  {key:'已完成', title:'订单完成', note:'健康快照已归档'}
];

/* 后端不可用时的演示数据（结构与接口返回一致） */
var DEMO_RECORDS = [
  {id:'PT2612170112', pet:'金毛', weight:28, from:'广州·天河', to:'长沙·岳麓', service:'宠物专车托运', date:'2026-12-17', status:'运输中', price:868},
  {id:'PT2612170109', pet:'布偶猫', weight:5, from:'深圳·南山', to:'上海·浦东', service:'宠物专车托运', date:'2026-12-17', status:'已接宠', price:1820},
  {id:'PT2612160098', pet:'柯基', weight:12, from:'东莞·南城', to:'东莞·南城', service:'家庭寄养', date:'2026-12-16', status:'寄养中', price:324},
  {id:'PT2612160093', pet:'英短', weight:4, from:'广州·海珠', to:'广州·海珠', service:'上门喂养', date:'2026-12-16', status:'已完成', price:136},
  {id:'PT2612150088', pet:'边牧', weight:19, from:'佛山·禅城', to:'武汉·江汉', service:'宠物专车托运', date:'2026-12-15', status:'已送达', price:1240},
  {id:'PT2612150081', pet:'泰迪', weight:6, from:'广州·越秀', to:'深圳·福田', service:'门到门接送', date:'2026-12-15', status:'已完成', price:168},
  {id:'PT2612140076', pet:'布偶猫', weight:5, from:'珠海·香洲', to:'珠海·香洲', service:'家庭寄养', date:'2026-12-14', status:'已完成', price:648},
  {id:'PT2612140069', pet:'拉布拉多', weight:31, from:'中山·石岐', to:'厦门·思明', service:'宠物专车托运', date:'2026-12-14', status:'已送达', price:1140},
  {id:'PT2612130061', pet:'美短', weight:4, from:'广州·番禺', to:'广州·番禺', service:'健康档案', date:'2026-12-13', status:'已完成', price:0},
  {id:'PT2612120055', pet:'柴犬', weight:11, from:'惠州·惠城', to:'南昌·西湖', service:'宠物专车托运', date:'2026-12-12', status:'已完成', price:1024},
  {id:'PT2612120048', pet:'金渐层', weight:5, from:'深圳·宝安', to:'深圳·宝安', service:'上门喂养', date:'2026-12-12', status:'已完成', price:194},
  {id:'PT2612110042', pet:'萨摩耶', weight:25, from:'广州·白云', to:'杭州·西湖', service:'宠物专车托运', date:'2026-12-11', status:'已完成', price:1710}
];

/* 演示数据只写了中文服务名，这里按 SERVICES 反查补上 serviceKey，
   保证「筛选服务类型 / 寄养单计数」这两处逻辑与接口数据完全一致 */
DEMO_RECORDS.forEach(function (r) {
  for (var i = 0; i < SERVICES.length; i++) {
    if (SERVICES[i].name === r.service) { r.serviceKey = SERVICES[i].key; break; }
  }
});

/* 首页轮播 */
var SLIDES = [
  {img:'/static/img/pets/slide-1.jpg',
   tag:'宠物专车 · 全程空调', title:'给毛孩子一段|安心的旅程',
   text:'全程空调商务专车、专人跟车照看、GPS 全程可视，中途每两小时停车喂水查看。每一趟托付，都有照片和视频回执。',
   actions:[{label:'立即预约', to:'/order', primary:true}, {label:'查询参考价', to:'/price'}]},
  {img:'/static/img/pets/slide-2.jpg',
   tag:'家庭寄养 · 一屋一宠', title:'出差、旅行|它也有人陪',
   text:'320+ 家经过面审与家访的认证寄养家庭，一屋只接一只宠物。每天两次照片视频日报，吃喝拉撒全部留痕。',
   actions:[{label:'了解寄养', to:'/services/foster', primary:true}, {label:'预约看家', to:'/order'}]},
  {img:'/static/img/pets/slide-3.jpg',
   tag:'上门喂养 · 持证喂养师', title:'猫留在家里|我们上门照顾',
   text:'喂养师持证上门：喂食换水、铲屎清洁、陪玩遛弯，全程录像上传。猫咪不必换环境，减少应激。',
   actions:[{label:'上门服务', to:'/services/feed', primary:true}, {label:'咨询客服', to:'/contact'}]}
];

/* 首页评价 */
var REVIEWS = [
  {avatar:'李', who:'李女士 · 广州天河', meta:'金毛「豆豆」· 专车托运',
   text:'从广州到长沙，路上每两个小时就发一次视频，狗子到的时候还在车上睡着。中途喂水、清理都有记录，比自己开车带它还稳。'},
  {avatar:'陈', who:'陈先生 · 深圳南山', meta:'英短「咪咪」· 家庭寄养 7 天',
   text:'第一次把猫寄养出去，最怕它应激。寄养家庭单独给了房间，每天两次照片，连猫砂结团情况都拍了。回来体重还涨了。'},
  {avatar:'周', who:'周女士 · 东莞南城', meta:'布偶「团子」· 上门喂养 6 次',
   text:'临时出差三天，下单当天就安排了上门。喂养师把猫砂盆刷了、地也拖了，回来家里没有味道，猫也没闹情绪。'}
];

/* 服务流程 */
var FLOW = [
  {title:'在线预约', note:'填写宠物信息与行程，两小时内客服电话确认。'},
  {title:'需求核实', note:'核对疫苗、体重、性格与既往病史，出具方案与报价。'},
  {title:'上门接宠', note:'接宠前当面检查精神状态，签署托付协议并封箱。'},
  {title:'在途 / 在舍', note:'专车每两小时反馈，寄养每日两次日报，随时可看。'},
  {title:'送宠到家', note:'当面交接、健康复核，行程结束自动归档到宠物档案。'}
];
