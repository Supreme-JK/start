#!/usr/bin/env python
"""项目初始化脚本"""

import os
import sys
import subprocess


def install_dependencies():
    """安装项目依赖"""
    print("正在安装依赖...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install",
                               "pandas", "openpyxl",
                               "mysqlclient", "django-redis",
                               "echarts-python"
                               ])
        print("依赖安装成功！")
    except Exception as e:
        print(f"依赖安装失败: {e}")
        sys.exit(1)


def init_database():
    """初始化数据库"""
    print("正在初始化数据库...")
    try:
        subprocess.check_call([sys.executable, "manage.py", "makemigrations", "health_app"])
        subprocess.check_call([sys.executable, "manage.py", "migrate"])
        print("数据库初始化成功！")
    except Exception as e:
        print(f"数据库初始化失败: {e}")
        sys.exit(1)


def create_superuser():
    """创建超级用户"""
    print("正在创建超级用户...")
    try:
        import django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'community_health.settings')
        django.setup()

        from django.contrib.auth.models import User
        if not User.objects.filter(username="admin").exists():
            user = User.objects.create_superuser(
                username="admin",
                email="admin@example.com",
                password="admin123"
            )
            user.save()
            print("超级用户创建成功！")
        else:
            user = User.objects.get(username="admin")
            user.set_password("admin123")
            user.save()
            print("超级用户已存在，密码已更新！")
        print("测试账号：admin / admin123")
    except Exception as e:
        print(f"超级用户创建失败: {e}")


def create_test_data():
    """创建测试数据"""
    print("正在创建测试数据...")
    try:
        import django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'community_health.settings')
        django.setup()

        from health_app.models import Patient, ChronicDisease, HealthRecord
        from datetime import date, timedelta

        # 创建慢病类型
        diseases = ["高血压", "糖尿病", "冠心病", "脑卒中", "慢性阻塞性肺疾病"]
        for disease_name in diseases:
            ChronicDisease.objects.get_or_create(name=disease_name)

        # 创建测试患者
        patients_data = [
            {"name": "张三", "gender": "男", "age": 65, "id_card": "110101195801011234", "phone": "13800138001",
             "address": "北京市朝阳区"},
            {"name": "李四", "gender": "女", "age": 58, "id_card": "110101196501012345", "phone": "13900139001",
             "address": "北京市海淀区"},
            {"name": "王五", "gender": "男", "age": 72, "id_card": "110101195101013456", "phone": "13700137001",
             "address": "北京市西城区"},
            {"name": "赵六", "gender": "女", "age": 45, "id_card": "110101197801014567", "phone": "13600136001",
             "address": "北京市东城区"},
            {"name": "钱七", "gender": "男", "age": 52, "id_card": "110101197101015678", "phone": "13500135001",
             "address": "北京市丰台区"},
        ]

        # 为每个患者创建健康记录
        for i, patient_data in enumerate(patients_data):
            patient, created = Patient.objects.get_or_create(**patient_data)
            if created:
                for j in range(3):
                    disease_index = (i + j) % len(diseases)
                    disease = ChronicDisease.objects.all()[disease_index]
                    diagnosis_date = date.today() - timedelta(days=j * 30)
                    blood_pressure = f"{130 + j * 5}/{80 + j * 3}"
                    blood_sugar = f"{5.0 + j * 0.5}"

                    HealthRecord.objects.create(
                        patient=patient,
                        disease=disease,
                        diagnosis_date=diagnosis_date,
                        symptoms="头晕、头痛" if j == 0 else "疲劳、乏力" if j == 1 else "胸闷、气短",
                        blood_pressure=blood_pressure,
                        blood_sugar=blood_sugar,
                        heart_rate=70 + j * 5,
                        weight=65 + j * 2,
                        height=170.0,
                        medication="降压药" if disease_index == 0 else "降糖药" if disease_index == 1 else "心脏病药",
                        notes=f"定期监测{disease.name}指标"
                    )

        print("测试数据创建成功！")
    except Exception as e:
        print(f"测试数据创建失败: {e}")


if __name__ == "__main__":
    # 切换到项目目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # 安装依赖
    install_dependencies()

    # 初始化数据库
    init_database()

    # 创建超级用户
    create_superuser()

    # 创建测试数据
    create_test_data()

    print("\n项目初始化完成！")
    print("请运行：python manage.py runserver")
    print("然后访问：http://127.0.0.1:8000")
    print("后台管理：http://127.0.0.1:8000/admin")
    print("测试账号：admin / admin123")