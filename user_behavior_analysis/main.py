#!/usr/bin/env python3
import os
import sys
import argparse
import logging

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import config
from data_loader import DataLoader
from data_cleaner import DataCleaner
from analyzer import Analyzer
from visualizer import Visualizer
from reporter import Reporter

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description='用户行为数据分析系统')
    parser.add_argument('--input', '-i', type=str, help='输入Excel文件路径')
    parser.add_argument('--output', '-o', type=str, help='输出目录路径')
    parser.add_argument('--sheet', '-s', type=str, nargs='+', help='指定Sheet名称')
    parser.add_argument('--no-viz', action='store_true', help='跳过可视化')
    parser.add_argument('--no-report', action='store_true', help='跳过报告生成')
    return parser.parse_args()

def main():
    args = parse_args()
    
    logger.info("="*60)
    logger.info("      用户行为数据分析系统启动")
    logger.info("="*60)
    
    if args.input:
        config.EXCEL_FILE_PATH = args.input
    if args.output:
        config.OUTPUT_DIR = args.output
    if args.sheet:
        config.SHEET_NAMES = args.sheet
    
    loader = DataLoader(config)
    cleaner = DataCleaner(config)
    analyzer = Analyzer(config)
    visualizer = Visualizer(config)
    reporter = Reporter(config)
    
    try:
        logger.info("Step 1/5: 加载数据...")
        raw_data = loader.load_excel()
        
        if raw_data.empty:
            logger.error("没有加载到任何数据，请检查输入路径")
            return 1
            
        logger.info("Step 2/5: 数据清洗...")
        cleaned_data = cleaner.clean(raw_data)
        
        logger.info("Step 3/5: 统计分析...")
        analysis_results = analyzer.analyze(cleaned_data)
        
        if not args.no_viz:
            logger.info("Step 4/5: 生成可视化图表...")
            visualizer.visualize(cleaned_data, analysis_results)
        
        if not args.no_report:
            logger.info("Step 5/5: 生成分析报告...")
            reporter.generate_report(analysis_results, cleaned_data.shape)
        
        if config.EXPORT_EXCEL:
            cleaner.save_cleaned_data()
            analyzer.export_results()
        
        logger.info("="*60)
        logger.info("      数据分析完成！")
        logger.info("="*60)
        logger.info(f"输出目录: {config.OUTPUT_DIR}")
        logger.info(f"包含: 清洗后的数据、统计结果、可视化图表、分析报告")
        
        return 0
        
    except Exception as e:
        logger.error(f"分析过程中发生错误: {str(e)}", exc_info=True)
        return 1

if __name__ == '__main__':
    sys.exit(main())
