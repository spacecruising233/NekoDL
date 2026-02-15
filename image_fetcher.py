import asyncio
import random
import requests
from io import BytesIO
from PIL import Image
from nekosbest import Client
from nekosbest.models import CATEGORIES


class ImageFetcher:
    """图片获取后端类，负责与API交互和图片下载功能"""
    
    def __init__(self):
        """初始化图片获取器"""
        self.client = Client()
        self.current_result = None
        self.original_image = None
        self.is_gif = False
        
    async def fetch_image(self, category="random"):
        """
        获取指定类别的图片
        
        Args:
            category: 图片类别，默认为"random"
            
        Returns:
            tuple: (result, image_data, is_gif)
        """
        try:
            # 如果是随机类别，从所有类别中随机选择
            if category == "random":
                category = random.choice(list(CATEGORIES))
            
            # 获取图片
            result = await self.client.get_image(category)
            
            # 下载图片数据
            response = requests.get(result.url)
            response.raise_for_status()
            
            # 创建PIL Image对象
            image_data = Image.open(BytesIO(response.content))
            
            # 检查是否为GIF
            is_gif = (image_data.format == 'GIF')
            
            # 保存当前结果和图片数据
            self.current_result = result
            self.original_image = image_data
            self.is_gif = is_gif
            
            return result, image_data, is_gif
            
        except Exception as e:
            raise Exception(f"Failed to fetch image: {str(e)}")
    
    async def fetch_random_image(self):
        """获取随机类别的图片"""
        return await self.fetch_image("random")
    
    def get_image_info(self):
        """获取当前图片的信息"""
        if not self.current_result:
            return None
            
        return {
            "author": self.current_result.artist_name,
            "source_url": self.current_result.source_url,
            "anime": self.current_result.anime_name,
            "category": self.current_result.category,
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


# 异步包装器函数，用于GUI应用
def run_async(coro):
    """
    在事件循环中运行异步函数
    
    Args:
        coro: 异步协程
        
    Returns:
        Future: 异步任务的结果
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()