// 首页逻辑

let reviews = [];

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    loadReviews();
});

// 加载复盘列表
async function loadReviews() {
    try {
        const response = await fetch('/api/reviews');
        const result = await response.json();

        if (result.success && result.reviews) {
            reviews = result.reviews;
            renderReviews();
        }
    } catch (error) {
        console.error('加载失败:', error);
        showToast('加载失败，请重试');
    }
}

// 渲染复盘列表
function renderReviews() {
    const container = document.getElementById('reviewList');

    if (reviews.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">📝</div>
                <p>暂无复盘记录</p>
                <button class="create-btn-empty" onclick="window.location.href='/create'">开始复盘</button>
            </div>
        `;
        return;
    }

    container.innerHTML = reviews.map(review => `
        <div class="review-card" onclick="viewReview(${review.id})">
            <div class="review-card-header">
                <div class="review-date">${formatDate(review.date)}</div>
                <div class="review-meta">
                    <span>📅 ${review.date}</span>
                </div>
            </div>
            <div class="review-content">
                <div class="review-section">
                    <h4>📈 大盘环境</h4>
                    <p>${review.market_environment?.sh_index || '暂无数据'}</p>
                </div>
                <div class="review-section">
                    <h4>🎯 板块题材</h4>
                    <p>${review.sectors?.leading_sectors?.substring(0, 50) || '暂无数据'}...</p>
                </div>
                <div class="review-section">
                    <h4>😊 市场情绪</h4>
                    <p>涨跌比: ${review.sentiment?.ratio || '暂无数据'}</p>
                </div>
            </div>
            <div class="review-actions">
                <button class="action-btn view-btn" onclick="event.stopPropagation(); viewReview(${review.id})">查看</button>
                <button class="action-btn edit-btn" onclick="event.stopPropagation(); editReview(${review.id})">编辑</button>
                <button class="action-btn delete-btn" onclick="event.stopPropagation(); deleteReview(${review.id})">删除</button>
            </div>
        </div>
    `).join('');
}

// 格式化日期
function formatDate(dateStr) {
    const date = new Date(dateStr);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}年${month}月${day}日`;
}

// 查看复盘
function viewReview(id) {
    window.location.href = `/review/${id}`;
}

// 编辑复盘
function editReview(id) {
    window.location.href = `/review/${id}/edit`;
}

// 删除复盘
async function deleteReview(id) {
    if (!confirm('确定要删除这篇复盘吗？')) {
        return;
    }

    try {
        const response = await fetch(`/api/review/${id}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (result.success) {
            showToast('删除成功');
            loadReviews();
        } else {
            showToast(result.message || '删除失败');
        }
    } catch (error) {
        console.error('删除失败:', error);
        showToast('删除失败，请重试');
    }
}

// 搜索复盘
function searchReviews() {
    const query = document.getElementById('searchInput').value.toLowerCase().trim();

    if (!query) {
        renderReviews();
        return;
    }

    const filtered = reviews.filter(review => {
        const date = review.date.toLowerCase();
        const content = JSON.stringify(review).toLowerCase();
        return date.includes(query) || content.includes(query);
    });

    renderFilteredReviews(filtered);
}

// 渲染筛选后的复盘
function renderFilteredReviews(filteredReviews) {
    const container = document.getElementById('reviewList');

    if (filteredReviews.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">🔍</div>
                <p>没有找到匹配的复盘</p>
            </div>
        `;
        return;
    }

    container.innerHTML = filteredReviews.map(review => `
        <div class="review-card" onclick="viewReview(${review.id})">
            <div class="review-card-header">
                <div class="review-date">${formatDate(review.date)}</div>
                <div class="review-meta">
                    <span>📅 ${review.date}</span>
                </div>
            </div>
            <div class="review-content">
                <div class="review-section">
                    <h4>📈 大盘环境</h4>
                    <p>${review.market_environment?.sh_index || '暂无数据'}</p>
                </div>
                <div class="review-section">
                    <h4>🎯 板块题材</h4>
                    <p>${review.sectors?.leading_sectors?.substring(0, 50) || '暂无数据'}...</p>
                </div>
                <div class="review-section">
                    <h4>😊 市场情绪</h4>
                    <p>涨跌比: ${review.sentiment?.ratio || '暂无数据'}</p>
                </div>
            </div>
            <div class="review-actions">
                <button class="action-btn view-btn" onclick="event.stopPropagation(); viewReview(${review.id})">查看</button>
                <button class="action-btn edit-btn" onclick="event.stopPropagation(); editReview(${review.id})">编辑</button>
                <button class="action-btn delete-btn" onclick="event.stopPropagation(); deleteReview(${review.id})">删除</button>
            </div>
        </div>
    `).join('');
}

// Toast提示
function showToast(message) {
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 10000;
        animation: slideDown 0.3s;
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
    @keyframes slideDown {
        from {
            transform: translateX(-50%) translateY(-100px);
            opacity: 0;
        }
        to {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);

// 搜索输入监听
document.getElementById('searchInput').addEventListener('input', () => {
    searchReviews();
});
