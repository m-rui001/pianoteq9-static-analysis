# Pianoteq 9 引擎设计解析

## 数学原理与可读代码重建

---

## 0. 关于本文

### 0.1 定位

本文是 Pianoteq 9.0.2 引擎的**设计层面**重建。它回答的问题是：

- 这个物理建模钢琴引擎用了哪些数学？
- 参数系统如何把 UI 的 0..1 映射到物理量？
- 音频内核的递推结构是什么？
- 运行时如何在多个 SIMD 变体之间分派？
- 文件格式与自动化接口的结构是什么？

本文**刻意剥离**反汇编细节 —— 虚拟地址、寄存器分配、指令字节序列、PE 节布局、异常目录结构一概不出现。原始的逐地址论证保存在配套文档中（见 §0.4）。本文只保留数学推导与可读的 C/C++ 重建。

### 0.2 素材范围

本文是**全部前序文档的汇总**，素材覆盖：

| 来源 | 规模 | 本文吸收的内容 |
|---|---|---|
| 主文档 §1–§6、§8–§13 | 约 1,000 行 | 资源容器、预设格式、参数系统概览、自动化接口 |
| 归档 §7.1–§7.88 | 33,366 行 | 引擎架构、DSP 内核、参数系统、混淆框架、运行时设施 |
| 附录 G §3.1–§3.88 | 45,729 行 | 内核数学的完整展开、插值器家族、参数→系数管线 |
| 附录 G §3.89–§3.112 | 13,234 行 | 量化器、映射器、递归锁、异常体系 |
| 附录 E | 16,022 行 | 常量、函数、表、字符串的语义（仅取数学含义） |
| **合计** | **约 109,000 行** | — |

### 0.3 可信度分级

全文使用四个标记：

| 标记 | 含义 |
|---|---|
| **【确证】** | 由控制流与数据流唯一确定，语义无歧义 |
| **【推导】** | 由确证事实加数学/工程约束推出，逻辑链完整但有替代解释 |
| **【推测】** | 符合证据但缺乏独立验证，读者应保留判断 |
| **【未还原】** | 结构已知，语义未能确定 |

**本文对旧结论的纠正**共 **28 处**，均以「★ 纠正旧结论」标出并在正文说明理由。全文结构：

| 章 | 内容 | 关键数学 |
|---|---|---|
| §1 | 数学基础层 | Smith 除法 / Kahan 平方根 / 相位对齐 / Cayley-Hamilton / 系数闭式 / Cody-Waite 归约 / NR 求逆 |
| §2 | 参数系统 | 六层路径求值 / 编码解码互逆 / 三态比较器 / 折线简化 / 参数→系数管线 / 加权几何平均 |
| §3 | 音频 DSP 内核 | 二阶谐振器 / 分解型动机 / 频率权重极值 / 加权 Gram-Schmidt / 分音裁剪 / 频域合成 |
| §4 | 运行时基础设施 | SIMD 分派 / API 虚拟化 / 间接调用混淆 / 字符串加密 / Base32 / 递归锁 / CFG |
| §5 | 文件格式 | `.ptq` XML / 资源容器 / 乐器描述符 / 自动化接口 / i18n |
| §6 | 设计模式总结 | 14 条贯穿全局的设计原则 |
| §7 | 未还原清单 | 按模块分类的遗留项 |

### 0.4 边界

本文**不含**任何授权、许可、激活或保护机制的绕过分析。文中提及的 API 虚拟化层仅描述其**加载与缓存机制**，不涉及其在授权判定中的角色；§5.5 的自动化接口只记录**接口结构**（方法名、签名、端点）。本文亦不含可执行的补丁。

**全部结论来自静态分析。目标二进制未被执行。**

### 0.5 配套文档

| 文档 | 行数 | 内容 |
|---|---|---|
| `Pianoteq9_Deep_Reverse.md` | 12,760 | 主文档：113 轮逐地址逆向论证，含全部纠正记录 |
| `appendix_G_dsp_kernel.md` | 13,234 | DSP 内核专题：内核数学的完整展开 |
| `appendix_E_addresses.md` | 16,022 | 地址索引：常量、函数、表、字符串的完整映射 |
| `MEMORY.md` | 10,129 | 轮次纪要：每轮的核心发现、纠正、遗留项 |
| `archive/Pianoteq9_sec7.1-7.88.md` | 33,366 | §7.1–§7.88 归档 |
| `archive/appendix_G_sec3.1-3.88.md` | 45,729 | 附录 G §3.1–§3.88 归档 |

---

## 1. 数学基础层

引擎的数学层是一个自包含的数值库，为频域合成与参数拟合提供原语。三个子系统：复数运算、稠密矩阵分解、定点幂。

### 1.1 复数运算

复数以 `{double re; double im;}` 存储（16 字节）。三个核心运算全部采用**数值稳定形式**，而非教科书直接公式。

#### 1.1.1 复数除法 —— Smith 算法【确证】

标准公式

$$\frac{a + bi}{c + di} = \frac{(ac + bd) + (bc - ad)i}{c^2 + d^2}$$

在 $|c|, |d| \sim 10^{200}$ 时失效：分母 $c^2 + d^2$ 溢出为 `Inf`，结果全为 `NaN`。引擎改用 Smith 算法：

$$r = \frac{d}{c} \quad \text{或} \quad \frac{c}{d} \quad (\text{取绝对值较大者作分母})$$

$$d' = c + r d \qquad \Longrightarrow \qquad |d'| \le 2\max(|c|, |d|)$$

$$\text{result} = \frac{(a + b r) + (b - a r)i}{d'}$$

**关键性质**：$|r| \le 1$ ⟹ $ar, br$ 不放大；$|d'| \le 2\max(|c|,|d|)$ ⟹ 只要输入可表示，中间量就不溢出。这是 LAPACK `zladiv` 与 C99 Annex G 的标准做法。

```c
// 复数除法：a /= b（原地）
void complex_div(complex_t* a, const complex_t* b)
{
    const double br = b->re, bi = b->im;

    // 溢出 / NaN 前置检查：|x| >= 0x7FF0000000000000
    if (fabs(br) >= INFINITY || fabs(bi) >= INFINITY)
        goto nan;

    const double ar = a->re, ai = a->im;

    if (fabs(br) > fabs(bi)) {
        // 分支 A：以实部为分母
        const double r = bi / br;          // |r| <= 1
        const double d = br + r * bi;      // |d| <= 2*max
        if (!isfinite(d) || d == 0.0) goto nan;
        a->re = (ar + ai * r) / d;
        a->im = (ai - ar * r) / d;
    }
    else if (bi != 0.0) {
        // 分支 B：以虚部为分母
        const double r = br / bi;
        const double d = bi + r * br;
        if (!isfinite(d) || d == 0.0) goto nan;
        a->re = (ar * r + ai) / d;
        a->im = (ai * r - ar) / d;
    }
    else {
        // 分支 C：纯实数除数 ⟹ SIMD 快速路径
        // 一次 divpd 完成两个 double 的除法
        a->re /= br;
        a->im /= br;
    }
    return;

nan:
    a->re = a->im = 0x7FF8000000000000;   // IEEE 754 quiet NaN
}
```

**设计要点**：

- 前置检查用整数寄存器做掩码比较（`|x| >= Inf` 位模式），避免触发浮点异常
- 纯实数除数走 `divpd` 打包路径，一次指令算完两个分量
- 三条失败路径写入同一个 qNaN 常量，行为一致

#### 1.1.2 复数平方根 —— 防相消形式【确证】

设 $z = a + bi$，$w = x + yi$，$w^2 = z$：

$$x^2 - y^2 = a, \quad 2xy = b \quad \Longrightarrow \quad x^2 + y^2 = \sqrt{a^2+b^2} \triangleq r$$

$$x^2 = \frac{r + a}{2}, \qquad y^2 = \frac{r - a}{2}$$

当 $a < 0$ 时，$r + a = r - |a|$ 发生**灾难性相消**（$r$ 与 $|a|$ 量级相近）。改用：

$$x = \frac{t}{2}, \qquad t = \sqrt{2(r + |a|)}$$

$$y = \frac{b}{t} \quad (a < 0) \qquad \text{或} \qquad y = \frac{|b|}{t} \quad (a \ge 0,\ \text{符号另定})$$

**关键性质**：$r + |a|$ 恒正 ⟹ 无相消；$t$ 恒正 ⟹ 除法安全。这是 Kahan / LAPACK `zsqrt` 的标准做法。

```c
complex_t complex_sqrt(complex_t z)
{
    const double a = z.re, b = z.im;

    if (a == 0.0) {
        // 特例：纯虚数 ⟹ 避免 0/0
        const double s = sqrt(fabs(b) * 0.5);
        return (complex_t){ s, (b < 0) ? -s : s };
    }

    const double r = sqrt(a * a + b * b);       // 模长
    const double t = sqrt(2.0 * (r + fabs(a))); // 稳定形式
    const double re = t * 0.5;

    double im;
    if (a < 0)  im = b / t;                     // a<0：直接除
    else        im = (b < 0 ? -1.0 : 1.0) * (fabs(b) / t);

    return (complex_t){ re, im };
}
```

**特例的必要性**：当 $a = 0$ 时 $r = |b|$，$t = \sqrt{2|b|}$，$x = t/2 = \sqrt{|b|/2}$。代码用 `sqrt(|b| * 0.5)` 显式计算，避免 `sqrt(2|b|)` 再乘 `0.5` 引入的额外舍入。

#### 1.1.3 复数 Givens 旋转【确证】

QR 分解中用复数 Givens 旋转消去非对角元。旋转参数通过复数乘法求得，再做 L1 归一化。

```c
// 求 Givens 旋转参数，使 a 与 b 正交
void givens_params(complex_t a, complex_t b, complex_t x,
                   double* cos_out, double* sin_out)
{
    const complex_t da = { a.re - x.re, a.im - x.im };
    const complex_t db = { b.re - x.re, b.im - x.im };

    // 普通复数乘法 db * da（非共轭）
    const double prod_re = db.re * da.re - db.im * da.im;
    const double prod_im = db.re * da.im + db.im * da.re;

    // 正交化修正：减去另一组复数乘积
    const double fix_re = p.re * q.re - p.im * q.im;
    const double fix_im = p.re * q.im + p.im * q.re;

    const double rot_re = prod_re - fix_re;
    const double rot_im = prod_im - fix_im;

    // L1 归一化：norm = Σ|Δᵢ|
    const double norm = fabs(d1) + fabs(d2) + fabs(d3) + fabs(d4);

    *cos_out = rot_re / norm;
    *sin_out = rot_im / norm;
}
```

**旋转应用的阈值**：$|A_{i,i+1}| < (|A_{i,i}| + |A_{i+1,i+1}|) \cdot 2\varepsilon$ 时**不旋转**。该阈值是旋转构造阈值（$1\varepsilon$）的 **2 倍** —— 对应旋转把 $A_{i,i+1}$ 消为零时，其模长平方与对角元乘积相关，判据需放宽容差。

#### 1.1.4 相位对齐（gauge fixing）【确证】

复数系数向量 $\mathbf{v} \in \mathbb{C}^n$ 在极点拟合中有一个**全局相位自由度**：$\mathbf{v}$ 与 $\mathbf{v}e^{i\phi}$ 给出完全相同的幅度谱拟合结果。若不固定，优化问题的 Jacobian **秩亏**，秩揭示 QR 会误报「秩 < n」。

引擎的做法是把向量旋转/缩放到**首元素为实数 1**：

$$w = \frac{v_0}{|v_0|\cdot(|v_0| + \|\mathbf{v}\|)}, \qquad \mathbf{v}' = \mathbf{v}\cdot w, \qquad v'_0 := 1 + 0i$$

```c
// 复数向量归一化 + 相位对齐
void cvector_gauge_fix(cvector* v)
{
    // ── 1. 模长 ──
    double norm2 = 0.0;
    for (cplx* p = v->data; p != v->end; ++p)
        norm2 += p->re*p->re + p->im*p->im;
    const double norm = sqrt(norm2);                  // ‖v‖
    const double m0 = cplx_abs(v->data[0]);           // |v[0]|

    if (norm == 0.0) goto finalize;                   // 全零向量 ⟹ 跳过旋转

    double c1, c2;                                     // 乘子 w = c2 + c1·i
    if (m0 == 0.0) {
        c2 = 1.0 / norm;                              // 特例：首元素为零
        c1 = 0.0;
    } else {
        // ── 防溢出缩放：先除以 mx = max(|re|,|im|) ──
        const double mx = fmax(fabs(v->data[0].re), fabs(v->data[0].im));
        const cplx a = { v->data[0].re / mx, v->data[0].im / mx };
        const cplx b = { m0 / mx, 0.0 };
        const cplx r = complex_div(a, b);             // Smith 除法（§1.1.1）
        c2 = r.re / (m0 + norm);
        c1 = r.im / (m0 + norm);
    }

    // ── 2. 原地复数乘法 v[i] *= w ──
    for (cplx* p = v->data; p != v->end; ++p) {
        const double re = p->re, im = p->im;
        p->re = re*c2 - im*c1;
        p->im = re*c1 + im*c2;
    }

finalize:
    // ── 3. NaN/Inf 检测：x·0.0 == 0.0 对有限数恒真，对 NaN/±Inf 失败 ──
    if (!(v->data[v->n-1].re * 0.0 == 0.0))
        memset(v->data, 0, v->n * sizeof(cplx));       // 清零全部

    // ── 4. 首元素单位化 ──
    v->data[0] = (cplx){ 1.0, 0.0 };
}
```

**分母 $|v_0|\cdot(|v_0| + \|\mathbf{v}\|)$ 的选取**【推导】：由

$$\frac{1}{z} = \frac{\bar z}{|z|^2} = \frac{\bar z}{|z|\cdot|z|}$$

若直接用 $|z|^2$，当 $|z| \sim 10^{-160}$ 时下溢为 0。改用 $|z|\cdot(|z| + \|\mathbf{v}\|)$：因 $|z| + \|\mathbf{v}\| \ge |z|$，乘积不小于 $|z|$，当 $|z|$ 极小而 $\|\mathbf{v}\|$ 正常时仍可表示。

**双重防溢出**：调用者先除以 `mx` 缩放到 $[-1,1]$，Smith 除法内部再取 $r = d/c$（$|r| \le 1$）保证 $d' = c + rd \le 2$。每一层独立保证不溢出 —— 纵深防御。

**NaN 检测技巧**【确证】：`x * 0.0 == 0.0` 对任何**有限数**恒真，对 **NaN**（`NaN·0 = NaN`）与 **±Inf**（`Inf·0 = NaN`）失败。一条乘法加一条比较完成 `isfinite(x)` —— 比 `andps` + `cmp` + `ja` 更短。代价是触发 `FE_INVALID` 标志（说明未启用严格 FP 异常模式）。

#### 1.1.5 零模长剔除【确证】

极点拟合的输出向量里，被抗混叠上限或幅度阈值滤掉的谐波系数被**精确置 0**。这些零元素会污染后续的 `log` / `1/mag` 运算（产生 `-Inf` / `NaN`），所以要先物理删除：

```c
void remove_zero_elements(cvector* v)
{
    cplx* p = v->data;
    while (p < v->end) {
        const double mag2 = p->re*p->re + p->im*p->im;
        if (mag2 == 0.0) {                             // ★ 严格等于，非 < eps
            memmove(p, p + 1, (char*)v->end - (char*)(p + 1));
            v->end -= 1;                               // 元素 16 B
            // 不推进 p ⟹ 重新检查同一位置
        } else {
            ++p;
        }
    }
}
```

**为什么用 `== 0.0` 而非 `< eps`**【推导】：两级流水分工 —— 上游的秩裁剪用**阈值**置零（处理数值噪声），本函数用**严格等于**删除（只删确定无意义的元素）。若用 `< eps` 会误删有效但很小的元素（如低频极点的虚部）。

**NaN 保留**：判零用 `ucomisd` + `jp`，NaN 走「保留」分支 —— 保守策略。

**原地 `memmove` 的复杂度**【推导】：零元素稀少时平均接近 $O(n)$；原地操作避免额外分配，符合音频实时线程的约束。

#### 1.1.6 极坐标分解【确证】

复数向量到双 `double[]` 的分解，输出**归一化角频率**与**幅度/衰减**：

```c
// out_A[i] = 归一化角频率（圈数）；out_B[i] = 虚部
void polar_decompose(const cplx* in, double* out_A, double* out_B,
                     size_t n, double eps)
{
    const double c = 2.0 * eps * M_PI;                 // eps 从「圈」换算到「弧度」
    for (size_t i = 0; i < n; ++i) {                   // 4 路展开
        out_A[i] = fabs(c + in[i].re) / (2.0 * M_PI);  // = |eps + re/(2π)|
        out_B[i] = in[i].im;
    }
}
```

**数学含义**：`re/(2π)` 是归一化相位（圈数），`eps` 是相位偏移保护，取绝对值保证非负。极点/零点的 `(频率, 衰减)` 表示正是频域内核所需。

**为什么加 `2·eps·π`**【推导】：`π` 因子把 `eps` 从「圈数」单位换算到「弧度」单位，使 `c` 与 `re`（弧度）同量纲；取绝对值保证 `out_A[i] ≥ 0`。

**4 路展开**：循环体只有 2 次 `addsd` + 1 次 `divsd` + 1 次 `andps` + 2 次 `movsd`，循环开销占比高 ⟹ 展开 4 次减少 75% 分支。每次步进 64 字节（4 × 16 B）⟹ 硬件预取友好。

#### 1.1.7 均值归一化与最小二乘【确证】

```c
// A[i] = 相对偏差；B[i] = 加权修正；分配 n+1 个系数 ⟹ 多项式拟合
void mean_normalize(const float* v, size_t n, float* A, float* B)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) sum += v[i];
    const double mean = sum / (double)n;

    for (size_t i = 0; i < n; ++i) {
        const double r = v[i] / mean;                   // 归一化比值
        A[i] = (float)(r - 1.0);                        // 相对偏差
        B[i] = (float)((1.0 - A[i]) * 0.5 / mean);      // = (1 − r/2)/mean
    }
    // 后续分配 n+1 个 double ⟹ 最小二乘系数求解
}
```

**$B[i]$ 的化简**【推导】：设 $r = v[i]/\text{mean}$，

$$B[i] = \frac{(1 - (r-1))\cdot 0.5}{\text{mean}} = \frac{(2 - r)\cdot 0.5}{\text{mean}} = \frac{1 - r/2}{\text{mean}}$$

当 $r = 2$ 时 $B = 0$；当 $r = 0$ 时 $B = 1/\text{mean}$。这是**加权最小二乘的权重**或**多项式基函数**。

**`n+1` 个系数**【推导】：分配 `n+1` 而非 `n` 个元素 ⟹ 目标是 $n$ 次多项式拟合（$n+1$ 个系数），或带常数项的最小二乘。

---

### 1.2 稠密矩阵库

矩阵库是模板化的，同一算法头文件被实例化为 `float` / `double` / `complex<double>` 三种元素类型。**索引顺序是模板的可配置参数** —— 同一库中同时存在列主序与行主序实例。

#### 1.2.1 布局与索引【确证】

```c
// 矩阵对象
struct matrix {
    void*  data;   // 数据指针
    void*  end;    // data + rows*cols*elem_size
    void*  cap;    // 容量末端
    size_t rows;
    size_t cols;
};

// 矩阵视图（子矩阵）：携带父矩阵 + 偏移，支持原地操作无拷贝
struct matrix_view {
    void*  reserved;
    size_t rows;
    size_t cols;
    size_t stride;
    void*  data;
    void*  offset_field;
    void*  offset_field2;
    size_t parent_rows;
    size_t reserved2;
    struct matrix* parent;
    struct matrix* parent2;
};
```

| 实例 | 索引公式 | 元素 |
|---|---|---|
| 列主序 | `addr(i,j) = data + (cols*j + i)*8` | `double` |
| 行主序 | `addr(i,j) = data + (i*cols + j)*8` | `double` |
| 稠密方阵 | `addr(i,j) = data + (i*cols + j)*16` | `complex<double>` |

列主序与 BLAS / LAPACK（Fortran）一致；复数方阵用行主序，服务于频域应用。

**对角线索引**：列主序下 `addr(i,i) = cols*i + i = (cols+1)*i`；行主序下 `addr(i,i) = i*cols + i = i*(cols+1)`。两者都化简为 `(cols+1)*i`，这是识别「对角线操作」的可靠特征。

#### 1.2.2 秩揭示 QR 分解【确证】

主算法是**秩揭示 QR（Rank-Revealing QR）**：列主元选择 → Householder 消元 → 迭代重分解 → 三角求解。

```c
// 秩揭示 QR：自动确定数值秩
void qr_rank_revealing(matrix* A, matrix* b, matrix* out, double eps)
{
    const size_t cols = A->cols;
    matrix T = make_matrix(cols, cols);
    copy_rows(A, &T);                        // 工作副本

    bool transposed = A->flags.transposed;
    preprocess(&T, out, transposed);

    double cur_eps = eps;
    size_t rank = 0, prev_rank = SIZE_MAX;
    size_t stable_count = 0;
    size_t total_iters  = 0;

    while (rank < cols) {
        // 列主元选择 + 阈值秩裁剪
        size_t pivot_dim;
        size_t* pivot = alloc_pivot(cols);
        rank = select_pivot_and_trim(&T, &pivot_dim, pivot, cur_eps);

        if (rank >= cols) break;

        const size_t remaining = cols - rank;

        // 秩稳定计数：连续 10 / 20 次不变 ⟹ 触发特殊策略
        if (stable_count == 10 || stable_count == 20)
            force_accept = true;

        // 构造两个子矩阵视图（原地，无拷贝）
        matrix_view sub_a = view_of(&T, rank, remaining);
        matrix_view sub_b = view_of(&T, rank, remaining, /*offset*/);

        // Householder 变换
        householder(&sub_a, &sub_b, transposed, cur_eps);

        // 容差翻倍
        cur_eps = 2.0 * cur_eps;

        // 重新选主元
        const size_t new_rank = select_pivot_and_trim(&T, &pivot_dim, pivot, cur_eps);

        if (new_rank != prev_rank) stable_count = 0;
        else                        stable_count++;
        prev_rank = new_rank;
        rank = new_rank;

        // 总迭代上限
        if (++total_iters >= cols * 100)
            throw_numerical_failure();
    }

    // 后处理：累积 Q
    if (!transposed) accumulate_Q(&T);

    // 三角求解 R·x = b ⟹ 最小二乘解 x = R⁻¹Qᵀb
    triangular_solve(&T, b, out, pivot);
}
```

**迭代策略的数学含义**【推导】：

1. 用当前容差 $\varepsilon$ 做列主元 QR，得秩 $r$
2. 若 $r < \text{cols}$，放宽容差（$\varepsilon \leftarrow 2\varepsilon$）重试
3. 秩稳定 10 / 20 次 ⟹ 触发「强制接受」或切换策略
4. 总次数超 $\text{cols} \times 100$ ⟹ 数值失败，抛异常

**应用场景**：极点/留数拟合需要**自动确定模型阶数** —— RRQR 的秩就是有效极点数。这解释了为何引擎不硬编码阶数。

#### 1.2.3 阈值秩裁剪【确证】

内层的秩裁剪用两个判据：

```c
// 阈值消元：逐步消去数值噪声，暴露真实秩
void trim_rank(matrix* A, size_t i, size_t j, double eps, double threshold)
{
    complex_t a = A(i, j), b = A(i+1, j), c = A(i, j+1);
    const double mod_a = cabs(a), mod_b = cabs(b), mod_c = cabs(c);

    // 相对判据：与相邻元素比较（局部尺度）
    const bool rel_fail = mod_a < (mod_b + mod_c) * eps;
    // 绝对判据：全局下限
    const bool abs_fail = mod_a < threshold;

    if (rel_fail || abs_fail)
        A(i, j) = (complex_t){ 0.0, 0.0 };
}
```

#### 1.2.4 对角线扫描定秩【确证】

```c
// 从后往前扫描对角线，统计非零元个数
size_t diagonal_rank(const matrix* A, size_t start, size_t* out_remaining)
{
    size_t rank = 0;
    size_t j = start;

    if (A->cols <= 2) {                  // 平凡情形
        *out_remaining = 0;
        return A->cols;
    }

    while (j > 0) {
        --j;
        const complex_t d = A(j, j);

        // re == 0 且 im == 0 ⟹ 秩++；NaN 或非零 ⟹ 停止
        if (d.re == 0.0 && d.im == 0.0) {
            ++rank;
            continue;
        }
        break;
    }

    *out_remaining = j;
    return rank;
}
```

**NaN 处理**：`ucomisd` 后用 `jp`（奇偶标志）判 NaN —— NaN 视为**非零**，扫描停止。这是防御性设计：一旦出现 NaN 就停止累加秩，避免污染结果。

#### 1.2.5 对角线清零的幂等优化【确证】

```c
// 若对角线已全为 0 ⟹ 跳过清零
void zero_diagonal_if_needed(matrix* A)
{
    const double scan = max_abs_diagonal(A);
    if (scan == 0.0) return;             // 幂等优化

    const size_t n = min(A->rows, A->cols);
    for (size_t i = 0; i < n; ++i)
        A(i, i) = 0.0;
}
```

#### 1.2.6 状态空间递推的 Cayley-Hamilton 推导【确证】

矩阵库的秩揭示 QR 服务于一个**状态空间形式的二阶谐振器**（见 §3.1）。该递推的状态转移矩阵是：

$$\begin{bmatrix} A' \\ B' \end{bmatrix} = \underbrace{\begin{bmatrix} c_B c_A & c_B \\ c_B^2 c_A & c_B c_A + c_B^2 \end{bmatrix}}_{M} \begin{bmatrix} A \\ B \end{bmatrix}$$

**迹与行列式（代数恒等式）**：

$$\operatorname{tr}(M) = 2c_A c_B + c_B^2$$

$$\det(M) = c_B c_A (c_B c_A + c_B^2) - c_B \cdot c_B^2 c_A = c_B^2 c_A^2 + c_B^3 c_A - c_B^3 c_A = (c_A c_B)^2$$

**由 Cayley-Hamilton 定理** $M^2 = \operatorname{tr}(M)\cdot M - \det(M)\cdot I$：

$$y[n+2] = \operatorname{tr}(M)\cdot y[n+1] - \det(M)\cdot y[n]$$

**这正是标准二极点谐振器** $y[n] = 2r\cos\omega\cdot y[n-1] - r^2\cdot y[n-2]$。

**数值验证**（$c_A = 0.45, c_B = 0.88$，40 帧）：

```
p = 2·cA·cB + cB² = 1.5664
q = −(cA·cB)²     = −0.156816
max |y[n+2] − (p·y[n+1] + q·y[n])| = 2.328e-10
|y| 量级                              = 2.252e+06
⟹ 相对误差 ≈ 1.0e-16（机器精度）✓
```

#### 1.2.7 系数闭式与稳定充要条件【确证】

由 $\operatorname{tr}(M) = 2r\cos\omega$、$\det(M) = r^2$ 反解 $(c_A, c_B)$：

$$r = |c_A c_B|, \qquad \cos\omega = \frac{\operatorname{tr}(M)}{2r} = 1 + \frac{c_B}{2c_A}$$

取 $c_A c_B = -r$（负支，唯一使 $c_B^2 \ge 0$ 的分支）：

$$\boxed{c_B = 2\sqrt r\cdot\cos\frac{\omega}{2}, \qquad c_A = -\frac{\sqrt r}{2\cos(\omega/2)}}$$

**数值验证**（8 位小数精确一致）：

| $r$ | $\omega$ | $c_B$ | $c_A$ | $\operatorname{tr}$ | $2r\cos\omega$ | $\det$ | $r^2$ |
|---|---|---|---|---|---|---|---|
| 0.9000 | 30° | `+1.83271540` | `−0.49107461` | `1.55884573` | `1.55884573` | `0.81000000` | `0.81000000` |
| 0.9500 | 60° | `+1.68819430` | `−0.56273143` | `0.95000000` | `0.95000000` | `0.90250000` | `0.90250000` |
| 0.8000 | 120° | `+0.89442719` | `−0.89442719` | `−0.80000000` | `−0.80000000` | `0.64000000` | `0.64000000` |
| 0.9900 | 5° | `+1.98808086` | `−0.49796767` | `1.97246550` | `1.97246550` | `0.98010000` | `0.98010000` |
| 0.7000 | 170° | `+0.14583945` | `−4.79979861` | `−1.37873085` | `−1.37873085` | `0.49000000` | `0.49000000` |

**符号与单调性**：$c_A$ 恒负、$c_B$ 恒正（$\cos(\omega/2) > 0$ 对 $\omega \in (0,\pi)$）。比值

$$\frac{c_B}{c_A} = -4\cos^2\frac{\omega}{2} = -2(1 + \cos\omega)$$

| $\omega$ | $\cos\omega$ | $c_B/c_A$ | $c_B$ | $c_A$ |
|---|---|---|---|---|
| $\to 0$ | $\to +1$ | $\to -4$ | $\to 2\sqrt r$ | $\to -\sqrt r/2$ |
| $\pi/2$ | $0$ | $-2$ | $\sqrt{2r}$ | $-\sqrt{r/2}$ |
| $\to \pi$ | $\to -1$ | $\to 0$ | $\to 0$ | **$\to -\infty$** |

**★ 稳定振荡的充要条件**：

$$\cos\omega \in [-1, 1] \iff \frac{c_B}{2c_A} \in [-2, 0] \iff \frac{c_B}{c_A} \in [-4, 0]$$

$$\boxed{c_A \text{ 与 } c_B \text{ 必须异号，且 } 0 < |c_B/c_A| \le 4, \quad |c_A c_B| < 1}$$

**同号必然失败**【确证】：$c_A > 0, c_B > 0$ ⟹ $\cos\omega = 1 + c_B/(2c_A) > 1$ ⟹ 极点为实数 ⟹ 无振荡（纯衰减/发散）。

| $c_A$ | $c_B$ | $c_B/c_A$ | $\|c_A c_B\|$ | $\cos\omega$ | $\omega$ | 稳定 |
|---|---|---|---|---|---|---|
| `+0.50` | `+0.90` | `+1.800` | `0.450` | **`+1.900`** | — | ❌ |
| `+0.45` | `+0.88` | `+1.956` | `0.396` | **`+1.978`** | — | ❌ |
| `−0.70` | `+0.60` | `−0.857` | `0.420` | `−0.571` | `124.85°` | ✅ |
| `−0.40` | `+0.70` | `−1.750` | `0.280` | `−0.125` | `97.18°` | ✅ |
| `−0.50` | `+0.80` | `−1.600` | `0.400` | `−0.200` | `101.54°` | ✅ |
| `−0.90` | `+0.30` | `−0.333` | `0.270` | `−0.833` | `146.44°` | ✅ |
| `−0.25` | `+0.90` | `−3.600` | `0.225` | `+0.800` | `36.87°` | ✅ |

#### 1.2.8 两个钳位的数学根因【确证】

**钳位一：$\omega \le 0.9\pi$ —— 防 $\omega \to \pi$**

$$\omega \to \pi \implies \cos\frac{\omega}{2} \to 0 \implies c_A = -\frac{\sqrt r}{2\cos(\omega/2)} \to -\infty$$

$\omega = 0.9\pi$ 时 $\cos(81°) = 0.15643$，$c_A = -3.196\sqrt r$（有界）。钳位把 $|c_A|$ 限制在 $3.2\sqrt r$ 以内。

**钳位二：$\cos\omega \le 0.99999988$ —— 防 $\omega \to 0$**

$$\cos\omega \le 0.99999988 \implies \frac{c_B}{c_A} = -2(1+\cos\omega) \ge -3.99999976$$

**保证 $|c_B/c_A| \le 3.99999976 < 4$** —— 严格落在稳定区间 $[-4, 0]$ 的**内部**。

若 $\cos\omega$ 达到 1.0，则 $c_B/c_A = -4$ 恰在边界，$\omega = 0$（DC），谐振器退化为纯实极点：$\det = r^2$、$\operatorname{tr} = 2r$ ⟹ 特征值 $r$ 为**重根**（临界阻尼）。

**★ 两个钳位各防一个边界**：

| 钳位 | 方向 | 防止的失效 |
|---|---|---|
| $\omega \le 0.9\pi$ | $\omega \to \pi$ | $c_A \to -\infty$（系数发散） |
| $\cos\omega \le 0.99999988$ | $\omega \to 0$ | $c_B/c_A \to -4$（退化到 DC 临界阻尼） |

**与增益偏移的关联**【推导】：DC 附近的分音需要极低的增益 —— 这解释了「钳位 $\cos\omega$ 的同时把幅度偏移设为 `1044.4158`」的观察：偏移量把 DC 附近分音的增益压到极低。

#### 1.2.9 状态空间型 vs 直接型【重要澄清】

同一谐振器有两种参数化，**它们不同构**：

| 项 | 直接型（Direct Form） | 状态空间型（State-Space） |
|---|---|---|
| 递推 | $y[n] = a_1 y[n-1] + a_0 y[n-2]$ | $[A';B'] = M[A;B]$ |
| 系数 | $a_0 = -r/(2\cos\omega)$, $a_1 = r^2(4\cos^2\omega-1)$ | $c_A, c_B$（见 §1.2.7） |
| 状态 | 延迟线 $y[n-1], y[n-2]$ | 耦合状态 $A, B$（就地更新） |
| 乘法 | 每状态 2 次 | 每状态 2 次 |

**数值对比**（$r = 0.90, \omega = 30°$）：$a_1 = +1.620000$ vs $c_B c_A = -0.900000$ —— 明显不等。

**状态空间型的数值优势**【推导】：

1. **$c_B$ 是同组 8 个分音共享的标量因子** ⟹ 单条广播乘法指令
2. **递归与激励项天然分离** ⟹ 激励内核可直接叠加 FIR 项
3. **无延迟线** ⟹ $A$/$B$ 就地更新，不需要额外缓冲区
4. **水平归约可成对批处理**（见 §3.1.6）

#### 1.2.10 复数 QR 分解管线【确证】

矩阵库的顶层入口是一条六步管线：

```c
void complex_qr_pipeline(const cvector* src, cmatrix* Q, cmatrix* R)
{
    // 1. 剔除零模长元素（§1.1.5）
    cvector work = *src;
    remove_zero_elements(&work);

    // 2. 构造工作向量
    cvector v = make_vector(work.data, work.n);

    // 3. 构造工作矩阵
    cmatrix A = make_matrix(work.n, 1);

    // 4. 复数除法预处理（归一化）
    for (size_t i = 0; i < work.n; ++i)
        A(i, 0) = complex_div(v.data[i], v.data[0]);

    // 5. ★ 复数秩揭示 QR 分解
    rank_revealing_qr(&A, Q, R);

    // 6. 释放临时对象
    free_vector(&v);
    free_matrix(&A);
}
```

**设计意图**【推导】：秩揭示 QR 的典型用法是**迭代重加权最小二乘（IRLS）**或 **Levenberg-Marquardt** —— 每次迭代重新分解，但 $Q^Tb$ 与回代可复用 $Q$ 的累积结果。把求解分离（**QR 主函数只做分解，不含三角求解**）允许调用者：只做分解（秩判定/条件数估计）、分解+求解、分解+多右端项求解。

**为什么 QR 主函数不含三角求解**【推导】：库提供**原语**，不绑定策略 —— 这与「通用稠密矩阵库」的定位一致。

#### 1.2.11 两种精度层级【确证】

| 层 | 数据类型 | 元素 | 判据 |
|---|---|---|---|
| **DSP 层** | `float` | 4 B | `movss` / `ucomiss` / 步长 4 |
| **极点拟合** | `float` | 4 B | 向量截断按 4 B 移位 |
| **数学库** | `double` 复数 | 16 B | 16 B 对齐 / `{double re; double im;}` |
| **参数系统** | `float` | 4 B | 默认值字段 |

**精度按「误差预算」分配**【推导】：

- **极点拟合是近似过程**：从频响采样拟合极零点，本身有模型误差 ⟹ `float` 足够
- **QR 分解 / 极坐标分解要求数值稳定**：复数除法、秩裁剪、Givens 旋转都对舍入敏感 ⟹ 必须 `double`
- **内存与速度**：`float` 省一半内存、快一倍 SIMD 吞吐 ⟹ 拟合阶段数据量大

**数据流**：

```
极点拟合（float）
      ↓
频域内核（double）
      ├─ 内部调用数学库（QR / Givens / 复数运算）
      └─ 极坐标分解 → 滤波器系数
```

#### 1.2.12 矩阵库的数值防护【确证】

**`is_finite` 的无分支实现**：

```c
// (|x| − Inf) 的借位落入符号位 ⟹ shr 63 提取 ⟹ 零分支
bool is_finite(double x)
{
    const uint64_t u = bit_cast<uint64_t>(x) & 0x7FFFFFFFFFFFFFFF;   // |x|
    return (u - 0x7FF0000000000000ull) >> 63;                        // |x| < Inf ?
}
```

**为什么用借位而非比较**【推导】：音频线程中**分支预测失败会破坏实时性** ⟹ 无分支实现是 DSP 代码的通用追求。同一技巧在 denormal 冲刷（§3.8）、NaN 检测（§1.1.4）中反复出现。

**除零守卫**：$|\Delta x| > 10^{-30}$ 才做除法，否则取默认值 1.0（或 0.0）。阈值 `1e-30` 是双精度下的安全下界 —— 远小于任何有意义的物理量间隔。

**常量池共享**：绝对值掩码 `0x7FFFFFFF`×4 被 5 个函数共 9 次使用，编译器合并常量池。

---

### 1.3 定点十的幂

格式化层需要精确的 $10^k$。引擎用 128 位定点数查表实现，这是全库中数学密度较高的部分。

#### 1.3.1 算法结构【确证】

将 $k$ 分解为 $k = 27q + r$，其中 $r \in [0, 27)$：

$$10^k = 10^{27q} \cdot 10^r$$

主表存 $10^{27q}$（归一化 128 位定点数），副表存 $10^r$ 的精确值。乘法后做 128 位归一化。

```c
// 计算 10^k 的 128 位定点数
uint128 pow10_fixed(int k)
{
    const int q = k / 27;               // 商
    const int r = k - q * 27;           // 余数（0..26）

    const uint128 main_tab = MAIN_TABLE[q];    // ceil(norm128(10^(27q - 292)))
    const uint64  sub_tab  = SUB_TABLE[r];     // 5^r（精确）

    // 组合：10^k = 2^k · 5^k
    const uint128 prod = mul128(main_tab, sub_tab);

    // 归一化 + 舍入
    return norm128(prod) + epsilon;
}
```

#### 1.3.2 `div 27` 的数学根源【推导】

为什么选 27？根源是：

$$5^{27} < 2^{64} \le 5^{28}$$

- $5^{27} = 7{,}450{,}580{,}596{,}923{,}828{,}125 \approx 7.45 \times 10^{18} < 2^{64} \approx 1.84 \times 10^{19}$ ✓
- $5^{28} = 3.725 \times 10^{19} > 2^{64}$ ✗

因此 **27 是 $5$ 的幂能装进 64 位无符号整数的最大指数**。副表用 64 位整数存 $5^r$（$r \le 26$），主表用 128 位存归一化的 $10^{27q}$。这个选择让副表**完全精确**（无舍入误差）。

**`log2(10)` 的定点表示**：$0x1A934F$ —— 用于计算 $10^k$ 的二进制指数部分。

---

### 1.4 向量化初等函数

引擎自带一套**单精度向量化初等函数**（4 路 `float` 并行），全部是 FDLIBM / Cephes / Intel 数学库的标准实现，而非自研。

#### 1.4.1 4 路 `cos` —— Cody-Waite 归约 + Cephes 极小极大【确证】

```c
// 4 路 cos（单精度，Cephes 变体）
__m128 cos4(__m128 x)
{
    // ── 1) 象限归约：k = 偶数化的 ceil(|x|·4/π) ──
    __m128 ax = abs_ps(x);
    __m128i k = cvttps_epi32(mul_ps(ax, 1.2732395f));   // 4/π = 1.2732395447
    k = add_epi32(k, 1);
    k = and_si128(k, 0xfffffffe);                        // 偶数化

    // ── 2) Cody-Waite 三段式 π/4 拆分 ──
    // k·π/4 = k·(π/4 第1段) + k·(π/4 第2段) + k·(π/4 第3段)
    // 第 1 段 = 0.78515625 = 201/256 ⟹ 精确的二进制小数
    __m128 fk = cvtepi32_ps(k);
    __m128 r  = add_ps(ax, mul_ps(fk, -0.78515625f));
    r = add_ps(r, mul_ps(fk, -0.00024187565f));
    r = add_ps(r, mul_ps(fk, -3.774895e-08f));
    // 三段之和 = 0.78539816339 ≈ π/4 = 0.78539816340 ✓

    // ── 3) 极小极大多项式（r ∈ [−π/4, π/4]）──
    __m128 r2 = mul_ps(r, r);
    // cos_poly = ((r²·2.4433157e-05 − 0.0013887316)·r² + 0.041666646)·r⁴ − r²·0.5 + 1.0
    __m128 cp = mul_ps(r2, 2.4433157e-05f);
    cp = add_ps(cp, -0.0013887316f);
    cp = mul_ps(cp, r2);
    cp = add_ps(cp, 0.041666646f);
    cp = mul_ps(cp, mul_ps(r2, r2));
    cp = add_ps(cp, mul_ps(r2, -0.5f));
    cp = add_ps(cp, 1.0f);
    // sin_poly = ((r²·(−0.00019515296) + 0.008332161)·r² − 0.16666655)·r²·r + r
    __m128 sp = mul_ps(r2, -0.00019515296f);
    sp = add_ps(sp, 0.008332161f);
    sp = mul_ps(sp, r2);
    sp = add_ps(sp, -0.16666655f);
    sp = mul_ps(sp, mul_ps(r2, r));
    sp = add_ps(sp, r);

    // ── 4) 象限选择 + 符号 ──
    __m128i m = cmpeq_epi32(and_si128(k, 2), 0);        // (k&2)==0 ?
    __m128  mask = castsi128_ps(m);                     // 全 1 = 选 sin_poly
    __m128  res = or_ps(andnot_ps(mask, cp), and_ps(mask, sp));
    // 符号位：(~k & 4) << 29 ⟹ 置 float32 的 bit 31
    __m128i sgn = slli_epi32(andnot_si128(k, 4), 29);
    return xor_ps(res, castsi128_ps(sgn));
}
```

**为什么三段拆分**【推导】：$k\cdot(\pi/4)$ 的乘法在单精度下会丢精度（$k$ 是小整数但 $\pi/4$ 不是二进制小数）。把 $\pi/4$ 拆成三段，第 1 段 `0.78515625 = 201/256` 是**精确的二进制小数**，第 2、3 段补偿余量 —— 这是标准的 Cody-Waite 归约。

**为什么用极小极大而非泰勒级数**【推导】：系数对照泰勒级数 —— `0.041666646 ≈ 1/24`、`−0.0013887316 ≈ −1/720`、`2.4433157e-05 ≈ 1/40920`、`−0.16666655 ≈ −1/6`、`0.008332161 ≈ 1/120`。极小极大拟合在相同多项式次数下**比泰勒级数少舍入误差**（误差均匀分布在区间内，而非在端点集中）。

**★ 3 参数变体同时输出 sin 与 cos**【确证】：另有 3 参数版本，同一归约与多项式，把 sin 写回逐分音数组（$\sin\omega$）⟹ 系数生成用一次调用同时得到 $\sin\omega$ 与 $\cos\omega$（避免两次归约）。

**象限选择真值表验证**（令 $k = 2m$，则 $x \approx m\pi/2 + r$）：

| $m \bmod 4$ | `(k−2)&2` | 选用 | `(k−2)&4` | 符号 | 结果 |
|---|---|---|---|---|---|
| 0 | ≠0 | cos_poly | ≠0 | + | `cos r` |
| 1 | =0 | sin_poly | =0 | − | `−sin r` |
| 2 | ≠0 | cos_poly | =0 | − | `−cos r` |
| 3 | =0 | sin_poly | ≠0 | + | `sin r` |

对照 $\cos(m\pi/2 + r)$ 的真值表完全吻合 ✓。输入先取绝对值 —— cos 是偶函数，无影响。

#### 1.4.2 4 路 `exp2`【确证】

```c
// 4 路 2^x（单精度）
__m128 exp2_4(__m128 x)
{
    x = min_ps(x, EXP2_MAX);                    // 钳上限
    x = max_ps(x, EXP2_MIN);                    // 钳下限

    __m128 t = add_ps(mul_ps(x, 1.442695f), 0.5f);   // x·log2(e) + 0.5
    __m128 n = cvttps_epi32(t);                      // 截断
    // 向下取整修正：若 t < n ⟹ n -= 1
    __m128 fl = sub_ps(t, cvtepi32_ps(n));
    n = sub_ps(n, and_ps(cmp_lt_ps(t, cvtepi32_ps(n)), 1.0f));

    __m128 f = sub_ps(t, n);                         // 小数部分
    // 多项式逼近 2^f（f ∈ [0,1)）
    __m128 p = poly_exp2(f);

    // 乘 2^n（指数位拼接）
    __m128i ei = slli_epi32(add_epi32(castps_si128(n), 127), 23);
    return mul_ps(p, castsi128_ps(ei));
}
```

**为什么用 `exp2` 而非 `expf`**【推导】：衰减半径

$$r = e^{-1/(f_s\tau)} = 2^{-1/(f_s\tau\ln 2)}$$

把 $1/(f_s\tau\ln 2)$ 预先折进缩放系数，省掉一次 `ln2` 乘法与 `expf` 的额外开销。

#### 1.4.3 `logf` —— 双路径【确证】

```c
float logf(float x)
{
    const uint32_t u = bit_cast<uint32_t>(x);
    const uint32_t a = u & 0x7FFFFFFF;

    // inf / NaN / 零 / 负数 的边界处理
    if (a >= 0x7F800000) {
        if (u == 0x7F800000) return x;              // +inf → +inf
        if (u == 0xFF800000) return NAN;            // −inf
        return NAN;
    }
    if (!(x > 0.0f)) {
        if (x == 0.0f) return -INFINITY;
        return NAN;                                  // 负数
    }

    const int e = (int)(a >> 23) - 0x7F;             // 指数（减偏置）
    const uint32_t m = a & 0x7FFFFF;                 // 尾数
    // 次正规数：归一化处理（e == 0）

    const float f = fabsf(x - 1.0f);
    float lf;
    if (f < 0.0625f) {                               // ★ 阈值 1/16
        // ── 小偏差路径：泰勒多项式 ──
        // 常量：1/3、0.5、3.194618329871446e-05、1/80、1/12
        lf = taylor_log_small(x - 1.0f);
    } else {
        // ── 大偏差路径：有理式 ──
        // t = (x−1)/(2+(x−1))
        lf = rational_log_large(x - 1.0f);
    }

    // ── 最终合成：e × ln2 ──
    // ln2 的 float 近似 = 0.693115234375
    return lf + (float)e * 0.693115234375f;
}
```

**关键常量**：`0.0625f = 1/16` 是分支阈值；`0.693115234375 ≈ ln(2)` 是指数项的 float 近似。

**为什么分两条路径**【推导】：$|x-1| < 1/16$ 时泰勒级数收敛极快（高阶项可忽略）；大偏差时泰勒级数收敛慢，改用有理式 $(x-1)/(2+(x-1))$ 变换 —— 该变换把区间压缩，使多项式逼近仍然有效。

#### 1.4.4 `expf` —— 64 项查表【确证】

```c
float expf(float x)
{
    const uint32_t ix = bit_cast<uint32_t>(x) & 0x7FFFFFFF;

    if (ix >= 0x42B00000) {                          // |x| >= 88.722839
        if (ix >= 0x7F800000) {                      // inf / NaN
            if (x == +INFINITY) return x;
            if (x == -INFINITY) return 0.0f;
            return NAN;
        }
        const double t = (double)x * LOG2E;
        if (t >= 8192.0)  return overflow(x);        // 上溢阈值 2^13
        if (t < -9600.0) return underflow(x);        // 下溢阈值
    }

    const double xd = (double)x;
    const double t  = xd * (64.0 * LOG2E);           // ★ 64·log2(e) = 92.33248261689366
    const int32_t k = (int32_t)t;
    const double r  = xd - (double)k * LN2_HI;       // FMA 减法

    const uint32_t j = (uint32_t)k & 0x3F;           // ★ 64 项表索引
    const int32_t  m = (k - (int32_t)j) >> 6;        // 指数部分

    const double P = EXP2_TAB[j];                    // 2^(j/64) 查表
    const double s = r * r;
    double p = (P1 * r + 0.5) * s + r;               // P1 = 1/6
    double q = p * P + P;

    // 2^(64m) 的指数构造
    const uint64_t scale = (uint64_t)(m + 0x3FF) << 52;
    return (float)(q * bit_cast<double>(scale));
}
```

**★ `64·log2(e)` 的意义**：查表索引直接是 `k & 0x3f`（64 项表），$m = (k-j)/64$ 是 $2^{64m}$ 的指数。64 项表把 $[0, 1)$ 的指数区间分成 64 份，配合 3 阶多项式达到单精度要求。

#### 1.4.5 `pow` —— FDLIBM 双版本【确证】

引擎有**两份 `pow` 实现**，由分派器按 CPU 特性选择：

| 版本 | 指令集 | 大小 | 特点 |
|---|---|---|---|
| SSE2 版 | `mulsd`/`addsd`/`subsd` | 2032 B | 显式 Horner |
| **AVX/FMA 版** | `vmulsd`/`vfmadd213sd`/`vfmadd231sd` | **1872 B** | **融合乘加减少中间舍入** |

**FMA 版更小**（1872 < 2032 B）因为 FMA 把 `mul`+`add` 合并为单指令。

**共用常量表**：

| 常量 | 值 | 语义 |
|---|---|---|
| ln(2) 高位 | `0.6931471805598903` | 精确拆分 |
| ln(2) 低位 | `5.497923018708371e-14` | 补偿余量 |
| P1 / P2 / P3 | `1/6` / `1/24` / `1/120` | $2^f$ 多项式 |
| `2^52` | `4503599627370496.0` | 舍入魔法数 |
| `2^1023/√2` | `369.3299304675746` | 边界处理 |

**三张 128 项查表**：`ln(1+2^-j)` 的高位 / 中位 / 低位（32 字节步长）—— 三级拆分让 `log2(x)` 的查表部分达到接近双精度的准确度。

**快速路径**【确证】：当 $|x| \in [2^{-6}, 2^5]$ 且 $|y| < 2^{-12}$ 时，直接返回

$$\text{pow}(x, y) \approx x + y$$

这是 FDLIBM 的经典近似 —— 在该区域内 $x^y = e^{y\ln x} \approx 1 + y\ln x$，而 $\ln x$ 在 $x \approx 1$ 附近 $\approx x-1$，故 $x^y \approx x + y$（误差 $< 2^{-40}$）。

#### 1.4.6 `sqrtf` —— 带 EDOM 异常【确证】

```c
float sqrtf_ieee(float x)
{
    const uint32_t ix = bit_cast<uint32_t>(x);

    if ((ix & 0x7F800000) == 0x7F800000) {          // inf / NaN
        if ((ix & 0x7FFFFF) != 0) return NAN;        // NaN
        if (ix < 0) {                                 // −inf
            raise_fp_exception(EDOM, "sqrt", -INFINITY, 0.0f, qNaN);
            return qNaN;
        }
        return x;                                     // +inf
    }
    if (x != 0.0f && x < 0.0f) {                      // 负数
        raise_fp_exception(EDOM, "sqrt", x, 0.0f, qNaN);
        return qNaN;
    }
    return sqrtf(x);                                   // 硬件 sqrt
}
```

**错误码 `0x21 = 33 = EDOM`** —— 遵循 C 标准对负数开方的要求（设置 `errno` 并返回 NaN）。

#### 1.4.7 混淆乘法 —— 牛顿-拉夫逊求逆【确证，数值验证通过】

```c
// 伪随机乘法：b 决定乘数 K，a 是种子
uint32_t obf_mul(uint32_t a, uint32_t b)
{
    const uint32_t m = 2*b + 1;                       // 奇数 ⟹ Z/2^32 可逆
    uint32_t d = (3*m) ^ (3*m);                       // d0 = (3m)²
    d = (2 - d*m) * d;                                // Newton-Raphson 迭代
    d = (2 - d*m) * d;
    d = (2 - d*m) * d;                                // d3 = 1/m（Z/2^32 上精确）
    return (a - 1) * d * d - m;
}
```

**2-adic 赋值序列**（$v_2(d_k m - 1)$）：**5 → 10 → 20 → 32** —— 每次迭代精度翻倍。最小 $v_2(d_0 m - 1) = 5$，三步后 $5 \cdot 2^3 = 40 \ge 32$ ⟹ $d_3 \equiv m^{-1} \pmod{2^{32}}$ **对任意奇数 $m$ 恒成立**。

**四组种子验证**：

| `a` | `b` | `m = 2b+1` | `inv(m)` | `d3` | 相等 |
|---|---|---|---|---|---|
| `0x6bcb9b12` | `0x6ccf83cb` | `0xd99f0797` | `0xd9e3e827` | `0xd9e3e827` | ✓ |
| `0xee8a8e77` | `0x117571c9` | `0x22eae393` | `0x9fc4b29b` | `0x9fc4b29b` | ✓ |
| `0xa5ab2eb2` | `0x59e9cc9c` | `0xb3d39939` | `0xff9d8509` | `0xff9d8509` | ✓ |
| `0x7a29e447` | `0x85d61bc1` | `0x0bac3783` | `0x17460f2b` | `0x17460f2b` | ✓ |

**为什么用 `d3·d2` 而非 `d3²`**【推导】：$d_3$ 是**可靠的逆元**（32 位精确）；$d_2$ 保留 $v_2 \in [10, 28]$ 的**部分精度**，使 $K = d_3 d_2$ 的高 12 位带有**可控的伪随机性**。准确定位是「**NR-伪随机乘法**」—— 既非「除法混淆」也非「有限域乘法」。

**返回值对 `a` 线性**：

$$\text{ret}(a) = a\cdot K - K - m, \qquad K = d_3\cdot d_2$$

---

## 2. 参数系统

参数系统把宿主/UI 的归一化值 $u \in [0,1]$ 映射到参数的物理域 $v$。它是三层结构：**插值器**（曲线映射）→ **曲线数据**（分段求值）→ **量化器**（离散化）。

### 2.1 双域模型

```
   归一化域 U                    物理域 V
   [0, 1]                        [clampMin, clampMax]
      │                                │
      │  map(u) = U2V                  │
      ├───────────────────────────────►│
      │                                │
      │  inverseMap(v) = V2U           │
      │◄───────────────────────────────┤
      │                                │
```

- **`U2V`（正向映射）**：$v = f(u)$
- **`V2U`（逆向映射）**：$u = f^{-1}(v)$，输出**必须**落在 $[0,1]$

类名 `UParam01Interpolator` 中的 `01` 正是这个**值域契约** —— 引擎有专门的诊断函数检查 `inverseMap` 的输出是否在 $[0,1]$ 内，失败时打印 `"ouch V2U ! "`；另有诊断检查 `map` 的输出是否在 `[clampMin, clampMax]` 内，失败时打印 `"ouch U2V ! "`。

### 2.2 插值器家族

六个 RTTI 类，同一接口：

```c
// 抽象基类
class UParam01Interpolator {
public:
    virtual float clampMax() const = 0;   // 槽 0
    virtual float clampMin() const = 0;   // 槽 1
    virtual ~UParam01Interpolator();      // 槽 2（scalar deleting destructor）
    virtual void  selfCheck() = 0;        // 槽 3
    virtual float inverseMap(float v) = 0;// 槽 4 —— V2U
    virtual float map(float u) = 0;       // 槽 5 —— U2V
};
```

| 类 | 大小 | 用途 |
|---|---|---|
| `Param01Interpolator` | 16 B | 基类实现（无浮点参数） |
| `ParamPowInterpolator` | 40 B | 幂律映射 |
| `ParamLogInterpolator` | 32 B | 对数映射 |
| `ParamSignedPowInterpolator` | 56 B | 带符号幂律（内嵌 Pow 实例） |
| `ParamPiecewiseLinearInterpolator` | — | 分段线性 |
| `ParamDiscreteInterpolator` | — | 离散（阶梯） |

#### 2.2.1 双 `CurveData` 布局【确证，纠正旧结论】

早期分析曾认为 `ParamPowInterpolator` 有三个「额外成员」加一个 `CurveData`。**该结论作废**。实际布局是**两个 `CurveData`**：

```c
class ParamPowInterpolator : public UParam01Interpolator {
    // 基类 16 B
    CurveData curve_v2u;    // +0x10 .. +0x60  反向曲线（V2U）
    CurveData curve_u2v;    // +0x60 .. +0xB0  正向曲线（U2V）
};
```

**验证**：`map(u)` 传入 `this + 0x60`，其内部偏移 `+0x48` 落在 `this + 0xA8`（在 `curve_u2v` 内）；`inverseMap(v)` 传入 `this + 0x10`，内部偏移 `+0x48` 落在 `this + 0x58`（在 `curve_v2u` 内）。**两者各自落在自己的 `CurveData` 内** —— 布局自洽。

#### 2.2.2 幂律插值器与牛顿-拉夫逊求逆【确证】

`ParamPowInterpolator` 的正向映射是幂律：

$$v = v_0 \cdot \left(\frac{u}{u_0}\right)^{\gamma} \quad \text{或} \quad v = a \cdot u^{\gamma}$$

逆向映射**没有闭式解**（当 $\gamma$ 不是简单的整数比时），引擎用**牛顿-拉夫逊迭代**求逆，并做**往返校验**：

```c
float ParamPowInterpolator::inverseMap(float v)
{
    // 牛顿-拉夫逊求 u 使得 map(u) == v
    // f(u) = map(u) - v = 0
    // f'(u) = d/du map(u) = a * γ * u^(γ-1)

    float u = initial_guess(v);          // 启发式初值

    for (int iter = 0; iter < MAX_ITER; ++iter) {
        const float f  = map(u) - v;                       // 残差
        const float fp = derivative(u);                    // 导数
        if (fabsf(fp) < 1e-12f) break;                     // 导数退化 ⟹ 退出

        const float du = f / fp;
        u -= du;                                           // 牛顿步

        if (fabsf(du) < 1e-7f) break;                      // 收敛
        u = clamp01(u);                                    // 保持定义域
    }

    // 往返校验：map(inverseMap(v)) 应回到 v
    const float v_back = map(u);
    assert(fabsf(v_back - v) <= tolerance * max(1.0f, fabsf(v)));

    return u;
}
```

**往返校验的意义**【推导】：牛顿迭代在 $\gamma$ 接近 1 或导数退化时可能不收敛。往返校验把数值误差显式化，让 `selfCheck()` 能捕获。配合 §2.1 的 `"ouch V2U ! "` 诊断，构成完整的契约验证体系。

---

### 2.3 曲线数据结构

曲线是参数映射的载体。引擎有**两套实现**：`CurveData`（离线/通用）与 `Curve2`（实时视图）。

#### 2.3.1 `CurveData` 结构【确证】

```c
struct CurveData {
    std::vector<float> A;   // +0x18  横坐标（控制点 x）
    std::vector<float> B;   // +0x30  纵坐标矩阵（dim 列 × n 行）
    int32_t  dim;           // +0x48  列数（B 的宽度）
    uint8_t  logX;          // +0x4C  横轴对数标志
    uint8_t  logY;          // +0x4D  纵轴对数标志
    uint8_t  b4d;           // +0x4E  几何插值标志
    uint8_t  b4c;           // +0x4F  对数域 lerp 标志
};
```

**`B` 是二维数组**：$n$ 个控制点 × `dim` 列。索引公式：

$$\text{idx}(i, j) = \text{dim} \times i + j \qquad (i \in [0, n),\ j \in [0, \text{dim}))$$

一个 `CurveData` 可同时映射 `dim` 个参数（共享同一条横坐标曲线）。

#### 2.3.2 `Curve2` —— 实时视图【确证】

`Curve2` 是 `CurveData` 的**实时视图**（72 字节）。构造函数建立引用关系：

```c
struct Curve2 {            // 0x48 = 72 B
    void*  source;         // +0x00  指向 CurveData
    float* A_ptr;          // +0x08  横坐标数组首址
    float* A_end;          // +0x10
    float* B_ptr;          // +0x18  纵坐标数组首址
    float* B_end;          // +0x20
    int32_t dim;           // +0x28
    int32_t cached_seg;    // +0x2C  ★ 缓存的区间索引
    float   cached_x0;     // +0x30  ★ 缓存的区间端点
    float   cached_x1;     // +0x34
    float   cached_t;      // +0x38  ★ 缓存的插值参数
    uint8_t logX;          // +0x3C
    uint8_t logY;          // +0x3D
    uint8_t b4d;           // +0x3E
    uint8_t b4c;           // +0x3F
    float   result_cache;  // +0x40  ★ 缓存的结果
    int32_t flags;         // +0x44
};
```

**「带缓存的曲线求值」模式**【确证】：`Curve2` 缓存上一次的区间索引与插值参数。连续求值同一区间（参数缓慢变化时极常见）时跳过区间查找与 `logf`/`powf` 调用。这是**实时音频路径的关键优化** —— `logf` 与 `powf` 的开销远高于缓存命中。

#### 2.3.3 三种插值模式【确证】

| `b4c` | `b4d` | 参数 $t$ / $s$ | 结果公式 | 类型 | 典型应用 |
|---|---|---|---|---|---|
| 0 | 0 | $t = \dfrac{x - A_i}{A_{i+1} - A_i}$ | $(1-t)B_i + tB_{i+1}$ | 线性 lerp | 一般参数 |
| ≠0 | 0 | $t = \dfrac{\log(x/A_i)}{\log(A_{i+1}/A_i)}$ | $(1-t)B_i + tB_{i+1}$ | 对数域 lerp | 位置域是对数刻度 |
| — | ≠0 | $s = \dfrac{x - A_i}{A_{i+1} - A_i}$ | $B_i \cdot (B_{i+1}/B_i)^s$ | 几何插值 | **音高 / 频率** |

**四种组合的正交性**【推导】：`logX` 由 `segmentT` 内部处理（横向），`logY` 由调用方根据标志选择 `segmentT` 或 `segmentLogY`（纵向）。两个标志**正交组合**，构成四模式矩阵：

| | `logY = 0` | `logY = 1` |
|---|---|---|
| `logX = 0` | 线性 | 几何 |
| `logX = 1` | 对数域 lerp | 对数域几何 |

#### 2.3.4 `segmentT` —— 段内参数计算【确证】

```c
// 计算段内插值参数 t
float segmentT(const CurveData* c, float t, float x0, float x1)
{
    assert(c->logY == 0);        // 只处理 logX，不处理 logY

    if (c->logX == 0) {
        // ---- 线性路径 ----
        const float dx = x1 - x0;
        if ((double)dx > 1e-30)
            return (t - x0) / dx;
        return 1.0f;             // ★ 退化段 ⟹ 取段末值
    }

    // ---- 对数路径 ----
    const float A = 1e10f, B = 1e-10f;

    // 钳位到 [1e-10, 1e10]
    const float ct = fminf(A, fmaxf(B, t));
    const float c0 = fminf(A, fmaxf(B, x0));
    const float c1 = fminf(A, fmaxf(B, x1));

    const float denom = logf(c1 / c0);
    if ((double)denom > 1e-30) {
        const float numer = logf(ct / c0);
        return numer / denom;
    }
    return 1.0f;                 // ★ 退化段 ⟹ 取段末值
}
```

$$u = \frac{\log\left(\dfrac{\min(A, \max(B, t))}{\min(A, \max(B, x_0))}\right)}{\log\left(\dfrac{\min(A, \max(B, x_1))}{\min(A, \max(B, x_0))}\right)}, \qquad A = 10^{10},\ B = 10^{-10}$$

**钳位区间的选择**【推导】：$[10^{-10}, 10^{10}]$ 覆盖 20 个数量级 —— 音频 DSP 从极小幅度到极大频率的全部量级。上下界关于 1 对称（$\log_{10}$ 坐标下），$\log(x)$ 的值域为 $[-23.03, +23.03]$，避免 `logf` 极端值导致精度损失。

**退化段处理**【确证】：分母 $\le 10^{-30}$ 时返回 `1.0f`（取段末值）。`CurveData` 与 `Curve2` 的退化段语义**相反** —— 一个取段末，一个取段首。这是两套实现独立演化的痕迹。

#### 2.3.5 `segmentLogY` —— 几何插值【确证】

```c
// 几何插值：v0 · (v1/v0)^s
float segmentLogY(const CurveData* c, float s, float v0, float v1)
{
    assert(c->logY != 0);

    // 钳位（与 segmentT 同区间）
    const float A = 1e10f, B = 1e-10f;
    const float c0 = fminf(A, fmaxf(B, v0));
    const float c1 = fminf(A, fmaxf(B, v1));

    if (c0 <= 0.0f || c1 <= 0.0f)
        return c0;                        // 负值 ⟹ 退化为线性起点

    const float ratio = c1 / c0;
    if (!isfinite(ratio) || ratio <= 0.0f)
        return c0;

    return c0 * powf(ratio, s);
}
```

$$y = y_0 \cdot \left(\frac{y_1}{y_0}\right)^{s}$$

**为什么音高用几何插值**【推导】：十二平均律中，频率比是恒定的 —— 相邻半音的频率比总是 $2^{1/12}$。若用线性插值，两个控制点之间的中间值在频率上**不等距**（听感上音高分布不均）。几何插值保持比值恒定，等价于在**对数频率轴上线性插值**，与十二平均律一致。

#### 2.3.6 区间查找与边界语义【确证】

```c
float eval_curve(const CurveData* c, float x, int j, int mode)
{
    const size_t n = c->A.size();

    // ---- 边界：区间外 ----
    if (n == 0) return 0.0f;
    if (x < c->A[0])     return 0.0f;              // mode == 0 ⟹ 左外推为 0
    if (x >= c->A[n-1]) {
        if (mode == 0 && x > c->A[n-1]) return 0.0f;   // 右外推为 0
        if (mode == 3) return c->B[dim*(n-1) + j];     // ★ 返回最后一个值
        // 否则继续到末段插值
    }

    // ---- 区间查找：线性扫描 ----
    size_t i = 0;
    while (i + 1 < n && x >= c->A[i+1]) ++i;
    if (i + 1 >= n) i = n - 2;

    // ---- 插值 ----
    const float t = segmentT(c, x, c->A[i], c->A[i+1]);
    return (1.0f - t) * c->B[dim*i + j] + t * c->B[dim*(i+1) + j];
}
```

**`mode` 的边界语义**：

| mode | 左越界 | 右越界 |
|---|---|---|
| 0 | 返回 `0.0f` | 返回 `0.0f` |
| 3 | 返回 `0.0f` | **返回最后一个值**（钳位） |
| 其他 | 返回 `0.0f` | 末段插值（外推） |

#### 2.3.7 批量求值 `evalAll`【确证】

`CurveData::evalAll`（41 个调用点）一次求出所有 `dim` 列的结果。**`v2` 索引公式独立确证**：

```c
// 批量求值：一次算出 dim 列
void CurveData::evalAll(float x, int mode, float* out)
{
    // 区间查找（与单点版相同）
    const size_t i = find_segment(x);

    // 对每一列 j：seg·mode + col
    for (int j = 0; j < dim; ++j)
        out[j] = interpolate(i, j, x, mode);
}

// 批量版本用 seg·mode + col 作为缓存索引：
//   v2_index = seg * mode + col
```

`logY` 变体（761 字节）是同一逻辑的分支版本，含三个断言。三条断言分别检查 `dim != -1`、`mode != 4`、`j < dim`。

---

### 2.4 量化器

参数值最终要离散化。三个量化函数构成完整管线。

#### 2.4.1 `wrapClamp` —— 环绕钳位【确证】

```c
// 环绕（wrap）或钳位（clamp）到 [clampMin, clampMax]
double UParamInterpolator::wrapClamp(double v)
{
    if (this->wrap_flag) {
        const float hi = clampMax();
        const float lo = clampMin();
        // 周期按 float 精度取值（与参数存储一致），累加用 double 减少误差
        const double range = (double)(hi - lo);

        // 向下环绕：v > hi ⟹ v -= range，最多 10 次
        for (int n = 0; (double)clampMax() < v && n < 10; ++n)
            v -= range;

        // 向上环绕：v < lo ⟹ v += range，最多 10 次
        for (int m = 0; (double)clampMin() > v && m < 10; ++m)
            v += range;
    }

    // 最终钳位（两种模式都执行）
    const double hi = clampMax();
    const double lo = clampMin();
    return std::min(hi, std::max(lo, v));
}
```

**设计要点**：

| 观察 | 含义 |
|---|---|
| 两个循环各上限 10 次 | **防御性设计** ⟹ 防止 `range ≈ 0` 时死循环；耗尽后由最终钳位兜底 |
| 环绕后仍做钳位 | 保证输出恒在 `[clampMin, clampMax]` 内 |
| `range` 用 float 计算，累加用 double | 周期按参数存储精度取值（与存储一致），累加减少误差累积 |
| 循环内每次重新调用虚函数 | 虚调用未被内联 ⟹ 上限 10 次的一种解释：限制最坏情况的虚调用次数 |

**典型应用**：相位参数（环绕有意义）、离散档位（环绕等价于模运算）。

#### 2.4.2 `ditherQuantize` —— 抖动量化【确证】

```c
// 抖动量化：加随机抖动后取整，消除量化台阶的失真
float ditherQuantize(float v, float step, uint32_t* rng_state)
{
    // 冷路径：确定性折叠（无抖动）⟹ 用于离线/重现性场景
    if (*rng_state == 0) {
        // 标签 "ncyb" 标记此路径
        return foldIntoRange(round_half_down(v / step), step);
    }

    // 热路径：加三角分布抖动
    const float dither = triangular_noise(rng_state) - 0.5f;   // [-0.5, 0.5)
    return roundf(v / step + dither) * step;
}
```

**抖动的作用**【推导】：量化台阶在音频中产生谐波失真。加入均匀分布的抖动把量化误差从**相干谐波**转化为**白噪声**，听感上更可接受（代价是本底噪声略升）。三角分布（TPDF）抖动是量化理论的标准做法 —— 它使量化误差的统计特性与信号无关。

**`"ncyb"` 标签**【确证】：冷路径带有一个字符串标签，用于区分确定性折叠与抖动路径。**语义未还原** —— 可能是「no cyber」/「no dither」之类的缩写，或内部代号。

#### 2.4.3 `foldIntoRange` —— 确定性折叠【确证】

```c
// 把量化值折叠回合法范围（确定性，无抖动）
float foldIntoRange(float q, float step)
{
    const float lo = clampMin();
    const float hi = clampMax();
    const float range = hi - lo;

    if (range <= 0.0f) return lo;

    // 折叠：周期环绕
    float f = q - lo;
    f = fmodf(f, range);
    if (f < 0.0f) f += range;
    return lo + f;
}
```

#### 2.4.4 量化公式的数学自洽【确证】

线性量化的核心公式：

$$q = \left\lfloor \frac{v}{s} + 0.5 \right\rfloor - 0.5$$

**为什么减 0.5？**【推导】这是**半步偏移量化**（half-step offset）：

- 档位中心在 $(k + 0.5)s$ 而非 $ks$
- 量化误差均匀分布在 $[-s/2, +s/2]$（零均值），而非 $[-s, 0]$（有偏）
- **零均值误差**意味着量化不引入直流偏移 —— 对音频至关重要

**与布尔阈值的自洽**【确证】：同一系统中的布尔参数用阈值 `0.5f` 判真。若线性量化用 $\lfloor v/s + 0.5\rfloor$（不减 0.5），则 $v = 0.5s$ 恰好落在档位边界，判真/判假不确定。减去 0.5 后，档位中心落在 $(k+0.5)s$，布尔阈值 `0.5f` 落在档位中心 ⟹ **判定稳定**。两个约定相互自洽。

---

### 2.5 参数标识与求值链

参数系统的核心是一个**六层嵌套路径标识**（12 字节）与一个**逐层求值器**。

#### 2.5.1 标识结构【确证】

```c
struct ParamId {              // 12 B = 6 × uint16
    uint16_t id[6];
};
```

**六个 word 的分工**：

| word | 语义 |
|---|---|
| `id[0]` | **参数族标识**（7..23 为主参数；73/74 为三态比较器；150 为复合引用；166 为通配占位符） |
| `id[1]` | **字段索引**（1..322，指向引擎状态对象的字段） |
| `id[2..5]` | **路径后续层**（子对象 / 组 / 前驱） |

**★ 三段 `id[1]` 区间**（稳定 ID 兼容性）：

| 区间 | 数量 | 语义 |
|---|---|---|
| `1 .. 149` | 70 | **核心参数**（早期设计） |
| `253 .. 278` | 15 | **扩展参数**（后续版本新增） |
| `302 .. 320` | 6 | **最新参数** |

**设计意图**【推导】：`id` 是**稳定 ID**，跨版本不变 ⟹ 预设文件兼容性。新参数用高位编号 ⟹ 不破坏旧预设 ⟹ 「只增不改」的 ID 分配策略。内存布局（描述数组索引）与逻辑 ID（`id[1]`）**解耦** ⟹ 内存布局可重排而不破坏文件格式。

#### 2.5.2 逐层求值器【确证】

求值器是一个**带游标的迭代遍历**，每次调用消费一个 word：

```c
// 逐层求值：in = 当前描述符，id = 完整路径，step = 游标
Desc16 eval_step(const ParamId* id, Desc16 in, int* step, Desc16* out)
{
    // ── 终止检查 ──
    if (*step >= 6)      return *out = in;      // 游标耗尽 ⟹ 恒等返回
    const uint16_t w = id->id[*step];
    if (w == 0)          return *out = in;      // ID 终止标记 ⟹ 恒等返回

    // ── 游标前进（默认消费一个 word）──
    const int cur = *step;
    *step = cur + 1;

    // ── 按 in.mode 分派 ──
    switch (in.mode) {
    case 0:  return eval_object_field(w, in, out);      // 322 case 跳转表
    case 4:  return eval_container(w, id, step, in, out); // ipdata 容器
    case 6:  return eval_vector_f(w, in, out);
    case 7:  return eval_vector_i(w, in, out);
    case 12: return eval_adata_array(w, id, step, in, out);
    default: return *out = in;
    }
}
```

**★ 恒等返回的语义**【确证】：终止时 `*out = in`（16 字节原样拷贝）—— 保证 `out` 始终被初始化。调用方检查 `out->mode` 判断结果。

**输出类型码（`mode`）分布**【确证，322 个 case 全覆盖】：

| mode | 数量 | 类型 | 语义 |
|---|---|---|---|
| **1** | **108** | `float*` | 浮点参数值 |
| **4** | **50** | `ipdata_pole_adata*` | 极点/自适应数据容器 |
| **2** | **24** | `int32*` | 整型参数值 |
| **3** | **6** | `uint8*` | 布尔/字节参数 |
| **6** | **4** | `vector<float>*` | 浮点数组 |
| **7** | **2** | `vector<int32>*` | 整型数组 |
| **5** | **1** | `vector<88B>*` | 描述数组 |
| **8** | **1** | `vector<88B>*` | 描述数组（转 mode 9） |
| **12** | **13** | 40 B 元素数组 | 复合引用 |
| **13** | **108** | **错误态** | `out->ptr = NULL` |

**★ 浮点占 33.5%（108/322）**【推导】：音频参数的物理本质是连续量。布尔/整型参数只占 10%。这解释了为何只有 `mode == 1`（浮点）做 dirty-check —— 收益与占比成正比。

**★ `mode = 13` 是错误态**【确证】：`out->ptr = NULL` + `out->mode = 13`。两个错误出口 —— 一个带错误报告（非法 `id`），一个静默（未找到）。调用方检查 `mode == 13` 判断失败。

**★ `mode` 是运行时类型标签**【确证】：同一 4 B 元素大小的两个容器（`vector<float>` 与 `vector<int32>`）用不同 `mode` 标签区分 ⟹ `mode` 携带**类型信息**而非仅「容器种类」。C++ 的 `std::vector<float>` 与 `std::vector<int32>` 内存布局完全相同，编译器无法静态区分 ⟹ 必须由 `mode` 携带类型信息。

**设计权衡**【推导】：

- **优势**：统一的遍历逻辑 ⟹ 不需为每种类型生成专用代码
- **代价**：运行时类型标签必须正确 ⟹ 错误则内存误解释 ⟹ 所以有断言兜底

#### 2.5.3 描述符结构（16 B）【确证】

```c
struct Desc16 {
    void*   ptr;        // +0x00  目标地址（叶子）或下一级对象基址（非叶子）
    int32_t mode;       // +0x08  类型码（1..13）
    int32_t reserved;   // +0x0C  未用
};
```

**★ 「描述符即地址」的双重语义**【推导】：`ptr` 在 `mode == 0` 时是「下一级对象基址」，在 `mode != 0` 时是「最终字段地址」。这个设计让求值循环**无需分支判断「是否到达叶子」** —— 类型码本身就编码了状态。**把控制流编码进数据结构**，是零分支开销的遍历设计。

#### 2.5.4 三态逻辑比较器【确证，纠正旧结论】

参数系统支持「**参数控制参数**」—— 某些参数的值由另两个参数的三态比较决定。

```c
// id[0] == 71 / 72 ⟹ 三态输入 A / B
// id[0] == 73 ⟹ A 档位严格高于 B
// id[0] == 74 ⟹ A 与 B 都处于最高档

bool tri_state_compare(Obj* obj, int mode, bool arg3, bool* out)
{
    // ── 1) 取两个三态输入 ──
    float fA, fB;
    eval_float(obj, &ParamId{{72,0,0,0,0,0}}, &fA);
    eval_float(obj, &ParamId{{71,0,0,0,0,0}}, &fB);

    // ── 2) 三态量化（阈值 ±0.5）──
    #define QUANT(x) ((x) < -0.5f ? -1.0f : ((x) > 0.5f ? 1.0f : 0.0f))
    const float qA = QUANT(fA);
    const float qB = QUANT(fB);

    // ── 3) 三态逻辑运算 ──
    const bool greater   = qA > qB;                     // A 档位严格高于 B
    const bool both_high = (qA == 1.0f) && (qB == 1.0f); // A 与 B 都处于最高档

    // ── 4) 输出选择 ──
    *out = (mode != 0) ? greater : both_high;
    return true;
}
```

**三态量化规则**：

| 条件 | 结果 |
|---|---|
| $x < -0.5$ | $-1.0$ |
| $-0.5 \le x \le 0.5$ | $0.0$ |
| $x > 0.5$ | $+1.0$ |

**真值表**（$A = $ `qA`，$B = $ `qB`）：

| A | B | `A > B` | `A==+1 && B==+1` |
|---|---|---|---|
| −1 | −1 | 0 | 0 |
| −1 | 0 | 0 | 0 |
| −1 | +1 | 0 | 0 |
| 0 | −1 | 1 | 0 |
| 0 | 0 | 0 | 0 |
| 0 | +1 | 0 | 0 |
| +1 | −1 | 1 | 0 |
| +1 | 0 | 1 | 0 |
| **+1** | **+1** | 0 | **1** |

**设计意图**【推导】：UI 上是「三档开关」（关 / 中 / 开），容差 $\pm 0.5$ 吸收浮点误差。两个比较器支持「**条件分支选择**」（A 高于 B）与「**双开关同时开启检测**」（都处于最高档）。

**★ 纠正旧结论**：早期分析把 `id[0] == 73/74` 记为「裸布尔默认值」（常量 `true`/`false`）。**该结论作废** —— 它们是**三态比较器**，值由 `id[0] == 71/72` 的输入决定。

#### 2.5.5 上下文与锁机制【确证】

求值前需要构造一个 16 字节的上下文：

```c
struct Ctx {
    void*   obj;        // +0x00  根对象
    void*   arg2;       // +0x08  附加上下文（16 B）
    int32_t mode;       // +0x18  模式位
    int32_t flag;       // +0x1C
};
```

**模式掩码校验**【确证】：不同参数族需要不同的上下文能力：

| 掩码 | 检查位 | 参数族 |
|---|---|---|
| **4** | bit 2 | `id[0] ∈ [7, 23]` 中除 18/19 外的 15 个 |
| **5** | bit 0 + bit 2 | `id[0] ∈ {18, 19}`（更严格） |

**推断**【推导】：bit 2 = 「需要遍历」标志（所有主参数共有）；bit 0 = 「额外的上下文依赖」标志（只有 `id[0] ∈ {18, 19}` 需要）。`id[0] ∈ {18, 19}` 是「上下文相关」参数 —— 如「当前音色的某个属性」。

**越界的保守策略**【推导】：超出 17 项跳转表的 `id[0]`（如 71/72）归入掩码 5 路径 ⟹ 获取更多资源（两把锁）⟹ 避免「资源不足导致的静默失败」。

**★ 编译器代码布局技巧**【确证】：三个 getter 都采用「group 1 入口前置」布局 —— group 1 的专属指令（`mov edi, 5`，5 字节）放在 group 0 入口**之前**，group 1 跳到 `-5` 字节处执行该指令后 **fallthrough** 到 group 0 的代码。**省去一次 `jmp`** ⟹ 减少分支预测压力。

**两张跳转表的成因**【推导】：同一个 `mask` 在两处使用 —— 第一次作为 `ctx` 构造参数（`r8d`），第二次作为掩码校验操作数（`edi`/`esi`）。中间隔了两个 `call`，编译器未做公共子表达式消除（寄存器不同）。`edi`/`esi` 是 **callee-saved**（Windows x64 ABI），编译器依赖 ABI 保证其跨调用保持不变。

---

### 2.6 参数描述与参数对象

参数系统有**两层数据结构**：静态描述（88 B，POD）与动态对象（48 B，多态）。

#### 2.6.1 88 B 参数描述【确证，纠正旧结论】

```c
struct ParamDesc {              // 0x58 = 88 B
    // ── 核心字段（前 40 B，由构造器填充）──
    int32_t type_id;            // +0x00  参数类别
    /* pad 4 B */
    void*   name;               // +0x08  名称描述符 / 参数对象（同一指针）
    void*   param_obj;          // +0x10  同上（第二份引用）
    uint64_t field_18;          // +0x18  子类型枚举（低 4 B 被写，默认 2）
    float   default_value;      // +0x1C  默认值（物理单位）
    uint8_t flag;               // +0x20  标度模式
    /* pad 7 B */
    // ── 扩展字段（后 48 B，由树构建器填充）──
    float*  vec_a_begin;        // +0x28  vector<float> begin
    float*  vec_a_end;          // +0x30  vector<float> end
    float*  vec_a_cap;          // +0x38  vector<float> cap
    void*   vec_b_begin;        // +0x40  vector<32B> begin
    void*   vec_b_end;          // +0x48  vector<32B> end
    void*   vec_b_cap;          // +0x50  vector<32B> cap
};
```

**★ 纠正旧结论**：早期分析记「参数描述结构体 = 40 B」。**该结论作废** —— 实际是 **88 B**，构造器只初始化前 40 B，后 48 B 由树构建阶段填充。

**`flag` 的三值语义**【确证】：

| 字符 | 编码 | `+0x20` 值 | 语义 | 数量 |
|---|---|---|---|---|
| `'+'` | `0x2B` | **0** | **dB 加法映射** | 8 |
| `'*'` | `0x2A` | **1** | **比率乘法映射** | 1 |
| `'?'` | `0x3F` | `(type_id == 0)` | **绝对值 / 默认** | 155 |
| `0` | `0x00` | — | **断言失败** | 0 |

**为什么 `flag` 是三值而非二值**【推导】：音频参数有两种映射 —— **dB 加法**（$v = 10^{x/20}$，滑块线性、值对数）与**比率乘法**（$v = x \cdot \text{base}$，线性）。绝对值（`'?'`）是默认映射。`flag = (type_id == 0)` 作为绝对值的默认值 ⟹ 未分类参数走绝对值。

**`+0x18` 的五值枚举**【确证】：

| 值 | 数量 | 说明 |
|---|---|---|
| **0** | 26 | 显式覆写 |
| **1** | 21 | 显式覆写 |
| **2** | **109** | **默认值**（66.5% 保持默认） |
| **3** | 6 | 显式覆写 |
| **4** | 2 | 显式覆写 |

**与 `type_id` 的关联**：`0x12` → 2 / `0xC`, `0xD` → 3 / `0xA` → 1 / `0xE` → 0。**两个独立维度** —— `type_id` = 类别 / `+0x18` = 值类型 / `flag` = 标度模式。

**为什么默认值是 2**【推导】：109 个描述（66.5%）保持默认 ⟹ 「未指定子类型」。只需 60 处覆写 ⟹ 减少初始化代码。与 `type_id = 0`（未分类）的语义一致。

#### 2.6.2 48 B 参数对象【确证】

```c
class ParamObj {                // 0x30 = 48 B
    virtual float max() const;              // vtable[0] ⟹ 读 +0x2C
    virtual float min() const;              // vtable[1] ⟹ 读 +0x28
    virtual ~ParamObj();                    // vtable[2] ⟹ 析构 vector + delete(48)
    virtual void  selfCheck() const;        // vtable[3] ⟹ 往返校验
    virtual float encode(float v) const;    // vtable[4] ⟹ 值 → 归一化
    virtual float decode(float x) const;    // vtable[5] ⟹ 归一化 → 值

    uint8_t  flag;                          // +0x08
    /* pad */
    std::vector<float> candidates;          // +0x10 .. +0x20  候选值列表
    float    min_val;                       // +0x28
    float    max_val;                       // +0x2C
};
```

**为什么 min/max 用 6 字节极简访问器**【推导】：min/max 是热路径（GUI 每帧读取）⟹ 6 B 无栈帧访问器 ⟹ 零开销。虚调用开销 = 间接跳转 + 2 条指令。

**为什么 min/max 用 vtable 而非直接存**【推导】：min/max 的计算方式因参数类型而异 —— 线性参数是常量；对数参数（频率）需 `exp`/`log` 变换；枚举参数是离散集合；乐器特定参数随乐器变化。vtable 让每个参数对象自定义计算 ⟹ 多态。88 B 描述保持 POD（无 vtable）⟹ 可直接 `memset` 清零、可序列化。**「描述（POD）+ 对象（多态）」分离** ⟹ 静态数据与动态行为解耦。

#### 2.6.3 编码/解码对 —— 精确互逆【确证】

**编码（值 → 归一化）**：

```c
float ParamObj::encode(float v) const
{
    const float* c = candidates.data();
    const int n = (int)candidates.size();

    // ── 最近邻搜索（无分支 cmov 链）──
    int best = 0;
    if (n > 1) {
        float best_d = fabsf(c[0] - v);
        for (int i = 1; i < n; ++i) {
            const float d = fabsf(c[i] - v);
            const bool keep = (best_d <= d);       // cmovbe
            best   = keep ? best   : i;
            best_d = keep ? best_d : d;
        }
    }

    // ── 归一化 ──
    if (n <= 1) return 0.0f;
    return (float)best / (float)(n - 1);            // ∈ [0, 1]
}
```

**解码（归一化 → 值）**：

```c
float ParamObj::decode(float x) const
{
    const float* c = candidates.data();
    const int n = (int)candidates.size();

    // ── clamp 到 [0, 1] ──
    float xc = (x < 0.0f) ? 0.0f : fminf(1.0f, x);

    // ── 量化到索引（四舍五入）──
    const int idx = (int)floor((double)(n - 1) * xc + 0.5);

    // ── 边界断言 ──
    if (idx < 0 || idx >= n) assert_fail();
    return c[idx];
}
```

**★ 精确互逆性证明**：

$$\text{encode}(v) = \frac{\text{best}}{n-1}, \quad \text{decode}(x) = c\!\left[\left\lfloor (n-1)x + 0.5 \right\rfloor\right]$$

$$\text{decode}(\text{encode}(v)) = c\!\left[\left\lfloor \text{best} + 0.5 \right\rfloor\right] = c[\text{best}]$$

**⟹ 当 $v$ 是候选值时，`decode(encode(v)) == v`** ✓

**★ 纠正旧结论**：早期分析推断「$(n-1)\times\text{clamp}$ 并非 `encode` 的逆」。**该推断错误** —— 实际精确互逆。

**两条路径分离的设计意图**【推导】：

| 路径 | 算法 | 用途 |
|---|---|---|
| **内部写入**（`encode`） | **最近邻** `argmin\|c[i] - v\|` | **精确匹配** ⟹ 保证写入值落在候选集内 |
| **GUI 滑块**（`decode`） | **线性量化** `(n-1)×clamp` | **连续映射** ⟹ 滑块位置 → 离散档位 |

**为什么用最近邻而非线性量化做编码**【推导】：候选值可能**非均匀分布** ⟹ 线性量化会选中错误候选。最近邻保证值域闭合。两条路径分离 ⟹ GUI 的连续性与内部值的离散性解耦。

#### 2.6.4 往返校验【确证】

```c
void ParamObj::selfCheck() const
{
    const float* c = candidates.data();
    const int n = (int)candidates.size();
    for (int i = 0; i < n; ++i) {
        const float back = decode(encode(c[i]));
        assert(back == c[i]);                   // ★ 往返一致性
    }
}
```

**设计意图**【推导】：**运行时健康检查** —— 若映射不幂等，说明配置病态（如 clamp 边界与映射区间冲突）。遍历整个候选集验证 ⟹ 一次初始化时验证所有候选值。

#### 2.6.5 参数表对象与三阶段初始化【确证】

```c
class ParamTable {              // 0x3AC8 = 15,048 B
    // +0x0000 .. +0x006F   头部（112 B）= 「第 −1 个描述」
    // +0x0070 .. +0x39D8   164 个 ParamDesc（164 × 88 = 14,432 B）
    // +0x39E0 .. +0x3AC7   尾部（488 B）
    int32_t refcount;           // +0x3A88  引用计数
};

// 带锁的惰性单例
ParamTable* get_param_table(void)
{
    lock_guard g(acquire_context());
    static ParamTable* singleton = NULL;

    if (!singleton) {
        singleton = (ParamTable*)malloc(0x3AC8);
        memset(singleton, 0, 0x3AC8);
        init_empty_vectors(singleton);          // 设置空 vector 哨兵
        singleton->refcount = 0;

        // ── 三阶段初始化 ──
        register_names(singleton);              // ① 271 + 53 次名称注册
        build_descriptors(singleton);            // ② 164 处描述构造
        build_tree(singleton);                  // ③ 85 处树节点注册
    }
    singleton->refcount++;
    return singleton;
}
```

**槽位索引体系**【确证】：

| 索引范围 | 数量 | 用途 |
|---|---|---|
| **0 .. 163** | **164** | 参数描述（88 B/个） |
| **164 .. 166** | 3 | 保留（`166` = 「空标识」哨兵） |
| **167 .. 251** | **85** | 树节点 |
| **合计** | **252** | |

**空 vector 哨兵**【确证，纠正旧结论】：头部用 `begin = 0 / end = 2 / cap = 1` 表示空 vector ——

$$\text{count} = (\text{end} - \text{begin}) \gg 2 = (2 - 0) \gg 2 = 0 \ \checkmark$$

**★ 纠正旧结论**：早期分析把 `end = 2` 记为「计数或版本标志」。**该结论作废** —— 它是**空 vector 哨兵**，使整数除法 `(end - begin) / 4 == 0`。描述的 vector 字段则全部清零（`begin = end = cap = 0`），同样满足 `(0-0)>>2 = 0`。

**两种空 vector 表示**【推导】：全零 ⟹ 「已初始化为空」；哨兵 ⟹ 「未初始化标记」。头部用哨兵（未初始化），描述用全零（`memset` 后）。**为什么 `end = 2` 而非 `end = 1`**：两者都满足 `>>2 == 0`，`2` 可能是「版本号」或「最小非零容量」，或 MSVC 调试模式的越界检测哨兵。

**头部 = 「第 −1 个描述」**【确证】：头部 112 B 与描述 88 B 字段模式完全相同（都含两个 vector），外加 24 B 尾部扩展。`FUN_1405d5c40` 用同一套偏移逻辑初始化两者 ⟹ 统一代码路径。27 个 `id` 值返回 `&table[0x18]` ⟹ 头部的 `+0x18` 字段。

**★ 为什么先 `memset` 再设置哨兵**【推导】：「批量清零 + 稀疏设置哨兵」—— `memset(0, 0x3AC8)` 快速清零 15,048 B，哨兵只需 991 条写入 ⟹ 避免逐字段判断。**初始化效率优化**。

#### 2.6.6 树节点与序号链【确证】

```c
// 85 次调用，槽位 167..251
void add_tree_node(ParamTable* t, int slot, int group, int seq, int prev)
{
    // slot  ⟹ 槽位索引 167..251
    // group ⟹ 顶层组 ID（10..14）
    // seq   ⟹ 子序号（0, 10..25）
    // prev  ⟹ 前驱序号（-1 = 链头）
}
```

**五个顶层组**【确证】：

| 组 ID | 节点数 | 槽位索引 | 推断对应 |
|---|---|---|---|
| **10** | **25** | 227..251 | **效果链**（EQ 25 项 / 压缩器 / NFX / 混响…） |
| **11** | 7 | 187..193 | 麦克风阵列 |
| **12** | **4** | 194..197 | **Morphing**（`MorpW` / `LayrW` / `Morph` / `Smooth` ⟹ **4 项完全匹配**） |
| **13** | 2 | 198..199 | 节拍器 / 采样率 |
| **14** | 6 | 221..226 | 力度系统 |
| 未解析 | 41 | 167..186, 200..220 | 乐器物理参数 |

**★ 组 12 的 4 个节点与 Morphing 的 4 个参数完全匹配**（`Ingredient Weight` / `Layer Weight` / `Morphing` / `Smooth Morphing`）⟹ 强证据。

**序号链而非指针**【推导】：`prev` 是前驱的 `seq` 值（`seq = prev + 1`）⟹ 紧凑（4 B vs 8 B 指针）、可序列化（`.ptq` 文件）、可校验（序号连续性）。缺点是插入/删除需重编号 —— 但**参数表是静态的**，无需动态修改。**静态数据结构的典型优化**。

**组 10 的链式结构**【确证】：9 个「组头」节点（无 `seq`）+ 16 个「链式」节点（`seq = 前驱 + 1`）⟹ 组 10 有 9 个子组，每组一条单向链。

#### 2.6.7 参数注册表（160 B 描述符）【确证】

另一套独立的注册表，描述符 160 B：

```c
struct ParamRegistryEntry {     // 0xA0 = 160 B
    uint32_t flag;              // +0x00  置 0
    std::string abbrev;         // +0x08  内部 ID / 缩写（稳定，不 i18n）
    std::string display;        // +0x28  显示名（可 i18n）
    std::string group_abbrev;   // +0x48  参数组缩写 / 乐器族别名表
    std::string group_display;  // +0x68  参数组显示名
    uint32_t kind;              // +0x98  参数类型枚举（12 个取值）
    uint32_t is_multi;          // +0x9C  二值维度标志
};
```

**★ 长名与缩写分离**【推导】：

| 字段 | 用途 | 是否 i18n |
|---|---|---|
| **长名**（`display`） | GUI 显示 | **是** ⟹ 可替换 |
| **缩写**（`abbrev`） | 内部 ID / 自动化 ID / `.ptq` 字段 / 脚本命令 | **否** ⟹ 必须稳定 |

**⟹ 「显示层」与「标识层」分离** ⟹ 标准的可本地化设计。这解释了为何 `.ptq` 字段名表用缩写。

**`kind` 的 12 个取值**【确证】：

| kind | 数量 | 语义 | 代表 |
|---|---|---|---|
| 1 | 197 | 主连续标量（0..1 归一化） | `Volum` / `HardMin` / `PBend` |
| 2 | 9 | 布尔开关 | `CondS` / `Solo` / `RevPolL` |
| 3 | 31 | 离散枚举 | `ClavAB` / `LidSw` / `ActionOn` |
| **4** | **48** | **Fine 精调**（父 kind=1） | `VolumF` / `HarMinF` / `UnisF` |
| 5 | 1 | Fine 精调（父 kind=6） | `ProfF`（父 `Prof`） |
| 6 | 7 | 曲线 / 多维数组 | `Prof` / `RegisL` / `MorpW` / `LayrW` |
| 7 | 2 | 寄存器离散多选 | `Regis` / `RegisB` |
| 8 | 1 | 麦克风选择 | `Mic` |
| 10 / 11 | 各 1 | 总线 | `Bus` |
| 12 | 14 | 效果器复合类型 | `Eff` / `Trem` … `Equ5` |
| 13 | 1 | INVALID 哨兵 | `INVALID` |

**Fine 参数的类型跟随父参数**【确证】：父 kind=1 ⟹ Fine kind=4；父 kind=6 ⟹ Fine kind=5。48 个 kind=4 槽位全部带 `F` 后缀且「父缩写」列指向 kind=1 槽位。

**`is_multi` 是二值维度标志**【确证】：

| 值 | 数量 | 语义 |
|---|---|---|
| 0 | 287 | 单值标量参数 |
| 1 | 33 | 多维 / 复合数组参数 |

**交叉统计**：`kind >= 6` 的参数全部 `is_multi = 1`，唯一例外是 `Head`（kind=6, id=0）。`kind <= 5` 的参数全部 `is_multi = 0`。

#### 2.6.8 槽位编号范围【确证，纠正旧结论】

**预分配 326 个槽位**（索引 0..325）：

- **slot 0** = **保留表头**（承载 14 个内部参数的字符串与标志）
- **slot 1..13** = 内部参数（采样率 / 复音数 / 踏板…）
- **slot 14..324** = **311 个用户参数**
- **slot 325** = **`INVALID` 哨兵**

**★ 纠正旧结论**：早期分析把 `INVALID` 记在 slot 0。**该结论作废** —— slot 0 是保留表头，slot 325 是 `INVALID` 哨兵。

**14 个内部参数**【确证】：

| # | 缩写 | 显示名 | kind | 备注 |
|---|---|---|---|---|
| 1 | `SRate` | Sample Rate | — | 直接写入表头，不占独立描述 |
| 2 | `ISRate` | Internal Sample Rate | — | 同上 |
| 3 | — | **Max Polyphony** | **2**（布尔） | **不携带复音数数值** ⟹ 只控制是否启用限制 |
| 4 | `PolyC` | Polyphony Cpu | 1 | |
| 5 | `MCRen` | Multicore Rendering | **3**（枚举） | 多核渲染有多个模式 |
| 6 | `Pdl` | Pedal | **6 + multi** | 踏板行程映射是一条曲线 |
| 7 | `SustP` | Sustain Pedal | 1 | |
| 8 | `SoftP` | Soft Pedal | 1 | |
| 9 | `SostP` | Sostenuto Pedal | 1 | |
| 10 | `SSosP` | Super Sostenuto | 1 | |
| 11 | `HarmP` | Harmonic Pedal | 1 | |
| 12 | `Rattle` | Rattle Pedal | 1 | |
| 13 | `BuffStp` | Buff Stop Pedal | 1 | |
| 14 | `LutStp` | Lute Stop Pedal | 1 | 与 `BuffStp` 共用注册点 ⟹ 同一参数的两种乐器变体 |

**★ 四个值得注意的语义**：

1. **`Max Polyphony` 是布尔开关**（kind=2），不携带复音数数值 —— 复音数上限由引擎侧另行管理
2. **`Multicore Rendering` 是离散枚举**（kind=3）—— 多核渲染有多个模式选项
3. **`Pedal` 是曲线 + 多维**（kind=6 + multi=1）—— 踏板行程映射是一条曲线，与 `Prof` / `MorpW` / `LayrW` 同类
4. **`BuffStp` 与 `LutStp` 共用注册点** —— 同一内部参数的两种乐器变体，差异通过乐器族别名映射表达

#### 2.6.9 乐器族别名【确证（机制）/ 推测（覆盖语义）】

同一槽位在不同乐器族下有不同显示名：

```c
ParamRegistryEntry* d = slot_ptr(registry, 0x2B);          // Hammer Hardness Piano
register_rename(d, "vibra;xylo;celeste",            "Mallet Hardness Piano");
register_rename(d, "harp;guitar;harpsichord;sawtooth", "Plucking Brightness Piano");
```

**机制**：按分号拆分族名字符串，为每个族登记一条别名。

| 槽位 | 钢琴族 | `vibra;xylo;celeste` | `harp;guitar;harpsichord;sawtooth` |
|---|---|---|---|
| `HardMin` | Hammer Hardness Piano | **Mallet Hardness Piano** | **Plucking Brightness Piano** |
| `HardMed` | Hammer Hardness Mezzo | **Mallet Hardness Mezzo** | **Plucking Brightness Mezzo** |
| `HardMax` | Hammer Hardness Forte | **Mallet Hardness Forte** | **Plucking Brightness Forte** |
| `HardBst` | Hammer Hardness | **Mallet Hardness** | **Plucking Brightness** |
| `Hammer` | Hammer Noise | **Mallet Noise** | **Plucking Noise** |
| `StrikeP` | Strike Point | — | **Plucking Point** |
| `HamT` | Hammer Tone | **Mallet Tone** | **Plucking Noise Tone** |

**设计意图**【推导】：物理机制不同 —— 击弦（钢琴）vs 敲击（颤音琴/木琴/钢片琴）vs 拨弦（竖琴/吉他/羽管键琴）。用户看到的名称反映**当前乐器的工作原理**。

**★ 字段冲突**【推测】：`group_abbrev` 同时被两个写入者使用 —— 注册器 B 写**参数组缩写**，别名登记写**族别名表**。别名登记发生在基础注册**之后** ⟹ 带族别名的参数其组名会被别名表覆盖。这意味着该字段在语义上是「变体/别名」槽位，而非固定字段。

**已确认的乐器族**：`vibra;xylo;celeste`、`harp;guitar;harpsichord;sawtooth`（含 **sawtooth** 合成波形族）。

---

### 2.7 曲线插值器家族

参数到物理系数的映射由一套**十一成员的插值器类**完成。

#### 2.7.1 类结构（80 B 实例）【确证】

```c
struct CurveData {              // 0x50 = 80 B
    int32_t* idx_begin;         // +0x00  索引表 begin（元素值 1..nx）
    int32_t* idx_end;           // +0x08  索引表 end
    float*   x_begin;           // +0x18  X 断点表 begin
    float*   x_end;             // +0x20  X 断点表 end
    float*   y_begin;           // +0x30  Y 值表 begin（二维 [nx][ncol]）
    float*   y_end;             // +0x38  Y 值表 end
    int32_t  ncol;              // +0x48  列数（-1 = 无效）
    uint8_t  log_x;             // +0x4C  X 轴对数标志
    uint8_t  log_y;             // +0x4D  Y 轴对数标志
    /* pad 2 B */
};
```

**Y 表寻址**：$Y[i][j] = y\_begin[i \cdot ncol + j]$，$j$ 是列索引。一个 `CurveData` 可同时映射 `ncol` 个参数（共享同一条横坐标曲线）。

#### 2.7.2 十一个成员函数【确证】

| 函数 | 输入 | 输出 | 插值核 |
|---|---|---|---|
| `interp_scalar_1col` | `(t, x, mode)` | `float` | 转发 `interp_scalar`（断言 `ncol == 1`） |
| `interp_scalar` | `(t, row, x, mode)` | `float` | 线性 + 权重函数 |
| `interp_scalar_power` | `(t, row, x, mode)` | `float` | 幂律 |
| `interp_vector` | `(t, x, vec*, mode)` | `vector<float>` | 线性 + 权重函数 |
| `interp_vector_power` | `(t, x, vec*, mode)` | `vector<float>` | 幂律 |
| `composite_interp` | `(ts, x, y)` | `float` | 二级：选表 + 取值 |
| `weight` | `(t, x, x0, x1)` | `float` | 归一化权重 |
| `power_interp` | `(t, x, x0, x1, v0, v1)` | `float` | 幂律核 |
| `simplify` | `(t)` | 原地 | 折线简化（阈值 1e-6） |
| `simplify_power` | `(t)` | 原地 | 折线简化（幂律度量） |
| `copy_ctor` | — | — | 拷贝构造（断言 `mode == 1`） |

**★ `interp_scalar_1col` 的 252 处调用**说明它是**全局核心插值入口**；其中 76 处在频域内核主控函数内。

#### 2.7.3 三种插值模式【确证】

**模式一：线性**

$$t = \frac{x - x_0}{x_1 - x_0}, \qquad v = (1-t)v_0 + t v_1$$

触发条件：`log_x == 0 && log_y == 0`。

**模式二：X 轴对数（等比位置）**

$$t = \frac{\ln(\operatorname{clamp}(x)/\operatorname{clamp}(x_0))}{\ln(\operatorname{clamp}(x_1)/\operatorname{clamp}(x_0))}, \qquad v = (1-t)v_0 + t v_1$$

触发条件：`log_x != 0 && log_y == 0`。

**模式三：Y 轴幂律**

$$t = \frac{x - x_0}{x_1 - x_0}, \qquad v = v_0\cdot\left(\frac{v_1}{v_0}\right)^{t}$$

触发条件：`log_y != 0`。

**`clamp(z) = min(max(1e-10, z), 1e+10)`** —— 防止 `logf(0)` 与 `logf(inf)`。

```c
// 权重函数
float CurveData::weight(float x, float x0, float x1) const
{
    if (!log_x) {
        // ── 线性 ──
        const float dx = x1 - x0;
        return ((double)dx > 1e-30) ? (x - x0) / dx : 1.0f;   // 除零保护
    }
    // ── 对数（等比位置）──
    const float HI = 1.0e10f, LO = 1.0e-10f;
    const float cx  = fminf(fmaxf(LO, x),  HI);
    const float cx0 = fminf(fmaxf(LO, x0), HI);
    const float cx1 = fminf(fmaxf(LO, x1), HI);
    const float den = logf(cx1 / cx0);
    if ((double)den <= 1e-30) return 1.0f;                  // 区间退化
    return logf(cx / cx0) / den;
}

// 幂律核
float CurveData::power_interp(float x, float x0, float x1, float v0, float v1) const
{
    assert(log_y != 0);
    assert(x0 != x1);
    if (v0 == 0.0f || v1 == 0.0f) return 0.0f;               // ★ 避免 ln 0
    const float tt = (x - x0) / (x1 - x0);
    return powf(v1 / v0, tt) * v0;
}
```

**数学含义**：

- **对数权重**：$t$ 是 $x$ 在 $[x_0, x_1]$ 之间的**等比位置** —— 这正是**频率（Hz）域**需要的插值（音程按频率比定义，而非频率差）
- **幂律**：$\ln v$ 在 $x$ 上线性 —— 适用于**跨越多个数量级**的物理量（衰减时间、Q 值、增益）

**`v0 == 0 || v1 == 0` 短路**【推导】：`powf(0, t)` 在 $t=0$ 处为 `1`，在 $t>0$ 处为 `0`，行为与幂律插值不符；直接返回 `0.0f` 保证连续性。

**★ 三个 flag 的正交性**：

| flag | 轴 | 线性行为 | 置位行为 |
|---|---|---|---|
| `log_x` | X（参数轴） | $t$ 线性 | $t$ 对数 |
| `log_y` | Y（值轴） | $v$ 线性 | $v$ 对数（幂律） |
| `ncol` | 列数 | — | Y 表的行宽 |

三个 flag 相互独立，可组合出四种插值行为（双线性 / X 对数 / Y 对数 / 双对数）。注：`log_x` 与 `log_y` 同时置位时，幂律路径只读 `log_y` ⟹ **双对数组合在当前代码路径下不可达**。

#### 2.7.4 五种求值模式【确证】

| mode | 越界行为 | 语义 |
|---|---|---|
| **0** | **返回 `0.0f`** | 严格模式 ⟹ 超出表范围则静音该分量 |
| 1 | 继续插值 | 宽松模式 |
| 2 | 继续插值 | 宽松模式 |
| **3** | **返回边界值** | **纯取表** ⟹ `Y[0][row]` / `Y[nx-1][row]`，不插值 |
| **4** | **断言失败**（需走幂律路径） | **全局参数映射** |

**mode 4 的特殊语义**【确证】：不按 $x$ 定位区间，而是固定取**首两个**（或末两个）断点，把 $x$ 在整个 $[x_b[0], x_b[n_x-1]]$ 上映射到 $v_0 \to v_1$ 的等比曲线。这是「**全局参数映射**」，与 mode 0–2 的「**局部查表插值**」相对。某些参数（如「音色亮度」）需要把整个 0–1 范围映射到一个物理量区间 ⟹ 省去整张表。

**mode 0 越界返回 `0.0f`**【推导】：合成器语境下「超出数据表范围」应当**静音该分量**，而非外推 —— 外推在物理建模中会产生非物理值。

**★ 纠正旧结论**：早期分析把 mode 3 记为「分段线性插值查表」。**该结论作废** —— mode 3 是**纯取表，不插值**。因此「参数 → 系数」的映射表是**离散映射表**，而非插值曲线。

#### 2.7.5 折线简化（Douglas-Peucker 式）【确证】

曲线数据表带有**运行时压缩**：

```c
void CurveData::simplify()
{
    const int nx = (x_end - x_begin) >> 2;
    if (nx <= 2) return;

    std::vector<float> newX, newY;
    newX.push_back(x_begin[0]);                    // 首点必留
    newY.push_back(y_begin[0]);

    for (int i = 1; i < nx - 1; ++i) {
        const float x0 = x_begin[i-1], x1 = x_begin[i], x2 = x_begin[i+1];
        if (x1 == x0 && x1 == x2) continue;        // 三点重合 ⟹ 跳过

        // x1 在 [x0, x2] 的归一化位置（复用同一个权重度量）
        const float tt = weight(x1, x0, x2);

        // ── 折线近似误差：取所有列的最大值 ──
        float err = 0.0f;
        for (int j = 0; j < ncol; ++j) {
            const float pred = (1.0f - tt) * Y(i-1, j) + tt * Y(i+1, j);
            err = fmaxf(err, fabsf(pred - Y(i, j)));
        }

        if ((double)err > 1e-6) {                  // ★ 保守阈值
            newX.push_back(x1);
            newY.push_back(Y(i, 0));
        }
    }

    // 末点条件补齐 ⟹ 保证定义域不变
    if (newX.back() != x_end[-1]) {
        newX.push_back(x_end[-1]);
        newY.push_back(y_end[-1]);
    }

    // 写回 + 索引表重建为 1..nx
    x_begin/x_end <- newX;
    y_begin/y_end <- newY;
    idx.resize(nx);
    for (int k = 0; k < nx; ++k) idx[k] = k + 1;
}
```

**误差公式的数学含义**：

$$e_j = \left|(1-t)\cdot Y[i-1][j] + t\cdot Y[i+1][j] - Y[i][j]\right|$$

这是**折线近似误差**：用前后两点线性插值到中间点，与实际值之差。等价于**二阶差分（曲率）的加权形式** —— $t = 0.5$ 时退化为标准中心二阶差分的一半。

**★ 五个设计要点**：

1. **误差取所有列最大值** ⟹ 保证化简后**每一列**的精度都满足阈值，而非平均精度
2. **权重复用 `weight()`** ⟹ 与插值器用**同一个度量**（含 X 轴对数选项）⟹ 保证化简后的表在插值时误差仍受控
3. **三点重合跳过** ⟹ `x1 == x0 && x1 == x2` 时 `tt` 分母为零，直接跳过
4. **首点必留、末点条件补** ⟹ 保证化简后表的定义域不变
5. **阈值 1e-6 极小** ⟹ **保守化简** ⟹ 只删除几乎共线的断点

**索引表重建为 `1..nx`**【确证】：`+0x00` 索引表是「原始断点编号」，化简后重新编号。

**推测**【推测】：原始数据表来自高精度测量（如弦振动模态分析），运行时化简以降低内存与插值开销。

#### 2.7.6 二级复合插值【确证】

```c
struct Tables {
    float*      x_begin;       // +0x00  X 断点表（选择哪张子表）
    float*      x_end;         // +0x08
    CurveData*  tables;        // +0x18  子表数组（步长 0x50）
    CurveData*  tables_end;    // +0x20
};

float composite_interp(Tables* ts, float x, float y)
{
    const int nx = (ts->x_end - ts->x_begin) >> 2;
    CurveData* sub;
    float tt;

    if (nx <= 1) { sub = &ts->tables[0]; tt = 0.0f; goto eval; }
    if (x >= ts->x_begin[nx-1]) { sub = &ts->tables[nx-1]; tt = 1.0f; goto eval; }

    // 线性扫描定位区间
    int i = 0;
    const float* p = ts->x_begin + 1;
    while (x >= *p) { ++i; ++p; }
    sub = &ts->tables[i];

    const float dx = ts->x_begin[i+1] - ts->x_begin[i];
    float tt2 = ((double)dx > 1e-30) ? (x - ts->x_begin[i]) / dx : 1.0f;
    if (0.0f >= tt2) { tt = 0.0f; goto eval; }
    tt = fminf(1.0f, tt2);

eval:
    // y 在子表内按 mode 3（纯取表）取值
    const float a = sub->interp_scalar(0, y, 3);
    return (1.0f - tt) * a + tt * a;         // ★ 见下方注
}
```

**语义**：`x` 决定取哪张子表（并在相邻两张子表间线性混合），`y` 在子表内按 mode 3 取值。这是**两级参数映射** —— 例如 `x` = 音高（选音区表），`y` = 力度（表内取系数）。

**★ 待确认项**：反编译显示两次 `interp_scalar` 调用用**同一个 `sub`**，因此 `a == b`，返回 `(1−tt)·a + tt·a = a`。推测原代码的第二次调用本应使用 `&ts->tables[i+1]`（寄存器追踪在 `mov rcx, rbx` 处丢失来源），或 `x` 分支决定了 `sub` 后 `tt` 恒为 0 或 1。**此项列为待确认**。

#### 2.7.7 整数断点表（qaram）【确证】

另一套**结构不同**的插值器，断点用 `int32` 存储：

```c
// 返回权重 t 与区间索引 (i0, i1)
float qaram_breakpoint(Context* ctx, float x, int64_t* i0, int64_t* i1)
{
    void* b = ctx->vtable[0](ctx);
    const int32_t* tbl = *(int32_t**)((char*)b + 0x1C50);
    const int32_t* end = *(int32_t**)((char*)b + 0x1C58);
    const int64_t n = (end - tbl) >> 2;

    // ── 左端外推 ──
    if ((float)tbl[0] >= x) { *i0 = 0; goto done; }
    // ── 右端外推 ──
    if (x >= (float)*(end - 1)) { *i0 = n - 2; goto done; }
    // ── 区间内：线性扫描 ──
    *i0 = 0;
    int64_t k = 0;
    if (x > (float)tbl[1]) {
        do { k += 1; *i0 = k; } while (x > (float)tbl[k + 2]);
    }

done:
    *i1 = *i0 + 1;
    assert(n > *i0 && n > *i1);                        // 越界检查
    const float v0 = (float)tbl[*i0];
    const float v1 = (float)tbl[*i1];
    assert(v1 > v0);                                   // 断点须严格递增
    const float t = (x - v0) / (v1 - v0);
    return fminf(1.0f, fmaxf(0.0f, t));                // 显式钳位
}
```

**与浮点断点表的对照**：

| 项 | 整数断点（qaram） | 浮点断点（ipdata） |
|---|---|---|
| 断点类型 | **int32** | **float** |
| Y 表 | 无（只返回索引与权重） | 二维 `[nx][ncol]` |
| 权重钳位 | **显式 `min(1, max(0, t))`** | 无（依赖调用方） |
| 断言 | 断点严格递增 | 四条结构一致性断言 |
| 越界 | 索引钳位（`i0 = 0` / `n−2`） | mode 0 返回 `0.0f` |

**`int32` 断点表的含义**【推测】：断点以整数存储 —— 推测为 MIDI 音符号（0–127）或内部整数刻度。

**两种断点类型分离的设计意图**【推导】：整数断点（音符号域）与浮点断点（物理量域）各用一套函数，**避免在热路径做 int↔float 转换**。

#### 2.7.8 带缓存的分段线性查表【确证】

```c
struct Table {                 // 0x48 = 72 B
    float* xs;                 // +0x20  自变量数组
    float* ys;                 // +0x28  因变量数组
    size_t n;                  // +0x30  元素数
    size_t cached_i;           // +0x38  ★ 缓存的段索引
    float  cached_inv_dx;      // +0x40  ★ 缓存的 1/(xs[i+1] − xs[i])
};

float table_lookup(Table* t, float x, int mode)
{
    const size_t n = t->n;
    if (n == 0) return t->ys[0];

    const float* xs = t->xs;
    size_t k;
    float* p;

    if (n > 1) {
        if (xs[0] >= x) goto below;                 // x <= xs[0]
        if (x < xs[n-1]) {
            // ★ 缓存命中检查
            const size_t i = t->cached_i;
            if (i < n && x >= xs[i]) { k = i; p = (float*)&xs[i] + 1; }
            else                        { k = 0; p = (float*)&xs[0] + 1; }
            while (x >= *p) { ++k; ++p; }           // 线性搜索
            goto interp;
        }
        // x >= xs[n-1]
        if (mode == 0) { if (x > xs[n-1]) return 0.0f; goto below; }
        if (mode == 3) return t->ys[n-1];           // ★ 上界值
    }

below:
    if (mode == 0) { if (xs[0] > x) return 0.0f; goto interp; }
    if (mode == 3) return t->ys[0];                 // ★ 下界值

interp:
    {
        const float dx = xs[k+1] - xs[k];
        float inv_dx = ((double)dx > 1e-30) ? 1.0f / dx : 0.0f;   // 除零保护
        // ★ 缓存未命中才更新
        if (k != t->cached_i) {
            t->cached_inv_dx = inv_dx;
            t->cached_i      = k;
        }
        const float u = (x - xs[k]) * t->cached_inv_dx;
        return (1.0f - u) * t->ys[k] + u * t->ys[k+1];
    }
}
```

**★ 缓存机制**：`if (k != t->cached_i)` 才更新 `cached_inv_dx` ⟹ **连续查询同一段时避免重复除法**。音频参数在相邻采样间变化缓慢 ⟹ 缓存命中率极高。

**插值公式**：$y = (1-u)y_k + u y_{k+1}$，$u = (x - x_k)/(x_{k+1} - x_k)$。

**除零保护阈值 `1e-30`**（double）⟹ 远小于任何有意义的物理量间隔。

---

### 2.8 参数→系数管线

参数到物理系数的映射由一条**九个函数组成的管线**完成，主控函数做五阶段处理。

#### 2.8.1 九个映射函数【确证】

| 函数 | 输入 | 结构 | 抖动 |
|---|---|---|---|
| `lerp_a` | `(ctx)` | 纯 lerp，无边界检查 | 无 |
| `lerp_b` | `(ctx)` | 纯 lerp，带边界检查 | 无 |
| `lerp_c` | `(ctx)` | 纯 lerp，带边界检查 | 无 |
| `normalized_lerp` | `(ctx)` | **长度归一化** lerp + 双重查表 + clamp | 无 |
| `simple_composite` | `(ctx, x)` | lerp + 双重查表 + clamp | 无 |
| `prob_jitter` | `(ctx, x)` | lerp + 双重查表 + clamp | **加性，概率触发** |
| `curve_scaled_a` | `(ctx, x)` | 曲线 × 缩放 | 乘性，MurmurHash3 |
| `curve_scaled_b` | `(ctx, x)` | 曲线 × 缩放 | 乘性，MurmurHash3 |
| `mode_jitter` | `(ctx, x)` | 查表 × 缩放 | 乘性，MurmurHash3 |
| **`main_pipeline`** | `(ctx, x)` | **主控**：三次查表 + clamp + 抖动数组 + 归一化 + 软削波 | 数组级 |

#### 2.8.2 主控五阶段【确证】

**阶段一：三次查表 + 双重钳位**

```c
const float t  = qaram_breakpoint(ctx, x, &i0, &i1);
const float c1 = curve_lookup(base + 0x568, x, 3) * *(float*)(base + 0x548);
const float c2 = curve_lookup(base + 0x25B8, x, 3);
const float p1 = fminf(50.0f, fmaxf(0.0f, c1 * c2));       // ∈ [0, 50]

const float c3 = curve_lookup(base + 0x5B8, x, 3) + *(float*)(base + 0x54C);
const float p2 = fminf(2.0f, fmaxf(-2.0f, c3));            // ∈ [−2, 2]
```

**阶段二：生成抖动数组**（MurmurHash3 变体）

```c
const float amp = *(float*)(base + 0x1488);
if (amp != 0.0f && *(int32_t*)(base + 0x1B0) == 0) {
    float maxj = 0.0f;
    for (int i = 0; i < n; ++i) {
        // 第一轮：混合两个种子
        uint32_t h1 = seed1 * 0x5BD1E995u;
        uint32_t h2 = seed2 * 0x5BD1E995u;
        h1 = (h1 ^ (h1 >> 24)) * 0x5BD1E995u;
        h2 = (h2 ^ (h2 >> 24)) * 0x5BD1E995u;
        // 第二轮：含循环索引（★ 加 1000 避免小整数哈希退化）
        const float f = (float)i + 1000.0f;
        uint32_t g  = (uint32_t)f * 0x5BD1E995u;
        uint32_t g2 = (uint32_t)h1 * 0x5BD1E995u;
        g = (g ^ (g >> 24)) * 0x5BD1E995u;
        g = (g ^ (g >> 13)) * 0x5BD1E995u;
        g = g ^ (g >> 15);

        const float j = (float)(int32_t)g * 2.3283064365386963e-10f * amp;   // 2^-32
        jit[i] = j;
        maxj = fmaxf(maxj, j);
    }
}
```

**★ 索引加 1000 再哈希**【推导】：$i = 0, 1, 2$ 经 MurmurHash3 的 `h ^= h >> 24` 后高位全零，会产生相关性。加 1000 打破这个退化。

**阶段三：叠加抖动 + 串扰补偿**

```c
const float THR = 9.0f;
for (int i = 0; i < n; ++i) {
    coef[i] += jit[i] - maxj;                       // ★ 减去最大值 ⟹ 只减不加
    if (amp > THR) {
        // ★ 三个特殊索引触发串扰补偿
        if (i == 1 || i == n-1 || i == n-2) {
            coef[1] = (amp - THR) * 3.0f * (coef[i] + jit[i] - maxj);
        }
    }
}
```

**★ 抖动减去最大值的设计意图**【推导】：保证所有修正为**非正** —— 抖动只**减少**能量，不增加。物理建模中，随机化模拟「琴弦/音板的微小缺陷」，缺陷只会削弱而非增强共振。

**★ 三个特殊索引的串扰补偿**【推导】：抖动在频点 `0` 与 `n−1` 处无相邻泄漏，而在 `1`、`n−2`、`n−1` 处有 —— 需要单独修正。补偿强度 `(amp − THR)·3` 随抖动幅度线性增长。

**阶段四：仿射重标定**

```c
const float d = <目标值> - maxj;
if ((double)d > 1e-10) {
    if (s > d && n >= 16) {
        for (int i = 0; i < n; ++i)
            coef[i] = maxj + (coef[i] - maxj) * s / d;   // 保持形状，缩放到新最大值
    }
}
```

**阶段五：软削波 + 条件偏移 + 全局钳位**

```c
// 5a. 软削波（两段线性映射）
const float L = fminf(fabsf(p1) + amp, 2.0f);
const float negL = -L;
if (maxj > L) {
    v = (v - L) / (1.0f - L);
    v = v * (negL - L) + L;                    // 映射到 [−L, +L]
} else if (negL > maxj) {
    v = (v - negL) / (-1.0f - negL);
    v = v * (L - negL) + negL;
}

// 5b. 条件偏移
const float off = (maxj - v) * 0.5f * (negL - amp);
for (int i = 0; i < n; ++i)
    if (coef[i] != amp && coef[i] != d) coef[i] += off;

// 5c. 全局钳位
for (int i = 0; i < n; ++i) coef[i] = fminf(coef[i], 400.0f);
```

**软削波公式**：

$$f(v) = \begin{cases} L + \dfrac{v - L}{1 - L}\cdot(-2L), & v > L \\[6pt] -L + \dfrac{v + L}{-1 + L}\cdot(2L), & v < -L \\[6pt] v, & |v| \le L \end{cases}$$

**★ 保形压缩**【推导】：超出 $[-L, L]$ 的部分线性映射回区间内，**保留相对形状**。软削波而非硬削波 ⟹ 避免削波产生新的谐波失真。

#### 2.8.3 长度归一化 lerp【确证】

```c
float normalized_lerp(Context* ctx)
{
    const float t = qaram_breakpoint(ctx, x, &i0, &i1);
    // 四个 floor 调用计算数组元素数
    const float nA = (float)((arrA_end - arrA_begin) >> 2);
    const float nB = (float)((arrB_end - arrB_begin) >> 2);
    const float nC = (float)((arrC_end - arrC_begin) >> 2);

    const float c1 = curve_lookup(base + 0x2A98, x, 3);
    const float c2 = curve_lookup(base + 0x2C88, x, 3);
    const float k  = fminf(20.0f, fmaxf(0.1f, c1 * c2 * 0.5f));

    const float A = arrA[i0] / nA;                  // 每元素平均
    const float B = arrB[i1] / nB;
    return (A * (1.0f - t) + B * t) * nC * k;
}
```

**设计意图**【推导】：混合两个**长度不同**的数组时，先各自按长度归一化（转为「每元素平均」），混合后再乘回目标长度。这样混合结果的长度语义一致 —— 避免长数组主导结果。

#### 2.8.4 概率触发的加性抖动【确证】

```c
float prob_jitter(Context* ctx, float x)
{
    const float t  = qaram_breakpoint(ctx, x, &i0, &i1);
    const float c1 = curve_lookup(base + 0x2B38, x, 3);
    const float c2 = curve_lookup(base + 0x710,  x, 3);
    float v = c1 * c2 * *(float*)(base + 0x668);

    const float amp = *(float*)(base + 0x1488);
    if (amp != 0.0f) {
        const uint32_t h = murmur3_variant(ctx->seed, *(float*)(base + 0x148C));
        if (amp > 9.0f) {
            const float r = (float)(int32_t)h * 2.3283064365386963e-10f;   // [−1, 1)
            if ((double)r > amp) v += r;            // ★ 概率触发
        }
    }

    v = fminf(10.0f, fmaxf(0.1f, v));
    const float c3 = curve_lookup(base + 0x2D28, x, 3);
    return ((1.0f - t) * B[i1] + t * A[i0]) * v;    // ★ 索引配对与主控相反
}
```

**★ 待确认项**：`0.02 > amp` 的概率触发条件 —— 由于 `amp` 通常远小于 `0.02`，条件几乎恒真。这更像是**编译期常量折叠后的残迹**，或 `amp` 在某些配置下取大值。**语义待确认**。

#### 2.8.5 三个 MurmurHash3 种子【确证】

| 种子 | 使用者 |
|---|---|
| `0x3C7318CF` | `curve_scaled_a` |
| `0xC9DF35A3` | `curve_scaled_b` |
| `0x90690BF2` | `mode_jitter` |

**抖动模式字段**（三个不同偏移，语义在两函数中相反）：

| 字段 | 条件 | 效果 |
|---|---|---|
| `base+0x1B0` | `== 2` | `curve_scaled_a`：抖动衰减 `k = 0.3` |
| `base+0x1B0` | `== 0` | `main_pipeline`：**启用**抖动数组 |
| `base+0x534` | `== 2` | `mode_jitter`：跳过抖动 |

**★ 待确认项**：`base+0x1B0` 在两个函数中语义相反（`==2` 衰减 vs `==0` 启用）。推测该字段是**位域或枚举**：`0` = 关闭、`1` = 正常、`2` = 衰减/另一模式。

#### 2.8.6 参数→索引映射【确证】

```c
int32_t param_to_index(Context* ctx, float x)
{
    void* b = ctx->vtable[0](ctx);
    const double f = (double)x + 0.5;                   // ★ 四舍五入
    const uint32_t idx = (uint32_t)(int64_t)floor(f);
    const int n = (*(int32_t**)((char*)b+0x25A8) - *(int32_t**)((char*)b+0x25A0)) >> 2;
    if (idx >= (uint32_t)n) return 0;                   // ★ 越界返回 0
    return ((int32_t*)((char*)b + 0x25A0))[idx];
}
```

**`floor(x + 0.5)` 索引寻址**【推导】：把连续参数映射到离散表索引，**四舍五入而非截断** ⟹ 保证 $x \in [k-0.5, k+0.5)$ 映射到 $k$。

**两张整数表**：

| 偏移 | 使用者 | 语义 |
|---|---|---|
| `base+0x1C50` / `+0x1C58` | `qaram_breakpoint` | 断点表（单调递增，`v1 > v0` 断言） |
| `base+0x25A0` / `+0x25A8` | `param_to_index` | 参数 → 索引映射表 |

---

### 2.9 参数映射与形变

#### 2.9.1 `morph_geomean` —— 对数域加权几何平均【确证】

乐器 morph（音色形变）的核心运算：

```c
float morph_geomean(float a, float b, float c, float dB)
{
    const float w  = (dB == 0.0f) ? 1.0f : expf(dB * 0.115129254758358f);   // 10^(dB/20)
    const float dc = 1.0f - c;
    const float pc = powf(c,  0.25f);                   // c^(1/4) —— 四次方根
    const float pd = powf(dc, 0.25f);                   // (1−c)^(1/4)

    assert(a >= 0.0f && b >= 0.0f);

    const bool az = (a == 0.0f), bz = (b == 0.0f);
    if (az && !bz)      a = w * b;                      // ★ 0 值补偿
    else if (!az && bz) b = w * a;

    float r = expf(logf(b) * dc + logf(a) * c);         // ★ = b^(1−c) · a^c

    const float limit = 9.9999996826552254e-21f;        // 1e-20
    if (az) { r *= pd; if (fabsf(r) < limit) r = limit; }
    if (bz) { r *= pc; if (fabsf(r) < limit) r = limit; }
    return r;
}
```

**★ 核心公式**：

$$r = \exp\big((1-c)\ln b + c\ln a\big) = b^{1-c}\cdot a^c$$

**这是对数域线性插值 = 加权几何平均** ✓

**为什么用几何平均而非算术平均**【推导】：音色参数（幅度、增益）跨越多个数量级。算术平均在两个数量级差异大的值之间会被大值主导；几何平均在**对数域**线性 ⟹ 两个数量级等权。

**`0.115129254758358 = ln(10)/20`** ⟹ $10^{dB/20}$ 的自然指数形式。

**`powf(c, 0.25)` = 四次方根**【确证】：常量 `0.25` 用于零值补偿 —— 当一侧为 0 时，用另一侧的四次方根近似。

**钳位 `1e-20`**（$-400$ dB）⟹ 防止对数域下溢产生 `0` 或 `-Inf`。

#### 2.9.2 随机化舍入（dithered rounding）【确证】

```c
// 随机化舍入：候选点均匀采样，接受概率与 |x − y| 成反比
float dithered_round(MaramDesc* desc, xorshift128_state* rng, float x)
{
    // ── 区间构造 ──
    float hi, lo;
    if (desc->mode == 0) { hi = x + desc->dy; lo = desc->y0 + x; }   // 加法模式
    else                { hi = x * desc->dy; lo = desc->y0 * x; }   // 乘法模式
    if (lo > hi) { const float t = lo; lo = hi; hi = t; }
    if (lo > x || x > hi) lo = hi = x;                               // 钳位到 x
    const float range = hi - lo;

    // ── 拒绝采样（最多 2 轮）──
    for (int round = 0; round < 2; ++round) {
        xorshift128_next(rng);                                        // 位移 11 / 8
        const float u1 = (float)(int32_t)rng->s3 * 2.3283064365386963e-10f;   // 2^-32
        const float u2 = (float)(int32_t)rng->t1 * 2.3283064365386963e-10f;
        const float y  = lo + range * u1;                             // 候选点

        bool accept;
        if (x >= y) accept = (y - lo) <= u2 * (x - lo);
        else        accept = (1.0f - (y - x) / (hi - x)) >= u2;

        if (accept) return y;
    }
    return x;
}
```

**接受概率与 $|x - y|$ 成反比** ⟹ 候选点离 `x` 越近越容易被接受 ⟹ 分布集中在 `x` 附近但保持随机性。

**xorshift128 状态更新**（位移常数 11 / 8）：

```c
const uint32_t a  = (s0 << 11) ^ s0;
const uint32_t t1 = (((s3 >> 11) ^ a) >> 8) ^ a ^ s3;
const uint32_t b  = (s1 << 11) ^ s1;
const uint32_t t2 = (((t1 >> 11) ^ b) >> 8) ^ b ^ t1;
s0 = s2; s1 = s3; s2 = t1; s3 = t2;
```

**用途**【推导】：音频参数的平滑变化若用确定性舍入，会产生可闻的量化台阶。随机化舍入把台阶打散成噪声 ⟹ 听感上更平滑。

#### 2.9.3 BG1 逐行 lerp 归一化【确证】

```c
// 每行 k 个元素，向均值收缩/扩张
void bg1_row_lerp(BgPtr* p, int k, float c)
{
    BufferGroup* bg = p->bg;
    float* data = bg->data;
    const int n1 = p->n1;

    assert(k == n1);
    if (k < 2) return;                    // 单元素行的均值就是自身 ⟹ lerp 无意义
    if (c == 1.0f) return;                // ★ 恒等跳过

    const int nblocks = bg->count / n1;
    if (nblocks == 0) return;
    const float scale = 1.0f / (float)k;

    for (int b = 0; b < nblocks; ++b) {
        const int base = b * n1;
        // ── 求该行均值 ──
        float sum = 0.0f;
        for (int i = 0; i < k; ++i) sum += data[base + i];
        const float mean = sum * scale;
        // ── 以均值为中心的线性插值 ──
        for (int i = 0; i < k; ++i) {
            const float v = data[base + i];
            data[base + i] = (v - mean) * c + mean;
        }
    }
}
```

**★ 核心运算**：$\text{data}[i] = (\text{data}[i] - \text{mean})\cdot c + \text{mean}$ —— **以均值为中心的线性插值**。

**`c == 1.0f` 恒等跳过**【确证】：与 `BufferGroup::scale` 的 `k == 1.0f` 跳过设计一致 ⟹ 引擎在**每帧**做随机化归一化，恒等情形必须零开销。

**`k < 2` 跳过**【推导】：单元素行的均值就是自身 ⟹ lerp 无意义。

---

## 3. 音频 DSP 内核

### 3.1 模态合成内核【确证（数学）/ 推测（物理语义）】

内核是**每个分音一个二阶递归谐振器**。这是模态合成（modal synthesis）的标准算子。

#### 3.1.1 递推结构

自由衰减（无激励）：

$$y[n] = c_1 \cdot y[n-1] + c_0 \cdot y[n-2]$$

受激（锤击 / 拨弦）：

$$y[n] = c_1 \cdot y[n-1] + c_0 \cdot y[n-2] + g_1 \cdot x[n] + g_0 \cdot x[n-1]$$

**这是标准 biquad（二极二零）结构。** 取

$$c_1 = 2r\cos\theta, \qquad c_0 = -r^2$$

即得**阻尼正弦振荡器**：$r$ 是每采样周期的幅度衰减率，$\theta$ 是每采样相位增量。谐振频率与衰减时间由 $(c_0, c_1)$ 完全决定：

$$\theta = \arccos\left(\frac{c_1}{2\sqrt{-c_0}}\right), \qquad r = \sqrt{-c_0}$$

$$f_0 = \frac{\theta \cdot f_s}{2\pi}, \qquad T_{60} = \frac{-3\ln(10)}{\ln(r) \cdot f_s}$$

**这正是模态合成的核心**：每个钢琴分音（弦的振动模态）是一个独立的衰减正弦振荡器，锤击激励按各模态的耦合系数注入。

#### 3.1.2 完整内核代码

```c
// 推进一个采样周期，处理 [start, end) 区间内的所有分音
void ModalSynth::step(float exc_a, float exc_b, uint start, int end)
{
    // 4 分音一组（SSE 4 通道）
    const uint ngroups = ((end - start) + 3) >> 2;

    // 数组基址偏移到起始组
    A += (start >> 2) * 2 * 0x10;      // 系数（每组 2 个 __m128）
    B += (start >> 2) * 2 * 0x10;      // 输入增益
    C += (start >> 2) * 0x10;          // 状态 y[n-2]
    D += (start >> 2) * 0x10;          // 状态 y[n-1]

    // ---- denormal 冲刷：只处理最后一组 ----
    for (int k = 0; k < 4; ++k) {
        C[ngroups-1].f[k] = fabsf(C[ngroups-1].f[k]) > 1e-18f ? C[ngroups-1].f[k] : 0.0f;
        D[ngroups-1].f[k] = fabsf(D[ngroups-1].f[k]) > 1e-18f ? D[ngroups-1].f[k] : 0.0f;
    }

    if (exc_a == 0.0f && exc_b == 0.0f) {
        // ---- 自由衰减 ----
        for (uint i = 0; i < ngroups; ++i) {
            __m128 c0 = A[2*i], c1 = A[2*i+1];
            __m128 s0 = C[i],    s1 = D[i];
            C[i] = s1;                                   // 状态移位
            D[i] = _mm_add_ps(_mm_mul_ps(c1, s1),
                              _mm_mul_ps(c0, s0));      // y[n] = c1·y[n-1] + c0·y[n-2]
        }
    } else {
        // ---- 受激 ----
        for (uint i = 0; i < ngroups; ++i) {
            __m128 c0 = A[2*i], c1 = A[2*i+1];
            __m128 g0 = B[2*i], g1 = B[2*i+1];
            __m128 s0 = C[i],    s1 = D[i];
            C[i] = s1;
            D[i] = _mm_add_ps(_mm_add_ps(_mm_mul_ps(c1, s1),
                                         _mm_mul_ps(c0, s0)),
                              _mm_add_ps(_mm_mul_ps(g1, _mm_set1_ps(exc_a)),
                                         _mm_mul_ps(g0, _mm_set1_ps(exc_b))));
        }
    }
}
```

#### 3.1.3 数组布局

| 数组 | 每组元素 | 语义 |
|---|---|---|
| **A** | 2 × 16 B | 分母系数：`A[2i] = c0`，`A[2i+1] = c1` |
| **B** | 2 × 16 B | 输入增益：`B[2i] = g0`，`B[2i+1] = g1` |
| **C** | 1 × 16 B | 状态 `y[n-2]` |
| **D** | 1 × 16 B | 状态 `y[n-1]` |

**SoA + 4 宽分块**：系数按 `(c0[4], c1[4])` 交错存放，状态按 4 宽存放 —— 典型的 SIMD 友好布局。`exc_a` / `exc_b` 是**标量**激励值，与每分音的输入增益相乘 —— 即「同一个激励信号按分音各自的耦合系数注入各模态」，与锤击弦模型的物理图景一致。

#### 3.1.4 denormal 冲刷的稳健性设计【确证】

阈值 `1e-18f`，用无分支写法：

```c
// 无分支冲刷
uint32_t keep = -(uint32_t)(x <= -1e-18f || 1e-18f < x);
x = (float)(keep & (uint32_t)x);
```

**副作用**：**NaN 也被冲刷为 0** —— 因为 NaN 的两次比较均为假 ⟹ `keep = 0`。这看似意外，实为**稳健性设计**：NaN 一旦进入递归滤波器会永久传播（`NaN * anything = NaN`），冲刷把它截断在当前组内。

**只冲刷最后一组**【推导】：性能折中。分音按组顺序衰减，只有尾部组可能衰减到 denormal 范围。

#### 3.1.5 内核变体与并发

同一接口有四种实现（SSE / AVX / 标量 / 其他），由**虚表槽 4** 分派。分音被**分块并行**处理（配合并发处理上下文 / 键任务机制）—— 一次 `step` 调用只处理 `[start, end)` 区间，外层按采样循环调用。

**物理语义**【推测】：结合「每分音一个二阶谐振器 + 激励注入」的数学结构，最合理的解释是**弦的模态分音库**（部分振子）。但从顶层钢琴对象到模态合成内核的完整调用链**尚未打通**，不能排除它同时服务于音板/琴体共鸣。

#### 3.1.6 两种代数形式与分解型的真实动机【确证】

同一递推有两种代数形式，**配置级选择**（固化在系数里），而非同一组数据的代数重排：

| 形式 | 使用者 | 内核写法 | 系数 |
|---|---|---|---|
| **直接型** | FPU 类 | `y[n] = c0·y[n−2] + c1·y[n−1]` | `c0 = −R²`, `c1 = 2R·cos ω` |
| **因式分解型** | SSE/AVX 类 | `C' = (C·a0 + D)·a1` | `a0 = −R/(2cos ω)`, `a1 = 2R·cos ω` |

二者严格等价（`a0·a1 = c0`，已数值验证）。

**★ 分解型的真实动机：AVX 水平归约的成对批处理**【确证】

分解型一次迭代产出 **2 个采样**，两个采样的输出和可以喂给同一对 `vperm2f128`：

```
vperm2f128  ymm1, ymm2, ymm0, 0x31   ; ymm2 = C_A+C_B (y[n-2] 之和)
vperm2f128  ymm0, ymm2, ymm0, 0x20   ; ymm0 = D_A+D_B (y[n-1] 之和)
vaddps      ymm1, ymm1, ymm0         ; 两个采样一起归约 8→4
```

**实测**：AVX 衰减内核内层循环有 **4 个 `vperm2f128` 而非 8 个** —— 每 4 采样 × 16 分音省下 4 个 `vperm2f128` + 2 个 `vaddps`（约 **14% 向量运算**）。直接型一次迭代只产出 1 个采样，**无法成对归约**。

**`vperm2f128` 替代 `vhaddps`**【确证】：2 uop 替代 3 uop。

**SSE 内核不享受该收益**【推导】：SSE 的归约在整块结束时做一次（4 `unpck` + 3 `addps`），不随采样数增长。但系数形式是**类级选择**（整个 SSE 类用分解型系数），SSE 与 AVX 共用同一系数集，无法为 SSE 单独换一套。

**★ 纠正旧结论**：早期分析曾断言「分解型精度更高」。float32 实测（12 组 $r$/$\omega$ 工况，$N = 200000$）表明**该断言不成立** —— 8 组直接型更准、3 组相当、1 组分解型更准；两者拟合出的 $r\cos\omega$ 偏差几乎相同。

**「分解型省一次乘法」的假设被推翻**【确证】：激励内核的两个分支实测**各 8 `mulps` + 8 `addps`**，运算次数完全相同。

#### 3.1.7 泛化系数索引 —— 一个公式覆盖两种内存布局【确证】

```c
const uint gs   = 1u << *(uint*)(this + 0xE4);   // +0xE4 = log2(每组分音数)
const uint lane = i & (gs - 1);
const uint g    = i >> log2(gs);

D[i] = D[i] * A[(2*g + 1) * gs + lane] + C[i] * A[(2*g) * gs + lane];
```

| `+0xE4` | `gs` | 布局 | 使用者 |
|---|---|---|---|
| 0 | 1 | `A[2i] = c0_i`、`A[2i+1] = c1_i`（**AoS**，逐分音成对） | FPU 类 |
| 2 | 4 | `A[8g..8g+3] = c0[4]`、`A[8g+4..8g+7] = c1[4]`（**SoA**，每组两向量） | SSE/AVX 类 |

**系数生成总是写 SoA**；FPU 的标量内核需要 AoS，所以 FPU 类在虚表槽 [1] 做 `unpacklo/unpackhi` **交织**（8 元素块内置换 `0,4,1,5,2,6,3,7`），SSE 类的槽 [1] 是空实现（纯 `ret`）。

**★ `gs` 的语义**：**SIMD 分组宽度**（1 = 标量内核，4 = SSE 4-wide）。**缓冲区布局与 `gs` 无关**（固定 2 路 × 4 元素块），差异只在**产出方式**。

**置换的数学含义**【确证】：把 `[a0 a1 a2 a3 | b0 b1 b2 b3]` 转置为 `[a0 b0 a1 b1 | a2 b2 a3 b3]` —— 2 路 SoA → 4 路 AoS。迭代次数 $n = N/8$，每次 8 float，总计 $N$ float ✓

#### 3.1.8 系数生成全流程【确证】

```
分音分块（每块 16 B 描述符 {起始索引, 结束索引, 目标数, 当前数}）
  → ω_i = (a_i·(P−1) + b_i)·(2π·F·S)
  → 4 路向量化 sincos（Cody-Waite + Cephes，见 §1.4.1）
  → rcpps(ω + 1e-10) + 一次牛顿迭代 x' = 2x − x·y·x
  → |cos ω| ≤ 1e-9 ⟹ 替换为 1.0001e-9（下限，非清零 —— 因为要除以它）
  → ω > 0.9π ⟹ 系数替换为 1036.17（奈奎斯特钳位）
  → A[2g+0] = c0/a0,  A[2g+1] = c1/a1
  → B[2g+0] = Z,     B[2g+1] = (X·Y − Z·cos ω)·R
```

**按实现类型写入不同系数集**【确证】：

```c
if (*(char*)(sgen + 0xE0) == 0) {         // FPU 路径 → 直接型系数
    A[2g+0] = (−R)·R        = −R²            // c0
    A[2g+1] = cos ω · 2 · R = 2R cos ω       // c1
} else {                                  // SSE/AVX 路径 → 分解型系数
    A[2g+0] = (−R)/cos ω · 0.5 = −R/(2cos ω)   // a0
    A[2g+1] = R · cos ω · 2   = 2R cos ω       // a1
}
```

**B 缓冲区（激励增益）的写法与实现类型无关**【确证】：两种配置下都是

$$g_0 = Z, \qquad g_1 = R\cdot(X\sin\omega - Z\cos\omega)$$

**$(X[i], Z[i])$ 的语义**【推导】：每个分音的**初始复振幅**；按角频率 $\omega[i]$ 旋转后投影到两个正交方向，对应 2 极点谐振器的两个初始条件。$(X, Z)$ 是**逐分音数组**而非标量，仅在激励模式下有效。

**三处不同阈值的数值保护**【确证】：

| 位置 | 阈值 | 作用 |
|---|---|---|
| 内核 denormal 冲刷 | **1e-18** | 只冲刷最后一组 |
| 系数生成 cos 下限 | **1e-9** | 替换为 `1.0001e-9`（非清零，因为要除以它） |
| 倒数输入 | **+1e-10** | `rcpps(ω + 1e-10)` 防零除 |

**分块与系数重算的节流**【确证】：

```c
if (任一块的 当前数 != 目标数) {      // 分音数变了
    同步所有块；owner->recalc_flag = 0；owner->dirty = 1;
}
if (owner->dirty && owner->counter == 0) { generate_coefficients(owner); owner->dirty = 0; }
owner->counter++;
if (owner->counter >= owner->limit) owner->counter = 0;   // 每 N 次调用最多重算 1 次
```

**★ 本构建 $N = 1$** ⟹ 每次调用都重算系数，**节流机制存在但未启用**。

**精度档位阈值**【确证】：按精度档位设置两处阈值：

| 档位 | 幅度阈值 | 能量阈值 |
|---|---|---|
| 0 | `1e-6` | `5e-5` |
| **1** | **`1e-4`** | **`1e-4`**（最粗，最省 CPU） |
| 2 | `1e-6` | `1e-6` |
| 其他 | `1e-9` | `1e-9`（**恰是 denormal 阈值 1e-18 的平方根**） |

四个值都是**十进制整数量级**（非二进制幂）⟹ 工程选定的精度档位。

#### 3.1.9 激励信号发生器【确证】

三段输出：**静音（0）→ 生成（阻尼正弦）→ 单位增益（1.0f）**。状态更新是一个**复数旋转**：

$$\begin{bmatrix} a' \\ b' \end{bmatrix} = \begin{bmatrix} d & c \\ -c & d \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} \iff z' = (d - jc)\cdot z \quad (z = a + jb)$$

```c
// 确定性阻尼正弦（非随机噪声）
void excitation_step(ExcitationState* st, float* out, int n)
{
    float a = st->a, b = st->b;
    const float c = st->c, d = st->d;      // 只读 ⟹ 参数固定
    for (int i = 0; i < n; ++i) {
        out[i] = a;                        // 输出实部
        const float na = d*a + c*b;
        const float nb = -c*a + d*b;
        a = na; b = nb;
    }
}
```

**$|d - jc| = \sqrt{c^2 + d^2}$ 是衰减半径**，$\arg(d - jc)$ 是每采样转角。

**★ 关键结论**【确证】：**生成的是确定性阻尼正弦，而非随机噪声**。这与「锤击激励」的物理图景一致 —— 击弦产生的是一个确定性的冲击响应，而非白噪声。

**可选处理**：平方（`st[3]`）与 biquad 滤波（`st[0xc]`）。

#### 3.1.10 频率相关权重【确证，本轮最重大综合】

$$W(\omega) = \frac{k^2}{\tan^2(\omega/2) + 1 + k\cos\omega}$$

**令 $c = \cos(\omega/2)$**，则 $\cos\omega = 2c^2 - 1$、$\tan^2(\omega/2) = (1-c^2)/c^2$：

$$D(c) = \frac{1-c^2}{c^2} + 1 + k(2c^2-1) = \frac{1}{c^2} + 2kc^2 - k$$

$$\frac{W}{k^2} = \frac{1}{1/c^2 + 2kc^2 - k}$$

**★ 极值条件**：

$$\frac{dD}{dc} = -\frac{2}{c^3} + 4kc = 0 \implies c^4 = \frac{1}{2k} \implies c^* = (2k)^{-1/4}$$

$$\boxed{\omega^* = 2\arccos\big((2k)^{-1/4}\big)}$$

**内部极值存在的充要条件**：$c^* \le 1 \iff 2k \ge 1 \iff \boxed{k \ge 0.5}$

**数值验证**（1001 点扫描，$\omega \in (0,\pi)$）：

| $k$ | $c^*$ | $\omega^*$ | $W^*/k^2$ | 行为 |
|---|---|---|---|---|
| 0.5 | `1.000000` | `0.00°` | `0.666667` | 边界，$W$ 单调减 |
| **1.0** | `0.840896` | **`65.53°`** | `0.546918` | 内部极大 |
| **2.0** | `0.707107` | **`90.00°`** | `0.500000` | 内部极大 |
| 4.0 | `0.594604` | `107.03°` | `0.603553` | 内部极大 |

**解析极值与数值扫描完全一致** ✓

**端点行为**：

| $\omega$ | $c = \cos(\omega/2)$ | $D$ | $W/k^2$ |
|---|---|---|---|
| `0` | `1` | `1 + k` | **`1/(1+k)`**（有界） |
| `ω*` | `(2k)^(−1/4)` | `2√(2k) − k` | `1/(2√(2k) − k)` |
| `π` | `0` | `∞` | **`0`** |

**★ 权重呈带通型**（峰值在 $\omega^*$）：

| $\omega$ | $\cos\omega$ | $W$（$k=1$） | 相对峰值 |
|---|---|---|---|
| `0°` | `+1.000000` | `0.500000` | 91.4% |
| `30°` | `+0.866025` | `0.516043` | 94.4% |
| `45°` | `+0.707107` | `0.532289` | 97.3% |
| `60°` | `+0.500000` | `0.545455` | 99.7% |
| **`65.53°`** | `+0.414214` | **`0.546918`** | **100%** |
| `90°` | `+0.000000` | `0.500000` | 91.4% |
| `120°` | `−0.500000` | `0.285714` | 52.2% |
| `150°` | `−0.866025` | `0.071113` | 13.0% |
| `175°` | `−0.996195` | `0.001906` | 0.35% |

**★ 设计含义**（纠正旧结论的「低通」判断）：

| 频段 | 权重 | 设计意图 |
|---|---|---|
| **低频**（$\omega \to 0$） | `k²/(1+k)`（略低） | 分音数量少、能量集中 ⟹ 权重略低无妨 |
| **中频**（$\omega \approx \omega^*$） | **最大** | **音色主体** ⟹ 优先保证正交 |
| **高频**（$\omega \to \pi$） | **`→ 0`** | 分音数量多 ⟹ 允许不正交（节省运算） |

**⟹ $k$ 是「音色主体频段」的选择参数**：$k=1$ ⟹ $\omega^* = 65.5°$；$k=2$ ⟹ $90°$；$k=4$ ⟹ $107°$。

**复现脚本**：

```python
import numpy as np

def weight(w, k):
    return k*k / (np.tan(w/2)**2 + 1 + k*np.cos(w))

def omega_star(k):
    c = (2*k)**(-0.25)
    return 2*np.arccos(c) if c <= 1 else 0.0

for k in (0.5, 1.0, 2.0, 4.0):
    ws = np.linspace(0, np.pi, 200001)[1:-1]
    W = weight(ws, k) / k**2
    i = int(np.argmax(W))
    print("k=%.1f : 数值峰值 %.6f @ %.3f° ; 解析 ω* = %.3f°"
          % (k, W[i], np.degrees(ws[i]), np.degrees(omega_star(k))))
```

#### 3.1.11 加权 Gram-Schmidt 正交化【确证】

```c
// 加权内积 ⟨a, b⟩_W = Σ a[i]·W[i]·b[i]，W = 频率权重
void weighted_gram_schmidt(Voice* voices, int nvoices, const float* W, int n)
{
    // ── 第 0 个声部：缩放 + 归一化 ──
    float* dst = voices[0].data;
    for (int i = 0; i < n; ++i) dst[i] *= W[i];
    float acc = 0.0f;
    for (int i = 0; i < n; ++i) acc += dst[i] * dst[i] * W[i];
    assert(acc != 0.0f);                       // 归一化分母 0 ⟹ 断言
    voices[0].norm = 1.0f / acc;

    // ── 第 v 个声部：减去在先前声部上的投影 ──
    for (int v = 1; v < nvoices; ++v) {
        dst = voices[v].data;
        for (int p = 0; p < v; ++p) {
            const float* prev = voices[p].data;
            float num = 0.0f, den = 0.0f;
            for (int i = 0; i < n; ++i) {
                num += dst[i] * prev[i] * W[i];
                den += prev[i] * prev[i] * W[i];
            }
            assert(den != 0.0f);               // 投影分母 0 ⟹ 断言
            const float coef = num / den;
            for (int i = 0; i < n; ++i) dst[i] -= coef * prev[i];
        }
    }
}
```

**设计意图**【推导】：多声部（共鸣、延音、不同触键强度）的分音向量存在**相关性**，直接叠加会产生**串扰**。先用频率相关权重 $W$ 量化「哪些分音对听感更重要」，再在该加权度量下正交化，使各声部的贡献**互不相关**。

**★ 这解决了三个长期开放项**：权重的输出去向、权重数组的含义、声部数组头的含义。

#### 3.1.12 分音裁剪 —— 自适应 CPU 优化【确证】

**逐分音能量估计**：

$$e[i] = \big((D[i] - C[i]\cdot G[i])\cdot H[i]\big)^2 + \left(\frac{C[i]\cdot G[i] + D[i]}{2}\right)^2$$

其中 $C[i] = y[n-2]$、$D[i] = y[n-1]$（状态缓冲区），$G[i]$、$H[i]$ 是逐分音系数。

**★ 数学含义**【推导】：$C\cdot G + D$ 是外推的下一个采样值，$(C\cdot G + D)/2$ 是**均值（DC 分量）**，$(D - C\cdot G)\cdot H$ 是**差分（AC 分量）**。$e = \text{均值}^2 + \text{差分}^2$ 是**解析信号的模平方**，即该分音的**瞬时能量**。

**裁剪主循环**：

```c
const float thr2 = (owner->amp_threshold) * (owner->amp_threshold);
if (min_i e[i] < thr2) {
    for (Block* blk = blocks; blk < blocks_end; ++blk) {
        for (int i = blk->start; i < blk->start + blk->cur_count; ) {
            if (e[i] <= thr2) {
                const int last = blk->start + blk->cur_count - 1;
                blk->cur_count--;                    // 当前分音数减 1
                // ★ 把 last 分音的数据搬到 i（13 个逐分音数组同步）
                sync_partial(sgen, blk->start, last);
                --i;                                  // 重扫同一位置
            } else {
                ++i;
            }
        }
    }
}
```

**裁剪时必须同步的 13 个逐分音数组**【确证】：

| 数组 | 方式 | 条件 |
|---|---|---|
| 能量 | 搬移 + 清零尾部 | 无 |
| 状态 C / D | 搬移 | 无 |
| 衰减率输入 / 分组内差分 / 增益 / 偏移 / 权重 ×2 | **swap** | 无 |
| $\cos\omega$ | 搬移 | 无 |
| $\sin\omega$ | 搬移 | `exc == 1` 或权重启用 |
| 初始复振幅 X / Z | **swap** | `exc == 1` |

**★ 这解释了「目标分音数」与「当前分音数」的分离**：目标数是分配容量，当前数是实际活跃分音数 —— 裁剪时缩短当前数。

**阈值与 denormal 的关系**【推导】：这两套阈值是同一个物理量的两个表达 —— 分音能量低于 $10^{-18}$ 时 float32 运算已接近 denormal 区，继续保留该分音没有意义，直接裁掉更省 CPU。

#### 3.1.13 R 的二次软钳位（C¹ 连续）【确证】

```c
// R = 衰减半径；B = 下界，C = 上界，A/D = 增益参数，Roff = 偏移
float soft_clamp_R(float R, float A, float B, float C, float D, float Roff)
{
    const float slope = -1.0f / fmaxf(C - B, 1e-5f);

    if (R < B)  return A * D + Roff;                          // 常数
    if (R >= C) return R;                                     // 不变

    // B ≤ R < C ⟹ 二次过渡
    const float t = (R - C) * slope;                          // t ∈ (0, 1]
    return (t*t*(A - 1.0f) + 1.0f) * D + Roff;
}
```

**C¹ 连续性验证**：

| 边界 | $t$ | 结果 | 与邻段比较 |
|---|---|---|---|
| $R = C$ | $t = 0$ | $1\cdot D + \text{Roff}$ | 上段 $R=C$ 时为 $C$ ⟹ **需 $D + \text{Roff} = C$** |
| $R = B$ | $t = 1$ | $(A - 1 + 1)\cdot D + \text{Roff} = A\cdot D + \text{Roff}$ | 下段为 $A\cdot D + \text{Roff}$ ✓ **完全一致** |

**斜率 $-1/\max(C-B, 10^{-5})$** ⟹ 防止 $C = B$ 时除零。

**设计意图**【推导】：硬钳位会在 $R = B$ 处产生**导数不连续**，在音频中表现为可闻的突变。二次过渡保证值与一阶导数都连续 ⟹ 平滑的增益变化。

#### 3.1.14 denormal 无分支 SIMD 选择【确证】

```c
// out = (|v| <= thr) ? thr : v —— 完全无分支
__m128 denormal_flush(__m128 v, __m128 thr)
{
    const __m128 mask = abs_ps(v);              // andps 0x7FFFFFFF
    const __m128 cmp  = cmple_ps(mask, thr);    // |v| <= thr ?
    return or_ps(andnot_ps(cmp, v),             // v & ~cmp
                 and_ps(cmp, thr));             // thr & cmp
}
```

**★ 五条指令完成选择**：无分支、无查表、无跳转。同一技巧在 §1.1.4（NaN 检测）、§1.2.12（`is_finite`）、§3.1.4（denormal 冲刷）中反复出现 —— **「无分支」是引擎的全局设计原则**。

#### 3.1.15 AVX 衰减与激励内核【确证】

**衰减内核**：

```c
// A[g]' = (A[g]·cA + B[g])·cB
// B[g]' = (B[g]·cA + A[g]')·cB     ← 用的是新 A[g]'
// y     = A[g] + B[g]              ← 跨组求和
```

**★ 单向耦合链**：$B[n+1]$ 依赖 $A[n+1]$（新值），$A[n+1]$ 依赖 $B[n]$（旧值）。

**激励内核 = 衰减递归 + 2 抽头 FIR**：

```c
// A[g]' = (A[g]·cA + B[g])·cB + (x[t-1]·cD + x[t]·cC)
// B[g]' = (B[g]·cA + A[g]')·cB + (x[t+1]·cC + x[t]·cD)
// y[t]  += A[g]；y[t+1] += B[g]           ← 累加旧状态
```

**★ `e(t)` 与 `e(t+1)` 的系数顺序相反（`cD`/`cC` vs `cC`/`cD`）—— 旋转投影的共轭对称性**【确证】。

**★ `cC` 对应 $g_0 = Z$；`cD` 对应 $g_1 = R(X\sin\omega - Z\cos\omega)$**【确证】。

**结构性差异**：

| 要素 | 衰减 | 激励 |
|---|---|---|
| 组步长 | **2** | **1** |
| 帧步长 | **4** | **2** |
| 系数数组 | 1 个 | **2 个**（递归 + 激励） |
| 激励输入 | 无 | 广播标量 |
| 输出解交织 | 4 路 | **8 路** |

**★ 回答「激励内核只处理 1 组」**：激励信号 $x[t]$ 是**标量**（广播到 8 路），每个组用不同的激励系数 ⟹ **每组必须独立处理**；衰减内核无外部输入，可以一次处理 2 组并跨组求和。

**★ 关键顺序**【确证】：先累加旧状态（`acc[t] += a0`），再算新状态 ⟹ 输出 $y[n] = A[n]$（而非 $A[n+1]$），**无额外延迟**。

#### 3.1.16 内核分派与断言【确证】

```c
void render_block(SGen* sgen, float* out, uint n, uint64 frames, int start, int end)
{
    const uint ngroups = (end - start + 3) >> 2;
    if (ngroups == 0) assert_fail();               // 断言：空区间
    flush_denormals(sgen->C, sgen->D, ngroups);

    if (sgen->impl_flag == 0) {
        // ── FPU 实现 ──
        decay_fpu(sgen->C, sgen->D, sgen->A, ngroups);
    } else if (sgen->avx_flag == 0) {
        // ── SSE（每组 4 分音）──
        decay_sse(sgen->C, sgen->D, sgen->A, ngroups);
    } else {
        // ── AVX（每组 8 分音）──
        if (((uintptr_t)(sgen->A | sgen->D | sgen->C | out) & 0x1F) != 0)
            assert_fail();                          // ★ 断言：要求 32 字节对齐
        decay_avx(sgen->C, sgen->D, sgen->A, ngroups);
    }
}
```

**★ 32 字节对齐断言是 AVX 变体存在的直接证据**（SSE 只需 16 B 对齐）。

**★ 死代码**：FPU 分支在活跃构建中不可达 —— 工厂硬编码只创建 SSE 实现（见 §4.1）。它保留了基类模板的 FPU 回退路径，实现是 4 路 SoA + 标量寄存器 + **并行两步超前系数**（`c1²+c0`、`c1·c0` 预计算，使 $y[n]$ 与 $y[n+1]$ 从同样两个旧值并行算出）—— 这个技巧在活跃代码里没有出现。

**零激励快路径**【确证】：`tick()` 中 `exc_a == 0 && exc_b == 0` 时跳过 B 缓冲区，每分音每采样从 4 次乘加降到 2 次 —— 音符释放后的长尾衰减阶段**提速 2×**。

**FPU_std 与 FPU_fast 的差异**（都是死代码）：

| | `FPU_std` | `FPU_fast` |
|---|---|---|
| 系数索引 | 泛化 `+0xE4` 公式（读 5 次） | 硬编码 AoS（读 0 次） |
| 采样/迭代 | 1 | **2** |
| 累加器 | 1 | **2** |
| 循环顺序 | **采样外 / 分音内** | **采样外 / 分音内** |
| SSE/AVX 循环顺序 | **分音外 / 采样内** | — |

**循环顺序相反的原因**【推导】：标量寄存器装不下 16 个 float 状态，每采样流一遍 `C`/`D`；8 分音 × 2 状态 = 16 float 可常驻向量寄存器，跨采样复用。

---

### 3.2 音高系统【确证】

#### 3.2.1 十二平均律

$$f(n) = 440.0 \times 2^{(n - 69)/12}$$

| MIDI | 音名 | 频率 |
|---|---|---|
| 0 | C−1 | 8.176 Hz |
| 21 | A0 | 27.500 Hz |
| **69** | **A4** | **440.000 Hz** |
| 108 | C8 | 4186.009 Hz |
| 127 | G9 | 12543.854 Hz |

**A4 = 440 Hz 是用户可调参数**（不是硬编码常量）—— 注册为标量属性，默认值 440.0，标志位 0x3F。这支持巴洛克调律（415 Hz）、乐团标准（442 Hz）等。

#### 3.2.2 音域扩展

MIDI 范围 **−12 .. 128**（141 个半音），比标准 MIDI 0..127 上下各扩展 12 个半音：

```c
// 音域边界计算
const float f_low  = exp2f(-6.75f) * 440.0f;          // =   4.0879 Hz  ⟹ MIDI -12
const float f_high = exp2f(59.0f/12.0f) * 440.0f - 1.0f;  // = 13288.75 Hz  ⟹ MIDI 128
```

**推导验证**：

$$\text{MIDI } n \text{ 的八度偏移} = \frac{n - 69}{12}$$

$$n = -12: \quad \frac{-12 - 69}{12} = -\frac{81}{12} = -6.75 \ \checkmark$$

$$n = 128: \quad \frac{128 - 69}{12} = \frac{59}{12} = 4.9167 \ \checkmark$$

**为什么上界减 1.0？**【推导】上界作为数组索引/边界使用时，`-1.0` 保证**严格小于** ⟹ 避免越界。这是典型的「开区间上界」处理。

#### 3.2.3 微调分辨率

**1/48 半音**（`0.020833373f`）= 2.083 音分。

```c
const float fine_step = 1.0f / 48.0f;   // 0.020833373f
```

**可能用途**【推测】：
- 弯音（pitch bend）分辨率 ⟹ 48 步/半音
- 微调（fine tune）步长 ⟹ $2^{1/48} = 1.01454$
- 失谐（detune）量化 ⟹ 钢琴每个键的随机失谐

#### 3.2.4 完整音高架构

```
┌──────────────────────────────────────────────────────────┐
│  参数层：标量属性注册                                      │
│  └─ register_scalar(obj, type=6, default=440.0, flags=0x3F)│
│     ⟹ A4 = 440 Hz 用户可调（415 / 440 / 442 Hz）          │
└──────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────┐
│  音域层                                                  │
│  ├─ 键盘状态标记：key_list[] → state[idx] = 1              │
│  ├─ f_low  = exp2f(-6.75) × 440.0        =   4.0879 Hz    │
│  └─ f_high = exp2f(59/12) × 440.0 − 1.0  = 13288.75 Hz    │
│     ⟹ MIDI −12 .. 128（141 半音）                         │
└──────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────┐
│  频率层                                                  │
│  ├─ f(n) = 440.0 × 2^((n − 69)/12.0)   十二平均律          │
│  ├─ fine = 1/48 半音（2.083 音分）微调分辨率                │
│  └─ 常量：1.0 / 440.0 / 12.0 / 1/48 / 0.5               │
└──────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────┐
│  合成层                                                  │
│  ├─ powf(f/440.0, y)   音高归一化                          │
│  └─ out[i] = base × scale × i / 100.0   谐波序列            │
└──────────────────────────────────────────────────────────┘
```

#### 3.2.5 谐波序列生成【确证】

```c
// 线性谐波序列
for (int64_t i = 0; i < n; ++i)
    out[i] = base * scale * (float)i / 100.0f;
```

**语义**【推导】：`base × scale × i` 是第 $i$ 次谐波的频率（$i$ 倍频）；除以 `100.0` 是**百分比分母** —— 参数以「百分比」存储（`100.0f` 在 `.text` 中出现 73 次，遍布 60+ 个函数），此处把百分比转为小数。

---

### 3.3 极点/留数拟合模块

`ipdata_pole_adata` 是极点-留数（pole-residue）模型的参数容器，服务于频域合成。

#### 3.3.1 三向量容器【确证】

```c
struct ipdata_pole_adata {
    std::vector<float> A;   // 幅值向量
    std::vector<float> B;   // 位置向量（升序）
    std::vector<float> K;   // ID 分配向量
    // ...
};
```

**`B` 保持升序**（插入时有序化），这使得区间查找可用水位线优化。`K` 携带 ID 分配语义，与参数系统的 ID 机制联动。

#### 3.3.2 极点插值内核【确证】

插值内核有三种模式，与 §2.3.3 的曲线插值**同构**：

```c
float pole_interpolate(const ipdata_pole_adata* obj, float x, int j, int mode)
{
    // 三种模式由两个标志位选择
    if (obj->b4d == 0) {
        // ---- 线性 / 对数域 lerp ----
        const size_t i = find_interval(obj->B, x);
        const float t = (obj->b4c == 0)
            ? (x - B[i]) / (B[i+1] - B[i])                    // 线性
            : logf(x / B[i]) / logf(B[i+1] / B[i]);           // 对数域
        return (1.0f - t) * A[dim*i + j] + t * A[dim*(i+1) + j];
    }
    else {
        // ---- 几何插值 ----
        const size_t i = find_interval(obj->B, x);
        const float s = (x - B[i]) / (B[i+1] - B[i]);
        const float v0 = A[dim*i + j], v1 = A[dim*(i+1) + j];
        return v0 * powf(v1 / v0, s);
    }
}
```

**区间查找是线性扫描**（无二分）—— 极点数量通常在几十到几百量级，线性扫描的分支预测友好性优于二分。

#### 3.3.3 与矩阵库的连接

极点拟合需要**最小二乘求解**（超定方程组）⟹ 走 §1.2.2 的秩揭示 QR：

```
极点/留数拟合流程：
  1. 由目标频响构造超定方程组 A·x = b（复数，行主序）
  2. 秩揭示 QR ⟹ 自动确定数值秩 = 有效极点数
  3. 三角求解 R·x = Qᵀb ⟹ 极点与留数
  4. 结果写入 ipdata_pole_adata 的 A / B / K 三向量
```

**这解释了为何引擎不硬编码极点数** —— 秩揭示 QR 的秩就是模型阶数，随乐器数据自适应。

---

### 3.4 初等函数实现

引擎**不导入** `powf` / `pow` / `expf` / `logf` / `exp2f` —— 全部内部实现，fdlibm 风格。

#### 3.4.1 `powf` —— 查表 + 多项式【确证】

$$x^y = 2^{y \cdot \log_2 x}$$

**$\log_2 x$ 的计算**：设 $x = 2^m (1 + f)$，$f \in [\sqrt{1/2}, \sqrt{2})$：

$$\log_2 x = m + \log_2(1 + f)$$

$$\log_2(1+f) \approx L[j] - P(f), \qquad j = \text{尾数高 5 位}$$

其中 $L[j]$ 是 32 项查表，$P(f)$ 是低阶多项式。

```c
float powf_impl(float x, float y)
{
    // ---- 特殊值快速路径 ----
    const uint32_t xb = float_bits(x), yb = float_bits(y);
    const uint32_t ax = xb & 0x7FFFFFFF, ay = yb & 0x7FFFFFFF;

    if (ay >= 0x7F800000) goto special_y;     // |y| >= Inf
    if (ay <= 0x3F800000) goto special_y;     // |y| <= 1.0
    if (ax >= 0x7F800000) goto special_x;     // |x| >= Inf

    // ---- 指数分解（double 精度）----
    double xd = (double)x;

    // 提取 double 的指数与尾数高位
    const uint64_t xbits = double_bits(xd);
    const uint32_t j = (uint32_t)((xbits >> 44) + 1);   // ★ 右移 44 位
    const int      m = (int)((xbits >> 52) & 0x7FF) - 1023;

    // 构造 2^(m-1) 的近似并还原尾数
    const double two_m = reconstruct_exponent(j);
    const double f = xd / two_m - 1.0;        // f ∈ [√½, √2)

    // ---- log2(1+f)：查表 + 多项式 ----
    const double T = T_TABLE[j];              // log2 尾数表
    const double P = poly_log2(f);            // 低阶多项式
    const double log2_x = m * LOG2_E + L_TABLE[j] - f * T - P;

    // ---- 2^(y·log2x) ----
    double t = (double)y * log2_x;
    if (t >  UPPER_BOUND) goto overflow;
    if (t <= LOWER_BOUND) goto underflow;

    // 拆成 2^i · 2^(k/32)
    const double scaled = t * 0x1.0p32;
    const int32_t k = (int32_t)scaled;        // 取整
    const double frac = t - (double)k * 0x1.0p-32;
    return exp2_fraction(frac) * two_pow_int(k);
}
```

**识别特征**：

| 特征 | 值 | 含义 |
|---|---|---|
| 分段阈值 | `1.0625 = 17/16` | $f$ 的分段点 |
| 右移 44 位 | — | 提取 double 指数 + 尾数高位 |
| 指数域 `0x3FE` | 1022 | 构造 $2^{m-1}$ |
| 右移 52 位 | — | 纯指数 |
| 两次查表 | `T[j]` / `L[j]` | $\log_2$ 尾数表与修正表 |
| `cvtpd2dq` / `cvtdq2pd` | — | $2^k$ 分解的取整 |

**运行时数学加速分派**：`powf` 入口读取一个全局「数学加速等级」标志，非零时走另一实现路径。

#### 3.4.2 `exp2f`【确证】

```c
float exp2f_impl(float x)
{
    // 运行时数学加速分派
    if ((g_math_accel_level & 3) == 3)
        return exp2f_avx_path(x);            // AVX 加速路径

    // 提取 float 指数域做溢出预判
    const uint32_t xb = float_bits(x);
    const uint32_t e  = (xb >> 20) & 0x7FF;
    if (e >= 0x430)                          // 2^(1072-1023) = 2^49 ⟹ 溢出阈值
        goto overflow_path;

    // 内部用 double 计算（float 输入精度有限，double 中间态无损）
    const double xd = (double)x;
    // ... 标准 fdlibm 分解
}
```

**`0x430 = 1072`** ⟹ $2^{1072-1023} = 2^{49}$ ⟹ 溢出阈值。

#### 3.4.3 区间线性映射器 —— 奇对称递归【确证】

部分参数（声像、音高偏移）以 0 为中心，需要 $f(-x) = -f(x)$ 的**奇对称性**。直接线性映射跨零区间会破坏对称性，引擎用**递归**处理：

```c
// 区间线性映射：若区间跨零 ⟹ 镜像到正区间再递归
float map_range(float x, float srcMin, float srcMax, float dstMin, float dstMax)
{
    if (srcMin < 0.0f && srcMax > 0.0f) {
        // ★ 区间跨零 ⟹ 镜像：(min, max) → (−max, −min)，保持奇对称
        if (x < 0.0f) {
            const float v = map_range(-x, -srcMax, -srcMin, -dstMax, -dstMin);
            return -v;                       // f(−x) = −f(x)
        }
        // x >= 0 ⟹ 只映射正半区间
        return map_range(x, 0.0f, srcMax, 0.0f, dstMax);
    }
    // ── 正常区间：线性映射 + 端点外扩 ──
    const float t = (x - srcMin) / (srcMax - srcMin);
    return dstMin + t * (dstMax - dstMin);
}
```

**★ 为什么需要奇对称**【推导】：声像（pan）与音高偏移在 0 两侧应具有**镜像的听感**。若用单一线性映射跨零区间，正负两侧的斜率相同但**零点位置可能不在感知中心**。奇对称变换把问题化归到正区间 ⟹ 保证 $f(-x) = -f(x)$。

**区间端点外扩**：映射前把区间端点外扩到 `1.5` / `−1.5`（而非 `1.0` / `−1.0`）⟹ **【推导】** 给 clamp 留余量 ⟹ 避免边界值因舍入被截断。

#### 3.4.4 量化器的幂等性检查【确证】

```c
// 映射器被调用两次并比较结果
bool check_idempotent(Mapper* m, float x)
{
    const float y1 = m->map(x);
    const float y2 = m->map(y1);
    return (y1 == y2);                      // ★ map(map(x)) == map(x)
}
```

**设计意图**【推导】：**运行时健康检查** —— 若映射不幂等，说明映射器配置病态（如 clamp 边界与映射区间冲突）。`flag` 传给映射器后触发不同分支 ⟹ 用于诊断模式或降级路径。

**★ 三层幂等/往返校验体系**（汇总）：

| 层 | 校验 | 位置 |
|---|---|---|
| 量化可逆 | `decode(encode(v)) == v` | 参数对象 `selfCheck()` |
| 映射可逆 | `map(inverseMap(v)) == v` | 插值器 `selfCheck()` |
| 映射幂等 | `map(map(x)) == map(x)` | 映射器诊断 |

#### 3.4.5 `uint64 → float` 的精确转换技巧【确证 ★可复用】

`cvtsi2ss` 只接受**有符号** int64。对 `uint64` 值 $u \ge 2^{63}$：

```c
// uint64 → float（精确舍入）
float uint64_to_float(uint64_t u)
{
    if ((int64_t)u >= 0)
        return (float)(int64_t)u;              // 最高位为 0 ⟹ 直接转换

    // u >= 2^63 ⟹ 需要技巧
    const uint64_t half = u >> 1;              // u >> 1
    const uint64_t lsb  = u & 1;               // ★ 保留最低位
    const uint64_t tmp  = half | lsb;          // (u >> 1) | (u & 1)  ∈ [0, 2^63)
    return (float)(int64_t)tmp * 2.0f;         // ×2 补偿
}
```

**原理**：$(u \gg 1) \mid (u \mathbin{\&} 1) \in [0, 2^{63})$ ⟹ 可用 int64 表示；转换后 $\times 2$ 还原。**保留最低位**避免 `u >> 1` 丢失精度 ⟹ 精确舍入。

这是编译器的标准生成模式，可用于批量识别 `size_t` 转 `float` 的位置。

---

### 3.5 频域合成内核

频域路径把「物理模型参数 → 滤波器系数」的完整逻辑集中在一个模块（引擎中最大的单一源文件）。

#### 3.5.1 九种标准下采样比【确证】

```c
// 量化到最近的标准比；只支持 9 种
static const int32_t RATIO_TBL[9][2] = {
    {1, 1},     // 1.0      44100
    {3, 2},     // 0.6667   29400  ← 唯一的非 1/n 比值
    {2, 1},     // 0.5      22050
    {3, 1},     // 0.3333   14700
    {4, 1},     // 0.25     11025
    {5, 1},     // 0.2       8820
    {8, 1},     // 0.125     5512
    {12, 1},    // 0.0833    3675
    {16, 1},    // 0.0625    2756
};

float compute_phase_inc(Context* ctx)
{
    void* b = ctx->vtable[2](ctx);
    const int32_t sr = *(int32_t*)b;                    // 内部采样率
    const float   x  = *(float*)((char*)b + 0x10);      // 目标采样率基数
    const int k = quantize_to_standard_ratio(x / sr);
    assert(k < 9);
    return RATIO_TBL[k][1] * x / RATIO_TBL[k][0];
}
```

**★ 反推设计意图**【推导】：分母全部 $\le 16$ 的小整数 ⟹ 滤波器抽头数、缓冲区大小、FFT 点数都可以是**整数**，无需通用重采样器。代价是**任意请求比率被吸附到最近整数比** ⟹ 实际输出采样率会偏离用户请求值，换来确定性的计算成本与音质。

`2/3`（k=1）是唯一的非 `1/n` 比值，对应 44.1k→29.4k 的折中档。

#### 3.5.2 抗混叠上限【确证】

```c
const float phase_inc = compute_phase_inc(ctx);
const float aa_limit  = 0.25f * phase_inc;     // ★ 采样率的 1/4 = 奈奎斯特的一半
```

**这是频域合成路径的抗混叠硬上限** —— 所有谐波频率被钳位到 `aa_limit` 以下。

#### 3.5.3 随机相位 —— 用整数倍 2π 替代 fmod【确证】

```c
// xorshift128 状态
uint32_t s0 = 0x000004BC, s1 = 0x66DB7C45, s2 = 0x4DAF1F9A, s3 = 0xFA4D90CB;

for (float* p = vec.begin; p != vec.end; ++p) {
    const uint32_t t = s0 ^ (s0 << 11);
    s0 = s1; s1 = s2; s2 = s3;
    s3 = s3 ^ (s3 >> 19) ^ t ^ (t >> 8);
    // ★ r × 20π ∈ [−10π, 10π)
    *p = (float)((double)((float)s3 * 2.3283064365386963e-10f - 0.5f) * 20.0 * M_PI);
}
```

**★ 反推设计意图**【推导】：$r \times 20\pi \in [-10\pi, 10\pi)$，而 $20\pi = 10 \times 2\pi$ 是 $2\pi$ 的**整数倍** ⟹ $\bmod 2\pi$ 后在 $[-\pi, \pi)$ 上**均匀分布**。这等价于直接生成均匀随机相位，却省掉了昂贵的 `fmod` —— 「**用整数倍 2π 的线性拉伸替代模运算**」。

**为什么随机相位**【推导】：多谐波叠加时，若所有谐波相位一致，波形会出现峰值叠加（高波峰因数）。随机相位使各谐波的能量在时间上均匀分布 ⟹ 降低波峰因数 ⟹ 减少削波。

#### 3.5.4 分段线性重映射【确证】

$$k_c = \operatorname{clamp}(k, -1, 1), \qquad v = \operatorname{clamp}((k_c+1)x,\ 0,\ 2)$$

$$f(x,k) = \begin{cases} x, & k = 0 \\[3pt] 2(k_c+1)\cdot v, & k_c < 0 \\[3pt] 2(k_c-\tfrac12)(x-v)+v, & 0 \le k_c < \tfrac12 \\[3pt] v, & k_c \ge \tfrac12 \end{cases}$$

**三段语义**【确证】：

| $k_c$ 范围 | 行为 |
|---|---|
| $k_c < 0$ | **衰减**（$k_c = -1$ 时为 0） |
| $0 \le k_c < 0.5$ | **过渡** |
| $k_c \ge 0.5$ | **纯增益 + 软饱和** |

**$v = (k_c+1)\cdot x$ 是增益缩放**：$k_c \in [-1, 1]$ ⟹ 增益 $\in [0, 2]$。

**设计意图**【推导】：一个参数 $k$ 同时控制「衰减 ↔ 增益」与「线性 ↔ 饱和」，四段公式覆盖全部组合。软饱和段（$k_c \ge 0.5$）用 `v` 替代 `x` ⟹ 超出部分被压缩 ⟹ 避免硬削波。

#### 3.5.5 频域合成阶段流程【确证】

```
阶段 0   系数表遍历 / 查表插值 / 归一化 / 钳位 / std::sort
阶段 A–E dB 映射 / 能量归一化 / Winsorization / xorshift 相位
         ↓
         四组各 5 个 ipdata_pole_adata 权重插值
         ↓
         分段线性重映射
```

**阶段 0e 的排序**【确证】：`std::sort(idx, idx+n, [&](int a, int b){ return keys[a] < keys[b]; })` —— MSVC introsort 三段式：

| 阶段 | 条件 | 算法 |
|---|---|---|
| 1 | `bytes > 0x80 && depth > 0` | 快速排序 |
| 2 | `depth <= 0` | 堆排序 |
| 3 | `bytes <= 0x80` | 插入排序 |

**深度递减**：`depth = (depth>>2) + (depth>>1) = 0.75·depth`。

**阶段 E 的 Winsorization**【推导】：把极端值钳位到百分位 ⟹ 防止个别异常谐波主导合成结果。

---

### 3.6 渲染主循环

#### 3.6.1 两台合成器的角色【确证】

| 合成器 | 用途 |
|---|---|
| **#1**（主） | **主分音生成器** —— 累加全部块的当前分音数得总分音数，用于定位最后一个分音做失控检查 |
| **#2**（辅助） | **辅助生成器** —— 当前分音数总和 == 0（所有块静默）是**音符可释放**的条件之一 |

#### 3.6.2 失控检测【确证】

```c
// 对最后一个分音做有限性与幅度检查
const float last = sgen1->state[total_partials - 1];
if (!isfinite(last))  trigger_out_of_control();     // NaN / Inf
if (fabsf(last) >= (owner->strict ? 100.0f : 1000.0f))
    trigger_out_of_control();

// 触发：打印诊断 + 断点异常
void trigger_out_of_control(Owner* owner)
{
    print_diagnostics(owner);                       // 13 个内部参数
    __debugbreak();                                 // swi(3)
}
```

**★ 诊断字符串暴露 13 个内部参数名**【确证】：

| 名字 | 类型 | 语义 |
|---|---|---|
| `p=%d` | i32 | 参数索引 |
| `isd=%d` | u8 | 标志 |
| `dz=%g` | f32 | 衰减相关 |
| `dr=%g` | f32 | 衰减率 |
| `pf=%d` | u8 | 标志 |
| `kn=%d` | i32 | **键号（key number）** |
| `lm=%d` | i32 | 限制 |
| `mc=%d` | i32 | 模式 |
| `ve=%g` | f32 | **力度（velocity）** |
| `a=%g` | f32 | **幅度（amplitude）** |
| **`p=%g`** | f32 | **激励增益 X**（官方内部名） |
| `fn=%d` | i32 | 函数号 |
| `rp=%d` | u8 | 重复标志 |

#### 3.6.3 逐分音数组的写入方【确证】

```c
// 用浮点索引表从源对象查表填充
for (BlockDesc* bd = blocks; ; ++bd) {
    const int32_t start = bd->start;
    const int32_t end   = bd->len + start;
    if (start >= end) continue;

    const float* seq = g->seq_table;              // 块内位置 i → 分音索引 k（float）
    for (int i = start; i < end; ++i) {
        const int32_t k = (int32_t)seq[i];        // 截断（cvttss2si）
        const uint32_t q = (uint32_t)k / bc->n1;  // 分组商
        assert(k < bc->capacity);

        const float coef = bc->data[k];           // 分音 k 的系数
        g->R_input[i] = coef;

        // 分组内差分：与组内首个分音的差
        if (q >= bc->lo && q < bc->hi) {
            g->group_diff[i] = 0.0f;              // 落在 [lo, hi) 的组不做差分
        } else {
            g->group_diff[i] = coef - bc->data[q * bc->n1];
        }
    }
}
```

**★ 完整数据流**：

| 步骤 | 操作 | 源 | 目标 |
|---|---|---|---|
| ① | `k = (int32)seq_table[i]` | 序号表 | — |
| ② | `q = k / n1` | 分组大小 | — |
| ③ | `coef = data[k]` | 源数组 | — |
| ④ | `R_input[i] = coef` | — | 衰减率输入 |
| ⑤ | `group_diff[i] = (q∈[lo,hi)) ? 0 : coef − data[q·n1]` | — | 分组内差分 |

**★ 序号表的小数部分**【推导】：用于亚分音插值权重（截断只取整数部分）⟹ 支持**亚分音分辨率**的调制。

#### 3.6.4 指数参数斜坡【确证】

```c
// 参数的指数插值（每帧平滑）
owner->param_ramp = powf(new_target / old_value,
                          1e-5f * partial_count * k / rate);
```

**设计意图**【推导】：线性斜坡在跨越多个数量级的参数上会产生不均匀的感知变化。指数斜坡（每帧乘固定因子）使**相对变化率恒定** ⟹ 听感上平滑。

#### 3.6.5 缓冲区清单【确证】

**16 个缓冲区 + 2 个元素数组**（由析构函数枚举）：

| 偏移 | 语义 |
|---|---|
| `+0x20` | 衰减率输入 R |
| `+0x48` | R 偏移 |
| `+0x70` | $\cos\omega$ |
| `+0x98` | $\sin\omega$ |
| `+0xC0` | 状态相关 |
| `+0xE8` | 状态相关 |
| `+0x110` | 能量 |
| `+0x138` | **X**（初始复振幅实部，内部名 `p`） |
| `+0x160` | **Z**（初始复振幅虚部） |
| `+0x188` | 增益 |
| `+0x1B0` | 分组内差分 |
| `+0x6C8` | **频率权重输出** |
| `+0x6F0` | 辅助 |
| `+0x788` | 首次渲染填充区 |
| `+0x7B8` | 首次渲染填充区 |
| `+0x1E0` | 3 × 0x28 元素数组 |
| `+0x268` | 10 × 0x70 元素数组 |

**★ 关键澄清**【确证，纠正旧结论】：`X`（`+0x138`）与 `Z`（`+0x160`）是**缓冲区（指针）而非标量** —— $g_1 = R(X\sin\omega - Z\cos\omega)$ 里的 $X$、$Z$ 是**按分音索引取的元素**。

#### 3.6.6 SIMD 向量描述符【确证】

```c
struct SimdVector {
    size_t count;         // +0x00  元素数（必须 16 对齐）
    float*  data;         // +0x08  数据指针
    size_t groups;        // +0x10  (data+3) >> 2
    size_t groups2;       // +0x18  同上
    size_t pad;           // +0x20
};
```

**★ 要求 `count & 0xF == 0`** ⟹ 元素数 16 对齐 ⟹ 对应 AVX 的 8 float × 2 组。

---

## 4. 运行时基础设施

### 4.1 SIMD 分派与 CPU 检测

#### 4.1.1 数学库 SIMD 级别【确证】

一个全局变量控制数学库的 SIMD 级别：

```c
// 运行时数学加速等级
extern int g_math_simd_level;    // 0 = 标量, 3 = AVX2
```

由 `cpuid` + `xgetbv` 检测写入 —— `xgetbv` 检查操作系统是否实际启用了 AVX 状态保存（CPU 支持但 OS 未启用时 AVX 不可用）。

#### 4.1.2 CPU 能力五级枚举【确证】

| 级别 | 指令集 |
|---|---|
| 1 | SSE2 |
| 2 | SSE4.2 |
| 3 | AVX |
| 5 | AVX2 |
| 6 | AVX-512 |

**级别 4 的语义未还原** —— 枚举中跳过 4，可能对应 AVX2 的某个子集（如 FMA3），或历史遗留的空档。

#### 4.1.3 CPU 信息结构【确证】

```c
struct CpuInfo {
    uint64_t disable_mask;   // +0x00  禁用掩码（磁盘值全 1 ⟹ 不禁用任何特性）
    uint64_t level;          // +0x08  lo = 实际级别, hi = 期望级别
    uint64_t enable_flags;   // +0x10  lo = 启用标志, hi = 掩码
    uint64_t mask_a;         // +0x18  0x80000
    uint64_t mask_b;         // +0x20  0x2000000
};
```

**磁盘值**：禁用掩码 `0xFFFFFFFFFFFFFFFF`（全 1 ⟹ 不禁用任何特性）、级别 `lo = 1`（**SSE2 基线**）、`hi = 2`。

#### 4.1.4 初始化链与当前状态【确证】

引擎有一套 CPU 初始化函数表（19 槽 / 13 个有效指针），由批量初始化器遍历调用。**当前镜像中该初始化链被三重破坏**：

```
批量初始化器（遍历函数指针表）—— 静态不可达
   └─ 13 个 CPU/SIMD 初始化函数 —— 全部不可达

通用检测入口 —— 静态不可达
   └─ CPU 检测顶层 —— 唯一调用者不可达
        └─ 11 个下游检测函数 —— 实质不可达

静态初始化段 —— 无任何引用者
```

**后果**【推导】：13 个初始化函数不被调用 ⟹ SIMD 级别停留在磁盘值 `1` ⟹ **引擎以 SSE2 基线运行**。这是**性能降级但功能正常**的状态。

**批量初始化器的表遍历被篡改**【确证】：其区间上界指针与起点指针**同址**，导致 `do-while` 循环恰好执行 1 次且遇到 `NULL`，不调用任何函数。判据是上界与起点的偏移差**恰好等于表长**（152 字节 = 19 槽 × 8），巧合概率极低。

---

### 4.2 API 虚拟化层

引擎不直接依赖具体的系统 DLL，而是通过一张**延迟绑定表**在运行时解析 API。

#### 4.2.1 延迟绑定表【确证】

32 个槽位，磁盘上全 0，运行时填充。**槽位三态**：

| 值 | 语义 | 行为 |
|---|---|---|
| `NULL` | 未初始化（磁盘原值） | 触发延迟解析 |
| `-1` | **解析失败标记** | 返回 `NULL`，调用者走降级路径 |
| 有效指针 | 已解析 | 直接使用 |

**`-1` 的意义**【确证】：若解析失败时写 `NULL`，每次调用都会重试解析（昂贵的 `LoadLibrary` + `GetProcAddress`）。写 `-1` 避免重复解析开销。

#### 4.2.2 两种使用模式【确证】

**解析器型**（带三态检查）：

```c
void* resolve_slot_1(void)
{
    void* p = g_fptable[1];
    if (p == (void*)-1) return NULL;            // 解析失败 ⟹ 返回 0
    if (p != NULL)      return p;               // 已解析 ⟹ 返回指针

    // 首次调用 ⟹ 延迟解析
    return resolve_and_cache(/*slot=*/1,
                             /*apiName=*/"CompareStringEx",
                             &g_modidx_1, &g_modidx_1 + 1);
}
```

**转发 thunk 型**（无检查）：

```c
// 6 字节的尾调用 thunk
void forward_slot_3(...)
{
    void* p = g_fptable[3];
    goto p;                                     // ★ 无 NULL / -1 检查
}
```

转发 thunk 要求槽位**在初始化时已被填充** —— 存在「预初始化」机制。

#### 4.2.3 解析与缓存流程【确证】

```c
// 批量解析：填充 fptable[slot]
void resolve_and_cache(int slot, const char* apiName,
                       const int32_t* modIdxBegin, const int32_t* modIdxEnd)
{
    void* fn = NULL;

    for (const int32_t* p = modIdxBegin; p != modIdxEnd; ++p) {
        const int32_t idx = *p;                  // 模块索引

        HMODULE h = g_module_cache[idx];        // 表 A：模块句柄缓存
        if (h == NULL) {
            // ---- 未加载 ⟹ 解析 ----
            const wchar_t* name = g_module_names[idx];   // 表 B：模块名

            h = LoadLibraryExW(name, NULL, LOAD_LIBRARY_SEARCH_SYSTEM32);

            if (h == NULL && GetLastError() == ERROR_INVALID_PARAMETER) {
                // ★ 旧系统不支持 LOAD_LIBRARY_SEARCH_SYSTEM32
                // ★ api-ms-* / ext-ms-* 是 Win8+ 虚拟 DLL，旧系统上不存在
                // ★ ⟹ 跳过无效的 LoadLibraryW 重试
                if (wcsncmp(name, L"api-ms-", 7) == 0) goto mark_failed;
                if (wcsncmp(name, L"ext-ms-", 7) == 0) goto mark_failed;

                // ★ 真实 DLL ⟹ 降级重试
                h = LoadLibraryW(name);
                if (h == NULL) goto mark_failed;
            }
            else if (h == NULL) {
                goto mark_failed;
            }

            // 原子写入表 A（xchg 隐含 LOCK）
            HMODULE old = InterlockedExchange(&g_module_cache[idx], h);
            if (old != NULL) FreeLibrary(h);    // 竞态：其他线程已加载
        }
        else if (h == (HMODULE)-1) {
            continue;                           // 已标记失败 ⟹ 跳过
        }

        fn = GetProcAddress(h, apiName);
        if (fn != NULL) break;                  // ★ 取第一个成功的
        continue;

    mark_failed:
        g_module_cache[idx] = (HMODULE)-1;      // ★ 写入 -1
        continue;
    }

    // ---- 填充 fptable[slot]：写一次后锁定 ----
    DWORD old_prot;
    VirtualProtect(g_fptable, 256, PAGE_READWRITE, &old_prot);
    g_fptable[slot] = (fn == NULL) ? (void*)-1 : fn;    // ★ 原子写入
    VirtualProtect(g_fptable, 256, PAGE_READONLY, &old_prot);
}
```

#### 4.2.4 模块表【确证】

**表 A**（模块句柄缓存）：BSS 区，磁盘无数据，运行时填充。三态：`NULL` / `-1` / 有效 `HMODULE`。用 `xchg` 原子写入。

**表 B**（模块名表，23 项）：只读数据区，宽字符。

| 索引 | 模块名 |
|---|---|
| 0 | `api-ms-win-core-datetime-l1-1-1` |
| 1 | `api-ms-win-core-fibers-l1-1-2` |
| 2 | `api-ms-win-core-file-l1-2-4` |
| 3 | `api-ms-win-core-file-l1-2-2` |
| 4 | `api-ms-win-core-file-l2-1-4` |
| 5 | `api-ms-win-core-localization-l1-2-1` |
| 6 | `api-ms-win-core-localization-obsolete-l1-2-0` |
| 7 | `api-ms-win-core-processthreads-l1-1-2` |
| 8 | `api-ms-win-core-string-l1-1-0` |
| 9 | `api-ms-win-core-synch-l1-2-0` |
| 10 | `api-ms-win-core-sysinfo-l1-2-1` |
| 11 | `api-ms-win-core-winrt-l1-1-0` |
| 12 | `api-ms-win-core-xstate-l2-1-0` |
| 13 | `api-ms-win-rtcore-ntuser-window-l1-1-0` |
| 14 | `api-ms-win-security-systemfunctions-l1-1-0` |
| 15 | `ext-ms-win-ntuser-dialogbox-l1-1-0` |
| 16 | `ext-ms-win-ntuser-windowstation-l1-1-0` |
| 17 | `advapi32` |
| 18 | `kernel32` |
| 19 | `kernelbase` |
| 20 | `ntdll` |
| 21 | `api-ms-win-appmodel-runtime-l1-1-2` |
| 22 | `user32` |

**统计**：16 个 `api-ms-*` + 2 个 `ext-ms-*` + 5 个真实 DLL。

#### 4.2.5 API 描述符【确证】

```c
struct ApiDescriptor {
    int32_t modIdx[2];    // 两个候选模块索引（主模块 + 后备）
    char    apiName[];    // API 名（ANSI）
};
```

**双模块回退机制**【推导】：第二个索引多数为 18（`kernel32`）—— 若主模块（通常是 `api-ms-win-core-*`）加载失败，回退到 `kernel32`。

#### 4.2.6 双重前缀检查的逻辑【确证】

```c
// 旧系统上 LOAD_LIBRARY_SEARCH_SYSTEM32 不支持（ERROR_INVALID_PARAMETER = 87）
// 此时判断是否值得降级重试：

if (wcsncmp(name, L"api-ms-", 7) == 0) goto mark_failed;
if (wcsncmp(name, L"ext-ms-", 7) == 0) goto mark_failed;

h = LoadLibraryW(name);      // 真实 DLL ⟹ 降级重试
```

**这是正确的优化，不是缺陷**【推导】：`api-ms-*` / `ext-ms-*` 是 Windows 8+ 的虚拟 DLL，在 Windows 7 上**不存在** ⟹ `LoadLibraryW` 重试必然失败 ⟹ 跳过是正确优化。真实 DLL（`advapi32` / `kernel32` / `kernelbase` / `ntdll` / `user32`）不匹配前缀 ⟹ 降级重试 ⟹ 逻辑自洽。

**`87 - 80 = 7` 的巧合**：前缀长度 7 恰好等于 `ERROR_INVALID_PARAMETER (87) - 80`。这是编译期常量折叠的结果，不是运行时计算。

#### 4.2.7 写后锁定的设计意图【推导】

`VirtualProtect` 两次切换（`PAGE_READWRITE` ⟹ 写入 ⟹ `PAGE_READONLY`）表明 `.fptable` 段在设计上**写一次后锁定**。这防止运行时代码被其他线程或外部代码修改 —— 自修改表的典型保护模式。

---

### 4.3 间接调用混淆框架

引擎对静态反编译器做了一套**系统性的调用图混淆**。它由三部分组成。

#### 4.3.1 目标拆解与配方函数【确证】

```
9 项 × 32 B 只读常量表（存于 .text 段，EXEC|READ ⟹ 编译期常量）
  +0x00  A（8 B 标签）
  +0x08  B（4 B 标签）
  +0x0C  D（4 B 偏移）
  +0x18  C（8 B 基址）
9 个配方函数，各自用不同的 C ± k·D 公式算出调用目标
```

| 项 | 公式 | 目标 |
|---|---|---|
| 0 | `C − 8D` | 函数入口 + 0x410（**函数内部**） |
| 1 | `C + 8D` | ✓ 精确命中函数入口 |
| 2 | `C + 2D` | ✓ |
| 3 / 4 / 6 / 8 | 复合 | — |
| 5 | `C − 2D` | ✓ 精确命中函数入口 |
| 7 | `C − 2D − 4` | ✓ 精确命中函数入口 |

**★ 三项精确命中函数入口**验证了公式的正确性。

#### 4.3.2 噪声项 —— 栈地址低 4 位加后再减【确证】

```asm
mov  rax, qword ptr [rbp - 0x50]     ; rax = &slot（栈地址）
and  eax, 0xF                        ; ★ a = &slot & 0xF
add  rax, P                          ; P + a
lea  eax, [rcx + rcx]                ; 2·G
sub  rax, rcx                        ; P + a − 2G
mov  rax, qword ptr [rsp + 0x50]     ; 同一指针
and  eax, 0xF                        ; ★ b = &slot & 0xF  ⟹ b ≡ a
sub  rsi, rax                        ; P + a − 2G − b = P − 2G
call rsi                             ; ★ 间接调用
```

**★ 代数化简**：

$$rax = \underbrace{(\&\text{slot}\ \&\ 0xF)}_{\text{加}} + P - 2G - \underbrace{(\&\text{slot}\ \&\ 0xF)}_{\text{减}} = P - 2G$$

**`(&slot) & 0xF ∈ {0, 4, 8, 12}`，净效果为零，但常量传播失效。**

**★ 为什么栈地址噪声有效**【推导】：在任何 ASLR 下 `(&slot) & 0xF` 都只有 4 种取值（栈槽 16 B 对齐），混淆强度稳定，且零分支、零额外内存访问。

**★ 运行时确定性**：栈槽必 16 B 对齐（MSVC 栈帧对齐）⟹ `&slot & 0xF ∈ {0, 8}` ⟹ 两次抵消是**确定的**。这是「**计算上不可解、运行上恒等**」的经典反分析技巧 ⟹ 成本极低（3 条指令）但对符号执行器致命。

**★ 普查**：全 `.text` 中该模式出现 **961 处** ⟹ 遍布整个二进制 ⟹ 这是引擎的核心反分析手段之一。

**解混淆方法**（可自动化）：

```python
# 对每个 `and eax, 0xF`（83 E0 0F）实例：
# 1. 向前搜索 `mov ecx, [rip+d1]` ⟹ 读 G
# 2. 向前搜索 `mov rax, [rip+d2]` ⟹ 读 P
# 3. 解析 G = int32 @ (insn+6+d1)，P = uint64 @ (insn+7+d2)
# 4. target = P − 2·G
# 5. 验证 target 是否为已知函数入口
```

#### 4.3.3 五层对抗汇总【确证】

| 层 | 手法 | 被对抗的工具 |
|---|---|---|
| 1 | 目标拆成 `C`（基址）+ `D`（偏移），存于只读表 | 反编译器的常量/指针识别 |
| 2 | 栈地址低 4 位加后再减 | 常量传播、值域分析 |
| 3 | 每点系数与符号不同（7 种形式） | 模式匹配、YARA 签名 |
| 4 | `(x^D)+2(x&D)` 异或恒等式 | 代数化简器、符号执行 |
| 5 | 目标落在函数内部或 `.data` | 调用图构建、数据流追踪 |

**成本**【确证】：每个混淆调用点约 **18–24 条指令** + 一次间接调用，但全部位于**初始化/参数读取路径**，不在音频热循环。

**为什么不用加密/加壳**【推导】：只需隐藏调用图，不需防内存转储 —— 表是明文常量，运行时断点可直接读出 `C` 与 `D`。这是**针对静态分析的成本放大**，不是密码学保护。

#### 4.3.4 位图 LCG 哈希与哈希随机化【确证】

```c
// 统一调用模式：map[魔数键] + 位图编码
Map* m = get_thread_local_map();                  // DCLP 单例
V* r = bitmap_rearrange(m, MAGIC, &out, bits);
```

**位图重编码器**：

```c
void bitmap_rearrange(MapEntry* self, uint64_t magic, uint64_t* out, int nbytes)
{
    const int nbits = nbytes * 8;
    // ① 位置校验：LCG 位跨度必须恰好等于 nbits
    if (bitmap_lcg_span(self, magic, &tmp) != nbits) assert_fail();
    // ② 随机初始化参数块 B（哈希随机化）
    randomize_params(self + 0x38);
    // ③ 逐位搬运 A → B，带三源异或扰动
    for (uint32_t i = 0; i < self->n; ++i) {
        const uint32_t a   = (i * self->mulA + self->addA) & self->maskA;
        const uint32_t cur = self->cursor++;
        const uint32_t b   = (cur * B->mul + B->add) & B->mask;
        const uint32_t bitA = (self->bitmapA[a >> 3] >> (a & 7)) & 1;
        self->bitmapB[b >> 3] &= ~(1u << (b & 7));          // 先清位
        const uint32_t x = (bitA != 0) ^ (i & 1) ^ (cur & 1);   // ★ 三源异或
        self->bitmapB[b >> 3] |= (uint8_t)(x << (b & 7));
    }
    // ④ 交换参数块 A ↔ B（各 24 B）
    swap24(self + 0x38, self + 0x08);
}
```

**★ 三源异或扰动**【确证】：`x = (bitA != 0) ^ (i & 1) ^ (cur & 1)` —— **数据位、循环索引奇偶、游标奇偶**。

**反推设计意图**【推导】：

- **全 0 输入不产生全 0 输出** ⟹ `(i&1) ^ (cur&1)` 提供与数据无关的伪随机流
- **`cursor` 既是目标地址种子又是扰动源** ⟹ 位置与内容耦合，差分分析需同时跟踪两者
- **先清位再置位** ⟹ 目标位是覆盖而非累加，每轮后位图 B 的每一位被精确定义

**6 路并行 LCG**（位置校验）：

```c
int bitmap_lcg_span(MapEntry* self, uint64_t magic /*被丢弃*/, uint32_t* out)
{
    const uint32_t seed = obf_mul(0x6BCB9B12, 0x6CCF83CB);   // NR 求逆（§1.4.7）
    if (seed == self->n) return FAST;
    // k ∈ {−2, −1, 0, +1, +2, +3} 六路并行
    //   addr_k = ((seed + k) * mulA + addA) & maskA
    //   acc = (acc << 1) | (bit(addr_k) ^ bit(addr_k − 1))
}
```

**★ 魔数键不参与位图位置计算**【确证】：`magic` 在函数内被 `xor edi, edi` 清零 ⟹ 它只是「调用点标识」（便于运行时打点定位）。真正的定位由 `obf_mul` 与 `self` 内的 LCG 参数决定。

**哈希随机化**【确证】：编码器随机初始化参数块 B（两次随机 16 位构造 20 B 参数块）⟹ **每次进程启动的位图布局不同** ⟹ 防碰撞攻击。

#### 4.3.5 类型化读取器【确证】

三个 Obf 目标是同一模板的三份实例化：

```c
template<class T>
T ReadParam(MapEntry* self, uint64_t magic) {
    void* cb = self->ptr;
    if (cb) acquire(self);                         // 计时 + 引用++
    uint64_t tmp = 0;
    bitmap_rearrange(self, magic, &tmp, sizeof(T));
    if (cb) release(self);                         // 引用--
    return (T)tmp;
}
```

| 实例 | 字节数 | 返回类型 | Obf 项 |
|---|---|---|---|
| `ReadU32` | 4 | `uint32_t` | 1 / 2 / 6 / 8 |
| `ReadU64` | 8 | `uint64_t` | 7 |
| `ReadF64` | 8 | `double` | 0 / 3 |

**★ 跳板技巧**【确证】：一个 5 字节 `jmp` 放在函数边界**之外**并用 Obf 指向它，使调用图构建工具把这条边错误地连到一个无关的大函数。

---

### 4.4 字符串加密

引擎的字符串常量**不是明文**。任何基于 NUL 结尾的字符串扫描都会系统性漏掉它们。

#### 4.4.1 记录布局【确证】

```
+0x00  uint16 BE  len        有效字节数（1..32）
+0x02  uint8  [4] key        循环密钥（周期 4）
+0x06  uint8  [2] pad        填充
+0x08  uint8  [len] data     密文
...    填充到槽边界
```

**槽大小**：`slot = 8 × (1 + ⌈(len + 2)/8⌉)`（变长槽）或固定 40 B（动作表段 2）。

**★ 槽公式中 `+2` 的来源**【推导】：记录头 8 B（`len` 2 + `key` 4 + `pad` 2）+ 数据 `len` B，总长 `len + 8`，对齐到 8 B。公式中的 `+2` 是为了给 `pad[2]` 留位，避免 `len mod 8 == 7` 时数据溢出对齐边界。

#### 4.4.2 六种解密编码【确证】

统一形式：$b = (T(\text{data}[i]) \oplus M\cdot\text{key}[i \mathbin{\&} 3] + c) \bmod 256$

| 编码 | 公式 | 实例 |
|---|---|---|
| `add1` | `~data + key` | `antpetrof` |
| `sub5` | `5·data − key` | `Steinway B` |
| `sub3` | `3·(data − key)` | `modelb` / `Bösendorfer` |
| `xor` | `data ^ key` | `bosen` |
| `sub1` | `data − key` | `Steinway D` |
| `add3` | `data + 3·key` | `bluethner` |

**★ 数值验证**（`"serial"`）：

| $i$ | `data` | `key` | `data−key` | `×3` | 字符 |
|---|---|---|---|---|---|
| 0 | `0xfa` | `0x29` | `0xd1` | `0x73` | `s` |
| 1 | `0x29` | `0xb2` | `0x77` | `0x65` | `e` |
| 2 | `0x4b` | `0x25` | `0x26` | `0x72` | `r` |
| 3 | `0xe1` | `0xbe` | `0x23` | `0x69` | `i` |
| 4 | `0xf4` | `0x29` | `0xcb` | `0x61` | `a` |
| 5 | `0xd6` | `0xb2` | `0x24` | `0x6c` | `l` |

#### 4.4.3 两种表结构【确证】

| 结构 | 特征 | 实例 |
|---|---|---|
| **A 型（多编码）** | 同一明文存 **6 份**（顺序固定 `add1`→`sub5`→`sub3`→`xor`→`sub1`→`add3`），配 `Select9` 打散 | 授权表、参数表、动作表 |
| **B 型（单编码 + 变体轮换）** | 每条明文只存 **1 份**，相邻记录的变体**不同** | **乐器型号表** |

**A 型验证**（明文完全相同 ⟹ 确实是同一明文的多份）：

| 明文 | `add1` | `sub5` | `sub3` | `xor` | `sub1` | `add3` |
|---|---|---|---|---|---|---|
| `Invalid Key File` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `First activation of Pianoteq` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `Your licence has expired` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**B 型验证**（7 条记录明文**各不相同**）：

```
Steinway D → modelb → Steinway B → antpetrof → bluethner → bosen → Bösendorfer
  sub1        sub3      sub5        add1        add3       xor       sub3
```

**★ 为什么要 A 型存 6 份而 B 型只存 1 份**【推导】：A 型的明文**被多处引用**（不同宿主函数的解密循环形态不同），存 6 份保证「任一宿主的解密循环都能取到明文」。B 型每条明文只被**一个**宿主引用一次，存一份 + 变体轮换已足够。

#### 4.4.4 诱饵与 Select9 打散【确证】

```c
// 每字段 10 个候选指针装入 Select9 的 8 个可达槽 + 2 个死槽
void select9(int sel, void* rdx, void* r8, void* r9,
             void* s28, void* s30, void* s38, void* s40, void* s48, void* s50)
{
    switch (sel % 10) {         // 0x66666667 乘法近似，无 div 指令
    case 1:  return rdx;        // 候选 1
    case 2:  return r8;         // 候选 2
    case 3:  return r9;         // 候选 3
    case 4:  return s28;        // 候选 4
    case 5:  return s30;        // 候选 5
    case 6:  return s38;        // 候选 6
    case 7:  return s40;        // 候选 7
    case 8:  return s48;        // 候选 8
    default: return s50;        // case 0 与 case 9 ⟹ 同一 default
    }
}
```

**★ 10 个候选 = 8 可达 + 2 死槽**【确证，纠正旧结论】：

| 记录序 | 载体 | `Select9` 读取？ | 对应 case |
|---|---|---|---|
| 1 | `[rsp+0x48]` | ✓ | case 8 |
| 2 | `[rsp+0x40]` | ✓ | case 7 |
| 3 | `[rsp+0x38]` | ✓ | case 6 |
| 4 | `[rsp+0x30]` | ✓ | case 5 |
| 5 | `[rsp+0x28]` | ✓ | case 4 |
| **6** | **`[rsp+0x20]`** | **✗ 不可达** | — |
| 7 | `r9` | ✓ | case 3 |
| 8 | `r8` | ✓ | case 2 |
| 9 | `rdx` | ✓ | case 1 |
| **10** | **`rcx`** | **✗ 不可达** | — |

**★ 死槽的作用**【推导】：使「10 条记录」的**实际可达数只有 8**，但静态分析者看到的记录数是 10 ⟹ 增加一层计数混淆。

**★ 固定编码布局**【确证】：所有字段的 8 个槽位使用**相同的编码布局**（`add1`/诱饵/`sub5`/`sub3`/`xor`/`sub1`/诱饵/`add3`）⟹ 分析者若逆出一个字段的布局，即可应用到全部字段。**这是设计上的权衡**：一致性降低了混淆强度，但简化了编译器生成。

**诱饵率统计**【确证】：诱饵率普遍在 **64%–86%**，授权相关区域最高（86%）。

**★ 诱饵的 `len` 分布与真实记录重叠**【推导】：槽大小由 `len` 决定。若诱饵的 `len` 分布与真实记录不同，分析者可通过 `len` 分布筛掉诱饵。实测诱饵 `len` = {8,6,2,6,9}，真实 `len` = {10,6,10,9,9,5,12} ⟹ 分布重叠（6、9 同时出现）⟹ `len` 无法用于区分。

#### 4.4.5 字符串表命名空间【确证】

**★ 纠正旧结论**：早期分析把动作名记为 `MULE$.ST$.<名称>`。**该记述有两处错误**：

| 错误 | 实际 |
|---|---|
| 缺少 `@` 前缀 | 明文以 `@`（`0x40`）开头 |
| 分隔符记为 `.` | 分隔符是 **TAB（`0x09`）** |

**★ 误读成因**：打印函数用 `chr(c) if 32<=c<127 else '.'`，TAB（0x09 < 32）被显示为 `.` ⟹ 与真实的 `.`（0x2E）无法区分。

**★ 该误读的连锁后果**：判据 `all(32<=c<127)` 要求全部字符可打印 ⟹ 含 TAB 的明文**全部被判为不可读** ⟹ 动作表在此前所有全域扫描中被系统性排除。

**两个命名空间**【确证】：

| 命名空间 | 数量 | 用途 |
|---|---|---|
| `@MULE$\tST$\t<键>` | 69 | **String Table** —— 菜单项、对话框按钮、HTML 片段、格式串 |
| `@MULE$\tID$\t<键>` | 3 | 流程状态码（`need_user_account` / `need_flavour_selection` / `need_instrument_selection`） |

**★ 纠正旧结论**：早期分析把 `ST$` 推测为「Shortcut Table / Action Table」。**该推测作废** —— 它是 **String Table**，含菜单项、对话框按钮、HTML 片段、格式串。

**命名空间的作用**【推导】：

| 设计要素 | 作用 |
|---|---|
| `@` 前缀 | 标记「可本地化/可绑定」的字符串 |
| TAB 分隔 | 允许键中含 `.`、空格、`<b>` 等字符 |
| `MULE$` 命名空间 | 与其它字符串表隔离 |
| `ST$` / `ID$` 子命名空间 | 区分「UI 文本」与「流程状态码」 |
| 6 编码副本 | 应对编译器生成的不同解密循环形态 |

#### 4.4.6 全部常量与占位符【确证】

**约 68 个占位符**，四类命名规范：

| 规范 | 例子 | 用途 |
|---|---|---|
| `%{UPPER_SNAKE}` | `%{PRODUCT_NAME}` / `%{FILENAME}` | 变量替换 |
| `%{Mixed_Case_With_Underscores}` | `%{Hold_the_button_for_one_second}` | 交互描述（**空格→下划线**） |
| `${UPPER_SNAKE}/` | `${HOME_FOLDER}/` / `${PRESET_FOLDER}/` | 路径前缀 |
| `%{:IF:...%{:END}` | 条件块 | 条件包含 |

**★ 两套占位符机制并存**【确证】：`%{COMPUTER_NAME}` 风格与 `{} (status: {})` 风格（`{fmt}` 库）**不同** ⟹ 两套机制。

**四类占位符**（授权请求相关）：`%{COMPUTER_NAME}` / `%{PRODUCT_NAME}` / `%{URL_USER_AREA}` / `%{DATE}`。

#### 4.4.7 序列号格式【确证】

**记录 `len = 23`，解码得 `"XXXXX-XXXXX-XXXXX-XXXXX"`** —— 这是序列号的**显示模板**。

```
位置:  0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22
字符:  X X X X X - X X X X X  -  X  X  X  X  X  -  X  X  X  X  X
r%6 :  0 1 2 3 4 5 0 1 2 3 4  5  0  1  2  3  4  5  0  1  2  3  4
类型:  P P P P C - P P P P C  -  P  P  P  P  C  -  P  P  P  P  C
```

| 统计 | 值 |
|---|---|
| 总字符 | **23** |
| 载荷字符 | **16** |
| 校验字符 | **4** |
| 分隔符 `-` | **3** |
| 载荷比特 | 16 × 5 = **80 bit** |

**★ 精确表述**【确证，纠正旧记述】：分隔符固定在**全局位置** 5 / 11 / 17；校验固定在**全局位置** 19–22；其余 16 个位置（0–4, 6–10, 12–16, 18）是载荷。

---

### 4.5 Base32 标识符与 Adler-32

#### 4.5.1 字母表【确证】

```
0123456789ABCDEFGHJKLMNPQRSTUVWXYZ
```

**缺 `I` / `L` / `O` / `U`。**

**★ 缺字的原因**【推导】：避免视觉混淆，可安全地印在硬件/纸面上并被人工转录。

| 缺失 | 易混淆对象 |
|---|---|
| `I` | `1` |
| `L` | `1` |
| `O` | `0` |
| `U` | `V` |

#### 4.5.2 解码 + 校验算法【确证】

```c
bool parse_base32_id(std::string* out, const char* id)
{
    if (strlen(id) != 23) return false;        // 必须恰好 23 字符
    out->clear();

    uint32_t acc = 0, weight = 1;
    for (uint32_t i = 0; ; ++i) {
        const uint32_t r = i % 6;              // 0xAAAAAAAB 乘法，无除法
        if (r == 5) {
            if (id[i] == '-') continue;        // 分隔符
            return false;                      // ★ 位置 5 必须是 '-'
        }
        const uint8_t c = id[i];
        // 大小写不敏感
        const uint32_t v = ((c - 0x61) <= 0x19) ? (c - 0x20) : c;
        if (!memchr(ALPHABET, v, 32)) return false;
        if (r < 4) {
            out->push_back(v);                 // 载荷（归一化后全大写）
        } else {
            acc += (v - (uint32_t)ALPHABET) * weight;   // 校验字符
            weight *= 0x22;                    // 基数 34
        }
    }
    return (adler32(out->c_str()) % weight) == acc;
}
```

**★ 校验式**：

$$\text{checksum} = \operatorname{Adler32}(\text{payload}_{16})$$

$$\text{acc} = \sum_{k=0}^{3} v_k \cdot 34^k$$

$$\text{valid} \iff (\text{checksum} \bmod 34^4) == \text{acc}$$

**`weight` 终值** = $34^4 = 1{,}336{,}336$。

**★ 权重基数 34 而非 32 的原因**【推导】：校验位计算需要比 32 大的模数，避免与载荷位的 5 bit 混淆。

**★ `i % 6` 用乘法而非 `div`**【确证】：循环内避免 20+ 周期除法。`0xAAAAAAAB` 是 $\lceil 2^{34}/6 \rceil$ 的低 32 位，`mul` + `shr edx, 2` 得 $i/6$。

#### 4.5.3 Adler-32 校验和【确证，数值验证通过】

```c
uint32_t adler32(const uint8_t* data, size_t len)
{
    uint32_t s1 = 1, s2 = 0;                   // ★ Adler 标准初值
    while (len > 0) {
        const size_t n = (len > 0x15AE) ? 0x15AE : len;   // 5550，防 32 位溢出
        len -= n;
        do { s1 += *data++; s2 += s1; } while (--n);
        // 模 65521 折叠：2^16 ≡ 15 (mod 65521)
        s1 = (s1 & 0xFFFF) + (s1 >> 16) * 15;
        s2 = (s2 & 0xFFFF) + (s2 >> 16) * 15;
    }
    s2 = (s2 & 0xFFFF) + (s2 >> 16) * 15;
    const uint32_t lo = (s2 < 0xFFF1) ? s2 : s2 - 0xFFF1;
    const uint32_t hi = (s1 < 0xFFF1) ? s1 : s1 - 0xFFF1;
    return (lo << 16) | hi;
}
```

**参数验证**：

| 项 | 值 | 校验 |
|---|---|---|
| BASE | `0xFFF1` = 65521 | 小于 $2^{16}$ 的最大素数 ✓ |
| 折叠乘数 | `15` | $2^{16} \bmod 65521 = 15$ ✓ |
| 初值 | `s1 = 1`, `s2 = 0` | Adler-32 标准 ✓ |
| 分块上限 | `0x15AE` = 5550 | 理论 NMAX = 5552（保守取 5550）✓ |
| 返回打包 | `(s2 << 16) \| s1` | Adler-32 标准 ✓ |

**数值验证**（MSVC 变体与参考实现完全一致）：

| 输入 | 长度 | 参考 | MSVC | 一致 |
|---|---|---|---|---|
| 空 | 0 | `0x00000001` | `0x00000001` | ✓ |
| `"A"` | 1 | `0x00420042` | `0x00420042` | ✓ |
| `"0123456789ABCDEF"` | 16 | `0x1ccb03a3` | `0x1ccb03a3` | ✓ |
| `"Pianoteq9"` | 9 | `0x11a1037b` | `0x11a1037b` | ✓ |
| `bytes(range(256))*30` | 7680 | `0x967df1d3` | `0x967df1d3` | ✓ |

**★ 为什么用 Adler-32 而非 CRC32**【推导】：只需加法与移位，无硬件 CRC 指令时更快；对 16 字节输入的错误检出率与 CRC32 相当。

**★ 为什么分块 5550**【推导】：Adler-32 的 `s2` 增长是 $O(n^2)$，不分块会溢出 32 位累加器。NMAX 公式：$255\cdot n(n+1)/2 + (n+1)(BASE-1) \le 2^{32}-1$。

**★ 折叠用 `·15` 而非真除法**【推导】：$2^{16} \equiv 15 \pmod{65521}$ ⟹ 移位 + 乘法即可完成模运算，避免 `div` 的 20+ 周期。

---

### 4.6 运行时并发基础设施

#### 4.6.1 递归互斥锁【确证】

```c
struct RecursiveMutex {
    uint32_t flags;         // +0x00  bit 8 (0x100) = 允许递归；(flags & 0xFF) == 1 ⟹ 快速递归路径
    /* pad */
    SRWLOCK  srw;           // +0x10  底层锁
    /* ... */
    uint32_t owner;         // +0x48  持有者线程 ID（0xFFFFFFFF = 无）
    uint32_t count;         // +0x4C  递归计数（上限 0x7FFFFFFF）
};

int try_lock_impl(RecursiveMutex* m, const TimeoutCfg* tcfg)
{
    const uint32_t tid = get_current_thread_id();
    const uint32_t f   = m->flags & ~0x100u;      // btr 清除 bit 8

    // ── 路径 A：递归模式快速路径 ──
    if (f == 1) {
        if (m->owner != tid) {
            acquire_srw_exclusive(&m->srw);        // 阻塞
            m->owner = tid;
        }
        ++m->count;                                // ★ 同线程重入只 inc，不触碰 SRWLOCK
        return 0;
    }

    // ── 路径 B/C/D：非递归模式 ──
    bool acquired;
    if (tcfg == NULL) {
        acquired = (m->owner == tid) || acquire_srw_blocking(&m->srw);
    } else if (tcfg->deadline < 0 || tcfg->flag <= 0) {
        acquired = (m->owner == tid) || try_acquire_srw(&m->srw);
    } else {
        // 带超时的忙等自旋
        for (;;) {
            now = get_time_12B();
            if (now.sec > tcfg->deadline ||
                (now.sec == tcfg->deadline && now.nsec >= tcfg->flag)) break;
            if (m->owner == tid) { acquired = true; break; }
            if (try_acquire_srw(&m->srw)) { acquired = true; break; }
        }
    }
    if (!acquired) return (tcfg && tcfg->flag != 0) ? 2 : 3;   // 2 = 超时 / 3 = 失败

    // ── 递归计数检查 ──
    const uint32_t old = m->count;
    m->count = old + 1;
    if (m->count > 1) {
        if (!(m->flags & 0x100)) {                 // ★ 未允许递归
            m->count = old;                        // 回滚
            return 3;
        }
    } else {
        m->owner = tid;
    }
    return 0;
}

void unlock(RecursiveMutex* m)
{
    if (--m->count == 0) {
        m->owner = 0xFFFFFFFF;                     // 无持有者
        release_srw_exclusive(&m->srw);
    }
}
```

**★ 返回码**【确证】：`0` = 成功 / `2` = 超时（纳秒部分非零）/ `3` = 超时（纳秒部分为零）。

**★ 忙等自旋而非阻塞等待**【推导】：音频实时线程不能容忍内核调度延迟 ⟹ 纯忙等（无 sleep）⟹ 代价是超时期间 CPU 满载 ⟹ 这是「**确定性延迟优先于 CPU 效率**」的取舍。超时值通常在微秒级，CPU 开销可接受。

**★ 递归锁快速路径只做一次原子递增**【推导】：参数依赖链的层层重入（6 级求值会反复获取同一把锁）若每次都走 SRWLOCK 会成为瓶颈。递归锁把重入开销压到一次 `inc` ⟹ 这是「依赖链求值」场景的必然选择。

**★ 软失败 vs 硬失败**【确证】：`try_lock` 路径的计数饱和是**软失败**（返回 false）；阻塞 lock 路径的饱和是**硬失败**（致命错误码 6）。**阻塞 lock 保证成功，因此饱和必须报错** ⟹ 防止「静默的锁泄漏」。

#### 4.6.2 时间转换 —— 精确除法【确证】

```c
// 100ns ticks → {int64 秒, int32 纳秒}
void ticks_to_time(int64_t ticks, Time12* out)
{
    // 乘法逆元：0xD6BF94D5E57A42BD = ceil(2^87 / 10^7)
    const uint128 prod = (uint128)ticks * 0xD6BF94D5E57A42BDull;
    const int64_t sec = (int64_t)(prod >> 64) >> 23;   // ticks / 10^7
    out->sec  = sec;
    out->nsec = (int32_t)((ticks - sec * 10000000) * 100);   // 余数 × 100
}
```

**★ 逆元验证**：`0xD6BF94D5E57A42BD = 15474250491067253437`，而 $2^{87}/10^7 = 15474250491067253437.4...$ ⟹ **吻合 `ceil(2^87/10^7)`**。`shr rdx, 23` ⟹ $2^{87}/2^{23} = 2^{64}$ ⟹ **精确除法** ✓

**输出范围**：`nsec ∈ [0, 999,999,900]` ⟹ 余数最大 $10^7 - 1$，$\times 100$ ⟹ $999{,}999{,}900$ ✓

#### 4.6.3 双重引用计数【确证】

```c
void release_refcounted(Obj* obj, int flag)
{
    Obj* sub = obj->sub;                       // +0x08  子对象（可为 NULL）
    if (sub) {
        // ── 强引用计数 ──
        if (atomic_dec(&sub->strong) == 1)     // +0x08
            sub->vtable[0](sub);               // 释放资源
        // ── 弱引用计数 ──
        if (atomic_dec(&sub->weak) == 1)       // +0x0C
            sub->vtable[1](sub);               // 释放对象本身
    }
    if (flag & 1) free(obj);                   // delete(obj, 0x10)
}
```

**★ 两阶段释放**【推导】：强引用归零时释放资源，弱引用归零时释放控制块 —— 类似 `std::shared_ptr` 控制块的 `use_count` / `weak_count`。两个 vtable 槽对应两阶段释放。

#### 4.6.4 控制流保护（CFG）【确证，纠正旧结论】

**★ 纠正旧结论**：早期分析把 CFG 检查函数记为「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」以及「异常 RTTI 查询回调」。**两个结论全部作废** —— 它是 **`__guard_check_icall_fptr`**（MSVC `/guard:cf` 控制流保护）。

**证据**：全 `.text` 中有 **76 处**调用，典型模式：

```asm
mov   rax, qword ptr [rdi]      ; rax = vtable
call  qword ptr [rip + ...]     ; ⟶ CFG 检查
call  qword ptr [rax + 0x28]    ; ★ 真正的间接调用
```

**★ 三处观察互相印证**：

| 位置 | 上下文 | 后续间接调用 |
|---|---|---|
| 异常抛出函数 | `mov rax, [rax+0x40]` 后 | — |
| 量化器 | `mov rax, [rdi]` 后 | `call [rax+0x28]` / `call [rax+8]` / `call [rax]` |
| 引用计数释放 | `mov rax, [rax]` / `mov rax, [rax+8]` 后 | — |

**★ 【推导】** ⟹ 二进制启用了 `/guard:cf` ⟹ 每个间接调用前插入 CFG 检查 ⟹ 依赖内核在加载时填充该函数指针为 `ntdll!LdrpValidateUserCallTarget`。**★ 篡改版若未正确设置 CFG 位图，CFG 检查会误判** ⟹ 这可能是篡改者遇到的障碍之一。

#### 4.6.5 引用计数完整性标签【确证】

```c
void release(SharedPtr* self)
{
    Ctrl* cb = self->ptr;
    if (cb->tag != 0x74F8E4A7) {               // ★ 完整性标签
        report_fail(0x74F8E4A7, "corrupted %08x:%08x!!.");
        return;
    }
    if (--cb->refcount == 0) destroy(cb);
}
```

**★ 魔数校验的作用**【推导】：防止野指针被误当作控制块。失败时打印 `"corrupted %08x:%08x!!."` 并触发断点。

#### 4.6.6 异常类型体系【确证】

三个 `_ThrowInfo`：

| 异常类型 | `pmfnUnwind` | catchable 链 | 抛出点 |
|---|---|---|---|
| `std::system_error` | 共享 A | `system_error` → `_System_error` → `runtime_error` → `exception` | `fatalCode` |
| `std::future_error` | 共享 A | `future_error` → `logic_error` → `exception` | 线程池 |
| **`std::bad_exception`** | **独立 B** | `bad_exception` → `exception` | 共享状态为空时 |

**★ `std::bad_exception` 的存在**【推导】：C++17 已移除该类型（C++98 动态异常规范的遗留）⟹ 构建工具链保留了 C++98 兼容路径 ⟹ 某些第三方库（旧版 JUCE 或自研框架）使用了动态异常规范。

#### 4.6.7 `{fmt}` 风格错误报告【确证】

```c
// 致命错误报告（不返回）
void fatal_error(const char* line, void* data, uint64_t expected)
{
    char buf[4096];
    va_list ap;
    va_start(ap, ...);
    format_to(buf, sizeof(buf), ...);
    // 格式串 "{} {}" ⟹ C++ {fmt} 风格
    std::string msg = fmt::format("{} {}", line, data);
    construct_error_object(...);
    throw_error(...);
    __debugbreak();
}
```

**★ 栈帧 10,560 B + `__chkstk`**【确证】⟹ 大栈帧用于格式化缓冲区（4096 B 消息缓冲 + 多个 `std::string` / `std::format` 临时对象）。

**★ 为什么用 `{fmt}` 而非 `printf`**【推导】：`{}` 占位符 + 类型安全 ⟹ 避免 `printf` 的格式串漏洞 ⟹ 现代 C++ 代码库的标准做法。

#### 4.6.8 对象完整性哨兵【确证】

```c
// 顶层钢琴对象的构造 / 析构
void VPiano::VPiano(...) {
    *(uint32_t*)(this + 0x10) = 0xFE810091;     // 构造哨兵
}

void VPiano::~VPiano() {
    if (*(uint32_t*)(this + 0x10) != 0xFE810091) {
        printf("corrupted %08x:%08x!!\n", 0xFE810091);
        __debugbreak();                          // swi(3)
    }
    // ... 依次析构成员 ...
    *(uint32_t*)(this + 0x10) = 0x01810091;     // 销毁哨兵
    if (flags & 1) operator_delete(this, 632);
}
```

**★ 这是反调试/反篡改性质的完整性检查** —— 对象头必须等于 `0xFE810091`，否则打印诊断并触发断点异常；销毁后改写为 `0x01810091`。**与被篡改的背景呼应**。

#### 4.6.9 对齐分配释放【确证】

```c
void aligned_free(void* user_ptr, size_t size)
{
    if (size < 4096) {
        free(user_ptr);                          // 小块直接 free
        return;
    }
    // 大块：读 [user_ptr − 8] 得真实块基址
    void* real_base = ((void**)user_ptr)[-1];
    // 校验偏移 ≤ 31 ⟹ 32 B 对齐
    if ((char*)user_ptr - (char*)real_base - 8 > 31) abort();
    free(real_base);
}
```

**★ 32 B 对齐**【推导】：AVX（256 bit = 32 B）向量化重排所需的内存对齐 ⟹ 快照数组用 32 B 对齐 ⟹ 重排循环可被编译器向量化。

---

## 5. 文件格式

### 5.1 预设文件 `.ptq`【确证】

#### 5.1.1 格式：XML

**三条独立证据**：

1. 常量 `<?xml version="1.0" encoding="UTF-8"?>`（预设/设置文件头）
2. 短串 `<?xml` 用于文件类型嗅探
3. 扩展名 `.xml` 常量

**⟹ `.ptq` 文件内容是 XML 文档**，`.ptq` 只是扩展名。

**为什么用 XML**【推导】：

| 理由 | 说明 |
|---|---|
| 可读性 | 用户可手工编辑预设（`comment` / `author` 字段） |
| 层级结构 | morph recipe / layers 天然是树形 |
| 跨平台 | 文本格式无字节序问题 |
| 工具链 | 已有 XML 解析器（WebDAV 响应也用 XML） |
| 版本兼容 | `consistency check` 可逐字段校验并报告编号 |

**权衡**【推导】：XML 体积大、解析慢，但预设文件数量少、加载不频繁 ⟹ 可接受。

#### 5.1.2 字段名表（11 个字段）【确证】

| 序 | 字段 | 类别 | 类型（推导） | 编号 |
|---|---|---|---|---|
| 1 | `name` | 标识 | 字符串（预设名） | — |
| 2 | `bank` | 标识 | 字符串（预设库名） | — |
| 3 | `file` | 标识 | 字符串（文件名） | — |
| 4 | `(builtin)` | 标记 | 布尔（内置预设） | — |
| 5 | `comment` | 元数据 | 字符串（注释） | — |
| 6 | `author` | 元数据 | 字符串（作者） | — |
| 7 | `class` | 分类 | 字符串/枚举（乐器类别） | — |
| 8 | `collection` | 授权 | 字符串 | **554** |
| 9 | `license` | 授权 | 字符串 | **556** |
| 10 | `license_status` | 授权 | 枚举（取值 `ok`=559 / `demo`=560） | **558** |
| 11 | `serial` | 授权 | 字符串（序列号） | — |

**★ 字段编号枚举**【确证】：554 → 556 → 558（步长 2），然后 558 → 559 → 560（步长 1）。

**★ `ok`(559) 与 `demo`(560) 紧随 `license_status`(558)** ⟹ 它们是该字段的**取值枚举**，共用同一编号空间。

**诊断消息**【确证】：

```
xxx.ptq
 consistency check 558 'license_status' failed
```

**★ 编号的三个作用**【推导】：① 诊断消息 ② 可能的序列化顺序（编号递增 ⟹ 字段写入顺序）③ 版本兼容（编号稳定 ⟹ 跨版本字段识别）。

**★ `license_status` 的完整取值集合**【确证】：`ok` / `demo` / `Free` / `Authorized` / `Stage`。

#### 5.1.3 记录数与解密点数模型【确证】

字段名表共 **71 条记录 / 14 个字段组**（936 B）。

| 字段 | 记录数 | 真实编码数 | 诱饵数 | 模式 |
|---|---|---|---|---|
| `collection` | 10 | 6 | 4 | 10 候选 + `Select9` |
| `license` | 10 | 6 | 4 | 10 候选 + `Select9` |
| `license_status` | 10 | 6 | 4 | 10 候选 + `Select9` |
| `ok` | 10 | **5**（缺 `add3`） | 5 | 10 候选 + `Select9` |
| `demo` | 10 | **5**（缺 `add3`） | 5 | 10 候选 + `Select9` |
| `serial` | 4 | 3 | 1 | 单记录直接引用 |
| `Invalid serial.` | 3 | 2 | 1 | 单记录直接引用 |
| `file` / `class` | 2 | 2 | 0 | 单记录直接引用 |
| `name` / `bank` / `(builtin)` | 2 | 1 | 1 | 单记录直接引用 |
| `author` | 3 | 1 | 2 | 单记录直接引用 |
| `comment` | 1 | 1 | 0 | 单记录直接引用 |

**★ 模型**【推导】：**每组记录数 ≈ 该字段的解密点数 + 诱饵填充**。

- **10 记录字段**：解密点 5–6 个，诱饵填充到 10（= `Select9` 的 8 可达 + 2 死槽）
- **少记录字段**：解密点 1–3 个，诱饵填充到 1–4

**★ 两种访问模式**【确证】：

| 模式 | 字段 | 特征 |
|---|---|---|
| **10 候选 + `Select9`** | `collection` / `license` / `license_status` / `ok` / `demo` | 需 6 编码 + `Select9` 分发 |
| **单记录直接引用** | 其余 9 个字段 | 直接引用单条记录，无需分发器 |

**模式选择取决于解密点数量**【推导】：解密点 ≥5 ⟹ 需要 6 编码 + `Select9` 分发；解密点 ≤3 ⟹ 直接引用单条记录。

**★ 槽公式在 71 条记录上全部验证成立**：

| `len` | `⌈(len+2)/8⌉` | `slot` | 实测步长 | 出现次数 |
|---|---|---|---|---|
| 2 | 1 | 16 | `0x10` | 10（`ok`） |
| 4 | 1 | 16 | `0x10` | 10（`name`/`bank`/`file`/`demo`） |
| 5 / 6 | 1 | 16 | `0x10` | 7 |
| 7 / 9 / 10 / 14 | 2 | 24 | `0x18` | 32 |
| 15 / 18 | 3 | 32 | `0x20` | 3 |

#### 5.1.4 磁盘存储布局【确证】

```
${HOME_FOLDER}/
  └── ${PRESET_FOLDER}/
        ├── <bank_1>/          ← bank 是子目录
        │     ├── <preset_a>.ptq
        │     └── <preset_b>.ptq
        └── <bank_2>/
              └── <preset_c>.ptq
```

**★ `The name '%{BANK_NAME}' cannot be used as a folder name`** ⟹ bank 名直接用作目录名 ⟹ 非法文件名字符被拒绝。

**★ 备份机制**：`Load backup copy #%{NUMBER}` ⟹ 保存时生成编号备份。

**★ 为什么 bank 用子目录而非字段**【推导】：

1. 文件系统天然支持层级（无需自定义索引）
2. 用户可直接用文件管理器整理（`Open the folder %{FOLDERNAME} in your file manager.`）
3. 大量预设时避免单目录性能问题
4. 备份/同步工具（WebDAV）可直接处理目录树

#### 5.1.5 预设的三种形态【确证】

1. **简单预设**（无 morph recipe、无 layers）
2. **扁平化的 morph 预设**（flattened morphed）
3. **同时有 morph recipe + 多 layers**

**为什么有「扁平化」概念**【推导】：morph recipe 是「参数插值配方」，layers 是「多预设叠加」。扁平化 = 把 recipe 展开成单一参数集 ⟹ 兼容不支持 morph 的场景（VST3/AU 预设格式可能不支持 morph）。

#### 5.1.6 预设内嵌 MIDI 演示【确证】

- 预设可内嵌 MIDI 演示序列
- 演示可在预设切换时**自动加载**

### 5.2 资源容器 `PRESOURCES.DAT`【完全破解】

#### 5.2.1 定位与整体混淆【确证】

`.rsrc` 中的 `BINARY/PRESOURCES.DAT`，大小 **36,880,284 B**。
**整个文件按字节 XOR `0x55`**。解密后开头为 `Modartt RSRC0100`。

**exe 与 vst3 的该资源解密后 sha256 完全相同** ⟹ 两个二进制共用同一份资源包。

#### 5.2.2 容器格式【确证】

```
偏移  内容
0x00  magic "Modartt RSRC0100"（16 B）
0x10  u32  count = 1056
0x14  目录区：count 条，每条：
        u32  off      数据偏移
        u32  size     数据长度
        u8   md5[16]  数据区 MD5
        u32  namelen
        u8   name[namelen]
      目录尾标记 u32 = 0x1234
…     数据区（各条目紧密排列）
EOF   文件尾标记 u32 = 0x9876
```

#### 5.2.3 ★ 关键修正：目录条目与文件名错位一格【确证】

**目录条目 `j` 的 `(off, size, md5)` 属于名字 `j+1`**，而不是 `j`。

**证明**：第 0 条目录的 off/size/md5 给出的 `off = 64559`、`size = 653433`，其数据解码后是一份完整的银行文件，其内部名称字段自述为 `builtin_presets_bechstein.dat` —— 而该名字出现在目录的**第 1 条**。

| 名称 | 真实偏移 |
|---|---|
| `builtin_presets_bechstein.dat` | **64,559** |
| `builtin_presets_bluethner.dat` | **717,992** |
| `builtin_reverbs.dat` | 该条目（848 B）**实际是一张 WebP 图片**，并非混响数据 |

#### 5.2.4 校验结果【确证】

对全部 1056 条目做 MD5 校验：**1055 条通过**，1 条失败（容器尾部标记附近，非数据条目）。

#### 5.2.5 已提取载荷【确证】

| 载荷 | 大小 | 内容 |
|---|---|---|
| `doc_jsonrpc_example.py` | 7,123 B | 官方 JSON-RPC 调用示例脚本 |
| `i18n.db` | 175,269 B | 国际化库，magic `Modartt MULE0100`；含 en / fr 语言表，另有 **4 字节哈希表未破译** |
| `icon-pianoteq.svg` | 24,706 B | 应用图标（SVG） |
| `ui_interface.build.xml` | 463,350 B | **GUI 描述文件**，根节点 `<gui version="1.2">`；统计：285 个 slider、938 个 button、691 条 tooltip、454 个 id |

**★ 重要细节**：UI 图标文件扩展名写作 `.png`，但实际内容是 **WebP**（魔数 `RIFF....WEBP`）。任何按扩展名解析的第三方工具都会失败。

### 5.3 银行文件与乐器描述符【全量解析，0 错误】

#### 5.3.1 银行文件头【确证】

```
u32 magic = 0x01020305
u32 hdrlen
… 头部其余字段（版本、计数等）
```

#### 5.3.2 预设记录：自定界结构【确证】

```
u32  tag = 0x83F873A7        ← 记录起始魔数
u32  size                    ← 记录体长度
u32  namelen
u8   name[namelen]
u32  f1                      ← ★ 决定后续参数区布局
str  author                  ← u32 长度前缀字符串
str  desc
str  midi                    ← 关联 MIDI（可空）
…    参数区（布局由 f1 决定）
```

#### 5.3.3 `f1` 决定的 4 种参数区布局【确证】

| `f1` | 布局 |
|---|---|
| **100** | 8 × u32 + **25 个 float**（标准预设参数块） |
| **4** | 4 × u32 + 2 个字符串 + 10 个 float |
| **3** | **麦克风树**（多麦克风位置/增益/相位） |
| **0** | **乐器参数树**，**719 条**参数记录（最大的一种） |

#### 5.3.4 乐器描述符：25 字段【确证】

每台乐器在所属银行文件中带一份 25 字段描述符。典型字段（以 `bechsteindg` 为例）：

```
str_id      = "bechsteindg"
variant     = ""
pack        = "BechsteinDG"
name        = "Bechstein DG"
long_name   = "Grand C. Bechstein DG"
version     = "9.0"
date        = "2025/07/08"
description = "C. Bechstein Digital Grand concert grand piano, authorized by C. Bechstein."
image       = "instr_pic/bechstein.jpg"
factory     = "bechsteindg;;factoryCBECHSTEINDG.txt"
percu       = "percuCBECHSTEINDG.dat"      ← 打击乐/附加采样包
hash8       = "bf5706a1"
type        = 0
```

#### 5.3.5 其它已破译细节【确证】

- **88 键 MIDI 映射**：键号 `21..108`（A0–C8）
- **演示 MIDI** 的 `MThd` 魔数被替换为 **`GRUU`** —— 即「demo/试用」标记位，普通 MIDI 解析器会直接拒绝
- **trailer** 含 `KVR2` 条目与 **FLAC 采样条目**（打击乐采样包）

#### 5.3.6 统计【确证】

| 类别 | 数量 |
|---|---|
| 预设 | **788** |
| 乐器 | **57** |
| 混响 | 19 |
| 打击乐采样 | 57 |

### 5.4 支持的外部文件格式【确证】

| 类别 | 格式 | 说明 |
|---|---|---|
| **音频（脉冲响应）** | WAV / AIFF | 用户可加载自定义脉冲响应；`Impulse loaded, %{NCHAN} channels, %{RATE}kHz, %{DURATION} seconds` |
| **MIDI** | 标准 MIDI 文件 | 格式 0（单轨）/ 格式 1（多轨）校验；SysEx 完整性校验（`Missing sysex end marker (0xf7)`） |
| **调音** | Scala `SCL` + `KBM` | 微调（`microtuning_layout.cc` / `tuning_psterts.cc`） |
| **XML** | `.ptq` / 设置 | — |
| **WebDAV** | `<d:multistatus xmlns:d='DAV:'>` | 预设/音色可通过 WebDAV 同步或下载 |
| **序列化** | MessagePack | `msgpack_mini.hh` ⟹ 可能用于乐器包或内部 IPC |

#### 5.4.1 微调选项【确证】

内置微调映射：

- 11 平均律（`11-tone scale`）
- 19 平均律中的 12 音（`12 out of 19-tone mapping`）
- 31 平均律（`31-tone mapping`）
- 17 平均律跨两个八度（`17-tone scale on two octaves`）
- 白键上的音阶（`tone scale on white keys`）
- 按 Hz 指定频率
- 形式八度（`formal octave`）

**与 Scala 支持互补**【推导】：内置微调 + 外部 Scala 文件。

**`Stretch: %{VALUE}`** ⟹ 拉伸调音（inharmonicity 相关的弦刚度补偿）。

### 5.5 自动化接口

#### 5.5.1 JSON-RPC（37 个方法）【确证】

- 服务：内置 civetweb/mongoose 衍生 HTTP 服务，端点 `http://{}:{}/jsonrpc`
- **签名表**是一张**自描述 API 文档表**（同时用于生成 `/jsonrpc` 网页文档），共 **36 条**
- **第 37 个方法 `abCopy()` 不在该表中**：它以**内联无 NUL 结尾的字面量**存放（9 字节 `abCopy()`，紧随其后就是代码）

**★ 教训**：RPC 方法名可能以**长度前缀/内联字面量**形式存放 ⟹ 不能只靠 NUL 结尾扫描。早期分析根据 36 条签名表判定「`abCopy` 不在 JSON-RPC 中」—— **该结论已被推翻**。

**关键方法**：`getInfo()` / `getPerfInfo()` / `getParameters()`（RT）/ `setParameters(list=[])`（RT）/ `loadPreset(name, bank, preset_type)` / `savePreset(...)` / `midiSend(bytes=[])`（RT）/ `randomizeParameters(amount=1.0)` / `abSwitch()` / `abCopy()` / `list()`。

**`ABCopy` 同时作为引擎内部 RT 黑板动作存在** ⟹ 同一个操作在 RPC 层与引擎层各有一个入口。

#### 5.5.2 RT 黑板动作（31 个）【确证】

`rtblackboard.hh` 定义了一套**引擎内部命令**，与 JSON-RPC 平行：

```
LoadPreset / ResetPreset / NextPreset / PrevPreset / NextInstrument / PrevInstrument
Undo / Redo / Randomize / SelectTuningRootNote / Compare / ABCopy
Transpose{Next,Prev}{Octave,Semitone} / TransposeReset
SetParameterSoft / IncParameter / DecParameter
Midi{Rewind,Record,Stop,Pause,Play,Repeat,StepNext,StepPrev,RecallLast}
MidiPlaylist{Prev,Next}
```

**★ 与 §5.4.6 的动作表对应**：`A/B switch` ↔ `ABSwitch` / `A/B copy` ↔ `ABCopy` / `Undo`/`Redo` ↔ `Undo`/`Redo` / `Randomize parameters` ↔ `Randomize` / `Transpose ±1 octave/semitone` ↔ `Transpose{Next,Prev}{Octave,Semitone}` / `Reset tranposition` ↔ `TransposeReset` / `Reload Preset` ↔ `LoadPreset`/`ResetPreset`。

**⟹ 动作表是 RT 黑板命令的「可绑定快捷键」映射层。**

#### 5.5.3 OSC 端点【确证】

```
/preset/load      /pianoteq/preset/load   /preset/current   /preset/list
/set              /param/                 /param/*/*
/event/noteon     /event/noteoff          /event/all_sound_off
/internal_ping    /pianoteq/internal_ping /pianoteq/quit
```

#### 5.5.4 脚本命令表【确证】

**37 条明文**，七类命令：

| 类别 | 例子 |
|---|---|
| 预设管理 | `Load the ...` / `Save the ...` / `Delete the ...` / `Copy current ...` |
| 编辑 | `Undo last ...` / `Redo last ...` / `Reset all ...` |
| 导航 | `Return to ...` / `Change the ...` / `Change preset ...` |
| MIDI 传输 | `Play MIDI ...` / `midiPlay` / `Stop MIDI ...` / `midiStop` / `Pause MIDI ...` / `midiPause` / `Rewind MIDI ...` / `midiRewind` / `Record MIDI ...` / `midiRecord` / `midiSeek` |
| 节拍器 | `getMetronome...` / `setMetronome...` |
| 音序器 | `getSequencer...` |
| 音频接口 | `getAudio...` / `send raw ...` / `panic()` |

**★ 命名对偶模式**：每个 MIDI 传输操作有**两条**记录 —— 英文标签（`Play MID...`）+ 内部标识（`midiPlay`）。

**来源模块**：`ptq\sta\` 的 `transport.cc` / `sequence_component.cc` / `total_midi_recall.hh` / `bounce_task.hh`。

#### 5.5.5 官网跳转路径【确证】

以下相对路径拼接到 `http://www.modartt.com`：`/user_area` / `/registration` / `/purchase` / `/upgrade` / `/check_version` / `/support` / `/faq?product=pianoteq` / `/user_manual` / `/tutorials?product=pianoteq` / `/free_stuff` / `/instrument_list` / `/pianoteq_news` / `/bug_report` / `/activation_help?product=pianoteq`。

**网络取证结论**：二进制中出现的域名仅 `modartt.com` 及其子域，**未发现第三方遥测域名**。

### 5.6 i18n 国际化【确证】

#### 5.6.1 库格式

`i18n.db`（175,269 B），magic `Modartt MULE0100`；含 en / fr 语言表，另有 **4 字节哈希表未破译**。

#### 5.6.2 条件语法

```
%{:IF:<条件>%{...}%{:END}
```

**条件包含** ⟹ 支持按条件裁剪本地化文本。

#### 5.6.3 占位符命名规范

| 规范 | 例子 | 用途 |
|---|---|---|
| `%{UPPER_SNAKE}` | `%{PRODUCT_NAME}` | 变量替换 |
| `%{Mixed_Case_With_Underscores}` | `%{Hold_the_button_for_one_second}` | 交互描述（**空格→下划线**） |
| `${UPPER_SNAKE}/` | `${HOME_FOLDER}/` | 路径前缀 |
| `%{:IF:...%{:END}` | 条件块 | 条件包含 |
| `{}` | `{} (status: {})` | **`{fmt}` 库风格** ⟹ 与 `%{...}` **不同机制** |

**★ 两套占位符机制并存**【确证】⟹ `%{...}` 风格与 `{fmt}` 风格**不同** ⟹ 分工未还原。

#### 5.6.4 型号名的 Latin-1 编码【确证】

`Bösendorfer` 用 `0xF6`（Latin-1 的 `ö`）编码 ⟹ 型号名是**单字节字符串**（Latin-1），与 i18n 机制（UTF-8）分离。

**推测**【推测】：型号名可能在更早的代码层定义，早于 i18n 体系引入。

---

## 6. 设计模式总结

### 6.1 数值稳定性的一致追求

全库的数值原语都采用**稳定形式**而非教科书直接公式：

| 运算 | 教科书形式 | 引擎采用 | 避免的问题 |
|---|---|---|---|
| 复数除法 | $(ac+bd)/(c^2+d^2)$ | Smith 算法 | 分母溢出 |
| 复数平方根 | $\sqrt{(r \pm a)/2}$ | $t = \sqrt{2(r+\|a\|)}$ | 灾难性相消 |
| 相位对齐 | $1/z = \bar z/\|z\|^2$ | $\|z\|\cdot(\|z\|+\|\mathbf v\|)$ | 分母下溢 |
| `cos` 归约 | $k\cdot(\pi/4)$ | Cody-Waite 三段拆分 | 乘法精度损失 |
| 秩判定 | 固定阈值 | 相对 + 绝对双判据 | 尺度依赖 |
| 定点 $10^k$ | 直接查表 | $27q + r$ 分解 | 表大小爆炸 |
| `uint64 → float` | 直接转换 | $(u \gg 1) \mid (u \mathbin{\&} 1)$ | 有符号溢出 |
| `pow` | 显式 Horner | FMA 融合乘加 | 中间舍入 |
| 时间除法 | `div` | 乘法逆元 + 右移 | 20+ 周期除法 |
| `is_finite` | 比较分支 | 借位 + 右移 | 分支预测失败 |

**这是成熟数值库的标志** —— 每处都指向一个具体的失效模式。

### 6.2 「无分支」的全局原则

引擎在**音频热路径**上系统性地消除分支：

| 位置 | 无分支技巧 |
|---|---|
| denormal 冲刷 | `andps` / `cmpleps` / `andnps` / `andps` / `orps` 五指令选择 |
| `is_finite` | `(\|x\| − Inf)` 的借位 + `shr 63` |
| NaN 检测 | `x * 0.0 == 0.0` |
| 最近邻搜索 | `cmovbe` 条件传送链 |
| 绝对值 | `andps` 掩码 |
| 取负 | `xorps` 符号位掩码 |

**设计理由**【推导】：音频线程中**分支预测失败会破坏实时性** ⟹ 无分支实现是 DSP 代码的通用追求。

**代价**【推导】：`x * 0.0` 会触发 `FE_INVALID` 标志 ⟹ 说明未启用严格 FP 异常模式。

### 6.3 正交分解

引擎反复使用**正交分解**把复杂问题拆成独立维度：

- **曲线插值**：$\log X$（横向）与 $\log Y$（纵向）正交 ⟹ 四模式矩阵
- **参数描述**：`type_id`（类别）/ `+0x18`（值类型）/ `flag`（标度模式）三个独立维度
- **秩揭示 QR**：列主元（横向）与阈值裁剪（纵向）正交
- **定点幂**：$10^k = 10^{27q} \cdot 10^r$ 按指数分解
- **`powf`**：$x^y = 2^{y\log_2 x}$ 按运算分解
- **两级插值**：`x` 选子表（横向）+ `y` 表内取值（纵向）
- **参数树**：槽位 / 组 / 序号 / 前驱四个独立字段

**★ 正交分解的价值**【推导】：独立维度可自由组合 ⟹ 少量原语覆盖大量用例 ⟹ 代码量与组合数解耦。

### 6.4 精度按误差预算分配

| 层 | 数据类型 | 理由 |
|---|---|---|
| DSP 层 | `float` | 吞吐优先 ⟹ SIMD 吞吐 2×、内存减半 |
| 极点拟合 | `float` | 近似算法 ⟹ 模型误差 ≫ 舍入误差 |
| 数学库（QR/Givens/复数） | `double` | 对舍入极敏感 ⟹ 必须高精度 |
| 参数系统 | `float` | 与 DSP 层一致 |

**★ 精度按误差预算分配，而非「越高越好」**【推导】：近似算法用低精度（模型误差主导），线性代数用高精度（舍入误差主导）。

### 6.5 防御性设计

| 位置 | 机制 |
|---|---|
| 模态内核 | denormal 冲刷（阈值 `1e-18f`），**NaN 也被冲刷** |
| `wrapClamp` | 两个环绕循环各上限 10 次，耗尽后钳位兜底 |
| 复数除法 | 前置溢出检查 + 三条 qNaN 返回路径 |
| 秩扫描 | NaN 视为非零，停止累加 |
| 权重计算 | 分母 $\le 10^{-30}$ 时退化 |
| 延迟绑定表 | `-1` 标记避免重复解析；`VirtualProtect` 写后锁定 |
| 对象完整性 | 哨兵 `0xFE810091`，不匹配则断点 |
| 引用计数 | 完整性标签 `0x74F8E4A7`，防野指针 |
| 递归锁 | 计数饱和保护（`0x7FFFFFFF`）；try 软失败 / lock 硬失败 |
| 除零守卫 | 统一阈值 `1e-30`（double） |
| 幂律插值 | `v0 == 0 \|\| v1 == 0` 短路，避免 `ln 0` |
| 抖动数组 | 索引 +1000 再哈希，避免小整数哈希退化 |

**★ 统一的除零阈值 `1e-30`**【确证】：权重计算、折线简化、查表插值都用同一个阈值 ⟹ 远小于任何有意义的物理量间隔 ⟹ 既是保护也是约定。

### 6.6 实时路径的性能意识

- **SoA + 4 宽分块**的数组布局，SIMD 友好
- **`Curve2` 缓存**上一次的区间索引与插值参数 ⟹ 跳过 `logf`/`powf`
- **批量求值** `evalAll` 一次算完 `dim` 列（41 个调用点）
- **只冲刷最后一组**的 denormal 处理
- **零激励快路径**：跳过 B 缓冲区 ⟹ 长尾衰减阶段提速 2×
- **预初始化** 11 个高频 API，避免运行时解析开销
- **递归锁快速路径**：同线程重入只做一次原子递增
- **忙等自旋**：牺牲 CPU 换取确定性延迟
- **编译期展开**：`/GS` 栈 canary + `__chkstk` 大栈帧探测

**★ 分解型系数的真实动机**【确证】：**AVX 水平归约的成对批处理** ⟹ 省约 14% 向量运算。精度方面实测无差异（8 组直接型更准、3 组相当、1 组分解型更准）。

### 6.7 参数系统的契约验证

引擎对参数映射建立了**双向契约**并配诊断：

```c
// V2U 契约：inverseMap 输出必须在 [0, 1]
assert(0 <= u && u <= 1);        // 失败 ⟹ 打印 "ouch V2U ! "

// U2V 契约：map 输出必须在 [clampMin, clampMax]
assert(clampMin - tol <= v && v <= clampMax + tol);   // 失败 ⟹ 打印 "ouch U2V ! "

// 往返校验：decode(encode(v)) == v
assert(decode(encode(v)) == v);

// 幂等性检查：map(map(x)) == map(x)
assert(map(map(x)) == map(x));
```

**★ 三层校验体系**【确证】：

| 层 | 位置 | 校验内容 |
|---|---|---|
| 1 | 参数对象 `selfCheck()` | `decode(encode(v)) == v` ⟹ 量化可逆 |
| 2 | 插值器 `selfCheck()` | `map(inverseMap(v)) == v` ⟹ 映射可逆 |
| 3 | 映射器幂等性 | `map(map(x)) == map(x)` ⟹ 映射幂等 |

**设计意图**【推导】：把「参数映射是否正确」从**运行时故障**前移到**开发期断言**。幂等性检查是**运行时健康检查** —— 若映射不幂等，说明配置病态（如 clamp 边界与映射区间冲突）。

### 6.8 「代码即数据」与「数据即代码」的平衡

引擎在两个方向上都有极致的例子：

**数据即代码**（参数系统）：
- 322 个 `id` 值 → 字段偏移的跳转表 ⟹ **零运行时查表**
- 197 个逐层解析分支 ⟹ 每个参数一个硬编码偏移
- 6 级嵌套路径 ⟹ 12 B 标识 + 6 层迭代

**代码即数据**（数值层）：
- 6 种字符串加密编码 ⟹ 编译期生成
- 961 处混淆间接调用 ⟹ 目标拆成 `C` + `D`
- 9 项 Obf 常量表 ⟹ 编译期常量

**★ 权衡**【推导】：

| 方向 | 优势 | 代价 |
|---|---|---|
| 数据即代码 | O(1) 分派、零查表、缓存友好 | 代码体积大、增删参数需重新编译 |
| 代码即数据 | 灵活、可运行时修改 | 运行时开销、类型安全靠断言 |

**引擎的选择**【推导】：**热路径用「数据即代码」**（322 个跳转表 case、197 个硬编码偏移）⟹ 零运行时开销；**冷路径用「代码即数据」**（字符串表、混淆调用）⟹ 灵活性与反分析。

### 6.9 静态数据与动态行为分离

```c
// 88 B 描述：POD，无 vtable，可 memset 清零、可序列化
struct ParamDesc { int32_t type_id; void* name; ... };

// 48 B 对象：多态，vtable 承载行为
class ParamObj { virtual float max() const; virtual float encode(float) const; ... };
```

**设计意图**【推导】：

- **描述保持 POD** ⟹ 可直接 `memset` 清零、可序列化到预设文件
- **对象用 vtable** ⟹ min/max 的计算方式因参数类型而异（线性/对数/枚举/乐器特定）
- **两者分离** ⟹ 静态数据与动态行为解耦

**同一原则在别处**【推导】：`ipdata_pole_adata` 的 `log_x` / `log_y` / `ncol` 三个 flag 正交 ⟹ 数据表（静态）与插值行为（由 flag 选择）分离。

### 6.10 幂等优化的普遍应用

引擎在多处做「**恒等情形直接跳过**」的优化：

| 位置 | 恒等条件 | 跳过的工作 |
|---|---|---|
| `BufferGroup::scale` | `k == 1.0f` | 整段缩放循环 |
| `bg1_row_lerp` | `c == 1.0f` | 整段 lerp |
| `zero_diagonal` | 对角线已全 0 | $O(n)$ 清零 |
| `bg1_row_lerp` | `k < 2` | 单元素行的均值无意义 |
| 零激励快路径 | `exc_a == 0 && exc_b == 0` | B 缓冲区访问 |

**★ 恒等跳过是「零开销抽象」的具体形式**【推导】：调用方无需判断是否需要调用 ⟹ 接口保持统一 ⟹ 而恒等情形零成本。

### 6.11 混淆的「外清内浊」分布

| 类别 | 混淆 | 未混淆 |
|---|---|---|
| 预设 | `psterts` / `tuning_psterts` / `pstlots_ordder` / `pmgrets_gernaer` | `presets_ordering` / `presets_vst3_au` |
| 物理建模 | `frrbmmdpno` / `piano_foorvb` / `vpoino` / `pvnino` | `hammer_bounce` / `harp_and_pedals` |
| 参数 | `maram` / `marap_oo` / `qaram` | `param_group` / `param_ref` / `public_parameters` |
| 效果器 | `pcab_polynet` / `sbimpulse` / `woosh` | `chorus_effect` / `delay_effect` 等 12 个 |

**★ 混淆集中在引擎核心算法模块**【推导】：保护目标是 Pianoteq 的**物理建模算法**，而非通用基础设施。未混淆的 GUI 文件名对攻击者价值低（GUI 逻辑已由 JUCE 框架公开）。

**★ 混淆是部分的**（同一模块内有的文件混淆、有的不混淆）⟹ 可能是**逐文件手工混淆**或**按敏感度标记混淆**，非全量自动化。

**混淆手法**【推导】：局部字符重排（如 `presets` → `psterts`，位置 2–5 被重排），**非 Caesar 移位**；长度可变化（`presets_order` 13 字符 → `pstlots_ordder` 15 字符）⟹ **生成式混淆**（可能由工具随机产生），非确定性变换。

### 6.12 三棵源码树的分层

| 树 | 文件数 | 定位 |
|---|---|---|
| `com\` | 151 | **通用基础库** —— 可被其他 Modartt 产品复用（TEQ EQ 插件也用它） |
| `ptq\` | 155 | **Pianoteq 专属层** |
| `com\gmm\` | 10 | **自研稠密矩阵库** |

**`com\` 的 12 个子模块**：

| 子模块 | 文件数 | 职责 |
|---|---|---|
| `com\bas\` | 29 | 基础库（内存/线程/字符串/正则/序列化/加密） |
| `com\plug\` | 36 | GUI 公共组件 |
| `com\eng\` | 31 | 引擎公共（参数/MIDI/卷积/过采样/程序管理） |
| `com\dsp\` | 23 | DSP 公共（重采样/延迟/均衡/SIMD/混音） |
| `com\gmm\` | 10 | **自研稠密矩阵库** |
| `com\sta\` | 6 | 独立版公共 |
| `com\lm\` | 5 | 混淆模块（授权/加载） |
| `com\rev\` | 4 | **混响**（脉冲响应管理/合成/房间） |
| 其它 | 7 | `com\ptor\` / `com\juce-misc\` / `com\postpro\` / `com\prot\` |

**★ 为什么自研矩阵库而非用 Eigen**【推导】：

1. **实时性**：音频线程不能有动态内存分配 ⟹ 自研库可保证栈上运算、无分配
2. **确定性**：QR/LU 的数值行为可控（避免 Eigen 的版本差异）
3. **体积**：Eigen 头文件编译后体积大
4. **许可**：Eigen 是 MPL2 ⟹ 许可约束

**★ 提供的算法恰好覆盖音频 DSP 需求**【推导】：

| 算法 | 用途 |
|---|---|
| QR / Householder | 最小二乘拟合（极点/留数） |
| LU / 三角求解 | 线性方程组（滤波器系数、NR 求逆） |
| 对称矩阵 | 协方差/自相关矩阵 |

### 6.13 断言密度反映状态复杂度

| 模块 | 断言数 | 代码量 | 密度 |
|---|---|---|---|
| `ngeo_torgentor.cc`（引擎生成器） | **110** | 86 KB | 782 B/断言 |
| `param_ref.cc`（参数注册） | 46 | 95 KB | 2073 B/断言 |
| `frrbmmdpno.cc`（频域内核） | 57 | 102 KB | 1789 B/断言 |
| `ipdata_pole_adata.cc`（极点拟合） | 59 | 20 KB | **339 B/断言** |
| `param_group.cc`（参数组树） | 5 | 27 KB | **5366 B/断言** |

**★ 断言密度反映状态复杂度，而非代码量**【推导】：

- **引擎生成器**（110 次）⟹ 复音分配、音符状态机、乐器切换 ⟹ **状态组合爆炸** ⟹ 必须用断言锁定不变量
- **极点拟合**（339 B/断言）⟹ 每个极点/零点都有范围约束（幅值、频率、Q 值）
- **参数组树**（5366 B/断言）⟹ 树遍历逻辑简单 ⟹ 不变量少

**★ `FUN_14082c010`（768 B，7 次断言）** ⟹ **110 B/断言** ⟹ 断言密度最高 ⟹ 典型的 `init()` + 逐字段 `assert` 模式。

### 6.14 编译器的代码布局技巧

引擎的二进制里有几处**编译器生成的布局技巧**，对理解控制流很关键：

**group 1 入口前置**（5 字节差值）：

```asm
; group 1 目标 = group 0 目标 − 5 字节
mov   edi, 5              ; ★ group 1 专属
; group 0 目标（fallthrough）
mov   eax, [rax + 8]
and   eax, edi
```

**省去一次 `jmp`** ⟹ 减少分支预测压力。三个 getter 全部采用此布局。

**fallthrough 链**：索引表把相邻 case 映射到同一入口 ⟹ 199 个目标承载 322 个 case。

**冷热分离**：断言代码集中在函数尾部（`int3` 之前的冷区）⟹ 热路径紧凑。

**两张跳转表的成因**【推导】：同一个 `mask` 在两处使用（`ctx` 构造参数 vs 掩码校验操作数），中间隔了两个 `call`，寄存器不同 ⟹ 编译器未做公共子表达式消除 ⟹ 生成两张表。

---

## 7. 未还原清单

以下项的语义未能在本次分析中确定，列出以避免读者误认为已完全破解。

### 7.1 数学与数值层

| 项 | 状态 |
|---|---|
| Givens 参数求解中 `0.75` / `−0.4375` 乘数的数学含义 | 常量确证，语义未还原 |
| 秩裁剪阈值因子 1（读地址异常） | 现象确证，原因未还原 |
| `powf` 快速路径的精确边界条件 | 部分还原 |
| 三角求解（前代/回代）函数定位 | 强候选已定位，内部算法未完整还原 |
| `is_finite` 的调用者清单 | 部分 |

### 7.2 参数系统

| 项 | 状态 |
|---|---|
| 88 B 描述 `+0x28..+0x50` 两个 vector 的内容 | 布局确证，语义未还原 |
| `+0x18` 枚举 0..4 的确切语义 | 分布确证，语义未还原 |
| `type_id` 枚举语义（`0/10/11/12/13/14/15/16/17/18/20/32`） | 分布确证，语义未还原 |
| 322 个 `id` 值中 126 个未解析项 | 需逐项反汇编偏移表 |
| 66 个未被引用的槽位（尤其 `88..138` 连续 51 个） | 语义未还原 |
| 描述 #12 被 11 个 `id` 共享的原因 | 现象确证（废弃参数 vs 共享存储），未定 |
| 8 个名称构造器的完整签名 | 部分还原 |
| 41 个 `r8` 未解析的树节点 | 需跟踪寄存器来源 |
| 5 个顶层组与 38 类参数的精确映射 | 组 12 = Morphing 强证据，其余待证 |
| 二次复合插值的两次调用参数相同 | 反编译显示 `a == b`，待确认 |
| `[base+0x1B0]` 抖动模式枚举的完整语义 | 两函数中语义相反，待确认 |
| `FUN_1405918d0` 的 `0.02 > amp` 概率触发条件 | 条件几乎恒真，语义待确认 |
| 主控阶段四的 `s` / `d` 来源 | 未还原 |

### 7.3 DSP 内核

| 项 | 状态 |
|---|---|
| 模态内核的完整调用链（顶层钢琴 → 内核） | 数学确证，物理语义推测 |
| `SGen+0xF4` 的物理语义 | 本构建无消费者（死字段） |
| `MultiRParam` / `LayeredMultiRParam` 中的 "R" | 推测 = 衰减率 r，未验证 |
| `ModeleLoiTable` 的「非线性力-位移律查找表」解释 | 推测 |
| `Obf*` 11 个混淆类的职责 | 结构确证，语义未还原 |
| 顶层钢琴对象虚表槽 0 的语义 | 未还原 |
| 源表 `B` 的 3 列各自语义（`dim = 3`） | 未还原 |
| `ipdata_pole_adata` 的 `+0x4C` / `+0x4D` 标志语义 | 未还原 |
| 权重数组 `+0x6C8` 的其它消费者 | 部分 |

### 7.4 运行时与文件格式

| 项 | 状态 |
|---|---|
| 11 个混淆类家族的完整职责 | 结构确证，语义未还原 |
| CPU 能力枚举级别 `4` 的语义 | 枚举跳过 4，未还原 |
| 7 个未引用的延迟绑定槽位 | 保留槽位还是特定构建配置，未定 |
| 静态初始化段是否原本有效 | 无法区分「原本无效的自定义节」与「被清空」 |
| `i18n.db` 中 4 字节哈希表的索引算法 | 未破译 |
| `.ptq` XML 的具体 schema（元素名、属性、嵌套结构） | 字段名与编号确证，schema 未还原 |
| 前 7 个字段与 `serial` 的字段编号 | 未定位 |
| 一致性检查的具体校验项（编号 554–560 各自校验什么） | 未还原 |
| 混淆文件名的完整映射表 | 部分推测 |
| 混沌算法本身（生成式混淆的规则） | 未还原 |
| `0x1415a4558`（数学库加速等级）的写入方 | 语义已明，写入方未找到 |
| `HELLLLLLO` 诱饵串的用途 | 未还原 |
| 两套占位符机制（`%{...}` 与 `{}`）的分工 | 未还原 |

### 7.5 明确不做的事

- **未执行目标二进制**（按处置原则）⟹ 所有动态验证建议留待官方试用版
- **未分析授权/激活的内部逻辑**（按处置原则主动不分析）⟹ 仅记录接口结构
- GUI 细节（用户明确不关心）
- vst3 的深度反编译

---

## 8. 结语

Pianoteq 9 的引擎在数学层面是一个**成熟的物理建模合成器**，其设计呈现四条主线：

**一、数值基础扎实。** 复数运算、矩阵分解、定点幂、初等函数全部采用数值稳定形式 —— Smith 除法防溢出、Kahan 平方根防相消、Cody-Waite 归约防精度损失、Cephes 极小极大拟合优于泰勒级数、FMA 融合乘加减少中间舍入。每处优化都指向一个**具体的失效模式**，而非泛泛的「更快更准」。

**二、参数系统分层清晰。** 插值器（曲线映射）→ 曲线数据（分段求值）→ 量化器（离散化）三层正交；$\log X$ 与 $\log Y$ 自由组合出四种插值行为；参数描述（POD，88 B）与参数对象（多态，48 B）分离；编码用最近邻保证值域闭合、解码用线性量化服务 GUI 滑块、两者精确互逆并有往返校验。

**三、实时性能意识强。** SoA 布局、缓存求值、批量计算、零激励快路径、递归锁快速路径、忙等自旋、恒等跳过 —— 每处都是为音频实时性服务。**分解型系数的真实动机**在于 AVX 水平归约的成对批处理（省约 14% 向量运算）；精度方面实测无差异。

**四、契约验证完整。** 参数映射的双向契约 + 往返校验 + 幂等性检查 + 诊断函数，把正确性从运行时前移到开发期。断言密度反映状态复杂度 —— 引擎生成器 110 次断言（状态组合爆炸），参数组树仅 5 次（逻辑简单）。

**两条贯穿全局的原则**：

- **无分支**：denormal 冲刷、`is_finite`、NaN 检测、最近邻搜索、绝对值/取负全部无分支 —— 音频线程中分支预测失败会破坏实时性。
- **精度按误差预算分配**：DSP 层与极点拟合用 `float`（吞吐优先 / 模型误差主导），数学库用 `double` 复数（舍入误差主导）。

**反分析手段是系统性的但非密码学的**：961 处混淆间接调用、字符串加密的 6 种编码与 64–86% 诱饵率、Base32 标识符与 Adler-32 校验、哈希随机化 —— 目标是**放大静态分析成本**，而非防内存转储（表是明文常量，运行时断点可直接读出）。

本文刻意略去了全部反汇编细节。原始的逐地址论证（含六条方法论纠正、七项篡改痕迹取证、以及约 100 条遗留项）保存在配套文档中。

**本项目的分析全部为静态只读。目标二进制未被执行。**
