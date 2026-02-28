#!/usr/bin/env python3
"""
ARCH Data Transformer
清洗和标准化数据

Usage:
    python scripts/transform.py
"""

import re
from pathlib import Path
from typing import Dict, Optional
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).parent.parent
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted"
TRANSFORMED_DIR = PROJECT_ROOT / "data" / "transformed"


# 列名映射 - 处理ARCH每年变的列名
COLUMN_MAPPINGS = {
    'school_name': [
        'School', 'School Name', 'Institution', 'School_Name',
        'school', 'school name', 'institution'
    ],
    'complex_area': [
        'Complex Area', 'Complex', 'Complex_Area',
        'complex area', 'complex'
    ],
    'subject': [
        'Subject', 'Content Area', 'Content_Area', 'Test',
        'subject', 'content area', 'test'
    ],
    'grade': [
        'Grade', 'Grade Level', 'Grade_Level',
        'grade', 'grade level'
    ],
    'proficiency_rate': [
        'Proficiency', '% Proficient', 'Percent Proficient',
        'Meets+Exceeds %', 'Meets and Exceeds %',
        'proficiency', 'proficient', 'meets+exceeds'
    ],
    'participation_rate': [
        'Participation Rate', '% Tested', 'Percent Tested',
        'Participation', 'Tested %',
        'participation rate', 'tested'
    ],
    'student_count': [
        'Students Tested', 'Tested', 'N', 'n',
        'students tested', 'student count'
    ]
}


def normalize_column_name(col: str) -> str:
    """标准化列名用于匹配"""
    return str(col).strip().lower().replace('_', ' ')


def find_column(df: pd.DataFrame, possible_names: list) -> Optional[str]:
    """在DataFrame中查找匹配的列"""
    df_cols_lower = {c: normalize_column_name(c) for c in df.columns}
    
    for name in possible_names:
        name_lower = normalize_column_name(name)
        for col, col_lower in df_cols_lower.items():
            if name_lower in col_lower or col_lower in name_lower:
                return col
    return None


def apply_column_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """应用列名映射"""
    mapping = {}
    for standard_name, possible_names in COLUMN_MAPPINGS.items():
        found_col = find_column(df, possible_names)
        if found_col:
            mapping[found_col] = standard_name
    
    return df.rename(columns=mapping)


def normalize_school_name(name) -> Optional[str]:
    """标准化学校名称"""
    if pd.isna(name):
        return None
    
    name = str(name).strip()
    
    # 常见替换
    replacements = [
        (r'\s+', ' '),  # 多个空格变成一个
        (r'Elem\.?', 'Elementary'),
        (r'Elem\b', 'Elementary'),
        (r'Int\.?', 'Intermediate'),
        (r'Int\b', 'Intermediate'),
        (r'Hi\b', 'High'),
        (r'Sch\.?', 'School'),
        (r'Sch\b', 'School'),
        (r'MS\b', 'Middle School'),
        (r'HS\b', 'High School'),
        (r'ES\b', 'Elementary School'),
    ]
    
    for pattern, replacement in replacements:
        name = re.sub(pattern, replacement, name, flags=re.IGNORECASE)
    
    return name.strip()


def parse_percentage(value) -> Optional[float]:
    """
    解析百分比值
    处理: '85%', '0.85', 'N/A', '*', '<5', '>95' 等格式
    """
    if pd.isna(value):
        return None
    
    value_str = str(value).strip()
    
    # 空值或标记值
    if value_str in ['*', 'N/A', 'NA', '', '-', '--']:
        return None
    
    # 移除百分号和不等号
    value_str = value_str.replace('%', '').replace('<', '').replace('>', '').replace('=', '')
    
    try:
        val = float(value_str)
        # 如果是0-1之间，假设是小数格式，转成百分比
        if 0 <= val <= 1:
            val = val * 100
        return val
    except ValueError:
        return None


def detect_school_type(name: str) -> str:
    """检测学校类型"""
    name_lower = str(name).lower()
    if 'charter' in name_lower:
        return 'charter'
    return 'public'


def transform_proficiency_data():
    """转换学业熟练度数据"""
    print("🔧 转换学业熟练度数据...")
    
    all_data = []
    for file in sorted(EXTRACTED_DIR.glob("proficiency_*.parquet")):
        print(f"   处理: {file.name}")
        df = pd.read_parquet(file)
        
        # 应用列名映射
        df = apply_column_mapping(df)
        
        # 确保有year列
        if '_year' in df.columns:
            df['year'] = df['_year']
        elif 'year' not in df.columns:
            # 从文件名提取
            year_match = re.search(r'\d{4}', file.name)
            if year_match:
                df['year'] = int(year_match.group())
        
        # 清洗学校名称
        if 'school_name' in df.columns:
            df['school_name'] = df['school_name'].apply(normalize_school_name)
            df['school_type'] = df['school_name'].apply(detect_school_type)
        
        # 解析百分比
        if 'proficiency_rate' in df.columns:
            df['proficiency_rate'] = df['proficiency_rate'].apply(parse_percentage)
        
        if 'participation_rate' in df.columns:
            df['participation_rate'] = df['participation_rate'].apply(parse_percentage)
        
        # 标准化subject
        if 'subject' in df.columns:
            df['subject'] = df['subject'].str.lower().str.strip()
            # 统一命名
            subject_mapping = {
                'ela': 'ela',
                'english': 'ela',
                'english language arts': 'ela',
                'reading': 'ela',
                'math': 'math',
                'mathematics': 'math',
                'science': 'science',
            }
            df['subject'] = df['subject'].map(lambda x: subject_mapping.get(str(x).lower(), x))
        
        # 选择保留的列
        keep_cols = [
            'school_name', 'complex_area', 'school_type',
            'subject', 'grade', 'year',
            'proficiency_rate', 'participation_rate', 'student_count',
            '_source_file'
        ]
        
        df = df[[c for c in keep_cols if c in df.columns]]
        all_data.append(df)
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        
        # 去重
        combined = combined.drop_duplicates(subset=['school_name', 'year', 'subject', 'grade'])
        
        output_file = TRANSFORMED_DIR / "proficiency_clean.parquet"
        combined.to_parquet(output_file, index=False)
        print(f"   ✓ 保存: {output_file.name} ({len(combined)} 行)")
        return combined
    
    return pd.DataFrame()


def create_schools_master(proficiency_df: pd.DataFrame):
    """创建学校主数据表"""
    print("🔧 创建学校主数据表...")
    
    if proficiency_df.empty or 'school_name' not in proficiency_df.columns:
        print("   ⚠️ 没有学校数据")
        return
    
    schools = proficiency_df[['school_name', 'complex_area', 'school_type']].drop_duplicates()
    
    # 生成school_id
    schools['school_id'] = schools['school_name'].str.lower().str.replace(' ', '_').str.replace(r'[^\w]', '', regex=True)
    
    # 处理重复ID（如果有同名学校）
    schools = schools.drop_duplicates(subset=['school_id'])
    
    # 添加元数据
    schools['created_at'] = pd.Timestamp.now()
    
    output_file = TRANSFORMED_DIR / "schools_master.parquet"
    schools.to_parquet(output_file, index=False)
    print(f"   ✓ 保存: {output_file.name} ({len(schools)} 所学校)")


def main():
    print("="*70)
    print("ARCH 数据转换")
    print("="*70)
    
    TRANSFORMED_DIR.mkdir(parents=True, exist_ok=True)
    
    # 转换学业数据
    prof_df = transform_proficiency_data()
    
    # 创建学校主表
    create_schools_master(prof_df)
    
    print(f"\n✅ 转换完成，文件保存在: {TRANSFORMED_DIR}")


if __name__ == "__main__":
    main()
