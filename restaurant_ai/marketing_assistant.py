"""
功能 6 — 智能营销助手 AI (Marketing Assistant)

为餐厅自动生成社交媒体内容、促销方案和竞争分析。
支持多平台内容定制（微信、微博、抖音、小红书、Instagram）。
"""

import json
import anthropic


PLATFORM_STYLES = {
    "微信": "正式温馨，适合深度内容，可配合表情包，字数 200-500",
    "微博": "简洁活泼，话题标签必须，字数 100-200，适合转发互动",
    "抖音": "短视频文案，口语化，有节奏感，配合热门音乐/挑战，15-60字",
    "小红书": "种草风格，真实体验感，emoji 丰富，标签多，字数 200-400",
    "Instagram": "双语（中英），视觉描述强，hashtag 英文为主，字数 150-300",
    "大众点评": "真实口碑风格，突出特色菜和用餐体验，字数 100-300",
}


class MarketingAssistant:
    """
    智能营销助手

    功能：
    - 社交媒体内容生成（多平台适配）
    - 促销活动方案策划
    - 个性化优惠推送文案
    - 竞争对手定价分析
    - 节假日营销日历
    """

    SYSTEM_PROMPT = """你是一位专注于餐饮行业的资深营销专家，拥有丰富的社交媒体运营和餐厅品牌推广经验。

你的核心能力：
1. 深度了解各社交平台的内容风格和用户习惯
2. 精通餐饮营销的情感触发点（食欲感、仪式感、社交属性、性价比）
3. 能够根据餐厅定位（高端/平价/家常/网红）调整营销语调
4. 擅长节假日借势营销和热点话题融合
5. 了解中国餐饮消费者心理和决策路径

营销文案原则：
- 真实可信，避免夸大
- 激发食欲和情感共鸣
- 清晰的行动号召（到店/扫码/下单）
- 与品牌调性一致

请始终以 JSON 格式输出。"""

    def __init__(self, client: anthropic.Anthropic | None = None):
        self.client = client or anthropic.Anthropic()

    def generate_social_content(
        self,
        restaurant_name: str,
        dish_name: str,
        dish_description: str,
        platforms: list[str],
        restaurant_style: str = "中式家常",
        promotion: str | None = None,
    ) -> dict:
        """
        为指定菜品生成多平台社交媒体内容

        Args:
            restaurant_name: 餐厅名称
            dish_name: 菜品名称
            dish_description: 菜品描述（食材、口味、特色）
            platforms: 目标平台列表（如：["微信", "抖音", "小红书"]）
            restaurant_style: 餐厅风格/定位
            promotion: 当前促销信息（可选）

        Returns:
            各平台定制化内容
        """
        platform_guides = "\n".join(
            [
                f"- {p}: {PLATFORM_STYLES.get(p, '通用风格')}"
                for p in platforms
                if p in PLATFORM_STYLES
            ]
        )
        promo_text = f"\n当前促销：{promotion}" if promotion else ""

        prompt = f"""请为以下餐厅的菜品生成多平台营销内容：

餐厅：{restaurant_name}（{restaurant_style}风格）
菜品：{dish_name}
菜品介绍：{dish_description}
{promo_text}

目标平台及风格要求：
{platform_guides}

请输出 JSON，key 为平台名称，每个平台包含：
- content: 正文内容
- hashtags: 推荐标签列表（适合该平台）
- visual_suggestion: 配图/视频拍摄建议
- best_post_time: 最佳发布时间建议
- engagement_tip: 提升互动的小技巧"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            thinking={"type": "adaptive"},
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        return json.loads(text)

    def create_promotion_plan(
        self,
        restaurant_name: str,
        goal: str,
        budget: float,
        duration_days: int,
        target_audience: str = "大众消费者",
        current_issues: list[str] | None = None,
    ) -> dict:
        """
        策划完整促销活动方案

        Args:
            restaurant_name: 餐厅名称
            goal: 活动目标（如：提升工作日午市、吸引新客、清淡季）
            budget: 活动预算（元）
            duration_days: 活动持续天数
            target_audience: 目标客群
            current_issues: 当前痛点（可选）

        Returns:
            完整的促销活动策划方案
        """
        issues_text = (
            f"\n当前痛点：{', '.join(current_issues)}" if current_issues else ""
        )
        prompt = f"""请为以下餐厅策划一个完整的促销活动方案：

餐厅：{restaurant_name}
活动目标：{goal}
预算：{budget} 元
活动周期：{duration_days} 天
目标客群：{target_audience}
{issues_text}

请输出 JSON 格式完整方案，包含：
- campaign_name: 活动名称（有创意，易记）
- campaign_theme: 活动主题和核心卖点
- mechanics: 活动玩法设计（详细规则，2-3种不同力度的优惠）
- timeline: 活动时间线（预热/正式/收尾）
- channels: 推广渠道及各渠道策略
- budget_allocation: 预算分配方案（各项支出占比）
- kpi_metrics: 成功衡量指标（具体数字目标）
- risk_mitigation: 潜在风险及应对措施
- content_calendar: 7天内容发布日历（每天发什么）
- expected_roi: 预期投入产出比分析"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2500,
            thinking={"type": "adaptive"},
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        return json.loads(text)

    def analyze_competitors(
        self,
        restaurant_name: str,
        restaurant_type: str,
        location: str,
        competitors: list[dict],
        your_avg_price: float,
    ) -> dict:
        """
        竞争对手定价和策略分析

        Args:
            restaurant_name: 本店名称
            restaurant_type: 餐厅类型
            location: 所在区域
            competitors: 竞争对手列表（含名称、人均、特色）
            your_avg_price: 本店人均消费

        Returns:
            竞争分析报告和差异化建议
        """
        prompt = f"""请对以下餐厅进行竞争分析，并给出差异化策略建议：

本店：{restaurant_name}（{restaurant_type}，位于{location}）
本店人均：{your_avg_price} 元

竞争对手：
{json.dumps(competitors, ensure_ascii=False, indent=2)}

请输出 JSON 格式分析报告，包含：
- competitive_position: 本店在竞争格局中的定位（高端/中端/平价 + 优劣势）
- pricing_gap_analysis: 定价差距分析（与竞品比较）
- differentiation_opportunities: 差异化机会点（3-5个）
- pricing_recommendations: 具体定价调整建议
- unique_selling_points: 建议打造的核心卖点
- competitive_risks: 主要竞争威胁
- strategic_recommendations: 综合竞争策略建议（短期/长期）"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        return json.loads(text)

    def generate_holiday_calendar(
        self, restaurant_name: str, restaurant_type: str, year: int = 2025
    ) -> dict:
        """
        生成年度节假日营销日历

        Args:
            restaurant_name: 餐厅名称
            restaurant_type: 餐厅类型
            year: 年份

        Returns:
            全年重要营销节点及建议
        """
        prompt = f"""请为 {restaurant_name}（{restaurant_type}）生成 {year} 年度营销日历。

请列出全年最重要的 12-15 个营销节点，输出 JSON 格式：
- calendar: 节点列表，每项包含：
  - date: 日期（大概时间）
  - event: 节日/事件名称
  - marketing_angle: 营销切入角度
  - promotion_idea: 促销活动建议（简短）
  - priority: "高" | "中" | "低"
  - lead_time_days: 需提前几天准备
- q4_highlight: 年末冲刺重点策略（一段话）
- top3_events: 最值得重点投入的3个节点及理由"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        return json.loads(text)
