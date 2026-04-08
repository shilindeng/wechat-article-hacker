# WeChat Article Hacker

微信公众号爆款文章创作助手 - 爆款采集、基因拆解、洗稿引擎、一键排版发布

## 功能特性

### 1. 爆款采集
- 支持微信公众号文章搜索和全文提取
- 支持微博、小红书、Twitter等平台内容采集
- 基于Agent-Reach和Exa搜索引擎

### 2. 基因拆解
- 爆款潜力评分系统（6维度100分）
  - 标题（25分）
  - 开头（15分）
  - 信息密度（20分）
  - 情绪（15分）
  - 结构（10分）
  - 传播力（15分）

### 3. 洗稿引擎
- 中度洗稿（相似度40-60%）
- 重度洗稿（相似度20-40%）
- 保留情绪钩子和核心观点
- 支持AI/互联网等领域

### 4. 一键排版发布
- 8种主题风格
  - classic - 经典红（情感、生活）
  - tech - 科技蓝（技术、互联网）
  - business - 商务灰（职场、财经）
  - fresh - 清新绿（健康、教育）
  - gold - 高端金（奢侈品、消费）
  - pink - 少女粉（女性、时尚）
  - dark - 暗黑系（游戏、潮流）
  - orange - 活力橙（运动、美食）
- 微信公众号草稿箱发布
- 封面图上传支持

## 安装

```bash
# 克隆仓库
git clone https://github.com/shilin/wechat-article-hacker.git
cd wechat-article-hacker

# 安装到Hermes Agent
cp -r . ~/.hermes/skills/content-creation/wechat-article-hacker/
```

## 使用方法

### 基本使用

```bash
# 排版文章
python scripts/wechat_formatter.py -i article.md --theme tech

# 查看所有主题
python scripts/wechat_formatter.py --list-themes

# 发布到草稿箱
python scripts/wechat_formatter.py -i article.md --publish --title "标题" --theme tech
```

### 一键流水线

```bash
# 采集→拆解→洗稿→评分→输出
python scripts/hotspot_pipeline.py --source "文章URL" --level heavy
```

## 目录结构

```
wechat-article-hacker/
├── SKILL.md              # 技能主文档
├── README.md             # 说明文档
├── templates/            # 平台模板
│   ├── wechat.md
│   ├── xiaohongshu.md
│   ├── zhihu.md
│   └── douyin.txt
├── scripts/              # 自动化脚本
│   ├── wechat_formatter.py    # 排版脚本
│   └── hotspot_pipeline.py   # 一键流水线
└── references/          # 参考资料
    ├── hot_accounts.json      # 23个头部公众号数据
    ├── hot_ai_articles_2024.md
    ├── hot_ai_articles_2025.md
    └── hot_articles_analysis.md
```

## 配置

### 微信公众号配置

在 `~/.hermes/wechat.env` 中设置：

```
WECHAT_APP_ID=wxb920d1f176a6318f
WECHAT_APP_SECRET=your_app_secret
```

## 爆款标题公式

| 类型 | 公式 | 示例 |
|------|------|------|
| 数字式 | X个方法，让你XXX | 5个AI工具，让我效率翻倍 |
| 悬念式 | 真相，99%不知道 | DeepSeek的真相，开源圈不知道 |
| 对比式 | 会用vs不会用 | 用AI的人 vs 不用AI的人 |
| 痛点式 | 为什么你总是XXX？ | 为什么你用ChatGPT总得不到好结果？ |
| 情绪式 | 看完泪目了 | 看完泪目了，AI太强了 |

## 2025年AI热点

1. DeepSeek-R1开源风暴
2. AI Agent失控案例
3. OpenAI开源模型
4. 国产AI应用爆发（Kimi、豆包）
5. AI取代人类工作

## 许可证

MIT License

## 作者

shilin
