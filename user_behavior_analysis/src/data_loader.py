import os
import time
import logging
from pathlib import Path
from typing import List, Optional, Union
import pandas as pd

logger = logging.getLogger(__name__)


class DataLoader:
    def __init__(self, file_path: Optional[str] = None, sheet_names: Optional[List[str]] = None, 
                 skip_rows: int = 0):
        self.file_path = file_path
        self.sheet_names = sheet_names
        self.skip_rows = skip_rows
        self.data = None
        self.load_info = {}
        
    def load_single_file(self, file_path: str, sheet_name: Optional[Union[str, int, List]] = None) -> pd.DataFrame:
        start_time = time.time()
        logger.info(f"开始加载文件: {file_path}")
        
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext in ['.xlsx', '.xls']:
                if sheet_name is None:
                    df = pd.read_excel(file_path, skiprows=self.skip_rows)
                elif isinstance(sheet_name, list):
                    dfs = {}
                    for sheet in sheet_name:
                        dfs[sheet] = pd.read_excel(file_path, sheet_name=sheet, skiprows=self.skip_rows)
                    df = pd.concat(dfs.values(), ignore_index=True)
                else:
                    df = pd.read_excel(file_path, sheet_name=sheet_name, skiprows=self.skip_rows)
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}")
            
            load_time = time.time() - start_time
            self.load_info = {
                'file_path': file_path,
                'rows': len(df),
                'columns': len(df.columns),
                'load_time': round(load_time, 2),
                'column_names': list(df.columns)
            }
            
            logger.info(f"文件加载成功: {len(df)} 行, {len(df.columns)} 列, 耗时 {load_time:.2f} 秒")
            return df
            
        except Exception as e:
            logger.error(f"加载文件失败: {file_path}, 错误: {str(e)}")
            raise
    
    def load_multiple_files(self, file_paths: List[str], merge: bool = True) -> Union[pd.DataFrame, dict]:
        start_time = time.time()
        logger.info(f"开始加载 {len(file_paths)} 个文件")
        
        dfs = {}
        for file_path in file_paths:
            file_name = Path(file_path).stem
            dfs[file_name] = self.load_single_file(file_path)
        
        load_time = time.time() - start_time
        
        if merge:
            merged_df = pd.concat(dfs.values(), ignore_index=True)
            self.load_info = {
                'file_count': len(file_paths),
                'total_rows': len(merged_df),
                'columns': len(merged_df.columns),
                'load_time': round(load_time, 2)
            }
            logger.info(f"合并 {len(file_paths)} 个文件完成: 共 {len(merged_df)} 行, 耗时 {load_time:.2f} 秒")
            return merged_df
        else:
            return dfs
    
    def load_from_directory(self, directory: str, pattern: str = '*.xlsx') -> pd.DataFrame:
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"目录不存在: {directory}")
        
        file_paths = list(dir_path.glob(pattern))
        if not file_paths:
            file_paths = list(dir_path.glob('*.xls'))
        
        if not file_paths:
            raise FileNotFoundError(f"目录中没有找到Excel文件: {directory}")
        
        file_paths = [str(p) for p in file_paths]
        logger.info(f"在目录中找到 {len(file_paths)} 个Excel文件")
        
        return self.load_multiple_files(file_paths, merge=True)
    
    def get_sheet_names(self, file_path: str) -> List[str]:
        try:
            xl_file = pd.ExcelFile(file_path)
            return xl_file.sheet_names
        except Exception as e:
            logger.error(f"获取Sheet名称失败: {str(e)}")
            raise
    
    def get_load_info(self) -> dict:
        return self.load_info
    
    def display_info(self):
        if not self.load_info:
            print("尚未加载数据")
            return
        
        print("\n" + "="*50)
        print("数据加载信息")
        print("="*50)
        for key, value in self.load_info.items():
            if key == 'column_names':
                print(f"列名: {', '.join(value[:10])}" + ("..." if len(value) > 10 else ""))
            else:
                print(f"{key}: {value}")
        print("="*50 + "\n")
