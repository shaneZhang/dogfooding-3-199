import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os
import warnings
from datetime import datetime
from typing import Dict, List, Optional

warnings.filterwarnings('ignore', category=UserWarning, module='matplotlib')
logging.getLogger('matplotlib').setLevel(logging.WARNING)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Visualizer:
    def __init__(self, config):
        self.config = config
        self.data = None
        self.analysis_results = None
        self.output_dir = config.OUTPUT_DIR
        self._setup_style()
        
    def _setup_style(self) -> None:
        plt.style.use(self.config.STYLE)
        sns.set_palette(self.config.COLOR_PALETTE)
        
        plt.rcParams['font.sans-serif'] = [
            'PingFang SC',
            'Hiragino Sans GB',
            'STHeiti',
            'Songti SC',
            'Arial Unicode MS',
            'SimHei',
            'DejaVu Sans'
        ]
        plt.rcParams['axes.unicode_minus'] = False
        plt.rcParams['font.size'] = self.config.FONT_SIZE
        
    def visualize(self, data: pd.DataFrame, analysis_results: Dict) -> None:
        logger.info("Starting data visualization...")
        self.data = data
        self.analysis_results = analysis_results
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        self._create_trend_charts()
        self._create_distribution_charts()
        self._create_funnel_chart()
        self._create_heatmaps()
        self._create_scatter_charts()
        self._create_stacked_charts()
        
        logger.info("All visualization charts generated")
    
    def _save_figure(self, name: str) -> None:
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f"{name}_{timestamp}.{self.config.IMAGE_FORMAT}"
        filepath = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(filepath, dpi=self.config.DPI, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved chart: {filename}")
    
    def _create_trend_charts(self) -> None:
        logger.info("Creating trend charts...")
        
        if 'event_time' in self.data.columns:
            df_time = self.data.set_index('event_time')
            
            fig, axes = plt.subplots(3, 1, figsize=self.config.FIGURE_SIZE)
            
            daily = df_time.resample('D').size()
            axes[0].plot(daily.index, daily.values, marker='o', linewidth=2)
            axes[0].set_title('用户访问量日趋势', fontsize=14)
            axes[0].set_ylabel('访问量')
            axes[0].grid(True, alpha=0.3)
            
            weekly = df_time.resample('W').size()
            axes[1].plot(weekly.index, weekly.values, marker='s', linewidth=2, color='orange')
            axes[1].set_title('用户访问量周趋势', fontsize=14)
            axes[1].set_ylabel('访问量')
            axes[1].grid(True, alpha=0.3)
            
            event_daily = df_time.resample('D')['event_type'].count()
            axes[2].plot(event_daily.index, event_daily.values, marker='^', linewidth=2, color='green')
            axes[2].set_title('事件发生量趋势', fontsize=14)
            axes[2].set_ylabel('事件数')
            axes[2].grid(True, alpha=0.3)
            
            self._save_figure('用户访问量趋势_折线图')
            
    def _create_distribution_charts(self) -> None:
        logger.info("Creating distribution charts...")
        
        fig = plt.figure(figsize=(15, 12))
        
        if 'region' in self.data.columns:
            ax1 = plt.subplot(2, 2, 1)
            region_counts = self.data.drop_duplicates('user_id')['region'].value_counts().head(10)
            sns.barplot(x=region_counts.values, y=region_counts.index, ax=ax1)
            ax1.set_title('用户地区分布TOP10', fontsize=14)
            ax1.set_xlabel('用户数')
            
        if 'device_type' in self.data.columns:
            ax2 = plt.subplot(2, 2, 2)
            device_counts = self.data.drop_duplicates('user_id')['device_type'].value_counts()
            ax2.pie(device_counts.values, labels=device_counts.index, autopct='%1.1f%%', startangle=90)
            ax2.set_title('设备类型分布', fontsize=14)
            
        if 'age_group' in self.data.columns:
            ax3 = plt.subplot(2, 2, 3)
            age_counts = self.data.drop_duplicates('user_id')['age_group'].value_counts().sort_index()
            age_df = age_counts.reset_index()
            age_df.columns = ['age_group', 'user_count']
            sns.barplot(x='age_group', y='user_count', data=age_df, ax=ax3, palette='viridis')
            ax3.set_title('用户年龄分布', fontsize=14)
            ax3.set_xlabel('年龄段')
            ax3.set_ylabel('用户数')
            plt.setp(ax3.get_xticklabels(), rotation=45)
            
        if 'event_type' in self.data.columns:
            ax4 = plt.subplot(2, 2, 4)
            event_counts = self.data['event_type'].value_counts()
            sns.barplot(x=event_counts.values, y=event_counts.index, ax=ax4, palette='viridis')
            ax4.set_title('事件类型分布', fontsize=14)
            ax4.set_xlabel('发生次数')
            
        self._save_figure('用户分布_多图')
        
    def _create_funnel_chart(self) -> None:
        logger.info("Creating funnel chart...")
        
        if 'event_behavior_stats' in self.analysis_results:
            funnel_data = self.analysis_results['event_behavior_stats'].get('conversion_funnel', {})
            
            if funnel_data:
                stages = list(funnel_data.keys())
                values = list(funnel_data.values())
                
                fig, ax = plt.subplots(figsize=self.config.FIGURE_SIZE)
                
                colors = sns.color_palette('Blues_r', len(stages))
                
                for i, (stage, value) in enumerate(zip(stages, values)):
                    width = value / max(values) * 0.8
                    rect = plt.Rectangle((0.5 - width/2, i - 0.4), width, 0.8, 
                                        color=colors[i], alpha=0.8)
                    ax.add_patch(rect)
                    
                    conversion = (value / values[0]) * 100 if values[0] > 0 else 0
                    ax.text(0.5, i, f'{stage}\n{value}人\n({conversion:.1f}%)', 
                           ha='center', va='center', fontsize=12, fontweight='bold')
                
                ax.set_xlim(0, 1)
                ax.set_ylim(-0.5, len(stages) - 0.5)
                ax.set_yticks(range(len(stages)))
                ax.set_yticklabels([])
                ax.set_xticks([])
                ax.set_title('用户转化漏斗分析', fontsize=16, pad=20)
                
                self._save_figure('用户转化_漏斗图')
    
    def _create_heatmaps(self) -> None:
        logger.info("Creating heatmaps...")
        
        if 'event_time' in self.data.columns:
            self.data['hour'] = self.data['event_time'].dt.hour
            self.data['dayofweek'] = self.data['event_time'].dt.dayofweek
            
            heatmap_data = self.data.groupby(['dayofweek', 'hour']).size().unstack(fill_value=0)
            
            day_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
            heatmap_data.index = [day_names[i] for i in heatmap_data.index]
            
            fig, ax = plt.subplots(figsize=(14, 8))
            sns.heatmap(heatmap_data, cmap='YlOrRd', annot=True, fmt='d', 
                       cbar_kws={'label': '用户活跃度'}, ax=ax)
            ax.set_title('用户活跃时段热力图', fontsize=16)
            ax.set_xlabel('小时')
            ax.set_ylabel('星期')
            
            self._save_figure('用户活跃时段_热力图')
    
    def _create_scatter_charts(self) -> None:
        logger.info("Creating scatter charts...")
        
        if 'duration' in self.data.columns and 'user_id' in self.data.columns:
            user_metrics = self.data.groupby('user_id').agg({
                'duration': 'mean',
                'order_amount': 'sum',
                'event_type': 'count'
            }).reset_index()
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
            
            purchase_users = user_metrics[user_metrics['order_amount'] > 0]
            if not purchase_users.empty:
                ax1.scatter(purchase_users['duration'], purchase_users['order_amount'], 
                           alpha=0.6, s=50, c='blue', edgecolors='white')
                ax1.set_title('停留时长与购买金额关系', fontsize=14)
                ax1.set_xlabel('平均停留时长(秒)')
                ax1.set_ylabel('总购买金额')
                ax1.grid(True, alpha=0.3)
            
            ax2.scatter(user_metrics['event_type'], user_metrics['order_amount'],
                       alpha=0.6, s=50, c='green', edgecolors='white')
            ax2.set_title('用户互动量与价值分布', fontsize=14)
            ax2.set_xlabel('互动事件数')
            ax2.set_ylabel('总购买金额')
            ax2.grid(True, alpha=0.3)
            
            self._save_figure('用户价值_散点图')
    
    def _create_stacked_charts(self) -> None:
        logger.info("Creating stacked charts...")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        if 'user_type' in self.data.columns and 'event_type' in self.data.columns:
            cross_tab = pd.crosstab(self.data['user_type'], self.data['event_type'])
            cross_tab.plot(kind='bar', stacked=True, ax=ax1, colormap='viridis')
            ax1.set_title('不同用户类型的行为对比', fontsize=14)
            ax1.set_xlabel('用户类型')
            ax1.set_ylabel('事件数')
            ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.setp(ax1.get_xticklabels(), rotation=45)
        
        if 'traffic_source' in self.data.columns and 'event_type' in self.data.columns:
            channel_cross = pd.crosstab(self.data['traffic_source'], self.data['event_type'])
            channel_cross.plot(kind='bar', stacked=True, ax=ax2, colormap='Set2')
            ax2.set_title('各流量渠道效果对比', fontsize=14)
            ax2.set_xlabel('流量来源')
            ax2.set_ylabel('事件数')
            ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.setp(ax2.get_xticklabels(), rotation=45)
        
        self._save_figure('多维度对比_堆叠图')
