"""
功能 4 — 顾客反馈分析 AI (Customer Feedback Analyzer)

分析来自各平台的顾客评论，识别情绪、分类问题，并生成可执行的改进建议。
"""

import json
import anthropic


class FeedbackAnalyzer:
    """
    顾客反馈分析器

    功能：
    - 情感分析（正面 / 中性 / 负面）
    - 自动分类（食物品质、服务态度、环境、价格、等候时间等）
    - 关键词提取
    - 改进建议生成
    - 批量评论汇总报告
    """

    SYSTEM_PROMPT = """你是一位专业的餐厅顾客反馈分析专家。你的任务是分析顾客评论，提供深刻的洞察和可执行的改进建议。

分析评论时请：
1. 判断整体情感倾向（正面/中性/负面）及置信度（0-100%）
2. 识别评论涉及的类别（食物品质、服务态度、环境氛围、价格性价比、等候时间、卫生状况、其他）
3. 提取关键词和具体问题点
4. 给出 1-3 条针对性的改进建议

输出必须是有效的 JSON 格式，包含以下字段：
- sentiment: "正面" | "中性" | "负面"
- confidence: 0-100 的整数
- categories: 涉及类别的列表
- keywords: 关键词列表（最多 5 个）
- highlights: 正面亮点（如有）
- issues: 具体问题点（如有）
- suggestions: 改进建议列表（1-3 条）
- summary: 一句话总结（中文）"""

    def __init__(self, client: anthropic.Anthropic | None = None):
        self.client = client or anthropic.Anthropic()

    def analyze_single(self, review: str, source: str = "未知平台") -> dict:
        """
        分析单条顾客评论

        Args:
            review: 评论文本
            source: 评论来源平台（如：大众点评、Google、Yelp）

        Returns:
            包含分析结果的字典
        """
        prompt = f"请分析以下来自【{source}】的顾客评论：\n\n{review}"

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            thinking={"type": "adaptive"},
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        # 提取 JSON（去除 markdown 代码块包裹）
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        result = json.loads(text)
        result["source"] = source
        result["original_review"] = review
        return result

    def analyze_batch(self, reviews: list[dict]) -> dict:
        """
        批量分析评论并生成汇总报告

        Args:
            reviews: 评论列表，每项为 {"text": "...", "source": "..."}

        Returns:
            包含所有分析结果和汇总报告的字典
        """
        results = []
        for item in reviews:
            result = self.analyze_single(
                review=item.get("text", ""),
                source=item.get("source", "未知平台"),
            )
            results.append(result)

        # 生成汇总报告
        report = self._generate_summary_report(results)
        return {"individual_results": results, "summary_report": report}

    def _generate_summary_report(self, results: list[dict]) -> dict:
        """根据多条分析结果生成汇总报告"""
        total = len(results)
        if total == 0:
            return {}

        # 统计情感分布
        sentiment_counts = {"正面": 0, "中性": 0, "负面": 0}
        all_issues = []
        all_suggestions = []
        all_categories: dict[str, int] = {}

        for r in results:
            sentiment_counts[r.get("sentiment", "中性")] = (
                sentiment_counts.get(r.get("sentiment", "中性"), 0) + 1
            )
            all_issues.extend(r.get("issues", []))
            all_suggestions.extend(r.get("suggestions", []))
            for cat in r.get("categories", []):
                all_categories[cat] = all_categories.get(cat, 0) + 1

        positive_rate = round(sentiment_counts["正面"] / total * 100, 1)
        top_categories = sorted(
            all_categories.items(), key=lambda x: x[1], reverse=True
        )[:5]

        # 用 AI 生成综合改进建议
        summary_prompt = f"""基于以下 {total} 条顾客评论的分析数据，请生成一份餐厅改进报告：

情感分布：
- 正面评价：{sentiment_counts['正面']} 条（{positive_rate}%）
- 中性评价：{sentiment_counts['中性']} 条
- 负面评价：{sentiment_counts['负面']} 条

最常被提及的问题类别：{', '.join([f"{c}({n}次)" for c, n in top_categories])}

主要问题汇总：
{chr(10).join(f'- {issue}' for issue in all_issues[:10])}

请输出 JSON 格式，包含：
- overall_score: 综合满意度评分（0-10）
- positive_rate: 正面评价比例（数字）
- top_issues: 最重要的3个待改进问题（列表）
- priority_actions: 优先行动建议（3-5条，按优先级排列）
- strengths: 餐厅优势（列表，最多3条）
- overall_assessment: 总体评估（2-3句话）"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": summary_prompt}],
        )
        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        report = json.loads(text)
        report["total_reviews"] = total
        report["sentiment_distribution"] = sentiment_counts
        return report
