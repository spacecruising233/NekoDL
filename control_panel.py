import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from PIL import Image
import os
import random
from settings_window import SettingsWindow


class ControlPanel:
    """控制面板类，负责右侧面板的UI和逻辑"""
    
    def __init__(self, parent_frame, main_app):
        """
        初始化控制面板
        
        Args:
            parent_frame: 父级框架
            main_app: 主应用程序实例，用于回调
        """
        self.parent_frame = parent_frame
        self.main_app = main_app
        
        # UI状态
        self.additional_info_visible = False
        self.current_source_url = None
        
        # 创建UI组件
        self.create_widgets()
        
        # 绑定事件
        self.bind_events()
    
    def create_widgets(self):
        """创建控制面板的UI组件"""
        # 控制面板标题
        title_label = ttk.Label(self.parent_frame, text="NekoDL", font=("Arial", 14, "bold"))
        title_label.pack(pady=(10, 20))
        
        # 类别选择
        category_frame = ttk.Frame(self.parent_frame)
        category_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(category_frame, text="Category:").pack(anchor="w")
        # 从设置中加载最后选择的分类，如果没有则使用默认值"random"
        last_category = self.main_app.settings_manager.get('last_category', 'random')
        self.category_var = tk.StringVar(value=last_category)
        # 初始化类别选择框，值将在运行时动态设置
        self.category_combobox = ttk.Combobox(
            category_frame, 
            textvariable=self.category_var, 
            values=["random"],  # 初始值，将在运行时更新
            width=20
        )
        self.category_combobox.pack(fill=tk.X, pady=5)
        
        # 随机按钮
        random_button = ttk.Button(
            self.parent_frame, 
            text="Random Category", 
            command=self.get_random_image,
            width=20
        )
        random_button.pack(pady=5)
        
        # 分隔线
        separator = ttk.Separator(self.parent_frame, orient="horizontal")
        separator.pack(fill=tk.X, padx=10, pady=10)
        
        # 控制按钮区域
        control_buttons_frame = ttk.Frame(self.parent_frame)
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
        self.image_info_label = ttk.Label(self.parent_frame, text="Image Info:", font=("Arial", 12, "bold"))
        self.image_info_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        # 创建可选信息框架
        self.image_info_frame = ttk.Frame(self.parent_frame)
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
        
        # 创建附加信息区域（默认隐藏）
        self.additional_info_label = ttk.Label(self.parent_frame, text="Additional Info:", font=("Arial", 12, "bold"))
        
        # 创建附加信息框架
        self.additional_info_frame = ttk.Frame(self.parent_frame)
        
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
    
    def bind_events(self):
        """绑定事件处理"""
        # 绑定Source标签的点击事件
        self.image_info_fields["Source"].bind("<Button-1>", self.open_source_url)
        
        # 为Source标签添加鼠标悬停效果
        self.image_info_fields["Source"].bind("<Enter>", self.on_link_hover)
        self.image_info_fields["Source"].bind("<Leave>", self.on_link_leave)
    
    def on_link_hover(self, event):
        """鼠标悬停在链接上时的效果"""
        # 添加下划线效果，保持当前字体大小和颜色
        current_font = event.widget.cget("font")
        current_foreground = event.widget.cget("foreground")
        
        # 保存当前字体信息，以便在离开时恢复
        if not hasattr(event.widget, '_original_font'):
            event.widget._original_font = current_font
        
        if isinstance(current_font, str):
            # 如果是字符串格式的字体，解析字体信息
            # 假设格式为 "字体名 大小"，例如 "Arial 9"
            font_parts = current_font.split()
            if len(font_parts) >= 2:
                font_family = font_parts[0]
                try:
                    font_size = int(font_parts[1])
                    event.widget.config(font=(font_family, font_size, "underline"), foreground=current_foreground)
                except ValueError:
                    # 如果无法解析大小，使用默认值
                    event.widget.config(font=(font_family, 9, "underline"), foreground=current_foreground)
            else:
                # 如果格式不明确，使用默认字体
                event.widget.config(font=("Arial", 9, "underline"), foreground=current_foreground)
        else:
            # 处理其他字体格式（包括_tkinter.Tcl_Obj）
            try:
                # 尝试将字体转换为字符串，然后解析
                font_str = str(current_font)
                font_parts = font_str.split()
                if len(font_parts) >= 2:
                    font_family = font_parts[0]
                    try:
                        font_size = int(font_parts[1])
                        event.widget.config(font=(font_family, font_size, "underline"), foreground=current_foreground)
                    except ValueError:
                        # 如果无法解析大小，使用默认值
                        event.widget.config(font=(font_family, 9, "underline"), foreground=current_foreground)
                else:
                    # 如果格式不明确，使用默认字体
                    event.widget.config(font=("Arial", 9, "underline"), foreground=current_foreground)
            except:
                # 如果所有方法都失败，使用默认字体
                event.widget.config(font=("Arial", 9, "underline"), foreground=current_foreground)
    
    def on_link_leave(self, event):
        """鼠标离开链接时的效果"""
        # 移除下划线效果，恢复原始字体和颜色
        current_foreground = event.widget.cget("foreground")
        
        # 恢复原始字体
        if hasattr(event.widget, '_original_font'):
            original_font = event.widget._original_font
            if isinstance(original_font, tuple):
                # 如果是元组格式，直接使用
                event.widget.config(font=original_font, foreground=current_foreground)
            else:
                # 如果是字符串格式，解析并设置
                font_parts = original_font.split()
                if len(font_parts) >= 2:
                    font_family = font_parts[0]
                    try:
                        font_size = int(font_parts[1])
                        event.widget.config(font=(font_family, font_size), foreground=current_foreground)
                    except ValueError:
                        event.widget.config(font=(font_family, 9), foreground=current_foreground)
                else:
                    event.widget.config(font=("Arial", 9), foreground=current_foreground)
        else:
            # 如果没有保存原始字体，使用默认字体
            event.widget.config(font=("Arial", 9), foreground=current_foreground)
    
    def open_source_url(self, event):
        """打开Source URL"""
        if self.current_source_url:
            webbrowser.open(self.current_source_url)
    
    def download_current_image(self):
        """下载当前显示的图片到本地"""
        if not hasattr(self.main_app, 'original_image') or not self.main_app.original_image:
            messagebox.showwarning("Warning", "No image to download!")
            return
        
        from tkinter import filedialog
        
        # 生成默认文件名
        ext = '.gif' if hasattr(self.main_app, 'is_gif') and self.main_app.is_gif else '.png'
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
                self.main_app.original_image.save(file_path)
                messagebox.showinfo("Success", f"Image saved successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")
    
    def get_image(self):
        """获取图片的入口方法"""
        if hasattr(self.main_app, 'get_image'):
            self.main_app.get_image()
    
    def get_random_image(self):
        """获取随机类别图片"""
        if hasattr(self.main_app, 'get_random_image'):
            self.main_app.get_random_image()
    
    def toggle_additional_info(self):
        """切换附加信息显示/隐藏"""
        self.additional_info_visible = not self.additional_info_visible
        self.update_additional_info_visibility()
        
        # 更新按钮文本
        button_text = "Hide Additional Info" if self.additional_info_visible else "Show Additional Info"
        self.toggle_additional_info_button.config(text=button_text)
    
    def update_additional_info_visibility(self):
        """更新附加信息可见性"""
        if self.additional_info_visible:
            # 显示附加信息
            self.additional_info_label.pack(anchor="w", padx=10, pady=(10, 5))
            self.additional_info_frame.pack(fill=tk.X, padx=10, pady=5)
        else:
            # 隐藏附加信息
            self.additional_info_label.pack_forget()
            self.additional_info_frame.pack_forget()
    
    def clear_info(self):
        """清空信息"""
        # 清空所有附加信息字段
        for key, label in self.additional_info_fields.items():
            label.config(text=f"{key}: ")
            label.grid(row=list(self.additional_info_fields.keys()).index(key), column=0, sticky="w", pady=2)
        
        # 清空所有图片信息字段
        for key, label in self.image_info_fields.items():
            label.config(text=f"{key}: ")
            label.grid_forget()
        
        # 清空当前Source URL
        self.current_source_url = None
    
    def update_info(self, result, category):
        """更新图片信息"""
        # 保存Source URL for clicking
        self.current_source_url = result.get("source_url")
        
        # 更新附加信息字段
        self.additional_info_fields["Category"].config(text=f"Category: {category}")
        self.additional_info_fields["Format"].config(text=f"Format: {'GIF' if hasattr(self.main_app, 'is_gif') and self.main_app.is_gif else 'Image'}")
        
        # 更新图片信息字段
        # 重置可选字段位置
        row = 0
        
        # 更新可选字段 - Author (Artist)
        if result.get("artist_name"):
            self.image_info_fields["Author"].config(text=f"Author: {result.get('artist_name')}")
            self.image_info_fields["Author"].grid(row=row, column=0, sticky="w", pady=2)
            row += 1
        else:
            self.image_info_fields["Author"].grid_forget()
        
        # 更新可选字段 - Source
        if result.get("source_url"):
            self.image_info_fields["Source"].config(
                text=f"Source: {result.get('source_url')}",
                foreground="#0078d4"  # 确保保持蓝色
            )
            self.image_info_fields["Source"].grid(row=row, column=0, sticky="w", pady=2)
            row += 1
        else:
            self.image_info_fields["Source"].grid_forget()
        
        # 更新可选字段 - Anime
        if result.get("anime_name"):
            self.image_info_fields["Anime"].config(text=f"Anime: {result.get('anime_name')}")
            self.image_info_fields["Anime"].grid(row=row, column=0, sticky="w", pady=2)
        else:
            self.image_info_fields["Anime"].grid_forget()
    
    def adjust_image_info_wraplength(self):
        """动态调整Image Info字段的wraplength以适应窗口大小"""
        # 获取Image Info框架的当前宽度
        frame_width = self.image_info_frame.winfo_width()
        
        # 如果框架宽度大于0（已显示），则动态调整wraplength
        if frame_width > 0:
            # 设置wraplength为框架宽度减去边距
            wraplength = max(frame_width - 20, 100)  # 最小100像素
            
            # 更新所有Image Info字段的wraplength
            for label in self.image_info_fields.values():
                label.config(wraplength=wraplength)
    
    def open_settings(self):
        """打开设置对话框"""
        # 创建设置窗口
        SettingsWindow(self.parent_frame, self.main_app)
    
    def get_selected_category(self):
        """获取当前选中的类别"""
        category = self.category_var.get()
        # 保存当前选择的分类到设置
        self.main_app.settings_manager.set('last_category', category)
        return category
    
    def set_categories(self, categories):
        """
        动态设置类别选择框的值
        
        Args:
            categories: 可用的类别列表
        """
        # 更新类别选择框的值
        self.category_combobox.config(values=["random"] + categories)
        
        # 如果当前选中的值不在新列表中，设置为"random"
        current_value = self.category_var.get()
        if current_value != "random" and current_value not in categories:
            self.category_var.set("random")