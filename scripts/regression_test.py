#!/usr/bin/env python3
"""
回归测试脚本 — Skill 评审与优化
每次修改后自动跑样例验证，确保核心功能不退化

用法：
    python scripts/regression_test.py

退出码：
    0 = 全部通过
    1 = 有失败
"""

import sys
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from materialize_samples import materialize_samples

# 获取脚本所在目录
SCRIPT_DIR = Path(__file__).parent.resolve()
SKILL_DIR = SCRIPT_DIR.parent
SAMPLES_DIR = SKILL_DIR / "samples"
VALIDATE_SCRIPT = SKILL_DIR / "scripts" / "validate_skill.py"

# 此校验器输出结构门禁与退出码，没有量化评分。
TEST_CASES = [
    {"name": "good-skill 没有阻断项", "path": SAMPLES_DIR / "good-skill", "expected_exit": 0},
    {"name": "bad-skill 必须被阻断", "path": SAMPLES_DIR / "bad-skill", "expected_exit": 1},
    {"name": "sample-skill 没有阻断项", "path": SAMPLES_DIR / "sample-skill", "expected_exit": 0},
]

def run_test(test_case: dict) -> dict:
    """运行单个测试用例"""
    result = {
        "name": test_case["name"],
        "passed": True,
        "message": "",
    }
    
    skill_path = test_case["path"]
    
    # 检查路径存在
    if not skill_path.exists():
        result["passed"] = False
        result["message"] = f"路径不存在: {skill_path}"
        return result
    
    # 调用 validate_skill.py
    try:
        cmd = [sys.executable, str(VALIDATE_SCRIPT), str(skill_path)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        expected = test_case["expected_exit"]
        if proc.returncode != expected:
            result["passed"] = False
            result["message"] = f"预期退出码={expected}，实际={proc.returncode}"
        else:
            result["message"] = "通过"

    except subprocess.TimeoutExpired:
        result["passed"] = False
        result["message"] = "超时（>30秒）"
    except Exception as e:
        result["passed"] = False
        result["message"] = f"异常: {str(e)}"
    
    return result

def main():
    print("=" * 60)
    print("Skill 评审与优化 — 回归测试")
    print("=" * 60)
    print()
    
    all_passed = True
    results = []
    
    with TemporaryDirectory(prefix="solo-sample-regression-") as temp:
        samples = materialize_samples(Path(temp) / "fixtures")
        for test_case in TEST_CASES:
            print(f"运行: {test_case['name']}...")
            result = run_test({**test_case, "path": samples[test_case["path"].name]})
            results.append(result)

            if result["passed"]:
                print(f"  ✓ {result['message']}")
            else:
                print(f"  ✗ {result['message']}")
                all_passed = False
            print()
    
    print("=" * 60)
    print(f"总计: {len(results)} 个测试")
    passed_count = sum(1 for r in results if r["passed"])
    print(f"通过: {passed_count} / {len(results)}")
    print("=" * 60)
    
    if all_passed:
        print("\n✓ 全部通过")
        sys.exit(0)
    else:
        print("\n✗ 有失败")
        sys.exit(1)

if __name__ == "__main__":
    main()
