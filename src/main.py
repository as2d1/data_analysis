"""
仓储优化分析主脚本
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
# 导入配置文件，确保中文字体设置生效
from config import *
from data_generator import generate_sku_distribution, generate_orders
from storage_strategies import (
    RandomStorageStrategy, 
    PopularityStorageStrategy, 
    ClusteringStorageStrategy, 
    HybridStorageStrategy
)
from simulator import WarehouseSimulator

# 设置绘图风格
sns.set(style="whitegrid")
# 设置seaborn使用matplotlib的字体设置
plt.rcParams['font.family'] = plt.rcParams['font.sans-serif'][0]

def create_directories():
    """确保所需目录存在"""
    os.makedirs("data", exist_ok=True)
    os.makedirs("results", exist_ok=True)

def run_analysis():
    """运行完整的分析流程"""
    print("开始仓储优化分析...")
    
    # 生成SKU分布数据
    print("生成SKU分布数据...")
    sku_distribution = generate_sku_distribution()
    sku_distribution.to_csv("data/sku_distribution.csv", index=False)
    
    # 展示SKU分布
    plt.figure(figsize=(10, 6))
    plt.plot(range(len(sku_distribution)), sku_distribution['frequency'].values)
    plt.title(get_label('sku_distribution_title'))
    plt.xlabel(get_label('sku_rank'))
    plt.ylabel(get_label('frequency'))
    plt.savefig('results/sku_distribution.png')
    
    # 生成订单数据
    print("生成订单批次数据...")
    orders = generate_orders(num_batches=100)
    
    # 初始化不同的存储策略
    print("初始化存储策略...")
    strategies = {
        'Random': RandomStorageStrategy(sku_distribution),
        'Popularity': PopularityStorageStrategy(sku_distribution),
        'Clustering': ClusteringStorageStrategy(sku_distribution),
        'Hybrid': HybridStorageStrategy(sku_distribution)
    }
    
    # 评估每种策略的性能
    print("评估存储策略性能...")
    results = {}
    
    for name, strategy in strategies.items():
        print(f"分配存储位置: {name}策略")
        strategy.allocate()
        strategy.save_allocation(f"results/{name.lower()}_allocation.csv")
        
        print(f"模拟运行: {name}策略")
        simulator = WarehouseSimulator(strategy)
        sim_results = simulator.simulate_multiple_batches(orders)
        
        results[name] = {
            'average_time': sim_results['average_time'],
            'total_time': sim_results['total_time'],
            'times_per_batch': sim_results['times_per_batch']
        }
        
        print(f"{name}策略平均处理时间: {sim_results['average_time']:.2f}")
    
    # 保存结果
    save_results(results)
    
    # 可视化结果
    visualize_results(results)
    
    print("分析完成！结果已保存到results目录")

def save_results(results):
    """保存分析结果到CSV文件"""
    # 保存平均时间和总时间
    summary_data = []
    for strategy, result in results.items():
        summary_data.append({
            'Strategy': strategy,
            'Average Time': result['average_time'],
            'Total Time': result['total_time']
        })
    
    pd.DataFrame(summary_data).to_csv("results/strategy_comparison.csv", index=False)
    
    # 保存每批次的详细时间
    detailed_data = []
    for strategy, result in results.items():
        for batch_id, time in enumerate(result['times_per_batch']):
            detailed_data.append({
                'Strategy': strategy,
                'Batch ID': batch_id,
                'Processing Time': time
            })
    
    pd.DataFrame(detailed_data).to_csv("results/detailed_times.csv", index=False)

def visualize_results(results):
    """可视化分析结果"""
    # 比较不同策略的平均时间
    plt.figure(figsize=(12, 6))
    
    strategies = list(results.keys())
    avg_times = [results[s]['average_time'] for s in strategies]
    
    sns.barplot(x=strategies, y=avg_times)
    plt.title(get_label('avg_time_comparison'))
    plt.xlabel(get_label('storage_strategy'))
    plt.ylabel(get_label('avg_time'))
    plt.savefig('results/average_times_comparison.png')
    
    # 比较不同策略在每个批次的性能
    plt.figure(figsize=(14, 8))
    
    detailed_data = []
    for strategy, result in results.items():
        for batch_id, time in enumerate(result['times_per_batch']):
            detailed_data.append({
                'Strategy': strategy,
                'Batch ID': batch_id,
                'Processing Time': time
            })
    
    df = pd.DataFrame(detailed_data)
    
    sns.lineplot(x='Batch ID', y='Processing Time', hue='Strategy', data=df)
    plt.title(get_label('batch_times'))
    plt.xlabel(get_label('batch_id'))
    plt.ylabel(get_label('processing_time'))
    plt.savefig('results/batch_times_comparison.png')
    
    # 绘制处理时间的箱线图
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Strategy', y='Processing Time', data=df)
    plt.title(get_label('times_distribution'))
    plt.xlabel(get_label('storage_strategy'))
    plt.ylabel(get_label('processing_time'))
    plt.savefig('results/times_distribution.png')

if __name__ == "__main__":
    create_directories()
    run_analysis()
