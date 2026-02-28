#!/usr/bin/env python3
"""
ARCH Data Pipeline Runner
一键运行完整ETL流程

Usage:
    python run_pipeline.py           # 运行完整管道
    python run_pipeline.py --step extract   # 只运行提取步骤
    python run_pipeline.py --validate-only  # 只运行验证
"""

import argparse
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple
import yaml

# 管道步骤定义
PIPELINE_STEPS: List[Tuple[str, str]] = [
    ("extract_arch.py", "📥 数据提取"),
    ("transform.py", "🔧 数据转换"),
    ("load.py", "💾 数据加载"),
    ("validate.py", "✅ 质量验证"),
]

SCRIPT_DIR = Path(__file__).parent / "scripts"
PROJECT_ROOT = Path(__file__).parent


def run_step(script_name: str, description: str) -> bool:
    """运行单个脚本步骤"""
    script_path = SCRIPT_DIR / script_name
    
    if not script_path.exists():
        print(f"\n⚠️  脚本不存在: {script_path}")
        print(f"   跳过: {description}")
        return True  # 跳过不存在的脚本，不中断管道
    
    print(f"\n{'='*70}")
    print(f"{description}: {script_name}")
    print('='*70)
    
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        capture_output=False
    )
    
    if result.returncode != 0:
        print(f"\n❌ {description} 失败 (exit code: {result.returncode})")
        return False
    
    print(f"✓ {description} 完成")
    return True


def validate_only() -> bool:
    """只运行数据验证"""
    script_path = SCRIPT_DIR / "validate.py"
    if not script_path.exists():
        print("❌ 验证脚本不存在")
        return False
    
    result = subprocess.run([sys.executable, str(script_path)], cwd=PROJECT_ROOT)
    return result.returncode == 0


def check_prerequisites() -> bool:
    """检查前置条件"""
    print("🔍 检查前置条件...")
    
    # 检查数据目录
    data_dir = PROJECT_ROOT / "data" / "raw" / "arch"
    if not data_dir.exists():
        print(f"\n⚠️  数据目录不存在: {data_dir}")
        print("    请手动下载ARCH数据到该目录")
        print("    结构: data/raw/arch/{year}/*.xlsx")
        return False
    
    # 检查是否有数据文件
    excel_files = list(data_dir.rglob("*.xlsx")) + list(data_dir.rglob("*.xls"))
    if not excel_files:
        print(f"\n⚠️  未找到Excel数据文件")
        print(f"    目录: {data_dir}")
        return False
    
    print(f"✓ 找到 {len(excel_files)} 个Excel文件")
    return True


def load_config():
    """加载配置文件"""
    config_path = PROJECT_ROOT / "config.yaml"
    if config_path.exists():
        with open(config_path) as f:
            return yaml.safe_load(f)
    return {}


def main():
    parser = argparse.ArgumentParser(
        description="ARCH Data Pipeline Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_pipeline.py                    # 运行完整管道
  python run_pipeline.py --step extract     # 只运行提取步骤
  python run_pipeline.py --validate-only    # 只运行验证
  python run_pipeline.py --skip-extract     # 跳过提取步骤
        """
    )
    
    parser.add_argument(
        "--step",
        choices=["extract", "transform", "load", "validate"],
        help="只运行特定步骤"
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="只运行数据验证"
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="跳过提取步骤（如果原始数据没变）"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="强制运行，忽略前置检查"
    )
    
    args = parser.parse_args()
    
    # 只运行验证
    if args.validate_only:
        success = validate_only()
        sys.exit(0 if success else 1)
    
    # 检查前置条件
    if not args.force and not check_prerequisites():
        print("\n💡 提示: 使用 --force 跳过检查（如果你确定数据已准备好）")
        sys.exit(1)
    
    # 加载配置
    config = load_config()
    print(f"✓ 配置加载完成")
    
    # 确定要运行的步骤
    steps_to_run = PIPELINE_STEPS
    
    if args.step:
        # 只运行指定步骤
        step_map = {
            "extract": "extract_arch.py",
            "transform": "transform.py",
            "load": "load.py",
            "validate": "validate.py"
        }
        target_script = step_map.get(args.step)
        steps_to_run = [(s, d) for s, d in PIPELINE_STEPS if s == target_script]
    
    elif args.skip_extract:
        # 跳过提取
        steps_to_run = [(s, d) for s, d in PIPELINE_STEPS if s != "extract_arch.py"]
    
    # 执行管道
    print(f"\n🚀 启动ARCH数据管道")
    print(f"   步骤: {', '.join([d for _, d in steps_to_run])}")
    
    for script, desc in steps_to_run:
        if not run_step(script, desc):
            print(f"\n{'='*70}")
            print("❌ 管道中断 - 修复问题后重新运行")
            print('='*70)
            sys.exit(1)
    
    # 成功完成
    print(f"\n{'='*70}")
    print("✅ 管道运行成功！")
    print('='*70)
    print(f"\n📊 输出文件:")
    print(f"   数据库: data/arch_pipeline.db")
    print(f"   JSON:   output/")
    
    # 列出输出文件
    output_dir = PROJECT_ROOT / "output"
    if output_dir.exists():
        json_files = list(output_dir.glob("*.json"))
        for f in sorted(json_files):
            size = f.stat().st_size / 1024  # KB
            print(f"      - {f.name} ({size:.1f} KB)")
    
    print(f"\n💡 下一步:")
    print(f"   1. 检查输出文件是否正确")
    print(f"   2. 将 output/ 目录复制到前端项目的 public/ 目录")
    print(f"   3. 运行前端: npm run dev")


if __name__ == "__main__":
    main()
