# GitHub 热门项目每日邮件通知

每天自动获取 GitHub 热门项目，整理后发送到邮箱。

## 功能特性

- 每日自动获取 GitHub 热门项目
- 整理项目信息（名称、描述、星标数、语言等）
- HTML 格式邮件，美观易读
- 支持自定义语言过滤

## 使用方法

### 方式一：GitHub Actions（推荐，免费）

#### 1. 准备 QQ 邮箱授权码

1. 登录 QQ 邮箱网页版
2. 进入 **设置** → **账户**
3. 找到 **POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务**
4. 开启 **IMAP/SMTP服务**
5. 生成 **授权码**（不是登录密码）

#### 2. 创建 GitHub 私有仓库

1. 在 GitHub 创建一个新的私有仓库
2. 上传 `github_trending_notifier.py` 和 `requirements.txt`
3. 在仓库中创建 `.github/workflows/github-trending.yml` 目录结构
4. 将提供的 `.github.workflows.github-trending.yml` 内容复制到该文件

#### 3. 配置 GitHub Secrets

1. 进入仓库 **Settings** → **Secrets and variables** → **Actions**
2. 点击 **New repository secret**，添加以下密钥：

   | Secret 名称 | 值 |
   |-------------|-----|
   | `SENDER_EMAIL` | 你的 QQ 邮箱地址 |
   | `EMAIL_PASSWORD` | QQ 邮箱授权码 |
   | `RECEIVER_EMAIL` | `1973474284@qq.com` |

#### 4. 启用定时任务

代码中的 cron 表达式 `0 1 * * *` 表示 UTC 时间每天 1 点，对应北京时间每天 9 点。

### 方式二：服务器 Crontab

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 修改脚本配置

编辑 `github_trending_notifier.py`，填写你的邮箱和授权码：

```python
EMAIL_CONFIG = {
    'sender': 'your_email@qq.com',      # 改为你的QQ邮箱
    'password': 'your_authorization_code',  # 改为你的授权码
    'receiver': '1973474284@qq.com',
    ...
}
```

#### 3. 测试脚本

```bash
python github_trending_notifier.py
```

#### 4. 设置定时任务

编辑 crontab：

```bash
crontab -e
```

添加以下行（每天北京时间 9 点执行）：

```
0 9 * * * cd /path/to/your/script && /usr/bin/python3 github_trending_notifier.py >> /tmp/github_trending.log 2>&1
```

### 方式三：本地运行

如果你的电脑 24 小时开机，也可以在本地运行，参考方式二的步骤。

## 配置说明

### 修改发送的项目数量

在 `GITHUB_CONFIG` 中修改 `limit` 值：

```python
GITHUB_CONFIG = {
    ...
    'limit': 10  # 改为你想要的数量
}
```

### 指定编程语言

在 `GITHUB_CONFIG` 中修改 `language` 值：

```python
GITHUB_CONFIG = {
    ...
    'language': 'python'  # 如：python, javascript, go, rust 等
}
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `github_trending_notifier.py` | 主程序脚本 |
| `requirements.txt` | Python 依赖 |
| `.github.workflows.github-trending.yml` | GitHub Actions 配置示例 |

## 常见问题

### Q: 没有收到邮件？
A: 检查以下几点：
1. QQ 邮箱授权码是否正确
2. GitHub Secrets 是否配置正确
3. 查看脚本运行日志（GitHub Actions 可在 Actions 页面查看）

### Q: 邮件内容为空？
A: 可能是 GitHub API 限流或网络问题，可以手动运行脚本测试。

### Q: GitHub Actions 免费额度？
A: 公开仓库无限额，私有仓库每月 2000 分钟。
