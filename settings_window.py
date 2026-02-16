import tkinter as tk
from tkinter import ttk, messagebox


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
        
        # 保存设置到文件
        if self.gui.settings_manager.set('ui_scaling', scaling):
            messagebox.showinfo("Success", "Settings saved successfully!")
        else:
            messagebox.showwarning("Warning", "Failed to save settings to file.")
        
        # 关闭设置窗口
        self.window.destroy()