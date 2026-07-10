# AI 博客系统

基于 Django 框架开发的个人博客系统，集成 AI 智能写作助手，支持用户注册登录、博客发布管理、个人中心等核心功能。

## ✨ 功能特性

- **用户认证**：邮箱验证码注册、登录、退出，实现完整的用户认证流程
- **博客管理**：博客发布（含封面图上传）、删除，支持分类管理和搜索功能
- **AI 智能助手**：集成大模型 API，支持智能生成博客内容、实时对话、快捷命令
- **个人中心**：展示用户统计数据（博客数、评论数），支持修改用户名、头像等个人信息
- **评论系统**：博客详情页支持评论功能，实时展示评论列表

## 🛠️ 技术栈

- **后端**：Python 3.10+、Django 4.2+、Django ORM
- **前端**：Bootstrap 5、JavaScript、wangEditor 富文本编辑器
- **数据库**：SQLite（开发环境）
- **AI 服务**：ModelScope DeepSeek-V4-Flash

## 📦 快速开始

### 环境要求

- Python 3.10+
- pip

### 安装步骤

```bash
# 1. 克隆项目
git clone https://github.com/yimift/blog.git
cd blog

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 创建 .env 文件并配置敏感信息
cp cblog/.env.example cblog/.env
# 编辑 cblog/.env 文件，填写邮箱配置和 AI API Key

# 6. 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 7. 启动开发服务器
python manage.py runserver

# 访问地址：http://127.0.0.1:8000/
```

## 📁 项目结构

```
blog/
├── cblog/                    # Django 项目配置
│   ├── __init__.py
│   ├── settings.py           # 项目配置（从环境变量读取敏感信息）
│   ├── urls.py               # 根路由配置
│   └── wsgi.py
├── bauth/                    # 用户认证应用
│   ├── models.py             # 用户、验证码、用户扩展模型
│   ├── views.py              # 登录、注册、个人中心视图
│   ├── urls.py               # 认证模块路由
│   └── forms.py              # 表单验证
├── blog/                     # 博客核心应用
│   ├── models.py             # 博客、分类、评论模型
│   ├── views.py              # 博客发布、详情、删除、AI功能视图
│   ├── urls.py               # 博客模块路由
│   ├── forms.py              # 博客表单验证
│   └── ai_service.py         # AI服务封装
├── templates/                # HTML模板
│   ├── base.html             # 基础模板
│   ├── index.html            # 首页
│   ├── pub_blog.html         # 发布博客页
│   ├── blog_detail.html      # 博客详情页
│   ├── profile.html          # 个人中心页
│   └── edit_profile.html     # 编辑个人资料页
├── static/                   # 静态资源
│   ├── bootstrap5/           # Bootstrap 5
│   ├── css/                  # 自定义样式
│   └── js/                   # 自定义脚本
├── media/                    # 上传文件存储目录
├── db.sqlite3                # SQLite数据库文件
├── manage.py                 # Django管理脚本
├── requirements.txt          # 依赖列表
└── .gitignore                # Git忽略文件配置
```

## 🔧 配置说明

### 环境变量配置（.env 文件）

```env
# 邮箱配置（SMTP）
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_USE_TLS=True
EMAIL_HOST=smtp.qq.com
EMAIL_PORT=587
EMAIL_HOST_USER=your_email@qq.com
EMAIL_HOST_PASSWORD=your_email_password
DEFAULT_FROM_EMAIL=your_email@qq.com

# AI配置
AI_API_KEY=your_api_key
AI_BASE_URL=https://api-inference.modelscope.cn/v1
AI_MODEL=deepseek-ai/DeepSeek-V4-Flash
```

## 🚀 部署说明

### 开发环境

直接运行开发服务器即可：
```bash
python manage.py runserver
```

### 生产环境

推荐使用 Gunicorn + Nginx：
```bash
# 安装 Gunicorn
pip install gunicorn

# 启动 Gunicorn
gunicorn cblog.wsgi:application --bind 0.0.0.0:8000
```

## 📝 使用说明

1. **注册账号**：访问首页，点击注册按钮，输入用户名、邮箱、密码和验证码
2. **登录系统**：使用注册时的邮箱和密码登录
3. **发布博客**：点击「写博客」按钮，填写标题、选择分类、上传封面图、编辑内容
4. **使用 AI 助手**：在发布博客页面，使用 AI 助手生成博客内容或进行对话
5. **个人中心**：点击右上角头像，进入个人中心查看博客列表和统计数据
6. **修改资料**：在个人中心点击「编辑资料」按钮，修改用户名、邮箱和头像
7. **删除博客**：在个人中心点击博客卡片的「删除」按钮删除博客

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，欢迎联系：yimift@qq.com