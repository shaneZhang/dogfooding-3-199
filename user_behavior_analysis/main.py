"""
用户行为数据分析系统 - 主程序入口

本程序实现用户行为数据的分析流程：
1. 数据加载 - 从Excel文件读取数据
2. 数据清洗 - 处理缺失值、异常值等
3. 数据分析 - 多维度统计分析
4. 数据可视化 - 生成各种图表
5. 报告生成 - 导出分析结果

使用方法:
    python main.py [--data-path PATH] [--output-dir DIR] [--skip-viz]

参数说明:
    --data-path: 数据文件路径或目录（默认使用配置文件中的路径）
    --output-dir: 输出目录（默认使用配置文件中的路径）
    --skip-viz: 跳过可视化图表生成
    --help: 显示帮助信息
"""
import os
import sys
import argparse
import logging
import time
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner
from src.analyzer import DataAnalyzer
from src.visualizer import DataVisualizer
from src.reporter import ReportGenerator
from config.config import (
    DATA_SOURCE_CONFIG, OUTPUT_CONFIG, 
    VISUALIZATION_CONFIG, LOGGING_CONFIG
)

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT'],
    handlers=[
        logging.FileHandler(LOGGING_CONFIG['LOG_FILE']) if LOGGING_CONFIG.get('LOG_FILE') else logging.NullHandler(),
        logging.StreamHandler() if LOGGING_CONFIG.get('CONSOLE_OUTPUT', True) else logging.NullHandler()
    ]
)
logger = logging.getLogger(__name__)


class UserBehaviorAnalysis:
    """
    用户行为数据分析主类
    
    整合数据加载、清洗、分析、可视化和报告生成全流程
    """
    
    def __init__(self, data_path: str = None, output_dir: str = None):
        """
        初始化分析系统
        
        Args:
            data_path: 数据文件路径或目录
            output_dir: 输出目录
        """
        self.data_path = data_path or DATA_SOURCE_CONFIG['EXCEL_FILE_PATH']
        self.output_dir = output_dir or OUTPUT_CONFIG['OUTPUT_DIR']
        
        # 数据存储
        self.raw_data = None
        self.cleaned_data = None
        self.analysis_results = None
        
        # 执行时间记录
        self.execution_time = {}
        
        logger.info("=" * 60)
        logger.info("用户行为数据分析系统初始化")
        logger.info("=" * 60)
        logger.info(f"数据路径: {self.data_path}")
        logger.info(f"输出目录: {self.output_dir}")
    
    def run(self, skip_visualization: bool = False) -> dict:
        """
        执行完整的数据分析流程
        
        Args:
            skip_visualization: 是否跳过可视化
            
        Returns:
            dict: 执行结果和生成的文件列表
        """
        start_time = time.time()
        generated_files = []
        
        try:
            # 步骤1: 数据加载
            self._step_load_data()
            
            # 步骤2: 数据清洗
            self._step_clean_data()
            
            # 步骤3: 数据分析
            self._step_analyze_data()
            
            # 步骤4: 数据可视化
            if not skip_visualization:
                viz_files = self._step_visualize_data()
                generated_files.extend(viz_files)
            
            # 步骤5: 报告生成
            report_files = self._step_generate_report()
            generated_files.extend(report_files)
            
            total_time = time.time() - start_time
            
            result = {
                'success': True,
                'total_time': total_time,
                'execution_time': self.execution_time,
                'generated_files': generated_files,
                'data_summary': self._get_data_summary()
            }
            
            self._print_completion_message(result)
            return result
            
        except Exception as e:
            logger.error(f"分析过程出错: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'generated_files': generated_files
            }
    
    def _step_load_data(self):
        """步骤1: 数据加载"""
        logger.info("\n" + "=" * 60)
        logger.info("步骤 1/5: 数据加载")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        loader = DataLoader(self.data_path)
        self.raw_data = loader.load_data()
        
        self.execution_time['data_loading'] = time.time() - start_time
        logger.info(f"数据加载完成，耗时: {self.execution_time['data_loading']:.2f}秒")
    
    def _step_clean_data(self):
        """步骤2: 数据清洗"""
        logger.info("\n" + "=" * 60)
        logger.info("步骤 2/5: 数据清洗")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        cleaner = DataCleaner(self.raw_data)
        self.cleaned_data = cleaner.clean()
        
        # 添加派生列
        cleaner.add_derived_columns()
        
        # 保存清洗报告
        cleaning_report = cleaner.get_cleaning_report()
        logger.info(f"数据清洗完成，原始行数: {cleaning_report.get('initial_rows', 0)}, "
                   f"最终行数: {cleaning_report.get('final_rows', 0)}")
        
        self.execution_time['data_cleaning'] = time.time() - start_time
        logger.info(f"数据清洗完成，耗时: {self.execution_time['data_cleaning']:.2f}秒")
    
    def _step_analyze_data(self):
        """步骤3: 数据分析"""
        logger.info("\n" + "=" * 60)
        logger.info("步骤 3/5: 数据分析")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        analyzer = DataAnalyzer(self.cleaned_data)
        self.analysis_results = analyzer.run_full_analysis()
        
        # 打印汇总统计
        summary = analyzer.get_summary_stats()
        logger.info("\n汇总统计:")
        for _, row in summary.iterrows():
            logger.info(f"  {row['指标']}: {row['数值']}")
        
        self.execution_time['data_analysis'] = time.time() - start_time
        logger.info(f"数据分析完成，耗时: {self.execution_time['data_analysis']:.2f}秒")
    
    def _step_visualize_data(self) -> list:
        """步骤4: 数据可视化"""
        logger.info("\n" + "=" * 60)
        logger.info("步骤 4/5: 数据可视化")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        visualizer = DataVisualizer(self.cleaned_data, self.output_dir)
        generated_files = visualizer.generate_all_visualizations()
        
        self.execution_time['visualization'] = time.time() - start_time
        logger.info(f"数据可视化完成，耗时: {self.execution_time['visualization']:.2f}秒")
        logger.info(f"生成图表数量: {len(generated_files)}")
        
        return generated_files
    
    def _step_generate_report(self) -> list:
        """步骤5: 报告生成"""
        logger.info("\n" + "=" * 60)
        logger.info("步骤 5/5: 报告生成")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        reporter = ReportGenerator(
            self.cleaned_data, 
            self.analysis_results, 
            self.output_dir
        )
        generated_files = reporter.generate_full_report()
        
        self.execution_time['report_generation'] = time.time() - start_time
        logger.info(f"报告生成完成，耗时: {self.execution_time['report_generation']:.2f}秒")
        logger.info(f"生成报告文件数量: {len(generated_files)}")
        
        return generated_files
    
    def _get_data_summary(self) -> dict:
        """获取数据摘要信息"""
        summary = {
            'raw_rows': len(self.raw_data) if self.raw_data is not None else 0,
            'cleaned_rows': len(self.cleaned_data) if self.cleaned_data is not None else 0,
        }
        
        if self.cleaned_data is not None:
            if 'user_id' in self.cleaned_data.columns:
                summary['total_users'] = self.cleaned_data['user_id'].nunique()
            if 'event_type' in self.cleaned_data.columns:
                summary['event_types'] = self.cleaned_data['event_type'].nunique()
        
        return summary
    
    def _print_completion_message(self, result: dict):
        """打印完成信息"""
        print("\n" + "=" * 60)
        print("数据分析完成!")
        print("=" * 60)
        print(f"总耗时: {result['total_time']:.2f}秒")
        print(f"生成文件数: {len(result['generated_files'])}")
        print("\n各阶段耗时:")
        for stage, elapsed in result['execution_time'].items():
            print(f"  - {stage}: {elapsed:.2f}秒")
        print("\n数据摘要:")
        for key, value in result['data_summary'].items():
            print(f"  - {key}: {value}")
        print(f"\n输出目录: {self.output_dir}")
        print("=" * 60)


def create_sample_data(output_path: str):
    """
    创建示例数据文件
    
    Args:
        output_path: 输出文件路径
    """
    import pandas as pd
    import numpy as np
    from datetime import datetime, timedelta
    
    np.random.seed(42)
    
    # 生成示例数据
    n_records = 1000
    
    # 用户ID
    user_ids = np.random.randint(1, 201, n_records)
    
    # 事件时间（最近30天）
    base_date = datetime.now() - timedelta(days=30)
    event_times = [base_date + timedelta(
        days=np.random.randint(0, 30),
        hours=np.random.randint(0, 24),
        minutes=np.random.randint(0, 60)
    ) for _ in range(n_records)]
    
    # 事件类型
    event_types = np.random.choice(
        ['浏览', '点击', '收藏', '加购', '购买', '分享'],
        n_records,
        p=[0.4, 0.25, 0.15, 0.1, 0.05, 0.05]
    )
    
    # 事件名称
    event_names = np.random.choice(
        ['首页', '商品列表', '商品详情', '购物车', '结算页', '个人中心'],
        n_records
    )
    
    # 停留时长
    durations = np.random.exponential(30, n_records).clip(5, 300).astype(int)
    
    # 用户类型
    user_types = np.random.choice(['新用户', '老用户'], n_records, p=[0.3, 0.7])
    
    # 地区
    regions = np.random.choice(
        ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安'],
        n_records
    )
    
    # 设备类型
    device_types = np.random.choice(
        ['PC端', '移动端', '平板'],
        n_records,
        p=[0.2, 0.7, 0.1]
    )
    
    # 操作系统
    os_types = np.random.choice(
        ['Windows', 'iOS', 'Android', 'MacOS', 'Linux'],
        n_records,
        p=[0.2, 0.35, 0.35, 0.08, 0.02]
    )
    
    # 浏览器
    browsers = np.random.choice(
        ['Chrome', 'Safari', 'Firefox', 'Edge', '其他'],
        n_records,
        p=[0.5, 0.25, 0.15, 0.08, 0.02]
    )
    
    # 流量来源
    traffic_sources = np.random.choice(
        ['自然搜索', '付费广告', '直接访问', '社交媒体', '邮件营销'],
        n_records,
        p=[0.35, 0.25, 0.2, 0.15, 0.05]
    )
    
    # 年龄段
    age_groups = np.random.choice(
        ['18-25岁', '26-35岁', '36-45岁', '46-55岁', '55岁以上'],
        n_records,
        p=[0.25, 0.35, 0.25, 0.12, 0.03]
    )
    
    # 性别
    genders = np.random.choice(['男', '女'], n_records, p=[0.55, 0.45])
    
    # 订单金额（仅购买事件）
    order_amounts = []
    for event in event_types:
        if event == '购买':
            order_amounts.append(round(np.random.uniform(50, 2000), 2))
        else:
            order_amounts.append(None)
    
    # 商品类目
    categories = np.random.choice(
        ['电子产品', '服装', '食品', '家居', '美妆', '运动', '图书'],
        n_records
    )
    
    # 创建DataFrame
    df = pd.DataFrame({
        'user_id': user_ids,
        'event_time': event_times,
        'event_type': event_types,
        'event_name': event_names,
        'duration': durations,
        'user_type': user_types,
        'region': regions,
        'device_type': device_types,
        'os_type': os_types,
        'browser': browsers,
        'traffic_source': traffic_sources,
        'age_group': age_groups,
        'gender': genders,
        'order_amount': order_amounts,
        'category': categories
    })
    
    # 保存到Excel
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_excel(output_path, index=False, engine='openpyxl')
    logger.info(f"示例数据已创建: {output_path}")
    return output_path


def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description='用户行为数据分析系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                                    # 使用默认配置运行
  python main.py --data-path ./data/my_data.xlsx   # 指定数据文件
  python main.py --output-dir ./results            # 指定输出目录
  python main.py --skip-viz                        # 跳过可视化
  python main.py --create-sample                   # 创建示例数据
        """
    )
    
    parser.add_argument(
        '--data-path',
        type=str,
        default=None,
        help='数据文件路径或目录（默认使用配置文件中的路径）'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default=None,
        help='输出目录（默认使用配置文件中的路径）'
    )
    
    parser.add_argument(
        '--skip-viz',
        action='store_true',
        help='跳过可视化图表生成'
    )
    
    parser.add_argument(
        '--create-sample',
        action='store_true',
        help='创建示例数据文件并退出'
    )
    
    args = parser.parse_args()
    
    # 创建示例数据
    if args.create_sample:
        sample_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'data', 'raw', 'sample_user_behavior.xlsx'
        )
        create_sample_data(sample_path)
        print(f"\n示例数据已创建: {sample_path}")
        print("您可以使用以下命令运行分析:")
        print(f"  python main.py --data-path {sample_path}")
        return
    
    # 检查数据路径
    data_path = args.data_path or DATA_SOURCE_CONFIG['EXCEL_FILE_PATH']
    
    # 如果数据路径不存在，创建示例数据
    if not os.path.exists(data_path):
        print(f"数据路径不存在: {data_path}")
        print("正在创建示例数据...")
        
        if os.path.isdir(data_path) or data_path.endswith(('.xlsx', '.xls')):
            sample_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                'data', 'raw', 'sample_user_behavior.xlsx'
            )
            create_sample_data(sample_path)
            data_path = sample_path
    
    # 运行分析
    analysis = UserBehaviorAnalysis(
        data_path=data_path,
        output_dir=args.output_dir
    )
    
    result = analysis.run(skip_visualization=args.skip_viz)
    
    # 返回退出码
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
