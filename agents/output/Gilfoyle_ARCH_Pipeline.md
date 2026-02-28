# ARCH数据管道设计 - Gilfoyle版
> *"你的Kubernetes集群不会让你的数据更干净，只会让你的账单更厚"*

## 1. 架构总览：极简主义宣言

```
┌─────────────────────────────────────────────────────────────────┐
│                    ARCH数据管道 (6-8周交付)                       │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │  Data       │───▶│  SQLite     │───▶│  Static     │         │
│  │  Collectors │    │  (本地)      │    │  JSON API   │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│         │                  │                  │                │
│    [Python Scripts]   [pandas/sqlite3]    [Flask/FastAPI]       │
│         │                  │                  │                │
│    cron/手动触发      单文件存储              导出到            │
│                                            /output/*.json      │
└─────────────────────────────────────────────────────────────────┘
```

**核心原则**：
- 没有Airflow - 用`cron`或手动脚本触发
- 没有Snowflake - SQLite单文件足够处理10万行数据
- 没有Kafka - 数据一年更新一次，你要流式处理空气吗？
- 没有Docker - 直接`pip install`然后`python run.py`

---

## 2. 数据获取策略（现实世界版）

### 2.1 ARCH数据源调查

经过实地侦察（curl + grep），ARCH网站架构如下：

| 数据源 | 格式 | 获取方式 | 复杂度 |
|--------|------|----------|--------|
| Strive HI Performance Reports | PDF/Excel | 直接下载 | 低 |
| School Report Cards | Web Table | Playwright爬虫 | 中 |
| State Assessment Data | Excel | 批量下载 | 低 |
| Chronic Absenteeism | Excel | 批量下载 | 低 |
| Graduation Rates | Excel | 批量下载 | 低 |

**关键发现**：ARCH没有公开API，但Annual Reports有结构化的Excel下载链接。

### 2.2 推荐的数据获取方案

**阶段1：手动批量下载（MVP）**
```bash
# 直接下载2020-2025的Excel文件
# 存放在 data/raw/arch/{year}/ 目录
# 每季度手动更新一次 - 政府数据更新频率就这样，别浪费时间写自动爬虫
```

**阶段2：半自动化（可选）**
```python
# scripts/download_arch_reports.py
# 如果Excel有固定URL模式，用requests直接下载
# 否则用Playwright抓取下载链接
```

**Dinesh可能会抱怨**："这样不够自动化！"
**Gilfoyle的回应**：政府网站一年变一次布局，你写个爬虫维护6周？手动下载15分钟搞定，剩下的时间去做真正的数据分析。

---

## 3. 数据存储方案：SQLite足够了

### 3.1 为什么不用PostgreSQL/MongoDB/Snowflake？

让我给你算笔账：
- ARCH数据量：约300所学校 × 6年 × 50个指标 = 90,000行
- SQLite性能：每秒处理10万+查询
- 你的数据量连SQLite的脚趾头都碰不到

### 3.2 数据库Schema设计

```sql
-- data/arch_pipeline.db

-- 学校基本信息
CREATE TABLE schools (
    school_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    district TEXT,
    complex_area TEXT,
    school_type TEXT CHECK (school_type IN ('public', 'charter')),
    is_charter BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 学术表现指标
CREATE TABLE academic_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id TEXT,
    year INTEGER,
    subject TEXT,  -- 'math', 'ela', 'science'
    proficiency_rate REAL,  -- 熟练度百分比
    sgp REAL,  -- Student Growth Percentile
    participation_rate REAL,
    FOREIGN KEY (school_id) REFERENCES schools(school_id),
    UNIQUE(school_id, year, subject)
);

-- 参与度指标
CREATE TABLE engagement_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id TEXT,
    year INTEGER,
    chronic_absenteeism_rate REAL,
    graduation_rate REAL,
    college_enrollment_rate REAL,
    FOREIGN KEY (school_id) REFERENCES schools(school_id),
    UNIQUE(school_id, year)
);

-- 文化/社区指标（需要自定义）
CREATE TABLE cultural_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id TEXT,
    year INTEGER,
    immersion_program BOOLEAN,  -- 夏威夷语沉浸项目
    cultural_course_hours REAL,  -- 文化课程小时数
    native_hawaiian_enrollment INTEGER,
    FOREIGN KEY (school_id) REFERENCES schools(school_id),
    UNIQUE(school_id, year)
);

-- 财务数据（从Fiscal Reports来源）
CREATE TABLE financial_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id TEXT,
    year INTEGER,
    total_expenditure REAL,
    per_pupil_expenditure REAL,
    title_i_funding REAL,
    FOREIGN KEY (school_id) REFERENCES schools(school_id),
    UNIQUE(school_id, year)
);

-- 数据质量日志
CREATE TABLE data_quality_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT,
    check_name TEXT,
    status TEXT CHECK (status IN ('pass', 'fail', 'warning')),
    details TEXT,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3.3 数据文件结构

```
project/
├── data/
│   ├── arch_pipeline.db        # SQLite数据库（单文件，gitignore）
│   ├── raw/                    # 原始下载文件
│   │   └── arch/
│   │       ├── 2020/
│   │       ├── 2021/
│   │       └── ...
│   └── processed/              # 清洗后的CSV（调试用）
├── output/                     # 前端用的JSON
│   ├── schools.json
│   ├── metrics_by_year.json
│   └── roi_analysis.json
└── scripts/
    ├── extract_arch.py
    ├── transform.py
    ├── load.py
    └── validate.py
```

---

## 4. 数据质量检查：简单但有效

### 4.1 质量检查策略

不是Netflix，不需要实时数据质量监控。每次ETL跑完检查一次就够了。

```python
# scripts/validate.py

import sqlite3
import sys
from dataclasses import dataclass
from typing import List

@dataclass
class QualityCheck:
    name: str
    query: str
    expected_min: float = None
    expected_max: float = None
    required: bool = True

# 定义检查规则
CHECKS = [
    # 完整性检查
    QualityCheck(
        name="school_count",
        query="SELECT COUNT(DISTINCT school_id) FROM schools",
        expected_min=250,  # 夏威夷应该有~300所学校
        expected_max=350
    ),
    QualityCheck(
        name="data_coverage_2020_2025",
        query="SELECT COUNT(*) FROM academic_metrics WHERE year BETWEEN 2020 AND 2025",
        expected_min=5000  # 至少有一些数据
    ),
    QualityCheck(
        name="no_null_proficiency",
        query="SELECT COUNT(*) FROM academic_metrics WHERE proficiency_rate IS NULL",
        expected_max=0  # 不允许NULL（除非数据源确实缺失）
    ),
    
    # 合理性检查
    QualityCheck(
        name="proficiency_rate_range",
        query="SELECT COUNT(*) FROM academic_metrics WHERE proficiency_rate < 0 OR proficiency_rate > 100",
        expected_max=0
    ),
    QualityCheck(
        name="graduation_rate_sanity",
        query="SELECT COUNT(*) FROM engagement_metrics WHERE graduation_rate > 100",
        expected_max=0
    ),
    
    # 一致性检查
    QualityCheck(
        name="orphan_academic_records",
        query="""
            SELECT COUNT(*) FROM academic_metrics am 
            LEFT JOIN schools s ON am.school_id = s.school_id 
            WHERE s.school_id IS NULL
        """,
        expected_max=0
    ),
]

def run_checks(db_path: str) -> bool:
    """运行所有质量检查，返回是否通过"""
    conn = sqlite3.connect(db_path)
    all_passed = True
    
    for check in CHECKS:
        result = conn.execute(check.query).fetchone()[0]
        
        passed = True
        if check.expected_min is not None and result < check.expected_min:
            passed = False
        if check.expected_max is not None and result > check.expected_max:
            passed = False
            
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {check.name}: {result}")
        
        # 记录到数据库
        conn.execute("""
            INSERT INTO data_quality_log (table_name, check_name, status, details)
            VALUES (?, ?, ?, ?)
        """, ("global", check.name, status.lower(), f"Value: {result}"))
        
        if not passed and check.required:
            all_passed = False
    
    conn.commit()
    conn.close()
    return all_passed

if __name__ == "__main__":
    success = run_checks("data/arch_pipeline.db")
    sys.exit(0 if success else 1)
```

### 4.2 运行方式

```bash
# ETL后自动运行
python scripts/extract_arch.py && \
python scripts/transform.py && \
python scripts/load.py && \
python scripts/validate.py || echo "数据质量检查失败，停止部署"
```

---

## 5. ETL流程：三个Python脚本

### 5.1 提取 (extract_arch.py)

```python
#!/usr/bin/env python3
"""
从ARCH原始文件中提取数据
支持：Excel (.xlsx), CSV, PDF (需要pdfplumber)
"""

import pandas as pd
import json
from pathlib import Path
from typing import Dict, List
import pdfplumber  # 用于PDF解析

RAW_DATA_DIR = Path("data/raw/arch")
EXTRACTED_DIR = Path("data/extracted")

def extract_excel_safely(file_path: Path, sheet_name=None) -> pd.DataFrame:
    """安全地读取Excel，处理合并单元格等混乱情况"""
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
        # ARCH的Excel经常有标题行在前几行
        # 找真正的列名行（包含'School'或'Complex Area'的行）
        for i in range(min(10, len(df))):
            row = df.iloc[i].astype(str)
            if any('school' in c.lower() or 'complex' in c.lower() for c in row):
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=i)
                break
        return df
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return pd.DataFrame()

def extract_proficiency_data(year: int) -> pd.DataFrame:
    """提取学业熟练度数据"""
    file_pattern = RAW_DATA_DIR / str(year) / "*proficiency*.xlsx"
    files = list(RAW_DATA_DIR.glob(str(file_pattern)))
    
    if not files:
        print(f"Warning: No proficiency data found for {year}")
        return pd.DataFrame()
    
    dfs = []
    for file in files:
        df = extract_excel_safely(file)
        df['year'] = year
        df['source_file'] = file.name
        dfs.append(df)
    
    return pd.concat(dfs, ignore_index=True)

def extract_all_years():
    """提取所有年份的数据"""
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    
    for year in range(2020, 2026):
        print(f"Extracting {year}...")
        
        # 学术数据
        academic = extract_proficiency_data(year)
        if not academic.empty:
            academic.to_parquet(EXTRACTED_DIR / f"academic_{year}.parquet", index=False)
        
        # 其他指标类似处理...

if __name__ == "__main__":
    extract_all_years()
```

### 5.2 转换 (transform.py)

```python
#!/usr/bin/env python3
"""
清洗和标准化ARCH数据
把政府数据的混乱格式变成人能用的结构化数据
"""

import pandas as pd
import numpy as np
from pathlib import Path

EXTRACTED_DIR = Path("data/extracted")
TRANSFORMED_DIR = Path("data/transformed")

def normalize_school_name(name: str) -> str:
    """标准化学校名称 - 政府数据里同一个学校有5种写法"""
    if pd.isna(name):
        return None
    name = str(name).strip()
    # 统一大小写，去除多余空格
    name = ' '.join(name.split())
    # 常见替换
    replacements = {
        'Elem.': 'Elementary',
        'Elem ': 'Elementary ',
        'Elem$': 'Elementary',
        'Int.': 'Intermediate',
        'Hi ': 'High ',
        'Hi$': 'High',
        'Sch ': 'School ',
        'Sch$': 'School',
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    return name

def parse_proficiency_rate(value) -> float:
    """解析百分比 - 处理'85%', '0.85', 'N/A', '*'等各种混乱格式"""
    if pd.isna(value) or value in ['*', 'N/A', 'NA', '<', '>']:
        return None
    
    value = str(value).strip().replace('%', '').replace('<', '').replace('>', '')
    
    try:
        rate = float(value)
        # 如果是0-1之间，可能是小数格式
        if rate <= 1:
            rate *= 100
        return rate
    except:
        return None

def transform_academic_data():
    """转换学术数据为标准格式"""
    TRANSFORMED_DIR.mkdir(parents=True, exist_ok=True)
    
    all_data = []
    for file in EXTRACTED_DIR.glob("academic_*.parquet"):
        df = pd.read_parquet(file)
        
        # ARCH的列名每年都在变，需要映射
        column_mapping = {
            # 可能的列名 -> 标准列名
            'School': 'school_name',
            'School Name': 'school_name',
            'Complex Area': 'complex_area',
            'Subject': 'subject',
            'Proficiency': 'proficiency_rate',
            '% Proficient': 'proficiency_rate',
            'Participation Rate': 'participation_rate',
        }
        
        # 找到实际存在的列
        actual_mapping = {k: v for k, v in column_mapping.items() if k in df.columns}
        df = df.rename(columns=actual_mapping)
        
        # 清洗
        if 'school_name' in df.columns:
            df['school_name'] = df['school_name'].apply(normalize_school_name)
        if 'proficiency_rate' in df.columns:
            df['proficiency_rate'] = df['proficiency_rate'].apply(parse_proficiency_rate)
        
        all_data.append(df)
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        combined.to_parquet(TRANSFORMED_DIR / "academic_clean.parquet", index=False)
        print(f"Transformed {len(combined)} academic records")

def transform_schools_master():
    """生成学校主数据表"""
    # 从所有数据中提取唯一的学校列表
    academic = pd.read_parquet(TRANSFORMED_DIR / "academic_clean.parquet")
    
    schools = academic[['school_name', 'complex_area']].drop_duplicates()
    schools['school_id'] = schools['school_name'].str.lower().str.replace(' ', '_')
    schools['is_charter'] = schools['school_name'].str.contains('charter', case=False)
    schools['school_type'] = schools['is_charter'].apply(lambda x: 'charter' if x else 'public')
    
    schools.to_parquet(TRANSFORMED_DIR / "schools_master.parquet", index=False)

if __name__ == "__main__":
    transform_academic_data()
    transform_schools_master()
    # 其他转换...
```

### 5.3 加载 (load.py)

```python
#!/usr/bin/env python3
"""
将清洗后的数据加载到SQLite
并生成前端用的JSON文件
"""

import sqlite3
import pandas as pd
import json
from pathlib import Path

TRANSFORMED_DIR = Path("data/transformed")
DB_PATH = Path("data/arch_pipeline.db")
OUTPUT_DIR = Path("output")

def load_to_sqlite():
    """加载到SQLite数据库"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    
    # 加载学校主数据
    schools = pd.read_parquet(TRANSFORMED_DIR / "schools_master.parquet")
    schools.to_sql('schools', conn, if_exists='replace', index=False)
    
    # 加载学术数据
    academic = pd.read_parquet(TRANSFORMED_DIR / "academic_clean.parquet")
    # 关联school_id
    schools_map = schools.set_index('school_name')['school_id'].to_dict()
    academic['school_id'] = academic['school_name'].map(schools_map)
    academic.to_sql('academic_metrics', conn, if_exists='replace', index=False)
    
    # 创建索引
    conn.execute("CREATE INDEX IF NOT EXISTS idx_academic_school ON academic_metrics(school_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_academic_year ON academic_metrics(year)")
    
    conn.commit()
    conn.close()
    print(f"Data loaded to {DB_PATH}")

def export_json_for_frontend():
    """导出前端友好的JSON"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    # 1. 学校列表
    schools = conn.execute("SELECT * FROM schools").fetchall()
    schools_data = [dict(row) for row in schools]
    with open(OUTPUT_DIR / "schools.json", 'w') as f:
        json.dump(schools_data, f, indent=2)
    
    # 2. 按年指标（用于趋势图）
    metrics = conn.execute("""
        SELECT 
            year,
            school_type,
            AVG(proficiency_rate) as avg_proficiency,
            COUNT(*) as sample_size
        FROM academic_metrics am
        JOIN schools s ON am.school_id = s.school_id
        GROUP BY year, school_type
        ORDER BY year
    """).fetchall()
    
    metrics_by_year = {}
    for row in metrics:
        year = row['year']
        if year not in metrics_by_year:
            metrics_by_year[year] = {}
        metrics_by_year[year][row['school_type']] = {
            'avg_proficiency': round(row['avg_proficiency'], 2) if row['avg_proficiency'] else None,
            'sample_size': row['sample_size']
        }
    
    with open(OUTPUT_DIR / "metrics_by_year.json", 'w') as f:
        json.dump(metrics_by_year, f, indent=2)
    
    # 3. ROI分析数据（每美元产出）
    roi_data = conn.execute("""
        SELECT 
            s.school_id,
            s.name,
            s.school_type,
            am.year,
            am.proficiency_rate,
            fm.per_pupil_expenditure,
            CASE 
                WHEN fm.per_pupil_expenditure > 0 
                THEN am.proficiency_rate / fm.per_pupil_expenditure * 1000
                ELSE NULL 
            END as efficiency_index
        FROM academic_metrics am
        JOIN schools s ON am.school_id = s.school_id
        LEFT JOIN financial_metrics fm ON am.school_id = fm.school_id AND am.year = fm.year
        WHERE am.proficiency_rate IS NOT NULL
    """).fetchall()
    
    roi_list = [dict(row) for row in roi_data]
    with open(OUTPUT_DIR / "roi_analysis.json", 'w') as f:
        json.dump(roi_list, f, indent=2)
    
    conn.close()
    print(f"JSON exports created in {OUTPUT_DIR}")

if __name__ == "__main__":
    load_to_sqlite()
    export_json_for_frontend()
```

---

## 6. 部署方案：单机运行

### 6.1 环境要求

```bash
# requirements.txt
pandas>=2.0.0
numpy>=1.24.0
openpyxl>=3.1.0  # Excel读取
pdfplumber>=0.9.0  # PDF解析（备用）
pyarrow>=12.0.0  # Parquet格式
flask>=2.3.0  # 可选，如果需要简单API
```

### 6.2 项目结构

```
arch-pipeline/
├── README.md
├── requirements.txt
├── config.yaml           # 配置文件
├── data/                 # 数据目录（gitignore）
│   ├── raw/             # 原始下载文件
│   ├── extracted/       # 提取的中间数据
│   ├── transformed/     # 清洗后的数据
│   └── arch_pipeline.db # SQLite数据库
├── output/              # 前端JSON输出
├── scripts/             # ETL脚本
│   ├── __init__.py
│   ├── extract_arch.py
│   ├── transform.py
│   ├── load.py
│   ├── validate.py
│   └── run_pipeline.py  # 一键运行
└── tests/               # 测试
    ├── test_extract.py
    └── test_quality.py
```

### 6.3 一键运行脚本

```python
#!/usr/bin/env python3
# scripts/run_pipeline.py

import subprocess
import sys
from pathlib import Path

def run_step(script_name: str) -> bool:
    """运行单个脚本，失败返回False"""
    print(f"\n{'='*60}")
    print(f"Running: {script_name}")
    print('='*60)
    
    result = subprocess.run(
        [sys.executable, f"scripts/{script_name}"],
        cwd=Path(__file__).parent.parent
    )
    return result.returncode == 0

def main():
    steps = [
        ("extract_arch.py", "数据提取"),
        ("transform.py", "数据转换"),
        ("load.py", "数据加载"),
        ("validate.py", "质量验证"),
    ]
    
    for script, desc in steps:
        if not run_step(script):
            print(f"\n❌ {desc}失败，管道中断")
            sys.exit(1)
    
    print("\n" + "="*60)
    print("✅ 管道运行成功！")
    print(f"📊 数据库: data/arch_pipeline.db")
    print(f"📁 JSON输出: output/")
    print("="*60)

if __name__ == "__main__":
    main()
```

### 6.4 运行方式

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 手动下载ARCH数据到 data/raw/arch/{year}/
# （或者等Dinesh写个下载脚本，但他可能要写3周）

# 3. 运行管道
python scripts/run_pipeline.py

# 4. 验证输出
ls -la output/
# schools.json  metrics_by_year.json  roi_analysis.json
```

### 6.5 定时更新（可选）

```bash
# crontab -e
# 每月1号凌晨2点运行（政府数据月度更新）
0 2 1 * * cd /path/to/arch-pipeline && python scripts/run_pipeline.py >> logs/cron.log 2>&1
```

---

## 7. 前端集成

### 7.1 静态JSON方案（推荐）

前端直接读取生成的JSON文件：

```javascript
// 在React/Vue组件中
const [schools, setSchools] = useState([]);

useEffect(() => {
  fetch('/output/schools.json')
    .then(r => r.json())
    .then(setSchools);
}, []);
```

部署时把`output/`目录复制到前端项目的public目录即可。

### 7.2 可选：Flask API（如果需要动态查询）

```python
# api.py - 如果需要简单的后端API
from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('data/arch_pipeline.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/schools')
def list_schools():
    conn = get_db()
    schools = conn.execute('SELECT * FROM schools').fetchall()
    return jsonify([dict(s) for s in schools])

@app.route('/api/schools/<school_id>/metrics')
def school_metrics(school_id):
    conn = get_db()
    metrics = conn.execute('''
        SELECT * FROM academic_metrics 
        WHERE school_id = ? ORDER BY year
    ''', (school_id,)).fetchall()
    return jsonify([dict(m) for m in metrics])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

---

## 8. 6-8周开发计划

| 周 | 任务 | 输出 | Gilfoyle的备注 |
|----|------|------|----------------|
| 1 | 数据源调研 + 手动下载测试 | 确认可用的数据文件 | 别自动化，先确认数据存在 |
| 2 | Schema设计 + 提取脚本 | working extract_arch.py | 能处理3种Excel格式就够了 |
| 3 | 转换逻辑 + 清洗规则 | working transform.py | 政府数据比你想的更脏 |
| 4 | 加载 + JSON导出 | SQLite + JSON文件 | 这时候Dinesh的前端可以对接了 |
| 5 | 数据质量检查 + 测试 | validate.py + 测试用例 | 别信数据，验证一切 |
| 6 | 集成测试 + 文档 | README + 部署指南 | 写文档比写代码累 |
| 7-8 | 缓冲 + 演示准备 | 可运行的演示 | 总会有意外 |

---

## 9. 常见问题（FAQ）

**Q: 为什么不用Apache Airflow？**  
A: 你有10个数据源需要编排吗？没有。一个`python run_pipeline.py`就够了。

**Q: 为什么不用PostgreSQL？**  
A: 你的数据有100万行吗？没有。SQLite性能足够，且零配置。

**Q: 为什么不用Docker？**  
A: 你有依赖冲突吗？`pip install`能解决的问题，为什么要加一层抽象？

**Q: 数据更新频率？**  
A: 政府数据每年更新一次。你写个实时同步系统去同步年度数据？

**Q: 如何扩展？**  
A: 真有需要时，把SQLite换成PostgreSQL只需改连接字符串。但在此之前，别优化不存在的问题。

---

## 10. 总结

这个管道设计的核心哲学：**用合适的工具做合适的事**。

- 数据量小 → SQLite
- 更新低频 → 手动触发/cron
- 团队小 → 零运维负担
- 演示导向 → 静态JSON输出

*"如果Dinesh跟你说这个架构不够'企业级'，问问他上次维护Kubernetes集群到凌晨3点是什么时候。"*

**- Gilfoyle**

---

*附：如果ARCH数据确实有API而我没发现，欢迎打我脸。但在那之前，手动下载Excel是最务实的方案。*
