"""
功能 5 — 菜单工程师 AI (Menu Engineering AI)

基于销售数据和成本分析，优化菜单结构，提高餐厅利润率。
采用经典的「菜单矩阵」方法：明星菜、问题菜、耕马菜、瘦狗菜。
"""

import json
import anthropic


# 菜单工程矩阵分类
MATRIX_LABELS = {
    "star": "⭐ 明星菜（高利润 × 高销量）",
    "puzzle": "❓ 问题菜（高利润 × 低销量）",
    "plow_horse": "🐴 耕马菜（低利润 × 高销量）",
    "dog": "🐕 瘦狗菜（低利润 × 低销量）",
}


class MenuEngineer:
    """
    菜单工程师 AI

    功能：
    - 菜单矩阵分析（明星/问题/耕马/瘦狗）
    - 菜品定价优化建议
    - 季节性菜单调整建议
    - 菜品组合搭配建议（提高客单价）
    - 食材成本优化
    """

    SYSTEM_PROMPT = """你是一位拥有 20 年经验的餐厅菜单工程专家。你精通菜单心理学、食材成本控制和销售数据分析。

你的分析框架基于经典的菜单工程矩阵：
- ⭐ 明星菜（Stars）：高利润贡献度 × 高销量 → 重点推广，保持品质
- ❓ 问题菜（Puzzles）：高利润贡献度 × 低销量 → 提高曝光度，改进推广
- 🐴 耕马菜（Plow Horses）：低利润贡献度 × 高销量 → 考虑调价或降低食材成本
- 🐕 瘦狗菜（Dogs）：低利润贡献度 × 低销量 → 考虑下架或重新定位

在分析时，请综合考虑：
1. 利润贡献度（非单纯利润率）
2. 销量与整体菜单销量的相对比较
3. 季节性因素
4. 客群偏好
5. 食材通用性（降低损耗）

请始终以 JSON 格式输出分析结果。"""

    def __init__(self, client: anthropic.Anthropic | None = None):
        self.client = client or anthropic.Anthropic()

    def analyze_menu(self, menu_items: list[dict]) -> dict:
        """
        分析菜单并进行矩阵分类

        Args:
            menu_items: 菜品列表，每项包含：
                - name: 菜品名称
                - price: 售价（元）
                - cost: 食材成本（元）
                - monthly_sales: 月销量（份）
                - category: 分类（可选）

        Returns:
            包含矩阵分析和优化建议的完整报告
        """
        # 预计算基础指标
        items_with_metrics = self._calculate_metrics(menu_items)
        avg_margin = sum(i["profit_margin"] for i in items_with_metrics) / len(
            items_with_metrics
        )
        avg_sales = sum(i["monthly_sales"] for i in items_with_metrics) / len(
            items_with_metrics
        )
        avg_contribution = sum(
            i["profit_contribution"] for i in items_with_metrics
        ) / len(items_with_metrics)

        prompt = f"""请对以下餐厅菜单进行专业的菜单工程分析。

菜品数据（已含预计算指标）：
{json.dumps(items_with_metrics, ensure_ascii=False, indent=2)}

菜单整体基准：
- 平均利润率：{avg_margin:.1f}%
- 平均月销量：{avg_sales:.0f} 份
- 平均利润贡献：{avg_contribution:.0f} 元/月

请输出 JSON 格式分析报告，包含：
- matrix_analysis: 每道菜的矩阵分类对象，包含：
  - name: 菜品名
  - category: "star" | "puzzle" | "plow_horse" | "dog"
  - reason: 分类原因（一句话）
  - action: 建议行动（具体操作建议）
- pricing_suggestions: 定价调整建议（每项包含 name, current_price, suggested_price, reason）
- menu_optimization: 整体菜单优化建议（3-5 条）
- combo_suggestions: 套餐/搭配建议（2-3 组，可提升客单价）
- items_to_remove: 建议下架的菜品及理由
- items_to_promote: 建议重点推广的菜品及推广方式
- financial_impact: 预计优化后的收益改善（百分比估算）
- executive_summary: 给餐厅老板的一段话总结"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            thinking={"type": "adaptive"},
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        text = next(b.text for b in response.content if b.type == "text")
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        result = json.loads(text)
        result["input_metrics"] = {
            "total_items": len(menu_items),
            "avg_profit_margin": round(avg_margin, 1),
            "avg_monthly_sales": round(avg_sales, 1),
            "monthly_revenue": round(
                sum(i["price"] * i["monthly_sales"] for i in items_with_metrics), 0
            ),
            "monthly_profit": round(
                sum(i["profit_contribution"] for i in items_with_metrics), 0
            ),
        }
        return result

    def suggest_seasonal_menu(
        self, current_menu: list[dict], season: str, local_specialties: list[str] | None = None
    ) -> dict:
        """
        生成季节性菜单调整建议

        Args:
            current_menu: 当前菜单（含基本信息）
            season: 季节（春/夏/秋/冬）
            local_specialties: 当地特色食材（可选）

        Returns:
            季节性菜单调整建议
        """
        specialties_text = (
            f"\n当地当季特色食材：{', '.join(local_specialties)}" if local_specialties else ""
        )
        prompt = f"""请为餐厅设计{season}季菜单调整方案。

当前菜单：
{json.dumps(current_menu, ensure_ascii=False, indent=2)}
{specialties_text}

请输出 JSON 格式，包含：
- seasonal_additions: 建议新增菜品（3-5 道，含菜名、食材、参考定价、推荐理由）
- seasonal_modifications: 建议调整的现有菜品（修改食材或口味以应季）
- limited_time_specials: 限时特供建议（1-2 道，制造稀缺感）
- marketing_angle: 季节主题营销角度（一句话）
- ingredient_focus: 重点推介食材及其卖点"""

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

    def _calculate_metrics(self, items: list[dict]) -> list[dict]:
        """预计算每道菜的利润指标"""
        result = []
        for item in items:
            price = item["price"]
            cost = item["cost"]
            sales = item["monthly_sales"]
            profit_per_item = price - cost
            profit_margin = (profit_per_item / price) * 100
            profit_contribution = profit_per_item * sales

            result.append(
                {
                    **item,
                    "profit_per_item": round(profit_per_item, 2),
                    "profit_margin": round(profit_margin, 1),
                    "profit_contribution": round(profit_contribution, 2),
                    "monthly_revenue": round(price * sales, 2),
                }
            )
        return result
