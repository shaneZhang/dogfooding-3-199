"""
数据分析模块 - 负责用户行为数据的统计分析
"""
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from config.config import ANALYSIS_CONFIG, LOGGING_CONFIG

logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT']
)
logger = logging.getLogger(__name__)


class DataAnalyzer:
    """
    数据分析器类 - 提供多维度统计分析功能
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        初始化数据分析器
        
        Args:
            data: 清洗后的数据DataFrame
        """
        self.data = data.copy()
        self.analysis_results = {}
        
        # 配置参数
        self.funnel_stages = ANALYSIS_CONFIG['FUNNEL_STAGES']
        self.event_type_mapping = ANALYSIS_CONFIG['EVENT_TYPE_MAPPING']
        self.active_user_days = ANALYSIS_CONFIG['ACTIVE_USER_DAYS']
        self.time_periods = ANALYSIS_CONFIG['TIME_PERIODS']
        
    def run_full_analysis(self) -> Dict:
        """
        执行完整的分析流程
        
        Returns:
            dict: 所有分析结果
        """
        logger.info("开始完整数据分析...")
        
        self.analysis_results = {
            'user_basic_stats': self.analyze_user_basic_stats(),
            'event_behavior_stats': self.analyze_event_behavior(),
            'time_analysis': self.analyze_time_dimension(),
            'user_attribute_analysis': self.analyze_user_attributes(),
            'business_conversion': self.analyze_business_conversion(),
            'funnel_analysis': self.analyze_conversion_funnel(),
        }
        
        logger.info("数据分析完成")
        return self.analysis_results
    
    # ==================== 4.3.1 用户基础统计 ====================
    
    def analyze_user_basic_stats(self) -> Dict:
        """
        用户基础统计分析
        
        Returns:
            dict: 用户基础统计结果
        """
        logger.info("分析用户基础统计...")
        
        stats = {}
        
        # 总用户数
        if 'user_id' in self.data.columns:
            stats['total_users'] = self.data['user_id'].nunique()
            
            # 新/老用户统计
            if 'user_type' in self.data.columns:
                user_type_counts = self.data.groupby('user_type')['user_id'].nunique().to_dict()
                stats['user_type_distribution'] = user_type_counts
                stats['new_users'] = user_type_counts.get('新用户', 0)
                stats['old_users'] = user_type_counts.get('老用户', 0)
        
        # 用户活跃度统计
        if 'event_time' in self.data.columns and 'user_id' in self.data.columns:
            stats['activity'] = self._calculate_user_activity()
        
        # 用户留存率（简化计算）
        if 'event_time' in self.data.columns and 'user_id' in self.data.columns:
            stats['retention'] = self._calculate_retention()
        
        return stats
    
    def _calculate_user_activity(self) -> Dict:
        """计算用户活跃度"""
        activity = {}
        
        latest_date = self.data['event_time'].max()
        
        for period_name, days in self.active_user_days.items():
            cutoff_date = latest_date - timedelta(days=days)
            active_users = self.data[
                self.data['event_time'] >= cutoff_date
            ]['user_id'].nunique()
            activity[f'{period_name}_active_users'] = active_users
        
        return activity
    
    def _calculate_retention(self) -> Dict:
        """计算留存率（简化版）"""
        retention = {}
        
        # 按日期统计用户数
        self.data['date'] = pd.to_datetime(self.data['event_time']).dt.date
        daily_users = self.data.groupby('date')['user_id'].nunique()
        
        if len(daily_users) >= 2:
            # 次日留存
            day1_users = set(self.data[self.data['date'] == daily_users.index[0]]['user_id'])
            day2_users = set(self.data[self.data['date'] == daily_users.index[1]]['user_id'])
            retention['next_day'] = len(day1_users & day2_users) / len(day1_users) if day1_users else 0
        
        return retention
    
    # ==================== 4.3.2 事件行为统计 ====================
    
    def analyze_event_behavior(self) -> Dict:
        """
        事件行为统计分析
        
        Returns:
            dict: 事件行为统计结果
        """
        logger.info("分析事件行为统计...")
        
        stats = {}
        
        # 各事件类型发生频次
        if 'event_type' in self.data.columns:
            stats['event_type_counts'] = self.data['event_type'].value_counts().to_dict()
            stats['event_type_distribution'] = (
                self.data['event_type'].value_counts(normalize=True) * 100
            ).round(2).to_dict()
        
        # 热门页面/功能排名
        if 'event_name' in self.data.columns:
            stats['top_events'] = self.data['event_name'].value_counts().head(10).to_dict()
        
        if 'event_source' in self.data.columns:
            stats['top_pages'] = self.data['event_source'].value_counts().head(10).to_dict()
        
        # 平均停留时长
        if 'duration' in self.data.columns:
            stats['avg_duration'] = self.data['duration'].mean()
            stats['duration_by_event'] = self.data.groupby('event_type')['duration'].mean().to_dict() if 'event_type' in self.data.columns else {}
        
        return stats
    
    def analyze_conversion_funnel(self) -> Dict:
        """
        转化漏斗分析
        
        Returns:
            dict: 漏斗分析结果
        """
        logger.info("分析转化漏斗...")
        
        if 'event_type' not in self.data.columns:
            return {}
        
        funnel_data = []
        
        # 标准化事件类型名称
        event_types = self.data['event_type'].unique()
        
        for stage in self.funnel_stages:
            # 查找匹配的事件类型
            matching_events = [e for e in event_types if stage in str(e)]
            if matching_events:
                count = self.data[self.data['event_type'].isin(matching_events)]['user_id'].nunique()
            else:
                count = 0
            
            funnel_data.append({
                'stage': stage,
                'count': count
            })
        
        # 计算转化率
        for i in range(len(funnel_data)):
            if i == 0:
                funnel_data[i]['conversion_rate'] = 100.0
            else:
                prev_count = funnel_data[i-1]['count']
                curr_count = funnel_data[i]['count']
                funnel_data[i]['conversion_rate'] = (
                    curr_count / prev_count * 100 if prev_count > 0 else 0
                )
            
            # 总体转化率
            if funnel_data[0]['count'] > 0:
                funnel_data[i]['overall_conversion'] = (
                    funnel_data[i]['count'] / funnel_data[0]['count'] * 100
                )
            else:
                funnel_data[i]['overall_conversion'] = 0
        
        return {
            'funnel_stages': funnel_data,
            'total_users': funnel_data[0]['count'] if funnel_data else 0
        }
    
    # ==================== 4.3.3 时间维度分析 ====================
    
    def analyze_time_dimension(self) -> Dict:
        """
        时间维度分析
        
        Returns:
            dict: 时间维度分析结果
        """
        logger.info("分析时间维度...")
        
        if 'event_time' not in self.data.columns:
            return {}
        
        stats = {}
        
        # 确保event_time是datetime类型
        self.data['event_time'] = pd.to_datetime(self.data['event_time'])
        
        # 添加时间维度列
        self.data['hour'] = self.data['event_time'].dt.hour
        self.data['date'] = self.data['event_time'].dt.date
        self.data['weekday'] = self.data['event_time'].dt.day_name()
        self.data['month'] = self.data['event_time'].dt.month
        
        # 按小时统计
        stats['hourly_distribution'] = self.data.groupby('hour').size().to_dict()
        
        # 按天统计
        stats['daily_trend'] = self.data.groupby('date').size().to_dict()
        
        # 按星期统计
        stats['weekday_distribution'] = self.data.groupby('weekday').size().to_dict()
        
        # 按月份统计
        stats['monthly_trend'] = self.data.groupby('month').size().to_dict()
        
        # 高峰时段分析
        peak_hours = self.data.groupby('hour').size().nlargest(3)
        stats['peak_hours'] = peak_hours.to_dict()
        
        # 时间段分布
        def get_time_period(hour):
            for period, (start, end) in self.time_periods.items():
                if start <= hour < end:
                    return period
            return '其他'
        
        self.data['time_period'] = self.data['hour'].apply(get_time_period)
        stats['time_period_distribution'] = self.data.groupby('time_period').size().to_dict()
        
        return stats
    
    # ==================== 4.3.4 用户属性分析 ====================
    
    def analyze_user_attributes(self) -> Dict:
        """
        用户属性分析
        
        Returns:
            dict: 用户属性分析结果
        """
        logger.info("分析用户属性...")
        
        stats = {}
        
        # 用户类型行为差异
        if 'user_type' in self.data.columns:
            stats['user_type_stats'] = self._analyze_by_dimension('user_type')
        
        # 地区分布
        if 'region' in self.data.columns:
            stats['region_distribution'] = self.data['region'].value_counts().to_dict()
            stats['region_activity'] = self.data.groupby('region')['user_id'].nunique().to_dict()
        
        # 设备类型分布
        if 'device_type' in self.data.columns:
            stats['device_distribution'] = self.data['device_type'].value_counts().to_dict()
            stats['device_percentage'] = (
                self.data['device_type'].value_counts(normalize=True) * 100
            ).round(2).to_dict()
        
        # 操作系统分布
        if 'os_type' in self.data.columns:
            stats['os_distribution'] = self.data['os_type'].value_counts().to_dict()
        
        # 浏览器分布
        if 'browser' in self.data.columns:
            stats['browser_distribution'] = self.data['browser'].value_counts().to_dict()
        
        # 流量来源分布
        if 'traffic_source' in self.data.columns:
            stats['traffic_source_distribution'] = self.data['traffic_source'].value_counts().to_dict()
        
        # 年龄段分布
        if 'age_group' in self.data.columns:
            stats['age_group_distribution'] = self.data['age_group'].value_counts().to_dict()
        
        # 性别分布
        if 'gender' in self.data.columns:
            stats['gender_distribution'] = self.data['gender'].value_counts().to_dict()
        
        return stats
    
    def _analyze_by_dimension(self, dimension_col: str) -> Dict:
        """按维度分析用户行为"""
        result = {}
        
        # 各维度用户数
        result['user_count'] = self.data.groupby(dimension_col)['user_id'].nunique().to_dict()
        
        # 各维度事件数
        result['event_count'] = self.data.groupby(dimension_col).size().to_dict()
        
        # 各维度平均停留时长
        if 'duration' in self.data.columns:
            result['avg_duration'] = self.data.groupby(dimension_col)['duration'].mean().to_dict()
        
        return result
    
    # ==================== 4.3.5 业务转化分析 ====================
    
    def analyze_business_conversion(self) -> Dict:
        """
        业务转化分析
        
        Returns:
            dict: 业务转化分析结果
        """
        logger.info("分析业务转化...")
        
        stats = {}
        
        # 付费转化率
        if 'event_type' in self.data.columns and 'user_id' in self.data.columns:
            purchase_mask = self.data['event_type'].str.contains('购买|purchase', case=False, na=False)
            total_users = self.data['user_id'].nunique()
            purchase_users = self.data[purchase_mask]['user_id'].nunique()
            stats['purchase_conversion_rate'] = (
                purchase_users / total_users * 100 if total_users > 0 else 0
            )
            stats['purchase_users'] = purchase_users
        
        # 客单价分析
        if 'order_amount' in self.data.columns:
            purchase_data = self.data[self.data['order_amount'].notna()]
            stats['avg_order_amount'] = purchase_data['order_amount'].mean()
            stats['median_order_amount'] = purchase_data['order_amount'].median()
            stats['total_revenue'] = purchase_data['order_amount'].sum()
            
            # 客单价分布
            stats['amount_distribution'] = {
                '0-100': len(purchase_data[purchase_data['order_amount'] <= 100]),
                '100-500': len(purchase_data[(purchase_data['order_amount'] > 100) & 
                                            (purchase_data['order_amount'] <= 500)]),
                '500-1000': len(purchase_data[(purchase_data['order_amount'] > 500) & 
                                             (purchase_data['order_amount'] <= 1000)]),
                '1000+': len(purchase_data[purchase_data['order_amount'] > 1000])
            }
        
        # 类目偏好分析
        if 'category' in self.data.columns:
            stats['category_distribution'] = self.data['category'].value_counts().to_dict()
            
            # 各类目销售额
            if 'order_amount' in self.data.columns:
                stats['category_revenue'] = self.data.groupby('category')['order_amount'].sum().to_dict()
        
        return stats
    
    def get_summary_stats(self) -> pd.DataFrame:
        """
        获取汇总统计信息
        
        Returns:
            pd.DataFrame: 汇总统计
        """
        summary = {
            '指标': [],
            '数值': []
        }
        
        # 基础统计
        summary['指标'].append('总记录数')
        summary['数值'].append(len(self.data))
        
        if 'user_id' in self.data.columns:
            summary['指标'].append('总用户数')
            summary['数值'].append(self.data['user_id'].nunique())
        
        if 'event_type' in self.data.columns:
            summary['指标'].append('事件类型数')
            summary['数值'].append(self.data['event_type'].nunique())
        
        if 'duration' in self.data.columns:
            summary['指标'].append('平均停留时长')
            summary['数值'].append(f"{self.data['duration'].mean():.2f}秒")
        
        if 'order_amount' in self.data.columns:
            summary['指标'].append('总销售额')
            summary['数值'].append(f"{self.data['order_amount'].sum():.2f}")
        
        return pd.DataFrame(summary)


def analyze_data(data: pd.DataFrame) -> Dict:
    """
    便捷函数：分析数据
    
    Args:
        data: 清洗后的数据
        
    Returns:
        dict: 分析结果
    """
    analyzer = DataAnalyzer(data)
    return analyzer.run_full_analysis()


if __name__ == '__main__':
    # 测试代码
    test_data = pd.DataFrame({
        'user_id': [1, 1, 2, 2, 3, 3, 4, 5] * 3,
        'event_type': ['浏览', '点击', '浏览', '购买', '浏览', '点击', '浏览', '收藏'] * 3,
        'event_name': ['首页', '商品A', '首页', '商品B', '首页', '商品C', '首页', '商品D'] * 3,
        'event_time': pd.date_range('2024-01-01', periods=24, freq='H'),
        'duration': [10, 20, 15, 30, 12, 25, 8, 18] * 3,
        'user_type': ['新用户', '新用户', '老用户', '老用户', '新用户', '新用户', '老用户', '新用户'] * 3,
        'region': ['北京', '上海', '广州', '深圳', '北京', '上海', '广州', '深圳'] * 3,
        'device_type': ['PC', 'Mobile', 'Mobile', 'PC', 'Mobile', 'PC', 'Mobile', 'PC'] * 3,
        'order_amount': [None, None, None, 199, None, None, None, None] * 3
    })
    
    analyzer = DataAnalyzer(test_data)
    results = analyzer.run_full_analysis()
    
    print("\n汇总统计:")
    print(analyzer.get_summary_stats())
    
    print("\n用户基础统计:")
    print(results['user_basic_stats'])
    
    print("\n转化漏斗:")
    print(results['funnel_analysis'])
