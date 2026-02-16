import random
import requests
from io import BytesIO
from PIL import Image
import json


class ImageFetcher:
    """图片获取后端类，负责与官方HTTPS API交互和图片下载功能"""
    
    def __init__(self):
        """初始化图片获取器"""
        self.base_url = "https://nekos.best/api/v2"
        self.current_result = None
        self.original_image = None
        self.is_gif = False
        self.available_categories = None
        
    def get_available_categories(self):
        """获取可用的图片类别列表"""
        if self.available_categories is None:
            try:
                response = requests.get(f"{self.base_url}/endpoints")
                response.raise_for_status()
                self.available_categories = list(response.json().keys())
            except Exception as e:
                # 如果获取失败，使用默认的类别列表
                self.available_categories = [
                    "neko", "kitsune", "waifu", "husbando", "baka", "bite", "blush", 
                    "bored", "cry", "cuddle", "dance", "facepalm", "feed", "handhold", 
                    "happy", "highfive", "hug", "kick", "kiss", "laugh", "nod", "nom", 
                    "nope", "pat", "poke", "pout", "punch", "shoot", "shrug", "slap", 
                    "sleep", "smile", "smug", "stare", "think", "thumbsup", "tickle", 
                    "wave", "wink", "yeet"
                ]
        return self.available_categories
    
    def fetch_image(self, category="random"):
        """
        获取指定类别的图片
        
        Args:
            category: 图片类别，默认为"random"
            
        Returns:
            tuple: (result_data, image_data, is_gif)
        """
        try:
            # 如果是随机类别，从所有类别中随机选择
            if category == "random":
                categories = self.get_available_categories()
                category = random.choice(categories)
            
            # 调用API获取图片信息
            api_url = f"{self.base_url}/{category}"
            response = requests.get(api_url)
            response.raise_for_status()
            
            # 解析API响应
            api_data = response.json()
            if not api_data.get("results") or len(api_data["results"]) == 0:
                raise Exception("No results found in API response")
            
            # 获取第一个结果
            result_data = api_data["results"][0]
            
            # 下载图片数据
            image_url = result_data["url"]
            image_response = requests.get(image_url)
            image_response.raise_for_status()
            
            # 创建PIL Image对象
            image_data = Image.open(BytesIO(image_response.content))
            
            # 检查是否为GIF
            is_gif = (image_data.format == 'GIF')
            
            # 保存当前结果和图片数据
            self.current_result = result_data
            self.original_image = image_data
            self.is_gif = is_gif
            
            return result_data, image_data, is_gif
            
        except Exception as e:
            raise Exception(f"Failed to fetch image: {str(e)}")
    
    def fetch_random_image(self):
        """获取随机类别的图片"""
        return self.fetch_image("random")
    
    def get_image_info(self):
        """获取当前图片的信息"""
        if not self.current_result:
            return None
            
        return {
            "author": self.current_result.get("artist_name"),
            "source_url": self.current_result.get("source_url"),
            "anime": self.current_result.get("anime_name"),
            "category": self.current_result.get("url", "").split("/")[-2] if self.current_result.get("url") else "unknown",
            "format": "GIF" if self.is_gif else "Image"
        }
    
    def save_image(self, file_path):
        """
        保存当前图片到指定路径
        
        Args:
            file_path: 保存路径
            
        Returns:
            bool: 是否保存成功
        """
        if not self.original_image:
            return False
            
        try:
            self.original_image.save(file_path)
            return True
        except Exception as e:
            raise Exception(f"Failed to save image: {str(e)}")
    
    def clear_current_image(self):
        """清空当前图片数据"""
        self.current_result = None
        self.original_image = None
        self.is_gif = False


# 同步包装器函数，用于保持与现有代码的兼容性
def run_async(func, *args):
    """
    同步包装器，用于保持与现有代码的兼容性
    
    Args:
        func: 同步函数
        *args: 函数参数
        
    Returns:
        函数执行结果
    """
    return func(*args)