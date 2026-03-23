"""
餐厅 AI 工具演示脚本
Restaurant AI Tools — Demo Script

运行方式：python demo.py
"""

import json
import os
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
import anthropic

from restaurant_ai import FeedbackAnalyzer, MenuEngineer, MarketingAssistant

console = Console()


def print_json(data: dict, title: str = "结果"):
    """格式化打印 JSON 结果"""
    console.print(
        Panel(
            json.dumps(data, ensure_ascii=False, indent=2),
            title=f"[bold cyan]{title}[/bold cyan]",
            border_style="cyan",
        )
    )


def demo_feedback_analyzer():
    """演示功能 4：顾客反馈分析"""
    console.rule("[bold yellow]🔍 功能 4 — 顾客反馈分析 AI[/bold yellow]")
    console.print()

    client = anthropic.Anthropic()
    analyzer = FeedbackAnalyzer(client)

    reviews = [
        {
            "text": "红烧肉太好吃了！入口即化，每次来必点。服务员态度也很好，上菜速度快。环境干净，下次还会来！",
            "source": "大众点评",
        },
        {
            "text": "等了45分钟才上菜，中途问了三次服务员。菜的味道还不错，但价格有点偏贵，性价比一般。",
            "source": "Google",
        },
        {
            "text": "厕所有点脏，菜品口味还行，没有特别惊艳。整体中规中矩。",
            "source": "Yelp",
        },
        {
            "text": "强烈推荐番茄炒蛋！用料足、味道正，感觉像妈妈做的。价格实惠，分量也够。朋友聚餐首选！",
            "source": "小红书",
        },
    ]

    console.print(f"[dim]正在分析 {len(reviews)} 条顾客评论...[/dim]")
    result = analyzer.analyze_batch(reviews)

    # 显示汇总报告
    report = result["summary_report"]
    table = Table(title="评论汇总报告", box=box.ROUNDED, border_style="green")
    table.add_column("指标", style="cyan", width=20)
    table.add_column("数值", style="white")

    table.add_row("总评论数", str(report["total_reviews"]))
    table.add_row("综合满意度", f"{report['overall_score']}/10")
    table.add_row("正面评价率", f"{report['positive_rate']}%")
    dist = report["sentiment_distribution"]
    table.add_row(
        "情感分布",
        f"正面 {dist['正面']} | 中性 {dist['中性']} | 负面 {dist['负面']}",
    )
    console.print(table)
    console.print()

    console.print("[bold green]🎯 优先改进行动：[/bold green]")
    for i, action in enumerate(report.get("priority_actions", []), 1):
        console.print(f"  {i}. {action}")

    console.print()
    console.print(
        Panel(
            report.get("overall_assessment", ""),
            title="[bold]总体评估[/bold]",
            border_style="blue",
        )
    )
    console.print()


def demo_menu_engineer():
    """演示功能 5：菜单工程师 AI"""
    console.rule("[bold yellow]🍽️  功能 5 — 菜单工程师 AI[/bold yellow]")
    console.print()

    client = anthropic.Anthropic()
    engineer = MenuEngineer(client)

    menu_items = [
        {"name": "红烧肉", "price": 68, "cost": 22, "monthly_sales": 320, "category": "主菜"},
        {"name": "番茄炒蛋", "price": 28, "cost": 6, "monthly_sales": 580, "category": "家常菜"},
        {"name": "清蒸鲈鱼", "price": 98, "cost": 45, "monthly_sales": 85, "category": "主菜"},
        {"name": "麻婆豆腐", "price": 26, "cost": 5, "monthly_sales": 420, "category": "家常菜"},
        {"name": "夫妻肺片", "price": 48, "cost": 18, "monthly_sales": 180, "category": "凉菜"},
        {"name": "龙虾捞面", "price": 188, "cost": 95, "monthly_sales": 30, "category": "主食"},
        {"name": "蛋炒饭", "price": 22, "cost": 7, "monthly_sales": 650, "category": "主食"},
        {"name": "松露炒饭", "price": 88, "cost": 35, "monthly_sales": 12, "category": "主食"},
    ]

    console.print(f"[dim]正在分析 {len(menu_items)} 道菜品...[/dim]")
    result = engineer.analyze_menu(menu_items)

    # 显示菜单矩阵
    matrix = result.get("matrix_analysis", [])
    table = Table(title="菜单工程矩阵分析", box=box.ROUNDED, border_style="yellow")
    table.add_column("菜品", style="white", width=12)
    table.add_column("分类", style="cyan", width=20)
    table.add_column("建议行动", style="green")

    category_icons = {
        "star": "⭐ 明星菜",
        "puzzle": "❓ 问题菜",
        "plow_horse": "🐴 耕马菜",
        "dog": "🐕 瘦狗菜",
    }
    for item in matrix:
        cat = item.get("category", "")
        table.add_row(
            item.get("name", ""),
            category_icons.get(cat, cat),
            item.get("action", ""),
        )
    console.print(table)
    console.print()

    # 显示财务数据
    metrics = result.get("input_metrics", {})
    console.print(
        f"[bold]月营业额：[/bold] ¥{metrics.get('monthly_revenue', 0):,.0f}  "
        f"[bold]月利润：[/bold] ¥{metrics.get('monthly_profit', 0):,.0f}"
    )
    console.print()

    console.print("[bold green]💡 菜单优化建议：[/bold green]")
    for suggestion in result.get("menu_optimization", []):
        console.print(f"  • {suggestion}")

    console.print()
    if result.get("combo_suggestions"):
        console.print("[bold green]🎁 套餐搭配建议：[/bold green]")
        for combo in result.get("combo_suggestions", []):
            console.print(f"  • {combo}")
    console.print()


def demo_marketing_assistant():
    """演示功能 6：智能营销助手"""
    console.rule("[bold yellow]📣 功能 6 — 智能营销助手 AI[/bold yellow]")
    console.print()

    client = anthropic.Anthropic()
    assistant = MarketingAssistant(client)

    # 演示 1：社交媒体内容生成
    console.print("[bold cyan]📱 生成多平台社交媒体内容...[/bold cyan]")
    content = assistant.generate_social_content(
        restaurant_name="老王家常菜",
        dish_name="招牌红烧肉",
        dish_description="选用五花肉，经过3小时慢炖，肥而不腻，入口即化，搭配秘制酱汁，带有淡淡的桂皮香",
        platforms=["小红书", "抖音", "微信"],
        restaurant_style="中式家常",
        promotion="本周三五折优惠",
    )

    for platform, data in content.items():
        console.print(
            Panel(
                f"[white]{data.get('content', '')}[/white]\n\n"
                f"[dim]标签：{' '.join(data.get('hashtags', [])[:5])}[/dim]\n"
                f"[dim]发布时间：{data.get('best_post_time', '')}[/dim]",
                title=f"[bold magenta]{platform}[/bold magenta]",
                border_style="magenta",
            )
        )

    console.print()

    # 演示 2：促销活动策划
    console.print("[bold cyan]🎉 策划促销活动方案...[/bold cyan]")
    plan = assistant.create_promotion_plan(
        restaurant_name="老王家常菜",
        goal="提升工作日午市客流量（目前午市只有晚市的30%）",
        budget=5000,
        duration_days=14,
        target_audience="周边写字楼上班族",
        current_issues=["午市客流不足", "工作日空桌率高", "周边竞争激烈"],
    )

    console.print(
        Panel(
            f"[bold]{plan.get('campaign_name', '')}[/bold]\n\n"
            f"[cyan]主题：[/cyan]{plan.get('campaign_theme', '')}\n\n"
            f"[cyan]预期ROI：[/cyan]{plan.get('expected_roi', '')}",
            title="[bold green]促销活动方案[/bold green]",
            border_style="green",
        )
    )

    console.print("[bold green]📅 7天内容日历：[/bold green]")
    calendar = plan.get("content_calendar", {})
    if isinstance(calendar, dict):
        for day, content_item in list(calendar.items())[:7]:
            console.print(f"  [cyan]{day}:[/cyan] {content_item}")
    elif isinstance(calendar, list):
        for item in calendar[:7]:
            if isinstance(item, dict):
                console.print(
                    f"  [cyan]{item.get('day', item.get('date', ''))}:[/cyan] {item.get('content', item.get('action', ''))}"
                )

    console.print()


def main():
    console.print()
    console.print(
        Panel(
            "[bold white]🍜 餐厅 AI 工具套件[/bold white]\n"
            "[dim]Restaurant AI Tools Suite v1.0[/dim]\n\n"
            "功能 4 — 顾客反馈分析 AI\n"
            "功能 5 — 菜单工程师 AI\n"
            "功能 6 — 智能营销助手 AI",
            border_style="bold blue",
            expand=False,
        )
    )
    console.print()

    try:
        demo_feedback_analyzer()
        demo_menu_engineer()
        demo_marketing_assistant()

        console.print(
            Panel(
                "[bold green]✅ 演示完成！[/bold green]\n\n"
                "所有三个 AI 工具已成功运行。\n"
                "请查看上方输出了解各功能的分析结果。",
                border_style="green",
            )
        )
    except anthropic.AuthenticationError:
        console.print(
            "[bold red]❌ API 密钥错误[/bold red]\n"
            "请设置环境变量：export ANTHROPIC_API_KEY='your-key'"
        )
    except Exception as e:
        console.print(f"[bold red]❌ 错误：{e}[/bold red]")
        raise


if __name__ == "__main__":
    main()
