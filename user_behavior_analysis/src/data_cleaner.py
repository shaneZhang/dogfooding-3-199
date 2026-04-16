"""
数据清洗模块 - 负责数据清洗和预处理
"""
import logging
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np

from config.config import DATA_CLEANING_CONFIG, LOGGING_CONFIG

logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT']
)
logger = logging.getLogger(__name__)


class DataCleaner:
    """
    数据清洗器类 - 提供数据清洗和预处理功能
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        初始化数据清洗器
        
        Args:
            data: 原始数据DataFrame
        """
        self.original_data = data.copy()
        self.data = data.copy()
        self.cleaning_report = {}
        
        # 配置参数
        self.fill_method = DATA_CLEANING_CONFIG['FILL_METHOD']
        self.fill_value = DATA_CLEANING_CONFIG['FILL_VALUE']
        self.outlier_method = DATA_CLEANING_CONFIG['OUTLIER_METHOD']
        self.iqr_multiplier = DATA_CLEANING_CONFIG['IQR_MULTIPLIER']
        self.zscore_threshold = DATA_CLEANING_CONFIG['ZSCORE_THRESHOLD']
        self.date_format = DATA_CLEANING_CONFIG['DATE_FORMAT']
        self.datetime_columns = DATA_CLEANING_CONFIG['DATETIME_COLUMNS']
        self.numeric_columns = DATA_CLEANING_CONFIG['NUMERIC_COLUMNS']
        self.categorical_columns = DATA_CLEANING_CONFIG['CATEGORICAL_COLUMNS']
        
    def clean(self) -> pd.DataFrame:
        """
        执行完整的数据清洗流程
        
        Returns:
            pd.DataFrame: 清洗后的数据
        """
        logger.info("开始数据清洗...")
        initial_rows = len(self.data)
        
        # 1. 数据类型转换
        self.convert_data_types()
        
        # 2. 处理缺失值
        self.handle_missing_values()
        
        # 3. 去除重复数据
        self.remove_duplicates()
        
        # 4. 处理异常值
        self.handle_outliers()
        
        # 5. 数据标准化
        self.standardize_data()
        
        final_rows = len(self.data)
        
        self.cleaning_report = {
            'initial_rows': initial_rows,
            'final_rows': final_rows,
            'removed_rows': initial_rows - final_rows,
            'columns': list(self.data.columns)
        }
        
        logger.info(f"数据清洗完成，原始行数: {initial_rows}, 最终行数: {final_rows}")
        return self.data
    
    def convert_data_types(self):
        """转换数据类型"""
        logger.info("转换数据类型...")
        
        # 转换日期时间列
        for col in self.datetime_columns:
            if col in self.data.columns:
                try:
                    self.data[col] = pd.to_datetime(self.data[col], errors='coerce')
                    logger.info(f"转换列 {col} 为日期时间类型")
                except Exception as e:
                    logger.warning(f"转换列 {col} 失败: {str(e)}")
        
        # 转换数值列
        for col in self.numeric_columns:
            if col in self.data.columns:
                try:
                    self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
                    logger.info(f"转换列 {col} 为数值类型")
                except Exception as e:
                    logger.warning(f"转换列 {col} 失败: {str(e)}")
        
        # 转换分类列
        for col in self.categorical_columns:
            if col in self.data.columns:
                try:
                    self.data[col] = self.data[col].astype('category')
                    logger.info(f"转换列 {col} 为分类类型")
                except Exception as e:
                    logger.warning(f"转换列 {col} 失败: {str(e)}")
    
    def handle_missing_values(self):
        """处理缺失值"""
        logger.info("处理缺失值...")
        
        missing_before = self.data.isnull().sum().sum()
        
        for col in self.data.columns:
            if self.data[col].isnull().sum() > 0:
                missing_count = self.data[col].isnull().sum()
                
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    # 数值列处理
                    if self.fill_method == 'mean':
                        fill_val = self.data[col].mean()
                    elif self.fill_method == 'median':
                        fill_val = self.data[col].median()
                    elif self.fill_method == 'drop':
                        self.data = self.data.dropna(subset=[col])
                        logger.info(f"删除列 {col} 的 {missing_count} 个缺失值")
                        continue
                    else:
                        fill_val = self.fill_value
                    
                    self.data[col].fillna(fill_val, inplace=True)
                    logger.info(f"列 {col} 使用 {self.fill_method} 填充 {missing_count} 个缺失值")
                    
                elif pd.api.types.is_datetime64_any_dtype(self.data[col]):
                    # 日期时间列处理
                    self.data[col].fillna(method='ffill', inplace=True)
                    self.data[col].fillna(method='bfill', inplace=True)
                    logger.info(f"列 {col} 使用前后值填充 {missing_count} 个缺失值")
                    
                else:
                    # 分类/字符串列处理
                    if self.fill_method == 'mode':
                        fill_val = self.data[col].mode()[0] if not self.data[col].mode().empty else '未知'
                    elif self.fill_method == 'drop':
                        self.data = self.data.dropna(subset=[col])
                        logger.info(f"删除列 {col} 的 {missing_count} 个缺失值")
                        continue
                    else:
                        fill_val = '未知'
                    
                    self.data[col].fillna(fill_val, inplace=True)
                    logger.info(f"列 {col} 使用 '{fill_val}' 填充 {missing_count} 个缺失值")
        
        missing_after = self.data.isnull().sum().sum()
        logger.info(f"缺失值处理完成，处理前: {missing_before}, 处理后: {missing_after}")
    
    def remove_duplicates(self):
        """去除重复数据"""
        logger.info("去除重复数据...")
        
        before_count = len(self.data)
        self.data = self.data.drop_duplicates()
        after_count = len(self.data)
        removed = before_count - after_count
        
        logger.info(f"去除 {removed} 行重复数据")
    
    def handle_outliers(self):
        """处理异常值"""
        if self.outlier_method == 'none':
            return
            
        logger.info(f"使用 {self.outlier_method} 方法处理异常值...")
        
        for col in self.numeric_columns:
            if col not in self.data.columns:
                continue
                
            if self.outlier_method == 'iqr':
                Q1 = self.data[col].quantile(0.25)
                Q3 = self.data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - self.iqr_multiplier * IQR
                upper_bound = Q3 + self.iqr_multiplier * IQR
                
                outliers = self.data[(self.data[col] < lower_bound) | (self.data[col] > upper_bound)]
                
                # 将异常值替换为边界值
                self.data.loc[self.data[col] < lower_bound, col] = lower_bound
                self.data.loc[self.data[col] > upper_bound, col] = upper_bound
                
                logger.info(f"列 {col} 处理 {len(outliers)} 个异常值 (IQR方法)")
                
            elif self.outlier_method == 'zscore':
                z_scores = np.abs((self.data[col] - self.data[col].mean()) / self.data[col].std())
                outliers = self.data[z_scores > self.zscore_threshold]
                
                # 将异常值替换为均值
                mean_val = self.data[col].mean()
                self.data.loc[z_scores > self.zscore_threshold, col] = mean_val
                
                logger.info(f"列 {col} 处理 {len(outliers)} 个异常值 (Z-score方法)")
    
    def standardize_data(self):
        """数据标准化与归一化"""
        logger.info("数据标准化...")
        
        # 重命名列名（去除空格，统一小写）
        self.data.columns = [col.strip().lower().replace(' ', '_') for col in self.data.columns]
        
        # 标准化字符串列（去除前后空格）
        for col in self.data.select_dtypes(include=['object']).columns:
            self.data[col] = self.data[col].astype(str).str.strip()
    
    def rename_columns(self, column_mapping: Dict[str, str]):
        """
        重命名列
        
        Args:
            column_mapping: 列名映射字典 {旧列名: 新列名}
        """
        self.data.rename(columns=column_mapping, inplace=True)
        logger.info(f"重命名列: {column_mapping}")
    
    def reorder_columns(self, column_order: List[str]):
        """
        调整列顺序
        
        Args:
            column_order: 新的列顺序列表
        """
        existing_cols = [col for col in column_order if col in self.data.columns]
        other_cols = [col for col in self.data.columns if col not in column_order]
        self.data = self.data[existing_cols + other_cols]
        logger.info(f"调整列顺序")
    
    def add_derived_columns(self):
        """添加派生列"""
        logger.info("添加派生列...")
        
        # 添加日期相关列
        if 'event_time' in self.data.columns:
            self.data['event_date'] = self.data['event_time'].dt.date
            self.data['event_hour'] = self.data['event_time'].dt.hour
            self.data['event_dayofweek'] = self.data['event_time'].dt.dayofweek
            self.data['event_month'] = self.data['event_time'].dt.month
            logger.info("添加日期派生列: event_date, event_hour, event_dayofweek, event_month")
        
        # 计算会话时长
        if 'session_start' in self.data.columns and 'session_end' in self.data.columns:
            self.data['session_duration'] = (
                self.data['session_end'] - self.data['session_start']
            ).dt.total_seconds() / 60  # 转换为分钟
            logger.info("添加会话时长列: session_duration")
    
    def get_cleaning_report(self) -> Dict[str, Any]:
        """
        获取清洗报告
        
        Returns:
            dict: 清洗报告
        """
        return self.cleaning_report
    
    def get_data_quality_report(self) -> pd.DataFrame:
        """
        获取数据质量报告
        
        Returns:
            pd.DataFrame: 数据质量报告
        """
        report = []
        for col in self.data.columns:
            col_report = {
                '列名': col,
                '数据类型': str(self.data[col].dtype),
                '总行数': len(self.data),
                '非空值数': self.data[col].count(),
                '空值数': self.data[col].isnull().sum(),
                '空值比例(%)': round(self.data[col].isnull().sum() / len(self.data) * 100, 2),
                '唯一值数': self.data[col].nunique(),
                '重复值数': len(self.data) - self.data[col].nunique()
            }
            
            if pd.api.types.is_numeric_dtype(self.data[col]):
                col_report['最小值'] = self.data[col].min()
                col_report['最大值'] = self.data[col].max()
                col_report['均值'] = round(self.data[col].mean(), 2)
                col_report['标准差'] = round(self.data[col].std(), 2)
            
            report.append(col_report)
        
        return pd.DataFrame(report)


def clean_dataframe(data: pd.DataFrame) -> pd.DataFrame:
    """
    便捷函数：清洗DataFrame
    
    Args:
        data: 原始数据
        
    Returns:
        pd.DataFrame: 清洗后的数据
    """
    cleaner = DataCleaner(data)
    return cleaner.clean()


if __name__ == '__main__':
    # 测试代码
    test_data = pd.DataFrame({
        'user_id': [1, 2, 3, 4, 5, 5],
        'age': [25, 30, None, 35, 40, 40],
        'event_time': ['2024-01-01', '2024-01-02', '2024-01-03', None, '2024-01-05', '2024-01-05'],
        'amount': [100, 200, 300, 400, 500, 500]
    })
    
    cleaner = DataCleaner(test_data)
    cleaned_data = cleaner.clean()
    print("\n清洗后的数据:")
    print(cleaned_data)
    print("\n数据质量报告:")
    print(cleaner.get_data_quality_report())
