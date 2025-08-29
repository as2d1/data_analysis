"""
仓库模拟器：评估不同存储策略的性能
"""

import numpy as np
import pandas as pd
from config import (
    TIME_SAME_BIN, TIME_SAME_LEVEL_DIFF_BIN, 
    TIME_SAME_AISLE_DIFF_LEVEL, TIME_DIFF_AISLE
)

class WarehouseSimulator:
    """仓库模拟器，用于评估存储策略的性能"""
    
    def __init__(self, storage_strategy):
        """
        初始化仓库模拟器
        
        Args:
            storage_strategy: 存储策略对象
        """
        self.strategy = storage_strategy
        self.current_position = None  # 机器人当前位置 (aisle, level, bin)
    
    def reset_position(self):
        """重置机器人位置到起点 (默认为第一个通道的第一层的第一个箱位)"""
        self.current_position = (0, 0, 0)
    
    def calculate_travel_time(self, from_pos, to_pos):
        """
        计算从一个位置移动到另一个位置所需的时间
        
        Args:
            from_pos: 起始位置 (aisle, level, bin)
            to_pos: 目标位置 (aisle, level, bin)
            
        Returns:
            移动所需时间
        """
        # 如果是同一箱位，使用最小时间
        if from_pos == to_pos:
            return TIME_SAME_BIN
        
        # 解包位置
        from_aisle, from_level, from_bin = from_pos
        to_aisle, to_level, to_bin = to_pos
        
        # 使用简化的计算逻辑，减少条件判断
        if from_aisle != to_aisle:
            return TIME_DIFF_AISLE
        elif from_level != to_level:
            return TIME_SAME_AISLE_DIFF_LEVEL
        else:
            return TIME_SAME_LEVEL_DIFF_BIN
    
    def process_order_batch(self, order_batch):
        """
        处理一批订单，计算总时间
        
        Args:
            order_batch: 一批SKU ID的列表
            
        Returns:
            处理这批订单所需的总时间
        """
        # 重置机器人位置
        self.reset_position()
        
        # 统计每个SKU的数量和获取位置
        position_visits = {}
        missing_count = 0
        
        # 直接统计位置访问次数，减少中间步骤
        for sku_id in order_batch:
            pos = self.strategy.get_location(sku_id)
            if pos:
                position_visits[pos] = position_visits.get(pos, 0) + 1
            else:
                missing_count += 1
        
        if missing_count:
            print(f"警告: {missing_count} 个SKU没有分配存储位置")
        
        # 对位置进行排序，使用更高效的路径规划策略
        # 这里采用简单的通道优先排序，可以减少长距离移动
        sorted_positions = sorted(position_visits.keys(), key=lambda p: (p[0], p[1], p[2]))
        
        # 模拟机器人移动
        total_time = 0
        for pos in sorted_positions:
            # 计算移动时间
            travel_time = self.calculate_travel_time(self.current_position, pos)
            # 计算取货时间
            picking_time = TIME_SAME_BIN * position_visits[pos]
            
            # 累加总时间
            total_time += travel_time + picking_time
            
            # 更新当前位置
            self.current_position = pos
        
        return total_time
    
    def simulate_multiple_batches(self, order_batches):
        """
        模拟处理多批订单
        
        Args:
            order_batches: 多批订单的列表，每批包含多个SKU ID
            
        Returns:
            处理所有批次的平均时间和总时间
        """
        # 直接使用列表推导式简化代码
        total_times = [self.process_order_batch(batch) for batch in order_batches]
        
        # 使用numpy函数进行计算，提高效率
        return {
            'average_time': np.mean(total_times),
            'total_time': np.sum(total_times),
            'times_per_batch': total_times
        }
