# NekoDL v0.1.1alpha

一个基于Python的nekos.best图片下载器和查看器，提供简洁美观的GUI界面。

## 功能特性

- 🖼️ 浏览nekos.best上的各种动漫图片
- 📥 一键下载图片到本地
- 🎨 深色主题界面
- 🔄 支持随机图片和指定类别
- 📱 自适应窗口大小
- 🎯 GIF和静态图片支持
- ⚙️ **新增：UI缩放设置** - 可调整界面大小（0.5x-2.0x）
- 🏗️ **新增：模块化架构** - SettingsWindow类独立为单独模块
- 🔧 **改进：设置窗口** - 专业的设置界面，实时预览缩放效果

## 安装要求

### 系统要求
- Python 3.8+
- Windows / macOS / Linux

### 依赖包
```bash
pip install tkinter
pip install pillow
pip install requests
pip install nekosbest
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

### 控制面板功能
- **Category**: 选择图片类别（随机、neko、kitsune等）
- **Refresh Image**: 刷新当前类别的图片
- **Random Category**: 随机选择类别并获取图片
- **Download**: 下载当前显示的图片
- **Show Additional Info**: 显示/隐藏附加信息
- **Settings**: 打开设置窗口，调整UI缩放比例


## 开发说明

### 代码结构
- `NekosBestGUI` 类：主GUI应用类
- `ControlPanel` 类：控制面板组件
- `SettingsWindow` 类：**新增** - 独立设置窗口模块
- 异步图片获取和显示
- 响应式布局设计
- 跨平台图标支持

### 扩展功能
- 支持自定义图片保存路径
- 自动检测GIF和静态图片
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