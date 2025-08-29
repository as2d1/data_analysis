# 智能仓储优化分析系统

这个项目是针对智能仓储物流公司的仓储优化分析系统。旨在通过数据分析和模拟，找到最优的SKU存储分配方案，以最小化机器人取货时间。

## 问题描述

公司拥有一个具有以下特性的仓库：
- 19个通道
- 35层
- 约20万个箱位（每个通道每层约300个箱位）
- 1万个不同的物品种类（SKU）
- 每个箱位只能存放一件物品
- 只有一台机器负责取货，每次只能取一件物品
- 机器在不同层和通道之间移动会产生时间损耗
- 每次出库单元为1000件随机物品

我们的目标是：**找到最优的1万个SKU的存放方案，使得存取物品的时间最少。**

## 项目结构

```
analysis/
├── data/                   # 数据目录，存放SKU分布和订单数据
├── results/                # 结果目录，存放分析结果和图表
└── src/                    # 源代码目录
    ├── config.py           # 配置文件，定义仓库参数
    ├── data_generator.py   # 数据生成器，生成SKU分布和订单数据
    ├── storage_strategies.py  # 存储策略实现
    ├── simulator.py        # 仓库模拟器，评估策略性能
    ├── main.py             # 主程序，运行基本分析
    └── advanced_analysis.py  # 高级分析与优化
```

## 实现的存储策略

1. **随机存储策略（Random）**：将SKU随机分配到箱位。
2. **基于流行度的存储策略（Popularity）**：将高频SKU放在容易访问的位置（中间通道和中间层）。
3. **聚类存储策略（Clustering）**：将相关SKU存放在一起。
4. **混合存储策略（Hybrid）**：结合流行度和聚类的优点，前20%热门SKU使用流行度策略，其余使用聚类策略。
5. **优化存储策略（Optimized）**：使用机器学习聚类和高级优化算法，考虑SKU共现关系和访问频率。

## 使用方法

### 设置环境

确保你已安装Python 3.7+，并安装以下依赖库：
```bash
pip install numpy pandas matplotlib seaborn scikit-learn
```

### 运行基本分析

```bash
cd analysis
python src/main.py
```

这将生成SKU分布、模拟订单数据，并评估四种基本存储策略的性能。结果将保存在`results`目录中。

### 运行高级优化分析

```bash
python src/advanced_analysis.py
```

这将执行更复杂的分析，使用机器学习方法对SKU进行聚类，并基于聚类和访问频率优化存储分配。

## 结果分析

分析结果将以CSV文件和可视化图表的形式保存在`results`目录中：

- `strategy_comparison.csv`: 不同策略的性能比较
- `detailed_times.csv`: 每个批次的详细处理时间
- `average_times_comparison.png`: 平均处理时间比较图
- `batch_times_comparison.png`: 各批次处理时间比较图
- `times_distribution.png`: 处理时间分布箱线图
- `cluster_visualization.png`: SKU聚类可视化
- `all_strategies_comparison.png`: 包括优化策略在内的所有策略比较

## 自定义参数

你可以在`src/config.py`中修改以下参数以适应不同场景：

- 仓库参数：通道数、层数、箱位数
- SKU数量
- 出库批次大小
- 机器操作时间设置

## 扩展

该系统可以进一步扩展以支持：

1. 多机器人协同取货
2. 动态库存更新和重新分配
3. 考虑物品尺寸和重量的约束
4. 与真实订单数据集成
5. 与仓库管理系统（WMS）集成

## 贡献

欢迎提交问题和功能建议。如有任何问题，请联系项目维护人员。
