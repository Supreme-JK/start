"""健康应用数据模型"""

from django.db import models
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType


class CustomUser(User):
    """自定义用户模型"""
    ROLE_CHOICES = [
        ('admin', '管理员'),
        ('doctor', '医生'),
        ('nurse', '护士'),
        ('staff', '工作人员'),
    ]
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES, default='staff')
    department = models.CharField('部门', max_length=100, blank=True)
    # 医生个人信息字段
    gender = models.CharField('性别', max_length=10, choices=[('男', '男'), ('女', '女')], blank=True)
    age = models.IntegerField('年龄', blank=True, null=True)
    phone = models.CharField('联系电话', max_length=15, blank=True)
    title = models.CharField('职称', max_length=100, blank=True)
    specialty = models.CharField('专业', max_length=100, blank=True)
    education = models.CharField('学历', max_length=100, blank=True)
    work_years = models.IntegerField('工作年限', blank=True, null=True)
    bio = models.TextField('个人简介', blank=True)
    # avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'


class Patient(models.Model):
    """患者信息模型"""
    name = models.CharField('姓名', max_length=100)
    gender = models.CharField('性别', max_length=10, choices=[('男', '男'), ('女', '女')])
    age = models.IntegerField('年龄')
    id_card = models.CharField('身份证号', max_length=18, unique=True)
    phone = models.CharField('联系电话', max_length=15)
    address = models.CharField('地址', max_length=200)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '患者信息'
        verbose_name_plural = '患者信息'


class ChronicDisease(models.Model):
    """慢病类型模型"""
    name = models.CharField('慢病名称', max_length=100, unique=True)
    description = models.TextField('描述', blank=True)
    risk_level = models.IntegerField('风险等级', choices=[(1, '低风险'), (2, '中风险'), (3, '高风险')], default=1)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '慢病类型'
        verbose_name_plural = '慢病类型'


class HealthRecord(models.Model):
    """健康记录模型"""
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='患者')
    disease = models.ForeignKey(ChronicDisease, on_delete=models.CASCADE, verbose_name='慢病类型')
    diagnosis_date = models.DateField('诊断日期')
    symptoms = models.TextField('症状', blank=True)
    blood_pressure = models.CharField('血压', max_length=20, blank=True)
    blood_sugar = models.CharField('血糖', max_length=20, blank=True)
    heart_rate = models.IntegerField('心率', blank=True, null=True)
    weight = models.FloatField('体重(kg)', blank=True, null=True)
    height = models.FloatField('身高(cm)', blank=True, null=True)
    medication = models.TextField('用药情况', blank=True)
    notes = models.TextField('备注', blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='记录人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_abnormal = models.BooleanField('是否异常', default=False)
    abnormal_reason = models.TextField('异常原因', blank=True)

    def __str__(self):
        return f'{self.patient.name} - {self.disease.name}'

    class Meta:
        verbose_name = '健康记录'
        verbose_name_plural = '健康记录'


class HealthAnalysis(models.Model):
    """健康分析模型"""
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='患者')
    analysis_date = models.DateField('分析日期', auto_now_add=True)
    blood_pressure_trend = models.JSONField('血压趋势', blank=True, null=True)
    blood_sugar_trend = models.JSONField('血糖趋势', blank=True, null=True)
    abnormal_detected = models.BooleanField('检测到异常', default=False)
    abnormal_items = models.JSONField('异常项目', blank=True, null=True)
    recommendations = models.TextField('建议', blank=True)

    def __str__(self):
        return f'{self.patient.name} - {self.analysis_date}'

    class Meta:
        verbose_name = '健康分析'
        verbose_name_plural = '健康分析'