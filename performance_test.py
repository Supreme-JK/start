#!/usr/bin/env python
"""性能测试脚本"""

import time
import os
import sys

# 配置Django设置
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'community_health.settings')

import django

django.setup()

from health_app.data_processor import DataProcessor
from health_app.models import Patient, ChronicDisease, HealthRecord
from datetime import date


def generate_test_data():
    """生成测试数据"""
    print("正在生成测试数据...")

    # 创建多种慢病类型
    diseases = [
        "高血压", "糖尿病", "冠心病", "脑卒中", "慢性阻塞性肺疾病"
    ]
    disease_objects = []
    for disease_name in diseases:
        disease, created = ChronicDisease.objects.get_or_create(name=disease_name)
        disease_objects.append(disease)

    # 检查是否已有足够的数据
    existing_patients = Patient.objects.count()
    if existing_patients >= 1000:
        print(f"已有{existing_patients}条数据，跳过数据生成")
        return

    # 创建1000条测试数据
    import random
    for i in range(existing_patients, 1000):
        patient = Patient.objects.create(
            name=f"测试患者{i}",
            gender="男" if i % 2 == 0 else "女",
            age=50 + i % 30,
            id_card=f"11010119{i:06d}01011234",
            phone=f"13800138{i:03d}",
            address="北京市朝阳区"
        )

        # 加权随机选择慢病类型，增加高血压的概率
        # 高血压: 40%, 其他疾病各: 15%
        weights = [40, 15, 15, 15, 15]  # 对应高血压、糖尿病、冠心病、脑卒中、慢性阻塞性肺疾病
        disease_index = random.choices(range(len(disease_objects)), weights=weights)[0]
        disease = disease_objects[disease_index]

        # 根据不同慢病类型生成不同的症状和用药
        if disease.name == "高血压":
            symptoms = "头晕、头痛"
            blood_pressure = f"{130 + random.randint(0, 30)}/{80 + random.randint(0, 20)}"
            blood_sugar = f"{5.0 + random.randint(0, 20) / 10}"
            medication = "降压药"
            notes = "定期监测血压"
        elif disease.name == "糖尿病":
            symptoms = "多饮、多尿、多食"
            blood_pressure = f"{120 + random.randint(0, 20)}/{70 + random.randint(0, 15)}"
            blood_sugar = f"{6.0 + random.randint(0, 50) / 10}"
            medication = "降糖药"
            notes = "控制饮食，定期监测血糖"
        elif disease.name == "冠心病":
            symptoms = "胸闷、气短"
            blood_pressure = f"{125 + random.randint(0, 25)}/{75 + random.randint(0, 15)}"
            blood_sugar = f"{5.0 + random.randint(0, 20) / 10}"
            medication = "心脏病药"
            notes = "避免剧烈运动"
        elif disease.name == "脑卒中":
            symptoms = "肢体麻木、言语不清"
            blood_pressure = f"{140 + random.randint(0, 40)}/{90 + random.randint(0, 25)}"
            blood_sugar = f"{5.5 + random.randint(0, 25) / 10}"
            medication = "抗凝血药"
            notes = "定期复查"
        else:  # 慢性阻塞性肺疾病
            symptoms = "咳嗽、咳痰、呼吸困难"
            blood_pressure = f"{120 + random.randint(0, 20)}/{70 + random.randint(0, 15)}"
            blood_sugar = f"{5.0 + random.randint(0, 20) / 10}"
            medication = "支气管扩张剂"
            notes = "避免感染"

        HealthRecord.objects.create(
            patient=patient,
            disease=disease,
            diagnosis_date=date.today(),
            symptoms=symptoms,
            blood_pressure=blood_pressure,
            blood_sugar=blood_sugar,
            heart_rate=60 + random.randint(0, 30),
            weight=55 + random.randint(0, 30),
            height=150 + random.randint(0, 30),
            medication=medication,
            notes=notes
        )

        HealthRecord.objects.create(
            patient=patient,
            disease=disease,
            diagnosis_date=date.today(),
            symptoms="头晕、头痛",
            blood_pressure="140/90",
            blood_sugar="5.6",
            heart_rate=75,
            weight=65,
            height=170.0,
            medication="降压药",
            notes="定期监测血压"
        )

        if (i + 1) % 100 == 0:
            print(f"已生成{i + 1}条数据")

    print("测试数据生成完成！")


def test_statistics_performance():
    """测试统计数据性能"""
    print("\n测试统计数据性能...")

    # 预热
    DataProcessor.get_statistics()

    # 正式测试
    start_time = time.time()
    stats = DataProcessor.get_statistics()
    end_time = time.time()

    execution_time = end_time - start_time
    print(f"统计数据查询执行时间: {execution_time:.4f}秒")
    print(f"总记录数: {stats['total_records']}")
    print(f"慢病类型数: {len(stats['disease_distribution'])}")

    if execution_time < 2:
        print("✅ 性能测试通过：执行时间小于2秒")
    else:
        print("❌ 性能测试失败：执行时间超过2秒")

    return execution_time


def test_data_processor_performance():
    """测试数据处理性能"""
    print("\n测试数据处理性能...")

    # 获取第一个患者
    patient = Patient.objects.first()
    if not patient:
        print("❌ 没有测试数据")
        return

    # 预热
    df = DataProcessor.get_patient_data(patient.id)
    DataProcessor.generate_report(df, patient.name)

    # 正式测试
    start_time = time.time()
    df = DataProcessor.get_patient_data(patient.id)
    report = DataProcessor.generate_report(df, patient.name)
    end_time = time.time()

    execution_time = end_time - start_time
    print(f"数据处理执行时间: {execution_time:.4f}秒")
    print(f"患者姓名: {report['patient']}")
    print(f"异常数: {len(report['anomalies'])}")

    if execution_time < 1:
        print("✅ 性能测试通过：执行时间小于1秒")
    else:
        print("❌ 性能测试失败：执行时间超过1秒")

    return execution_time


def test_database_query_performance():
    """测试数据库查询性能"""
    print("\n测试数据库查询性能...")

    # 测试患者查询
    start_time = time.time()
    patients = list(Patient.objects.all())
    end_time = time.time()
    patient_query_time = end_time - start_time

    print(f"患者查询执行时间: {patient_query_time:.4f}秒")
    print(f"患者数量: {len(patients)}")

    # 测试健康记录查询
    start_time = time.time()
    records = list(HealthRecord.objects.all())
    end_time = time.time()
    record_query_time = end_time - start_time

    print(f"健康记录查询执行时间: {record_query_time:.4f}秒")
    print(f"健康记录数量: {len(records)}")

    total_time = patient_query_time + record_query_time
    if total_time < 3:
        print("✅ 数据库查询性能测试通过：总执行时间小于3秒")
    else:
        print("❌ 数据库查询性能测试失败：总执行时间超过3秒")

    return total_time


if __name__ == "__main__":
    # 生成测试数据
    generate_test_data()

    # 运行性能测试
    print("=" * 60)
    print("性能测试开始")
    print("=" * 60)

    stats_time = test_statistics_performance()
    data_processor_time = test_data_processor_performance()
    db_query_time = test_database_query_performance()

    print("=" * 60)
    print("性能测试结果汇总")
    print("=" * 60)
    print(f"统计数据查询: {stats_time:.4f}秒")
    print(f"数据处理: {data_processor_time:.4f}秒")
    print(f"数据库查询: {db_query_time:.4f}秒")
    print(f"总执行时间: {stats_time + data_processor_time + db_query_time:.4f}秒")

    # 评估整体性能
    total_time = stats_time + data_processor_time + db_query_time
    if total_time < 6:
        print("\n🎉 整体性能测试通过！")
        print("系统响应速度符合要求")
    else:
        print("\n⚠️ 整体性能测试需要优化")
        print("建议：")
        print("1. 增加数据库索引")
        print("2. 优化查询语句")
        print("3. 增加Redis缓存")