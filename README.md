# Flask AI问答系统

一个基于Flask的AI问答系统，包含教师端管理控制台和学生端问答助手，使用JSON文件存储配置和日志，无需数据库。

## 功能特性

### 教师端管理控制台
- **AI模型配置**：自由配置任意OpenAI兼容API接口
- **配额管理**：设定班级总请求次数，动态调整剩余额度
- **日志查看**：查看所有学生的提问记录，支持搜索和导出
- **系统监控**：实时显示使用统计和剩余配额

### 学生端问答助手
- **简洁界面**：仿DeepSeek风格的聊天界面
- **多轮对话**：支持上下文对话，保留历史记录
- **实时配额**：显眼位置显示剩余可用次数
- **Markdown渲染**：AI回答支持代码高亮和格式渲染
- **无需登录**：直接使用，可扩展为学号登录

## 系统架构

```
Flask_本地Deepseek/
├── app.py              # Flask主应用
├── config.json         # 系统配置与配额
├── logs.json           # 提问日志
├── requirements.txt    # Python依赖
├── README.md          # 项目说明
└── templates/         # HTML模板
    ├── admin.html     # 教师端管理页面
    └── student.html   # 学生端问答页面
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置API密钥
1. 访问 `http://localhost:7878/admin`
2. 在"AI模型配置"区域填写您的API信息：
   - API URL: OpenAI兼容接口地址
   - API Key: 您的API密钥
   - 模型名称: 如 gpt-3.5-turbo, gpt-4o-mini 等

### 3. 启动应用
```bash
python app.py
```

### 4. 访问系统
- **学生端**: http://localhost:7878/
- **教师端**: http://localhost:7878/admin

## 配置说明

### 教师端的管理密码为
    admin123
### config.json 结构
```json
{
  "api_url": "https://api.openai.com/v1/chat/completions",
  "api_key": "sk-xxxx",
  "model_name": "gpt-3.5-turbo",
  "temperature": 0.7,
  "total_quota": 1000,
  "remaining_quota": 980,
  "updated_at": "2026-03-23T10:00:00"
}
```

### logs.json 结构
```json
[
  {
    "id": 1,
    "question": "什么是人工智能？",
    "answer": "人工智能是...",
    "timestamp": "2026-03-23T10:05:00"
  }
]
```

## 使用指南

### 教师操作
1. **配置AI模型**：在教师端填写API信息，支持任意OpenAI兼容接口
2. **设置配额**：设定班级总请求次数，可随时调整
3. **监控使用**：查看实时统计和详细日志
4. **导出数据**：支持导出日志为CSV格式

### 学生操作
1. **提问**：在输入框中输入问题，按Enter发送
2. **查看历史**：对话历史自动保存在本地
3. **关注配额**：顶部显示剩余可用次数
4. **使用提示**：点击示例问题快速提问

## 支持的AI服务

系统支持任何兼容OpenAI API格式的服务：
- OpenAI GPT系列 (GPT-3.5, GPT-4, GPT-4o)
- DeepSeek API
- 阿里云通义千问
- 腾讯混元
- 百度文心一言
- 智谱AI
- 本地部署的Ollama等

## 部署选项

### 开发环境
```bash
python app.py
```

### 生产环境（使用gunicorn）
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker部署
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

## 扩展功能

### 已实现功能
- [x] 教师端管理控制台
- [x] 学生端问答界面
- [x] JSON文件存储
- [x] 多轮对话支持
- [x] Markdown渲染
- [x] 配额管理系统
- [x] 日志查看与导出
- [x] 响应式设计

### 未来扩展
- 多班级/多教师支持
- 学生个人额度管理
- 多模型切换
- 使用统计图表
- 用户登录系统
- 文件上传功能

## 技术栈

- **后端**: Flask (Python Web框架)
- **前端**: HTML5, CSS3, JavaScript (原生)
- **存储**: JSON文件 (无需数据库)
- **API**: 支持任意OpenAI兼容接口
- **部署**: 支持直接运行、gunicorn、Docker

## 注意事项

1. **API密钥安全**：请妥善保管API密钥，不要泄露
2. **文件权限**：确保应用有读写config.json和logs.json的权限
3. **并发处理**：Flask默认单进程，适合中小规模使用
4. **数据备份**：定期备份config.json和logs.json文件
5. **配额管理**：及时监控剩余配额，避免超额使用

## 许可证

本项目采用MIT许可证。详见LICENSE文件。

## 问题反馈

如遇问题，请：
1. 检查API配置是否正确
2. 查看Flask控制台错误信息
3. 确保依赖包已正确安装
4. 检查文件读写权限

---

**零数据库依赖，环境要求极低，开箱即用！**