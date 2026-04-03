"""健康应用视图"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Patient, ChronicDisease, HealthRecord, HealthAnalysis
from .data_processor import DataProcessor
import pandas as pd
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.cache import cache


@login_required
def index(request):
    """首页"""
    # 尝试从缓存获取统计数据
    stats = cache.get('health_stats')
    if not stats:
        # 生成统计数据
        stats = DataProcessor.get_statistics()
        # 缓存30分钟
        cache.set('health_stats', stats, 30 * 60)

    # 限制显示数量，避免加载过多数据
    patients = Patient.objects.all()[:20]  # 只显示前20个患者
    records = HealthRecord.objects.select_related('patient', 'disease')[:20]  # 只显示前20条记录，预加载关联数据
    # 计算总患者数和总健康记录数
    total_patients = Patient.objects.count()
    total_records = HealthRecord.objects.count()

    return render(request, 'health_app/index.html', {
        'patients': patients,
        'records': records,
        'stats': stats,
        'total_patients': total_patients,
        'total_records': total_records
    })
from django.core.paginator import Paginator

@login_required
def patient_list(request):
    """患者列表"""
    # 获取所有患者
    patients_list = Patient.objects.all()
    # 分页，每页20条
    paginator = Paginator(patients_list, 20)
    # 获取当前页码
    page = request.GET.get('page', 1)
    # 获取当前页的数据
    patients = paginator.get_page(page)
    return render(request, 'health_app/patient_list.html', {'patients': patients})

@login_required
def patient_add(request):
    """添加患者"""
    if request.method == 'POST':
        name = request.POST.get('name')
        gender = request.POST.get('gender')
        age = request.POST.get('age')
        id_card = request.POST.get('id_card')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        patient = Patient(
            name=name,
            gender=gender,
            age=age,
            id_card=id_card,
            phone=phone,
            address=address,
            created_by=request.user
        )
        patient.save()
        messages.success(request, '患者添加成功！')
        # 清除缓存
        cache.delete('health_stats')
        return redirect('patient_list')
    return render(request, 'health_app/patient_add.html')

@login_required
def patient_edit(request, pk):
    """编辑患者"""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.name = request.POST.get('name')
        patient.gender = request.POST.get('gender')
        patient.age = request.POST.get('age')
        patient.id_card = request.POST.get('id_card')
        patient.phone = request.POST.get('phone')
        patient.address = request.POST.get('address')
        patient.save()
        messages.success(request, '患者信息更新成功！')
        # 清除缓存
        cache.delete('health_stats')
        return redirect('patient_list')
    return render(request, 'health_app/patient_edit.html', {'patient': patient})

@login_required
def patient_delete(request, pk):
    """删除患者"""
    patient = get_object_or_404(Patient, pk=pk)
    patient.delete()
    messages.success(request, '患者删除成功！')
    # 清除缓存
    cache.delete('health_stats')
    return redirect('patient_list')

@login_required
def record_list(request):
    """健康记录列表"""
    # 预加载关联数据，减少N+1查询
    records_list = HealthRecord.objects.select_related('patient', 'disease')
    # 分页，每页20条
    paginator = Paginator(records_list, 20)
    # 获取当前页码
    page = request.GET.get('page', 1)
    # 获取当前页的数据
    records = paginator.get_page(page)
    return render(request, 'health_app/record_list.html', {'records': records})

@login_required
def record_add(request):
    """添加健康记录"""
    if request.method == 'POST':
        patient_id = request.POST.get('patient')
        disease_id = request.POST.get('disease')
        diagnosis_date = request.POST.get('diagnosis_date')
        symptoms = request.POST.get('symptoms')
        blood_pressure = request.POST.get('blood_pressure')
        blood_sugar = request.POST.get('blood_sugar')
        heart_rate = request.POST.get('heart_rate')
        weight = request.POST.get('weight')
        height = request.POST.get('height')
        medication = request.POST.get('medication')
        notes = request.POST.get('notes')
        patient = get_object_or_404(Patient, pk=patient_id)
        disease = get_object_or_404(ChronicDisease, pk=disease_id)
        # 创建健康记录
        record = HealthRecord(
            patient=patient,
            disease=disease,
            diagnosis_date=diagnosis_date,
            symptoms=symptoms,
            blood_pressure=blood_pressure,
            blood_sugar=blood_sugar,
            heart_rate=heart_rate if heart_rate else None,
            weight=float(weight) if weight else None,
            height=float(height) if height else None,
            medication=medication,
            notes=notes,
            created_by=request.user
        )
        record.save()
        # 自动分析数据
        DataProcessor.analyze_patient_data(patient.id)
        messages.success(request, '健康记录添加成功！')
        # 清除缓存
        cache.delete('health_stats')
        return redirect('record_list')
    patients = Patient.objects.all()
    diseases = ChronicDisease.objects.all()
    return render(request, 'health_app/record_add.html', {
        'patients': patients,
        'diseases': diseases
    })

@login_required
def record_edit(request, pk):
    """编辑健康记录"""
    record = get_object_or_404(HealthRecord, pk=pk)
    if request.method == 'POST':
        patient_id = request.POST.get('patient')
        disease_id = request.POST.get('disease')
        diagnosis_date = request.POST.get('diagnosis_date')
        symptoms = request.POST.get('symptoms')
        blood_pressure = request.POST.get('blood_pressure')
        blood_sugar = request.POST.get('blood_sugar')
        heart_rate = request.POST.get('heart_rate')
        weight = request.POST.get('weight')
        height = request.POST.get('height')
        medication = request.POST.get('medication')
        notes = request.POST.get('notes')
        patient = get_object_or_404(Patient, pk=patient_id)
        disease = get_object_or_404(ChronicDisease, pk=disease_id)
        # 更新健康记录
        record.patient = patient
        record.disease = disease
        record.diagnosis_date = diagnosis_date
        record.symptoms = symptoms
        record.blood_pressure = blood_pressure
        record.blood_sugar = blood_sugar
        record.heart_rate = heart_rate if heart_rate else None
        record.weight = float(weight) if weight else None
        record.height = float(height) if height else None
        record.medication = medication
        record.notes = notes
        record.save()
        # 重新分析数据
        DataProcessor.analyze_patient_data(patient.id)
        messages.success(request, '健康记录更新成功！')
        # 清除缓存
        cache.delete('health_stats')
        return redirect('record_list')
    patients = Patient.objects.all()
    diseases = ChronicDisease.objects.all()
    return render(request, 'health_app/record_edit.html', {
        'record': record,
        'patients': patients,
        'diseases': diseases
    })

@login_required
def record_delete(request, pk):
    """删除健康记录"""
    record = get_object_or_404(HealthRecord, pk=pk)
    patient_id = record.patient.id
    record.delete()
    # 重新分析数据
    DataProcessor.analyze_patient_data(patient_id)
    messages.success(request, '健康记录删除成功！')
    # 清除缓存
    cache.delete('health_stats')
    return redirect('record_list')

@login_required
def export_data(request):
    """导出数据为Excel"""
    # 准备数据
    records = HealthRecord.objects.all()
    data = []
    for record in records:
        data.append({
            '患者姓名': record.patient.name,
            '性别': record.patient.gender,
            '年龄': record.patient.age,
            '身份证号': record.patient.id_card,
            '联系电话': record.patient.phone,
            '地址': record.patient.address,
            '慢病类型': record.disease.name,
            '诊断日期': record.diagnosis_date,
            '症状': record.symptoms,
            '血压': record.blood_pressure,
            '血糖': record.blood_sugar,
            '心率': record.heart_rate,
            '体重': record.weight,
            '身高': record.height,
            '用药情况': record.medication,
            '备注': record.notes
        })
    # 创建Excel文件
    df = pd.DataFrame(data)
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="慢病数据.xlsx"'
    df.to_excel(response, index=False)
    return response

@login_required
def patient_analysis(request, patient_id):
    """患者健康分析"""
    patient = get_object_or_404(Patient, pk=patient_id)
    # 获取患者数据
    df = DataProcessor.get_patient_data(patient_id)
    report = DataProcessor.generate_report(df, patient.name)
    return render(request, 'health_app/patient_analysis.html', {
        'patient': patient,
        'report': report
    })

@login_required
def dashboard(request):
    """数据可视化仪表盘"""
    # 尝试从缓存获取统计数据
    stats = cache.get('health_stats')
    if not stats:
        stats = DataProcessor.get_statistics()
        cache.set('health_stats', stats, 30 * 60)
    return render(request, 'health_app/dashboard.html', {
        'stats': stats
    })

@login_required
def api_statistics(request):
    """获取统计数据API"""
    stats = DataProcessor.get_statistics()
    return JsonResponse(stats)

from django.core.paginator import Paginator
from django.db.models import Q
@login_required
def doctor_list(request):
    """医生列表"""
    # 只显示医生角色的用户
    from .models import CustomUser
    # 获取搜索参数
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    # 构建查询
    doctors = CustomUser.objects.filter(role='doctor')
    # 应用搜索过滤器
    if search_query:
        doctors = doctors.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    # 应用部门过滤器
    if department_filter:
        doctors = doctors.filter(department=department_filter)

    # 排序
    doctors = doctors.order_by('-date_joined')

    # 分页
    paginator = Paginator(doctors, 10)  # 每页10条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 获取所有部门用于筛选
    departments = CustomUser.objects.filter(role='doctor').values_list('department', flat=True).distinct()
    departments = [dept for dept in departments if dept]

    return render(request, 'health_app/doctor_list.html', {
        'page_obj': page_obj,
        'search_query': search_query,
        'department_filter': department_filter,
        'departments': departments
    })


@login_required
def doctor_add(request):
    """添加医生"""
    from .models import CustomUser
    from django.contrib.auth.models import User
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        department = request.POST.get('department')
        gender = request.POST.get('gender')
        age = request.POST.get('age')
        phone = request.POST.get('phone')
        title = request.POST.get('title')
        specialty = request.POST.get('specialty')
        education = request.POST.get('education')
        work_years = request.POST.get('work_years')
        bio = request.POST.get('bio')
        # 检查用户名是否已存在（同时检查User和CustomUser）
        if User.objects.filter(username=username).exists() or CustomUser.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在，请使用其他用户名！')
            return redirect('doctor_add')

        try:
            # 创建医生用户
            doctor = CustomUser.objects.create_user(
                username=username,
                password=password,
                email=email,
                first_name=first_name,
                last_name=last_name,
                role='doctor',
                department=department
            )

            # 更新医生个人信息
            doctor.gender = gender
            doctor.age = age if age else None
            doctor.phone = phone
            doctor.title = title
            doctor.specialty = specialty
            doctor.education = education
            doctor.work_years = work_years if work_years else None
            doctor.bio = bio
            doctor.save()

            messages.success(request, '医生添加成功！')
            return redirect('doctor_list')
        except Exception as e:
            messages.error(request, f'添加医生失败：{str(e)}')
            return redirect('doctor_add')
    return render(request, 'health_app/doctor_add.html')


@login_required
def doctor_edit(request, pk):
    """编辑医生"""
    from .models import CustomUser
    doctor = get_object_or_404(CustomUser, pk=pk)

    if request.method == 'POST':
        doctor.username = request.POST.get('username')
        doctor.email = request.POST.get('email')
        doctor.first_name = request.POST.get('first_name')
        doctor.last_name = request.POST.get('last_name')
        doctor.department = request.POST.get('department')
        doctor.gender = request.POST.get('gender')
        doctor.age = request.POST.get('age') if request.POST.get('age') else None
        doctor.phone = request.POST.get('phone')
        doctor.title = request.POST.get('title')
        doctor.specialty = request.POST.get('specialty')
        doctor.education = request.POST.get('education')
        doctor.work_years = request.POST.get('work_years') if request.POST.get('work_years') else None
        doctor.bio = request.POST.get('bio')
        # 如果提供了新密码，则更新密码
        password = request.POST.get('password')
        if password:
            doctor.set_password(password)

        doctor.save()
        messages.success(request, '医生信息更新成功！')
        return redirect('doctor_list')

    return render(request, 'health_app/doctor_edit.html', {'doctor': doctor})


@login_required
def doctor_delete(request, pk):
    """删除医生"""
    from .models import CustomUser
    doctor = get_object_or_404(CustomUser, pk=pk)
    doctor.delete()
    messages.success(request, '医生删除成功！')
    return redirect('doctor_list')


# 系统管理模块
@login_required
def system_dashboard(request):
    """系统管理仪表盘"""
    from .models import CustomUser, Patient, HealthRecord, ChronicDisease
    from django.db.models import Count, Q

    # 用户统计数据
    total_users = CustomUser.objects.count()
    admin_count = CustomUser.objects.filter(role='admin').count()
    doctor_count = CustomUser.objects.filter(role='doctor').count()
    nurse_count = CustomUser.objects.filter(role='nurse').count()
    staff_count = CustomUser.objects.filter(role='staff').count()
    # 患者和健康记录统计
    total_patients = Patient.objects.count()
    total_records = HealthRecord.objects.count()

    # 疾病分布
    disease_distribution = HealthRecord.objects.values('disease__name').annotate(count=Count('id'))
    disease_distribution = {item['disease__name']: item['count'] for item in disease_distribution}

    # 最近的系统活动（简化版）
    recent_activities = [
        {'user': 'admin', 'action': '添加医生', 'time': '2026-03-26 10:00', 'status': '成功'},
        {'user': 'doctor1', 'action': '添加健康记录', 'time': '2026-03-26 09:30', 'status': '成功'},
        {'user': 'admin', 'action': '编辑用户', 'time': '2026-03-26 09:15', 'status': '成功'},
        {'user': 'nurse1', 'action': '添加患者', 'time': '2026-03-26 09:00', 'status': '成功'},
        {'user': 'system', 'action': '系统备份', 'time': '2026-03-25 23:00', 'status': '成功'}
    ]
    return render(request, 'health_app/system_dashboard.html', {
        'total_users': total_users,
        'admin_count': admin_count,
        'doctor_count': doctor_count,
        'nurse_count': nurse_count,
        'staff_count': staff_count,
        'total_patients': total_patients,
        'total_records': total_records,
        'disease_distribution': disease_distribution,
        'recent_activities': recent_activities
    })


@login_required
def user_management(request):
    """用户管理"""
    from .models import CustomUser
    from django.db.models import Q

    # 获取搜索参数
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')

    # 构建查询
    users = CustomUser.objects.all()

    # 应用搜索过滤器
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    # 应用角色过滤器
    if role_filter:
        users = users.filter(role=role_filter)

    # 排序
    users = users.order_by('-date_joined')

    # 分页
    paginator = Paginator(users, 10)  # 每页10条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 角色选项
    roles = [
        ('admin', '管理员'),
        ('doctor', '医生'),
        ('nurse', '护士'),
        ('staff', '工作人员')
    ]

    return render(request, 'health_app/user_management.html', {
        'page_obj': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
        'roles': roles
    })


@login_required
def user_add(request):
    """添加用户"""
    from .models import CustomUser
    from django.contrib.auth.models import User

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role = request.POST.get('role')
        department = request.POST.get('department')

        # 检查用户名是否已存在
        if User.objects.filter(username=username).exists() or CustomUser.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在，请使用其他用户名！')
            return redirect('user_add')

        try:
            # 创建用户
            user = CustomUser.objects.create_user(
                username=username,
                password=password,
                email=email,
                first_name=first_name,
                last_name=last_name,
                role=role,
                department=department
            )
            messages.success(request, '用户添加成功！')
            return redirect('user_management')
        except Exception as e:
            messages.error(request, f'添加用户失败：{str(e)}')
            return redirect('user_add')

    # 角色选项
    roles = [
        ('admin', '管理员'),
        ('doctor', '医生'),
        ('nurse', '护士'),
        ('staff', '工作人员')
    ]

    return render(request, 'health_app/user_add.html', {'roles': roles})


@login_required
def user_edit(request, pk):
    """编辑用户"""
    from .models import CustomUser
    user = get_object_or_404(CustomUser, pk=pk)

    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.role = request.POST.get('role')
        user.department = request.POST.get('department')

        # 如果提供了新密码，则更新密码
        password = request.POST.get('password')
        if password:
            user.set_password(password)

        user.save()
        messages.success(request, '用户信息更新成功！')
        return redirect('user_management')

    # 角色选项
    roles = [
        ('admin', '管理员'),
        ('doctor', '医生'),
        ('nurse', '护士'),
        ('staff', '工作人员')
    ]

    return render(request, 'health_app/user_edit.html', {'user': user, 'roles': roles})


@login_required
def user_delete(request, pk):
    """删除用户"""
    from .models import CustomUser
    user = get_object_or_404(CustomUser, pk=pk)
    user.delete()
    messages.success(request, '用户删除成功！')
    return redirect('user_management')


@login_required
def role_management(request):
    """角色权限管理"""
    from django.contrib.auth.models import Group, Permission

    # 获取所有角色（组）
    groups = Group.objects.all()

    # 获取所有权限
    permissions = Permission.objects.all()

    return render(request, 'health_app/role_management.html', {
        'groups': groups,
        'permissions': permissions
    })


@login_required
def system_settings(request):
    """系统设置"""
    # 这里可以添加系统设置的逻辑
    # 例如：邮件设置、系统参数等

    return render(request, 'health_app/system_settings.html')


@login_required
def data_backup(request):
    """数据备份"""
    # 这里可以添加数据备份的逻辑

    return render(request, 'health_app/data_backup.html')


@login_required
def system_logs(request):
    """系统日志"""
    # 这里可以添加系统日志的逻辑

    return render(request, 'health_app/system_logs.html')

@login_required
def api_doctors(request):
    """获取医生列表API"""
    from .models import CustomUser
    doctors = CustomUser.objects.filter(role='doctor')
    data = []
    for doctor in doctors:
        data.append({
            'id': doctor.id,
            'username': doctor.username,
            'email': doctor.email,
            'first_name': doctor.first_name,
            'last_name': doctor.last_name,
            'department': doctor.department,
            'date_joined': str(doctor.date_joined)
        })
    return JsonResponse(data, safe=False)


@login_required
def api_doctor_detail(request, pk):
    """获取医生详情API"""
    from .models import CustomUser
    doctor = get_object_or_404(CustomUser, pk=pk)
    data = {
        'id': doctor.id,
        'username': doctor.username,
        'email': doctor.email,
        'first_name': doctor.first_name,
        'last_name': doctor.last_name,
        'department': doctor.department,
        'date_joined': str(doctor.date_joined)
    }
    return JsonResponse(data)

@login_required
def api_patients(request):
    """获取患者列表API"""
    patients = Patient.objects.all()
    data = []
    for patient in patients:
        data.append({
            'id': patient.id,
            'name': patient.name,
            'gender': patient.gender,
            'age': patient.age,
            'id_card': patient.id_card,
            'phone': patient.phone,
            'address': patient.address
        })
    return JsonResponse(data, safe=False)
@login_required
def api_patient_detail(request, pk):
    """获取患者详情API"""
    patient = get_object_or_404(Patient, pk=pk)
    data = {
        'id': patient.id,
        'name': patient.name,
        'gender': patient.gender,
        'age': patient.age,
        'id_card': patient.id_card,
        'phone': patient.phone,
        'address': patient.address
    }
    return JsonResponse(data)
@login_required
def api_records(request):
    """获取健康记录列表API"""
    records = HealthRecord.objects.all()
    data = []
    for record in records:
        data.append({
            'id': record.id,
            'patient_id': record.patient.id,
            'patient_name': record.patient.name,
            'disease_id': record.disease.id,
            'disease_name': record.disease.name,
            'diagnosis_date': str(record.diagnosis_date),
            'symptoms': record.symptoms,
            'blood_pressure': record.blood_pressure,
            'blood_sugar': record.blood_sugar,
            'heart_rate': record.heart_rate,
            'weight': record.weight,
            'height': record.height,
            'medication': record.medication,
            'notes': record.notes
        })
    return JsonResponse(data, safe=False)

@login_required
def api_record_detail(request, pk):
    """获取健康记录详情API"""
    record = get_object_or_404(HealthRecord, pk=pk)
    data = {
        'id': record.id,
        'patient_id': record.patient.id,
        'patient_name': record.patient.name,
        'disease_id': record.disease.id,
        'disease_name': record.disease.name,
        'diagnosis_date': str(record.diagnosis_date),
        'symptoms': record.symptoms,
        'blood_pressure': record.blood_pressure,
        'blood_sugar': record.blood_sugar,
        'heart_rate': record.heart_rate,
        'weight': record.weight,
        'height': record.height,
        'medication': record.medication,
        'notes': record.notes
    }
    return JsonResponse(data)

# 更新api_patient_data函数，确保参数名匹配
@login_required
def api_patient_data(request, patient_id):
    """获取患者健康数据API"""
    df = DataProcessor.get_patient_data(patient_id)
    cleaned_df = DataProcessor.clean_data(df)

    # 转换为前端需要的格式
    data = {
        'dates': cleaned_df['date'].astype(str).tolist() if 'date' in cleaned_df.columns else [],
        'blood_pressure': {
            'systolic': cleaned_df['systolic'].tolist() if 'systolic' in cleaned_df.columns else [],
            'diastolic': cleaned_df['diastolic'].tolist() if 'diastolic' in cleaned_df.columns else []
        },
        'blood_sugar': cleaned_df['blood_sugar'].tolist() if 'blood_sugar' in cleaned_df.columns else [],
        'heart_rate': cleaned_df['heart_rate'].tolist() if 'heart_rate' in cleaned_df.columns else [],
        'symptoms': cleaned_df['symptoms'].tolist() if 'symptoms' in cleaned_df.columns else []
    }

    return JsonResponse(data)