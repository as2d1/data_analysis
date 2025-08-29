"""
高级分析和优化脚本：使用机器学习和更复杂的优化算法
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
# 导入配置模块，确保中文字体设置生效
from config import *
from storage_strategies import StorageStrategy
from simulator import WarehouseSimulator
from data_generator import generate_sku_distribution, generate_orders

class AdvancedAnalysis:
    """高级分析类，提供更复杂的优化和分析功能"""
    
    def __init__(self):
        """初始化高级分析工具"""
        # 加载SKU分布
        try:
            self.sku_distribution = pd.read_csv("data/sku_distribution.csv")
        except FileNotFoundError:
            print("未找到SKU分布数据，正在生成...")
            self.sku_distribution = generate_sku_distribution()
            self.sku_distribution.to_csv("data/sku_distribution.csv", index=False)
        
        # 加载订单数据
        try:
            self.orders = pd.read_csv("data/orders.csv")
            # 将订单数据转换为批次列表格式
            batches = self.orders.groupby('batch_id')['sku_id'].apply(list).tolist()
            self.order_batches = batches
        except FileNotFoundError:
            print("未找到订单数据，正在生成...")
            self.order_batches = generate_orders(num_batches=100)
            # 保存数据
            order_data = []
            for batch_id, batch_order in enumerate(self.order_batches):
                for sku in batch_order:
                    order_data.append({
                        'batch_id': batch_id,
                        'sku_id': sku
                    })
            pd.DataFrame(order_data).to_csv("data/orders.csv", index=False)
    
    def create_co_occurrence_matrix(self):
        """
        创建SKU共现矩阵
        计算不同SKU一起出现在同一订单中的频率
        """
        print("创建SKU共现矩阵...")
        
        # 获取所有唯一SKU
        all_skus = self.sku_distribution['sku_id'].tolist()
        sku_to_index = {sku: i for i, sku in enumerate(all_skus)}
        
        # 初始化共现矩阵
        n_skus = len(all_skus)
        co_occurrence = np.zeros((n_skus, n_skus))
        
        # 填充共现矩阵
        for batch in self.order_batches:
            # 获取批次中的唯一SKU
            unique_skus_in_batch = list(set(batch))
            
            # 更新共现次数
            for i, sku1 in enumerate(unique_skus_in_batch):
                if sku1 not in sku_to_index:
                    continue
                    
                idx1 = sku_to_index[sku1]
                
                # 增加自共现计数
                co_occurrence[idx1, idx1] += 1
                
                # 与其他SKU的共现
                for sku2 in unique_skus_in_batch[i+1:]:
                    if sku2 not in sku_to_index:
                        continue
                        
                    idx2 = sku_to_index[sku2]
                    co_occurrence[idx1, idx2] += 1
                    co_occurrence[idx2, idx1] += 1
        
        # 创建DataFrame表示共现矩阵
        co_occurrence_df = pd.DataFrame(co_occurrence, index=all_skus, columns=all_skus)
        
        return co_occurrence_df
    
    def cluster_skus(self, n_clusters=50):
        """
        使用KMeans对SKU进行聚类
        
        Args:
            n_clusters: 聚类数量
            
        Returns:
            带有聚类标签的DataFrame
        """
        print(f"使用KMeans将SKU分为{n_clusters}个聚类...")
        
        # 创建共现矩阵
        co_occurrence_df = self.create_co_occurrence_matrix()
        
        # 使用PCA减少维度
        pca = PCA(n_components=min(100, co_occurrence_df.shape[1]))
        reduced_features = pca.fit_transform(co_occurrence_df.values)
        
        # 应用KMeans聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(reduced_features)
        
        # 将聚类结果添加到SKU分布数据中
        sku_clusters = pd.DataFrame({
            'sku_id': co_occurrence_df.index,
            'cluster': cluster_labels
        })
        
        # 将频率信息合并到聚类结果中
        result = pd.merge(sku_clusters, self.sku_distribution, on='sku_id')
        
        return result
    
    def visualize_clusters(self, clustered_data):
        """可视化聚类结果"""
        plt.figure(figsize=(12, 8))
        
        # 选择前10个聚类进行可视化
        top_clusters = sorted(clustered_data['cluster'].unique())[:10]
        
        for cluster in top_clusters:
            cluster_skus = clustered_data[clustered_data['cluster'] == cluster]
            plt.scatter(
                range(len(cluster_skus)), 
                cluster_skus['frequency'],
                label=f'Cluster {cluster}'
            )
        
        # 使用英文标题和标签
        plt.title('SKU Frequency Distribution in Different Clusters' if USE_ENGLISH_LABELS else '不同聚类的SKU频率分布')
        plt.xlabel('SKU Index in Cluster' if USE_ENGLISH_LABELS else 'SKU在聚类中的索引')
        plt.ylabel(get_label('frequency'))
        plt.legend()
        plt.savefig('results/cluster_visualization.png')
    
    def optimize_storage_allocation(self):
        """
        基于聚类和频率进行存储优化
        """
        print("优化存储分配...")
        
        # 使用聚类结果
        clustered_data = self.cluster_skus(n_clusters=19)  # 聚类数与通道数相同
        
        # 可视化聚类结果
        self.visualize_clusters(clustered_data)
        
        # 创建优化的存储分配策略
        optimized_strategy = OptimizedStorageStrategy(clustered_data)
        optimized_strategy.allocate()
        
        # 保存优化的分配结果
        optimized_strategy.save_allocation("results/optimized_allocation.csv")
        
        # 评估优化后的性能
        simulator = WarehouseSimulator(optimized_strategy)
        sim_results = simulator.simulate_multiple_batches(self.order_batches)
        
        print(f"优化策略平均处理时间: {sim_results['average_time']:.2f}")
        
        return {
            'strategy': optimized_strategy,
            'results': sim_results
        }


class OptimizedStorageStrategy(StorageStrategy):
    """
    优化的存储策略，结合聚类和频率信息
    每个通道分配给一个SKU聚类，高频SKU位于中间层
    """
    
    def allocate(self):
        """优化分配存储位置"""
        # 按聚类和频率排序SKU
        self.sku_distribution.sort_values(['cluster', 'frequency'], ascending=[True, False], inplace=True)
        
        # 获取聚类和SKU信息
        clusters = self.sku_distribution['cluster'].unique()
        
        # 确保聚类数小于等于通道数
        if len(clusters) > NUM_AISLES:
            print(f"警告: 聚类数({len(clusters)})大于通道数({NUM_AISLES})，某些聚类将被合并")
        
        # 创建存储位置映射
        self.sku_locations = {}
        
        # 定义每层的优先级 - 中间层优先
        mid_level = NUM_LEVELS // 2
        level_priority = [mid_level] + [mid_level - i for i in range(1, mid_level + 1) if mid_level - i >= 0] + [mid_level + i for i in range(1, NUM_LEVELS - mid_level)]
        
        # 为每个聚类分配通道
        for aisle, cluster in enumerate(clusters[:NUM_AISLES]):
            # 获取该聚类的所有SKU，按频率降序排列
            cluster_skus = self.sku_distribution[self.sku_distribution['cluster'] == cluster].copy()
            cluster_skus = cluster_skus.sort_values('frequency', ascending=False)
            
            # 计算每层分配的SKU数量
            skus_per_level = NUM_BINS_PER_AISLE_LEVEL
            
            # 为该聚类中的每个SKU分配位置
            sku_index = 0
            for level_idx, level in enumerate(level_priority):
                if level_idx >= NUM_LEVELS or sku_index >= len(cluster_skus):
                    break
                    
                # 获取当前层可以分配的SKU
                level_skus = cluster_skus.iloc[sku_index:sku_index + skus_per_level]
                
                # 为当前层的SKU分配箱位
                for bin_idx, (_, sku_row) in enumerate(level_skus.iterrows()):
                    if bin_idx >= NUM_BINS_PER_AISLE_LEVEL:
                        break
                        
                    self.sku_locations[sku_row['sku_id']] = (aisle, level, bin_idx)
                
                # 更新已分配的SKU索引
                sku_index += len(level_skus)
        
        # 检查是否所有SKU都被分配了位置
        total_allocated = len(self.sku_locations)
        total_skus = len(self.sku_distribution)
        
        if total_allocated < total_skus:
            print(f"警告: 只有{total_allocated}/{total_skus}个SKU被分配了位置")
        
        return self.sku_locations


def run_advanced_analysis():
    """运行高级分析和优化"""
    print("开始高级分析和优化...")
    
    analyzer = AdvancedAnalysis()
    optimization_results = analyzer.optimize_storage_allocation()
    
    # 读取之前的基础策略结果进行比较
    try:
        previous_results = pd.read_csv("results/strategy_comparison.csv")
        
        # 添加优化策略的结果
        new_row = pd.DataFrame([{
            'Strategy': 'Optimized',
            'Average Time': optimization_results['results']['average_time'],
            'Total Time': optimization_results['results']['total_time']
        }])
        
        all_results = pd.concat([previous_results, new_row])
        
        # 保存更新的结果
        all_results.to_csv("results/strategy_comparison_with_optimization.csv", index=False)
        
        # 可视化比较
        plt.figure(figsize=(12, 6))
        sns.barplot(x='Strategy', y='Average Time', data=all_results)
        plt.title('Average Processing Time of All Storage Strategies (Including Optimized)' if USE_ENGLISH_LABELS else '所有存储策略的平均处理时间比较（包括优化策略）')
        plt.xlabel(get_label('storage_strategy'))
        plt.ylabel(get_label('avg_time'))
        plt.savefig('results/all_strategies_comparison.png')
        
    except FileNotFoundError:
        print("未找到之前的策略比较结果，仅保存优化策略结果")
        pd.DataFrame([{
            'Strategy': 'Optimized',
            'Average Time': optimization_results['results']['average_time'],
            'Total Time': optimization_results['results']['total_time']
        }]).to_csv("results/optimized_strategy_results.csv", index=False)
    
    print("高级分析和优化完成！")


if __name__ == "__main__":
    run_advanced_analysis()
