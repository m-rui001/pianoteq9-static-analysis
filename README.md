# Pianoteq 9 静态逆向分析

对 `Pianoteq 9.0.2`（被篡改的破解版）二进制做的**纯静态逆向分析**，产出中文技术文档。
重点是**数学原理**与**人类可读的代码重建**，而非反汇编细节。

---

## 文档入口

| 文档 | 说明 |
|---|---|
| **[docs/Pianoteq9_Engine_Design.md](docs/Pianoteq9_Engine_Design.md)** | ★ **推荐从这里读** —— 隐藏全部反编译细节，聚焦数学原理与可读 C/C++ 重建 |
| [docs/Pianoteq9_Deep_Reverse.md](docs/Pianoteq9_Deep_Reverse.md) | 主文档：113 轮逐地址逆向论证，含全部纠正记录 |
| [docs/appendix_G_dsp_kernel.md](docs/appendix_G_dsp_kernel.md) | DSP 内核专题：内核数学的完整展开 |
| [docs/appendix_E_addresses.md](docs/appendix_E_addresses.md) | 地址索引：常量、函数、表、字符串的完整映射 |
| [docs/appendix_A_parameters.md](docs/appendix_A_parameters.md) | 参数索引表（311 个用户参数 + 14 个内部参数） |
| [docs/appendix_B_automation.md](docs/appendix_B_automation.md) | JSON-RPC 37 方法 + RT 黑板 31 动作 + OSC 端点 |
| [docs/appendix_C_instruments.md](docs/appendix_C_instruments.md) | 57 台内置乐器描述符 |
| [docs/appendix_D_source_paths.md](docs/appendix_D_source_paths.md) | 200 条内部源文件路径 |
| [docs/appendix_F_ranges.md](docs/appendix_F_ranges.md) | 164 项标量属性：范围 / 默认值 / 标度模式 |
| [MEMORY.md](MEMORY.md) | 轮次纪要：每轮的核心发现、纠正、遗留项 |
| `docs/archive/` | 压缩归档（§7.1–§7.88、附录 G §3.1–§3.88 等全文） |

### 引擎设计解析的内容结构

`Pianoteq9_Engine_Design.md`（约 5,460 行 / 174 个小节）：

| 章 | 内容 | 关键数学 |
|---|---|---|
| §1 | 数学基础层 | Smith 除法 / Kahan 平方根 / 相位对齐 / Cayley-Hamilton / 系数闭式 / Cody-Waite 归约 / 牛顿-拉夫逊求逆 |
| §2 | 参数系统 | 六层路径求值 / 编码解码互逆 / 三态比较器 / 折线简化 / 参数→系数管线 / 加权几何平均 |
| §3 | 音频 DSP 内核 | 二阶谐振器 / 分解型动机 / 频率权重极值 / 加权 Gram-Schmidt / 分音裁剪 / 频域合成 |
| §4 | 运行时基础设施 | SIMD 分派 / API 虚拟化 / 间接调用混淆 / 字符串加密 / Base32 / 递归锁 / CFG |
| §5 | 文件格式 | `.ptq` XML / 资源容器 / 乐器描述符 / 自动化接口 / i18n |
| §6 | 设计模式总结 | 14 条贯穿全局的设计原则 |
| §7 | 未还原清单 | 按模块分类的遗留项 |

---

## 核心发现

**声音合成核心**：每个分音一个**二阶递归谐振器**（biquad 状态型）的模态库，
以 4 分音为一组用 SSE 推进（AVX 下 8 分音一组）。

| 路径 | 每迭代采样数 | 每外层迭代分音数 | 递推形式 |
|---|---|---|---|
| SSE 衰减 | 4 | 8（2 组 × 4） | 分解型 |
| SSE 激励 | 4 | 8 | 分解型 |
| AVX 衰减 | 4 | 16（2 组 × 8） | 分解型 |
| AVX 激励 | 2 | 8（1 组） | 分解型 |

**本构建只有两条活跃路径**（SSE 分解型 / AVX 分解型）—— 惰性工厂硬编码 `level = 2`，
FPU 两个实现类及其 8 个内核全是死代码。

**分解型系数的真实动机**：不是精度（float32 实测 12 组工况无差异），
而是 **AVX 水平归约的成对批处理** —— 内层循环 4 个 `vperm2f128` 而非 8 个，省约 14% 向量运算。

**频率权重是带通型**（峰值 $\omega^* = 2\arccos((2k)^{-1/4})$），而非低通。

**两个钳位各防一个边界**：
- $\omega \le 0.9\pi$ 防 $c_A \to -\infty$（$\omega \to \pi$）
- $\cos\omega \le 0.99999988$ 防 $c_B/c_A \to -4$（$\omega \to 0$ 退化到 DC）

---

## 处置原则

本项目的分析**严格遵守**以下约束：

1. **未执行目标二进制** —— 不启动 GUI、不发起 RPC、不加载 vst3
2. **未分析、未实现、未生成**任何授权绕过 / 激活破解逻辑 —— 文档仅记录接口**结构**（方法名、签名、端点）
3. **未修改**第三方参考仓库
4. 所有结论均来自静态证据，可复现

目标二进制被判定为**不可信来源**：Authenticode 校验 `HashMismatch`、
导入表被劫持到 `ptq902p.dll`、代理 DLL 含伪造身份常量。

---

## 方法论

### 工具链

- Python 3.13 + `pefile` + `capstone 5.0.7`
- Ghidra 11.4.2 + Temurin JDK 21

### 证据分级

| 标记 | 含义 |
|---|---|
| **【确证】** | 由控制流与数据流唯一确定，语义无歧义 |
| **【推导】** | 由确证事实加数学/工程约束推出，逻辑链完整但有替代解释 |
| **【推测】** | 符合证据但缺乏独立验证，读者应保留判断 |
| **【未还原】** | 结构已知，语义未能确定 |

### 七条方法论纠正

1. 只匹配 `lea r64,[rip+disp32]` 的 xref 工具会漏引用 ⟹ 需用全 RIP-relative 扫描
2. 「无 RUNTIME_FUNCTION」不构成诱饵证据
3. 只匹配 `rel32` 的 xref 工具会漏间接调用 ⟹ 需用间接调用扫描
4. 「RIP-relative 报 0 处写」≠「无写入」
5. 「某地址 0 处引用」≠「该表无引用」⟹ 需区间/全量扫描
6. 「读取到的字节」≠「磁盘上的字节」⟹ 必须严格按 `SizeOfRawData` 边界
7. 「部分扫描」的统计不可外推 ⟹ 需全量遍历

### 复现

```bash
# 资源容器：整体 XOR 0x55 解密
python work/rsrc_dump.py "Pianoteq 9.exe" presources_dec.bin

# 目录解析 + MD5 校验（1055/1056 通过）
python work/rsrc_index.py presources_dec.bin

# 虚表枚举（按类名正则）
python work/vtable.py "mdrt::Obf" "mdrt::SGenImpl" "mdrt::VPiano::vftable$"

# 字符串 + 交叉引用普查
python work/census_explore.py exe "ptq\\\\" 400
```

> 注：`work/`（分析脚本与中间产物）与 `tools/`（Ghidra/JDK）未入库，
> 复现需自行准备工具链。

---

## 统计

| 项 | 数量 |
|---|---|
| 分析轮次 | 113 |
| 文档总行数 | 约 109,000（含归档） |
| 识别函数 | 33,781 |
| 符号 | 308,448 |
| 虚表 | 7,238 |
| `mdrt::` 类 | 799 |
| 内部源文件路径 | 200+（三棵源码树 306 文件） |
| 解析预设 / 乐器 | 788 / 57（0 错误） |
| 资源条目 MD5 校验 | 1055 / 1056 通过 |
| 标注的旧结论纠正 | 28 处 |

---

## 许可

[MIT](LICENSE)

本仓库仅包含**分析文档与脚本**，不含任何目标二进制、音频资源或受版权保护的内容。
文档中出现的商标、类产品名归各自所有者所有，此处仅作技术性引用。
