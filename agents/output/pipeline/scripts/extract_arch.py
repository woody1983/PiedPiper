#!/usr/bin/env python3
"""
ARCH Data Extractor
从原始Excel/PDF文件中提取数据

Usage:
    python scripts/extract_arch.py
    python scripts/extract_arch.py --year 2023
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional
import pandas as pd
import numpy as np

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "arch"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted"


def find_header_row(df: pd.DataFrame, max_rows: int = 15) -> int:
    """
    在ARCH的Excel中找真正的列名行
    政府Excel喜欢在前面放一堆说明文字
    """
    for i in range(min(max_rows, len(df))):
        row = df.iloc[i].astype(str)
        # 找包含关键词的行
        keywords = ['school', 'complex', 'proficiency', 'subject', 'year']
        row_text = ' '.join(row).lower()
        if any(kw in row_text for kw in keywords):
            return i
    return 0  # 默认第一行


def read_arch_excel(file_path: Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
    """
    读取ARCH格式的Excel文件
    处理各种奇怪格式
    """
    try:
        # 先读前几行找header
        preview = pd.read_excel(file_path, sheet_name=sheet_name, header=None, nrows=20)
        header_row = find_header_row(preview)
        
        # 用正确的header重新读取
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
        
        # 记录来源
        df['_source_file'] = file_path.name
        df['_sheet_name'] = sheet_name or 'Sheet1'
        
        return df
        
    except Exception as e:
        print(f"❌ 读取失败 {file_path}: {e}")
        return pd.DataFrame()


def extract_proficiency_data(year: int) -> pd.DataFrame:
    """
    提取学业熟练度数据
    查找文件名包含 proficiency/proficient/assessment 的Excel
    """
    year_dir = RAW_DIR / str(year)
    
    if not year_dir.exists():
        print(f"⚠️  目录不存在: {year_dir}")
        return pd.DataFrame()
    
    # 查找可能的文件
    patterns = ['*proficiency*', '*proficient*', '*assessment*', '*achievement*']
    files = []
    for pattern in patterns:
        files.extend(year_dir.glob(f"{pattern}.xlsx"))
        files.extend(year_dir.glob(f"{pattern}.xls"))
    
    if not files:
        print(f"⚠️  {year}: 未找到熟练度数据文件")
        return pd.DataFrame()
    
    print(f"📁 {year}: 找到 {len(files)} 个熟练度数据文件")
    
    dfs = []
    for file in files:
        print(f"   读取: {file.name}")
        df = read_arch_excel(file)
        if not df.empty:
            df['_year'] = year
            dfs.append(df)
    
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()


def extract_participation_data(year: int) -> pd.DataFrame:
    """提取参与率数据"""
    year_dir = RAW_DIR / str(year)
    
    if not year_dir.exists():
        return pd.DataFrame()
    
    patterns = ['*participation*', '*tested*', '*testing*']
    files = []
    for pattern in patterns:
        files.extend(year_dir.glob(f"{pattern}.xlsx"))
    
    if not files:
        return pd.DataFrame()
    
    print(f"📁 {year}: 找到 {len(files)} 个参与率数据文件")
    
    dfs = []
    for file in files:
        df = read_arch_excel(file)
        if not df.empty:
            df['_year'] = year
            dfs.append(df)
    
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


def extract_all_years(years: Optional[List[int]] = None):
    """提取所有年份的数据"""
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    
    if years is None:
        years = [2020, 2021, 2022, 2023, 2024, 2025]
    
    print("="*70)
    print("ARCH 数据提取")
    print("="*70)
    
    for year in years:
        print(f"\n📅 处理 {year} 年数据...")
        
        # 学业熟练度
        prof_df = extract_proficiency_data(year)
        if not prof_df.empty:
            output_file = EXTRACTED_DIR / f"proficiency_{year}.parquet"
            prof_df.to_parquet(output_file, index=False)
            print(f"   ✓ 保存: {output_file.name} ({len(prof_df)} 行)")
        
        # 参与率
        part_df = extract_participation_data(year)
        if not part_df.empty:
            output_file = EXTRACTED_DIR / f"participation_{year}.parquet"
            part_df.to_parquet(output_file, index=False)
            print(f"   ✓ 保存: {output_file.name} ({len(part_df)} 行)")
    
    print(f"\n✅ 提取完成，文件保存在: {EXTRACTED_DIR}")


def main():
    parser = argparse.ArgumentParser(description="Extract ARCH data from raw files")
    parser.add_argument("--year", type=int, help="只处理特定年份")
    
    args = parser.parse_args()
    
    if args.year:
        extract_all_years([args.year])
    else:
        extract_all_years()


if __name__ == "__main__":
    main()
