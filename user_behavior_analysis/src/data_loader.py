import os
import time
import glob
import pandas as pd
import logging
from typing import List, Optional, Union

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataLoader:
    def __init__(self, config):
        self.config = config
        self.data = None
        self.load_time = 0
        
    def load_excel(self, 
                   file_path: Optional[str] = None,
                   sheet_names: Optional[List[str]] = None,
                   skip_rows: int = 0) -> pd.DataFrame:
        start_time = time.time()
        
        if file_path is None:
            file_path = self.config.EXCEL_FILE_PATH
            
        if sheet_names is None:
            sheet_names = self.config.SHEET_NAMES
            
        if skip_rows == 0:
            skip_rows = self.config.SKIP_ROWS
            
        if os.path.isdir(file_path):
            logger.info(f"Loading all Excel files from directory: {file_path}")
            self.data = self._load_from_directory(file_path, sheet_names, skip_rows)
        elif os.path.isfile(file_path):
            logger.info(f"Loading single Excel file: {file_path}")
            self.data = self._load_single_file(file_path, sheet_names, skip_rows)
        else:
            raise FileNotFoundError(f"File or directory not found: {file_path}")
            
        self.load_time = time.time() - start_time
        self._print_load_info()
        
        return self.data
    
    def _load_single_file(self, 
                         file_path: str,
                         sheet_names: Optional[List[str]],
                         skip_rows: int) -> pd.DataFrame:
        all_sheets = []
        
        xl = pd.ExcelFile(file_path)
        
        if sheet_names is None:
            sheet_names = xl.sheet_names
            logger.info(f"Found sheets: {sheet_names}")
            
        for sheet in sheet_names:
            if sheet in xl.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet, skiprows=skip_rows)
                df['source_file'] = os.path.basename(file_path)
                df['source_sheet'] = sheet
                all_sheets.append(df)
                logger.info(f"Loaded sheet '{sheet}': {len(df)} rows")
            else:
                logger.warning(f"Sheet '{sheet}' not found in file")
                
        return pd.concat(all_sheets, ignore_index=True) if all_sheets else pd.DataFrame()
    
    def _load_from_directory(self,
                            directory: str,
                            sheet_names: Optional[List[str]],
                            skip_rows: int) -> pd.DataFrame:
        all_files = []
        
        excel_files = glob.glob(os.path.join(directory, '*.xlsx')) + \
                      glob.glob(os.path.join(directory, '*.xls'))
                      
        if not excel_files:
            logger.warning(f"No Excel files found in {directory}")
            return pd.DataFrame()
            
        logger.info(f"Found {len(excel_files)} Excel files")
        
        for file_path in excel_files:
            df = self._load_single_file(file_path, sheet_names, skip_rows)
            all_files.append(df)
            
        return pd.concat(all_files, ignore_index=True) if all_files else pd.DataFrame()
    
    def _print_load_info(self) -> None:
        if self.data is not None and not self.data.empty:
            logger.info("=" * 50)
            logger.info("Data Loading Summary:")
            logger.info(f"Total rows: {len(self.data)}")
            logger.info(f"Total columns: {len(self.data.columns)}")
            logger.info(f"Load time: {self.load_time:.2f} seconds")
            logger.info(f"Memory usage: {self.data.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            logger.info("=" * 50)
        else:
            logger.warning("No data loaded")
    
    def get_data(self) -> pd.DataFrame:
        return self.data
    
    def reload(self) -> pd.DataFrame:
        return self.load_excel()
