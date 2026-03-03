#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试数据获取API"""

import requests
import json

try:
    print("正在测试API...")
    response = requests.get('http://localhost:5002/api/fetch-market-data', timeout=10)
    
    print(f"HTTP状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n响应数据结构:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"错误响应: {response.text}")
        
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
