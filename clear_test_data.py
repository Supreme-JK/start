#!/usr/bin/env python
"""清除测试数据脚本"""

import os
import sys

# 配置Django设置
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'community_health.settings')

import django

django.setup()

from health_app.models import Patient, ChronicDisease, HealthRecord, HealthAnalysis


def clear_test_data():
    """清除测试数据"""
    print("正在清除测试数据...")

    try:
        # 清除健康分析记录
        health_analyses_deleted = HealthAnalysis.objects.count()
        HealthAnalysis.objects.all().delete()
        print(f"已清除 {health_analyses_deleted} 条健康分析记录")

        # 清除健康记录
        health_records_deleted = HealthRecord.objects.count()
        HealthRecord.objects.all().delete()
        print(f"已清除 {health_records_deleted} 条健康记录")

        # 清除患者记录
        patients_deleted = Patient.objects.count()
        Patient.objects.all().delete()
        print(f"已清除 {patients_deleted} 条患者记录")

        # 保留慢病类型，因为这些是基础数据
        print("保留慢病类型数据")

        print("\n测试数据清除完成！")
        print("现在可以运行 performance_test.py 重新生成测试数据")

    except Exception as e:
        print(f"清除数据失败: {e}")


if __name__ == "__main__":
    clear_test_data()