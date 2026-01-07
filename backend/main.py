"""
FastAPI主应用
提供数据获取和更新API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Dict, Any
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.data_fetcher import fetch_all_data
from backend.cache_manager import CacheManager

app = FastAPI(title="国债期限利差可视化API")

# 启用CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境应限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录（用于提供CSS和JS文件）
app.mount("/static", StaticFiles(directory=str(project_root / "frontend")), name="static")

# 初始化缓存管理器
cache_manager = CacheManager(cache_dir="cache")


def load_cached_data() -> Dict[str, Any]:
    """
    从缓存加载数据（优先加载平滑后的数据）
    
    Returns:
        包含所有数据的字典
    """
    # 优先加载平滑后的数据，如果没有则加载原始数据
    bond_1y_data = cache_manager.load_data("bond_1y_smooth.json")
    if not bond_1y_data:
        bond_1y_data = cache_manager.load_data("bond_1y.json")
    
    bond_10y_data = cache_manager.load_data("bond_10y_smooth.json")
    if not bond_10y_data:
        bond_10y_data = cache_manager.load_data("bond_10y.json")
    
    spread_data = cache_manager.load_data("spread_smooth.json")
    if not spread_data:
        spread_data = cache_manager.load_data("spread.json")
    
    return {
        'bond_1y': bond_1y_data or [],
        'bond_10y': bond_10y_data or [],
        'spread': spread_data or [],
        'success': True
    }


@app.get("/api/data")
async def get_data():
    """
    获取所有数据（优先从缓存读取）
    
    Returns:
        包含一年期国债收益率、十年期国债收益率和利差的数据
    """
    # 尝试从缓存加载
    cached_data = load_cached_data()
    
    # 检查缓存中是否同时有一年期和十年期国债数据
    has_bond_1y = cached_data['bond_1y'] and len(cached_data['bond_1y']) > 0
    has_bond_10y = cached_data['bond_10y'] and len(cached_data['bond_10y']) > 0
    
    # 如果缓存中两种数据都有，直接返回
    if has_bond_1y and has_bond_10y:
        return cached_data
    
    # 如果缓存中缺少任何数据，尝试获取新数据
    # fetch_all_data内部已经保存了原始数据和平滑后的数据，这里直接返回结果即可
    result = fetch_all_data(cache_manager)
    if result['success']:
        return result
    else:
        # 获取失败，如果缓存中有部分数据，返回缓存数据（至少显示已有的）
        if has_bond_1y or has_bond_10y:
            return cached_data
        # 如果缓存中也没有数据，返回错误信息
        return {
            'bond_1y': [],
            'bond_10y': [],
            'spread': [],
            'success': False,
            'error': result.get('error', '未知错误')
        }


@app.post("/api/update")
async def update_data():
    """
    更新数据（从akshare获取最新数据并刷新缓存）
    流程：先补全已有的原始数据，然后再对数据做平滑，然后再进行展示
    
    Returns:
        更新后的数据（平滑后的数据）
    """
    # 获取最新数据（fetch_all_data内部会：1.补全原始数据 2.保存原始数据 3.平滑处理 4.保存平滑数据 5.返回平滑数据）
    result = fetch_all_data(cache_manager)
    
    # fetch_all_data已经保存了原始数据和平滑后的数据，这里直接返回结果即可
    if result['success']:
        return result
    else:
        return {
            'bond_1y': [],
            'bond_10y': [],
            'spread': [],
            'success': False,
            'error': result.get('error', '更新数据失败')
        }


@app.get("/")
async def root():
    """根路径，返回前端HTML页面"""
    html_path = project_root / "frontend" / "index.html"
    return FileResponse(html_path)

