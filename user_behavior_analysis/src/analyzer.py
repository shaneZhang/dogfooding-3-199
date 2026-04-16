import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Analyzer:
    def __init__(self, config):
        self.config = config
        self.data = None
        self.results = {}
        
    def analyze(self, data: pd.DataFrame) -> Dict:
        logger.info("Starting comprehensive data analysis...")
        self.data = data.copy()
        
        self._user_base_stats()
        self._event_behavior_stats()
        self._time_dimension_analysis()
        self._user_attribute_analysis()
        self._business_conversion_analysis()
        
        logger.info("Analysis completed successfully")
        return self.results
    
    def _user_base_stats(self) -> None:
        logger.info("Calculating user base statistics...")
        stats = {}
        
        if 'user_id' in self.data.columns:
            stats['total_users'] = self.data['user_id'].nunique()
            
            if 'user_type' in self.data.columns:
                user_type_counts = self.data.drop_duplicates('user_id')['user_type'].value_counts()
                stats['new_users'] = user_type_counts.get('新用户', 0)
                stats['old_users'] = user_type_counts.get('老用户', 0)
                stats['user_growth_rate'] = (stats['new_users'] / max(stats['total_users'], 1)) * 100
            
            if 'event_time' in self.data.columns:
                daily_active = self.data.set_index('event_time').resample('D')['user_id'].nunique()
                weekly_active = self.data.set_index('event_time').resample('W')['user_id'].nunique()
                monthly_active = self.data.set_index('event_time').resample('ME')['user_id'].nunique()
                
                stats['avg_daily_active'] = daily_active.mean()
                stats['avg_weekly_active'] = weekly_active.mean()
                stats['avg_monthly_active'] = monthly_active.mean()
                stats['daily_active_distribution'] = daily_active.to_dict()
        
        self.results['user_base_stats'] = stats
        logger.info(f"Total users: {stats.get('total_users', 0)}")
    
    def _event_behavior_stats(self) -> None:
        logger.info("Analyzing event behavior...")
        stats = {}
        
        if 'event_type' in self.data.columns:
            event_counts = self.data['event_type'].value_counts()
            stats['event_distribution'] = event_counts.to_dict()
            
            funnel_stages = ['浏览', '点击', '收藏', '分享', '购买']
            funnel_data = {}
            for stage in funnel_stages:
                stage_users = set(self.data[self.data['event_type'] == stage]['user_id'].unique())
                funnel_data[stage] = len(stage_users)
            
            stats['conversion_funnel'] = funnel_data
            
            if funnel_data.get('浏览', 0) > 0:
                stats['click_rate'] = (funnel_data.get('点击', 0) / funnel_data['浏览']) * 100
                stats['purchase_rate'] = (funnel_data.get('购买', 0) / funnel_data['浏览']) * 100
            
        if 'event_source' in self.data.columns:
            stats['top_pages'] = self.data['event_source'].value_counts().head(10).to_dict()
            
        self.results['event_behavior_stats'] = stats
        logger.info(f"Analyzed {len(stats.get('event_distribution', {}))} event types")
    
    def _time_dimension_analysis(self) -> None:
        logger.info("Performing time dimension analysis...")
        stats = {}
        
        if 'event_time' in self.data.columns:
            df_time = self.data.set_index('event_time')
            
            stats['hourly_trend'] = df_time.resample('h').size().to_dict()
            stats['daily_trend'] = df_time.resample('D').size().to_dict()
            stats['weekly_trend'] = df_time.resample('W').size().to_dict()
            stats['monthly_trend'] = df_time.resample('ME').size().to_dict()
            
            self.data['hour'] = self.data['event_time'].dt.hour
            stats['peak_hours'] = self.data['hour'].value_counts().sort_index().to_dict()
            
            peak_hour = max(stats['peak_hours'].items(), key=lambda x: x[1])[0]
            stats['peak_hour'] = peak_hour
            
            self.data['day_of_week'] = self.data['event_time'].dt.dayofweek
            stats['active_days'] = self.data['day_of_week'].value_counts().sort_index().to_dict()
        
        self.results['time_analysis'] = stats
        logger.info(f"Peak activity hour: {stats.get('peak_hour', 'N/A')}")
    
    def _user_attribute_analysis(self) -> None:
        logger.info("Analyzing user attributes...")
        stats = {}
        
        if 'user_type' in self.data.columns and 'event_type' in self.data.columns:
            stats['user_type_behavior'] = pd.crosstab(
                self.data['user_type'], 
                self.data['event_type']
            ).to_dict()
        
        if 'region' in self.data.columns:
            stats['region_distribution'] = self.data.drop_duplicates('user_id')['region'].value_counts().to_dict()
            stats['region_activity'] = self.data.groupby('region').size().to_dict()
        
        if 'device_type' in self.data.columns:
            stats['device_distribution'] = self.data.drop_duplicates('user_id')['device_type'].value_counts().to_dict()
        
        if 'age_group' in self.data.columns:
            stats['age_distribution'] = self.data.drop_duplicates('user_id')['age_group'].value_counts().to_dict()
            
        if 'gender' in self.data.columns:
            stats['gender_distribution'] = self.data.drop_duplicates('user_id')['gender'].value_counts().to_dict()
        
        self.results['user_attribute_analysis'] = stats
        logger.info("User attribute analysis completed")
    
    def _business_conversion_analysis(self) -> None:
        logger.info("Analyzing business conversions...")
        stats = {}
        
        if 'event_type' in self.data.columns and 'user_id' in self.data.columns:
            purchase_users = set(self.data[self.data['event_type'] == '购买']['user_id'].unique())
            all_users = set(self.data['user_id'].unique())
            stats['payment_conversion_rate'] = (len(purchase_users) / len(all_users)) * 100 if all_users else 0
        
        if 'order_amount' in self.data.columns:
            valid_orders = self.data[self.data['order_amount'] > 0]
            if not valid_orders.empty:
                stats['avg_order_value'] = valid_orders['order_amount'].mean()
                stats['median_order_value'] = valid_orders['order_amount'].median()
                stats['total_revenue'] = valid_orders['order_amount'].sum()
                
                stats['order_value_distribution'] = {
                    '0-50': len(valid_orders[valid_orders['order_amount'] <= 50]),
                    '50-100': len(valid_orders[(valid_orders['order_amount'] > 50) & (valid_orders['order_amount'] <= 100)]),
                    '100-200': len(valid_orders[(valid_orders['order_amount'] > 100) & (valid_orders['order_amount'] <= 200)]),
                    '200+': len(valid_orders[valid_orders['order_amount'] > 200])
                }
        
        if 'category' in self.data.columns:
            stats['category_preference'] = self.data['category'].value_counts().to_dict()
            
        if 'traffic_source' in self.data.columns:
            stats['channel_performance'] = self.data.groupby('traffic_source').agg({
                'user_id': 'nunique',
                'order_amount': 'sum'
            }).to_dict()
        
        self.results['business_analysis'] = stats
        logger.info(f"Payment conversion rate: {stats.get('payment_conversion_rate', 0):.2f}%")
    
    def get_results(self) -> Dict:
        return self.results
    
    def export_results(self, output_path: Optional[str] = None) -> None:
        if output_path is None:
            output_path = self.config.OUTPUT_DIR
            
        import os
        os.makedirs(output_path, exist_ok=True)
        
        with pd.ExcelWriter(os.path.join(output_path, 'analysis_results.xlsx')) as writer:
            for section_name, section_data in self.results.items():
                df = pd.DataFrame.from_dict({
                    (section_name, k): v 
                    for k, v in section_data.items()
                }, orient='index').reset_index()
                df.to_excel(writer, sheet_name=section_name[:31], index=False)
                
        logger.info(f"Analysis results exported to {output_path}")
