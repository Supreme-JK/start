# 社区慢病数据管理系统

## 项目简介

社区慢病数据管理系统是一个专为基层医疗机构设计的健康数据管理平台，专注于慢病患者的健康数据记录、分析和管理。

### 核心功能

1. **患者信息管理**：添加、编辑、删除患者基本信息
2. **健康记录管理**：记录患者的慢病指标（血压、血糖、心率等）
3. **数据分析**：使用Pandas进行数据清洗、统计分析和异常值检测
4. **数据可视化**：使用ECharts展示慢病分布、健康趋势等数据
5. **异常预警**：自动检测健康指标异常并生成预警
6. **数据导出**：支持导出Excel格式的健康数据
7. **用户认证**：基于Django的用户认证系统

## 技术栈

- **前端**：HTML/CSS/JavaScript + ECharts
- **后端**：Django 4.2
- **数据处理**：Pandas
- **数据库**：SQLite/MySQL
- **缓存**：Redis

## 项目结构

```
D:\DjangoProject\
├── manage.py                # Django管理脚本
├── community_health/        # 项目配置
│   ├── settings.py          # 项目配置文件
│   ├── urls.py              # 项目URL配置
│   └── wsgi.py
├── health_app/              # 健康应用
│   ├── apps.py
│   ├── models.py            # 数据模型
│   ├── views.py             # 视图函数
│   ├── urls.py              # 应用URL配置
│   ├── data_processor.py    # 数据处理模块
│   ├── tests.py             # 测试模块
│   └── templates/           # 模板文件
│       └── health_app/
├── performance_test.py      # 性能测试脚本
├── init_project.py          # 项目初始化脚本
└── README.md                # 项目说明
```

## 快速开始

### 1. 环境准备

- Python 3.8+
- Django 4.2+
- MySQL (可选，默认使用SQLite)
- Redis (可选，用于缓存)

### 2. 初始化项目

```bash
# 运行初始化脚本
python init_project.py

# 该脚本会：
# 1. 安装必要的依赖
# 2. 创建数据库迁移文件
# 3. 初始化数据库
# 4. 创建超级用户（admin/admin123）
# 5. 生成测试数据
```

### 3. 启动服务器

```bash
python manage.py runserver

# 访问地址：http://127.0.0.1:8000
# 后台管理：http://127.0.0.1:8000/admin
# 测试账号：admin / admin123
```

## 测试模块

### 运行单元测试

```bash
python manage.py test health_app.tests.DataProcessorTestCase
python manage.py test health_app.tests.ViewTestCase
```

### 运行性能测试

```bash
python performance_test.py

# 该脚本会：
# 1. 生成1000条测试数据
# 2. 测试统计数据查询性能
# 3. 测试数据处理性能
# 4. 测试数据库查询性能
```

### 测试覆盖范围

1. **单元测试**：
   - 验证Pandas数据处理函数的正确性
   - 验证Django接口的响应

2. **功能测试**：
   - 居民录入数据流程
   - 医生分析流程
   - 报表生成流程

3. **兼容性测试**：
   - 适配Chrome、Firefox等主流浏览器

4. **性能测试**：
   - 模拟1000条数据查询
   - 保证响应速度符合要求

## 功能模块说明

### 1. 患者管理
- 添加、编辑、删除患者信息
- 支持按姓名、身份证号搜索

### 2. 健康记录
- 记录患者的慢病指标
- 支持多种健康指标：血压、血糖、心率、体重、身高

### 3. 数据分析
- 自动分析患者健康趋势
- 检测异常值并生成预警
- 提供健康建议

### 4. 数据可视化
- 慢病类型分布饼图
- 患者健康趋势折线图
- 年龄和性别分布图表

### 5. 数据导出
- 导出Excel格式的健康数据
- 支持自定义导出字段

## 配置说明

### 数据库配置

在 `community_health/settings.py` 中可以配置数据库：

```python
# SQLite配置（默认）
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# MySQL配置（可选）
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'community_health',
        'USER': 'root',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### Redis缓存配置

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://localhost:6379/0',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

## 部署建议

1. **开发环境**：使用SQLite数据库
2. **生产环境**：
   - 使用MySQL数据库
   - 配置Redis缓存
   - 开启DEBUG=False
   - 配置ALLOWED_HOSTS

## 未来扩展

1. **移动端适配**：开发移动应用或响应式网页
2. **短信通知**：提醒患者服药、复诊
3. **多机构支持**：支持多个社区卫生服务中心
4. **人工智能**：基于历史数据预测健康风险
5. **电子病历集成**：与医院电子病历系统集成

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系：
- Email: admin@example.com
- 电话: 13800138000