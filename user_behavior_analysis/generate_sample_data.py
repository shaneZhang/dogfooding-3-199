#!/usr/bin/env python3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import random

def generate_sample_data():
    np.random.seed(42)
    random.seed(42)
    
    n_records = 5000
    n_users = 500
    
    user_ids = [f'U{i:04d}' for i in range(1, n_users + 1)]
    event_types = ['浏览', '点击', '收藏', '分享', '购买']
    event_weights = [0.5, 0.25, 0.12, 0.08, 0.05]
    user_types = ['新用户', '老用户']
    regions = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安', '南京', '重庆']
    device_types = ['PC端', '移动端', '平板']
    traffic_sources = ['自然搜索', '付费广告', '直接访问', '社交媒体']
    age_groups = ['18-24', '25-30', '31-35', '36-45', '45+']
    genders = ['男', '女']
    categories = ['数码3C', '服装鞋帽', '食品生鲜', '家居用品', '美妆护肤']
    event_sources = ['首页', '商品列表', '商品详情', '购物车', '个人中心', '促销活动页']
    
    base_time = datetime.now() - timedelta(days=30)
    
    data = []
    for _ in range(n_records):
        hours_offset = np.random.randint(0, 30 * 24)
        event_time = base_time + timedelta(hours=hours_offset, minutes=random.randint(0, 59))
        
        user_id = random.choice(user_ids)
        event_type = random.choices(event_types, weights=event_weights)[0]
        
        order_amount = 0
        if event_type == '购买':
            order_amount = round(random.uniform(50, 500), 2)
        
        record = {
            'user_id': user_id,
            'username': f'user_{user_id}',
            'event_time': event_time,
            'session_start': event_time - timedelta(minutes=random.randint(0, 30)),
            'session_end': event_time + timedelta(minutes=random.randint(1, 60)),
            'event_type': event_type,
            'event_name': f'{event_type}事件',
            'event_source': random.choice(event_sources),
            'target_url': f'/page/{random.randint(1, 100)}',
            'duration': random.randint(5, 300),
            'user_type': random.choices(user_types, weights=[0.3, 0.7])[0],
            'user_level': random.randint(1, 5),
            'age_group': random.choice(age_groups),
            'gender': random.choice(genders),
            'region': random.choice(regions),
            'device_type': random.choices(device_types, weights=[0.3, 0.6, 0.1])[0],
            'os_type': random.choice(['Windows', 'iOS', 'Android', 'macOS']),
            'browser': random.choice(['Chrome', 'Safari', 'Firefox', 'Edge']),
            'traffic_source': random.choice(traffic_sources),
            'order_amount': order_amount,
            'product_id': f'P{random.randint(1000, 9999)}',
            'category': random.choice(categories)
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    
    output_dir = os.path.join(os.path.dirname(__file__), 'data', 'raw')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'user_behavior_sample.xlsx')
    
    df.to_excel(output_path, index=False, sheet_name='行为数据')
    print(f"示例数据已生成: {output_path}")
    print(f"数据记录数: {len(df)}")
    print(f"用户数: {df['user_id'].nunique()}")
    print(f"时间范围: {df['event_time'].min()} ~ {df['event_time'].max()}")
    
    return output_path

if __name__ == '__main__':
    generate_sample_data()
