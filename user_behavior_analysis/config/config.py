import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXCEL_FILE_PATH = os.path.join(BASE_DIR, 'data', 'raw')
SHEET_NAMES = None
SKIP_ROWS = 0

FILL_METHOD = 'median'
OUTLIER_METHOD = 'IQR'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

FIGURE_SIZE = (12, 8)
DPI = 300
STYLE = 'seaborn-v0_8'
COLOR_PALETTE = 'viridis'
FONT_SIZE = 12

OUTPUT_DIR = os.path.join(BASE_DIR, 'data', 'output')
IMAGE_FORMAT = 'png'
EXPORT_EXCEL = True

LOG_LEVEL = 'INFO'
