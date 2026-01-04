"""
运行性能测试的简化脚本
"""
import os
import sys

# 添加backend到路径
backend_path = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, backend_path)

# 导入测试类
from tests.performance.test_large_maze import TestLargeMazePerformance

if __name__ == "__main__":
    print("\n🚀 开始性能测试...")
    print("="*80)
    
    tester = TestLargeMazePerformance()
    
    # 运行性能对比测试
    tester.test_performance_comparison_all_sizes()
    
    print("\n✅ 性能测试完成!")
