"""
数据生成模块：生成SKU频率分布和模拟订单数据
"""

import numpy as np
import pandas as pd
from config import NUM_SKUS, BATCH_SIZE, RANDOM_SEED

def generate_sku_distribution():
    """
    生成SKU频率分布，使用帕累托分布（80/20原则）来模拟
    真实世界中常见的商品热门度分布
    """
    np.random.seed(RANDOM_SEED)
    
    # 使用帕累托分布：大约20%的SKU贡献了80%的订单量
    shape = 1.16  # 参数设置使分布符合80/20规则
    frequencies = (np.random.pareto(shape, NUM_SKUS) + 1)
    
    # 归一化使总和为1
    frequencies = frequencies / frequencies.sum()
    
    # 创建SKU ID和对应的频率
    sku_ids = [f"SKU_{i:05d}" for i in range(NUM_SKUS)]
    
    # 返回SKU分布数据
    return pd.DataFrame({
        'sku_id': sku_ids,
        'frequency': frequencies,
        'cumulative_frequency': np.cumsum(frequencies)
    }).sort_values(by='frequency', ascending=False).reset_index(drop=True)

def generate_orders(num_batches=100):
    """
    根据SKU分布生成多批次的订单
    
    Args:
        num_batches: 要生成的批次数量
        
    Returns:
        包含多个批次订单的列表，每个批次包含BATCH_SIZE个SKU
    """
    np.random.seed(RANDOM_SEED)
    
    # 获取SKU分布
    sku_distribution = generate_sku_distribution()
    sku_ids = sku_distribution['sku_id'].values
    frequencies = sku_distribution['frequency'].values
    
    # 使用列表推导式生成多个批次的订单，避免循环
    orders = [
        np.random.choice(
            sku_ids,
            size=BATCH_SIZE,
            replace=True,  # 允许一个SKU在一个批次中多次出现
            p=frequencies
        )
        for _ in range(num_batches)
    ]
    
    return orders

def save_data():
    """保存生成的数据到文件"""
    # 保存SKU分布
    sku_distribution = generate_sku_distribution()
    sku_distribution.to_csv("data/sku_distribution.csv", index=False)
    
    # 生成订单数据
    orders = generate_orders(num_batches=100)
    
    # 使用列表推导式和扁平化操作更高效地创建订单数据
    order_data = [
        {'batch_id': batch_id, 'sku_id': sku}
        for batch_id, batch_order in enumerate(orders)
        for sku in batch_order
    ]
    
    # 保存订单数据
    pd.DataFrame(order_data).to_csv("data/orders.csv", index=False)
    
    print(f"已保存SKU分布数据到 data/sku_distribution.csv")
    print(f"已保存订单数据到 data/orders.csv")

if __name__ == "__main__":
    save_data()
