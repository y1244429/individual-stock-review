from flask import Flask, render_template, jsonify, request
from datetime import datetime
import os
from akshare_fetcher import AKShareDataFetcher

app = Flask(__name__, template_folder='templates', static_folder='static')

app.config['SECRET_KEY'] = 'stock-review-secret-key-2025'

# 模拟数据存储
reviews = {}

@app.route('/test')
def test():
    """测试页面"""
    return render_template('test.html')

@app.route('/simple-test')
def simple_test():
    """简单测试页面"""
    return render_template('simple_test.html')

@app.route('/')
def index():
    """首页 - 复盘列表"""
    return render_template('index.html')

@app.route('/create')
def create():
    """创建复盘"""
    return render_template('create.html')

@app.route('/review/<int:review_id>')
def review_detail(review_id):
    """复盘详情"""
    return render_template('detail.html', review_id=review_id)

@app.route('/api/reviews', methods=['GET', 'POST'])
def handle_reviews():
    """获取或创建复盘"""
    if request.method == 'POST':
        data = request.json
        review_id = len(reviews) + 1
        
        review = {
            'id': review_id,
            'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
            'market_environment': data.get('market_environment', {}),
            'sectors': data.get('sectors', {}),
            'sentiment': data.get('sentiment', {}),
            'fund_flow': data.get('fund_flow', {}),
            'stocks': data.get('stocks', {}),
            'strategy': data.get('strategy', ''),
            'created_at': datetime.now().isoformat()
        }
        
        reviews[review_id] = review
        return jsonify({"success": True, "review_id": review_id})
    else:
        return jsonify({"success": True, "reviews": list(reviews.values())})

@app.route('/api/review/<int:review_id>', methods=['GET'])
def get_review(review_id):
    """获取复盘详情"""
    review = reviews.get(review_id)
    if not review:
        return jsonify({"success": False, "message": "复盘不存在"}), 404
    return jsonify({"success": True, "review": review})

@app.route('/api/review/<int:review_id>', methods=['PUT'])
def update_review(review_id):
    """更新复盘"""
    if review_id not in reviews:
        return jsonify({"success": False, "message": "复盘不存在"}), 404
    
    data = request.json
    reviews[review_id].update(data)
    reviews[review_id]['updated_at'] = datetime.now().isoformat()
    
    return jsonify({"success": True, "message": "更新成功"})

@app.route('/api/review/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    """删除复盘"""
    if review_id not in reviews:
        return jsonify({"success": False, "message": "复盘不存在"}), 404

    del reviews[review_id]
    return jsonify({"success": True, "message": "删除成功"})

@app.route('/api/fetch-market-data', methods=['GET'])
def fetch_market_data():
    """获取市场数据"""
    try:
        print("\n收到数据获取请求...")
        fetcher = AKShareDataFetcher()
        data = fetcher.get_comprehensive_data()
        print(f"数据获取完成，返回给前端")
        return jsonify({"success": True, "data": data})
    except Exception as e:
        print(f"数据获取异常: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": f"获取数据失败: {str(e)}"}), 500

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    print("📊 A股复盘系统启动成功！")
    print("📱 访问地址: http://localhost:5002")
    
    app.run(host='0.0.0.0', port=5002, debug=True)
