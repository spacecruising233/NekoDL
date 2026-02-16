import os
import json
import platform
from pathlib import Path


class SettingsManager:
    """设置管理器类，负责保存和加载应用程序设置"""
    
    def __init__(self):
        self.settings = {
            "ui_scaling": 1.0,
            "window_width": 1000,
            "window_height": 700,
            "window_x": None,
            "window_y": None,
            "theme": "dark",
            "last_category": "neko",
            "auto_save_path": None
        }
        self.settings_file = self._get_settings_file_path()
        
    def _get_settings_file_path(self):
        """获取设置文件路径，根据操作系统确定"""
        system = platform.system()
        
        if system == "Windows":
            # Windows: %USERPROFILE%\.config\nekodl\settings.json
            user_profile = os.environ.get('USERPROFILE')
            if not user_profile:
                user_profile = os.path.expanduser("~")
            config_dir = Path(user_profile) / ".config" / "nekodl"
        else:
            # Unix-like (Linux, macOS): ~/.config/nekodl/settings.json
            config_dir = Path.home() / ".config" / "nekodl"
        
        # 创建配置目录（如果不存在）
        config_dir.mkdir(parents=True, exist_ok=True)
        
        return config_dir / "settings.json"
    
    def load_settings(self):
        """从文件加载设置"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # 更新默认设置，保留未在文件中定义的设置
                    self.settings.update(loaded_settings)
                    return True
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Failed to load settings from {self.settings_file}: {e}")
            # 如果加载失败，使用默认设置
            return False
        return True
    
    def save_settings(self):
        """保存设置到文件"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error: Failed to save settings to {self.settings_file}: {e}")
            return False
    
    def get(self, key, default=None):
        """获取设置值"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """设置值并自动保存"""
        self.settings[key] = value
        return self.save_settings()
    
    def update(self, settings_dict):
        """批量更新设置并保存"""
        self.settings.update(settings_dict)
        return self.save_settings()
    
    def get_settings_file_path(self):
        """获取设置文件路径"""
        return str(self.settings_file)