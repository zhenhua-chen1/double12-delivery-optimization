"""《数学建模》系列①：用 SciPy 的 linprog 求解双十二配送排班问题。"""

from dataclasses import dataclass
from math import isclose

from scipy.optimize import linprog

DEMAND = 1000                     # 当天需要送达的包裹数
MAX_VANS, MAX_COURIERS = 8, 12    # 可用车辆和人员上限，司机计入配送员
SOLO_CAPACITY, PAIR_CAPACITY = 100, 170
VAN_COST, COURIER_COST = 200, 200  # 元/辆、元/人，均按天计费


@dataclass(frozen=True)
class Plan:
    x: int  # 单人组数
    y: int  # 双人组数

    @property
    def vans(self):
        return self.x + self.y

    @property
    def couriers(self):
        return self.x + 2 * self.y

    @property
    def capacity(self):
        return SOLO_CAPACITY * self.x + PAIR_CAPACITY * self.y

    @property
    def cost(self):
        return VAN_COST * self.vans + COURIER_COST * self.couriers


def solve(demand=DEMAND):
    """直接调用 HiGHS。两种组数都是非负整数，不能把连续解直接取整。"""
    result = linprog(
        c=[VAN_COST + COURIER_COST, VAN_COST + 2 * COURIER_COST],  # 400x + 600y
        A_ub=[
            [1, 1],                            # x + y <= 8
            [1, 2],                            # x + 2y <= 12
            [-SOLO_CAPACITY, -PAIR_CAPACITY],  # 需求约束两边乘 -1，改写成 <=
        ],
        b_ub=[MAX_VANS, MAX_COURIERS, -demand],
        bounds=(0, None),
        method="highs",
        integrality=[1, 1],
        options={"mip_rel_gap": 0.0},
    )
    if result.status == 2:
        raise ValueError(f"现有车辆和人员无法在一天内送完 {demand} 件包裹。")
    if not result.success:
        raise RuntimeError(f"求解器未找到最优解。{result.message}")

    # 求解器以浮点数返回整数解。核对数值误差后，再转为整数用于展示。
    x, y = result.x
    if max(abs(x - round(x)), abs(y - round(y))) > 1e-6:
        raise ArithmeticError("求解器返回的组数不符合整数要求。")
    plan = Plan(round(x), round(y))
    if (min(plan.x, plan.y) < 0 or plan.vans > MAX_VANS or
            plan.couriers > MAX_COURIERS or plan.capacity < demand or
            not isclose(plan.cost, result.fun, abs_tol=1e-6)):
        raise ArithmeticError("返回的方案未通过约束或成本核对。")
    return plan


if __name__ == "__main__":
    p = solve()
    print(f"最优方案：单人组 {p.x} 组，双人组 {p.y} 组")
    print(f"派车 {p.vans} 辆，安排 {p.couriers} 名配送员（含驾驶员）")
    print(f"当天需送 {DEMAND} 件，最多可送 {p.capacity} 件，余量 {p.capacity - DEMAND} 件")
    print(f"车辆费 {VAN_COST * p.vans} 元，人工费 {COURIER_COST * p.couriers} 元")
    print(f"最低总成本 {p.cost} 元")
