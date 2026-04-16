"""
数据可视化模块 - 负责生成各种数据可视化图表
"""
import os
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
from matplotlib.font_manager import FontProperties
import seaborn as sns
import warnings

from config.config import VISUALIZATION_CONFIG, OUTPUT_CONFIG, LOGGING_CONFIG

logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG['LEVEL']),
    format=LOGGING_CONFIG['FORMAT']
)
logger = logging.getLogger(__name__)

# 设置中文字体
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
font_path = os.path.join(base_dir, 'data', 'NotoSansCJKsc-Regular.otf')

# 全局字体属性
_chinese_font = None
if os.path.exists(font_path):
    try:
        matplotlib.font_manager.fontManager.addfont(font_path)
        _chinese_font = FontProperties(fname=font_path)
        font_name = _chinese_font.get_name()
        
        # 设置matplotlib全局参数
        plt.rcParams['font.family'] = 'sans-serif'
        plt.rcParams['font.sans-serif'] = [font_name]
        plt.rcParams['axes.unicode_minus'] = False
        
        logger.info(f"成功加载中文字体: {font_name}")
    except Exception as e:
        logger.warning(f"加载字体失败: {e}")
else:
    logger.warning(f"字体文件不存在: {font_path}")

warnings.filterwarnings('ignore', category=UserWarning, module='matplotlib')


class DataVisualizer:
    """
    数据可视化器类 - 提供多种图表生成功能
    """
    
    def __init__(self, data: pd.DataFrame, output_dir: Optional[str] = None):
        """
        初始化数据可视化器
        
        Args:
            data: 数据DataFrame
            output_dir: 输出目录，默认为配置中的目录
        """
        self.data = data.copy()
        self.output_dir = output_dir or OUTPUT_CONFIG['OUTPUT_DIR']
        self.image_format = OUTPUT_CONFIG['IMAGE_FORMAT']
        
        # 配置参数
        self.figure_size = VISUALIZATION_CONFIG['FIGURE_SIZE']
        self.dpi = VISUALIZATION_CONFIG['DPI']
        self.style = VISUALIZATION_CONFIG['STYLE']
        self.color_palette = VISUALIZATION_CONFIG['COLOR_PALETTE']
        self.font_size = VISUALIZATION_CONFIG['FONT_SIZE']
        self.colors = VISUALIZATION_CONFIG['COLORS']
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 设置样式
        try:
            plt.style.use(self.style)
        except:
            plt.style.use('default')
        
        self.generated_files = []
        
    def _save_figure(self, filename: str):
        """保存图表"""
        filepath = os.path.join(self.output_dir, f"{filename}.{self.image_format}")
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close()
        self.generated_files.append(filepath)
        logger.info(f"图表已保存: {filepath}")
        return filepath
    
    def _set_labels(self, ax, title: str, xlabel: str = '', ylabel: str = ''):
        """设置标题和标签，使用中文字体"""
        if _chinese_font:
            ax.set_title(title, fontsize=self.font_size['title'], fontweight='bold', fontproperties=_chinese_font)
            if xlabel:
                ax.set_xlabel(xlabel, fontsize=self.font_size['label'], fontproperties=_chinese_font)
            if ylabel:
                ax.set_ylabel(ylabel, fontsize=self.font_size['label'], fontproperties=_chinese_font)
            
            # 设置刻度标签字体
            for label in ax.get_xticklabels():
                label.set_fontproperties(_chinese_font)
            for label in ax.get_yticklabels():
                label.set_fontproperties(_chinese_font)
        else:
            ax.set_title(title, fontsize=self.font_size['title'], fontweight='bold')
            if xlabel:
                ax.set_xlabel(xlabel, fontsize=self.font_size['label'])
            if ylabel:
                ax.set_ylabel(ylabel, fontsize=self.font_size['label'])
    
    # ==================== 4.4.1 趋势图 ====================
    
    def plot_trend_line(self, x_data: pd.Series, y_data: pd.Series, 
                       title: str, xlabel: str, ylabel: str,
                       filename: Optional[str] = None) -> str:
        """绘制趋势折线图"""
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        ax.plot(x_data, y_data, marker='o', linewidth=2, markersize=6, color=self.colors[0])
        self._set_labels(ax, title, xlabel, ylabel)
        ax.grid(True, alpha=0.3)
        
        # 旋转x轴标签
        if _chinese_font:
            ax.set_xticklabels(x_data, rotation=45, ha='right', fontproperties=_chinese_font)
        else:
            plt.xticks(rotation=45, ha='right')
        
        if filename is None:
            filename = f"趋势图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_user_visit_trend(self, date_col: str = 'event_time', 
                             freq: str = 'D') -> str:
        """绘制用户访问量趋势图"""
        if date_col not in self.data.columns:
            logger.warning(f"列 {date_col} 不存在")
            return ""
        
        self.data[date_col] = pd.to_datetime(self.data[date_col])
        
        # 按时间粒度统计
        if freq == 'D':
            trend_data = self.data.groupby(self.data[date_col].dt.date).size()
            title = '用户访问量日趋势'
            xlabel = '日期'
        elif freq == 'W':
            trend_data = self.data.groupby(self.data[date_col].dt.to_period('W')).size()
            title = '用户访问量周趋势'
            xlabel = '周'
        elif freq == 'M':
            trend_data = self.data.groupby(self.data[date_col].dt.to_period('M')).size()
            title = '用户访问量月趋势'
            xlabel = '月份'
        else:
            trend_data = self.data.groupby(self.data[date_col].dt.date).size()
            title = '用户访问量趋势'
            xlabel = '日期'
        
        return self.plot_trend_line(
            trend_data.index.astype(str), 
            trend_data.values,
            title, xlabel, '访问量',
            f"用户访问量_{freq}趋势_{datetime.now().strftime('%Y%m%d')}"
        )
    
    def plot_event_trend(self, date_col: str = 'event_time',
                        event_col: str = 'event_type') -> str:
        """绘制各事件类型趋势图"""
        if date_col not in self.data.columns or event_col not in self.data.columns:
            logger.warning(f"必要的列不存在")
            return ""
        
        self.data[date_col] = pd.to_datetime(self.data[date_col])
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # 按日期和事件类型统计
        daily_events = self.data.groupby([
            self.data[date_col].dt.date, event_col
        ]).size().unstack(fill_value=0)
        
        # 绘制多条线
        for i, col in enumerate(daily_events.columns):
            ax.plot(daily_events.index, daily_events[col], 
                   marker='o', label=col, color=self.colors[i % len(self.colors)])
        
        self._set_labels(ax, '各事件类型趋势图', '日期', '事件数')
        
        # 设置图例字体
        if _chinese_font:
            ax.legend(loc='best', prop=_chinese_font)
        else:
            ax.legend(loc='best')
        
        ax.grid(True, alpha=0.3)
        
        if _chinese_font:
            ax.set_xticklabels(daily_events.index, rotation=45, ha='right', fontproperties=_chinese_font)
        else:
            plt.xticks(rotation=45, ha='right')
        
        return self._save_figure(f"事件类型趋势_{datetime.now().strftime('%Y%m%d')}")
    
    # ==================== 4.4.2 分布图 ====================
    
    def plot_bar_chart(self, data: pd.Series, title: str, 
                      xlabel: str, ylabel: str,
                      horizontal: bool = False,
                      filename: Optional[str] = None) -> str:
        """绘制柱状图"""
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        if horizontal:
            data.plot(kind='barh', ax=ax, color=self.colors[:len(data)])
        else:
            data.plot(kind='bar', ax=ax, color=self.colors[:len(data)])
            if _chinese_font:
                ax.set_xticklabels(data.index, rotation=45, ha='right', fontproperties=_chinese_font)
            else:
                plt.xticks(rotation=45, ha='right')
        
        self._set_labels(ax, title, xlabel, ylabel)
        ax.grid(True, alpha=0.3, axis='y')
        
        # 添加数值标签
        for i, v in enumerate(data.values):
            if horizontal:
                ax.text(v, i, f' {v}', va='center', fontsize=9)
            else:
                ax.text(i, v, f'{v}', ha='center', va='bottom', fontsize=9)
        
        if filename is None:
            filename = f"柱状图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_region_distribution(self, region_col: str = 'region') -> str:
        """绘制用户地区分布柱状图"""
        if region_col not in self.data.columns:
            logger.warning(f"列 {region_col} 不存在")
            return ""
        
        region_counts = self.data[region_col].value_counts()
        return self.plot_bar_chart(
            region_counts, '用户地区分布', '地区', '用户数',
            filename=f"地区分布_{datetime.now().strftime('%Y%m%d')}"
        )
    
    def plot_pie_chart(self, data: pd.Series, title: str,
                      filename: Optional[str] = None) -> str:
        """绘制饼图"""
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        colors = self.colors[:len(data)]
        
        if _chinese_font:
            wedges, texts, autotexts = ax.pie(
                data.values, labels=data.index, autopct='%1.1f%%',
                colors=colors, startangle=90, textprops={'fontproperties': _chinese_font}
            )
            # 设置百分比标签字体
            for autotext in autotexts:
                autotext.set_fontproperties(_chinese_font)
        else:
            wedges, texts, autotexts = ax.pie(
                data.values, labels=data.index, autopct='%1.1f%%',
                colors=colors, startangle=90, textprops={'fontsize': 10}
            )
        
        ax.axis('equal')
        
        # 设置标题
        if _chinese_font:
            ax.set_title(title, fontsize=self.font_size['title'], fontweight='bold', fontproperties=_chinese_font)
        else:
            ax.set_title(title, fontsize=self.font_size['title'], fontweight='bold')
        
        if filename is None:
            filename = f"饼图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_device_distribution(self, device_col: str = 'device_type') -> str:
        """绘制设备类型分布饼图"""
        if device_col not in self.data.columns:
            logger.warning(f"列 {device_col} 不存在")
            return ""
        
        device_counts = self.data[device_col].value_counts()
        return self.plot_pie_chart(
            device_counts, '设备类型分布',
            f"设备类型分布_{datetime.now().strftime('%Y%m%d')}"
        )
    
    def plot_event_type_distribution(self, event_col: str = 'event_type') -> str:
        """绘制事件类型分布柱状图"""
        if event_col not in self.data.columns:
            logger.warning(f"列 {event_col} 不存在")
            return ""
        
        event_counts = self.data[event_col].value_counts()
        return self.plot_bar_chart(
            event_counts, '事件类型分布', '事件类型', '发生次数',
            filename=f"事件类型分布_{datetime.now().strftime('%Y%m%d')}"
        )
    
    # ==================== 4.4.3 漏斗图 ====================
    
    def plot_funnel(self, stages: List[str], values: List[int],
                   title: str = '转化漏斗',
                   filename: Optional[str] = None) -> str:
        """绘制漏斗图"""
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        # 计算百分比
        total = values[0] if values else 1
        percentages = [v / total * 100 for v in values]
        
        # 绘制漏斗（使用水平条形图模拟）
        y_pos = range(len(stages))
        bars = ax.barh(y_pos, values, color=self.colors[:len(stages)])
        
        # 设置y轴标签
        ax.set_yticks(y_pos)
        if _chinese_font:
            ax.set_yticklabels(stages, fontproperties=_chinese_font)
        else:
            ax.set_yticklabels(stages)
        ax.invert_yaxis()
        
        self._set_labels(ax, title, '用户数', '')
        
        # 添加数值和百分比标签
        for i, (bar, val, pct) in enumerate(zip(bars, values, percentages)):
            width = bar.get_width()
            label = f' {val} ({pct:.1f}%)'
            if _chinese_font:
                ax.text(width, bar.get_y() + bar.get_height()/2, label,
                       ha='left', va='center', fontproperties=_chinese_font)
            else:
                ax.text(width, bar.get_y() + bar.get_height()/2, label,
                       ha='left', va='center', fontsize=10)
        
        ax.grid(True, alpha=0.3, axis='x')
        
        if filename is None:
            filename = f"漏斗图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_conversion_funnel(self, event_col: str = 'event_type',
                               funnel_stages: Optional[List[str]] = None) -> str:
        """绘制用户转化漏斗图"""
        if event_col not in self.data.columns:
            logger.warning(f"列 {event_col} 不存在")
            return ""
        
        if funnel_stages is None:
            funnel_stages = ['浏览', '点击', '收藏', '加购', '购买']
        
        # 统计各阶段用户数
        values = []
        for stage in funnel_stages:
            count = self.data[self.data[event_col].str.contains(stage, na=False)]['user_id'].nunique() \
                    if 'user_id' in self.data.columns else \
                    self.data[self.data[event_col].str.contains(stage, na=False)].shape[0]
            values.append(count)
        
        return self.plot_funnel(
            funnel_stages, values, '用户转化漏斗',
            f"转化漏斗_{datetime.now().strftime('%Y%m%d')}"
        )
    
    # ==================== 4.4.4 热力图 ====================
    
    def plot_heatmap(self, data: pd.DataFrame, title: str,
                    filename: Optional[str] = None) -> str:
        """绘制热力图"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        sns.heatmap(data, annot=True, fmt='d', cmap='YlOrRd', 
                   ax=ax, cbar_kws={'label': '数量'})
        
        self._set_labels(ax, title, '小时', '星期')
        
        if filename is None:
            filename = f"热力图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_activity_heatmap(self, datetime_col: str = 'event_time') -> str:
        """绘制用户活跃时段热力图"""
        if datetime_col not in self.data.columns:
            logger.warning(f"列 {datetime_col} 不存在")
            return ""
        
        self.data[datetime_col] = pd.to_datetime(self.data[datetime_col])
        
        # 提取小时和星期
        self.data['hour'] = self.data[datetime_col].dt.hour
        self.data['weekday'] = self.data[datetime_col].dt.day_name()
        
        # 创建透视表
        pivot_data = self.data.pivot_table(
            index='weekday', columns='hour', 
            aggfunc='size', fill_value=0
        )
        
        # 重新排序星期
        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 
                        'Friday', 'Saturday', 'Sunday']
        pivot_data = pivot_data.reindex([d for d in weekday_order if d in pivot_data.index])
        
        # 中文星期映射
        weekday_names = {
            'Monday': '周一', 'Tuesday': '周二', 'Wednesday': '周三',
            'Thursday': '周四', 'Friday': '周五', 'Saturday': '周六', 'Sunday': '周日'
        }
        pivot_data.index = [weekday_names.get(d, d) for d in pivot_data.index]
        
        return self.plot_heatmap(
            pivot_data, '用户活跃时段分布',
            f"活跃时段热力图_{datetime.now().strftime('%Y%m%d')}"
        )
    
    # ==================== 4.4.5 散点图 ====================
    
    def plot_scatter(self, x_data: pd.Series, y_data: pd.Series,
                    title: str, xlabel: str, ylabel: str,
                    filename: Optional[str] = None) -> str:
        """绘制散点图"""
        fig, ax = plt.subplots(figsize=self.figure_size)
        
        ax.scatter(x_data, y_data, alpha=0.6, color=self.colors[0], s=50)
        self._set_labels(ax, title, xlabel, ylabel)
        ax.grid(True, alpha=0.3)
        
        # 添加趋势线
        z = np.polyfit(x_data.dropna(), y_data.dropna(), 1)
        p = np.poly1d(z)
        ax.plot(x_data, p(x_data), "r--", alpha=0.8)
        
        # 图例
        if _chinese_font:
            ax.legend(['趋势线'], prop=_chinese_font)
        else:
            ax.legend(['趋势线'])
        
        if filename is None:
            filename = f"散点图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_duration_conversion_scatter(self, duration_col: str = 'duration',
                                        event_col: str = 'event_type') -> str:
        """绘制停留时长与转化关系散点图"""
        if duration_col not in self.data.columns or event_col not in self.data.columns:
            logger.warning("必要的列不存在")
            return ""
        
        # 标记是否转化（以购买为例）
        self.data['converted'] = self.data[event_col].str.contains('购买|purchase', case=False, na=False).astype(int)
        
        return self.plot_scatter(
            self.data[duration_col], self.data['converted'],
            '停留时长与转化关系', '停留时长(秒)', '是否转化(0/1)',
            f"时长转化关系_{datetime.now().strftime('%Y%m%d')}"
        )
    
    # ==================== 4.4.6 堆叠图 ====================
    
    def plot_stacked_bar(self, data: pd.DataFrame, title: str,
                        filename: Optional[str] = None) -> str:
        """绘制堆叠柱状图"""
        fig, ax = plt.subplots(figsize=(14, 8))
        
        data.plot(kind='bar', stacked=True, ax=ax, 
                 color=self.colors[:len(data.columns)])
        
        self._set_labels(ax, title, '类别', '数量')
        
        # 图例
        if _chinese_font:
            ax.legend(loc='best', prop=_chinese_font)
        else:
            ax.legend(loc='best')
        
        ax.grid(True, alpha=0.3, axis='y')
        
        if _chinese_font:
            ax.set_xticklabels(data.index, rotation=45, ha='right', fontproperties=_chinese_font)
        else:
            plt.xticks(rotation=45, ha='right')
        
        if filename is None:
            filename = f"堆叠图_{title}_{datetime.now().strftime('%Y%m%d')}"
        
        return self._save_figure(filename)
    
    def plot_user_type_comparison(self, group_col: str = 'user_type',
                                 value_col: str = 'event_type') -> str:
        """绘制不同用户类型多维度对比堆叠图"""
        if group_col not in self.data.columns or value_col not in self.data.columns:
            logger.warning("必要的列不存在")
            return ""
        
        # 创建交叉表
        cross_tab = pd.crosstab(self.data[group_col], self.data[value_col])
        
        return self.plot_stacked_bar(
            cross_tab, f'{group_col} vs {value_col} 分布',
            f"用户类型对比_{datetime.now().strftime('%Y%m%d')}"
        )
    
    def generate_all_visualizations(self) -> List[str]:
        """生成所有可视化图表"""
        logger.info("开始生成所有可视化图表...")
        
        # 趋势图
        try:
            self.plot_user_visit_trend()
            self.plot_event_trend()
        except Exception as e:
            logger.warning(f"生成趋势图失败: {e}")
        
        # 分布图
        try:
            self.plot_region_distribution()
            self.plot_device_distribution()
            self.plot_event_type_distribution()
        except Exception as e:
            logger.warning(f"生成分布图失败: {e}")
        
        # 漏斗图
        try:
            self.plot_conversion_funnel()
        except Exception as e:
            logger.warning(f"生成漏斗图失败: {e}")
        
        # 热力图
        try:
            self.plot_activity_heatmap()
        except Exception as e:
            logger.warning(f"生成热力图失败: {e}")
        
        # 散点图
        try:
            self.plot_duration_conversion_scatter()
        except Exception as e:
            logger.warning(f"生成散点图失败: {e}")
        
        # 堆叠图
        try:
            self.plot_user_type_comparison()
        except Exception as e:
            logger.warning(f"生成堆叠图失败: {e}")
        
        logger.info(f"可视化图表生成完成，共生成 {len(self.generated_files)} 个文件")
        return self.generated_files


if __name__ == '__main__':
    # 测试代码
    test_data = pd.DataFrame({
        'user_id': [1, 1, 2, 2, 3, 3, 4, 5] * 10,
        'event_type': ['浏览', '点击', '浏览', '购买', '浏览', '点击', '浏览', '收藏'] * 10,
        'event_time': pd.date_range('2024-01-01', periods=80, freq='H'),
        'duration': np.random.randint(5, 60, 80),
        'user_type': ['新用户', '新用户', '老用户', '老用户', '新用户', '新用户', '老用户', '新用户'] * 10,
        'region': ['北京', '上海', '广州', '深圳', '北京', '上海', '广州', '深圳'] * 10,
        'device_type': ['PC', 'Mobile', 'Mobile', 'PC', 'Mobile', 'PC', 'Mobile', 'PC'] * 10,
        'age_group': ['18-25', '26-35', '36-45', '46+', '18-25', '26-35', '36-45', '18-25'] * 10
    })
    
    visualizer = DataVisualizer(test_data, output_dir='/tmp/test_output')
    files = visualizer.generate_all_visualizations()
    print(f"\n生成的图表文件: {files}")
