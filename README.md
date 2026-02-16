# NekoDL v0.1.2alpha

一个基于Python的nekos.best图片下载器和查看器，提供简洁美观的GUI界面。

## 功能特性

- 🖼️ 浏览nekos.best上的各种动漫图片
- 📥 一键下载图片到本地
- 🎨 深色主题界面
- 🔄 支持随机图片和指定类别
- 📱 自适应窗口大小
- 🎯 GIF和静态图片支持
- ⚙️ **UI缩放设置** - 可调整界面大小（0.5x-2.0x）
- 🏗️ **模块化架构** - 前后端分离，代码结构清晰
- 🔧 **专业设置管理** - 设置保存到`~/.config/NekoDownloader/`
- 🚫 **无AGPL依赖** - 使用自定义API实现，避免许可证问题
- 🎭 **专注模式** - 隐藏UI控件，专注于图片浏览

## 安装要求

### 系统要求
- Python 3.8+
- Windows / macOS / Linux

### 依赖包
```bash
pip install pillow
pip install requests
pip install sv-ttk  # 可选，用于更好的主题支持
```

## 快速开始

1. 克隆项目或下载源代码
2. 安装依赖包：
   ```bash
   pip install -r requirements.txt
   ```
3. 运行程序：
   ```bash
   python gui_app.py
   ```

## 使用方法

1. **启动应用**：运行 `python gui_app.py`
2. **选择类别**：从下拉菜单中选择图片类别或选择"random"随机获取
3. **浏览图片**：点击"Refresh Image"获取新图片
4. **下载图片**：点击"Download"按钮将当前图片保存到本地
5. **查看信息**：点击"Show Additional Info"查看图片详细信息
6. **调整界面**：点击"Settings"按钮调整UI缩放比例
7. **专注模式**：点击"Hide Window"隐藏UI控件，专注于图片浏览

### 控制面板功能
- **Category**: 选择图片类别（随机、neko、kitsune等）
- **Refresh Image**: 刷新当前类别的图片
- **Random Category**: 随机选择类别并获取图片
- **Download**: 下载当前显示的图片
- **Show Additional Info**: 显示/隐藏附加信息
- **Hide UI**: 显示/隐藏右侧控制面板
- **Hide Window**: 隐藏所有UI控件，专注于图片浏览
- **Settings**: 打开设置窗口，调整UI缩放比例


## 开发说明

### 代码结构
- `NekosBestGUI` 类：主GUI应用类
- `ControlPanel` 类：控制面板组件
- `SettingsWindow` 类：独立设置窗口模块
- `SettingsManager` 类：设置管理模块
- `ImageFetcher` 类：图片获取后端模块
- 前后端分离的模块化架构
- 异步图片获取和显示
- 响应式布局设计
- 跨平台图标支持

### 架构特点
- **模块化设计**：前后端分离，提高代码可维护性
- **设置持久化**：设置自动保存到用户配置目录
- **专注模式**：支持隐藏UI控件，提供沉浸式浏览体验

### 扩展功能
- 支持自定义图片保存路径
- 窗口大小自适应
- 错误处理和用户提示

## 许可证

本项目采用MIT许可证。详情请见LICENSE文件。

## 贡献

欢迎提交Issue和Pull Request来改进项目！

## 版本历史

- v0.1alpha: 初始版本，基础功能实现
- v0.1.1alpha:
  - 改进设置界面用户体验
  - 优化代码结构和维护性
- v0.1.2alpha:
  - **架构重构**：前后端分离，模块化设计
  - **设置管理**：设置持久化到`~/.config/NekoDownloader/`
  - **专注模式**：新增"Hide Window"功能，支持沉浸式浏览
  - **许可证优化**：移除AGPLv3依赖，使用自定义API实现
  - **代码优化**：提高代码可维护性和扩展性