"""
配置文件 - 用户行为数据分析项目
"""
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ============================================
# 数据源配置
# ============================================
DATA_SOURCE_CONFIG = {
    # Excel文件路径（可以是单个文件或目录）
    'EXCEL_FILE_PATH': os.path.join(BASE_DIR, 'data', 'raw'),
    
    # 要读取的Sheet页名称列表，None表示读取所有sheet
    'SHEET_NAMES': None,
    
    # 跳过的行数
    'SKIP_ROWS': 0,
    
    # 支持的文件扩展名
    'SUPPORTED_EXTENSIONS': ['.xlsx', '.xls'],
}

# ============================================
# 数据清洗配置
# ============================================
DATA_CLEANING_CONFIG = {
    # 缺失值填充方式: 'mean', 'median', 'mode', 'drop', 'fill_value'
    'FILL_METHOD': 'median',
    
    # 填充值（当FILL_METHOD为'fill_value'时使用）
    'FILL_VALUE': 0,
    
    # 异常值检测方法: 'iqr', 'zscore', 'none'
    'OUTLIER_METHOD': 'iqr',
    
    # IQR方法的倍数
    'IQR_MULTIPLIER': 1.5,
    
    # Z-score阈值
    'ZSCORE_THRESHOLD': 3,
    
    # 日期格式解析
    'DATE_FORMAT': '%Y-%m-%d %H:%M:%S',
    
    # 日期时间列名列表
    'DATETIME_COLUMNS': ['event_time', 'session_start', 'session_end'],
    
    # 数值列名列表
    'NUMERIC_COLUMNS': ['duration', 'order_amount'],
    
    # 分类列名列表
    'CATEGORICAL_COLUMNS': [
        'event_type', 'user_type', 'user_level', 'age_group', 
        'gender', 'region', 'device_type', 'os_type', 
        'browser', 'traffic_source', 'category'
    ],
}

# ============================================
# 可视化配置
# ============================================
VISUALIZATION_CONFIG = {
    # 图表默认尺寸 (宽, 高)
    'FIGURE_SIZE': (12, 8),
    
    # 图表分辨率
    'DPI': 300,
    
    # 图表样式
    'STYLE': 'seaborn-v0_8-whitegrid',
    
    # 颜色方案
    'COLOR_PALETTE': 'Set2',
    
    # 字体大小设置
    'FONT_SIZE': {
        'title': 16,
        'label': 12,
        'tick': 10,
        'legend': 10
    },
    
    # 中文字体设置
    'FONT_FAMILY': ['SimHei', 'DejaVu Sans'],
    
    # 颜色列表
    'COLORS': [
        '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
        '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
    ],
}

# ============================================
# 输出配置
# ============================================
OUTPUT_CONFIG = {
    # 输出目录路径
    'OUTPUT_DIR': os.path.join(BASE_DIR, 'data', 'output'),
    
    # 处理后数据保存目录
    'PROCESSED_DIR': os.path.join(BASE_DIR, 'data', 'processed'),
    
    # 图片格式: 'png', 'jpg', 'svg'
    'IMAGE_FORMAT': 'png',
    
    # 是否导出Excel结果
    'EXPORT_EXCEL': True,
    
    # 是否导出图表
    'EXPORT_IMAGES': True,
    
    # 是否生成报告
    'GENERATE_REPORT': True,
    
    # 报告格式: 'txt', 'md'
    'REPORT_FORMAT': 'txt',
}

# ============================================
# 分析配置
# ============================================
ANALYSIS_CONFIG = {
    # 转化漏斗阶段定义
    'FUNNEL_STAGES': ['浏览', '点击', '收藏', '加购', '购买'],
    
    # 事件类型映射
    'EVENT_TYPE_MAPPING': {
        'view': '浏览',
        'click': '点击',
        'favorite': '收藏',
        'cart': '加购',
        'purchase': '购买',
        'share': '分享'
    },
    
    # 活跃用户定义（最近N天内有行为）
    'ACTIVE_USER_DAYS': {
        'daily': 1,
        'weekly': 7,
        'monthly': 30
    },
    
    # 时间段划分（小时）
    'TIME_PERIODS': {
        '凌晨': (0, 6),
        '上午': (6, 12),
        '下午': (12, 18),
        '晚上': (18, 24)
    },
}

# ============================================
# 日志配置
# ============================================
LOGGING_CONFIG = {
    # 日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL
    'LEVEL': 'INFO',
    
    # 日志文件路径
    'LOG_FILE': os.path.join(BASE_DIR, 'data', 'output', 'analysis.log'),
    
    # 日志格式
    'FORMAT': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    
    # 是否输出到控制台
    'CONSOLE_OUTPUT': True,
}
