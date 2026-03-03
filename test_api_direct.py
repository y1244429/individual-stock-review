#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""直接测试API"""

import sys
import requests
import json

print("=" * 60)
print("直接测试API接口")
print("=" * 60)

try:
    print("\n1. 测试服务器是否运行...")
    response = requests.get('http://localhost:5002/', timeout=5)
    print(f"   首页状态码: {response.status_code}")

    if response.status_code != 200:
        print("   ❌ 服务器未正常运行")
        sys.exit(1)

    print("   ✅ 服务器正常运行")

    print("\n2. 测试数据获取API...")
    print("   发送请求到 /api/fetch-market-data")

    start_time = __import__('time').time()
    response = requests.get('http://localhost:5002/api/fetch-market-data', timeout=30)
    elapsed = __import__('time').time() - start_time

    print(f"   响应时间: {elapsed:.2f}秒")
    print(f"   响应状态码: {response.status_code}")

    if response.status_code == 200:
        print("   ✅ API调用成功")

        result = response.json()
        print(f"\n3. 响应数据结构:")
        print(f"   success: {result.get('success')}")
        print(f"   data存在: {result.get('data') is not None}")

        if result.get('success') and result.get('data'):
            data = result['data']
            print(f"\n4. 数据详情:")
            print(f"   时间戳: {data.get('timestamp')}")
            print(f"   日期: {data.get('date')}")
            print(f"   数据源: {data.get('data_source')}")

            if data.get('index_data'):
                print(f"\n5. 指数数据:")
                for key, idx in data['index_data'].items():
                    print(f"   {idx['name']}: {idx['current']} ({idx['change_pct']:+.2f}%)")

            if data.get('market_broad'):
                mb = data['market_broad']
                print(f"\n6. 市场广度:")
                print(f"   上涨: {mb['rise_count']}, 下跌: {mb['fall_count']}")
                print(f"   涨停: {mb['limit_up_count']}, 跌停: {mb['limit_down_count']}")

            print("\n✅ 数据获取完全成功！")
            print("\n" + "=" * 60)
            print("完整数据:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"\n❌ 数据获取失败: {result.get('message')}")
    else:
        print(f"   ❌ API调用失败，状态码: {response.status_code}")
        print(f"   响应内容: {response.text}")

except requests.exceptions.ConnectionError:
    print("\n❌ 连接失败：服务器未运行")
    print("   请先启动服务器: python app.py")
except requests.exceptions.Timeout:
    print("\n❌ 请求超时")
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
