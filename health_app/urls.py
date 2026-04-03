"""健康应用URL配置"""

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # 首页和仪表盘
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    # 登录/登出
    path('login/', auth_views.LoginView.as_view(template_name='health_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    # 患者管理
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/add/', views.patient_add, name='patient_add'),
    path('patients/edit/<int:pk>/', views.patient_edit, name='patient_edit'),
    path('patients/delete/<int:pk>/', views.patient_delete, name='patient_delete'),
    path('patients/analysis/<int:patient_id>/', views.patient_analysis, name='patient_analysis'),

    # 健康记录管理
    path('records/', views.record_list, name='record_list'),
    path('records/add/', views.record_add, name='record_add'),
    path('records/edit/<int:pk>/', views.record_edit, name='record_edit'),
    path('records/delete/<int:pk>/', views.record_delete, name='record_delete'),

    # 系统管理
    path('system/dashboard/', views.system_dashboard, name='system_dashboard'),
    path('system/users/', views.user_management, name='user_management'),
    path('system/users/add/', views.user_add, name='user_add'),
    path('system/users/edit/<int:pk>/', views.user_edit, name='user_edit'),
    path('system/users/delete/<int:pk>/', views.user_delete, name='user_delete'),
    path('system/roles/', views.role_management, name='role_management'),
    path('system/settings/', views.system_settings, name='system_settings'),
    path('system/backup/', views.data_backup, name='data_backup'),
    path('system/logs/', views.system_logs, name='system_logs'),

    # 医生管理
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_add, name='doctor_add'),
    path('doctors/edit/<int:pk>/', views.doctor_edit, name='doctor_edit'),
    path('doctors/delete/<int:pk>/', views.doctor_delete, name='doctor_delete'),

    # 数据导出
    path('export/', views.export_data, name='export_data'),

    # RESTful API
    path('api/statistics/', views.api_statistics, name='api_statistics'),
    path('api/patients/', views.api_patients, name='api_patients'),
    path('api/patients/<int:pk>/', views.api_patient_detail, name='api_patient_detail'),
    path('api/records/', views.api_records, name='api_records'),
    path('api/records/<int:pk>/', views.api_record_detail, name='api_record_detail'),
    path('api/patient/<int:patient_id>/data/', views.api_patient_data, name='api_patient_data'),
    path('api/doctors/', views.api_doctors, name='api_doctors'),
    path('api/doctors/<int:pk>/', views.api_doctor_detail, name='api_doctor_detail'),
]