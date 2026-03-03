// 创建复盘页面逻辑

let marketData = null;

console.log('=== JavaScript文件已加载 ===');
console.log('当前时间:', new Date().toLocaleString());

// 获取市场数据
window.fetchMarketData = async function() {
    console.log('=== fetchMarketData被调用 ===');
    console.log('fetchMarketData被调用');

    const fetchBtn = document.querySelector('.fetch-btn');

    if (!fetchBtn) {
        console.error('找不到获取数据按钮');
        alert('按钮初始化失败，请刷新页面重试');
        return;
    }

    console.log('正在获取数据...');

    // 显示加载状态
    fetchBtn.disabled = true;
    fetchBtn.classList.add('loading');
    fetchBtn.innerHTML = '📊 获取中';

    try {
        alert('正在获取市场数据，请稍候...');
        console.log('发送API请求到 /api/fetch-market-data');

        const response = await fetch('/api/fetch-market-data');
        console.log('API响应状态:', response.status);

        const result = await response.json();
        console.log('API响应数据:', result);

        if (result.success && result.data) {
            marketData = result.data;
            console.log('数据填充到表单');

            // 显示数据源信息
            const dataSource = result.data.data_source || '未知';
            console.log('数据来源:', dataSource);

            fillFormData(marketData);
            alert('✅ 数据获取成功！表单已自动填充。\n\n数据来源: ' + dataSource);
        } else {
            console.error('API返回错误:', result.message);
            alert('❌ 数据获取失败: ' + (result.message || '未知错误'));
        }
    } catch (error) {
        console.error('获取数据失败:', error);
        alert('❌ 请求失败: ' + error.message + '\n请检查网络连接后重试');
    } finally {
        // 恢复按钮状态
        fetchBtn.disabled = false;
        fetchBtn.classList.remove('loading');
        fetchBtn.innerHTML = '📊 获取数据';
        console.log('按钮状态已恢复');
    }
}

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    console.log('=== DOMContentLoaded事件触发 ===');

    // 设置默认日期为今天
    const today = new Date().toISOString().split('T')[0];
    const dateInput = document.getElementById('reviewDate');
    if (dateInput) {
        dateInput.value = today;
        console.log('日期已设置为:', today);
    }

    // 表单提交
    const form = document.getElementById('reviewForm');
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
        console.log('表单事件已绑定');
    }

    // 手动绑定获取数据按钮
    const fetchBtn = document.getElementById('fetchBtn');
    if (fetchBtn) {
        console.log('找到获取数据按钮，绑定点击事件');
        fetchBtn.addEventListener('click', function(e) {
            console.log('=== 按钮点击事件触发 ===');
            e.preventDefault();
            fetchMarketData();
        });
        console.log('获取数据按钮事件已绑定');
    } else {
        console.error('⚠️ 未找到获取数据按钮！');
    }

    console.log('初始化完成');
    console.log('fetchMarketData函数类型:', typeof fetchMarketData);
    console.log('fetchMarketData函数存在:', typeof window.fetchMarketData !== 'undefined');
});

// 填充表单数据
function fillFormData(data) {
    // 填充指数数据
    if (data.index_data) {
        const idx = data.index_data;
        if (idx.sh_index) {
            document.querySelector('[name="sh_index"]').value =
                `${idx.sh_index.current} (${idx.sh_index.change_pct:+.2f}%)`;
        }
        if (idx.sz_index) {
            document.querySelector('[name="sz_index"]').value =
                `${idx.sz_index.current} (${idx.sz_index.change_pct:+.2f}%)`;
        }
        if (idx.cyb_index) {
            document.querySelector('[name="cyb_index"]').value =
                `${idx.cyb_index.current} (${idx.cyb_index.change_pct:+.2f}%)`;
        }
        if (idx.kc50_index) {
            document.querySelector('[name="kc50_index"]').value =
                `${idx.kc50_index.current} (${idx.kc50_index.change_pct:+.2f}%)`;
        }
    }

    // 填充市场广度
    if (data.market_broad) {
        const mb = data.market_broad;
        document.querySelector('[name="rise_count"]').value = mb.rise_count;
        document.querySelector('[name="fall_count"]').value = mb.fall_count;
        document.querySelector('[name="ratio"]').value = mb.ratio;
        document.querySelector('[name="limit_up_count"]').value = mb.limit_up_count;
        document.querySelector('[name="limit_down_count"]').value = mb.limit_down_count;

        // 填充赚钱效应
        const effectText = calculateMoneyEffect(mb);
        document.querySelector('[name="money_effect"]').value = effectText;
    }

    // 填充板块表现
    if (data.sector_performance && data.sector_performance.length > 0) {
        const topSectors = data.sector_performance.slice(0, 5);
        const sectorText = topSectors.map((s, i) =>
            `${i + 1}. ${s.name}: ${s.change_pct:+.2f}%`
        ).join('\n');
        document.querySelector('[name="leading_sectors"]').value = sectorText;
    }

    // 填充涨停板
    if (data.limit_up_stocks && data.limit_up_stocks.length > 0) {
        const limitText = data.limit_up_stocks.slice(0, 15).map((s, i) =>
            `${i + 1}. ${s.name}(${s.code}): ${s.change_pct:+.2f}%`
        ).join('\n');
        document.querySelector('[name="limit_distribution"]').value = limitText;
    }

    // 填充北向资金
    if (data.north_funds) {
        const nf = data.north_funds;
        document.querySelector('[name="north_funds"]').value = nf.note || '数据解析中';
    }

    // 计算总成交额
    if (data.index_data && data.index_data.sh_index) {
        const totalTurnover = data.index_data.sh_index.turnover || 0;
        document.querySelector('[name="turnover"]').value =
            `两市总成交约${totalTurnover}亿`;
    }

    // 自动判断情绪周期
    if (data.market_broad) {
        const mb = data.market_broad;
        const cycle = judgeSentimentCycle(mb);
        const cycleSelect = document.querySelector('[name="sentiment_cycle"]');
        cycleSelect.value = cycle;
    }
}

// 计算赚钱效应
function calculateMoneyEffect(mb) {
    const ratio = mb.rise_count / (mb.fall_count || 1);

    if (ratio >= 3) {
        return `市场普涨，赚钱效应极佳。上涨${mb.rise_count}家，下跌${mb.fall_count}家。`;
    } else if (ratio >= 2) {
        return `市场偏暖，赚钱效应较好。上涨${mb.rise_count}家，下跌${mb.fall_count}家。`;
    } else if (ratio >= 1) {
        return `市场分化，赚钱效应一般。上涨${mb.rise_count}家，下跌${mb.fall_count}家。`;
    } else if (ratio >= 0.5) {
        return `市场偏冷，赚钱效应较弱。上涨${mb.rise_count}家，下跌${mb.fall_count}家。`;
    } else {
        return `市场普跌，赚钱效应很差。上涨${mb.rise_count}家，下跌${mb.fall_count}家。`;
    }
}

// 判断情绪周期
function judgeSentimentCycle(mb) {
    const ratio = mb.rise_count / (mb.fall_count || 1);
    const limitUpRatio = mb.limit_up_count / (mb.total || 1);

    // 涨停比例超过3%且涨跌比>2，判定为高潮
    if (limitUpRatio > 0.03 && ratio > 2) {
        return '高潮';
    }
    // 涨跌比>1.5且涨停板较多，判定为发酵
    else if (ratio > 1.5 && mb.limit_up_count > 30) {
        return '发酵';
    }
    // 涨跌比>1，判定为启动
    else if (ratio > 1) {
        return '启动';
    }
    // 涨停板很少且涨跌比很低，判定为冰点
    else if (mb.limit_up_count < 10 && ratio < 0.3) {
        return '冰点';
    }
    // 其他情况判定为退潮
    else {
        return '退潮';
    }
}

// 处理表单提交
async function handleFormSubmit(event) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);

    // 构建数据对象
    const data = {
        date: formData.get('reviewDate'),
        market_environment: {
            sh_index: formData.get('sh_index'),
            sz_index: formData.get('sz_index'),
            cyb_index: formData.get('cyb_index'),
            kc50_index: formData.get('kc50_index'),
            key_levels: formData.get('key_levels'),
            turnover: formData.get('turnover'),
            north_funds: formData.get('north_funds'),
            margin_balance: formData.get('margin_balance'),
            us_market: formData.get('us_market'),
            hk_market: formData.get('hk_market'),
            exchange_rate: formData.get('exchange_rate'),
            a50_futures: formData.get('a50_futures'),
            policy_news: formData.get('policy_news')
        },
        sectors: {
            leading_sectors: formData.get('leading_sectors'),
            sector_continuity: formData.get('sector_continuity'),
            limit_height: formData.get('limit_height'),
            limit_count: formData.get('limit_count'),
            limit_distribution: formData.get('limit_distribution'),
            sector_rotation: formData.get('sector_rotation')
        },
        sentiment: {
            rise_count: formData.get('rise_count'),
            fall_count: formData.get('fall_count'),
            ratio: formData.get('ratio'),
            money_effect: formData.get('money_effect'),
            limit_up_count: formData.get('limit_up_count'),
            limit_down_count: formData.get('limit_down_count'),
            special_cases: formData.get('special_cases'),
            promotion_rate: formData.get('promotion_rate'),
            sentiment_cycle: formData.get('sentiment_cycle')
        },
        fund_flow: {
            main_funds: formData.get('main_funds'),
            hot_money: formData.get('hot_money'),
            north_flow: formData.get('north_flow'),
            etf_flow: formData.get('etf_flow')
        },
        stocks: {
            watchlist: formData.get('watchlist'),
            reversal: formData.get('reversal'),
            trend_stocks: formData.get('trend_stocks'),
            bad_news: formData.get('bad_news')
        },
        strategy: {
            open_direction: formData.get('open_direction'),
            position_handling: formData.get('position_handling'),
            risk_control: formData.get('risk_control')
        }
    };

    // 保存复盘
    await saveReview(data);
}

// 保存复盘
async function saveReview(data) {
    try {
        const response = await fetch('/api/reviews', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            showToast('保存成功！');
            setTimeout(() => {
                window.location.href = '/';
            }, 1000);
        } else {
            showToast(result.message || '保存失败');
        }
    } catch (error) {
        console.error('保存失败:', error);
        showToast('保存失败，请重试');
    }
}

// Toast提示
function showToast(message) {
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 10000;
        animation: fadeInOut 2s;
    `;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 2000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInOut {
        0% { opacity: 0; }
        20% { opacity: 1; }
        80% { opacity: 1; }
        100% { opacity: 0; }
    }
`;
document.head.appendChild(style);
