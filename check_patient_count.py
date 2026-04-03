#!/usr/bin/env python
"""检查患者数量脚本"""

import os
import sys

# 配置Django设置
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'community_health.settings')

import django
django.setup()

from health_app.models import Patient, HealthRecord

print("检查数据库中的数据数量...")
print(f"患者数量: {Patient.objects.count()}")
print(f"健康记录数量: {HealthRecord.objects.count()}")
print("检查完成！")
