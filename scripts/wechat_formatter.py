#!/usr/bin/env python3
"""
微信公众号文章排版工具
功能：Markdown → 微信公众号兼容 HTML + 可选发布到草稿箱

用法：
    python wechat_formatter.py --input article.md --output formatted.html
    python wechat_formatter.py --input article.md --publish --title "标题"
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

# ============================================================
# 多主题配置
# ============================================================

THEMES = {
    "classic": {
        "name": "经典红",
        "desc": "温暖活泼，适合情感、生活类文章",
        "primary": "#FF6B6B",
        "light": "#FFF5F5",
        "mid": "#FFEBEB",
        "text": "#333",
        "bg": "#f8f9fa",
    },
    "tech": {
        "name": "科技蓝",
        "desc": "专业科技感，适合技术、互联网文章",
        "primary": "#2D7AFB",
        "light": "#EBF3FF",
        "mid": "#D6E7FF",
        "text": "#1a1a1a",
        "bg": "#f5f7fa",
    },
    "business": {
        "name": "商务灰",
        "desc": "稳重专业，适合职场、财经文章",
        "primary": "#4A5568",
        "light": "#F7FAFC",
        "mid": "#EDF2F7",
        "text": "#2D3748",
        "bg": "#f7fafc",
    },
    "fresh": {
        "name": "清新绿",
        "desc": "自然舒适，适合健康、教育文章",
        "primary": "#48BB78",
        "light": "#F0FFF4",
        "mid": "#C6F6D5",
        "text": "#2D3748",
        "bg": "#f7fff7",
    },
    "gold": {
        "name": "高端金",
        "desc": "奢华品质感，适合奢侈品、消费文章",
        "primary": "#B7791F",
        "light": "#FFFFF0",
        "mid": "#FAF089",
        "text": "#1A202C",
        "bg": "#FFFAF0",
    },
    "pink": {
        "name": "少女粉",
        "desc": "可爱温馨，适合女性、时尚文章",
        "primary": "#ED64A6",
        "light": "#FFF5F7",
        "mid": "#FED7E2",
        "text": "#2D3748",
        "bg": "#FFF5F7",
    },
    "dark": {
        "name": "暗黑系",
        "desc": "酷炫科技，适合游戏、潮流文章",
        "primary": "#9F7AEA",
        "light": "#2D3748",
        "mid": "#4A5568",
        "text": "#E2E8F0",
        "bg": "#1A202C",
    },
    "orange": {
        "name": "活力橙",
        "desc": "热情活力，适合运动、美食文章",
        "primary": "#ED8936",
        "light": "#FFFAF0",
        "mid": "#FEEBC8",
        "text": "#2D3748",
        "bg": "#FFFAF0",
    },
}


def generate_styles(theme_name: str) -> dict:
    """根据主题生成样式配置"""
    t = THEMES.get(theme_name, THEMES["classic"])
    p, l, m = t["primary"], t["light"], t["mid"]
    tx, bg = t["text"], t["bg"]
    is_dark = theme_name == "dark"
    
    if is_dark:
        return {
            "h1_style": f"font-size: 24px; font-weight: bold; color: #E2E8F0; text-align: center; margin: 20px 0; padding: 10px 0; border-bottom: 2px solid {p};",
            "h2_style": f"font-size: 20px; font-weight: bold; color: #E2E8F0; margin: 25px 0 15px 0; padding-left: 10px; border-left: 4px solid {p};",
            "h3_style": "font-size: 17px; font-weight: bold; color: #CBD5E0; margin: 20px 0 10px 0;",
            "p_style": "font-size: 16px; color: #CBD5E0; line-height: 1.8; margin: 12px 0; text-align: justify;",
            "blockquote_style": f"background: linear-gradient(135deg, {l} 0%, {m} 100%); border-left: 4px solid {p}; padding: 15px 20px; margin: 15px 0; font-size: 15px; color: #CBD5E0; border-radius: 0 8px 8px 0;",
            "code_block_style": f"background: #2D3748; padding: 15px; margin: 15px 0; border-radius: 8px; font-family: Monaco,Menlo,monospace; font-size: 14px; color: #E2E8F0; overflow-x: auto; border: 1px solid {m};",
            "code_inline_style": f"background: #2D3748; color: {p}; padding: 2px 6px; border-radius: 4px; font-family: Monaco,Menlo,monospace; font-size: 14px;",
            "ul_style": "font-size: 16px; color: #CBD5E0; line-height: 1.8; margin: 12px 0; padding-left: 25px;",
            "li_style": "margin: 8px 0;",
            "table_style": "width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 15px;",
            "th_style": f"background: {p}; color: #fff; padding: 12px; font-weight: bold; text-align: left;",
            "td_style": f"border: 1px solid {m}; padding: 10px; background: #2D3748;",
            "strong_style": f"color: {p}; font-weight: bold;",
            "em_style": "color: #A0AEC0; font-style: italic;",
            "hr_style": f"border: none; height: 1px; background: linear-gradient(to right, transparent, {p}, transparent); margin: 30px 0;",
            "img_style": "max-width: 100%; height: auto; margin: 15px 0; border-radius: 8px;",
            "a_style": f"color: {p}; text-decoration: none; border-bottom: 1px dashed {p};",
        }
    
    return {
        "h1_style": f"font-size: 24px; font-weight: bold; color: {tx}; text-align: center; margin: 20px 0; padding: 10px 0; border-bottom: 2px solid {p};",
        "h2_style": f"font-size: 20px; font-weight: bold; color: {tx}; margin: 25px 0 15px 0; padding-left: 10px; border-left: 4px solid {p};",
        "h3_style": f"font-size: 17px; font-weight: bold; color: {tx}; margin: 20px 0 10px 0;",
        "p_style": f"font-size: 16px; color: {tx}; line-height: 1.8; margin: 12px 0; text-align: justify; letter-spacing: 0.5px;",
        "blockquote_style": f"background: linear-gradient(135deg, {l} 0%, {m} 100%); border-left: 4px solid {p}; padding: 15px 20px; margin: 15px 0; font-size: 15px; color: #666; border-radius: 0 8px 8px 0;",
        "code_block_style": f"background: {bg}; padding: 15px; margin: 15px 0; border-radius: 8px; font-family: Monaco,Menlo,monospace; font-size: 14px; color: {tx}; overflow-x: auto; border: 1px solid {m}40;",
        "code_inline_style": f"background: {l}; color: {p}; padding: 2px 6px; border-radius: 4px; font-family: Monaco,Menlo,monospace; font-size: 14px;",
        "ul_style": f"font-size: 16px; color: {tx}; line-height: 1.8; margin: 12px 0; padding-left: 25px;",
        "li_style": "margin: 8px 0;",
        "table_style": "width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 15px;",
        "th_style": f"background: {p}; color: #fff; padding: 12px; font-weight: bold; text-align: left;",
        "td_style": "border: 1px solid #eee; padding: 10px; background: #fff;",
        "strong_style": f"color: {p}; font-weight: bold;",
        "em_style": "color: #666; font-style: italic;",
        "hr_style": f"border: none; height: 1px; background: linear-gradient(to right, transparent, {p}, transparent); margin: 30px 0;",
        "img_style": "max-width: 100%; height: auto; margin: 15px 0; border-radius: 8px;",
        "a_style": f"color: {p}; text-decoration: none; border-bottom: 1px dashed {p};",
    }


def list_themes():
    """列出所有可用主题"""
    print("\n可用主题：")
    print("-" * 55)
    for k, t in THEMES.items():
        print(f"  {k:10} | {t['name']:8} | {t['desc']}")
    print("-" * 55)
    print(f"\n示例: python wechat_formatter.py -i article.md --theme tech\n")


# 兼容旧版
WECHAT_STYLES = generate_styles("classic")


class WechatFormatter:
    """Markdown 到微信公众号 HTML 转换器（支持多主题）"""
    
    def __init__(self, theme: str = "classic"):
        self.theme = theme
        self.styles = generate_styles(theme)
        self.html = []
    
    def format(self, markdown_text: str) -> str:
        """将 Markdown 转换为微信公众号兼容的 HTML"""
        self.html = []
        
        # 预处理
        lines = markdown_text.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # 跳过空行
            if not line.strip():
                i += 1
                continue
            
            # 处理代码块
            if line.strip().startswith('```'):
                code_block, i = self._extract_code_block(lines, i)
                self.html.append(self._format_code_block(code_block))
                continue
            
            # 处理表格
            if '|' in line and line.count('|') >= 2:
                table_lines, i = self._extract_table(lines, i)
                self.html.append(self._format_table(table_lines))
                continue
            
            # 处理标题
            if line.startswith('#'):
                self.html.append(self._format_heading(line))
                i += 1
                continue
            
            # 处理分隔线
            if line.strip() == '---':
                self.html.append(self._format_hr())
                i += 1
                continue
            
            # 处理引用块
            if line.startswith('>'):
                self.html.append(self._format_blockquote(line))
                i += 1
                continue
            
            # 处理无序列表
            if line.startswith('- ') or line.startswith('* '):
                list_lines, i = self._extract_list(lines, i)
                self.html.append(self._format_list(list_lines))
                continue
            
            # 处理普通段落
            self.html.append(self._format_paragraph(line))
            i += 1
        
        return self._wrap_html('\n'.join(self.html))
    
    def _extract_code_block(self, lines: list, start: int) -> tuple:
        """提取代码块内容"""
        code_lines = []
        i = start + 1
        while i < len(lines) and not lines[i].strip().startswith('```'):
            code_lines.append(lines[i])
            i += 1
        return '\n'.join(code_lines), i + 1
    
    def _extract_table(self, lines: list, start: int) -> tuple:
        """提取表格内容"""
        table_lines = []
        i = start
        while i < len(lines) and '|' in lines[i]:
            table_lines.append(lines[i])
            i += 1
        return table_lines, i
    
    def _extract_list(self, lines: list, start: int) -> tuple:
        """提取列表内容"""
        list_lines = []
        i = start
        while i < len(lines) and (lines[i].startswith('- ') or lines[i].startswith('* ') or lines[i].startswith('  ')):
            list_lines.append(lines[i])
            i += 1
        return list_lines, i
    
    def _format_heading(self, line: str) -> str:
        """格式化标题"""
        if line.startswith('###'):
            text = line.replace('###', '').strip()
            return f'<h3 style="{self.styles["h3_style"]}">{text}</h3>'
        elif line.startswith('##'):
            text = line.replace('##', '').strip()
            return f'<h2 style="{self.styles["h2_style"]}">{text}</h2>'
        elif line.startswith('#'):
            text = line.replace('#', '').strip()
            return f'<h1 style="{self.styles["h1_style"]}">{text}</h1>'
        return ''
    
    def _format_paragraph(self, line: str) -> str:
        """格式化段落"""
        text = self._process_inline_formatting(line)
        return f'<p style="{self.styles["p_style"]}">{text}</p>'
    
    def _format_blockquote(self, line: str) -> str:
        """格式化引用块"""
        text = line.replace('>', '').strip()
        text = self._process_inline_formatting(text)
        return f'<blockquote style="{self.styles["blockquote_style"]}">{text}</blockquote>'
    
    def _format_code_block(self, code: str) -> str:
        """格式化代码块"""
        escaped_code = self._escape_html(code)
        return f'<pre style="{self.styles["code_block_style"]}"><code>{escaped_code}</code></pre>'
    
    def _format_list(self, lines: list) -> str:
        """格式化列表"""
        items = []
        for line in lines:
            if line.startswith('- ') or line.startswith('* '):
                text = line[2:].strip()
                text = self._process_inline_formatting(text)
                items.append(f'<li style="{self.styles["li_style"]}">{text}</li>')
        items_html = '\n'.join(items)
        return f'<ul style="{self.styles["ul_style"]}">\n{items_html}\n</ul>'
    
    def _format_table(self, lines: list) -> str:
        """格式化表格"""
        if len(lines) < 2:
            return ''
        
        # 解析表头
        headers = [cell.strip() for cell in lines[0].split('|') if cell.strip()]
        
        # 跳过分隔行
        data_lines = lines[2:] if len(lines) > 2 else []
        
        # 构建表格 HTML
        html = [f'<table style="{self.styles["table_style"]}">']
        
        # 表头
        html.append('<tr>')
        for h in headers:
            html.append(f'<th style="{self.styles["th_style"]}">{h}</th>')
        html.append('</tr>')
        
        # 表体
        for line in data_lines:
            cells = [cell.strip() for cell in line.split('|') if cell.strip()]
            html.append('<tr>')
            for cell in cells:
                html.append(f'<td style="{self.styles["td_style"]}">{cell}</td>')
            html.append('</tr>')
        
        html.append('</table>')
        return '\n'.join(html)
    
    def _format_hr(self) -> str:
        """格式化分隔线"""
        return f'<hr style="{self.styles["hr_style"]}">'
    
    def _process_inline_formatting(self, text: str) -> str:
        """处理行内格式（加粗、斜体、代码、链接）"""
        # 处理加粗 **text**
        text = re.sub(r'\*\*(.+?)\*\*', 
                      f'<strong style="{self.styles["strong_style"]}">\\1</strong>', text)
        
        # 处理斜体 *text*
        text = re.sub(r'\*(.+?)\*', 
                      f'<em style="{self.styles["em_style"]}">\\1</em>', text)
        
        # 处理行内代码 `code`
        text = re.sub(r'`(.+?)`', 
                      f'<code style="{self.styles["code_inline_style"]}">\\1</code>', text)
        
        # 处理链接 [text](url)
        text = re.sub(r'\[(.+?)\]\((.+?)\)', 
                      f'<a href="\\2" style="{self.styles["a_style"]}">\\1</a>', text)
        
        return text
    
    def _escape_html(self, text: str) -> str:
        """转义 HTML 特殊字符"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))
    
    def _wrap_html(self, content: str) -> str:
        """包装完整的 HTML 文档"""
        return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>微信公众号文章</title>
</head>
<body style="background: #fff; padding: 20px; max-width: 680px; margin: 0 auto;">
{content}
</body>
</html>'''


class WechatPublisher:
    """微信公众号发布器（草稿箱）"""
    
    def __init__(self, app_id: str = None, app_secret: str = None):
        self.app_id = app_id or os.getenv('WECHAT_APP_ID')
        self.app_secret = app_secret or os.getenv('WECHAT_APP_SECRET')
        self.access_token = None
    
    def get_access_token(self) -> str:
        """获取 access_token"""
        import requests
        
        if not self.app_id or not self.app_secret:
            raise ValueError("需要配置 WECHAT_APP_ID 和 WECHAT_APP_SECRET")
        
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.app_id}&secret={self.app_secret}"
        response = requests.get(url)
        data = response.json()
        
        if 'access_token' in data:
            self.access_token = data['access_token']
            return self.access_token
        else:
            raise Exception(f"获取 access_token 失败: {data}")
    
    def create_draft(self, title: str, content: str, author: str = "", 
                     thumb_media_id: str = None, digest: str = None) -> dict:
        """创建草稿"""
        import requests
        
        if not self.access_token:
            self.get_access_token()
        
        # 构建文章数据
        articles = [{
            "title": title,
            "author": author,
            "content": content,
            "need_open_comment": 1,
            "only_fans_can_comment": 0
        }]
        
        if thumb_media_id:
            articles[0]["thumb_media_id"] = thumb_media_id
        
        if digest:
            articles[0]["digest"] = digest
        
        # 添加封面图
        if not thumb_media_id:
            articles[0]["content_source_url"] = ""
        
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"
        # 必须使用 ensure_ascii=False 编码，否则中文标题会报错 45003
        response = requests.post(
            url,
            data=json.dumps({"articles": articles}, ensure_ascii=False).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        return response.json()


def format_article(input_file: str, output_file: str = None, theme: str = "classic") -> str:
    """格式化文章"""
    formatter = WechatFormatter(theme=theme)
    
    # 读取 Markdown 文件
    with open(input_file, 'r', encoding='utf-8') as f:
        markdown_text = f.read()
    
    # 转换为 HTML
    html = formatter.format(markdown_text)
    
    # 输出文件
    if not output_file:
        output_file = input_file.replace('.md', f'_{theme}.html')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ 排版完成：{output_file}")
    return output_file


def publish_article(input_file: str, title: str, author: str = "", theme: str = "classic") -> dict:
    """发布文章到草稿箱"""
    # 先格式化
    formatter = WechatFormatter(theme=theme)
    
    with open(input_file, 'r', encoding='utf-8') as f:
        markdown_text = f.read()
    
    content = formatter.format(markdown_text)
    
    # 发布到草稿箱
    publisher = WechatPublisher()
    result = publisher.create_draft(title=title, content=content, author=author)
    
    return result


def main():
    parser = argparse.ArgumentParser(description='微信公众号文章排版发布工具（支持多主题）')
    parser.add_argument('--input', '-i', help='输入的 Markdown 文件')
    parser.add_argument('--output', '-o', help='输出的 HTML 文件')
    parser.add_argument('--theme', choices=list(THEMES.keys()), default='classic',
                        help='排版主题（默认: classic）')
    parser.add_argument('--list-themes', action='store_true', help='列出所有可用主题')
    parser.add_argument('--publish', '-p', action='store_true', help='发布到草稿箱')
    parser.add_argument('--title', '-t', help='文章标题（发布时需要）')
    parser.add_argument('--author', '-a', default='', help='作者名称')
    
    args = parser.parse_args()
    
    # 列出主题
    if args.list_themes:
        list_themes()
        return
    
    if not args.input:
        parser.error("需要指定 --input 参数，或使用 --list-themes 查看帮助")
    
    # 格式化
    output_file = format_article(args.input, args.output, args.theme)
    
    # 发布（可选）
    if args.publish:
        if not args.title:
            print("❌ 发布时需要指定 --title 参数")
            sys.exit(1)
        
        print(f"\n正在发布到微信公众号草稿箱（主题: {args.theme}）...")
        result = publish_article(args.input, args.title, args.author, args.theme)
        
        if 'media_id' in result:
            print(f"✅ 发布成功！草稿 media_id: {result['media_id']}")
        else:
            print(f"❌ 发布失败：{result}")


if __name__ == '__main__':
    main()
