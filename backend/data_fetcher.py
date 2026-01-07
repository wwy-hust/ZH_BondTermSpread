"""
数据获取模块
使用akshare获取一年期和十年期国债收益率数据
"""
import akshare as ak
import pandas as pd
from typing import List, Dict, Optional, Any
from datetime import datetime, date
try:
    from backend.cache_manager import CacheManager
except ImportError:
    from cache_manager import CacheManager


def _fetch_bond_data_range(start_date: str, end_date: str, column_name: str) -> Optional[List[Dict[str, Any]]]:
    """
    一次性获取指定日期范围的国债收益率数据（一年期或十年期）
    
    Args:
        start_date: 起始日期，格式 'YYYYMMDD'，如 '20180101'
        end_date: 结束日期，格式 'YYYYMMDD'，如 '20240101'
        column_name: 列名，'1年' 或 '10年'
    
    Returns:
        数据列表，每个元素包含 'date' 和 'value' 字段
        如果获取失败则返回None
    """
    try:
        print(f"  一次性获取{column_name}期国债数据: {start_date} 至 {end_date}")
        
        # 获取中国国债收益率数据
        df = ak.bond_china_yield(start_date=start_date, end_date=end_date)
        
        # 检查列是否存在
        if column_name not in df.columns:
            print(f"  警告：数据中未找到'{column_name}'列。可用列: {df.columns.tolist()}")
            return None
        
        # 尝试找到日期列
        date_column = None
        for col in df.columns:
            if '日期' in str(col) or 'date' in str(col).lower() or '时间' in str(col):
                date_column = col
                break
        
        if date_column is None:
            print(f"  警告：数据中未找到日期列。可用列: {df.columns.tolist()}")
            return None
        
        # 提取日期和收益率值
        data = []
        for _, row in df.iterrows():
            # 处理日期格式
            date_str = str(row.get(date_column, ''))
            if pd.isna(row.get(column_name)):
                continue
            
            value = float(row[column_name])
            
            # 格式化日期为YYYY-MM-DD
            try:
                if isinstance(date_str, str) and date_str:
                    # 尝试解析日期
                    date_obj = pd.to_datetime(date_str)
                    date_formatted = date_obj.strftime('%Y-%m-%d')
                else:
                    continue
            except:
                continue
            
            data.append({
                'date': date_formatted,
                'value': value
            })
        
        if len(data) > 0:
            print(f"  成功获取{column_name}期国债数据: {len(data)}条记录")
        
        return data
        
    except Exception as e:
        print(f"  获取{column_name}期国债数据失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def fetch_bond_1y(cache_manager: Optional[CacheManager] = None) -> Optional[List[Dict[str, Any]]]:
    """
    获取一年期国债收益率数据（从2018-01-01开始到今天）
    支持缓存机制，先加载缓存，然后一次性获取缺失的数据
    
    Args:
        cache_manager: 缓存管理器实例，如果为None则创建新实例
    
    Returns:
        数据列表，每个元素包含 'date' 和 'value' 字段
        如果获取失败则返回None
    """
    if cache_manager is None:
        cache_manager = CacheManager(cache_dir="cache")
    
    try:
        # 设置日期范围：从2018-01-01开始到今天
        start_date_str = "2018-01-01"
        start_date = "20180101"
        end_date = datetime.now().strftime("%Y%m%d")
        
        # 首先从缓存加载数据
        cached_data = cache_manager.load_data("bond_1y.json") or []
        
        # 过滤缓存数据，只保留2018年及之后的数据
        cached_data = [
            item for item in cached_data 
            if 'date' in item and item['date'] >= start_date_str
        ]
        
        print(f"获取一年期国债收益率数据，日期范围: {start_date_str} 至 {datetime.now().strftime('%Y-%m-%d')}")
        print(f"缓存中已有数据: {len(cached_data)}条记录")
        
        # 如果缓存中已经有数据，显示最新日期
        if cached_data:
            cached_data.sort(key=lambda x: x['date'])
            latest_cached_date = cached_data[-1]['date']
            current_date = datetime.now().strftime('%Y-%m-%d')
            print(f"缓存最新日期: {latest_cached_date}, 当前日期: {current_date}")
        
        # 一次性获取全部数据
        print(f"一次性获取全部数据: {start_date} 至 {end_date}")
        all_fetched_data = _fetch_bond_data_range(start_date, end_date, '1年')
        
        if all_fetched_data is None:
            # 如果获取失败，返回缓存数据（如果有）
            if cached_data:
                print("获取新数据失败，返回缓存数据")
                cached_data.sort(key=lambda x: x['date'])
                return cached_data
            return None
        
        # 合并缓存数据和新获取的数据
        # 使用字典去重（以日期为键），新数据会覆盖缓存中相同日期的数据
        data_dict = {}
        
        # 先添加缓存数据
        for item in cached_data:
            if 'date' in item and 'value' in item:
                data_dict[item['date']] = item
        
        # 再添加新获取的数据（会覆盖缓存中相同日期的数据）
        for item in all_fetched_data:
            if 'date' in item and 'value' in item:
                data_dict[item['date']] = item
        
        # 转换为列表并排序
        data = list(data_dict.values())
        data.sort(key=lambda x: x['date'])
        
        # 过滤掉2018年之前的数据
        data = [
            item for item in data 
            if 'date' in item and item['date'] >= start_date_str
        ]
        
        if len(data) > 0:
            print(f"一年期国债数据日期范围: {data[0]['date']} 至 {data[-1]['date']}")
            print(f"成功获取一年期国债数据: {len(data)}条记录（缓存: {len(cached_data)}条，新获取: {len(all_fetched_data)}条）")
        else:
            print(f"警告: 未获取到一年期国债数据")
        
        return data
        
    except Exception as e:
        print(f"获取一年期国债收益率数据失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def fetch_bond_10y(cache_manager: Optional[CacheManager] = None) -> Optional[List[Dict[str, Any]]]:
    """
    获取十年期国债收益率数据（从2018-01-01开始到今天）
    支持缓存机制，先加载缓存，然后一次性获取缺失的数据
    
    Args:
        cache_manager: 缓存管理器实例，如果为None则创建新实例
    
    Returns:
        数据列表，每个元素包含 'date' 和 'value' 字段
        如果获取失败则返回None
    """
    if cache_manager is None:
        cache_manager = CacheManager(cache_dir="cache")
    
    try:
        # 设置日期范围：从2018-01-01开始到今天
        start_date_str = "2018-01-01"
        start_date = "20180101"
        end_date = datetime.now().strftime("%Y%m%d")
        
        # 首先从缓存加载数据
        cached_data = cache_manager.load_data("bond_10y.json") or []
        
        # 过滤缓存数据，只保留2018年及之后的数据
        cached_data = [
            item for item in cached_data 
            if 'date' in item and item['date'] >= start_date_str
        ]
        
        print(f"获取十年期国债收益率数据，日期范围: {start_date_str} 至 {datetime.now().strftime('%Y-%m-%d')}")
        print(f"缓存中已有数据: {len(cached_data)}条记录")
        
        # 如果缓存中已经有数据，显示最新日期
        if cached_data:
            cached_data.sort(key=lambda x: x['date'])
            latest_cached_date = cached_data[-1]['date']
            current_date = datetime.now().strftime('%Y-%m-%d')
            print(f"缓存最新日期: {latest_cached_date}, 当前日期: {current_date}")
        
        # 一次性获取全部数据
        print(f"一次性获取全部数据: {start_date} 至 {end_date}")
        all_fetched_data = _fetch_bond_data_range(start_date, end_date, '10年')
        
        if all_fetched_data is None:
            # 如果获取失败，返回缓存数据（如果有）
            if cached_data:
                print("获取新数据失败，返回缓存数据")
                cached_data.sort(key=lambda x: x['date'])
                return cached_data
            return None
        
        # 合并缓存数据和新获取的数据
        # 使用字典去重（以日期为键），新数据会覆盖缓存中相同日期的数据
        data_dict = {}
        
        # 先添加缓存数据
        for item in cached_data:
            if 'date' in item and 'value' in item:
                data_dict[item['date']] = item
        
        # 再添加新获取的数据（会覆盖缓存中相同日期的数据）
        for item in all_fetched_data:
            if 'date' in item and 'value' in item:
                data_dict[item['date']] = item
        
        # 转换为列表并排序
        data = list(data_dict.values())
        data.sort(key=lambda x: x['date'])
        
        # 过滤掉2018年之前的数据
        data = [
            item for item in data 
            if 'date' in item and item['date'] >= start_date_str
        ]
        
        if len(data) > 0:
            print(f"十年期国债数据日期范围: {data[0]['date']} 至 {data[-1]['date']}")
            print(f"成功获取十年期国债数据: {len(data)}条记录（缓存: {len(cached_data)}条，新获取: {len(all_fetched_data)}条）")
        else:
            print(f"警告: 未获取到十年期国债数据")
        
        return data
        
    except Exception as e:
        print(f"获取十年期国债收益率数据失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def smooth_data(data: List[Dict[str, Any]], window_size: int = 7) -> List[Dict[str, Any]]:
    """
    对数据进行移动平均平滑处理
    
    Args:
        data: 原始数据列表，每个元素包含 'date' 和 'value' 字段
        window_size: 移动平均窗口大小，默认7天
    
    Returns:
        平滑后的数据列表，每个元素包含 'date' 和 'value' 字段
    """
    if not data or len(data) == 0:
        return []
    
    # 确保数据按日期排序
    sorted_data = sorted(data, key=lambda x: x['date'])
    
    smoothed_data = []
    
    for i in range(len(sorted_data)):
        # 计算窗口范围
        start_idx = max(0, i - window_size // 2)
        end_idx = min(len(sorted_data), i + window_size // 2 + 1)
        
        # 提取窗口内的值
        window_values = [sorted_data[j]['value'] for j in range(start_idx, end_idx)]
        
        # 计算平均值
        avg_value = sum(window_values) / len(window_values)
        
        smoothed_data.append({
            'date': sorted_data[i]['date'],
            'value': avg_value
        })
    
    return smoothed_data


def calculate_spread(bond_1y_data: List[Dict[str, Any]], 
                     bond_10y_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    计算利差（十年期国债收益率 - 一年期国债收益率）
    
    Args:
        bond_1y_data: 一年期国债收益率数据列表
        bond_10y_data: 十年期国债收益率数据列表
    
    Returns:
        利差数据列表，每个元素包含 'date' 和 'value' 字段
    """
    # 创建日期到值的映射
    bond_1y_dict = {item['date']: item['value'] for item in bond_1y_data}
    bond_10y_dict = {item['date']: item['value'] for item in bond_10y_data}
    
    # 找到共同的日期
    common_dates = set(bond_1y_dict.keys()) & set(bond_10y_dict.keys())
    
    # 计算利差
    spread_data = []
    for date in sorted(common_dates):
        spread = bond_10y_dict[date] - bond_1y_dict[date]
        spread_data.append({
            'date': date,
            'value': spread
        })
    
    return spread_data


def fetch_all_data(cache_manager: Optional[CacheManager] = None) -> Dict[str, Any]:
    """
    获取所有数据（一年期国债收益率、十年期国债收益率、利差）
    
    Args:
        cache_manager: 缓存管理器实例，如果为None则创建新实例
    
    Returns:
        包含所有数据的字典
    """
    if cache_manager is None:
        cache_manager = CacheManager(cache_dir="cache")
    
    result = {
        'bond_1y': None,
        'bond_10y': None,
        'spread': None,
        'success': False,
        'error': None
    }
    
    try:
        # 获取一年期国债收益率数据（使用缓存机制）
        bond_1y_data = fetch_bond_1y(cache_manager)
        if bond_1y_data is None:
            result['error'] = '获取一年期国债收益率数据失败'
            return result
        
        # 保存一年期国债数据到缓存（只保存2018年及之后的数据）
        if bond_1y_data:
            # 过滤掉2018年之前的数据
            filtered_bond_1y_data = [
                item for item in bond_1y_data 
                if 'date' in item and item['date'] >= "2018-01-01"
            ]
            cache_manager.save_data("bond_1y.json", filtered_bond_1y_data)
        
        # 获取十年期国债收益率数据（使用缓存机制）
        bond_10y_data = fetch_bond_10y(cache_manager)
        if bond_10y_data is None:
            result['error'] = '获取十年期国债收益率数据失败'
            return result
        
        # 保存十年期国债数据到缓存（只保存2018年及之后的数据）
        if bond_10y_data:
            # 过滤掉2018年之前的数据
            filtered_bond_10y_data = [
                item for item in bond_10y_data 
                if 'date' in item and item['date'] >= "2018-01-01"
            ]
            cache_manager.save_data("bond_10y.json", filtered_bond_10y_data)
        
        # 计算利差
        spread_data = calculate_spread(bond_1y_data, bond_10y_data)
        
        # 保存利差数据到缓存
        if spread_data:
            cache_manager.save_data("spread.json", spread_data)
        
        # 对原始数据进行平滑处理
        print("开始对数据进行平滑处理...")
        bond_1y_smooth = smooth_data(bond_1y_data, window_size=7)
        bond_10y_smooth = smooth_data(bond_10y_data, window_size=7)
        spread_smooth = smooth_data(spread_data, window_size=7)
        
        # 保存平滑后的数据到缓存
        if bond_1y_smooth:
            cache_manager.save_data("bond_1y_smooth.json", bond_1y_smooth)
            print(f"已保存平滑后的一年期国债数据: {len(bond_1y_smooth)}条记录")
        if bond_10y_smooth:
            cache_manager.save_data("bond_10y_smooth.json", bond_10y_smooth)
            print(f"已保存平滑后的十年期国债数据: {len(bond_10y_smooth)}条记录")
        if spread_smooth:
            cache_manager.save_data("spread_smooth.json", spread_smooth)
            print(f"已保存平滑后的利差数据: {len(spread_smooth)}条记录")
        
        # 返回平滑后的数据用于展示
        result['bond_1y'] = bond_1y_smooth
        result['bond_10y'] = bond_10y_smooth
        result['spread'] = spread_smooth
        result['success'] = True
        
    except Exception as e:
        result['error'] = f'获取数据时发生错误: {str(e)}'
    
    return result
