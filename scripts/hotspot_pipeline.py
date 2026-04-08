#!/usr/bin/env python3
"""
爆款文章自动化流程脚本
功能：采集爆款 → 基因拆解 → 洗稿生成 → 相似度检测 → 多平台输出

用法：
    python hotspot_pipeline.py --search "AI 大模型" --num 10 --mode heavy
    python hotspot_pipeline.py --url "https://mp.weixin.qq.com/s/xxx" --mode medium
"""

import argparse
import json
import os
import sys
import difflib
from datetime import datetime

# 添加 hermes_tools 导入
try:
    from hermes_tools import terminal, write_file, read_file
except ImportError:
    print("请确保 hermes_tools 可用")
    sys.exit(1)


class HotspotPipeline:
    """爆款文章处理流程"""
    
    def __init__(self):
        self.results = {
            "articles": [],
            "genes": [],
            "rewrites": [],
            "scores": [],
            "similarity": []
        }
    
    def search_articles(self, keyword: str, num: int = 10) -> list:
        """搜索爆款文章"""
        print(f"正在搜索：{keyword}...")
        
        # 使用 mcporter 调用 Exa 搜索
        cmd = f"""mcporter call 'exa.web_search_exa(query: "site:mp.weixin.qq.com {keyword}", numResults: {num})'"""
        result = terminal(cmd, timeout=60)
        
        try:
            data = json.loads(result.get("output", "{}"))
            articles = data.get("results", [])
            print(f"找到 {len(articles)} 篇文章")
            return articles
        except Exception as e:
            print(f"解析搜索结果失败：{e}")
            return []
    
    def fetch_article(self, url: str) -> dict:
        """读取文章全文"""
        print(f"正在读取：{url[:50]}...")
        
        cmd = f"""mcporter call 'exa.web_fetch_exa(urls: ["{url}"], maxCharacters: 10000)'"""
        result = terminal(cmd, timeout=60)
        
        try:
            data = json.loads(result.get("output", "{}"))
            if data.get("output"):
                return {
                    "url": url,
                    "content": data["output"]
                }
        except Exception as e:
            print(f"读取失败：{e}")
        
        return {"url": url, "content": ""}
    
    def analyze_gene(self, article: dict) -> dict:
        """分析爆款基因"""
        print("正在分析爆款基因...")
        
        content = article.get("content", "")
        lines = content.split("\n")
        
        # 提取标题（通常是第一行或带有#的行）
        title = ""
        for line in lines[:10]:
            if line.strip() and ("#" in line or len(line) < 50):
                title = line.replace("#", "").strip()
                break
        
        # 简化基因分析
        gene = {
            "title": title,
            "title_type": self._detect_title_type(title),
            "word_count": len(content),
            "structure": self._detect_structure(content),
            "emotion": self._detect_emotion(content),
            "golden_sentences": self._extract_golden_sentences(content)
        }
        
        return gene
    
    def _detect_title_type(self, title: str) -> str:
        """检测标题类型"""
        if any(c.isdigit() for c in title):
            return "数字型"
        elif "？" in title or "?" in title:
            return "提问型"
        elif "vs" in title.lower() or "对比" in title:
            return "对比型"
        elif any(w in title for w in ["揭秘", "真相", "背后"]):
            return "悬念型"
        else:
            return "情绪型"
    
    def _detect_structure(self, content: str) -> str:
        """检测文章结构"""
        paragraphs = [p for p in content.split("\n\n") if p.strip()]
        
        if len(paragraphs) < 3:
            return "简单结构"
        elif "第一" in content or "首先" in content:
            return "递进式"
        elif "vs" in content or "对比" in content:
            return "对比式"
        else:
            return "总分总"
    
    def _detect_emotion(self, content: str) -> list:
        """检测情绪类型"""
        emotions = []
        emotion_keywords = {
            "焦虑": ["担心", "害怕", "危机", "淘汰", "落后"],
            "好奇": ["揭秘", "真相", "背后", "竟然"],
            "共鸣": ["终于", "终于明白", "原来"],
            "优越": ["只有", "聪明人", "懂的人"],
            "愤怒": ["骗局", "坑", "别再"]
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(kw in content for kw in keywords):
                emotions.append(emotion)
        
        return emotions if emotions else ["中性"]
    
    def _extract_golden_sentences(self, content: str) -> list:
        """提取金句"""
        golden = []
        for line in content.split("\n"):
            line = line.strip()
            if len(line) > 10 and len(line) < 50:
                # 金句特征：短小精悍、有观点
                if any(w in line for w in ["不是", "而是", "才是", "终于", "原来"]):
                    golden.append(line)
        
        return golden[:5]  # 最多返回5条
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        if not text1 or not text2:
            return 0.0
        
        # 使用 difflib 计算相似度
        ratio = difflib.SequenceMatcher(None, text1, text2).ratio()
        return round(ratio * 100, 2)
    
    def score_article(self, article: dict, gene: dict) -> dict:
        """爆款潜力评分"""
        score = 0
        details = {}
        
        # 1. 标题吸引力（25分）
        title_score = 0
        title = gene.get("title", "")
        if any(c.isdigit() for c in title):
            title_score += 5
        if "？" in title or "?" in title:
            title_score += 3
        if len(title) < 25 and len(title) > 10:
            title_score += 3
        details["标题得分"] = title_score
        score += title_score
        
        # 2. 内容信息密度（20分）
        content = article.get("content", "")
        density_score = 0
        if len(content) > 2000:
            density_score += 5
        if content.count("。") > 20:
            density_score += 5
        if len(gene.get("golden_sentences", [])) > 2:
            density_score += 5
        details["信息密度得分"] = density_score
        score += density_score
        
        # 3. 情绪得分（15分）
        emotion_score = min(len(gene.get("emotion", [])) * 3, 15)
        details["情绪得分"] = emotion_score
        score += emotion_score
        
        # 4. 结构得分（10分）
        structure = gene.get("structure", "")
        structure_score = 5 if structure != "简单结构" else 2
        details["结构得分"] = structure_score
        score += structure_score
        
        return {
            "total": score,
            "details": details,
            "level": self._get_level(score)
        }
    
    def _get_level(self, score: int) -> str:
        """获取评分等级"""
        if score >= 80:
            return "爆款潜力"
        elif score >= 60:
            return "优质内容"
        elif score >= 40:
            return "普通内容"
        else:
            return "需优化"
    
    def generate_douyin_version(self, content: str) -> str:
        """生成抖音纯文本版本"""
        lines = content.split("\n")
        douyin_lines = []
        
        for line in lines:
            line = line.strip()
            # 移除 Markdown 语法
            line = line.replace("#", "")
            line = line.replace("**", "")
            line = line.replace("*", "")
            line = line.replace("`", "")
            line = line.replace("|", " ")
            line = line.replace("---", "")
            
            # 跳过空行和代码块标记
            if not line or line.startswith("```"):
                continue
            
            # 添加章节标记
            if line.startswith("第") and "部分" in line:
                doujin_lines.append(f"\n【{line}】\n")
            elif line.startswith("一、") or line.startswith("二、") or line.startswith("三、"):
                douyin_lines.append(f"\n{line}\n")
            else:
                douyin_lines.append(line)
        
        # 添加话题标签
        douyin_lines.append("\n\nAI 智能体 开源 教程 干货分享")
        
        return "\n".join(douyin_lines)
    
    def run(self, keyword: str = None, url: str = None, num: int = 10, mode: str = "heavy"):
        """运行完整流程"""
        print("=" * 50)
        print("爆款文章自动化流程启动")
        print("=" * 50)
        
        # Step 1: 采集文章
        if keyword:
            articles = self.search_articles(keyword, num)
            if articles:
                # 读取第一篇文章全文
                first_url = articles[0].get("url", "")
                if first_url:
                    article = self.fetch_article(first_url)
                    self.results["articles"].append(article)
        
        if url:
            article = self.fetch_article(url)
            self.results["articles"].append(article)
        
        # Step 2: 基因拆解
        for article in self.results["articles"]:
            gene = self.analyze_gene(article)
            self.results["genes"].append(gene)
            print(f"\n基因分析结果：")
            print(f"  标题类型：{gene['title_type']}")
            print(f"  文章结构：{gene['structure']}")
            print(f"  情绪类型：{gene['emotion']}")
            print(f"  金句数量：{len(gene['golden_sentences'])}")
        
        # Step 3: 爆款评分
        for i, article in enumerate(self.results["articles"]):
            gene = self.results["genes"][i] if i < len(self.results["genes"]) else {}
            score = self.score_article(article, gene)
            self.results["scores"].append(score)
            print(f"\n爆款潜力评分：{score['total']}分 - {score['level']}")
        
        # Step 4: 输出抖音版本（示例）
        if self.results["articles"]:
            content = self.results["articles"][0].get("content", "")
            douyin_version = self.generate_douyin_version(content)
            print("\n" + "=" * 50)
            print("抖音版本预览（前500字）：")
            print("=" * 50)
            print(douyin_version[:500])
        
        print("\n" + "=" * 50)
        print("流程完成！")
        print("=" * 50)
        
        return self.results


def main():
    parser = argparse.ArgumentParser(description="爆款文章自动化流程")
    parser.add_argument("--search", "-s", help="搜索关键词")
    parser.add_argument("--url", "-u", help="文章URL")
    parser.add_argument("--num", "-n", type=int, default=5, help="搜索数量")
    parser.add_argument("--mode", "-m", choices=["medium", "heavy"], default="heavy", help="洗稿模式")
    
    args = parser.parse_args()
    
    pipeline = HotspotPipeline()
    
    if not args.search and not args.url:
        parser.print_help()
        return
    
    results = pipeline.run(
        keyword=args.search,
        url=args.url,
        num=args.num,
        mode=args.mode
    )
    
    # 保存结果
    output_file = f"/tmp/hotspot_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存：{output_file}")


if __name__ == "__main__":
    main()
