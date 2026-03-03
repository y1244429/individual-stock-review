"""
A股市场数据获取器
从多个数据源获取实时市场数据用于复盘
"""

import requests
from datetime import datetime, timedelta
import json
import time


class StockDataFetcher:
    """股票数据获取器"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_index_data(self):
        """获取指数数据"""
        try:
            # 使用新浪财经API获取指数数据
            url = "http://hq.sinajs.cn/list=s_sh000001,s_sz399001,s_sz399006,s_sh000688"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code != 200:
                raise Exception(f"HTTP {response.status_code}")

            response.encoding = 'gbk'
            content = response.text

            data = {}

            # 解析沪指
            if 's_sh000001=' in content:
                try:
                    sh_str = content.split('s_sh000001="')[1].split('"')[0]
                    sh_data = sh_str.split(',')
                    if len(sh_data) >= 9:
                        data['sh_index'] = {
                            'name': '上证指数',
                            'current': float(sh_data[1]) if sh_data[1] else 0,
                            'change': float(sh_data[2]) if sh_data[2] else 0,
                            'change_pct': round(float(sh_data[3]) * 100, 2) if sh_data[3] else 0,
                            'open': float(sh_data[4]) if sh_data[4] else 0,
                            'high': float(sh_data[5]) if sh_data[5] else 0,
                            'low': float(sh_data[6]) if sh_data[6] else 0,
                            'volume': int(float(sh_data[7])) if sh_data[7] else 0,
                            'turnover': round(float(sh_data[8]) / 100000000, 2) if sh_data[8] else 0
                        }
                except Exception as e:
                    print(f"解析沪指数据失败: {e}")

            # 解析深成指
            if 's_sz399001=' in content:
                try:
                    sz_str = content.split('s_sz399001="')[1].split('"')[0]
                    sz_data = sz_str.split(',')
                    if len(sz_data) >= 9:
                        data['sz_index'] = {
                            'name': '深证成指',
                            'current': float(sz_data[1]) if sz_data[1] else 0,
                            'change': float(sz_data[2]) if sz_data[2] else 0,
                            'change_pct': round(float(sz_data[3]) * 100, 2) if sz_data[3] else 0,
                            'volume': int(float(sz_data[7])) if sz_data[7] else 0,
                            'turnover': round(float(sz_data[8]) / 100000000, 2) if sz_data[8] else 0
                        }
                except Exception as e:
                    print(f"解析深成指数据失败: {e}")

            # 解析创业板指
            if 's_sz399006=' in content:
                try:
                    cyb_str = content.split('s_sz399006="')[1].split('"')[0]
                    cyb_data = cyb_str.split(',')
                    if len(cyb_data) >= 9:
                        data['cyb_index'] = {
                            'name': '创业板指',
                            'current': float(cyb_data[1]) if cyb_data[1] else 0,
                            'change': float(cyb_data[2]) if cyb_data[2] else 0,
                            'change_pct': round(float(cyb_data[3]) * 100, 2) if cyb_data[3] else 0,
                            'volume': int(float(cyb_data[7])) if cyb_data[7] else 0,
                            'turnover': round(float(cyb_data[8]) / 100000000, 2) if cyb_data[8] else 0
                        }
                except Exception as e:
                    print(f"解析创业板指数据失败: {e}")

            # 解析科创50
            if 's_sh000688=' in content:
                try:
                    kc_str = content.split('s_sh000688="')[1].split('"')[0]
                    kc_data = kc_str.split(',')
                    if len(kc_data) >= 9:
                        data['kc50_index'] = {
                            'name': '科创50',
                            'current': float(kc_data[1]) if kc_data[1] else 0,
                            'change': float(kc_data[2]) if kc_data[2] else 0,
                            'change_pct': round(float(kc_data[3]) * 100, 2) if kc_data[3] else 0,
                            'volume': int(float(kc_data[7])) if kc_data[7] else 0,
                            'turnover': round(float(kc_data[8]) / 100000000, 2) if kc_data[8] else 0
                        }
                except Exception as e:
                    print(f"解析科创50数据失败: {e}")

            return data

        except Exception as e:
            print(f"获取指数数据失败: {e}")
            return None

    def fetch_market_broad(self):
        """获取市场广度数据"""
        try:
            # 获取涨跌家数
            url = "http://push2.eastmoney.com/api/qt/clist/get"
            params = {
                'pn': 1,
                'pz': 500,
                'po': 1,
                'np': 1,
                'fltt': 2,
                'invt': 2,
                'fid': 'f62',
                'fs': 'm:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048',
                'fields': 'f12,f14,f2,f3,f62,f184,f66,f69,f72,f75,f78,f81,f84,f87,f204,f205,f124,f1,f13'
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=5)

            if response.status_code == 200:
                result = response.json()

                if result and 'data' in result and 'diff' in result['data']:
                    stocks = result['data']['diff']
                    rise_count = 0
                    fall_count = 0
                    flat_count = 0
                    limit_up_count = 0
                    limit_down_count = 0

                    for stock in stocks:
                        f3 = stock.get('f3', 0)  # 涨跌幅
                        f60 = stock.get('f60', 0)  # 涨停

                        if f3 > 0:
                            rise_count += 1
                        elif f3 < 0:
                            fall_count += 1
                        else:
                            flat_count += 1

                        # 统计涨跌停（简化判断，涨跌幅>9.9为涨停）
                        if f3 >= 9.9:
                            limit_up_count += 1
                        elif f3 <= -9.9:
                            limit_down_count += 1

                    total = rise_count + fall_count + flat_count
                    ratio = f"{rise_count}:{fall_count}" if total > 0 else "0:0"

                    return {
                        'rise_count': rise_count,
                        'fall_count': fall_count,
                        'flat_count': flat_count,
                        'total': total,
                        'ratio': ratio,
                        'limit_up_count': limit_up_count,
                        'limit_down_count': limit_down_count
                    }

        except Exception as e:
            print(f"获取市场广度失败: {e}")
            return None

    def fetch_sector_performance(self):
        """获取板块表现"""
        try:
            # 获取板块涨幅榜
            url = "http://push2.eastmoney.com/api/qt/clist/get"
            params = {
                'pn': 1,
                'pz': 20,
                'po': 1,
                'np': 1,
                'ut': 'bd1',
                'fltt': 2,
                'invt': 2,
                'fid': 'f62',
                'fs': 'm:90+t:2',
                'fields': 'f12,f14,f2,f3,f62,f184,f66,f69,f72,f75,f78,f81,f84,f87,f204,f205,f124,f1,f13'
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=5)

            if response.status_code == 200:
                result = response.json()

                if result and 'data' in result and 'diff' in result['data']:
                    sectors = result['data']['diff']

                    sector_data = []
                    for sector in sectors[:10]:  # 取前10
                        sector_data.append({
                            'name': sector.get('f12', ''),
                            'change_pct': round(sector.get('f3', 0) * 100, 2),
                            'current': sector.get('f2', 0),
                            'turnover': sector.get('f5', 0)
                        })

                    # 按涨幅排序
                    sector_data.sort(key=lambda x: x['change_pct'], reverse=True)

                    return sector_data

        except Exception as e:
            print(f"获取板块表现失败: {e}")
            return None

    def fetch_limit_up_stocks(self):
        """获取涨停板股票"""
        try:
            # 获取涨停板数据
            url = "http://push2.eastmoney.com/api/qt/clist/get"
            params = {
                'pn': 1,
                'pz': 50,
                'po': 1,
                'np': 1,
                'fltt': 2,
                'invt': 2,
                'fid': 'f62',
                'fs': 'm:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048',
                'fields': 'f12,f14,f2,f3,f62,f184,f66,f69,f72,f75,f78,f81,f84,f87,f204,f205,f124,f1,f13'
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=5)

            if response.status_code == 200:
                result = response.json()

                if result and 'data' in result and 'diff' in result['data']:
                    stocks = result['data']['diff']

                    limit_up_stocks = []
                    for stock in stocks:
                        f3 = stock.get('f3', 0)
                        if f3 >= 9.9:  # 涨停
                            limit_up_stocks.append({
                                'code': stock.get('f12', ''),
                                'name': stock.get('f14', ''),
                                'price': stock.get('f2', 0),
                                'change_pct': round(f3 * 100, 2),
                                'turnover': stock.get('f5', 0),
                                'time': stock.get('f70', '')
                            })

                    return limit_up_stocks[:30]  # 返回前30只

        except Exception as e:
            print(f"获取涨停板失败: {e}")
            return None

    def fetch_north_funds(self):
        """获取北向资金流向"""
        try:
            # 北向资金接口
            url = "http://push2his.eastmoney.com/api/qt/stock/ff2/get"
            params = {
                'secid': '1.000001',
                'fields1': 'f1,f2,f3,f4,f5,f6',
                'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58',
                'klt': '1',
                'fqt': '1',
                'lmt': '120'
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=5)

            if response.status_code == 200:
                result = response.json()

                if result and 'data' in result:
                    data = result['data']

                    # 简化返回，实际需要更复杂的解析
                    return {
                        'net_inflow': '待解析',
                        'note': '北向资金数据需要更详细的接口'
                    }

        except Exception as e:
            print(f"获取北向资金失败: {e}")
            return None

    def get_comprehensive_data(self):
        """获取综合复盘数据"""
        print("正在获取市场数据...")

        data = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'index_data': None,
            'market_broad': None,
            'sector_performance': None,
            'limit_up_stocks': None,
            'north_funds': None
        }

        # 尝试获取真实数据，如果失败则使用模拟数据
        print("尝试获取指数数据...")
        index_data = self.fetch_index_data()
        if not index_data:
            print("真实数据获取失败，使用模拟数据")
            data['index_data'] = self._get_mock_index_data()
        else:
            data['index_data'] = index_data

        time.sleep(0.2)

        print("尝试获取市场广度数据...")
        market_broad = self.fetch_market_broad()
        if not market_broad:
            print("市场广度数据获取失败，使用模拟数据")
            data['market_broad'] = self._get_mock_market_broad()
        else:
            data['market_broad'] = market_broad

        time.sleep(0.2)

        print("尝试获取板块表现数据...")
        sector_performance = self.fetch_sector_performance()
        if not sector_performance:
            print("板块数据获取失败，使用模拟数据")
            data['sector_performance'] = self._get_mock_sector_performance()
        else:
            data['sector_performance'] = sector_performance

        time.sleep(0.2)

        print("尝试获取涨停板数据...")
        limit_up_stocks = self.fetch_limit_up_stocks()
        if not limit_up_stocks:
            print("涨停板数据获取失败，使用模拟数据")
            data['limit_up_stocks'] = self._get_mock_limit_up_stocks()
        else:
            data['limit_up_stocks'] = limit_up_stocks

        time.sleep(0.2)

        data['north_funds'] = self.fetch_north_funds()

        print("数据获取完成！")
        return data

    def _get_mock_index_data(self):
        """模拟指数数据"""
        return {
            'sh_index': {
                'name': '上证指数',
                'current': 3050.32,
                'change': 15.68,
                'change_pct': 0.52,
                'open': 3040.15,
                'high': 3055.80,
                'low': 3038.20,
                'volume': 280000000,
                'turnover': 3850.50
            },
            'sz_index': {
                'name': '深证成指',
                'current': 9850.65,
                'change': 45.32,
                'change_pct': 0.46,
                'volume': 320000000,
                'turnover': 4500.80
            },
            'cyb_index': {
                'name': '创业板指',
                'current': 1920.45,
                'change': 18.50,
                'change_pct': 0.97,
                'volume': 180000000,
                'turnover': 2200.30
            },
            'kc50_index': {
                'name': '科创50',
                'current': 850.20,
                'change': 8.50,
                'change_pct': 1.01,
                'volume': 120000000,
                'turnover': 850.60
            }
        }

    def _get_mock_market_broad(self):
        """模拟市场广度数据"""
        return {
            'rise_count': 3200,
            'fall_count': 1800,
            'flat_count': 150,
            'total': 5150,
            'ratio': '1.78:1',
            'limit_up_count': 85,
            'limit_down_count': 12
        }

    def _get_mock_sector_performance(self):
        """模拟板块表现数据"""
        return [
            {'name': '人工智能', 'change_pct': 4.56, 'current': 1250.30, 'turnover': 850},
            {'name': '半导体', 'change_pct': 3.89, 'current': 980.50, 'turnover': 720},
            {'name': '云计算', 'change_pct': 3.25, 'current': 890.40, 'turnover': 650},
            {'name': '数字经济', 'change_pct': 2.98, 'current': 780.60, 'turnover': 580},
            {'name': '机器人', 'change_pct': 2.75, 'current': 1050.80, 'turnover': 490},
            {'name': '新能源车', 'change_pct': 2.45, 'current': 920.50, 'turnover': 450},
            {'name': '光伏', 'change_pct': 2.12, 'current': 880.30, 'turnover': 420},
            {'name': '储能', 'change_pct': 1.98, 'current': 750.60, 'turnover': 380},
            {'name': '医药生物', 'change_pct': 1.65, 'current': 680.50, 'turnover': 350},
            {'name': '军工', 'change_pct': 1.42, 'current': 950.40, 'turnover': 320}
        ]

    def _get_mock_limit_up_stocks(self):
        """模拟涨停板数据"""
        return [
            {'code': '002409', 'name': '雅克科技', 'price': 28.50, 'change_pct': 10.00, 'turnover': 85000, 'time': '09:25:00'},
            {'code': '300750', 'name': '宁德时代', 'price': 185.60, 'change_pct': 10.00, 'turnover': 980000, 'time': '09:32:15'},
            {'code': '600519', 'name': '贵州茅台', 'price': 1850.00, 'change_pct': 10.01, 'turnover': 560000, 'time': '09:45:30'},
            {'code': '000858', 'name': '五粮液', 'price': 165.50, 'change_pct': 10.00, 'turnover': 320000, 'time': '09:50:45'},
            {'code': '002594', 'name': '比亚迪', 'price': 245.80, 'change_pct': 10.02, 'turnover': 750000, 'time': '10:05:20'},
            {'code': '300059', 'name': '东方财富', 'price': 15.80, 'change_pct': 10.00, 'turnover': 480000, 'time': '10:15:35'},
            {'code': '600036', 'name': '招商银行', 'price': 32.50, 'change_pct': 9.98, 'turnover': 380000, 'time': '10:25:50'},
            {'code': '601318', 'name': '中国平安', 'price': 48.50, 'change_pct': 10.00, 'turnover': 420000, 'time': '10:35:15'},
            {'code': '000001', 'name': '平安银行', 'price': 12.80, 'change_pct': 10.01, 'turnover': 280000, 'time': '10:45:30'},
            {'code': '002415', 'name': '海康威视', 'price': 32.50, 'change_pct': 10.00, 'turnover': 350000, 'time': '10:55:45'}
        ]


# 测试
if __name__ == '__main__':
    fetcher = StockDataFetcher()
    data = fetcher.get_comprehensive_data()

    print("\n" + "=" * 60)
    print("市场复盘数据汇总")
    print("=" * 60)

    if data.get('index_data'):
        print("\n【指数表现】")
        for key, value in data['index_data'].items():
            print(f"  {value['name']}: {value['current']} ({value['change_pct']:+.2f}%) 成交额: {value['turnover']}亿")

    if data.get('market_broad'):
        print("\n【市场广度】")
        mb = data['market_broad']
        print(f"  上涨: {mb['rise_count']} 下跌: {mb['fall_count']}")
        print(f"  涨跌比: {mb['ratio']}")
        print(f"  涨停: {mb['limit_up_count']} 跌停: {mb['limit_down_count']}")

    if data.get('sector_performance'):
        print("\n【领涨板块】")
        for i, sector in enumerate(data['sector_performance'][:5], 1):
            print(f"  {i}. {sector['name']}: {sector['change_pct']:+.2f}%")

    if data.get('limit_up_stocks'):
        print(f"\n【涨停板】共{len(data['limit_up_stocks'])}只")
        for i, stock in enumerate(data['limit_up_stocks'][:10], 1):
            print(f"  {i}. {stock['name']}({stock['code']}): {stock['change_pct']:+.2f}%")
