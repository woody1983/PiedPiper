# PRD v2.0: Hawaii Charter School ROI Explorer

**Product Owner:** Monica Hall  
**Date:** 2026-02-28  
**Status:** MVP Scope Locked  
**Timeline:** 6-8 Weeks

---

## 1. Executive Summary

### 1.1 The Problem We're Solving

Hawaii特许学校长期面临 funding gap（人均拨款比传统学校低15-20%），但我们的数据假设是：**它们在资源受限的情况下已经展现出不错的完成度**。问题是——如果增加投入，产出会如何变化？是否存在一个最佳投资临界点，超过后边际效应递减？

### 1.2 The Product

一个交互式数据可视化工具，让决策者和研究人员通过**滑动条实时调整投资金额**，直观看到三个维度的产出变化曲线，找到那个"甜蜜点"。

### 1.3 Why This Matters

这不是另一个dashboard。这是一个**说服工具**——用数据告诉立法者和资助方：钱要花在刀刃上，而我们可以告诉你刀刃在哪。

---

## 2. MVP Scope (Locked - No Feature Creep)

### 2.1 Must-Have (Week 1-6)

| 模块 | 功能 | 商业价值 |
|------|------|----------|
| **滑动条交互核心** | 用户可拖动投资金额滑块（范围：当前水平的50%-200%），实时看到三维度产出预测 | 这是产品的灵魂，没有这个就没有pitch的价值 |
| **三维度可视化** | Cultural/Community、Academic/Competence、Engagement 三个独立图表，随滑动条联动更新 | 直接回应ARCH数据源的结构 |
| **边际效应曲线** | 每个维度显示一条S型或抛物线型曲线，标出当前位置和建议临界点 | 核心论点的视觉化 |
| **学校筛选器** | 按学校类型/地区简单筛选（最多3个选项） | 让用户找到"像我"的案例 |
| **导出功能** | 生成静态报告（PDF/PNG），包含当前设定的预测结果 | 留给会议用的把柄 |

### 2.2 Nice-to-Have (Week 7-8, if time permits)

- 对比模式：两所学校并排对比
- 时间轴动画：看2020-2025趋势演变
- 数据下载：原始数据CSV导出

### 2.3 Explicitly Out of Scope (Don't Even Ask)

❌ 用户登录/账户系统  
❌ 自定义数据上传  
❌ 预测模型参数调节（对公众隐藏复杂性）  
❌ 移动端原生App（响应式Web即可）  
❌ 多语言支持（英语唯一）  
❌ 实时数据API（静态数据集足够）

**Monica's Note:** 我知道Richard想做一个牛逼的通用预测引擎。不。我们要在8周内交付一个能说服人的工具，不是一个研究平台。

---

## 3. Data Requirements

### 3.1 Source: ARCH (Accountability Resource Center Hawaii)

**Time Range:** SY 2020-21 to SY 2024-25 (5 academic years, ~6 calendar years)

### 3.2 Required Data Fields

#### A. School Identity & Funding
| 字段 | 用途 | 优先级 |
|------|------|--------|
| `school_id` | 唯一标识 | P0 |
| `school_name` | 显示 | P0 |
| `school_type` | 特许/传统（用于对比基准） | P0 |
| `island_region` | 大岛/瓦胡岛/茂宜/考艾 | P1 |
| `academic_year` | 2020-2025 | P0 |
| `total_enrollment` | 计算 per-pupil metrics | P0 |
| `total_funding` | 核心输入变量 | P0 |
| `per_pupil_funding` | 标准化比较基准 | P0 |

#### B. Cultural/Community Dimension
| 字段 | 用途 | 优先级 |
|------|------|--------|
| `cultural_programs_count` | 文化项目数量 | P1 |
| `community_partnerships` | 社区合作机构数 | P1 |
| `hawaiian_language_immersion_hours` | 夏威夷语沉浸课时 | P2 |
| `parent_participation_rate` | 家长参与率（%） | P1 |
| `community_satisfaction_score` | 社区满意度调查 | P2 |

#### C. Academic/Competence Dimension
| 字段 | 用途 | 优先级 |
|------|------|--------|
| `state_assessment_proficiency_math` | 数学达标率 | P0 |
| `state_assessment_proficiency_ela` | 英语达标率 | P0 |
| `graduation_rate_4yr` | 四年毕业率 | P0 |
| `college_enrollment_rate` | 大学入学率 | P1 |
| `chronic_absenteeism_rate` | 长期缺勤率（负向指标） | P1 |

#### D. Engagement Dimension
| 字段 | 用途 | 优先级 |
|------|------|--------|
| `student_retention_rate` | 学生留存率 | P0 |
| `teacher_retention_rate` | 教师留存率 | P1 |
| `extracurricular_participation_rate` | 课外活动参与率 | P1 |
| `student_survey_engagement_score` | 学生参与度调查 | P2 |

### 3.3 Data Acquisition Status

| 数据源 | 状态 | 风险等级 |
|--------|------|----------|
| ARCH Public Reports | 待获取 | 🔴 HIGH |
| HIDOE State Assessment | 部分可用 | 🟡 MEDIUM |
| SPCSC Annual Reports | 已识别 | 🟡 MEDIUM |

**Action Item:** Jared需要在一周内确认ARCH数据的具体获取方式和字段完整性。如果拿不到P0字段，我们需要重新评估可行性。

---

## 4. The Model (Simplified)

### 4.1 Core Assumption

产出 = f(资金, 时间, 学校特征)

我们不构建复杂的计量经济学模型。我们使用**简化S曲线模型**：

```
产出 = 基准值 + (理论最大值 - 基准值) × (资金^α / (资金^α + 临界点^α))
```

其中：
- **α (alpha)** = 曲线陡峭程度（1.5-3.0之间，按维度固定）
- **临界点** = 边际效应开始显著递减的 funding level
- **理论最大值** = 该维度在完美 funding 下的预期产出

### 4.2 User Interaction Flow

1. 用户选择一所/多所学校
2. 系统显示当前 funding 水平和三维度实际得分
3. 用户拖动滑动条调整 funding（50%-200%）
4. 实时预测各维度产出变化
5. 当某维度突破临界点时，给出视觉提示

### 4.3 Calibration

使用2020-2025历史数据反向拟合α和临界点。如果数据不足以支撑统计显著性，使用专家假设值并明确标注"Model Estimate"。

---

## 5. Technical Architecture (High-Level)

### 5.1 Stack
- **Frontend:** React + D3.js/Recharts（Dinesh负责，他喜欢React）
- **Backend:** Python Flask（轻量，Richard不需要Spring Boot那么重）
- **Data:** Static JSON files（Gilfoyle不需要为这点数据搞PostgreSQL）
- **Hosting:** 静态网站托管（GitHub Pages/Netlify即可）

### 5.2 Data Pipeline
```
原始PDF/Excel → Python清洗 → 标准化JSON → 模型拟合 → 前端消费
```

---

## 6. Development Timeline

### Phase 1: Foundation (Week 1-2)
- Data acquisition & cleaning
- Data schema finalization
- Basic React app setup

**Deliverable:** 可运行的静态页面，显示原始数据表格

### Phase 2: Core Feature (Week 3-4)
- 滑动条组件开发
- S曲线模型实现
- 三维度图表联动

**Deliverable:** 滑动条拖动能看到数字变化

### Phase 3: Polish (Week 5-6)
- 视觉设计 & UI refinement
- 临界点标记 & 提示
- 导出功能

**Deliverable:** MVP完整功能，内部测试

### Phase 4: Launch Prep (Week 7-8)
- Bug fixes
- 性能优化
- 部署 & 文档

**Deliverable:** 上线版本 + 用户手册

---

## 7. Risks & Mitigation

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|----------|
| **ARCH数据无法获取完整字段** | 40% | 🔴 Critical | 准备Plan B：使用SPCSC和HIDOE公开数据替代，缩减维度 |
| **历史数据不足以拟合模型** | 30% | 🔴 Critical | 使用专家假设 + 明确标注；缩小时间范围到3年 |
| **边际效应模型被质疑科学性** | 60% | 🟡 High | 添加免责声明；强调"探索工具"而非"决策依据" |
| **滑动条响应延迟** | 20% | 🟡 High | 预计算所有可能输入的组合，前端查表而非实时计算 |
| **利益相关方反对数据公开** | 25% | 🟡 High | 提前与SPCSC沟通；使用聚合数据避免暴露单个学校敏感信息 |
| **需求蔓延（Scope Creep）** | 80% | 🟢 Medium | **我的工作是说不** |

---

## 8. Success Metrics

### 8.1 Technical Metrics
- 页面加载时间 < 3秒
- 滑动条响应延迟 < 100ms
- 移动端可用（不需要完美）

### 8.2 Business Metrics
- 至少3位决策者（ legislators/基金会）在会议中主动使用该工具
- 1篇政策简报引用该工具的发现
- 用户平均停留时间 > 2分钟（说明真的在探索）

---

## 9. Open Questions

1. ARCH数据的具体获取流程是什么？是否需要正式申请？
2. 是否有学校明确表示不愿被纳入分析？
3. 目标用户是谁？（立法助理？基金会项目官？学校管理层？）
4. 是否需要与SPCSC进行预沟通？
5. 项目预算上限是多少？（影响是否能外包设计）

---

## 10. Monica's Final Word

这是一个**窄而深**的MVP。我们不试图解决夏威夷教育财政的所有问题。我们要证明一个具体论点：**存在投资临界点，我们可以帮你找到它**。

滑动条是这个产品的灵魂。如果8周后滑动条不能流畅工作，我们就失败了。如果滑动条能工作但界面不好看，我们成功了。

不要再加功能了。去写代码吧。

---

**Next Steps:**
1. Jared：一周内确认ARCH数据获取可行性
2. Richard：设计数据schema和模型接口
3. Dinesh：搭建React项目脚手架
4. Gilfoyle：设置CI/CD和测试框架
5. Erlich：准备项目代号（不是Aviato就行）

**Review Date:** 2026-03-07
