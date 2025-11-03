# Obsidian插件汉化工具 | Obsidian Plugin Localization Tool

[![GitHub release](https://img.shields.io/github/release/username/obsidian-localization-tool.svg)](https://github.com/username/obsidian-localization-tool/releases)
[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()

一个功能完整的Obsidian插件汉化工具，支持JavaScript、TypeScript、JSON和HTML文件的智能翻译。基于AI技术，提供高质量的插件本地化解决方案。

A comprehensive Obsidian plugin localization tool that supports intelligent translation of JavaScript, TypeScript, JSON, and HTML files. Powered by AI technology to provide high-quality plugin localization solutions.

## ✨ 特性 Features

### 🎯 核心功能 Core Features
- **🗂️ 文件夹路径模式**: 直接在原文件位置进行翻译，保持目录结构完整
- **🤖 AI智能翻译**: 基于OpenRouter API的高质量翻译服务
- **📝 实时日志**: 详细显示翻译过程和AI回复内容
- **🔄 自动备份**: 翻译前自动创建时间戳备份，确保数据安全
- **💾 配置保存**: API配置自动保存到本地，下次打开自动加载
- **🎨 现代界面**: 简洁易用的Web界面设计
- **⚡ 批量处理**: 支持整个文件夹的批量翻译操作

### 🌟 高级特性 Advanced Features
- **📍 路径记忆**: 自动记忆上次使用的文件夹路径
- **🔧 配置持久化**: 所有设置保存在浏览器本地存储
- **🛡️ 错误处理**: 完善的错误处理和用户反馈机制
- **🌐 多格式支持**: 支持 `.js`, `.ts`, `.json`, `.html`, `.htm` 文件
- **📊 进度追踪**: 实时显示翻译进度和状态
- **🎛️ 一键启动**: 简单的启动脚本，无需复杂配置

## 🚀 快速开始 Quick Start

### 方式一：直接运行 One-Click Launch
```bash
# Windows用户
双击运行 启动.bat

# 自动打开浏览器访问 http://localhost:5000
```

### 方式二：手动运行 Manual Setup
```bash
# 1. 克隆项目
git clone https://github.com/username/obsidian-localization-tool.git
cd obsidian-localization-tool

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 启动服务器
python server.py

# 6. 打开浏览器访问
open http://localhost:5000
```

## 📖 使用说明 Usage Guide

### 1. 配置API信息 Configure API
- 工具已预置有效的OpenRouter API Key，可立即使用
- 可根据需要更换为自定义API Key
- 支持自定义AI模型和站点信息
- 配置自动保存到本地存储

### 2. 设置文件夹路径 Set Folder Path
- 输入要翻译的文件夹完整路径
- 点击"测试路径"验证路径有效性
- 路径自动记忆，下次打开时恢复

### 3. 开始翻译 Start Translation
1. 确认API Key和文件夹路径都有效
2. 点击"🚀 开始汉化"按钮
3. 观察实时日志了解翻译进度
4. 翻译完成后检查备份文件夹

## 🏗️ 项目架构 Architecture

```
obsidian-localization-tool/
├── server.py              # Flask后端服务器
├── index.html             # Web前端界面
├── 启动.bat               # Windows一键启动脚本
├── requirements.txt       # Python依赖列表
├── README.md              # 项目说明文档
├── 使用说明.txt           # 详细使用说明
├── venv/                  # Python虚拟环境
└── backlogs/              # 自动备份文件夹
```

## 🔧 技术栈 Technology Stack

### 后端 Backend
- **框架**: Python Flask
- **API**: OpenRouter API Integration
- **AI模型**: minimax/minimax-m2:free (默认)
- **数据处理**: 原生Python + 正则表达式

### 前端 Frontend
- **技术**: HTML5 + JavaScript (ES6+)
- **样式**: CSS3 + 现代UI设计
- **通信**: Fetch API + Server-Sent Events
- **存储**: LocalStorage

### 部署 Deployment
- **服务器**: Flask Development Server
- **端口**: 5000 (默认)
- **环境**: Windows/macOS/Linux

## 📋 翻译策略 Translation Strategy

### JavaScript/TypeScript
```javascript
// 翻译前 Before Translation
const message = "Hello, World!";
const config = {
    title: "Settings",
    description: "Application settings panel"
};

// 翻译后 After Translation
const message = "你好，世界！";
const config = {
    title: "设置",
    description: "应用程序设置面板"
};
```

### JSON
```json
// 翻译前
{
    "name": "My Plugin",
    "version": "1.0.0",
    "description": "A useful plugin"
}

// 翻译后
{
    "name": "我的插件",
    "version": "1.0.0",
    "description": "一个有用的插件"
}
```

### HTML
```html
<!-- 翻译前 -->
<h1>Welcome</h1>
<p>This is a plugin interface</p>

<!-- 翻译后 -->
<h1>欢迎</h1>
<p>这是一个插件界面</p>
```

## ⚙️ 配置选项 Configuration Options

### API设置 API Settings
- **API Key**: OpenRouter API密钥 (已预置)
- **AI模型**: minimax/minimax-m2:free (默认)
- **站点URL**: 自定义站点地址 (可选)
- **站点名称**: 自定义站点名称 (可选)

### 翻译设置 Translation Settings
- **备份文件夹**: `backlogs/` (自动创建)
- **支持格式**: `.js`, `.ts`, `.json`, `.html`, `.htm`
- **编码格式**: UTF-8 (统一)
- **翻译策略**: 智能识别字符串内容

## 🛠️ API接口 API Endpoints

### 翻译相关 Translation
```http
POST /translate-folder
Content-Type: application/json

{
    "folderPath": "C:/path/to/plugins",
    "apiKey": "your-api-key",
    "model": "minimax/minimax-m2:free",
    "siteUrl": "https://your-site.com",
    "siteName": "Your Site"
}
```

### 路径验证 Path Validation
```http
POST /test-folder
Content-Type: application/json

{
    "folderPath": "C:/path/to/test"
}
```

### 日志流 Log Streaming
```http
GET /logs
Accept: text/event-stream
```

## 📊 状态码 Status Codes

| 状态码 Status Code | 说明 Description |
|------------------|------------------|
| 200 | 请求成功 Success |
| 400 | 请求参数错误 Bad Request |
| 401 | API密钥无效 Unauthorized |
| 404 | 文件/文件夹不存在 Not Found |
| 500 | 服务器内部错误 Internal Server Error |

## 🔒 安全性 Security

- **API密钥保护**: 本地存储，不上传服务器
- **文件备份**: 自动备份防止数据丢失
- **路径验证**: 防止路径遍历攻击
- **错误处理**: 不暴露敏感信息

## 🤝 贡献 Contributing

欢迎提交Issue和Pull Request来帮助改进这个项目！

Welcome to submit Issues and Pull Requests to help improve this project!

### 开发环境搭建 Development Setup
```bash
# 1. Fork项目
# 2. 克隆到本地
git clone https://github.com/your-username/obsidian-localization-tool.git

# 3. 创建功能分支
git checkout -b feature/new-feature

# 4. 提交更改
git commit -m "Add new feature"

# 5. 推送分支
git push origin feature/new-feature

# 6. 创建Pull Request
```

## 📝 更新日志 Changelog

### v1.0.0 (2025-11-03)
- ✅ 实现基础翻译功能
- ✅ 添加文件夹路径模式
- ✅ 配置本地存储
- ✅ 实时日志显示
- ✅ 自动备份机制
- ✅ 现代化UI设计
- ✅ 一键启动脚本

## 🐛 问题排查 Troubleshooting

### 常见问题 Common Issues

**Q: 翻译失败怎么办？**
A: 请检查API Key是否有效，网络连接是否正常。

**Q: 文件翻译后没有变化？**
A: 确保选择了正确的文件夹路径，检查文件格式是否支持。

**Q: 备份文件在哪里？**
A: 备份文件自动保存在项目目录下的`backlogs/`文件夹中。

**Q: 如何更换API Key？**
A: 在界面上直接修改API Key并保存，配置会自动存储。

### 系统要求 System Requirements
- **Python**: 3.7+
- **操作系统**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **内存**: 512MB+
- **磁盘空间**: 100MB+

## 📄 许可证 License

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 致谢 Acknowledgments

- [OpenRouter](https://openrouter.ai/) - 提供AI翻译API服务
- [Flask](https://flask.palletsprojects.com/) - Web框架支持
- [Obsidian](https://obsidian.md/) - 优秀的笔记软件

## 📞 联系方式 Contact

- **项目地址**: https://github.com/username/obsidian-localization-tool
- **问题反馈**: https://github.com/username/obsidian-localization-tool/issues
- **邮箱**: your-email@example.com

---

**如果这个项目对你有帮助，请给个⭐️支持一下！**

**If this project helps you, please give it a ⭐️!**