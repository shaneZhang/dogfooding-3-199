import logging
from typing import List, Optional, Union
import pandas as pd
import numpy as np
from datetime import datetime

logger = logging.getLogger(__name__)


class DataCleaner:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.original_df = df.copy()
        self.cleaning_log = []
        
    def detect_missing_values(self) -> dict:
        missing_info = {
            'total_missing': self.df.isnull().sum().sum(),
            'missing_percentage': round((self.df.isnull().sum().sum() / (self.df.shape[0] * self.df.shape[1])) * 100, 2),
            'missing_by_column': {}
        }
        
        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()
            if missing_count > 0:
                missing_info['missing_by_column'][col] = {
                    'count': missing_count,
                    'percentage': round((missing_count / len(self.df)) * 100, 2)
                }
        
        logger.info(f"缺失值检测完成: 共 {missing_info['total_missing']} 个缺失值")
        return missing_info
    
    def handle_missing_values(self, method: str = 'median', fill_value: Optional[any] = None,
                             columns: Optional[List[str]] = None, threshold: float = 0.7) -> pd.DataFrame:
        cols_to_process = columns if columns else self.df.columns.tolist()
        
        for col in cols_to_process:
            if col not in self.df.columns:
                continue
                
            missing_ratio = self.df[col].isnull().sum() / len(self.df)
            
            if missing_ratio > threshold:
                self.df.drop(columns=[col], inplace=True)
                self.cleaning_log.append(f"删除列 '{col}' (缺失率: {missing_ratio:.2%})")
                logger.info(f"删除缺失率过高的列: {col}")
                continue
            
            if self.df[col].isnull().sum() == 0:
                continue
            
            if method == 'drop':
                self.df.dropna(subset=[col], inplace=True)
                self.cleaning_log.append(f"删除列 '{col}' 的缺失值行")
            elif method == 'mean' and pd.api.types.is_numeric_dtype(self.df[col]):
                fill_val = self.df[col].mean()
                self.df[col].fillna(fill_val, inplace=True)
                self.cleaning_log.append(f"列 '{col}' 用均值 {fill_val:.2f} 填充")
            elif method == 'median' and pd.api.types.is_numeric_dtype(self.df[col]):
                fill_val = self.df[col].median()
                self.df[col].fillna(fill_val, inplace=True)
                self.cleaning_log.append(f"列 '{col}' 用中位数 {fill_val:.2f} 填充")
            elif method == 'mode':
                mode_val = self.df[col].mode()
                if len(mode_val) > 0:
                    self.df[col].fillna(mode_val[0], inplace=True)
                    self.cleaning_log.append(f"列 '{col}' 用众数 {mode_val[0]} 填充")
            elif method == 'fill' and fill_value is not None:
                self.df[col].fillna(fill_value, inplace=True)
                self.cleaning_log.append(f"列 '{col}' 用指定值 {fill_value} 填充")
            elif method == 'interpolate' and pd.api.types.is_numeric_dtype(self.df[col]):
                self.df[col].interpolate(method='linear', inplace=True)
                self.cleaning_log.append(f"列 '{col}' 使用线性插值填充")
            else:
                self.df[col].fillna('未知', inplace=True)
                self.cleaning_log.append(f"列 '{col}' 用 '未知' 填充")
        
        logger.info(f"缺失值处理完成, 方法: {method}")
        return self.df
    
    def detect_duplicates(self, subset: Optional[List[str]] = None) -> dict:
        duplicate_count = self.df.duplicated(subset=subset).sum()
        duplicate_info = {
            'total_duplicates': duplicate_count,
            'duplicate_percentage': round((duplicate_count / len(self.df)) * 100, 2)
        }
        
        if subset:
            duplicate_info['subset_columns'] = subset
        
        logger.info(f"重复值检测完成: 共 {duplicate_count} 条重复数据")
        return duplicate_info
    
    def remove_duplicates(self, subset: Optional[List[str]] = None, keep: str = 'first') -> pd.DataFrame:
        before_count = len(self.df)
        self.df.drop_duplicates(subset=subset, keep=keep, inplace=True)
        after_count = len(self.df)
        removed = before_count - after_count
        
        self.cleaning_log.append(f"删除 {removed} 条重复数据")
        logger.info(f"删除 {removed} 条重复数据")
        return self.df
    
    def convert_data_types(self, type_mapping: Optional[dict] = None) -> pd.DataFrame:
        if type_mapping is None:
            type_mapping = {}
            date_columns = ['event_time', 'session_start', 'session_end']
            
            for col in date_columns:
                if col in self.df.columns:
                    type_mapping[col] = 'datetime'
            
            numeric_columns = ['duration', 'order_amount', 'user_level']
            for col in numeric_columns:
                if col in self.df.columns:
                    type_mapping[col] = 'numeric'
        
        for col, dtype in type_mapping.items():
            if col not in self.df.columns:
                continue
                
            try:
                if dtype == 'datetime':
                    self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                elif dtype == 'numeric':
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                elif dtype == 'str':
                    self.df[col] = self.df[col].astype(str)
                elif dtype == 'category':
                    self.df[col] = self.df[col].astype('category')
                
                self.cleaning_log.append(f"列 '{col}' 转换为 {dtype} 类型")
            except Exception as e:
                logger.warning(f"列 '{col}' 类型转换失败: {str(e)}")
        
        logger.info("数据类型转换完成")
        return self.df
    
    def detect_outliers(self, method: str = 'IQR', columns: Optional[List[str]] = None) -> dict:
        outlier_info = {}
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        if columns:
            numeric_cols = [col for col in columns if col in numeric_cols]
        
        for col in numeric_cols:
            if self.df[col].isnull().all():
                continue
            
            if method == 'IQR':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = self.df[(self.df[col] < lower_bound) | (self.df[col] > upper_bound)][col]
            elif method == 'zscore':
                mean = self.df[col].mean()
                std = self.df[col].std()
                if std == 0:
                    continue
                z_scores = np.abs((self.df[col] - mean) / std)
                outliers = self.df[z_scores > 3][col]
            else:
                continue
            
            if len(outliers) > 0:
                outlier_info[col] = {
                    'count': len(outliers),
                    'percentage': round((len(outliers) / len(self.df)) * 100, 2),
                    'min': outliers.min() if not outliers.empty else None,
                    'max': outliers.max() if not outliers.empty else None
                }
        
        logger.info(f"异常值检测完成: 发现 {len(outlier_info)} 列存在异常值")
        return outlier_info
    
    def handle_outliers(self, method: str = 'IQR', action: str = 'clip', 
                       columns: Optional[List[str]] = None) -> pd.DataFrame:
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        if columns:
            numeric_cols = [col for col in columns if col in numeric_cols]
        
        for col in numeric_cols:
            if self.df[col].isnull().all():
                continue
            
            if method == 'IQR':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
            elif method == 'zscore':
                mean = self.df[col].mean()
                std = self.df[col].std()
                if std == 0:
                    continue
                lower_bound = mean - 3 * std
                upper_bound = mean + 3 * std
            else:
                continue
            
            if action == 'clip':
                self.df[col] = self.df[col].clip(lower=lower_bound, upper=upper_bound)
                self.cleaning_log.append(f"列 '{col}' 异常值裁剪到 [{lower_bound:.2f}, {upper_bound:.2f}]")
            elif action == 'remove':
                before_count = len(self.df)
                self.df = self.df[(self.df[col] >= lower_bound) & (self.df[col] <= upper_bound)]
                after_count = len(self.df)
                self.cleaning_log.append(f"列 '{col}' 删除 {before_count - after_count} 条异常值记录")
        
        logger.info(f"异常值处理完成, 方法: {method}, 操作: {action}")
        return self.df
    
    def normalize_data(self, method: str = 'minmax', columns: Optional[List[str]] = None) -> pd.DataFrame:
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        if columns:
            numeric_cols = [col for col in columns if col in numeric_cols]
        
        for col in numeric_cols:
            if self.df[col].isnull().all():
                continue
            
            if method == 'minmax':
                min_val = self.df[col].min()
                max_val = self.df[col].max()
                if max_val != min_val:
                    self.df[col] = (self.df[col] - min_val) / (max_val - min_val)
                    self.cleaning_log.append(f"列 '{col}' MinMax归一化")
            elif method == 'zscore':
                mean = self.df[col].mean()
                std = self.df[col].std()
                if std != 0:
                    self.df[col] = (self.df[col] - mean) / std
                    self.cleaning_log.append(f"列 '{col}' Z-Score标准化")
        
        logger.info(f"数据标准化完成, 方法: {method}")
        return self.df
    
    def rename_columns(self, column_mapping: dict) -> pd.DataFrame:
        self.df.rename(columns=column_mapping, inplace=True)
        self.cleaning_log.append(f"重命名列: {column_mapping}")
        logger.info("列重命名完成")
        return self.df
    
    def reorder_columns(self, column_order: List[str]) -> pd.DataFrame:
        existing_cols = [col for col in column_order if col in self.df.columns]
        remaining_cols = [col for col in self.df.columns if col not in existing_cols]
        self.df = self.df[existing_cols + remaining_cols]
        self.cleaning_log.append("调整列顺序")
        logger.info("列顺序调整完成")
        return self.df
    
    def get_cleaning_summary(self) -> dict:
        return {
            'original_rows': len(self.original_df),
            'cleaned_rows': len(self.df),
            'rows_removed': len(self.original_df) - len(self.df),
            'original_columns': len(self.original_df.columns),
            'cleaned_columns': len(self.df.columns),
            'cleaning_log': self.cleaning_log
        }
    
    def get_cleaned_data(self) -> pd.DataFrame:
        return self.df
