#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask AI问答系统 - 主应用文件
支持教师端管理控制台和学生端问答助手
"""

import os
import json
import time
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.urandom(24).hex()  # 用于session管理

# 配置文件路径
CONFIG_FILE = 'config.json'
LOGS_FILE = 'logs.json'

def load_config() -> Dict[str, Any]:
    """加载配置文件"""
    if not os.path.exists(CONFIG_FILE):
        # 创建默认配置
        default_config = {
            "api_url": "https://api.openai.com/v1/chat/completions",
            "api_key": "",
            "model_name": "gpt-3.5-turbo",
            "temperature": 0.7,
            "total_quota": 1000,
            "remaining_quota": 1000,
            "updated_at": datetime.now().isoformat()
        }
        save_config(default_config)
        return default_config
    
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        # 如果文件损坏，创建默认配置
        default_config = {
            "api_url": "https://api.openai.com/v1/chat/completions",
            "api_key": "",
            "model_name": "gpt-3.5-turbo",
            "temperature": 0.7,
            "total_quota": 1000,
            "remaining_quota": 1000,
            "updated_at": datetime.now().isoformat()
        }
        save_config(default_config)
        return default_config

def save_config(config: Dict[str, Any]) -> None:
    """保存配置文件"""
    config['updated_at'] = datetime.now().isoformat()
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def load_logs() -> List[Dict[str, Any]]:
    """加载日志文件"""
    if not os.path.exists(LOGS_FILE):
        return []
    
    try:
        with open(LOGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def save_logs(logs: List[Dict[str, Any]]) -> None:
    """保存日志文件，限制最大条数"""
    MAX_LOGS = 500  # 最大保留500条日志
    if len(logs) > MAX_LOGS:
        logs = logs[-MAX_LOGS:]
    
    with open(LOGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)

def add_log(question: str, answer: str) -> None:
    """添加新的日志记录"""
    logs = load_logs()
    new_id = max([log.get('id', 0) for log in logs], default=0) + 1
    
    new_log = {
        "id": new_id,
        "question": question,
        "answer": answer,
        "timestamp": datetime.now().isoformat()
    }
    
    logs.append(new_log)
    save_logs(logs)

def call_ai_api(question: str, history: List[Dict[str, str]] = None) -> str:
    """调用AI API获取回答"""
    config = load_config()
    
    if not config.get('api_key'):
        return "错误：未配置API密钥，请联系教师配置。"
    
    if not config.get('api_url'):
        return "错误：未配置API地址，请联系教师配置。"
    
    # 构建请求数据
    messages = []
    
    # 添加上下文历史
    if history:
        for msg in history[-10:]:  # 最多保留10轮历史
            if msg.get('role') == 'user':
                messages.append({"role": "user", "content": msg.get('content', '')})
            elif msg.get('role') == 'assistant':
                messages.append({"role": "assistant", "content": msg.get('content', '')})
    
    # 添加当前问题
    messages.append({"role": "user", "content": question})
    
    request_data = {
        "model": config.get('model_name', 'gpt-3.5-turbo'),
        "messages": messages,
        "temperature": config.get('temperature', 0.7),
        "max_tokens": 2000
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {config.get('api_key')}"
    }
    
    try:
        import requests
        response = requests.post(
            config.get('api_url'),
            headers=headers,
            json=request_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"API调用失败 (状态码: {response.status_code}): {response.text}"
            
    except requests.exceptions.RequestException as e:
        return f"网络请求错误: {str(e)}"
    except Exception as e:
        return f"处理错误: {str(e)}"

# ==================== 路由定义 ====================

@app.route('/')
def index():
    """学生端首页"""
    config = load_config()
    return render_template('student.html', 
                         remaining_quota=config.get('remaining_quota', 0))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """教师端登录页面"""
    if request.method == 'POST':
        password = request.form.get('password', '')
        config = load_config()
        admin_password = config.get('admin_password', 'admin123')
        
        if password == admin_password:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='密码错误')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """教师端登出"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

def admin_required(f):
    """教师端路由装饰器，要求登录"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin')
@admin_required
def admin_dashboard():
    """教师端管理页面"""
    config = load_config()
    logs = load_logs()
    # 按时间倒序排列
    logs_sorted = sorted(logs, key=lambda x: x.get('timestamp', ''), reverse=True)
    return render_template('admin.html', 
                         config=config, 
                         logs=logs_sorted)

@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    """处理配置的API"""
    if request.method == 'GET':
        config = load_config()
        return jsonify(config)
    
    elif request.method == 'POST':
        data = request.json
        config = load_config()
        
        # 更新配置
        for key in ['api_url', 'api_key', 'model_name', 'temperature', 'total_quota']:
            if key in data:
                config[key] = data[key]
        
        # 如果修改了总配额，可以选择重置剩余配额
        if 'total_quota' in data and data.get('reset_remaining', False):
            config['remaining_quota'] = data['total_quota']
        
        save_config(config)
        return jsonify({"status": "success", "message": "配置已更新"})

@app.route('/api/quota/reset', methods=['POST'])
def reset_quota():
    """重置剩余配额"""
    config = load_config()
    config['remaining_quota'] = config['total_quota']
    save_config(config)
    return jsonify({"status": "success", "message": "剩余配额已重置"})

@app.route('/api/chat', methods=['POST'])
def chat():
    """处理学生提问"""
    data = request.json
    question = data.get('question', '').strip()
    history = data.get('history', [])
    
    if not question:
        return jsonify({"error": "问题不能为空"}), 400
    
    config = load_config()
    
    # 检查剩余配额
    if config.get('remaining_quota', 0) <= 0:
        return jsonify({"error": "剩余次数不足，请联系教师增加额度"}), 403
    
    # 调用AI API
    answer = call_ai_api(question, history)
    
    # 保存日志
    add_log(question, answer)
    
    # 减少剩余配额
    config['remaining_quota'] -= 1
    save_config(config)
    
    return jsonify({
        "answer": answer,
        "remaining_quota": config['remaining_quota']
    })

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """获取日志（支持搜索）"""
    logs = load_logs()
    
    # 获取查询参数
    keyword = request.args.get('keyword', '').strip()
    date_from = request.args.get('date_from', '').strip()
    date_to = request.args.get('date_to', '').strip()
    limit = request.args.get('limit', type=int)
    
    # 按时间倒序排列
    logs_sorted = sorted(logs, key=lambda x: x.get('timestamp', ''), reverse=True)
    
    # 应用过滤条件
    filtered_logs = logs_sorted
    
    # 关键词过滤
    if keyword:
        keyword_lower = keyword.lower()
        filtered_logs = [
            log for log in filtered_logs
            if keyword_lower in log.get('question', '').lower() or
               keyword_lower in log.get('answer', '').lower()
        ]
    
    # 日期范围过滤
    if date_from:
        try:
            from_date = datetime.fromisoformat(date_from.replace('Z', '+00:00')).date()
            filtered_logs = [
                log for log in filtered_logs
                if datetime.fromisoformat(log.get('timestamp', '').replace('Z', '+00:00')).date() >= from_date
            ]
        except (ValueError, TypeError):
            pass
    
    if date_to:
        try:
            to_date = datetime.fromisoformat(date_to.replace('Z', '+00:00')).date()
            filtered_logs = [
                log for log in filtered_logs
                if datetime.fromisoformat(log.get('timestamp', '').replace('Z', '+00:00')).date() <= to_date
            ]
        except (ValueError, TypeError):
            pass
    
    # 限制返回数量
    if limit and limit > 0:
        filtered_logs = filtered_logs[:limit]
    
    return jsonify(filtered_logs)

@app.route('/api/logs/export', methods=['GET'])
def export_logs():
    """导出日志为CSV"""
    logs = load_logs()
    
    # 构建CSV内容
    csv_lines = ['ID,问题,回答,时间']
    for log in logs:
        # 转义CSV中的特殊字符
        question = str(log.get('question', '')).replace('"', '""')
        answer = str(log.get('answer', '')).replace('"', '""')
        timestamp = log.get('timestamp', '')
        
        csv_lines.append(f'{log.get("id", "")},"{question}","{answer}","{timestamp}"')
    
    csv_content = '\n'.join(csv_lines)
    
    from flask import make_response
    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = 'attachment; filename=logs.csv'
    return response

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    config = load_config()
    logs = load_logs()
    
    # 计算今日使用量
    today = datetime.now().date().isoformat()
    today_logs = [log for log in logs if log.get('timestamp', '').startswith(today)]
    
    return jsonify({
        "total_quota": config.get('total_quota', 0),
        "remaining_quota": config.get('remaining_quota', 0),
        "used_quota": config.get('total_quota', 0) - config.get('remaining_quota', 0),
        "total_logs": len(logs),
        "today_logs": len(today_logs)
    })

if __name__ == '__main__':
    # 确保模板目录存在
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # 初始化配置文件
    load_config()
    
    app.run(debug=True, host='0.0.0.0', port=7878)