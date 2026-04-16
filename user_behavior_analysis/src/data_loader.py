"""
数据加载模块 - 负责从Excel文件加载用户行为数据
"""
import os
import time
import logging
from typing import Union, List, Optional
import pandas as pd

from config.config import DATA_SOURCE_CONFIG, LOGGING_CONFIG

logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT']
)
logger = logging.getLogger(__name__)


class DataLoader:
    """
    数据加载器类 - 支持从Excel文件加载数据
    """
    
    def __init__(self, file_path: Optional[str] = None):
        """
        初始化数据加载器
        
        Args:
            file_path: Excel文件路径或目录路径，默认为配置中的路径
        """
        self.file_path = file_path or DATA_SOURCE_CONFIG['EXCEL_FILE_PATH']
        self.sheet_names = DATA_SOURCE_CONFIG['SHEET_NAMES']
        self.skip_rows = DATA_SOURCE_CONFIG['SKIP_ROWS']
        self.supported_extensions = DATA_SOURCE_CONFIG['SUPPORTED_EXTENSIONS']
        self.data = None
        self.load_info = {}
        
    def load_data(self) -> pd.DataFrame:
        """
        加载数据的主方法
        
        Returns:
            pd.DataFrame: 加载的数据
        """
        start_time = time.time()
        
        if os.path.isfile(self.file_path):
            self.data = self._load_single_file(self.file_path)
        elif os.path.isdir(self.file_path):
            self.data = self._load_directory(self.file_path)
        else:
            raise FileNotFoundError(f"路径不存在: {self.file_path}")
        
        load_time = time.time() - start_time
        self.load_info = {
            'rows': len(self.data),
            'columns': len(self.data.columns),
            'load_time': load_time,
            'columns_list': list(self.data.columns)
        }
        
        self._print_load_info()
        return self.data
    
    def _load_single_file(self, file_path: str) -> pd.DataFrame:
        """
        加载单个Excel文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            pd.DataFrame: 加载的数据
        """
        logger.info(f"正在加载文件: {file_path}")
        
        if not self._is_supported_file(file_path):
            raise ValueError(f"不支持的文件格式: {file_path}")
        
        try:
            if self.sheet_names is None:
                # 读取所有sheet
                xls = pd.ExcelFile(file_path)
                all_sheets = []
                for sheet_name in xls.sheet_names:
                    df = pd.read_excel(
                        file_path,
                        sheet_name=sheet_name,
                        skiprows=self.skip_rows
                    )
                    df['_source_sheet'] = sheet_name
                    all_sheets.append(df)
                data = pd.concat(all_sheets, ignore_index=True)
            else:
                # 读取指定sheet
                data = pd.read_excel(
                    file_path,
                    sheet_name=self.sheet_names,
                    skiprows=self.skip_rows
                )
                if isinstance(data, dict):
                    for sheet_name, df in data.items():
                        df['_source_sheet'] = sheet_name
                    data = pd.concat(data.values(), ignore_index=True)
            
            data['_source_file'] = os.path.basename(file_path)
            logger.info(f"成功加载文件: {file_path}, 行数: {len(data)}")
            return data
            
        except Exception as e:
            logger.error(f"加载文件失败 {file_path}: {str(e)}")
            raise
    
    def _load_directory(self, dir_path: str) -> pd.DataFrame:
        """
        加载目录中的所有Excel文件
        
        Args:
            dir_path: 目录路径
            
        Returns:
            pd.DataFrame: 合并后的数据
        """
        logger.info(f"正在加载目录: {dir_path}")
        
        all_files = []
        for root, dirs, files in os.walk(dir_path):
            for file in files:
                if self._is_supported_file(file):
                    file_path = os.path.join(root, file)
                    try:
                        df = self._load_single_file(file_path)
                        all_files.append(df)
                    except Exception as e:
                        logger.warning(f"跳过文件 {file_path}: {str(e)}")
        
        if not all_files:
            raise FileNotFoundError(f"在目录 {dir_path} 中未找到支持的Excel文件")
        
        combined_data = pd.concat(all_files, ignore_index=True)
        logger.info(f"成功合并 {len(all_files)} 个文件，总行数: {len(combined_data)}")
        return combined_data
    
    def _is_supported_file(self, file_path: str) -> bool:
        """
        检查文件是否为支持的格式
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否支持
        """
        ext = os.path.splitext(file_path)[1].lower()
        return ext in self.supported_extensions
    
    def _print_load_info(self):
        """打印加载信息"""
        info = self.load_info
        print("\n" + "="*50)
        print("数据加载完成")
        print("="*50)
        print(f"行数: {info['rows']:,}")
        print(f"列数: {info['columns']}")
        print(f"加载时间: {info['load_time']:.2f} 秒")
        print(f"列名: {', '.join(info['columns_list'])}")
        print("="*50 + "\n")
    
    def get_data_info(self) -> dict:
        """
        获取数据基本信息
        
        Returns:
            dict: 数据信息字典
        """
        if self.data is None:
            return {}
        
        info = {
            'shape': self.data.shape,
            'columns': list(self.data.columns),
            'dtypes': self.data.dtypes.to_dict(),
            'memory_usage': self.data.memory_usage(deep=True).sum(),
            'null_counts': self.data.isnull().sum().to_dict(),
            'sample': self.data.head(5).to_dict()
        }
        return info
    
    def preview_data(self, n: int = 10) -> pd.DataFrame:
        """
        预览数据
        
        Args:
            n: 预览行数
            
        Returns:
            pd.DataFrame: 预览数据
        """
        if self.data is None:
            raise ValueError("数据尚未加载")
        return self.data.head(n)
    
    def get_column_stats(self) -> pd.DataFrame:
        """
        获取各列的统计信息
        
        Returns:
            pd.DataFrame: 列统计信息
        """
        if self.data is None:
            raise ValueError("数据尚未加载")
        
        stats = []
        for col in self.data.columns:
            col_data = {
                '列名': col,
                '数据类型': str(self.data[col].dtype),
                '非空值数': self.data[col].count(),
                '空值数': self.data[col].isnull().sum(),
                '空值比例': f"{self.data[col].isnull().sum() / len(self.data) * 100:.2f}%",
                '唯一值数': self.data[col].nunique()
            }
            stats.append(col_data)
        
        return pd.DataFrame(stats)


def load_excel_data(file_path: Optional[str] = None) -> pd.DataFrame:
    """
    便捷函数：加载Excel数据
    
    Args:
        file_path: 文件路径，默认为配置中的路径
        
    Returns:
        pd.DataFrame: 加载的数据
    """
    loader = DataLoader(file_path)
    return loader.load_data()


if __name__ == '__main__':
    # 测试代码
    loader = DataLoader()
    try:
        data = loader.load_data()
        print("\n数据预览:")
        print(loader.preview_data())
        print("\n列统计信息:")
        print(loader.get_column_stats())
    except FileNotFoundError:
        print("未找到数据文件，请检查配置路径")
