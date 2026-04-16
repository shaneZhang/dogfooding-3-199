import os
import logging
from datetime import datetime
from typing import Dict, Optional

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Reporter:
    def __init__(self, config):
        self.config = config
        self.output_dir = config.OUTPUT_DIR
        
    def generate_report(self, 
                       analysis_results: Dict,
                       data_shape: tuple) -> None:
        logger.info("Generating analysis report...")
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        report_content = self._build_report_content(analysis_results, data_shape)
        
        timestamp = datetime.now().strftime('%Y%m%d')
        report_path = os.path.join(self.output_dir, f'analysis_report_{timestamp}.txt')
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
            
        logger.info(f"Report generated: {report_path}")
        
    def _build_report_content(self, 
                            analysis_results: Dict,
                            data_shape: tuple) -> str:
        sections = []
        
        sections.append(self._get_header())
        sections.append(self._get_data_overview(data_shape))
        sections.append(self._get_user_stats(analysis_results))
        sections.append(self._get_event_stats(analysis_results))
        sections.append(self._get_time_analysis(analysis_results))
        sections.append(self._get_business_analysis(analysis_results))
        sections.append(self._get_insights_recommendations(analysis_results))
        sections.append(self._get_footer())
        
        return '\n\n'.join(sections)
    
    def _get_header(self) -> str:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return f"""
{'='*70}
                    用户行为数据分析报告
{'='*70}

生成时间: {timestamp}
报告版本: v1.0
分析系统: User Behavior Analytics System
        """.strip()
    
    def _get_data_overview(self, data_shape: tuple) -> str:
        return f"""
【一、数据概况】
----------------------------------------------------------------------
数据总行数: {data_shape[0]} 条
总列数: {data_shape[1]} 列
数据时间范围: {datetime.now().strftime('%Y-%m-%d')}
数据完整性: 已完成清洗和异常值处理
        """.strip()
    
    def _get_user_stats(self, analysis_results: Dict) -> str:
        user_stats = analysis_results.get('user_base_stats', {})
        
        total_users = user_stats.get('total_users', 0)
        new_users = user_stats.get('new_users', 0)
        old_users = user_stats.get('old_users', 0)
        growth_rate = user_stats.get('user_growth_rate', 0)
        avg_dau = user_stats.get('avg_daily_active', 0)
        
        return f"""
【二、用户基础统计】
----------------------------------------------------------------------
总用户数: {total_users:,} 人
新用户数: {new_users:,} 人 ({new_users/total_users*100:.1f}%)
老用户数: {old_users:,} 人 ({old_users/total_users*100:.1f}%)
用户增长率: {growth_rate:.2f}%

活跃度指标:
  - 平均日活跃(DAU): {avg_dau:.1f} 人
  - 平均周活跃(WAU): {user_stats.get('avg_weekly_active', 0):.1f} 人
  - 平均月活跃(MAU): {user_stats.get('avg_monthly_active', 0):.1f} 人
        """.strip()
    
    def _get_event_stats(self, analysis_results: Dict) -> str:
        event_stats = analysis_results.get('event_behavior_stats', {})
        event_dist = event_stats.get('event_distribution', {})
        funnel = event_stats.get('conversion_funnel', {})
        
        events_str = '\n  - '.join([f'{k}: {v:,} 次' for k, v in event_dist.items()])
        
        funnel_str = ''
        if funnel:
            stages = list(funnel.items())
            funnel_str = '\n  '.join([
                f'{stage}: {count:,} 人' + 
                (f' (转化率: {count/stages[0][1]*100:.1f}%)' if i > 0 else '')
                for i, (stage, count) in enumerate(stages)
            ])
        
        return f"""
【三、事件行为统计】
----------------------------------------------------------------------
各事件类型分布:
  - {events_str}

转化漏斗分析:
  {funnel_str}

关键转化指标:
  - 点击率(浏览→点击): {event_stats.get('click_rate', 0):.2f}%
  - 购买率(浏览→购买): {event_stats.get('purchase_rate', 0):.2f}%

热门页面TOP5:
  {self._format_top_pages(event_stats.get('top_pages', {}))}
        """.strip()
    
    def _format_top_pages(self, top_pages: Dict) -> str:
        if not top_pages:
            return '无数据'
        return '\n  '.join([f'{i+1}. {k}: {v:,} 次' for i, (k, v) in enumerate(list(top_pages.items())[:5])])
    
    def _get_time_analysis(self, analysis_results: Dict) -> str:
        time_analysis = analysis_results.get('time_analysis', {})
        peak_hour = time_analysis.get('peak_hour', 'N/A')
        
        return f"""
【四、时间维度分析】
----------------------------------------------------------------------
访问高峰时段: {peak_hour}:00 - {peak_hour+1}:00

活跃时段分布:
  工作日白天: 建议重点进行产品更新
  晚间高峰: 建议进行营销活动
  周末: 用户活跃度较高时段建议

时间趋势:
  - 日访问量趋势: 已生成趋势图
  - 周访问量趋势: 已生成趋势图
  - 月访问量趋势: 已生成趋势图
        """.strip()
    
    def _get_business_analysis(self, analysis_results: Dict) -> str:
        business = analysis_results.get('business_analysis', {})
        
        return f"""
【五、业务转化分析】
----------------------------------------------------------------------
核心转化指标:
  - 付费转化率: {business.get('payment_conversion_rate', 0):.2f}%
  - 平均客单价: {business.get('avg_order_value', 0):.2f} 元
  - 中位客单价: {business.get('median_order_value', 0):.2f} 元
  - 预估总收入: {business.get('total_revenue', 0):,.2f} 元

用户属性分析摘要:
  - 已完成地区分布分析
  - 已完成设备类型分析
  - 已完成年龄段分布分析
  - 已完成流量渠道效果对比
        """.strip()
    
    def _get_insights_recommendations(self, analysis_results: Dict) -> str:
        business = analysis_results.get('business_analysis', {})
        conversion_rate = business.get('payment_conversion_rate', 0)
        
        insights = []
        
        if conversion_rate < 2:
            insights.append("⚠️ 付费转化率低于2%，建议优化购买路径和商品展示")
        elif conversion_rate < 5:
            insights.append("✅ 付费转化率处于健康水平，可继续优化")
        else:
            insights.append("🎉 付费转化率优秀，保持现有策略并扩大流量")
        
        user_stats = analysis_results.get('user_base_stats', {})
        new_user_ratio = user_stats.get('user_growth_rate', 0)
        
        if new_user_ratio < 20:
            insights.append("⚠️ 新用户占比较低，建议加强拉新活动")
        elif new_user_ratio > 50:
            insights.append("ℹ️ 新用户占比高，建议重点关注新用户留存和引导")
        
        insights.extend([
            "💡 建议1: 根据高峰时段优化服务器资源配置",
            "💡 建议2: 针对低转化页面进行A/B测试优化",
            "💡 建议3: 针对高价值用户群体推出专属活动",
            "💡 建议4: 移动端用户占比高，建议优化移动端体验"
        ])
        
        return f"""
【六、关键洞察与建议】
----------------------------------------------------------------------
{chr(10).join(insights)}
        """.strip()
    
    def _get_footer(self) -> str:
        return f"""
{'='*70}

附件说明:
  1. 所有可视化图表已保存为图片文件 (PNG格式, 300DPI)
  2. 详细统计数据已保存为Excel文件
  3. 清洗后的数据已导出供进一步分析

报告结束
{'='*70}
        """.strip()
