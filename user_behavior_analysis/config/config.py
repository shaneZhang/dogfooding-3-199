import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

DATA_CONFIG = {
    'EXCEL_FILE_PATH': str(BASE_DIR / 'data' / 'raw'),
    'SHEET_NAMES': None,
    'SKIP_ROWS': 0,
}

CLEANING_CONFIG = {
    'FILL_METHOD': 'median',
    'OUTLIER_METHOD': 'IQR',
    'DATE_FORMAT': '%Y-%m-%d %H:%M:%S',
    'DROP_DUPLICATES': True,
    'DROPNA_THRESHOLD': 0.7,
}

VISUALIZATION_CONFIG = {
    'FIGURE_SIZE': (12, 8),
    'DPI': 300,
    'STYLE': 'seaborn-v0_8-whitegrid',
    'COLOR_PALETTE': 'Set2',
    'FONT_SIZE': {
        'title': 16,
        'label': 12,
        'tick': 10,
        'legend': 10,
    },
    'FONT_FAMILY': 'Arial Unicode MS',
}

OUTPUT_CONFIG = {
    'OUTPUT_DIR': str(BASE_DIR / 'data' / 'output'),
    'PROCESSED_DIR': str(BASE_DIR / 'data' / 'processed'),
    'IMAGE_FORMAT': 'png',
    'EXPORT_EXCEL': True,
    'REPORT_FORMAT': 'txt',
}

COLUMN_MAPPING = {
    'user_id': 'user_id',
    'username': 'username',
    'event_time': 'event_time',
    'session_start': 'session_start',
    'session_end': 'session_end',
    'event_type': 'event_type',
    'event_name': 'event_name',
    'event_source': 'event_source',
    'target_url': 'target_url',
    'duration': 'duration',
    'user_type': 'user_type',
    'user_level': 'user_level',
    'age_group': 'age_group',
    'gender': 'gender',
    'region': 'region',
    'device_type': 'device_type',
    'os_type': 'os_type',
    'browser': 'browser',
    'traffic_source': 'traffic_source',
    'order_amount': 'order_amount',
    'product_id': 'product_id',
    'category': 'category',
}

EVENT_TYPES = {
    'browse': '浏览',
    'click': '点击',
    'favorite': '收藏',
    'share': '分享',
    'purchase': '购买',
    'add_cart': '加购',
}

FUNNEL_STAGES = ['浏览', '点击', '收藏', '购买']

LOG_CONFIG = {
    'LOG_LEVEL': 'INFO',
    'LOG_FORMAT': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'LOG_FILE': str(BASE_DIR / 'data' / 'output' / 'analysis.log'),
}
