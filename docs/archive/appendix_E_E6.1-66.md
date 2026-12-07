# 归档：附录 E §E.6.1 – §E.6.66（第一轮 – 第二十六轮）

> 由 `docs/appendix_E_addresses.md` 于压缩时抽出。原行号 L112–L4956，共 4845 行。
> 归档文件：`docs/archive/appendix_E_addresses.FULL.md` 为压缩前的完整副本。

---

### E.6.1 实例化与分派

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407e8c00` | **惰性 SGen 工厂**（46 B）：`if (*p == 0) FUN_1407edef0(p, 2)` —— **`level=2` 硬编码**；写 `SGen+0xF4` | 确证 |
| `0x1407e8c17` | 全 `.text` 唯一的外部 `call FUN_1407edef0`（在 `FUN_1407e8c00` 内） | 确证 |
| `0x1407edf42` | `FUN_1407edef0` 自身的 level 3→2 降级递归调用 | 确证 |
| `0x1407edef0` | SGen 工厂（471 B）：`level` 0/1 → FPU（`operator_new(0xf8)`），2 → SSE（`operator_new(0x100)`） | 确证 |
| `0x1407edfba` | SSE 构造里写 `SGen+0xF8 = CPU 特性字 DAT_1415e6bbc 的 bit 5`（AVX 标志） | 确证 |
| `0x1407edf8a` | 写 `SGen+0xE4`（由 `shr` 循环算出的 log2，值 = 2） | 确证 |
| `0x1415e6bbc` | CPU 特性字（bit 5 = AVX） | 确证 |

### E.6.2 owner 初始化链

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407ea020` | **owner 初始化**（3,306 B）；调用者 `FUN_1404030e0`(2,309 B) / `FUN_14082c890`(854 B) | 确证 |
| `0x1407ea0cf` | `mov qword ptr [r14+0x810], 1` —— **节流上限 N = 1（本构建未启用）** | 确证 |
| `0x1407ea0a0` | 写 `owner+0x0C = 常量 / param_2[0]`（常量/采样率） | 确证 |
| `0x1407ea0aa` / `0x1407ea0b7` / `0x1407ea0c8` | 写 `owner+0x768` / `+0x76C` / `+0x770` | 确证 |
| `0x1407ea0e2`–`0x1407ea13f` | 按 `param_2[0x24]` 写 `owner+0x774` / `+0x778`（1e-6/5e-5、1e-4/1e-4、1e-6/1e-6、1e-9/1e-9） | 确证 |
| `0x1407ea450` / `0x1407ea464` / `0x1407ea46d` / `0x1407ea484` | 分配 `owner+0x20` / `+0x48` / `+0xE8` / `+0xC0` 四个缓冲区 | 确证 |
| `0x1407ea4f3`–`0x1407ea59e` | **按浮点索引表查表填充**这四个数组 + `owner+0x1B0`（分组内差分） | 确证 |
| `0x1407ead10` | 栈上构造分块描述符（847 B） | 确证 |
| `0x1407edb50` | **SGen 缓冲区设置**（580 B）：块数上限 3、写 `+0xA8`/`+0xB0`/`+0xF0`、分配 A/B/C/D | 确证 |
| `0x1407edbec` | 写 `SGen+0xF0 = param_3`（激励开关，= `FUN_1407ea020` 的 `param_2[0x04]`） | 确证 |

### E.6.3 激励、权重与 R

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407eb610` | **激励信号发生器**（1,309 B，唯一调用者 `FUN_1407ecbb0`）：三段输出 + 复数旋转 `z'=(d−jc)·z` | 确证 |
| `0x1407ee0d0` | **频率相关权重**（807 B，唯一调用者 `FUN_1407ee720`）：`k²/(tan²(ω/2)+1+C·k)` | 确证 |
| `0x1407efaa0` | `FUN_1407ee0d0` 的调用点（7 参数，xmm0/rdx/r8/r9 + 3 栈） | 确证 |
| `0x1407ee720` | 系数生成（5,233 B）：阶段 A 线性变换 + 阶段 B 分段二次修正 | 确证 |
| `0x1410f0210` | `simd_vector` 描述符构造器（77 B）：`{count, data_ptr, n4, n4, 0}`，要求 `count & 0xf == 0`；断言 `com\dsp\simd_vector.cc:0x195` | 确证 |
| `0x1410f0fa0` | 缓冲区分配/调整 | 确证 |
| `0x1410f0360` | 缓冲区释放 | 确证 |

### E.6.4 渲染主循环与参数接口

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1408252d0` | **渲染主循环**（5,318 B），源文件 `ptq\eng\ngeo_torgentor.cc` | 确证 |
| `0x140826618` | 失控检测分支入口（读 `owner+0x2EA0`/`+0x2EA4`/`+0x2EA5`/`+0x2EA8`/`+0x2EB5`/`+0x2F04`/`+0x138`/`+0x80`/`+0x78`/`+0x60`/`+0x68`/`+0x12C`/`+0x6C`） | 确证 |
| `0x14082676c` | `call FUN_14110e9b0` —— 打印 `out-of-control[...]` 诊断串 | 确证 |
| `0x1408212f0` | 另一个调用 `FUN_140404xxx` setter 族的大函数（6,859 B） | 确证 |
| `0x140404090` / `0x140404030` / `0x140404020` / `0x140403fd0` / `0x140404040` | 5 个 **9 字节 setter**（`movss` + `ret`），写 `owner+0x8C4`/`+0x8F0`/`+0x8F8`/`+0x8D4`/`+0x8DC` | 确证 |
| `0x140403fe0` | 58 B setter：`owner+0x8CC` + `+0x924`/`+0x925`，条件清零 | 确证 |
| `0x140404050` | 63 B setter：`owner+0x834` + `+0x8BC`，断言 `sygeg_*.cc:0x22` | 确证 |
| `0x1404040a0` | 195 B setter：**指数参数斜坡** `owner+0x8E8 = powf(新/旧, 1e-5f·分音数·k/速率)`；断言 `:0x41` / `:0x42` | 确证 |
| `0x1407e8600` | **SGen 析构**（273 B）：`vtable[0](this,1)` + 释放 16 个缓冲区 + 2 个元素数组 | 确证 |
| `0x1407e85a0` | `owner+0x268` 处 10 个 0x70 元素的析构函数 | 确证 |
| `0x140229810` | 4 B 恒等函数（读 `kn` / `lm` 用） | 确证 |
| `0x140257010` | 3 B 解引用（读 `mc` 用） | 确证 |
| `0x14143c0a0` | **`powf`**（3,443 B，40 个调用者） | 确证 |
| `0x140828a70` | 渲染单个声部（声部对象 0x1C8 = 456 B，数组在 `owner+0xB78`） | 确证 |

### E.6.5 分音裁剪（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407ee400` | **分音裁剪主函数**（796 B，唯一调用者 `FUN_1407ecbb0`）：按 `owner+0x110[i] ≤ (owner+0x774)²` 裁掉分音，用块内最后一个分音覆盖，`block[+0x0C]` 减 1；阶段 2 按 4 分音一组求和写 `owner+0x258`。断言 `sygeg_bottlegor.cc:0x447` | 确证 |
| `0x1407e8830` | **逐分音能量估计**（965 B）：`e[i] = ((D−C·G)·H)² + ((C·G+D)/2)²`，`C`/`D` = SGen 的 `y[n−2]`/`y[n−1]`，`G = owner+0xE8`，`H = owner+0xC0`，输出 `owner+0x110`；支持 `gs=1`（标量）与 `gs=4`（4 路 `minps`），断言 `sygeg_bottlegor.cc:0xe9` | 确证 |
| `0x1407ed8f0` | 用 `+0xE4` 泛化索引把 `src` 分音的系数/增益搬到 `dst`（404 B）；**§7.15 泛化索引的另一个使用者** | 确证 |
| `0x1407ee5db` / `0x1407ee5f4` / `0x1407ee562` / `0x1407ee41c` | `FUN_1407ee400` 里读 `owner+0x788` / `+0x7B8` / `+0x188` / `+0x110` | 确证 |

### E.6.6 分音序号表与查表（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407eaf0b` / `0x1407eaf0e` | `FUN_1407ead10` 初始分音筛选：`comiss xmm2, xmm6; jbe` —— 低于阈值不保留 | 确证 |
| `0x1407eaf18` / `0x1407eaf24` | `cvtsi2ss xmm0, rax; movss [rax+rcx*4], xmm0` —— `owner+0x188[ebp] = (float)原始分音序号` | 确证 |
| `0x1407eaf4a` / `0x1407eaf4e` | `cmp rdx, 3; jae → 断言` —— 块数上限 3 | 确证 |
| `0x1407eaf6c`–`0x1407eaf8c` | 对齐规则：`align = max(4, *(int*)(SGen+0xE8))`（SSE 8 / AVX 16），块终点向上取整 | 确证 |
| `0x1407eafa5` / `0x1407eafaa` | `mov eax, 0x49742400; rep stosd` —— 块间对齐槽位填 **`+1e6f`**（精确 1000000.0）哨兵 | 确证 |
| `0x1407ea9f3` | `cvttss2si rdx, [r11 + r8*4]` —— `idx = (int)owner+0x188[i]`，**首次确证 `owner+0x188` 是索引表** | 确证 |
| `0x1407ea9fb` / `0x1407ea9ff` | `owner+0x6F0[i] = 源对象C[idx]` | 确证 |
| `0x1407eaa1b` | `mov dword ptr [r14 + 0x800], 0xc9742400` —— **`-1e6f`**（精确 -1000000.0）哨兵 | 确证 |
| `0x1407ed7a9` / `0x1407ed7b6` / `0x1407ed7ba` | `FUN_1407ed4c0`：`mov r8, [rsi+0x6f0]`、`mov rbx, [SGen+0x58]`、`cmp eax, 4; jb` —— `owner+0x6F0` 与 SGen C 缓冲区一起 4 路处理 | 确证 |
| `0x14082292d` / `0x14082293d` | **误报排除**：`rax = *(longlong*)(r14+0x1238)` 是另一个对象，其 `+0x6F0` 与 owner 无关 | 确证 |

### E.6.7 频率权重与加权 Gram-Schmidt（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407efa51` / `0x1407efa59` | `FUN_1407ee0d0` 的门控：`cmp byte ptr [r14+0x718], 0; je` | 确证 |
| `0x1407efa64` | `mov rdx, [r14 + 0x78]` —— **`*(owner+0x78)` 是 data pointer**（`C[i]` 数组基址） | 确证 |
| `0x1407efa6f` | `call 0x1410f0210` —— `simd_vector` 构造器，`rcx = &local_140` | 确证 |
| `0x1407efaa0` | `call 0x1407ee0d0`（7 参数） | 确证 |
| `0x1407ee127` / `0x1407ee143` / `0x1407ee14b` | `mov rdi,[rdx]`=sin ω / `mov r14,[r8]`=cos ω / `mov r15,[r9]`=C[i] | 确证 |
| `0x1407ee137` | **`mov r12, [r13 + 0x468]` —— `*(owner+0x260+0x468)` = `*(owner+0x6C8)` = 输出数组** | 确证 |
| `0x1407ee250` | `mov rdx, [r13 + 0x468]` —— 标量路径的输出基址 | 确证 |
| `0x1407ee257` | `movss xmm3, [rip - 0x7d7283]` —— 目标 `0x140016fdc` = `0x3f800000` = **1.0f** | 确证 |
| `0x1407ee290`–`0x1407ee2c0` | 公式 `out[i] = k²/(tan²(ω/2) + 1 + k·C[i])` 的逐条实现 | 确证 |
| `0x1407ee3f2` | **`jmp 0x1407e9900` —— tail call**（`rcx=owner+0x260`, `edx=start`, `r8d=end`） | 确证 |
| `0x1407e9900` | **加权 Gram-Schmidt 正交化**（1,820 B，唯一调用者 `FUN_1407ee0d0`）；权重 `W = *(anchor+0x468)` = `owner+0x6C8`；断言 `sygeg_bottlegor.cc:0x240` / `0x252` | 确证 |
| `0x1407ed4c0` | 逐声部共鸣/反馈（940 B，唯一调用者 `FUN_1407ecbb0`，门控 `owner+0x718`）：点积 → 门限 → 增益回写 SGen D 缓冲区；末尾对 SGen C 缓冲区与 `owner+0x6F0` 求点积 | 确证 |

### E.6.8 `simd_vector` 签名、诊断参数歧义、音符释放判据（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1410f0210`–`0x1410f024a` | `simd_vector` 构造器（77 B）：`(out /*rcx*/, data_ptr /*rdx*/, count /*r8*/)`；描述符 `{count, data_ptr, (ptr+3)>>2, (ptr+3)>>2, 0}` | 确证 |
| `0x1410f0229` / `0x1410f022d` | `test r8b, 0xf; jne` —— `count` 必须 16 对齐，否则断言 `com\dsp\simd_vector.cc:0x195` | 确证 |
| `0x1407ee7aa` | `mov r14, rcx` —— `FUN_1407ee720` 的 `param_1` = owner | 确证 |
| `0x1407ececc` / `0x1407ececf` | `mov rcx, rsi; call 0x1407ee720` —— 唯一调用者 `FUN_1407ecbb0` | 确证 |
| `0x140825320` | `mov rbp, rcx` —— `FUN_1408252d0` 的 `param_1` = owner | 确证 |
| `0x140825726`–`0x14082575a` | 累加 SGen #1（`owner+0x168`）的 `block[+0x0C]` 得到总分音数 | 确证 |
| `0x140826641` / `0x140826634` / `0x140826627` | `movss xmm11,[rbp+0x78]`（`ve`）/ `movss xmm10,[rbp+0x80]`（`a`）/ `movss xmm9,[rbp+0x138]`（`p`）—— 三者读的都是 `simd_vector` 描述符字段，物理意义为无 | 确证（纠正） |
| `0x140826470` / `0x140826477` | 释放判据门控：`cmp byte ptr [rbp+0x1741], 0; je` | 确证 |
| `0x140826479`–`0x1408264ab` | 累加 SGen #2（`owner+0xF18`）的 `block[+0x0C]` | 确证 |
| `0x1408264ad`–`0x1408264c3` | `test r13d,r13d; jne` / `cmp byte ptr [rbp+0x2ea4],0; je` / `cmp byte ptr [rsp+0x1a8],0; jne` | 确证 |
| `0x1408264c5` | `mov dword ptr [rbp + 0x2ea0], 4` —— `fn = 4`（音符结束状态） | 确证 |
| `0x14082135c` / `0x140821363` / `0x140821be8` | `FUN_1408212f0` 的 `rsi = param_1`，带 `+0x2F98`/`+0x2FC0`/`+0xDE0` —— **不是 owner** | 确证 |

### E.6.9 `SGenGroup` 多实例与音符触发链路（第七轮追加，根因纠正）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x14082bd38` | `FUN_14082bcf0`：`mov rsi, rcx` —— `param_1` = 外层 owner（带 `+0x2F70`） | 确证 |
| `0x14082beda` / `0x14082bee8` | `lea rcx, [rsi + 0x168]; call 0x140403ed0` —— **`SGenGroup` A 基址 = 外层 owner + 0x168** | 确证 |
| `0x140403eed` / `0x140403ef9` | `mov rbx, rcx` / `mov byte ptr [rbx+0x80c], 1` —— 重算标志在 `SGenGroup+0x80C` | 确证 |
| `0x140403f0c` | `call 0x1407ecbb0`（`rcx = SGenGroup` A） | 确证 |
| `0x1407ecc04` | `mov rsi, rcx` —— `FUN_1407ecbb0` 的 `param_1` = `SGenGroup` A | 确证 |
| `0x1407ececc` / `0x1407ececf` | `mov rcx, rsi; call 0x1407ee720` —— `FUN_1407ee720` 的 `param_1` = `SGenGroup` A | 确证 |
| `0x14082c89c` | `FUN_14082c890`：`mov rbx, rcx` —— `param_1` = 外层 owner | 确证 |
| `0x14082cab6` | `lea rdi, [rbx + 0xde0]` —— `SGenGroup` B 容器 | 确证 |
| `0x14082cb25` / `0x14082cb48` | `lea rcx, [rdi + 0x138]` / `mov r8, rdi` —— `FUN_1407ea020` 的 `param_1` / `param_3` | 确证 |
| `0x14082cb7f` | `call 0x1407ea020` —— **`FUN_1407ea020` 的唯一调用者** | 确证 |
| `0x14082cb84` | `mov byte ptr [rdi + 0x961], bpl` —— **`owner+0x1741` 释放门控的写入方** | 确证 |
| `0x14082cba9` / `0x14082cbb6` | `cmp byte ptr [rbx+0x1741], dl` / `mov byte ptr [rbx+0x1742], dl` —— 镜像标志 | 确证 |
| `0x14082c901` | `mov dword ptr [rbx + 0x2ea0], 2` —— `fn = 2`（分支 A） | 确证 |
| `0x1407ea05d` / `0x1407ea060` / `0x1407ea068` | `mov rsi, r8` / `mov r13, rdx` / `mov r14, rcx` —— `FUN_1407ea020` 参数映射 | 确证 |
| `0x1407ea19e`…`0x1407ea87d` | 18 个 `call 0x1410f0fa0`，`rcx` 全为 `[r14 + X]` 或 `[r12 + 0x280]` | 确证 |
| `0x1407ea846` | `lea r12, [rdi + r14]`（`rdi = *(r14+0x188)`）—— **`+0x188` 存的是相对偏移** | 确证 |

### E.6.10 `param_2` 语义、`bzzmode` 诊断路径、`nb_planes`/`nc` 命名（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407ea155`–`0x1407ea1c1` | `param_2[0x08]`（`nb_planes`）：`cmp eax,3; ja` 断言 → `mov [r14+0x1D8], rax` → 分配循环 `n` 次，目标 `SGenGroup + (i+0x0C)×0x28` | 确证 |
| `0x1407ea19e` / `0x1407ea1b7` | `call 0x1410f0fa0`（分配）/ `call 0x1410f16c0`（释放旧缓冲区） | 确证 |
| `0x1407ea1c9`–`0x1407ea1f2` | 分块对齐：`align = max(4, SGen+0xE8)`；`总容量 = align×(nb_planes−1) + param_3[0x00]×param_3[0x04]` | 确证 |
| `0x1407ea1f4`–`0x1407ea20d` | `SGenGroup+0x718` 门控：`= (owner_sub[+0x08]!=0) \|\| (owner_sub[+0x0C]!=0)` | 确证 |
| `0x1407ea215`–`0x1407ea236` | `bzzmode` 异常分支：`(nb_planes>1) \|\| (nc>1) && DAT_1415e5d58 < 1`；计数器自增写回 | 确证 |
| `0x1415e5d58` | **`DAT_1415e5d58`** —— 「只报告一次」节流计数器（初值 0） | 确证 |
| `0x140089568` | 诊断消息 `"bzzmode while nb_planes={} nc={}"`（32 B，fmt 风格 `{}`） | 确证 |
| `0x140080700` | `std::string` 的 `{_Mysize=0x20, _Myres=0x2F}` 常量 | 确证 |
| `0x140225f50` | `operator new`（`mov ecx, 0x30` → 分配 48 B） | 确证 |
| `0x1407e8220`–`0x1407e82c9` | `FUN_1407e8220`（170 B）：`std::string` SSO 判定 `[rdx+0x18] > 0xF` + 34 元素数组描述符打包 → `FUN_14116e120` | 确证 |
| `0x1407ea28f` / `0x1407ea2a6` | `lea r8,[r13+8]; call 0x1407e8220` —— 唯一调用点 | 确证 |
| `0x1407ea3e4`–`0x1407ea407` | `param_2[0x0C]`（f32）+ `param_2[0x08]`（i32）→ 局部 `param_4` → `call 0x1407ead10` | 确证 |
| `0x1407ea40f`–`0x1407ea41b` | `param_2[0x04]` → `FUN_1407edb50` 的 `param_3` | 确证 |

### E.6.11 `FUN_1407ee400` 完整还原与 X/Z 语义（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407ee408` / `0x1407ee70a` | `cmp byte ptr [rcx+0x18], 0; jne` —— 断言 `sygeg_bottlegor.cc:0x447` | 确证 |
| `0x1407ee41c`–`0x1407ee442` | `FUN_1407e8830(s, H[+0xE8], G[+0xC0], E[+0x110], exc)` —— 参数顺序 | 确证（纠正） |
| `0x1407ee447`–`0x1407ee456` | `thr2 = g[+0x774]²`；`comiss thr2, e0; jbe` —— 未低于阈值则不裁剪 | 确证 |
| `0x1407ee4b3`–`0x1407ee4c0` | `comiss xmm6, [E + i*4]; jbe` —— 逐分音能量判据 | 确证 |
| `0x1407ee4c6`–`0x1407ee4d6` | `test r12b,r12b; jne` / `cmp byte ptr [rsi+0x718], r13b; jne` —— 走"只清零"路径 | 确证 |
| `0x1407ee4ef`–`0x1407ee607` | 13 个数组同步搬移（`+0x110`/`+0xE8`/`+0xC0`/`+0x20`/`+0x1B0`/`+0x48`/`+0x188`/`+0x70`/`+0x98`/`+0x138`/`+0x160`/`+0x788`/`+0x7B8`） | 确证 |
| `0x1407ee586`–`0x1407ee5d5` | `cmp r15d,1; je` —— **`+0x138`(X)/`+0x160`(Z) 仅在 `exc == 1` 时搬移** | 确证 |
| `0x1407ee61e`–`0x1407ee633` | 只清零路径：`s[+0x80][i]=0`（D 缓冲区）、`s[+0x58][i]=0`（C 缓冲区） | 确证 |
| `0x1407ee615` | `call 0x1407ed8f0`（SGen 同步） | 确证 |
| `0x1407ee6a1`–`0x1407ee6db` | 能量求和循环：`i0 = start>>2`，`i1 = (start+3+cnt)>>2`，`addps` 累加 | 确证 |
| `0x1407ee6e6`–`0x1407ee6fa` | SSE 水平归约：`movhlps` + `addps` + `shufps` + `addss` → `movss [rsi+0x258], xmm1` | 确证 |

### E.6.12 R 软钳位、cos ω 钳位、denormal 无分支保护（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407eef04`–`0x1407eef13` | 软钳位门控：`movss xmm0,[r14+0x7ec]; ucomiss xmm0, xmm10; jp/je`（`xmm10 = 1.0f` @ `0x1407ee99e`） | 确证 |
| `0x1407eef19`–`0x1407eef42` | `slope = −1 / max(C−B, 1e-5)`；`B=[r14+0x7F0]`, `C=[r14+0x7F4]`, eps=`0x140047548`=`9.999999747e-06`, 分子=`0x140016ffc`=`-1.0` | 确证 |
| `0x1407eef62`–`0x1407eef88` | 分支 1：`R[i] < B` ⟹ `out[i] = A·D + Roff[i]` | 确证 |
| `0x1407eef90`–`0x1407eefcf` | 分支 2：`B ≤ R[i] < C` ⟹ `out[i] = (t²·(A−1)+1)·D + Roff[i]`，`t=(R−C)·slope` | 确证 |
| `0x1407eedd8`–`0x1407eede8` | cos ω 钳位门控：`comiss 0.5, [r14+0x780]; jbe`（`0.5` = `0x140016fc4`） | 确证 |
| `0x1407eee0e` | `mov dword ptr [r8+rcx*4], 0x3f7fffef` —— **cos ω := 0.99999988f** | 确证 |
| `0x1407eee1a` | `mov dword ptr [rax+rcx*4], 0x4481853a` —— **Roff := 1044.4158f** | 确证 |
| `0x1407eeac5`–`0x1407eeae8` | denormal 无分支保护：`andps`(abs) + `cmpleps` + `andnps`/`andps`/`orps` | 确证 |
| `0x1407ee9cd` / `0x1407ee9d8` | `cmp byte [r14+0x18], 0; jne` / `test dl, dl; je` —— 本段的两道门控 | 确证 |
| `0x1407eea32`–`0x1407eea53` | 前置混合 `v = (src·(P−1) + dst)·scale`，`P = [r14+0x804]` | 确证 |
| `0x1407eea6c`–`0x1407eeaad` | 数学函数选择：`FUN_141101b80`（`ebx==0 && 门控==0`）vs `FUN_141101eb0` | 确证 |
| `0x1407eee2c`–`0x1407eeecb` | 4 路展开增益循环 `dst = src·[r14+0x7F8] + xmm9`，每次 64 B | 确证 |
| `0x1407eeff9`–`0x1407ef02d` | `xmm9 = (float)[r14+0x768] × [r14+0xC] × CONST × (float)[r14+0x810]`，`shufps` 广播 | 确证 |

### E.6.13 SGen 工厂 `FUN_1407edef0` 与三虚表（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407edf04`–`0x1407edf18` | `old = *slot; if (old) { old->vtable[0](old, 1); *slot = NULL; }` —— 析构旧实例 | 确证 |
| `0x1407edf1b`–`0x1407edf34` | 类型分发：`edi==0` / `edi-1==0` / `edi-2==0` / `edi-1==0`(即 3) / else 断言 | 确证 |
| `0x1407edf4c`–`0x1407edf51` | 类型 2：`mov ecx, 0x100; call 0x1414203c8`（`operator_new`，256 B） | 确证 |
| `0x1407edf63` | `call 0x1407e8300` —— SGen Base ctor（三处共用） | 确证 |
| `0x1407edf6c` | `lea rax, [rip-0x764a93]` → vtable `0x1400894e0`（类型 2） | 确证 |
| `0x1407edf76`–`0x1407edf8a` | `+0xE0 = 1`；`log2(4)=2` 折叠循环 → `+0xE4 = 2` | 确证 |
| `0x1407edf99`–`0x1407edfd0` | `+0xE8 = +0xEC = 8`；`bt [CPU_FEATURES], 5; setb` → `+0xF8`；AVX ⟹ 16 | 确证 |
| `0x1407edfe4`–`0x1407ee02b` | 类型 1：`operator_new(0xF8)`、`+0xE0=0`、`+0xE4=0`、`+0xE8/+0xEC=1`、vtable `0x1400894b0` | 确证 |
| `0x1407ee035`–`0x1407ee07c` | 类型 0：同上，vtable `0x140089480` | 确证 |
| `0x1407edf3a`–`0x1407edf47` | 类型 3：`mov edx, 2; call 0x1407edef0` —— 类型 2 的别名 | 确证 |
| `0x1407ee087`–`0x1407ee08d` | `mov rcx,[rsi]; mov eax,[rsi+8]; mov [rcx+0xf4],eax` —— **`+0xF4` 回填** | 确证 |
| `0x1407ee0a3`–`0x1407ee0a8` | 断言：`mov edx, 0x6a`；串 @ `0x140089510` = `ptq\eng\sygeg_bottlegen_pimp_see.hh` | 确证 |
| `0x1407e8c06`–`0x1407e8c22` | 惰性工厂 `FUN_1407e8c00`：`cmp qword [rcx],0; mov [rcx+8],edx; jne`；未创建则 `mov edx,2; call 0x1407edef0`；回填 `+0xF4` | 确证 |

**三虚表槽位**（确证）：

| 类型 | vtable | 槽[0] | 槽[1] | 槽[2] | 槽[3] | 槽[4] | 槽[5] |
|---|---|---|---|---|---|---|---|
| 2 | `0x1400894e0` | `0x1407e8780` | `0x140229960` | `0x1407eca40` | `0x1407ec850` | `0x1407eb460` | — |
| 1 | `0x1400894b0` | `0x1407e8720` | `0x1407e8c70` | `0x1407ebd60` | `0x1407ebb30` | `0x1407eb060` | `0x1401e9fe0` |
| 0 | `0x140089480` | `0x1407e8720` | `0x1407e8c70` | `0x1407ec430` | `0x1407ec120` | `0x1407eb060` | `0x1401e9f58` |

### E.6.14 缓冲区组、SoA→AoS 转置、对象层级（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1410f0170`–`0x1410f01a0` | **`BufferGroup` ctor**（80 B）：`call 0x14112aed0` → `+0x20` 句柄；`+0x00`/`+0x08`/`+0x10`/`+0x18` = 0 | 确证 |
| `0x1410f01a1`–`0x1410f01ad` | 断言：`mov edx, 0x223`（行 547） | 确证 |
| `0x1407ed870`–`0x1407ed8e6` | **`FUN_1407ed870` = 2 路 SoA → 4 路 AoS 转置**（128 B）：`n = g[+0x10]>>1`；8 元素置换 `0,4,1,5,2,6,3,7`；每次 `0x20` B | 确证 |
| `0x1407e8c70`–`0x1407e8ca9` | 类型 0/1 槽[1]（64 B）：`if (dl) FUN_1407ed870(s, &s[+0x08]); if (r8b) FUN_1407ed870(s, &s[+0x30]);` | 确证 |
| `0x140229960` | **类型 2 槽[1] = `ret 0`（16 B，空函数）** | 确证 |
| `0x1407e8300`–`0x1407e8372` | **SGen ctor**（128 B）：`FUN_1410f0170` × 4（`+0x08`/`+0x30`/`+0x58`/`+0x80`）；`+0xA8`=0、`+0xE0`=0、`+0xE4`=0、`+0xE8`=`+0xEC`=1 | 确证（纠正） |
| `0x1407e8380`–`0x1407e84ef` | **SGenGroup ctor**（368 B）：`FUN_1410f0170` × 11（`+0x20`…`+0x1B0`）+ `FUN_1410f0170` × 4（`+0x6D0`/`+0x6F8`/`+0x788`/`+0x7C0`）；`FUN_141420930` × 2（3×0x28 @ `+0x1E0`，10×0x70 @ `+0x268`）；`+0x768 = 0xFFFFFFFF` | 确证（纠正） |
| `0x1407e8600`–`0x1407e8710` | **SGenGroup dtor**（288 B）：`s->vtable[0](s, 1)`；`FUN_1410f0360` × 13；`FUN_1414209a0` × 2；尾部 `jmp FUN_1410f0360`（`+0x20`） | 确证（纠正） |
| `0x1407e8653` / `0x1407e8672` | `FUN_1414209a0(&[+0x268], 0x70, 10)` / `(&[+0x1E0], 0x28, 3)` —— 两个数组析构 | 确证 |

### E.6.15 AVX/SSE 衰减内核（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x140729c47`–`0x140729c51` | 栈 canary 写入：`mov rax,[rip+0xe7a8b2]; xor rax,rbp; mov [rbp],rax` | 确证 |
| `0x140729c63`–`0x140729ca1` | `alloca`：`(nframes>>1)<<5 + 0x1f`；`call 0x1414208e0`（`__chkstk`）；`and rax, ~0x1f`（32 B 对齐） | 确证 |
| `0x140729ca9`–`0x140729cbc` | `acc` 清零：`vxorps xmm0,xmm0,xmm0` + `vmovups [rcx], ymm0`，`nframes/2` 次 | 确证 |
| `0x140729cd0`–`0x140729d50` | 载入 4 组系数 + 2×2 状态；`vperm2f128` × 4 构造 `cA`/`cB`/`cC`/`cD`（立即数 `0x20`/`0x31`） | 确证 |
| `0x140729d60`–`0x140729e28` | 4 帧展开主循环（寄存器角色轮换 `ymm3`↔`ymm5`、`ymm4`↔`ymm6`） | 确证 |
| `0x140729d83`–`0x140729d8f` | 跨通道水平归约：`vperm2f128 0x31` + `vperm2f128 0x20` + `vaddps` | 确证 |
| `0x140729e32`–`0x140729e48` | 写回状态 `[r8]`/`[r10]`/`[r11]`/`[rsi]`；组循环 `r9d += 2; cmp r9d, r14d` | 确证 |
| `0x140729e70`–`0x140729eb8` | 最终 AoS 输出：4 路 `vunpcklps`/`vunpckhps` + 两次 `vaddps` 水平求和 | 确证 |
| `0x140729eba` | `vzeroupper` | 确证 |
| `0x140729ebd`–`0x140729ec4` | canary 校验：`mov rcx,[rbp]; xor rcx,rbp; call 0x141420760` | 确证 |
| `0x1407e9680`–`0x1407e9806` | SSE 版主循环（576 B）：`xmm5`–`xmm8` 系数，`[r15+rax*8]`/`[r14+rax*8]` 状态，4 帧展开 | 确证 |
| `0x1407e9850`–`0x1407e98ae` | SSE 版输出解交织：4 路 `unpcklps`/`unpckhps` | 确证 |

**★ 递归公式（两版共用）**：`A[g]' = (A[g]·cA + B[g])·cB`；`B[g]' = (B[g]·cA + A[g]')·cB`；
`A[g+1]' = (A[g+1]·cC + B[g+1])·cD`；`B[g+1]' = (B[g+1]·cC + A[g+1]')·cD`；
输出 `y = A + B`（跨组求和）—— 与 §3.7 分解型 `y[n] = A[n] + B[n]` 吻合。

### E.6.16 AVX 激励内核 `FUN_140729f10`（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x140729f57`–`0x140729f61` | 栈 canary 写入 | 确证 |
| `0x140729f73`–`0x140729fae` | `alloca`：`nframes<<5 + 0x1f`；`__chkstk`；`and r10, ~0x1f`（32 B 对齐） | 确证 |
| `0x140729fb6`–`0x140729fcc` | `acc` 清零（`nframes` 次 `vmovups [rax], ymm0`）—— ★ 比衰减内核大 2 倍 | 确证 |
| `0x140729ff0`–`0x140729ff6` | 载入状态：`ymm5 = [rbx+r15]`（A[g]）、`ymm6 = [rbx]`（B[g]） | 确证 |
| `0x140729ffa`–`0x14072a02e` | `i0 = 2g`；载入 `coef1`/`coef2`；4 次 `vperm2f128` → `cA`/`cB`/`cC`/`cD` | 确证 |
| `0x14072a040`–`0x14072a046` | `vbroadcastss ymm4,[r12+r9*4]` = `exc[t]`；`vbroadcastss ymm1,[r12+r9*4-4]` = `exc[t-1]` | 确证 |
| `0x14072a065` | `add r9d, 2` —— **帧步长 2** | 确证 |
| `0x14072a06d`–`0x14072a07f` | **先累加旧状态**：`acc[t] += a0`、`acc[t+1] += b0` | 确证 |
| `0x14072a04d` / `0x14072a085` | 激励项：`e1 = x0*cD`、`e0 = x1*cC`、`f0 = e1+e0` | 确证 |
| `0x14072a069`–`0x14072a097` | 递归项：`r1 = a0*cA`；`r2 = r1+b0`；`r3 = r2*cB`；`n0 = f0+r3` | 确证 |
| `0x14072a09b`–`0x14072a0bc` | 帧 t+1：`x2 = exc[t+1]`；`e3 = x2*cC`；`e2 = x1*cD`；`f1 = e3+e2`；`r4 = b0*cA`；`r5 = r4+n0`；`r6 = r5*cB`；`n1 = f1+r6` | 确证 |
| `0x14072a0c9`–`0x14072a0dd` | 写回 `A[g]=ymm5`、`B[g]=ymm6`；组循环 `rbx += 0x20; inc r8d` —— **步长 1** | 确证 |
| `0x14072a100`–`0x14072a15f` | **8 路**输出解交织：`rax += 0x80`；4 次 `vaddps` + 4 次 `vunpcklps`/`vunpckhps` | 确证 |
| `0x14072a161` | `vzeroupper` | 确证 |

**★ 核心结论**：激励内核 = 衰减递归 + 2 抽头 FIR 激励项
`A' = (A·cA + B)·cB + (x[t-1]·cD + x[t]·cC)`；`B' = (B·cA + A')·cB + (x[t+1]·cC + x[t]·cD)`。
`cC`/`cD` 对应 §3.8 的 `g0`/`g1`（`g0[i]=Z[i]`、`g1[i]=R[i]·(X[i]sin ω[i] − Z[i]cos ω[i])`）。

### E.6.17 数值验证：系数映射与钳位根因（第七轮追加）

**无新地址** —— 本节是 §E.6.15 / §E.6.16 的数学结论汇总。

| 量 | 公式 | 验证 |
|---|---|---|
| `tr(M)` | `2·cA·cB + cB²` | 数值精确一致（8 位） |
| `det(M)` | `(cA·cB)²` | 数值精确一致（8 位） |
| 递推 | `y[n+2] = tr·y[n+1] − det·y[n]` | 残差 2.328e-10 / 量级 2.252e6 ⟹ 相对 1.0e-16 |
| `r` | `|cA·cB|` | — |
| `cos ω` | `1 + cB/(2·cA)` | — |
| `cB` | `2·√r·cos(ω/2)` | 5 个测试点全部精确 |
| `cA` | `−√r/(2·cos(ω/2))` | 5 个测试点全部精确 |
| `cB/cA` | `−4cos²(ω/2) = −2(1+cos ω)` | — |
| 稳定条件 | `cA`、`cB` 异号 且 `0 < |cB/cA| ≤ 4` 且 `|cA·cB| < 1` | 8 组测试验证 |

**两个钳位的根因**：
- `ω ≤ 0.9π` ⟹ 防 `cos(ω/2) → 0` ⟹ 防 `cA → −∞`（`ω=0.9π` 时 `cA = −3.196√r`）
- `cos ω ≤ 0.99999988f` ⟹ `cB/cA ≥ −3.99999976` ⟹ 严格落在稳定区间 `[-4, 0]` 内部（防退化到 DC）

**与 §3.7 的关系**：`a0 = −r/(2cos ω)`、`a1 = r²(4cos²ω−1)` 是**直接型**系数；
`cA`/`cB` 是**状态空间型**系数。`r=0.90, ω=30°` 时 `a1 = +1.620000` vs `cB·cA = −0.900000` —— 不同构。

### E.6.18 `FUN_1407ee0d0` 调用上下文与 `vtable[1]` 语义（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407efa51`–`0x1407efa59` | `cmp byte [r14+0x718], 0; je` —— **`+0x718` 门控，`== 0` 则跳过整段** | 确证 |
| `0x1407efa5b`–`0x1407efa6f` | `esi = block[+0x0C] + [rbp+4]`；`rdx = [r14+0x78]`（**C[i] 裸指针**）；`call 0x1410f0210`（栈上构造 `simd_vector`） | 确证 |
| `0x1407efa75`–`0x1407efaa0` | `param_5 = &SGenGroup[+0x260]`；`param_3 = &SGenGroup[+0x70]`（**cos ω**）；`param_2 = &SGenGroup[+0x98]`（**sin ω**）；`param_1 = [r14+0xC]`（k）；`call 0x1407ee0d0` | 确证 |
| `0x1407efaa6`–`0x1407efaad` | `call 0x1410f0360` —— 立即析构临时 `simd_vector` | 确证 |
| `0x1407efab2`–`0x1407efabd` | `add rbx, 0x10; cmp rbx, rdi; jne` —— **块循环，频率权重逐块计算** | 确证 |
| `0x1407ef990`–`0x1407efa3f` | 首次渲染路径：`out[4g] = A[i]`；`out[4g+2] = (Z·X − A·coef)·src` | 确证 |
| `0x1407ef998`–`0x1407ef9a5` | `cmp byte [r14+0x18], 0; je` / `mulps xmm0, xmm3; movups [rax], xmm0` —— **`dst[i] *= src[i]` 状态初始化** | 确证 |
| `0x1407ef9ae`–`0x1407ef9be` | FPU 路径（`SGen+0xE0 == 0`，死代码）：`mulps` × 3 | 确证 |
| `0x1407ef9c0`–`0x1407ef9cd` | SSE 路径（`+0xE0 == 1`，活跃）：`divps xmm1,[rcx]` + `mulps` × 3 | 确证 |
| `0x1407efac3`–`0x1407efadb` | `vtable[1](SGen, dl=1, r8b=(SGen[+0xF0]==1), r9b=SGenGroup[+0x18])` | 确证 |
| `0x1407efade`–`0x1407efae5` | `cmp byte [r14+0x18], 0; je` / `mov byte [r14+0x18], 0` —— **首次渲染标志清零** | 确证 |

### E.6.19 `FUN_1407ee0d0` 完整还原（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407ee0e7`–`0x1407ee113` | `esi = [rsp+0x88]`（start）、`ebx = [rsp+0x90]`（end）、`r13 = [rsp+0x80]`（group）、`ecx = end − start` | 确证 |
| `0x1407ee11e`–`0x1407ee121` | `cmp ecx, 8; jb 0x1407ee239` —— 8 路 SIMD 判据 | 确证 |
| `0x1407ee127` / `0x1407ee143` / `0x1407ee14b` | `mov rdi,[rdx]`（sinw）、`mov r14,[r8]`（cosw）、`mov r15,[r9]`（C）—— **取 BufferGroup 的 data_ptr** | 确证 |
| `0x1407ee137` | `mov r12, [r13 + 0x468]` —— **输出 = SGenGroup[+0x6C8]（GS 权重 W）** | 确证 |
| `0x1407ee161`–`0x1407ee195` | 三次运行时别名检查（`C`/`cosw`/`sinw` vs `W`），重叠则跳标量路径 | 确证 |
| `0x1407ee19e`–`0x1407ee1a9` | `xmm5 = 1.0f`（`movdqa [rip-0x7d67d6]`）；`xmm3 = k²`（`mulps xmm3,xmm2`） | 确证 |
| `0x1407ee1b0`–`0x1407ee214` | **8 路 SIMD 主循环**：`tan(w/2) = sinw/(1+cosw)` → `W = k²/(tan²+1+k·C)`；`add r11d, 8` | 确证 |
| `0x1407ee290`–`0x1407ee382` | **4 路 SIMD 路径**（`addss`/`divss`/`mulss`，4 次展开，`add rcx, 4`） | 确证 |
| `0x1407ee39e`–`0x1407ee3db` | **标量尾路径**（`movss`/`mulss`/`divss`） | 确证 |
| `0x1407ee3e2`–`0x1407ee3f2` | `mov r8d,ebx; mov edx,esi; mov rcx,r13; jmp 0x1407e9900` —— **tail call 加权 Gram-Schmidt** | 确证 |

**★ 公式**：`W[i] = k² / ( tan²(ω_i/2) + 1 + k·C[i] )` = `k²·cos²(ω/2) / (1 + k·C[i]·cos²(ω/2))`
—— **低通加权**，低频权重大、高频权重小（`ω=π` 处归零）。

### E.6.20 SGenGroup 缓冲区分配器 `FUN_1407e8cb0`（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407e8cea`–`0x1407e8cee` | `cmp r8d, 2; jae` —— 断言 `mode < 2`（行 `0x15`） | 确证 |
| `0x1407e8cf4`–`0x1407e8d02` | `cmovne r15d, eax` —— `off_len = mode ? 0x990 : 0x718` | 确证 |
| `0x1407e8d24`–`0x1407e8d31` | `cmovne eax, ecx` —— `off_n2 = mode ? 0x9a8 : 0x730` | 确证 |
| `0x1407e8d06`–`0x1407e8d1e` | 容量检查：`need = g[+0x38]<<2`；`have = (*(p2+off_len+8) − *(p2+off_len))>>2`；断言 `need < have`（行 `0x17`） | 确证 |
| `0x1407e8d37`–`0x1407e8d45` | `g[+0x00] = p2[+0x108]`（n1）；`g[+0x04] = p2[off_n2]`（n2）；`g[+0x08] = 0`（n3） | 确证 |
| `0x1407e8d49`–`0x1407e8d4f` | `imul eax, ecx`（total = n1×n2）；`cmp rax, rdx; ja` —— 抛异常路径 | 确证 |
| `0x1407e8d57`–`0x1407e8d8b` | 4 次 `FUN_1410f13e0` 分配：`+0x20`/`+0x48`（`n1×n2`）、`+0x70`/`+0x98`（`n2×n1`） | 确证 |
| `0x1407e8d90`–`0x1407e8dd6` | `FUN_1410f13e0` × 3：`+0xC0`（`n3×n2×n1`）、`+0xE8`（`n4×n2×n1`）、`+0x110`（`n3`） | 确证 |
| `0x1407e8dfd`–`0x1407e8e9a` | 4 次 `FUN_14146e050` 拷贝初值（A/B/C/D） | 确证 |
| `0x1407e8e9f`–`0x1407e8ebc` | `g[+0x10] = p2[mode?0xa60:0x7e8]`；`g[+0x18] = -1`；`g[+0x14] = -1` | 确证 |
| `0x1407e8ec3`–`0x1407e8ef5` | 尾部清零（A 组）：`i = A[+0x08]`；`end = A[+0x10]<<2`；`A[i] = 0.0f` | 确证 |
| `0x1407e8ef7`–`0x1407e8f25` | 尾部清零（B 组） | 确证 |
| `0x1407e8f27`–`0x1407e8f58` | 尾部清零（C 组） | 确证 |
| `0x1407e8f5a`–`0x1407e8f8c` | 尾部清零（D 组） | 确证 |
| `0x1407e8f8e`–`0x1407e8f98` | `cmp A[+0x08], n1×n2; jne` —— 断言（行 `0x26`） | 确证 |
| `0x1407e8fe1`–`0x1407e9032` | 异常路径：`FUN_140409da0` → `FUN_14040bb00` → `FUN_140229390` → `FUN_14110e970`（throw） | 确证 |

**★ `BufferGroup` 布局**：`+0x00` data_ptr / `+0x08` 已填充数 / **`+0x10` 容量÷4（组数 N/4）** / `+0x18` 未定 / `+0x20` 句柄。
**★ 维度**：`n1 = g[+0x00]`、`n2 = g[+0x04]`、`n3 = g[+0x08]`、`n4 = g[+0x0C]`；`total = n1×n2`。

### E.6.21 `FUN_1410f0210` 签名纠正与权重极值（第七轮追加）

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1410f0216` | `mov [rcx], r8` —— **`out[+0x00] = data_ptr`**（r8） | 确证（纠正） |
| `0x1410f0233` | `mov [rcx+8], rdx` —— **`out[+0x08] = count`**（rdx） | 确证（纠正） |
| `0x1410f0237`–`0x1410f023f` | `out[+0x10] = out[+0x18] = (count+3)>>2 = ⌈count/4⌉` | 确证 |
| `0x1410f0229`–`0x1410f022d` | `test r8b, 0xf; jne` —— **断言 `data_ptr & 0xF == 0`（16 字节对齐）** | 确证（纠正） |
| `0x1410f024b` | 断言 `com\dsp\simd_vector.cc:0x195` | 确证 |
| `0x1410f13e0`–`0x1410f144b` | **`BufferGroup::resize(n)`**：`[+0x18]<<2` 容量检查；`[+0x08]=n`；`[+0x10]=(n+3)>>2`；尾部对齐槽位清零 | 确证 |

**★ `FUN_1410f0210` 签名纠正**：`(out /*rcx*/, count /*rdx*/, data_ptr /*r8*/)`；
描述符 = `{data_ptr, count, ⌈count/4⌉, ⌈count/4⌉, 0}`。
**★ `BufferGroup` 布局**：`+0x00` data_ptr / `+0x08` count / `+0x10` groups=⌈count/4⌉ / `+0x18` capacity÷4 / `+0x20` 句柄。

**★ 权重公式**：`W(ω) = k²/(tan²(ω/2) + 1 + k·cos ω)`；
**极值** `ω* = 2·arccos((2k)^(−1/4))`（`k ≥ 0.5` 时存在内部极大）；端点 `W(0) = k²/(1+k)`、`W(π) = 0`。
**带通型**，峰值在中频（`k=1` ⟹ 65.5°；`k=2` ⟹ 90°）。

### E.6.22 `+0xF4` 歧义澄清（第七轮追加）

| 地址 | 指令 | 归属 |
|---|---|---|
| `0x1407e8c22` | `mov [rdx+0xf4], eax` | **SGen**（惰性工厂回填） |
| `0x1407ee08d` | `mov [rcx+0xf4], eax` | **SGen**（工厂回填） |
| `0x14081b78a` | `call FUN_1407e8c00`（`edx = param_2`） | `owner[+0x168]` 的 SGen |
| `0x14081b8bc`–`0x14081b8c1` | `mov edx, 0x1a0a` / `call FUN_1407e8c00` | `owner[+0xF18]` 的 SGen，**`F4 = 6666`** |
| `0x140821424`–`0x14082144b` | `owner[+0xF0/+0xF4/+0xF8/+0xFC]` 写入 | 源 `r14[+0x10F8/+0x1100/+0x10FC/+0x1104]` |
| `0x140822951`–`0x140822988` | `mulss xmm1, [rsi+0xf4]` / `movss [rsi+0xf4], xmm1` | **owner** 累积增益 |

**★ `FUN_1407e8c00` 全 `.text` 仅 2 个调用点**（`0x14081b78a`、`0x14081b8c1`），均在 `FUN_14081b760`。
**★ `FUN_1408212f0` 的 `rsi` = owner**（`rsi[+0x2F70]`/`[+0x2FB8]` 超 SGen 大小）。
**★ `owner+0xF4` 公式**：`if (ve > xmm8) { t = (ve − xmm8)/CONST; owner[+0xF4] *= (xmm10 − 1)·t + xmm8 }`。
**★ `SGen+0xF4` 在引擎区间无读取者 —— 本构建死字段。**

### E.6.23 `FUN_1407e8cb0` 完整还原（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e8cea`–`0x1407e8cee` | `cmp r8d, 2` / `jae` | 断言 `mode < 2`（行 21） |
| `0x1407e8cf4`–`0x1407e8d02` | `mov eax, 0x990` / `mov r15d, 0x718` / `cmovne` | **偏移表基址 `T`：mode=0 → `0x718`；mode=1 → `0x990`（差 `0x278`）** |
| `0x1407e8d34`–`0x1407e8d3f` | `mov ecx,[rax+rsi]` / `mov eax,[rsi+0x108]` | **`n1 = cfg[43/61][+0x18]`；`n2 = cfg[+0x108]`** |
| `0x1407e8d3d`–`0x1407e8d45` | `mov [rbx],eax` / `mov [rbx+4],ecx` / `mov [rbx+8],0` | **`g[+0x00]=n2`；`g[+0x04]=n1`；`g[+0x08]=0`** |
| `0x1407e8d49` | `imul eax, ecx` | `total = n1 × n2` |
| `0x1407e8d57`–`0x1407e8dd6` | 7 次 `call FUN_1410f13e0` | 7 个 `BufferGroup::resize` |
| `0x1407e8ddb`–`0x1407e8e9a` | 4 次 `call FUN_14146e050` | 4 个 memcpy（源 `cfg[43/44/45/46]` 或 `cfg[61/62/63/64]`） |
| `0x1407e8eb1`–`0x1407e8ebc` | `mov [rbx+0x10],eax` / `mov [rbx+0x18],-1` / `mov [rbx+0x14],-1` | 标量初始化 |
| `0x1407e8ec3`–`0x1407e8ef5` | 对齐槽位清零循环 | `[count, ⌈count/4⌉×4)` 填 0 |
| `0x1408216db` | `call FUN_1407e8cb0`（`r8d=0`） | `mode=0` 总是调用 |
| `0x1408216e3`–`0x1408216f6` | `cmp [r14+0xbf8], 2` / `call` | **`mode=1` 仅当 `owner[+0xBF8]==2`** |
| `0x140822128`/`0x1408226ca`/`0x140822798` | `lea rbx,[rsi+0x1988]`/`[rsi+0x2b28]`/`[rsi+0x168]` | **owner 内 3 个 SGenGroup** |

**★ `cfg` = `BufferGroup` 数组（每项 0x28 B）**：mode=0 用 `cfg[43..47]`，mode=1 用 `cfg[61..65]`（+18 项，乒乓缓冲）。
**★ 七个缓冲区大小**：`+0x20`=`n1×n2`；`+0x48`=`n1×n2`；`+0x70`=`n2×n1`；`+0x98`=`n2×n1`；
`+0xC0`=`g[+0x08]×n2×n1`；`+0xE8`=`g[+0x0C]×n2×n1`；`+0x110`=`g[+0x08]`。
**★ 断言行号**：`{21, 23, 26, 38, 70}`，文件 `ptq\eng\sygeg_bottlegor.cc`。

### E.6.24 `SGenGroup[+0x18]` 首次渲染标志（第七轮追加）

| 地址 | 指令 | 阶段 |
|---|---|---|
| `0x1407e8eb4` | `mov qword [rbx+0x18], 0xffffffffffffffff` | ① 占位初值 |
| `0x1407ea6ee` | `mov byte [r14+0x18], 1` | ② 置位：待首次渲染 |
| `0x1407ee408` | `cmp byte [rcx+0x18], 0` | ③ 分音裁剪读取 |
| `0x1407ee9cd` / `0x1407ef998` / `0x1407efade` | `cmp byte [r14+0x18], 0` | ④ 系数生成 3 处判断 |
| `0x1407efad4` | `movzx r9d, byte [r14+0x18]` | ④ `vtable[1]` 第 4 参数 |
| `0x1407efae5` | `mov byte [r14+0x18], 0` | ④ 清零 |

**★ `SGenGroup[+0x18]` = 首次渲染标志**：初值 `-1`（`FUN_1407e8cb0`）→ `1`（`FUN_1407ea020`）→ `0`（`FUN_1407ee720` 首次渲染后）。
字段实际宽度 1 字节；`-1` 与 `1` 在 `!= 0` 判断下等价。
**★ `SGenGroup[+0x14]`**：dword，初值 `-1`，被 `0x1407ea521`/`0x1407eae29` 比较（语义未定）。
**★ `SGenGroup[+0x10]`**：`= cfg[47/65][+0x00]`，被按 int 与 float 两种方式读取（类型未定）。

### E.6.25 `owner+0x8D8` 声部/通道索引（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14082be17` | `mov r13d, [rsi+0x8d8]` | **`voice_idx = owner[+0x8D8]`** |
| `0x14082be21` | `jns 0x14082be36` | `voice_idx >= 0` → 索引路径；负值 → `FUN_1410f16c0` 直接复制 |
| `0x14082be3d` | `imul r12d, r13d` | `r12d = count × voice_idx`（通道步长） |
| `0x14082bea0` | `lea ecx, [rbx + r12]` | 源索引 `= i + count × voice_idx` |
| `0x14082be7b`–`0x14082be8e` | `subss`/`mulss` ×2 | `gain = (1.0f − owner[+0x2F04]) × owner[+0x2E68] × owner[+0x2E6C]` |
| `0x14082bed0` | `mov dword [rax], 0x3f800000` | `voice_idx == 0` ⟹ `dst[0] = 1.0f` |
| `0x14082bddd`–`0x14082be11` | `cmp eax,2` / `cmp eax,1` | **`owner[+0x2F70]` 模式选择（2 → 路径 A；1 → 路径 B）** |
| `0x14082bf18` | `comiss xmm6, xmm0` | 有限性检查，`xmm6 = 1.0e10f` |
| `0x14082beda`–`0x14082bee8` | `lea rcx,[rsi+0x168]` / `call 0x140403ed0` | **`FUN_140403ed0(&SGenGroup A, r14, [rbp+8], [rbp+0])`** |

**★ `owner+0x8BC..+0x8F8` 中仅 `+0x8D8` 被使用**（`FUN_14082bcf0` 一处）。
**★ 公式**：`gain = (1 − dr) × s1 × s2`；`dst[i] = gain × src[i + count × voice_idx]`；`voice_idx == 0` ⟹ `dst[0] = 1.0f`。
**★ `owner[+0x2F70]` 语义纠正**：渲染模式（1/2），此前记为「失控阈值」。

### E.6.26 `SGenGroup[+0x14]`/`+0x18]` 有效块区间与数组布局（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407ea4e2` | `mov rdi, [r14+0x188]` | 序号表（float 数组） |
| `0x1407ea4f3` | `cvttss2si r8, [rdi+r10*4]` | `idx = (int)序号表[i]`（截断） |
| `0x1407ea4fe` | `div dword ptr [rsi]` | `block_idx = idx / n2`；`edx = idx % n2` |
| `0x1407ea521` | `cmp eax, [rsi+0x14]` | **区间下界 `lo`** |
| `0x1407ea526` | `cmp eax, [rsi+0x18]` | **区间上界 `hi`** |
| `0x1407ea532` | `mov dword [rax+r10*4], 0` | 区间内 ⟹ `diff[i] = 0.0f` |
| `0x1407ea545` | `subss xmm0, [rax+rdx*4]` | 区间外 ⟹ `diff[i] = R[idx] − R[block×n2]` |
| `0x1407eadf3`/`0x1407eae02` | `cmp [rbx],r8d` / `cmp [rbx+4],edi` | 外层上界 `n2` / 内层上界 `n1` |
| `0x1407eae13`–`0x1407eae17` | `imul r9d,[rbx]` / `add r9d,r8d` | **索引 `j × n2 + i` ⟹ 布局 `[n1][n2]`** |
| `0x1407eae29`–`0x1407eae2e` | `cmp edi,[rbx+0x14]` / `lea eax,[r8+1]` | `j >= lo` ⟹ 索引 `i+1` |

**★ `SGenGroup[+0x14]` = `lo`、`+0x18]` = `hi` ⟹ 有效块区间 `[lo, hi)`（半开）**。
**★ 数组布局 `[n1][n2]`（行 = 分音，列 = 块）**：`R输入[j×n2 + i]`。纠正 §3.9t(d) 的 `[块][分音]`。
**★ `SGenGroup[+0x188]` = float 数组**（`cvttss2si` 截断）；⚠ 小数部分用途未定。
**★ `+0x18]` 字段重叠**：dword 比较（区间上界）与 byte 读取（首次渲染标志）指向同一位置。

### E.6.27 `SGenGroup[+0x10]` 当前分音索引（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e98c4`–`0x1407e98d5` | `mov eax,[rcx+0x10]` / `cmp eax,[rcx+4]` / `imul eax,[rcx]` / `movss xmm0,[rax+rdx*4]` | **`FUN_1407e98c0`：`R输入[k × n2]`；断言 `k < n1`（行 84）** |
| `0x1407e98df`–`0x1407e98eb` | `mov edx,0x54` / `lea rcx,...` / `call FUN_14110ca30` | 断言 `ptq\eng\sygeg_bottlegor.cc:84` |
| `0x1407e9084`–`0x1407e90b3` | `mov r9d,[rcx+0x10]` / `imul eax,ecx` / `call FUN_14141d9e0` / `maxss` | **`FUN_1407e9080`：`FUN_14141d9e0(&R偏移[(k+1)×n2], &R偏移[k×n2], 0)`；断言行 79** |
| `0x1407ea61c`–`0x1407ea63f` | `mov eax,[rsi+0x10]` / `imul eax,[rsi]` / `movss xmm6,[rax+rcx*4]` / `movss [r14+0x25c],xmm6` | **`SGenGroup[+0x25C] = R偏移[k][0]`** |
| `0x1407eaa60`–`0x1407eaaa9` | `mov ebx,[rsi+0x10]` / `imul edx,ebx` / 4 路 `addss` | **`sum = Σ R输入[m×k + j]`**（4 路展开） |
| `0x1407eaabb`–`0x1407eaad7` | `mov ebx,[rsi+0x10]` / `imul r13d,ebx` / `addss` | 标量尾部 |
| `0x1407eaafb`–`0x1407eab1e` | `movss xmm1,[r13+0x10]` / `divss` / `mulss xmm8` / `cvttss2si` / `inc` / `mov [r14+0x720],eax` / `mov byte [r14+0x72c],bl` | **`+0x720]`、`+0x72C]`、`+0x728]` 赋值** |

**★ `SGenGroup[+0x10]` = `k` = 当前分音索引**（范围 `[0, n1)`，断言行 84 / 79）。
**★ `SGenGroup[+0x25C]` = `R偏移[k][0]`**；**`+0x720]` = `(int)(partial_desc[+0x10]/avg × xmm8) + 1`**；**`+0x72C]` = `partial_desc[+0x14]`（byte）**。
**★ `sygeg_bottlegor.cc` 断言行号范围扩展到 21–1111。**

### E.6.28 `FUN_14141d9e0` = argmin 与 `FUN_141420e18` = CPU 特性检测（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141d9e0` | `mov r8d, [rip+0x186b75]` | **CPU 特性字 @ `0x1415a455c`** |
| `0x14141d9f0`–`0x14141d9fa` | `cmp rcx,0x20` / `test r8b,0x20` | `len >= 32 B` 且 **AVX2** ⟹ `FUN_14141c9f0` |
| `0x14141da07`–`0x14141da11` | `cmp rcx,0x10` / `test r8b,0x4` | `len >= 16 B` 且 **SSE** ⟹ `FUN_14141cc00` |
| `0x14141da1e` | `movss xmm1,[rip-0x139100a]` | **`minv = +inf`（`0x14008ca1c`）** |
| `0x14141da34`–`0x14141da3c` | `comiss xmm1,xmm0` / `mov rax,rcx` / `movaps xmm1,xmm0` | **严格小于才更新 ⟹ 返回第一个最小元素** |
| `0x141420e2c`–`0x141420e4d` | `cpuid` / `xor ebx,0x756e6547` / `xor ecx,0x6c65746e` / `xor edx,0x49656e69` | **`"GenuineIntel"` 厂商检测** |
| `0x141420e73`–`0x141420ea9` | `cmp eax,0x106c0`/`0x20660`/`0x20670` / `bt rcx,rax` / `or r8d,1` | **Intel 微架构白名单 ⟹ bit 0** |
| `0x141420edb`–`0x141420ee1` | `bt ebx,9` / `or r8d,2` | **ERMS ⟹ bit 1** |
| `0x141420f34`–`0x141420f4f` | `bt edi,0x14` / `and rax,~0x10` | **SSE4.2 ⟹ 清 bit 4** |
| `0x141420f59`–`0x141420f6c` | `bt edi,0x1b` / `xgetbv` | **OSXSAVE + XCR0** |
| `0x141420f74`–`0x141420f98` | `bt edi,0x1c` / `and al,6` / `cmp al,6` / `or eax,8` | **AVX ⟹ bit 3**（需 XCR0 XMM+YMM） |
| `0x141420fa8`–`0x141420fb1` | `test r9b,0x20` / `or eax,0x20` | **AVX2 ⟹ bit 5** |
| `0x141420fc1`–`0x141420ff2` | `and r9d,0xd0030000` / `and al,0xe0` / `or ...,0x40` | **AVX-512 ⟹ bit 6**（F/DQ/BW/VL + XCR0 `0xe0`） |
| `0x141421029`–`0x141421073` | `bt r10d,0x13` / `and eax,0x400ff` | **AMX（CPUID leaf 0x24）** |

**★ `FUN_14141d9e0` = `argmin_f32`（返回指向最小元素的指针）**；三条路径 AVX2/SSE/标量。
**★ `FUN_1407e9080(g)` = `max(min(R偏移 第 k 行), 1.0f)`**。
**★ 特性字位定义**：bit 0 Intel 白名单 / bit 1 ERMS / bit 2 SSE / bit 3 AVX / bit 5 AVX2 / bit 6 AVX-512 / bit 7 AMX。
**★ 两个特性字**：`0x1415a455c = 0x02`（SIMD 归约库专用，14 个读取者）；
`0x1415e6bbc = 0x014e29e8`（引擎全局，`FUN_1407edef0` 读取）。

### E.6.29 SIMD 归约库（14 个函数，第七轮追加）

| 函数 | 大小 | 语义 | 关键指令 |
|---|---|---|---|
| `FUN_14141bf40` | 416 B | 归约（未定） | — |
| `FUN_14141c0e0` | 336 B | 归约（未定） | — |
| `FUN_14141c230` | 256 B | 归约（未定） | — |
| **`FUN_14141c330`** | 240 B | **掩码 argmin/max（SIMD）** | `bsf eax,eax` / `add rax,rcx` |
| **`FUN_14141c420`** | 240 B | **掩码 argmin/max（标量）** | `bsf eax,eax` / `add rax,rcx` |
| **`FUN_14141c510`** | 384 B | **min f64** | `minsd xmm0,xmm1` 循环 |
| `FUN_14141c690` | 480 B | 归约（未定） | — |
| **`FUN_14141c870`** | 384 B | **max f64** | `maxsd xmm0,xmm1` 循环 |
| `FUN_14141d540` | 288 B | 归约（未定） | — |
| **`FUN_14141d8c0`** | 160 B | **整数 argmin/max** | `cmp eax,edx` / `cmovae edx,eax` |
| **`FUN_14141d960`** | 112 B | **argmax f32** | `comiss xmm0,xmm1` |
| **`FUN_14141d9e0`** | 112 B | **argmin f32** | `comiss xmm1,xmm0` |
| `FUN_14141da60` | 272 B | 归约（未定） | — |
| `FUN_14141db70` | 272 B | 归约（未定） | — |

**★ 分派模式**：`len >= 0x20 && feat & 0x20` ⟹ AVX2；`len >= 0x10 && feat & 0x04` ⟹ SSE；否则标量回退。
**★ argmin/argmax 对称**：`FUN_14141d9e0`（`minv > v`）/ `FUN_14141d960`（`v > maxv`）；
AVX2 目标 `FUN_14141c9f0`/`FUN_14141d1c0`；SSE 目标 `FUN_14141cc00`/`FUN_14141d3d0`。
**★ `bsf` 掩码模式**：`movmskps` → `bsf` 找最低置位 → `add rax, rcx` 加基址。
**★ 全部 14 个函数读特性字 `0x1415a455c`（bit 5 = AVX2，bit 2 = SSE）。**

### E.6.30 `FUN_14141db70` = SIMD 压缩过滤器（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141db75` | `mov eax,[rip+0x1869e1]` | CPU 特性字 @ `0x1415a455c` |
| `0x14141db8a`–`0x14141db8e` | `test al,0x20` / `cmp r10,0x20` | AVX2 路径（4×int64） |
| `0x14141dbb1`–`0x14141dbb6` | `vpcmpeqq ymm0,ymm3,[rcx]` / `vmovmskpd edx,ymm0` | 比较 + 掩码 |
| `0x14141dbba` | `vpmovzxbd ymm1,[r8+rdx*8+0x194880]` | **LUT 索引表 @ `0x140194880`** |
| `0x14141dbc4`–`0x14141dbc9` | `vpermd ymm2,ymm1,[rcx]` / `vmovdqu [r9],ymm2` | 压缩 + 写出 |
| `0x14141dbce` | `movzx eax, byte [rdx+r8+0x194900]` | **LUT 计数表 @ `0x140194900`** |
| `0x14141dbe8`–`0x14141dbec` | `test al,4` / `cmp r10,0x10` | SSE 路径（2×int64） |
| `0x14141dc1c`–`0x14141dc21` | `pcmpeqq xmm0,xmm2` / `movmskpd edx,xmm0` | 比较 + 掩码 |
| `0x14141dc2a` | `movdqu xmm0,[r8+rax*8+0x194830]` | **LUT 掩码表 @ `0x140194830`** |
| `0x14141dc34`–`0x14141dc39` | `pshufb xmm1,xmm0` / `movdqu [r9],xmm1` | 压缩 + 写出 |
| `0x14141dc3e` | `movzx eax, byte [rdx+r8+0x194870]` | **LUT 计数表 @ `0x140194870`** |
| `0x14141dc54`–`0x14141dc5f` | `mov rax,[rcx]` / `cmp rax,rbx` / `mov [r9],rax` | 标量尾部：`if (*p != value) *out++ = *p` |
| `0x14141dc71` | `mov rax, r9` | 返回新的 end 指针 |

**★ `FUN_14141db70` = `remove_if_equal_i64`**（13 处调用，引擎中最常用的归约/过滤原语）。
**★ LUT 基址 = `0x140000000`（ImageBase）**；四张表：`0x140194880`（AVX2 索引，128 B）、
`0x140194900`（AVX2 计数，16 B）、`0x140194830`（SSE 掩码，64 B）、`0x140194870`（SSE 计数，4 B）。
**★ `FUN_14081bc10`**（2384 B）：`x = min(ve, CONST)`；`y = (CONST − x) × param_2[+0x10C4]`；
读取 `param_1[+0x78]`（`ve`）、`param_2[+0x1238][+0x158]`、`[+0x1020]`、`[+0x1070]`、`[+0x10C0]`、`[+0x10C4]`。

### E.6.31 argmin/argmax 的 AVX2/SSE 实现（第七轮追加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141ca23` | `movss xmm7,[rip-0x139000f]` | argmin AVX2 标量初值 = **+inf** @ `0x14008ca1c` |
| `0x14141d1f3` | `movss xmm7,[rip-0x1398b4f]` | argmax AVX2 标量初值 = **-inf** @ `0x1400846ac` |
| `0x14141ca36` | `vmovdqu ymm10,[rip-0x128803e]` | AVX2 索引步长 `{0,1,2,3,4,5,6,7}` |
| `0x14141ca3e` | `movabs rdi, 0x2000000000` | **AVX2 防溢出上限 = 2^37 B = 2^32 批** |
| `0x14141cc0e` | `movabs rbx, 0x1000000000` | **SSE 防溢出上限 = 2^36 B = 2^32 批** |
| `0x14141ca93` | `vcmpgt_oqps ymm0,ymm4,ymm1` | argmin：`minv > cur` |
| `0x14141d263` | `vcmpgt_oqps ymm0,ymm1,ymm4` | argmax：`cur > maxv` |
| `0x14141ca98` | `vpblendvb ymm6,ymm6,ymm8,ymm0` | **索引向量混合**（双维护） |
| `0x14141ca9e` | `vminps ymm4,ymm1,ymm4` | argmin 值更新 |
| `0x14141d26e` | `vmaxps ymm4,ymm1,ymm4` | argmax 值更新 |
| `0x14141caee`–`0x14141cb0a` | `vshufps 0xb1`/`vminps`/`vshufps 0x4e`/`vminps`/`vperm2f128`/`vminps` | **8 路 → 1 路水平归约** |
| `0x14141cb1c` | `vcmpeqps ymm5,ymm2,ymm4` | 值匹配掩码 |
| `0x14141cb27` | `vpmovmskb eax,ymm5` | 字节掩码（每 float 4 B） |
| `0x14141cb35`–`0x14141cb49` | `vpminud` 链（4 次） | **在索引向量中找最小索引** |
| `0x14141cb4e`–`0x14141cb52` | `vpcmpeqd ymm2,ymm0,ymm4` / `vpmovmskb ecx,ymm2` | 最小索引的位置掩码 |
| `0x14141cb56` | `and ecx, eax` | **交叉：值匹配 ∧ 索引最小** |
| `0x14141cb58` | `bsf edx, ecx` | **找最低置位 = 第一个匹配** |
| `0x14141cb60` | `shr eax, 2` | 字节位置 → float 通道号 |
| `0x14141cb67` | `vpermd ymm1,ymm0,ymm6` | 从索引向量取出实际索引 |
| `0x14141cb70` | `shl rax, 5` | 索引 × 32 B |
| `0x14141cc85` | `cmpltps xmm0,xmm2` | SSE argmin：`cur < minv` |
| `0x14141cce8` | `movdqu [rsp], xmm4` | SSE 把索引向量存栈 |
| `0x14141ccf8` | `mov r9d,[rsp+rax*4]` | SSE 从栈读索引（代替 `vpermd`） |
| `0x14141ccfc` | `shl r9, 4` | SSE 索引 × 16 B |

**★ 尺寸对称**：`FUN_14141c9f0`（argmin AVX2，528 B）≡ `FUN_14141d1c0`（argmax AVX2，528 B）；
`FUN_14141cc00`（argmin SSE，368 B）≡ `FUN_14141d3d0`（argmax SSE，368 B）。
**★ argmax 的索引解析也用 `vpminud`** —— 取第一个最大元素（最小索引）。
**★ `and ecx, eax`** = 值匹配 ∧ 索引最小 ⟹ 保证返回第一个极值元素，与标量回退一致。
**★ 防溢出上限**：`0x2000000000 / 32 = 2^32` 批（AVX2）；`0x1000000000 / 16 = 2^32` 批（SSE）。
**★ 常量池 `0x1400846ac`**：`301.0` / `30000.0` / `60000.0` / `800000.0` / `2^64` / `-99.0` / `-inf` /
`1.000000045813705e-18` ×4（音频静音阈值）。

### E.6.32 六个未确定归约函数的确证（第七轮追加）

| 函数 | 大小 | 语义 | 签名 |
|---|---|---|---|
| `FUN_14141bf40` | 416 B | **`count_equal_i32`** | `(i32*, i32*, i32) → i64` |
| `FUN_14141c0e0` | 336 B | **`find_last_i8`**（反向 memrchr） | `(i8*, i8*, i8) → i8*` |
| `FUN_14141c230` | 256 B | **`find_first_i8`**（正向 memchr） | `(i8*, i8*, i8) → i8*` |
| `FUN_14141c690` | 480 B | **`max_u32`** | `(u32*, u32*) → u32` |
| `FUN_14141d540` | 288 B | **`mismatch_i8`** | `(i8*, i8*, size) → size` |
| `FUN_14141da60` | 272 B | **`remove_if_equal_i32`** | `(i32*, i32*, i32) → i32*` |

**★ `count_equal_i32` 计数技巧**：`vpcmpeqd` → 全 1（−1）；`vpsubd ymm2, ymm2, ymm1` ⟹ 减 −1 ⟹ 加 1。
水平求和：`vphaddd` → `vpermq(0xd8)`（重排 `[0,2,1,3]`，修正跨 128 位通道顺序）→ `vphaddd` → `vphaddd` → `vmovd`。
尾部：`vpmaskmovd` + `vpmovmskb` + **`popcnt ecx, ecx`** + `shr rcx, 2`。
**★ 防溢出上限**：`0x3ffffffe0 / 32 = 0x1FFFFFFF` 批（AVX2）；`0x1fffffff0 / 16 = 0x1FFFFFFF` 批（SSE）
⟹ 每路 int32 累加器上界 2^29 − 1 < 2^31 ✓

**★ 四个 int8 查找函数的位扫描矩阵**：

| | 正向 | 反向 |
|---|---|---|
| **AVX2** | `tzcnt eax, eax`（最低置位） | `31 − lzcnt eax, eax`（最高置位） |
| **SSE** | `bsf eax, eax`（最低置位） | `bsr eax, eax`（最高置位） |
| **函数** | `FUN_14141c230`（256 B） | `FUN_14141c0e0`（336 B） |

**★ `max_u32`**：`vpmaxud`/`pmaxud` ⟹ **无符号** 32 位最大值；水平归约 `vpermq(0x4e)` → `vpmaxud`
→ `vpshufd(0x4e)` → `vpmaxud` → `vpshufd(0xb1)` → `vpmaxud`；标量尾部 `cmp`/`cmovb`（无符号 <）。
第四路径（`0x14141c7bf`）用 `psrldq 8`/`psrldq 4` 字节移位 + 双累加器 2 路展开。

**★ `mismatch_i8`**：`not ecx`（AVX2）/ `xor edx, 0xffff`（SSE）⟹ 取反掩码找**不同**位置；
`r11 = a − b` 寄存器偏移同时读两数组；掩码尾部用**两个** `vpmaskmovd`；返回**位置**（非差值），全同返回 `len`。

**★ `remove_if_equal_i32` 与 int64 版完全同构**：

| | `FUN_14141db70`（int64） | `FUN_14141da60`（int32） |
|---|---|---|
| AVX2 每批 / 掩码 | 4 个 / `vmovmskpd`（4 bit） | **8 个 / `vmovmskps`（8 bit）** |
| SSE 每批 / 掩码 | 2 个 / `movmskpd`（2 bit） | **4 个 / `movmskps`（4 bit）** |
| AVX2 LUT 索引 / 计数 | `0x140194880` / `0x140194900` | **`0x140193f30` / `0x140194730`** |
| SSE LUT 掩码 / 计数 | `0x140194830` / `0x140194870` | **`0x140193e20` / `0x140193f20`** |

**★ LUT 完整布局（连续排布，无间隙）**：
```
0x140193e20  int32 SSE 掩码表   (16 × 16 B =   256 B)
0x140193f20  int32 SSE 计数表   (16 B)
0x140193f30  int32 AVX2 索引表  (256 × 8 B = 2048 B)
0x140194730  int32 AVX2 计数表  (256 B)
0x140194830  int64 SSE 掩码表   (4 × 16 B =    64 B)
0x140194870  int64 SSE 计数表   (4 B)
0x140194880  int64 AVX2 索引表  (16 × 8 B =   128 B)
0x140194900  int64 AVX2 计数表  (16 B)
```
尺寸验证全部吻合：`0x100` / `0x10` / `0x800` / `0x100` / `0x40` / `0x10` / `0x80` ✓

### E.6.33 `FUN_14081bc10` = `ngeo_torgentor` 核心（第七轮追加）

**★ 归属文件**：`ptq\eng\ngeo_torgentor.cc`（至少 2899 行）；整除性断言在 `com\bas\math_utils.hh` 行 711。

| 断言点 | 行号 | 文件 | 语义 |
|---|---|---|---|
| `0x14081c4bf` | **711** | `com\bas\math_utils.hh` | 整除性（4 处共用） |
| `0x14081c4d1` | **2833** | `ngeo_torgentor.cc` | `p3[+0x14] <= p3[+0x04]` |
| `0x14081c543` | **2839** | `ngeo_torgentor.cc` | `FUN_1410f17e0` 第 1 次 false |
| `0x14081c4e3` | **2845** | `ngeo_torgentor.cc` | 索引数组末元素 ≥ `p3[+0x14]` |
| `0x14081c531` | **2898** | `ngeo_torgentor.cc` | `BG2.count == p3[+0x04] × block_size` |
| `0x14081c51f` | **2899** | `ngeo_torgentor.cc` | `FUN_1410f17e0` 第 2 次 false |

**★ 精确常量**

| 地址 | 十六进制 | 值 | 语义 |
|---|---|---|---|
| `0x140016fa4` | `3debc8e3` | **0.115129254758358** | **ln(10)/20**（误差 9.4e-10） |
| `0x14008ae08` | `c0dd0c55` | **-6.9077553749084473** | **−ln(1000)**（= −60 dB） |
| `0x14003962c` | `1e3ce508` | **9.9999996826552254e-21** | **1e-20 = −400 dB** |
| `0x140054554` | `41a80000` | 21.0f | 缩放因子 |
| `0x14006abac` | `c2200000` | -40.0f | dB 下限 |
| `0x1400185e0` | `80000000` | -0.0f | 符号翻转掩码 |

**★ 关键指令**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14081bcfd` | `minss xmm0, xmm8` | `x = min(ve, 1.0)` |
| `0x14081bd06` | `subss xmm1, xmm0` | `1.0 − x` |
| `0x14081bd34` | `mulss xmm1, xmm9` | `dB × ln(10)/20` |
| `0x14081bd3c` | `call FUN_14143a200` | `exp(...)` = `10^(dB/20)` |
| `0x14081bd79` | `mulss xmm11, xmm12` | `× 21.0f` |
| `0x14081bd89` | `divss xmm11, xmm0` | `÷ (float)param_1[+0x68]` |
| `0x14081bdf2`–`0x14081be32` | `div rdi` / `test rdx, rdx` ×4 | **整除性断言** |
| `0x14081be4c` | `sqrtss xmm15, xmm0` | `xmm15 = sqrt(Σ BG2[i]²)` |
| `0x14081bfc4`–`0x14081bfc9` | `addss` / `movss` | `BG0[dst] = BG0[src] + BG0[base+k]` |
| `0x14081bfd8`–`0x14081bfdd` | `addss` / `movss` | `BG1[dst] = BG1[src] + BG1[base+k]` |
| `0x14081bfe2` | `mov r8d, 3` | **3 通道** |
| `0x14081bff5` | `call FUN_14059ff90` | 3 通道交叉相关 |
| `0x14081c00e`–`0x14081c017` | `mulss` ×3 / `movss` | `BG2[dst] = BG2[src] × BG2[base+k] × corr × g1` |
| `0x14081c029`–`0x14081c02e` | `addss` / `movss` | `BG3[dst] = BG3[src] + BG3[base+k]` |
| `0x14081c05d` | `call FUN_14141d960` | **`argmax_f32`** |
| `0x14081c06a` | `xorps xmm0, xmm6` | 符号翻转（`xmm6 = −0.0f`） |
| `0x14081c06d` | `addss xmm0, xmm0` | `×2` |
| `0x14081c082`–`0x14081c087` | `mulss xmm0, xmm9` / `call FUN_14143a200` | `exp(g2 × ln10/20)` |
| `0x14081c247` | `divss xmm10, xmm0` | 能量平均 |
| `0x14081c2c3`–`0x14081c2c7` | `subss` / `addss` | **`c×xmm10 + (1−c)` 线性插值** |
| `0x14081c2fa` | `divsd xmm3, xmm0` | `÷ (double)param_1[+0x68]` |
| `0x14081c358` | `divss xmm14, xmm15` | `B / (RMS + ε)` 归一化 |
| `0x14081c389` | `divss xmm12, xmm0` | `21.0f / (float)param_2[+0x08]` |
| `0x14081c398` | `movss [rbp+0x2a00], xmm12` | 输出 A |
| `0x14081c3be` | `movss [rbp+0x2a04], xmm12` | 输出 B |

**★ `param_3` 布局**：`+0x00` 块大小（除数）/ `+0x04` 上界 / `+0x14` 断言上界 / `+0x18`/`+0x1C` 输出 /
`+0x20` BG0 / `+0x48` BG1 / `+0x70` BG2 / `+0x98` BG3（步长 0x28）。
**★ `param_2` 关键**：`+0x08` 采样率 / `+0x1e8` float / `+0x7d0`/`+0x7d8` int32 索引数组 /
`+0xe58`/`+0xe60` float 数组（argmax 输入）/ `+0x10c0`/`+0x10c4` 增益系数 / `+0x1238` 子对象。
**★ `param_1` 关键**：`+0x68` 采样计数 / `+0x78` `ve` / `+0x2a00`/`+0x2a04` 输出 / `+0x2fc8` argmax 缩放。
**★ 诊断串** `0x14008ac60` = `"demander a julien de d'augmenter ca %d,%d"`（法语内部留言）。

### E.6.34 `FUN_14081bc10` 的六个依赖函数（第七轮追加）

| 函数 | 大小 | 语义 | 签名 |
|---|---|---|---|
| `FUN_14059ff90` | 320 B | **带缓存的分段线性插值查表** | `(Table*, float, int) → float` |
| `FUN_1405fbf90` | 496 B | **对数域加权几何平均 + dB 钳位** | `(float a, float b, float c, float dB) → float` |
| `FUN_1410f0ed0` | 64 B | **`BufferGroup::sum_squares`** | `(BufferGroup*) → float` |
| `FUN_1410f1490` | 176 B | **`BufferGroup::scale`**（原地缩放） | `(BufferGroup*, float)` |
| `FUN_14144aa50` | 464 B | **`logf`**（单精度自然对数） | `(float) → float` |
| `FUN_14144c310` | 32 B | **`pow` 分派器** | `(double, double) → double` |

**★ `Table` 结构（0x48 B）**：`+0x20` `xs` / `+0x28` `ys` / `+0x30` `n` / `+0x38` `cached_i` / `+0x40` `cached_inv_dx`。
**★ 三种 mode**：`0` ⟹ 超界返回 **0.0f**；`3` ⟹ 返回**边界值**；其他 ⟹ 继续插值。
**★ 除零阈值** `0x140063f10` = **1.0000000000000001e-30**（double）。
**★ `morph_geomean` 核心**：`r = exp((1−c)·ln(b) + c·ln(a)) = b^(1−c)·a^c`；`pow(x, 0.25)` 四次方根
（`0x140028720` = **0.25**）；钳位 `1e-20`（`0x14003962c`）；断言 `ptq\eng/morph_stuff.hh` 行 55。
**★ `sum_squares`**：读 `bg[+0x00]` data / `bg[+0x10]` groups；每次 `add rax, 0x10`（4 float）
⟹ `groups = ⌈count/4⌉` ✓；`mulps xmm0, xmm0` 平方累加。
**★ `scale`**：`ucomiss xmm1, 1.0f` / `je` ⟹ k==1.0f 恒等跳过；16 路展开 + `prefetcht0 [r10+rdx+0x80]`。
**★ `logf` 常量**：`0x140198edc` = **1/16**（分支阈值）/ `0x140198ec0` = **1/3** / `0x140198e90` = **0.693115234375 ≈ ln(2)** /
`0x140198e80` = **1/80** / `0x140198e70` = **1/12** / `0x140198dd0` = **-inf** / `0x140198e00` = qNaN /
`0x140198e40` = **253**（指数偏置修正）/ 表 `0x14019da60`、`0x1401a0450`（各 4 项）。
**★ `pow` 分派**：`0x141602e30` 全局标志；`(flags & 3) == 3 ? FUN_141463cd0 : FUN_14144c330`。

### E.6.35 `FUN_1410f17e0` / `FUN_1407edda0` 与三个 double 常量（第七轮追加）

**★ `FUN_14081bc10` 的三个 double 常量**

| 常量 | 地址 | 字节 | 值 | 语义 |
|---|---|---|---|---|
| `CONST_D1` | `0x14001ed30` | `0000000000000840` | **3.0** | `pow(ve, 3)` = 立方 |
| `CONST_D2` | `0x14001ed68` | `0000000000004e40` | **60.0** | 缩放因子 |
| `CONST_D3` | `0x14001ed00` | `000000000000f03f` | **1.0** | 偏置 |

**★ `FUN_1410f17e0`（64 B）= `BufferGroup::all_nonzero`**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1410f17e0` | `mov r8,[rcx+0x10]` | `r8 = bg->groups` |
| `0x1410f17e4` | `mov rdx,[rcx+8]` | `rdx = bg->count` |
| `0x1410f17e8` | `shl r8, 2` | **`total = groups × 4` = 容量** |
| `0x1410f17ef` | `jae 0x1410f1817` | `count >= total` ⟹ 无填充区 ⟹ true |
| `0x1410f17f7` | `lea rcx,[rax+rdx*4]` | `p = &data[count]` |
| `0x1410f1804` | `ucomiss xmm0, xmm1` | `data[i] == 0 ?` |
| `0x1410f1817` | `mov al, 1` | 全部非零 ⟹ true |

**⟹ 只检查 `[count, groups×4)` 对齐填充槽位，不检查有效数据 ✓**

**★ `FUN_1407edda0`（336 B）= `Cfg::configure`（七缓冲 resize）**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407eddc2`–`0x1407eddd3` | `mov [rcx], edx` / `[rcx+4], r8d` / `[rcx+8], r9d` / `[rcx+0xC], eax` | 写入四个维度字段 |
| `0x1407eddd6` | `add rcx, 0x20` | `rcx = &BG0` |
| `0x1407eddde` | `mov rax,[rcx+0x18]` | `BG0.capacity` |
| `0x1407edde2` | `shl rax, 2` | `× 4` |
| `0x1407edde9` | `ja 0x1407ede9e` | 容量溢出 ⟹ 抛异常 |
| `0x1407eddef` | `call FUN_1410f13e0` | `BG0.resize(a×b)` |
| `0x1407eddfe` | `call FUN_1410f13e0` | `BG1.resize(b×a)` |
| `0x1407ede0d` | `call FUN_1410f13e0` | `BG2.resize(a×b)` |
| `0x1407ede1f` | `call FUN_1410f13e0` | `BG3.resize(a×b)` |
| `0x1407ede2b` | `cmp [rbx+0xc], 1` / `jne 0x1407ede8c` | **断言 `c==0 || d==1`（sygeg_bottlegor.cc:70）** |
| `0x1407ede41` | `call FUN_1410f13e0` | `BG4.resize(c×a×b)` |
| `0x1407ede57` | `call FUN_1410f13e0` | `BG5.resize(d×a×b)` |
| `0x1407ede66` | `call FUN_1410f13e0` | `BG6.resize(c)` |
| `0x1407eddad` | `mov rax,[rip+0xdb674c]` | **`__security_cookie` @ `0x1415a4500`** |
| `0x1407ede76` | `call FUN_141420760` | `__security_check_cookie` |

**★ 七缓冲 resize 公式（独立验证 §3.9t）**

| BG | 偏移 | resize 参数 | 代入 `a=n2`、`b=n1` | §3.9t 记录 | 结论 |
|---|---|---|---|---|---|
| BG0 | `+0x20` | `a × b` | `n2 × n1` | n1×n2 | ✓ |
| BG1 | `+0x48` | `b × a` | `n1 × n2` | n1×n2 | ✓ |
| BG2 | `+0x70` | `a × b` | `n2 × n1` | n2×n1 | ✓ |
| BG3 | `+0x98` | `a × b` | `n2 × n1` | n2×n1 | ✓ |
| BG4 | `+0xC0` | `c × a × b` | `g[+0x08] × n2 × n1` | g[+0x08]×n2×n1 | ✓ |
| BG5 | `+0xE8` | `d × a × b` | `g[+0x0C] × n2 × n1` | g[+0x0C]×n2×n1 | ✓ |
| BG6 | `+0x110` | `c` | `g[+0x08]` | g[+0x08] | ✓ |

**★ 溢出路径**：`FUN_140409da0` + `FUN_14040bb00` + `FUN_140229390` + `FUN_14110e970` ⟹ 构造并抛出异常。

### E.6.36 重大纠正：`FUN_14141c330`/`c420`/`FUN_14141d8c0`（第七轮追加）

**★ `FUN_14141c330`（240 B）= `find_first_i32`**（纠正 §E.6.29 的「掩码 argmin/max」判定）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141c349`–`0x14141c353` | `vmovd`/`vpshufd(0)`/`vinsertf128` | int32 广播（8 路） |
| `0x14141c360` | `vpcmpeqd ymm1, ymm3, [rcx]` | 比较 8×int32 |
| `0x14141c364` | `vpmovmskb eax, ymm1` | **字节掩码（每 int32 4 B）** |
| `0x14141c36c` | `add rcx, 0x20` | 8 × 4 B |
| `0x14141c3b2` | `tzcnt eax, eax` | **最低置位（字节位置）** |
| `0x14141c3b8` | `add rax, rcx` | **指针算术按字节，无需 `shr 2`** ✓ |
| `0x14141c3a8` | `mov rax, rcx` | 未找到 → 返回 `end` |
| `0x14141c412` | `bsf eax, eax` | SSE 路径 |

**★ `FUN_14141c420`（240 B）= `find_first_i64`**：广播 `vmovq` + `vpunpcklqdq`；比较 `vpcmpeqq`；
标量步长 8 B（`add rcx, 8`）。

**★ `FUN_14141d8c0`（160 B）= 有符号/无符号双模式 `argmax_i32`**（纠正 §E.6.29 的「整数 argmin/max」）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141d8c6` | `mov edx,[rip+0x186c90]` | CPU 特性字 @ `0x1415a455c` |
| `0x14141d8dd` | `jmp 0x14141cd70` | **AVX2 版本** |
| `0x14141d8f0` | `jmp 0x14141cfe0` | **SSE 版本** |
| `0x14141d8f5` | `test r8b, r8b` | 模式选择 |
| `0x14141d8fd` | `mov edx, 0x80000000` | **有符号初值 `INT32_MIN`** |
| `0x14141d914` | `cmovl r8, rcx` | **有符号 < ⟹ result = p** |
| `0x14141d91e` | `cmovge eax, edx` | **有符号 ≥ ⟹ v = best** |
| `0x14141d92c` | `xor eax, eax` | **无符号初值 0** |
| `0x14141d944` | `cmovb r8, rcx` | **无符号 < ⟹ result = p** |
| `0x14141d94e` | `cmovae edx, eax` | **无符号 ≥ ⟹ v = best** |

**⟹ 两个分支都是 argmax，区别仅在条件码；都用严格小于 ⟹ 返回第一个最大元素 ✓**
**⟹ 3 处调用**：`FUN_140585600` @ `0x140585745`、`FUN_140712040` @ `0x14071221b`、`FUN_14110bdc0` @ `0x14110be34`。

**★ 库的真实结构（5 类 × 3 宽度）**

| 类别 | i8 | i32 | i64 | f32 | f64 | u32 |
|---|---|---|---|---|---|---|
| 查找（正向） | `find_first_i8` | `find_first_i32` | `find_first_i64` | — | — | — |
| 查找（反向） | `find_last_i8` | — | — | — | — | — |
| 查找（差异） | `mismatch_i8` | — | — | — | — | — |
| 计数 | — | `count_equal_i32` | — | — | — | — |
| 极值（arg） | — | `argmax_i32`（双模式） | — | `argmin_f32`/`argmax_f32` | — | — |
| 极值（值） | — | — | — | — | `min_f64`/`max_f64` | `max_u32` |
| 过滤 | — | `remove_if_equal_i32` | `remove_if_equal_i64` | — | — | — |

**⟹ 没有任何 `argmin` 整数版本；整数极值只有 argmax（双条件码）。**
**⟹ 库是 C++ 标准库算法（`<algorithm>`）的 SIMD 加速版本。**

### E.6.37 `argmax_i32` AVX2/SSE：无符号→有符号的偏移技巧

**★ `FUN_14141cd70`（624 B，162 条）= AVX2；`FUN_14141cfe0`（480 B，136 条）= SSE**

**核心技巧：`vpsubd data − OFFSET[unsigned_mode]`**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141cdb2` | `movzx esi, r8b` | `unsigned_mode` (0/1) |
| `0x14141cdd4` | `lea rdx,[rip-0x128845b]` | **偏移表基址 = `0x140194980`** |
| `0x14141cdfb` | `shl rax, 5` | × 32 |
| `0x14141cdff` | `vmovdqu ymm8,[rax+rdx]` | **`ymm8 = OFFSET[mode]`** |
| `0x14141ce08` | `vpsubd ymm2, ymm0, ymm8` | **data − OFFSET ⟹ 进入有符号域** |
| `0x14141ce36` | `vpcmpgtd ymm0, ymm2, ymm4` | **有符号比较（统一）** |
| `0x14141ce3a` | `vpblendvb ymm6, ymm6, ymm7, ymm0` | 索引向量混合 |
| `0x14141ce40` | `vpmaxsd ymm4, ymm2, ymm4` | **有符号最大值** |

| `unsigned_mode` | `ymm8` 值 | 效果 |
|---|---|---|
| **0** | `{0}×8` | `data − 0` ⟹ **有符号比较** |
| **1** | `{0x80000000}×8` | `data − INT32_MIN` ⟹ **无符号转有符号** |

**⟹ 教科书级技巧**：`uint32 a < b` ⟺ `(int32)(a−0x80000000) < (int32)(b−0x80000000)`。
减 `INT32_MIN` 把无符号区间 `[0, 2^32)` 平移到 `[-2^31, 2^31)` ⟹ 之后可用有符号指令。
**⟹ SIMD 主循环无需分支处理有符号/无符号 —— 只有一次偏移表查表。**

**★ 偏移表与相关常量**

| 地址 | 内容 | 用途 |
|---|---|---|
| `0x140194950` | `{0}×4` + `{0x80000000}×4`（各 16 B） | **SSE 偏移表**（`rdx + rax*8`，`rax = mode×2`） |
| `0x140194980` | `{0}×8` + `{0x80000000}×8`（各 32 B） | **AVX2 偏移表**（`rdx + rax*32`） |
| `0x140194930` | 掩码表基址（`r15`） | 尾部掩码 |
| `0x140194a00` | 索引步长（`ymm10`） | `vpaddd` 递增 |
| `0x140194a40` | `0xFFFFFFFF` 向量 | `vpblendvb` 混合常量 |
| `0x140047750` | SSE 索引步长（`xmm8`） | `paddd` 递增 |
| `0x140054680` | `0xFFFFFFFF`（`xmm9`） | `pblendvb` 混合常量 |

**⟹ SSE 表在 AVX2 表之前 `0x30` 字节；两者内容一致（仅宽度不同）。**

**★ 索引解析（与 argmin_f32 完全同构）**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141cecb` | `vpcmpeqd ymm5, ymm1, ymm4` | ① 值匹配掩码 |
| `0x14141ced5` | `vpmovmskb eax, ymm5` | 字节掩码 |
| `0x14141cedf` | `vpminud ymm2, ymm1, ymm4` | ② 找最小索引 |
| `0x14141cef8` | `vpcmpeqd ymm2, ymm0, ymm4` | 索引匹配 |
| `0x14141cefc` | `vpmovmskb edx, ymm2` | 字节掩码 |
| `0x14141cf00` | `and edx, eax` | **③ 交叉：值匹配 ∧ 索引最小** |
| `0x14141cf02` | `bsf r8d, edx` | 找最低置位 |
| `0x14141cf0c` | `shr eax, 2` | 字节位置 → 通道号 |
| `0x14141cf13` | `vpermd ymm1, ymm0, ymm6` | 取出实际索引 |
| `0x14141cf1c` | `shl rax, 5` | 索引 × 32 B |

**⟹ 水平归约链**：`vpermq(0x4e)` → `vpmaxsd` → `vpshufd(0x4e)` → `vpmaxsd` → `vpshufd(0xb1)` → `vpmaxsd`。
**⟹ 防溢出上限**：`0x2000000000`（AVX2）/ `0x1000000000`（SSE）—— 与 argmin_f32 相同。

**★ 标量尾段的双模式（偏移加回）**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141cf65` | `cmovl r9, rcx` | 有符号 < ⟹ result = p |
| `0x14141cf70` | `cmovge eax, r10d` | 有符号 ≥ ⟹ v = best |
| `0x14141cf7e` | `mov eax, 0x80000000` | **偏移** |
| `0x14141cf83` | `add eax, r10d` | **`eax = best + INT32_MIN` ⟹ 加回偏移** |
| `0x14141cf94` | `cmovb r9, rcx` | 无符号 < ⟹ result = p |
| `0x14141cf9e` | `cmovae edx, eax` | 无符号 ≥ ⟹ v = best |

**⟹ SIMD 路径用 `vpsubd` 减偏移（进入有符号域），标量尾段用 `add` 加回（回到无符号域）—— 域切换的精确配对。**

**★ SSE 版本完全同构**：`0x14141d035` 的 `lea rdx,[rip-0x12886ec]` ⟹ `0x140194950`；
`psubd`/`pcmpgtd`/`pmaxsd`/`pblendvb`。**SSE 索引取出用栈**：`movdqu [rsp], xmm4` /
`mov r9d, [rsp + rax*4]`（与 argmin_f32 SSE 一致）。SSE 标量尾段同样双模式
（`0x14141d15e` 的 `mov eax, 0x80000000` / `add eax, r10d`）。

**★ 三个 argmax 实现的对比**

| | **argmax_f32**（`d960`/`d1c0`/`d3d0`） | **argmax_i32**（`d8c0`/`cd70`/`cfe0`） |
|---|---|---|
| 入口大小 | 112 B | 160 B |
| AVX2 大小 | 528 B | **624 B** |
| SSE 大小 | 368 B | **480 B** |
| 值更新 | `vmaxps` | **`vpmaxsd`**（有符号） |
| 比较 | `vcmpgt_oqps` | **`vpcmpgtd`**（有符号） |
| 偏移技巧 | 无 | **★ `vpsubd data − OFFSET[mode]`** |
| 模式 | 单一 | **有符号 / 无符号双模式** |
| 索引解析 | `vcmpeqps`→`vpminud`→`bsf` | `vpcmpeqd`→`vpminud`→`bsf`（**同构**） |
| 防溢出上限 | `0x2000000000`/`0x1000000000` | **同** |
| 标量尾部 | 单一（`comiss`） | **双模式**（`cmovl`/`cmovb`） |

**⟹ 两个 argmax 的索引解析与防溢出设计完全同构 —— 编译器模板化的证据。**
**⟹ `argmax_i32` 唯一的额外复杂度来自有符号/无符号双模式，用偏移表解决。**

### E.6.38 `maram.hh` 随机化舍入 + `FUN_14081c760` BG1 lerp 归一化

**★ `FUN_14058af40`（1056 B，308 条）= 随机化舍入（dithered rounding）**
源文件 `0x140016dc8` = `"                            ptq\eng\maram.hh"`，断言行 `0x9f` = 159。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14058af44` | `cmp dword ptr [rcx], 0` | **启用开关**（0 ⟹ 直接返回 `xmm2`） |
| `0x14058af57` | `mov eax, [rcx+4]` | 模式（0=加法 / 1=乘法） |
| `0x14058af5a` | `movss xmm0, [rcx+8]` | `y0` |
| `0x14058af8f` | `mulss xmm6, [rcx+0xC]` | 乘法模式 `hi = x * dy` |
| `0x14058af9a` | `addss xmm6, [rcx+0xC]` | 加法模式 `hi = x + dy` |
| `0x14058afa3`–`0x14058afbe` | `comiss` + `movaps` | 排序 + 钳位到 `x` |
| `0x14058afd6` | `subss xmm9, xmm5` | `range = hi − lo` |
| `0x14058afc1` | `movss xmm8, [rip-0x56c3aa]` | **★ `0x14001ec20` = 2^-32** |
| `0x14058afce` | `movss xmm7, [rip-0x573ffa]` | **★ `0x140016fdc` = 1.0f** |
| `0x14058aff3` | `shl ecx, 0xb` | **xorshift128：`s0 << 11`** |
| `0x14058affe` | `shr eax, 8` | **xorshift128：`>> 8`** |
| `0x14058b01a` | `mov [r8], r11d` | `s0 = s2` |
| `0x14058b029` | `mov [r8+4], ebx` | `s1 = s3` |
| `0x14058b02d` | `mov [r8+8], edi` | `s2 = t1` |
| `0x14058b031` | `mov [r8+0xc], r10d` | `s3 = t2` |
| `0x14058b315` | `add r9d, 5` / `cmp r9d, 0xa` | **最多 2 轮** |
| `0x14058b34b` | `mov edx, 0x9f` | 断言行 **159** |

```c
uint32_t a  = (s0 << 11) ^ s0;
uint32_t t1 = (((s3 >> 11) ^ a) >> 8) ^ a ^ s3;
uint32_t b  = (s1 << 11) ^ s1;
uint32_t t2 = (((t1 >> 11) ^ b) >> 8) ^ b ^ t1;
s0 = s2;  s1 = s3;  s2 = t1;  s3 = t2;

float u1 = (float)(int32_t)t1 * 2.3283064365386963e-10f;   // 2^-32
float u2 = (float)(int32_t)t2 * 2.3283064365386963e-10f;
float y  = lo + range * u1;
if (x >= y) accept = (y - lo) <= u2 * (x - lo);
else        accept = (1.0f - (y - x) / (hi - x)) >= u2;
```

**⟹ 候选点 `y` 在 `[lo, hi]` 内均匀采样，接受概率与 `|x − y|` 成反比。**
**⟹ 12 处调用**：`FUN_1404f4030`、`FUN_1407a6a70`、`FUN_1407be1a0`、`FUN_1407be700`、
`FUN_14081aed0`（×3）、**`FUN_14081bc10`**、`FUN_140820140`、`FUN_1408212f0`（×3）、`FUN_140824b50`（×2）。

**★ `FUN_14081bc10` 中的调用链（`0x14081c2b7`–`0x14081c364`）**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14081c2ba` | `mulss xmm2, xmm10` | `f = xmm6*xmm10 + (xmm8 − xmm6)` |
| `0x14081c2d2` | `movss xmm2, [r14+0x1e8]` | `d = param_2->field_1e8 − xmm8` |
| `0x14081c2e7` | `mulsd xmm3, [rip-0x7fd587]` | **★ `0x14001ed68` = 60.0** |
| `0x14081c2ef` | `mov eax, [rbp+0x68]` | `param_1->采样计数` |
| `0x14081c2fe` | `addsd xmm3, [rip-0x7fd606]` | **★ `0x14001ed00` = 1.0** |
| `0x14081c30d` | `lea rcx, [rbx+0x1e8]` | **★ MARAM 描述符 = `&owner->maram[0x1e8]`** |
| `0x14081c314` | `mov rdx, [rbp+0x2fb0]` | **★ xorshift128 状态 = `param_1->ptr_2fb0`** |
| `0x14081c31b` | `call 0x14058af40` | **随机化舍入** |
| `0x14081c320` | `movaps xmm2, xmm0` | **`xmm2 = c`（lerp 系数）** |
| `0x14081c32a` | `call 0x14081c760` | **BG1 逐行 lerp 归一化** |
| `0x14081c335` | `cmp [rsi+8], rax` | `BG1.count == n1 * k ?` |
| `0x14081c342` | `call 0x1410f17e0` | `all_nonzero(BG1)` |
| `0x14081c364` | `call 0x1410f1490` | `BufferGroup::scale` |

**★ `FUN_14081c760`（576 B，166 条）= BG1 逐行 lerp 归一化**
源文件 `0x14008ac40` = `"ptq\eng\ngeo_torgentor.cc"`，断言行 `0xaef` = **2799**。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14081c764` | `mov r8d, [rcx+8]` | `n1` |
| `0x14081c76e` | `cmp edx, r8d` / `jne 0x14081c980` | **断言 `k == n1`** |
| `0x14081c777` | `cmp r11d, 2` / `jb 0x14081c97b` | `k < 2` ⟹ 返回 |
| `0x14081c781` | `movss xmm3, [rip-0x8057ad]` | **`0x140016fdc` = 1.0f** |
| `0x14081c789` | `ucomiss xmm2, xmm3` / `je` | **`c == 1.0f` ⟹ 恒等返回** |
| `0x14081c7a8` | `mov eax, [rcx+8]` / `div r8d` | `nblocks = bg->count / n1` |
| `0x14081c7ae` | `divss xmm3, xmm0` | `scale = 1.0f / k` |
| `0x14081c7f0`–`0x14081c818` | `addss` ×4 | **4 路展开均值求和**（偏移 −2,−1,0,+1） |
| `0x14081c825` | `mulss xmm1, xmm0` | `mean = sum * scale` |
| `0x14081c870`–`0x14081c917` | `subss`/`mulss`/`addss` ×4 | **4 路展开 lerp 写回** |
| `0x14081c885` | `subss xmm0, xmm1` | `v − mean` |
| `0x14081c889` | `mulss xmm0, xmm2` | `× c` |
| `0x14081c88d` | `addss xmm0, xmm1` | `+ mean` |
| `0x14081c980` | `mov edx, 0xaef` | 断言行 **2799** |

**⟹ 核心运算：`data[i] = (data[i] − mean) * c + mean` = 以均值为中心的线性插值。**
**⟹ 重要修订：§3.10i 记录的「尾循环 BG1 缩放」实际是 lerp 归一化。**

**★ `FUN_1405a1c80`（128 B，41 条）= `ipdata_pole_adata` 浅拷贝构造**
源文件 `0x140064fe0` = `"com\eng\ipdata_pole_adata.cc"`，断言行 `0x2fb` = 763。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405a1c96` | `mov [rcx+0x18], esi` | `field_18 = 0` |
| `0x1405a1c9c` | `call 0x1402834d0` | 基类构造 |
| `0x1405a1ca5` | `sub rax, [rdi+0x18]` / `sar rax, 2` | `count = (end − begin) / 4` |
| `0x1405a1caf` | `mov [rbx+0x30], rax` | 写入 count |
| `0x1405a1cbc` | `mov [rbx+0x20], rsi` | `begin = src->begin` |
| `0x1405a1cc4` | `mov [rbx+0x28], rax` | `field_28 = src->field_30` |
| `0x1405a1cc8` | `cmp dword ptr [rdi+0x48], 1` | **断言 `mode == 1`** |
| `0x1405a1cd3` | `mov qword ptr [rbx+0x38], -1` | `cached = −1` |
| `0x1405a1ce6` | `mov edx, 0x2fb` | 断言行 **763** |

**⟹ 布局（0x48 B）：`+0x18` begin / `+0x20` end / `+0x28` 字段 / `+0x30` count /
`+0x38` 缓存索引（−1 = 无）/ `+0x48` 模式（必须 == 1）。**
**⟹ 与 §3.10j 的 `Table`（0x48 B）布局吻合。**
**⟹ 11 处调用**，含 **`FUN_14081bc10`（×2）**。

### E.6.39 数学库：`expf` / `sqrtf` / `pow` 的 FDLIBM 实现

**★ `FUN_14143a200`（352 B，69 条）= `expf`（查表版本）**

| 地址 | 值 | 识别 |
|---|---|---|
| `0x140196ba0` | **92.33248261689366** | **★ `64 × log2(e)`**（= 1.4426950408889634 × 64） |
| `0x140196bb0` | 0.010830424696249145 | `ln2` 低位补偿 |
| `0x140196bc0` | **0.16666666666666666** | **1/6** |
| `0x140196bd0` | **0.5** | |
| `0x140196b80` | **8192.0 = 2^13** | 上溢阈值 |
| `0x140196b90` | **-9600.0** | 下溢阈值 |
| `0x14019d430` | 1.0 | **★ 64 项 `2^(j/64)` 查表基址** |
| `0x141602e30` | — | **CPU 特性字（expf 分派）** |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14143a200` | `cmp dword ptr [rip+0x1c8c29], 0` | CPU 分派 |
| `0x14143a215` | `cmp edx, 0x42b00000` | `|x| >= 88.722839` |
| `0x14143a225` | `vmulsd xmm3, xmm0, [rip-0x12a368d]` | **`x × LOG2E_64`** |
| `0x14143a22d` | `vcvtpd2dq xmm4, xmm3` | `k = (int32)t` |
| `0x14143a23c` | `vfnmadd231sd xmm0, xmm1, [...]` | `r = x − k·LN2_HI` |
| `0x14143a250` | `and eax, 0x3f` | **`j = k & 0x3f`** |
| `0x14143a258` | `sar ecx, 6` | **`m = (k − j) >> 6`** |
| `0x14143a280` | `vmovsd xmm2, [r10 + rax*8]` | **查表 `TAB[j]`** |
| `0x14143a275` | `add rcx, 0x3ff` / `shl rcx, 0x34` | **`2^(64m)` 的指数构造** |
| `0x14143a290` | `vmulsd xmm0, xmm0, xmm2` | `q × 2^(64m)` |

**⟹ `0x140196ba0` = `64 × log2(e)` ⟹ 查表索引直接是 `k & 0x3f`（64 项表）✓**

**★ `FUN_14143ae20`（160 B，43 条）= `sqrtf` + EDOM 异常**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14143ae34` | `and eax, 0x7f800000` / `cmp eax, 0x7f800000` | inf / NaN 检测 |
| `0x14143ae40` | `test edx, 0x7fffff` | NaN 尾数检测 |
| `0x14143ae4e` | `jmp 0x141460360` | NaN 传播 |
| `0x14143ae55` | `jns 0x14143ae9e` | +inf ⟹ 返回 x |
| `0x14143ae80` | `mov dword ptr [rsp+0x28], 0x21` | **错误码 33 = EDOM** |
| `0x14143ae74` | `mov r8d, 0xffc00000` | **qNaN** |
| `0x14143ae5f` | `lea rcx, [rip-0x12a3f16]` | **函数名 `"sqrt"`** @ `0x140196f50` |
| `0x14143ae94` | `call 0x141460200` | **`__raise_fp_exception`** |
| `0x14143aeb2` | `sqrtss xmm0, xmm0` | **硬件 sqrt** |

**★ `FUN_14144c330`（2032 B，432 条）= `pow`（SSE2）；`FUN_141463cd0`（1872 B，371 条）= `pow`（AVX/FMA）**

**⟹ FDLIBM（SunPro）`__ieee754_pow` 的双版本实现。**

**共用常量表**

| 地址 | 值 | 识别 |
|---|---|---|
| `0x1401a1000` | **0.6931471805598903** | **ln(2) 高位** |
| `0x1401a1008` | **5.497923018708371e-14** | **ln(2) 低位** |
| `0x1401a1010` | **-0.5** | |
| `0x1401a1018` | **-0.6666666666666679** | −2/3 |
| `0x1401a1020` | **0.5000000000000007** | |
| `0x1401a1028` | **0.7999999995323976** | |
| `0x1401a1030` | **-0.6666666663487739** | |
| `0x1401a1038` | **-1.142909628459501** | |
| `0x1401a1040` | **1.0000415263675542** | |
| `0x1401999a8` | **4503599627370496.0** | **2^52** |
| `0x14019f3e0` | **369.3299304675746** | 2^1023/sqrt(2) |
| `0x14019f3e8` | **103079215104.5** | 2^36.5 |
| `0x14019f3f0` | **-0.0027076061741126978** | P2 |
| `0x14019f3f8` | **5.0411407304988844e-14** | |
| `0x14019f400` | **0.49999999999996786** | |
| `0x14019f408` | **0.16666666666665886** | **P1 = 1/6** |
| `0x14019f410` | **0.04166668084093659** | **P2 = 1/24** |
| `0x14019f418` | **0.008333335853047663** | **P3 = 1/120** |
| `0x1401999b0` | **5.486124068793689e+303** | 缩放因子 |
| `0x1400a52a8` | **2.2250738585072014e-308** | **DBL_MIN** |

**查表**

| 寻址 | 基址 | 项数 | 内容 |
|---|---|---|---|
| `[rcx+rdi+0x1a1048]` | `0x1401a1048` | 128（`shl rcx,5` ⟹ 32 B 步长） | **`ln(1+2^-j)` 高位** |
| `[rcx+rdi+0x1a1058]` | `0x1401a1058` | 128 | **`ln(1+2^-j)` 中位** |
| `[rcx+rdi+0x1a1060]` | `0x1401a1060` | 128 | **`ln(1+2^-j)` 低位** |
| `[rdi+rax*8+0x19f450]` | `0x14019f450` | 2^32 | **`2^k` 高位** |
| `[rdi+rax*8+0x19f458]` | `0x14019f458` | 2^32 | **`2^k` 低位** |

**快速路径**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14144c381` | `lea eax, [rbx-1]` / `cmp eax, 0x7fe` | `|x|` 的指数 ∈ [1, 0x7fe] |
| `0x14144c3a0` | `and eax, 0x7ff` / `sub eax, 0x3be` / `cmp eax, 0x80` | `|y| ∈ [2^-64, 2^64]` |
| `0x14144c3b9` | `jmp 0x14144c67c` | **★ `pow(x,y) ≈ x + y`** |

**⟹ `|x| ∈ [2^-6, 2^5]` 且 `|y| < 2^-12` ⟹ `pow(x, y) ≈ x + y`（FDLIBM 经典近似）✓**

**主路径关键点**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14144c6a6` | `movabs rcx, 0xc0196aab00000000` | **魔法常数** |
| `0x14144c6f3` | `shr rcx, 0x2d` / `and ecx, 0x7f` / `shl rcx, 5` | **`j = (rcx >> 45) & 0x7f`（32 B 步长）** |
| `0x14144c6ea` | `sar rax, 0x34` | `k = rcx >> 52` |
| `0x14144c719` | `movsd xmm1, [rcx+rdi+0x1a1048]` | **`ln(1+2^-j)` 高位** |
| `0x14144c752` | `addsd xmm6, [rcx+rdi+0x1a1058]` | 中位 |
| `0x14144c75b` | `addsd xmm11, [rcx+rdi+0x1a1060]` | 低位 |
| `0x14144c846` | `and rdx, 0xfffffffff8000000` | **拆分 `r = n + f`** |
| `0x14144c95a` | `shr rdx, 0x10` / `movzx eax, dl` | **`idx = (bits(r) >> 16) & 0xff`** |
| `0x14144c967` | `shl rcx, 0x2c` | **×2^44** |
| `0x14144c96f` | `add rcx, [rdi+rax*8+0x19f458]` | **`2^(n/2)` 精确查表** |

**SSE2 vs AVX/FMA 对比**

| | `FUN_14144c330`（SSE2） | `FUN_141463cd0`（AVX/FMA） |
|---|---|---|
| 大小 | **2032 B / 432 条** | **1872 B / 371 条** |
| 指令集 | `mulsd`/`addsd`/`subsd` | **`vmulsd`/`vaddsd`/`vfmadd213sd`/`vfmadd231sd`** |
| 多项式 | 显式 Horner | **FMA 融合** |
| 符号处理 | `xorps` | **`vxorpd`** |
| 混合 | `andps` | **`vandpd`** |
| 比较 | `comisd` | **`vcomisd`** |

**⟹ AVX 版更小（1872 < 2032 B）因为 FMA 把 `mul`+`add` 合并为单指令。**

**尾部辅助函数**

| 函数 | 用途 |
|---|---|
| `FUN_141463740` | **`scalbn` 缩放** |
| `FUN_141463780` | 2^n 缩放 |
| `FUN_1414637b0` | `pow(±inf, 整数)` 特殊返回 |
| `FUN_141463810` | `pow` 下溢/上溢处理 |
| `FUN_141463850` | `pow` 上溢（非负） |
| `FUN_1414638a0` | `pow` 下溢（负数） |
| `FUN_1414604d0` | `expf` 溢出/下溢/NaN（`r8d` = 1/2/3） |
| `FUN_141460200` | **`__raise_fp_exception`** |
| `FUN_141460360` | NaN 传播 |

**★ 数学库全景**

| 函数 | 地址 | 大小 | 语义 | 版本 |
|---|---|---|---|---|
| `expf` | `0x14143a200` | 352 B | **查表 expf**（64 项 `2^(j/64)`） | AVX/FMA |
| `expf`（回退） | `0x14143a090` | — | SSE 版 | SSE2 |
| `sqrtf` | `0x14143ae20` | 160 B | **`sqrtf` + EDOM 异常** | 通用 |
| `logf` | `0x14144aa50` | 464 B | 分段多项式 logf | — |
| `pow` | `0x14144c310` | 32 B | **分派器** | — |
| **`pow`（SSE2）** | **`0x14144c330`** | **2032 B** | **FDLIBM `__ieee754_pow`** | SSE2 |
| **`pow`（AVX/FMA）** | **`0x141463cd0`** | **1872 B** | **FDLIBM `__ieee754_pow`** | AVX/FMA |
| `scalbn` | `0x141463740` | — | 2^n 缩放 | — |
| `raise_fp_exception` | `0x141460200` | — | **errno/异常抛出** | — |

**⟹ 全部为 FDLIBM（SunPro）/ Intel 数学库的标准实现 —— 非自研。**

### E.6.40 `FUN_1407e8cb0` 七缓冲区分配器；`sygeg_bottlegor.cc` 断言全表

**★ `FUN_1407e8cb0`（976 B）= 七缓冲区分配器**（源 `ptq\eng\sygeg_bottlegor.cc`，断言行 21/23/26/38/70）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e8cf4` | `mov eax, 0x990` | **mode != 0 偏移** |
| `0x1407e8cf9` | `mov r15d, 0x718` | **mode == 0 偏移** |
| `0x1407e8d02` | `cmovne r15d, eax` | `r15d = (mode != 0) ? 0x990 : 0x718` |
| `0x1407e8d0e` | `mov rax, [r15+rsi+8]` | `[SGenGroup + 0x718/0x990 + 8]` = end |
| `0x1407e8d13` | `sub rax, [r15+rsi]` | `[SGenGroup + 0x718/0x990]` = begin |
| `0x1407e8d1e` | `jb 0x1407e9069` | 断言（行 38） |
| `0x1407e8d24` | `mov eax, 0x730` / `mov ecx, 0x9a8` | 维度数组偏移 |
| `0x1407e8d31` | `cmovne eax, ecx` | `eax = (mode != 0) ? 0x9a8 : 0x730` |
| `0x1407e8d34` | `mov ecx, [rax+rsi]` | **`[SGenGroup + 0x730/0x9a8]` = n1** |
| `0x1407e8d37` | `mov eax, [rsi+0x108]` | **★ `[SGenGroup + 0x108]` = n2（新字段）** |
| `0x1407e8d3d` | `mov [rbx], eax` | `BgSet[+0x00] = n2` |
| `0x1407e8d3f` | `mov [rbx+4], ecx` | `BgSet[+0x04] = n1` |
| `0x1407e8d49` | `imul eax, ecx` / `ja 0x1407e8fe1` | 断言（行 21） |
| `0x1407e8d57` | `lea rcx,[rbx+0x20]` / `call 0x1410f13e0` | **BG0 ← n2×n1** |
| `0x1407e8d66` | `lea rcx,[rbx+0x48]` / `call 0x1410f13e0` | **BG1 ← n1×n2** |
| `0x1407e8d75` | `lea rcx,[rbx+0x70]` / `call 0x1410f13e0` | **BG2 ← n1×n2** |
| `0x1407e8d85` | `lea rcx,[rbx+0x98]` / `call 0x1410f13e0` | **BG3 ← n1×n2** |
| `0x1407e8daa` | `lea rcx,[rbx+0xc0]` / `call 0x1410f13e0` | **BG4 ← n1×n2×n1** |
| `0x1407e8dc0` | `lea rcx,[rbx+0xe8]` / `call 0x1410f13e0` | **BG5 ← n1×n2×n1** |

**偏移表**

| 用途 | `mode == 0` | `mode != 0` |
|---|---|---|
| **偏移表（begin/end 数组）** | `SGenGroup + 0x718` | `SGenGroup + 0x990` |
| **维度数组（n1）** | `SGenGroup + 0x730` | `SGenGroup + 0x9a8` |

**BgSet 布局**：`+0x00` n2 / `+0x04` n1 / `+0x08` 0 / `+0x0C` 第三维度 /
`+0x20` BG0（n2×n1）/ `+0x48` BG1（n1×n2）/ `+0x70` BG2（n1×n2）/ `+0x98` BG3（n1×n2）/
`+0xC0` BG4（n1×n2×n1）/ `+0xE8` BG5（n1×n2×n1）/ `+0x110` BG6（n1）。

**⟹ 与 §3.10k 的 `FUN_1407edda0`（`Cfg::configure`）七缓冲布局完全吻合 ✓**
**⟹ 新增 SGenGroup 字段：`+0x108` = n2（第二维度）。**

**★ `sygeg_bottlegor.cc` 断言全表（33 处）**

| 地址 | 行 | 所属函数 | 大小 |
|---|---|---|---|
| `0x1407e8bef` | 233 | `FUN_1407e8830`（能量估计） | 976 B |
| **`0x1407e8fdb`** | **21** | **`FUN_1407e8cb0`（缓冲区分配器）** | 976 B |
| `0x1407e903f` | 70 | `FUN_1407e8cb0` | 976 B |
| `0x1407e9051` | 38 | `FUN_1407e8cb0` | 976 B |
| `0x1407e9063` | 26 | `FUN_1407e8cb0` | 976 B |
| `0x1407e9075` | 23 | `FUN_1407e8cb0` | 976 B |
| `0x1407e90cc` | 79 | `FUN_1407e9080`（行最小值） | 96 B |
| `0x1407e98eb` | 84 | `FUN_1407e98c0`（行取值） | 64 B |
| `0x1407ea004` | 576 | `FUN_1407e9900`（正交化） | 1824 B |
| `0x1407ea016` | 594 | `FUN_1407e9900` | 1824 B |
| `0x1407eac26`–`0x1407eb059` | 40/172/706/735/753/1216/1266/1273/1289/1290/1305 | `FUN_1407ead10`（分块描述符） | 848 B |
| `0x1407ebb27` | 153 | `FUN_1407eb610`（激励发生器） | 1312 B |
| `0x1407ed3b3`–`0x1407ed3e9` | 141/417/419/454 | `FUN_1407ed4c0`（共鸣反馈） | — |
| `0x1407edb40` | 49 | `FUN_1407eda90` | 192 B |
| `0x1407ede98` | 70 | `FUN_1407edda0`（`Cfg::configure`） | 336 B |
| `0x1407ee0c1` | 397 | `FUN_1407ee0d0`（频率权重） | — |
| `0x1407ee716` | 1095 | `FUN_1407ee400`（分音裁剪） | 800 B |
| `0x1407efb79` | 1013 | `FUN_1407ee720`（系数生成） | 5248 B |
| `0x1407efb8b` | 971 | `FUN_1407ee720` | 5248 B |

**⟹ 源文件至少 1305 行；最小行号 21（`FUN_1407e8cb0`）。**

**★ `sygeg_bottlegor.hh` 断言（12 行号）**：**141**（18 次）、40、99、115、119、137、
3661、3670、3752、3769、3850、4121、**4122**。
**⟹ 头文件至少 4122 行；行 141 为高频断言。**
**⟹ 引用者含 `FUN_1408252d0`（渲染主循环）与 `FUN_14082c890`（音符触发）。**

**★ `sygeg_bottlegen_pimp_see.hh` 断言**：`0x1407eca1e`（行 190）、`0x1407eca30`（行 201）
属 `FUN_1407ecbb0`（系数重算）；`0x1407ee0af`（行 106）、`0x1407ee0c1`（行 397）属 `FUN_1407ee0d0`（频率权重）。

**★ `FUN_14141c690` 第四路径的运行时变量【纠正】**

| 地址 | `.data` 初始值 | 语义 |
|---|---|---|
| `0x1415a4550` | `0xFFFFFFFF` | 未使用 |
| `0x1415a4554` | `0xFFFFFFFF` | 未使用 |
| **`0x1415a4558`** | **1** | **第四路径开关**（`cmp ..., 2` @ `0x14141c7e8`） |
| **`0x1415a455c`** | **2** | **CPU 特性字**（`mov eax, [...]` @ `0x14141c690`） |
| `0x1415a4560` | `0x00000800` | 另一特性位（bit 11） |
| `0x1415a4564` | `0` | — |

**⟹ `0x1415a4558` 为独立的运行时状态变量，与 CPU 特性字无关。**
**⟹ `0x1415a455c` 静态初始值 `2` ⟹ `feat & 0x20`（AVX2）与 `feat & 0x04`（SSE）静态下都为 0
⟹ 全部走标量回退；运行时由 `FUN_141420e18`（CPU 检测）改写。**
**⟹ `FUN_14141c690`（`max_u32`）有四条路径：AVX2 / SSE / 标量 / 第四路径（`[0x1415a4558] == 2`）。**

### E.6.41 `SGenGroup` 字段歧义解决；系数-分音对应关系；复数谐振器

**★ `FUN_1407e98c0`（64 B）= `SGenGroup::row_value()`**（源 `sygeg_bottlegor.cc` 行 84）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e98c4` | `mov eax,[rcx+0x10]` | **★ `k = cur_part`（当前分音索引）** |
| `0x1407e98c7` | `cmp eax,[rcx+4]` / `jae` | 断言 `k < n1`（行 84） |
| `0x1407e98cc` | `imul eax,[rcx]` | **`k × n2`**（`[rcx+0x00]` = n2） |
| `0x1407e98d1` | `mov rax,[rcx+0x20]` | 数据指针 |
| `0x1407e98d5` | `movss xmm0,[rax+rdx*4]` | `data[k*n2]` |

**★ `FUN_1407e9080`（96 B）= `SGenGroup::row_min()`**（源 `sygeg_bottlegor.cc` 行 79）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e9084` | `mov r9d,[rcx+0x10]` | **★ `k = cur_part`** |
| `0x1407e908e` | `mov r8,[rcx+0x48]` | **★ BG1 数据** |
| `0x1407e9098` | `imul eax, ecx` | `(k+1) × n2` |
| `0x1407e909b` | `imul ecx, r9d` | `k × n2` |
| `0x1407e90aa` | `call 0x14141d9e0` | **★ `argmin_f32`** |
| `0x1407e90b3` | `maxss xmm0,[0x140016fdc]` | **`max(argmin, 1.0f)`** |

**★ `FUN_1407ea020` 的参数映射（`0x1407ea055`–`0x1407ea068`）**

| 寄存器 | 源 | 对象 | `+0x18` 语义 |
|---|---|---|---|
| `r14` | `rcx` | **SGenGroup** | **byte 首次渲染标志**（`0x1407ea6ee`） |
| `r13` | `rdx` | **Obj2（配置）** | **int32 块周期**（`0x1407ea0a6`） |
| `rsi` | `r8` | **Obj3（分块容器）** | **int32 区间上界 hi**（`0x1407ea526`） |
| `r15` | `r9` | param_4 | — |

**⟹ 此前记录的「`SGenGroup[+0x18]` dword 区间上界 vs byte 首次渲染标志」是跨对象混淆 —— 不存在联合体。**

**★ 系数-分音对应关系（`FUN_1407ea020` @ `0x1407ea4d0`–`0x1407ea557`）**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407ea4d0` | `mov r9d,[rbx]` | `start = bd[+0x00]` |
| `0x1407ea4d3` | `mov edx,[rbx+0xc]` / `add edx, r9d` | `end = bd[+0x0C] + start` |
| `0x1407ea4e2` | `mov rdi,[r14+0x188]` | **★ `seq_table`（float 序号表）** |
| `0x1407ea4f3` | `cvttss2si r8,[rdi+r10*4]` | **★ `k = (int32)seq[i]`（截断）** |
| `0x1407ea4fe` | `div dword ptr [rsi]` | **`q = k / n1`**（`[rsi+0x00]` = n1） |
| `0x1407ea503` | `cmp r11,[rsi+0x28]` / `jae` | 断言 `k < capacity` |
| `0x1407ea50d` | `mov rdx,[rsi+0x20]` | `Obj3` 数据数组 |
| `0x1407ea511` | `movss xmm0,[rdx+r11*4]` | **`coef = data[k]`** |
| `0x1407ea517` | `mov rdx,[r14+0x20]` | SGenGroup R 输入 |
| `0x1407ea51b` | `movss [rdx+r10*4], xmm0` | **`R_input[i] = coef`** |
| `0x1407ea521` | `cmp eax,[rsi+0x14]` / `jb` | **`q >= lo ?`** |
| `0x1407ea526` | `cmp eax,[rsi+0x18]` / `jae` | **`q < hi ?`** |
| `0x1407ea52b` | `mov rax,[r14+0x1B0]` | **分组内差分数组** |
| `0x1407ea532` | `mov dword ptr [rax+r10*4], 0` | **`group_diff[i] = 0.0f`**（在 `[lo,hi)` 内） |
| `0x1407ea53c` | `imul eax,[rsi]` | `q × n1` |
| `0x1407ea545` | `subss xmm0,[rax+rdx*4]` | **`coef − data[q·n1]`** |
| `0x1407ea551` | `movss [rax+r10*4], xmm0` | **`group_diff[i]`** |

**⟹ 数据流**：`seq_table[i]`（块内位置）→ `k`（分音索引）→ `coef = data[k]` →
`R_input[i]`；`group_diff[i] = (q ∈ [lo,hi)) ? 0 : coef − data[q·n1]`。

**★ `FUN_1407ebb30`（560 B）= 2×2 复数旋转累加器**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407ebb70` | `mov rax,[rdi+0x58]` / `lea rdx,[rax+r10*4]` | **re 数组** |
| `0x1407ebb81` | `mov rax,[rdi+0x80]` / `lea r8,[rax+r10*4]` | **im 数组** |
| `0x1407ebb8c` | `mov rax,[rdi+8]` / `lea rcx,[rax+r12*4]` | **cs 旋转系数（8 B 步长）** |
| `0x1407ebbd9` | `mulss xmm0,[rcx]` / `mulss xmm1,[rcx+4]` | **`nr = r·c0 + m·c1`** |
| `0x1407ebc04` | `mulss xmm0,[rcx+0xc]` / `mulss xmm1,[rcx+8]` | **`ni = r·c2 + m·c3`** |
| `0x1407ebca8` | `add rcx, 0x20` | 系数步进 |
| `0x1407ebd1f` | `movss [rbp+r11*4], xmm4` | `out[b] = sum_re` |
| `0x1407ebd2a` | `movss [rbp+rax*4], xmm5` | `out[b+1] = sum_im` |

**★ `FUN_1407ebd60`（960 B）= 带输入注入的复数谐振器**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407ebd8d` | `movss xmm9,[rdx-4]` | **★ `prev = in[-1]`（前一个采样）** |
| `0x1407ebdd0` | `movss xmm7,[r12+rbx*4]` | `in_re = in[b]` |
| `0x1407ebdd9` | `movss xmm8,[r12+rax*4]` | `in_im = in[b+1]` |
| `0x1407ebe06` | `mov rax,[rsi+0x30]` / `lea r8,[rax+r8*4]` | **★ cs2（输入耦合系数）** |
| `0x1407ebe49` | `mulss xmm1,[r8+4]` | `prev · cs2[1]` |
| `0x1407ebe6e` | `mulss xmm0,[r8]` | `in_re · cs2[0]` |
| `0x1407ebf2e` | `mulss xmm0,[rcx+0x14]` | **`[rcx+0x14]` = 旋转系数（不是 SGenGroup！）** |
| `0x1407ec0bc` | `movss [r15+rbx*4], xmm5` | `out[b] = sum_re` |

**★ `FUN_1407e8c30`（64 B）= `BufferGroup::zero_fill_tail()`**

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407e8c30` | `mov rax,[rcx+0x10]` / `shl rax, 2` | `need = count × 4` |
| `0x1407e8c34` | `mov rdx,[rcx+8]` | `cap = capacity`（字节） |
| `0x1407e8c53` | `mov dword ptr [rax+rdx*4], r8d` | `data[i] = 0.0f` |

**⟹ 与 §3.10k 的 `FUN_1410f17e0`（`all_nonzero` 检查填充槽位）配对。**

**★ `SGenGroup` 字段最终确认表**

| 偏移 | 类型 | 语义 |
|---|---|---|
| `+0x00` | int32 | **n2**（行数） |
| `+0x04` | int32 | **n1**（列数/分音数） |
| `+0x08` | int32 | 0 |
| `+0x0C` | float | `1.0f / Obj2[+0x00]` |
| **`+0x10`** | **int32** | **当前分音索引 k** ← 歧义解决 |
| **`+0x14`** | **int32** | **计数器**（初始 −1，`inc`）← 歧义解决 |
| **`+0x18`** | **byte** | **首次渲染标志** ← 重叠问题不成立 |
| `+0x20` | ptr | **R 输入数据** |
| `+0x48` | ptr | **BG1 数据** |
| **`+0x188`** | **ptr** | **float 序号表**（块内位置 → 分音索引） |
| **`+0x1B0`** | **ptr** | **分组内差分数组** |
| `+0x718` | byte | 缓冲模式标志 |
| `+0x720` | int32 | 派生量（`cvttss2si` + 1） |
| `+0x728` | int32 | 派生量 |
| **`+0x768`** | **int32** | **`= Obj2[+0x18]`（块周期）** |
| **`+0x76C`** | **int32** | **`= Obj2[+0x1C] % Obj2[+0x18]`** |
| **`+0x770`** | **int32** | **`= −(Obj2[+0x1C] / Obj2[+0x18])`** |
| `+0x788`/`+0x7B8` | — | 首次渲染填充区 |

**⟹ 五项歧义全部解决。分块与多速率：`[+0x768]` 块周期、`[+0x76C]` 相位余数、`[+0x770]` 负块计数。**

### E.6.42 参数注册系统（第九轮补录）

| VA | 大小 | 调用次数 | 语义 |
|---|---|---|---|
| `0x1405db680` | 43,744 B | 1 | 参数注册主函数（9,817 条指令，324 个注册调用点） |
| `0x1405efe00` | 208 B | **271** | `ParamDesc::init(d, abbrev, display, kind, id)` |
| `0x1405efd90` | 112 B | **53** | `ParamDesc::init5(d, abbrev, display, ren, s4, kind, id)` |
| `0x1405db450` | 16 B | **342** | `slot_ptr(reg, i)` → `base + i*160` |
| `0x1405db650` | 16 B | **29** | `add rcx,0x48; jmp FUN_1405db460`（乐器改名映射） |
| `0x1405db460` | — | 29 | 改名映射写入 |
| `0x1405f2dc0` | 208 B | 1 | 预分配 326 个参数槽（`mov edx, 0x145`） |
| `0x140229390` | 80 B | 790 | `std::string::string(const char*)` |
| `0x14022bf10` | 128 B | 791 | `std::string::~string()` |
| `0x14022bc90` | 96 B | 27 | `std::string::_Tidy` / 释放 |
| `0x14022c010` | 288 B | 10 | `std::string::assign()` |
| `0x140225f50` | 112 B | 2 | `operator new` |
| `0x14110ca30` | 288 B | 2 | 断言 |
| `0x141420760` | 32 B | 1 | — |

**关键内部地址**：

| VA | 内容 |
|---|---|
| `0x140068778` | `"INVALID"` |
| `0x140068780` | `"Sample Rate"` |
| `0x14006878c` | `"SRate"` |
| `0x140068798` | `"Internal Sample Rate"` |
| `0x1400687a8` | `"Rate"`（ISRate 尾部片段） |

**`ParamDesc` 偏移（0xA0 B）**：

| 偏移 | 类型 | 内容 |
|---|---|---|
| `+0x00` | int32 | flag（`init` 置 0） |
| `+0x08` | `std::string` | abbrev 副本 |
| `+0x28` | `std::string` | display 副本 |
| `+0x48` | `std::string` | **abbrev**（`init5` 覆盖为跨乐器缩写） |
| `+0x68` | `std::string` | **display**（`init5` 覆盖为跨乐器显示名） |
| `+0x88` | `std::string` | s3 |
| `+0xA8` | `std::string` | s4（slot 0：内部参数显示名） |
| `+0xC8` | `std::string` | s5 |
| `+0xE8` | `std::string` | s6（slot 0：内部参数缩写） |
| `+0x108` | `std::string` | s7 |
| `+0x138` | int64 | slot 0 置 1 |
| **`+0x98`** | **int32** | **kind** |
| **`+0x9C`** | **int32** | **id**（0=标量 / 1=多维） |

**槽位编号**：预分配 326（0..325）；slot 0 = 保留表头；slot 325 = `INVALID` 哨兵；
用户参数 slot 14..324（311 个）。

### E.6.43 i18n 子系统（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x140564ad0` | 544 B | `UIManagerBase::load_i18n`（`ptq\plug\ui_manager_base.cc:310`） |
| `0x14056c050` | 768 B | JUCE 音频设备面板翻译注册（13 项静态表） |
| `0x1411c82e4` | 64 B | 原子替换全局翻译表根（加锁 / `xchg` 解锁 / 旧根释放） |
| `0x1411cafac` | 132 B | `i18n_translate` 加锁包装（未加载时返回 fallback） |
| `0x1411caf20` | 140 B | XML 树递归查找（`+0x18` 子容器 / `+0x38` flag / `+0x40` first_child） |
| `0x1411bb9ac` | 128 B | `AttrArray::get`（命中取属性 / 未命中返回 fallback） |
| `0x1411bc354` | 184 B | `AttrArray::find` 线性扫描（`+0x00` items / `+0x0C` count / `+0x20` case_sensitive） |
| `0x1411b8658` | 108 B | **UTF-8 解码器**（返回 int32 码点，非哈希） |
| `0x1411a6b94` | 108 B | `utf8_icmp` UTF-8 感知大小写不敏感比较（三路） |
| `0x141451c68` | 8 B | 转发：`xor edx,edx` / `jmp FUN_141451b70` |
| `0x141451b70` | 248 B | `unicode_fold` Unicode 大小写折叠 |
| `0x141431e08` | — | 取当前 locale |
| `0x141464f78` | — | `LCMapStringEx` 包装（`0x200` = `LCMAP_LOWERCASE`） |
| `0x1411b6034` | — | 自旋锁加锁 |
| `0x1411ae2a4` | — | 引用计数释放 |
| `0x1411ad1f0` | — | 属性数组按索引取项 |
| `0x1411aa300` | — | 建 XML 解析器 |
| `0x1411ac260` | — | XML 元素析构 |
| `0x1411cada0` | — | 取出属性字符串 |
| `0x1411b8118` | — | 建 XML 元素（`-1` = 长度未知） |
| `0x1411ad330` / `0x1411ad390` / `0x1411ad430` | — | 字符串拼接 |
| `0x1411addec` | — | 追加到 XML 文档 |
| `0x1411a958c` | — | 节点拷贝构造 |
| `0x1411ab910` | — | 静态析构 |
| `0x1414b72c4` | 76 B | i18n 全局析构（`if (g_root) release(g_root, 1)`） |
| `0x14044f1d0` | — | 取资源管理器 |
| `0x14044f550` | — | 打开资源文件 |
| `0x1402621e0` | — | 取 XML 属性 |
| `0x1402266b0` | — | 构造字符串 |
| `0x14146eb30` | — | `strlen` |

**全局变量**：

| VA | 类型 | 内容 |
|---|---|---|
| `0x1415dfda4` | int32 | `load_i18n` 一次性守卫 |
| `0x1415e8b20` | int32 | i18n 自旋锁 |
| `0x1415e8b58` | ptr | 全局翻译表根节点（`XmlElement*`） |
| `0x1415e8b70` | — | atexit 析构入口 |
| `0x14159cc40` | — | COW 空串控制块哨兵 |
| `0x14159cc70` / `0x14159cc78` | — | atexit 析构 |

**字符串常量**：

| VA | 内容 |
|---|---|
| `0x140062290` | `"i18n.db"` |
| `0x1400300fc` | `"lang"` |
| `0x14008dc28` | `"com\bas\i18n.cc"`（**无 .text 引用**） |
| `0x14008dc6a` | `"Tags mismatch for translation of "`（**无 .text 引用**） |
| `0x14008dcd4` | `"Warning: no translation given for "`（**无 .text 引用**） |
| `0x14008dd20` | `"corrupt i18n file"`（**无 .text 引用**） |
| `0x140061ec8` | `"ptq\plug\ui_manager_base.cc"` |
| `0x1400620cc` | `"\"` |
| `0x1400620d0` | `"="` |
| `0x140022880` | 拼接分隔符 |
| `0x140015860` | NULL 哨兵（16 B） |

**Unicode 折叠相关**：

| VA / 偏移 | 内容 |
|---|---|
| `0x14019be90` | Unicode 属性表（2 B/项），bit 1 = 可大小写折叠 |
| `[tbl+0x118]` | 单/双字节折叠映射表 |
| `[tbl+0x138]` | 宽字符折叠表（`LCMapStringEx` 输入） |
| `0xFDE9` | locale 特殊标记 |
| `0x200` | `LCMAP_LOWERCASE` |
| `0xFFFF` | 码点哨兵 |

**标签 ID 规范**：`@MULE$?<TYPE>$?<KEY>`，`<TYPE>` ∈ {`ID`, `ST`}。

### E.6.44 `morph_geomean` 与 `sinf`（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x1405fbf90` | 496 B | `morph_geomean(a, b, c, k)`（`ptq\eng/morph_stuff.hh:55`） |
| `0x14143aad0` | 848 B | `sinf`（查表 + 多项式，分派字 `0x141602e30`） |
| `0x14143a200` | 352 B | `expf`（64 项 `2^(j/64)` 表） |
| `0x14143ae20` | 160 B | `sqrtf` + EDOM（错误码 33） |
| `0x14144aa50` | — | `logf` |
| `0x14144c310` | — | `pow` 分派器 |
| `0x1410f0ed0` | — | `sum_squares` |

**三个调用点**：

| 调用方 VA | 调用点 VA | `a` | `b` | `c` | `k` |
|---|---|---|---|---|---|
| `0x1407116e0`（736 B） | `0x140711928` | `xmm8` | `xmm7` | `xmm9` | −40 dB |
| `0x14081bc10`（2384 B） | `0x14081bdb2` | `xmm8` | `expf(−ln1000·…)` | `[obj+0x164]` | −40 dB |
| `0x1408234a0`（880 B） | `0x140823689` | 0.0f | 1.0f | `sin⁴(field_274·π/2)` | −30 dB |

**`morph_geomean` 内部常量**：

| VA | 值 | 用途 |
|---|---|---|
| `0x140016fa4` | 0.115129255 = ln(10)/20 | `g = 10^(k/20)` |
| `0x140016fdc` | 1.0 | `k==0` 时 `g=1`；`w = 1-c` |
| `0x140028720` | (f64) 0.25 | `c^(1/4)` / `(1-c)^(1/4)` |
| `0x14003962c` | 9.99999968e-21 | 下界钳位 |
| `0x1400185d0` | 0x7fffffff | 绝对值掩码 |
| `0x14006abac` | −40.0 | `k`（调用点 1、2） |
| `0x140048d88` | −30.0 | `k`（调用点 3） |
| `0x14001ed64` | 3.14159274 = π | `θ = field_274·π/2` |
| `0x140016fc4` | 0.5 | `θ` 的半周期系数 |
| `0x14008ae08` | −6.90775537 = −ln(1000) | 调用点 2 的 `b` |
| `0x140054554` | 21.0 | 引擎入口系数 |

**`sinf` 内部常量**：

| VA | 值 | 用途 |
|---|---|---|
| `0x141602e30` | — | 分派字（与 `expf` 共用） |
| `0x3f490fdb` | 3.14159274 | `|x| > π` 归约阈值 |
| `0x3c000000` | 0.0078125 | 线性近似阈值 |
| `0x39000000` | 2^-12 | 三次多项式阈值 |
| `0x14019dcd0` | — | 归约表（指数提取） |
| `0x14019dcc0` / `0x14019dcc8` / `0x14019dcb8` / `0x14019dcb0` | — | 五次多项式系数 |
| `0x140196f40` / `0x140196f48` | — | 线性近似系数 |
| `0x140198e90` | 0.693115234375 ≈ ln(2) | 三次多项式系数 |
| `0x140196e50` / `0x140196e60` / `0x140196e70` / `0x140196e80` / `0x140196ea0` | — | 归约辅助常量 |

**待定字段**：`[owner+0x1238]+0x164`（调用点 2 的 `c`）—— 写入方未定位。

### E.6.45 `VPiano` 虚表槽 0 校验状态机（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x1407c5750` | 480 B | `VPiano` 虚表槽 0 —— 校验状态机（`com\ptor/bxscs_ctox.hh:154`） |
| `0x140743700` | — | 构造临时对象 |
| `0x140776cc0` | — | 取校验上下文（`self` → `ctx`） |
| `0x141128150` | — | 加锁（`ctx+0x80`） |
| `0x1411284c0` | — | 解锁 |
| `0x140259b00` | — | vector 深拷贝（`dst, begin, end`） |
| `0x140461d50` | — | 快照预处理 / 规范化（**内部逻辑未还原**） |
| `0x14022bd60` | — | vector 析构 |
| `0x141128020` | — | 对象析构 |
| `0x141420404` | — | `free` |

**运行时填充的全局（静态不可解）**：

| VA | 类型 | 用途 |
|---|---|---|
| `0x1407cda54` | int32 | `n` —— 间接调用偏移 `2n` |
| `0x1407cda60` | 8 B 指针 | `p` —— 间接调用基址 |

间接调用目标 `r8 = p + 2n`，第二参数魔数 `0x22a52bb7aa4f7492`。
地址计算含 `(&p) & 0xf` 的先加后减（净零），用于干扰静态分析。

**状态机 `self+0x158`**：

| 值 | 含义 | 转移 |
|---|---|---|
| 0 | 未校验 | `rc != 0` ⟹ 2 |
| 1 | 校验通过 | 终态 |
| 2 | 校验失败 | `rc == 0` ⟹ 1 |

**快照结构（`ctx+0x10` 起 0x60 B）**：

| 相对偏移 | 大小 | 内容 |
|---|---|---|
| `+0x00` | 8 B | 指针（断言必须为 NULL） |
| `+0x08` | 0x18 B | head1 |
| `+0x20` | 0x18 B | vec1（`begin` / `end`） |
| `+0x38` | 0x18 B | head2 |
| `+0x50` | 0x18 B | vec2 |
| `+0x68` | 4 B | 标志位（bit0 复制 / bit1 翻转） |

**字符串**：`0x140039c78` = `"                            com\ptor/bxscs_ctox.hh"`。

### E.6.46 `max_u32` 与 SIMD LUT 区域（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x14141c690` | 480 B | `max_u32(begin, end)` —— 三条 SIMD 路径 + 第四路径 |

**分派判据**：

| 路径 | 判据 | 指令集 | 累加器 | 水平归约 |
|---|---|---|---|---|
| A | `len >= 0x20 && [0x1415a455c] & 0x20` | AVX2 | 1× ymm | `vpermq 0x4e` → `vpshufd 0x4e` → `vpshufd 0xb1` |
| B | `len >= 0x10 && [0x1415a455c] & 0x04` | SSE4.1 | 1× xmm | `pshufd 0x4e` → `pshufd 0xb1` |
| C | 兜底 | 标量 | — | — |
| **C′** | `n >= 8 && [0x1415a4558] >= 2` | SSE4.1 | **2× xmm** | **`psrldq 8` → `psrldq 4`** |

**LUT 区域（`0x1401948f0`–`0x1401949AF`）**：

| VA | 大小 | 内容 | 用途 |
|---|---|---|---|
| `0x1401948f0` | 16 B | `00 01 02 03 04 05 06 07` ×2 | 索引序列（消费者未定位） |
| `0x140194900` | 16 B | `32 − 8·popcount(i)`（16 项全部吻合） | 分块大小表（`argmax` 尾部） |
| `0x140194910` | 32 B | `0xFF` ×32 | `vpmaskmovd` 加载区 |
| `0x140194930` | 32 B | `0x00` ×32 | `vpmaskmovd` 锚点 / 不加载区 |
| `0x140194950` | 32 B | `MIN ×4, 0 ×12` | SSE 偏移表（`argmax_i32` unsigned） |
| `0x140194980` | 32 B | `MIN ×8, 0 ×8` | AVX2 偏移表（`argmax_i32` unsigned） |

**`vpmaskmovd` 尾部掩码取法**：`rax = 0x140194930 − (len & 0x1C)`。
八种 `tail` 取值（0/4/8/12/16/20/24/28 字节）全部验证：加载数 = `tail/4`。
掩码以 bit 31 判定：`0xFFFFFFFF` ⟹ 加载，`0x00000000` ⟹ 置零。

**全局变量**：

| VA | 类型 | 初值 | 语义 |
|---|---|---|---|
| `0x1415a455c` | uint32 | 2 | CPU 特性字（bit 0x20 = AVX2，bit 0x04 = SSE4.1） |
| `0x1415a4558` | int32 | 1 | **运行时状态变量**（第四路径判据 `>= 2`，默认不成立） |

### E.6.47 `+0xF4` 字段歧义与虚表类型 0（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x1407e8c00` | 48 B | `SGenHolder::init(kind)` —— 写 `SGen+0xF4` |
| `0x1407edef0` | 480 B | SGen 工厂 —— 写 `SGen+0xF4` = 类型码 |
| `0x1408212f0` | 6864 B | 渲染循环 —— 初始化并累乘 `owner+0xF4` |

**`+0xF4` 的两个语义**：

| 对象 | 类型 | 语义 | 写入方 |
|---|---|---|---|
| **SGen** | int32 | **类型码** | `FUN_1407edef0`（`0x1407ee08d`）、`FUN_1407e8c00`（`0x1407e8c22`） |
| **外层 owner** | float | **增益累积器** | `FUN_1408212f0`（`0x140821431` 初始化 / `0x140822980`+`0x140822988` 累乘） |

**`owner+0xF4` 初始化**：`[rsi+0xF4] = [r14+0x1100]`（`r14` = cfg 容器）。
四个累积增益的源偏移：

| owner 偏移 | cfg 源偏移 |
|---|---|
| `+0xF0` | `cfg+0x10F8` |
| **`+0xF4`** | **`cfg+0x1100`** |
| `+0xF8` | `cfg+0x10FC` |
| `+0xFC` | `cfg+0x1104` |

**累乘公式**（`0x140822951`–`0x140822988`）：

$$F4_{n+1} = F4_n \cdot \left(\frac{ve - target}{0.3}\cdot s + target - \frac{ve - target}{0.3}\right)$$

条件 `ve > target`（`ve = [rsi+0x78]`，`target = xmm8`，`s = xmm10` 平滑系数）。

**虚表 `0x140089480`（类型 0）**：

| 槽 | VA |
|---|---|
| 0 | `0x1407e8720` |
| 1 | `0x1407e8c70` |
| 2 | `0x1407ec430` |
| 3 | `0x1407ec120` |
| 4 | `0x1407eb060` |
| 5 | `0x1401e9f58` |
| 6 | `0x1407e8720`（= 槽 0） |
| 7 | `0x1407e8c70`（= 槽 1） |

**常量**：`0x140016fac` = 0.3f（归一化除数）。

**断言点**：`sygeg_bottlegen_pimp_see.hh:106`（`0x6a`）、`sygeg_bottlegor.cc:397`（`0x18d`）。

### E.6.48 `cfg` 元素数组（步长 0x1240）与限幅乘积（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x14061bc20` | 14752 B | 计算五个 `clamp(乘积, 0, K)` 字段（`cfg+0x10F8`/`10FC`/`1100`/`1104`/`1108`） |
| `0x1407afa30` | 6160 B | 逐元素求和 + 一致性检查（`imul rdx, rax, 0x1240`） |
| `0x1402d40f0` | 37312 B | 四个字段统一写入同一 `ecx`（重置路径） |
| `0x140424120` | 14672 B | 常量初始化 `+0x1100 = 340.0f`、`+0x1104 = −1.0f` |
| `0x140432d40` | 13376 B | 同上 |
| `0x1405807d0` | 2240 B | `mov qword [r14+0x1100], 0x43aa0000`（8 B ⟹ `+0x1104 = 0.0f`） |
| `0x1405972b0` | 496 B | `+0x1104` 取 0.0f / 1.0f |
| `0x14058fe30` | — | 映射函数 → `v1` |
| `0x14058fb00` | — | 映射函数 → `v2` |
| `0x1405927f0` | — | 映射函数 → `v3` |
| `0x140592880` | — | 映射函数（`+0x1100` 的乘数 A） |
| `0x140592930` | — | 映射函数（`+0x10FC` 的乘数 A） |
| `0x14059ff60` | — | 映射函数（`+0x1104` 的乘数 A） |

**元素数组**：步长 `0x1240` = 4672 B；元素数 = `((end−begin)·r10) >> 11`。

**五个字段的 `clamp(乘积, 0, K)`**：

| 字段 | 乘数 A | 乘数 B | 上限 K |
|---|---|---|---|
| `+0x10F8` | `FUN_1405927f0` | `FUN_14058fe30` | 50.0 |
| **`+0x1100`** | **`FUN_140592880`** | **`FUN_14058fe30`** | **50.0** |
| `+0x10FC` | `FUN_140592930` | `FUN_14058fb00` | 100.0 |
| `+0x1104` | `FUN_14059ff60` | `FUN_14058fe30` | 10.0 |
| `+0x1108` | `FUN_14058fb00` | — | 3.0 |

**限幅常量**：`0x14001ee1c` = 50.0、`0x14001ee24` = 100.0、`0x14001ed60` = 3.0、`0x14001edac` = 10.0。

**默认值**：`+0x1100` = `0x43aa0000` = **340.0f**（超出上限 50.0 ⟹ 未初始化哨兵）；
`+0x1104` = `0xbf800000` = −1.0f / 0.0f / 1.0f。

**条件清零**：`ctx->vtable[0](ctx)->field_2F3C == 0.0f` ⟹ `+0x10F8`/`+0x10FC`/`+0x1100` 置 0。

**数组级输出**：`[ctx+0x36C]` = Σ`+0x10F8`、`[ctx+0x370]` = Σ`+0x10FC`、`[ctx+0x374]` = Σ`+0x1100`；
`[ctx+0x10C] = 1` 表示存在非默认元素。

### E.6.49 六个映射函数：lerp 与曲线抖动（第九轮补录）

| VA | 大小 | 语义 |
|---|---|---|
| `0x1405927f0` | 144 B | `lerp` @ `[base+0x1D28]`，**无边界检查** |
| `0x140592880` | 176 B | `lerp` @ `[base+0x1D58]`，带边界检查 |
| `0x140592930` | 176 B | `lerp` @ `[base+0x1D40]`，带边界检查 |
| `0x14058fe30` | 400 B | 曲线 `base+0x770` × `[base+0x768]` × (1 + jitter·amp·k) |
| `0x14058fb00` | 336 B | 曲线 `base+0x7C0` × `[base+0x1104]` × (1 + jitter·amp) |
| `0x14058c390` | — | 由 `x` 计算插值索引对 `(i0, i1)` 与权重 `t` |
| `0x14059ff60` | — | 分段线性插值查表（`r8d = 3`） |
| `0x14022bff0` | — | 越界断言 |

**`lerp` 通用形式**：`(1.0f − t) · arr[i0] + t · arr[i1]`，
`arr = [ctx->vtable[0](ctx) + BASE]`，边界检查 `(end−begin)>>2 > i0`。
三个数组基址 `0x1D28` / `0x1D40` / `0x1D58` 间隔 `0x18` = 24 B。

**曲线抖动表达式**：

$$\text{result} = \text{FUN\_14059ff60}(\text{curve}, 3, x)\cdot\text{scale}\cdot\left(1 + \frac{h}{2^{32}}\cdot\text{amp}\cdot k\right)$$

**哈希常量（MurmurHash3 变体）**：

| 常量 | 值 | 用途 |
|---|---|---|
| `0x5bd1e995` | 1540483477 | MurmurHash2 的 `m` 乘数 |
| `0xc84259c2` | 3359791554 | 中间 XOR |
| `0x3c7318cf` | 1014175951 | `FUN_14058fe30` 加数种子 |
| `0xc9df35a3` | 3386848675 | `FUN_14058fb00` 加数种子 |
| `shr 0x18` / `0xd` / `0xf` | 24 / 13 / 15 | 三轮混合移位 |
| `0x14001ec20` | 2^-32 | 有符号归一化到 `[-1.0, 1.0)` |

**字段偏移**：

| 偏移 | 类型 | 内容 |
|---|---|---|
| `base+0x768` | float | `FUN_14058fe30` 的缩放系数 |
| `base+0x770` | float[] | `FUN_14058fe30` 的曲线表 |
| `base+0x7C0` | float[] | `FUN_14058fb00` 的曲线表 |
| `base+0x1104` | float | `FUN_14058fb00` 的缩放系数（**同时是 `FUN_14061bc20` 的输出**） |
| `base+0x1488` | float | 抖动幅度 / 开关（`== 0.0f` 跳过抖动） |
| `base+0x148C` | float | 哈希第二种子 |
| `base+0x1B0` | int32 | 抖动模式（`== 2` ⟹ `k = 0.3f`，否则 `1.0f`） |
| `base+0x1D28` | iter pair | lerp 数组（无边界检查） |
| `base+0x1D40` | iter pair | lerp 数组（带边界检查） |
| `base+0x1D58` | iter pair | lerp 数组（带边界检查） |
| `ctx+0xEC` | int32 | 哈希第一种子 |
| `ctx+0x36E8` | — | `FUN_14059ff60` 的查表基址（`FUN_14061bc20` 用） |
| `ctx+0x2F3C` | float | 条件清零判据（`== 0.0f` ⟹ 清零三个字段） |

### E.6.50 `ipdata_pole_adata` 类全表（第十轮）

#### E.6.50.1 成员函数

| VA | 大小 | 签名 | 语义 |
|---|---|---|---|
| `0x1405a00d0` | 352 B | `(ts, x, y) -> float` | 二级复合插值（选表 + 取值） |
| `0x1405a0330` | 480 B | `(t, row, x, mode) -> float` | 单列插值（线性/对数权重） |
| `0x1405a0510` | 544 B | `(t, row, x, mode) -> float` | 单列幂律插值（`4D != 0`） |
| `0x1405a0770` | 560 B | `(t, x, vec*, mode)` | 整行插值（线性/对数权重） |
| `0x1405a09a0` | 768 B | `(t, x, vec*, mode)` | 整行幂律插值（`4D != 0`） |
| `0x1405a1000` | 256 B | `(t, x, x0, x1) -> float` | 归一化权重（线性 / X 对数） |
| `0x1405a1210` | 128 B | `(t, x, x0, x1, v0, v1) -> float` | 幂律插值 $v_0(v_1/v_0)^t$ |
| `0x1405a1c80` | — | — | 拷贝构造（§3.10n） |
| `0x1405a26b0` | 2224 B | `(t)` | 折线简化（阈值 1e-6） |
| `0x1405a2f60` | — | `(t)` | 折线简化（`4D` 版本） |
| `0x1405a37b0` | — | `(t)` | 收尾 |
| `0x14059ff60` | 48 B | `(t, x, mode) -> float` | 单列转发（`ncol == 1`） |
| `0x14058c390` | 304 B | `(ctx, x, i0*, i1*) -> float` | `qaram` 整数断点表查找 |

#### E.6.50.2 `ipdata_pole_adata` 结构体（0x50 B）

| 偏移 | 类型 | 内容 |
|---|---|---|
| `+0x00` | `int32*` | 索引表 begin（内容 `1..nx`） |
| `+0x08` | `int32*` | 索引表 end |
| `+0x18` | `float*` | X 断点表 begin |
| `+0x20` | `float*` | X 断点表 end |
| `+0x30` | `float*` | Y 值表 begin（`[nx][ncol]`） |
| `+0x38` | `float*` | Y 值表 end |
| `+0x48` | int32 | `ncol` 列数（`-1` = 无效） |
| `+0x4C` | byte | X 轴对数标志 |
| `+0x4D` | byte | Y 轴对数标志 |

实例步长 **0x50 = 80 B**（`lea rcx,[rdx+rdx*4]` / `shl rcx,4` / `add rbx,-0x50`）。

#### E.6.50.3 二级容器结构（`FUN_1405a00d0` 参数）

| 偏移 | 类型 | 内容 |
|---|---|---|
| `+0x00` | `float*` | X 断点表 begin（选择子表） |
| `+0x08` | `float*` | X 断点表 end |
| `+0x18` | `ipdata_pole_adata*` | 子表数组 begin（步长 0x50） |
| `+0x20` | `ipdata_pole_adata*` | 子表数组 end |

#### E.6.50.4 断言行号（源 `com\eng\ipdata_pole_adata.cc`）

| 函数 | 行号 | 条件 |
|---|---|---|
| `FUN_1405a0330` | 162 / 163 / 165 / 166 | `mode==4` / `ncol==-1` / `row>=ncol` / `nx==0 && ny!=ncol` |
| `FUN_14059ff60` | 194 | `ncol != 1` |
| `FUN_1405a00d0` | 194 | `ncol != 1`（两次） |
| `FUN_1405a1000` | 207 | `flag_4D != 0` |
| `FUN_1405a0770` | 231 / 234 | `ncol==-1` / `nx==0 && ny!=ncol` |
| `FUN_1405a1210` | 493 / 505 | `flag_4D == 0` / `x0 == x1` |
| `FUN_1405a0510` | 511 / 512 / 514 / 515 | `flag_4D==0` / `ncol==-1` / `row>=ncol` / `nx==0 && ny!=ncol` |
| `FUN_1405a09a0` | 546 / 547 / 550 | `ncol==-1` / `nx==0 && ny!=ncol` / `row>=ncol` |
| `FUN_14058c390` | 2368 | `tbl[i1] <= tbl[i0]`（源 `ptq\eng\qaram.cc`） |

#### E.6.50.5 三种插值公式

| 模式 | 权重 $t$ | 值合成 | 触发 |
|---|---|---|---|
| 线性 | $(x-x_0)/(x_1-x_0)$ | $(1-t)v_0 + t v_1$ | `4C==0 && 4D==0` |
| X 对数 | $\ln(x/x_0)/\ln(x_1/x_0)$（clamp 到 `[1e-10, 1e+10]`） | $(1-t)v_0 + t v_1$ | `4C!=0 && 4D==0` |
| Y 对数（幂律） | $(x-x_0)/(x_1-x_0)$ | $v_0 (v_1/v_0)^t$ | `4D != 0` |

#### E.6.50.6 折线简化（`FUN_1405a26b0`）

$$e_j = \left|(1-t)\cdot Y[i-1][j] + t\cdot Y[i+1][j] - Y[i][j]\right|, \quad t = \frac{x_i - x_{i-1}}{x_{i+1} - x_{i-1}}$$

$$e = \max_j e_j, \quad \text{保留当 } e > 10^{-6}$$

| 常量 | 值 | 用途 |
|---|---|---|
| `0x140016fb0` | f64 **1e-06** | 简化阈值 |
| `0x1400185d0` | `0x7fffffff ×4` | `andps` 取绝对值 |
| `0x1400286ec` | f32 **1e-10** | 对数域钳位下限 |
| `0x140028790` | f32 **1e+10** | 对数域钳位上限 |
| `0x140063f10` | f64 1e-30 | 除零守卫 |
| `0x140016fdc` | f32 1.0 | 退化权重 |

#### E.6.50.7 辅助函数

| VA | 语义 |
|---|---|
| `0x14143c0a0` | `powf`（单精度，3776 B） |
| `0x14144c310` | `pow`（双精度） |
| `0x14144aa50` | `logf` |
| `0x140225f50` | `operator new` |
| `0x141420404` | `operator delete` |
| `0x14146e050` | `memmove` |
| `0x14024a170` | `vector::push_back`（扩容） |
| `0x14024ad30` | `vector` 区间赋值 / 移动 |
| `0x1402834d0` | `vector::resize`（插值器用） |
| `0x14029cd20` | `vector::resize`（简化器用） |
| `0x1402a05d0` | `vector::assign(float)` |
| `0x14022bd40` / `0x14022bfb0` | `std::length_error` |
| `0x14022bff0` | 断言失败（`qaram`） |
| `0x14110ca30` | 断言失败 |
| `0x141430264` | 非法参数报告 |

#### E.6.50.8 调用点统计

| 函数 | 次数 | 主要调用方 |
|---|---|---|
| `FUN_14059ff60` | **252** | `FUN_14061bc20` ×76、`FUN_140590790` ×24、`FUN_140618a10` ×10 |
| `FUN_1405a0330` | 8 | `FUN_14061bc20` ×6、`FUN_1405a00d0` ×2 |
| `FUN_1405a1000` | 3 | `FUN_1405a0330`、`FUN_1405a0770`、`FUN_1405a26b0` |
| `FUN_1405a1210` | 4 | `FUN_1405a09a0` ×3、`FUN_1405a0510` ×1 |
| `FUN_1405a0510` | 0 | `jmp` 尾调用（自 `FUN_1405a0330`） |
| `FUN_14058c390` | 7 | 三个 lerp + `FUN_14058d440` / `FUN_14058f5f0` / `FUN_1405918d0` / `FUN_1405929e0` |
| `FUN_14143c0a0` | 68 | `FUN_1402fbd30` ×16 |

**第 4 个 lerp 函数**：`FUN_1405929e0`（§3.13c 只记录了三个）。

#### E.6.50.9 `qaram` 断点表字段

| 偏移 | 类型 | 内容 |
|---|---|---|
| `base+0x1C50` | `int32*` | 断点表 begin |
| `base+0x1C58` | `int32*` | 断点表 end |
| `base+0x1D28` | iter pair | lerp 数组（无边界检查） |
| `base+0x1D40` | iter pair | lerp 数组（带边界检查） |
| `base+0x1D58` | iter pair | lerp 数组（带边界检查） |
| `base+0x36E8` | — | `FUN_14061bc20` 的查表基址 |

### E.6.51 参数 → 系数管线九个映射函数（第十一轮）

#### E.6.51.1 函数表

| VA | 大小 | 结构 | 抖动 |
|---|---|---|---|
| `0x1405927f0` | 144 B | 纯 lerp @ `+0x1D28`，无边界检查 | 无 |
| `0x140592880` | 176 B | 纯 lerp @ `+0x1D58`，带边界检查 | 无 |
| `0x140592930` | 176 B | 纯 lerp @ `+0x1D40`，带边界检查 | 无 |
| `0x1405929e0` | 752 B | **长度归一化** lerp + 双查表 + clamp | 无 |
| `0x14058f5f0` | 400 B | lerp + 三查表 + clamp | 无 |
| `0x1405918d0` | 672 B | lerp + 三查表 + clamp | 加性，概率触发 |
| `0x14058fe30` | 400 B | 曲线 `+0x770` × `[+0x768]` | 乘性（种子 `0x3c7318cf`） |
| `0x14058fb00` | 336 B | 曲线 `+0x7C0` × `[+0x1104]` | 乘性（种子 `0xc9df35a3`） |
| `0x1405913f0` | 560 B | 查表 `+0x670` × `[+0x660]` | 乘性（种子 `0x90690bf2`） |
| `0x14058d440` | **2608 B** | **主控**：三查表 + clamp + 抖动数组 + 重标定 + 软削波 | 数组级 |

#### E.6.51.2 查表基址

| 函数 | 表基址 |
|---|---|
| `FUN_14058d440` | `+0x568` / `+0x25B8` / `+0x5B8` |
| `FUN_14058f5f0` | `+0x2AE8` / `+0x6C0` / `+0x2CD8` |
| `FUN_1405918d0` | `+0x2B38` / `+0x710` / `+0x2D28` |
| `FUN_1405913f0` | `+0x670` |
| `FUN_1405929e0` | `+0x2A98` / `+0x2C88` |
| `FUN_14061bc20` | `+0x36E8` |

#### E.6.51.3 辅助函数

| VA | 大小 | 语义 |
|---|---|---|
| `0x14143bbf0` | 192 B | **`floor`**（f64）；`[0x1415a4558] >= 2` ⟹ 快速路径 `0x141460c30` |
| `0x141460c30` | — | `floor` 快速路径（未反汇编） |
| `0x1404633a0` | 176 B | `vector_min`（四路展开链式 `minss`；空向量返 `0.0f`） |
| `0x1404632f0` | 176 B | `vector_max`（四路展开链式 `maxss`；空向量返 `0.0f`） |
| `0x14058a520` | 320 B | `vector_stats`：`min` + `max` + `sum`（`n < 3` 返 `0.0f`） |
| `0x140591620` | 128 B | 参数 → 索引：`floor(x + 0.5)` 查 int32 表 `[+0x25A0]`；越界返 0 |

#### E.6.51.4 字段偏移

| 偏移 | 类型 | 内容 |
|---|---|---|
| `base+0x534` | int32 | 抖动模式（`== 2` ⟹ `FUN_1405913f0` 跳过） |
| `base+0x548` | float | `FUN_14058d440` 阶段一乘数 |
| `base+0x54C` | float | `FUN_14058d440` 阶段一加数 |
| `base+0x660` | float | `FUN_1405913f0` 缩放 |
| `base+0x664` | float | `FUN_14058f5f0` 乘数 |
| `base+0x668` | float | `FUN_1405918d0` 乘数 |
| `base+0x1B0` | int32 | 抖动模式（`==2` ⟹ 0.3 衰减；`==0` ⟹ `FUN_14058d440` 启用） |
| `base+0x1488` | float | 抖动幅度 / 开关 |
| `base+0x148C` | float | 哈希第二种子 |
| `base+0x25A0` / `+0x25A8` | `int32*` | 参数 → 索引映射表 |
| `base+0x1C50` / `+0x1C58` | `int32*` | `qaram` 断点表 |
| `ctx+0xEC` | int32 | 哈希第一种子 |

#### E.6.51.5 常量

| VA | 类型 | 值 | 用途 |
|---|---|---|---|
| `0x14001ee1c` | f32 | 50.0 | `p1` 上限 |
| `0x14001ed20` | f32 | 2.0 | `p2` 上限 / 软削波 `L` |
| `0x14002cd50` | f32 | −2.0 | `p2` 下限 |
| `0x14001ed60` | f32 | 3.0 | 串扰补偿乘数 |
| `0x14001edac` | f32 | 10.0 | 钳位上限 |
| `0x14001ee34` | f32 | 400.0 | 全局 `minss` 上限 |
| `0x14001ee38` | f32 | 1000.0 | 抖动哈希索引偏移 |
| `0x140016fa0` | f32 | 0.1 | 钳位下限 |
| `0x140016ff0` | f32 | 20.0 | `FUN_1405929e0` 钳位上限 |
| `0x140016fc4` | f32 | 0.5 | 条件偏移乘数 |
| `0x140016ffc` | f32 | −1.0 | 软削波下段分母 |
| `0x14002be64` | f32 | 9.0 | 抖动阈值 |
| `0x140032048` | f64 | 0.02 | 概率触发阈值 |
| `0x140039640` | f64 | 1e-10 | 仿射重标定守卫 |
| `0x14001ecd8` | f64 | 0.5 | `floor(x+0.5)` / 归一化乘数 |
| `0x140028728` | f64 | 0.3 | 抖动衰减 |
| `0x1400185d0` | 4×u32 | `0x7fffffff×4` | `andps` 绝对值 |
| `0x1400185e0` | 4×u32 | `0x80000000×4` | `xorps` 取负 |
| `0x90690bf2` | u32 | 2424269810 | `FUN_1405913f0` 哈希种子 |

#### E.6.51.6 `0x1415a4558` 身份（解决未还原项）

**全局运行时状态字**，初值 1，语义为「**数学库加速等级**」。

| 消费者 | 条件 | 效果 |
|---|---|---|
| `FUN_14141c690`（`max_u32`） | `>= 2` | 启用第四路径（双累加器，8 元素/轮） |
| `FUN_14143bbf0`（`floor`） | `>= 2` | 启用快速路径 `0x141460c30` |

相邻 `0x1415a455c` = CPU 特性字（初值 2；bit0x20=AVX2 / bit0x04=SSE4.1）。
**写入方仍未找到。**

#### E.6.51.7 `FUN_1405a2f60`（Y 对数版折线简化，2080 B）

$$e_j = \left|Y[i-1][j]\cdot\left(\frac{Y[i+1][j]}{Y[i-1][j]}\right)^{t} - Y[i][j]\right|, \quad t = \frac{x_i - x_{i-1}}{x_{i+1} - x_{i-1}}$$

**三个零值守卫**：`x_{i-1} == x_{i+1}` / `Y[i-1][j] == 0` / `Y[i+1][j] == 0` ⟹ `pred = 0`。
阈值同 `FUN_1405a26b0`：**`0x140016fb0` = 1e-06**（f64）。
**权重内联线性版**（无 `flag_4C` 选项），与 `FUN_1405a26b0` 用 `FUN_1405a1000` 不同。

### E.6.52 `frrbmmdpno` 频域合成内核（第十二轮）

#### E.6.52.1 函数

| VA | 大小 | 语义 |
|---|---|---|
| `0x140590790` | — | 参数 → 四组 5 元组系数（24 处 `FUN_14059ff60`） |
| `0x140618a10` | — | 频域合成器：dB 映射 + 能量归一化 + winsorization + xorshift128 + 相位旋转 |
| `0x140587ea0` | — | 三元变换（`v1`/`v2`/`v3`） |
| `0x140575640` | — | `FUN_140590790` 收尾 |
| `0x140326290` | — | `vector_scale` |

#### E.6.52.2 源文件

| VA | 字符串 |
|---|---|
| `0x14006a7a8` | `ptq\eng\frrbmmdpno.cc` |
| `0x14006a668` | `ptq\eng\frrbmmdpno.hh` |
| `0x140046ec0` | `com\gmm\gmmatrxbix.h` |
| `0x140046eb0` | `out of range` |

断言行号：`gmmatrxbix.h:357`（×2）、`frrbmmdpno.hh:695`、
`frrbmmdpno.cc:1583 / 1584 / 1623 / 1646 / 1824 / 1866`。

#### E.6.52.3 `ipdata_pole_adata[5]` 四组（步长 0x50）

| 组 | 表基址（步长 0x50） | 权重 |
|---|---|---|
| 1 | `0xCB0` / `0xD00` / `0xD50` / `0xDA0` / `0xDF0` | `(v1, v1, v2, v3, v3)` |
| 2 | `0x4288` / `0x42D8` / `0x4328` / `0x4378` / `0x43C8` | 直接 |
| 3 | `0xE90` / `0xEE0` / `0xF30` / `0xF80` / `0xFD0` | `(v1, v1, v2, v3, v3)` |
| 4 | `0x4418` / `0x4468` / `0x44B8` / `0x4508` / `0x4558` | 直接 |

主查表：`0xB00` / `0xB50` / `0xBA0` / `0xBF0`（步长 0x50）。
整行插值表：`0xE40`（20 元素）、`0x1020`（20 元素）。

#### E.6.52.4 xorshift128（Marsaglia 2003，位移 11/19/8）

```c
uint32_t t = s0 ^ (s0 << 11);
s0 = s1; s1 = s2; s2 = s3;
s3 = s3 ^ (s3 >> 19) ^ t ^ (t >> 8);
```

| 组 | s0 | s1 | s2 | s3 |
|---|---|---|---|---|
| 1（相位） | `0x000004bc` | `0x66db7c45` | `0x4daf1f9a` | `0xfa4d90cb` |
| 2（频率抖动） | `0x000f14ef` | `0x7ea6ebfc` | `0x7dc078da` | `0x49e17285` |

#### E.6.52.5 数学函数

| VA | 大小 | 身份 |
|---|---|---|
| `0x14144ac20` | 1392 B | **`sin`**（f64） |
| `0x14143b1b0` | 1408 B | **`cos`**（f64） |
| `0x14143a200` | 352 B | **`expf`** |
| `0x14143ae20` | 160 B | **`sqrtf`** |
| `0x14143c0a0` | 3776 B | **`powf`** |
| `0x14143bbf0` | 192 B | **`floor`**（f64） |
| `0x14143aad0` | — | `sinf` |
| `0x14144aa50` | — | `logf` |
| `0x14144c310` | — | `pow`（f64） |

**`0x141602e30`** = sin / cos / expf **共用**的数学库硬件加速总开关。

#### E.6.52.6 常量

| VA | 类型 | 值 | 用途 |
|---|---|---|---|
| `0x140016fe8` | f64 | **π** | 相位计算 |
| `0x140016fa4` | f32 | **ln(10)/20 = 0.115129255** | dB → 线性 |
| `0x140196ff0` | f64 | **2/π** | `cos` 内部 |
| `0x140198fa8` / `0x140197018` | f64 | **π/4** | sin/cos 阈值 |
| `0x140198fb0` / `0x140197020` | f64 | **500000** | sin/cos 大值阈值 |
| `0x140196ba0` | f64 | **64·log₂e = 92.3324826168937** | `expf` 归约乘数 |
| `0x140196bb0` | f64 | **ln2/64 = 0.0108304246962491** | `expf` 归约减数 |
| `0x140016fe0` | f64 | 0.01 | — |
| `0x140016ff4` / `0x140016ff8` | f32 | 440 / 4410 | — |

#### E.6.52.7 字段

| 偏移 | 类型 | 内容 |
|---|---|---|
| `base+0xA84` / `+0xA88` / `+0xA8C` | float | `FUN_140590790` 三个乘数 |
| `base+0xA90` | float | `FUN_140590790` 加数 |
| `self+0x14C` | float | **`phase_inc` 采样周期** |
| `self+0x158` | uint8 | 标志位（`[base+0x1B0] ∈ {6,7}` ⟹ 1） |
| `base+0x3A20` | float | xorshift 循环 1 的 `X` 参数 |
| `base+0x1B0` | int32 | **模式枚举**，已知 `{0, 2, 6, 7}` |
| `self+0x18` / `+0x20` / `+0x30` / `+0x38` / `+0x78` | `float*` | 五个 `vector<float>` 数据指针 |

#### E.6.52.8 关键公式

| 阶段 | 公式 |
|---|---|
| dB 映射 | $a_i \leftarrow a_i \cdot 10^{d_i/20}$ |
| 能量归一化 | $v \leftarrow v \cdot \text{target}/\sqrt{\sum v_i^2}$ |
| Winsorization | $v_i \leftarrow \min(\mu + k\sigma,\ \mu + k(v_i - \mu))$ |
| 相位 | $\phi_i = 2\pi f_i / f_s$，输出 $(\sin\phi_i, \cos\phi_i)$ |
| 频率抖动 | $f_i \leftarrow f_i \cdot (1 + \text{amp}\cdot r_i)$，$r_i \in [-1,1)$ |

**5 元组权重分配 `(v1, v1, v2, v3, v3)`** —— 推测对应钢琴双弦/三弦结构。

**钳位**：组 1/2 ∈ `[0, 2]`；组 3/4 ∈ `[0.1, 1]`；`k = clamp(c4, −1, 1)`。

#### E.6.53 采样周期溯源与阶段 0（§3.14.9–§3.14.13）

##### E.6.53.1 `phase_inc` 溯源链

```
FUN_140618a10 开头
  ├─ 构造 std::string("harp")        0x14003271c
  ├─ FUN_140257020 -> self+0x148      = [b+0x74] (int32)
  ├─ FUN_1405901b0 -> self+0x14C      = phase_inc (float)
  └─ FUN_140612f20 -> xmm             = [base+0x2F18] (float)
```

##### E.6.53.2 `FUN_1405901b0`（144 B）= 采样周期计算

| VA | 指令 | 语义 |
|---|---|---|
| `0x1405901bc` | `call [rax+0x10]` | `ctx->vtable[2](ctx)` ⟹ `b` |
| `0x1405901c7` | `mov edx, [rax]` | `sr` = 内部采样率 (int32) |
| `0x1405901c9` | `movss xmm1, [rax+0x10]` | `x` = 目标采样率基数 |
| `0x1405901d3` | `divss xmm1, xmm0` | `ratio = x / sr` |
| `0x1405901d7` | `call 0x1405844a0` | 量化到最近标准下采样比 `k` |
| `0x1405901ec` | `cmp eax, 9` / `jae` | 断言 `k < 9` |
| `0x140590200` | `mov eax, [r8+rax*8+4]` | `num = TBL[k][1]` |
| `0x14059020a` | `mov eax, [r8+rdx*8]` | `den = TBL[k][0]` |
| `0x140590213` | `mulss xmm0, [rcx+0x10]` | `num * x` |
| `0x140590218` | `divss xmm0, xmm1` | `/ den` |
| `0x140590222` | `mov edx, 0x5cd` | 断言行号 **1485** |
| `0x140590227` | `lea rcx, [0x140063ab0]` | `ptq\eng\qaram.cc` |

**结果**：`phase_inc = TBL[k][1] · x / TBL[k][0]`

##### E.6.53.3 `FUN_1405844a0`（496 B）= 最近下采样比查找

| VA | 语义 |
|---|---|
| `0x1405844c2` | `xmm3 = 1e10f`（`0x140028790`）—— `best` 初值 |
| `0x1405844ba` | `xmm5 = 0x7fffffff ×4`（`0x1400185d0`）—— `andps` 绝对值 |
| `0x1405844a4`–`0x140584678` | 9 段展开比较，每段 9 条指令 |
| `0x140584678` | `cmp eax, 9` / `cmovb ecx, eax` —— 越界保护 |
| `0x140584681` | `mov [rdx], ecx` —— 写回输出 |

**9 段展开循环（每段）**：

```asm
movd      xmm2, [0x1415755e0 + 8k]      ; den
movd      xmm0, [0x1415755e0 + 8k + 4]  ; num
cvtdq2ps  xmm2, xmm2
cvtdq2ps  xmm0, xmm0
divss     xmm2, xmm0                    ; r = num/den
subss     xmm1, xmm2                    ; ratio - r
andps     xmm1, xmm5                    ; fabsf
comiss    xmm3, xmm1                    ; best vs d
jbe       skip
mov       eax, k                        ; idx = k
movaps    xmm3, xmm1                    ; best = d
```

##### E.6.53.4 下采样比表 `0x1415755e0`（int32[9][2]）

| k | VA(den) | VA(num) | den | num | 比值 | 44.1k 基准 |
|---|---|---|---|---|---|---|
| 0 | `0x1415755e0` | `0x1415755e4` | 1 | 1 | **1.0** | 44100 |
| 1 | `0x1415755e8` | `0x1415755ec` | 3 | 2 | **0.6667** | 29400 |
| 2 | `0x1415755f0` | `0x1415755f4` | 2 | 1 | **0.5** | 22050 |
| 3 | `0x1415755f8` | `0x1415755fc` | 3 | 1 | **0.3333** | 14700 |
| 4 | `0x141575600` | `0x141575604` | 4 | 1 | **0.25** | 11025 |
| 5 | `0x141575608` | `0x14157560c` | 5 | 1 | **0.2** | 8820 |
| 6 | `0x141575610` | `0x141575614` | 8 | 1 | **0.125** | 5512 |
| 7 | `0x141575618` | `0x14157561c` | 12 | 1 | **0.0833** | 3675 |
| 8 | `0x141575620` | `0x141575624` | 16 | 1 | **0.0625** | 2756 |
| 9 | `0x141575628` | `0x14157562c` | 1 | 0 | 0 | （填充） |

##### E.6.53.5 `FUN_140587ea0`（160 B）= 分段线性重映射

| VA | 指令 | 语义 |
|---|---|---|
| `0x140587ea6` | `ucomiss xmm1, 0` / `je 0x140587f3b` | `k == 0` ⟹ 返回 `x` |
| `0x140587eb1` | `movss xmm2, [0x140016fdc]` | 1.0f |
| `0x140587eb9` | `movss xmm0, [0x140016ffc]` | −1.0f |
| `0x140587ec4`–`0x140587ec8` | `maxss` / `minss` | `kc = clamp(k, −1, 1)` |
| `0x140587ed2`–`0x140587ed6` | `addss` / `mulss` | `(kc+1)·x` |
| `0x140587eda` | `movss xmm5, [0x14001ed20]` | 2.0f |
| `0x140587ee5`–`0x140587ef4` | `maxss` / `minss` | `v = clamp((kc+1)x, 0, 2)` |
| `0x140587ee9` | `movss xmm1, [0x140016fc4]` | 0.5f |
| `0x140587ef8` | `ja 0x140587f38` | `0.5 > kc` ⟹ 返回 `v` |
| `0x140587efd` | `jbe 0x140587f21` | `0 ≤ kc` ⟹ 过渡分支 |
| `0x140587eff`–`0x140587f20` | `subss −1.0f` / `addss` / `mulss` / `addss 0` | `2(kc+1)·v` |
| `0x140587f21`–`0x140587f35` | `subss 0.5f` / `subss x−v` / `addss` / `mulss` / `addss v` | `2(kc−0.5)(x−v) + v` |

**公式**：$k_c=\operatorname{clamp}(k,-1,1)$，$v=\operatorname{clamp}((k_c+1)x,0,2)$

| 条件 | 结果 |
|---|---|
| $k = 0$ | $x$ |
| $k_c < 0$ | $2(k_c+1)\cdot v$ |
| $0 \le k_c < \tfrac12$ | $2(k_c-\tfrac12)(x-v) + v$ |
| $k_c \ge \tfrac12$ | $v$ |

##### E.6.53.6 `FUN_140326290`（80 B）= `vector_scale`

| VA | 语义 |
|---|---|
| `0x140326290` | `r8 = v->begin` |
| `0x140326295`–`0x14032629c` | `n = (end − begin) >> 2` |
| `0x1403262b3`–`0x1403262b9` | `b[i] *= s`（标量 `mulss`，未 SIMD） |

##### E.6.53.7 取值函数

| 函数 | 大小 | 虚表槽 | 返回 |
|---|---|---|---|
| `FUN_140257020` | 32 B | `[rax+0x10]`（slot 2） | `*(int32_t*)(b + 0x74)` |
| `FUN_140612f20` | 32 B | `[rax]`（slot 0） | `*(float*)(b + 0x2F18)` |
| `FUN_1405901b0` | 144 B | `[rax+0x10]`（slot 2） | `phase_inc` |
| `FUN_1405844a0` | 496 B | — | 最近下采样比索引 |

##### E.6.53.8 `FUN_140618a10` 阶段 0 五步

| 步骤 | 调用 | 关键 VA |
|---|---|---|
| 0a 查表 + 双向量乘 | `FUN_14059ff60` / `0x140258dd0` / `0x140282810` / `0x1402c03e0` | `0x14061948a` |
| 0b 整行插值 | `FUN_14060ca30` / `FUN_1405a0770` / `0x14024e9a0` | — |
| 0c 倒数归一化 | `FUN_14059ff60` + `divss` | — |
| 0d 上限钳位 | `minss xmm8` | — |
| 0e 排序 | `FUN_14059dff0(&a, &b, &t, 1)` | `0x1406199xx` |

**`flag = 2`（`0x140282810`）与 `idx = −1`（`0x1402c03e0`）** —— 每谐波两个初始化标志。

##### E.6.53.9 `0x1240` 结构体字段（`frrbmmdpno` 元素，4672 B）

| 偏移 | 类型 | 内容 | 证据 VA |
|---|---|---|---|
| `+0x0C` | int32 | 模式/计数 → `[self+0xA8][i]` | `0x14061975x` |
| `+0x14` | float | 查表参数（阶段 A 的 `xmm6`） | — |
| `+0x108` | int32 | 子模式（`1` / `2` / 其他） | `0x14061a162` |
| `+0x14C` | float | `phase_inc` | `0x140618ace` |
| `+0x6F0` / `+0x6F8` | `float*` | 向量 begin / end | — |
| `+0x718` | — | 向量（`+0x00` 数据 / `+0x18` size / `+0x20` 步长） | — |
| `+0x730` / `+0x738` | int64 | 元素计数（两组） | — |

**步长确认**：`0x140619755  imul rsi, r12, 0x1240`

##### E.6.53.10 索引交换（排序）`0x14061a0a3`

```asm
mov   r9d, [rcx + r8*4]        ; 取元素
cmp   [r10 + r9*4], ebx        ; 标记 == 当前索引 ?
jne   skip
mov   rax, [r14 + 0x108]
skip:
mov   eax, [rcx + rdx*4 - 4]
mov   [rcx + r8*4], eax        ; 交换
mov   [rcx + rdx*4 - 4], r9d
```

##### E.6.53.11 `floor` 定向量大小 `0x14061a162`

```asm
call  0x14059ff60        ; 查表
cvtss2sd xmm0, xmm0
call  0x14143bbf0        ; floor
mov   eax, 2
cmp   [rsp + 0x34], eax   ; 子模式 == 2 ?
imul  edx, eax            ; edx = 4
```

##### E.6.53.12 新增常量与字符串

| VA | 类型 | 值 |
|---|---|---|
| `0x1415755e0` | `int32[9][2]` | 下采样比表 |
| `0x14003271c` | char[] | `harp` —— 钢琴类型标识 |
| `0x140028790` | f32 | 1e+10 —— `best` 初值（与对数钳位上限同址） |
| `0x1400185d0` | f32[4] | `0x7fffffff ×4`（`andps` 绝对值） |
| `0x140016ffc` | f32 | −1.0 |
| `0x140016fdc` | f32 | 1.0 |
| `0x140016fc4` | f32 | 0.5 |
| `0x14001ed20` | f32 | 2.0 |
| `0x140063ab0` | char[] | `ptq\eng\qaram.cc`（断言 1485 行） |
| `0x14110ca30` | func | 断言处理函数 |
| `0x140229390` | func | `std::string` 构造 |
| `0x14022bf10` | func | 字符串使用（消费） |
| `0x140258dd0` | func | `vector<float>::push_back` |
| `0x140282810` | func | `vector<uint8>::push_back` |
| `0x1402c03e0` | func | `vector<int32>::push_back` |
| `0x14024e9a0` | func | `vector<float>::at` |
| `0x14060ca30` | func | 阶段 0b 表查询（未还原） |
| `0x1405439d0` | func | 子模式 3 查表（未还原） |
| `0x1405f9dc0` | func | 两数组更新（未还原） |
| `0x14059dff0` | func | 排序/合并（未还原） |

#### E.6.54 常量溯源、参数提取表与 Obf 混淆家族（§3.14.14）

##### E.6.54.1 `xmm8` / `xmm11` / `xmm9` 溯源

| 寄存器 | VA | 值 | 用途 |
|---|---|---|---|
| `xmm8` | `0x140618d40` | `0.25f × phase_inc`（`0x14002870c`） | 阶段 0d 钳位上限 |
| `xmm8` | `0x14061a859` | `2^-32f`（`0x14001ec20`） | 阶段 E 的 uint32→float |
| `xmm11` | `0x140618d21` / `0x14061927d` | `0.5f`（`0x140016fc4`） | 阶段 0 主体 / 阶段 E 的 `u - 0.5` |
| `xmm11` | `0x140618d92` | `1e-10`（f64，`0x140039640`） | 阶段 0 循环内临时 |
| `xmm9` | `0x140618d89` + `0x14061a867` | `10.0f`（`0x14001edac`）→ `20.0f` | 阶段 E 的 `20π` 系数 |
| `xmm7` | `0x14061a851` | `π`（f64，`0x140016fe8`） | 阶段 E |
| `xmm1` | `0x14061a86f`–`0x14061a874` | `(double)20.0 × π = 20π` | 阶段 E |

##### E.6.54.2 阶段 E 完整公式（`0x14061a880`–`0x14061a8cb`）

```c
uint32_t s0=0x000004bc, s1=0x66db7c45, s2=0x4daf1f9a, s3=0xfa4d90cb;
for (float *p = vec.begin; p != vec.end; ++p) {
    uint32_t t = s0 ^ (s0 << 11);
    s0 = s1; s1 = s2; s2 = s3;
    s3 = s3 ^ (s3 >> 19) ^ t ^ (t >> 8);
    *p = (float)((double)((float)s3 * 2^-32f - 0.5f) * 20.0 * M_PI);
}
```

**`20π = 10 × 2π`** ⟹ `[-10π, 10π)` 模 `2π` 后在 `[-π, π)` 均匀 —— 
用整数倍 2π 的线性拉伸替代 `fmod`。

##### E.6.54.3 `self` 成员完整表（`frrbmmdpno` 实例）

| 偏移 | 类型 | 内容 | 证据 VA |
|---|---|---|---|
| `+0x00` | `vector<float>` | 主数据 | `0x140618c57` |
| `+0x18` | `vector<float>` | 主数据 | `0x140618c9e` |
| `+0x30` | `vector<float>` | **阶段 E xorshift 目标** | `0x14061a829` |
| `+0x48` | `vector<float>` | 长度校验源 `r15` | `0x140618c6a` / `0x14061925f` |
| `+0x60` | `vector<float>` | 长度校验源 `rsi` | `0x140618c83` / `0x140619286` |
| `+0x90` | `vector<float>` | 长度校验源 `r12` | `0x140618cca` / `0x140619258` |
| `+0xA8` | 数组 | `[i] = cfg->f0C` | `0x14061975x` |
| `+0xD8` | `vector<24B>` | `std::string` 元素 | `0x14061a8cd` |
| `+0x108` | — | 索引交换计数源 | `0x14061a0a3` |
| `+0x148` | int32 | `[S+0x74]` | `0x140618abf` |
| `+0x14C` | float | `phase_inc` | `0x140618ace` |
| `+0x154` | float | `[A+0x1B8] / phase_inc` | `0x140618c4c` |
| `+0x158` | uint8 | 标志位 | — |

**向量长度**：`size = n_harm × 2 × n_cfg`（`0x140618c2e lea ecx,[rax+rax]` / `0x140618c31 imul rdi,rcx`）

##### E.6.54.4 参数提取表（`FUN_140618b43`–`0x140618c0a`）

| 函数 | 大小 | 槽 | 返回 | 偏移 | 类型 | 存放 |
|---|---|---|---|---|---|---|
| `FUN_140613080` | 32 | 0 | `*(f32*)(A+…)` | `+0x2F44` | f32 | `[rbp-0x70]` |
| `FUN_140612fc0` | 32 | 0 | `A + …` | `+0x2F48` | 对象 | `[rsp+0x68]` |
| `FUN_140612fe0` | 32 | 0 | `A + …` | `+0x2F98` | 对象 | `[rsp+0x50]` |
| `FUN_140612f40` | 32 | 0 | `*(f32*)(A+…)` | `+0x3090` | f32 | `xmm7`/`[rsp+0x70]` |
| `FUN_140612f80` | 32 | 0 | `*(f32*)(A+…)` | `+0x3094` | f32 | `xmm13` |
| `FUN_140612f00` | 32 | 0 | `*(f32*)(A+…)` | `+0x3098` | f32 | `xmm14` |
| `FUN_140613000` | 32 | 0 | `A + …` | `+0x30A0` | 对象 | `r13`/`[rbp-0x58]` |
| `FUN_140613020` | 32 | 0 | `*(f32*)(A+…)` | `+0x30F0` | f32 | `[rbp-0x20]` |
| `FUN_140612ec0` | 32 | 0 | `A + …` | `+0x35A8` | 对象 | `[rbp-8]` |
| `FUN_140612ea0` | 32 | 0 | `A + …` | `+0x35F8` | 对象 | `[rbp+0x40]` |
| `FUN_140612e80` | 32 | 0 | `A + …` | `+0x3648` | 对象 | `[rbp]` |
| `FUN_1406130a0` | 48 | 0 | `*(f32*)(A+…)` 条件 | `+0x2FE8` | f32 | `[rbp-0x60]` = **阶段 E `amp`** |
| `FUN_1406130d0` | 32 | 1 | `B + …` | `+0x810` | 对象 | `[rbp+0xD0]` |
| `FUN_140612ee0` | 32 | 1 | `B + …` | `+0x860` | 对象 | `[rbp+0x80]` |
| `FUN_140612e60` | 32 | 0 | `*(f32*)(A+…)` | `+0x1B8` | f32 | `self+0x154` |
| `FUN_140612f20` | 32 | 0 | `*(f32*)(A+…)` | `+0x2F18` | f32 | — |
| `FUN_140257020` | 32 | 2 | `*(i32*)(S+…)` | `+0x74` | i32 | `self+0x148` |

**槽位**：`slot 0 = [rax]`（主参数对象 A）；`slot 1 = [rax+8]`（对象 B）；`slot 2 = [rax+0x10]`（采样对象 S）

**`FUN_1406130a0`（48 B）门控**：

```asm
cmp   byte ptr [rcx + 0x10c], 0
je    ret_zero                    ; -> xorps xmm0,xmm0
mov   rax, [rcx]
call  [rax]
movss xmm0, [rax + 0x2fe8]
```

##### E.6.54.5 `0x1240` 元素访问器与计数

| 函数 | 大小 | 语义 |
|---|---|---|
| `FUN_140610620` | 96 | `elem_at(vec, i)` = `begin + i*0x1240`，越界断言 `frrbmmdpno.hh:695` |
| `FUN_140301190` | 48 | `*out = (end - begin) / 0x1240` |

**除法魔数**：`0x70381c0e070381c1` + `sar rdx, 0xb`（`2^75/4672 ≈ 8.0862e18`）

**断言 VA**：`0x140610665 lea rcx,[0x14006a668]` = `ptq\eng\frrbmmdpno.hh`；`edx = 0x2b7` = 695

##### E.6.54.6 `FUN_1402b4180`（16 B）= 恒假 → 死代码

```asm
FUN_1402b4180:  xor al, al / ret
```

`0x140618dd1 call` / `test al,al` / `je 0x140618dee` ⟹ 总是跳转；
`0x140618dda`–`0x140618de8`（空向量检查 `cfg+0x6F0 == cfg+0x6F8`）是**死代码**。

##### E.6.54.7 阶段 0 主循环（`0x140618da0`–`0x14061926d`）

| VA | 指令 | 语义 |
|---|---|---|
| `0x140618da6` | `call 0x140610620` | `cfg = elem_at(vec, i)` |
| `0x140618dae` | `mov edi, [rax+0x108]` | `h108`（uint32 零扩展） |
| `0x140618dbb` | `cmp rdi, rdx` / `je` | `h108 == key` ⟹ 跳过 |
| `0x140618dc4` | `cmp [r13+0x730], rdx` / `je` | `f730 == key` ⟹ 跳过 |
| `0x140618dd1` | `call 0x1402b4180` | 恒假 ⟹ 死代码 |
| `0x140618dee` | `cmp rdi, [r13+0x738]` / `jne 0x14061b000` | `h108 != f738` ⟹ 外层分支 |
| `0x140618dfb` | `lea r15, [r13+0x740]` | `r15 = cfg + 0x740` |
| `0x140619263` | `inc ebx` / `cmp ebx,[rsp+0x78]` / `jb` | 循环尾 |

**字段宽度更正**：`+0x108` = **uint32 句柄**；`+0x730` = **uint64**；`+0x738` = **uint64**。
**新增字段**：`+0x740`。

##### E.6.54.8 新字符串

| VA | 字符串 |
|---|---|
| `0x14003271c` | `harp` —— 钢琴类型标识 |
| `0x14006a870` | `nb_notes` |
| `0x14006a880` | `fh0_base` |
| `0x14006a668` | `ptq\eng\frrbmmdpno.hh` |
| `0x14006a7a8` | `ptq\eng\frrbmmdpno.cc` |
| `0x140063ab0` | `ptq\eng\qaram.cc` |

##### E.6.54.9 线程安全单例 `FUN_140317050`（256 B）

| VA | 角色 |
|---|---|
| `0x1415dbe70` | 单例指针（`.data`） |
| `0x1415dbed8` | 初始化守卫（`.data`） |
| `0x1415dbe78` / `0x1415dbea8` | 两个静态子对象 |
| `0x141601d00` | TLS 索引（`.data`） |
| `0x141420634` | `_Init_thread_header` |
| `0x1414207e8` | `_Init_thread_footer` |
| `0x141420854` | `_Init_thread_epoch` |
| `0x1414203c8` | `operator new` |
| `0x141420404` | `operator delete(void*, size_t)` |
| `0x140307230` | 静态子对象初始化 |
| `0x141127d50` | 16 B 对象构造 |
| `0x141128020` | 16 B 对象析构 |
| `gs:[0x58]` | `ThreadLocalStoragePointer` |
| TLS 偏移 `+0xA0` | 代数计数器 |

##### E.6.54.10 `FUN_140607560`（112 B）= 混淆常量函数

**忽略全部参数**，恒返回 `FUN_14025db30`。

| VA | 磁盘值 | 段 | 含义 |
|---|---|---|---|
| `0x1406234fc` | `0x0005c970`（379,248） | `.text`（`EXEC|READ`） | 偏移量 |
| `0x140623508` | `0x140316e14` | `.text`（`EXEC|READ`） | `FUN_140316c40 + 0x1D4` |

**化简**：

$$rax = (\&\text{slot}\ \&\ 0xF) + 0x140316e14 - 4 - 2(0x5c970) - (\&\text{slot}\ \&\ 0xF) = 0x14025db30$$

**手法**：加一个运行时栈地址的低 4 位再减去同一个值，使常量传播失效。
**这是 `mdrt::Obf*` 混淆家族的确认成员。**

##### E.6.54.11 `FUN_14025db30`（112 B）= `std::map::operator[]`

| VA | 语义 |
|---|---|
| `0x14025db4e` | `rcx = m->root` |
| `0x14025db56` | `call 0x141128150` —— AddRef |
| `0x14025db6d` | `call 0x140461a90(m, key, &tmp, 8)` —— 查找/插入 |
| `0x14025db72` | `rbx = [rsp+0x40]` —— 结果 |
| `0x14025db7f` | `call 0x1411284c0` —— Release |

##### E.6.54.12 阶段 0 缓存键 `0x265d484fa2c2176a`

```asm
0x140618d4d  call  0x140317050
0x140618d52  mov   r8, rax
0x140618d5c  call  0x140607560        ; -> FUN_14025db30
0x140618d61  movabs rdx, 0x265d484fa2c2176a
0x140618d6b  mov   rcx, r8
0x140618d6e  call  rax                ; map[0x265d484fa2c2176a]
0x140618d70  mov   [rbp - 0x10], rax
```

##### E.6.54.13 除以 24 的魔数（`self+0xD8`）

`0x2aaaaaaaaaaaaaab` + `sar rcx, 2` = 除以 24。
`0x14061a922 call 0x140229b00` / `0x14061a92a add rdi, 0x18` ⟹ 步长 24 B。

##### E.6.54.14 新增常量

| VA | 类型 | 值 |
|---|---|---|
| `0x14002870c` | f32 | **0.25** —— `xmm8 = 0.25·phase_inc` |
| `0x14001edac` | f32 | 10.0 —— `xmm9` 初值 |
| `0x140039640` | f64 | 1e-10 —— `xmm11` 临时 |
| `0x140016fe8` | f64 | π —— 阶段 E |
| `0x14001ec20` | f32 | 2^-32 —— 阶段 E |
| `0x1406234fc` | i32 | `0x5c970` —— Obf 偏移（`.text`） |
| `0x140623508` | ptr | `0x140316e14` —— Obf 基址（`.text`） |
| `0x265d484fa2c2176a` | u64 | 缓存键魔数 |
| `0x70381c0e070381c1` | u64 | ÷ 4672 魔数 |
| `0x2aaaaaaaaaaaaaab` | u64 | ÷ 24 魔数 |

#### E.6.55 `mdrt::Obf*` 间接调用混淆框架（§3.15）

##### E.6.55.1 常量表 `0x140623410`（9 项 × 32 B）

| 偏移 | 大小 | 字段 |
|---|---|---|
| `+0x00` | 8 | `A` 类型标签魔数 |
| `+0x08` | 4 | `B` 次级标签 |
| `+0x0C` | 4 | **`D` 偏移量** |
| `+0x10` | 8 | 零填充 |
| `+0x18` | 8 | **`C` 基址指针** |

| # | VA | `A` | `B` | `D` | `C` |
|---|---|---|---|---|---|
| 0 | `0x140623410` | `0x0825e983b40ab728` | `0xdb03ab06` | `0x000801d0` | `0x140a11db0` |
| 1 | `0x140623430` | `0xd52fd6ffe1e7e749` | `0xb6bba559` | `0x00055d40` | `0x140058120` |
| 2 | `0x140623450` | `0x64aecdae8f406b26` | `0x31b8c9e8` | `0x00023f00` | `0x1402e2c20` |
| 3 | `0x140623470` | `0x4085388653d7f9c1` | `0x9e97ad88` | `0x00000f90` | `0x140614d80` |
| 4 | `0x140623490` | `0x58e57b07040e66f7` | `0x66ad6a84` | `0x000150a0` | `0x1415cf680` |
| 5 | `0x1406234b0` | `0x4e2039ad5e530c51` | `0x43e8586f` | `0x00038e40` | `0x140685b30` |
| 6 | `0x1406234d0` | `0x190ca2b36d36da10` | `0x39bf9cd4` | `0x0005e220` | `0x1402a8900` |
| 7 | `0x1406234f0` | `0x1ac7b6c3a32c70be` | `0xf501428a` | `0x0005c970` | `0x140316e14` |
| 8 | `0x140623510` | `0x9a02511f046a9c32` | `0xadd6cec7` | `0x00052470` | `0x140262280` |

段归属：`.text`（`EXEC|READ`）⟹ **编译期常量，无运行时解密**。

##### E.6.55.2 九个配方函数

| 项 | 函数 | 大小 | 公式 | 目标 | 目标身份 |
|---|---|---|---|---|---|
| 0 | `FUN_140607b20` | 112 | `C − 8D` | `0x140610f30` | `FUN_140610b20+0x410` |
| 1 | `FUN_14060c3c0` | 784 | `C + 8D` | `0x140306b20` | **`FUN_140306b20`** ✓ |
| 2 | `FUN_14060b930` | 2704 | `C + 2D` | `0x14032aa20` | — |
| 3 | `FUN_140610f40` | 1120 | 复合 | — | — |
| 4 | `FUN_140607bb0` | 1584 | 复合 | — | — |
| 5 | `FUN_14060d870` | 2672 | `C − 2D` | `0x140613eb0` | **`FUN_140613eb0`** ✓ |
| 6 | `FUN_14060af90` | 2464 | 复合 | — | — |
| 7 | `FUN_140607560` | 112 | `C − 2D − 4` | `0x14025db30` | **`FUN_14025db30`** ✓ |
| 8 | `FUN_14061bc20` | 14752 | 复合 | — | — |

**关键指令 VA**：

| 项 | 读 D | 读 C | 系数 | 符号 | 抵消 | 调用 |
|---|---|---|---|---|---|---|
| 0 | `0x140607b24` | `0x140607b2a` | `0x140607b5a lea eax,[rcx*8]` | `0x140607b69 sub` | `0x140607b7d` | — |
| 1 | `0x14060c3de` | `0x14060c3e7` | `0x14060c40e lea ecx,[rcx*8]` | `0x14060c444 add` | `0x14060c46f` | `0x14060c47a call r8` |
| 2 | — | — | `0x14060ba1c lea rax,[r8+rcx*2]` | — | `0x14060ba32` | `0x14060ba47 call r8` |
| 5 | — | — | `0x14060d94a lea eax,[rcx+rcx]` | `0x14060d955 sub` | `0x14060d96a` | `0x14060d9ed call rsi` |
| 7 | `0x140607564` | `0x140607571` | `0x1406075a1 lea eax,[rcx+rcx]` | `0x1406075ac sub`（`rdx=-4`） | `0x1406075c3` | — |

##### E.6.55.3 噪声项

`(&slot) & 0xF ∈ {0, 4, 8, 12}`，先加后减，净效果为零。
指令对：`and eax, 0xf` … `and ecx, 0xf` / `sub rXX, rcx`。

##### E.6.55.4 `map[魔数键]` 统一调用模式

| 魔数 | 使用点 | flags | 目标 |
|---|---|---|---|
| `0x265d484fa2c2176a` | `FUN_140618a10` @ `0x140618d61` | 8 | `FUN_14025db30` |
| `0x1f342f2672dd7003` | `FUN_14060c3c0` @ `0x14060c452` | 8 | `FUN_140306b20` |
| `0x370659142b590631` | `FUN_14060c6d0` @ `0x14060c716` | 4 | `FUN_140461a90` 直接 |
| `0xbfbcfbaec56da48b` | `FUN_14061e8fd` @ `0x14061e8f0` | — | `FUN_1405fbef0` |

**核心调用链**：`FUN_140317050()`（线程局部单例）→ `FUN_140461a90(m, key, &out, flags)`（map 查找）。
**引用计数**：`0x141128150` = AddRef，`0x1411284c0` = Release。

##### E.6.55.5 `FUN_140623400` = `'not writable!'` 跳板

```asm
0x140623400  mov  rcx, rdx
0x140623403  lea  rdx, [0x14006a5c8]     ; "not writable!"
0x14062340a  jmp  0x14022ee00
```

| VA | 内容 |
|---|---|
| `0x14006a5c8` | 字符串 `not writable!` |
| `0x14022ee00` | 容器/字典遍历（引用全部 9 个 `C` ⟹ 9 路分派器） |
| `0x14146eb30` | `FUN_14022ee00` 内部调用（长度查询） |

##### E.6.55.6 `shared_ptr` 操作

| 函数 | 大小 | 语义 |
|---|---|---|
| `FUN_140623560` | 64 | move / swap（`src->ptr=nullptr`，旧值 Release） |
| `FUN_1406235a0` | 48 | reset（旧值 Release，`ptr=nullptr`） |

Release 调用形态：`mov rax,[rcx]` / `mov edx,1` / `call [rax]`（虚表槽 0，`edx=1`）。

##### E.6.55.7 `mdrt::Obf` 魔数写入器（17 个，32 B 步长）

| # | VA | 魔数 |
|---|---|---|
| 0 | `0x1406235d0` | `0xa1aaa8b82940f79d` |
| 1 | `0x1406235f0` | `0x9b76b664bdbce941` |
| 2 | `0x140623610` | `0x996dab7fd06ef45a` |
| 3 | `0x140623630` | `0x8f38862a07d2d90f` |
| 4 | `0x140623650` | `0x8ad883ca0232dcef` |
| 5 | `0x140623670` | `0x1129183b99c3471e` |
| 6 | `0x140623690` | `0x12011b139aeb4436` |
| 7 | `0x1406236b0` | `0x18851197906f4eb2` |
| 8 | `0x1406236d0` | `0x195b41f03eacf6b4` |
| 9 | `0x1406236f0` | `0x216e0c7c07a45359` |
| 10 | `0x140623710` | `0x3559024b73495d6e` |
| 11 | `0x140623730` | `0x48dc49ce2d4216eb` |
| 12 | `0x140623750` | `0x4da87fba04ab209f` |
| 13 | `0x140623770` | `0x500c08f9a726eb10` |
| 14 | `0x140623790` | `0x5c575545d4bd0a60` |
| 15 | `0x1406237b0` | `0x66196f0beef3302e` |
| 16 | `0x1406237d0` | `0x07e10ef38f0b51d6` |

**指令形态**（每项 17 B + 15 B int3 填充）：
```asm
movabs rax, <imm64>
mov    [rcx], rax
mov    rax, rcx
ret
```

##### E.6.55.8 `FUN_14061bc20`（14752 B）= `frrbmmdpno.cc` 主初始化

**断言行号**：

| 文件 | 行号 | VA |
|---|---|---|
| `frrbmmdpno.cc` | 2127 (`0x84f`) | `0x14061f3b1` |
| `frrbmmdpno.cc` | 2289 (`0x8f1`) | `0x14061f3c3` |
| `frrbmmdpno.cc` | 1918 (`0x77e`) | `0x14061f52b` |
| `frrbmmdpno.cc` | 2393 (`0x959`) | `0x14061f53d` |
| `frrbmmdpno.cc` | 2366 (`0x93e`) | `0x14061f54f` |
| `frrbmmdpno.cc` | 2365 (`0x93d`) | `0x14061f561` |
| `frrbmmdpno.cc` | 2227 (`0x8b3`) | `0x14061f573` |
| `frrbmmdpno.cc` | 2226 (`0x8b2`) | `0x14061f585` |
| `frrbmmdpno.cc` | 2156 (`0x86c`) | `0x14061f597` |
| `frrbmmdpno.cc` | 2136 (`0x858`) | `0x14061f5a9` |
| `ptq\eng\maram.hh` | 2280 (`0x8e8`) | `0x14061f4b0` |
| `com\bas\math_utils.hh` | 514 (`0x202`) | `0x14061f3fb` |
| `com\bas\math_utils.hh` | 505 (`0x1f9`) | `0x14061f40d` |
| `com\bas\math_utils.hh` | 529 (`0x211`) | `0x14061f41f` |
| `com\gmm\gmmatrxbix.h` | 361 (`0x169`) | `0x14061f3e9` / `0x14061f43f` / `0x14061f45f` |

**内部调用**：`FUN_1402b4180`（恒假）、`FUN_140591620`（`floor(x+0.5)`）、
`FUN_14058d440`（§3.13f 主控）、`FUN_1406067b0`、`FUN_14059ff60`、`FUN_140593830`、
`FUN_14059e430`、`FUN_1405a25b0`、`FUN_1405a37b0`、`FUN_140317050`、`FUN_1405fbef0`。

##### E.6.55.9 `FUN_14060c3c0` 揭示的三个新 `0x1240` 字段

| 偏移 | 类型 | 用途 | 证据 VA |
|---|---|---|---|
| `+0x58` | float | 输入量（被除） | `0x14060c568` |
| `+0x5C` | float | 累积量（原地乘 `f80`） | `0x14060c632` / `0x14060c63b` |
| `+0x80` | float | 中间结果（由 `f58` 算出） | `0x14060c5f5` / `0x14060c625` |

**断言**：`frrbmmdpno.hh:717`（`0x2cd`）@ `0x14060c6b1`

##### E.6.55.10 `FUN_14060c3c0` 主体循环

```c
for (int i = 0; i < n; ++i) {              // n = (end - begin) / 0x1240
    Elem *e = begin + i * 0x1240;          // 0x14060c561 imul rsi, rax, 0x1240
    float  v = e->f58 / xmm9;              // 0x14060c568 / 0x14060c56f
    double d = <pow 链>;                   // 0x14144a090 / 0x14144a1a0
    e->f80 = (float)d;                     // 0x14060c5f5
    e->f5C *= e->f80;                      // 0x14060c632 / 0x14060c63b
}
```

**常量**：`0x140016fdc`=1.0f、`0x140016ff4`=2.0f?、`0x14001edc4`=?、
`0x14006aae8`=?、`0x140016fc4`=0.5f、`0x14001ed48`=?、`0x14001ed70`=?。

##### E.6.55.11 新增字符串与常量

| VA | 内容 |
|---|---|
| `0x14006a5c8` | `not writable!` |
| `0x14006a668` | `ptq\eng\frrbmmdpno.hh` |
| `0x14006a7a8` | `ptq\eng\frrbmmdpno.cc` |
| `0x140016dc8` | `ptq\eng\maram.hh` |
| `0x140025028` | `com\bas\math_utils.hh` |
| `0x140046ec0` | `com\gmm\gmmatrxbix.h` |
| `0x140046eb0` | `out of range` |
| `0x140015860` | （断言上下文常量） |
| `0x140039618` | `default`（`FUN_14061bc20` 内 `std::string`） |

#### E.6.56 排序、矩阵访问与位图哈希编码器（§3.16）

##### E.6.56.1 `FUN_14059dff0`（80 B）= iota + 尾调用排序

| VA | 指令 | 语义 |
|---|---|---|
| `0x14059dff3` | `test r9b, r9b` / `je` | `init` 开关 |
| `0x14059dff8` | `mov r9, [rdx]` | `B->begin` |
| `0x14059dffd` | `sub r9, [rcx]` | `B->begin - A->begin` |
| `0x14059e000` | `sar r9, 2` | 元素数 `n` |
| `0x14059e010`–`0x14059e024` | 循环 | `idx[i] = i`（iota） |
| `0x14059e03a` | `jmp 0x14059d930` | 尾调用 `std::sort` |

**`vecA` 与 `vecB` 是同一连续缓冲区的两个视图**（`n = (B->begin - A->begin)/4`）。

##### E.6.56.2 `std::sort` 的两份实例化

| | `FUN_14059d930` | `FUN_1405f9dc0` |
|---|---|---|
| 大小 | 864 B | 816 B |
| 分区函数 | `FUN_14059d640` | `FUN_1405f7ad0` |
| 插入排序辅助 | — | `FUN_1405f8780` |
| 调用点 | 阶段 0e | 索引交换 `0x14061a0ed` / `0x14061a127` |

**关键 VA**：

| 阶段 | `FUN_14059d930` | `FUN_1405f9dc0` | 阈值 |
|---|---|---|---|
| 入口判断 | `0x14059d964` | `0x1405f9df2` | `bytes <= 0x80` ⟹ 插入排序 |
| 深度检查 | `0x14059d970` | `0x1405f9e00` | `depth <= 0` ⟹ 堆排序 |
| 分区调用 | `0x14059d987` | `0x1405f9e17` | — |
| 深度递减 | `0x14059d99c`–`0x14059d9aa` | `0x1405f9e2c`–`0x1405f9e3a` | `depth = (d>>2)+(d>>1)` |
| 堆排序 | `0x14059da56` | `0x1405f9f03` | sift-down |
| 插入排序 | `0x14059d9f6` | `0x1405f9e86` | — |

**比较器**：`comiss xmm0, [rcx + rax*4]` —— 按 `keys[idx]` 升序排 `int32_t` 索引。

##### E.6.56.3 `FUN_1405f7ad0`（752 B）= 三数取中分区

| VA | 语义 |
|---|---|
| `0x1405f7af3` | `n = (hint - first) >> 3` |
| `0x1405f7b11` | `cmp rax, 0x28` —— **> 40 元素 ⟹ 三数取中** |
| `0x1405f7b1b`–`0x1405f7b2c` | `step = (n+1) >> 3` |
| `0x1405f7b47` / `0x1405f7b5c` / `0x1405f7b74` / `0x1405f7b85` | 4 次 `FUN_1405f7460`（三元素排序） |
| `0x1405f7bc0`–`0x1405f7bf9` | 相等元素扫描（`comiss` / `ja`） |

##### E.6.56.4 访问器

| 函数 | 大小 | 语义 |
|---|---|---|
| `FUN_14060ca30` | 48 | `return begin + off`（字节偏移），越界断言 `0x14022bff0` |
| `FUN_1405439d0` | 80 | `mat->data + (rows*j + i)*4`（**列主序**），越界抛 `out of range` |

**`gmmatrxbix` 矩阵布局**：

| 偏移 | 类型 | 字段 |
|---|---|---|
| `+0x00` | `float*` | `data` |
| `+0x18` | int64 | `cols`（`j` 上界） |
| `+0x20` | int64 | `rows`（`i` 上界） |

**断言**：`com\gmm\gmmatrxbix.h:357`（`0x165`）@ `0x1405439fd`

##### E.6.56.5 混淆算术

| 函数 | 大小 | 语义 |
|---|---|---|
| `FUN_1404c7970` | 80 | 混淆乘法：`m=2b+1; d0=(3m)^2; d_{k+1}=(2-d_k·m)·d_k; return (a-1)·d3·d2 - m` |
| `FUN_1404c79c0` | 16 | 纯加法 `lea eax,[rcx+rdx]` |

**种子对**：

| `(ecx, edx)` | 使用点 |
|---|---|
| `(0x6bcb9b12, 0x6ccf83cb)` | `FUN_140461e90` @ `0x140461eb5` |
| `(0xee8a8e77, 0x117571c9)` | `FUN_140461a90` @ `0x140461c06` |
| `(0xa5ab2eb2, 0x59e9cc9c)` | `FUN_140461a90` @ `0x140461c49` |
| `(0x7a29e447, 0x85d61bc1)` | `FUN_140461a90` @ `0x140461c58` |

##### E.6.56.6 `FUN_140461a90`（704 B）= 位图编码器

**更正**：第四参数 `r9` 是**位数**（`lea edi, [r9*8]`），此前记为 flags。

**编码器字段**：

| 偏移 | 类型 | 用途 |
|---|---|---|
| `+0x00` | ptr | root（AddRef/Release） |
| `+0x08` | int32 | 乘数 `A` |
| `+0x0C` | int32 | 加数 `B` |
| `+0x10` / `+0x14` | int32 | 24 B 参数块字段（swap） |
| `+0x18` | int32 | 掩码 `M` |
| `+0x1C` | int32 | 循环上界 |
| `+0x20` | `uint8_t*` | **位图 A（读）** |
| `+0x38` | 24 B | 参数块（与 `+0x08` 交换，`0x140461ba3`–`0x140461bd8`） |
| `+0x3C` | int32 | 加数 |
| `+0x48` | int32 | 掩码 |
| `+0x4C` | int32 | 计数器 |
| `+0x50` | `uint8_t*` | **位图 B（写）** |

**断言**：`com\ptor\bxscs_ctox.cc:180`（`0xb4`）@ `0x140461d3c`；`:183`（`0xb7`）@ `0x140461d2a`

##### E.6.56.7 `FUN_140461e90`（848 B）= 位图 LCG 哈希

$$h_k = ((i + k)\cdot A + B) \mathbin{\&} M,\quad k \in \{-2,-1,0,1,2,3\}$$

$$acc_{k+1} = (acc_k \ll 1) \mid (\text{bit}_k \oplus \text{bit}_{k-1})$$

**位寻址**：字节 `h >> 3`，位 `h & 7`。
**指令模式**：`test byte ptr [r8+rax], dl` / `setne cl` / `xor rcx, r8` / `or rdi, rax` / `add rdi, rdi`。

##### E.6.56.8 `FUN_140318270`（112 B）= 编码器随机初始化（哈希随机化）

| VA | 语义 |
|---|---|
| `0x14031827f` | `d = (e->f20 - e->f18) << 3` |
| `0x14031828b` | `call 0x14111f3d0` —— 随机 16 位 |
| `0x140318293` | `call 0x14111f3d0` —— 随机 16 位 |
| `0x1403182a6` | `call 0x14030a480` —— 构造 20 B 参数块 |
| `0x1403182b9` | `movups [rsi], xmm0` —— 写回 16 B |
| `0x1403182bc` | `mov [rsi+0x10], eax` —— 写回 4 B |
| `0x1403182bf` | `mov [rsi+0x14], 0` |
| `0x1403182b4` | 返回 `[rsp+0x50]`（8 B） |

**设计意图**：编码器参数来自运行时随机种子 ⟹ **哈希随机化**（防碰撞攻击）。

##### E.6.56.9 新增字符串

| VA | 内容 |
|---|---|
| `0x140048de0` | `com\ptor/bxscs_ctox.cc` |
| `0x140046ec0` | `com\gmm\gmmatrxbix.h` |
| `0x140046eb0` | `out of range` |
| `0x140015860` | 断言上下文常量（`gmmatrxbix`） |

##### E.6.56.10 新增数学/工具函数

| VA | 大小 | 语义 |
|---|---|---|
| `0x1404c7970` | 80 | 混淆乘法 |
| `0x1404c79c0` | 16 | 纯加法 |
| `0x140461a90` | 704 | 位图编码器 |
| `0x140461e90` | 848 | 位图 LCG 哈希 |
| `0x140318270` | 112 | 编码器随机初始化 |
| `0x14111f3d0` | — | 随机 16 位 |
| `0x14030a480` | — | 20 B 参数块构造 |
| `0x14059dff0` | 80 | iota + 尾调用排序 |
| `0x14059d930` | 864 | `std::sort`（阶段 0e） |
| `0x14059d640` | — | 分区（阶段 0e） |
| `0x1405f9dc0` | 816 | `std::sort`（索引交换） |
| `0x1405f7ad0` | 752 | 三数取中分区 |
| `0x1405f7460` | — | 三元素排序 |
| `0x1405f8780` | — | 插入排序辅助 |
| `0x14060ca30` | 48 | 字节偏移访问器 |
| `0x1405439d0` | 80 | 列主序矩阵元素访问器 |
| `0x14146e050` | — | `memmove` |
| `0x14022bff0` | — | 越界断言（`FUN_14060ca30`） |
| `0x140409d80` | — | `throw_range_error` |

#### E.6.57 第十七轮：Obf 混淆框架完全破译 + 位图重编码器（附录 G §3.17）

##### E.6.57.1 Obf 9 项常量表（`0x140623410`，步长 32 B）

表项布局：`+0x00 A(8B)` | `+0x08 B(4B)` | `+0x0C D(4B)` | `+0x10 pad(8B)` | `+0x18 C(8B)`

| 项 | `D` 字段 VA | `D` 值 | `C` 字段 VA | `C` 值 | 代数配方 | 目标 VA | 目标语义 |
|---|---|---|---|---|---|---|---|
| 0 | `0x14062341c` | `0x000801d0` | `0x140623428` | `0x140a11db0` | `C − 8D` | `0x140610f30` | `ReadF64`（跳板） |
| 1 | `0x14062343c` | `0x00055d40` | `0x140623448` | `0x140058120` | `C + 8D` | `0x140306b20` | `ReadU32` |
| 2 | `0x14062345c` | `0x00023f00` | `0x140623468` | `0x1402e2c20` | `(x^D)+2(x&D)` = `C+D` | `0x140306b20` | `ReadU32` |
| 3 | `0x14062347c` | `0x00000f90` | `0x140623488` | `0x140614d80` | `C − 4D − 16` | `0x140610f30` | `ReadF64`（跳板） |
| 4 | `0x14062349c` | `0x000150a0` | `0x1406234a8` | `0x1415cf680` | `C − 4D − 16` | **`0x14157b3f0`** | **`.data` 全局 float（`0.1f`）** |
| 5 | `0x1406234bc` | `0x00038e40` | `0x1406234c8` | `0x140685b30` | `C − 2D` | `0x140613eb0` | `PruneZeroMagnitude` |
| 6 | `0x1406234dc` | `0x0005e220` | `0x1406234e8` | `0x1402a8900` | `(D^x)+2(D&x)` = `C+D` | `0x140306b20` | `ReadU32` |
| 7 | `0x1406234fc` | `0x0005c970` | `0x140623508` | `0x140316e14` | `C − 2D − 4` | `0x14025db30` | `ReadU64` |
| 8 | `0x14062351c` | `0x00052470` | `0x140623528` | `0x140262280` | `C + 2D − 0x40` | `0x140306b20` | `ReadU32` |

**按目标归并**：`FUN_140306b20`（4 项：1/2/6/8）、`0x140610f30`（2 项：0/3）、
`FUN_14025db30`（项 7）、`FUN_140613eb0`（项 5）、`0x14157b3f0`（项 4）。

##### E.6.57.2 Obf 调用点 VA 全表

| 项 | 读 `D` | 读 `C` | 噪声 `and 0xf` | 结果存槽 | 魔数 `movabs` | 间接 `call` |
|---|---|---|---|---|---|---|
| 2 | `0x14060b9d8` | `0x14060b9df` | `0x14060b9fa` | `0x14060ba35` | `0x14060ba3a` | `0x14060ba47` |
| 3 | `0x140610fd7` | `0x140610fe0` | `0x140611001` | `0x14061106b` | `0x140611040` | `0x140611073` |
| 4 | `0x140607f2d` | `0x140607f3a` | `0x140607f6e` | `0x140607fca` | —（数据读取） | `0x140607fcf`（`movss xmm6,[rcx]`） |
| 6 | `0x14060b3ba` | `0x14060b3c1` | `0x14060b3dc` | `0x14060b41a` | `0x14060b41f` | `0x14060b42c` |
| 8 | `0x14061c6ec` | `0x14061c6f2` | `0x14061c715` | `0x14061c751` | `0x14061c758` | `0x14061c765` |

**噪声项**：`n = (&slot) & 0xF ∈ {0,4,8,12}`，在中间运算加入、末段减掉，净效果为零。

##### E.6.57.3 魔数键全集（9 个）

| 魔数 | 使用点 VA | 宿主函数 | 读取宽度 |
|---|---|---|---|
| `0x806bb579f655ea5c` | `0x14060ba3a` | `FUN_14060b930`（项 2） | 4 B → `uint32` |
| `0xd0db94c9aa0acbec` | `0x140611040` | `FUN_140610f40`（项 3） | 8 B → `double` |
| `0x1f342f2672dd7003` | `0x14060c452` | `FUN_14060c3c0`（项 1） | 4 B → `uint32` |
| `0xfc43fd516bf5a274` | `0x14060b41f` | `FUN_14060af90`（项 6） | 4 B → `uint32` |
| `0x9441d053ee908f76` | `0x14060b43f` | `FUN_14060af90`（项 6 第二处） | 未还原 |
| `0xc03ece2c99199109` | `0x14061c758` | `FUN_14061bc20`（项 8） | 4 B → `uint32` |
| `0x265d484fa2c2176a` | `0x140618d61` | `FUN_140618a10` | 8 B → `uint64` |
| `0x370659142b590631` | `0x14060c716` | `FUN_14060c6d0` | 4 B |
| `0xbfbcfbaec56da48b` | `0x14061e8fd` | `FUN_14061e8f0` | 未还原 |

**【确证】** `FUN_140461e90` 内 `0x140461eaf  mov rdi, rdx` 之后 `0x140461eeb  xor edi, edi`
⟹ **魔数键不参与位图位置计算**，仅作调用点标识。

##### E.6.57.4 Obf 目标函数

| VA | 大小 | 语义 | 关键指令 |
|---|---|---|---|
| `0x140306b20` | 112 | `uint32_t ReadU32(MapEntry*, magic)` | `0x140306b4c mov r9d,4` / `0x140306b5d call FUN_140461a90` / `0x140306b62 mov ebx,[rsp+0x40]` |
| `0x14025db30` | 112 | `uint64_t ReadU64(MapEntry*, magic)` | `0x14025db5c mov r9d,8` / `0x14025db72 mov rbx,[rsp+0x40]` |
| `0x1405fbef0` | 112 | `double ReadF64(MapEntry*, magic)` | `0x1405fbf21 mov r9d,8` / `0x1405fbf37 movsd xmm6,[rsp+0x50]` |
| `0x140610f30` | 5 | 跳板 `e9 bb af fe ff` = `jmp 0x1405fbef0` | 位于 `FUN_140610b20+0x410` |
| `0x140613eb0` | 816 | `PruneZeroMagnitude(vector<complex<double>>*)` | `0x140613ef5 mulsd` / `0x140613efd addsd` / `0x140613f1e call FUN_14146e050` |
| `0x14157b3f0` | 4 | **`.data` 全局 `float` = `0.1f`** | `rip` 直接引用 **0 处** |

##### E.6.57.5 `MapEntry` 结构体布局

| 偏移 | 类型 | 语义 | 证据 VA |
|---|---|---|---|
| `+0x00` | `void*` | 引用计数控制块 | `FUN_1411284c0` `mov rcx,[rcx]` |
| `+0x08` | `uint32` | `mulA` — 源位 LCG 乘数 | `0x140461b0c imul eax,[r15]` |
| `+0x0C` | `uint32` | `addA` — 源位 LCG 加数 | `0x140461b16 add eax,[r13]` |
| `+0x18` | `uint32` | `maskA` — 源位掩码 | `0x140461b1a and eax,[rbp+0x18]` |
| `+0x1C` | `uint32` | `n` — 位循环上限 | `0x140461afb cmp [rbp+0x1c],r14d` |
| `+0x20` | `uint8_t*` | `bitmapA` 基址 | `0x140461b21 mov rax,[rbp+0x20]` |
| `+0x28` | `uint32` | `BitmapLcgSpan` 输出 | `0x140461ad3 lea rdx,[rsp+0x28]` |
| `+0x2C` | `uint32` | `BitmapLcgSpan` 返回值 | `0x140461ae0 mov esi,[rsp+0x2c]` |
| `+0x38` | `uint32` | `mulB` — 目标位 LCG 乘数 | `0x140461b44 imul eax,[rdi]` |
| `+0x3C` | `uint32` | `addB` — 目标位 LCG 加数 | `0x140461b47 add eax,[rbp+0x3c]` |
| `+0x48` | `uint32` | `maskB` — 目标位掩码 | `0x140461b4a and eax,[rbp+0x48]` |
| `+0x4C` | `uint32` | `cursor` — 游标（自增） | `0x140461b05 mov r10d,[rbp+0x4c]` / `0x140461b37 mov [rbp+0x4c],eax` |
| `+0x50` | `uint8_t*` | `bitmapB` 基址 | `0x140461b3d mov rdx,[rbp+0x50]` |

**参数块 A（`self+0x08`）与 B（`self+0x38`）各 24 B，结构同构，轮换交换**
（交换代码 `0x140461ba3`–`0x140461bcd`）。

##### E.6.57.6 位图重编码器与校验

| VA | 大小 | 语义 |
|---|---|---|
| `0x140461a90` | 704 | `BitmapRearrange(self, magic, out, nbytes)` —— 完整版（①位置校验 ②随机初始化 ③逐位搬运 ④参数块交换） |
| `0x140461d50` | ? | `BitmapRearrange` 的**无校验版**（省略 ①） |
| `0x140461e90` | 848 | `BitmapLcgSpan` —— 6 路并行 LCG（`k ∈ {-2..+3}`） |
| `0x140318270` | 112 | `RandomizeParams` —— 哈希随机化（两次 `FUN_14111f3d0`） |
| `0x1404c7970` | 80 | `ObfMul(a,b)` —— Newton-Raphson 求 `1/(2b+1)` 三步迭代 |
| `0x1404c79c0` | 16 | 纯加法 `lea eax,[rcx+rdx]` |
| `0x140461d3c` | — | 断言点：`mov edx,0xb4`（行号 180）/ `lea rcx,[0x140048de0]`（`com\ptor/bxscs_ctox.cc`）/ `call 0x14110ca30` / `int3` |
| `0x14046219f` | — | `BitmapLcgSpan` 的 `seed == n` 快路径出口 |
| `0x140462044` | — | `BitmapLcgSpan` 6 位窗口之后（未还原） |

**三源异或扰动**（`0x140461b65`–`0x140461b89`）：
`x = (bitA != 0) ^ (i & 1) ^ (cursor & 1)`；先 `0x140461b5e btr eax,ecx` 清位，再 `0x140461b89 or byte [r9+r8],al` 置位。

**`FUN_1404c7970` 四组种子对**：

| `a` | `b` | 使用点 |
|---|---|---|
| `0x6bcb9b12` | `0x6ccf83cb` | `0x140461eba`（`FUN_140461e90`） |
| `0xee8a8e77` | `0x117571c9` | 第二实例 |
| `0xa5ab2eb2` | `0x59e9cc9c` | 第三实例 |
| `0x7a29e447` | `0x85d61bc1` | 第四实例 |

##### E.6.57.7 引用计数与完整性校验

| VA | 大小 | 语义 |
|---|---|---|
| `0x141128150` | 320 | `Acquire` —— 带性能计时的引用获取；`[ctx+0x20]` 是计时开关（`double`） |
| `0x141128290` | ? | 实际 `_Incref`（`FUN_141128150` 的尾调用目标） |
| `0x141128430` | ? | 快路径判定（未还原） |
| `0x1411284c0` | 96 | `Release` —— 引用释放 + 完整性标签 `0x74f8e4a7` 校验 |
| `0x141129040` | ? | 高精度计时器（返回 `int64` 计数） |
| `0x14110e9b0` | ? | 断言失败报告器（格式串 + 行号） |
| `0x14110ca30` | ? | 断言失败报告器（文件路径 + 行号） |
| `0x14141e744` | ? | 析构/释放（参数可选 `vtable` 或 `obj`） |
| `0x14146e050` | ? | `memmove` |

**`FUN_1411284c0` 断言数据**：格式串 `0x140016ca8` = `'corrupted %08x:%08x!!.'`，
行号 `0x140016cc0` = `'1322'`。**`0x74f8e4a7` = 引用计数控制块完整性标签**。

**控制块 `Ctrl` 布局**：`+0x00 vtable` | `+0x08 obj` | `+0x10 refcount` | `+0x14 tag`。

##### E.6.57.8 `FUN_14061bc20` 无锁缓存

| 缓存组 | 版本戳 | 值 | `lock xadd` VA |
|---|---|---|---|
| 1 | `+0x0D0` | `+0x0D8` | `0x14061be19` |
| 2 | `+0x100` | `+0x108` | `0x14061bcf9` |
| 3 | `+0x140` | `+0x148` | `0x14061bd77` |
| 4 | `+0x158` | `+0x160` | `0x14061bdb6` |

**全局原子计数器 `0x1415e1120`**：`lock xadd [rip+...], rax`（`rax = 1`），返回旧值作为 epoch。

**其它关键 VA**：

| VA | 语义 |
|---|---|
| `0x14061bca1` | `mov eax,[rcx+8]` / `dec eax` / `cmp eax,0x70` / `ja 0x14061f3b1` ⟹ **`mode ∈ [1,113]`**，断言 `frrbmmdpno.cc:2127` |
| `0x14061bcaf` | `mov byte [rcx+0x11],1` ⟹ 初始化标志 |
| `0x14061bccc` | `mov byte [rsi+0x11],r13b` ⟹ **不可达**（`FUN_1402b4180` 恒返回 0） |
| `0x14061bd3e` | `lea rcx,[rax+0x1bf0]` ⟹ `FUN_14059ff60` 的表基址 `[A+0x1BF0]`，`r8d = 3` |
| `0x14061e7b6` | `call rdx` ⟹ 寄存器间接调用（**不属于 Obf 表**，`rdx` 来自参数） |
| `0x14061f3b1` | `mode` 越界断言出口 |

##### E.6.57.9 `FUN_14060af90` 过采样因子

$$n_2 = 2\cdot\left\lfloor \tfrac{1}{2} + \frac{\text{arg}}{v_0} \right\rfloor$$

| VA | 指令 | 语义 |
|---|---|---|
| `0x14060b047` | `movss xmm1,[rax]` / `cvtps2pd` | `v0 = vec->begin[0]`（`vector<float>`） |
| `0x14060b073` | `divsd xmm0,xmm1` | `1.0 / v0`（`0x14001ed00` = 1.0） |
| `0x14060b082` | `divss xmm1,[rsp+0x198]` | `1.0f / arg`（`0x140016fdc` = 1.0f） |
| `0x14060b092` | `addsd xmm0,[0x14001ecd8]` | `+ 0.5` |
| `0x14060b09a` | `call 0x14143bbf0` | `floor` |
| `0x14060b0a3` | `add eax,eax` | `× 2`（**结果恒为偶数**） |
| `0x14060b0be` | `movabs r15,0x1fffffffffffffff` | 溢出上界 |
| `0x14060b0de` | `call 0x140225f50` | `operator new(n2*8)` |
| `0x14060b103` | `call 0x14146e6f0` | `memset(buf, 0, n2*8)` |

##### E.6.57.10 `FUN_140613eb0` 剔除零模复数

| VA | 指令 | 语义 |
|---|---|---|
| `0x140613ee9` | `mov rax,[rdx]` | `p = *pp` |
| `0x140613eec` | `movsd xmm0,[rax+8]` | `im = p->imag()` |
| `0x140613ef1` | `movsd xmm1,[rax]` | `re = p->real()` |
| `0x140613ef5`–`0x140613efd` | `mulsd` / `mulsd` / `addsd` | `mag2 = re² + im²` |
| `0x140613f04` | `ucomisd xmm1,xmm6` / `jp` / `jne` | **判零条件 `mag2 == 0.0`**（非阈值） |
| `0x140613f1e` | `call 0x14146e050` | `memmove(p, p+1, end-(p+1))` |
| `0x140613f23` | `add qword [rsi+8],-0x10` | `end -= 16`（元素 16 B = `complex<double>`） |

##### E.6.57.11 新增字符串与常量

| VA | 内容 |
|---|---|
| `0x140016ca8` | `corrupted %08x:%08x!!.` |
| `0x140016cc0` | `1322` |
| `0x140048de0` | `com\ptor/bxscs_ctox.cc` |
| `0x14157b3f0` | `.data` 全局 `float` = `0.1f`（`cd cc cc 3d`） |
| `0x14157b3f4` | `.data` `float` = `-1.0f` |
| `0x14157b3fc` | `.data` `float` = `885.448f`（≈ A5 参考频率，推测） |
| `0x14157b404` | `.data` `float` = `4.99077e+09f` |
| `0x14157b408` | `.data` `float` = `1.74673e-15f` |
| `0x1415e1120` | 全局原子计数器（`int64`） |
| `0x74f8e4a7` | 引用计数控制块完整性标签 |

##### E.6.57.12 本轮未还原

- `FUN_14022ee00` 的完整 9 路分派逻辑。
- `FUN_140461e90` 的 `0x140462044` 之后部分。
- `FUN_1404c7970` 的 `Z/2^32` 数值等价性验证。
- `0x14157b3f0` 全局 `float` 的语义。
- `FUN_141128430` / `FUN_141439e30` 内部形式。
- `FUN_14061bc20` 中 `[rsi+0x6F0]` / `[rsi+0x6F8]` 语义。
- `0x14060b43f` 第二处魔数 `0x9441d053ee908f76` 的目标。
- `0x1415e1120` 的其它读者。

#### E.6.58 第十八轮：NR 求逆数值验证 + iostream 身份更正 + Base32 标识符（附录 G §3.18）

##### E.6.58.1 `FUN_1404c7970` 数值验证结果

| `a` | `b` | `m = 2b+1` | `inv(m)` | `d0` | `d1` | `d2` | `d3` | `d3==inv` | `ret` | `ret&0xFF` |
|---|---|---|---|---|---|---|---|---|---|---|
| `0x6bcb9b12` | `0x6ccf83cb` | `0xd99f0797` | `0xd9e3e827` | `0x8cdd16c7` | `0xcfa66c27` | `0xd473e827` | `0xd9e3e827` | ✓ | `0xe150f86a` | 106 |
| `0xee8a8e77` | `0x117571c9` | `0x22eae393` | `0x9fc4b29b` | `0x68c0aabb` | `0xe99c669b` | `0xbb14b29b` | `0x9fc4b29b` | ✓ | `0x01d34473` | 115 |
| `0xa5ab2eb2` | `0x59e9cc9c` | `0xb3d39939` | `0xff9d8509` | `0x1b7acba9` | `0x3383c109` | `0xfe0d8509` | `0xff9d8509` | ✓ | `0xe31c66c8` | 200 |
| `0x7a29e447` | `0x85d61bc1` | `0x0bac3783` | `0x17460f2b` | `0x2304a68b` | `0x7e90e32b` | `0xa0960f2b` | `0x17460f2b` | ✓ | `0x776c4213` | 19 |

**`v2(d_k·m−1)` 序列**：`5 → 10 → 20 → 32`（二次收敛）。

**10,000 个随机 `b` 的分布**：`(5,10,20,32)` 4974 / `(6,12,24,32)` 2448 / `(7,14,28,32)` 1293 /
`(8,16,32,32)` 650 / `(9,18,32,32)` 351 / `(10,20,32,32)` 127 / `(11..14,·,32,32)` 150。
**最小 `v2(d0·m−1) = 5`，三步后 `5·2³ = 40 ≥ 32` ⟹ `d3 == inv(m)` 对任意奇数 `m` 恒成立。**

**线性关系**：`ret(a) = a·K − K − m`，`K = d3·d2`。
`b=0x6ccf83cb` ⟹ `K = 0x51a0b5f1`（`ret(1)−ret(0)` 一致）；`b=0x117571c9` ⟹ `K = 0xad63e9d9`。

##### E.6.58.2 `FUN_140461e90` 的 LCG 窗口

| 寄存器 | 偏移表达式 | `j` |
|---|---|---|
| `r8d` | `rbx − 2` = `seed` | 0 |
| `eax` | `rbx − 1` = `seed+1` | 1 |
| `r10d` | `rbx` = `seed+2` | 2 |
| `r11d` | `rbx + 1` = `seed+3` | 3 |
| `r14d` | `rbx + 2` = `seed+4` | 4 |
| `r15d` | `rbx + 3` = `seed+5` | 5 |

**起点**：`0x140461f23  lea eax,[rbx+rsi]`（`rbx = seed+2`，`rsi = −2−seed` ⟹ 0）
→ `0x140461f26  add al, bpl` ⟹ `al = seed & 0xFF` → `0x140461f2d  movzx ecx, al`。
即 `addr_j = ((seed&0xFF) + j)·mulA + addA) & maskA`，**连续 6 位窗口**。

##### E.6.58.3 `FUN_14022ee00` = `std::basic_ostream<char>::write`（736 B）

| VA | 指令 | 语义 |
|---|---|---|
| `0x14022ee33` | `call 0x14146eb30` | `strlen(buf)` |
| `0x14022ee3e` | `movsxd r9,[r8+4]` | **多重继承 this 调整偏移** |
| `0x14022ee42` | `mov rbx,[r9+rsi+0x28]` | `pending` |
| `0x14022ee61` | `mov rcx,[r9+rsi+0x48]` | `rdbuf()` |
| `0x14022ee6e` | `call [rax+8]` | `streambuf` 虚函数 1（sync/lock） |
| `0x14022ee79` | `cmp dword [rax+rsi+0x10],0` | `_Mystate` 检查 |
| `0x14022ee89` | `mov rax,[rax+rsi+0x50]` | `tie()` |
| `0x14022ee9b` | `call 0x1402386b0` | `tie->flush()` |
| `0x14022eed0` | `mov ecx,[rax+rsi+0x18]` / `and ecx,0x1c0` / `cmp ecx,0x40` | `_Mode` 分支 |
| `0x14022eef7` | `mov rax,[r8+0x40]` / `cmp qword [rax],0` | `gptr` 地址检查 |
| `0x14022ef01` | `mov rcx,[r8+0x58]` / `mov eax,[rcx]` / `dec eax` / `mov [rcx],eax` | 计数器递减 |
| `0x14022ef2e` | `call [rax+0x18]` | `streambuf` 虚函数 3（`overflow`/`sputc`） |
| `0x14022ef63` | `call [rax+0x48]` | `streambuf` 虚函数 9（`xsputn`） |
| `0x14022f021` | `cmp qword [rcx+rsi+0x48],0` / `cmovne edx,r13d` | `rdbuf` 存在性 |
| `0x14022f02b` | `or edx,[rcx+rsi+0x10]` | `\| _Mystate` |
| `0x14022f031` | `and edx,0x17` | **`_Mystate` 有效位掩码** |
| `0x14022f038` | `and edx,[rcx+rsi+0x14]` | `& _Except` |
| `0x14022f064` | `call [rax+0x10]` | `streambuf` 虚函数 2（收尾） |
| `0x14022f08a` | `lea rbx,[0x1400158f0]` | `'ios_base::badbit set'` |
| `0x14022f096` | `lea rbx,[0x140015908]` | `'ios_base::failbit set'` |
| `0x14022f09d` | `lea rax,[0x140015920]` | `'ios_base::eofbit set'` |
| `0x14022f0b2` | `call 0x14023c520` | 异常对象构造 |
| `0x14022f0c2` | `call 0x140230b80` | `std::string` 构造 |
| `0x14022f0c7` | `lea rdx,[0x141573108]` | 异常类型信息 |
| `0x14022f0d3` | `call 0x141421b14` | `throw` |

**`ios_base` / `basic_ios` 布局**：

| 表达式 | 类型 | 语义 |
|---|---|---|
| `[this]` | `void**` | vtable |
| `[this+4]` | `int32` | 多重继承 this 调整偏移 |
| `this+r9+0x10` | `uint32` | `_Mystate` |
| `this+r9+0x14` | `uint32` | `_Except`（`exceptions()`） |
| `this+r9+0x18` | `uint32` | `_Mode`（`openmode`） |
| `this+r9+0x28` | `int64` | `pending` |
| `this+r9+0x48` | `basic_streambuf*` | `_Strbuf` |
| `this+r9+0x50` | `basic_ostream*` | `_Tiestr` |
| `this+r9+0x58` | `uint8` | 当前字符（`got`） |

**`basic_streambuf` 布局**：`+0x00` vtable / `+0x40` `gptr` 地址 / `+0x58` 计数器地址；
vtable `+0x08` sync / `+0x10` 收尾 / `+0x18` `overflow` / `+0x48` `xsputn`。

**`_Mystate` 位**：`0x01 badbit` | `0x02 eofbit` | `0x04 failbit` | `0x10 _Hardfail` | `0x20 _Myfail`；掩码 `0x17`。

##### E.6.58.4 运行时库函数识别

| VA | 大小 | 语义 | 关键证据 |
|---|---|---|---|
| `0x14146eb30` | 192 | **`strlen`**（SWAR 8 字节并行） | `movabs r8,0x7efefefefefefeff` / `movabs r11,0x8101010101010100` / `test rax,7` |
| `0x14146e050` | ? | **`memmove`** | 被 `PruneZeroMagnitude` 与 `std::string` 调用 |
| `0x14146e6f0` | ? | **`memset`** | `FUN_14060af90` 传 `(buf, 0, n2*8)` |
| `0x140225f50` | ? | `operator new[]` | `FUN_14060af90` 传 `n2*8` |
| `0x140230b80` | 256 | `std::string::assign(const char*, size_t)` | `0x140230bc4 call 0x14146eb30`（strlen） |
| `0x14023c520` | 32 | 异常对象构造 | `mov [rcx],edx`（错误码）/ `mov [rcx+8],[0x141574008]`（vtable） |
| `0x141421b14` | 168 | **`__CxxThrowException`** | `mov edi,0x19930520` / `test byte [rdx],0x10` / `call [0x141660a68]` |
| `0x1402386b0` | ? | `tie->flush()` | `FUN_14022ee00` 内 `tie != this` 时调用 |
| `0x14141b500` | ? | 谓词（`bool`） | `test al,al` / `jne` |
| `0x140233db0` | ? | 清除/析构 | `mov rcx, r15`（`os`） |
| `0x140234190` | ? | `std::string` 成员 | Base32 校验尾段 `0x14023c46d` |
| `0x141420404` | ? | `std::string` 扩容/追加 | `FUN_14023c1e0` 内 `0x14023c3f1` |
| `0x140623400` | 11 | 「`not writable!`」输出适配器 | `mov rcx,rdx` / `lea rdx,[0x14006a5c8]` / `jmp 0x14022ee00` |

**常量**：`0x19930520` = MSVC C++ 异常魔数（VC++ 1.0 发布日 1993-05-20）；
`0x141660a68`（`.idata`）= `_CxxThrowException` 导入槽。

##### E.6.58.5 Base32 标识符系统

**字母表 @ `0x140015938`**：`0123456789ABCDEFGHJKLMNPQRSTUVWXYZ`（32 字符，缺 `I`/`L`/`O`/`U`）

| 引用 VA | 宿主 |
|---|---|
| `0x140015930` | 字母表自身起始（数据区） |
| `0x14023c27b` | `FUN_14023c1e0+0x9b` |
| `0x14023c334` | `FUN_14023c1e0+0x154` |
| `0x14023c421` | `FUN_14023c1e0+0x241` |
| `0x14023c42a` | `FUN_14023c1e0+0x24a` |
| `0x1402414ab` | `FUN_140241450+0x5b` |
| `0x140776e47` | `FUN_140776d70+0xd7` |

**解码 + 校验主循环**（`FUN_14023c1e0`，`0x14023c290`–`0x14023c457`）：

| VA | 指令 | 语义 |
|---|---|---|
| `0x14023c290` | `mov eax,0xaaaaaaab` | `≈ ⌈2^34/6⌉` 低 32 位 |
| `0x14023c295` | `mul r15d` | `edx:eax = i · 0xaaaaaaab` |
| `0x14023c298` | `shr edx,2` | `q = i / 6` |
| `0x14023c29b` | `lea eax,[rdx+rdx*2]` | `3q` |
| `0x14023c29e` | `add eax,eax` | `6q` |
| `0x14023c2a3` | `sub esi,eax` | `r = i − 6q = i % 6` |
| `0x14023c2a5` | `cmp esi,5` | **校验位位置判断** |
| `0x14023c2aa` | `cmp byte [rcx+r14],0x2d` | `'-'` 分隔符（`0x2d`） |
| `0x14023c2bd` | `movzx r8d,byte [rcx+r14]` | `c = s[i]` |
| `0x14023c2c2` | `lea edx,[r8-0x61]` | 小写偏移 |
| `0x14023c2c6` | `lea eax,[r8-0x20]` | 转大写 |
| `0x14023c2cd` | `cmp dl,0x19` / `cmova ecx,r8d` | **大小写不敏感归一化** |
| `0x14023c432` | `sub eax,r9d` | `v = c − ALPHABET`（减法查表） |
| `0x14023c435` | `imul eax,ebp` | `v · weight` |
| `0x14023c43d` | `add r12d,eax` | `acc += v · weight` |
| `0x14023c445` | `imul ebp,ebp,0x22` | **`weight *= 34`** |
| `0x14023c474` | `xor edx,edx` / `div ebp` | `rem = X % weight` |
| `0x14023c476` | `cmp edx,r12d` / `sete sil` | `valid = (rem == acc)` |

**`FUN_140241450` 期望长度**：`0x14024147b  cmp eax,0x17` ⟹ **23 字符**。

##### E.6.58.6 新增字符串与常量

| VA | 内容 |
|---|---|
| `0x1400158f0` | `ios_base::badbit set` |
| `0x140015908` | `ios_base::failbit set` |
| `0x140015920` | `ios_base::eofbit set` |
| `0x140015938` | `0123456789ABCDEFGHJKLMNPQRSTUVWXYZ`（Base32 字母表，32 字符） |
| `0x140015960`–`0x140015a00` | 浮点常量表（`f64`/`f32` 混合，`.rdata`） |
| `0x141573108` | 异常类型信息（`.data`） |
| `0x141574008` | 异常类 vtable（`.data`） |
| `0x141660a68` | `_CxxThrowException` 导入槽（`.idata`） |
| `0x19930520` | MSVC C++ 异常魔数 |
| `0xaaaaaaab` | `i / 6` 的乘法近似 |
| `0x7efefefefefefeff` | `strlen` SWAR 魔数 A |
| `0x8101010101010100` | `strlen` SWAR 魔数 B |

##### E.6.58.7 本轮未还原

- `FUN_14022ee00` 中 `mode & 0x1C0` 的确切语义（`0x40` 的含义）。
- `FUN_14022ee00` 的 `pending`（`+0x28`）字段为何是「待写字节数」。
- `FUN_14141b500` / `FUN_140233db0` 的内部形式。
- `FUN_140234190` 在 Base32 尾段的确切语义。
- Base32 校验式的完整形式（`rem` 的来源）。
- `FUN_14023c1e0` / `FUN_140241450` / `FUN_140776d70` 的调用者。
- `0x141574008` / `0x141573108` 的内容。
- `0x140015960`–`0x140015a00` 浮点常量表的用途。

#### E.6.59 第十九轮：Base32 标识符系统 + Adler-32 校验和（附录 G §3.19）

##### E.6.59.1 `FUN_140234190` = Adler-32（176 B）

| VA | 指令 | 语义 |
|---|---|---|
| `0x14023419d` | `mov eax, 1` | `s1 = 1`（Adler 标准初值） |
| `0x140234194` | `xor r10d, r10d` | `s2 = 0` |
| `0x1402341ab` | `mov ebx, 0x15ae` | **NMAX = 5550** |
| `0x1402341b0` | `cmp r11, rbx` / `cmova r9, rbx` | `n = min(len, 5550)` |
| `0x1402341ba` | `sub r11, r9` | `len -= n` |
| `0x1402341c0` | `movzx ecx,[r8]` / `inc r8` / `add eax,ecx` | `s1 += *data++` |
| `0x1402341c9` | `add r10d, eax` | `s2 += s1` |
| `0x1402341cc` | `sub r9, 1` / `jne 0x1402341c0` | 朴素逐字节循环（未展开） |
| `0x1402341d4` | `movzx eax, ax` | `s1 & 0xFFFF` |
| `0x1402341d7` | `shr ecx, 0x10` | `s1 >> 16` |
| `0x1402341da` | `imul edx, ecx, 0xf` | **`× 15`**（`2^16 mod 65521 = 15`） |
| `0x1402341e3` | `movzx r10d, r10w` / `shr ecx,0x10` / `imul edx,ecx,0xf` | `s2` 折叠 |
| `0x1402341ef` | `test r11, r11` / `jne 0x1402341b0` | 外层分块循环 |
| `0x140234209` | `lea ecx, [rax - 0xfff1]` | `s1 − 65521` |
| `0x14023420f` | `cmp r8d, 0xfff1` / `lea edx,[r8-0xfff1]` / `cmovb` | 单次减法取模 |
| `0x140234221` | `shl edx, 0x10` | `lo << 16` |
| `0x14023422c` | `or edx, ecx` | `\| hi` |

**参数验证**：`0xFFF1` = 65521（< 2^16 的最大素数）；`2^16 mod 65521 = 15`；
`0x15AE` = 5550（理论 NMAX = 5552）；初值 `s1=1, s2=0`；打包 `(s2<<16)|s1`。

**【数值验证】** MSVC 变体与参考 Adler-32 完全一致（长度 0 / 1 / 9 / 16 / 7680）。

**调用点**：`0x14023c46d`（`FUN_14023c1e0`）、`0x140241566`（`FUN_140241450`）、
`0x140776f75`（`FUN_140776d70`）、`0x14023911d`（`FUN_140238800`）。

##### E.6.59.2 `FUN_140241450` = Base32 解析器（304 B）

| VA | 指令 | 语义 |
|---|---|---|
| `0x140241475` | `call 0x14146eb30` | `strlen(id)` |
| `0x14024147a` | `cmp rax, 0x17` / `jne 0x1402414dd` | **必须恰好 23 字符** |
| `0x140241488` | `mov [rdi+0x10], r14` | `out->size = 0` |
| `0x14024148f` | `cmp [rdi+0x18], 0xf` / `jbe` / `mov rax,[rdi]` | **SSO 判定** |
| `0x14024149c` | `mov byte [rax], r14b` | `out->buf[0] = 0` |
| `0x1402414ac` | `lea r13, [0x140015938]` | Base32 字母表 |
| `0x1402414c0` | `mov eax, 0xaaaaaaab` | `i / 6` 乘法近似 |
| `0x1402414c7` | `mul ebx` / `shr edx,2` | `q = i / 6` |
| `0x1402414cc` | `lea eax,[rdx+rdx*2]` / `add eax,eax` | `6q` |
| `0x1402414d1` | `sub esi, eax` | `r = i % 6` |
| `0x1402414d3` | `cmp esi, 5` | **校验位位置判断** |
| `0x1402414d8` | `cmp byte [rcx], 0x2d` / `je 0x140241545` | `'-'` 分隔符（跳过） |
| `0x1402414dd` | `xor al, al` / `ret` | **失败返回 false** |
| `0x1402414fc` | `movzx r8d, byte [rcx]` | `c = id[i]` |
| `0x140241500` | `lea edx,[r8-0x61]` / `cmp dl,0x19` | 小写偏移 |
| `0x140241507` | `lea eax,[r8-0x20]` / `movzx ecx,al` / `cmova ecx,r8d` | **大小写不敏感归一化** |
| `0x140241516` | `mov rcx, r13` / `mov edx, r15d` / `call 0x1414228d0` | `memchr(ALPHABET, v, 32)` |
| `0x140241521` | `test rax, rax` / `je 0x1402414dd` | 不在字母表 ⟹ 失败 |
| `0x140241526` | `cmp esi, 4` / `jae 0x140241539` | **`r < 4` ⟹ 载荷 / `r == 4` ⟹ 校验** |
| `0x140241532` | `call 0x14023cac0` | `out->push_back(v)` |
| `0x140241539` | `sub eax, r13d` | `v − ALPHABET`（减法查表） |
| `0x14024153c` | `imul eax, ebp` / `add r14d, eax` | `acc += v·weight` |
| `0x140241542` | `imul ebp, ebp, 0x22` | **`weight *= 34`** |
| `0x140241566` | `call 0x140234190` | `Adler32(out->c_str())` |
| `0x14024156b` | `xor edx, edx` / `div ebp` | `cs % weight` |
| `0x14024156f` | `cmp edx, r14d` / `sete al` | **`(cs % 34^4) == acc`** |

##### E.6.59.3 标识符格式

```
位置 :  0  1  2  3  4  5   6  7  8  9 10 11  12 13 14 15 16 17  18 19 20 21 22
r%6  :  0  1  2  3  4  5   0  1  2  3  4  5   0  1  2  3  4  5   0  1  2  3  4
类型 :  P  P  P  P  C  -   P  P  P  P  C  -   P  P  P  P  C  -   P  P  P  P  C
```

| 统计 | 值 |
|---|---|
| 总长 | 23 = 3×6 + 5 |
| 载荷字符 `P` | **16**（4 组 × 4） |
| 校验字符 `C` | **4**（`i = 4, 10, 16, 22`） |
| 分隔符 `-` | **3**（`i = 5, 11, 17`） |
| 有效载荷 | 16 × 5 = **80 bit** |
| `weight` 终值 | `34^4` = **1,336,336** |

**校验式**：`Adler32(payload_16) mod 34^4 == Σ_{k=0..3} v_k·34^k`

##### E.6.59.4 `FUN_14023c1e0` = 第二份实例化（832 B）

| 步骤 | `FUN_140241450` | `FUN_14023c1e0` |
|---|---|---|
| 长度检查 | `0x14024147a` | `0x14023c238` |
| 字母表 | `0x1402414ac` | `0x14023c27c` |
| `i % 6` | `0x1402414c0`–`0x1402414d3` | `0x14023c290`–`0x14023c2a3` |
| `r == 5` | `0x1402414d3` | `0x14023c2a5` |
| 归一化 | `0x1402414fc`–`0x14024150e` | `0x14023c2bd`–`0x14023c2d0` |
| memchr | `0x14024151c` | `0x14023c2de` |
| `r < 4` | `0x140241526` | `0x14023c2e8` |
| append | `call 0x14023cac0` | **`0x14023c2f1`–`0x14023c3f8` 内联** |
| 校验累加 | `0x140241539`–`0x140241542` | `0x14023c42b`–`0x14023c448` |
| Adler-32 | `0x140241566` | `0x14023c46d` |
| 最终比较 | `0x14024156f` | `0x14023c476` |

**唯一差异**：前者内联了 `std::string::push_back`，后者调用独立函数。

##### E.6.59.5 `std::string` 布局与扩容

| 偏移 | 类型 | 语义 | 证据 |
|---|---|---|---|
| `+0x00` | `char*` / `char[16]` | 数据（SSO 时为内联缓冲区） | `0x14023c305 lea rax,[rsp+0x40]` |
| `+0x10` | `size_t` | `size` | `0x14023c25f mov [rsp+0x50], r13` |
| `+0x18` | `size_t` | `capacity` | `0x14023c21b movdqa xmm1,[0x140015700]` ⟹ `0x0F` |

**`0x140015700` 常量**（16 B）：`00 00 00 00 00 00 00 00 0f 00 00 00 00 00 00 00`
⟹ `size = 0`、`capacity = 0x0F = 15`（SSO 上限）。

**SSO 判定**：`0x14023c30a cmp rbx,0xf` / `0x14023c30e cmova rax,rdi`
⟹ `data = (capacity > 0xF) ? heap_ptr : (char*)this`。

**扩容策略**（`0x14023c341`–`0x14023c395`）：

| VA | 指令 | 语义 |
|---|---|---|
| `0x14023c341` | `movabs rdx, 0x7fffffffffffffff` | `MAX` |
| `0x14023c34e` | `sub rax, rsi` / `cmp rax, 1` / `jb 0x14023c4df` | 溢出检查 → `throw` |
| `0x14023c35b` | `lea rbx,[r13+1]` / `or rbx, 0xf` | `new_cap = (size+1) \| 0xF` |
| `0x14023c366` | `cmp rbx, rdx` / `jbe` | `new_cap <= MAX` |
| `0x14023c370` | `mov rcx, rbp` / `shr rcx, 1` | `half = capacity >> 1` |
| `0x14023c379` | `sub rax, rcx` / `cmp rbp, rax` / `jbe` | `capacity <= MAX − half` |
| `0x14023c386` | `lea rax,[rcx+rbp]` | `t = half + capacity`（**1.5×**） |
| `0x14023c38d` | `cmovb rbx, rax` | `if (new_cap < t) new_cap = t` |
| `0x14023c391` | `lea rcx,[rbx+1]` / `call 0x140225f50` | `operator new(new_cap + 1)` |
| `0x14023c3b6` | `call 0x14146e050` | `memmove` |

**【确证】** `new_cap = max((size+1)|0xF, capacity + capacity/2)` ⟹ **1.5× 增长**，容量呈 `16k−1`。

##### E.6.59.6 `FUN_1414228d0` = `memchr`（SSE2，128 B）

| VA | 指令 | 语义 |
|---|---|---|
| `0x1414228d9` | `and r8, 0xfffffffffffffff0` | 16 字节对齐 |
| `0x1414228dd` | `shl r10d, 8` / `or r10d, eax` | `pat = c \| (c << 8)` |
| `0x1414228e1` | `and ecx, 0xf` | 对齐偏移 |
| `0x1414228ea` | `or eax, 0xffffffff` / `shl eax, cl` | `mask = 0xFFFFFFFF << off` |
| `0x1414228f7` | `movd xmm0, r10d` / `pshuflw xmm1,xmm0,0` / `pshufd xmm4,xmm1,0` | `_mm_set1_epi8(c)` |
| `0x1414228f0` | `movdqu xmm2, [r8]` | `_mm_loadu_si128` |
| `0x14142290a` | `pcmpeqb xmm2, xmm3` | 与零比较（NUL 哨兵） |
| `0x14142290e` | `pcmpeqb xmm0, xmm4` | 与目标字节比较 |
| `0x141422912` | `orps xmm0, xmm2` | **合并两路掩码** |
| `0x141422915` | `pmovmskb edx, xmm0` | 提取位掩码 |
| `0x141422919` | `and edx, eax` / `jne 0x14142293d` | 屏蔽对齐前缀 |
| `0x14142293d` | `bsf edx, edx` / `add rdx, r8` | 最低置位 |
| `0x141422943` | `cmp byte [rdx], r10b` / `cmove r9, rdx` | 二次确认（区分 NUL 与目标） |

**【反推设计意图】** `orps(m, z)` 把「匹配目标字节」与「遇到 NUL」合并成一次 `pmovmskb`；
NUL 充当字符串结束哨兵，使 `memchr` 与 `strchr` 语义统一（字母表以 NUL 结尾）。

##### E.6.59.7 `FUN_14023cac0` = `std::string::push_back`（352 B）

| VA | 指令 | 语义 |
|---|---|---|
| `0x14023cace` | `mov rsi, [rcx+0x10]` | `size` |
| `0x14023cad6` | `mov r14, [rcx+0x18]` | `capacity` |
| `0x14023cadd` | `cmp rsi, r14` / `jae 0x14023cb0b` | `size >= capacity` ⟹ 扩容 |
| `0x14023cae2` | `lea rax,[rsi+1]` / `mov [rcx+0x10], rax` | `size++` |
| `0x14023caea` | `cmp r14, 0xf` / `jbe` / `mov rbx,[rcx]` | SSO 判定 |
| `0x14023caf3` | `mov byte [rsi+rbx], r15b` | `buf[size] = c` |
| `0x14023caf7` | `mov byte [rsi+rbx+1], 0` | `buf[size+1] = 0` |

##### E.6.59.8 调用链

**`FUN_140241450` 的唯一调用者**：`FUN_1405c29a0`（1728 B）@ `0x1405c2a61`。

| VA | 指令 | 语义 |
|---|---|---|
| `0x1405c29dd` | `mov rcx, [rcx+0x140]` | **从 `+0x140` 取出 id 字符串** |
| `0x1405c29e4` | `call 0x1412daab0` | 链式转换 1 |
| `0x1405c29f1` | `call 0x1411cb08c` | 链式转换 2 |
| `0x1405c29fb` | `call 0x1411ac260` | 析构 |
| `0x1405c2a08` | `call 0x1411cada0` | 链式转换 3 |
| `0x1405c2a0d` | `mov rbx, [rax]` | `id` |
| `0x1405c2a22` | `call 0x14146eb30` | `strlen(id)` |
| `0x1405c2a31` | `call 0x1402266b0` | `std::string(const char*, size_t)` |
| `0x1405c2a4c` | `movdqa xmm1, [0x140015700]` | 输出 `std::string` 默认构造 |
| `0x1405c2a61` | `call 0x140241450` | **`ParseBase32Id`** |
| `0x1405c2aa2` | `call 0x141420404` | 释放临时 `std::string` |

**`FUN_14023c1e0` 的调用者**：

| 调用点 | 宿主 |
|---|---|
| `0x1404bc8e4` | `FUN_1404bc730` |
| `0x1404b233c` | `FUN_1404b09d0` |
| `0x1402347fa` | `FUN_1402347a0` |

**`FUN_140234190`（Adler-32）的调用点**：`0x14023c46d`（`FUN_14023c1e0`）、
`0x140241566`（`FUN_140241450`）、`0x140776f75`（`FUN_140776d70`）、`0x14023911d`（`FUN_140238800`）。

**`FUN_140776d70`（608 B）**：引用字母表 `0x140776e47`，调用 Adler-32 `0x140776f75`，
**无直接调用者**（可能经虚表或导出表）。

##### E.6.59.9 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x140015700` | `std::string` 默认构造常量 `{size=0, capacity=0x0F}` |
| `0x140015938` | Base32 字母表 `0123456789ABCDEFGHJKLMNPQRSTUVWXYZ` |
| `0xFFF1` = 65521 | Adler-32 BASE |
| `0x15AE` = 5550 | Adler-32 NMAX |
| `0x0F` = 15 | `std::string` SSO 阈值 |
| `0x22` = 34 | Base32 校验权重基数 |
| `0xaaaaaaab` | `i / 6` 乘法近似 |
| `0x2d` | `'-'` 分隔符 |
| `34^4` = 1,336,336 | `weight` 终值 |

##### E.6.59.10 本轮未还原

- `FUN_1412daab0` / `FUN_1411cb08c` / `FUN_1411ac260` / `FUN_1411cada0` 的链式转换语义。
- `FUN_1405c29a0` 的 `+0x140` 字段在参数结构体中的完整上下文。
- `FUN_1404bc730` / `FUN_1404b09d0` / `FUN_1402347a0` 的语义。
- `FUN_140776d70` 的调用路径。
- 载荷 80 bit 如何映射到参数 `kind`/`id`（§A.9 的对应关系）。
- Base32 **编码器**（`ParseBase32Id` 的逆）未定位到。
- `FUN_1402266b0` 的完整形式。

---

## E.6.60 第二十轮：字符串加密机制

> 详见附录 G §3.20 与主文档 §7.20。

##### E.6.60.1 记录格式

```
+0x00  uint16 BE  len        有效字节数（1..32）
+0x02  uint8  [4] key        循环密钥（周期 4）
+0x06  uint8  [2] pad        填充
+0x08  uint8  [len] data     密文
...    填充到槽边界（len ≤ 8 ⟹ 16 B；len > 8 ⟹ 32 B）
```

##### E.6.60.2 解密算法

```c
uint32_t n = (uint8_t)TBL[rec] << 8 | (uint8_t)TBL[rec + 1];
for (uint32_t i = 0; i < n; ++i) {
    uint8_t b = TBL[rec + 8 + i];
    if (n < 0xFE01) { b -= TBL[rec + 2 + (i & 3)]; b = (uint8_t)(b * 3); }
    else            { b ^= TBL[0x140066cea + (i & 3)]; }
    out.push_back(b);
}
```

机器码惯用法：`movzx eax,bl ; add al,al ; add bl,al` = `0f b6 c3 02 c0 02 d8`。

##### E.6.60.3 加密字符串记录地址表

| 记录 VA | `len` | 明文 | 宿主函数 | 宿主内引用点 |
|---|---|---|---|---|
| `0x140015d58` | 16 | `%{COMPUTER_NAME}` | `FUN_14023cf80` | `0x14023d175` |
| `0x1400161b8` | 19 | `MDRT_ACTIVATION_NEW` | `FUN_140238800` | `0x140238d23` |
| `0x1400164b8` | 28 | `First activation of Pianoteq` | `FUN_1402347a0` | — |
| `0x140016a58` | 7 | `iaporig` | `FUN_14023bec0` | `0x14023bef3` / `0x14023bf2c` / `0x14023c0f7` |
| `0x140038d70` | 16 | `Pianoteq [WRONG]` | `FUN_1403710a0` | `0x1403710d7` / `0x140371110` / `0x1403712d5` |
| `0x14003a258` | 6 | `modelb` | `FUN_1403b4f70` | `0x1403b56f8` |
| `0x140046ac0` | 12 | `win:kbdcalib` | `FUN_140404480` | `0x1404044c3` |
| `0x140047700` | 28 | `SYSTEM\Setup\SystemPartition` | `FUN_140445580` | `0x1404455d1` |
| `0x140050908` | 4 | `file` | `FUN_1404b7640` | `0x1404b867e` |
| `0x1400509f8` | 10 | `collection` | `FUN_1404ab4a0` | `0x1404acda0` |
| `0x140050ae8` | 7 | `license` | `FUN_1404ab4a0` | `0x1404ad0ff` |
| `0x140050bd8` | 14 | `license_status` | `FUN_1404ab4a0` | `0x1404ad3f1` |
| `0x140050cb0` | 2 | `ok` | `FUN_1404ab4a0` | `0x1404ad223` |
| `0x140050cd0` | 2 | `MA` | `FUN_1404ab4a0` | `0x1404ad23b` |
| `0x140050d50` | 4 | `demo` | `FUN_1404ab4a0` | `0x1404ad2ff` |
| `0x140050dc0` | 6 | `serial` | `FUN_1404bc730` / `FUN_1405b70a0` / `FUN_1405c29a0` | `0x1404bc93f` / `0x1405b8310` / `0x1405c2b1d` |
| `0x140050e00` | 15 | `Invalid serial.` | `FUN_1404bc730` | `0x1404bcec1` |
| `0x140056d80` | 6 | `PTQPRO` | `FUN_1404ed4d0` | `0x1404ededd` |
| `0x14005b638` | 6 | ` (NFR)` | `FUN_14052a770` | `0x14052ad12` |
| `0x14005b648` | 11 | `mmmmdvmmmm1` | `FUN_14052a770` | `0x14052ae76` |
| `0x140066ac8` | 12 | `Mickey Mouse` | `FUN_1405c11a0` | `0x1405c137d` / `0x1405c13bb` / `0x1405c1617` |
| `0x14006e940` | 23 | `instrument_info_balloon` | `FUN_140661bb0` | — |
| `0x14007b610` | 8 | `product=` | `FUN_1406d5140` | `0x1406d5853` |

##### E.6.60.4 解密器实例（含 `0f b6 c3 02 c0 02 d8` 惯用法的全部 3 处）

| 宿主 | 大小 | 记录 | 明文 | 关键地址 |
|---|---|---|---|---|
| `FUN_140445580` | 2176 B | `0x140047700` | `SYSTEM\Setup\SystemPartition` | `0x1404455d1`（读 len）/ `0x140445624`（读 data）/ `0x14044562d`（`cmp esi,0xfe01`） |
| `FUN_1405c29a0` | — | `0x140050dc0` | `serial` | `0x1405c2b1e` / `0x1405c2b54` / `0x1405c2b5d` / `0x1405c2d60` / `0x1405c2d6b` |
| `FUN_140661bb0` | 7104 B | `0x14006e940` | `instrument_info_balloon` | — |

##### E.6.60.5 `FUN_1404bc730` 与 `FUN_1405c29a0` 的同构流程

| 步骤 | `FUN_1404bc730` | `FUN_1405c29a0` |
|---|---|---|
| 链式转换 1 | `0x1404bc890  call FUN_1411ac260` | — |
| 链式转换 2 | `0x1404bc899  call FUN_1411aa300` | — |
| 链式转换 3 | `0x1404bc8a7  call FUN_1411cada0` | — |
| 取 id 指针 | `0x1404bc8ac  mov rbx,[rax]` | — |
| strlen | `0x1404bc8c1  call FUN_14146eb30` | — |
| string 构造 | `0x1404bc8d0  call FUN_1402266b0` | — |
| **Base32 解析** | `0x1404bc8e4  call FUN_14023c1e0` | `0x1405c2a61  call FUN_140241450` |
| 失败跳转 | `0x1404bc92c  je 0x1404bcec2` | `0x1405c2af4  je 0x1405c2beb` |
| 读 len | `0x1404bc940`–`0x1404bc956` | `0x1405c2b1e`–`0x1405c2b31` |
| 读 data | `0x1404bc976` | `0x1405c2b54` |
| `cmp esi,0xfe01` | `0x1404bc97f` | `0x1405c2b5d` |
| 路径 A | `jb 0x1404bcc65` | `jb 0x1405c2d5a` |
| 失败分支目标 | `0x1404bcec2`（解密 `"Invalid serial."`） | — |

##### E.6.60.6 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x140066cea` | 路径 B 异或密钥表：`4f be d6 ee d3 70 d6 a1 80 2e d3 b3 00 00 00 1b`（前 4 字节为密钥） |
| `0xFE01` = 65025 | 模式选择哨兵：`len < 0xFE01` ⟹ 路径 A（减+乘3）；否则路径 B（异或） |
| `3` | 扩散乘数；`gcd(3,256)=1` ⟹ 双射 |
| `16` / `32` | 槽大小（`len ≤ 8` / `len > 8`） |
| `0x140050c00`–`0x140050e5f` | 加密字符串主表区间（`.text` 段内） |
| `0x140050e60` | 加密区结束，其后为**明文** HTML 字符串 |

##### E.6.60.7 宿主函数语义（本轮新增）

| 函数 | 大小 | 记录数 | 语义【推导】 |
|---|---|---|---|
| `FUN_1404ab4a0` | — | 12 | 许可状态查询与集合管理 |
| `FUN_1404bc730` | 3392 B | 2 | **序列号校验**（Base32 使用者 #1） |
| `FUN_1402347a0` | 14032 B | 1 | **首次激活**（Base32 使用者 #3） |
| `FUN_140445580` | 2176 B | 1 | 注册表读取（机器指纹） |
| `FUN_140238800` | — | 1 | 激活状态标记（Adler-32 调用者） |
| `FUN_14023cf80` | — | 1 | 计算机名占位符替换 |
| `FUN_14052a770` | — | 2 | NFR 版本标识 |
| `FUN_1404ed4d0` | — | 1 | 产品版本标识 |
| `FUN_1406d5140` | — | 1 | HTTP 查询参数构造 |
| `FUN_140661bb0` | 7104 B | 1 | 乐器信息气泡（GUI） |
| `FUN_1403b4f70` | — | 1 | 模型 B |
| `FUN_140404480` | — | 1 | Windows 键盘力度校准 |
| `FUN_1404b7640` | — | 1 | 文件操作 |
| `FUN_1405c11a0` | — | 1 | 占位/测试名 |
| `FUN_1405b70a0` | — | 1 | 序列号字段访问 |

##### E.6.60.8 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| `FUN_1405c29a0` 是「参数 id 解析入口」 | §E.6.59 | 不完整 —— 同时是字符串解密器；与 `FUN_1404bc730` 是同一逻辑的两份内联实例 |
| `FUN_1404bc730` 语义未知 | §E.6.59.10 | **序列号校验** |
| `FUN_1402347a0` 语义未知 | §E.6.59.10 | **首次激活** |
| `FUN_1404b09d0` 语义未知 | §E.6.59.10 | 仍未知 |

##### E.6.60.9 本轮未还原

- `FUN_1404b09d0` 的语义。
- `FUN_14023b260` / `FUN_14111f5b0` 的语义。
- `FUN_1404ab4a0` 的完整流程。
- `FUN_140445580` 中注册表路径的用途。
- `FUN_140238800` 与 `FUN_140234190`（Adler-32）的关系。
- `mmmmdvmmmm1` 的确切含义。
- 路径 B（`len ≥ 0xFE01`）的运行时触发点。
- `0x140066cea` 之后的 12 字节是否构成第二张密钥表。
- 记录 `+0x06 pad[2]` 是否承载额外信息。
- `iaporig` / `modelb` 的语义。

---

## E.6.61 第二十一轮：双编码字符串表 + Select9 选择器

> 详见附录 G §3.21 与主文档 §7.21。

##### E.6.61.1 两种解密器变体

```c
// sub1（仅减 key）
b = (uint8_t)(data[i] - key[i & 3]);
// sub3（减 key + 乘 3）
b = (uint8_t)((data[i] - key[i & 3]) * 3);
```

| 变体 | 宿主 | 关键地址 | 记录 | 明文 |
|---|---|---|---|---|
| `sub1` | `FUN_1404ab4a0` | `0x1404ace52` | `0x140050a28` | `collection` |
| `sub1` | `FUN_1404b09d0` | `0x1404b2573` | `0x140050dd0` | `serial` |
| `sub3` | `FUN_1404ab4a0` | `0x1404ad18b` | `0x1400509f8` | `collection` |
| `sub3` | `FUN_1405c29a0` | `0x1405c2d60`–`0x1405c2d6d` | `0x140050dc0` | `serial` |
| `sub3` | `FUN_1404bc730` | `0x1404bc97f` / `jb 0x1404bcc65` | `0x140050dc0` / `0x140050e00` | `serial` / `Invalid serial.` |
| `sub3` | `FUN_140445580` | `0x14044562d` | `0x140047700` | `SYSTEM\Setup\SystemPartition` |
| `sub3` | `FUN_140661bb0` | — | `0x14006e940` | `instrument_info_balloon` |

**路径 B 语义因宿主而异**：`FUN_1405c29a0` = 异或 `0x140066cea`；
`FUN_1404ab4a0` = 按 C 字符串处理（`0x1404ace41 test r12b,r12b` / `je 0x1404acf6b`）。

##### E.6.61.2 双编码配对全表

| `sub3` 记录 | 明文 | `sub1` 记录 | 明文 | `len` |
|---|---|---|---|---|
| `0x1400509f8` | `collection` | `0x140050a28` | `collection` | 10 |
| `0x140050ae8` | `license` | `0x140050b18` | `license` | 7 |
| `0x140050bd8` | `license_status` | `0x140050c08` | `license_status` | 14 |
| `0x140050cb0` | `ok` | `0x140050cd0` | `ok` | 2 |
| `0x140050d50` | `demo` | `0x140050d70` | `demo` | 4 |
| `0x140050dc0` | `serial` | `0x140050dd0` | `serial` | 6 |
| `0x140050e00` | `Invalid serial.` | `0x140050e20` | `Invalid serial.` | 15 |
| `0x1400164b8` | `First activation of Pianoteq` | `0x140016508` | `First activation of Pianoteq` | 28 |

**不成对**：`0x140050908`（`sub3` ⟹ `file`）、`0x140050960`（`sub1` ⟹ `author`）。

##### E.6.61.3 表的分组与槽规则

| 组 | `len` | 槽 | 起始 | 条数 |
|---|---|---|---|---|
| — | 4 / 9 / 9 / 7 / 6 / 5×4 / 10 | 16–24 | `0x140050908` | 9 |
| A | 10 | **24 B** | `0x1400509b0` | 10 |
| B | 7 | **24 B** | `0x140050aa0` | 10 |
| C | 14 | **24 B** | `0x140050b90` | 10 |
| D | 2 | 16 B | `0x140050c80` | 10 |
| E | 4 | 16 B | `0x140050d20` | 10 |
| F | 6 | 16 B | `0x140050dc0` | 4 |
| G | 15 | 32 B | `0x140050e00` | 2 |
| H | 18 | 32 B | `0x140050e40` | 1 |

**★ 更正 §E.6.60.1 槽规则**：`len ≤ 8 ⟹ 16 B；len > 8 ⟹ 32 B` 只对 `0x140050c80` 之后成立；
`0x1400509b0`–`0x140050c78` 统一 **24 B**。

**24 B 槽构成**：`2`(len) + `4`(key) + `2`(pad) + `len`(data) + 填充到 24。

##### E.6.61.4 `FUN_1402333e0` —— 9 路记录选择器（164 B）

```c
void *Select9(void *unused_rcx, void *a1 /*rdx*/, void *a2 /*r8*/, void *a3 /*r9*/,
              void *a4 /*[rsp+0x28]*/, void *a5 /*[rsp+0x30]*/, void *a6 /*[rsp+0x38]*/,
              void *a7 /*[rsp+0x40]*/, void *a8 /*[rsp+0x48]*/, void *def /*[rsp+0x50]*/,
              uint32_t sel /*[rsp+0x58]*/)
{
    switch (sel % 10) {              // 0x66666667 乘法近似
        case 1: return a1;  case 2: return a2;  case 3: return a3;
        case 4: return a4;  case 5: return a5;  case 6: return a6;
        case 7: return a7;  case 8: return a8;
        default: return def;         // sel % 10 ∈ {0, 9}
    }
}
```

**`/10` 乘法近似**：`0x66666667 = 1717986919`；`1717986919 / 2^33 = 0.2` ⟹
`(int32)(sel * 0x66666667) >> 35 == sel / 10`。

**`rcx` 完全未被读取** ⟹ 实际 9 个候选 = `rdx, r8, r9, [rsp+0x28], [rsp+0x30], [rsp+0x38], [rsp+0x40], [rsp+0x48], [rsp+0x50]`。

**`Select9` 全部宿主**：

| 宿主 | 大小 | 调用次数 | 候选来源 |
|---|---|---|---|
| `FUN_1402347a0` | 14032 B | 4（`0x140236864`/`0x140236fa4`/`0x1402370e9`/`0x140237231`） | 静态加密记录 |
| `FUN_1404ab4a0` | 8928 B | 5（`0x1404acde1`/`0x1404ad140`/`0x1404ad264`/`0x1404ad340`/`0x1404ad432`） | 静态加密记录 |
| `FUN_140585600` | 5616 B | 9 | 运行时指针 |
| `FUN_140586c80` | 816 B | 1（`0x140586d2e`） | 运行时指针 |
| `FUN_1406d84a0` | 28768 B | **32** | 运行时指针 |

**合计 51 处调用。**

##### E.6.61.5 `FUN_1404ab4a0` 的 5 个调用点

`Select9` 栈参数偏移 = 调用者偏移 − 8：

| `Select9` 内 | 调用者 | 值 |
|---|---|---|
| `[rsp+0x28]` | `[rsp+0x20]` | `0x140050a28` |
| `[rsp+0x30]` | `[rsp+0x28]` | `0x140050a10` |
| `[rsp+0x38]` | `[rsp+0x30]` | `0x1400509f8` |
| `[rsp+0x40]` | `[rsp+0x38]` | `0x1400509e0` |
| `[rsp+0x48]` | `[rsp+0x40]` | `0x1400509c8` |
| `[rsp+0x50]` | `[rsp+0x48]` | 运行时值 |
| `[rsp+0x58]` | `[rsp+0x50]` | selector |

| 调用点 | selector | `%10` | 选中 | 记录 | 循环 `sub` | `×3` | 明文 |
|---|---|---|---|---|---|---|---|
| `0x1404acde1` | `0x22a` | 4 | `[rsp+0x20]` | `0x140050a28` | `0x1404ace52` | 否 | `collection` |
| `0x1404ad140` | `0x22c` | 6 | `[rsp+0x30]` | `0x1400509f8` | `0x1404ad18b` | 是 | `collection` |
| `0x1404ad264` | `0x22f` | 9 | `def` | 运行时 | — | — | — |
| `0x1404ad340` | `0x230` | 0 | `def` | 运行时 | — | — | — |
| `0x1404ad432` | `0x22e` | 8 | `[rsp+0x40]` | `0x1400509c8` | — | — | 诱饵 |

##### E.6.61.6 诱饵记录（组 A，7 条）

| 索引 | 记录 | 穷举结果 |
|---|---|---|
| 0 | `0x1400509c8` | 无解 |
| 1 | `0x1400509e0` | 无解 |
| 2 | `0x1400509f8` | `collection`（sub3） |
| 3 | `0x140050a10` | 无解 |
| 4 | `0x140050a28` | `collection`（sub1） |
| 5 | `0x140050a40` | 无解 |
| 6 | `0x140050a58` | 无解 |
| 7 | `0x140050a70` | 无解 |
| 8 | `0x140050a88` | 无解 |

**穷举范围**：`key` 偏移 `0..20` × `data` 偏移 `0..21` × 128 个与 256 互素的奇数乘数（>34,000 组合）。

##### E.6.61.7 `FUN_1404b09d0`（11952 B）—— 第三份 Base32/授权流程实例

| 步骤 | 地址 | 调用 |
|---|---|---|
| Base32 解析 | `0x1404b233c` | `FUN_14023c1e0` |
| 链式转换 | `0x1404b2388` | `FUN_1411ab6a8` |
| 读 len | `0x1404b238e`–`0x1404b23a3` | `byte[0x140050dd0]<<8 \| byte[0x140050dd1]` |
| 读 data | `0x1404b23f3` | `[rax + rbx + 0x50dd0]`（`rbx = 0x140000000`） |
| `cmp r13d, 0xfe01` | `0x1404b23ff` | — |
| 路径 A | `0x1404b256e`–`0x1404b2573` | `sub cl, [rax+rbx+0x50dd2]` ⟹ **无 `×3`** |
| 路径 B | `0x1404b240c` | `test cl,cl` / `je 0x1404b2414` |
| 后处理 | `0x1404b2422` / `0x1404b2436` | `FUN_1411aa590` / `FUN_1411c8c5c` |

**共享调用统计**：`FUN_14023c1e0`×1、`FUN_1411ab6a8`×3、`FUN_1411aa590`×2、
`FUN_1411c8c5c`×6、`FUN_1411cada0`×4、`FUN_14146eb30`×3、`FUN_1402266b0`×3。

##### E.6.61.8 宿主引用统计（主表 66 条被引用记录）

| 宿主 | 引用记录数 |
|---|---|
| `FUN_1404ab4a0` | 47 |
| `FUN_1404b7640` | 8 |
| `FUN_1404bc730` | 5 |
| `FUN_1404b09d0` | 2 |
| `FUN_1405b70a0` | 1 |
| `FUN_1405c29a0` | 1 |

##### E.6.61.9 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x1402333e0` | `Select9` —— 9 路记录选择器（164 B） |
| `0x66666667` = 1717986919 | `sel / 10` 乘法近似（`1717986919 / 2^33 = 0.2`） |
| `0x22a` = 554 | `FUN_1404ab4a0` selector（`%10 = 4` ⟹ `0x140050a28`） |
| `0x22c` = 556 | selector（`%10 = 6` ⟹ `0x1400509f8`） |
| `0x22f` = 559 | selector（`%10 = 9` ⟹ `def`） |
| `0x230` = 560 | selector（`%10 = 0` ⟹ `def`） |
| `0x22e` = 558 | selector（`%10 = 8` ⟹ `0x1400509c8`，诱饵） |
| `24` | 组 A/B/C 的槽大小（与 `len` 无关） |
| `0x1400509b0` | 组 A 实际起点（`Select9` 取第 2..10 条） |
| `0x140016508` | `First activation of Pianoteq` 的 `sub1` 编码 |

##### E.6.61.10 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| `0x140050a28` → `)MDD/)\;MJ` | §E.6.60.3 | **sub1 编码** ⟹ `collection` |
| `0x140050960` → `#_\8MV` | §E.6.60.3 | **sub1 编码** ⟹ `author` |
| `0x140050dd0` → `Y/V;#D` | §E.6.60.3 | **sub1 编码** ⟹ `serial` |
| `0x140050b18` → `D;)/JY/` | §E.6.60.3 | **sub1 编码** ⟹ `license` |
| `0x140050cd0` → `MA` | §E.6.60.3 | **sub1 编码** ⟹ `ok` |
| `0x140050d70` → `,/GM` | §E.6.60.3 | **sub1 编码** ⟹ `demo` |
| `0x140050e20` → `.Jb#D;…` | §E.6.60.3 | **sub1 编码** ⟹ `Invalid serial.` |
| 槽规则 `len ≤ 8 ⟹ 16；len > 8 ⟹ 32` | §E.6.60.1 | 只对 `0x140050c80` 后成立；之前统一 **24 B** |
| `FUN_1404b09d0` 语义未知 | §E.6.60.9 | **第三份 Base32/授权流程实例** |
| `FUN_1402333e0` 未识别 | — | **9 路记录选择器** |

##### E.6.61.11 本轮未还原

- `0x140050908`（`file`）与 `0x140050960`（`author`）的配对记录。
- 表的实际起点（`0x140050908` 之前）。
- 组 B/C/D/E 中「不可读」记录的性质。
- `0x140050e40`（`len=18`）的明文。
- `FUN_1404ab4a0` 三个 `def` 分支调用点的完整逻辑。
- selector 常量的来源枚举。
- `add al,al ; add cl,al` 的 41 处归属。
- `FUN_1404b09d0` 中 `FUN_1411aa228`×45 / `FUN_1411ac260`×92 的语义。
- 诱饵记录 10 字节与 Base32 载荷（80 bit）的关联。
- `FUN_1406d84a0`（32 处 `Select9`）的动态候选数组语义。

---

## E.6.62 第二十二轮：四种解密器 + 动作表 + 槽大小公式

> 详见附录 G §3.22 与主文档 §7.22。

##### E.6.62.1 四种解密器变体

| 变体 | 公式 | 关键机器码 | 宿主 |
|---|---|---|---|
| **`add1`** | `b = (~data[i] + key[i&3]) mod 256` | `not bl ; add bl, [rax+r12+<rec+2>]` | `FUN_1406d84a0` @ `0x1406d8577` |
| **`sub1`** | `b = (data[i] − key[i&3]) mod 256` | `sub r12b, [rax+r8+2]` | `FUN_1404ab4a0` @ `0x1404ace52` |
| **`sub3`** | `b = ((data[i] − key[i&3]) × 3) mod 256` | `sub bl,… ; movzx eax,bl ; add al,al ; add bl,al` | `FUN_1405c29a0` @ `0x1405c2d60` |
| **`xor`** | `b = data[i] ^ key2[i&3]` | `xor r14b, [rax+rcx+0x66cea]` | `FUN_1405c29a0` @ `0x1405c2e96`（路径 B） |

**`add1` 等价形式**：`b = (key[i&3] − data[i] − 1) mod 256`（因 `~x = 255 − x`）。

**`add1` 逐条**：`0x1406d8556 movzx ebx,[rax+r12+0x77b10]` / `0x1406d855f cmp esi,0xfe01` /
`0x1406d8565 jb 0x1406d8571` / `0x1406d8567 test bl,bl` / `0x1406d8569 je 0x1406d86b4` /
`0x1406d8574 and eax,3` / `0x1406d8577 not bl` / `0x1406d8579 add bl,[rax+r12+0x77b12]`。

**`FUN_1406d84a0` 中 `lea r12,[0x140000000]` × 29** ⟹ 29 个内联解密器。

##### E.6.62.2 槽大小公式【完全还原】

**`slot = 8 × (1 + ⌈(len + 2) / 8⌉)`**

| `len` | `⌈(len+2)/8⌉` | `slot` | 验证（相邻记录差） |
|---|---|---|---|
| 2 | 1 | 16 | `0x140050cb0`→`0x140050cd0` ✓ |
| 4 | 1 | 16 | `0x140050d50`→`0x140050d60` ✓ |
| 6 | 1 | 16 | `0x140050dc0`→`0x140050dd0` ✓ |
| 7 | 2 | 24 | `0x140050ae8`→`0x140050b00` ✓ |
| 10 | 2 | 24 | `0x1400509c8`→`0x1400509e0` ✓ |
| 14 | 2 | 24 | `0x140050bd8`→`0x140050bf0` ✓ |
| 15 | 3 | 32 | `0x140050e00`→`0x140050e20` ✓ |
| 18 | 3 | 32 | `0x140050e40` ✓ |
| 22 | 3 | 32 | `0x140077d58`→`0x140077d78` ✓ |
| 27 | 4 | 40 | `0x140077d78`→`0x140077da0` ✓ |
| 28 | 4 | 40 | `0x140077b10`→`0x140077b38` ✓ |
| 31 | 5 | 48 | `0x140077f08`→`0x140077f38` ✓ |
| 35 | 5 | 48 | `0x140079998`→`0x1400799c8` ✓ |
| 38 | 5 | 48 | `0x140079678`→`0x1400796a8` ✓ |
| 39 | 6 | 56 | `0x140079b78`→`0x140079bb0` ✓ |

##### E.6.62.3 每动作 10 条记录（3 真实 + 7 诱饵）

`MULE$.ST$.Parameter freeze` 例（步长 0x28 = 40 B）：

| 索引 | 记录 | `Select9` 槽位 | 编码 | 明文 |
|---|---|---|---|---|
| 0 | `0x140077d78` | `[rsp+0x48]`（`def`） | `add1` | `MULE$.ST$.Parameter freeze` |
| 1 | `0x140077da0` | `[rsp+0x40]`（case 8） | 诱饵 | — |
| 2 | `0x140077dc8` | `[rsp+0x38]`（case 7） | 诱饵 | — |
| 3 | `0x140077df0` | `[rsp+0x30]`（case 6） | `sub3` | `MULE$.ST$.Parameter freeze` |
| 4 | `0x140077e18` | `[rsp+0x28]`（case 5） | 诱饵 | — |
| 5 | `0x140077e40` | `[rsp+0x20]`（case 4） | `sub1` | `MULE$.ST$.Parameter freeze` |
| 6 | `0x140077e68` | `rcx`（未使用） | 诱饵 | — |
| 7 | `0x140077e90` | `rdx`（case 1） | 诱饵 | — |
| 8 | `0x140077eb8` | `r8`（case 2） | 诱饵 | — |
| 9 | `0x140077ee0` | `r9`（case 3） | 诱饵 | — |

**selector 与解密器配对**：

| 调用点 | selector | `%10` | 槽位 | 记录 | 解密器 | 明文 |
|---|---|---|---|---|---|---|
| `0x1406db3bd` | `0xbe` | 0 | `def` | `0x140077d78` | `add1` | `Parameter freeze` |
| `0x1406db82d` | `0xc2` | 4 | `[rsp+0x20]` | `0x140077ff8` | `sub1` | `Randomize parameters` |
| `0x1406dba19` | `0xc6` | 8 | `[rsp+0x40]` | `0x140078110` | 诱饵 | — |

##### E.6.62.4 动作表：35 条 `MULE$.ST$.*` 明文

| # | 明文 | `add1` | `sub1` | `sub3` |
|---|---|---|---|---|
| 1 | `MULE$.ST$.Preset Management` | `0x140077b10` | — | — |
| 2 | `MULE$.ST$.Previous preset` | — | `0x140077b98` | — |
| 3 | `MULE$.ST$.Save preset` | — | — | `0x140077c10` |
| 4 | `MULE$.ST$.Quick search preset` | `0x140077c58` | — | — |
| 5 | `MULE$.ST$.Sound recording` | — | `0x140077cd8` | — |
| 6 | `MULE$.ST$.Temperament` | — | — | `0x140077d58` |
| 7 | `MULE$.ST$.Parameter freeze` | `0x140077d78` | `0x140077e40` | `0x140077df0` |
| 8 | `MULE$.ST$.Randomize parameters` | `0x140077f08` | `0x140077ff8` | `0x140077f98` |
| 9 | `MULE$.ST$.Show equalizer` | `0x1400780e8` | `0x1400781b0` | `0x140078160` |
| 10 | `MULE$.ST$.Show effects` | `0x140078278` | `0x140078340` | `0x1400782f0` |
| 11 | `MULE$.ST$.Show note effects` | `0x140078408` | `0x1400784d0` | `0x140078480` |
| 12 | `MULE$.ST$.Copy parameters` | `0x140078598` | `0x140078660` | `0x140078610` |
| 13 | `MULE$.ST$.Paste parameters` | `0x140078728` | `0x1400787f0` | `0x1400787a0` |
| 14 | `MULE$.ST$.Virtual keyboard` | `0x1400788b8` | `0x140078980` | `0x140078930` |
| 15 | `MULE$.ST$.Larger interface` | `0x140078a48` | `0x140078b10` | `0x140078ac0` |
| 16 | `MULE$.ST$.Smaller interface` | `0x140078bd8` | `0x140078ca0` | `0x140078c50` |
| 17 | `MULE$.ST$.Compact interface` | `0x140078d68` | `0x140078e30` | `0x140078de0` |
| 18 | `MULE$.ST$.Tall interface` | `0x140078ef8` | `0x140078fc0` | `0x140078f70` |
| 19 | `MULE$.ST$.Save window layout` | `0x1400794e8` | `0x1400795b0` | `0x140079560` |
| 20 | `MULE$.ST$.Restore saved window layout` | `0x140079678` | `0x140079768` | `0x140079708` |
| 21 | `MULE$.ST$.Note Edit` | `0x140079858` | `0x1400798f8` | `0x1400798b8` |
| 22 | `MULE$.ST$.Note Edit next parameter` | `0x140079998` | `0x140079a88` | `0x140079a28` |
| 23 | `MULE$.ST$.Note Edit previous parameter` | `0x140079b78` | `0x140079c90` | `0x140079c20` |
| 24 | `MULE$.ST$.Reload Preset` | `0x140079da8` | `0x140079e70` | `0x140079e20` |
| 25 | `MULE$.ST$.Undo` | `0x140079f38` | `0x140079fd8` | `0x140079f98` |
| 26 | `MULE$.ST$.Redo` | `0x14007a078` | `0x14007a118` | `0x14007a0d8` |
| 27 | `MULE$.ST$.A/B switch` | `0x14007a1b8` | `0x14007a258` | `0x14007a218` |
| 28 | `MULE$.ST$.A/B copy` | `0x14007a2f8` | `0x14007a398` | `0x14007a358` |
| 29 | `MULE$.ST$.About` | `0x14007a438` | `0x14007a4d8` | `0x14007a498` |
| 30 | `MULE$.ST$.Transpose +1 octave` | `0x14007a578` | `0x14007a640` | `0x14007a5f0` |
| 31 | `MULE$.ST$.Transpose -1 octave` | `0x14007a708` | `0x14007a7d0` | `0x14007a780` |
| 32 | `MULE$.ST$.Transpose +1 semitone` | `0x14007a898` | `0x14007a988` | `0x14007a928` |
| 33 | `MULE$.ST$.Transpose -1 semitone` | `0x14007aa78` | `0x14007ab68` | `0x14007ab08` |
| 34 | `MULE$.ST$.Reset tranposition` | `0x14007ac58` | `0x14007ad20` | `0x14007acd0` |
| 35 | `MULE$.ST$.Pick a random preset` | `0x14007b070` | `0x14007b160` | `0x14007b100` |

**与 §9.2 RT 黑板动作的对应**：`A/B switch`↔`ABSwitch`、`A/B copy`↔`ABCopy`、
`Undo`/`Redo`、`Randomize parameters`↔`Randomize`、
`Transpose ±1 octave/semitone`↔`Transpose{Next,Prev}{Octave,Semitone}`、
`Reset tranposition`↔`TransposeReset`、`Reload Preset`↔`LoadPreset`/`ResetPreset`。

##### E.6.62.5 动作记录结构（56 B，7 指针）

`0x14007b760` 起，步长 `0x38`，**连续 47 条**。

```
+0x00  void*  getter1        每动作不同
+0x08  void*  getter1        与 +0x00 相同
+0x10  void*  getter2        每动作不同
+0x18  void*  setter         每动作不同
+0x20  void*  FUN_140233510  ★ 所有 47 条共享
+0x28  void*  FUN_14022bd20  ★ 所有 47 条共享
+0x30  void*  vtable/handler 每动作不同（步长 0x80）
```

| # | `+0x00` | `+0x08` | `+0x10` | `+0x18` | `+0x20` | `+0x28` | `+0x30` |
|---|---|---|---|---|---|---|---|
| 0 | `0x1406d38e0` | `0x1406d38e0` | `0x1406d4290` | `0x1406d4dc0` | `0x140233510` | `0x14022bd20` | `0x1401e1558` |
| 1 | `0x1406d3c50` | `0x1406d3c50` | `0x1406d4a10` | `0x1406d4f50` | `0x140233510` | `0x14022bd20` | `0x1401e15d8` |
| 2 | `0x1406d3780` | `0x1406d3780` | `0x1406d4050` | `0x1406d4d10` | `0x140233510` | `0x14022bd20` | `0x1401e1658` |
| 3 | `0x1406d3900` | `0x1406d3900` | `0x1406d42a0` | `0x1406d4dd0` | `0x140233510` | `0x14022bd20` | `0x1401e16d8` |

##### E.6.62.6 `FUN_1406d84a0`（28768 B，6147 指令，`sub rsp, 0x37a0`）

| 函数 | 次数 | 语义 |
|---|---|---|
| `FUN_14022bf10` | 80 | vector 析构/清理 |
| `FUN_14128d7a4` | 49 | — |
| `FUN_141123ab0` | 48 | — |
| `FUN_1411ac260` | 48 | 链式转换 |
| `FUN_1406cfee0` | 45 | — |
| `FUN_14055afc0` | 45 | — |
| `FUN_1406cec40` | 43 | — |
| `FUN_1406d17a0` | 39 | — |
| `FUN_1406d04d0` | 35 | — |
| `FUN_14022c4f0` | 33 | — |
| `FUN_14023f1f0` | 33 | — |
| `FUN_14146e050` | 32 | `memmove` |
| **`FUN_1402333e0`** | **32** | **`Select9`** |
| `FUN_1402293e0` | 32 | — |
| `FUN_14023cac0` | 32 | `std::string::push_back` |
| `FUN_14022bc90` | 28 | — |
| `FUN_140225f50` | 16 | `operator new[]` |
| `FUN_14022bf90` | 16 | — |
| `FUN_14128be54` | 13 | — |
| `FUN_14023f220` | 12 | — |

##### E.6.62.7 新增常量

| VA / 值 | 语义 |
|---|---|
| `8 × (1 + ⌈(len+2)/8⌉)` | 记录槽大小公式 |
| `0x140077b10`–`0x14007b220` | 动作表加密记录区（`FUN_1406d84a0` 引用） |
| `0x14007b760` | 动作记录表起点（47 条 × 56 B） |
| `0x38` = 56 | 动作记录步长 |
| `0x80` = 128 | 动作记录 `+0x30` 指针的步长 |
| `0x37a0` = 14240 | `FUN_1406d84a0` 栈帧 |
| `0xbe` / `0xc2` / `0xc6` | `FUN_1406d84a0` 的 selector（`%10` = 0 / 4 / 8） |

##### E.6.62.8 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| 只有 `sub1`/`sub3` 两种解密器 | §E.6.61.1 | **共四种**：`add1`/`sub1`/`sub3`/`xor` |
| 每条明文存两份 | §E.6.61.2 | **三份** |
| 槽大小「组的属性」 | §E.6.61.3 | **是 `len` 的函数** |
| `FUN_1406d84a0` 候选全是运行时指针 | §E.6.61.4 | 同时引用静态加密表 |
| `Select9` 的 `rcx` 未读是「制造假象」 | §E.6.61.4 | `rcx` 对应第 10 条记录（诱饵） |

##### E.6.62.9 本轮未还原

- `0x140077b10`–`0x140077d58` 不规整槽间距的原因。
- `0x1406dba19`（selector `0xc6`）使用的解密器类型。
- 29 处 `lea r12,[0x140000000]` 的完整分布。
- `FUN_1406cfee0`×45 / `FUN_14055afc0`×45 / `FUN_1406cec40`×43 的语义。
- 动作表 47 条与 35 条明文的对应。
- 动作记录 `+0x00`/`+0x08` 重复指针的语义。
- `+0x30` 指针（步长 0x80）指向的对象原型结构。
- `FUN_140233510` / `FUN_14022bd20` 的完整语义。
- `MULE$.ST$` 命名空间的完整层次。
- `xor` 变体是否有运行时触发点。

---

## E.6.63 第二十三轮：全 `.text` 加密表普查 + 授权/激活字符串表 + 序列号格式模板

> 详见附录 G §3.23 与主文档 §7.23。

##### E.6.63.1 普查判据与规模

**判据**：候选起点（被 `rip` 引用）+ `slot = 8×(1+⌈(len+2)/8⌉)` 步进 + 链长 `≥ 4` +
至少 1 条三解码可读 + 被引用比例 `≥ 50%` + 相邻链（间距 `≤ 0x40`）合并。

**规模**：`rip` 相对引用目标 **5,429,187** 个 → 合格链 **160** 条 → **22 个区域**。

##### E.6.63.2 22 个加密表区域

| # | 区域 | 大小 | 记录 | 可读 | 宿主 |
|---|---|---|---|---|---|
| 1 | `0x140015d58`–`0x140015dd8` | 0x80 | 4 | 2 | `FUN_1402347a0`, `FUN_14023cf80` |
| 2 | `0x1400162d0`–`0x140016370` | 0xa0 | 5 | 1 | `FUN_1402347a0` |
| 3 | `0x140016410`–`0x140016790` | 0x380 | 22 | 3 | `FUN_1402347a0` |
| 4 | `0x14003a208`–`0x14003a300` | 0xf8 | 12 | 4 | `FUN_1403b4f70` |
| 5 | `0x140046ac0`–`0x140046b40` | 0x80 | 5 | 2 | `FUN_140404480` |
| 6 | `0x1400508b8`–`0x140050e60` | 0x5a8 | 40 | — | `FUN_1404ab4a0`, `FUN_1404b7640` |
| 7 | `0x140056d08`–`0x140056df8` | 0xf0 | 9 | 3 | `FUN_1404ed4d0` |
| 8 | `0x140056e48`–`0x140056ed8` | 0x90 | 5 | 1 | `FUN_1404ef8b0` |
| 9 | `0x14005b5e8`–`0x14005b660` | 0x78 | 5 | 3 | `FUN_1404ff9f0`, `FUN_14052a770` |
| 10 | `0x14005b918`–`0x14005b9d8` | 0xc0 | 5 | 2 | `FUN_1404f9470`, `FUN_14050b5a0`, `FUN_14051b190` |
| 11 | `0x140064b20`–`0x140064c30` | 0x110 | 6 | 1 | — |
| 12 | `0x140065d70`–`0x140065e18` | 0xa8 | 4 | 1 | `FUN_1405bae70` |
| 13 | `0x140066c10`–`0x140066d20` | 0x110 | 10 | 2 | `FUN_1405b70a0`, `FUN_1405c29a0` |
| 14 | `0x14006b5b8`–`0x14006b670` | 0xb8 | 5 | 1 | `FUN_140623df0`, `FUN_14063b4c0` |
| 15 | `0x14006bce8`–`0x14006bde8` | 0x100 | 8 | 2 | — |
| 16 | `0x14006e888`–`0x14006e968` | 0xe0 | 9 | 2 | `FUN_140661bb0` |
| 17 | `0x1400779b8`–`0x140077a28` | 0x70 | 6 | 1 | `FUN_1406d0500` |
| 18 | `0x14007ee80`–`0x14007eec8` | 0x48 | 4 | 1 | `FUN_140743700`, `FUN_140775ac0` |
| 19 | `0x14007ef10`–`0x14007f050` | 0x140 | 10 | 3 | — |
| 20 | `0x14007f4b0`–`0x14007fa00` | 0x550 | 30 | 9 | `FUN_140e3c19a` |
| 21 | `0x14007fd20`–`0x14007fe58` | 0x138 | 11 | 4 | `FUN_1404fb370` |
| 22 | `0x14016f888`–`0x14016f8d8` | 0x50 | 4 | 1 | — |

**★ `0x140077b10`–`0x14007b220`（动作表）未列入** —— 起始区槽间距不规整，链验证未通过。

##### E.6.63.3 授权/激活字符串表（三编码配对）

| 明文 | `add1` | `sub3` | `sub1` |
|---|---|---|---|
| `First activation of Pianoteq` | `0x140016440` | `0x1400164b8` | `0x140016508` |
| `Your key file too old, you need to re-activate.` | `0x14007f4b0` | `0x14007f570` | `0x14007f5f0` |
| `Wrong key file format` | `0x14007f730` | `0x14007f790` | `0x14007f7d0` |
| `Your licence has expired` | `0x14007f870` | `0x14007f8e8` | `0x14007f938` |
| `Invalid Key File` | `0x14007ef10` | `0x14007ef70` | `0x14007efb0` |
| `Error #623` | `0x14007fd20` | `0x14007fd68` | `0x14007fd98` |
| `Product mismatch, this activation key is not a Pianoteq key` | `0x14007fe10` | — | — |
| `activation_request` | `0x140056e48` | `0x14006bd08` | `0x14006bd48` |
| `Authorized` | `0x14006e8e8` | — | — |
| `%{COMPUTER_NAME}` | — | `0x140015d58` | — |
| `%{PRODUCT_NAME}` | — | — | `0x140015d98` |
| `need_flavour_selection` | `0x140016338` | — | — |
| `PTQPRO` | `0x14007ee80` | `0x140056d80` | — |
| `PTQSTAGE` | — | — | `0x1400779b8` |
| `&product=pianoteq_standard` | — | — | `0x140056d58` |
| `XXXXX-XXXXX-XXXXX-XXXXX` | — | — | `0x140066c60` |
| `MDRT_ACTIVATION_NEW` | — | `0x1400161b8` | — |

##### E.6.63.4 序列号格式模板 —— Base32 格式的独立确证

**记录 `0x140066c60`**（`len=23`，`sub1`）⟹ `"XXXXX-XXXXX-XXXXX-XXXXX"`

```
位置:  0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22
字符:  X X X X X - X X X X X  -  X  X  X  X  X  -  X  X  X  X  X
组:    └── 组 1 ──┘ └── 组 2 ──┘  └── 组 3 ──┘  └── 组 4 ──┘
r:     0 1 2 3 4 5 0 1 2 3 4  5  0  1  2  3  4  5  0  1  2  3  4
       └─── 载荷 ───┘ └─── 载荷 ───┘  └─── 载荷 ───┘  └载荷┘└─ 校验 ─┘
```

| 统计 | 值 |
|---|---|
| 总字符 | 23 |
| 载荷字符 | 16（组 1–3 各 5 + 组 4 第 1 个） |
| 校验字符 | 4（组 4 的第 2–5 个） |
| 分隔符 `-` | 3（全局位置 5 / 11 / 17） |
| 载荷比特 | 16 × 5 = 80 bit |

**§3.19 规则验证**：「23 字符」✓ / 「3 组 × 6 + 5」✓ / 「`r<4` 载荷」✓ /
「`r=4` 校验」✓ / 「`r=5` 必须 `'-'`」✓ / 「16 载荷 + 4 校验 + 3 分隔符」✓ /
「有效载荷 80 bit」✓。

**★ 精确化**：`r` 是**组内索引**（0..5）。载荷的组内索引集合 =
`{0,1,2,3}`（组 1–3）∪ `{0}`（组 4）；校验 = `{4}`（组 1–3）∪ `{1,2,3,4}`（组 4）。
**等价全局表述**：分隔符固定在位置 5/11/17；校验固定在位置 19–22；其余 16 位置是载荷。

##### E.6.63.5 其它新增明文

| 明文 | 记录 | 编码 | 宿主 | 语义 |
|---|---|---|---|---|
| `Steinway D` | `0x14003a240` | `sub1` | `FUN_1403b4f70` | 乐器模型名 |
| `antpetrof` | `0x14003a280` | `add1` | `FUN_1403b4f70` | 乐器模型名 |
| `modelb` | `0x14003a258` | `sub3` | `FUN_1403b4f70` | 模型 B |
| `bounce_wav` | `0x140046b28` | `sub1` | `FUN_140404480` | 音频导出 |
| `win:kbdcalib` | `0x140046ac0` | `sub3` | `FUN_140404480` | 键盘力度校准 |
| `troubleshoot_bt` | `0x14005b918` | `sub1` | `FUN_1404f9470` 等 | 故障排查 |
| `ballon-clear-prefs-done` | `0x14005b9b0` | `sub1` | `FUN_1404f9470` 等 | 首选项清除 |
| `</font></p><br/>` | `0x140065db0` | `sub1` | `FUN_1405bae70` | HTML 片段 |
| `instrument_info_balloon` | `0x14006e940` | `sub3` | `FUN_140661bb0` | 乐器信息气泡 |
| ` (NFR)` | `0x14005b638` | `sub3` | `FUN_14052a770` | NFR 版本标识 |
| `00003-0000D` / `mmmmdvmmmm1` | `0x14005b648` | `add1` / `sub3` | `FUN_14052a770` | NFR 序列号 |

**★ `0x14005b648` 是「同一记录两种编码都可读」实例** ⟹ 判据须结合宿主上下文。

##### E.6.63.6 诱饵比例统计

| 区域 | 记录 | 可读 | 诱饵 | 诱饵率 |
|---|---|---|---|---|
| `0x140016410`–`0x140016790` | 22 | 3 | 19 | **86%** |
| `0x1400509c8`–`0x140050a88` | 9 | 2 | 7 | 78% |
| `0x14006bce8`–`0x14006bde8` | 8 | 2 | 6 | 75% |
| `0x14007f4b0`–`0x14007fa00` | 30 | 9 | 21 | 70% |
| `0x14007ef10`–`0x14007f050` | 10 | 3 | 7 | 70% |
| `0x140077d78`–`0x140077ee0` | 10 | 3 | 7 | 70% |
| `0x14003a208`–`0x14003a300` | 12 | 4 | 8 | 67% |
| `0x14007fd20`–`0x14007fe58` | 11 | 4 | 7 | 64% |

**【推测】** 诱饵率随区域重要性递增 —— 授权区域最高（86%）。

##### E.6.63.7 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x140066c60` | 序列号格式模板 `XXXXX-XXXXX-XXXXX-XXXXX`（`sub1`） |
| `0x140016440` | `First activation of Pianoteq` 的 `add1` 编码（补齐三编码） |
| `0x140016410`–`0x140016790` | 激活字符串表（22 条，诱饵率 86%） |
| `0x14003a208`–`0x14003a300` | 钢琴型号注册表（12 条） |
| `0x14007f4b0`–`0x14007fa00` | 授权错误诊断表（30 条，9 条可读） |
| 位置 5 / 11 / 17 | 序列号分隔符 `-` 的固定全局位置 |
| 位置 19–22 | 序列号校验字符的固定全局位置 |

##### E.6.63.8 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| `First activation of Pianoteq` 只有两份编码 | §E.6.62 | **三份** —— `add1` = `0x140016440` |
| 加密表只有 `0x140050900`–`0x140050e60` 与 `0x140077b10`–`0x14007b220` | §E.6.60–§E.6.62 | **共 22 个区域** |
| `0x14007ef70` / `0x14007fd68` / `0x14006bd08` 是「扫描假阳性」 | §E.6.60 脚注 | **真实记录** —— 三编码配对完整 |
| §3.19 的 `r<4/r=4/r=5` 表述 | §E.6.60 | `r` 是**组内索引**；精确表述见 §E.6.63.4 |
| 「23 字符 = 3 组 × 6 + 5」 | §E.6.60 | 前 3 组各 6 字符（含末尾 `-`）+ 第 4 组 5 字符 |

##### E.6.63.9 本轮未还原

- 区域 11 / 15 / 19 / 22 的宿主函数（引用点落在非函数区）。
- `FUN_140e3c19a`（区域 20 宿主）的语义。
- `FUN_1404fb370`（区域 21 宿主）的语义。
- `FUN_1405bae70`（区域 12 宿主，HTML 片段）的语义。
- `FUN_1404ef8b0`（区域 8 宿主，`activation_request`）的语义。
- `0x14003a208`–`0x14003a300` 乐器型号表的完整条目。
- `0x140077b10`–`0x140077d58` 不规整槽间距的成因。
- 22 个区域之外的孤立单记录加密串（链长 `< 4` 被判据排除）。
- 授权错误码完整集合（`Error #623` 之外）。
- `%{...}` 占位符完整集合与替换逻辑。

---

## E.6.64 第二十四轮：乐器型号表 + 解密器变体族 + 两种表结构

> 详见附录 G §3.24 与主文档 §7.24。

##### E.6.64.1 乐器型号表完整破译

区域 `0x14003a208`–`0x14003a300`（0xF8 B，12 条记录，宿主 `FUN_1403b4f70`）：

| 记录 | `len` | 变体 | 公式 | 明文 |
|---|---|---|---|---|
| `0x14003a240` | 10 | `sub1` | `data − key` | `Steinway D` |
| `0x14003a258` | 6 | `sub3` | `3·(data − key)` | `modelb` |
| `0x14003a268` | 10 | `sub5` | `5·data − key` | `Steinway B` |
| `0x14003a280` | 9 | `add1` | `~data + key` | `antpetrof` |
| `0x14003a2a8` | 9 | `add3` | `data + 3·key` | `bluethner` |
| `0x14003a2d8` | 5 | `xor` | `data ^ key` | `bosen` |
| `0x14003a2e8` | 12 | `sub3` | `3·(data − key)` | `Bösendorfer`（Latin-1，`ö`=`0xF6`） |

**诱饵 5 条**：`0x14003a208`(len 8)、`0x14003a220`(len 6)、`0x14003a230`(len 2)、
`0x14003a298`(len 6)、`0x14003a2c0`(len 9)。全域搜索（`a ∈ {1,3,…,63}` ×
`b ∈ {±1,…,±63,0}` × `c ∈ {0,1,128,255}` × key 偏移 0–3 = 每条 8,448 变体）无解。

**命名两类**：内部 id（`modelb`/`antpetrof`/`bosen`/`bluethner`）vs
显示名（`Steinway D`/`Steinway B`/`Bösendorfer`）。

##### E.6.64.2 解密器变体族（9 种已确证）

**统一形式**：`b = (T(data[i]) ⊕ M·key[i&3] + c) mod 256`

| 变体 | `T` | `⊕` | `M` | `c` | 公式 | 实例 |
|---|---|---|---|---|---|---|
| `sub1` | id | `−` | 1 | 0 | `data − key` | `Steinway D` |
| `sub3` | id | `−` | 3 | 0 | `3·(data − key)` | `modelb`、`Bösendorfer` |
| `sub5` | id | `−` | 5 | 0 | `5·data − key` | `Steinway B` |
| `add1` | not | `+` | 1 | −1 | `~data + key` | `antpetrof` |
| `add2` | id | `+` | 2 | 0 | `data + 2·key` | （宿主循环） |
| `add3` | id | `+` | 3 | 0 | `data + 3·key` | `bluethner` |
| `add4` | id | `+` | 4 | 0 | `data + 4·key` | （宿主循环） |
| `add7` | id | `+` | 7 | 0 | `data + 7·key` | （宿主循环） |
| `xor` | id | `^` | 1 | 0 | `data ^ key` | `bosen`、`activation_request` |

**变体池笛卡尔积**：`T ∈ {id, not}`(2) × `M ∈ {1,2,3,4,5,7}`(6) × `⊕ ∈ {+,−,^}`(3) = **36 种**。

**系数编译器痕迹**（全 `.text`）：

| 指令 | 计数 |
|---|---|
| `imul r32, r32, 3`（`6b c? 03`） | 25 |
| `imul r32, r32, 5`（`6b c? 05`） | 12 |
| `imul r32, r32, 7`（`6b c? 07`） | 27 |
| `shl r8, imm8`（`c0 e?`） | 183 |
| `add r8, r8`（`00 c0`） | 9452 |
| `not r8`（`f6 d?`） | 380 |

**编译器策略**：系数是 2 的幂用移位（2=`add al,al`、4=`shl al,2`、8=`shl al,3`），
其它用 `imul`（3/5/7）。

##### E.6.64.3 `FUN_1403b4f70` 的 5 个内联解密循环

函数 0x1000 B，1015 条指令，20 处图像基址加载
（`lea r15/rcx/rdx/r8, [0x140000000]` @ `0x1403b4fdf`、`0x1403b5025`、`0x1403b50ed`、
`0x1403b521d`、`0x1403b523a`、`0x1403b5355`、`0x1403b544f`、`0x1403b548d`、
`0x1403b55c7`、`0x1403b56db`、`0x1403b5737`、`0x1403b57f3`、`0x1403b5947`、
`0x1403b5a86`、`0x1403b5ae3`、`0x1403b5ba6`、`0x1403b5cf5`、`0x1403b5e06`、
`0x1403b5e5a`、`0x1403b5ee9`）。

| 地址 | 指令 | 变体 |
|---|---|---|
| `0x1403b50f4` | `xor r15b, [rax+rcx+0x3a20a]` | `xor` ⟹ 记录 `0x14003a208` 的 `key[0]` |
| `0x1403b549c` | `imul ecx, eax, 7` | `add7` |
| `0x1403b549f` | `add r15b, cl` | 组合 |
| `0x1403b5839` | `add al, al` | `add2` |
| `0x1403b583b` | `add sil, al` | 组合 |
| `0x1403b597d` | `shl al, 2` | `add4` |
| `0x1403b5980` | `add sil, al` | 组合 |
| `0x1403b5be1` | `not sil` | `add1` |
| `0x1403b5d27` | `xor r15b, [rax+rdx+0x3a29a]` | `xor` ⟹ 记录 `0x14003a298` 的 `key[0]` |
| `0x1403b5f2a` | `add al, al` | `add2` |
| `0x1403b5f2c` | `add cl, al` | 组合 |
| `0x1403b5f2e` | `add r14b, cl` | 组合 |

**`xor` 的 key 引用**：`0x14003a20a` = 记录 `0x14003a208 + 2` = `key[0]`；
`0x14003a29a` = 记录 `0x14003a298 + 2` = `key[0]`。
**⟹ `xor` 直接从内存读 key**，与 `sub1`/`sub3` 的「先读 data 再运算」形态不同。

##### E.6.64.4 两种表结构

| 结构 | 特征 | 实例 |
|---|---|---|
| **A 型（多编码）** | 同一明文存 3 份（`add1`/`sub1`/`sub3`），配 `Select9` 打散 | 授权表 `0x140016410`、`0x14007f4b0`、`0x14007ef10`、动作表 `0x140077d78`、参数表 `0x1400508b8` |
| **B 型（单编码 + 变体轮换）** | 每条明文只存 1 份，用变体池中的解密器；相邻记录变体不同 | **乐器型号表 `0x14003a208`–`0x14003a300`** |

**A 型验证**（明文完全相同）：

| 明文 | `add1` | `sub3` | `sub1` |
|---|---|---|---|
| `Invalid Key File` | `0x14007ef10` | `0x14007ef70` | `0x14007efb0` |
| `First activation of Pianoteq` | `0x140016440` | `0x1400164b8` | `0x140016508` |
| `Your licence has expired` | `0x14007f870` | `0x14007f8e8` | `0x14007f938` |

**B 型验证**（7 条记录明文各不相同）：
`Steinway D`(sub1) → `modelb`(sub3) → `Steinway B`(sub5) → `antpetrof`(add1) →
`bluethner`(add3) → `bosen`(xor) → `Bösendorfer`(sub3)。

##### E.6.64.5 乐器注册表指针表

`0x14003a300` 起，60 项（8 B/项），26 个去重值：

| 指针 | 次数 | 备注 |
|---|---|---|
| **`FUN_140229960`** | **33 / 60（55%）** | 默认/空 handler |
| `FUN_1402b4180` | 3 | — |
| `FUN_1401bdc48` | 1 | — |
| `FUN_1403a7bb0` | 1 | — |
| `FUN_1412f1ce0` | 1 | — |
| `FUN_1412f1078` | 1 | — |
| `FUN_14130cbb0` | 1 | — |
| `FUN_14130fc08` | 1 | — |

前 16 项：`1401bdc48 1403a7bb0 140229960 ×7 1412f1ce0 1412f1078 14130cbb0 14130fc08 140229960 1412aac38 140229960`

**【推导】** 60 项指针 + 7 条型号名 + 5 条诱饵 ⟹ 型号条目数组
{型号名（加密）、handler 指针、参数}。`FUN_140229960` 占 55% ⟹ 多数型号共享默认 handler。

##### E.6.64.6 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x14003a268` | `Steinway B`（`sub5` 变体） |
| `0x14003a2a8` | `bluethner`（`add3` 变体） |
| `0x14003a2d8` | `bosen`（`xor` 变体） |
| `0x14003a2e8` | `Bösendorfer`（`sub3`，Latin-1 `0xF6`=`ö`） |
| `0x14003a300` | 乐器注册表函数指针表（60 项） |
| `0x140229960` | 默认 handler（33/60 引用） |
| `0x1403b50f4` | `xor` 解密循环（记录 `0x14003a208`） |
| `0x1403b549c` | `imul ecx, eax, 7`（`add7` 系数） |
| `0x1403b5839` | `add al, al`（`add2` 系数） |
| `0x1403b597d` | `shl al, 2`（`add4` 系数） |
| `0x1403b5be1` | `not sil`（`add1` 核心） |
| `0x1403b5d27` | `xor` 解密循环（记录 `0x14003a298`） |
| `0xF6` | Latin-1 的 `ö` |

##### E.6.64.7 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| 只有四种解密器 | §E.6.62 | **变体族** —— 已确证 9 种，理论上限 36 种 |
| `xor` 只用于路径 B | §E.6.62 | **错误** —— `xor` 是常规变体（`bosen` @ `0x14003a2d8`） |
| `xor` 用 `key2 @ 0x140066cea` | §E.6.62 | **部分正确** —— 常规 `xor` 用记录自带的 `key[i&3]` |
| `xor` 无运行时触发点 | §E.6.62 | **错误** —— `FUN_1403b4f70` 有两处 `xor` 循环 |
| 每条明文存三份 | §E.6.62 / §E.6.63 | **分 A/B 两型** —— B 型（乐器表）只存一份 + 变体轮换 |
| 解密器是四个固定形式 | §E.6.62 | **仿射/位运算族** `b = T(data) ⊕ M·key + c` |
| `FUN_1403b4f70` 语义未还原 | §E.6.63 | **部分还原** —— 5 个解密循环 + 60 项指针表 |
| 诱饵「格式完全相同」 | §E.6.62 | 补充：诱饵 `len` 分布与真实记录重叠 ⟹ `len` 无法筛除 |
| `0x14003a208`–`0x14003a300` 有 8 条诱饵 | §E.6.63 | **5 条诱饵 + 7 条真实**（共 12 条） |

##### E.6.64.8 本轮未还原

- 5 条诱饵（`0x14003a208`/`0x14003a220`/`0x14003a230`/`0x14003a298`/`0x14003a2c0`）
  —— 是否存在未识别的变体（key 轮换步长 ≠ 1、`len` 字段异或）。
- `0x14003a300` 的 60 项指针表与 7 条型号名的对应关系。
- `FUN_140229960`（默认 handler）的语义。
- 变体池完整清单（已确证 9 种，理论 36 种）。
- `imul r,r,3`×25 / `imul r,r,5`×12 / `imul r,r,7`×27 中多少属于解密循环。
- B 型表是否还有其它实例（需重扫 22 个区域）。
- `0x14003a230`（len=2）是否为 2 字符型号 ID（如 `D4`、`K2`、`U4`）。
- 型号名用 Latin-1 而 i18n 用 UTF-8 的历史原因。
- 60 项指针表中 26 个 handler 的语义。

---

## E.6.65 第二十五轮：六编码确证 + 动作名 TAB 格式 + 两种槽规则 + 参数表字段名

> 详见附录 G §3.25 与主文档 §7.25。

##### E.6.65.1 六编码确证（12 条明文 × 6 = 72 条记录）

**编码顺序固定**：`add1` → `sub5` → `sub3` → `xor` → `sub1` → `add3`

| 明文 | `add1` | `sub5` | `sub3` | `xor` | `sub1` | `add3` |
|---|---|---|---|---|---|---|
| `First activation of Pianoteq` | `0x140016440` | `0x140016490` | `0x1400164b8` | `0x1400164e0` | `0x140016508` | `0x140016558` |
| `collection` | `0x1400509b0` | `0x1400509e0` | `0x1400509f8` | `0x140050a10` | `0x140050a28` | `0x140050a58` |
| `license` | `0x140050aa0` | `0x140050ad0` | `0x140050ae8` | `0x140050b00` | `0x140050b18` | `0x140050b48` |
| `license_status` | `0x140050b90` | `0x140050bc0` | `0x140050bd8` | `0x140050bf0` | `0x140050c08` | `0x140050c38` |
| `ok` | `0x140050c80` | `0x140050ca0` | `0x140050cb0` | `0x140050cc0` | `0x140050cd0` | `0x140050cf0` |
| `demo` | `0x140050d20` | `0x140050d40` | `0x140050d50` | `0x140050d60` | `0x140050d70` | `0x140050d90` |
| `activation_request` | `0x140056e48` | `0x14006bce8` | `0x14006bd08` | `0x14006bd28` | `0x14006bd48` | `0x14006bd88` |
| `Invalid Key File` | `0x14007ef10` | `0x14007ef50` | `0x14007ef70` | `0x14007ef90` | `0x14007efb0` | `0x14007eff0` |
| `Your key file too old, you need to re-activate.` | `0x14007f4b0` | `0x14007f530` | `0x14007f570` | `0x14007f5b0` | `0x14007f5f0` | `0x14007f670` |
| `Wrong key file format` | `0x14007f730` | `0x14007f770` | `0x14007f790` | `0x14007f7b0` | `0x14007f7d0` | `0x14007f810` |
| `Your licence has expired` | `0x14007f870` | `0x14007f8c0` | `0x14007f8e8` | `0x14007f910` | `0x14007f938` | `0x14007f988` |
| `Error #623` | `0x14007fd20` | `0x14007fd50` | `0x14007fd68` | `0x14007fd80` | `0x14007fd98` | `0x14007fdc8` |

**六种编码公式**：

| 编码 | 公式 |
|---|---|
| `add1` | `~data + key` |
| `sub5` | `5·data − key` |
| `sub3` | `3·(data − key)` |
| `xor` | `data ^ key` |
| `sub1` | `data − key` |
| `add3` | `data + 3·key` |

**编码数不足 6 的明文**：

| 明文 | 编码数 | 已有 |
|---|---|---|
| `serial` | 3 | `sub3` `0x140050dc0` / `sub1` `0x140050dd0` / `add3` `0x140050de0` |
| `Invalid serial.` | 2 | `sub3` `0x140050e00` / `sub1` `0x140050e20` |
| `PTQPRO` | 3 | `sub3` `0x140056d80` / `add1` `0x14007ee80` / `add3` `0x14007ee90` |
| `file` | 2 | `add1` `0x1400508f8` / `sub3` `0x140050908` |
| `class` | 2 | `xor` `0x140050990` / `add3` `0x1400509a0` |
| `PTQSTD` | 2 | `add3` `0x140056d48` / `sub5` `0x1400779e0` |
| `PTQSTAGE` | 2 | `sub1` `0x1400779b8` / `sub5` `0x14007eeb0` |
| `%{PRODUCT_NAME}` | 2 | `sub1` `0x140015d98` / `add3` `0x14006b5b8` |

##### E.6.65.2 动作名 TAB 格式（系统性误读的纠正）

**`0x140077d78`（`add1`，`len=27`）实测**：

```
字节: 40 4d 55 4c 45 24 09 53 54 24 09 50 61 72 61 6d 65 74 65 72 20 66 72 65 65 7a 65
字符: @  M  U  L  E  $  TAB S  T  $  TAB P  a  r  a  m  e  t  e  r     f  r  e  e  z  e
```

**真实明文**：`@MULE$\tST$\tParameter freeze`（27 字节）

**§E.6.62.4 的两处错误**：

| 错误 | 实际 |
|---|---|
| 缺少 `@` 前缀 | 明文以 `@`（`0x40`）开头 |
| 分隔符记为 `.` | 分隔符是 **TAB（`0x09`）** |

**误读成因**：`pr()` 用 `chr(c) if 32<=c<127 else '.'`，TAB（0x09 < 32）显示为 `.`。

**连锁后果**：判据 `ok()` 要求 `all(32<=c<127)` ⟹ 含 TAB 的明文全被判为不可读 ⟹
动作表在第二十三、二十四轮全域扫描中被系统性排除。

**修正判据**：`ok()` 应接受 `0x09`（TAB）、`0x0A`（LF）、`0x0D`（CR）。

##### E.6.65.3 动作表两段结构

**段 1**（`0x140077b10`–`0x140077d78`，6 个动作，B 型，编码 `add1`/`sub1`/`sub3` 轮换）：

| 记录 | 编码 | 明文 |
|---|---|---|
| `0x140077b10` | `add1` | `@MULE$\tST$\tPreset Management` |
| `0x140077b98` | `sub1` | `@MULE$\tST$\tPrevious preset` |
| `0x140077c10` | `sub3` | `@MULE$\tST$\tSave preset` |
| `0x140077c58` | `add1` | `@MULE$\tST$\tQuick search preset` |
| `0x140077cd8` | `sub1` | `@MULE$\tST$\tSound recording` |
| `0x140077d58` | `sub3` | `@MULE$\tST$\tTemperament` |

记录间距不规则：`0x88` / `0x78` / `0x48` / `0x80` / `0x80` / `0x20`。

**段 2**（`0x140077d78`–`0x14007b220`，29 个动作，A 型，每动作 10 条，固定 40 B）：

| 索引 | 偏移 | 编码 |
|---|---|---|
| 0 | `+0x00` | `add1` |
| 1 | `+0x08` | 诱饵 |
| 2 | `+0x10` | 诱饵 |
| 3 | `+0x18` | `sub3` |
| 4 | `+0x20` | 诱饵 |
| 5 | `+0x28` | `sub1` |
| 6–9 | `+0x30`–`+0x48` | 诱饵 |

**三组验证**：

| 动作 | `add1` | `sub3` | `sub1` |
|---|---|---|---|
| `Parameter freeze` | `0x140077d78` | `0x140077df0` | `0x140077e40` |
| `Randomize parameters` | `0x140077f08` | `0x140077f98` | `0x140077ff8` |
| `Show equalizer` | `0x1400780e8` | `0x140078160` | `0x1400781b0` |

**段 1（6）+ 段 2（29）= 35 个动作** ✓

**段 2 诱饵 `len` 字段异常**：`0x140077f30` `len=0`、`0x140077f58` `len=48000`
⟹ 诱饵 `len` 是随机填充，步长必须用固定 40 B。

##### E.6.65.4 两种槽规则

| 规则 | 公式 | 适用区域 |
|---|---|---|
| **变长槽** | `slot = 8 × (1 + ⌈(len + 2)/8⌉)` | 授权表、参数表、乐器表、动作表段 1 |
| **固定 40 B 槽** | `slot = 0x28`（与 `len` 无关） | **动作表段 2** `0x140077d78`–`0x14007b220` |

**固定槽验证**：`len=25`→8+25=33→40（7 B 填充）；`len=27`→35→40（5 B）；
`len=31`→39→40（1 B）。

**【推导】** 段 2 用固定槽是因为 `Select9` 的 `sel % 10` 需直接索引 ——
固定步长使 `base + (sel % 10) × 0x28` 可直接寻址。

##### E.6.65.5 参数表字段名（预设文件格式）

区域 `0x1400508b8`–`0x140050e60`（71 条记录，61 条可读）：

| 明文 | 编码 | 记录 |
|---|---|---|
| `name` | `xor` | `0x1400508c8` |
| `bank` | `sub5` | `0x1400508d8` |
| `file` | `add1`/`sub3` | `0x1400508f8`/`0x140050908` |
| `(builtin)` | `sub5` | `0x140050918` |
| `comment` | `add3` | `0x140050948` |
| `author` | `sub1` | `0x140050960` |
| `class` | `xor`/`add3` | `0x140050990`/`0x1400509a0` |
| `collection` | ×6 | `0x1400509b0`–`0x140050a58` |
| `license` | ×6 | `0x140050aa0`–`0x140050b48` |
| `license_status` | ×6 | `0x140050b90`–`0x140050c38` |
| `ok` | ×6 | `0x140050c80`–`0x140050cf0` |
| `demo` | ×6 | `0x140050d20`–`0x140050d90` |
| `serial` | ×3 | `0x140050dc0`/`dd0`/`de0` |
| `Invalid serial.` | ×2 | `0x140050e00`/`e20` |

**★ `.ptq` 预设文件格式字段名集合** = {`name`, `bank`, `file`, `comment`, `author`,
`class`, `collection`, `license`, `license_status`, `ok`, `demo`, `serial`}。

**★ 参数表每组 8 条记录（6 真实 + 2 诱饵）** ⟹ 与动作表段 2 的 10 条不同。

##### E.6.65.6 其它新明文

| 明文 | 记录 | 编码 | 语义 |
|---|---|---|---|
| `need_user_account` | `0x140016318` | `sub5` | 激活流程步骤 |
| `need_flavour_selection` | `0x140016338` | `add1` | 激活流程步骤 |
| `win:options` | `0x140046b10` | `add3` | Windows 选项 |
| `PTQSTD` | `0x140056d48` | `add3` | 版本标识（标准版） |
| `&product=guitarteq` | `0x140056dc0` | `add3` | 激活服务器产品参数 |
| `&product=other` | `0x140056de0` | `xor` | 激活服务器产品参数 |
| `midi_learn` | `0x140056ea0` | `xor` | GUI 元素 id |
| `param_edit_popup` | `0x140056eb8` | `sub5` | GUI 元素 id |
| `hwname_lbl` | `0x140066cb0` | `add3` | 硬件名标签 |
| `hwname` | `0x140066cd8` | `add3` | 硬件名 |
| `Instrument Pack` | `0x14006e888` | `sub5` | 乐器包 UI |
| `Free` | `0x14006e8a8` | `add3` | 授权状态值 |
| `License` | `0x14006e8b8` | `xor` | 授权 UI |
| `{} (status: {})` | `0x14006e910` | `sub5` | 格式串（两个占位符） |
| ` Stage` | `0x1400779d0` | `xor` | 版本后缀 |
| `PTQSTAGE` | `0x14007eeb0` | `sub5` | 版本标识（Stage 版） |

**三个产品线**：`&product=pianoteq_standard`（`PTQSTD`）/ `&product=guitarteq`（GuitarTeq）/
`&product=other`。

**三个版本标识**：`PTQSTD` / `PTQPRO` / `PTQSTAGE`。

**授权状态值域**：`ok` / `demo` / `Free` / `Authorized` / `Stage`。

**两套占位符机制**：`%{COMPUTER_NAME}` / `%{PRODUCT_NAME}`（`%{...}` 风格）
与 `{} (status: {})`（fmt 风格）。

##### E.6.65.7 编码池修正

**编码池** = **`{add1, sub1, sub3, sub5, add3, xor}`**（6 种）。

- **A 型**：每条明文存全部 6 份（顺序 `add1`→`sub5`→`sub3`→`xor`→`sub1`→`add3`）
- **B 型**：每条明文存 1 份（从 6 种中选）

**B 型实例**（乐器表）：`sub1` / `sub3` / `sub5` / `add1` / `add3` / `xor` / `sub3`
⟹ 与 A 型编码集**完全重合**。

**`FUN_1403b4f70` 的 `add2`/`add4`/`add7` 循环**（`imul ecx,eax,7` / `add al,al` / `shl al,2`）
—— 可能用于诱饵生成（编码池外的系数），或属其它子系统。

##### E.6.65.8 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x1400508c8` | 预设字段 `name`（`xor`） |
| `0x1400508d8` | 预设字段 `bank`（`sub5`） |
| `0x140050918` | 预设字段 `(builtin)`（`sub5`） |
| `0x140050948` | 预设字段 `comment`（`add3`） |
| `0x140050960` | 预设字段 `author`（`sub1`） |
| `0x140056dc0` | `&product=guitarteq`（`add3`） |
| `0x140056de0` | `&product=other`（`xor`） |
| `0x14006e910` | 格式串 `{} (status: {})`（`sub5`） |
| `0x28` = 40 | 动作表段 2 的固定槽大小 |
| `0x09` = TAB | 动作名分隔符 |
| `0x40` = `@` | 动作名前缀 |
| `{add1,sub1,sub3,sub5,add3,xor}` | 编码池（6 种） |

##### E.6.65.9 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| 每条明文存三份 | §E.6.62 / §E.6.63 | **六份** |
| 只有三种编码 | §E.6.62 | **六种**（A 型固定集） |
| 动作名是 `MULE$.ST$.*` | §E.6.62.4 | **`@MULE$<TAB>ST$<TAB><名称>`** |
| 动作名分隔符是 `.` | §E.6.62.4 | **TAB（0x09）** |
| 槽规则只有变长槽 | §E.6.62.2 | **两种** —— 变长槽 + 固定 40 B 槽 |
| 动作表「每组 10 条」全表成立 | §E.6.62.3 | **仅段 2** |
| 动作表起始区「成因未明」 | §E.6.62.9 / §E.6.63.9 | **成因已明** —— 段 1 变长槽 + 每动作 1 条 |
| 变体池 36 种 | §E.6.64.2 | **修正** —— 明文编码池 6 种 |
| `ok()` 判据 `all(32<=c<127)` | §E.6.63.1 | **需接受 `0x09`/`0x0A`/`0x0D`** |

##### E.6.65.10 本轮未还原

- 段 1 的记录间距为何不规则。
- 段 2 的诱饵 `len` 字段为何是随机值。
- 参数表每组 8 条（6 真实 + 2 诱饵）而动作表段 2 是 10 条的原因。
- `serial` / `Invalid serial.` / `PTQPRO` / `file` / `class` 的缺失编码记录。
- `FUN_1403b4f70` 的 `add2`/`add4`/`add7` 循环的用途。
- `{} (status: {})` 的格式化库。
- 两套占位符机制的分工。
- 修正 `ok()` 判据后重扫全 `.text` 的结果。
- `&product=guitarteq` 对应的 GuitarTeq 产品线的其它痕迹。

---

## E.6.66 第二十六轮：修正判据重扫 —— `ID$` 命名空间 + 段 2 布局 + 72 个动作名 + 授权流程

> 详见附录 G §3.26 与主文档 §7.26。

##### E.6.66.1 判据修正

**旧判据**：`ok(v) = all(32 <= c < 127 for c in v) and re.search(r'[A-Za-z0-9]{2}', v)`

**问题**：`0x09`/`0x0A`/`0x0D` < 32 ⟹ 含 TAB/LF/CR 的明文全被判为不可读。

**新判据**：

```python
CTRL = {0x09, 0x0A, 0x0D}
def ok(v):
    for c in v:
        if 32 <= c < 127: continue
        if c in CTRL: continue
        if c >= 0xA0: continue
        return False
    alnum = sum(1 for c in v if chr(c).isalnum())
    return alnum >= 3 and alnum >= len(v) * 0.35
```

**效果**：可读记录 **2,163** 条，含控制字符 **396** 条，`@MULE$` 字符串 35 → **72**。

**分层判据**：

| 层级 | 判据 | 用途 |
|---|---|---|
| L1 | 修正 `ok()`（含控制字符） | 初筛 |
| L2 | 6 编码配对（同明文 ≥2 处） | 确证 A 型 |
| L3 | 位于已知区域 / 宿主引用 | 确证 B 型 |
| L4 | 语义合理性（词典/上下文） | 最终确认 |

**假阳性率**：396 条含控制字符的明文中约 100 条真实，约 296 条假阳性（~75%）。

##### E.6.66.2 `ID$` 命名空间

| 明文 | 记录 | 编码 |
|---|---|---|
| `@MULE$\tID$\tneed_user_account` | `0x1400163d8` | `sub5` |
| `@MULE$\tID$\tneed_flavour_selection` | `0x1400165d0` | `add1` |
| `@MULE$\tID$\tinvalid_serial_number_entered` | `0x140016838` | `sub3` |

**`MULE$` 结构**：`@MULE$<TAB><子命名空间>$<TAB><键>`
- `ST$` = String Table（69 个）
- `ID$` = Identifier / 流程状态码（3 个）

**`ID$` 激活流程状态机**：`need_user_account`（需用户账户）→
`need_flavour_selection`（需选版本）→ `invalid_serial_number_entered`（序列号无效）。

##### E.6.66.3 段 2 完整记录布局

**步长 0x28 = 40 B，每动作 10 条记录**：

| 索引 | 偏移 | 编码 | 覆盖 |
|---|---|---|---|
| **0** | `+0x00` | `add1` | 32 / 32 |
| 1 | `+0x08` | 诱饵 | — |
| **2** | `+0x10` | `sub5` | 16 / 32 |
| **3** | `+0x18` | `sub3` | 16 / 32 |
| **4** | `+0x20` | `xor` | 16 / 32 |
| **5** | `+0x28` | `sub1` | 16 / 32 |
| 6 | `+0x30` | 诱饵 | — |
| **7** | `+0x38` | `add3` | 16 / 32 |
| 8 | `+0x40` | 诱饵 | — |
| 9 | `+0x48` | 诱饵 | — |

**样例**（`Parameter freeze`）：`0x140077d78`[0]add1 / `0x140077dc8`[2]sub5 /
`0x140077df0`[3]sub3 / `0x140077e18`[4]xor / `0x140077e40`[5]sub1 / `0x140077e90`[7]add3。

**§E.6.62.3 的「索引 0/3/5」是漏记** —— 补齐为 0/2/3/4/5/7。

##### E.6.66.4 72 个 `@MULE$` 字符串

**段 2（32 个，A 型，6 编码）**：

| # | 动作名 | `add1` 记录 |
|---|---|---|
| 1 | `Parameter freeze` | `0x140077d78` |
| 2 | `Randomize parameters` | `0x140077f08` |
| 3 | `Show equalizer` | `0x1400780e8` |
| 4 | `Show effects` | `0x140078278` |
| 5 | `Show note effects` | `0x140078408` |
| 6 | `Copy parameters` | `0x140078598` |
| 7 | `Paste parameters` | `0x140078728` |
| 8 | `Virtual keyboard` | `0x1400788b8` |
| 9 | `Larger interface` | `0x140078a48` |
| 10 | `Smaller interface` | `0x140078bd8` |
| 11 | `Compact interface` | `0x140078d68` |
| 12 | `Tall interface` | `0x140078ef8` |
| 13 | `Play using the computer keyboard` | `0x140079088` |
| 14 | `Keyboard calibration assistant` | `0x1400792b8` |
| 15 | `Save window layout` | `0x1400794e8` |
| 16 | `Restore saved window layout` | `0x140079678` |
| 17 | `Note Edit` | `0x140079858` |
| 18 | `Note Edit next parameter` | `0x140079998` |
| 19 | `Note Edit previous parameter` | `0x140079b78` |
| 20 | `Reload Preset` | `0x140079da8` |
| 21 | `Undo` | `0x140079f38` |
| 22 | `Redo` | `0x14007a078` |
| 23 | `A/B switch` | `0x14007a1b8` |
| 24 | `A/B copy` | `0x14007a2f8` |
| 25 | `About` | `0x14007a438` |
| 26 | `Transpose +1 octave` | `0x14007a578` |
| 27 | `Transpose -1 octave` | `0x14007a708` |
| 28 | `Transpose +1 semitone` | `0x14007a898` |
| 29 | `Transpose -1 semitone` | `0x14007aa78` |
| 30 | `Reset tranposition` | `0x14007ac58` |
| 31 | `MIDI Panic (stop all sounds and reset MIDI)` | `0x14007adf0` |
| 32 | `Pick a random preset` | `0x14007b070` |

**段 1（9 个，B 型）**：`Preset Management` `0x140077b10`[add1] /
`Previous preset` `0x140077b98`[sub1] / `Previous instrument` `0x140077be8`[add3] /
`Save preset` `0x140077c10`[sub3] / `Save preset as...` `0x140077c30`[add3] /
`Quick search preset` `0x140077c58`[add1] / `Sound recording` `0x140077cd8`[sub1] /
`Morphing / Layers freeze` `0x140077d28`[add3] / `Temperament` `0x140077d58`[sub3]。

**散落（31 个，B 型）**：

| 动作名 | 记录 | 编码 | 类别 |
|---|---|---|---|
| `Go to the user area` | `0x140016600` | `add1`（6 编码） | 激活 |
| `Activation Failed` | `0x1400167d8` | `sub1` | 激活 |
| `Activation Key Saved !` | `0x140016950` | `add1` | 激活 |
| `Could not save the activation key!` | `0x140016a20` | `sub3` | 激活 |
| `Transpose sequence -1 semitone` | `0x14001e140` | `sub3` | 编辑 |
| `<i>Interactive help is paused.</i>` | `0x14003a090` | `sub5` | 帮助 |
| `Pause` | `0x14003a160` | `sub1` | 帮助 |
| `More` | `0x14003a180` | `sub3` | 帮助 |
| `Trial version` | `0x14003a9e8` | `sub1` | 授权 |
| `Rename` | `0x14003d2f8` | `xor` | 编辑 |
| `Copy` | `0x14003d340` | `add3` | 编辑 |
| `Paste` | `0x14003d360` | `sub1` | 编辑 |
| `Clear` | `0x14003d380` | `sub3` | 编辑 |
| `Instrument Packs` | `0x14005b4c8` | `add3` | 菜单 |
| `Feedback and bug reports` | `0x14005b8e0` | `add1` | 菜单 |
| `Troubleshoot` | `0x14005b938` | `sub5` | 菜单 |
| `Licence info` | `0x14005b988` | `sub1` | 菜单 |
| `Reset settings` | `0x14005ba28` | `xor` | 菜单 |
| `Browse data folder...` | `0x14005bbb0` | `add3` | 菜单 |
| `Please click on <b>Restore Purchases</b> first.` | `0x14005caa0` | `add1` | 购买 |
| `(last activated %{DATE})` | `0x140065e90` | `add1` | 授权 |
| `Retry` | `0x140066050` | `sub3` | 对话框 |
| `Go !` | `0x140066070` | `sub5` | 对话框 |
| `Back` | `0x140066090` | `sub1` | 对话框 |
| `# replace this text with the key content` | `0x140066538` | `sub5` | 激活 |
| `Quick Activation` | `0x140066cf8` | `sub5` | 激活 |
| `Activate` | `0x14006b608` | `add1` | 激活 |
| `re-Activate` | `0x14006b628` | `xor` | 激活 |
| `Activation Needed` | `0x14006b648` | `xor` | 激活 |

**总计 32 + 9 + 31 = 72 个**（§E.6.62.4 记为 35 个）。

**`ST$` = String Table**（含动作名、菜单项、对话框按钮、HTML 片段、格式串），
不是「Shortcut Table」。

##### E.6.66.5 授权流程完整字符串

| 明文 | 记录 | 编码 | 语义 |
|---|---|---|---|
| `<input type="hidden" name="a" value="%s"/>\n` | `0x140015fb8` | `xor` | HTTP 表单隐藏字段 |
| `Connection failed.\n` | `0x1400162f8` | `sub1` | 网络错误 |
| `?serial=` | `0x140016820` | `xor` | URL 查询参数 |
| `%{URL_USER_AREA}` | `0x1400168a8` | `xor` | 占位符：用户区 URL |
| `Missing serial number.\n` | `0x140067300` | `xor` | 错误消息 |
| `platform` | `0x140015bf8` | `sub5` | 请求参数 |
| `need_confirmation` | `0x140016378` | `sub5` | 流程状态 |
| `MDRT_ACTIVATION_NEW` | `0x1400161b8` | `sub3` | 激活模式标识 |
| `iaporig` | `0x140016a58` | `sub3` | IAP 原始标识 |
| `pianoteq-key.txt` | `0x1400383b8` | `sub1` | 密钥文件名 |
| `LKey` | `0x1400383a8` | `add3` | 密钥类型 |
| `user_root_folder` | `0x140038450` | `add3` | 用户目录 |
| `Modartt` | `0x1400387b0` | `sub5` | 厂商名 |
| `Pianoteq [WRONG]` | `0x140038d70` | `sub3` | 安装校验失败 |
| `This is very strange -- did you mess up your installation ?` | `0x140038720` | `sub1` | 安装校验失败 |
| ` cannot run. Please reinstall` | `0x1400388e8` | `add1` | 安装校验失败 |
| `SYSTEM\Setup\SystemPartition` | `0x140047700` | `sub3` | 注册表键（机器指纹） |
| `RECOVERY` | `0x140047728` | `add1` | 注册表值 |

**激活请求 URL 结构**（推断）：
`%{URL_USER_AREA}?serial=<序列号>&platform=<平台>&product=<产品>`

**占位符集合（4 个）**：

| 占位符 | 记录 | 语义 |
|---|---|---|
| `%{COMPUTER_NAME}` | `0x140015d58` | 计算机名 |
| `%{PRODUCT_NAME}` | `0x140015d98` | 产品名 |
| `%{URL_USER_AREA}` | `0x1400168a8` | 用户区 URL |
| `%{DATE}` | `0x140065e90`（内嵌） | 激活日期 |

**密钥文件**：`pianoteq-key.txt`，类型 `LKey`，
内容模板 `# replace this text with the key content`（`0x140066538`）。

**机器指纹**：`SYSTEM\Setup\SystemPartition` + `RECOVERY`（系统分区 GUID）。

##### E.6.66.6 一致性检查格式串（6 编码）

| 明文 | `add1` | `sub5` | `sub3` | `xor` | `sub1` | `add3` |
|---|---|---|---|---|---|---|
| `%s\n consistency check %d '%s' failed\n` | `0x140063ac8` | `0x140063b28` | `0x140063b58` | `0x140063b88` | `0x140063bb8` | `0x140063c18` |
| `%s\n consistency check %d failed\n` | `0x140063d20` | `0x140063d80` | `0x140063db0` | `0x140063de0` | `0x140063e10` | `0x140063e70` |

**参数** = {文件/对象名, 检查编号, 失败项名}。
**【推导】** 预设/乐器包文件加载时的一致性校验诊断。两条格式串 ⟹ 两种诊断粒度。

##### E.6.66.7 其它新明文

| 明文 | 记录 | 编码 | 语义 |
|---|---|---|---|
| `brighter(10)` | `0x140040b00` | `add1` | CSS 滤镜片段 |
| `with-hue(0.8);saturation(1)` | `0x140040be8` | `sub1` | CSS 滤镜片段 |
| `Activation Key Saved !` | `0x140016980` | `sub1` | 裸字符串（无 `@MULE$` 前缀） |

**裸字符串与带前缀版本并存**：`0x140016980`（裸）与 `0x140016950`（`@MULE$\tST$\t` 前缀）
⟹ 前缀版用于 UI，裸版可能用于日志。

##### E.6.66.8 新增常量

| VA / 值 | 语义 |
|---|---|
| `0x1400163d8` | `@MULE$\tID$\tneed_user_account`（`sub5`） |
| `0x1400165d0` | `@MULE$\tID$\tneed_flavour_selection`（`add1`） |
| `0x140016838` | `@MULE$\tID$\tinvalid_serial_number_entered`（`sub3`） |
| `0x140015fb8` | `<input type="hidden" name="a" value="%s"/>\n`（`xor`） |
| `0x140016820` | `?serial=`（`xor`） |
| `0x1400168a8` | `%{URL_USER_AREA}`（`xor`） |
| `0x1400383b8` | `pianoteq-key.txt`（`sub1`） |
| `0x1400387b0` | `Modartt`（`sub5`） |
| `0x140047700` | `SYSTEM\Setup\SystemPartition`（`sub3`） |
| `0x140047728` | `RECOVERY`（`add1`） |
| `0x140063ac8`–`0x140063c18` | 一致性检查格式串（6 编码） |
| `0x140063d20`–`0x140063e70` | 简化一致性检查格式串（6 编码） |
| `0x140040b00` | `brighter(10)`（`add1`） |
| `0x140040be8` | `with-hue(0.8);saturation(1)`（`sub1`） |
| 索引 0/2/3/4/5/7 | 段 2 的 6 真实编码位置 |
| 索引 1/6/8/9 | 段 2 的 4 诱饵位置 |

##### E.6.66.9 本轮对旧结论的纠正

| 旧结论 | 出处 | 更正 |
|---|---|---|
| `MULE$` 只有 `ST$` | §E.6.65 | **两个**：`ST$`（69）+ `ID$`（3） |
| `ST$` = Shortcut Table | §E.6.62 | **String Table** |
| `@MULE$` 字符串 35 个 | §E.6.62 / §E.6.65 | **72 个** |
| 段 2「索引 0/3/5 真实」 | §E.6.62 / §E.6.65 | **索引 0/2/3/4/5/7** |
| 段 2 有 29 个动作 | §E.6.65 | **32 个** |
| 段 1 有 6 个动作 | §E.6.65 | **9 个** |
| `need_user_account` 是裸字符串 | §E.6.65.6 | 是 `@MULE$\tID$\t` 前缀的完整键 |
| 判据 `32<=c<127` 足够 | §E.6.63.1 | **不足** —— 漏 396 条 |
| 占位符只有 2 个 | §E.6.63.3 | **4 个** |
| `{} (status: {})` 是唯一格式串 | §E.6.65.6 | 另有**一致性检查格式串** |
| 授权请求 URL 结构未明 | §E.6.63.3 | **部分还原** |

##### E.6.66.10 本轮未还原

- 段 2 中只有 16/32 组被完整解析出 6 编码。
- 1,949 条「已知区域外」明文的假阳性精确比例与筛选方法。
- `ID$` 命名空间是否还有其它键。
- `@` 前缀的确切语义。
- 一致性检查格式串的检查编号 `%d` 取值集合。
- `iaporig` 的完整语义与应用内购买流程。
- CSS 滤镜片段的 UI 用途。
- 裸字符串 `Activation Key Saved !` 与带前缀版本的分工。
- 密钥文件 `pianoteq-key.txt` 的格式（`LKey` 类型标识）。
- `SYSTEM\Setup\SystemPartition` + `RECOVERY` 的机器指纹生成算法。
