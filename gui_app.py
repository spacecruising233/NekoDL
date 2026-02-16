import asyncio
import random
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageSequence
from image_fetcher import ImageFetcher, run_async
from control_panel import ControlPanel
from settings_manager import SettingsManager


class NekosBestGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("NekoDL v0.1alpha")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # Set application icon if available
        self.set_application_icon()
        
        # 设置深色主题
        self.setup_dark_theme()
        
        # 创建图片获取器（后端）
        self.image_fetcher = ImageFetcher()
        
        # 图片引用，防止垃圾回收
        self.current_photo = None
        
        # 异步任务状态管理
        self.is_loading = False
        
        # 用于取消任务的future对象
        self.current_task = None
        
        # UI状态
        self.ui_visible = True
        
        # 原始图片数据
        self.original_image = None
        
        # GIF相关
        self.is_gif = False
        
        # 缩放后的图片
        self.scaled_image = None
        
        # GIF缩放相关
        self.resize_timer = None
        self.resize_delay = 500  # 500毫秒延迟
        self.last_window_size = (0, 0)  # 记录上次窗口尺寸
        
        # 设置管理器
        self.settings_manager = SettingsManager()
        
        # UI缩放比例（从设置加载）
        self.ui_scaling = self.settings_manager.get('ui_scaling', 1.0)
        
        # 当前Source URL
        self.current_source_url = None
        
        # Additional Info可见性状态
        self.additional_info_visible = False
        
        # 窗口隐藏状态
        self.window_hidden = False
        self.saved_geometry = None
        
        # 创建UI组件
        self.create_widgets()
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_window_resize)
        
        # 启动窗口大小监控
        self.start_window_monitoring()
        
        # 加载设置
        self.load_settings()
        
        # 加载设置
        self.load_settings()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 初始化时获取一张随机图片
        self.root.after(100, self.get_random_image)
    
    def setup_dark_theme(self):
        """设置深色主题和圆角按钮"""
        try:
            # 导入sv-ttk包并设置深色主题
            import sv_ttk
            sv_ttk.set_theme("dark")
            print("sv-ttk dark theme loaded successfully")
        except ImportError:
            # 如果导入失败，使用默认的深色主题
            print("sv-ttk not found, using default dark theme")
            # 设置根窗口背景
            self.root.configure(background='#2d2d2d')
            
            # 设置ttk主题为clam以支持更多自定义
            style = ttk.Style()
            style.theme_use('clam')
            
            # 配置深色主题样式
            style.configure('TFrame', background='#2d2d2d')
            style.configure('TLabel', background='#2d2d2d', foreground='#ffffff')
            # 配置链接标签样式（蓝色下划线）
            style.configure('Link.TLabel', background='#2d2d2d', foreground='#0078d4')
            style.configure('TButton', 
                           background='#4a4a4a', 
                           foreground='#ffffff', 
                           borderwidth=1, 
                           borderradius=5,  # 圆角
                           padding=6)
            style.map('TButton', 
                      background=[('active', '#5a5a5a')],
                      foreground=[('active', '#ffffff')])
            style.configure('TCombobox', 
                           fieldbackground='#4a4a4a', 
                           background='#4a4a4a', 
                           foreground='#ffffff',
                           borderwidth=1,
                           borderradius=3)
            style.configure('TSeparator', background='#555555')
            
            # 配置输入框样式
            style.configure('TEntry', 
                           fieldbackground='#4a4a4a', 
                           background='#4a4a4a', 
                           foreground='#ffffff',
                           borderwidth=1,
                           borderradius=3)
    
    def create_widgets(self):
        """创建UI组件"""
        # 顶部工具栏
        self.top_toolbar = ttk.Frame(self.root)
        self.top_toolbar.pack(fill=tk.X, side=tk.TOP)
        
        # 顶栏按钮容器
        toolbar_buttons_frame = ttk.Frame(self.top_toolbar)
        toolbar_buttons_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # 刷新按钮（在顶栏）
        self.refresh_button = ttk.Button(
            toolbar_buttons_frame, 
            text="Refresh Image", 
            command=self.get_image,
            width=15
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)
        
        # 显示/隐藏UI按钮（在顶栏）
        self.toggle_ui_button = ttk.Button(
            toolbar_buttons_frame, 
            text="Hide UI", 
            command=self.toggle_ui,
            width=10
        )
        self.toggle_ui_button.pack(side=tk.LEFT, padx=5)
        
        # 隐藏窗口按钮（在顶栏）
        self.hide_window_button = ttk.Button(
            toolbar_buttons_frame, 
            text="Hide Window", 
            command=self.hide_window,
            width=12
        )
        self.hide_window_button.pack(side=tk.LEFT, padx=5)
        
        # 主容器，使用网格布局
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 图片显示区域（左侧）
        self.image_frame = ttk.Frame(self.main_frame)
        self.image_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        # 控制面板（右侧）
        self.control_frame = ttk.Frame(self.main_frame)
        self.control_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        # 配置网格权重
        self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据剩余空间
        self.main_frame.columnconfigure(1, weight=0)  # 控制面板保持固定宽度
        self.main_frame.rowconfigure(0, weight=1)     # 行占据所有垂直空间
        
        # 图片标签 - 使用place布局实现居中显示
        self.image_label = ttk.Label(self.image_frame)
        # 初始时使用pack布局，后续在显示图片时切换到居中布局
        
        # 加载指示器
        self.loading_label = ttk.Label(self.image_frame, text="Loading...", font=("Arial", 16))
        
        # 创建控制面板实例
        self.control_panel = ControlPanel(self.control_frame, self)
        
        # 动态设置类别选择框的值
        categories = self.image_fetcher.get_available_categories()
        self.control_panel.set_categories(categories)
    
    

    
    def download_current_image(self):
        """下载当前显示的图片到本地"""
        if not self.original_image:
            messagebox.showwarning("Warning", "No image to download!")
            return
        
        from tkinter import filedialog
        import os
        
        # 生成默认文件名
        ext = '.gif' if self.is_gif else '.png'
        default_filename = f"nekodl_image_{len(os.listdir('.') if os.path.exists('.') else []) + 1}{ext}"
        
        # 弹出文件保存对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(f"Image files", f"*{ext}"), ("All files", "*.*")],
            title="Save Image As",
            initialfile=default_filename
        )
        
        if file_path:
            try:
                # 保存原始图片
                self.original_image.save(file_path)
                messagebox.showinfo("Success", f"Image saved successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")
    
    def load_settings(self):
        """加载应用程序设置"""
        # 加载设置文件
        self.settings_manager.load_settings()
        
        # 应用窗口设置
        window_width = self.settings_manager.get('window_width', 1000)
        window_height = self.settings_manager.get('window_height', 700)
        window_x = self.settings_manager.get('window_x')
        window_y = self.settings_manager.get('window_y')
        
        # 设置窗口大小和位置
        if window_x is not None and window_y is not None:
            self.root.geometry(f"{window_width}x{window_height}+{window_x}+{window_y}")
        else:
            self.root.geometry(f"{window_width}x{window_height}")
        
        # 应用UI缩放
        self.ui_scaling = self.settings_manager.get('ui_scaling', 1.0)
        self.update_ui_scaling()
        
        # 应用主题设置
        theme = self.settings_manager.get('theme', 'dark')
        if theme == 'light':
            # 这里可以添加浅色主题的切换逻辑
            pass
    
    def save_settings(self):
        """保存应用程序设置"""
        # 保存窗口位置和大小
        geometry = self.root.geometry()
        parts = geometry.split('+')
        if len(parts) >= 3:
            size_part = parts[0]
            window_x = int(parts[1])
            window_y = int(parts[2])
            width, height = map(int, size_part.split('x'))
            
            self.settings_manager.update({
                'window_width': width,
                'window_height': height,
                'window_x': window_x,
                'window_y': window_y,
                'ui_scaling': self.ui_scaling
            })
    
    def on_closing(self):
        """窗口关闭时的处理"""
        # 保存设置
        self.save_settings()
        # 关闭窗口
        self.root.destroy()
    
    def set_application_icon(self):
        """设置应用程序图标"""
        try:
            # 尝试设置图标
            import os
            icon_path = "nova_icon.png"
            if os.path.exists(icon_path):
                # 检查是否为Windows系统
                import platform
                if platform.system() == "Windows":
                    self.root.iconbitmap(icon_path)
                else:
                    # 对于非Windows系统，使用PhotoImage设置图标
                    from PIL import Image, ImageTk
                    icon_image = Image.open(icon_path)
                    photo = ImageTk.PhotoImage(icon_image)
                    self.root.iconphoto(True, photo)
                    # 保存引用以防被垃圾回收
                    self.icon_photo = photo
        except Exception as e:
            print(f"Could not load icon: {e}")
            # 如果无法加载图标，不显示错误（图标不是必需的）
    
    def clear_info(self):
        """清空信息"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            self.control_panel.clear_info()
    
    def update_info(self, result, category):
        """更新图片信息"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            self.control_panel.update_info(result, category)
    
    def get_image(self):
        """获取图片的入口方法"""
        # 如果正在加载，忽略重复点击
        if self.is_loading:
            return
            
        # 设置加载状态
        self.is_loading = True
        
        # 禁用按钮，防止重复点击
        self.refresh_button.config(state=tk.DISABLED)
        
        # 显示加载状态
        self.show_loading()
        
        # 获取选中的类别
        category = self.control_panel.get_selected_category()
        if category == "random":
            categories = self.image_fetcher.get_available_categories()
            category = random.choice(categories)
        
        # 使用线程执行同步任务，避免阻塞UI
        import threading
        
        def fetch_image_thread():
            try:
                result, image_data, is_gif = self.image_fetcher.fetch_image(category)
                # 在主线程中更新UI
                self.root.after(0, lambda r=result, i=image_data, g=is_gif: self._on_image_fetched_sync(r, i, g))
            except Exception as e:
                # 在主线程中处理错误
                error = e  # 创建局部变量避免闭包问题
                self.root.after(0, lambda: self._on_image_fetched_sync(error, None, False))
        
        # 启动后台线程
        thread = threading.Thread(target=fetch_image_thread)
        thread.daemon = True
        thread.start()
    
    def get_random_image(self):
        """获取随机类别图片"""
        # 如果正在加载，忽略重复点击
        if self.is_loading:
            return
            
        # 设置加载状态
        self.is_loading = True
        
        # 禁用按钮，防止重复点击
        self.refresh_button.config(state=tk.DISABLED)
        
        # 显示加载状态
        self.show_loading()
        
        # 获取随机类别
        categories = self.image_fetcher.get_available_categories()
        category = random.choice(categories)
        
        # 使用线程执行同步任务，避免阻塞UI
        import threading
        
        def fetch_image_thread():
            try:
                result, image_data, is_gif = self.image_fetcher.fetch_image(category)
                # 在主线程中更新UI
                self.root.after(0, lambda r=result, i=image_data, g=is_gif: self._on_image_fetched_sync(r, i, g))
            except Exception as e:
                # 在主线程中处理错误
                error = e  # 创建局部变量避免闭包问题
                self.root.after(0, lambda: self._on_image_fetched_sync(error, None, False))
        
        # 启动后台线程
        thread = threading.Thread(target=fetch_image_thread)
        thread.daemon = True
        thread.start()
    
    def show_loading(self):
        """显示加载状态"""
        # 隐藏图片标签
        self.image_label.place_forget()
        
        # 显示加载标签 - 使用居中布局
        self.loading_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # 清空信息
        self.clear_info()
    
    def hide_loading(self):
        """隐藏加载状态"""
        # 隐藏加载标签 - 使用place_forget()正确移除
        self.loading_label.place_forget()
        
        # 显示图片标签 - 使用居中布局
        self._center_image()
    
    def _on_image_fetched_sync(self, result, image_data, is_gif):
        """同步处理图片获取结果"""
        self.is_loading = False
        self.hide_loading()
        self.refresh_button.config(state=tk.NORMAL)
        
        if isinstance(result, Exception):
            messagebox.showerror("Error", f"Failed to fetch image: {str(result)}")
            return
        
        # 保存图片数据
        self.original_image = image_data
        self.is_gif = is_gif
        
        # 显示图片
        self.display_image()
        
        # 更新控制面板信息
        self.control_panel.update_info(result, self.control_panel.get_selected_category())
    
    def display_image(self):
        """显示当前图片"""
        if not self.original_image:
            return
        
        # 隐藏加载状态
        self.hide_loading()
        
        # 计算合适的显示尺寸
        display_width, display_height = self.calculate_display_size()
        
        # 缩放图片
        self.scaled_image = self.resize_image(self.original_image, display_width, display_height)
        
        # 创建PhotoImage对象
        if self.is_gif:
            # 处理GIF
            self.current_photo = ImageTk.PhotoImage(self.scaled_image)
        else:
            # 处理静态图片
            self.current_photo = ImageTk.PhotoImage(self.scaled_image)
        
        # 更新图片标签
        self.image_label.config(image=self.current_photo)
        
        # 显示图片标签
        self.image_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # 启用刷新按钮
        self.refresh_button.config(state=tk.NORMAL)
    
    def calculate_display_size(self):
        """计算合适的图片显示尺寸"""
        # 获取图片显示区域的可用尺寸
        image_frame_width = self.image_frame.winfo_width()
        image_frame_height = self.image_frame.winfo_height()
        
        # 如果框架尺寸未知，使用默认值
        if image_frame_width <= 1:
            image_frame_width = 600
        if image_frame_height <= 1:
            image_frame_height = 400
        
        # 考虑边距，留出一些空间
        max_width = image_frame_width - 40
        max_height = image_frame_height - 40
        
        # 获取原始图片尺寸
        original_width, original_height = self.original_image.size
        
        # 计算缩放比例
        width_ratio = max_width / original_width
        height_ratio = max_height / original_height
        
        # 选择较小的比例以确保图片完全显示
        ratio = min(width_ratio, height_ratio, 1.0)  # 限制最大缩放为原始尺寸
        
        # 计算新的尺寸
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        
        # 确保最小尺寸
        new_width = max(new_width, 50)
        new_height = max(new_height, 50)
        
        return new_width, new_height
    
    def resize_image(self, image, target_width, target_height):
        """
        将图片缩放到指定尺寸
        
        Args:
            image: PIL Image对象
            target_width: 目标宽度
            target_height: 目标高度
            
        Returns:
            PIL Image对象: 缩放后的图片
        """
        # 获取原始图片尺寸
        original_width, original_height = image.size
        
        # 计算缩放比例
        width_ratio = target_width / original_width
        height_ratio = target_height / original_height
        
        # 选择较小的比例以确保图片完全显示且不失真
        ratio = min(width_ratio, height_ratio)
        
        # 计算新的尺寸
        new_width = max(int(original_width * ratio), 50)
        new_height = max(int(original_height * ratio), 50)
        
        # 使用resize方法进行精确缩放，可以处理放大和缩小
        resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        return resized_image
    
    async def _fetch_image(self, category):
        """异步获取图片的内部方法"""
        try:
            # 获取图片
            result = await self.client.get_image(category)
            
            # 下载图片
            response = requests.get(result.url, timeout=10)
            
            image_data = BytesIO(response.content)
            
            # 打开并调整图片大小
            image = await self._load_and_resize_image(image_data)
            
            # 转换为Tkinter可用的格式
            photo = ImageTk.PhotoImage(image)
            
            # 更新图片显示
            self.root.after(0, self._update_image_display, photo)
            
            # 更新信息
            self.root.after(0, self.update_info, result, category)
            
        except requests.RequestException as e:
            self.root.after(0, messagebox.showerror, "Network Error", f"Failed to download image: {str(e)}")
        except Exception as e:
            self.root.after(0, messagebox.showerror, "Error", f"Failed to get image: {str(e)}")
        finally:
            # 重置加载状态
            self.is_loading = False
            # 重新启用按钮
            self.root.after(0, self.refresh_button.config, {'state': tk.NORMAL})
            # 隐藏加载状态
            self.root.after(0, self.hide_loading)
    
    async def _load_and_resize_image(self, image_data):
        """加载并调整图片大小"""
        # 打开图片
        image = Image.open(image_data)
        
        # 保存原始图片数据
        self.original_image = image.copy()
        
        # 检查是否为GIF格式
        self.is_gif = (image.format == 'GIF')
        
        # 调整图片大小以适应显示区域
        resized_image = self.resize_image_to_fit(image)
        
        return resized_image
    
    def resize_image_to_fit(self, image):
        """调整图片大小以适应显示区域"""
        # 强制更新UI布局，确保尺寸信息正确
        self.root.update_idletasks()
        
        # 获取显示区域大小
        if self.ui_visible:
            # UI显示时，使用图片框架的大小
            display_width = self.image_frame.winfo_width()
            display_height = self.image_frame.winfo_height()
        else:
            # UI隐藏时，使用整个窗口的大小
            display_width = self.root.winfo_width()
            display_height = self.root.winfo_height()
        
        # 如果尺寸无效或太小，使用默认大小
        if display_width <= 1 or display_height <= 1:
            display_width, display_height = 700, 500
        
        # 减去边距，但确保最小尺寸
        display_width = max(display_width - 20, 100)  # 最小100像素
        display_height = max(display_height - 20, 100)  # 最小100像素
        
        # 如果是GIF格式，使用特殊处理
        if image.format == 'GIF':
            return self.resize_gif_image(image, display_width, display_height)
        else:
            # 对于静态图片，也使用resize方法，确保可以放大和缩小
            return self.resize_static_image(image, display_width, display_height)
    
    def resize_gif_image(self, image, max_width, max_height):
        """调整GIF图片大小"""
        # 获取原始GIF的尺寸
        original_width, original_height = image.size
        
        # 计算缩放比例，保持宽高比
        width_ratio = max_width / original_width
        height_ratio = max_height / original_height
        ratio = min(width_ratio, height_ratio)
        
        # 计算新尺寸
        new_width = max(int(original_width * ratio), 50)
        new_height = max(int(original_height * ratio), 50)
        
        # 使用resize方法进行精确缩放，可以处理放大和缩小
        resized_frame = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        return resized_frame
    
    def resize_static_image(self, image, max_width, max_height):
        """调整静态图片大小"""
        # 获取原始图片的尺寸
        original_width, original_height = image.size
        
        # 计算缩放比例，保持宽高比
        width_ratio = max_width / original_width
        height_ratio = max_height / original_height
        ratio = min(width_ratio, height_ratio)
        
        # 计算新尺寸
        new_width = max(int(original_width * ratio), 50)
        new_height = max(int(original_height * ratio), 50)
        
        # 使用resize方法进行精确缩放，可以处理放大和缩小
        resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        return resized_image
    
    def start_window_monitoring(self):
        """启动窗口大小监控"""
        self.monitor_window_size()
    
    def monitor_window_size(self):
        """监控窗口大小变化"""
        # 获取当前窗口尺寸
        current_size = (self.root.winfo_width(), self.root.winfo_height())
        
        # 检查窗口尺寸是否发生变化
        if current_size != self.last_window_size:
            self.last_window_size = current_size
            
            # 触发重新缩放
            self.trigger_resize()
        
        # 每500毫秒检查一次
        self.root.after(500, self.monitor_window_size)
    
    def on_window_resize(self, event):
        """窗口大小变化时的处理"""
        # 只处理窗口大小变化事件
        if event.widget == self.root:
            # 更新窗口尺寸记录，触发重新缩放
            self.last_window_size = (0, 0)
            # 动态调整Image Info的wraplength
            self.adjust_image_info_wraplength()
        # 其他事件只记录尺寸，缩放由监控器处理
    
    def adjust_image_info_wraplength(self):
        """动态调整Image Info字段的wraplength以适应窗口大小"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            self.control_panel.adjust_image_info_wraplength()
    
    def delayed_gif_resize(self):
        """延迟GIF缩放"""
        if self.original_image and self.current_photo:
            self.immediate_resize()
    
    def immediate_resize(self):
        """立即调整图片大小"""
        if self.original_image and self.current_photo:
            # 重新调整图片大小
            resized_image = self.resize_image_to_fit(self.original_image)
            
            # 保存缩放后的图片
            self.scaled_image = resized_image
            
            # 转换为Tkinter可用的格式
            photo = ImageTk.PhotoImage(resized_image)
            
            # 更新图片显示
            self._update_image_display(photo)
            
            # 更新图片引用
            self.current_photo = photo
    
    def _update_image_display(self, photo):
        """更新图片显示"""
        # 更新图片显示
        self.image_label.config(image=photo)
        # 保存引用，防止垃圾回收
        self.current_photo = photo
        
        # 确保图片标签使用居中布局
        self._center_image()
    
    def _center_image(self):
        """居中显示图片"""
        # 强制更新UI布局，确保尺寸正确
        self.root.update_idletasks()
        
        # 应用居中布局
        self.image_label.place(relx=0.5, rely=0.5, anchor="center")
    
    def toggle_ui(self):
        """显示/隐藏UI控件"""
        self.ui_visible = not self.ui_visible
        
        if self.ui_visible:
            # 显示控制面板
            self.control_frame.grid()
            self.toggle_ui_button.config(text="Hide UI")
            # 恢复网格配置
            self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据剩余空间
            self.main_frame.columnconfigure(1, weight=0)  # 控制面板保持固定宽度
        else:
            # 隐藏控制面板
            self.control_frame.grid_remove()
            self.toggle_ui_button.config(text="Show UI")
            # 调整网格配置，让图片区域占据全部空间
            self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据所有空间
            self.main_frame.columnconfigure(1, weight=0)  # 控制面板不占用空间
        
        # 强制图片框架扩展到整个可用空间
        self.image_frame.grid(sticky="nsew")
        
        # 延迟重新应用居中布局，确保布局完全更新
        self.root.after(50, self._ensure_center_after_layout_change)
    
    def _ensure_center_after_layout_change(self):
        """确保在布局变化后图片正确居中"""
        if hasattr(self, 'image_label') and self.current_photo:
            # 再次强制图片框架扩展到整个可用空间
            self.image_frame.grid(sticky="nsew")
            
            # 再次更新UI布局
            self.root.update_idletasks()
            
            # 重新应用居中布局
            self.image_label.place(relx=0.5, rely=0.5, anchor="center")
            
            # 最终居中检查
            self.root.after(100, self._final_center_check)
    
    def _final_center_check(self):
        """最终居中检查"""
        if hasattr(self, 'image_label') and self.current_photo:
            # 确保图片框架扩展到整个可用空间
            self.image_frame.grid(sticky="nsew")
            
            # 更新布局
            self.root.update_idletasks()
            
            # 最终居中调整
            self.image_label.place(relx=0.5, rely=0.5, anchor="center")
    
    def hide_window(self):
        """隐藏窗口UI控件，但保留图片显示"""
        # 保存当前窗口状态
        self.window_hidden = True
        
        # 保存当前窗口位置和大小，以便恢复时使用
        self.saved_geometry = self.root.geometry()
        
        # 保存UI可见状态，以便恢复时使用
        self.saved_ui_visible = self.ui_visible
        
        # 隐藏UI控件：顶栏和控制面板
        self.top_toolbar.pack_forget()
        if self.ui_visible:
            # 如果UI是可见的，隐藏控制面板
            self.control_frame.grid_remove()
        
        # 让图片显示区域占据整个窗口空间
        self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据所有空间
        self.main_frame.columnconfigure(1, weight=0)   # 控制面板不占用空间
        self.image_frame.grid(sticky="nsew")          # 图片框架扩展到整个可用空间
        
        # 移除窗口装饰（标题栏、边框等）
        self.root.overrideredirect(True)
        
        # 设置窗口为全屏模式，但保持当前大小
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        
        # 重新设置窗口位置和大小，确保没有边框
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
        # 更新按钮文本
        self.hide_window_button.config(text="Window Hidden", state=tk.DISABLED)
        
        # 绑定图片点击事件来恢复窗口
        self.image_label.bind("<Button-1>", self.restore_window)
        
        # 设置窗口始终置顶，以便用户能够点击图片恢复
        self.root.attributes("-topmost", True)
        
        # 强制刷新UI布局
        self.root.update_idletasks()
        
        print("Window hidden. Click on the image to restore.")
    
    def restore_window(self, event=None):
        """恢复窗口显示"""
        # 恢复窗口状态
        self.window_hidden = False
        
        # 恢复窗口装饰
        self.root.overrideredirect(False)
        
        # 恢复窗口几何设置
        if hasattr(self, 'saved_geometry') and self.saved_geometry:
            self.root.geometry(self.saved_geometry)
        
        # 为了确保正确的布局顺序，先移除所有组件，然后按正确顺序重新添加
        self.top_toolbar.pack_forget()
        self.main_frame.pack_forget()
        
        # 重新显示顶栏，确保在顶部
        self.top_toolbar.pack(fill=tk.X, side=tk.TOP)
        
        # 重新显示主框架
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 恢复UI可见状态
        if hasattr(self, 'saved_ui_visible'):
            if self.saved_ui_visible:
                # 如果UI原本是可见的，显示控制面板
                self.control_frame.grid()
                self.toggle_ui_button.config(text="Hide UI")
                # 恢复网格配置
                self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据剩余空间
                self.main_frame.columnconfigure(1, weight=0)  # 控制面板保持固定宽度
            else:
                # 如果UI原本是隐藏的，保持控制面板隐藏
                self.control_frame.grid_remove()
                self.toggle_ui_button.config(text="Show UI")
                # 调整网格配置，让图片区域占据全部空间
                self.main_frame.columnconfigure(0, weight=1)  # 图片区域占据所有空间
                self.main_frame.columnconfigure(1, weight=0)  # 控制面板不占用空间
        
        # 更新按钮文本和状态
        self.hide_window_button.config(text="Hide Window", state=tk.NORMAL)
        
        # 移除图片点击事件绑定
        self.image_label.unbind("<Button-1>")
        
        # 取消窗口置顶
        self.root.attributes("-topmost", False)
        
        # 强制刷新UI
        self.root.update_idletasks()
        
        # 延迟重新应用居中布局，确保布局完全更新
        self.root.after(50, self._ensure_center_after_layout_change)
        
        print("Window restored.")
    
    def trigger_resize(self):
        """触发图片重新缩放（用于UI布局变化时）"""
        # 更新窗口尺寸记录，触发重新缩放
        self.last_window_size = (0, 0)
        
        # 如果图片已加载，立即重新缩放
        if self.original_image and self.current_photo:
            if self.is_gif:
                # GIF使用延迟缩放
                if self.resize_timer:
                    self.root.after_cancel(self.resize_timer)
                self.resize_timer = self.root.after(self.resize_delay, self.delayed_gif_resize)
            else:
                # 静态图片立即缩放
                self.immediate_resize()
    
    def toggle_additional_info(self):
        """显示/隐藏Additional Info"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            self.control_panel.toggle_additional_info()
    
    def update_additional_info_visibility(self):
        """更新Additional Info的可见性"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            # 不需要显式调用此方法，应通过ControlPanel类内部逻辑处理
            pass
    
    def open_settings(self):
        """打开设置对话框"""
        # 这个方法现在由ControlPanel类处理
        if hasattr(self, 'control_panel'):
            self.control_panel.open_settings()
    
    def update_ui_scaling(self):
        """更新UI缩放"""
        # 计算缩放后的字体大小
        font_size = self._get_scaled_font_size()
        
        # 更新控制面板宽度
        self._update_control_panel_scaling()
        
        # 更新所有UI元素的样式
        self._update_widget_styles(font_size)
        
        # 更新特殊组件
        self._update_special_components(font_size)
        
        # 刷新UI
        self.root.update_idletasks()
        
        # 重新调整图片大小
        self._update_image_scaling()
    
    def _get_scaled_font_size(self):
        """计算缩放后的字体大小"""
        base_font_size = 9
        return max(8, int(base_font_size * self.ui_scaling))
    
    def _update_control_panel_scaling(self):
        """更新控制面板的缩放"""
        self.control_frame.configure(width=int(250 * self.ui_scaling))
    
    def _update_widget_styles(self, font_size):
        """更新通用UI组件的样式"""
        style = ttk.Style()
        style.configure('TButton', font=('Arial', font_size))
        style.configure('TLabel', font=('Arial', font_size))
        style.configure('Link.TLabel', font=('Arial', font_size))
        style.configure('TCombobox', font=('Arial', font_size))
    
    def _update_special_components(self, font_size):
        """更新特殊组件的样式"""
        # 更新Source链接的字体大小
        if hasattr(self, 'image_info_fields') and 'Source' in self.image_info_fields:
            self.image_info_fields["Source"].config(font=('', font_size))
    
    def _update_image_scaling(self):
        """更新图片缩放"""
        # 如果图片已加载，重新调整图片大小
        if self.original_image:
            self.immediate_resize()

if __name__ == "__main__":
    # 检查并安装必要的库
    try:
        from PIL import Image, ImageTk
    except ImportError:
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
        from PIL import Image, ImageTk

    try:
        import requests
    except ImportError:
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
        import requests

    # 运行应用
    root = tk.Tk()
    app = NekosBestGUI(root)
    
    # 启动主循环
    root.mainloop()

# Exception in Tkinter callback
# Traceback (most recent call last):
#   File "/usr/lib64/python3.14/tkinter/__init__.py", line 2088, in __call__
#     return self.func(*args)
#            ~~~~~~~~~^^^^^^^
#   File "/usr/lib64/python3.14/tkinter/__init__.py", line 876, in callit
#     func(*args, **kw)
#     ~~~~^^^^^^^^^^^^^
#   File "/home/spaceman233/PycharmProjects/NekoDownloader/gui_app.py", line 380, in <lambda>
#     self.root.after(0, lambda: self._on_image_fetched_sync(e, None, False))
#                                                            ^
# NameError: cannot access free variable 'e' where it is not associated with a value in enclosing scope