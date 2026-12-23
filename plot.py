"""运行 python plot.py，根据 linprog 的最优解生成公众号配图。"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, patheffects
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from solve import DEMAND, MAX_VANS, COURIER_COST, VAN_COST, solve

NAVY, BLUE, ORANGE = "#0B2953", "#155DC2", "#FFAA3B"
PALE, GRAY, INK = "#EAF3FF", "#CEDBED", "#3D5676"
WIDTH = 1200
OUTPUT = Path(__file__).with_name("delivery_result.png")


def chinese_font():
    names = {font.name for font in font_manager.fontManager.ttflist}
    for name in ("PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
                 "Noto Sans CJK SC", "Source Han Sans SC", "SimHei",
                 "PingFang HK", "Arial Unicode MS"):
        if name in names:
            return name
    raise RuntimeError("请安装中文字体（如 Noto Sans CJK SC）后重新运行绘图脚本。")


def van(ax, x, y, used):
    """每个图标代表一辆车。浅灰色的车没有派出。"""
    body, tire = (BLUE, NAVY) if used else ("#C2D1E4", "#8B9FB7")
    ax.add_patch(FancyBboxPatch((x - 49, y - 32), 65, 56, "round,pad=0,rounding_size=6",
                                fc=body, ec="none"))
    ax.add_patch(Polygon([(x+13, y-19), (x+34, y-19), (x+49, y+4),
                          (x+49, y+24), (x+13, y+24)], fc=body))
    ax.add_patch(Polygon([(x+22, y-12), (x+31, y-12), (x+40, y+2),
                          (x+22, y+2)], fc="white"))
    ax.add_patch(Rectangle((x-49, y+7), 65, 6, fc=ORANGE if used else "#E9EFF5"))
    for dx in (-28, 30):
        ax.add_patch(Circle((x + dx, y + 23), 11, fc=tire))
        ax.add_patch(Circle((x + dx, y + 23), 4, fc="white"))


def courier(ax, x, y):
    """每个小人代表一名配送员，包含负责驾驶的人。"""
    ax.add_patch(FancyBboxPatch((x-19, y+3), 38, 23, "round,pad=0,rounding_size=8",
                                fc=BLUE, ec="none"))
    ax.add_patch(Circle((x, y-6), 14, fc="#FFBE77"))
    ax.add_patch(Circle((x, y-14), 14, fc=NAVY))
    ax.add_patch(Rectangle((x-14, y-12), 28, 10, fc="#FFBE77"))
    ax.plot([x-14, x+18], [y-13, y-13], color=BLUE, lw=3.5, solid_capstyle="round")
    for dx in (-5, 5):
        ax.add_patch(Circle((x+dx, y-5), 1.65, fc=NAVY))


def draw(p):
    font = chinese_font()
    # 每行最多显示 8 辆车。按实际选中的组数配人，剩余车辆留空。
    rows = (MAX_VANS + 7) // 8
    extra = (rows - 1) * 174
    height = 1410 + extra
    fig = plt.figure(figsize=(WIDTH / 100, height / 100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, WIDTH), ylim=(height, 0))
    ax.axis("off")

    def label(x, y, text, size=43, color=NAVY, align="center", bold=False):
        effects = [patheffects.withStroke(linewidth=size * 0.029, foreground=color)] if bold else []
        ax.text(x, y, text, ha=align, va="center", fontsize=size * 0.72,
                fontfamily=font, color=color, path_effects=effects)

    def box(x, y, w, h, fill, radius=24):
        ax.add_patch(FancyBboxPatch((x, y), w, h, f"round,pad=0,rounding_size={radius}",
                                    ec="none", fc=fill))

    def bar(y, fraction, first, second):
        box(72, y, 1056, 40, second, 8)
        if fraction > 0:
            box(72, y, 1056 * fraction, 40, first, 8)

    label(600, 94, "双十二配送的最优方案", 86, bold=True)
    ax.plot([654, 997], [158, 151], color=ORANGE, lw=7, solid_capstyle="round")

    box(46, 211, 1108, 456 + extra, PALE, 34)
    label(600, 294, f"派 {p.vans} 辆车，安排 {p.couriers} 名配送员", 66, BLUE, bold=True)
    label(600, 384, f"单人组 {p.x} 组    /    双人组 {p.y} 组", 46)
    teams = [2] * p.y + [1] * p.x + [0] * (MAX_VANS - p.vans)
    for i, people in enumerate(teams):
        row, col = divmod(i, 8)
        count = min(8, MAX_VANS - 8 * row)
        x = 600 + (col - (count - 1) / 2) * 133
        y = 492 + 174 * row
        van(ax, x, y, people > 0)
        if people:
            for j in range(people):
                courier(ax, x + (j - (people - 1) / 2) * 49, y + 98)
        else:
            label(x, y+98, "未派", 36, INK)

    label(72, 769 + extra, "当天最多可送", 51, align="left", bold=True)
    label(1128, 766 + extra, f"{p.capacity} 件", 70, BLUE, "right", True)
    bar(848 + extra, DEMAND / p.capacity if p.capacity else 0, BLUE, ORANGE)
    label(72, 951 + extra, f"需送 {DEMAND} 件", 46, align="left")
    label(1128, 951 + extra, f"余量 {p.capacity - DEMAND} 件", 46, "#A44B00", "right")
    ax.plot([72, 1128], [1024 + extra] * 2, color="#D6E3F2", lw=2)

    van_total = VAN_COST * p.vans
    staff_total = COURIER_COST * p.couriers
    label(72, 1126 + extra, "最低总成本", 51, align="left", bold=True)
    label(1128, 1122 + extra, f"{p.cost} 元", 75, BLUE, "right", True)
    bar(1208 + extra, van_total / p.cost if p.cost else 0, BLUE, "#85B6F5")
    label(72, 1317 + extra, f"车辆费 {van_total} 元", 46, align="left")
    label(1128, 1317 + extra, f"人工费 {staff_total} 元", 46, align="right")
    fig.savefig(OUTPUT, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    draw(solve())
    print(f"结果图已保存到 {OUTPUT.name}")
