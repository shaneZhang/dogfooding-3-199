import os
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager

logger = logging.getLogger(__name__)


class DataVisualizer:
    def __init__(self, output_dir: str, figure_size: tuple = (12, 8), 
                 dpi: int = 300, style: str = 'seaborn-v0_8-whitegrid',
                 color_palette: str = 'Set2', font_family: str = 'Arial Unicode MS'):
        self.output_dir = output_dir
        self.figure_size = figure_size
        self.dpi = dpi
        self.style = style
        self.color_palette = color_palette
        self.font_family = font_family
        
        os.makedirs(output_dir, exist_ok=True)
        
        self._setup_style()
        
    def _setup_style(self):
        try:
            plt.style.use(self.style)
        except:
            try:
                plt.style.use('seaborn-v0_8-whitegrid')
            except:
                plt.style.use('ggplot')
        
        sns.set_palette(self.color_palette)
        
        try:
            plt.rcParams['font.sans-serif'] = [self.font_family, 'SimHei', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
        except:
            pass
        
        plt.rcParams['figure.figsize'] = self.figure_size
        plt.rcParams['figure.dpi'] = self.dpi
        
    def _save_figure(self, fig, filename: str) -> str:
        timestamp = datetime.now().strftime('%Y%m%d')
        full_filename = f"{filename}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, full_filename)
        fig.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        logger.info(f"图表已保存: {filepath}")
        return filepath
    
    def plot_trend(self, data: dict, title: str, xlabel: str, ylabel: str, 
                   filename: str, time_label: str = '日') -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        x = list(data.keys())
        y = list(data.values())
        
        ax.plot(x, y, marker='o', linewidth=2, markersize=6)
        ax.fill_between(x, y, alpha=0.3)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        if len(x) > 20:
            step = len(x) // 10
            ax.set_xticks(x[::step])
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._save_figure(fig, filename)
    
    def plot_bar(self, data: dict, title: str, xlabel: str, ylabel: str, 
                 filename: str, horizontal: bool = False, top_n: int = 10) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        sorted_data = dict(sorted(data.items(), key=lambda x: x[1], reverse=True)[:top_n])
        x = list(sorted_data.keys())
        y = list(sorted_data.values())
        
        if horizontal:
            bars = ax.barh(x, y, color=sns.color_palette(self.color_palette, len(x)))
            ax.set_xlabel(ylabel, fontsize=12)
            ax.set_ylabel(xlabel, fontsize=12)
            ax.invert_yaxis()
        else:
            bars = ax.bar(x, y, color=sns.color_palette(self.color_palette, len(x)))
            ax.set_xlabel(xlabel, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)
            plt.xticks(rotation=45, ha='right')
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        
        for bar in bars:
            height = bar.get_height() if not horizontal else bar.get_width()
            if horizontal:
                ax.text(height, bar.get_y() + bar.get_height()/2, f'{int(height)}',
                       ha='left', va='center', fontsize=10)
            else:
                ax.text(bar.get_x() + bar.get_width()/2, height, f'{int(height)}',
                       ha='center', va='bottom', fontsize=10)
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_pie(self, data: dict, title: str, filename: str) -> str:
        fig, ax = plt.subplots(figsize=(10, 10))
        
        labels = list(data.keys())
        sizes = list(data.values())
        
        colors = sns.color_palette(self.color_palette, len(labels))
        
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                          colors=colors, startangle=90,
                                          textprops={'fontsize': 11})
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_histogram(self, data: pd.Series, title: str, xlabel: str, 
                       ylabel: str, filename: str, bins: int = 20) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        ax.hist(data.dropna(), bins=bins, color=sns.color_palette(self.color_palette)[0],
                edgecolor='white', alpha=0.7)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        ax.axvline(data.mean(), color='red', linestyle='--', linewidth=2, label=f'均值: {data.mean():.2f}')
        ax.axvline(data.median(), color='green', linestyle='--', linewidth=2, label=f'中位数: {data.median():.2f}')
        ax.legend()
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_funnel(self, stages: List[str], counts: List[int], 
                    conversion_rates: List[float], filename: str) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        max_count = max(counts)
        colors = sns.color_palette('Blues_r', len(stages))
        
        for i, (stage, count, rate) in enumerate(zip(stages, counts, conversion_rates)):
            width = count / max_count
            left = (1 - width) / 2
            
            bar = ax.barh(i, width, left=left, height=0.8, color=colors[i])
            
            ax.text(0.5, i, f'{stage}\n{count:,}人', ha='center', va='center',
                   fontsize=12, fontweight='bold', color='white' if i < len(stages)-1 else 'black')
            
            if i > 0:
                ax.text(1.02, i, f'转化率: {rate:.1f}%', ha='left', va='center', fontsize=10)
        
        ax.set_xlim(0, 1.2)
        ax.set_ylim(-0.5, len(stages) - 0.5)
        ax.invert_yaxis()
        ax.axis('off')
        ax.set_title('用户转化漏斗图', fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_heatmap(self, data: List[List], xlabels: List[str], ylabels: List[str],
                     title: str, filename: str, xlabel: str = '小时', ylabel: str = '星期') -> str:
        fig, ax = plt.subplots(figsize=(14, 8))
        
        sns.heatmap(data, ax=ax, cmap='YlOrRd', annot=True, fmt='d',
                   xticklabels=xlabels, yticklabels=ylabels,
                   cbar_kws={'label': '活跃度'})
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_scatter(self, x: pd.Series, y: pd.Series, title: str, 
                     xlabel: str, ylabel: str, filename: str,
                     color_by: Optional[pd.Series] = None) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        if color_by is not None:
            categories = color_by.unique()
            colors = sns.color_palette(self.color_palette, len(categories))
            for cat, color in zip(categories, colors):
                mask = color_by == cat
                ax.scatter(x[mask], y[mask], c=[color], label=cat, alpha=0.6, s=50)
            ax.legend()
        else:
            ax.scatter(x, y, alpha=0.6, s=50)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        z = np.polyfit(x.dropna(), y.dropna(), 1)
        p = np.poly1d(z)
        ax.plot(x.sort_values(), p(x.sort_values()), "r--", alpha=0.8, linewidth=2, label='趋势线')
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_stacked_bar(self, data: pd.DataFrame, title: str, 
                         xlabel: str, ylabel: str, filename: str) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        data.plot(kind='bar', stacked=True, ax=ax, 
                 colormap='Set2', edgecolor='white', linewidth=0.5)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        plt.xticks(rotation=45, ha='right')
        ax.legend(title='', bbox_to_anchor=(1.05, 1), loc='upper left')
        
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_multi_line(self, data_dict: Dict[str, dict], title: str, 
                        xlabel: str, ylabel: str, filename: str) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        colors = sns.color_palette(self.color_palette, len(data_dict))
        
        for (label, data), color in zip(data_dict.items(), colors):
            x = list(data.keys())
            y = list(data.values())
            ax.plot(x, y, marker='o', label=label, color=color, linewidth=2, markersize=4)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.legend()
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def plot_box(self, data: pd.DataFrame, x_col: str, y_col: str, 
                 title: str, xlabel: str, ylabel: str, filename: str) -> str:
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        sns.boxplot(data=data, x=x_col, y=y_col, ax=ax, palette=self.color_palette)
        
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return self._save_figure(fig, filename)
    
    def create_dashboard(self, analysis_results: dict) -> List[str]:
        saved_files = []
        
        if 'event_behavior' in analysis_results:
            event_data = analysis_results['event_behavior']
            if 'event_counts' in event_data:
                filepath = self.plot_bar(
                    event_data['event_counts'],
                    title='事件类型分布',
                    xlabel='事件类型',
                    ylabel='发生次数',
                    filename='事件类型分布_柱状图'
                )
                saved_files.append(filepath)
        
        if 'time_daily' in analysis_results:
            time_data = analysis_results['time_daily']
            if 'event_trend' in time_data:
                filepath = self.plot_trend(
                    time_data['event_trend'],
                    title='事件发生量趋势',
                    xlabel='日期',
                    ylabel='事件数量',
                    filename='事件趋势_折线图'
                )
                saved_files.append(filepath)
            
            if 'hourly_distribution' in time_data:
                filepath = self.plot_bar(
                    time_data['hourly_distribution'],
                    title='各时段事件分布',
                    xlabel='小时',
                    ylabel='事件数量',
                    filename='时段分布_柱状图'
                )
                saved_files.append(filepath)
        
        if 'funnel' in analysis_results:
            funnel_data = analysis_results['funnel']
            if 'stages' in funnel_data and 'stage_counts' in funnel_data:
                filepath = self.plot_funnel(
                    funnel_data['stages'],
                    funnel_data['stage_counts'],
                    funnel_data['conversion_rates'],
                    filename='用户转化漏斗'
                )
                saved_files.append(filepath)
        
        if 'user_attributes' in analysis_results:
            attr_data = analysis_results['user_attributes']
            
            if 'device_distribution' in attr_data:
                filepath = self.plot_pie(
                    attr_data['device_distribution'],
                    title='设备类型分布',
                    filename='设备类型分布_饼图'
                )
                saved_files.append(filepath)
            
            if 'region_distribution' in attr_data:
                filepath = self.plot_bar(
                    attr_data['region_distribution'],
                    title='用户地区分布',
                    xlabel='地区',
                    ylabel='用户数',
                    filename='地区分布_柱状图',
                    horizontal=True
                )
                saved_files.append(filepath)
        
        if 'active_hours' in analysis_results:
            active_data = analysis_results['active_hours']
            if 'heatmap_data' in active_data:
                filepath = self.plot_heatmap(
                    active_data['heatmap_data'],
                    active_data['hours'],
                    active_data['days'],
                    title='用户活跃时段热力图',
                    filename='活跃时段_热力图'
                )
                saved_files.append(filepath)
        
        if 'business_conversion' in analysis_results:
            biz_data = analysis_results['business_conversion']
            
            if 'category_preference' in biz_data:
                filepath = self.plot_bar(
                    biz_data['category_preference'],
                    title='商品类目偏好TOP10',
                    xlabel='类目',
                    ylabel='用户数',
                    filename='类目偏好_柱状图'
                )
                saved_files.append(filepath)
        
        logger.info(f"仪表盘生成完成，共 {len(saved_files)} 个图表")
        return saved_files
