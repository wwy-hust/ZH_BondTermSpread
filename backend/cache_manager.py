"""
缓存管理模块
负责数据的读取和保存到cache目录
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any


class CacheManager:
    """缓存管理器"""
    
    def __init__(self, cache_dir: str = "cache"):
        """
        初始化缓存管理器
        
        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
    
    def save_data(self, filename: str, data: List[Dict[str, Any]]) -> bool:
        """
        保存数据到缓存文件
        
        Args:
            filename: 缓存文件名（如 'dr007.json'）
            data: 要保存的数据列表，每个元素包含 'date' 和 'value' 字段
        
        Returns:
            bool: 保存是否成功
        """
        try:
            filepath = self.cache_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存缓存失败 {filename}: {e}")
            return False
    
    def load_data(self, filename: str) -> Optional[List[Dict[str, Any]]]:
        """
        从缓存文件加载数据
        
        Args:
            filename: 缓存文件名
        
        Returns:
            数据列表，如果文件不存在或读取失败则返回None
        """
        try:
            filepath = self.cache_dir / filename
            if not filepath.exists():
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"加载缓存失败 {filename}: {e}")
            return None
    
    def cache_exists(self, filename: str) -> bool:
        """
        检查缓存文件是否存在
        
        Args:
            filename: 缓存文件名
        
        Returns:
            bool: 文件是否存在
        """
        filepath = self.cache_dir / filename
        return filepath.exists()
    
    def get_data_date_range(self, filename: str) -> Optional[tuple]:
        """
        获取缓存数据的日期范围
        
        Args:
            filename: 缓存文件名
        
        Returns:
            tuple: (最早日期, 最晚日期) 格式为 'YYYY-MM-DD'，如果数据不存在则返回None
        """
        data = self.load_data(filename)
        if not data or len(data) == 0:
            return None
        
        dates = [item['date'] for item in data if 'date' in item]
        if not dates:
            return None
        
        dates.sort()
        return (dates[0], dates[-1])
    
    def get_data_years(self, filename: str) -> set:
        """
        获取缓存数据中包含的年份集合
        
        Args:
            filename: 缓存文件名
        
        Returns:
            set: 年份集合，如 {2002, 2003, 2004, ...}
        """
        data = self.load_data(filename)
        if not data or len(data) == 0:
            return set()
        
        years = set()
        for item in data:
            if 'date' in item:
                try:
                    year = int(item['date'].split('-')[0])
                    years.add(year)
                except:
                    continue
        
        return years

