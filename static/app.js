// API Base URL - change this for production
const API_BASE_URL = window.location.origin;

// DOM Elements
const createFormToolForm = document.getElementById('createFormTool');
const formUrlInput = document.getElementById('formUrl');
const validateBtn = document.getElementById('validateBtn');
const autoSubmitBtn = document.getElementById('autoSubmitBtn');
const viewQuestionsBtn = document.getElementById('viewQuestionsBtn');
const validateResult = document.getElementById('validateResult');
const refreshBtn = document.getElementById('refreshBtn');
const toolsList = document.getElementById('toolsList');
const modal = document.getElementById('toolModal');
const modalBody = document.getElementById('modalBody');
const closeModal = document.querySelector('.close');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadTools();
    
    // Event listeners
    createFormToolForm.addEventListener('submit', handleCreateTool);
    validateBtn.addEventListener('click', handleValidate);
    autoSubmitBtn.addEventListener('click', handleAutoSubmit);
    viewQuestionsBtn.addEventListener('click', handleViewQuestions);
    refreshBtn.addEventListener('click', loadTools);
    closeModal.addEventListener('click', () => modal.style.display = 'none');
    
    // Bulk submit event listeners
    const bulkSubmitBtn = document.getElementById('bulkSubmitBtn');
    const startBulkBtn = document.getElementById('startBulkBtn');
    const cancelBulkBtn = document.getElementById('cancelBulkBtn');
    const exportCsvBtn = document.getElementById('exportCsvBtn');
    
    bulkSubmitBtn.addEventListener('click', toggleBulkSubmitSection);
    startBulkBtn.addEventListener('click', handleBulkSubmit);
    cancelBulkBtn.addEventListener('click', cancelBulkSubmit);
    exportCsvBtn.addEventListener('click', exportToCSV);
    
    // Close modal when clicking outside
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
});

// Create Tool
async function handleCreateTool(e) {
    e.preventDefault();
    
    const formUrl = formUrlInput.value.trim();
    
    if (!formUrl) {
        showMessage(validateResult, 'Vui lòng nhập URL Google Form', 'error');
        return;
    }
    
    try {
        showMessage(validateResult, 'Đang tạo tool...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/forms`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ form_url: formUrl })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage(validateResult, '✅ Tạo tool thành công!', 'success');
            formUrlInput.value = '';
            loadTools();
            
            // Show tool details
            setTimeout(() => {
                showToolDetails(data);
            }, 500);
        } else {
            showMessage(validateResult, `❌ Lỗi: ${data.detail}`, 'error');
        }
    } catch (error) {
        showMessage(validateResult, `❌ Lỗi: ${error.message}`, 'error');
        console.error('Error creating tool:', error);
    }
}

// Validate URL
async function handleValidate() {
    const formUrl = formUrlInput.value.trim();
    
    if (!formUrl) {
        showMessage(validateResult, 'Vui lòng nhập URL để kiểm tra', 'error');
        return;
    }
    
    try {
        showMessage(validateResult, 'Đang kiểm tra...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/validate-form`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ form_url: formUrl })
        });
        
        const result = await response.json();
        
        if (result.valid) {
            const data = result.data;
            let message = `✅ URL hợp lệ!\n\n`;
            message += `Form ID: ${data.form_id}\n`;
            if (data.form_title) message += `Tiêu đề: ${data.form_title}\n`;
            if (data.total_questions) message += `Số câu hỏi: ${data.total_questions}\n`;
            
            showMessage(validateResult, message, 'success');
        } else {
            showMessage(validateResult, `❌ ${result.message}`, 'error');
        }
    } catch (error) {
        showMessage(validateResult, `❌ Lỗi: ${error.message}`, 'error');
        console.error('Error validating URL:', error);
    }
}

// Load all tools
async function loadTools() {
    try {
        toolsList.innerHTML = '<div class="loading">Đang tải...</div>';
        
        const response = await fetch(`${API_BASE_URL}/api/forms`);
        const data = await response.json();
        
        // Handle both array and object responses
        const tools = Array.isArray(data) ? data : (data.value || []);
        
        if (tools.length === 0) {
            toolsList.innerHTML = '<p style="text-align: center; padding: 40px; color: var(--text-light); font-size: 1.1rem;">📭 Chưa có tool nào.<br><span style="font-size: 0.95rem; opacity: 0.8;">Hãy tạo tool đầu tiên của bạn!</span></p>';
            return;
        }
        
        toolsList.innerHTML = tools.map(tool => createToolCard(tool)).join('');
        
        // Add event listeners for delete buttons
        document.querySelectorAll('.delete-tool').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const toolId = e.target.dataset.id;
                deleteTool(toolId);
            });
        });
        
        // Add event listeners for view buttons
        document.querySelectorAll('.view-tool').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const toolId = e.target.dataset.id;
                viewToolDetails(toolId);
            });
        });
        
    } catch (error) {
        toolsList.innerHTML = `<p style="color: var(--danger-color);">Lỗi khi tải danh sách: ${error.message}</p>`;
        console.error('Error loading tools:', error);
    }
}

// Create tool card HTML
function createToolCard(tool) {
    const createdDate = new Date(tool.created_at).toLocaleDateString('vi-VN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
    
    return `
        <div class="tool-item">
            <div class="tool-header">
                <div class="tool-title">📝 ${tool.form_title}</div>
                <div class="tool-id">#${tool.id}</div>
            </div>
            <div class="tool-meta">
                <span>📊 ${tool.total_questions} câu hỏi</span>
                <span>📅 ${createdDate}</span>
                <span>${tool.is_active ? '✅ Đang hoạt động' : '⏸️ Tạm dừng'}</span>
            </div>
            ${tool.form_description ? `<div class="tool-description" style="margin-bottom: 12px; color: var(--text-light); font-style: italic;">${tool.form_description}</div>` : ''}
            <div class="tool-url">
                <a href="${tool.form_url}" target="_blank" rel="noopener noreferrer" style="color: var(--primary-color); text-decoration: none; word-break: break-all; font-size: 0.9rem;">
                    🔗 ${tool.form_url}
                </a>
            </div>
            <div class="tool-actions" style="margin-top: 16px;">
                <button class="btn btn-secondary btn-small view-tool" data-id="${tool.id}">
                    👁️ Xem chi tiết
                </button>
                <button class="btn btn-danger btn-small delete-tool" data-id="${tool.id}">
                    🗑️ Xóa
                </button>
            </div>
        </div>
    `;
}

// Delete tool
async function deleteTool(toolId) {
    if (!confirm('Bạn có chắc muốn xóa tool này?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/forms/${toolId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            alert('✅ Đã xóa tool thành công!');
            loadTools();
        } else {
            const data = await response.json();
            alert(`❌ Lỗi: ${data.detail}`);
        }
    } catch (error) {
        alert(`❌ Lỗi: ${error.message}`);
        console.error('Error deleting tool:', error);
    }
}

// View tool details
async function viewToolDetails(toolId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/forms/${toolId}`);
        const tool = await response.json();
        
        if (response.ok) {
            showToolDetails(tool);
        } else {
            alert('❌ Không thể tải thông tin tool');
        }
    } catch (error) {
        alert(`❌ Lỗi: ${error.message}`);
        console.error('Error viewing tool:', error);
    }
}

// Show tool details in modal
function showToolDetails(tool) {
    const createdDate = new Date(tool.created_at).toLocaleString('vi-VN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
    const updatedDate = new Date(tool.updated_at).toLocaleString('vi-VN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
    
    modalBody.innerHTML = `
        <h2 style="color: var(--primary-color); margin-bottom: 24px; font-size: 1.8rem;">📝 ${tool.form_title}</h2>
        <div style="margin-top: 20px; line-height: 1.8;">
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">🆔 ID:</strong> <span style="color: var(--text-light);">${tool.id}</span></p>
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">🔑 Form ID:</strong> <span style="color: var(--text-light); font-family: monospace; font-size: 0.9rem;">${tool.form_id}</span></p>
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">📊 Trạng thái:</strong> ${tool.is_active ? '<span style="color: var(--success-color);">✅ Đang hoạt động</span>' : '<span style="color: var(--text-light);">⏸️ Tạm dừng</span>'}</p>
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">❓ Số câu hỏi:</strong> <span style="color: var(--text-light);">${tool.total_questions}</span></p>
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">📅 Ngày tạo:</strong> <span style="color: var(--text-light);">${createdDate}</span></p>
            <p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">🔄 Cập nhật lần cuối:</strong> <span style="color: var(--text-light);">${updatedDate}</span></p>
            ${tool.form_description ? `<p style="margin-bottom: 12px;"><strong style="color: var(--text-color);">📝 Mô tả:</strong> <span style="color: var(--text-light);">${tool.form_description}</span></p>` : ''}
            <p style="margin-top: 20px;"><strong style="color: var(--text-color);">🔗 URL:</strong><br><a href="${tool.form_url}" target="_blank" style="color: var(--primary-color); word-break: break-all; text-decoration: none; font-size: 0.95rem;">${tool.form_url}</a></p>
        </div>
    `;
    
    modal.style.display = 'block';
}

// Show message helper
function showMessage(element, message, type) {
    element.textContent = message;
    element.className = `result-box ${type}`;
    element.style.display = 'block';
    
    // Auto hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}

// Auto Submit Form
async function handleAutoSubmit() {
    const formUrl = formUrlInput.value.trim();
    
    if (!formUrl) {
        showMessage(validateResult, '⚠️ Vui lòng nhập URL Google Form', 'error');
        return;
    }
    
    try {
        showMessage(validateResult, '⚡ Đang tự động điền và submit form...', 'info');
        autoSubmitBtn.disabled = true;
        autoSubmitBtn.textContent = '⏳ Đang xử lý...';
        
        const response = await fetch(`${API_BASE_URL}/api/auto-submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ form_url: formUrl })
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            // Show success with submitted answers
            let message = `${result.message}\n\n📊 Câu trả lời đã submit:\n\n`;
            
            let count = 1;
            for (const [question, answer] of Object.entries(result.submitted_answers)) {
                const answerText = Array.isArray(answer) ? answer.join(', ') : answer;
                message += `${count}. ${question}\n   ➜ ${answerText}\n\n`;
                count++;
            }
            
            showMessage(validateResult, message, 'success');
            
            // Show in modal
            modalBody.innerHTML = `
                <h3 style="color: #10b981; margin-bottom: 20px;">✅ Form đã được submit thành công!</h3>
                <div style="background: rgba(16, 185, 129, 0.1); padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                    <h4 style="margin-top: 0;">📊 Câu trả lời đã gửi:</h4>
                    <div style="max-height: 400px; overflow-y: auto;">
                        ${Object.entries(result.submitted_answers).map(([q, a], idx) => `
                            <div style="margin-bottom: 15px; padding: 12px; background: rgba(255,255,255,0.7); border-radius: 8px;">
                                <strong>${idx + 1}. ${q}</strong><br>
                                <span style="color: #059669; margin-top: 5px; display: block;">
                                    ➜ ${Array.isArray(a) ? a.join(', ') : a}
                                </span>
                            </div>
                        `).join('')}
                    </div>
                </div>
                ${result.response_url ? `
                    <a href="${result.response_url}" target="_blank" class="btn btn-primary" style="display: inline-block; margin-top: 10px;">
                        🔗 Xem Response
                    </a>
                ` : ''}
            `;
            modal.style.display = 'block';
            
        } else {
            showMessage(validateResult, `❌ ${result.detail || result.message || 'Lỗi không xác định'}`, 'error');
        }
        
    } catch (error) {
        showMessage(validateResult, `❌ Lỗi: ${error.message}`, 'error');
        console.error('Error auto-submitting:', error);
    } finally {
        autoSubmitBtn.disabled = false;
        autoSubmitBtn.textContent = '⚡ Tự Động Submit';
    }
}

// View Questions
async function handleViewQuestions() {
    const formUrl = formUrlInput.value.trim();
    
    if (!formUrl) {
        showMessage(validateResult, '⚠️ Vui lòng nhập URL Google Form', 'error');
        return;
    }
    
    try {
        showMessage(validateResult, '📝 Đang lấy danh sách câu hỏi...', 'info');
        viewQuestionsBtn.disabled = true;
        viewQuestionsBtn.textContent = '⏳ Đang tải...';
        
        const response = await fetch(`${API_BASE_URL}/api/get-questions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ form_url: formUrl })
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            showMessage(validateResult, `✅ Đã tải ${result.total_questions} câu hỏi`, 'success');
            
            // Show questions in modal
            const questionTypeEmoji = {
                'short_answer': '✍️',
                'paragraph': '📄',
                'multiple_choice': '🔘',
                'dropdown': '📋',
                'checkbox': '☑️',
                'linear_scale': '📊',
                'grid': '📊',
                'date': '📅',
                'time': '🕐',
                'unknown': '❓'
            };
            
            const questionTypeName = {
                'short_answer': 'Trả lời ngắn',
                'paragraph': 'Đoạn văn',
                'multiple_choice': 'Chọn một',
                'dropdown': 'Menu thả xuống',
                'checkbox': 'Nhiều lựa chọn',
                'linear_scale': 'Thang điểm',
                'grid': 'Lưới',
                'date': 'Ngày',
                'time': 'Giờ',
                'unknown': 'Không xác định'
            };
            
            modalBody.innerHTML = `
                <h3 style="color: #667eea; margin-bottom: 10px;">${result.title || 'Google Form'}</h3>
                ${result.description ? `<p style="color: #666; margin-bottom: 20px;">${result.description}</p>` : ''}
                <div style="background: rgba(102, 126, 234, 0.1); padding: 15px; border-radius: 12px; margin-bottom: 20px;">
                    <strong>📊 Tổng số câu hỏi: ${result.total_questions}</strong>
                </div>
                <div style="max-height: 500px; overflow-y: auto;">
                    ${result.questions.map((q, idx) => `
                        <div style="margin-bottom: 20px; padding: 15px; background: rgba(255,255,255,0.7); border-radius: 12px; border-left: 4px solid ${q.required ? '#ef4444' : '#667eea'};">
                            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                                <strong style="flex: 1;">${idx + 1}. ${q.question_text || 'Không có tiêu đề'}</strong>
                                ${q.required ? '<span style="color: #ef4444; font-size: 0.85rem;">* Bắt buộc</span>' : ''}
                            </div>
                            <div style="color: #666; font-size: 0.9rem; margin-top: 8px;">
                                ${questionTypeEmoji[q.type] || '❓'} <em>${questionTypeName[q.type] || q.type}</em>
                            </div>
                            ${q.options && q.options.length > 0 ? `
                                <div style="margin-top: 10px; padding: 10px; background: rgba(0,0,0,0.05); border-radius: 8px;">
                                    <strong style="font-size: 0.85rem;">Tùy chọn:</strong>
                                    <ul style="margin: 5px 0 0 0; padding-left: 20px;">
                                        ${q.options.map(opt => `<li style="font-size: 0.9rem;">${opt}</li>`).join('')}
                                    </ul>
                                </div>
                            ` : ''}
                        </div>
                    `).join('')}
                </div>
            `;
            modal.style.display = 'block';
            
        } else {
            showMessage(validateResult, `❌ ${result.detail || result.message || 'Không thể lấy câu hỏi'}`, 'error');
        }
        
    } catch (error) {
        showMessage(validateResult, `❌ Lỗi: ${error.message}`, 'error');
        console.error('Error fetching questions:', error);
    } finally {
        viewQuestionsBtn.disabled = false;
        viewQuestionsBtn.textContent = '📝 Xem Câu Hỏi';
    }
}

// ============= BULK SUBMIT HANDLERS =============
let bulkSubmitData = null;
let isBulkRunning = false;

function toggleBulkSubmitSection() {
    const section = document.getElementById('bulkSubmitSection');
    if (section.style.display === 'none' || !section.style.display) {
        section.style.display = 'block';
        section.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } else {
        section.style.display = 'none';
    }
}

async function handleBulkSubmit() {
    const formUrl = formUrlInput.value.trim();
    const count = parseInt(document.getElementById('submitCount').value);
    const delay = parseFloat(document.getElementById('submitDelay').value);
    
    if (!formUrl) {
        showMessage(validateResult, '⚠️ Vui lòng nhập URL Google Form', 'error');
        return;
    }
    
    if (count < 1 || count > 500) {
        alert('Số lần submit phải từ 1 đến 500');
        return;
    }
    
    if (delay < 0.5) {
        alert('Delay phải ít nhất 0.5 giây');
        return;
    }
    
    // Reset UI
    isBulkRunning = true;
    document.getElementById('startBulkBtn').style.display = 'none';
    document.getElementById('cancelBulkBtn').style.display = 'inline-block';
    document.getElementById('progressContainer').style.display = 'block';
    document.getElementById('bulkResults').style.display = 'none';
    
    document.getElementById('progressText').textContent = `0/${count}`;
    document.getElementById('progressPercent').textContent = '0%';
    document.getElementById('progressFill').style.width = '0%';
    document.getElementById('successCount').textContent = '0';
    document.getElementById('failCount').textContent = '0';
    document.getElementById('timeElapsed').textContent = '0s';
    
    const startTime = Date.now();
    
    try {
        showMessage(validateResult, `🔥 Đang bắt đầu submit ${count} lần...`, 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/bulk-submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                form_url: formUrl,
                count: count,
                delay: delay
            })
        });
        
        if (!isBulkRunning) {
            showMessage(validateResult, '⏹️ Đã dừng bulk submit', 'warning');
            return;
        }
        
        const result = await response.json();
        bulkSubmitData = result;
        
        if (response.ok) {
            // Update final progress
            document.getElementById('progressText').textContent = `${result.successful + result.failed}/${result.total_requested}`;
            document.getElementById('progressPercent').textContent = '100%';
            document.getElementById('progressFill').style.width = '100%';
            document.getElementById('successCount').textContent = result.successful;
            document.getElementById('failCount').textContent = result.failed;
            document.getElementById('timeElapsed').textContent = `${result.total_time}s`;
            
            // Show results
            showBulkResults(result);
            
            showMessage(validateResult, `✅ Hoàn thành! ${result.successful}/${result.total_requested} thành công`, 'success');
        } else {
            showMessage(validateResult, `❌ Lỗi: ${result.detail || result.message}`, 'error');
        }
        
    } catch (error) {
        showMessage(validateResult, `❌ Lỗi: ${error.message}`, 'error');
        console.error('Error bulk submitting:', error);
    } finally {
        isBulkRunning = false;
        document.getElementById('startBulkBtn').style.display = 'inline-block';
        document.getElementById('cancelBulkBtn').style.display = 'none';
    }
}

function cancelBulkSubmit() {
    isBulkRunning = false;
    document.getElementById('startBulkBtn').style.display = 'inline-block';
    document.getElementById('cancelBulkBtn').style.display = 'none';
    showMessage(validateResult, '⏹️ Đã dừng bulk submit', 'warning');
}

function showBulkResults(result) {
    const container = document.getElementById('bulkResultsContent');
    const resultsSection = document.getElementById('bulkResults');
    
    let html = `
        <div style="margin-bottom: 20px; padding: 15px; background: rgba(255,255,255,0.1); border-radius: 10px;">
            <h4 style="margin-bottom: 15px; color: white;">📈 Tổng quan</h4>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px;">
                <div style="text-align: center;">
                    <div style="font-size: 2rem; font-weight: bold; color: #10b981;">${result.successful}</div>
                    <div style="font-size: 0.9rem; opacity: 0.8;">Thành công</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 2rem; font-weight: bold; color: #ef4444;">${result.failed}</div>
                    <div style="font-size: 0.9rem; opacity: 0.8;">Thất bại</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 2rem; font-weight: bold; color: #f59e0b;">${result.total_time}s</div>
                    <div style="font-size: 0.9rem; opacity: 0.8;">Thời gian</div>
                </div>
            </div>
        </div>
        
        <div style="margin-bottom: 15px;">
            <h4 style="color: white; margin-bottom: 10px;">📝 Chi tiết submissions (hiển thị 20 đầu tiên):</h4>
        </div>
    `;
    
    // Show first 20 submissions
    const submissionsToShow = result.submissions.slice(0, 20);
    submissionsToShow.forEach(sub => {
        const icon = sub.success ? '✅' : '❌';
        const color = sub.success ? '#10b981' : '#ef4444';
        
        html += `
            <div style="margin-bottom: 10px; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 8px; border-left: 4px solid ${color};">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <strong>${icon} Submission #${sub.index}</strong>
                    <span style="opacity: 0.7; font-size: 0.85rem;">${new Date(sub.timestamp * 1000).toLocaleTimeString('vi-VN')}</span>
                </div>
                ${sub.error ? `<div style="color: #fca5a5; font-size: 0.9rem;">Lỗi: ${sub.error}</div>` : ''}
                ${sub.answers ? `<div style="font-size: 0.85rem; opacity: 0.8;">${Object.keys(sub.answers).length} câu trả lời</div>` : ''}
            </div>
        `;
    });
    
    if (result.submissions.length > 20) {
        html += `<div style="text-align: center; padding: 15px; opacity: 0.7;">... và ${result.submissions.length - 20} submissions khác</div>`;
    }
    
    container.innerHTML = html;
    resultsSection.style.display = 'block';
}

function exportToCSV() {
    if (!bulkSubmitData || !bulkSubmitData.submissions || bulkSubmitData.submissions.length === 0) {
        alert('Không có dữ liệu để export');
        return;
    }
    
    // Collect all unique question keys
    const allQuestions = new Set();
    bulkSubmitData.submissions.forEach(sub => {
        if (sub.answers) {
            Object.keys(sub.answers).forEach(q => allQuestions.add(q));
        }
    });
    
    const questionList = Array.from(allQuestions);
    
    // Build CSV header
    let csv = 'Submission,Status,Timestamp,' + questionList.map(q => `"${q}"`).join(',') + '\n';
    
    // Build CSV rows
    bulkSubmitData.submissions.forEach(sub => {
        const status = sub.success ? 'Success' : 'Failed';
        const timestamp = new Date(sub.timestamp * 1000).toLocaleString('vi-VN');
        
        let row = `${sub.index},"${status}","${timestamp}"`;
        
        questionList.forEach(question => {
            const answer = sub.answers && sub.answers[question] ? sub.answers[question] : '';
            const answerStr = Array.isArray(answer) ? answer.join('; ') : answer;
            row += `,"${String(answerStr).replace(/"/g, '""')}"`;
        });
        
        csv += row + '\n';
    });
    
    // Download CSV
    const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `google_form_data_${Date.now()}.csv`);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showMessage(validateResult, '✅ Đã export CSV thành công!', 'success');
}
