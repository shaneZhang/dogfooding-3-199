import os
import logging
from datetime import datetime
from typing import Dict, Any, List
import pandas as pd

logger = logging.getLogger(__name__)


class ReportGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def generate_text_report(self, analysis_results: Dict[str, Any], 
                            cleaning_summary: Dict[str, Any] = None) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_filename = f"数据分析报告_{timestamp}.txt"
        report_path = os.path.join(self.output_dir, report_filename)
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("用户行为数据分析报告")
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 80)
        report_lines.append("")
        
        report_lines.append("一、数据概况")
        report_lines.append("-" * 40)
        if 'data_overview' in analysis_results:
            overview = analysis_results['data_overview']
            report_lines.append(f"总记录数: {overview.get('total_records', 'N/A'):,}")
            report_lines.append(f"总用户数: {overview.get('total_users', 'N/A'):,}")
            if overview.get('date_range'):
                report_lines.append(f"数据时间范围: {overview['date_range']['start']} 至 {overview['date_range']['end']}")
        
        if cleaning_summary:
            report_lines.append(f"原始数据行数: {cleaning_summary.get('original_rows', 'N/A'):,}")
            report_lines.append(f"清洗后行数: {cleaning_summary.get('cleaned_rows', 'N/A'):,}")
            report_lines.append(f"删除行数: {cleaning_summary.get('rows_removed', 'N/A'):,}")
        report_lines.append("")
        
        report_lines.append("二、用户基础分析")
        report_lines.append("-" * 40)
        if 'user_basic' in analysis_results:
            user_basic = analysis_results['user_basic']
            report_lines.append(f"总用户数: {user_basic.get('total_users', 'N/A'):,}")
            report_lines.append(f"新用户数: {user_basic.get('new_users', 'N/A'):,}")
            report_lines.append(f"老用户数: {user_basic.get('old_users', 'N/A'):,}")
            report_lines.append(f"新用户占比: {user_basic.get('new_user_ratio', 'N/A')}%")
            report_lines.append(f"日均活跃用户数: {user_basic.get('avg_daily_active_users', 'N/A'):,}")
            report_lines.append(f"周均活跃用户数: {user_basic.get('avg_weekly_active_users', 'N/A'):,}")
        report_lines.append("")
        
        report_lines.append("三、用户留存分析")
        report_lines.append("-" * 40)
        if 'user_retention' in analysis_results:
            retention = analysis_results['user_retention']
            report_lines.append(f"次日留存率: {retention.get('day1_retention', 'N/A')}%")
            report_lines.append(f"7日留存率: {retention.get('day7_retention', 'N/A')}%")
            report_lines.append(f"30日留存率: {retention.get('day30_retention', 'N/A')}%")
        report_lines.append("")
        
        report_lines.append("四、事件行为分析")
        report_lines.append("-" * 40)
        if 'event_behavior' in analysis_results:
            event_behavior = analysis_results['event_behavior']
            report_lines.append(f"总事件数: {event_behavior.get('total_events', 'N/A'):,}")
            report_lines.append(f"人均事件数: {event_behavior.get('avg_events_per_user', 'N/A')}")
            report_lines.append("")
            report_lines.append("事件类型分布:")
            if 'event_counts' in event_behavior:
                for event, count in sorted(event_behavior['event_counts'].items(), 
                                          key=lambda x: x[1], reverse=True):
                    report_lines.append(f"  - {event}: {count:,}")
        report_lines.append("")
        
        report_lines.append("五、转化漏斗分析")
        report_lines.append("-" * 40)
        if 'funnel' in analysis_results:
            funnel = analysis_results['funnel']
            report_lines.append(f"整体转化率: {funnel.get('overall_conversion_rate', 'N/A')}%")
            report_lines.append("")
            report_lines.append("漏斗各阶段:")
            stages = funnel.get('stages', [])
            counts = funnel.get('stage_counts', [])
            rates = funnel.get('conversion_rates', [])
            
            for i, stage in enumerate(stages):
                count = counts[i] if i < len(counts) else 0
                rate = rates[i] if i < len(rates) else 0
                report_lines.append(f"  {i+1}. {stage}: {count:,}人 (转化率: {rate}%)")
        report_lines.append("")
        
        report_lines.append("六、时间维度分析")
        report_lines.append("-" * 40)
        if 'time_daily' in analysis_results:
            time_data = analysis_results['time_daily']
            report_lines.append(f"访问高峰时段: {time_data.get('peak_hour', 'N/A')}点")
            report_lines.append(f"高峰时段事件数: {time_data.get('peak_hour_events', 'N/A'):,}")
        report_lines.append("")
        
        report_lines.append("七、用户属性分析")
        report_lines.append("-" * 40)
        if 'user_attributes' in analysis_results:
            attr = analysis_results['user_attributes']
            
            if 'device_distribution' in attr:
                report_lines.append("设备类型分布:")
                for device, count in attr['device_distribution'].items():
                    report_lines.append(f"  - {device}: {count:,}")
                report_lines.append("")
            
            if 'region_distribution' in attr:
                report_lines.append("用户地区分布TOP5:")
                for i, (region, count) in enumerate(list(attr['region_distribution'].items())[:5]):
                    report_lines.append(f"  {i+1}. {region}: {count:,}")
                report_lines.append("")
            
            if 'gender_distribution' in attr:
                report_lines.append("性别分布:")
                for gender, count in attr['gender_distribution'].items():
                    report_lines.append(f"  - {gender}: {count:,}")
        report_lines.append("")
        
        report_lines.append("八、业务转化分析")
        report_lines.append("-" * 40)
        if 'business_conversion' in analysis_results:
            biz = analysis_results['business_conversion']
            report_lines.append(f"付费转化率: {biz.get('purchase_conversion_rate', 'N/A')}%")
            report_lines.append(f"总收入: ¥{biz.get('total_revenue', 0):,.2f}")
            report_lines.append(f"客单价: ¥{biz.get('avg_order_amount', 0):,.2f}")
            report_lines.append(f"订单金额中位数: ¥{biz.get('median_order_amount', 0):,.2f}")
            report_lines.append("")
            
            if 'category_preference' in biz:
                report_lines.append("热门商品类目TOP5:")
                for i, (cat, count) in enumerate(list(biz['category_preference'].items())[:5]):
                    report_lines.append(f"  {i+1}. {cat}: {count:,}人")
        report_lines.append("")
        
        report_lines.append("九、用户路径分析")
        report_lines.append("-" * 40)
        if 'user_path' in analysis_results:
            path = analysis_results['user_path']
            report_lines.append(f"平均访问路径长度: {path.get('avg_path_length', 'N/A')}")
            report_lines.append("")
            if 'top_paths' in path:
                report_lines.append("常见用户访问路径TOP5:")
                for i, (p, count) in enumerate(list(path['top_paths'].items())[:5]):
                    report_lines.append(f"  {i+1}. {p} ({count:,}次)")
        report_lines.append("")
        
        report_lines.append("十、关键发现与建议")
        report_lines.append("-" * 40)
        insights = self._generate_insights(analysis_results)
        for i, insight in enumerate(insights, 1):
            report_lines.append(f"{i}. {insight}")
        report_lines.append("")
        
        report_lines.append("=" * 80)
        report_lines.append("报告结束")
        report_lines.append("=" * 80)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"文本报告已生成: {report_path}")
        return report_path
    
    def _generate_insights(self, analysis_results: Dict[str, Any]) -> List[str]:
        insights = []
        
        if 'user_basic' in analysis_results:
            user_basic = analysis_results['user_basic']
            new_ratio = user_basic.get('new_user_ratio', 0)
            if new_ratio > 50:
                insights.append(f"新用户占比较高({new_ratio}%)，建议加强新用户引导和留存策略")
            elif new_ratio < 20:
                insights.append(f"新用户占比较低({new_ratio}%)，建议加大拉新力度")
        
        if 'user_retention' in analysis_results:
            retention = analysis_results['user_retention']
            day1 = retention.get('day1_retention', 0)
            if day1 < 30:
                insights.append(f"次日留存率较低({day1}%)，建议优化产品首次体验")
        
        if 'funnel' in analysis_results:
            funnel = analysis_results['funnel']
            overall = funnel.get('overall_conversion_rate', 0)
            if overall < 5:
                insights.append(f"整体转化率较低({overall}%)，建议分析各环节流失原因并优化")
        
        if 'time_daily' in analysis_results:
            time_data = analysis_results['time_daily']
            peak_hour = time_data.get('peak_hour', 0)
            insights.append(f"用户活跃高峰在{peak_hour}点，建议在该时段加强运营活动")
        
        if 'business_conversion' in analysis_results:
            biz = analysis_results['business_conversion']
            conv_rate = biz.get('purchase_conversion_rate', 0)
            if conv_rate > 10:
                insights.append(f"付费转化率表现良好({conv_rate}%)，可考虑提升客单价")
        
        if not insights:
            insights.append("数据表现正常，建议持续监控关键指标变化")
        
        return insights
    
    def export_to_excel(self, analysis_results: Dict[str, Any], 
                       df: pd.DataFrame = None, filename: str = None) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if filename is None:
            filename = f"分析结果_{timestamp}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            if df is not None:
                df.to_excel(writer, sheet_name='原始数据', index=False)
            
            if 'event_behavior' in analysis_results:
                event_counts = analysis_results['event_behavior'].get('event_counts', {})
                if event_counts:
                    pd.DataFrame(list(event_counts.items()), 
                               columns=['事件类型', '次数']).to_excel(
                        writer, sheet_name='事件统计', index=False)
            
            if 'funnel' in analysis_results:
                funnel = analysis_results['funnel']
                funnel_df = pd.DataFrame({
                    '阶段': funnel.get('stages', []),
                    '用户数': funnel.get('stage_counts', []),
                    '转化率(%)': funnel.get('conversion_rates', [])
                })
                funnel_df.to_excel(writer, sheet_name='转化漏斗', index=False)
            
            if 'user_attributes' in analysis_results:
                attr = analysis_results['user_attributes']
                
                if 'region_distribution' in attr:
                    pd.DataFrame(list(attr['region_distribution'].items()),
                               columns=['地区', '用户数']).to_excel(
                        writer, sheet_name='地区分布', index=False)
                
                if 'device_distribution' in attr:
                    pd.DataFrame(list(attr['device_distribution'].items()),
                               columns=['设备类型', '用户数']).to_excel(
                        writer, sheet_name='设备分布', index=False)
            
            if 'business_conversion' in analysis_results:
                biz = analysis_results['business_conversion']
                
                if 'category_preference' in biz:
                    pd.DataFrame(list(biz['category_preference'].items()),
                               columns=['类目', '用户数']).to_excel(
                        writer, sheet_name='类目偏好', index=False)
        
        logger.info(f"Excel报告已生成: {filepath}")
        return filepath
    
    def export_cleaned_data(self, df: pd.DataFrame, filename: str = None) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if filename is None:
            filename = f"清洗后数据_{timestamp}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        logger.info(f"清洗后数据已导出: {filepath}")
        return filepath
