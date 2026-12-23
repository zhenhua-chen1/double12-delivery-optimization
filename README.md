# 双十二配送优化｜1000 件快递，派几辆车、几个人？

这是《数学建模》系列第 1 篇的配套示例。用 Python 调用 SciPy 的 `linprog` 接口，由 HiGHS 求解整数线性规划。求解和绘图分成两个脚本，方便单独阅读模型。

## 快速运行

推荐 Python 3.10 或更高版本。在本目录执行

```bash
python -m pip install -r requirements.txt
python solve.py
python plot.py
```

`solve.py` 只依赖 SciPy，打印排班和费用。`plot.py` 直接调用同一个求解函数，将配图保存为 [delivery_result.png](delivery_result.png)。绘图需要中文字体，支持冬青黑体简体中文、微软雅黑、思源黑体或 Noto Sans CJK SC 等。

## 案例假设

网点当天要送完 1000 件包裹，最多可用 8 辆车和 12 名配送员。每辆车每天 200 元，每名配送员每天 200 元。驾驶员参与配送并计入人数。假设片区配送难度相近，包裹可在各组间灵活分配，只计算实际使用的车辆与人员费用。所有数字均为教学假设。

| 每组配置 | 车 | 人 | 每天最多送达 | 每日成本 |
| --- | ---: | ---: | ---: | ---: |
| 单人组 | 1 辆 | 1 名 | 100 件 | 400 元 |
| 双人组 | 1 辆 | 2 名 | 170 件 | 600 元 |

## 从数学模型到 Python

设 $x$ 为单人组数，$y$ 为双人组数。目标是在当天送完全部包裹的前提下，让总成本最低。

$$
\begin{aligned}
\min_{x,y}\quad &400x + 600y \\
\text{s.t.}\quad &x+y \le 8, \\
& x+2y \le 12, \\
& 100x+170y \ge 1000, \\
& x,y\in\mathbb{Z}_{\ge 0}.
\end{aligned}
$$

读 [solve.py](solve.py) 时，可以重点看两处。

- `linprog` 的不等式采用“小于等于”形式。配送能力至少要达到 1000 件，把两边同乘 −1 后，代码中的第三行就写成了 $-100x-170y\le -1000$。
- `bounds=(0, None)` 限制组数非负。`method="highs"` 与 `integrality=[1, 1]` 让求解器直接求出两个整数。省略整数要求会允许出现小数组数。

接口说明见 [SciPy 的 linprog 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)。

## 求解结果

安排 6 个双人组、0 个单人组，共派出 6 辆车、12 名配送员。当天最多可送 1020 件，完成 1000 件任务后还剩 20 件的配送余量。车辆费 1200 元，人工费 2400 元，最低总成本 3600 元。

![双十二配送最优方案与成本构成](delivery_result.png)

可以修改 [solve.py](solve.py) 顶部的 `DEMAND`，重新运行脚本，观察配送需求变化时排班和成本如何变化。
