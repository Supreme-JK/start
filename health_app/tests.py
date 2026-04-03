"""健康应用测试模块"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Patient, ChronicDisease, HealthRecord
from .data_processor import DataProcessor
import pandas as pd
from datetime import date, timedelta


class DataProcessorTestCase(TestCase):
    """数据处理模块测试"""

    def setUp(self):
        """设置测试数据"""
        # 创建测试患者
        self.patient = Patient.objects.create(
            name="测试患者",
            gender="男",
            age=60,
            id_card="110101196001011234",
            phone="13800138000",
            address="北京市朝阳区"
        )

        # 创建慢病类型
        self.disease = ChronicDisease.objects.create(name="高血压")

        # 创建健康记录
        for i in range(3):
            HealthRecord.objects.create(
                patient=self.patient,
                disease=self.disease,
                diagnosis_date=date.today() - timedelta(days=i * 30),
                symptoms="头晕、头痛",
                blood_pressure=f"140/{90 - i * 2}",
                blood_sugar=f"5.6",
                heart_rate=75 + i * 2,
                weight=65 + i,
                height=170.0,
                medication="降压药",
                notes="定期监测血压"
            )

    def test_get_patient_data(self):
        """测试获取患者数据"""
        df = DataProcessor.get_patient_data(self.patient.id)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 3)

    def test_clean_data(self):
        """测试数据清洗"""
        df = DataProcessor.get_patient_data(self.patient.id)
        cleaned_df = DataProcessor.clean_data(df)
        self.assertIsInstance(cleaned_df, pd.DataFrame)
        self.assertIn('systolic', cleaned_df.columns)
        self.assertIn('diastolic', cleaned_df.columns)

    def test_analyze_data(self):
        """测试数据分析"""
        df = DataProcessor.get_patient_data(self.patient.id)
        cleaned_df = DataProcessor.clean_data(df)
        analysis = DataProcessor.analyze_data(cleaned_df)
        self.assertIsInstance(analysis, dict)
        self.assertIn('blood_pressure', analysis)

    def test_detect_anomalies(self):
        """测试异常值检测"""
        df = DataProcessor.get_patient_data(self.patient.id)
        cleaned_df = DataProcessor.clean_data(df)
        anomalies = DataProcessor.detect_anomalies(cleaned_df)
        self.assertIsInstance(anomalies, list)

    def test_generate_report(self):
        """测试生成报告"""
        df = DataProcessor.get_patient_data(self.patient.id)
        report = DataProcessor.generate_report(df, self.patient.name)
        self.assertIsInstance(report, dict)
        self.assertIn('patient', report)
        self.assertIn('anomalies', report)
        self.assertIn('recommendations', report)

    def test_get_statistics(self):
        """测试获取统计数据"""
        stats = DataProcessor.get_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_records', stats)
        self.assertIn('disease_distribution', stats)


class ViewTestCase(TestCase):
    """视图测试"""

    def setUp(self):
        """设置测试数据"""
        # 创建超级用户
        self.user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )

        # 登录
        self.client.login(username="admin", password="admin123")

        # 创建测试患者
        self.patient = Patient.objects.create(
            name="测试患者",
            gender="男",
            age=60,
            id_card="110101196001011234",
            phone="13800138000",
            address="北京市朝阳区"
        )

        # 创建慢病类型
        self.disease = ChronicDisease.objects.create(name="高血压")

    def test_index_view(self):
        """测试首页视图"""
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "系统概览")

    def test_patient_list_view(self):
        """测试患者列表视图"""
        response = self.client.get(reverse('patient_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "患者管理")

    def test_record_list_view(self):
        """测试健康记录列表视图"""
        response = self.client.get(reverse('record_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "健康记录管理")

    def test_dashboard_view(self):
        """测试仪表盘视图"""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "数据可视化仪表盘")

    def test_patient_analysis_view(self):
        """测试患者分析视图"""
        response = self.client.get(reverse('patient_analysis', args=[self.patient.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "患者健康分析")

    def test_export_data_view(self):
        """测试数据导出视图"""
        response = self.client.get(reverse('export_data'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


class PerformanceTestCase(TestCase):
    """性能测试"""

    def setUp(self):
        """设置测试数据"""
        # 创建测试数据
        disease = ChronicDisease.objects.create(name="高血压")

        # 创建1000条测试数据
        for i in range(1000):
            patient = Patient.objects.create(
                name=f"测试患者{i}",
                gender="男" if i % 2 == 0 else "女",
                age=50 + i % 30,
                id_card=f"11010119{i:06d}01011234",
                phone=f"13800138{i:03d}",
                address="北京市朝阳区"
            )

            HealthRecord.objects.create(
                patient=patient,
                disease=disease,
                diagnosis_date=date.today(),
                symptoms="头晕、头痛",
                blood_pressure="140/90",
                blood_sugar="5.6",
                medication="降压药",
                notes="定期监测血压"
            )

    def test_statistics_performance(self):
        """测试统计数据性能"""
        import time
        start_time = time.time()
        stats = DataProcessor.get_statistics()
        end_time = time.time()
        execution_time = end_time - start_time
        print(f"统计数据执行时间: {execution_time:.4f}秒")
        self.assertLess(execution_time, 5)  # 确保执行时间小于5秒

    def test_data_processor_performance(self):
        """测试数据处理性能"""
        import time
        patient = Patient.objects.first()
        start_time = time.time()
        df = DataProcessor.get_patient_data(patient.id)
        report = DataProcessor.generate_report(df, patient.name)
        end_time = time.time()
        execution_time = end_time - start_time
        print(f"数据处理执行时间: {execution_time:.4f}秒")
        self.assertLess(execution_time, 2)  # 确保执行时间小于2秒