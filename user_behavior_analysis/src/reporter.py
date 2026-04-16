"""
报告生成模块 - 负责生成数据分析报告和导出数据
"""
import os
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd
import numpy as np

from config.config import OUTPUT_CONFIG, LOGGING_CONFIG

logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT']
)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    报告生成器类 - 生成统计报告和导出数据文件
    """
    
    def __init__(self, data: pd.DataFrame, analysis_results: Dict,
                 output_dir: Optional[str] = None):
        """
        初始化报告生成器
        
        Args:
            data: 清洗后的数据
            analysis_results: 分析结果字典
            output_dir: 输出目录
        """
        self.data = data.copy()
        self.analysis_results = analysis_results
        self.output_dir = output_dir or OUTPUT_CONFIG['OUTPUT_DIR']
        self.export_excel = OUTPUT_CONFIG['EXPORT_EXCEL']
        self.generate_report = OUTPUT_CONFIG['GENERATE_REPORT']
        self.report_format = OUTPUT_CONFIG['REPORT_FORMAT']
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.generated_files = []
        
    def generate_full_report(self) -> List[str]:
        """
        生成完整的报告和导出文件
        
        Returns:
            List[str]: 生成的文件路径列表
        """
        logger.info("开始生成报告...")
        
        # 1. 导出清洗后的数据
        if self.export_excel:
            self.export_cleaned_data()
        
        # 2. 导出统计分析结果
        if self.export_excel:
            self.export_analysis_results()
        
        # 3. 生成文本报告
        if self.generate_report:
            self.generate_text_report()
        
        logger.info(f"报告生成完成，共生成 {len(self.generated_files)} 个文件")
        return self.generated_files
    
    def export_cleaned_data(self, filename: Optional[str] = None) -> str:
        """
        导出清洗后的数据为Excel文件
        
        Args:
            filename: 文件名
            
        Returns:
            str: 保存的文件路径
        """
        if filename is None:
            filename = f"cleaned_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            self.data.to_excel(filepath, index=False, engine='openpyxl')
            self.generated_files.append(filepath)
            logger.info(f"清洗后的数据已导出: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"导出清洗数据失败: {e}")
            raise
    
    def export_analysis_results(self, filename: Optional[str] = None) -> str:
        """
        导出统计分析结果为Excel文件（多sheet）
        
        Args:
            filename: 文件名
            
        Returns:
            str: 保存的文件路径
        """
        if filename is None:
            filename = f"analysis_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # 1. 汇总统计
                summary_df = self._create_summary_sheet()
                summary_df.to_excel(writer, sheet_name='汇总统计', index=False)
                
                # 2. 用户基础统计
                if 'user_basic_stats' in self.analysis_results:
                    user_stats_df = self._create_user_stats_sheet()
                    user_stats_df.to_excel(writer, sheet_name='用户统计', index=False)
                
                # 3. 事件行为统计
                if 'event_behavior_stats' in self.analysis_results:
                    event_stats_df = self._create_event_stats_sheet()
                    event_stats_df.to_excel(writer, sheet_name='事件统计', index=False)
                
                # 4. 转化漏斗
                if 'funnel_analysis' in self.analysis_results:
                    funnel_df = self._create_funnel_sheet()
                    funnel_df.to_excel(writer, sheet_name='转化漏斗', index=False)
                
                # 5. 时间分析
                if 'time_analysis' in self.analysis_results:
                    time_df = self._create_time_analysis_sheet()
                    time_df.to_excel(writer, sheet_name='时间分析', index=False)
                
                # 6. 用户属性分析
                if 'user_attribute_analysis' in self.analysis_results:
                    attr_df = self._create_attribute_sheet()
                    attr_df.to_excel(writer, sheet_name='用户属性', index=False)
                
                # 7. 业务转化分析
                if 'business_conversion' in self.analysis_results:
                    conversion_df = self._create_conversion_sheet()
                    conversion_df.to_excel(writer, sheet_name='业务转化', index=False)
            
            self.generated_files.append(filepath)
            logger.info(f"分析结果已导出: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"导出分析结果失败: {e}")
            raise
    
    def _create_summary_sheet(self) -> pd.DataFrame:
        """创建汇总统计sheet"""
        summary_data = {
            '指标': [],
            '数值': []
        }
        
        summary_data['指标'].append('报告生成时间')
        summary_data['数值'].append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        summary_data['指标'].append('总记录数')
        summary_data['数值'].append(len(self.data))
        
        if 'user_id' in self.data.columns:
            summary_data['指标'].append('总用户数')
            summary_data['数值'].append(self.data['user_id'].nunique())
        
        if 'event_type' in self.data.columns:
            summary_data['指标'].append('事件类型数')
            summary_data['数值'].append(self.data['event_type'].nunique())
        
        if 'duration' in self.data.columns:
            summary_data['指标'].append('平均停留时长(秒)')
            summary_data['数值'].append(round(self.data['duration'].mean(), 2))
        
        if 'order_amount' in self.data.columns:
            summary_data['指标'].append('总销售额')
            summary_data['数值'].append(round(self.data['order_amount'].sum(), 2))
            summary_data['指标'].append('平均客单价')
            summary_data['数值'].append(round(self.data['order_amount'].mean(), 2))
        
        return pd.DataFrame(summary_data)
    
    def _create_user_stats_sheet(self) -> pd.DataFrame:
        """创建用户统计sheet"""
        stats = self.analysis_results.get('user_basic_stats', {})
        
        data = {
            '指标': [],
            '数值': []
        }
        
        data['指标'].append('总用户数')
        data['数值'].append(stats.get('total_users', 'N/A'))
        
        data['指标'].append('新用户数')
        data['数值'].append(stats.get('new_users', 'N/A'))
        
        data['指标'].append('老用户数')
        data['数值'].append(stats.get('old_users', 'N/A'))
        
        # 活跃度统计
        activity = stats.get('activity', {})
        for key, value in activity.items():
            data['指标'].append(key)
            data['数值'].append(value)
        
        return pd.DataFrame(data)
    
    def _create_event_stats_sheet(self) -> pd.DataFrame:
        """创建事件统计sheet"""
        stats = self.analysis_results.get('event_behavior_stats', {})
        
        # 事件类型分布
        event_counts = stats.get('event_type_counts', {})
        
        data = {
            '事件类型': [],
            '发生次数': [],
            '占比(%)': []
        }
        
        total = sum(event_counts.values()) if event_counts else 1
        
        for event, count in sorted(event_counts.items(), key=lambda x: x[1], reverse=True):
            data['事件类型'].append(event)
            data['发生次数'].append(count)
            data['占比(%)'].append(round(count / total * 100, 2))
        
        return pd.DataFrame(data)
    
    def _create_funnel_sheet(self) -> pd.DataFrame:
        """创建转化漏斗sheet"""
        funnel_data = self.analysis_results.get('funnel_analysis', {})
        stages = funnel_data.get('funnel_stages', [])
        
        data = {
            '阶段': [],
            '用户数': [],
            '阶段转化率(%)': [],
            '总体转化率(%)': []
        }
        
        for stage_info in stages:
            data['阶段'].append(stage_info.get('stage', ''))
            data['用户数'].append(stage_info.get('count', 0))
            data['阶段转化率(%)'].append(round(stage_info.get('conversion_rate', 0), 2))
            data['总体转化率(%)'].append(round(stage_info.get('overall_conversion', 0), 2))
        
        return pd.DataFrame(data)
    
    def _create_time_analysis_sheet(self) -> pd.DataFrame:
        """创建时间分析sheet"""
        time_data = self.analysis_results.get('time_analysis', {})
        
        # 高峰时段
        peak_hours = time_data.get('peak_hours', {})
        
        data = {
            '分析维度': [],
            '数值': []
        }
        
        data['分析维度'].append('高峰时段Top3')
        data['数值'].append(', '.join([f"{h}时({c}次)" for h, c in peak_hours.items()]))
        
        # 时间段分布
        time_periods = time_data.get('time_period_distribution', {})
        for period, count in time_periods.items():
            data['分析维度'].append(f'{period}访问量')
            data['数值'].append(count)
        
        return pd.DataFrame(data)
    
    def _create_attribute_sheet(self) -> pd.DataFrame:
        """创建用户属性sheet"""
        attr_data = self.analysis_results.get('user_attribute_analysis', {})
        
        data = {
            '属性': [],
            '类别': [],
            '数量': [],
            '占比(%)': []
        }
        
        # 设备分布
        device_dist = attr_data.get('device_distribution', {})
        total = sum(device_dist.values()) if device_dist else 1
        for device, count in device_dist.items():
            data['属性'].append('设备类型')
            data['类别'].append(device)
            data['数量'].append(count)
            data['占比(%)'].append(round(count / total * 100, 2))
        
        # 地区分布
        region_dist = attr_data.get('region_distribution', {})
        total = sum(region_dist.values()) if region_dist else 1
        for region, count in list(region_dist.items())[:5]:  # Top5地区
            data['属性'].append('地区')
            data['类别'].append(region)
            data['数量'].append(count)
            data['占比(%)'].append(round(count / total * 100, 2))
        
        return pd.DataFrame(data)
    
    def _create_conversion_sheet(self) -> pd.DataFrame:
        """创建业务转化sheet"""
        conversion_data = self.analysis_results.get('business_conversion', {})
        
        data = {
            '指标': [],
            '数值': []
        }
        
        data['指标'].append('付费转化率(%)')
        data['数值'].append(round(conversion_data.get('purchase_conversion_rate', 0), 2))
        
        data['指标'].append('付费用户数')
        data['数值'].append(conversion_data.get('purchase_users', 0))
        
        data['指标'].append('平均客单价')
        data['数值'].append(round(conversion_data.get('avg_order_amount', 0), 2))
        
        data['指标'].append('中位数客单价')
        data['数值'].append(round(conversion_data.get('median_order_amount', 0), 2))
        
        data['指标'].append('总销售额')
        data['数值'].append(round(conversion_data.get('total_revenue', 0), 2))
        
        return pd.DataFrame(data)
    
    def generate_text_report(self, filename: Optional[str] = None) -> str:
        """
        生成文本格式的分析报告
        
        Args:
            filename: 文件名
            
        Returns:
            str: 保存的文件路径
        """
        if filename is None:
            filename = f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                # 报告标题
                f.write("=" * 60 + "\n")
                f.write("用户行为数据分析报告\n")
                f.write("=" * 60 + "\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                
                # 1. 数据概况
                f.write("一、数据概况\n")
                f.write("-" * 40 + "\n")
                f.write(f"总记录数: {len(self.data):,}\n")
                if 'user_id' in self.data.columns:
                    f.write(f"总用户数: {self.data['user_id'].nunique():,}\n")
                if 'event_type' in self.data.columns:
                    f.write(f"事件类型数: {self.data['event_type'].nunique()}\n")
                f.write("\n")
                
                # 2. 用户基础统计
                if 'user_basic_stats' in self.analysis_results:
                    f.write("二、用户基础统计\n")
                    f.write("-" * 40 + "\n")
                    stats = self.analysis_results['user_basic_stats']
                    f.write(f"总用户数: {stats.get('total_users', 'N/A')}\n")
                    f.write(f"新用户数: {stats.get('new_users', 'N/A')}\n")
                    f.write(f"老用户数: {stats.get('old_users', 'N/A')}\n")
                    
                    activity = stats.get('activity', {})
                    if activity:
                        f.write("\n用户活跃度:\n")
                        for key, value in activity.items():
                            f.write(f"  - {key}: {value}\n")
                    f.write("\n")
                
                # 3. 事件行为统计
                if 'event_behavior_stats' in self.analysis_results:
                    f.write("三、事件行为统计\n")
                    f.write("-" * 40 + "\n")
                    stats = self.analysis_results['event_behavior_stats']
                    
                    event_counts = stats.get('event_type_counts', {})
                    if event_counts:
                        f.write("事件类型分布:\n")
                        total = sum(event_counts.values())
                        for event, count in sorted(event_counts.items(), key=lambda x: x[1], reverse=True):
                            pct = count / total * 100
                            f.write(f"  - {event}: {count} ({pct:.1f}%)\n")
                    
                    avg_duration = stats.get('avg_duration')
                    if avg_duration:
                        f.write(f"\n平均停留时长: {avg_duration:.2f}秒\n")
                    f.write("\n")
                
                # 4. 转化漏斗
                if 'funnel_analysis' in self.analysis_results:
                    f.write("四、转化漏斗分析\n")
                    f.write("-" * 40 + "\n")
                    funnel = self.analysis_results['funnel_analysis']
                    stages = funnel.get('funnel_stages', [])
                    
                    for stage_info in stages:
                        stage = stage_info.get('stage', '')
                        count = stage_info.get('count', 0)
                        rate = stage_info.get('conversion_rate', 0)
                        overall = stage_info.get('overall_conversion', 0)
                        f.write(f"{stage}: {count}人 (阶段转化: {rate:.1f}%, 总体转化: {overall:.1f}%)\n")
                    f.write("\n")
                
                # 5. 业务转化分析
                if 'business_conversion' in self.analysis_results:
                    f.write("五、业务转化分析\n")
                    f.write("-" * 40 + "\n")
                    conversion = self.analysis_results['business_conversion']
                    
                    f.write(f"付费转化率: {conversion.get('purchase_conversion_rate', 0):.2f}%\n")
                    f.write(f"付费用户数: {conversion.get('purchase_users', 0)}\n")
                    f.write(f"平均客单价: {conversion.get('avg_order_amount', 0):.2f}\n")
                    f.write(f"总销售额: {conversion.get('total_revenue', 0):.2f}\n")
                    f.write("\n")
                
                # 6. 关键发现和建议
                f.write("六、关键发现与建议\n")
                f.write("-" * 40 + "\n")
                f.write(self._generate_insights())
                f.write("\n")
                
                # 报告结尾
                f.write("=" * 60 + "\n")
                f.write("报告生成完成\n")
                f.write("=" * 60 + "\n")
            
            self.generated_files.append(filepath)
            logger.info(f"文本报告已生成: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"生成文本报告失败: {e}")
            raise
    
    def _generate_insights(self) -> str:
        """生成数据洞察和建议"""
        insights = []
        
        # 基于事件行为
        if 'event_behavior_stats' in self.analysis_results:
            stats = self.analysis_results['event_behavior_stats']
            event_counts = stats.get('event_type_counts', {})
            if event_counts:
                top_event = max(event_counts.items(), key=lambda x: x[1])
                insights.append(f"1. 最活跃的事件类型是'{top_event[0]}'，占总事件的{top_event[1]/sum(event_counts.values())*100:.1f}%")
        
        # 基于转化漏斗
        if 'funnel_analysis' in self.analysis_results:
            funnel = self.analysis_results['funnel_analysis']
            stages = funnel.get('funnel_stages', [])
            if len(stages) >= 2:
                conversion_rate = stages[-1].get('overall_conversion', 0)
                insights.append(f"2. 整体转化率为{conversion_rate:.2f}%，建议优化转化路径中的流失环节")
        
        # 基于用户属性
        if 'user_attribute_analysis' in self.analysis_results:
            attr = self.analysis_results['user_attribute_analysis']
            device_dist = attr.get('device_distribution', {})
            if device_dist:
                top_device = max(device_dist.items(), key=lambda x: x[1])
                insights.append(f"3. 主要用户设备为'{top_device[0]}'，建议优先优化该设备的用户体验")
        
        # 基于业务转化
        if 'business_conversion' in self.analysis_results:
            conversion = self.analysis_results['business_conversion']
            avg_amount = conversion.get('avg_order_amount', 0)
            if avg_amount > 0:
                insights.append(f"4. 平均客单价为{avg_amount:.2f}元，可通过促销活动提升客单价")
        
        if not insights:
            insights.append("数据量不足，无法生成有效洞察")
        
        return '\n'.join(insights)
    
    def get_generated_files(self) -> List[str]:
        """
        获取已生成的文件列表
        
        Returns:
            List[str]: 文件路径列表
        """
        return self.generated_files


if __name__ == '__main__':
    # 测试代码
    test_data = pd.DataFrame({
        'user_id': [1, 1, 2, 2, 3, 3, 4, 5],
        'event_type': ['浏览', '点击', '浏览', '购买', '浏览', '点击', '浏览', '收藏'],
        'event_time': pd.date_range('2024-01-01', periods=8, freq='H'),
        'duration': [10, 20, 15, 30, 12, 25, 8, 18],
        'user_type': ['新用户', '新用户', '老用户', '老用户', '新用户', '新用户', '老用户', '新用户'],
        'device_type': ['PC', 'Mobile', 'Mobile', 'PC', 'Mobile', 'PC', 'Mobile', 'PC'],
        'order_amount': [None, None, None, 199, None, None, None, None]
    })
    
    test_results = {
        'user_basic_stats': {
            'total_users': 5,
            'new_users': 3,
            'old_users': 2,
            'activity': {'daily_active_users': 5, 'weekly_active_users': 5}
        },
        'event_behavior_stats': {
            'event_type_counts': {'浏览': 4, '点击': 2, '购买': 1, '收藏': 1},
            'avg_duration': 17.25
        },
        'funnel_analysis': {
            'funnel_stages': [
                {'stage': '浏览', 'count': 4, 'conversion_rate': 100.0, 'overall_conversion': 100.0},
                {'stage': '点击', 'count': 2, 'conversion_rate': 50.0, 'overall_conversion': 50.0},
                {'stage': '购买', 'count': 1, 'conversion_rate': 50.0, 'overall_conversion': 25.0}
            ]
        },
        'business_conversion': {
            'purchase_conversion_rate': 25.0,
            'purchase_users': 1,
            'avg_order_amount': 199.0,
            'total_revenue': 199.0
        }
    }
    
    reporter = ReportGenerator(test_data, test_results, output_dir='/tmp/test_output')
    files = reporter.generate_full_report()
    print(f"\n生成的报告文件: {files}")
