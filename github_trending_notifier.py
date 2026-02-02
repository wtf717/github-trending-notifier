#!/usr/bin/env python3
"""
GitHub 每日热门项目邮件通知脚本
功能：获取GitHub Trending项目，整理后定时发送到邮箱
"""

import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, timezone
import pytz
from typing import List, Dict
import os


# ========== 配置区 ==========
# 优先从环境变量读取，否则使用默认值（用于本地测试）
EMAIL_CONFIG = {
    'sender': os.getenv('SENDER_EMAIL', '1973474284@qq.com'),      # 发件人邮箱
    'password': os.getenv('EMAIL_PASSWORD', 'ymmbuvyobqljdbgb'),  # QQ邮箱授权码
    'receiver': os.getenv('RECEIVER_EMAIL', '1973474284@qq.com'),      # 收件人邮箱
    'smtp_server': 'smtp.qq.com',
    'smtp_port': 465
}

# GitHub Trending 配置
GITHUB_CONFIG = {
    'trending_url': 'https://github.com/trending',
    'api_url': 'https://api.github.com/search/repositories',
    'language': '',  # 留空表示所有语言，如指定可改为 'python', 'javascript' 等
    'since': 'daily',  # daily, weekly, monthly
    'limit': 10  # 返回项目数量
}


def get_github_trending() -> List[Dict]:
    """
    获取GitHub热门项目
    由于GitHub没有官方的trending API，我们使用search API按近期活跃度排序
    """
    beijing_tz = pytz.timezone('Asia/Shanghai')
    yesterday = (datetime.now(beijing_tz) - timedelta(days=1)).strftime('%Y-%m-%d')

    params = {
        'q': f'created:>={yesterday}',
        'sort': 'stars',
        'order': 'desc',
        'per_page': GITHUB_CONFIG['limit']
    }

    if GITHUB_CONFIG['language']:
        params['q'] = f'language:{GITHUB_CONFIG["language"]} ' + params['q']

    try:
        response = requests.get(GITHUB_CONFIG['api_url'], params=params, timeout=30)
        response.raise_for_status()
        return response.json().get('items', [])
    except requests.RequestException as e:
        print(f"获取GitHub数据失败: {e}")
        return []


def format_trending_email(repos: List[Dict]) -> str:
    """
    格式化邮件内容
    """
    beijing_tz = pytz.timezone('Asia/Shanghai')
    today = datetime.now(beijing_tz).strftime('%Y年%m月%d日')

    if not repos:
        return f"""
GitHub 热门项目日报 - {today}

抱歉，今日未能获取到热门项目数据，可能是API限制或网络问题。

您可以手动查看：https://github.com/trending
"""

    content = f"""
<h2>GitHub 热门项目日报 - {today}</h2>
<p>以下是根据昨日活跃度排序的前 {len(repos)} 个热门项目：</p>
<hr>
"""

    for idx, repo in enumerate(repos, 1):
        name = repo.get('full_name', 'N/A')
        description = repo.get('description', '暂无描述')
        stars = repo.get('stargazers_count', 0)
        language = repo.get('language', 'N/A')
        url = repo.get('html_url', '')
        created_at = repo.get('created_at', '')[:10]

        content += f"""
<h3>{idx}. {name} ⭐ {stars}</h3>
<p><strong>语言:</strong> {language} | <strong>创建日期:</strong> {created_at}</p>
<p><strong>描述:</strong> {description}</p>
<p><strong>链接:</strong> <a href="{url}">{url}</a></p>
<hr>
"""

    content += """
<p style="color: #888; font-size: 12px;">
本邮件由GitHub Trending通知脚本自动发送<br>
如有问题，请检查脚本配置或联系开发者
</p>
"""

    return content


def send_email(subject: str, html_content: str) -> bool:
    """
    发送邮件
    """
    try:
        msg = MIMEMultipart('alternative')
        msg['From'] = EMAIL_CONFIG['sender']
        msg['To'] = EMAIL_CONFIG['receiver']
        msg['Subject'] = subject

        msg.attach(MIMEText(html_content, 'html', 'utf-8'))

        with smtplib.SMTP_SSL(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
            server.login(EMAIL_CONFIG['sender'], EMAIL_CONFIG['password'])
            server.send_message(msg)

        print(f"邮件发送成功: {subject}")
        return True

    except Exception as e:
        print(f"邮件发送失败: {e}")
        return False


def main():
    """主函数"""
    print(f"[{datetime.now()}] 开始获取GitHub热门项目...")

    # 获取热门项目
    repos = get_github_trending()
    print(f"获取到 {len(repos)} 个热门项目")

    # 格式化邮件
    email_content = format_trending_email(repos)

    # 发送邮件
    beijing_tz = pytz.timezone('Asia/Shanghai')
    today = datetime.now(beijing_tz).strftime('%Y年%m月%d日')
    subject = f"GitHub 热门项目日报 - {today}"

    if send_email(subject, email_content):
        print("邮件发送完成！")
    else:
        print("邮件发送失败！")


if __name__ == '__main__':
    main()
