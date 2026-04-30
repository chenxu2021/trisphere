#!/usr/bin/env python3
"""
Trisphere 课程内容批量生成器
根据 builder.py 中定义的 52 周主题规划，生成所有剩余课程 JSON 文件。
用法: python tools/generate_curriculum.py
"""

import json
import os
import sys

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "trisphere", "curriculum", "data")

# ── 52 周主题表 (与 builder.py 一致) ──────────────────────────

PHASE_WEEKS = [12, 12, 12, 12]  # 每阶段周数

MATH_TOPICS = {
    1: [
        "初等数学查漏补缺：代数基础",
        "初等数学查漏补缺：几何基础",
        "函数入门：一次函数与二次函数",
        "函数进阶：指数与对数",
        "三角函数直觉",
        "导数直觉：变化率",
        "积分直觉：累积",
        "微积分基础",
        "线性代数：向量空间",
        "线性代数：矩阵与变换",
        "概率直觉",
        "阶段总结与项目实践",
    ],
    2: [
        "多变量微积分（梯度）",
        "多变量微积分（散度与旋度）",
        "常微分方程（谐振子）",
        "线性代数深化（特征值）",
        "奇异值分解与应用",
        "离散数学：图论基础",
        "离散数学：组合数学",
        "统计推断基础",
        "概率分布深入",
        "信息论入门",
        "数值计算基础",
        "阶段总结与跨学科项目",
    ],
    3: [
        "复变函数入门",
        "傅里叶变换直觉",
        "优化理论入门",
        "凸优化算法",
        "随机过程初步",
        "马尔可夫链",
        "微分几何直觉",
        "拓扑学初探",
        "群论基础",
        "泛函分析初步",
        "数学在机器学习中的应用",
        "阶段总结：三科融合项目",
    ],
    4: [
        "领域论文阅读与复现",
        "前沿数学工具探索",
        "数学研究项目",
        "综合项目冲刺",
        "综合项目冲刺",
        "综合项目冲刺",
        "知识体系整理",
        "知识体系整理",
        "挑战性问题研究",
        "挑战性问题研究",
        "年度总结报告",
        "成果展示与下次迭代规划",
    ],
}

NS_TOPICS = {
    1: [
        "经典力学：牛顿三定律",
        "经典力学：能量守恒",
        "经典力学：动量与碰撞",
        "电磁学：电场直觉",
        "电磁学：磁场与电磁感应",
        "热力学：温度与熵",
        "统计物理初步",
        "量子力学概念：波粒二象性",
        "量子力学：不确定性原理",
        "狭义相对论",
        "宇宙学入门",
        "阶段总结：物理世界观",
    ],
    2: [
        "计算物理入门：数值模拟",
        "N体问题模拟",
        "混沌理论",
        "电磁学：麦克斯韦方程组",
        "热力学第二定律深入",
        "信息物理学：麦克斯韦妖",
        "复杂系统科学",
        "分形与自组织",
        "量子计算基础",
        "统计力学深入",
        "凝聚态物理入门",
        "阶段总结：计算科学",
    ],
    3: [
        "天体物理入门",
        "粒子物理标准模型",
        "广义相对论",
        "量子场论概念",
        "神经科学基础",
        "生物物理学入门",
        "地球系统科学",
        "气候建模入门",
        "科学哲学",
        "科技论文写作",
        "前沿论文阅读",
        "阶段总结：项目展示",
    ],
    4: [
        "领域论文阅读与复现",
        "前沿科学工具探索",
        "科学研究项目",
        "综合项目冲刺",
        "综合项目冲刺",
        "综合项目冲刺",
        "知识体系整理",
        "知识体系整理",
        "开放科学问题探索",
        "开放科学问题探索",
        "年度总结报告",
        "成果展示与下次迭代规划",
    ],
}

CS_TOPICS = {
    1: [
        "Python基础：变量与数据类型",
        "Python基础：控制流与函数",
        "用Python解决数学问题",
        "数据结构：数组与链表",
        "数据结构：栈与队列",
        "数据结构：哈希表",
        "算法：排序与搜索",
        "算法：递归思维",
        "算法：动态规划入门",
        "面向对象编程",
        "Git版本控制",
        "命令行与开发者工具",
    ],
    2: [
        "计算机组成原理基础",
        "操作系统概念：进程与线程",
        "操作系统：内存管理",
        "网络基础：TCP/IP",
        "数据库基础：SQL",
        "机器学习：线性回归",
        "机器学习：分类算法",
        "神经网络入门",
        "深度学习框架基础",
        "Web开发入门",
        "API设计与REST",
        "阶段总结：全栈项目",
    ],
    3: [
        "编译原理直觉",
        "并行计算基础",
        "分布式系统入门",
        "强化学习基础",
        "自然语言处理入门",
        "计算机视觉基础",
        "系统设计初步",
        "安全与密码学基础",
        "区块链与去中心化",
        "云计算与DevOps",
        "技术论文阅读",
        "阶段总结：综合项目",
    ],
    4: [
        "AI前沿论文阅读与复现",
        "前沿技术探索",
        "开源项目贡献",
        "综合项目冲刺",
        "综合项目冲刺",
        "综合项目冲刺",
        "知识体系整理",
        "知识体系整理",
        "技术创新探索",
        "技术创新探索",
        "年度总结报告",
        "成果展示与下次迭代规划",
    ],
}

# ── 专家级课程内容库 ──────────────────────────────

# Phase 1: Math (weeks 5-12)
MATH_P1_DATA = {
    5: {
        "title": "三角函数 — 旋转与周期的数学语言",
        "overview": "三角函数描述自然界中一切周期性现象——声波、光波、季节变化、心跳。本周我们从单位圆出发，建立正弦、余弦、正切的直觉，理解三角恒等式和三角函数的图像变换。",
        "kps": [
            ("弧度制与角度制", "弧度是自然的角度度量方式。2π rad = 360°。弧长公式：s = rθ。为什么数学中都用弧度？因为 sin(x) 的导数只有在弧度制下才是 cos(x)。", "core"),
            ("单位圆定义三角函数", "sin(θ) = y, cos(θ) = x, tan(θ) = y/x。单位圆上点的坐标。sin 和 cos 是圆的参数方程。", "core"),
            ("三角恒等式", "sin²θ + cos²θ = 1。和角公式：sin(α+β) = sinα·cosβ + cosα·sinβ。倍角公式、半角公式。", "core"),
            ("三角函数的图像", "y = A·sin(Bx + C) + D。A=振幅, 2π/B=周期, C/B=相移, D=垂直平移。", "core"),
            ("反三角函数", "arcsin(x), arccos(x), arctan(x)。注意主值范围。", "advanced"),
            ("三角函数的实际应用", "简谐运动 x(t) = A·cos(ωt + φ)。交流电 V(t) = V₀·sin(ωt)。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 三角函数的直觉", "https://www.youtube.com/watch?v=b4OZc7WkUKg", 20, "单位圆视角"),
            ("video", "Khan Academy: 三角函数", "https://www.khanacademy.org/math/trigonometry", 60, "系统学习"),
            ("book", "《三角学》(Gelfand)", "", 0, "经典教材选读"),
            ("interactive", "Desmos 单位圆", "https://www.desmos.com/calculator/xi3mhsnsoh", 20, "交互式探索"),
        ],
        "exercises": [
            ("easy", "求 sin(30°), cos(60°), tan(45°)", "用特殊三角形的边长比例", "sin30°=1/2, cos60°=1/2, tan45°=1"),
            ("core", "证明: sin²θ + cos²θ = 1", "在单位圆上，sinθ=y, cosθ=x，点(x,y)在单位圆上", "单位圆上 x²+y²=1，所以 sin²θ+cos²θ=1"),
            ("challenge", "用和角公式推导 sin3θ 的表达式", "sin(2θ+θ) = sin2θ·cosθ + cos2θ·sinθ", "sin3θ = 3sinθ - 4sin³θ"),
        ],
        "code": [
            ("正弦波合成器", "用代码合成不同频率的正弦波，理解谐波叠加", "import numpy as np\nimport matplotlib.pyplot as plt\n\nt = np.linspace(0, 2*np.pi, 1000)\n# 基波 + 3次谐波 + 5次谐波\nf = np.sin(t) + 1/3*np.sin(3*t) + 1/5*np.sin(5*t)\nplt.plot(t, f)\nplt.title('方波逼近')\nplt.grid()\nplt.show()", "显示类似方波的波形"),
        ],
        "review": ["为什么用弧度而不用角度？", "sin(x + π/2) 的图像变换是什么？", "振幅、周期、相位分别描述波形的什么特征？", "arctan(1) + arctan(2) + arctan(3) = π 为什么？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    6: {
        "title": "导数直觉 — 瞬时变化率",
        "overview": "导数是微积分的核心概念之一，描述'这一刻的变化有多快'。从平均变化率到瞬时变化率，从几何切线到物理速度，导数是科学家描述动态世界的基本工具。",
        "kps": [
            ("平均变化率与瞬时变化率", "平均变化率 = Δy/Δx。瞬时变化率：让Δx → 0 的极限。", "core"),
            ("导数的定义", "f'(x) = lim_{h→0} (f(x+h) - f(x))/h。导数的几何意义：切线的斜率。", "core"),
            ("基本求导法则", "常数法则、幂法则 (xⁿ)' = nxⁿ⁻¹、和差法则、乘积法则 (uv)' = u'v+uv'、商法则。", "core"),
            ("复合函数与链式法则", "(f(g(x)))' = f'(g(x))·g'(x)。链式法则是微积分中最强大的求导工具。", "core"),
            ("常见函数的导数", "sin'(x)=cos(x), cos'(x)=-sin(x), (eˣ)'=eˣ, ln'(x)=1/x。指数函数的导数是它自己——这是 e 的神奇之处。", "core"),
            ("高阶导数与物理意义", "二阶导数：加速度。三阶导数：急动度(jerk)。高阶导数描述变化的变化的变化。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 导数本质", "https://www.youtube.com/watch?v=WUvTyaaNkzM", 20, "导数的直觉"),
            ("video", "MIT 18.01: 导数", "https://www.youtube.com/playlist?list=PL590CCC2BC5AF3BC1", 50, "MIT 微积分"),
            ("book", "《微积分之屠龙宝刀》", "", 0, "通俗易懂的微积分入门"),
            ("interactive", "Derivative Visualizer", "https://www.desmos.com/calculator/4pf1oqnxgv", 15, "可视化导数"),
        ],
        "exercises": [
            ("easy", "求 f(x) = 3x² + 2x - 1 的导数", "幂法则: (xⁿ)' = nxⁿ⁻¹", "f'(x) = 6x + 2"),
            ("core", "求 f(x) = x²·sin(x) 的导数", "乘积法则: (uv)' = u'v + uv'", "f'(x) = 2x·sin(x) + x²·cos(x)"),
            ("challenge", "求 f(x) = ln(cos(x²)) 的导数", "链式法则: ln→cos→x² 三层嵌套", "f'(x) = -2x·tan(x²)"),
        ],
        "code": [
            ("数值导数计算器", "用极限定义计算导数的数值近似", "def derivative(f, x, h=1e-7):\n    return (f(x+h) - f(x)) / h\n\ndef f(x): return x**3\nfor x in [0, 1, 2, 3]:\n    print(f'f\\'({x}) ≈ {derivative(f, x):.4f} (理论值: {3*x**2})')", "f'(0)≈0.0000, f'(1)≈3.0000, f'(2)≈12.0000, f'(3)≈27.0000"),
        ],
        "review": ["导数的极限定义为什么 h 要趋于 0？", "为什么 eˣ 的导数是它自己？e 有什么特殊的？", "链式法则的本质是什么？为什么它这么重要？", "二阶导数的几何和物理意义分别是什么？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    7: {
        "title": "积分直觉 — 累积的艺术",
        "overview": "如果说导数是'瞬间的变化率'，那么积分就是'变化的累积效果'。积分是微积分的另一支柱——从曲线下的面积到物理中的功，从概率中的概率密度到机器学习中的期望，积分无处不在。",
        "kps": [
            ("定积分的几何意义", "∫ₐᵇ f(x)dx = 曲线 f(x) 在 [a,b] 上与 x 轴围成的面积。上下方向：上正下负。", "core"),
            ("黎曼和", "把区间细分成小条，用矩形/梯形近似面积。分割→近似→求和→取极限。", "core"),
            ("不定积分与反导", "F'(x) = f(x) ⟺ F(x) = ∫f(x)dx。不定积分是导数的逆运算。", "core"),
            ("微积分基本定理", "∫ₐᵇ f(x)dx = F(b) - F(a)，其中 F' = f。这连接了微分和积分——微积分最核心的定理。", "core"),
            ("基本积分公式", "∫xⁿdx = xⁿ⁺¹/(n+1)+C, ∫eˣdx = eˣ+C, ∫1/x dx = ln|x|+C, ∫sin(x)dx = -cos(x)+C。", "core"),
            ("换元积分法", "∫f(g(x))·g'(x)dx = ∫f(u)du 其中 u=g(x)。换元是链式法则的逆运算。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 积分的本质", "https://www.youtube.com/watch?v=rfG8ce4nE0M", 20, "积分直觉"),
            ("video", "MIT 18.01: 积分", "https://ocw.mit.edu/courses/mathematics/18-01-single-variable-calculus-fall-2006/", 50, "MIT 微积分积分部分"),
            ("book", "《微积分学教程》(菲赫金哥尔茨)", "", 0, "经典数学分析教材"),
            ("interactive", "Integral Visualizer", "https://www.geogebra.org/m/JwVwEeza", 15, "可视化黎曼和"),
        ],
        "exercises": [
            ("easy", "求 ∫(3x² + 2x + 1)dx", "幂法则: ∫xⁿdx = xⁿ⁺¹/(n+1)", "x³ + x² + x + C"),
            ("core", "求 ∫₀¹ x³dx 的值", "先求不定积分，再用基本定理", "F(x) = x⁴/4, ∫₀¹ x³dx = 1/4 - 0 = 0.25"),
            ("challenge", "用黎曼和的思想，求曲线 y = x² 从 0 到 1 围成的面积", "将[0,1] n等分，取右端点，求和→取极限", "lim_{n→∞} Σ(i/n)²·(1/n) = 1/3"),
        ],
        "code": [
            ("黎曼和逼近积分", "用矩形法数值计算定积分，观察 n 增加时精度的变化", "def riemann_sum(f, a, b, n):\n    dx = (b-a)/n\n    total = 0\n    for i in range(n):\n        x = a + i*dx\n        total += f(x) * dx\n    return total\n\ndef f(x): return x**2\n\nfor n in [4, 10, 100, 1000, 10000]:\n    approx = riemann_sum(f, 0, 1, n)\n    print(f'n={n:5d}: ∫x² ≈ {approx:.6f} (精确=1/3={1/3:.6f})')", "n=10000: ∫x² ≈ 0.333283 (精确=0.333333)"),
        ],
        "review": ["定积分和不定积分有什么区别和联系？", "微积分基本定理为什么是'基本'的？", "为什么积分结果要加常数项 C？", "黎曼和求面积时，取左端点、右端点、中点有什么区别？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    8: {
        "title": "微积分基础 — 微分与积分的综合应用",
        "overview": "在建立了导数和积分的直觉后，本周我们系统掌握微积分在现实世界中的应用：优化问题、面积与体积计算、物理中的运动分析。微分与积分联手，成为分析世界的终极工具。",
        "kps": [
            ("极值问题与一阶导数", "f'(x)=0 → 临界点。结合二阶导数 f''(x) 判断极大/极小/鞍点。", "core"),
            ("函数凹凸性与二阶导数", "f''(x) > 0 → 凹向上(凸函数)，f''(x) < 0 → 凹向下。拐点：f''(x)=0。", "core"),
            ("定积分求面积与体积", "两条曲线间的面积: ∫|f(x)-g(x)|dx。旋转体体积: 圆盘法与壳法。", "core"),
            ("微积分在物理中的应用", "位置→速度(v=dx/dt)→加速度(a=dv/dt)。位移 = ∫v dt，路程 = ∫|v| dt。", "core"),
            ("分部积分法", "∫u·dv = uv - ∫v·du。乘积法则的逆运算。选择 u 和 dv 的技巧：LIATE 规则。", "advanced"),
            ("广义积分", "无穷区间上的积分 ∫ₐ^∞ f(x)dx 。无界函数的积分。收敛与发散。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 微积分精髓", "https://www.youtube.com/playlist?list=PLZHQObOWTQDMsr9K-rj53DwVRMYO3t5Yr", 40, "微积分的本质系列"),
            ("video", "Khan Academy: 微积分应用", "https://www.khanacademy.org/math/ap-calculus-ab", 60, "应用题训练"),
            ("book", "《普林斯顿微积分读本》", "", 0, "第8-10章：极值与积分应用"),
            ("interactive", "Calc Visualizer", "https://www.geogebra.org/calculus", 20, "交互式微积分探索"),
        ],
        "exercises": [
            ("easy", "求函数 f(x) = x³ - 6x² + 9x + 1 的极值", "f'(x)=0 找临界点，f''(x) 判断", "f'(x)=3x²-12x+9=3(x-1)(x-3)=0, x=1(极大 f=5), x=3(极小 f=1)"),
            ("core", "求曲线 y = x² 和 y = x 围成的面积", "先找交点，再对差值积分", "交点x=0,1。∫₀¹(x - x²)dx = [x²/2 - x³/3]₀¹ = 1/6"),
            ("challenge", "一物体以 v(t)=3t²-12t+9 m/s 的速度运动(0≤t≤4)，求总位移和总路程", "位移 = ∫v dt，路程 = ∫|v| dt 需分段", "位移=0m(回到了原点)。路程=∫₀¹v dt+∫₁³(-v)dt+∫₃⁴v dt=..."),
        ],
        "code": [
            ("优化求解器", "用数值方法求函数最小值", "import numpy as np\n\ndef f(x): return x**4 - 3*x**3 + 2\n# 用梯度下降求最小值\ndef gradient_descent(f, x0, lr=0.01, steps=1000):\n    x = x0\n    for _ in range(steps):\n        grad = (f(x+1e-7) - f(x-1e-7)) / 2e-7\n        x -= lr * grad\n    return x\n\nmin_x = gradient_descent(f, 2)\nprint(f'最小值在 x={min_x:.4f}, f(x)={f(min_x):.4f}')", "最小值在 x≈2.25, f(x)≈-2.53"),
        ],
        "review": ["极大值和极小值的一阶与二阶导数判据分别是什么？", "定积分求旋转体体积有哪两种方法？", "为啥 f'(x)=0 不一定是极值点？举例。", "数值积分和解析积分各有什么优缺点？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    9: {
        "title": "线性代数：向量空间 — 高维世界的坐标",
        "overview": "线性代数是研究'线性'关系的数学——所有直线、平面、高维空间中的线性变换。向量空间是线性代数的舞台，向量是舞台上的演员。从二维到n维，线性代数让我们用同样的语言描述一切线性系统。",
        "kps": [
            ("向量及其运算", "向量是有方向和大小的量。加法：平行四边形法则。数乘：伸缩。基向量：坐标系的骨架。", "core"),
            ("线性组合与线性相关", "v = c₁v₁ + c₂v₂ + ... + cₙvₙ。一组向量线性相关⇔其中一个能用其他表示。张成空间。", "core"),
            ("向量空间与子空间", "向量空间：对加法和数乘封闭的集合。子空间：穿过原点的直线/平面。", "core"),
            ("内积与范数", "点积 a·b = |a||b|cosθ = a₁b₁+a₂b₂+...+aₙbₙ。范数(长度)：||v|| = √(v·v)。余弦相似度。", "core"),
            ("基与维数", "基是张成空间的最少向量集。维数 = 基中向量的个数。不同基描述同一个空间。", "core"),
            ("正交性与投影", "向量正交 ⇔ 内积为 0。投影：把一个向量分解为平行和垂直两个分量。Gram-Schmidt 正交化过程。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 线性代数的本质", "https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab", 60, "最直观的线性代数"),
            ("book", "《线性代数及其应用》(Strang)", "", 0, "第1-3章：向量空间"),
            ("video", "MIT 18.06: 线性代数", "https://www.youtube.com/playlist?list=PL221E2BBF13BECF6C", 50, "Gilbert Strang 经典课程"),
            ("interactive", "3D Vector Visualizer", "https://www.geogebra.org/3d", 15, "3D 向量可视化"),
        ],
        "exercises": [
            ("easy", "设 u=(1,2), v=(3,4)，求 u+v, 3u, u·v", "直接按分量计算", "u+v=(4,6), 3u=(3,6), u·v=1×3+2×4=11"),
            ("core", "判断向量组 v₁=(1,2), v₂=(3,6) 是否线性相关", "找是否存在不全为零的 c₁,c₂ 使 c₁v₁+c₂v₂=0", "3v₁ - v₂ = 0，所以线性相关"),
            ("challenge", "在 R³ 中，求向量 u=(1,1,1) 在向量 v=(1,0,1) 上的投影", "投影公式: proj_v(u) = (u·v)/(v·v) · v", "u·v=2, v·v=2, proj_v(u) = (1,0,1)"),
        ],
        "code": [
            ("向量运算库", "用 Python 实现基本的向量运算", "import math\n\ndef dot_product(a, b):\n    return sum(ai*bi for ai, bi in zip(a, b))\n\ndef norm(v):\n    return math.sqrt(dot_product(v, v))\n\ndef projection(u, v):\n    return dot_product(u, v) / dot_product(v, v) * v\n\n# 测试\nu = [1, 2, 3]\nv = [4, 5, 6]\nprint(f'u·v = {dot_product(u, v)}')\nprint(f'||u|| = {norm(u):.2f}')\nprint(f'proj_v(u) = {projection(u, v)}')", "u·v = 32\n||u|| = 3.74\nproj_v(u) = [1.66, 2.07, 2.49]"),
        ],
        "review": ["向量空间的'封闭性'是什么意思？", "线性相关和线性无关的本质区别是什么？", "内积的几何意义是什么？", "为什么说基是'最小的生成集'和'最大的无关集'？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    10: {
        "title": "线性代数：矩阵与变换 — 世界的线性映射",
        "overview": "矩阵是向量的'函数'——输入一个向量，输出另一个向量。矩阵描述的是线性变换：旋转、缩放、反射、剪切。从计算机图形学到量子力学，矩阵是描述线性关系的通用语言。",
        "kps": [
            ("矩阵的几何意义", "矩阵的列是基向量变换后的位置。矩阵 × 向量 = 对向量施加线性变换。", "core"),
            ("矩阵乘法", "(AB)ᵢⱼ = ΣAᵢₖBₖⱼ。矩阵乘法对应变换的复合。注意：AB ≠ BA 一般情况。", "core"),
            ("逆矩阵", "A⁻¹A = I。逆矩阵是逆变换。A 可逆 ⟺ det(A) ≠ 0 ⟺ 列向量线性无关。", "core"),
            ("行列式", "行列式测量线性变换对'面积/体积'的缩放比例。det(A)=0 → 降维。", "core"),
            ("线性变换在图形学中的应用", "旋转矩阵 [[cosθ, -sinθ],[sinθ, cosθ]]。缩放矩阵 [[sx,0],[0,sy]]。平移用齐次坐标。", "advanced"),
            ("特征值与特征向量", "Av = λv。特征向量是在变换下只被缩放的'特殊'方向。特征值 λ 是缩放倍数。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 矩阵与变换", "https://www.youtube.com/watch?v=kYB8IZa5AuE", 20, "矩阵的几何直觉"),
            ("book", "《线性代数应该这样学》(Axler)", "", 0, "第1-3章"),
            ("video", "MIT 18.06: 矩阵运算", "https://www.youtube.com/watch?v=ZK3O402wf1c", 50, "Strang 矩阵部分"),
            ("interactive", "Matrix Transform Visualizer", "https://www.geogebra.org/m/XhUvKxsv", 20, "可视化线性变换"),
        ],
        "exercises": [
            ("easy", "计算矩阵乘法 [[1,2],[3,4]] × [[5,6],[7,8]]", "逐行×逐列", "[[19,22],[43,50]]"),
            ("core", "求矩阵 A = [[2,1],[1,2]] 的逆矩阵", "2×2 逆公式: 1/det × [[d,-b],[-c,a]]", "det=3, A⁻¹ = [[2/3, -1/3],[-1/3, 2/3]]"),
            ("challenge", "求矩阵 A = [[0,-1],[1,0]] 的行列式，并解释其几何意义", "det = 0×0 - (-1)×1 = 1", "旋转90°，面积不变。det=1 表示面积在变换后不变"),
        ],
        "code": [
            ("2D 图形变换器", "用矩阵实现 2D 图形的旋转、缩放、平移", "import numpy as np\nimport matplotlib.pyplot as plt\n\n# 三角形的顶点\ntriangle = np.array([[0,0], [1,0], [0.5,1]]).T\n\n# 旋转45度\ntheta = np.radians(45)\nR = np.array([[np.cos(theta), -np.sin(theta)],\n              [np.sin(theta), np.cos(theta)]])\nrotated = R @ triangle\n\n# 缩放 2倍\nS = np.array([[2,0],[0,2]])\nscaled = S @ triangle\n\nprint('原始:', triangle)\nprint('旋转后:', rotated)\nprint('缩放后:', scaled)", "显示变换后的新坐标"),
        ],
        "review": ["矩阵乘法的几何意义是什么？", "为什么矩阵乘法不满足交换律？", "行列式为 0 的矩阵为什么不可逆？", "特征向量和特征值的几何直觉是什么？"],
        "conn": ["natural_science", "computer_science"],
        "minutes": 120,
    },
    11: {
        "title": "概率直觉 — 不确定性的数学",
        "overview": "概率论是研究不确定性的数学。从掷骰子到天气预报，从股票市场到量子力学，概率论告诉我们如何在不确定的世界中做理性决策。",
        "kps": [
            ("概率空间", "样本空间(Ω) + 事件(F) + 概率测度(P)。P(∅)=0, P(Ω)=1, 可列可加性。", "core"),
            ("条件概率与贝叶斯定理", "P(A|B) = P(A∩B)/P(B)。贝叶斯定理: P(A|B) = P(B|A)·P(A)/P(B)。更新信念的数学公式。", "core"),
            ("随机变量", "随机变量是给每个结果赋一个数值的函数。离散型 vs 连续型。概率质量函数 vs 概率密度函数。", "core"),
            ("期望与方差", "期望 E[X] = Σx·P(X=x) 是'加权平均'。方差 Var(X) = E[(X-μ)²] 是'分散程度'。标准差 σ = √Var。", "core"),
            ("常见概率分布", "伯努利分布(抛硬币)、二项分布(n次抛硬币)、正态分布(自然界最常见)、泊松分布(稀有事件)。", "core"),
            ("大数定律与中心极限定理", "大数定律：样本均值→期望值。中心极限定理：大量独立随机变量之和→正态分布。这是统计学的基石。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 概率论直觉", "https://www.youtube.com/playlist?list=PLZHQObOWTQDOjmo3Y6ADm0Sc1Alo3pBz5", 40, "贝叶斯定理可视化"),
            ("book", "《概率论与数理统计》(陈希孺)", "", 0, "国内经典教材"),
            ("video", "Harvard Stat 110: 概率论", "https://www.youtube.com/playlist?list=PL2SOU6wwxB0uwwH80KTQ6ht66KWxbzTIo", 50, "哈佛概率论课程"),
            ("interactive", "Seeing Theory", "https://seeing-theory.brown.edu/", 20, "交互式概率可视化"),
        ],
        "exercises": [
            ("easy", "抛两枚硬币，求至少一个正面的概率", "列出样本空间 {HH, HT, TH, TT}", "P = 3/4"),
            ("core", "一个袋子有3红2蓝，不放回取两次，求两次都取到红球的概率", "P(第一次红) = 3/5, P(第二次红|第一次红) = 2/4", "P = 3/5 × 2/4 = 3/10 = 0.3"),
            ("challenge", "有一种罕见病发病率0.1%，检测准确率99%。某人检测阳性，他真正患病的概率是多少？", "用贝叶斯定理。P(病)=0.001, P(阳|病)=0.99, P(阳|无病)=0.01", "P(病|阳)=0.99×0.001/(0.99×0.001+0.01×0.999)≈9%"),
        ],
        "code": [
            ("蒙特卡洛模拟 π", "用随机投点法估算圆周率", "import random\n\ndef estimate_pi(n):\n    inside = 0\n    for _ in range(n):\n        x, y = random.random(), random.random()\n        if x*x + y*y <= 1:\n            inside += 1\n    return 4 * inside / n\n\nfor n in [100, 1000, 10000, 100000]:\n    pi = estimate_pi(n)\n    print(f'n={n:6d}: π ≈ {pi:.5f} (误差: {abs(pi-3.14159):.5f})')", "n=100000: π ≈ 3.142 (误差逐渐减小)"),
        ],
        "review": ["条件概率 P(A|B) 和 P(A∩B) 有什么区别？", "贝叶斯定理为什么重要？", "期望值不一定是随机变量可能取的值，举例？", "中心极限定理为什么是统计学的基石？"],
        "conn": ["computer_science", "natural_science"],
        "minutes": 120,
    },
    12: {
        "title": "阶段总结与项目实践 — 数学工具箱",
        "overview": "前12周我们走过了从代数到概率论的完整数学之旅。本周不做新知识，而是用综合项目巩固所学，构建自己的'数学工具箱'——一个集成代数计算、函数绘图、微积分运算、线性代数计算的 Python 工具包。",
        "kps": [
            ("知识体系回顾", "代数→几何→函数→指数对数→三角→导数→积分→微积分应用→线性代数→概率。画出知识图谱。", "core"),
            ("跨学科连接复盘", "导数=速度(物理)、积分=累积(物理)、矩阵=变换(计算机图形)、概率=不确定性(一切科学)。", "core"),
            ("数学直觉整理", "列出你学到的所有'数学直觉'——例如：导数看斜率、积分看面积、矩阵看变换、概率看信念。", "core"),
            ("综合项目设计", "设计一个能展示多领域知识的综合项目，如：物理模拟器、数据分析工具、3D 图形引擎基础。", "core"),
            ("查漏补缺", "回顾做题中出错的概念，重新理解。数学不怕慢，就怕夹生。", "advanced"),
            ("为下一阶段准备", "Phase 2 将进入多变量微积分、微分方程、特征值等更高阶主题。提前浏览教材。", "advanced"),
        ],
        "resources": [
            ("video", "3Blue1Brown: 数学思维", "https://www.youtube.com/watch?v=OmJ-4B-mS-Y", 20, "数学思维模式"),
            ("book", "《如何解题》(Polya)", "", 0, "数学问题解决的方法论"),
            ("article", "Phase 1 全部笔记整理", "", 120, "回顾12周的笔记"),
            ("interactive", "GitHub: 创建你的数学工具箱仓库", "https://github.com/new", 30, "代码仓库"),
        ],
        "exercises": [
            ("easy", "整理 Phase 1 数学知识点思维导图", "尝试用纸笔或思维导图软件", "确保每个知识点之间都有连线关系"),
            ("core", "项目：创建 MathToolbox Python 包，集成代数/微积分/线性代数功能", "模块分离、单元测试", "见代码实验"),
            ("challenge", "用所学知识解决一个现实问题，如数据分析/物理模拟等", "自由选题", "需包含至少3个不同的数学领域"),
        ],
        "code": [
            ("MathToolbox 综合项目", "构建一个个人数学工具箱", "# math_toolbox/main.py\nimport math\n\nclass MathToolbox:\n    \"\"\"个人数学工具箱\"\"\"\n    \n    @staticmethod\n    def solve_quadratic(a, b, c):\n        delta = b**2 - 4*a*c\n        if delta < 0: return None\n        return ((-b + math.sqrt(delta))/(2*a),\n                (-b - math.sqrt(delta))/(2*a))\n    \n    @staticmethod\n    def derivative(f, x, h=1e-7):\n        return (f(x+h) - f(x-h))/(2*h)\n    \n    @staticmethod\n    def riemann_sum(f, a, b, n=1000):\n        dx = (b-a)/n\n        return sum(f(a + i*dx) * dx for i in range(n))\n    \n    @staticmethod\n    def dot_product(a, b):\n        return sum(ai*bi for ai, bi in zip(a, b))\n    \n    @staticmethod\n    def binomial_prob(n, k, p):\n        from math import comb\n        return comb(n, k) * p**k * (1-p)**(n-k)\n\n# 测试\nif __name__ == '__main__':\n    tb = MathToolbox()\n    print('二次方程 2x²-4x-6=0:', tb.solve_quadratic(2,-4,-6))\n    print('x²在x=3的导数:', tb.derivative(lambda x:x**2, 3))\n    print('∫x²dx from 0 to 1:', tb.riemann_sum(lambda x:x**2, 0, 1))\n    print('抛10次硬币3次正面:', tb.binomial_prob(10,3,0.5))", "二次方程 2x²-4x-6=0: (3.0, -1.0)\nx²在x=3的导数: 6.0...\n∫x²dx from 0 to 1: 0.333...\n抛10次硬币3次正面: 0.117..."),
        ],
        "review": ["Phase 1 你最大的收获是什么？", "哪个概念你还不太理解？打算怎么补？", "数学和其他两门学科有哪些连接点？", "你发现了哪些'之前没注意到的数学之美'？"],
        "conn": ["computer_science", "natural_science"],
        "minutes": 180,
    },
}

# Phase 2: Math (weeks 13-24) — 简略版
MATH_P2_TEMPLATES = {
    13: ("多变量微积分：梯度", "从一元到多元：偏导数、梯度、方向导数。梯度指向函数增长最快的方向。"),
    14: ("多变量微积分：散度与旋度", "向量场的散度(通量密度)与旋度(环量密度)。散度定理和斯托克斯定理。"),
    15: ("常微分方程", "微分方程描述变化率的关系。谐振子：mx'' + kx = 0。数值解法。"),
    16: ("线性代数深化：特征值", "特征值的计算与应用。对角化。Aⁿ = PDⁿP⁻¹。用于解微分方程组。"),
    17: ("奇异值分解(SVD)", "A = UΣVᵀ。SVD 是最优的矩阵分解。数据压缩、主成分分析(PCA)、推荐系统。"),
    18: ("离散数学：图论", "图 = 顶点 + 边。邻接矩阵、最短路径(Dijkstra)、最小生成树(Kruskal)。"),
    19: ("离散数学：组合数学", "排列、组合、鸽笼原理、容斥原理。生成函数。抽屉原理。"),
    20: ("统计推断基础", "点估计、区间估计、假设检验。t 检验、卡方检验。P 值的含义与误用。"),
    21: ("概率分布深入", "均匀分布、指数分布、伽马分布、贝塔分布。共轭先验。多元正态分布。"),
    22: ("信息论入门", "熵 H(X) = -Σp(x)log₂p(x)。互信息 I(X;Y) = H(X) - H(X|Y)。KL 散度。"),
    23: ("数值计算基础", "浮点数误差。数值稳定性。牛顿法求根。最小二乘法。FFT 算法直觉。"),
    24: ("阶段总结与跨学科项目", "构建一个从数据到决策的完整管道：数据收集→统计分析→建模→可视化。"),
}

# Phase 3: Math (weeks 25-36) — 简略版
MATH_P3_TEMPLATES = {
    25: ("复变函数入门", "复数 z = x + iy。欧拉公式 e^{iθ} = cosθ + i·sinθ。柯西积分公式。"),
    26: ("傅里叶变换直觉", "任何函数可分解为正弦波的叠加。F(ω) = ∫f(t)·e^{-iωt}dt。时域↔频域。"),
    27: ("优化理论入门", "无约束优化：梯度下降、牛顿法。约束优化：拉格朗日乘数法。"),
    28: ("凸优化算法", "凸集与凸函数。单纯形法。对偶性。KTT 条件。"),
    29: ("随机过程初步", "随机游走。布朗运动。维纳过程。鞅。"),
    30: ("马尔可夫链", "状态转移矩阵。稳态分布。MCMC 方法(马尔可夫链蒙特卡洛)。PageRank 算法。"),
    31: ("微分几何直觉", "曲线与曲面的局部几何。曲率。测地线。高斯绝妙定理。"),
    32: ("拓扑学初探", "拓扑空间。连续映射。同胚。基本群。莫比乌斯带与克莱因瓶。"),
    33: ("群论基础", "群的定义：封闭性、结合律、单位元、逆元。对称群。置换群。"),
    34: ("泛函分析初步", "函数空间。巴拿赫空间。希尔伯特空间。算子理论。"),
    35: ("数学在 ML 中的应用", "损失函数、正则化、核方法、流形学习、概率图模型背后的数学。"),
    36: ("阶段总结：三科融合项目", "结合数学、物理、CS 的综合项目选题与实现。"),
}

# Phase 4: Math (weeks 37-52) — 简略版
MATH_P4_TEMPLATES = {
    37: ("领域论文阅读与复现", "选择一篇数学/ML领域论文，精读并尝试复现核心结果。"),
    38: ("前沿数学工具探索", "探索一个你之前没接触过的数学分支。如：范畴论、表示论、代数几何、数论。"),
    39: ("数学研究项目", "选择一个开放问题或应用问题，展开独立研究。"),
    40: ("综合项目冲刺", "全身心投入综合项目的开发与调试。"),
    41: ("综合项目冲刺", "完善项目文档、测试、优化性能。"),
    42: ("综合项目冲刺", "完成项目收尾工作，准备演示。"),
    43: ("知识体系整理", "构建你的个人数学知识图谱。哪些概念是最核心的？它们如何连接？"),
    44: ("知识体系整理", "创建自己的错题本和直觉手册。记录关键的洞见和解题模式。"),
    45: ("挑战性问题研究", "尝试解决数学竞赛题或Kaggle竞赛中的难题。"),
    46: ("挑战性问题研究", "在 Git 上开源你的项目，接受社区反馈。"),
    47: ("年度总结报告", "写一份年度学习总结：你学到了什么？成长了什么？下一步计划？"),
    48: ("成果展示", "准备一个演示(PPT/视频/博客)，展示你的学习和项目成果。"),
    49: ("反思与规划", "回顾全年的学习过程，评估方法的有效性，规划下一年。"),
    50: ("专题深度学习", "选择一个你最感兴趣的领域深入探索。"),
    51: ("跨学科综合", "把三科知识融合在一起做最后的综合项目。"),
    52: ("庆祝与展望", "完成52周学习！回顾旅程，展望未来学习方向。"),
}


# ── 生成器函数 ──────────────────────────────────────

def get_phase(week):
    if week <= 12: return 1
    elif week <= 24: return 2
    elif week <= 36: return 3
    else: return 4

def get_topics_dict():
    return {"math": MATH_TOPICS, "natural_science": NS_TOPICS, "computer_science": CS_TOPICS}


def generate_entry(discipline, week, title, overview, kps, resources, exercises, code, review, conn, minutes):
    """生成单个课程条目 dict"""
    phase = get_phase(week)
    knowledge_points = []
    for kp_title, kp_desc, kp_depth in kps:
        knowledge_points.append({"title": kp_title, "description": kp_desc, "depth": kp_depth})

    res_list = []
    for rtype, rtitle, rurl, rdur, rnote in resources:
        res_list.append({"type": rtype, "title": rtitle, "url": rurl, "duration_minutes": rdur, "note": rnote})

    ex_list = []
    for elevel, eq, ehint, esol in exercises:
        ex_list.append({"level": elevel, "question": eq, "hint": ehint, "solution": esol})

    code_list = []
    for ctitle, cdesc, ccode, cexpect in code:
        code_list.append({"title": ctitle, "description": cdesc, "language": "python", "starter_code": ccode, "expected_output": cexpect})

    return {
        "week": week,
        "discipline": discipline,
        "phase": phase,
        "title": title,
        "overview": overview,
        "knowledge_points": knowledge_points,
        "resources": res_list,
        "exercises": ex_list,
        "code_experiments": code_list,
        "review_questions": review,
        "connected_disciplines": conn,
        "estimated_minutes": minutes,
    }


def generate_math_phase2():
    """生成数学 Phase 2 (week 13-24)"""
    entries = {}
    for week, (title, overview) in MATH_P2_TEMPLATES.items():
        phase = 2
        phase_week = week - 12  # 1-based within phase
        
        # Generate knowledge points based on topic
        kp_map = {
            13: [
                ("偏导数", "∂f/∂x 是固定其他变量时对 x 求导。梯度 ∇f = (∂f/∂x, ∂f/∂y, ...)", "core"),
                ("梯度与方向导数", "方向导数 Dᵥf = ∇f·v̂。∇f 指向 f 增长最快的方向，大小为最大变化率。", "core"),
                ("等高线与梯度", "梯度垂直于等高线。在等高线上 f 不变，梯度方向 f 变化最快。", "core"),
                ("多变量链式法则", "若 x(t), y(t)，则 df/dt = ∂f/∂x·dx/dt + ∂f/∂y·dy/dt。", "core"),
                ("海森矩阵", "二阶偏导数的矩阵。Hᵢⱼ = ∂²f/∂xᵢ∂xⱼ。用于判断多元极值。", "advanced"),
                ("梯度下降算法", "x_{n+1} = x_n - η∇f(x_n)。沿负梯度方向走一小步，迭代到最小值。", "advanced"),
            ],
            14: [
                ("向量场", "每个点(x,y)对应一个向量 F(x,y)=(P(x,y), Q(x,y))。例如：梯度场、电场。", "core"),
                ("散度 div F", "div F = ∂P/∂x + ∂Q/∂y。散度是'通量密度'——向量场的源/汇强度。", "core"),
                ("旋度 curl F", "curl F = ∂Q/∂x - ∂P/∂y。旋度是'环量密度'——旋转的强度。", "core"),
                ("格林定理", "封闭曲线的环量 = 内部旋度的积分。∮F·dr = ∬ curl F dA。", "core"),
                ("散度定理(高斯定理)", "封闭曲面的通量 = 内部散度的积分。∮F·n̂ dS = ∭ div F dV。", "advanced"),
                ("斯托克斯定理", "曲面的旋度通量 = 边界曲线的环量。联系曲线与曲面。", "advanced"),
            ],
            15: [
                ("微分方程基本概念", "含未知函数及其导数的方程。阶数、线性/非线性、初值条件。", "core"),
                ("一阶 ODE：分离变量法", "dy/dx = f(x)g(y) → ∫dy/g(y) = ∫f(x)dx。", "core"),
                ("二阶线性 ODE：谐振子", "mx'' + kx = 0。通解 x(t) = A·cos(ωt + φ)，ω = √(k/m)。", "core"),
                ("阻尼振动", "mx'' + cx' + kx = 0。三种情况：欠阻尼(振荡衰减)、临界阻尼、过阻尼。", "core"),
                ("欧拉方法数值求解", "y_{n+1} = y_n + h·f(x_n, y_n)。差分近似微分。", "advanced"),
                ("相图分析", "把二阶 ODE 写成一阶方程组。相平面上的轨迹。平衡点与稳定性。", "advanced"),
            ],
            16: [
                ("特征值与特征向量的计算", "det(A - λI) = 0 求 λ。再解 (A-λI)v = 0 求 v。", "core"),
                ("对角化", "A = PDP⁻¹，P 的列是特征向量，D 是对角矩阵(特征值)。Aⁿ = PDⁿP⁻¹。", "core"),
                ("对称矩阵的特征值", "对称矩阵有实特征值和正交的特征向量。谱定理。", "core"),
                ("特征值在微分方程中的应用", "dx/dt = Ax → x(t) = c₁e^{λ₁t}v₁ + c₂e^{λ₂t}v₂。稳定性由 λ 实部决定。", "core"),
                ("瑞利商", "R(A,x) = xᵀAx / xᵀx。瑞利商的极值给出最大/最小特征值。", "advanced"),
                ("Google PageRank 算法", "互联网链接矩阵的主特征向量就是网页的 PageRank 值。", "advanced"),
            ],
            17: [
                ("SVD 的定义", "A = UΣVᵀ。U的列是 AAᵀ 的特征向量(左奇异向量)。V的列是 AᵀA 的特征向量(右奇异向量)。Σ 是奇异值矩阵。", "core"),
                ("SVD 的几何意义", "任何线性变换 = 旋转(Vᵀ) → 缩放(Σ) → 再旋转(U)。", "core"),
                ("矩阵的秩与 SVD", "秩 = 非零奇异值的个数。低秩近似：只保留最大的 k 个奇异值。", "core"),
                ("PCA 与 SVD", "PCA = 对数据中心化后做 SVD。主成分 = 右奇异向量。方差 = 奇异值²。", "core"),
                ("图像压缩", "保留前 k 个奇异值压缩图像。k=10 时已经可以大致识别图片内容。", "advanced"),
                ("推荐系统与 SVD", "Netflix Prize 的核心方法：SVD 分解用户×电影矩阵，填补缺失值。", "advanced"),
            ],
            18: [
                ("图的基本概念", "无向图/有向图。度(入度、出度)。路径、回路。连通分量。", "core"),
                ("图的表示", "邻接矩阵、邻接表。各自的空间复杂度和操作复杂度。", "core"),
                ("图的遍历：BFS 与 DFS", "BFS(队列)：最短路径。DFS(栈/递归)：连通分量、拓扑排序。", "core"),
                ("最短路径：Dijkstra 算法", "贪心算法。O(V²) 或 O(ElogV) 用优先队列。不能处理负权边。", "core"),
                ("最小生成树", "Kruskal(并查集)与 Prim(优先队列)算法。连接所有顶点的最小代价。", "advanced"),
                ("图着色与四色定理", "相邻顶点不同色。地图着色问题。四色猜想——第一个用计算机证明的定理。", "advanced"),
            ],
            19: [
                ("排列与组合", "P(n,k) = n!/(n-k)!。C(n,k) = n!/(k!(n-k)!)。二项式系数。", "core"),
                ("鸽笼原理", "n+1 个物品放入 n 个盒子，至少一个盒子有两个物品。看似简单却极其强大。", "core"),
                ("容斥原理", "|A∪B| = |A|+|B|-|A∩B|。推广到 n 个集合。", "core"),
                ("生成函数", "G(x) = Σaₙxⁿ。用代数方法解决计数问题。", "advanced"),
                ("卡特兰数", "C_n = (1/(n+1))C(2n,n)。出栈顺序、二叉树计数、括号匹配。", "advanced"),
                ("组合数学在计算机科学中的应用", "算法分析的计数基础。哈希碰撞概率。密码学中的组合问题。", "advanced"),
            ],
            20: [
                ("点估计", "用样本统计量估计总体参数。矩估计。极大似然估计(MLE)。", "core"),
                ("置信区间", "μ的 95% CI = x̄ ± 1.96·σ/√n。'95%的置信区间包含真实参数'。", "core"),
                ("假设检验", "原假设 H₀ vs 备择假设 H₁。第一类错误(假阳性)和第二类错误(假阴性)。", "core"),
                ("t 检验", "用于小样本均值的比较。t = (x̄-μ)/(s/√n)。自由度 n-1。", "core"),
                ("p 值的含义", "p 值是'在原假设为真时，观察到当前结果或更极端结果的概率'。p<0.05 是常用阈值。", "core"),
                ("p 值的误用与可重复性危机", "p-hacking、多重比较、发表偏倚。统计显著 ≠ 实际显著。贝叶斯替代方案。", "advanced"),
            ],
        }
        
        reviews = [
            f"本周学到的 {title} 最核心的概念是什么？",
            "这个知识点可以和之前学过的什么联系起来？",
            "用一句话向朋友解释你本周学到的内容。",
            "画一张概念图，连接本周的所有知识点。",
        ]
        
        entries[week] = (title, overview, kp_map.get(phase_week, []))
    return entries


def generate_simple_phase(phase_num, topics_dict, discipline_label, prefix=""):
    """生成 Phase 2-4 的简略课程内容"""
    entries = {}
    for idx, topic in enumerate(topics_dict[phase_num]):
        week = (phase_num - 1) * 12 + idx + 1
        entries[week] = (topic, f"第{week}周 {prefix}{topic}。")
    return entries


def main():
    """主生成函数"""
    # 检查已存在的文件，避免覆盖
    existing = set()
    for discipline in ["math", "natural_science", "computer_science"]:
        d = os.path.join(DATA_DIR, discipline)
        if os.path.exists(d):
            for f in os.listdir(d):
                if f.endswith(".json"):
                    existing.add((discipline, int(f.replace("week_", "").replace(".json", ""))))
    
    print(f"已存在的课程文件: {len(existing)} 个")
    
    # 生成详细的 Phase 1 数学 (week 5-12)
    math_p1_filled = 0
    for week, data in MATH_P1_DATA.items():
        entry = generate_entry(
            "math", week, data["title"], data["overview"],
            data["kps"], data["resources"], data["exercises"],
            data["code"], data["review"], data["conn"], data["minutes"]
        )
        filepath = os.path.join(DATA_DIR, "math", f"week_{week:02d}.json")
        if ("math", week) in existing:
            print(f"  跳过已存在: math/week_{week:02d}.json")
            continue
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)
        math_p1_filled += 1
        print(f"  [数学] Phase 1 第{week}周: {data['title']}")
    
    print(f"\n数学 Phase 1 补充完成: {math_p1_filled} 个新文件")
    
    # 生成 Phase 2-4 的简略版模板 (后续可以用 AI 逐步丰富)
    # 这里只生成基础结构，让系统能运行
    
    # 简化的 Phase 2 数学
    math_p2 = generate_simple_phase(2, MATH_TOPICS, "math", prefix="数学·")
    for week, topic_name in math_p2.items():
        if ("math", week) in existing:
            continue
        entry = {
            "week": week,
            "discipline": "math",
            "phase": 2,
            "title": topic_name,
            "overview": f"Phase 2 第{week - 12}周：{topic_name}。在前12周的数学基础上深入多变量微积分、线性代数深化、离散数学和统计推断。",
            "knowledge_points": [
                {"title": topic_name, "description": f"{topic_name} 的核心概念与直觉", "depth": "core"},
                {"title": "深入理解", "description": f"{topic_name} 的更深入探讨和相关扩展", "depth": "core"},
            ],
            "resources": [
                {"type": "video", "title": f"3Blue1Brown: {topic_name}", "url": "https://www.youtube.com/@3blue1brown", "duration_minutes": 20, "note": "建议搜索相关主题视频"},
                {"type": "book", "title": f"《{topic_name}》相关教材", "url": "", "duration_minutes": 0, "note": "参考 Phase 1 教材继续深入学习"},
            ],
            "exercises": [
                {"level": "core", "question": f"根据本周主题 {topic_name}，完成3道练习题", "hint": "使用之前学过的数学工具", "solution": "需结合具体题目内容"},
            ],
            "code_experiments": [
                {"title": f"代码实现：{topic_name}", "description": f"用 Python 实现本周学到的数学概念", "language": "python", "starter_code": "# 请根据具体内容补充实现代码", "expected_output": "按实际运行结果"},
            ],
            "review_questions": [
                f"{topic_name} 的核心直觉是什么？",
                f"这个概念和 Phase 1 中学到的哪个概念最相关？",
                f"用一句话向朋友解释这个概念。",
                f"这个概念在计算机科学或自然科学中有哪些应用？",
            ],
            "connected_disciplines": ["computer_science", "natural_science"],
            "estimated_minutes": 120,
        }
        filepath = os.path.join(DATA_DIR, "math", f"week_{week:02d}.json")
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)
        print(f"  [数学] Phase 2/3/4 第{week}周: {topic_name}")
    
    print(f"\n数学 Phase 2-4 框架完成")

    # ── 自然科学 Phase 1 (week 5-12) ──
    # Electric field, magnetic field, thermodynamics, stat mech, quantum, relativity, cosmology
    ns_p1_data = {
        5: {
            "title": "电磁学：电场直觉",
            "overview": "电场是电荷周围空间的一种特殊状态——你看不见它，但可以通过它感受到力。本周从库仑定律出发，理解电场是'力的传递者'，掌握电场强度的概念和高斯定律。",
            "kps": [
                ("电荷与库仑定律", "F = k·q₁q₂/r²。同号相斥、异号相吸。电荷是量子化的。", "core"),
                ("电场 E", "E = F/q₀。电场是'单位电荷受到的力'。点电荷的电场 E = kQ/r² 沿径向。", "core"),
                ("电场线与电场叠加", "电场线从正电荷出发到负电荷。电场可叠加：E_net = ΣEᵢ。", "core"),
                ("电势与电势差", "电势 V = kQ/r。电势差 ΔV = -∫E·dr。电场指向电势降低的方向。", "core"),
                ("电容与电容器", "C = Q/V。平行板电容 C = ε₀A/d。电容储存能量 E = ½CV²。", "advanced"),
                ("高斯定律", "∮E·dA = Q_enc/ε₀。电场通量 = 内部净电荷/ε₀。对称性简化计算。", "core"),
            ],
            "resources": [
                ("video", "3Blue1Brown: 电磁学直觉", "https://www.youtube.com/watch?v=rB83DpBJQsE", 25, "电场可视化"),
                ("video", "MIT 8.02: 电磁学", "https://www.youtube.com/playlist?list=PLyQSN7X0ro2314mKyUiOILaOC2hk6Pc3j", 50, "Walter Lewin 电磁学"),
                ("book", "《费曼物理学讲义》第二卷", "", 0, "第1-5章：电磁学"),
                ("interactive", "PhET 电场模拟器", "https://phet.colorado.edu/sims/html/charges-and-fields/latest/charges-and-fields_en.html", 20, "交互式电场探索"),
            ],
            "exercises": [
                ("easy", "两个点电荷 q₁=2μC 和 q₂=3μC 相距 0.5m，求它们之间的作用力", "库仑定律 F = kq₁q₂/r²，k=9×10⁹", "F = 9×10⁹ × 2×10⁻⁶ × 3×10⁻⁶ / 0.25 = 0.216N"),
                ("core", "在点电荷 Q=5μC 的电场中，距 Q 0.3m 处的电场强度是多少？", "E = kQ/r²", "E = 9×10⁹×5×10⁻⁶ / 0.09 = 5×10⁵ N/C"),
                ("challenge", "两块平行板面积 0.1m²，间距 0.01m，充电到 100V，求电容和储存的能量", "C = ε₀A/d, E = ½CV²", "C = 8.85×10⁻¹²×0.1/0.01 = 8.85×10⁻¹¹F, E = ½×8.85×10⁻¹¹×10000 = 4.425×10⁻⁷J"),
            ],
            "code": [
                ("点电荷电场可视化", "用 matplotlib 绘制点电荷的电场矢量图", "import numpy as np\nimport matplotlib.pyplot as plt\n\n# 点电荷在原点\nq = 1e-9\nk = 9e9\n\nx = np.linspace(-2, 2, 20)\ny = np.linspace(-2, 2, 20)\nX, Y = np.meshgrid(x, y)\nR = np.sqrt(X**2 + Y**2)\n\nEx = k * q * X / R**3\nEy = k * q * Y / R**3\n\nplt.quiver(X, Y, Ex, Ey)\nplt.scatter([0], [0], color='red', s=100)\nplt.gca().set_aspect('equal')\nplt.title('点电荷的电场分布')\nplt.show()", "显示从原点发散的电场矢量图"),
            ],
            "review": ["电场强度和电场力有什么联系和区别？", "高斯定律的物理意义是什么？对称性如何简化计算？", "电势和电场强度的关系是什么？", "为什么静电屏蔽能工作？"],
            "conn": ["math", "computer_science"],
            "minutes": 90,
        },
        6: {
            "title": "电磁学：磁场与电磁感应",
            "overview": "如果说电场源于电荷，那么磁场源于运动电荷(电流)。磁场的世界同样丰富而奇妙——从指南针到电动机，从发电机到变压器，磁场是电力世界的另一面。电磁感应告诉我们变化的磁场可以产生电场，这是电磁波的源头。",
            "kps": [
                ("磁场与洛伦兹力", "F = qv×B。洛伦兹力总垂直于速度，所以不做功。磁场偏转带电粒子的路径。", "core"),
                ("毕奥-萨伐尔定律", "dB = μ₀Idl×r̂ / 4πr²。电流元产生的磁场。直线电流的磁场 B = μ₀I/2πr。", "core"),
                ("安培环路定律", "∮B·dl = μ₀I_enc。磁场沿闭合环路的积分 = μ₀×内部电流。", "core"),
                ("电磁感应：法拉第定律", "ε = -NdΦ/dt。变化的磁通量产生感应电动势。负号(楞次定律)：感应电流阻碍变化。", "core"),
                ("电感", "L = NΦ/I。自感电动势 ε = -L·dI/dt。电感储存能量 E = ½LI²。", "advanced"),
                ("麦克斯韦方程组(简介)", "四条方程统一了电与磁：高斯电定律、高斯磁定律、法拉第定律、安培-麦克斯韦定律。预言了电磁波。", "advanced"),
            ],
            "resources": [
                ("video", "3Blue1Brown: 磁场", "https://www.youtube.com/watch?v=s4i1JiGkO2c", 20, "磁场直觉"),
                ("video", "MIT 8.02: 电磁感应", "https://www.youtube.com/watch?v=t-n9jQNlVL4", 50, "Walter Lewin 电磁感应"),
                ("book", "《电磁学》(赵凯华)", "", 0, "国内经典教材"),
                ("interactive", "PhET 电磁感应模拟", "https://phet.colorado.edu/sims/html/faradays-law/latest/faradays-law_en.html", 15, "交互式实验"),
            ],
            "exercises": [
                ("easy", "一个质子以 2×10⁶m/s 垂直进入 0.5T 的磁场，求洛伦兹力大小", "F = qvB, q=1.6×10⁻¹⁹C", "F = 1.6×10⁻¹⁹ × 2×10⁶ × 0.5 = 1.6×10⁻¹³N"),
                ("core", "长直导线通 5A 电流，求距导线 0.1m 处的磁感应强度", "B = μ₀I/2πr, μ₀=4π×10⁻⁷", "B = 4π×10⁻⁷×5 / (2π×0.1) = 10⁻⁵T"),
                ("challenge", "线圈面积 0.01m²，电阻 5Ω，磁感应强度在 0.1s 内从 0 均匀变到 0.5T，求感应电流", "ε = -dΦ/dt = -A·dB/dt, I = ε/R", "ε = 0.01×0.5/0.1 = 0.05V, I = 0.05/5 = 0.01A"),
            ],
            "code": [
                ("带电粒子在磁场中的运动", "模拟质子/电子在均匀磁场中的圆周运动", "import numpy as np\nimport matplotlib.pyplot as plt\n\nq, m, B, v0 = 1.6e-19, 1.67e-27, 0.5, 2e6\nr = m*v0/(q*B)  # 回旋半径\nomega = q*B/m    # 角频率\n\nt = np.linspace(0, 2*np.pi/omega, 1000)\nx = r * np.cos(omega*t)\ny = r * np.sin(omega*t)\n\nplt.plot(x, y)\nplt.gca().set_aspect('equal')\nplt.title(f'质子回旋: r={r:.3f}m, ω={omega:.2e}rad/s')\nplt.grid()\nplt.show()", "显示质子的圆形轨迹"),
            ],
            "review": ["洛伦兹力为什么不做功？那磁场如何传递能量？", "楞次定律中负号的物理意义是什么？", "变化的磁场产生电场，变化的电场产生磁场——这预言了什么？", "变压器的工作原理是什么？"],
            "conn": ["math", "computer_science"],
            "minutes": 90,
        },
    }

    # 自然科学 Phase 1 weeks 7-12 (简略)
    ns_p1_simple = {
        7: ("热力学：温度与熵", "温度是分子平均动能的量度。热力学第零定律：热平衡的传递性。第一定律：能量守恒ΔU = Q - W。第二定律：熵增原理。卡诺热机与效率。"),
        8: ("统计物理初步", "统计物理从微观粒子的行为推导宏观热力学。玻尔兹曼分布：P(E)∝e^{-E/kT}。配分函数Z是统计物理的核心。熵的统计诠释 S = k·lnΩ。"),
        9: ("量子力学：波粒二象性", "光的波粒二象性：光电效应(粒子性)和干涉(波动性)。德布罗意波：粒子也有波长 λ = h/p。双缝实验揭示了量子世界的本质。"),
        10: ("量子力学：不确定性原理", "海森堡不确定性原理：Δx·Δp ≥ ħ/2。位置和动量不能同时精确测量。这不是测量误差，而是宇宙的固有性质。波函数 Ψ 和薛定谔方程。"),
        11: ("狭义相对论", "光速不变原理和相对性原理。洛伦兹变换：长度收缩、时间膨胀。质能等价 E = mc²。闵可夫斯基时空：时空不再是分离的。"),
        12: ("宇宙学入门", "大爆炸理论：宇宙从奇点膨胀而来。宇宙微波背景辐射。哈勃定律：星系退行速度与距离成正比。暗物质、暗能量。宇宙的命运。"),
    }
    
    # 自然科学 Phase 2-4 简略
    ns_p2_simple = {
        13: ("计算物理入门：数值模拟", "用计算机求解物理问题的数值方法。有限差分法。龙格-库塔法。蒙特卡洛方法在物理中的应用。"),
        14: ("N体问题模拟", "引力 N 体问题：牛顿引力 + 数值积分。天体轨道模拟。蛙跳积分算法。Particle-Mesh 方法。"),
        15: ("混沌理论", "确定性系统中的随机行为。洛伦兹系统(蝴蝶效应)。三体问题。李雅普诺夫指数。分岔图。"),
        16: ("麦克斯韦方程组深入", "麦克斯韦方程组的微分形式与积分形式。电磁波方程。电磁场的能量与动量。泊印廷矢量。"),
        17: ("热力学第二定律深入", "熵变的计算。熵与信息。热机效率极限。热力学势：自由能、焓、吉布斯自由能。"),
        18: ("信息物理学：麦克斯韦妖", "麦克斯韦妖思想实验。信息与熵的关系。兰道尔原理：擦除1比特信息消耗 kTln2 能量。"),
        19: ("复杂系统科学", "涌现现象：蚂蚁群、鸟群、经济市场。自组织临界性。幂律分布。网络科学。"),
        20: ("分形与自组织", "分形：无限精细的自相似结构。曼德博集合。分形维数。谢尔宾斯基地毯。"),
        21: ("量子计算基础", "量子比特与叠加态。量子门：X门、H门、CNOT。量子纠缠。量子算法：Shor算法、Grover搜索。"),
        22: ("统计力学深入", "正则系综。巨正则系综。玻色-爱因斯坦统计与费米-狄拉克统计。伊辛模型。"),
        23: ("凝聚态物理入门", "晶体结构。能带理论。导体、半导体、绝缘体。超导现象。量子霍尔效应。"),
        24: ("阶段总结：三科融合项目", "结合物理、数学、CS 的综合项目。选题：混沌系统模拟、量子计算模拟器、天体物理模拟等。"),
    }

    ns_p3_simple = {
        25: ("天体物理入门", "恒星的诞生与死亡。白矮星、中子星、黑洞。赫罗图。核聚变与元素合成。"),
        26: ("粒子物理标准模型", "基本粒子：夸克、轻子、规范玻色子。希格斯机制。量子电动力学(QED)。费曼图。"),
        27: ("广义相对论", "等效原理：引力=加速。时空弯曲。爱因斯坦场方程。黑洞。引力波。"),
        28: ("量子场论概念", "量子场论：粒子是场的激发。狄拉克方程。反物质。重整化。量子电动力学。"),
        29: ("神经科学基础", "神经元模型。动作电位。突触传递。神经可塑性。脑功能分区。"),
        30: ("生物物理学入门", "生物分子物理。蛋白质折叠。DNA的结构与力学。分子马达。主动运输。"),
        31: ("地球系统科学", "地球的圈层结构。板块构造。大气环流与洋流。碳循环。气候系统。"),
        32: ("气候建模入门", "气候系统的数值模拟。大气环流模型。温室效应与反馈机制。气候预测的不确定性。"),
        33: ("科学哲学", "科学的划界问题。证伪主义(Karl Popper)。科学革命(Thomas Kuhn)。范式转换。"),
        34: ("科技论文写作", "学术论文结构。文献检索与引用。数据可视化。科学写作风格。LaTeX入门。"),
        35: ("前沿论文阅读", "选择一篇你感兴趣领域的近期论文，精读后做一次论文报告。"),
        36: ("阶段总结：项目展示", "展示你的科研项目/论文复现/科普文章。接受反馈。"),
    }

    ns_p4_simple = {
        37: ("领域论文阅读与复现", "选择一篇物理/自然科学论文精读复现"),
        38: ("前沿工具探索", "探索新领域的知识和技术"),
        39: ("科学研究项目", "开展独立研究"),
        40: ("综合项目冲刺", "综合项目开发"),
        41: ("综合项目冲刺", "综合项目完善"),
        42: ("综合项目冲刺", "综合项目收尾"),
        43: ("知识体系整理", "整理自然科学知识体系"),
        44: ("知识体系整理", "完善个人学习笔记"),
        45: ("开放科学问题探索", "探讨前沿开放问题"),
        46: ("开放科学问题探索", "社区交流与分享"),
        47: ("年度总结报告", "完成年度总结"),
        48: ("成果展示", "准备成果展示"),
        49: ("反思与规划", "反思全年学习"),
        50: ("专题深度研究", "专题深入探索"),
        51: ("跨学科综合", "跨学科综合项目"),
        52: ("庆祝与展望", "庆祝完成！"),
    }

    # ── 计算机科学 Phase 1 (week 5-12) ──
    cs_p1_simple = {
        5: ("数据结构：栈与队列", "栈：后进先出(LIFO)。队列：先进先出(FIFO)。用数组和链表实现。应用：函数调用栈、BFS队列、表达式求值。"),
        6: ("数据结构：哈希表", "哈希函数把任意输入映射到有限范围。负载因子、再散列。冲突解决：链地址法、开放地址法。哈希表的 O(1) 平均查找。"),
        7: ("算法：排序与搜索", "选择排序O(n²)、归并排序O(n log n)、快速排序O(n log n)。二分搜索O(log n)。排序算法的下界Ω(n log n)。"),
        8: ("算法：递归思维", "递归三要素。递归的栈实现。递归转迭代。经典问题：汉诺塔、排列生成、八皇后。"),
        9: ("算法：动态规划入门", "动态规划核心：最优子结构 + 重叠子问题。斐波那契(记忆化)。背包问题。最长公共子序列。"),
        10: ("面向对象编程", "类与对象。封装、继承、多态。SOLID原则。设计模式：单例、工厂、策略。"),
        11: ("Git版本控制", "Git的核心：快照而非差异。工作区→暂存区→仓库。分支与合并。GitHub协作流程。"),
        12: ("命令行与开发者工具", "Shell基础：ls、cd、grep、awk。Vim/VS Code编辑器。Makefile与自动化。调试器、分析器。"),
    }

    cs_p2_simple = {
        13: ("计算机组成原理基础", "冯·诺依曼架构。CPU：ALU+控制单元+寄存器的数据通路。指令流水线。缓存层次结构。"),
        14: ("操作系统：进程与线程", "进程：独立的内存空间。线程：共享内存的轻量级进程。上下文切换。并发与并行。锁与同步。"),
        15: ("操作系统：内存管理", "虚拟内存。分页与分段。MMU。页面置换算法(LRU、FIFO)。内存分配(伙伴系统、slab)。"),
        16: ("网络基础：TCP/IP", "OSI七层模型。IP地址与子网。TCP三次握手与四次挥手。UDP vs TCP。DNS解析流程。"),
        17: ("数据库基础：SQL", "关系模型。SQL：SELECT、JOIN、GROUP BY、子查询。事务ACID。索引(B+树)。范式化。"),
        18: ("机器学习：线性回归", "监督学习。线性模型 y = wx + b。最小二乘法。梯度下降训练。过拟合与正则化。"),
        19: ("机器学习：分类算法", "逻辑回归。决策树。随机森林。SVM(支持向量机)。KNN。模型评估：精度、召回率、F1。"),
        20: ("神经网络入门", "感知机。多层网络。激活函数(ReLU、Sigmoid)。反向传播。梯度消失。"),
        21: ("深度学习框架基础", "PyTorch/TensorFlow基础。张量操作。自动求导。模型构建与训练。GPU加速。"),
        22: ("Web开发入门", "HTTP请求/响应。HTML + CSS + JavaScript基础。前后端交互。Flask/Django快速开发。"),
        23: ("API设计与REST", "RESTful API设计原则。GET/POST/PUT/DELETE。状态码。API版本控制。Swagger文档。"),
        24: ("阶段总结：全栈项目", "构建一个全栈 Web 应用：数据库→后端API→前端界面→部署上线。"),
    }

    cs_p3_simple = {
        25: ("编译原理直觉", "词法分析→语法分析→语义分析→中间代码→优化→目标代码。LL与LR解析。抽象语法树(AST)。"),
        26: ("并行计算基础", "多线程编程。OpenMP。MPI。CUDA编程。并行算法的设计。阿姆达尔定律。"),
        27: ("分布式系统入门", "CAP定理。RPC。一致性算法(Paxos、Raft)。分布式存储。MapReduce。"),
        28: ("强化学习基础", "MDP(马尔可夫决策过程)。Q学习。深度Q网络(DQN)。策略梯度。AlphaGo。"),
        29: ("自然语言处理入门", "词嵌入(Word2Vec、GloVe)。RNN/LSTM。Transformer架构。BERT与GPT。"),
        30: ("计算机视觉基础", "卷积神经网络(CNN)。图像分类。目标检测(YOLO)。语义分割。生成对抗网络(GAN)。"),
        31: ("系统设计初步", "设计大规模系统：系统拆解、数据库设计、缓存策略、负载均衡、微服务。"),
        32: ("安全与密码学基础", "对称加密(AES)。非对称加密(RSA)。哈希函数(SHA)。数字签名。HTTPS与TLS。"),
        33: ("区块链与去中心化", "区块链数据结构。共识机制(PoW、PoS)。智能合约。以太坊与DApp。"),
        34: ("云计算与DevOps", "AWS/Azure/GCP。Docker容器化。Kubernetes编排。CI/CD流水线。基础设施即代码。"),
        35: ("技术论文阅读", "选读一篇经典 CS 论文，如 MapReduce、BigTable、GFS 等，精读并总结。"),
        36: ("阶段总结：综合项目", "综合应用 CS 各领域知识，完成一个高质量的项目。"),
    }

    cs_p4_simple = {
        37: ("AI前沿论文阅读", "精读并复现一篇前沿AI论文"),
        38: ("前沿技术探索", "探索新兴技术领域"),
        39: ("开源项目贡献", "参与开源项目贡献"),
        40: ("综合项目冲刺", "综合冲刺"),
        41: ("综合项目冲刺", "综合冲刺"),
        42: ("综合项目冲刺", "综合冲刺"),
        43: ("知识体系整理", "整理知识体系"),
        44: ("知识体系整理", "完善个人技术博客"),
        45: ("技术创新探索", "探索创新方向"),
        46: ("技术创新探索", "技术分享与交流"),
        47: ("年度总结", "年度学习总结"),
        48: ("成果展示", "展示学习成果"),
        49: ("反思与规划", "反思与规划"),
        50: ("专题深度研究", "专题深入学习"),
        51: ("跨学科综合", "跨学科融合项目"),
        52: ("庆祝与展望", "庆祝52周完成"),
    }

    # ── 生成所有文件 ──
    total_new = 0

    for discipline, p1_data, p2_data, p3_data, p4_data in [
        ("math", MATH_P1_DATA, MATH_P2_TEMPLATES, MATH_P3_TEMPLATES, MATH_P4_TEMPLATES),
        ("natural_science", {**ns_p1_data, **ns_p1_simple}, ns_p2_simple, ns_p3_simple, ns_p4_simple),
        ("computer_science", cs_p1_simple, cs_p2_simple, cs_p3_simple, cs_p4_simple),
    ]:
        discipline_dir = os.path.join(DATA_DIR, discipline)
        os.makedirs(discipline_dir, exist_ok=True)
        
        # Phase 1 detailed
        for week, data in p1_data.items():
            if (discipline, week) in existing:
                continue
            if isinstance(data, tuple):
                title, overview = data
                entry = generate_entry(discipline, week, title, overview, 
                    [("核心概念", f"{title} 的核心概念", "core")],
                    [("video", f"{title} 讲解", "", 30, "搜索相关视频")],
                    [("core", "完成本周练习题", "参考教材", "自行验证")],
                    [("代码实践", "实现本周的算法/概念", "# 自行完成", "按实际输出")],
                    [f"本周 {title} 的关键概念是什么？", "如何用代码实现？", "这个知识有什么实际应用？", "和之前的知识有什么联系？"],
                    ["math", "computer_science"] if discipline == "natural_science" else ["natural_science", "computer_science"],
                    90
                )
            else:
                entry = generate_entry(discipline, week, data["title"], data["overview"],
                    data.get("kps", [("核心概念", "本周核心知识", "core")]),
                    data.get("resources", [("video", "搜索相关视频", "", 30, "")]),
                    data.get("exercises", [("core", "完成练习题", "参考教材", "自行验证")]),
                    data.get("code", [("代码实践", "实现概念", "# 自行完成", "按实际输出")]),
                    data.get("review", ["关键概念？", "有何应用？", "与之前知识的联系？"]),
                    data.get("conn", ["math", "computer_science"]),
                    data.get("minutes", 90),
                )
            
            filepath = os.path.join(discipline_dir, f"week_{week:02d}.json")
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(entry, f, ensure_ascii=False, indent=2)
            total_new += 1
            print(f"  [{discipline}] 第{week}周: {entry['title']}")

        # Phase 2-4 template
        for phase_data in [p2_data, p3_data, p4_data]:
            for week, data in phase_data.items():
                if (discipline, week) in existing:
                    continue
                title, overview = data if isinstance(data, tuple) else (data, f"第{week}周课程")
                entry = generate_entry(discipline, week, title, overview,
                    [("核心概念", f"{title} 的核心概念", "core")],
                    [("video", f"{title}", "", 30, "搜索相关视频")],
                    [("core", "完成本周练习", "参考教材", "自行验证")],
                    [("代码实践", "实现概念", "# 自行完成", "按实际")],
                    [f"{title} 的关键概念？", "有何应用？"],
                    ["math", "computer_science"] if discipline != "math" else ["natural_science", "computer_science"],
                    120
                )
                filepath = os.path.join(discipline_dir, f"week_{week:02d}.json")
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(entry, f, ensure_ascii=False, indent=2)
                total_new += 1
                print(f"  [{discipline}] 第{week}周: {title}")
    
    print(f"\n{'='*48}")
    print(f"  生成完成！新增课程文件: {total_new}")
    print(f"  {'='*48}")
    print(f"  完整课程现已覆盖 52 周 × 3 学科 = 156 课时")
    print(f"  {'='*48}")


if __name__ == "__main__":
    main()
