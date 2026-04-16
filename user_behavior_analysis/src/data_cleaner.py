import pandas as pd
import numpy as np
import logging
from typing import Optional, List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataCleaner:
    def __init__(self, config):
        self.config = config
        self.data = None
        self.cleaning_stats = {}
        
    def clean(self, data: pd.DataFrame) -> pd.DataFrame:
        logger.info("Starting data cleaning process...")
        self.data = data.copy()
        
        self._detect_missing_values()
        self._handle_missing_values()
        self._remove_duplicates()
        self._convert_data_types()
        self._detect_outliers()
        self._handle_outliers()
        self._standardize_columns()
        
        self._print_cleaning_summary()
        return self.data
    
    def _detect_missing_values(self) -> None:
        missing = self.data.isnull().sum()
        missing_pct = (missing / len(self.data)) * 100
        self.cleaning_stats['initial_missing'] = missing[missing > 0].to_dict()
        self.cleaning_stats['initial_missing_pct'] = missing_pct[missing_pct > 0].to_dict()
        
        if len(self.cleaning_stats['initial_missing']) > 0:
            logger.info(f"Found missing values in {len(self.cleaning_stats['initial_missing'])} columns")
    
    def _handle_missing_values(self, method: Optional[str] = None) -> None:
        if method is None:
            method = self.config.FILL_METHOD
            
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.data.select_dtypes(exclude=[np.number]).columns
        
        rows_before = len(self.data)
        
        if method == 'drop':
            self.data = self.data.dropna(axis=0, how='any')
        else:
            for col in numeric_cols:
                if self.data[col].isnull().any():
                    if method == 'mean':
                        self.data[col] = self.data[col].fillna(self.data[col].mean())
                    elif method == 'median':
                        self.data[col] = self.data[col].fillna(self.data[col].median())
                    elif method == 'mode':
                        self.data[col] = self.data[col].fillna(self.data[col].mode().iloc[0])
                        
            for col in categorical_cols:
                if self.data[col].isnull().any():
                    self.data[col] = self.data[col].fillna(self.data[col].mode().iloc[0] if not self.data[col].mode().empty else 'Unknown')
        
        self.cleaning_stats['rows_removed_missing'] = rows_before - len(self.data)
        logger.info(f"Handled missing values using {method} method")
    
    def _remove_duplicates(self) -> None:
        rows_before = len(self.data)
        self.data = self.data.drop_duplicates()
        self.cleaning_stats['duplicates_removed'] = rows_before - len(self.data)
        
        if self.cleaning_stats['duplicates_removed'] > 0:
            logger.info(f"Removed {self.cleaning_stats['duplicates_removed']} duplicate rows")
    
    def _convert_data_types(self) -> None:
        date_columns = ['event_time', 'session_start', 'session_end']
        converted_count = 0
        
        for col in date_columns:
            if col in self.data.columns:
                try:
                    self.data[col] = pd.to_datetime(self.data[col], format=self.config.DATE_FORMAT, errors='coerce')
                    converted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to convert {col} to datetime: {e}")
        
        numeric_columns = ['duration', 'order_amount']
        for col in numeric_columns:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
                
        logger.info(f"Converted {converted_count} date columns to datetime type")
    
    def _detect_outliers(self, method: Optional[str] = None) -> Dict:
        if method is None:
            method = self.config.OUTLIER_METHOD
            
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        outliers = {}
        
        for col in numeric_cols:
            if method == 'IQR':
                Q1 = self.data[col].quantile(0.25)
                Q3 = self.data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                col_outliers = self.data[(self.data[col] < lower_bound) | (self.data[col] > upper_bound)].index
            elif method == 'Z-score':
                z_scores = np.abs((self.data[col] - self.data[col].mean()) / self.data[col].std())
                col_outliers = self.data[z_scores > 3].index
            else:
                col_outliers = []
                
            outliers[col] = list(col_outliers)
            
        self.cleaning_stats['outliers_detected'] = {k: len(v) for k, v in outliers.items() if len(v) > 0}
        return outliers
    
    def _handle_outliers(self) -> None:
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        handled_count = 0
        
        for col in numeric_cols:
            Q1 = self.data[col].quantile(0.25)
            Q3 = self.data[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            median_val = self.data[col].median()
            self.data.loc[self.data[col] < lower_bound, col] = median_val
            self.data.loc[self.data[col] > upper_bound, col] = median_val
            handled_count += 1
        
        logger.info(f"Handled outliers using cap method for {handled_count} columns")
    
    def _standardize_columns(self) -> None:
        self.data.columns = [col.strip().lower().replace(' ', '_') for col in self.data.columns]
        logger.info("Standardized column names")
    
    def _print_cleaning_summary(self) -> None:
        logger.info("=" * 50)
        logger.info("Data Cleaning Summary:")
        logger.info(f"Rows after cleaning: {len(self.data)}")
        logger.info(f"Columns after cleaning: {len(self.data.columns)}")
        
        if self.cleaning_stats.get('duplicates_removed', 0) > 0:
            logger.info(f"Duplicates removed: {self.cleaning_stats['duplicates_removed']}")
            
        if self.cleaning_stats.get('rows_removed_missing', 0) > 0:
            logger.info(f"Rows removed due to missing values: {self.cleaning_stats['rows_removed_missing']}")
            
        logger.info("=" * 50)
    
    def save_cleaned_data(self, output_path: Optional[str] = None) -> None:
        if output_path is None:
            output_path = self.config.OUTPUT_DIR
            
        if self.data is not None:
            os.makedirs(output_path, exist_ok=True)
            file_path = os.path.join(output_path, 'cleaned_data.xlsx')
            self.data.to_excel(file_path, index=False)
            logger.info(f"Cleaned data saved to {file_path}")
        else:
            logger.warning("No data to save")

import os
