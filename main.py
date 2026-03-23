"""
餐厅 AI 工具套件 — 命令行入口
Restaurant AI Tools Suite — CLI Entry Point

用法：
  python main.py feedback    # 顾客反馈分析
  python main.py menu        # 菜单工程分析
  python main.py marketing   # 营销内容生成
  python main.py demo        # 运行完整演示
"""

import sys
import subprocess


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("--help", "-h", "help"):
        print(
            """
🍜 餐厅 AI 工具套件 v1.0
=========================

用法：python main.py <命令>

可用命令：
  demo        运行完整功能演示（推荐先运行）
  feedback    顾客反馈分析 AI
  menu        菜单工程师 AI
  marketing   智能营销助手 AI

示例：
  python main.py demo
  python demo.py

环境配置：
  export ANTHROPIC_API_KEY='your-api-key'
"""
        )
        return

    command = sys.argv[1]

    if command == "demo":
        subprocess.run([sys.executable, "demo.py"], check=True)
    elif command in ("feedback", "menu", "marketing"):
        print(f"功能 '{command}' 请参考 demo.py 中的示例代码，或直接运行：python demo.py")
    else:
        print(f"未知命令：{command}，请运行 python main.py --help")


if __name__ == "__main__":
    main()
