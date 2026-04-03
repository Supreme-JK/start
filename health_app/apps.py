"""health_app application configuration"""

from django.apps import AppConfig


class HealthAppConfig(AppConfig):
    """健康应用配置"""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'health_app'