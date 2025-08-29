"""
存储分配策略模块：实现不同的SKU存储分配策略
"""

import numpy as np
import pandas as pd
from config import (
    NUM_AISLES, NUM_LEVELS, NUM_BINS_PER_AISLE_LEVEL, 
    TOTAL_BINS, NUM_SKUS
)

class StorageStrategy:
    """存储策略基类"""
    
    def __init__(self, sku_distribution):
        """
        初始化存储策略
        
        Args:
            sku_distribution: 包含SKU ID和频率的DataFrame
        """
        self.sku_distribution = sku_distribution.copy()
        self.sku_locations = None  # 将在子类中实现，存储SKU和位置的映射
    
    def allocate(self):
        """分配存储位置，需要在子类中实现"""
        raise NotImplementedError("子类必须实现allocate方法")
    
    def get_location(self, sku_id):
        """获取指定SKU的存储位置"""
        if self.sku_locations is None:
            raise ValueError("请先调用allocate方法分配存储位置")
        
        return self.sku_locations.get(sku_id, None)
    
    def save_allocation(self, filename):
        """保存存储分配结果到CSV文件"""
        if self.sku_locations is None:
            raise ValueError("请先调用allocate方法分配存储位置")
        
        # 使用列表推导式简化数据准备
        data = [
            {
                'sku_id': sku_id,
                'aisle': location[0],
                'level': location[1],
                'bin': location[2],
            }
            for sku_id, location in self.sku_locations.items()
        ]
        
        # 写入CSV
        pd.DataFrame(data).to_csv(filename, index=False)
        print(f"已保存存储分配结果到 {filename}")


class RandomStorageStrategy(StorageStrategy):
    """随机存储策略 - 将SKU随机分配到箱位"""
    
    def allocate(self):
        """随机分配存储位置"""
        # 获取所有SKU
        sku_ids = self.sku_distribution['sku_id'].values
        
        # 生成所有可能的箱位位置，使用列表推导式提高效率
        all_locations = [
            (aisle, level, bin_num) 
            for aisle in range(NUM_AISLES)
            for level in range(NUM_LEVELS)
            for bin_num in range(NUM_BINS_PER_AISLE_LEVEL)
        ]
        
        # 随机打乱位置
        np.random.shuffle(all_locations)
        
        # 检查箱位是否足够
        if len(sku_ids) > len(all_locations):
            print(f"警告：SKU数量({len(sku_ids)})超过箱位数量({len(all_locations)})")
        
        # 使用字典推导式更高效地分配SKU到位置
        self.sku_locations = {
            sku_id: all_locations[i] for i, sku_id in enumerate(sku_ids) 
            if i < len(all_locations)
        }
        
        return self.sku_locations


class PopularityStorageStrategy(StorageStrategy):
    """基于流行度的存储策略 - 将热门SKU放在易于访问的位置"""
    
    def allocate(self):
        """根据SKU流行度分配存储位置"""
        # 按频率排序SKU
        sorted_skus = self.sku_distribution.sort_values(by='frequency', ascending=False).reset_index(drop=True)
        sku_ids = sorted_skus['sku_id'].values
        
        # 获取中间层和中间通道
        mid_level = NUM_LEVELS // 2
        mid_aisle = NUM_AISLES // 2
        
        # 中间层优先
        level_order = [mid_level] + [
            j for i in range(1, max(mid_level, NUM_LEVELS - mid_level) + 1)
            for j in [mid_level - i, mid_level + i] 
            if 0 <= j < NUM_LEVELS
        ]
        
        # 中间通道优先
        aisle_order = [mid_aisle] + [
            j for i in range(1, max(mid_aisle, NUM_AISLES - mid_aisle) + 1)
            for j in [mid_aisle - i, mid_aisle + i]
            if 0 <= j < NUM_AISLES
        ]
        
        # 使用列表推导式生成优先位置，减少循环嵌套
        locations_priority = [
            (aisle, level, bin_num)
            for level in level_order
            for aisle in aisle_order
            for bin_num in range(NUM_BINS_PER_AISLE_LEVEL)
        ]
        
        # 检查箱位是否足够
        if len(sku_ids) > len(locations_priority):
            print(f"警告：SKU数量({len(sku_ids)})超过箱位数量({len(locations_priority)})")
        
        # 使用字典推导式高效分配SKU到位置
        self.sku_locations = {
            sku_id: locations_priority[i] for i, sku_id in enumerate(sku_ids)
            if i < len(locations_priority)
        }
        
        return self.sku_locations


class ClusteringStorageStrategy(StorageStrategy):
    """聚类存储策略 - 将相关SKU存储在一起"""
    
    def allocate(self):
        """
        基于SKU的共同出现频率进行聚类存储
        使用简化模型：假设按SKU ID的数字部分的接近程度表示相关性
        """
        # 提取SKU ID的数字部分并转换为整数
        self.sku_distribution['sku_num'] = self.sku_distribution['sku_id'].apply(
            lambda x: int(x.split('_')[1])
        )
        
        # 按SKU数字ID排序
        sorted_skus = self.sku_distribution.sort_values(by='sku_num').reset_index(drop=True)
        sku_ids = sorted_skus['sku_id'].values
        
        # 使用列表推导式生成箱位位置
        all_locations = [
            (aisle, level, bin_num)
            for aisle in range(NUM_AISLES)
            for level in range(NUM_LEVELS)
            for bin_num in range(NUM_BINS_PER_AISLE_LEVEL)
        ]
        
        # 检查箱位是否足够
        if len(sku_ids) > len(all_locations):
            print(f"警告：SKU数量({len(sku_ids)})超过箱位数量({len(all_locations)})")
        
        # 使用字典推导式高效分配SKU到位置
        self.sku_locations = {
            sku_id: all_locations[i] for i, sku_id in enumerate(sku_ids)
            if i < len(all_locations)
        }
        
        return self.sku_locations


class HybridStorageStrategy(StorageStrategy):
    """混合存储策略 - 结合流行度和聚类"""
    
    def allocate(self):
        """
        改进的混合策略：
        1. 前20%的热门SKU使用流行度策略，放在最容易访问的位置
        2. 剩余80%使用聚类策略，保持相关商品在一起
        """
        # 按频率排序SKU
        sorted_by_freq = self.sku_distribution.sort_values(by='frequency', ascending=False).reset_index(drop=True)
        
        # 计算分割点
        top_20_percent_count = int(len(sorted_by_freq) * 0.2)
        
        # 分割数据集
        top_skus = sorted_by_freq.iloc[:top_20_percent_count]
        rest_skus = sorted_by_freq.iloc[top_20_percent_count:]
        
        # 为前20%使用流行度策略
        popularity_strategy = PopularityStorageStrategy(top_skus)
        popularity_locations = popularity_strategy.allocate()
        
        # 为剩余80%使用聚类策略
        clustering_strategy = ClusteringStorageStrategy(rest_skus)
        clustering_locations = clustering_strategy.allocate()
        
        # 合并结果，使用字典解包更简洁
        self.sku_locations = {**popularity_locations, **clustering_locations}
        
        return self.sku_locations
