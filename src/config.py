"""
配置文件，存储仓库的基本设置
"""
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.font_manager as fm
import platform
import os
from pathlib import Path

# 配置matplotlib支持中文
def configure_matplotlib_chinese():
    # 直接设置字体，不依赖系统字体
    # 尝试从工作目录加载字体
    font_dir = Path("c:/Users/123/Desktop/analysis/fonts")
    font_dir.mkdir(exist_ok=True)
    
    # 简体中文字体文件路径
    simhei_path = font_dir / "simhei.ttf"
    
    # 如果字体文件不存在，使用ASCII字体并避免中文
    if not os.path.exists(simhei_path):
        # 使用不依赖中文的配置
        plt.rcParams['font.family'] = ['sans-serif']
        
        # 设置英文标题和标签
        global USE_ENGLISH_LABELS
        USE_ENGLISH_LABELS = True
        
        print("未找到中文字体，将使用英文标签")
    else:
        # 添加字体文件
        font_path = str(simhei_path)
        font_prop = fm.FontProperties(fname=font_path)
        
        # 设置matplotlib参数
        plt.rcParams['font.family'] = ['sans-serif']
        plt.rcParams['font.sans-serif'] = ['SimHei']
        print(f"使用中文字体: {font_path}")
    
    plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号
    matplotlib.use('Agg')  # 使用Agg后端

# 定义标签文本，提供中英文两个版本
USE_ENGLISH_LABELS = False  # 全局变量，决定使用中文还是英文标签

LABELS = {
    'sku_distribution_title': {
        'zh': 'SKU频率分布',
        'en': 'SKU Frequency Distribution'
    },
    'sku_rank': {
        'zh': 'SKU排名',
        'en': 'SKU Rank' 
    },
    'frequency': {
        'zh': '频率',
        'en': 'Frequency'
    },
    'avg_time_comparison': {
        'zh': '不同存储策略的平均处理时间比较',
        'en': 'Average Processing Time Comparison of Different Storage Strategies'
    },
    'storage_strategy': {
        'zh': '存储策略',
        'en': 'Storage Strategy'
    },
    'avg_time': {
        'zh': '平均处理时间',
        'en': 'Average Processing Time'
    },
    'batch_times': {
        'zh': '不同存储策略在各批次中的处理时间',
        'en': 'Processing Time of Different Strategies in Each Batch'
    },
    'batch_id': {
        'zh': '批次ID',
        'en': 'Batch ID'
    },
    'processing_time': {
        'zh': '处理时间',
        'en': 'Processing Time'
    },
    'times_distribution': {
        'zh': '不同存储策略处理时间的分布',
        'en': 'Distribution of Processing Time of Different Storage Strategies'
    }
}

def get_label(key):
    """获取标签文本，根据配置返回中文或英文"""
    if USE_ENGLISH_LABELS:
        return LABELS[key]['en']
    else:
        return LABELS[key]['zh']

# 执行配置
configure_matplotlib_chinese()

# 仓库配置
NUM_AISLES = 19  # 通道数
NUM_LEVELS = 35  # 层数
NUM_BINS_PER_AISLE_LEVEL = 300  # 每个通道每层的箱位数
TOTAL_BINS = NUM_AISLES * NUM_LEVELS * NUM_BINS_PER_AISLE_LEVEL  # 总箱位数（约20万）

# SKU配置
NUM_SKUS = 10000  # SKU总数量

# 出库批次大小
BATCH_SIZE = 1000  # 每批次出库商品数量

# 机器操作时间设置（单位可以是秒）
TIME_SAME_BIN = 1  # 同一箱位取下一件物品所需时间
TIME_SAME_LEVEL_DIFF_BIN = 2  # 同层不同箱位移动所需时间
TIME_SAME_AISLE_DIFF_LEVEL = 5  # 同通道不同层移动所需时间
TIME_DIFF_AISLE = 10  # 不同通道移动所需时间

# 随机种子，用于保证实验可重复性
RANDOM_SEED = 42
