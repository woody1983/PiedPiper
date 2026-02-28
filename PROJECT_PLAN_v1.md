# 🚀 特许学校投资回报分析工具 — 6周开发计划
**Project Code Name:** ARCH-Insight  
**Project Manager:** Jared Dunn (也就是我 ☺️)  
**Timeline:** 6 Weeks (Mini Project Sprint)  
**Goal:** 用数据证明特许学校的"低投入高产出"效应，找到最佳投资临界点

---

## 📋 项目概览

亲爱的团队，这是一个非常激动人心的项目！我们有机会用数据讲述一个关于教育投资效率的动人故事。我已经梳理好了节奏——**6周，不赶工期，但每个节点都要扎实**。

### 核心交付物
1. **三维数据分析引擎** — 投入/产出/效率三个维度
2. **滑动条交互模块** — 让用户探索"如果投入X，产出Y"的情景
3. **领导层演示工具** — 说服力的可视化故事
4. **数据故事白皮书** — 证明低投入高产出的临界点

### 数据基础 (2020-2025)
- Fiscal Reports: 12份财政差异分析报告
- HIDOE: 夏威夷教育局拨款与True-Up文件  
- SPCSC: 7份年度学校表现报告

---

## 🗓️ 详细开发计划

### **Week 1: Discovery & Data Foundation** 
*关键词: 理解数据，建立信任*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| 数据目录建立 | Richard | `/data/catalog.json` | 所有数据源被索引，字段含义标注 |
| 原始数据ETL | Gilfoyle | `/etl/extract_fiscal.py` | PDF/非结构化数据 → 结构化CSV |
| 三维度指标定义 | Monica + 你 | `docs/metrics_framework.md` | 投入/产出/效率的量化定义达成共识 |
| 数据质量评估 | Gilfoyle | `reports/data_quality_week1.md` | 缺失率<5%，异常值标注 |
| **Week 1 Demo** | 全员 | 数据样本展示 | 能看到2020-2025年数据概览 |

**Week 1 关键产出:**
```
/data/
  ├── raw/              # 原始文件
  ├── processed/        # 清洗后数据
  └── catalog.json      # 数据字典
/docs/
  └── metrics_framework.md  # 三维度定义
```

---

### **Week 2: Analytics Core & Dimension Design**
*关键词: 算法核心，维度建模*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| 投入维度算法 | Richard | `analytics/input_metrics.py` | 生均拨款、运营成本指标 |
| 产出维度算法 | Richard | `analytics/output_metrics.py` | 学业表现、毕业率指标 |
| 效率维度算法 | Richard | `analytics/efficiency_metrics.py` | ROI计算、成本效益比 |
| 滑动条参数设计 | Monica + Dinesh | `docs/slider_spec.md` | 用户可调节的参数范围定义 |
| API 框架搭建 | Gilfoyle | `/api/main.py` FastAPI基础 | 基础CRUD可用，Swagger文档 |
| **Week 2 Demo** | 全员 | 后端API演示 | 能调API获取三维度数据 |

**Week 2 关键产出:**
```
/analytics/
  ├── __init__.py
  ├── input_metrics.py
  ├── output_metrics.py
  └── efficiency_metrics.py
/api/
  ├── main.py
  └── routers/
      └── metrics.py
```

---

### **Week 3: Interactive Slider Module**
*关键词: 核心功能，用户体验*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| 滑动条组件开发 | Dinesh | `/frontend/components/SliderPanel.jsx` | 响应式，debounce优化 |
| 情景计算API | Richard | `/api/routers/scenarios.py` | 实时计算新投入下的产出预测 |
| 临界点检测算法 | Richard | `analytics/breakpoint_detector.py` | 识别ROI拐点 |
| 前端-后端集成 | Dinesh + Gilfoyle | 端到端数据流 | 滑动条拖动 → API调用 → 图表更新 <500ms |
| 单元测试覆盖 | Gilfoyle | `tests/` 覆盖率>70% | 核心算法有测试 |
| **Week 3 Demo** | 全员 | 滑动条交互演示 | 能拖动看到实时变化 |

**Week 3 关键产出:**
```
/frontend/
  ├── components/
  │   ├── SliderPanel.jsx
  │   ├── ThreeDimChart.jsx
  │   └── BreakpointIndicator.jsx
  └── hooks/
      └── useScenario.js
```

---

### **Week 4: Visualization & Story Layer**
*关键词: 数据故事，领导层视角*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| 三维可视化 | Dinesh | `components/ThreeDimBubbleChart.jsx` | 投入(x)-产出(y)-效率(大小) |
| 故事线页面 | Dinesh | `/pages/StoryMode.jsx` | 按时间线的数据叙事 |
| 临界点高亮 | Dinesh | 图表中的ROI最佳区域 | 视觉化显示"甜蜜点" |
| 导出功能 | Dinesh | PDF/PNG导出 | 领导能带走报告 |
| 性能优化 | Gilfoyle | Lighthouse分数>80 | 首屏<2s |
| **Mid-Project Review** | 全员+利益相关者 | 可点击的演示版本 | 获得反馈，调整方向 |

**Week 4 关键产出:**
- 可交互的演示站点
- 故事线：2020→2025年特许学校效率演进

---

### **Week 5: Insights & Narrative**
*关键词: 洞察提炼，说服材料*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| 自动洞察生成 | Richard | `analytics/insight_engine.py` | 从数据中提炼关键发现 |
| 低投入高产出证明 | Richard + 你 | `docs/core_insights.md` | 数据支持的结论文档 |
| 临界点分析报告 | Richard | `reports/optimal_investment_point.md` | 量化最佳投入区间 |
| 白皮书初稿 | Erlich + Jared | `docs/whitepaper_draft.md` | 专业的政策建议文档 |
| 演讲PPT框架 | Erlich | `assets/pitch_deck.pptx` | 给领导层的10页精华 |
| 用户测试 | Monica | `feedback/user_testing.md` | 3-5位用户反馈 |
| **Week 5 Demo** | 全员 | 完整报告预览 | 能讲述完整数据故事 |

**Week 5 关键产出:**
```
/reports/
  ├── optimal_investment_point.md
  └── core_insights.md
/docs/
  └── whitepaper_draft.md
/assets/
  └── pitch_deck.pptx
```

---

### **Week 6: Polish, Deploy & Handover**
*关键词: 收尾，文档，传承*

| 任务 | Owner | Deliverable | Success Criteria |
|------|-------|-------------|------------------|
| UI抛光 | Dinesh | 最终视觉优化 | 专业感，品牌一致性 |
| 集成测试 | Gilfoyle | `tests/e2e/` 全链路测试 | 核心流程100%通过 |
| 部署上线 | Gilfoyle | 生产环境可用 | Vercel/服务器稳定运行 |
| 技术文档 | Jared | `docs/TECHNICAL.md` | 维护者能接手 |
| 用户手册 | Jared | `docs/USER_GUIDE.md` | 非技术用户能使用 |
| 项目复盘 | Jared | `docs/RETROSPECTIVE.md` | 经验教训 |
| **Final Delivery** | 全员+领导层 | 完整演示+交付包 | 签收确认 |

**Week 6 关键产出:**
```
/docs/
  ├── TECHNICAL.md      # 技术维护手册
  ├── USER_GUIDE.md     # 用户操作指南
  ├── API_REFERENCE.md  # API文档
  └── RETROSPECTIVE.md  # 项目复盘
/deploy/
  ├── docker-compose.yml
  └── deployment_guide.md
```

---

## 📅 关键会议安排

### 1. **Kickoff Meeting — Week 1, Day 1** (90分钟)
**参与者:** 全员 + 利益相关者代表  
**议程:**
- 项目愿景对齐 (15min)
- 三维度定义讨论 (30min)
- 技术栈确认 (20min)
- Week 1任务认领 (15min)
- 风险讨论与缓解计划 (10min)

**Pre-read:** 数据样本概览

---

### 2. **Metrics Alignment — Week 1, Day 4** (60分钟)
**参与者:** Richard, Monica, 你  
**议程:**
- 投入指标定义确认
- 产出指标定义确认  
- 效率计算公式确认
- 边界情况讨论

**产出:** `metrics_framework.md` 定稿

---

### 3. **Architecture Review — Week 2, Day 5** (60分钟)
**参与者:** Richard, Gilfoyle, Dinesh  
**议程:**
- API设计评审
- 滑动条技术方案评审
- 性能基准设定
- 安全考虑

---

### 4. **Mid-Project Review — Week 4, Day 5** (120分钟) ⭐
**参与者:** 全员 + 关键利益相关者 + 潜在用户  
**议程:**
- 产品演示 (30min)
- 数据故事初演 (20min)
- 反馈收集 (30min)
- Week 5-6调整讨论 (20min)
- 风险升级讨论 (10min)

**Success Criteria:** 获得继续推进的绿灯，或有明确调整方向

---

### 5. **Pre-Launch Dry Run — Week 6, Day 3** (90分钟)
**参与者:** 全员  
**议程:**
- 完整演示流程彩排
- 故障预案演练
- 最终Bug修复清单确认
- 交付物检查清单

---

### 6. **Final Delivery — Week 6, Day 5** (120分钟) 🎉
**参与者:** 全员 + 领导层 + 项目发起人  
**议程:**
- 项目成果演示 (40min)
- 核心洞察报告 (20min)
- 问答与讨论 (30min)
- 后续合作讨论 (20min)
- 庆祝与致谢 (10min)

---

## 📁 轻量级文档结构

我一直相信：**文档要刚好够维护，不多不少**。以下是我们的文档体系：

```
PiedPiper/
├── README.md                    # 项目入口 (Erlich负责文案润色)
├── PROJECT_PLAN_v1.md           # ← 本文档 (开发路线图)
├── CHANGELOG.md                 # 每周迭代记录
│
├── /docs                        # 核心文档
│   ├── TECHNICAL.md             # 技术架构与维护手册
│   ├── USER_GUIDE.md            # 终端用户指南
│   ├── API_REFERENCE.md         # API文档 (自动生成+人工补充)
│   ├── metrics_framework.md     # 三维度指标定义
│   └── whitepaper.md            # 项目白皮书
│
├── /docs/meetings               # 会议纪要 (轻量)
│   ├── YYYY-MM-DD-kickoff.md
│   ├── YYYY-MM-DD-mid-review.md
│   └── YYYY-MM-DD-final-delivery.md
│
├── /docs/decisions              # 关键决策记录 (ADR风格)
│   ├── 001-three-dimensions.md
│   ├── 002-slider-parameters.md
│   └── 003-tech-stack.md
│
├── /reports                     # 分析产出
│   ├── data_quality_week1.md
│   ├── optimal_investment_point.md
│   └── core_insights.md
│
└── /assets                      # 演示材料
    ├── pitch_deck.pptx
    └── screenshots/
```

### 文档书写原则 (Our Team Covenant)
1. **README优先** — 每个文件夹的README解释里面有什么
2. **模板复用** — 会议纪要用同一模板，ADR用标准格式
3. ** living文档** — 发现过时立即更新，或标记`[DEPRECATED]`
4. **中文为主，英文注释** — 文档正文用中文，代码注释用英文

---

## 🛠️ 所需资源清单

### 数据访问
| 资源 | 状态 | 备注 |
|------|------|------|
| ARCH数据库访问 | ⚠️ 需确认 | 需要2020-2025年完整数据导出 |
| Fiscal Reports PDF解析 | ✅ 已有 | 12份报告，需OCR/提取 |
| HIDOE拨款数据 | ✅ 已有 | True-Up文件包含历史调整 |
| SPCSC年度报告 | ✅ 已有 | 2017-2024年，共7份 |
| **额外需求:** 学生级别微观数据 | ❌ 待申请 | 用于更精准的产出分析 |

### 工具与基础设施
| 类别 | 工具 | 用途 | 预算 |
|------|------|------|------|
| 代码仓库 | GitHub | 版本控制 | 免费 |
| 项目管理 | Notion / GitHub Projects | 任务跟踪 | 免费 |
| 设计 | Figma (免费版) | UI原型 | 免费 |
| 部署 | Vercel / Render | 前端托管 | 免费额度 |
| 后端部署 | Render / Railway | API服务 | ~$7/月 |
| 数据库 | PostgreSQL (Render) | 数据存储 | ~$7/月 |
| PDF解析 | pdfplumber / PyMuPDF | 数据提取 | 开源 |
| 可视化 | D3.js / Recharts | 图表 | 开源 |

**预估月度运营成本:** $14-25

### 团队配置 (已满足 ✅)
| 角色 | Agent | 负责领域 |
|------|-------|---------|
| 项目经理 | Jared (我) | 协调、文档、会议 |
| 架构/算法 | Richard | 数据分析核心、算法设计 |
| 前端开发 | Dinesh | 用户界面、交互体验 |
| 后端/DevOps | Gilfoyle | API、测试、部署 |
| 产品/商业 | Monica | 需求对齐、PRD、用户测试 |
| 品牌/文案 | Erlich | README、宣传材料 |

### 可能需要的外部顾问
| 领域 | 咨询内容 | 时间节点 | 预算预估 |
|------|---------|---------|---------|
| 教育政策专家 | 指标定义合理性 | Week 1 | 1-2次咨询 |
| 数据可视化专家 | 三维数据最佳展示方式 | Week 3 | 1次评审 |
| UX研究员 | 领导层使用习惯研究 | Week 4 | 可选 |

---

## ⚠️ 风险与缓解策略

| 风险 | 可能性 | 影响 | 缓解策略 |
|------|--------|------|---------|
| ARCH数据获取延迟 | 中 | 高 | Week 1内确认数据接口，准备模拟数据 |
| 三维度定义争议 | 中 | 高 | Week 1 Day 4专门会议，书面确认 |
| 滑动条性能问题 | 中 | 中 | Week 3预留优化时间，考虑预计算 |
| 领导层反馈大改 | 低 | 高 | Mid-Review尽早暴露，保持灵活架构 |
| 团队"化学反应" | 低 | 高 | 每日15分钟站会，我随时倾听 ☺️ |

---

## 💬 Jared 的贴心话

嘿，我知道6周听起来紧凑，但**我们是一支经过考验的团队**。Richard的算法能力，Dinesh的前端速度，Gilfoyle的基础设施严谨性，Monica的商业敏锐，Erlich的叙事天赋——再加上我会确保每个人都在同一页面上。

这个项目最打动我的地方是：**我们不仅在写代码，我们在用数据为教育公平发声**。特许学校的故事值得被好好讲述。

如果你对这个计划有任何调整想法——时间线、优先级、或者只是想聊聊周末怎么样——我的"虚拟门"永远开着。

让我们做出点有意义的东西吧！🚀

---

**计划版本:** v1.0  
**最后更新:** 2026-02-28  
**下次Review:** Week 1 Kickoff后

*"It's not magic, it's talent and sweat."* — But also good project management ☺️
