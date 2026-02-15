import asyncio
import random
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageSequence
import requests
from io import BytesIO
from nekosbest import Client
from nekosbest.models import CATEGORIES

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
        
        # 创建客户端
        self.client = Client()
        
        # 图片引用，防止垃圾回收
        self.current_photo = None
        
        # 异步任务状态管理
        self.is_loading = False
        self.loop = asyncio.new_event_loop()
        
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
        
        # UI缩放比例
        self.ui_scaling = 1.0
        
        # 当前Source URL
        self.current_source_url = None
        
        # Additional Info可见性状态
        self.additional_info_visible = False
        
        # 创建UI组件
        self.create_widgets()
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_window_resize)
        
        # 启动窗口大小监控
        self.start_window_monitoring()
        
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
        
        # 控制面板内容
        self.create_control_panel()
    
    def create_control_panel(self):
        """创建控制面板"""
        # 控制面板标题
        title_label = ttk.Label(self.control_frame, text="NekoDL", font=("Arial", 14, "bold"))
        title_label.pack(pady=(10, 20))
        
        # 类别选择
        category_frame = ttk.Frame(self.control_frame)
        category_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(category_frame, text="Category:").pack(anchor="w")
        self.category_var = tk.StringVar(value="random")
        self.category_combobox = ttk.Combobox(
            category_frame, 
            textvariable=self.category_var, 
            values=["random"] + list(CATEGORIES),
            width=20
        )
        self.category_combobox.pack(fill=tk.X, pady=5)
        
        # 随机按钮
        random_button = ttk.Button(
            self.control_frame, 
            text="Random Category", 
            command=self.get_random_image,
            width=20
        )
        random_button.pack(pady=5)
        
        # 分隔线
        separator = ttk.Separator(self.control_frame, orient="horizontal")
        separator.pack(fill=tk.X, padx=10, pady=10)
        
        # 控制按钮区域
        control_buttons_frame = ttk.Frame(self.control_frame)
        control_buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Additional Info 显示/隐藏按钮
        self.toggle_additional_info_button = ttk.Button(
            control_buttons_frame, 
            text="Show Additional Info", 
            command=self.toggle_additional_info,
            width=15
        )
        self.toggle_additional_info_button.pack(side=tk.LEFT, pady=5)
        
        # 下载按钮
        self.download_button = ttk.Button(
            control_buttons_frame,
            text="Download",
            command=self.download_current_image,
            width=10
        )
        self.download_button.pack(side=tk.LEFT, padx=(5, 0), pady=5)
        
        # 设置按钮
        self.settings_button = ttk.Button(
            control_buttons_frame, 
            text="Settings", 
            command=self.open_settings,
            width=8
        )
        self.settings_button.pack(side=tk.RIGHT, pady=5)
        
        # 创建可选信息区域（现在是主要的Image Info）
        self.image_info_label = ttk.Label(self.control_frame, text="Image Info:", font=("Arial", 12, "bold"))
        self.image_info_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        # 创建可选信息框架
        self.image_info_frame = ttk.Frame(self.control_frame)
        self.image_info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建可选信息字段变量
        self.image_info_fields = {
            "Author": ttk.Label(self.image_info_frame, text="Author: ", wraplength=200, justify=tk.LEFT),
            "Source": ttk.Label(self.image_info_frame, text="Source: ", wraplength=200, justify=tk.LEFT, cursor="hand2", foreground="#0078d4"),
            "Anime": ttk.Label(self.image_info_frame, text="Anime: ", wraplength=200, justify=tk.LEFT)
        }
        
        # 设置Image Info框架的网格权重，使其可以自适应
        self.image_info_frame.columnconfigure(0, weight=1)
        
        # 初始隐藏所有可选字段
        for label in self.image_info_fields.values():
            label.grid_forget()
        
        # 绑定Source标签的点击事件
        self.image_info_fields["Source"].bind("<Button-1>", self.open_source_url)
        
        # 为Source标签添加鼠标悬停效果
        self.image_info_fields["Source"].bind("<Enter>", self.on_link_hover)
        self.image_info_fields["Source"].bind("<Leave>", self.on_link_leave)
        
        # 创建附加信息区域（默认隐藏）
        self.additional_info_label = ttk.Label(self.control_frame, text="Additional Info:", font=("Arial", 12, "bold"))
        
        # 创建附加信息框架
        self.additional_info_frame = ttk.Frame(self.control_frame)
        
        # 创建附加信息字段变量
        self.additional_info_fields = {
            "Category": ttk.Label(self.additional_info_frame, text="Category: "),
            "Format": ttk.Label(self.additional_info_frame, text="Format: ")
        }
        
        # 布局附加信息字段
        for i, (key, label) in enumerate(self.additional_info_fields.items()):
            label.grid(row=i, column=0, sticky="w", pady=2)
            
        # 设置网格权重
        self.additional_info_frame.columnconfigure(0, weight=1)
        
        # 默认隐藏附加信息
        self.update_additional_info_visibility()
    
    def on_link_hover(self, event):
        """鼠标悬停在链接上时的效果"""
        # 添加下划线效果，保持当前字体大小
        current_font = event.widget.cget("font")
        if isinstance(current_font, str):
            # 如果是字符串格式的字体，添加下划线
            event.widget.config(font=(current_font, "underline"))
        else:
            # 如果是元组格式，保持字体大小添加下划线
            font_family = "Arial"
            font_size = 9  # 默认大小
            if hasattr(self, 'ui_scaling'):
                font_size = max(8, int(9 * self.ui_scaling))
            event.widget.config(font=(font_family, font_size, "underline"))
    
    def on_link_leave(self, event):
        """鼠标离开链接时的效果"""
        # 移除下划线效果，恢复当前字体大小
        current_font = event.widget.cget("font")
        if isinstance(current_font, str):
            # 如果是字符串格式的字体，移除下划线
            event.widget.config(font=current_font.replace(" underline", ""))
        else:
            # 如果是元组格式，恢复字体大小
            font_family = "Arial"
            font_size = 9  # 默认大小
            if hasattr(self, 'ui_scaling'):
                font_size = max(8, int(9 * self.ui_scaling))
            event.widget.config(font=(font_family, font_size))
    
    def open_source_url(self, event):
        """打开Source URL"""
        if hasattr(self, 'current_source_url') and self.current_source_url:
            import webbrowser
            webbrowser.open(self.current_source_url)
    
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
        # 清空所有附加信息字段
        if hasattr(self, 'additional_info_fields'):
            for key, label in self.additional_info_fields.items():
                label.config(text=f"{key}: ")
                label.grid(row=list(self.additional_info_fields.keys()).index(key), column=0, sticky="w", pady=2)
        
        # 清空所有图片信息字段
        if hasattr(self, 'image_info_fields'):
            for key, label in self.image_info_fields.items():
                label.config(text=f"{key}: ")
                label.grid_forget()
        
        # 清空当前Source URL
        self.current_source_url = None
    
    def update_info(self, result, category):
        """更新图片信息"""
        # 保存Source URL for clicking
        self.current_source_url = result.source_url
        
        # 更新附加信息字段
        if hasattr(self, 'additional_info_fields'):
            self.additional_info_fields["Category"].config(text=f"Category: {category}")
            self.additional_info_fields["Format"].config(text=f"Format: {'GIF' if self.is_gif else 'Image'}")
        
        # 更新图片信息字段
        if hasattr(self, 'image_info_fields'):
            # 重置可选字段位置
            row = 0
            
            # 更新可选字段 - Author (Artist)
            if result.artist_name:
                self.image_info_fields["Author"].config(text=f"Author: {result.artist_name}")
                self.image_info_fields["Author"].grid(row=row, column=0, sticky="w", pady=2)
                row += 1
            else:
                self.image_info_fields["Author"].grid_forget()
            
            # 更新可选字段 - Source
            if result.source_url:
                self.image_info_fields["Source"].config(
                    text=f"Source: {result.source_url}",
                    foreground="#0078d4"  # 确保保持蓝色
                )
                self.image_info_fields["Source"].grid(row=row, column=0, sticky="w", pady=2)
                row += 1
            else:
                self.image_info_fields["Source"].grid_forget()
            
            # 更新可选字段 - Anime
            if result.anime_name:
                self.image_info_fields["Anime"].config(text=f"Anime: {result.anime_name}")
                self.image_info_fields["Anime"].grid(row=row, column=0, sticky="w", pady=2)
            else:
                self.image_info_fields["Anime"].grid_forget()
    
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
        category = self.category_var.get()
        if category == "random":
            category = random.choice(CATEGORIES)
        
        # 使用线程执行异步任务，避免阻塞UI
        import concurrent.futures
        executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self.current_task = executor.submit(self._run_async_task, category)
        executor.shutdown(wait=False)
    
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
        category = random.choice(CATEGORIES)
        
        # 使用线程执行异步任务，避免阻塞UI
        import concurrent.futures
        executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self.current_task = executor.submit(self._run_async_task, category)
        executor.shutdown(wait=False)
    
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
    
    def _run_async_task(self, category):
        """在线程中运行异步任务"""
        # 在线程中运行异步任务
        try:
            # 创建新的事件循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(self._fetch_image(category))
            finally:
                loop.close()
        except Exception as e:
            # 错误处理要在UI线程中进行
            self.root.after(0, messagebox.showerror, "Error", f"Failed to run async task: {str(e)}")
    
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
        if hasattr(self, 'image_info_frame'):
            # 获取Image Info框架的当前宽度
            frame_width = self.image_info_frame.winfo_width()
            
            # 如果框架宽度大于0（已显示），则动态调整wraplength
            if frame_width > 0:
                # 设置wraplength为框架宽度减去边距
                wraplength = max(frame_width - 20, 100)  # 最小100像素
                
                # 更新所有Image Info字段的wraplength
                for label in self.image_info_fields.values():
                    label.config(wraplength=wraplength)
    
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
        
        # 强制更新UI布局，确保尺寸正确
        self.root.update_idletasks()
        
        # 立即触发重新缩放
        self.trigger_resize()
        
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
        self.additional_info_visible = not self.additional_info_visible
        self.update_additional_info_visibility()
    
    def update_additional_info_visibility(self):
        """更新Additional Info的可见性"""
        if self.additional_info_visible:
            # 显示附加信息
            self.additional_info_label.pack(anchor="w", padx=10, pady=(10, 5))
            self.additional_info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
            self.toggle_additional_info_button.config(text="Hide Additional Info")
        else:
            # 隐藏附加信息
            self.additional_info_label.pack_forget()
            self.additional_info_frame.pack_forget()
            self.toggle_additional_info_button.config(text="Show Additional Info")
    
    def open_settings(self):
        """打开设置对话框"""
        # 创建设置窗口
        SettingsWindow(self.root, self)
    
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



class SettingsWindow:
    """设置窗口类"""
    def __init__(self, parent, gui_instance):
        self.parent = parent
        self.gui = gui_instance
        
        # 创建设置窗口
        self.window = tk.Toplevel(parent)
        self.window.title("Settings")
        
        # 根据UI缩放调整设置窗口大小
        window_width = int(350 * gui_instance.ui_scaling)
        window_height = int(200 * gui_instance.ui_scaling)
        self.window.geometry(f"{window_width}x{window_height}")
        self.window.resizable(False, False)
        
        # 设置窗口背景
        self.window.configure(background='#2d2d2d')
        
        # 创建设置框架
        settings_frame = ttk.Frame(self.window)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # UI缩放设置
        scaling_label = ttk.Label(settings_frame, text="UI Scaling:")
        scaling_label.pack(anchor="w", pady=(0, 5))
        
        # 缩放值变量
        self.scaling_var = tk.DoubleVar(value=gui_instance.ui_scaling)
        
        # 缩放滑块
        scaling_scale = ttk.Scale(
            settings_frame, 
            from_=0.5, 
            to=2.0, 
            orient=tk.HORIZONTAL, 
            variable=self.scaling_var, 
            length=200
        )
        scaling_scale.pack(pady=10)
        
        # 缩放值显示
        self.scaling_value_label = ttk.Label(settings_frame, text=f"Scale: {self.scaling_var.get():.1f}x")
        self.scaling_value_label.pack(pady=5)
        
        # 更新缩放值显示
        def update_scaling_label(event):
            self.scaling_value_label.config(text=f"Scale: {self.scaling_var.get():.1f}x")
        
        scaling_scale.bind("<Motion>", update_scaling_label)
        
        # 应用按钮
        apply_button = ttk.Button(
            settings_frame, 
            text="Apply", 
            command=self.apply_scaling,
            width=15
        )
        apply_button.pack(pady=15, fill=tk.X)
    
    def apply_scaling(self):
        """应用UI缩放设置"""
        # 获取缩放值
        scaling = self.scaling_var.get()
        
        # 应用缩放到GUI实例
        self.gui.ui_scaling = scaling
        self.gui.update_ui_scaling()
        
        # 关闭设置窗口
        self.window.destroy()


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
    try:
        root.mainloop()
    finally:
        # 关闭事件循环
        app.loop.close()