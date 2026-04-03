"""数据处理模块"""

import pandas as pd
import numpy as np
from datetime import datetime
from .models import HealthRecord, Patient, ChronicDisease


class DataProcessor:
    """数据处理类"""

    @staticmethod
    def get_patient_data(patient_id):
        """获取患者数据"""
        records = HealthRecord.objects.filter(patient_id=patient_id).order_by('diagnosis_date')
        data = []
        for record in records:
            data.append({
                'date': record.diagnosis_date,
                'blood_pressure': record.blood_pressure,
                'blood_sugar': record.blood_sugar,
                'heart_rate': record.heart_rate,
                'weight': record.weight,
                'height': record.height,
                'disease': record.disease.name,
                'symptoms': record.symptoms
            })
        return pd.DataFrame(data)

    @staticmethod
    def clean_data(df):
        """数据清洗"""
        # 处理空值
        df = df.fillna('')

        # 处理血压数据
        def parse_blood_pressure(bp):
            if isinstance(bp, str) and '/' in bp:
                try:
                    systolic, diastolic = bp.split('/')
                    return float(systolic), float(diastolic)
                except:
                    return None, None
            return None, None

        if 'blood_pressure' in df.columns:
            df[['systolic', 'diastolic']] = df['blood_pressure'].apply(
                lambda x: pd.Series(parse_blood_pressure(x))
            )

        # 处理血糖数据
        if 'blood_sugar' in df.columns:
            df['blood_sugar'] = pd.to_numeric(df['blood_sugar'], errors='coerce')

        # 处理心率数据
        if 'heart_rate' in df.columns:
            df['heart_rate'] = pd.to_numeric(df['heart_rate'], errors='coerce')

        # 处理体重数据
        if 'weight' in df.columns:
            df['weight'] = pd.to_numeric(df['weight'], errors='coerce')

        # 处理身高数据
        if 'height' in df.columns:
            df['height'] = pd.to_numeric(df['height'], errors='coerce')

        # 计算BMI
        if 'weight' in df.columns and 'height' in df.columns:
            df['bmi'] = df.apply(
                lambda row: row['weight'] / ((row['height'] / 100) ** 2) if row['weight'] and row['height'] else None,
                axis=1)

        return df
    @staticmethod
    def analyze_data(df):
        """数据分析"""
        analysis = {}

        # 基本统计
        if 'systolic' in df.columns:
            analysis['blood_pressure'] = {
                'mean_systolic': df['systolic'].mean(),
                'mean_diastolic': df['diastolic'].mean(),
                'max_systolic': df['systolic'].max(),
                'min_systolic': df['systolic'].min(),
                'std_systolic': df['systolic'].std()
            }

        if 'blood_sugar' in df.columns:
            analysis['blood_sugar'] = {
                'mean': df['blood_sugar'].mean(),
                'max': df['blood_sugar'].max(),
                'min': df['blood_sugar'].min(),
                'std': df['blood_sugar'].std()
            }

        if 'heart_rate' in df.columns:
            analysis['heart_rate'] = {
                'mean': df['heart_rate'].mean(),
                'max': df['heart_rate'].max(),
                'min': df['heart_rate'].min(),
                'std': df['heart_rate'].std()
            }

        if 'bmi' in df.columns:
            analysis['bmi'] = {
                'mean': df['bmi'].mean(),
                'max': df['bmi'].max(),
                'min': df['bmi'].min()
            }

            # 趋势分析
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])

                # 处理重复日期的情况
                if df['date'].duplicated().any():
                    # 添加计数器使索引唯一
                    df['unique_date'] = df['date'] + pd.to_timedelta(df.groupby('date').cumcount(), unit='s')
                    time_series_df = df.set_index('unique_date')
                else:
                    time_series_df = df.set_index('date')

                analysis['time_series'] = time_series_df.to_dict('index')

                # 计算趋势（使用原始日期列）
                if 'systolic' in df.columns:
                    # 对重复日期的数据进行平均
                    systolic_trend = df.groupby('date')['systolic'].mean().rolling(window=3).mean()
                    analysis['blood_pressure_trend'] = systolic_trend.to_dict()
                if 'blood_sugar' in df.columns:
                    # 对重复日期的数据进行平均
                    blood_sugar_trend = df.groupby('date')['blood_sugar'].mean().rolling(window=3).mean()
                    analysis['blood_sugar_trend'] = blood_sugar_trend.to_dict()
                if 'heart_rate' in df.columns:
                    # 对重复日期的数据进行平均
                    heart_rate_trend = df.groupby('date')['heart_rate'].mean().rolling(window=3).mean()
                    analysis['heart_rate_trend'] = heart_rate_trend.to_dict()
                if 'bmi' in df.columns:
                    # 对重复日期的数据进行平均
                    bmi_trend = df.groupby('date')['bmi'].mean().rolling(window=3).mean()
                    analysis['bmi_trend'] = bmi_trend.to_dict()

        # 相关性分析
        numeric_columns = ['systolic', 'diastolic', 'blood_sugar', 'heart_rate', 'weight', 'height', 'bmi']
        available_columns = [col for col in numeric_columns if col in df.columns]
        if len(available_columns) > 1:
            correlation_matrix = df[available_columns].corr()
            analysis['correlation'] = correlation_matrix.to_dict()
        return analysis

    @staticmethod
    def detect_anomalies(df):
        """异常值检测"""
        anomalies = []

        # 血压异常检测
        if 'systolic' in df.columns:
            q1 = df['systolic'].quantile(0.25)
            q3 = df['systolic'].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            for idx, row in df.iterrows():
                if not pd.isna(row['systolic']):
                    if row['systolic'] < lower_bound or row['systolic'] > upper_bound:
                        anomalies.append({
                            'type': 'blood_pressure',
                            'value': row['systolic'],
                            'date': row['date'],
                            'reason': '血压异常'
                        })

        # 血糖异常检测
        if 'blood_sugar' in df.columns:
            q1 = df['blood_sugar'].quantile(0.25)
            q3 = df['blood_sugar'].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            for idx, row in df.iterrows():
                if not pd.isna(row['blood_sugar']):
                    if row['blood_sugar'] < lower_bound or row['blood_sugar'] > upper_bound:
                        anomalies.append({
                            'type': 'blood_sugar',
                            'value': row['blood_sugar'],
                            'date': row['date'],
                            'reason': '血糖异常'
                        })

        # 心率异常检测
        if 'heart_rate' in df.columns:
            q1 = df['heart_rate'].quantile(0.25)
            q3 = df['heart_rate'].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            for idx, row in df.iterrows():
                if not pd.isna(row['heart_rate']):
                    if row['heart_rate'] < lower_bound or row['heart_rate'] > upper_bound:
                        anomalies.append({
                            'type': 'heart_rate',
                            'value': row['heart_rate'],
                            'date': row['date'],
                            'reason': '心率异常'
                        })

        # BMI异常检测
        if 'bmi' in df.columns:
            for idx, row in df.iterrows():
                if not pd.isna(row['bmi']):
                    if row['bmi'] < 18.5:
                        anomalies.append({
                            'type': 'bmi',
                            'value': row['bmi'],
                            'date': row['date'],
                            'reason': '体重过轻'
                        })
                    elif row['bmi'] > 24:
                        anomalies.append({
                            'type': 'bmi',
                            'value': row['bmi'],
                            'date': row['date'],
                            'reason': '超重或肥胖'
                        })

        return anomalies

    @staticmethod
    def generate_report(df, patient_name):
        """生成分析报告"""
        cleaned_df = DataProcessor.clean_data(df)
        analysis = DataProcessor.analyze_data(cleaned_df)
        anomalies = DataProcessor.detect_anomalies(cleaned_df)

        report = {
            'patient': patient_name,
            'analysis_date': datetime.now().strftime('%Y-%m-%d'),
            'basic_stats': analysis,
            'anomalies': anomalies,
            'recommendations': DataProcessor.generate_recommendations(anomalies)
        }

        return report

    @staticmethod
    def generate_recommendations(anomalies):
        """生成建议"""
        recommendations = []

        if any(a['type'] == 'blood_pressure' for a in anomalies):
            recommendations.append('建议定期监测血压，保持健康的生活方式')

        if any(a['type'] == 'blood_sugar' for a in anomalies):
            recommendations.append('建议控制饮食，定期监测血糖')

        if not recommendations:
            recommendations.append('各项指标正常，继续保持健康的生活方式')

        return recommendations

    @staticmethod
    def analyze_patient_data(patient_id):
        """分析患者数据"""
        # 获取患者数据
        df = DataProcessor.get_patient_data(patient_id)
        if df.empty:
            return

        # 生成分析报告
        patient = Patient.objects.get(id=patient_id)
        DataProcessor.generate_report(df, patient.name)

    @staticmethod
    def get_statistics():
        """获取整体统计数据"""
        from django.db.models import Count, Q

        # 使用数据库聚合查询，避免N+1问题
        stats = {
            'total_records': HealthRecord.objects.count(),
            'disease_distribution': {},
            'gender_distribution': {},
            'age_distribution': {}
        }
        # 疾病分布 - 使用数据库聚合
        disease_stats = HealthRecord.objects.values('disease__name').annotate(count=Count('id'))
        stats['disease_distribution'] = {item['disease__name']: item['count'] for item in disease_stats}

        # 性别分布 - 使用数据库聚合
        gender_stats = HealthRecord.objects.values('patient__gender').annotate(count=Count('id'))
        stats['gender_distribution'] = {item['patient__gender']: item['count'] for item in gender_stats}

        # 年龄分布 - 使用数据库聚合
        # 0-40岁
        age_0_40 = HealthRecord.objects.filter(patient__age__lte=40).count()
        # 41-60岁
        age_41_60 = HealthRecord.objects.filter(Q(patient__age__gt=40) & Q(patient__age__lte=60)).count()
        # 61-80岁
        age_61_80 = HealthRecord.objects.filter(Q(patient__age__gt=60) & Q(patient__age__lte=80)).count()
        # 81岁以上
        age_81_plus = HealthRecord.objects.filter(patient__age__gt=80).count()

        stats['age_distribution'] = {
            '0-40': age_0_40,
            '41-60': age_41_60,
            '61-80': age_61_80,
            '81+': age_81_plus
        }


        return stats