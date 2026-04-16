import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class UserBehaviorAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.analysis_results = {}
        
    def analyze_user_basic(self) -> dict:
        logger.info("开始用户基础统计分析...")
        
        results = {}
        
        if 'user_id' in self.df.columns:
            results['total_users'] = self.df['user_id'].nunique()
        
        if 'user_type' in self.df.columns:
            user_type_counts = self.df.groupby('user_id')['user_type'].first().value_counts()
            results['new_users'] = user_type_counts.get('新用户', 0)
            results['old_users'] = user_type_counts.get('老用户', 0)
            
            total = results.get('total_users', 1)
            if total > 0:
                results['new_user_ratio'] = round(results['new_users'] / total * 100, 2)
                results['old_user_ratio'] = round(results['old_users'] / total * 100, 2)
        
        if 'event_time' in self.df.columns:
            self.df['event_date'] = pd.to_datetime(self.df['event_time']).dt.date
            
            daily_active = self.df.groupby('event_date')['user_id'].nunique()
            results['avg_daily_active_users'] = round(daily_active.mean(), 0)
            results['max_daily_active_users'] = int(daily_active.max())
            results['min_daily_active_users'] = int(daily_active.min())
            
            self.df['event_week'] = pd.to_datetime(self.df['event_time']).dt.isocalendar().week
            weekly_active = self.df.groupby('event_week')['user_id'].nunique()
            results['avg_weekly_active_users'] = round(weekly_active.mean(), 0)
            
            self.df['event_month'] = pd.to_datetime(self.df['event_time']).dt.month
            monthly_active = self.df.groupby('event_month')['user_id'].nunique()
            results['avg_monthly_active_users'] = round(monthly_active.mean(), 0)
        
        self.analysis_results['user_basic'] = results
        logger.info(f"用户基础统计完成: 总用户数 {results.get('total_users', 'N/A')}")
        return results
    
    def analyze_user_retention(self) -> dict:
        logger.info("开始用户留存分析...")
        
        results = {}
        
        if 'event_time' not in self.df.columns or 'user_id' not in self.df.columns:
            logger.warning("缺少必要字段，无法进行留存分析")
            return results
        
        self.df['event_date'] = pd.to_datetime(self.df['event_time']).dt.date
        
        user_first_date = self.df.groupby('user_id')['event_date'].min().reset_index()
        user_first_date.columns = ['user_id', 'first_date']
        
        df_merged = self.df.merge(user_first_date, on='user_id')
        df_merged['days_since_first'] = (pd.to_datetime(df_merged['event_date']) - 
                                         pd.to_datetime(df_merged['first_date'])).dt.days
        
        retention_data = df_merged.groupby(['first_date', 'days_since_first'])['user_id'].nunique().reset_index()
        retention_data.columns = ['first_date', 'days', 'user_count']
        
        first_day_users = retention_data[retention_data['days'] == 0][['first_date', 'user_count']]
        first_day_users.columns = ['first_date', 'first_day_count']
        
        retention_data = retention_data.merge(first_day_users, on='first_date')
        retention_data['retention_rate'] = (retention_data['user_count'] / 
                                            retention_data['first_day_count'] * 100)
        
        day1_retention = retention_data[retention_data['days'] == 1]['retention_rate'].mean()
        day7_retention = retention_data[retention_data['days'] == 7]['retention_rate'].mean()
        day30_retention = retention_data[retention_data['days'] == 30]['retention_rate'].mean()
        
        results['day1_retention'] = round(day1_retention, 2) if not np.isnan(day1_retention) else 0
        results['day7_retention'] = round(day7_retention, 2) if not np.isnan(day7_retention) else 0
        results['day30_retention'] = round(day30_retention, 2) if not np.isnan(day30_retention) else 0
        results['retention_data'] = retention_data
        
        self.analysis_results['user_retention'] = results
        logger.info(f"用户留存分析完成: 次日留存率 {results['day1_retention']}%")
        return results
    
    def analyze_event_behavior(self) -> dict:
        logger.info("开始事件行为统计分析...")
        
        results = {}
        
        if 'event_type' in self.df.columns:
            event_counts = self.df['event_type'].value_counts()
            results['event_counts'] = event_counts.to_dict()
            results['total_events'] = len(self.df)
            results['avg_events_per_user'] = round(len(self.df) / self.df['user_id'].nunique(), 2) if 'user_id' in self.df.columns else 0
        
        if 'event_source' in self.df.columns:
            page_counts = self.df['event_source'].value_counts().head(10)
            results['top_pages'] = page_counts.to_dict()
        
        if 'event_name' in self.df.columns:
            event_name_counts = self.df['event_name'].value_counts().head(10)
            results['top_events'] = event_name_counts.to_dict()
        
        self.analysis_results['event_behavior'] = results
        logger.info("事件行为统计分析完成")
        return results
    
    def analyze_funnel(self, funnel_stages: Optional[List[str]] = None) -> dict:
        logger.info("开始转化漏斗分析...")
        
        if funnel_stages is None:
            funnel_stages = ['浏览', '点击', '收藏', '购买']
        
        results = {
            'stages': funnel_stages,
            'stage_counts': [],
            'conversion_rates': [],
            'drop_off_rates': []
        }
        
        if 'event_type' not in self.df.columns or 'user_id' not in self.df.columns:
            logger.warning("缺少必要字段，无法进行漏斗分析")
            return results
        
        stage_users = []
        for stage in funnel_stages:
            users = set(self.df[self.df['event_type'] == stage]['user_id'].unique())
            stage_users.append(users)
        
        prev_users = None
        for i, users in enumerate(stage_users):
            results['stage_counts'].append(len(users))
            
            if i == 0:
                results['conversion_rates'].append(100.0)
                results['drop_off_rates'].append(0.0)
            else:
                if prev_users:
                    conversion = len(users & prev_users) / len(prev_users) * 100 if len(prev_users) > 0 else 0
                    drop_off = 100 - conversion
                    results['conversion_rates'].append(round(conversion, 2))
                    results['drop_off_rates'].append(round(drop_off, 2))
                else:
                    results['conversion_rates'].append(0.0)
                    results['drop_off_rates'].append(100.0)
            
            prev_users = users
        
        overall_conversion = results['stage_counts'][-1] / results['stage_counts'][0] * 100 if results['stage_counts'][0] > 0 else 0
        results['overall_conversion_rate'] = round(overall_conversion, 2)
        
        self.analysis_results['funnel'] = results
        logger.info(f"转化漏斗分析完成: 整体转化率 {results['overall_conversion_rate']}%")
        return results
    
    def analyze_time_dimension(self, time_granularity: str = 'daily') -> dict:
        logger.info(f"开始时间维度分析 (粒度: {time_granularity})...")
        
        results = {}
        
        if 'event_time' not in self.df.columns:
            logger.warning("缺少event_time字段，无法进行时间维度分析")
            return results
        
        self.df['event_datetime'] = pd.to_datetime(self.df['event_time'])
        
        if time_granularity == 'hourly':
            self.df['time_group'] = self.df['event_datetime'].dt.hour
            results['time_label'] = '小时'
        elif time_granularity == 'weekly':
            self.df['time_group'] = self.df['event_datetime'].dt.isocalendar().week
            results['time_label'] = '周'
        elif time_granularity == 'monthly':
            self.df['time_group'] = self.df['event_datetime'].dt.month
            results['time_label'] = '月'
        else:
            self.df['time_group'] = self.df['event_datetime'].dt.date
            results['time_label'] = '日'
        
        event_trend = self.df.groupby('time_group').size()
        results['event_trend'] = event_trend.to_dict()
        
        if 'user_id' in self.df.columns:
            user_trend = self.df.groupby('time_group')['user_id'].nunique()
            results['user_trend'] = user_trend.to_dict()
        
        self.df['hour'] = self.df['event_datetime'].dt.hour
        hourly_distribution = self.df.groupby('hour').size()
        results['hourly_distribution'] = hourly_distribution.to_dict()
        
        peak_hour = hourly_distribution.idxmax()
        results['peak_hour'] = int(peak_hour)
        results['peak_hour_events'] = int(hourly_distribution.max())
        
        self.analysis_results[f'time_{time_granularity}'] = results
        logger.info(f"时间维度分析完成: 访问高峰时段 {results['peak_hour']}点")
        return results
    
    def analyze_user_attributes(self) -> dict:
        logger.info("开始用户属性分析...")
        
        results = {}
        
        if 'user_type' in self.df.columns:
            user_type_behavior = self.df.groupby(['user_type', 'event_type']).size().unstack(fill_value=0)
            results['user_type_behavior'] = user_type_behavior.to_dict()
            
            user_type_counts = self.df.groupby('user_id')['user_type'].first().value_counts()
            results['user_type_distribution'] = user_type_counts.to_dict()
        
        if 'region' in self.df.columns:
            region_users = self.df.groupby('region')['user_id'].nunique().sort_values(ascending=False)
            results['region_distribution'] = region_users.to_dict()
            
            region_activity = self.df.groupby('region').size().sort_values(ascending=False)
            results['region_activity'] = region_activity.to_dict()
        
        if 'device_type' in self.df.columns:
            device_users = self.df.groupby('user_id')['device_type'].first().value_counts()
            results['device_distribution'] = device_users.to_dict()
        
        if 'age_group' in self.df.columns:
            age_distribution = self.df.groupby('user_id')['age_group'].first().value_counts()
            results['age_distribution'] = age_distribution.to_dict()
        
        if 'gender' in self.df.columns:
            gender_distribution = self.df.groupby('user_id')['gender'].first().value_counts()
            results['gender_distribution'] = gender_distribution.to_dict()
        
        self.analysis_results['user_attributes'] = results
        logger.info("用户属性分析完成")
        return results
    
    def analyze_business_conversion(self) -> dict:
        logger.info("开始业务转化分析...")
        
        results = {}
        
        if 'user_id' not in self.df.columns:
            logger.warning("缺少user_id字段，无法进行业务转化分析")
            return results
        
        if 'order_amount' in self.df.columns:
            purchase_data = self.df[self.df['order_amount'] > 0]
            
            total_users = self.df['user_id'].nunique()
            purchase_users = purchase_data['user_id'].nunique()
            results['purchase_conversion_rate'] = round(purchase_users / total_users * 100, 2) if total_users > 0 else 0
            
            results['total_revenue'] = float(purchase_data['order_amount'].sum())
            results['avg_order_amount'] = float(purchase_data['order_amount'].mean())
            results['median_order_amount'] = float(purchase_data['order_amount'].median())
            
            order_amount_distribution = purchase_data['order_amount'].describe()
            results['order_amount_stats'] = order_amount_distribution.to_dict()
        
        if 'category' in self.df.columns:
            category_preference = self.df.groupby('category')['user_id'].nunique().sort_values(ascending=False)
            results['category_preference'] = category_preference.head(10).to_dict()
            
            if 'order_amount' in self.df.columns:
                category_revenue = self.df.groupby('category')['order_amount'].sum().sort_values(ascending=False)
                results['category_revenue'] = category_revenue.head(10).to_dict()
        
        if 'product_id' in self.df.columns:
            product_popularity = self.df.groupby('product_id').size().sort_values(ascending=False)
            results['top_products'] = product_popularity.head(10).to_dict()
        
        self.analysis_results['business_conversion'] = results
        logger.info(f"业务转化分析完成: 付费转化率 {results.get('purchase_conversion_rate', 'N/A')}%")
        return results
    
    def analyze_user_path(self, top_n: int = 10) -> dict:
        logger.info("开始用户路径分析...")
        
        results = {}
        
        if 'user_id' not in self.df.columns or 'event_source' not in self.df.columns:
            logger.warning("缺少必要字段，无法进行用户路径分析")
            return results
        
        if 'event_time' in self.df.columns:
            df_sorted = self.df.sort_values(['user_id', 'event_time'])
        else:
            df_sorted = self.df.sort_values(['user_id'])
        
        user_paths = df_sorted.groupby('user_id')['event_source'].apply(list).reset_index()
        user_paths['path'] = user_paths['event_source'].apply(lambda x: ' → '.join(x[:5]))
        
        path_counts = user_paths['path'].value_counts().head(top_n)
        results['top_paths'] = path_counts.to_dict()
        
        avg_path_length = user_paths['event_source'].apply(len).mean()
        results['avg_path_length'] = round(avg_path_length, 2)
        
        self.analysis_results['user_path'] = results
        logger.info(f"用户路径分析完成: 平均路径长度 {results['avg_path_length']}")
        return results
    
    def analyze_active_hours(self) -> dict:
        logger.info("开始用户活跃时段分析...")
        
        results = {}
        
        if 'event_time' not in self.df.columns:
            logger.warning("缺少event_time字段，无法进行活跃时段分析")
            return results
        
        self.df['event_datetime'] = pd.to_datetime(self.df['event_time'])
        self.df['hour'] = self.df['event_datetime'].dt.hour
        self.df['day_of_week'] = self.df['event_datetime'].dt.dayofweek
        
        heatmap_data = self.df.groupby(['day_of_week', 'hour']).size().unstack(fill_value=0)
        results['heatmap_data'] = heatmap_data.values.tolist()
        results['hours'] = list(range(24))
        results['days'] = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        
        self.analysis_results['active_hours'] = results
        logger.info("用户活跃时段分析完成")
        return results
    
    def get_all_results(self) -> dict:
        return self.analysis_results
    
    def generate_summary(self) -> dict:
        summary = {
            'data_overview': {
                'total_records': len(self.df),
                'total_users': self.df['user_id'].nunique() if 'user_id' in self.df.columns else 0,
                'date_range': None
            }
        }
        
        if 'event_time' in self.df.columns:
            dates = pd.to_datetime(self.df['event_time'])
            summary['data_overview']['date_range'] = {
                'start': dates.min().strftime('%Y-%m-%d'),
                'end': dates.max().strftime('%Y-%m-%d')
            }
        
        summary.update(self.analysis_results)
        
        return summary
