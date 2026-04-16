import os
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

def generate_sample_data(num_records: int = 5000, output_path: str = None):
    np.random.seed(42)
    random.seed(42)
    
    user_ids = [f'U{str(i).zfill(6)}' for i in range(1, 501)]
    
    event_types = ['浏览', '点击', '收藏', '分享', '购买', '加购']
    event_weights = [0.4, 0.3, 0.1, 0.05, 0.1, 0.05]
    
    user_types = ['新用户', '老用户']
    user_type_weights = [0.3, 0.7]
    
    regions = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京', '西安', '重庆']
    
    device_types = ['PC端', '移动端', '平板']
    device_weights = [0.3, 0.6, 0.1]
    
    os_types = ['Windows', 'MacOS', 'iOS', 'Android']
    
    browsers = ['Chrome', 'Safari', 'Firefox', 'Edge']
    
    traffic_sources = ['自然搜索', '付费广告', '直接访问', '社交媒体']
    traffic_weights = [0.35, 0.25, 0.25, 0.15]
    
    age_groups = ['18-24岁', '25-34岁', '35-44岁', '45-54岁', '55岁以上']
    age_weights = [0.2, 0.35, 0.25, 0.15, 0.05]
    
    genders = ['男', '女']
    
    categories = ['电子产品', '服装', '食品', '家居', '美妆', '运动', '图书', '母婴']
    
    pages = ['首页', '商品列表', '商品详情', '购物车', '个人中心', '搜索结果', '活动页', '分类页']
    
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 3, 31)
    
    data = []
    
    for _ in range(num_records):
        user_id = random.choice(user_ids)
        
        days_diff = (end_date - start_date).days
        random_days = random.randint(0, days_diff)
        random_seconds = random.randint(0, 86399)
        event_time = start_date + timedelta(days=random_days, seconds=random_seconds)
        
        event_type = random.choices(event_types, weights=event_weights)[0]
        
        order_amount = 0
        if event_type == '购买':
            order_amount = round(random.uniform(50, 5000), 2)
        
        duration = 0
        if event_type in ['浏览', '点击']:
            duration = random.randint(5, 600)
        
        record = {
            'user_id': user_id,
            'username': f'user_{user_id[1:]}',
            'event_time': event_time.strftime('%Y-%m-%d %H:%M:%S'),
            'session_start': (event_time - timedelta(minutes=random.randint(1, 30))).strftime('%Y-%m-%d %H:%M:%S'),
            'session_end': (event_time + timedelta(minutes=random.randint(1, 60))).strftime('%Y-%m-%d %H:%M:%S'),
            'event_type': event_type,
            'event_name': f'{event_type}_事件_{random.randint(1, 100)}',
            'event_source': random.choice(pages),
            'target_url': f'https://example.com/page/{random.randint(1, 1000)}',
            'duration': duration,
            'user_type': random.choices(user_types, weights=user_type_weights)[0],
            'user_level': random.randint(1, 5),
            'age_group': random.choices(age_groups, weights=age_weights)[0],
            'gender': random.choice(genders),
            'region': random.choice(regions),
            'device_type': random.choices(device_types, weights=device_weights)[0],
            'os_type': random.choice(os_types),
            'browser': random.choice(browsers),
            'traffic_source': random.choices(traffic_sources, weights=traffic_weights)[0],
            'order_amount': order_amount,
            'product_id': f'P{str(random.randint(1, 200)).zfill(4)}',
            'category': random.choice(categories)
        }
        
        data.append(record)
    
    df = pd.DataFrame(data)
    
    df = df.sort_values('event_time').reset_index(drop=True)
    
    if output_path is None:
        output_path = os.path.join(os.path.dirname(__file__), 'data', 'raw', 'user_behavior_sample.xlsx')
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    df.to_excel(output_path, index=False, engine='openpyxl')
    
    print(f"示例数据已生成: {output_path}")
    print(f"总记录数: {len(df)}")
    print(f"用户数: {df['user_id'].nunique()}")
    print(f"时间范围: {df['event_time'].min()} 至 {df['event_time'].max()}")
    
    return df


if __name__ == '__main__':
    generate_sample_data(5000)
