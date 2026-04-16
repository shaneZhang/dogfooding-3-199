import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner
from src.analyzer import UserBehaviorAnalyzer
from src.visualizer import DataVisualizer
from src.reporter import ReportGenerator
from config import config


def setup_logging(log_level: str = 'INFO'):
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    logging.basicConfig(
        level=getattr(logging, log_level),
        format=log_format,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                os.path.join(config.OUTPUT_CONFIG['OUTPUT_DIR'], 'analysis.log'),
                encoding='utf-8'
            )
        ]
    )


def main():
    parser = argparse.ArgumentParser(description='用户行为数据分析系统')
    parser.add_argument('-f', '--file', type=str, help='Excel文件路径')
    parser.add_argument('-d', '--directory', type=str, help='数据文件目录路径')
    parser.add_argument('-o', '--output', type=str, help='输出目录路径')
    parser.add_argument('--skip-clean', action='store_true', help='跳过数据清洗')
    parser.add_argument('--skip-viz', action='store_true', help='跳过可视化生成')
    parser.add_argument('--log-level', type=str, default='INFO', help='日志级别')
    
    args = parser.parse_args()
    
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("用户行为数据分析系统启动")
    logger.info("=" * 60)
    
    output_dir = args.output if args.output else config.OUTPUT_CONFIG['OUTPUT_DIR']
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        logger.info("步骤1: 加载数据...")
        loader = DataLoader()
        
        if args.file:
            df = loader.load_single_file(args.file)
        elif args.directory:
            df = loader.load_from_directory(args.directory)
        else:
            default_dir = config.DATA_CONFIG['EXCEL_FILE_PATH']
            if os.path.exists(default_dir):
                df = loader.load_from_directory(default_dir)
            else:
                logger.error("请指定数据文件路径或目录")
                sys.exit(1)
        
        loader.display_info()
        
        cleaning_summary = None
        if not args.skip_clean:
            logger.info("步骤2: 数据清洗...")
            cleaner = DataCleaner(df)
            
            missing_info = cleaner.detect_missing_values()
            logger.info(f"缺失值检测: {missing_info['total_missing']} 个缺失值")
            
            cleaner.handle_missing_values(method=config.CLEANING_CONFIG['FILL_METHOD'])
            
            duplicate_info = cleaner.detect_duplicates()
            logger.info(f"重复值检测: {duplicate_info['total_duplicates']} 条重复数据")
            
            if config.CLEANING_CONFIG['DROP_DUPLICATES']:
                cleaner.remove_duplicates()
            
            cleaner.convert_data_types()
            
            outlier_info = cleaner.detect_outliers(method=config.CLEANING_CONFIG['OUTLIER_METHOD'])
            logger.info(f"异常值检测: {len(outlier_info)} 列存在异常值")
            
            cleaner.handle_outliers(method=config.CLEANING_CONFIG['OUTLIER_METHOD'], action='clip')
            
            df = cleaner.get_cleaned_data()
            cleaning_summary = cleaner.get_cleaning_summary()
            
            logger.info(f"数据清洗完成: {cleaning_summary['original_rows']} -> {cleaning_summary['cleaned_rows']} 行")
        else:
            logger.info("跳过数据清洗步骤")
        
        logger.info("步骤3: 数据分析...")
        analyzer = UserBehaviorAnalyzer(df)
        
        analyzer.analyze_user_basic()
        analyzer.analyze_user_retention()
        analyzer.analyze_event_behavior()
        analyzer.analyze_funnel(config.FUNNEL_STAGES)
        analyzer.analyze_time_dimension('daily')
        analyzer.analyze_time_dimension('hourly')
        analyzer.analyze_user_attributes()
        analyzer.analyze_business_conversion()
        analyzer.analyze_user_path()
        analyzer.analyze_active_hours()
        
        analysis_results = analyzer.get_all_results()
        logger.info("数据分析完成")
        
        if not args.skip_viz:
            logger.info("步骤4: 生成可视化图表...")
            visualizer = DataVisualizer(
                output_dir=output_dir,
                figure_size=config.VISUALIZATION_CONFIG['FIGURE_SIZE'],
                dpi=config.VISUALIZATION_CONFIG['DPI'],
                style=config.VISUALIZATION_CONFIG['STYLE'],
                color_palette=config.VISUALIZATION_CONFIG['COLOR_PALETTE'],
                font_family=config.VISUALIZATION_CONFIG['FONT_FAMILY']
            )
            
            saved_charts = visualizer.create_dashboard(analysis_results)
            logger.info(f"可视化图表生成完成，共 {len(saved_charts)} 个图表")
        else:
            logger.info("跳过可视化生成步骤")
        
        logger.info("步骤5: 生成报告...")
        reporter = ReportGenerator(output_dir)
        
        report_path = reporter.generate_text_report(analysis_results, cleaning_summary)
        logger.info(f"文本报告已生成: {report_path}")
        
        if config.OUTPUT_CONFIG['EXPORT_EXCEL']:
            excel_path = reporter.export_to_excel(analysis_results, df)
            logger.info(f"Excel报告已生成: {excel_path}")
            
            if not args.skip_clean and cleaning_summary:
                cleaned_path = reporter.export_cleaned_data(df)
                logger.info(f"清洗后数据已导出: {cleaned_path}")
        
        logger.info("=" * 60)
        logger.info("分析完成！")
        logger.info(f"输出目录: {output_dir}")
        logger.info("=" * 60)
        
        print("\n分析结果摘要:")
        print("-" * 40)
        if 'user_basic' in analysis_results:
            ub = analysis_results['user_basic']
            print(f"总用户数: {ub.get('total_users', 'N/A'):,}")
            print(f"日均活跃用户: {ub.get('avg_daily_active_users', 'N/A'):,}")
        
        if 'funnel' in analysis_results:
            funnel = analysis_results['funnel']
            print(f"整体转化率: {funnel.get('overall_conversion_rate', 'N/A')}%")
        
        if 'business_conversion' in analysis_results:
            biz = analysis_results['business_conversion']
            print(f"付费转化率: {biz.get('purchase_conversion_rate', 'N/A')}%")
            print(f"总收入: ¥{biz.get('total_revenue', 0):,.2f}")
        
        print("-" * 40)
        print(f"\n详细报告请查看: {output_dir}")
        
    except FileNotFoundError as e:
        logger.error(f"文件未找到: {str(e)}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"分析过程中发生错误: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
