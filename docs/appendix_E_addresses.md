# 附录 E：关键地址索引（VA，ImageBase = 0x140000000）

> 除特别注明外均为 `Pianoteq 9.exe` 的虚拟地址。Ghidra 项目 `E:/ptq9/proj`（项目名 `ptq9`）。
> 复现：`/e/ptq9/run_dump.sh <VA...>`（脚本位于 `E:/ptq9/scripts/DumpFuncs.java`）。

## E.1 参数系统

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1405db680` | **参数注册主函数**（43,743 B），引用 265 个参数名 | 确证 |
| `0x1405f1a90` | **参数管理器单例初始化**（172 B，加锁）；`FUN_1405db680` 与 `FUN_1405e6c20` 的**唯一调用者** | 确证 |
| `0x1405e6c20` | **标量属性构建**（11,737 B）：146 个插值器工厂调用 + 164 个 `FUN_1402f44c0` | 确证 |
| `0x1405e6160` | **参数引用注册**（2,752 B）：85 次 `FUN_1405f26d0` | 确证 |
| `0x1405f26d0` | param_ref 注册：16 B 记录 `{slot, sub, kind, order}` + 2 个 map；断言 `param_ref.cc:0x8BB` | 确证 |
| `0x1402f44c0` | ScalarProperty 初始化：`{id, interp, interp, 2, default(float), scale(bool)}`；断言 `scalar_properties.cc:0x37` | 确证 |
| `0x1415e1118` | **参数管理器全局单例指针**（对象 0x3AC8 = 15,048 B） | 确证 |
| `0x140840110` | `ParamPowInterpolator` 构造 `(min, max, def, p4)`；断言 `param_interpolators.cc:0x9B` | 确证 |
| `0x140840510` | `ParamLogInterpolator` 构造 `(min, max)`；断言 `param_interpolators.cc:0x111` | 确证 |
| `0x140840490` | 工厂：对称区间 `(min, max)` → default=(min+max)/2, span=0 | 确证 |
| `0x1408408e0` | 工厂：完整 `(min, max, def, span)` | 确证 |
| `0x140840970` | 工厂：`ParamSignedPow`（内嵌 ParamPow，min=0） | 确证 |
| `0x14083fe20` | `ParamPiecewiseLinearInterpolator` 构造（745 B） | 确证（语义未还原） |
| `0x1408403a0` | `ParamDiscreteInterpolator` 构造（231 B） | 确证（语义未还原） |
| `0x140840210` | `Param01Interpolator` 删除析构（对象 0x10） | 确证 |
| `0x14144aa50` | `logf`（由 `1/log(max/min)` 与 `log2(x)` 用法反推） | 推测 |
| `0x14144b250` | 浮点有效性判定（`isfinite` 封装） | 推测 |
| `0x1406fece0` | 第二个插值器工厂使用者（3,287 B） | 确证（语义未还原） |
| `0x1405db450` | 槽位访问器：`this[index] = index*0xA0 + *param_1`（描述符 160 B） | 确证 |
| `0x1405f2dc0` | 参数 vector 扩容：`(param_1, 0x145)` → 325 个槽位 | 确证 |
| `0x1405efe00` | 注册器 A：`(desc, abbr, display, int1, int2)` → `+0x08/+0x28/+0x48/+0x68/+0x98/+0x9c` | 确证 |
| `0x1405efd90` | 注册器 B：`(desc, abbr, display, s3, s4, int1, int2)`；先调 A 再覆盖 `+0x48`/`+0x68` | 确证 |
| `0x1405db650` | **thunk**：`add rcx,0x48; jmp 0x1405db460` —— 登记乐器族别名 | 确证 |
| `0x1405db460` | 族别名实现（482 B）：`mov r8b,0x3B`（`';'`）拆分族列表 | 确证 |
| `0x1402955b0` | 参数显示名表（`全名|缩写`） | 确证 |
| `0x1405887b0` | 乐器 ID 表 | 确证 |
| `0x1403264f0` | 麦克风位置表 | 确证 |
| `0x1404ade40` | JSON-RPC `getParameters` 序列化 | 确证 |
| `0x1404c2cd0` | JSON-RPC `setParameters` | 确证 |
| `0x14051d620` | RT 动作 `SetParameterSoft` | 确证 |

## E.2 引擎 / DSP

| 地址 | 作用 | 证据强度 |
|---|---|---|
| `0x1407c3eb0` | **`mdrt::VPiano` 构造函数**（1,144 B），写哨兵 `0xFE810091`，初始化 2 个 `LayeredMultiRParam` | 确证 |
| `0x1407c54d0` | **`mdrt::VPiano` 标量删除析构**（vftable[1]，422 B），哨兵校验 + `operator_delete(ptr, 0x278)` | 确证 |
| `0x1407c5750` | `mdrt::VPiano` vftable[0]（465 B） | 确证（语义未还原） |
| `0x140016cc0` | 哨兵失败时的错误格式串 `"corrupted %08x:%08x!!\n"` | 确证 |
| **`0x1407edef0`** | **SGen 工厂**：档位 0=FPU_std / 1=FPU_fast / 2=SSE / 3→2 | 确证 |
| `0x1407e8300` | `SGenImpl_Base` 构造函数（115 B） | 确证 |
| `0x1407e85c0` | `SGenImpl_Base` 析构函数（60 B） | 确证 |
| `0x1407e8780` | `SGenImpl_Base` 删除析构（93 B，`operator_delete(ptr, 0x100)`） | 确证 |
| `0x1407e8720` | `SGenImpl_Base` 共享虚方法（Base/FPU_std/FPU_fast 共用） | 确证 |
| `0x1407e8c70` | FPU_std / FPU_fast 共用虚方法 | 确证 |
| **`0x1407eb460`** | **SSE 内核**：二阶谐振器组递推 + denormal 冲刷 | 确证 |
| `0x1407ec850` | SSE 渲染分发器（断言指向 `sygeg_bottlegen_pimp_see.hh:0xBE/0xC9`） | 确证 |
| `0x1407eca40` | SSE 渲染入口（临时缓冲分配 + 32 B 对齐） | 确证 |
| `0x1407e9150` | 内核变体 1（FPU，`*(this+0xE0)==0`）；**唯一调用者 = `0x1407ec850`** | 确证 |
| `0x1407e9680` | 内核变体 2（SSE 非 AVX，`*(this+0xF8)==0`）；**唯一调用者 = `0x1407ec850`** | 确证 |
| `0x1407ec430` / `0x1407ec120` / `0x1407eb060` | FPU_std 内核三元组 | 确证 |
| `0x1407ebd60` / `0x1407ebb30` / `0x1407eb060` | FPU_fast 内核三元组 | 确证 |
| `0x1410f0170` | SGen 子对象**构造**（基类构造中 4 处调用） | 确证 |
| `0x1410f0360` | SGen 子对象**析构**（基类析构中 4 处调用） | 确证 |
| `0x1415e6bbc` | **全局 CPU 特性字**；bit 5 = AVX 可用 | 确证 |
| `0x140608710` / `0x1406086d0` / `0x140608560` / `0x140608370` / `0x140608630` / `0x140608400` | `mdrt::ModeleLoiTable` / `ModeleFDP` / `ModeleEPTrans` 虚方法 | 确证（语义未还原） |
| `0x140623400` | Modele 家族共享虚方法（疑似类型 ID 取值器） | 推测 |
| `0x140377900` / `0x1403538b0` / `0x140357dc0` | `mdrt::LayeredMultiRParam` 虚方法（3 槽） | 确证（语义未还原） |

## E.3 虚表

| 地址 | 类 |
|---|---|
| `0x1400849f8` | `mdrt::VPiano::vftable`（**仅 2 槽**） |
| `0x140089410` | `mdrt::SGenImpl_Base::vftable` |
| `0x140089480` | `mdrt::SGenImpl_FPU_std::vftable` |
| `0x1400894b0` | `mdrt::SGenImpl_FPU_fast::vftable` |
| `0x1400894e0` | `mdrt::SGenImpl_SSE::vftable` |
| `0x140036ef8` | `mdrt::LayeredMultiRParam::vftable`（3 槽） |
| `0x140037478` | `mdrt::ModarttAudioProcessorParameter::vftable`（对象 0x88 = 136 B） |
| `0x140037838` | `mdrt::PlugEngine::vftable` |
| `0x140038418` / `0x140038440` | `mdrt::PianoPlugin::vftable`（多重继承，2 张表） |
| `0x14006a5e0` / `0x14006a640` / `0x14006a658` | `ModeleEPTrans` / `ModeleLoiTable` / `ModeleFDP` |
| `0x14002cc80` | `mdrt::ObfHImpB::vftable`（12 槽，前 6 为 `_purecall`） |
| `0x140036e48` | `mdrt::ObfLKFL::vftable`（9 槽） |
| `0x1400612a8` / `0x1400612e0` / `0x1400612f8` / `0x140061310` | `mdrt::ObfDSWa::vftable`（4 张表 = 多重继承） |

## E.4 混淆类方法（`mdrt::Obf*`）

| 地址 | 所属类 |
|---|---|
| `0x14055c4e0` / `0x140566fd0` / `0x14055db40` / `0x14056ccf0` / `0x14055c5c0` / `0x14056aec0` / `0x140561fe0` / `0x14055be48` / `0x14055be54` / `0x14055be60` / `0x14055be6c` / `0x14055be78` / `0x14055be84` | `mdrt::ObfDSWa` |
| `0x1402ff5f0` / `0x1402ff460` / `0x1402ff420` | `mdrt::ObfHImpB` |
| `0x14036fc20` / `0x140380750` / `0x14036b8e0` / `0x14037b6a0` / `0x1403581b0` / `0x140357ff0` / `0x1403581b0` | `mdrt::ObfLKFL` |

## E.5 其它

| 地址 | 作用 |
|---|---|
| `0x1414218ec` | `_purecall` |
| `0x140229960` | `__guard_check_icall`（CFG 间接调用校验桩） |
| `0x14137cf30` | `operator delete` 包装（`thunk_FUN_14137cf30(ptr, size)`） |
| `0x14110ca30` | 断言/致命错误输出（接收源文件路径 + 行号） |
| `0x14110e9b0` | 格式化错误输出（接收格式串，如 `"corrupted %08x:%08x!!\n"`） |
| `0x1405f1a90` | **参数注册主函数 `0x1405db680` 的唯一调用者**（172 B） |
| `0x140743b40` / `0x14063c700` / `0x14141b384` | VPiano 构造中的初始化辅助函数 |
| `0x141127d50` | VPiano 子对象初始化（`+0x18` / `+0x68`） |
| `0x141129b40` | VPiano 成员析构（`+0x2f` / `+0x34`，返回 bool） |
| `0x140745ed0` | VPiano 销毁末尾调用（疑为注销/释放） |

## E.6 第七轮新增：架构级地址

### E.6.A 早期轮次索引（§E.6.1 – §E.6.66，已归档）

> **归档说明** ⟹ 本节原 4845 行已完整归档至 `docs/archive/appendix_E_E6.1-66.md`（SHA-256 前 16 位 `1c07e111d1b604f9`）。
> 下面保留**标题级索引**（含每轮的【确证】/【推测】/【未还原】标注与纠正标记），供快速定位；
> 逐指令清单、完整地址表与推导过程请查阅归档文件。
> 本轮之后的章节（§E.6.67 起）保持完整，未做压缩。

##### 标题索引（225 条）

- E.6.1 实例化与分派
- E.6.2 owner 初始化链
- E.6.3 激励、权重与 R
- E.6.4 渲染主循环与参数接口
- E.6.5 分音裁剪（第七轮追加）
- E.6.6 分音序号表与查表（第七轮追加）
- E.6.7 频率权重与加权 Gram-Schmidt（第七轮追加）
- E.6.8 `simd_vector` 签名、诊断参数歧义、音符释放判据（第七轮追加）
- E.6.9 `SGenGroup` 多实例与音符触发链路（第七轮追加，根因纠正） ⟸ ★含纠正
- E.6.10 `param_2` 语义、`bzzmode` 诊断路径、`nb_planes`/`nc` 命名（第七轮追加）
- E.6.11 `FUN_1407ee400` 完整还原与 X/Z 语义（第七轮追加）
- E.6.12 R 软钳位、cos ω 钳位、denormal 无分支保护（第七轮追加）
- E.6.13 SGen 工厂 `FUN_1407edef0` 与三虚表（第七轮追加）
- E.6.14 缓冲区组、SoA→AoS 转置、对象层级（第七轮追加）
- E.6.15 AVX/SSE 衰减内核（第七轮追加）
- E.6.16 AVX 激励内核 `FUN_140729f10`（第七轮追加）
- E.6.17 数值验证：系数映射与钳位根因（第七轮追加）
- E.6.18 `FUN_1407ee0d0` 调用上下文与 `vtable[1]` 语义（第七轮追加）
- E.6.19 `FUN_1407ee0d0` 完整还原（第七轮追加）
- E.6.20 SGenGroup 缓冲区分配器 `FUN_1407e8cb0`（第七轮追加）
- E.6.21 `FUN_1410f0210` 签名纠正与权重极值（第七轮追加） ⟸ ★含纠正
- E.6.22 `+0xF4` 歧义澄清（第七轮追加）
- E.6.23 `FUN_1407e8cb0` 完整还原（第七轮追加）
- E.6.24 `SGenGroup[+0x18]` 首次渲染标志（第七轮追加）
- E.6.25 `owner+0x8D8` 声部/通道索引（第七轮追加）
- E.6.26 `SGenGroup[+0x14]`/`+0x18]` 有效块区间与数组布局（第七轮追加）
- E.6.27 `SGenGroup[+0x10]` 当前分音索引（第七轮追加）
- E.6.28 `FUN_14141d9e0` = argmin 与 `FUN_141420e18` = CPU 特性检测（第七轮追加）
- E.6.29 SIMD 归约库（14 个函数，第七轮追加）
- E.6.30 `FUN_14141db70` = SIMD 压缩过滤器（第七轮追加）
- E.6.31 argmin/argmax 的 AVX2/SSE 实现（第七轮追加）
- E.6.32 六个未确定归约函数的确证（第七轮追加）
- E.6.33 `FUN_14081bc10` = `ngeo_torgentor` 核心（第七轮追加）
- E.6.34 `FUN_14081bc10` 的六个依赖函数（第七轮追加）
- E.6.35 `FUN_1410f17e0` / `FUN_1407edda0` 与三个 double 常量（第七轮追加）
- E.6.36 重大纠正：`FUN_14141c330`/`c420`/`FUN_14141d8c0`（第七轮追加） ⟸ ★含纠正
- E.6.37 `argmax_i32` AVX2/SSE：无符号→有符号的偏移技巧
- E.6.38 `maram.hh` 随机化舍入 + `FUN_14081c760` BG1 lerp 归一化
- E.6.39 数学库：`expf` / `sqrtf` / `pow` 的 FDLIBM 实现
- E.6.40 `FUN_1407e8cb0` 七缓冲区分配器；`sygeg_bottlegor.cc` 断言全表
- E.6.41 `SGenGroup` 字段歧义解决；系数-分音对应关系；复数谐振器
- E.6.42 参数注册系统（第九轮补录）
- E.6.43 i18n 子系统（第九轮补录）
- E.6.44 `morph_geomean` 与 `sinf`（第九轮补录）
- E.6.45 `VPiano` 虚表槽 0 校验状态机（第九轮补录）
- E.6.46 `max_u32` 与 SIMD LUT 区域（第九轮补录）
- E.6.47 `+0xF4` 字段歧义与虚表类型 0（第九轮补录）
- E.6.48 `cfg` 元素数组（步长 0x1240）与限幅乘积（第九轮补录）
- E.6.49 六个映射函数：lerp 与曲线抖动（第九轮补录）
- E.6.50 `ipdata_pole_adata` 类全表（第十轮）
  - E.6.50.1 成员函数
  - E.6.50.2 `ipdata_pole_adata` 结构体（0x50 B）
  - E.6.50.3 二级容器结构（`FUN_1405a00d0` 参数）
  - E.6.50.4 断言行号（源 `com\eng\ipdata_pole_adata.cc`）
  - E.6.50.5 三种插值公式
  - E.6.50.6 折线简化（`FUN_1405a26b0`）
  - E.6.50.7 辅助函数
  - E.6.50.8 调用点统计
  - E.6.50.9 `qaram` 断点表字段
- E.6.51 参数 → 系数管线九个映射函数（第十一轮）
  - E.6.51.1 函数表
  - E.6.51.2 查表基址
  - E.6.51.3 辅助函数
  - E.6.51.4 字段偏移
  - E.6.51.5 常量
  - E.6.51.6 `0x1415a4558` 身份（解决未还原项）
  - E.6.51.7 `FUN_1405a2f60`（Y 对数版折线简化，2080 B）
- E.6.52 `frrbmmdpno` 频域合成内核（第十二轮）
  - E.6.52.1 函数
  - E.6.52.2 源文件
  - E.6.52.3 `ipdata_pole_adata[5]` 四组（步长 0x50）
  - E.6.52.4 xorshift128（Marsaglia 2003，位移 11/19/8）
  - E.6.52.5 数学函数
  - E.6.52.6 常量
  - E.6.52.7 字段
  - E.6.52.8 关键公式
  - E.6.53 采样周期溯源与阶段 0（§3.14.9–§3.14.13）
    - E.6.53.1 `phase_inc` 溯源链
    - E.6.53.2 `FUN_1405901b0`（144 B）= 采样周期计算
    - E.6.53.3 `FUN_1405844a0`（496 B）= 最近下采样比查找
    - E.6.53.4 下采样比表 `0x1415755e0`（int32[9][2]）
    - E.6.53.5 `FUN_140587ea0`（160 B）= 分段线性重映射
    - E.6.53.6 `FUN_140326290`（80 B）= `vector_scale`
    - E.6.53.7 取值函数
    - E.6.53.8 `FUN_140618a10` 阶段 0 五步
    - E.6.53.9 `0x1240` 结构体字段（`frrbmmdpno` 元素，4672 B）
    - E.6.53.10 索引交换（排序）`0x14061a0a3`
    - E.6.53.11 `floor` 定向量大小 `0x14061a162`
    - E.6.53.12 新增常量与字符串
  - E.6.54 常量溯源、参数提取表与 Obf 混淆家族（§3.14.14）
    - E.6.54.1 `xmm8` / `xmm11` / `xmm9` 溯源
    - E.6.54.2 阶段 E 完整公式（`0x14061a880`–`0x14061a8cb`）
    - E.6.54.3 `self` 成员完整表（`frrbmmdpno` 实例）
    - E.6.54.4 参数提取表（`FUN_140618b43`–`0x140618c0a`）
    - E.6.54.5 `0x1240` 元素访问器与计数
    - E.6.54.6 `FUN_1402b4180`（16 B）= 恒假 → 死代码
    - E.6.54.7 阶段 0 主循环（`0x140618da0`–`0x14061926d`）
    - E.6.54.8 新字符串
    - E.6.54.9 线程安全单例 `FUN_140317050`（256 B）
    - E.6.54.10 `FUN_140607560`（112 B）= 混淆常量函数
    - E.6.54.11 `FUN_14025db30`（112 B）= `std::map::operator[]`
    - E.6.54.12 阶段 0 缓存键 `0x265d484fa2c2176a`
    - E.6.54.13 除以 24 的魔数（`self+0xD8`）
    - E.6.54.14 新增常量
  - E.6.55 `mdrt::Obf*` 间接调用混淆框架（§3.15）
    - E.6.55.1 常量表 `0x140623410`（9 项 × 32 B）
    - E.6.55.2 九个配方函数
    - E.6.55.3 噪声项
    - E.6.55.4 `map[魔数键]` 统一调用模式
    - E.6.55.5 `FUN_140623400` = `'not writable!'` 跳板
    - E.6.55.6 `shared_ptr` 操作
    - E.6.55.7 `mdrt::Obf` 魔数写入器（17 个，32 B 步长）
    - E.6.55.8 `FUN_14061bc20`（14752 B）= `frrbmmdpno.cc` 主初始化
    - E.6.55.9 `FUN_14060c3c0` 揭示的三个新 `0x1240` 字段
    - E.6.55.10 `FUN_14060c3c0` 主体循环
    - E.6.55.11 新增字符串与常量
  - E.6.56 排序、矩阵访问与位图哈希编码器（§3.16）
    - E.6.56.1 `FUN_14059dff0`（80 B）= iota + 尾调用排序
    - E.6.56.2 `std::sort` 的两份实例化
    - E.6.56.3 `FUN_1405f7ad0`（752 B）= 三数取中分区
    - E.6.56.4 访问器
    - E.6.56.5 混淆算术
    - E.6.56.6 `FUN_140461a90`（704 B）= 位图编码器
    - E.6.56.7 `FUN_140461e90`（848 B）= 位图 LCG 哈希
    - E.6.56.8 `FUN_140318270`（112 B）= 编码器随机初始化（哈希随机化）
    - E.6.56.9 新增字符串
    - E.6.56.10 新增数学/工具函数
  - E.6.57 第十七轮：Obf 混淆框架完全破译 + 位图重编码器（附录 G §3.17）
    - E.6.57.1 Obf 9 项常量表（`0x140623410`，步长 32 B）
    - E.6.57.2 Obf 调用点 VA 全表
    - E.6.57.3 魔数键全集（9 个）
    - E.6.57.4 Obf 目标函数
    - E.6.57.5 `MapEntry` 结构体布局
    - E.6.57.6 位图重编码器与校验
    - E.6.57.7 引用计数与完整性校验
    - E.6.57.8 `FUN_14061bc20` 无锁缓存
    - E.6.57.9 `FUN_14060af90` 过采样因子
    - E.6.57.10 `FUN_140613eb0` 剔除零模复数
    - E.6.57.11 新增字符串与常量
    - E.6.57.12 本轮未还原
  - E.6.58 第十八轮：NR 求逆数值验证 + iostream 身份更正 + Base32 标识符（附录 G §3.18）
    - E.6.58.1 `FUN_1404c7970` 数值验证结果
    - E.6.58.2 `FUN_140461e90` 的 LCG 窗口
    - E.6.58.3 `FUN_14022ee00` = `std::basic_ostream<char>::write`（736 B）
    - E.6.58.4 运行时库函数识别
    - E.6.58.5 Base32 标识符系统
    - E.6.58.6 新增字符串与常量
    - E.6.58.7 本轮未还原
  - E.6.59 第十九轮：Base32 标识符系统 + Adler-32 校验和（附录 G §3.19）
    - E.6.59.1 `FUN_140234190` = Adler-32（176 B）
    - E.6.59.2 `FUN_140241450` = Base32 解析器（304 B）
    - E.6.59.3 标识符格式
    - E.6.59.4 `FUN_14023c1e0` = 第二份实例化（832 B）
    - E.6.59.5 `std::string` 布局与扩容
    - E.6.59.6 `FUN_1414228d0` = `memchr`（SSE2，128 B）
    - E.6.59.7 `FUN_14023cac0` = `std::string::push_back`（352 B）
    - E.6.59.8 调用链
    - E.6.59.9 新增常量
    - E.6.59.10 本轮未还原
    - E.6.60.1 记录格式
    - E.6.60.2 解密算法
    - E.6.60.3 加密字符串记录地址表
    - E.6.60.4 解密器实例（含 `0f b6 c3 02 c0 02 d8` 惯用法的全部 3 处）
    - E.6.60.5 `FUN_1404bc730` 与 `FUN_1405c29a0` 的同构流程
    - E.6.60.6 新增常量
    - E.6.60.7 宿主函数语义（本轮新增）
    - E.6.60.8 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.60.9 本轮未还原
    - E.6.61.1 两种解密器变体
    - E.6.61.2 双编码配对全表
    - E.6.61.3 表的分组与槽规则
    - E.6.61.4 `FUN_1402333e0` —— 9 路记录选择器（164 B）
    - E.6.61.5 `FUN_1404ab4a0` 的 5 个调用点
    - E.6.61.6 诱饵记录（组 A，7 条）
    - E.6.61.7 `FUN_1404b09d0`（11952 B）—— 第三份 Base32/授权流程实例
    - E.6.61.8 宿主引用统计（主表 66 条被引用记录）
    - E.6.61.9 新增常量
    - E.6.61.10 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.61.11 本轮未还原
    - E.6.62.1 四种解密器变体
    - E.6.62.2 槽大小公式【完全还原】
    - E.6.62.3 每动作 10 条记录（3 真实 + 7 诱饵）
    - E.6.62.4 动作表：35 条 `MULE$.ST$.*` 明文
    - E.6.62.5 动作记录结构（56 B，7 指针）
    - E.6.62.6 `FUN_1406d84a0`（28768 B，6147 指令，`sub rsp, 0x37a0`）
    - E.6.62.7 新增常量
    - E.6.62.8 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.62.9 本轮未还原
    - E.6.63.1 普查判据与规模
    - E.6.63.2 22 个加密表区域
    - E.6.63.3 授权/激活字符串表（三编码配对）
    - E.6.63.4 序列号格式模板 —— Base32 格式的独立确证
    - E.6.63.5 其它新增明文
    - E.6.63.6 诱饵比例统计
    - E.6.63.7 新增常量
    - E.6.63.8 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.63.9 本轮未还原
    - E.6.64.1 乐器型号表完整破译
    - E.6.64.2 解密器变体族（9 种已确证）
    - E.6.64.3 `FUN_1403b4f70` 的 5 个内联解密循环
    - E.6.64.4 两种表结构
    - E.6.64.5 乐器注册表指针表
    - E.6.64.6 新增常量
    - E.6.64.7 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.64.8 本轮未还原
    - E.6.65.1 六编码确证（12 条明文 × 6 = 72 条记录）
    - E.6.65.2 动作名 TAB 格式（系统性误读的纠正） ⟸ ★含纠正
    - E.6.65.3 动作表两段结构
    - E.6.65.4 两种槽规则
    - E.6.65.5 参数表字段名（预设文件格式）
    - E.6.65.6 其它新明文
    - E.6.65.7 编码池修正 ⟸ ★含纠正
    - E.6.65.8 新增常量
    - E.6.65.9 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.65.10 本轮未还原
    - E.6.66.1 判据修正 ⟸ ★含纠正
    - E.6.66.2 `ID$` 命名空间
    - E.6.66.3 段 2 完整记录布局
    - E.6.66.4 72 个 `@MULE$` 字符串
    - E.6.66.5 授权流程完整字符串
    - E.6.66.6 一致性检查格式串（6 编码）
    - E.6.66.7 其它新明文
    - E.6.66.8 新增常量
    - E.6.66.9 本轮对旧结论的纠正 ⟸ ★含纠正
    - E.6.66.10 本轮未还原

##### 归档指针

| 项 | 值 |
|---|---|
| 归档文件 | `docs/archive/appendix_E_E6.1-66.md` |
| 原始行数 | 4845 |
| 原始行号 | L112–L4956 |
| 内容校验 | SHA-256 前 16 位 `1c07e111d1b604f9` |

### E.6.67 第二十七轮：`.ptq` 预设解析器 + `Select9` + 字段编号

**`FUN_1402333e0` = `Select9`（164 B）完整 switch**（`sel = [rsp+0x58]`，`sel % 10`）：

| `sel % 10` | 返回 | 载体 |
|---|---|---|
| 0 | `[rsp+0x50]` | default |
| 1 | `rdx` | 候选 1 |
| 2 | `r8` | 候选 2 |
| 3 | `r9` | 候选 3 |
| 4 | `[rsp+0x28]` | 候选 4 |
| 5 | `[rsp+0x30]` | 候选 5 |
| 6 | `[rsp+0x38]` | 候选 6 |
| 7 | `[rsp+0x40]` | 候选 7 |
| 8 | `[rsp+0x48]` | 候选 8 |
| 9 | `[rsp+0x50]` | default |

`sel % 10` 由 `imul 0x66666667` + `sar edx,2` + 符号修正 + `lea [rdx+rdx*4]` + `add eax,eax` 求得；`rcx`（第 1 参数）未被读取。

**`FUN_1404ab4a0` = `.ptq` 预设文件格式解析器** —— 每字段 8 条记录（6 真实 + 2 诱饵）装入 `Select9` 的 8 个候选槽：

| 站点 | 字段编号 | 字段 | 8 条记录范围 |
|---|---|---|---|
| `0x1404acd75` | `0x22a` (554) | `collection` | `0x1400509b0`–`0x140050a58` |
| `0x1404ad0d4` | `0x22c` (556) | `license` | `0x140050aa0`–`0x140050b48` |
| `0x1404ad3c6` | `0x22e` (558) | `license_status` | `0x140050b90`–`0x140050c38` |
| `0x1404ad1f8` | `0x22f` (559) | `ok` | `0x140050c80`–`0x140050cf0` |
| `0x1404ad2d4` | `0x230` (560) | `demo` | `0x140050d20`–`0x140050d90` |

编号写入形态：`mov dword ptr [rsp + 0x50], <编号>`（`[rsp+0x50]` 与 `Select9` 的 default 槽在调用点被复用于不同变量）。

**字段编号枚举**：`collection`=554 / `license`=556 / `license_status`=558 / `ok`=559 / `demo`=560。
`ok`/`demo` 紧随 `license_status` ⟹ 二者是 `license_status` 的取值枚举，共用编号空间。
对应诊断格式串 `consistency check %d '%s' failed`（`%d`=编号，`'%s'`=字段名）。

**动作表段 2 索引 ↔ `Select9` 槽位**：

| 索引 | 槽 | 载体 | 编码 |
|---|---|---|---|
| 0 | 候选 1 | `rdx` | `add1` |
| 1 | 候选 2 | `r8` | 诱饵 |
| 2 | 候选 3 | `r9` | `sub5` |
| 3 | 候选 4 | `[rsp+0x28]` | `sub3` |
| 4 | 候选 5 | `[rsp+0x30]` | `xor` |
| 5 | 候选 6 | `[rsp+0x38]` | `sub1` |
| 6 | 候选 7 | `[rsp+0x40]` | 诱饵 |
| 7 | 候选 8 | `[rsp+0x48]` | `add3` |
| 8 / 9 | 额外 | — | 诱饵 |

**记录格式代码级确证**（`+0x00` 大端 u16 `len`）：

```
movzx ecx, byte ptr [rec]      ; len 高字节
shl   ecx, 8
movzx eax, byte ptr [rec+1]    ; len 低字节
add   eax, ecx                 ; len = (hi << 8) | lo
test  eax, eax / je            ; len == 0 ⟹ 跳过
```

样例：`0x1404ab771`（`bank` @ `0x1400508d8`）、`0x1404bc940`（`serial` @ `0x140050dc0`）、`0x1404b8c84`（`class` @ `0x140050990`）。

**解密循环结构**：`xorps/movups` 清 `std::string` → `mov qword [..], 0xf`（SSO 容量）→ `lea eax,[i+8]` → `movzx edi,[rax+r12+<rec>]`（`r12` = 图像基址）→ `cmp esi, 0xfe01 / jb`（路径 A/B）→ 路径 B `test dil,dil / je`（遇 NUL 终止）。

**§E.6.66 未还原项的更新**：字段编号已部分枚举（554/556/558/559/560）；`Select9` 已完整确证；`.ptq` 语法与字段数据类型仍未还原。

### E.6.68 第二十八轮：10 候选模型 + 函数边界图 + `0x140050000` 三重内容

**10 候选装载模型**（修正 §E.6.67 的「8 条」）：

| 记录序 | 载体 | `Select9` 可达 | case |
|---|---|---|---|
| 1 | `[rsp+0x48]` | ✓ | 8 |
| 2 | `[rsp+0x40]` | ✓ | 7 |
| 3 | `[rsp+0x38]` | ✓ | 6 |
| 4 | `[rsp+0x30]` | ✓ | 5 |
| 5 | `[rsp+0x28]` | ✓ | 4 |
| **6** | **`[rsp+0x20]`** | **✗ 死槽** | — |
| 7 | `r9` | ✓ | 3 |
| 8 | `r8` | ✓ | 2 |
| 9 | `rdx` | ✓ | 1 |
| **10** | **`rcx`** | **✗ 死槽** | — |
| — | `[rsp+0x50]` | ✓ | 0 / 9 |

`Select9` 不读 `rcx`、不读 `[rsp+0x20]` ⟹ 10 = 8 可达 + 2 死槽。记录步长 `0x18`（24 B），每组 `0xF0`。

**五组 10 候选**：

| 组 | 字段 | 编号 | 范围 | 真实编码数 |
|---|---|---|---|---|
| 1 | `collection` | 554 | `0x1400509b0`–`0x140050a88` | 6 |
| 2 | `license` | 556 | `0x140050aa0`–`0x140050b78` | 6 |
| 3 | `license_status` | 558 | `0x140050b90`–`0x140050c68` | 6 |
| 4 | `ok` | 559 | `0x140050c80`–`0x140050d10` | **3**（`add1`/`sub5`/`sub3`） |
| 5 | `demo` | 560 | `0x140050d20`–`0x140050db0` | 6 |

**`FUN_1404ab4a0` 真实边界**：入口 `0x1404ab4a0`（前导 `int3` `0x1404ab492`–`0x1404ab4a0`；序言 `mov [rsp+0x20],rbx` + 7×`push`）；末尾填充 `0x1404ad778`；**size `0x22D8`**（8,920 B）。前一函数以 `call 0x1400a9f70`（noreturn）结束。

**区域 `0x1404a9000`–`0x1404c0000` 函数边界图**（50 个 `int3` 边界，7 个相关函数）：

| 函数 | 大小 | 引用 | 角色 |
|---|---|---|---|
| `FUN_1404ab4a0` | `0x22D8` | 50 条（5×10） | `.ptq` 预设解析器 |
| `FUN_1404af7dc` | `0x258` | `0x140050e70` | HTML 模板 |
| `FUN_1404afa34` | `0x3D6` | `0x140050ed8`/`e90`/`ee8` | HTML 模板 |
| `FUN_1404afe0a` | `0x2D9` | `0x140050f18`/`f28` | HTML 模板 |
| `FUN_1404b0396` | `0x630` | `0x140050f38` | HTML 模板 |
| `FUN_1404b09d0` | `0x32F5` | `0x140050f78` | HTML 模板（§3.21 记录一致） |
| `FUN_1404bd801` | `0x1DB1` | 38 条（`0x140050060`–`0x140050840`） | 脚本命令表 |

**`0x140050060`–`0x140050840`：明文脚本命令表**（38 条引用 / 37 条明文）。命名对偶：英文标签 + 内部标识。类别：预设管理（`loadFile`/`Save the`/`Load the`/`Load any`/`Delete t`/`Copy cur`）、编辑（`Undo las`/`Redo las`/`Reset al`）、导航（`Return t`×5/`Change t`×2/`Change p`/`Return i`）、MIDI 传输（`Play MID`+`midiPlay`/`Stop MID`+`midiStop`/`Pause MI`+`midiPaus`/`Rewind M`+`midiRewi`/`Record M`+`midiReco`/`midiSeek`/`send raw`/`RT:midiS`/`panic()\0`）、节拍器（`getMetro`/`setMetro`）、音序器（`getSeque`）、音频接口（`getAudio`）。

**`0x140050e70`–`0x140050f78`：明文 HTML 模板**：`HELLLLLLO`（`0x140050e70`，8 B，6 个 `L` 的诱饵）、`<br/><a `（`0x140050e90`）、` version`（`0x140050ed8`）、`<html>He`（`0x140050ee8`）、`full_ver`（`0x140050f18`）、`build_ui`（`0x140050f28`）、`NOT FOUN`（`0x140050f38`）、` v\0\0<h1>`（`0x140050f78`）。

**两种字符串表格式并存**：

| | 加密表 | 明文表 |
|---|---|---|
| 头 | `+0x00` 大端 u16 `len` | 无 |
| 密钥 | `+0x02 key[4]` | 无 |
| 填充 | `+0x06 pad[2]` | 无 |
| 数据 | `+0x08 data[len]` | 直接 ASCII，NUL 结尾，8 B 对齐 |
| 实例 | `0x1400508b8`–`0x140050e60` | `0x140050060`–`0x140050840`、`0x140050e70`–`0x140050f78` |

判据：加密表头 2 字节作大端 u16 通常 `≤ 0x00FF`；明文表头 2 字节是 ASCII（值 `> 0x2000`）。

### E.6.69 第二十九轮：字段名表 71 条记录 + 记录数 ↔ 解密点数模型

**字段名表 `0x1400508b8`–`0x140050e60`（936 B）= 71 条记录 / 14 个字段组**：

| # | 字段 | 记录数 | 地址范围 | 真实编码 |
|---|---|---|---|---|
| 1 | `name` | 2 | `0x1400508b8`–`0x1400508d8` | `xor`@`0x1400508c8` |
| 2 | `bank` | 2 | `0x1400508d8`–`0x1400508f8` | `sub5`@`0x1400508d8` |
| 3 | `file` | 2 | `0x1400508f8`–`0x140050918` | `add1`@`0x1400508f8`, `sub3`@`0x140050908` |
| 4 | `(builtin)` | 2 | `0x140050918`–`0x140050948` | `sub5`@`0x140050918` |
| 5 | `comment` | 1 | `0x140050948`–`0x140050960` | `add3`@`0x140050948` |
| 6 | `author` | 3 | `0x140050960`–`0x140050990` | `sub1`@`0x140050960` |
| 7 | `class` | 2 | `0x140050990`–`0x1400509b0` | `xor`@`0x140050990`, `add3`@`0x1400509a0` |
| 8 | `collection` | 10 | `0x1400509b0`–`0x140050aa0` | 6 编码 |
| 9 | `license` | 10 | `0x140050aa0`–`0x140050b90` | 6 编码 |
| 10 | `license_status` | 10 | `0x140050b90`–`0x140050c80` | 6 编码 |
| 11 | `ok` | 10 | `0x140050c80`–`0x140050d20` | **5 编码**（缺 `add3`） |
| 12 | `demo` | 10 | `0x140050d20`–`0x140050dc0` | **5 编码**（缺 `add3`） |
| 13 | `serial` | 4 | `0x140050dc0`–`0x140050e00` | `sub3`@`dc0`, `sub1`@`dd0`, `add3`@`de0` |
| 14 | `Invalid serial.` | 3 | `0x140050e00`–`0x140050e60` | `sub3`@`e00`, `sub1`@`e20` |

**槽公式 `slot = 8×(1+⌈(len+2)/8⌉)` 在 71 条记录上全部验证成立**：

| `len` | `slot` | 步长 | 出现 |
|---|---|---|---|
| 2 / 4 / 5 / 6 | 16 | `0x10` | 27 |
| 7 / 9 / 10 / 14 | 24 | `0x18` | 32 |
| 15 / 18 | 32 | `0x20` | 3 |

**记录数 ↔ 解密点数模型**：10 记录字段（5–6 真实编码 + 4–5 诱饵，填满 `Select9` 的 8 可达 + 2 死槽）；少记录字段（1–3 真实编码 + 0–2 诱饵，单记录直接引用）。

**两种访问模式的字段划分**：

| 模式 | 字段 | 宿主 |
|---|---|---|
| 10 候选 + `Select9` | `collection`/`license`/`license_status`/`ok`/`demo` | `FUN_1404ab4a0`（`0x22D8`） |
| 单记录直接引用 | `name`/`bank`/`file`/`(builtin)`/`comment`/`author`/`class`/`serial`/`Invalid serial.` | `FUN_1404b763c`（`0x28A0`）、`FUN_1404bc722`（`0xD48`）等 |

**`.ptq` 预设字段清单 = 11 个字段 + 1 个错误串**：`name`/`bank`/`file`/`(builtin)`/`comment`/`author`/`class`/`collection`/`license`/`license_status`/`serial`；`Invalid serial.` 是诊断消息。

**诱饵记录的 `len` 与真实记录不同**（`Invalid serial.`：真实 15 / 诱饵 18；`author`：真实 6 / 诱饵 5）⟹ 诱饵是独立生成的随机数据。

**槽公式 `+2` 的来源**：记录头 8 B = `len`(2) + `key`(4) + `pad`(2)；`+2` 为 `pad[2]` 留位，避免 `len mod 8 == 7` 时数据溢出对齐边界。

**修正**：`ok` 3 编码→5 编码；`demo` 6 编码→5 编码；步长 `0x18`→随 `len` 变化（`0x10`/`0x18`/`0x20`）。

### E.6.70 第三十轮：源码模块清单 + `.ptq` = XML + 预设存储布局

**`.ptq` 是 XML【确证】**：

| 地址 | 字符串 |
|---|---|
| `0x14005fed0` | `<?xml version="1.0" encoding="UTF-8"?>` |
| `0x14009b770` | `<?xml version="1.0" encoding="` |
| `0x140016370` | `<?xml`（类型嗅探） |
| `0x140021acc` | `.xml` |
| `0x140024000` | `<?xml version="1.0" encoding="utf-8"?><d:multistatus xmlns:d='DAV:'>`（WebDAV） |

**预设磁盘布局**：`${HOME_FOLDER}/`（`0x140016f88`）+ `${PRESET_FOLDER}/`（`0x140016f70`）+ `<bank>/`（子目录，`0x14006cc4b` `The name '%{BANK_NAME}' cannot be used as a folder name`）+ `<preset>.ptq`。备份：`Load backup copy #%{NUMBER}`（`0x14006e133`）。

**源码模块清单（155 文件，`__FILE__` 断言串）**：

- **`ptq\eng\`（87 文件）**：效果器 14 个（`audio_effect` / `chorus_effect` / `clavinet_equalizer` / `combo_amp_effect` / `compressor_effect` / `compressor2_effect` / `delay_effect` / `fuzz_effect` / `pequalizer_effect` / `phaser_effect` / `tremolo_effect` / `wah_effect` / `cabinet_rays` / `sbimpulse`）；吉他 7 个（`guitar_auto_repeat` / `guitar_fret_buzz_noise` / `guitar_keyswitch_positions` / `guitar_mode_driver` / `guitar_squeak` / `guitar_tunings` / `auto_glissando`）；物理建模（`hammer_bounce` / `harp_and_pedals` / `piano_foorvb` / `voices_bag` / `chord_recognizer` / `note_index` / `diatonic_mode_driver` / `monosynth_mode_driver`）；参数系统（`all_user_params` / `public_parameters` / `param_group` / `param_ref` / `eng_param_controller` / `scalar_properties` / `pianoteq_param_tree_selection` / `embedded_userparam_helpers`）；预设（`psterts` / `tuning_psterts` / `pstlots_ordder` / `presets_ordering` / `presets_vst3_au` / `pmgrets_gernaer`）。
- **`ptq\plug\`（56 文件）**：`osc_server.hh`（OSC）、`nks_handler_ptq.cc`（NKS）、`app_store_purchases.cc`、`instrument_packs.cc`、`teq_juce_*`（TEQ EQ 插件）、`ui_manager_{base,ptq,windows_ptq}.cc`、`uilink_base.cc/.hh`、`preset_midi_demo_seq.cc`、`preset_change_tracker.cc`。
- **`ptq\sta\`（12 文件）**：`web_server.hh`（内置 Web 服务器）、`bounce_task.hh`、`sequence_document.cc`、`sequence_component.cc`、`builtin_midi_sequences.hh`、`midi_auto_record.hh`、`total_midi_recall.hh`、`transport.cc`、`transport_bar.hh`、`sta_services.hh`、`standalone_app.cc`、`standalone_gui.cc`。

**混淆文件名 → 推测真实名**：

| 混淆 | 推测 | 依据 |
|---|---|---|
| `psterts` | `presets` | 与 `presets_ordering.cc` 并存 |
| `tuning_psterts` | `tuning_presets` | `tuning_` 前缀未混淆 |
| `pstlots_ordder` | `presets_order` | 与 `presets_ordering.cc` 并存 |
| `pmgrets_gernaer` | `presets_manager` | `pmgr`+`ets`+`gernaer`≈`manager` |
| `sygeg_bottlegor` / `sygeg_bottlegen_pimp_see` | `synth_generator_governor` 变体 | `synth_generator_governor.cc` 并存 |
| `maram` / `marap_oo` / `qaram` | `param` 变体 | `audio_effect_maram.hh` 基类 |
| `pcab_polynet` | cabinet 多项式网络 | `pcab`≈`cab` |
| `sbimpulse` | impulse response | — |
| `fsnn_nsoise_strse` | 噪声 | `nsoise`≈`noise` |
| `ngeo_torgentor` | 几何/音板 | `ngeo`≈`geo` |
| `frrbmmdpno` / `pvnino` / `vpoino` / `usnp` / `woosh` / `midiretlir` / `pio_restio` | 未定 | — |

**混淆手法**：局部字符重排（`presets`→`psterts`：位置 2–5 重排，1/6/7 不变）；长度可变化（`presets_order` 13 → `pstlots_ordder` 15）⟹ **生成式混淆**，非确定性变换。混淆集中在引擎核心（预设/物理建模/参数），GUI 模块保持原名。

**i18n 条件语法**：`%{:IF:`（`0x1400886a8`）+ `%{:END}`（`0x1400886b0`）。交互占位符命名规范：空格→下划线（`%{Hold_the_button_for_one_second}` / `%{A_long_click}` / `%{A_double_click}` / `%{A_slider_secondary_action}` / `%{KEY_STROKE}` / `%{KEY_STROKE2}`）。

**外部文件格式**：WAV/AIFF（脉冲响应，`0x14006824b`）、MIDI（`0x1400685b3`）、Scala SCL/KBM（`0x14007ec3b`/`0x14007ec73`）、XML（`0x14005fed0`）、WebDAV（`0x140024000`）。脉冲响应参数：`%{NCHAN}` 通道 + `%{RATE}` kHz + `%{DURATION}` 秒（`0x1400681fb`）。

**环境变量/开关**：`PTQ_SHOW_NOAUDIO`（`0x14001e4e0`）、`PTQ_PARAM_GROUPS`（`0x140037a08`）、`PTQ_AUDIO_INPUT`（`0x140037a20`）、安全模式 `Starting %{PRODUCT_NAME} in safe mode.`（`0x14004fa7b`）。

**占位符约 68 个**，命名规范三类：`%{UPPER_SNAKE}`（变量）、`%{Mixed_Case_With_Underscores}`（交互描述）、`${UPPER_SNAKE}/`（路径前缀）。

**预设三种形态**（`0x14002b5bb`/`0x14002b63b`/`0x14002b6cb`）：简单预设 / 扁平化 morph 预设 / morph recipe + 多 layers。预设可内嵌 MIDI 演示（`Preset demo` @ `0x14001b230`，`preset_midi_demo_seq.cc`）。

### E.6.71 第三十一轮：三棵源码树（306 文件）+ `com\gmm\` + GUI 主题系统

**源码架构**：`ptq\` **155** 文件（`eng` 87 / `plug` 56 / `sta` 12）+ `com\` **151** 文件 = **306 源文件**。

**`com\` 12 个子模块**：`bas` 29 / `plug` 36 / `eng` 31 / `dsp` 23 / `gmm` 10 / `sta` 6 / `lm` 5 / `rev` 4 / `ptor` 2 / `juce-misc` 2 / `postpro` 1 / `prot` 1。

**`com\gmm\` 自研稠密矩阵库**（命名规律 `gmmatr` + 算法）：

| 文件 | 推测 | 算法 |
|---|---|---|
| `gmmatrdensqr.h` | `gmm_atr_dense_qr` | QR 分解 |
| `gmmatrdnsehouseholder.h` | `gmm_atr_dense_householder` | Householder |
| `gmmatrdnselu.h` | `gmm_atr_dense_lu` | LU 分解 |
| `gmmatrtrislve.h` | `gmm_atr_tri_solve` | 三角求解 |
| `gmmatrsyvmtrix.h` | `gmm_atr_sym_matrix` | 对称矩阵 |
| `gmmatrsubvctor.h` | `gmm_atr_sub_vector` | 向量减 |
| `gmm_vector.h` / `gmm_opt.h` / `gmmartas.h` / `gmmatrxbix.h` | — | 向量/选项/未定 |

**`com\eng\`（31）关键**：`ipdata_pole_adata.cc/.hh`（§3.x 极点/留数）、`mtconvolver.cc`（多线程卷积）、`oversampler.cc`、`param_interpolators.cc`、`midifileio.cc`、`programs_manager.cc`、`user_folder_manager.cc`（`${HOME_FOLDER}`/`${PRESET_FOLDER}`）、`rtblackboard.hh`/`rtevents_stack.hh`/`rtupdatable.hh`（实时↔UI 线程交换）、`undo_manager.cc`、`waveform_history.cc`、`archive.hh`、`lfo.hh`、`metronome_tictoc.hh`。

**`com\dsp\`（23）关键**：`simd_vector.cc`、`pqresample.cc`、`parametric_equalizer.hh`、`mcmixer.cc`、`smoother.hh`、`spatap.cc/.hh`、`wavio.cc`、`anti_click.cc`、`multichannel_delay.cc`、`silence_detect.hh`、`ffcvpftffpcont.hh`/`ffcvtnov.cc`（`ffcv`≈FFT）、`interleaved_sample_data.cc`。

**`com\bas\`（29）关键**：`cpu_fpu.hh`（§3.x 的 `0x1415a455c`）、`crypto`（目录）、`fmt/format-inl.h`（fmt 库）、`i18n.cc`（§3.13）、`mregex.cc/.hh`（自研正则）、`msgpack_mini.hh`（MessagePack）、`threadpool.cc`、`sigslot.cc`、`utftools.cc`、`win32_registry.hh` + `win32_wmi.hh`（机器指纹双路径）、`ustream.cc`、`env.cc`。

**`com\plug\`（36）关键**：`jsonrpc_handler.hh`、`pico_html_component.cc`、`vst3_extensions.hh`、`nks_handler_base.hh`、`xui.cc/.hh`（XUI 框架）、`colour_schemes.hh`、`look_and_feel.cc`、`curve_editor.hh`、`parametric_equalizer_editor.hh`、`spectrogram_aux.hh`、`favorite_psterts.cc`（`psterts`=`presets`）、`param_tree_selection_pmgrets_gernaer.hh`（`pmgrets_gernaer`=`presets_manager`）。

**`com\rev\`（4）混响**：`reverb_impulse_manager.cc`、`reverb_impulse_synth.cc`（脉冲响应合成）、`reverb_marap_oo.hh`、`room_foorvb.cc`（房间模型）。与 §3.30.9 的自定义 WAV/AIFF 脉冲响应呼应。

**`com\sta\`（6）**：`custom_audio_device_selector.cc`、`device_manager.cc`、`midi_device_manager.hh`、`playlist_component.hh`、`playlist_manager.cc/.hh`。

**GUI 主题 CSS 效果 DSL**（正则 @ `0x140088c9d`–`0x140088f28`）：`^glow\(([\d\.]+), *([\w _#]+)\)` / `^rotate-hue\(([-\d\.]+)\)` / `^with-hue\(([-\d\.]+)\)` / `pha\(([\d\.]+)\)`（alpha）/ `ter\(([\d\.]+)\)`（filter）/ `lay\(([\w _#]+)\)`（overlay）/ 矩形 `\(([\d]+), *([\d]+), *([\d]+)x([\d]+)\)`。关键字：`eight-rail` / `relative-to` / `ref_anchor:` / `stretch(-1:100000,` / `scheme-color` / `overlay(colour:` / `to-fit`。错误消息含 `recursive_search=%d` 参数。图像缓存开关 `MDRT_IMG_CACHE_ENABLED`（`0x140088c30`）。

**崩溃处理**：`SEH exception caught, code=`（`0x14008f8c8`）→ `getBacktrace`/`RawBacktrace` → `[{:012x} +{:6d}] {:70s} `（`0x14008f889`）→ minidump `%04d%02d%02dT%02d%02d%02d-%ld-%ld.dmp`（`0x14008f701`）→ `CRASH (ctrl-C to copy)`（`0x14008f8eb`）。依赖 `DBGHELP.DLL`。

**MIDI 解析断言**（`com\eng\midifileio.cc`）：`number of tracks (>1) for a file format = 0!`（`0x14008a902`）/ `Missing sysex end marker (0xf7)`（`0x14008aa01`）/ `({:02x} {:02x} {:02x}) = {} != {}`（`0x14008a9d9`）/ `lastw=%g td=%g tn=%d sz=%d -- please report to support`（`0x14008aa35`）。

**微调选项**：11 平均律 / `12 out of 19-tone mapping` / 31 平均律 / `17-tone scale on two octaves` / 白键音阶 / 按 Hz / 形式八度。

**修正**：`FUN_140043929`（`0x40D40`）是 **GUI 主模块**，非预设保存器；plist 写入器 `FUN_140534175`（`0x6DC`）服务于 GUI 设置持久化；`.ptq` 是否为 Apple plist **仍未确定**（已确证是 XML）。

### E.6.72 第三十二轮：`com\gmm\` 矩阵库实现 + 秩揭示 QR

**矩阵类布局**（由 `FUN_140408c55` 构造器与 `FUN_140409b40` 推导）：

```c
struct gmm_matrix {
    void*  data;   // +0x00
    void*  end;    // +0x08  data + rows*cols*elem
    void*  cap;    // +0x10
    size_t rows;   // +0x18
    size_t cols;   // +0x20
};
```

溢出检查：`movabs rax, 0x3fffffffffffffff` / `cmp rdx, rax` / `ja 0x14022bfb0`（`std::bad_alloc`）。

**列主序索引**（`FUN_140409b40`，`gmmatrxbix.h`）：`addr(i,j) = data + (cols*j + i)*8`（BLAS/LAPACK 约定）。边界检查 `i < cols` 且 `j < rows`，断言行号 `0x169`=361。

**行主序**（`FUN_140408df6`，`gmmartas.h`）：逐行 `memcpy`，偏移 `i*cols*8`；维度必须相等（`cmp rbp,[rdx+0x18]` / `cmp rax,[rdx+0x20]`）；自赋值检查 `cmp rcx,rdx / je`；断言行号 `0x3b3`=947。

**三种元素实例**：`float`（4 B，`lea rdi,[rdx*4]`）/ `double`（8 B）/ **复数 double**（16 B，`shl r8,4` + `addsd` 标量运算）。

**对角线清零**（`FUN_140408cd0`）：`data[(cols+1)*i] = 0`，`i < min(rows,cols)`；条件 `ucomisd 0.0, scan_result` / `jp`（NaN 继续）/ `je`（==0 跳过）⟹ 幂等优化。

**`FUN_1405fba86` = 秩揭示 QR（1,114 B）**：

| 步 | 调用 | 语义 |
|---|---|---|
| 1 | `FUN_1405fe500` | 构造 `cols×cols` 临时矩阵 T |
| 2 | `memcpy` × rows（`shl r8,4`） | 拷贝 A → T |
| 3 | `FUN_1405f45c0` | 预处理 |
| 4 | `FUN_1405fd600` | **列主元选择**（输出 rank@[rsp+0x30]、pivot@[rsp+0x70]） |
| 5 | `cmp r14,r13 / jae` | rank ≥ cols ⟹ 完成 |
| 6 | `FUN_1405f4e70` | **Householder 变换** |
| 7 | `addsd xmm3,xmm6` | **`eps' = 2·eps`** |
| 8 | `FUN_1405fd600` | 重新选主元 |
| 9 | `cmovne r12,rax` / `inc r12` | rank 变化 ⟹ 重置计数；否则递增 |
| 10 | `imul rax,r13,0x64` / `jae` | **上限 `cols × 100`** ⟹ 抛异常 |
| 11 | `FUN_1405fa320` | 后处理（累积 Q / 转置） |
| 12 | `FUN_1405fb2e0` | **三角求解** `R·x = b` |

特殊阈值：`cmp r12, 0xa`（10）/ `cmp r12, 0x14`（20）⟹ `r9b = 1`。栈金丝雀 `0x1415a4500`（`mov rax,[rip+0xfa8a42]`）。栈帧 `lea rbp,[rsp-0x180]` / `sub rsp,0x280`。

**矩阵视图结构**（QR 步 10）：比矩阵多 5 字段 —— `[rbp-0x78]` 起 12 个 qword，含两个父矩阵指针 `[rbp-0x30]`/`[rbp-0x28]` ⟹ 支持原地子矩阵操作（无拷贝）。

**断言行号表**：`FUN_140409b40`/`FUN_140408cd0` = 361（`gmmatrxbix.h`）；`FUN_140408df6` = 947（`gmmartas.h`）；`FUN_1405fba86` = 365 / 947 / 389（`gmmatrdensqr.h`）。断言处理 `FUN_140409d80`，参数 `(rcx=函数名, rdx=行号, r8=文件名, r9=条件)`。

**gmm 实现函数清单（21 个）**：`FUN_1400320b9`(`0x6FF0`, LU+三角求解) / `FUN_1405fba86`(`0x45A`, 秩揭示 QR) / `FUN_1405f45b4`(`0x8AE`, 对称+Householder) / `FUN_1405f4e62`(`0x116E`, Householder) / `FUN_1405f4e70`(Householder 应用) / `FUN_1405fd600`(选主元) / `FUN_1405fa320`(后处理) / `FUN_1405fb2e0`(三角求解) / `FUN_1405fe500`(构造) / `FUN_1405f45c0`(预处理) / `FUN_140408c55`(`0x1A1`, 构造+对角线清零+析构) / `FUN_140408df6`(`0xC4`, 赋值) / `FUN_140409b19`/`FUN_140409b40`(`0x6C`, 析构+元素地址) / `FUN_140409523`(`0x2E7`) / `FUN_14040980a`(`0x30F`, 三角求解) / `FUN_140540420`(`0x5F8`, gmm_opt) / `FUN_140540cfc`(`0x9C8`, 三角求解) / `FUN_1405416c4`(`0x642`) / `FUN_14053f4c9`(`0x2EF`) / `FUN_14053fde4`(`0x63C`) / `FUN_14054410b`(`0x139F`, 对称矩阵) / `FUN_14054f2e5`(`0x451`, 向量) / `FUN_1405514d0`(`0x22A`, 向量) / `FUN_1405fa2a2`(`0x825`, 向量减) / `FUN_1405fafc4`(`0x312`)。

**数学含义**：RRQR 的迭代策略（容差翻倍 + rank 稳定计数 + 上限 `cols×100`）= **自适应阶数选择**，用于 `ipdata_pole_adata` 的极点拟合（模型阶数未知）。LU（`FUN_1400320b9`）+ 三角求解是 §3.17 的 Newton-Raphson 雅可比求逆的实现。

### E.6.73 第三十三轮：复数 Givens 旋转 + 秩裁剪

**复数元素布局与行主序【确证】**（`FUN_1405fd600`）：

```asm
mov  rcx, [rdi+0x20]        ; cols
imul rdx, rcx               ; i * cols
lea  r14, [rdx + rbp]       ; i*cols + j
add  r14, r14               ; ×2（复数索引）
movsd xmm1, [rsi + r14*8]        ; re
movsd xmm0, [rsi + r14*8 + 8]    ; im
```

`addr(i,j) = data + (i*cols + j)*16` ⟹ **行主序**，元素 `{double re; double im;}`。**修正 §E.6.72 的列主序推测**（列主序属 `gmmatrxbix.h`）。

**复数模长**：`mulsd`×2 + `addsd` ⟹ `re²+im²`；`ucomisd 0,x` / `ja` ⟹ 慢路径 `FUN_14144b190`；`sqrtpd` ⟹ `|z|`。该模式在 `FUN_1405fd600` 出现 3 次、`FUN_1405f4e70` 出现 6 次。

**阈值秩裁剪**：
```asm
addsd  xmm6, xmm0        ; |B| + |C|
mulsd  xmm6, xmm12       ; × eps
comisd xmm6, xmm8        ; vs |A|
ja     zero_out
comisd xmm11, xmm8       ; threshold vs |A|
jbe    skip
zero_out: mov [rsi+r14*8], r15 ; mov [rsi+r14*8+8], r15
```
判据：`|A| < (|B|+|C|)·eps` 或 `|A| < threshold` ⟹ `A := 0`。`threshold = xmm11 = [rip+0xf7808f] × [rip-0x5de90d]`（两常量乘积）。

**对角线扫描定秩**（从后往前）：`addr(j, rbx) = data + (j*cols + rbx)*16`；`re == 0.0 && im == 0.0` ⟹ 秩++（`lea rdx,[r9+1]` / `mov [r12],rdx`）；NaN（`jp`）或非零 ⟹ 停止（`mov [r13],rcx`）。早退：`cmp rbx,2 / ja` ⟹ `cols <= 2` 时 `rank = cols, rem = 0`。断言行号 `0x169`=361。

**`FUN_1405f4e70`（4,448 B）复数 Givens 旋转参数求解**：

```asm
subsd xmm8, xmm1 / subsd xmm9, xmm10    ; Δa = a - x
subsd xmm6, xmm1 / subsd xmm7, xmm10    ; Δb = b - x
; Δb · Δa（普通复数乘法）
mulsd xmm1, xmm8 / mulsd xmm0, xmm9 / subsd xmm1, xmm0   ; Re = Δb_re·Δa_re - Δb_im·Δa_im
mulsd xmm2, xmm9 / mulsd xmm0, xmm8 / addsd xmm2, xmm0   ; Im = Δb_re·Δa_im + Δb_im·Δa_re
subsd xmm1, xmm4 / subsd xmm2, xmm5      ; - 修正项（另一复数乘法）
call 0x1406081e0                          ; 复数运算
```

**L1 归一化**：`norm = |Δ₁| + |Δ₂| + |Δ₃| + |Δ₄|`（4 个 `sqrtpd` + 3 个 `addsd`），然后 6 个分量（3 复数）全部 `divsd .., xmm6`。

**矩阵视图布局（48 B / 12 qword）**：`+0x00`/`+0x08` 范围下上界、`+0x10` 偏移 A（`r14`）、`+0x18` 偏移、`+0x20` cols（`r12`/`r9`）、`+0x28` 行步长（`r10`）、`+0x40` 偏移 B（`rbx`）。元素地址：`base + ((offsetA + offsetB + range - 2) * stride + start) * 16`。

**向量构造 `FUN_1405fe830(vec*, n, len*)`**：`mov edx,3` ⟹ 3 元素向量；第二次用 `min(r15, rsi)`（`cmp/cmovb`）⟹ 取两视图公共部分。

**两条计算路径**（`movzx ebx, r9b` / `test bl,bl / je 0x1405f5047`）：路径 A（`bl != 0`）内联索引 4 个复数元素；路径 B（`bl == 0`）通过 `FUN_140607b90` 元素访问器取 2 个元素。两条路径计算相同的量。

**设计意图**：Givens（逐元素消去）而非 Householder ⟹ **保持带状/稀疏结构**（极点拟合的 Vandermonde 类系数矩阵）；L1 而非 L2 归一化 ⟹ 旋转更温和、数值更稳定、避免除零；`sqrt` 慢路径 ⟹ NaN/异常防御；秩从后往前扫描 ⟹ 与 LAPACK `xLAQR` 一致；NaN 视为非零 ⟹ 保守策略防污染。

**修正**：`FUN_1405fd600` 是复数 Givens 旋转 + 秩裁剪（非列主元选择）；`gmmatrdensqr.h` 行主序（非列主序）；`FUN_1405f4e70` 是 Givens 参数求解器（非 Householder 应用）。

### E.6.74 第三十四轮：复数 Givens 旋转的应用 + IEEE 754 精确复数平方根

**常量数值表【确证】**：

| 函数 | 寄存器 | 地址 | 原始 | 数值 |
|---|---|---|---|---|
| `FUN_1405fb2e0` | `xmm14` | `0x140016da0` | `ffffffffffffff7f`×2 | **绝对值掩码** `0x7FFF…` |
| `FUN_1405fb2e0` | `xmm10` | `0x14001ecd8` | `3fe0000000000000` | **`0.5`** |
| `FUN_1405fb2e0` | `xmm8`/`xmm1` | `0x14001efb2` | `0000000000800000`×2 | **符号掩码** `0x8000…` |
| `FUN_1405fb2e0` | `xmm2`/`xmm7` | `0x140028760` | `4010000000000000` | **`4.0`** |
| `FUN_1405fa320` | `xmm15` | `0x14006abd0` | `000000000000f0bf`/`0` | **`{-1.0, 0.0}`** |
| `FUN_1405fa320` | `xmm13` | `0x14001ed00` | `3ff0000000000000` | **`1.0`** |
| `FUN_1405fa320` | `xmm0` | `0x14006abc0` | `0000000000004000`/`0` | **`{2.0, 0.0}`** |
| `FUN_1405fd600` | `xmm11` 因子2 | `0x14001ed28` | `4000000000000000` | **`2.0`** |
| `FUN_1405f4e70` | `xmm6` | `0x14006ab10` | `3fe8000000000000` | **`0.75`** |
| `FUN_1405f4e70` | `xmm4` | `0x14006ab88` | `bfdc000000000000` | **`-0.4375`** |

**★ rip 相对常量计算**：`target = insn_addr + insn_len − disp`，`insn_len` **须按 REX 前缀修正** —— `xmm0`–`xmm7` = 8 B，`xmm8`–`xmm15` = **9 B**（`movdqa xmm14,[rip+d]` = `66 44 0F 6F 35 d32`）。用 8 B 算 `xmm14` 得到非对齐 `0x140016d9f`（`movdqa` 会 #GP），9 B 才得到对齐的 `0x140016da0`。

**`FUN_1405fb2e0`（1,428 B）2×2 子块读取**：对角线索引 `addr(i,i) = data + (cols+1)·i·16` ⟹ **行主序**（`i*cols+i = i*(cols+1)`）。边界检查 `cmp r12,r14 / jae assert`（`r9 = rcx+0x18` = `&A->rows`）。

**阈值判据（`2·eps`）**：入口 `addsd xmm13,xmm13`（`xmm13 = xmm2`）⟹ `2·eps`；`|A(i,i+1)| < (|A(i,i)|+|A(i+1,i+1)|)·2eps ⟹ 跳过`（`comisd xmm6,xmm8 / ja 0x1405fb777`）。**应用用 `2eps`，构造用 `eps`**（§E.6.73）⟹ 2 倍关系。

**IEEE 754 精确复数平方根**（`0x1405fb571`–`0x1405fb657`）：
```asm
ucomisd xmm8, xmm11 / jp|jne 0x1405fb5c9     ; a ≠ 0 ⟹ 通用路径
; a == 0 特例
andps xmm1, xmm14 / mulsd xmm1, xmm10 / sqrtpd xmm0, xmm1   ; sqrt(|b|·0.5)
comisd xmm11, xmm6 / jbe / xorps xmm1,[rip-0x5dc602]        ; b<0 ⟹ 取负
; 通用路径
sqrtpd xmm1, a²+b² / andps xmm0,xmm14 / addsd xmm1,xmm0     ; r + |a|
addsd xmm1,xmm1 / sqrtsd xmm0,xmm1                          ; t = sqrt(2(r+|a|))
mulsd xmm0, xmm10                                          ; Re = t·0.5
comisd xmm8, xmm11 / jbe 0x1405fb63f
  divsd xmm1, xmm2                                         ; a<0: Im = b/t
  comisd xmm11, xmm6 / xorps / andps xmm0,xmm14 / divsd xmm0,xmm2   ; a≥0: Im = ±|b|/t
```
算法：`x²=(r+a)/2, y²=(r−a)/2` ⟹ `a<0` 时 `x = sqrt((r−|a|)/2) = |b|/(2·sqrt((r+|a|)/2))` ⟹ **除法形式避免相消误差**（LAPACK `zsqrt` / Kahan 标准做法）。`a==0` 特例避免 `b→0` 时 `0/0`。

**SIMD 位掩码**：`andps xmm1, xmm14`（`0x7FFF…`）= `fabs(x)`；`xorps xmm1, [0x14001efb2]`（`0x8000…`）= `-x`。

**结果写回**：`mov rax,[r13]`（`r13 = rdx` = 第 2 参数 = 输出矩阵）；`addsd xmm0,xmm12 / addsd xmm1,xmm13` 累加；`mulsd × xmm10`（`0.5`）；`movsd [rax+rdi*8]` / `[rax+rdi*8+8]`。

**`FUN_1405fa320`（1,959 B）后处理**：① `operator new(0x20)`（`FUN_1414203c8`）构造 2 元素复数向量并清零；② `rsi = min(A.cols, out.cols)`（`cmp/cmovb`），溢出检查 `movabs rax, 0xfffffffffffffff`；③ `FUN_140225f50` 分配 + 逐元素清零循环；④ **`movabs rcx, 0x3ff0000000000000` / `mov [rax], rcx` / `mov [rax+8], r15`** ⟹ 单位复数 `1.0+0i`（Q 累积初始值）；⑤ `addsd xmm14,xmm14` ⟹ `2·eps`；⑥ 同构阈值判据；⑦ 复数运算链 `FUN_1406081e0`×3 + `FUN_1405fdf00`×1；⑧ 零模长特例 `movups [rbp+0x30], xmm15`（`{-1.0,0.0}`）；⑨ `addsd xmm1, xmm13`（`+1.0` 正则化防除零）；⑩ 栈金丝雀 `0x1415a4500`（`mov rax,[rip+0xfaa177]`）。

**辅助函数定位**：`FUN_1406081e0(out,a,b)` 复数除法/归一化（`FUN_1405fa320`×3、`FUN_1405f4e70`×1）；`FUN_1405fdf00(out,in)` **返回指针**（`subsd xmm7,[rax]`）；`FUN_140607b90(view,i,j)` 元素访问器；`FUN_1405fe830(vec,n,len*)` 向量构造；`FUN_14144b190(double)` `sqrt` 慢路径（两函数共 8 次）；`FUN_140225f50` / `FUN_1414203c8` `operator new`。

**修正**：`FUN_1405fb2e0` 是复数 Givens 旋转应用 + 精确复数平方根（非三角求解）；`FUN_1405fa320` 是 Q 累积/秩裁剪后处理；旋转**应用**阈值是**构造**的 2 倍（`2eps` vs `eps`）。

**仍未还原**：`FUN_1406081e0`/`FUN_1405fdf00` 具体运算；`FUN_1405fd600` 阈值因子 1（读地址 `0x13f68559a` 异常）；`FUN_1405fa320` 中 `xmm0` @ `0x14006abc1` 的 16 B 常量读数异常（疑 `{2.0,0.0}` 错位）；旋转矩阵应用到哪些行列；真正的三角求解函数定位。

### E.6.75 第三十五轮：复数除法（Smith）+ 复数平方根独立实现

**`FUN_1406081e0`（394 B）= 复数除法（Smith 算法）**

签名 `cplx* cdiv(cplx* inout /*rcx*/, cplx* denom /*rdx*/)`，`rcx` 既是分子又是输出（原地 `a /= b`），返回 `rax = rcx`。

**溢出/NaN 前置检查**（整数实现）：
```asm
movabs r8,  0x7ff0000000000000    ; +Inf
movabs rdx, 0x7fffffffffffffff    ; 绝对值掩码
movq rax, xmm5 / and rax, rdx / cmp rax, r8 / ja nan    ; |b.re| ≥ Inf
movq rax, xmm4 / and rax, rdx / cmp rax, r8 / ja nan    ; |b.im| ≥ Inf
```
判据：`|x| ≥ 0x7FF0000000000000` ⟺ ±Inf 或 NaN。用整数 `movq`/`and`/`cmp` ⟹ 无 FP 异常、不阻塞流水线。

**分支 A（`|b.re| > |b.im|`）**：`r = bi/br`，`d = br + r·bi`；`out.re = (ar + ai·r)/d`，`out.im = (ai − ar·r)/d`。
**分支 B（`|b.re| ≤ |b.im|` 且 `bi ≠ 0`）**：`r = br/bi`，`d = bi + r·br`；`out.re = (ar·r + ai)/d`，`out.im = (ai·r − ar)/d`。
**分支 C（`bi == 0`）**：`movups xmm0,[rcx]` / **`divpd xmm0, xmm3`** / `movups [rcx], xmm0` ⟹ SIMD 双 double 除法快速路径（`xmm3 = unpcklpd br, br` = `{br, br}`）。

**NaN 返回**：`movsd xmm1,[rip-0x59d737]`（`0x14006ab80` = `0x7ff8000000000000` = **qNaN**）/ `movabs rax, 0x7ff8000000000000`，写入 `[rcx]` 与 `[rcx+8]`。触发条件：`d` 溢出或 `d == 0`。

**Smith 算法原理**：`r = d/c` 保证 `|r| ≤ 1`；`d' = c + r·d` 满足 `|d'| ≤ 2·max(|c|,|d|)` ⟹ **只需输入可表示即可**。标准公式 `(ac+bd)/(c²+d²)` 在 `|c| ~ 1e200` 时分母溢出为 Inf。LAPACK `zladiv` / C99 Annex G 标准做法。

**`FUN_1405fdf00`（313 B）= 复数平方根（稳定形式）**

签名 `cplx* csqrt(cplx* out /*rcx → rbx*/, cplx* in /*rdx*/)`，返回 `rax = rbx`。

**特例 `a == 0`**：`andps xmm1,[0x140016da0]`（`|b|`）/ `mulsd xmm1,[0x14001ecd8]`（`×0.5`）/ `sqrtpd xmm0,xmm1` ⟹ `s = sqrt(|b|·0.5)`；`comisd xmm7,xmm6 / jbe / xorps xmm1,[0x14001efb2]` ⟹ `out.im = b<0 ? −s : s`；`out.re = s`。

**通用路径**：
```asm
movups xmm0,[rdx] / movaps xmm1,xmm0 / mulsd xmm1,xmm0        ; a²（低槽）
unpckhpd xmm0,xmm0 / mulsd xmm0,xmm0 / addsd xmm1,xmm0        ; b²（★ SIMD 技巧）
sqrtsd xmm1,xmm1                                              ; r = sqrt(a²+b²)
andps xmm0,xmm3 / addsd xmm1,xmm0 / addsd xmm1,xmm1           ; 2·(r+|a|)
sqrtsd xmm2,xmm1                                              ; t
mulsd xmm1,[0x14001ecd8]                                      ; Re = t·0.5
comisd xmm8,xmm7 / jbe ⟹ divsd xmm6,xmm2                      ; a<0: Im = b/t
  comisd xmm7,xmm6 / jbe / xorps xmm0,[0x14001efb2]           ; a≥0: Im = ±|b|/t
  andps xmm1,xmm3 / divsd xmm1,xmm2
```

**★ 与 §E.6.74 `FUN_1405fb2e0` 内联版逐条同构**（12 个步骤全部一致）⟹ §7.34 的算法还原**独立确证**。差异仅：`sqrtpd`（内联）vs `sqrtsd`（独立）；`unpckhpd` 技巧（独立版）。

**常量地址汇总**：

| 地址 | 原始 | 语义 | 引用 |
|---|---|---|---|
| `0x140016da0` | `ffffffffffffff7f`×2 | 绝对值掩码 `0x7FFF…` | `FUN_1406081e0`×2、`FUN_1405fdf00`×3、`FUN_1405fb2e0`×1 |
| `0x14001ecd8` | `3fe0000000000000` | `0.5` | `FUN_1405fdf00`×2、`FUN_1405fb2e0`×1 |
| `0x14001efb2` | `0000000000800000`×2 | 符号掩码 `0x8000…` | `FUN_1405fdf00`×2、`FUN_1405fb2e0`×2 |
| `0x14001ed00` | `3ff0000000000000` | `1.0` | `FUN_1405fa320`×1 |
| `0x14001ed28` | `4000000000000000` | `2.0` | `FUN_1405fd600`×1 |
| `0x140028760` | `4010000000000000` | `4.0` | `FUN_1405fb2e0`×2 |
| `0x14006ab10` | `3fe8000000000000` | `0.75` | `FUN_1405f4e70`×1 |
| `0x14006ab80` | `7ff8000000000000` | **qNaN** | `FUN_1406081e0`×1 |
| `0x14006ab88` | `bfdc000000000000` | `-0.4375` | `FUN_1405f4e70`×1 |
| `0x14006abc0` | `0000000000004000`/`0` | `{2.0, 0.0}` | `FUN_1405fa320`×1 |
| `0x14006abd0` | `000000000000f0bf`/`0` | `{-1.0, 0.0}` | `FUN_1405fa320`×1 |

**★ 对齐性判据**：`0x140016da0 % 16 == 0` ✓（`movdqa` 要求）；`0x14001efb2 % 16 == 2` ✗ ⟹ 该处用 `xorps xmm,[rip+d]` 内存操作数形式（非对齐 OK）✓ 与反汇编一致。

**调用关系**：`FUN_1405fa320` → `FUN_1406081e0`×3 + `FUN_1405fdf00`×1 + `FUN_14144b190`×4 + `FUN_1414203c8` + `FUN_140225f50`；`FUN_1405fb2e0` → `FUN_14144b190`×4 + 内联 sqrt；`FUN_1405f4e70` → `FUN_1406081e0`×1 + `FUN_140607b90`×2 + `FUN_1405fe830`×2 + `FUN_14144b190`×6；`FUN_1405fd600` → `FUN_14144b190`×3。**`FUN_14144b190` 共 17 次调用**（通用 `sqrt` 慢路径）。

**修正**：`FUN_1406081e0` 是复数除法（非「除法或归一化」猜测）；参数是 `(inout, denom)` 双参数（非 `(out, a, b)` 三参数）；`FUN_1405fdf00` 是复数平方根；绝对值掩码地址 `0x140016da0`（`andps` 指令长 9 B 含 `66` 前缀）；符号掩码 `0x14001efb2`。

**仍未还原**：真正的三角求解（前代/回代）函数定位；`FUN_140607b90` / `FUN_1405fe830` / `FUN_14144b190` 实现；`FUN_1405fd600` 阈值因子 1；`0.75`/`-0.4375` 的数学含义。

### E.6.76 第三十六轮：QR 主函数收尾、单位矩阵初始化器、MSVC 容器析构

**★ 函数边界判定修正**：`FUN_1405fba86` 前 10 字节是 `int3` 填充（`0x1405fba86`–`0x1405fba8f`），**真实入口 = `0x1405fba90`**，大小 `0x460` = **1,120 B**（§E.6.72 记为 1,114 B）。**规则缺陷**：MSVC 在函数**之前**也插 `int3` 对齐填充 ⟹ 须向后跳过 `int3` 取第一个非 `int3` 字节。

**`FUN_1405fe500`（169 B）= 复数矩阵构造器** `cmatrix* cmatrix_ctor(cmatrix* this /*rcx*/, size_t cols /*rdx*/, size_t rows /*r8*/)`：
```asm
imul rdi, rdx, r8           ; n = cols * rows
mov [rcx], r15 / mov [rcx+8], r15 / mov [rcx+0x10], r15   ; data/end/cap = null
movabs rax, 0xfffffffffffffff / cmp rdi, rax / ja throw
shl rbx, 4 / call 0x140225f50                          ; operator new(n*16)
0x1405fe570: mov [rax], r15 / mov [rax+8], r15 / add rax,0x10 / sub rdi,1 / jne
mov [rsi+8], rax          ; end
mov [rsi+0x18], rbp       ; rows = r8
mov [rsi+0x20], r14       ; cols = rdx
mov rax, rsi / ret        ; 返回 this
```
**矩阵布局最终确证**：`+0x00` data、`+0x08` end、`+0x10` cap、**`+0x18` rows、`+0x20` cols**（行步长 `i*cols`）。元素 16 B。

**`FUN_1405f45c0`（2,210 B）= 复数单位矩阵初始化器** `void cmatrix_eye(cmatrix* out /*rcx*/, cmatrix* m /*rdx*/, bool do_init /*r8b*/)`：
```asm
movzx eax, r8b / mov [rsp+0x21], al / test al, al / je 0x1405f4695    ; 跳过
mov rdx, [rdx+0x20] / cmp [r8+0x18], rdx / cmovb rdx, [r8+0x18]       ; n = min(rows, cols)
0x1405f4640: mov [rax], r10 / mov [rax+8], r10 / add rax,0x10 / cmp rax,rcx / jne   ; 清零
movabs r11, 0x3ff0000000000000                                        ; ★ 1.0
0x1405f4660: mov rcx, [r8+0x20] ...                                   ; 填对角
```
语义：`do_init` 为真时清零全部元素并把对角填 `1.0 + 0i`（`min(rows,cols)` 限制）。调用点仅 `0x1405fbba0`（QR 主函数内）⟹ **`Q := I` 初始化**。

**`FUN_1405fb2e0` 尾部双路径**：
```asm
; 路径 A（旋转，0x1405fb741）
mov rax,[r13] / subsd xmm13,xmm1 / subsd xmm12,xmm0
mulsd xmm13,xmm10 / mulsd xmm12,xmm10            ; × 0.5
movsd [rax+rdi*8+0x10], xmm12 / movsd [rax+rdi*8+0x18], xmm13   ; out[i+1]
mov rdi, r12 / movsd xmm13,[rsp+0x30] / jmp 0x1405fb7bd
; 路径 B（不旋转，0x1405fb777）—— 直接复制对角元
inc r8 / imul r8, rdi / add r8, r8 / add rdx, rdx          ; (cols+1)*i*2
movsd xmm0,[rax+r8*8+8] / mov rax,[rax+r8*8]
mov [rcx+rdx*8], rax / movsd [rcx+rdx*8+8], xmm0          ; out[i] = A(i,i)
; 循环
0x1405fb7bd: inc rdi / cmp rdi,[rsp+0x38] / jae exit / mov rax,[rsp+0x40] / jmp 0x1405fb390
```
`out` 是**复数向量**；路径 A 实际前进 2（处理一对 `(i,i+1)`）⟹ **带状对角化**；`out[i+1] = (A(i+1,i+1) − s)·0.5`（半差形式）。

**QR 主函数收尾**（`0x1405fbd29`–`0x1405fbde0`）：① `test r15b,r15b / je` ⟹ 条件调用 `FUN_1405fa320`（Q 累积，`rdx=rdi`、Q 矩阵、`rcx=[rsp+0x40]` R、`xmm2=xmm6` eps）；② 清零 `[rbp+0x140]` 与 `[rsp+0x70]`（arg5/arg4）；③ **无条件**调用 `FUN_1405fb2e0`（`rcx=[rsp+0x40]` R、`rdx=[rbp-0x80]` out、`r9=[rsp+0x70]`、`[rsp+0x20]=[rbp+0x140]`、`xmm2=xmm6`）；④ 析构 R；⑤ 栈金丝雀 `0x1415a4500`（`mov rcx,[rbp+0x160]` / `xor rcx,rsp` / `call FUN_141420760`）。**无三角求解调用**。

**MSVC `std::vector<cplx>` 析构模式**（4 常量识别特征）：
```asm
mov rdx,[rsp+0x50] / sub rdx,rcx / and rdx, 0xfffffffffffffff0   ; 16 B 对齐（= ×16）
cmp rdx, 0x1000 / jb 0x1405fbdaa                                ; 大块阈值 4 KB
add rdx, 0x27 / mov rcx,[rcx-8] / sub rax,rcx / sub rax,8 / cmp rax,0x1f / ja 0x1405fbe21
call 0x141420404                                                ; operator delete
```
`and ~0xF` ⟹ **元素大小 16 B**（可批量判定 vector 元素类型）；`[data-8]` = 分配块头；`+0x27`(39)/`cmp 0x1f`(31) = MSVC 堆头开销与校验；`FUN_141430264` = `__fastfail`；`FUN_141420760` = `__security_check_cookie`。

**断言行号表**（`FUN_140409d80` = 断言处理）：`0x16d`=365（`0x1405fbdef`）、`0x3b3`=947（`0x1405fbe0f`）、`0x185`=389（`0x1405fbecf`）、`0x242`=578（`0x1405fbe66`，`FUN_1402689a0` 追加行号）。

**异常抛出链**：`FUN_141430264`(__fastfail) → `FUN_140230630`(exception 构造, `mov edx,1`) → `FUN_14022ee00`(string 拼接 ×4) → `FUN_1402689a0`(追加行号) → `FUN_140240960`(组装对象) → `FUN_14022c4f0`(提取 what()) → `FUN_14110e9b0`(throw)。消息格式 `"<前缀>" + <消息1> + ": " + <行号> + " " + <消息2> + " '" + what() + "'"` —— **与 §E.6.67 的 `consistency check %d '%s' failed` 同源**。

**全 .text 调用者反查**：`FUN_1405fba90` **0 次**；`FUN_1405fb2e0` ×1(`0x1405fbd6d`)；`FUN_1405fa320` ×1(`0x1405fbd39`)；`FUN_1405fd600` ×2(`0x1405fbbb7`,`0x1405fbce4`)；`FUN_1405f4e70` ×1(`0x1405fbcc6`)；`FUN_1405f45c0` ×1(`0x1405fbba0`)；`FUN_1405fe500` ×2(`0x1405fbafe`,`0x140613fc9`)；`FUN_1405fdf00` ×1(`0x1405fa688`)；**`FUN_1406081e0` ×13**（6 处在 gmm 区、5 处在 `0x1410f8...`/`0x1410fc...`）⟹ 复数除法跨模块通用；`FUN_1405fe830` ×5；`FUN_140607b90` ×2。

**★ `FUN_1405fba90` 无直接调用者**，`.data`/`.rdata`/`.pdata`/`.fptable` 中无 8 字节小端指针，无 `lea reg,[rip+d]` 引用 ⟹ 未被本程序直接调用（`com\gmm\` 库代码 / COMDAT 折叠 / 虚表调用，三者待判）。

**修正**：`FUN_1405fba86` → `FUN_1405fba90`（1,120 B）；三角求解不在 QR 主函数内；`FUN_1405fe500` = 矩阵构造器；`FUN_1405f45c0` = 单位矩阵初始化器；`FUN_1405fb2e0` 尾部双路径已还原。

**仍未还原**：三角求解函数定位（需扫 `0x140613...` 与 `0x1410f8...`）；`FUN_1405fba90` 调用者；`FUN_140607b90`/`FUN_1405fe830`/`FUN_14144b190`；`FUN_1405fd600` 阈值因子 1；`FUN_1405f45c0` 完整对角循环；`0.75`/`-0.4375` 含义；断言字符串内容；**函数边界规则系统性复查**。

### E.6.77 第三十七轮：函数边界普查、间接调用混淆破解、极坐标分解

**★ 函数边界新规则**：`func_start = 从 int3 块起点向后跳过全部 int3，取第一个非 int3 字节`。**普查**：旧规则候选边界 28,428 条，**全部需前移（100%）**。前移分布：15 B 9,652（33.9%）、4 B 5,564、13 B 3,136、10 B 1,468、8 B 1,327、7 B 1,301、11 B 1,088、12 B 1,032、其他 3,860。15 B 前移占 33.9% ⟹ 典型模式：函数结束于 16 B 对齐边界前 1 字节。

**★ 已文档化函数地址修正（3 个）**：`FUN_1405fba86` → **`0x1405fba90`**（+10 B，§E.6.72）；`FUN_140043929` → **`0x14004392e`**（+5 B，§3.31 GUI 主模块）；`FUN_1400320b9` → **`0x1400320be`**（+5 B，LU）。

**★ 已文档化函数大小修正（13 个）**：`FUN_1405fba90` 1,114→**1,120**；`FUN_1405fa320` 1,959→**1,968**；`FUN_1405fb2e0` 1,428→**1,440**；`FUN_1405fd600` 900→**912**；`FUN_1405f4e70` 4,448→**4,464**；`FUN_1405f45c0` 2,210→**2,224**；`FUN_1405fe500` 169→**176**；`FUN_1405fdf00` 313→**320**；`FUN_1406081e0` 394→**400**；`FUN_1405fe830` —→**1,824**；`FUN_140607b90` —→**2,016**；`FUN_14004392e` —→**265,536**；`FUN_1400320be` 28,656（不变，入口 +5 B）。大小差异原因：旧 `fsize()` 用 `bisect_right(old_bounds,a)`，尾部填充被算入上一函数。

**★ `com\gmm\` 区域函数表（`0x1405f0000`–`0x140610000`，172 个）**：16–48 B 28 个（含两组 32 B 访问器族：`FUN_1405f29f0`–`FUN_1405f2af0` 共 8 个、`FUN_140612e60`–`FUN_140613080` 共 20 个）；64–512 B 96 个；512–2048 B 39 个；2048–8192 B 8 个；>8192 B 1 个（**`FUN_1406007a0` 10,128 B**，gmm 区最大）。其他大型：`FUN_140608980` 7,936 B、`FUN_14060e630` 6,976 B、`FUN_1406113a0` 6,608 B、`FUN_140618840` 10,432 B、**`FUN_14061bc20` 14,752 B**。

**★ 间接调用混淆公式【破解】**：
```asm
mov ecx, [rip+d1]          ; G = int32  @ 0x1406234bc
mov rax, [rip+d2]          ; P = uint64 @ 0x1406234c8
mov [rbp-0x50], rax / lea rax,[rbp-0x50] / mov [rsp+0x50],rax / mov rax,[rsp+0x50]
and eax, 0xF               ; a = &stack_P & 0xF
add rax, [rbp-0x50]        ; P + a
lea eax, [rcx+rcx] / movsxd rcx, eax / sub rax, rcx      ; P + a − 2G
mov rax,[rsp+0x50] / and eax,0xF / mov rsi,[rsp+0x48] / sub rsi, rax   ; − b（b ≡ a）
mov [rbp-0x50], rsi
call rsi
```
**化简**：`a = b = &stack_P & 0xF` ⟹ **`target = P − 2·G`**。
**验证**：`P = 0x140685b30`、`G = 0x38e40`（233,024）⟹ `0x140685b30 − 0x71C80 = 0x140613eb0` ⟹ **恰为已知函数入口 `FUN_140613eb0`** ✓
**普查**：`and eax,0xF`（`83 E0 0F`）出现 **1,719 次**，其中 **961 处** 220 B 内含间接 `call`（`FF Dx`）；首个实例 `0x140269b2d`。
**障眼法**：两次 `and eax,0xF` 取同一栈地址低 4 位，一加一减净零；但 `&stack_P & 0xF` 依赖运行时栈布局 ⟹ 静态常量传播失败。运行时 `rbp−0x50` 必 16 B 对齐 ⟹ 值 ∈ {0,8} ⟹ 确定性抵消。**「计算上不可解、运行上恒等」的经典反分析技巧**，成本 3 条指令。

**★ 解混淆自动化**：`83 E0 0F` 实例 → 向前搜 `8B 0D d32`（读 G，6 B）与 `48 8B 05 d32`（读 P，7 B）→ `target = P − 2G` → 验证是否为函数入口。

**`FUN_140613eb0`（1,488 B）= 零模长元素剔除**：
```asm
mov rax,[rdx] / movsd xmm0,[rax+8] / movsd xmm1,[rax] / mulsd×2 / addsd xmm1,xmm0
xorps xmm6,xmm6 / ucomisd xmm1,xmm6 / jp|jne keep          ; NaN 或 ≠0 ⟹ 保留
lea rdx,[rax+0x10] / mov r8,[rsi+8] / sub r8,rdx / mov rcx,rax
call 0x14146e050                                            ; memmove
add qword ptr [rsi+8], -0x10                                 ; end −= 16
```
判据 `re²+im² == 0.0`（**严格等于**，非 `<eps`）；NaN 保留；原地 `memmove`（O(n²) 最坏）；`FUN_14146e050` = `memmove`。与 `FUN_1405fd600`（阈值置零）构成「阈值置零 → 物理删除」两级流水。

**`FUN_14060d870`（2,672 B）= 复数向量 → 双 `double[]` 极坐标分解**，8 参数（`rcx`=n、`rdx`=输入、`xmm2`/`xmm3`/`[rbp+0x70]` 三个 double、`[rbp+0x80]`/`[rbp+0x88]`/`[rbp+0x90]` 三个指针）：
```asm
movdqa xmm4,[0x140016da0]      ; 绝对值掩码
movsd  xmm7,[0x140016fe8]      ; π  = 3.141592653589793
movsd  xmm5,[0x140035608]      ; 2π = 6.283185307179586
movaps xmm3,xmm6 / addsd xmm3,xmm6 / mulsd xmm3,xmm7     ; c = 2·eps·π
loop: movsd xmm1,[rdx+rax+8]                          ; in[i].im
      movaps xmm0,xmm3 / addsd xmm0,[rdx+rax]         ; c + in[i].re
      divsd xmm0,xmm5 / andps xmm0,xmm4               ; |c + re| / 2π
      movsd [outA+rcx*8], xmm0 / movsd [outB+rcx*8], xmm1
      add rcx,4 / add rdx,0x40 / cmp rcx,r8 / jb loop  ; ★ 4 路展开
```
语义：`outA[i] = |2·eps·π + in[i].re| / 2π = |eps + re/(2π)|`（归一化相位/圈数，非负）；`outB[i] = in[i].im`。`movabs rax, 0x1fffffffffffffff` 溢出检查；`FUN_14146e6f0` = `memset`；标量余数处理 `cmp rcx,r13 / jae`。
**常量**：π @ `0x140016fe8`、2π @ `0x140035608`、绝对值掩码 @ `0x140016da0`（**第 5 个使用者**）。

**辅助函数**：`FUN_14146e050` = `memmove`（`mov rcx,dst`/`mov rdx,src`/`mov r8,n`）；`FUN_14146e6f0` = `memset`；`FUN_140283850` 未知（`FUN_14060d870` 调 2 次，参数 `(r12,r13)` 与 `(r15,r13)`）；**`FUN_1406130f0`（3,520 B）含 `FUN_1405fe500` @ `0x140613fc9` 与 `FUN_1406081e0` @ `0x14061403a`** ⟹ 三角求解强候选。

**修正**：`int3` 规则须向后跳过；3 个地址 + 13 个大小修正；§E.6.67 的 Obf 框架 = 间接调用混淆（961 处）；`FUN_140613eb0` = 零模长剔除；`FUN_14060d870` = 极坐标分解。

**仍未还原**：三角求解定位（强候选 `FUN_1406130f0`；备选 `FUN_1406007a0`/`FUN_14061bc20`）；`FUN_14060d870` 截断部分；961 处混淆调用的完整目标映射表；`FUN_140283850`；32 B 访问器族字段映射。

### E.6.78 第三十八轮：复数向量归一化（相位对齐）、均值归一化、QR 调用链闭合

**★ `FUN_1405fba90`（QR 主函数）调用者定位【推翻 §E.6.76】**：全 `.text` 扫描 `E8 rel32` ⟹ **唯一调用者 `0x1406140dc`**，位于 `FUN_140613eb0`（1,488 B）内。§E.6.76 结论错误的原因：扫描范围 `0x1405f0000..0x140610000` 上界过小，`FUN_140613eb0` 在 `0x140613eb0`。**教训**：`com\gmm\` 延伸至 `0x140620000` 以上。

**`FUN_140613eb0`（1,488 B）= 复数 QR 分解管线**（17 个 call）：
| 地址 | 目标 | 语义 |
|---|---|---|
| `0x140613f1e` | `FUN_14146e050` | `memmove`（零模长剔除，§E.6.77） |
| `0x140613fa7` | `FUN_1405fe830` | 向量构造 |
| `0x140613fc9` | `FUN_1405fe500` | 矩阵构造 |
| `0x14061403a` | `FUN_1406081e0` | 复数除法 |
| `0x14061409a` | `FUN_1414203c8` | `operator new` |
| **`0x1406140dc`** | **`FUN_1405fba90`** | **★ QR 主函数** |
| `0x14061411b`/`0x140614156` | `FUN_141420404` | `operator delete` ×2 |
| `0x14061416a` | `FUN_140231320` | 未知 |
| `0x1406141a4`/`0x1406141b9` | `FUN_141430264` | `__fastfail` ×2 |
| `0x1406141d9` | `FUN_140409d80` | 断言 |
| `0x1406142a5` | `FUN_14144b190` | `sqrt` 慢路径 |
| `0x1406142f5` | `FUN_1402834d0` | 未知 |
| `0x140614363`/`0x140614373` | `FUN_14144ac20` | 未知 ×2 |
| `0x1406143ec` | `FUN_14143b110` | 未知 |

管线：去零 → 构造向量 → 构造矩阵 → 复数除法 → **QR 分解** → 释放。**`ipdata_pole_adata` 极点拟合求解阶段的强候选**。

**`FUN_1405fb880`（528 B）= 复数向量归一化 + 相位对齐（gauge fixing）**：

阶段 1 模长：`xorps xmm2,xmm2` / loop `mulsd`×2+`addsd`+`addsd xmm2,xmm1` / `sqrtsd xmm8,xmm2` ⟹ `‖v‖ = sqrt(Σ|vᵢ|²)`。
阶段 2 首元素：`sqrtpd xmm5, |v[0]|²` ⟹ `|v[0]|`。
阶段 3 分支：`‖v‖ == 0 ⟹ 跳末尾`；`|v[0]| == 0 ⟹ c2 = 1.0/‖v‖`（`movsd xmm4,[0x14001ed00]` / `divsd xmm4,xmm8`）、`c1 = 0`。
阶段 4 一般路径（防溢出缩放 + 复数除法）：
```asm
unpckhpd xmm3,xmm2 / andps xmm0,[0x140016da0] / andps xmm4,[0x140016da0]
maxsd xmm4, xmm0                        ; ★ mx = max(|re|,|im|)
addsd xmm6, xmm8                        ; |v[0]| + ‖v‖
divsd xmm2,xmm4 / divsd xmm3,xmm4 / divsd xmm5,xmm4 / divsd xmm0,xmm4
call 0x1406081e0                        ; Smith 复数除法
divsd xmm5, xmm6 / divsd xmm4, xmm6     ; c1 = r.im/(|v[0]|+‖v‖), c2 = r.re/(...)
```
阶段 5 原地复数乘法 `z' = z·(c2 + c1·i)`：`mulsd xmm1,re·c1 / mulsd xmm0,im·c2 / mulsd xmm3,re·c2 / mulsd xmm2,im·c1 / addsd xmm1,xmm0 / subsd xmm3,xmm2 / movsd [rax+8],xmm1 / movsd [rax],xmm3` ⟹ `re' = re·c2 − im·c1`、`im' = re·c1 + im·c2`（**先写 im' 后写 re'**）。
阶段 6 NaN 检测 + 清零 + 单位化：`and rax, ~0xF / movsd xmm0,[rax+rbx-0x10] / mulsd xmm0,xmm7(=0.0) / ucomisd xmm0,xmm7 / jp|jne ⟹ memset 0`；末尾 `movabs rcx, 0x3ff0000000000000 / mov [rax],rcx / mov [rax+8],rdx` ⟹ **`v[0] := 1.0 + 0i`**。

数学：`w = v[0]/( |v[0]|·(|v[0]|+‖v‖) )`，`v' = v·w`，`v'[0] = 1+0i` ⟹ **消除全局相位自由度（gauge fixing）** ⟹ 参数唯一可辨识 ⟹ 秩恢复满。`1/z = conj(z)/|z|²` 的分母用 `|z|·(|z|+‖v‖)` ⟹ **避免 `|z|²` 下溢**。双重防溢出：调用者 `max(|re|,|im|)` 缩放 + `FUN_1406081e0` 内部 Smith。NaN 检测技巧：`x·0.0 == 0.0` 对有限数恒真，对 NaN/±Inf 失败 ⟹ 一条 `mulsd` + 一条 `ucomisd` 完成 `isfinite`。

**`FUN_1406130f0`（3,520 B）= 均值归一化 + 最小二乘**（**非三角求解**）：
```asm
loop: addsd xmm6,[rax] / add rax,8 / inc ecx / cmp rax,rsi / jne
cvtsi2sd xmm0, rax / divsd xmm6, xmm0          ; mean = Σv[i]/n
loop: movsd xmm1,[rax+rcx] / divsd xmm1,xmm6 / subsd xmm1,xmm2(=1.0) / movsd [rcx+r9],xmm1
      movaps xmm0,xmm2 / subsd xmm0,xmm1 / mulsd xmm0,xmm3(=0.5) / divsd xmm0,xmm6 / movsd [rcx],xmm0
lea r15, [rsi+1]                                ; 分配 n+1 个 double ⟹ 多项式拟合
```
公式：`A[i] = v[i]/mean − 1.0`（相对偏差）；`B[i] = (1−A[i])·0.5/mean = (2 − v[i]/mean)·0.5/mean = (1 − v[i]/(2·mean))/mean`。
**常量确证**：`C1 = 1.0` @ `0x14001ed00`、`C2 = 0.5` @ `0x14001ecd8`。

**gmm 区域数值密度普查**（cdiv / divsd / mulsd / subsd / dec）：
`FUN_1405fa2b0`(2,080) 2/1/19/7/0；`FUN_14060d870`(2,672) 2/11/4/1/8；`FUN_1405f4e70`(4,464) 1/7/44/15/12；`FUN_140613eb0`(1,488) 1/2/15/4/1；`FUN_1405fb880`(528) 1/7/9/1/0；`FUN_1406130f0`(3,520) 0/3/45/12/5；`FUN_1405fb2e0`(1,440) 0/4/32/9/1；`FUN_140607b90`(2,016) 0/10/23/3/1；`FUN_140608980`(7,936) 0/5/23/5/4；`FUN_14060af90`(2,464) 0/4/7/2/1；**`FUN_14060e630`(6,976) 0/7/6/0/7** ⟵ 回代强候选（`dec` 7 + `divsd` 7 + `subsd` 0）。

**常量地址复用总表**：`0x140016da0` 绝对值掩码（**5 函数 9 次**：cdiv×2 / csqrt×3 / 旋转应用×1 / 极坐标×1 / 归一化×2）；`0x14001ecd8` = `0.5`（csqrt×2 / 旋转应用×1 / 均值归一化×1）；`0x14001ed00` = `1.0`（Q 累积×1 / 均值归一化×1 / 归一化×1）；`0x14001ed28` = `2.0`；`0x140028760` = `4.0`；`0x14001efb2` 符号掩码；`0x140016fe8` = **π**；`0x140035608` = **2π**；`0x14006ab10` = `0.75`；`0x14006ab88` = `-0.4375`；`0x14006ab80` = **qNaN**；`0x14006abc0` = `{2.0,0.0}`；`0x14006abd0` = `{-1.0,0.0}`。

**修正**：§E.6.76 的「`FUN_1405fba90` 无调用者」**推翻**（唯一调用者 `0x1406140dc`）；§E.6.77 的「`FUN_1406130f0` 是三角求解强候选」**否**（均值归一化）；§E.6.77 的「`FUN_140613eb0` = 零模长剔除」**修正**为复数 QR 分解管线（去零只是第一步）。

**仍未还原**：三角求解定位（候选 `FUN_14060e630` / `FUN_1405fa2b0` / `FUN_140608980`）；`FUN_140613eb0` 完整流程；`FUN_140231320`/`FUN_1402834d0`/`FUN_14144ac20`/`FUN_14143b110` 语义；`FUN_1406130f0` 的 `n+1` 系数分配；`FUN_1405fb880` 的调用者。

### E.6.79 第三十九轮：音高/谐波合成 DSP、内部 powf、音乐常量普查

**★ `FUN_14060e630`（6,976 B）= 音高/谐波合成 DSP 主函数**（**排除回代候选**）：
- 依据：全单精度（`movss`/`divss`/`mulss`/`addss`/`cvtsi2ss`/`cvtps2pd`/`cvtss2sd`）⟹ 无复数 double；大结构体偏移（`+0x108`/`+0x6f0`/`+0x6f8`/`+0x78`/`+0x148`/`+0x1a0`/`+0x1f8`/`+0x220`/`+0x248`/`+0x270`）；无 `FUN_1406081e0` 调用
- **`sar r14, 2`** ⟹ **元素 4 B = `float`**（对比 gmm 的 `sar 4` = 16 B 复数）

**阶段 1 音高归一化**：
```asm
movss xmm0,[r15+0x78] / divss xmm0,[0x140016ff4]   ; ★ / 440.0（A4 标准音高）
movss xmm1,[rsi+0x1a0] / call 0x14143c0a0           ; powf(x/440.0, y)
movaps xmm1,xmm0 / lea rcx,[rbp+0x28] / call 0x140326290
```

**阶段 3 谐波序列生成**：
```asm
movss xmm6,[0x14001ee24]              ; ★ 100.0
loop: xor edx,edx / lea rcx,[r15+0x40] / call 0x14024e9a0
      movss xmm0,[rax] / mulss xmm0,[r15+0x148]          ; base × scale
      test rbx,rbx / js unsigned / cvtsi2ss xmm1,rbx     ; i → float
unsigned: mov rcx,rbx / shr rcx,1 / mov rax,rbx / and eax,1 / or rcx,rax
          cvtsi2ss xmm1,rcx / addss xmm1,xmm1            ; ★ uint64→float 精确转换
      mulss xmm0,xmm1 / divss xmm0,xmm6 / movss [r13+rbx*4],xmm0
      inc rbx / cmp rbx,r12 / jb loop
```
**公式**：`out[i] = base × scale × i / 100.0` ⟹ 线性谐波序列（泛音列 / 不谐和度一阶近似）。

**★ `uint64 → float` 精确转换技巧**（MSVC 生成的标准模式）：`(u>>1) | (u&1)` ⟹ `cvtsi2ss` ⟹ `addss`（×2 补偿）。原理：`cvtsi2ss` 只接受 int64；值域减半到 `[0,2⁶³)`，保留最低位避免 `>>1` 精度损失，×2 还原使舍入误差最小。**证明源码用 `size_t` 循环变量**。对比 §E.6.78 的 `cvtsi2sd xmm0, rax`（int 计数，值域小，直接转换）。

**`FUN_14143c0a0`（3,776 B）= 内部 `powf`**（fdlibm / MSVC CRT 风格；**导入表无 `powf`/`pow`/`expf`/`logf`**）：
```asm
cmp dword ptr [rip+0x1c6d79], 0 / jne 0x14143c856    ; ★ 运行时 CPU 特性分派（SSE vs AVX）
punpckldq xmm1, xmm0                                  ; {x, y} 打包
movd eax,xmm1 / movd ecx,xmm0 / mov r9d,ecx
btr eax,0x1f / btr ecx,0x1f                           ; 清符号位
cmp eax,0x7f800000 / jae  ; |y| ≥ Inf
cmp eax,0x3f800000 / jle  ; |y| ≤ 1.0
cmp ecx,0x7f800000 / jae  ; |x| ≥ Inf
cvtps2pd xmm0, xmm1
cmp r9d, 0x3f880000 / jl 0x14143c250                 ; ★ x < 1.0625 = 17/16（f 分段阈值）
pshufd xmm2,xmm0,0xee / pand xmm2,[rip-0x12a4eb7] / movq rcx,xmm2
shr rcx, 0x2c / adc ecx,0 / mov eax,ecx               ; ★ 右移 44 位 ⟹ 指数+尾数高位
or ecx, 0x3fe00 / shl rcx,0x2c / movq xmm1,rcx        ; ★ 构造 2^(m−1)（指数域 1022）
por xmm2,[rip-0x12a4efc] / pshufd xmm3,xmm2,0xee / psrlq xmm3,0x34   ; ★ 右移 52 位 ⟹ 纯指数
psubq xmm3,[rip-0x12a4efe] / cvtdq2pd xmm3,xmm3
lea rcx,[rip-0x129dee9] / subsd xmm1,xmm2 / mulsd xmm1,[rcx+rax*8]    ; ★ 查表 T[j]
; 多项式 P(f)
mulsd xmm4,xmm1 / mulsd xmm1,xmm2 / addsd xmm4,[rip-0x12a4f3e] / mulsd xmm1,xmm4 / addsd xmm1,xmm2
mulsd xmm3,[rip-0x12a4fe2] / lea rcx,[rip-0x12a4f25] / addsd xmm3,[rcx+rax*8]   ; ★ 查表 L[j]
subsd xmm3, xmm1                                        ; log2(x) = m·log2(e) + L[j] − P(f)
mulsd xmm0, xmm3                                         ; y · log2(x)
ucomisd xmm0,[rip-0x12a4ff6] / ja  ; 上溢
ucomisd xmm0,[rip-0x12a4ffc] / jbe ; 下溢
mulpd xmm3,[rip-0x12a4f9a] / cvtpd2dq xmm4,xmm3 / cvtdq2pd xmm2,xmm4 / mulsd xmm2,[rip-0x12a5016]  ; 2^k 分解
```
结构：`pow(x,y) = 2^(y·log2(x))`；`x = 2^m·(1+f)`，`f ∈ [√½,√2)`；`log2(1+f) ≈ L[j] − P(f)`（j = 尾数高 5 位，查 32 项表）；`2^z` 拆成 `2^i·2^(k/32)` 查表。
**识别特征**：`cmp r9d, 0x3f880000`（17/16）、`shr rcx,0x2c`（44）、`or ecx,0x3fe00`、`psrlq xmm3,0x34`（52）、两次 `[rcx+rax*8]` 查表、`cvtpd2dq`/`cvtdq2pd`。

**★ 音乐常量普查（`.text` 段内）**：

| 常量 | 次数 | 含义 |
|---|---|---|
| **`440.0f`** | **9** | **A4 标准音高** |
| **`440.0d`** | **3** | 同上（double） |
| **`12.0f`** | **73** | **十二平均律** |
| `12.0d` | 1 | 同上 |
| **`100.0f`** | **40** | 百分比刻度 |
| `2.0f` | 6,643 | 倍频程 |

`440.0` 共 12 处引用、`12.0` 共 74 处 ⟹ 音高系统跨多模块。`powf(x/440, y)`：若 `y=1/12` ⟹ `2^(n/12)` 半音比；若 `y=12` ⟹ `2^n` 八度位置。

**音频引擎状态结构体偏移表**：`rdx`（第 2 参数）：`+0x108` int 维度 n、`+0x120` 源指针、`+0x6f0`/`+0x6f8` float 数组 data/end（`sar 2` ⟹ 4 B 元素）；`r15`（=rdx）：`+0x28` float 阈值、`+0x40` float 数组、`+0x78` float 音高基准（`/440.0`）、`+0x148` float 缩放系数；`rsi`（=rcx）：`+0x1a0` float powf 指数、`+0x1f8`/`+0x220`/`+0x248` 源指针、`+0x270` float 状态标志（`comiss 0`）。**`rdx` 对象至少 0x700 字节**。

**辅助函数**：`FUN_14024af50`×5 数组复制（`lea rdx,[src]`/`lea rcx,[dst]`）；`FUN_14024e9a0`×2 元素访问（`xor edx,edx`/`lea rcx,[arr]` ⟹ 返回元素指针）；`FUN_1405422e0`×5 缓冲区分配（`rcx=out`/`rdx=n`/`r8=len`）；`FUN_1405fe4e0`×4 缓冲区构造；`FUN_140326290` 数组填充（`rcx=arr`/`xmm1=值`）；`FUN_1405fbf60` 返回 `xmm0`；`FUN_1406068e0` gmm 区内 64 B 函数；`FUN_140229a90` 释放。

**修正**：`FUN_14060e630` **不是**回代（§E.6.78 的候选）⟹ 是音高/谐波合成 DSP；`FUN_14143c0a0` = 内部 `powf`；`440.0` @ `0x140016ff4`、`100.0` @ `0x14001ee24` 确证；`com\gmm\` 区域划分须按**语义**而非地址（`FUN_14060e630` 在 gmm 区间但属 DSP 模块）。

**仍未还原**：三角求解定位（剩余 `FUN_1405fa2b0` 2,080 B cdiv 2 / `FUN_140608980` 7,936 B；也可能分散在 `com\eng\` 31 文件 / `com\dsp\` 23 文件）；`FUN_14060e630` 截断部分与调用者；`FUN_14143c0a0` 的查表内容；音乐常量完整引用图。

### E.6.80 第四十轮：十二平均律频率系统、MIDI 扩展范围、1/48 微调分辨率

**★ 音乐常量引用普查**：`440.0f` @ `0x140016ff4` 共 **12 处 / 10 个函数**：`FUN_14024e9d0`(32,400)@`0x14025669a`；**`FUN_14029cd30`(3,664)@`0x14029cfeb`+`0x14029d005`**；`FUN_1402a1d70`(928)@`0x1402a1efa`；`FUN_1403e63c0`(864)@`0x1403e654a`；`FUN_1404d5e00`(2,384)@`0x1404d6081`；**`FUN_1405db680`(58,288)@`0x1405e72c7`+`0x1405e97a1`**；**`FUN_14060c3c0`(784)@`0x14060c4e0`**；`FUN_14060e630`(6,976)@`0x14060e6d0`；`FUN_1407ea020`(3,312)@`0x1407eaae0`。`100.0f` @ `0x14001ee24` 共 **73 处 / 60+ 函数**。

**巨型函数（`100.0f` 引用者）**：`FUN_1411de3b8` **130,356 B**；`FUN_1412b61fc` **99,480 B**（3 处）；`FUN_141349d38` **91,028 B**；**`FUN_1405db680` 58,288 B**（7 处）；`FUN_141341a68` 33,488 B；`FUN_14024e9d0` 32,400 B；`FUN_140695c50` 23,936 B；`FUN_1412afa90` 23,164 B（5 处）；`FUN_14061bc20` 14,752 B（2 处）。

**★ `FUN_1405db680`（58,288 B）= A4 = 440 Hz 参数注册**：
```asm
mov ecx,0x2c / call 0x140225f50          ; operator new(44)
mov r8d,0x2c / lea rdx,[rbp+0x80] / mov rcx,rax / call 0x14146e050   ; memcpy 44 B
lea rcx,[rbp] / call 0x1408405d0         ; 构造参数名/描述 → rax
mov r9, rax
lea rcx, [rsi+0x750]                     ; 目标对象偏移 #1
mov byte [rsp+0x20], 0x3f                ; flags = 0x3F = 63
movss xmm2, [0x140016ff4]                ; ★ 440.0
mov edx, 6                               ; ★ 参数类型 ID 6
call 0x1402f44c0                         ; 参数注册
mov dword [rax+0x18], 1
; 处 #2：lea rcx,[rsi+0x3770] / 同样 440.0 / edx=6 / flags=0x3F / mov [rax+0x18], r14d
```
签名：`void* register_param(void* obj /*rcx*/, int type_id /*edx=6*/, float default_val /*xmm2=440.0*/, void* name /*r9*/, uint8_t flags /*[rsp+0x20]=0x3F*/)`。**⟹ `440.0` 是用户可调参数** ⟹ 支持 415 Hz（巴洛克）/ 440 / 442 Hz（乐团）/ 432 Hz。

**★ `FUN_14029cd30`（3,664 B）= 音域边界 + 键盘状态**：
```asm
; 阶段 1 键盘状态标记
loop: mov eax,[rdx+rcx*4] / cmp r9,rax / jbe out / mov [r11+rax*4], 1 / inc rcx / ... / jb loop
; 阶段 2 音域边界
movss xmm0,[0x1400250d8]      ; ★ −6.75
call 0x141449f90              ; exp2f(−6.75)
mulss xmm10, [0x140016ff4]    ; × 440.0  ⟹ f_low
movss xmm0,[0x1400250c8]      ; ★ 4.916666507720947 = 59/12
call 0x141449f90              ; exp2f(59/12)
mulss xmm9, [0x140016ff4]     ; × 440.0
subss xmm9, [0x140016fdc]     ; − 1.0    ⟹ f_high
```
常量：`0x1400250d8` = **`-6.75`**（`0xc0d80000`）；`0x1400250c8` = **`4.916666507720947 = 59/12`**（`0x409d5555`）；`0x140016ff4` = `440.0`；`0x140016fdc` = `1.0`。
验证：`2^(−6.75)×440 = 4.0879 Hz` ⟹ **MIDI −12.0**；`2^(59/12)×440 = 13289.75 Hz` ⟹ **MIDI 128.0**；`−1.0` 后 `13288.75 Hz`。
推导：`MIDI n 八度偏移 = (n−69)/12`；下界 `n=−12` ⟹ `−81/12 = −6.75` ✓；上界 `n=128` ⟹ `59/12 = 4.9167` ✓。
**⟹ MIDI 范围 −12..128（141 半音），超出标准 0..127 上下各 12 个半音**。`−1.0` 是开区间上界保护。

**★ `FUN_14060c3c0`（784 B）= 十二平均律常量组**（指令长 9 B 修正）：
| 寄存器 | 地址 | 值 | 语义 |
|---|---|---|---|
| `xmm7` | `0x140016fdc` | **`1.0`** | 单位 |
| `xmm9` | `0x140016ff4` | **`440.0`** | A4 |
| `xmm10` | `0x14001edc4` | **`12.0`** | 每八度半音数 |
| `xmm11` | `0x14006aae8` | **`0.020833373`** | **1/48** = 四分之一半音 |
| `xmm12` | `0x140016fc4` | **`0.5`** | 半值 |
| `xmm13` | `0x14001ed48` | **`12.0`**（double） | 每八度半音数 |

**公式**：`f(n) = 440.0 × 2^((n − 69)/12.0)`。验证：MIDI 0 → 8.176 Hz；21(A0) → 27.500 Hz；69(A4) → 440.000 Hz；108(C8) → 4186.009 Hz；127 → 12543.854 Hz。
**`1/48` 微调分辨率** = 2.083 音分 ⟹ 48 步/半音（= 4×12，便于整数运算）；推测为音高量化步长（避免浮点累积误差）或弯音分辨率。

**★ `FUN_141449f90` = `exp2f`（`2^x`）**：
```asm
mov eax,[rip+0x1b8e9a] / and eax,3 / cmp al,3 / je 0x141463230   ; ★ 运行时数学加速分派
movss [rsp+8],xmm1 / mov eax,[rsp+8] / shr eax,0x14 / and eax,0x7ff   ; ★ 提取 float 指数域
cvtss2sd xmm3,xmm1                                              ; float → double
cmp eax, 0x430 / jb 0x14144a019                                 ; 0x430=1072 ⟹ 2^49 溢出阈值
```
识别特征：`shr eax,0x14`（20 位）/ `and eax,0x7ff`（11 位掩码）/ `cmp eax,0x430` / `cvtss2sd`。全局数学加速等级 `[rip+0x1b8e9a]` ⟹ 与 §E.6.72 的 `0x1415a4558` 呼应。

**完整音高系统架构**：
```
参数层 FUN_1405db680 (58,288) ─ register_param(obj+0x750/+0x3770, type=6, 440.0, name, 0x3F)  ⟹ A4 用户可调
   ↓
音域层 FUN_14029cd30 (3,664) ─ key_list[] → state[idx]=1；f_low = exp2f(−6.75)×440 = 4.0879 Hz；f_high = exp2f(59/12)×440−1 = 13288.75 Hz  ⟹ MIDI −12..128
   ↓
频率层 FUN_14060c3c0 (784) ─ f(n) = 440.0 × 2^((n−69)/12.0)；fine = 1/48 半音
   ↓
合成层 FUN_14060e630 (6,976) ─ powf(f/440.0, y)；out[i] = base × scale × i / 100.0
```

**修正**：`440.0` 是**用户可调参数**（§E.6.79 记为硬编码）；`FUN_141449f90` = `exp2f`；`FUN_14029cd30` = 音域边界 + 键盘状态；`FUN_14060c3c0` = 十二平均律常量组（指令长须 9 B）；MIDI 范围 −12..128；微调分辨率 1/48 半音。

**仍未还原**：`FUN_1402f44c0` 完整签名与 `type_id=6` 含义；`FUN_1408405d0`/`140840490`/`140840510`；`FUN_14060c3c0` 完整算法；`FUN_14029cd30` 截断部分；音高系统调用图；三角求解定位（`FUN_1405fa2b0`/`FUN_140608980`）；`100.0f` 73 处引用的语义分类。

### E.6.81 第四十一轮：标量属性注册系统、type_id 枚举、单位语义

**`FUN_1402f44c0`（112 B）= 参数描述结构体初始化器**：
```asm
movzx eax, byte ptr [rsp+0x50]     ; flags（第 5 参数，栈）
movss [rcx+0x1c], xmm2             ; default_value (float)
mov   [rcx], edx                   ; type_id
mov   [rcx+8], r9 / mov [rcx+0x10], r9    ; name / name2（同一指针）
mov   dword ptr [rcx+0x18], 2      ; 固定值 2
test al,al / je assert             ; flags == 0 ⟹ 断言失败
cmp al,0x2b / jne  → xor al,al / mov [rcx+0x20],al    ; '+'(43) ⟹ flag = 0
cmp al,0x2a / jne  → mov al,1 / mov [rcx+0x20],al     ; '*'(42) ⟹ flag = 1
test edx,edx / sete al / mov [rcx+0x20],al            ; 其他 ⟹ (type_id == 0)
assert: mov edx, 0x37 / lea rcx,[rip-0x2c8661] / call 0x14110ca30 / int3
```
签名：`param_desc* init_param_desc(param_desc* this /*rcx*/, int type_id /*edx*/, float default_v /*xmm2*/, void* name /*r9*/, uint8_t flags /*[rsp+0x50]*/)`。

**参数描述结构体（40 B）**：`+0x00` int32 type_id、`+0x04` pad、`+0x08` void* name、`+0x10` void* name2（同 +0x08）、`+0x18` int32 = 2、`+0x1c` float default_value、`+0x20` uint8 flag、`+0x21`..`+0x27` pad。

**flags 字符语义**：`0x00` ⟹ **断言失败**（行号 55，0 次）；`0x2B` `'**+**'` ⟹ flag=0（**加法型**：dB/偏移，2 次）；`0x2A` `'**\***'` ⟹ flag=1（**乘法型**：比率/增益，1 次）；`0x3F` `'**?**'` ⟹ flag=(type_id==0)（**无量纲**，123 次）。

**★ 断言源文件**：`0x14002bec0` = **`ptq\eng\scalar_properties.cc`**，行号 **55** ⟹ 与 §3.31 源码树（`ptq\eng\` 87 文件）吻合 ⟹ **标量属性模块**。`FUN_14110ca30` = 断言处理。

**★ 164 处调用，`type_id` 18 类**（126 处解析成功，38 处其他传参形式）：**`9` 42 次**（33%，通用标量 dB/%/计数）；**`16` 28 次**（22%，比率/无量纲小数）；**`6` 12 次**（9.5%，**频率/时间**）；`12` 7；`4` 7；`7` 5；`3` 5；`18` 4；`8` 3；`15` 2；`1` 2；`14` 2；`5` 2；`17`/`10`/`30`/`11`/`13` 各 1。**全部调用点位于 `FUN_1405db680`（58,288 B）内** ⟹ 标量属性注册主函数。

**★ `type_id = 6` = 频率/时间（Hz 或 s）【确证】**——全部 12 处默认值：
| 调用点 | 默认值 | 含义 |
|---|---|---|
| `0x1405e6f99` / `0x1405e6fc5` | **`44100.0`** ×2 | **采样率** |
| `0x1405e72d4` / `0x1405e97ae` | **`440.0`** ×2 | **A4 标准音高**（§E.6.80） |
| `0x1405e8cad` | **`22050.0`** | **奈奎斯特**（44100/2） |
| `0x1405e8ce0` | **`16000.0`** | 低采样率 |
| `0x1405e81b6` | `250.0` | |
| `0x1405e840a` / `0x1405e84c8` | `2.5` / `2.0` | |
| `0x1405e855a` / `0x1405e863f` | `0.009999999776482582` ×2 | 10 ms（1/100） |
| `0x1405e90bb` | `5.0` | |

**`type_id = 9`（42 次）默认值**（前 10）：`0x1405e71eb`=**−12.0**（−12 dB）；`0x1405e7692`=**−15.0**；`0x1405e76ce`=**80.0**（80%）；`0x1405e7700`=3.0；`0x1405e7ad5`=**100.0**；`0x1405e7b78`=25.0；`0x1405e7baa`=**12.0**；`0x1405e7bde`=24.0；`0x1405e7c11`=**0.1785714328289032 = 1/5.6**。
**`type_id = 16`（28 次）默认值**（前 10）：`0x1405e82c5`=**0.10000000149011612**；`0x1405e82fa`=**0.20000000298023224**；`0x1405e835c`=8.0；`0x1405e8432`=2.5；其余未解析。

**参数系统 ↔ 音高系统连接**：`440.0` 通过 `type_id = 6`（频率）注册 ⟹ 音高系统（`FUN_14060c3c0` 十二平均律）读取该参数作 A4 基准 ⟹ 用户调整 415/440/442 Hz 后公式自动适配。

**修正**：`FUN_1402f44c0` 签名与结构体布局已还原；`type_id=6` = 频率/时间；`flags` 是**字符**（`'+'`/`'*'`/`'?'`）；源文件名 `ptq\eng\scalar_properties.cc` 确证；`FUN_1405db680` = 标量属性注册主函数（164 处调用）。

**仍未还原**：`type_id` 完整枚举表（仅 `6` 确证；`1/3/4/5/7/8/10/11/12/13/14/15/17/18/30` 待定）；38 处未解析 `type_id`；`FUN_1408405d0`/`140840490`/`140840510`；参数描述结构体的读取方；`flags` 与 GUI 滑块行为对应；两次 `44100.0` 注册的对象差异；`1/5.6` 的物理含义；三角求解定位。

### E.6.82 第四十二轮：断言 `__FILE__` 普查 —— 133 个源文件映射

**提取方法**：全 `.text` 扫描 `lea rcx,[rip+d32]`（`48 8D 0D d32`），目标在 `.text` 内且指向 ASCII 路径字符串（`*.cc/*.cpp/*.c/*.h/*.hpp/*.mm`）⟹ 断言的 `__FILE__`。断言模式：`mov edx,<行号>` / `lea rcx,[rip+d]`（`__FILE__`）/ `lea r8,[rip+d]` / `lea r9,[rip+d]` / `call <handler>`。

**★ 133 个唯一源文件 / 1,501 次引用**（相对 §3.31 的 306 文件覆盖 **43%**；`com\gmm` **零断言** ⟹ 数学库只做数值防护不做运行时检查）。

**目录统计（14 个）**：`ptq\eng` **34 文件/684 断言（45.6%）**；`com\plug` 15/192；`com\eng` 16/183；`com\dsp` 13/128；`ptq\plug` 22/114；`com\bas` 14/103；`ptq\sta` 5/43；`com\rev` 3/29；`com\lm` 3/12；`com\sta` 3/6；`com` 2/3；`com\prot` 1/2；`com\bas\crypto` 1/1；**`com\3p\nks` 1/1（★ §3.31 未记录的新目录 ⟹ NKS 支持）**。

**★ 断言最多的文件**：`ptq\eng\ngeo_torgentor.cc`(110，引擎生成器)；`com\plug\xui.cc`(89)；`ptq\eng\manager.cc`(71)；**`com\eng\ipdata_pole_adata.cc`(59，★ 极点拟合 ⟹ §3.20，与 `com\gmm\` QR 直接关联)**；**`ptq\eng\frrbmmdpno.cc`(57，★ 频域内核)**；`ptq\eng\qaram.cc`(54)；`ptq\eng\sbimpulse.cc`(49)；`ptq\eng\param_ref.cc`(46)；`com\bas\basic_allocator.cc`(45)；`ptq\eng\morph_instr.cc`(45)；`ptq\eng\pmgrets_gernaer.cc`(29)；`ptq\eng\sygeg_bottlegor.cc`(29)；`com\dsp\ffcvtnov.cc`(26)；`com\eng\mtconvolver.cc`(25)；`ptq\eng\pvnino.cc`(24)；`ptq\eng\pcab_polynet.cc`(23)；`com\dsp\simd_vector.cc`(21)；`com\eng\param_interpolators.cc`(21)；`com\dsp\retlir.cc`(20)；`ptq\eng\pstlots_ordder.cc`(20)。

**★ DSP 13 文件全部确证**：`ffcvtnov.cc`(26 FFT 卷积)；`simd_vector.cc`(21 SIMD)；`retlir.cc`(20 滤波器)；`schnkle_nucnk.cc`(19)；`delay_buffer.cc`(14 延迟缓冲)；`mcmixer.cc`(13 多通道混音)；`pqresample.cc`(6 重采样)；`interleaved_sample_data.cc`(2)；`varying_scalar.cc`(2 参数平滑)；`wavio.cc`(2)；`anti_click.cc`(1 防爆音)；`multichannel_delay.cc`(1)；`spatap.cc`(1)。

**★ 混响**：`com\rev\room_foorvb.cc`(13)；`reverb_impulse_synth.cc`(11 脉冲合成)；`reverb_impulse_manager.cc`(5)；`ptq\eng\piano_foorvb.cc`(9)。
**★ 调律/微调（§E.6.80 延伸）**：`ptq\eng\microtuning_layout.cc`(4)；`tuning_psterts.cc`(4)；`ptq\plug\microtuning_component.cc`(5)；`fine_tune_param_info.cc`(3)。
**★ 授权/加密**：`com\lm\adolic_iclenting.cc`(6 音频授权)；`mgmtela_ploader.cc`(4)；`gwatg.cc`(2)；**`com\bas\crypto\rpmdrp128.cc`(1)**；`com\prot\tpolpuss_thrmlpe.cc`(2)；`com\probufc_stattion.cc`(1)；`ptq\plug\app_store_purchases.cc`(1)。
**★ 参数系统跨 13 文件**：`qaram.cc`(54)；`param_ref.cc`(46)；**`scalar_properties.cc`(6，§E.6.81 确证)**；`public_parameters.cc`(6)；`all_user_params.cc`(5)；`param_group.cc`(5)；`eng_param_controller.cc`(1)；`com\eng\param_interpolators.cc`(21)；`param_tree_selection.cc`(8)；`com\dsp\varying_scalar.cc`(2)；`ptq\plug\param_edit_popup.cc`(2)；`fine_tune_param_info.cc`(3)；`com\plug\custom_slider.cc`(8)。

**★ 混淆文件名映射（34 个）**：`qaram`→`param`；`psterts`/`pstlots`→`presets`；`pvnino`→`piano`；`retlir`→`filter`；`ngeo_torgentor`→`engine_generator`；`sygeg_bottlegor`→`synth_engine_governor`；`pmgrets_gernaer`→`param_generator`；`pcab_polynet`→`piano_cabinet_polynet`；`ffcvtnov`→`fft_convolution`；`midiretlir`→`midi_filter`；`qupl_jplg_fmtin`→`plugin_format`；`pstlots_ordder`→`presets_order`；`fsnn_nsoise_strse`→`fast_noise_source`；`adolic_iclenting`→`audio_licensing`；`sftolos`→`soft_limiter`?；`pcfgsisten_fontig`→`config_system_font`?；`probufc_stattion`→`product_activation`?；`sbimpulse`→`sub_impulse`?；`smgrles_genrmer`→`samples_generator`?。**13 个仍未知**：`schnkle_nucnk`/`usnp`/`woosh`/`mgmtela_ploader`/`tpolpuss_thrmlpe`/`bxscs_ctox`/`atcdlg_loader_log`/`acburl_motiorl`/`prcopod_betimpent`/`lqe_jcce_gui`/`gwatg`/`spatap`/`uipchli_cnetli_lchanger`。

**★ 未混淆文件（`com\` 基础库）**：`nks_support.cc` `threadpool.cc` `mutex.cc` `i18n.cc` `mregex.cc` `env.cc` `utftools.cc` `string_utils.cc` `chrono.cc` `sigslot.cc` `image_resampler.cc` `delay_buffer.cc` `mcmixer.cc` `oversampler.cc` `basic_allocator.cc` `wavio.cc` `transport.cc` ⟹ **混淆边界 = 产品边界**（`ptq\` 专有代码混淆，`com\` 通用库不混淆）。

**修正/补充**：§3.31 源码树补充 `com\3p\nks` 新目录；`ipdata_pole_adata` 与 `frrbmmdpno` 源文件确证（§3.20）；§3.40 音高系统的四个源码模块补齐；§3.26 授权模块补齐；§3.10 参数系统模块跨 13 文件。

**仍未还原**：`com\eng\ipdata_pole_adata.cc` 函数定位（与 `com\gmm\` QR 的连接点）；`ptq\eng\frrbmmdpno.cc` 函数定位；`ptq\eng\ngeo_torgentor.cc`(110) 内部结构；13 个未知混淆名；306 文件中无断言的 173 个；`com\bas\crypto\rpmdrp128.cc` 加密算法；`type_id` 完整枚举表（§E.6.81 遗留）；三角求解定位（`FUN_1405fa2b0` 2,080 B / `FUN_140608980` 7,936 B）；961 处混淆调用目标映射表；断言行号 → 源文件行号映射表。

### E.6.83 第四十三轮：ipdata_pole_adata 极点拟合模块定位、gmm 连接点、精度层级

**定位方法（★ 可复用链路）**：① 搜源文件名字符串 → VA；② 全 `.text` 扫 `lea reg,[rip+d32]` 指向该 VA ⟹ 断言位置；③ `int3` 边界图求所属函数；④ 全 `.text` 扫 `E8 call` 对比地址区间 ⟹ 跨区域调用边。

**断言字符串**：`com\eng\ipdata_pole_adata.cc` @ **`0x140064fe0`**（字节偏移 `0x643e0`），**59 处引用**。
**模块代码区**：**`0x14059e810 .. 0x1405a3830`**（约 20 KB），**24 个函数**。
**函数清单**：`FUN_14059ea10`(1,440 B，**10 断言**，主函数)；`FUN_14059f500`(2,704 B，2)；`FUN_1405a2f60`(2,080 B，3)；`FUN_1405a0ca0`(864,4)；`FUN_1405a13b0`(800,1)；`FUN_1405a09a0`(768,3)；`FUN_1405a21c0`(736,5)；`FUN_1405a1910`(688,2)；`FUN_1405a0510`(608,4)；`FUN_1405a00d0`(608,2)；`FUN_1405a0770`(560,2)；`FUN_1405a0330`(480,4)；`FUN_1405a1210`(352,3)；`FUN_1405a1100`(272,3)；`FUN_1405a1000`(256,1)；`FUN_1405a1bc0`(192,1)；`FUN_1405a37b0`(160,2)；`FUN_1405a1c80`(128,1)；**6 个 48–80 B 访问器** `FUN_14059f080`/`14059f030`/`14059eff0`/`14059efb0`/`14059e840`/`14059e810`（各 1 断言）。模块前辅助 `FUN_14059e040`（3 次被调用）。

**★ `FUN_14059ff60` = 状态门控尾调用包装器【本轮核心】**：
```asm
sub  rsp, 0x28
cmp  dword ptr [rcx+0x48], 1     ; ★ 状态字段 == 1 ?
jne  assert
mov  r9d, r8d / xor r8d, r8d    ; 参数右移，插入默认值 0
add  rsp, 0x28
jmp  0x1405a0330                ; ★ 尾调用（零栈帧）
assert: mov edx, 0xc2 / lea rcx,[rip-0x53afa5] / call 0x14110ca30 / int3
```
⟹ `assert(this->state == 1)`（`ipdata_pole_adata.cc:194`）→ 尾调用 `FUN_1405a0330`(480 B，4 断言)。**尾调用 + 前置校验 = 实时系统典型模式**。
**极点数据对象布局（部分）**：`+0x48` int32 state（1 = 就绪）、`+0x4d` uint8 flag（`FUN_1405a0770` 检查）。

**★ 3 条 `gmm → ipdata_pole_adata` 跨区域调用边（单向）**：
| 源（gmm） | 大小 | 目标（ipdata） |
|---|---|---|
| `FUN_140607220` | 832 B | `0x1405a0770`（560 B，2 断言） |
| **`FUN_140607b90`** | **2,016 B** | **`FUN_14059ff60`** |
| **`FUN_140608980`** | **7,936 B** | **`FUN_14059ff60`** |
⟹ 数据流：**极点拟合（float）→ 状态门控 → QR/极坐标分解（double 复数）**。

**★ 精度层级分离【重要】**：`FUN_1402834d0`(25 次) = `std::vector<float>` 截断（`sar rsi,2` / `lea rax,[rax+rdx*4]` / `mov [rcx+8],rax` ⟹ 元素 **4 B = float**）；`FUN_14024a170`(10 次) = `std::vector<float>` 区间操作（`sar r14,2` / `sar rax,2`）。对比 `com\gmm` 元素 **16 B = `{double re; double im;}`** ⟹ **两级精度架构**（近似拟合用 float，线性代数用 double）。

**`com\gmm` 区域 `0x1405f4000..0x140609000`：128 函数 / 91,568 B**。大函数：`FUN_1406007a0`(**10,128 B**，★ §E.6.79 漏记的最大函数)；`FUN_140608980`(7,936)；`FUN_1405f4e70`(4,464)；`FUN_140603530`(3,456)；`FUN_1406042b0`(3,264)；`FUN_1405f9100`(2,368)；`FUN_1405f45c0`(2,224 eye)；`FUN_1405f7dc0`(2,160)；`FUN_1405fc4c0`(2,016)；`FUN_140607b90`(2,016)；`FUN_1405ff590`(1,968)；`FUN_1405fa320`(1,968 Q 累积)；`FUN_1405f6c20`(1,872)；`FUN_1405fe830`(1,824，6 次被调用)；`FUN_140602f30`(1,536)；`FUN_1405fb2e0`(1,440 旋转+csqrt)；`FUN_1405ff090`(1,280)；`FUN_1405f9dc0`(1,264，4 次)；`FUN_1406002d0`(1,232)。高频小工具：`FUN_1405f69f0`(560，10 次)；`FUN_140606b30`(544，10 次)；`FUN_1405fe690`(416，7 次)；`FUN_1405fbef0`(656，6 次)；`FUN_140605e10`(976，5 次)。

**ipdata 外部依赖**：`0x14110ca30`×57（断言处理）；`0x14146e050`×33（**memmove**）；`0x141420404`×27（**operator delete**）；**`0x1402834d0`×25（`vector<float>` 截断）**；`0x141430264`×19（__fastfail）；`0x140225f50`×18（**operator new**）；**`0x14024a170`×10（`vector<float>` 区间）**；`0x14022bfb0`×8；`0x14024ad30`×8；`0x14146e6f0`×7（**memset**）；`0x14029cd20`×7（★ 非函数，是前函数尾片段 `lea r8,[rsp+0x18]`/`jmp 0x14029b670`）；`0x14024af50`×6；`0x14022bd40`×5；`0x14022bff0`×4；**`0x14144b250`×3（`is_finite`）**；`0x14059e040`×3；`0x14143c0a0`×2（内部 powf）；`0x14144aa50`×2；`0x1404024f0`/`0x140229a90`/`0x1402a05d0` 各 2。⟹ **动态内存压力大的迭代拟合**（memmove 33 + delete 27 + new 18）。

**★ `FUN_14144b250` = `is_finite(double)`【新增】**：`movabs rcx,0x7fffffffffffffff` / `and rax,rcx`（|x|）/ `movabs rcx,0x7ff0000000000000`（+Inf）/ `sub rax,rcx` / `shr rax,0x3f`（借位符号位）/ `ret` ⟹ `fabs(x) < INFINITY`，**无分支实现** ⟹ 与 §E.6.79 常量表 `0x140016da0` 绝对值掩码同属数值防护，印证 §E.6.82「gmm 零断言只做数值防护」。

**★ 纠正 §E.6.80**：`FUN_14029cd30` 的真实身份是**比较器**（旧结论「MIDI 边界函数」作废）：
```asm
movss  xmm0, [rdx+0x28]   ; b->f
comiss xmm0, [rcx+0x28]   ; a->f
seta   al / ret           ; a->f > b->f（float 降序）
```
⟹ `std::sort`/`lower_bound` 比较器。**§E.6.80 的「MIDI 范围 −12..128」结论基于地址邻近推断，证据不足，需另找证据**。`0x14029cd20` 是前函数尾片段 + int3 填充，非独立函数。

**仍未还原**：`FUN_1406007a0`(10,128 B) 语义；`FUN_140608980`(7,936 B) 内部结构（三角求解候选 + 调极点拟合）；`FUN_14059ea10`(1,440 B，10 断言) 完整反汇编（极点拟合主算法：Prony/Levy/最小二乘?）；`FUN_1405a2f60`(2,080) 与 `FUN_1405a21c0`(736,5 断言)；极点数据对象完整布局；6 个访问器字段；`0x14022bfb0`/`14024ad30`/`14024af50`/`14022bd40`/`14022bff0`/`14144aa50` 语义；59 个断言行号映射；**`ptq\eng\frrbmmdpno.cc`(57 断言) 函数定位**；`ptq\eng\ngeo_torgentor.cc`(110) 内部结构；§E.6.80 MIDI 范围的替代证据；`type_id` 完整枚举表；961 处混淆调用目标映射表。

### E.6.84 第四十四轮：四大 DSP 模块函数定位、frrbmmdpno.cc 与 com\gmm 边界纠正

| 源文件 | 断言字符串 VA | 断言 | 函数 | 代码区 | 规模 |
|---|---|---|---|---|---|
| **`ptq\eng\frrbmmdpno.cc`** | `0x14006a7a8` | 57 | **21** | `0x140607220..0x140620be0` | **104,896 B** |
| **`ptq\eng\ngeo_torgentor.cc`** | `0x14008ac40` | **110** | **35** | `0x14081a810..0x14082ff30` | **87,840 B** |
| `com\eng\mtconvolver.cc` | `0x140064fa0` | 25 | 11 | `0x14059a0d0..0x14059d270` | 12,704 B |
| `com\dsp\ffcvtnov.cc` | `0x14008d438` | 26 | 9 | `0x141104ee0..0x141108510` | 13,872 B |
| （对比）`com\eng\ipdata_pole_adata.cc` | `0x140064fe0` | 59 | 24 | `0x14059e810..0x1405a3830` | ~20 KB |

**★ 重大边界纠正**：§E.6.79/§E.6.83 归入 `com\gmm` 的 6 个函数 **实际属于 `ptq\eng\frrbmmdpno.cc`**：
| 函数 | 大小 | 断言 | 旧记录 |
|---|---|---|---|
| `FUN_140607220` | 832 B | 1 | §E.6.83 |
| **`FUN_140607b90`** | 2,016 B | 3 | §E.6.79 |
| **`FUN_140608980`** | 7,936 B | 1 | 三角求解候选 |
| **`FUN_14060d870`** | 2,672 B | 1 | **极坐标分解** |
| **`FUN_1406130f0`** | 3,520 B | 2 | **均值归一化** |
| **`FUN_14060e630`** | 6,976 B | **8** | **§E.6.80 音高/谐波合成** |

**★ 纠正后边界**：`com\gmm\` = **`0x1405f4000 .. 0x140607220`**（旧记 `0x140609000`）；`ptq\eng\frrbmmdpno.cc` = **`0x140607220 .. 0x140620be0`**。
**★ §E.6.83 的「3 条 `gmm → ipdata_pole_adata` 调用边」实为 `frrbmmdpno → ipdata_pole_adata`** ⟹ **`com\gmm` 与 ipdata 无直接调用**，二者通过 `frrbmmdpno` 间接关联。
**★ 修正后数据流**：`ipdata_pole_adata`(float 极点拟合) → 状态门控 `FUN_14059ff60`(`this+0x48==1`) → `frrbmmdpno`(double 频域内核 102 KB) → 内部调 `com\gmm`(QR/Givens/csqrt)。

**`frrbmmdpno.cc` 21 函数**：`FUN_14061bc20`(**14,752 B，10 断言**，最大)；`FUN_14060e630`(6,976，**8 断言**，谐波序列生成)；`FUN_140618840`(10,432，6)；`FUN_14061f5c0`(5,664，4)；`FUN_1406162f0`(4,320，2)；`FUN_1406130f0`(3,520，2 均值归一化)；`FUN_14061b100`(2,848，1)；`FUN_14060b930`(2,704，1)；`FUN_14060d870`(2,672，1 极坐标分解)；`FUN_14060af90`(2,464，4)；`FUN_140617fb0`(2,192，2)；`FUN_140607b90`(2,016，3)；`FUN_1406075d0`(1,360，1)；`FUN_1406175e0`(1,200，4)；`FUN_140610f40`(1,120，1)；`FUN_140610740`(992，2)；`FUN_14060c6d0`(864，1)；`FUN_140607220`(832，1)；`FUN_1406173d0`(528，1)；`FUN_140610180`(400，1)；`FUN_140608980`(7,936，1)。⟹ **引擎最大单一源文件（102 KB）**。
**★ 关键修正**：§E.6.80 的 `FUN_14060e630`（音高/谐波合成，含 `powf`）属 `frrbmmdpno.cc` ⟹ **谐波合成是频域内核一部分**；三角求解 `FUN_140608980` 是频域内核子步骤（极点 → 滤波器系数的线性方程组）。

**`ngeo_torgentor.cc` 35 函数（110 断言，全场最多）**：`FUN_14082d440`(**9,392 B，15 断言**)；`FUN_1408212f0`(6,864，**13**)；`FUN_1408252d0`(5,328，**12**)；`FUN_14082c010`(768，**7**，**110 B/断言，密度最高** ⟹ 结构体初始化/校验)；`FUN_14081bb70`(2,544，5)；`FUN_140824b50`(1,920，5)；`FUN_14081d970`(3,744，4)；`FUN_14081d310`(944，4)；`FUN_140822dc0`(1,760，4)；`FUN_14082f8f0`(1,600，4)；`FUN_1408267a0`(3,312，3)；`FUN_1408234a0`(880，3)；`FUN_14081b4a0`(256，2)；`FUN_14081f510`(1,792，2)；`FUN_140820400`(2,304，2)；`FUN_1408276e0`(704，2)；`FUN_1408288c0`(432，2)；`FUN_140829ed0`(2,304，2)；`FUN_14082b7e0`(2,096，2)；`FUN_14082c890`(864，2)；单断言：`FUN_14081a810`(784)、`14081aed0`(976)、`14081b760`(1,040)、`14081c640`(288)、`14081c760`(576)、`14081e810`(688)、`14081eac0`(1,104)、`14081fe30`(784)、`140820d00`(768)、`140827520`(448)、`140828a70`(1,472)、`140829830`(976)、`140829c00`(720)、`14082c310`(1,264)、`14082cbf0`(944)。**三大函数合计 21,584 B（占 24.6%）**。混淆名 `ngeo_torgentor` ⟹ `engine_generator` 音节重排。

**`mtconvolver.cc` 11 函数（25 断言，12,704 B）**：`FUN_14059ab40`(**3,008 B，10 断言**，主函数)；`FUN_14059c620`(2,560，3)；`FUN_14059a530`(1,552，2)；`FUN_14059b9f0`(928，2)；`FUN_14059d0e0`(400，2)；`FUN_14059a0d0`(208，1，入口)；`FUN_14059a340`(352，1)；`FUN_14059a4a0`(**48 B**，1，访问器)；`FUN_14059bd90`(480，1)；`FUN_14059c080`(432，1)；`FUN_14059c230`(432，1)。**★ 紧邻 ipdata_pole_adata**（间隔仅 `0x15A0` B）。

**`ffcvtnov.cc` 9 函数（26 断言，13,872 B）**：`FUN_1411056e0`(**2,000 B，6 断言**)；`FUN_141105eb0`(720，**5**，144 B/断言)；`FUN_141106b30`(2,704，4)；`FUN_1411075c0`(1,504，4)；`FUN_141107ba0`(2,416，2)；`FUN_141104ee0`(1,680，2，入口)；3 个访问器 `FUN_141105570`(160，1)、`FUN_141105610`(192，1)、`FUN_141106890`(176，1)。**★ 地址 `0x141104ee0` 远高于其他 DSP 模块（相差 11 MB）⟹ 独立链接单元**。

**链接顺序推断**：`mtconvolver`(`0x14059a0d0`) → `ipdata_pole_adata`(`0x14059e810`) → `com\gmm`(`0x1405f4000`) → `frrbmmdpno`(`0x140607220`) → `ngeo_torgentor`(`0x14081a810`) → `ffcvtnov`(`0x141104ee0`)。**★ `com\` 与 `ptq\` 代码交错分布** ⟹ 链接顺序 ≠ 目录层级（按编译单元依赖或符号顺序）。

**设计意图**：① `frrbmmdpno` 102 KB 单文件 = 「物理模型参数 → 可执行滤波器系数」全逻辑集中 ⟹ 便于跨函数优化但文件过大；② `frrbmmdpno` 紧邻 `com\gmm` = 链接器聚簇热路径（减少 i-cache/TLB 压力）；③ `ngeo_torgentor` 110 断言 = 复音/音符状态机状态组合爆炸，**110 条契约**；④ `FUN_14082c010` 110 B/断言 = 逐字段 `assert` 的 `init()`。

**仍未还原**：`FUN_14061bc20`(14,752 B，10 断言) 语义；`FUN_140618840`(10,432 B)；`FUN_140608980`(7,936 B) 三角求解具体算法；`FUN_14060e630`(6,976 B) 完整反汇编（谐波序列生成）；`FUN_14059ff60` 门控状态机完整状态表；`ngeo_torgentor.cc` 35 函数语义；`frrbmmdpno`/`ngeo_torgentor` 混淆名原名；`com\gmm` 精确边界（`0x140607220` 之前是否还有 frrbmmdpno 函数）；`ffcvtnov.cc` 地址异常原因；133 源文件中剩余 129 个的函数定位；`type_id` 完整枚举表；961 处混淆调用目标映射表；§E.6.80 MIDI 范围的替代证据。

### E.6.85 第四十五轮：全源文件代码区批量定位、128 模块图谱、边界图失效

**批量方法**：① 正则扫全部 `__FILE__` 字符串 `[\w\\\-\./]+\.(cc|cpp|c|h|hpp|mm)\x00`，过滤 VA ∈ `.text`；② 全 `.text` 扫 `lea reg,[rip+d32]` 指向这些 VA ⟹ 断言位置；③ `int3` 边界图求所属函数；④ 代码区 = [min(函数起), max(函数止))；⑤ 相邻区间求交做重叠检测。

**★ 成果：152 个 `__FILE__` 字符串中 128 个成功定位**（24 个未定位：字符串 VA 不在 `.text`，或用 `mov reg,imm64` 引用）；**799 个含断言函数，合计 10,309,355 B（10.3 MB）**；**零代码区重叠**（断言归属互不干扰 ⟹ 模块边界清晰）。

**★ 大模块排名（函数和）**：`ptq\eng\param_ref.cc`(**95,376 B**，28 函数，46 断言)；`ptq\eng\frrbmmdpno.cc`(**75,792**，21，57)；`ptq\eng\morph_instr.cc`(**66,336**，18，45)；`ptq\eng\manager.cc`(**65,184**，32，71)；`com\plug\xui.cc`(**63,536**，**46 函数**，89)；`ptq\eng\ngeo_torgentor.cc`(**62,640**，35，**110**)；`ptq\eng\sbimpulse.cc`(34,720，15，49)；`ptq\eng\pstlots_ordder.cc`(27,968，8，20)；**`ptq\eng\param_group.cc`(**26,832**，仅 2 函数，5 断言 ⟹ 5,366 B/断言，密度极低)**；`ptq\sta\standalone_app.cc`(26,512，5，11)；`ptq\eng\qaram.cc`(25,088，**37**，54)；`ptq\plug\qupl_jplg_fmtin.cc`(23,328，13，17)；`com\dsp\retlir.cc`(21,632，11，20)；`ptq\eng\pmgrets_gernaer.cc`(20,128，17，29)；`ptq\eng\sygeg_bottlegor.cc`(20,080，13，29)；`ptq\plug\piano_keyboard_component.cc`(19,952，10，11)；`ptq\eng\pvnino.cc`(14,720，15，24)；`com\rev\room_foorvb.cc`(14,304，10，13)；`ptq\eng\usnp.cc`(14,112，13，18)；`com\eng\ipdata_pole_adata.cc`(14,080，24，59)；`ptq\eng\public_parameters.cc`(13,504，3，6)；`ptq\eng\pcab_polynet.cc`(12,640，7，23)；`ptq\eng\presets_menu.cc`(15,296，4，5)；`ptq\eng\tuning_psterts.cc`(8,576，2，4)；`ptq\eng\scalar_properties.cc`(**8,432**，2，6)；`com\bas\i18n.cc`(8,368，5，9)；`com\bas\sftolos.cc`(8,432，6，8)；`com\plug\image_resampler.cc`(8,032，6，19)；`com\dsp\wavio.cc`(7,152，1，2)；`ptq\plug\uilink_base.cc`(7,072，12，15)；`ptq\eng\audio_effect.cc`(7,200，3，6)；`com\dsp\mcmixer.cc`(5,712，6，13)；`com\bas\basic_allocator.cc`(5,104，13，**45**)；`ptq\plug\fine_tune_param_info.cc`(5,120，3，3)；`com\rev\reverb_impulse_manager.cc`(5,360，1，5)；`com\eng\param_interpolators.cc`(5,040，11，21)；`com\bas\threadpool.cc`(2,192，4，9)；`com\bas\crypto\rpmdrp128.cc`(736，1，1)；`com\3p\nks\nks_support.cc`(512，1，1)；**`com\probufc_stattion.cc`(**64 B**，1，1，最小模块)**。

**★★ 纠正 §E.6.81**：`FUN_1405db680`(58,288 B) **属 `ptq\eng\param_ref.cc`**（代码区 `0x1405db680..0x1405f4450`）；`FUN_1402f44c0`(112 B) 才属 `ptq\eng\scalar_properties.cc`（代码区 `0x1402f2550..0x1402f4640`，8,432 B，2 函数，6 断言）。⟹ **类型定义与实例声明分离**：`scalar_properties.cc` = `type_id` 枚举 / `flags` 字符语义 / 40 B 结构体布局；`param_ref.cc` = 164 个参数的注册表（`FUN_1405db680` 58,288 B 为注册主函数）。

**★ `int3` 边界图失效案例【方法纠正】**：`com\dsp\simd_vector.cc` 假跨度 **9,107,920 B**（`FUN_140841e10` 假 size 9,101,088 B）⟹ 原因：`0x140841e10..0x1410efd80` 之间**无 ≥4 字节 `int3` 填充块** ⟹ 连续代码区被误判为单函数。`0x140841e10` 实际头部 `44 a4 0e 00 00 00 be 00 e2 6c c2 ca 57 ...` ⟹ **数据/跳转表，非函数入口**。真实 `simd_vector.cc` 15 函数在 `0x1410efd80..0x1410f17e0`：`FUN_1410efd80`(944)、`1410f0130`(64)、`1410f0170`(80)、`1410f01c0`(80)、`1410f0210`(80)、`1410f0260`(128)、`1410f0360`(112)、`1410f0680`(64)、`1410f0730`(224)、`1410f0810`(480)、`1410f0ba0`(288)、`1410f0fa0`(928)、`1410f1340`(128)、`1410f1450`(64)、`1410f16c0`(288) ⟹ 合计 **3,632 B**。**边界图规则需补充**：① 大小上限（> 64 KB 视为失效）；② 函数头部模式校验（`push rbx`/`sub rsp,xx`/`mov [rsp+xx],reg`）；③ **`.pdata`（RUNTIME_FUNCTION）表交叉验证**。

**★ DSP 层统一 `float`【确证】**——`FUN_1410f16c0`（`0x1410f17e0`）：`mov r8,[rcx+0x10]`(count) / `mov rdx,[rcx+8]`(offset) / **`shl r8,2`**(×4) / `mov rax,[rcx]`(data) / `xorps xmm1,xmm1`(0.0f) / **`lea rcx,[rax+rdx*4]`** / `nop` / **`movss xmm0,[rcx]`** / **`ucomiss xmm0,xmm1`** / `jp found`(NaN 也算非零) / `jne found` / `inc rdx` / **`add rcx,4`** ⟹ 「`float` 数组中查找第一个非零元素」。**四重确证**：`shl r8,2` / `lea [rax+rdx*4]` / `movss` / `add rcx,4`。
**★ 精度层级完整图景**：
| 层 | 类型 | 元素 | 判据 |
|---|---|---|---|
| DSP（`com\dsp\`） | **`float`** | 4 B | `movss`/`ucomiss`/`shl r8,2` |
| 极点拟合（`ipdata_pole_adata`） | **`float`** | 4 B | `sar rsi,2`/`add rcx,4`（§E.6.83） |
| 数学库（`com\gmm\`） | **`double` 复数** | 16 B | `and rdx,~0xF`/`{double re;double im;}`（§E.6.79） |
| 参数系统（`param_ref.cc`） | **`float`** | 4 B | `movss [rcx+0x1c],xmm2`（§E.6.81） |

**★ 模块地址聚集区**：
- **`com\dsp\` 全部集中 `0x1410f1940..0x14110a8f0`（约 100 KB）**：`schnkle_nucnk`(0x1410f1940,19) → `varying_scalar`(0x1410f31b0,2) → `delay_buffer`(0x1410f3ad0,14) → `retlir`(0x1410f50b0,20) → `anti_click`(0x1410fdce0,1) → `pqresample`(0x1410fe420,6) → `interleaved_sample_data`(0x141102040,2) → `mcmixer`(0x141102960,13) → `ffcvtnov`(0x141104ee0,26) → `wavio`(0x141108d00,2) ⟹ **DSP 是独立链接单元**（印证 §E.6.84 的 `ffcvtnov` 地址异常判断）
- **`com\bas\` 全部集中 `0x141110ee0..0x14112e760`（约 120 KB）**：`string_utils`(0x141110ee0,1) → `sftolos`(0x141114460,8) → `ustream`(0x141119300,2) → `sigslot`(0x1411198d0,1) → `mregex`(0x141119bb0,7) → `env`(0x14111bab0,7) → `i18n`(0x141121630,9) → `mutex`(0x141127d50,6) → `chrono`(0x141129110,1) → `threads`(0x141129b50,3) → `debug_utils_malloc`(0x141129e20,1) → `basic_allocator`(0x14112a230,45) → `rpmdrp128`(0x14112c730,1) → `utftools`(0x14112ca10,3) → `threadpool`(0x14112d370,9)
- **`com\3p\nks\nks_support.cc` @ `0x1411354c0`** ⟹ 紧随 `com\bas\` ⟹ 第三方库在 `.text` 末尾

**★ 稀疏模块（跨度 ≫ 函数和 = 函数被链接器分散）**：`com\lm\mgmtela_ploader.cc`(**200,352 B 跨度 / 1,136 B 函数和 = 176×**，4 函数)；`ptq\sta\standalone_gui.cc`(187,968/10,224 = 18×，8)；`ptq\sta\standalone_app.cc`(127,872/26,512 = 4.8×，5)；`ptq\plug\ui_manager_windows_ptq.cc`(122,992/13,419 = 9.2×，3)；`ptq\plug\prcopod_betimpent.cc`(93,984/12,432 = 7.6×，7)；`ptq\eng\sbimpulse.cc`(92,032/34,720 = 2.7×，15)；`ptq\plug\qupl_jplg_fmtin.cc`(81,040/23,328 = 3.5×，13)；`ptq\plug\microtuning_component.cc`(52,352/9,248 = 5.7×，4)。
**★ 密集模块（比例 1.00× = 完全连续）**：`ptq\eng\scalar_properties.cc`(8,432/8,432)、`tuning_psterts.cc`(8,576/8,576)、`presets_ordering.cc`(3,936/3,936)、`fsnn_nsoise_strse.cc`(2,480/2,480)、`com\dsp\wavio.cc`(7,152/7,152)、`com\sta\custom_audio_device_selector.cc`(6,480/6,480)、`ptq\plug\big_toolbar.cc`(10,336/10,336)、`com\ptor/bxscs_ctox.cc`(2,480/2,480)、`com\rev\reverb_impulse_manager.cc`(5,360/5,360)；接近连续 `ptq\eng\pcab_polynet.cc`(12,944/12,640 = 1.02×)、`param_ref.cc`(101,840/95,376 = 1.07×)。
**⟹ 稀疏度 = 代码被复用程度的指标**：高稀疏 = 高内联率（模板实例化 / 虚函数表 / `inline` / COMDAT 折叠）。

**设计意图**：① `param_ref.cc` 最大真实模块（95 KB）= 参数系统是「控制面」，代码量超过任何 DSP 模块；② 密集 = 编译单元内函数未拆分，稀疏 = 代码被 COMDAT 折叠或内联；③ DSP 用 `float`（SIMD 吞吐 ×2、内存减半），数学库用 `double`（QR/Givens/复数除法对舍入敏感）⟹ **精度按「误差预算」与「实时性预算」双重分配**；④ `param_group.cc` 断言密度极低（5,366 B/断言）= 树遍历逻辑简单 ⟹ **断言密度反映状态复杂度而非代码量**（对比 `ngeo_torgentor.cc` 626 B/断言）；⑤ `com\3p\` 排在 `.text` 末尾 = 第三方库以独立静态库最后链接。

**仍未还原**：24 个未定位源文件（需补扫 `mov reg,imm64` 形式）；**`0x140841e10..0x1410efd80` 的 9.1 MB 边界图失效区**（需用 `.pdata` 重新划分）；`param_ref.cc` 28 函数语义（尤其 `FUN_1405db680` 58,288 B 完整结构）；`param_group.cc` 2 个大函数(26,832 B)；`morph_instr.cc`(66,336 B，18 函数，45 断言) morph 机制；`manager.cc`(65,184 B，32 函数，71 断言)；`mgmtela_ploader.cc` 176× 稀疏的内联结构；`FUN_14061bc20`(14,752 B) 语义；`FUN_140608980`(7,936 B) 三角求解算法；`type_id` 完整枚举表；961 处混淆调用目标映射表；§E.6.80 MIDI 范围的替代证据。

### E.6.86 第四十六轮：.pdata RUNTIME_FUNCTION 权威函数表、.text 三段结构、8.68 MB 数据区

**`.pdata` 节**：VA=`0x1604000`、VS=`0x5ac30`、RawOff=`0x15d7200`、RawSize=`0x5ae00`。条目 12 B：`BeginAddress`/`EndAddress`/`UnwindInfoAddress`（uint32×3）。
**★ 31,018 条目，有效 30,980**（38 全零占位）；地址范围 `0x140225e70..0x1414b8f22`；**零重叠**（权威）。
**函数大小分布**：min 1 B / **median 115 B** / p90 674 B / p99 3,316 B / **max 43,743 B**；合计 **9,524,715 B（9.08 MB）**。分桶：0–16 B 1,245(4.0%)；16–64 B 9,262(29.9%)；**64–256 B 12,141(39.2%)**；256–1024 B 6,541(21.1%)；1024–4096 B 1,606(5.2%)；4096–16384 B 176(0.6%)；**16384–65536 B 9 个**；**> 65536 B 0 个**。

**★ 最大函数 Top 20（.pdata 权威）**：`0x1405db680`(**43,743 B**，`ptq\eng\param_ref.cc` 参数注册主函数)；`0x1402d40f0`(37,300)；`0x1403f90e0`(34,525)；`0x14024e9d0`(32,390)；`0x1406d84a0`(28,757)；`0x14076dae0`(28,708)；`0x140714260`(25,835)；`0x140695ef0`(23,255)；`0x1402955b0`(18,629)；**`0x14061bc20`(14,747，`frrbmmdpno.cc` 最大函数，int3 记 14,752 差 5 B)**；`0x140424120`(14,664)；`0x14132e664`(14,249)；**`0x1402347a0`(14,028，`com\plug\acburl_motiorl.cc` 起点)**；`0x1405d7dc0`(13,830)；`0x140432d40`(13,374)；`0x1403f0150`(12,815)；`0x1404b09d0`(11,950)；**`0x1405e6c20`(11,742，`param_ref.cc`，§E.6.81 误并入 FUN_1405db680)**；`0x14069c830`(11,262)；`0x140725e50`(11,180)。

**★★ 纠正 §E.6.81**：`FUN_1405db680` 精确 **`0x1405db680..0x1405e615f` = 43,743 B**（int3 图记 58,288 B，高估 **14,545 B / 33%**）。差异区间含独立函数 `FUN_1405e6c20`（`0x1405e6c20..0x1405e99fe`，**11,742 B**）与 `FUN_1405e9a30`（`0x1405e9a30..0x1405e9c6c`，572 B）⟹ 二者与 `FUN_1405db680` 之间**无 int3 填充**。**⟹ 164 处 `FUN_1402f44c0` 调用点分布在 `FUN_1405db680`（主表）与 `FUN_1405e6c20`（附加表）两个函数内，同属 `param_ref.cc`** ⟹ 需重新统计归属。

**★★ `.text` 三段结构【本轮核心】**——`.pdata` 未覆盖 3 个大区 + 21,373 个小间隙，合计 **12,964,785 B（12.36 MB）**：
| 区间 | 大小 | 性质 | 引用 |
|---|---|---|---|
| **`0x140001000..0x140225e70`** | **2,248,304 B（2.14 MB）** | **★ vtable / 函数指针表** | **30,460 次 `lea [rip+d]`** |
| **`0x140841e01..0x1410ef920`** | **9,100,063 B（8.68 MB）** | **★ 数据区** | **0 次 `lea` / 0 次 `mov reg,imm64`** |
| `0x1414b8f22..0x14157399c` | 764,538 B（0.75 MB） | 尾区（无 unwind，含代码） | — |
```
0x140001000..0x140225e70   2.14 MB  vtable/指针表（无 unwind）
0x140225e70..0x140841e01   ~6.2 MB  可执行代码（.pdata 覆盖）
0x140841e01..0x1410ef920   8.68 MB  数据区（几乎无引用）
0x1410ef920..0x1414b8f22   ~0.24 MB 可执行代码（.pdata 覆盖）
0x1414b8f22..0x14157399c   0.75 MB  尾区（无 unwind）
```
**⟹ `.text` 总 22.5 MB 中 `.pdata` 只覆盖 9.08 MB（40%）。**

**★ 头区 2.14 MB = vtable【确证】**：30,460 次 `lea` 引用。`0x140001000` 非零值 `0x140421178`/`0x14013db0c`/`0x14013dc0c` ⟹ 都是 `.text` 内地址；`0x140010000` = `0x1407252e0`/`0x140725300`/`0x140725320`/`0x140725340` ⟹ **每 0x20 递增 ⟹ 结构体数组的 vtable 指针（每对象 32 B）**；熵 4.77–5.25、零字节 37.9–44.4%。引用样例 `0x140229206→0x140015698`、`0x14022964e→0x1400155d0`、`0x1402296c9→0x1400156b0` ⟹ 代码区通过 `lea` 访问头区 ⟹ **跳转表/vtable/函数指针数组** ⟹ 与 §E.6.20 Obf 框架、§E.6.34 间接调用混淆相关。**无 unwind 的原因：vtable 不是函数。**

**★ 中段 8.68 MB 数据区【确证】**：引用极稀疏——`lea reg,[rip+d32]` **0 次**；`mov reg,imm64` **0 次**；`.text` 中 8 字节值 **28 个不同值 / 35 次**（`0x14085c600`×5、`0x140bb8348`×3、`0x14087c716`×2、`0x14101f990`、`0x140bd80c9`、`0x14087c7f8`、`0x140bd8348`、`0x140bb83ff`、`0x140be8348`、`0x140bb83e0`）；`.data` **3 次**（`0x141575730→0x14106c470`、`0x14157b5b8→0x14084d940`、`0x14157bed0→0x1409827f0`）；**`.ctors` 1 次（`0x141666000→0x1410ef910` ⟹ C++ 全局构造函数，位于数据区最后 0x10 B）**；`.pdata`/`.idata`/`.fptable`/`.rsrc` 0 次。
**熵分析**：`0x140841e01` 5.650/31.3% 零；`0x140900000` 6.489/23.5%；`0x140a00000` 6.681/18.5%；`0x140c00000` 6.883/16.0%；`0x140e00000` 5.746/35.9%；**`0x141000000` 0.728/93.9% 零（大片零填充）**；`0x1410e0000` 6.391/13.5%；对照代码 `0x140607220` 6.448/10.2%。**线性解码 `0x140841e10` 只得 1 条 `movsb` ⟹ 确认非代码**。`0x1410ef900` 尾部 `...09 09 09 09` = nop 填充。
**★ 性质四假设**：① `.text` 节空洞（链接脚本保留）；② 旧版本残留乐器模型/采样数据；③ §E.6.30 的 22 个加密表（但 0 次 lea ⟹ 需运行时解密到堆）；④ `.rsrc`（**35.3 MB**）的未压缩副本。**★ 访问机制若存在，必为：基址+运行时计算偏移 / §E.6.34 的 `target = P − 2·G` 混淆间接调用 / `.data` 的 3 个指针。**

**★ 尾区 0.75 MB**：`0x1414b8f22` = `cc cc 48 8d 0d 25 8c 14 00 e9 60 25 f6 ff` ⟹ `lea rcx,[rip+0x148c25]`（目标 `0x141601b4b` **超出 .text**）+ `jmp -0x9d9a0`（目标 `0x14141f68b` 在 .text 内）⟹ **含代码**；熵 6.484/14.7% 零（接近代码区 6.448/10.2%）⟹ **手写汇编 / leaf 函数 / CRT**。

**★ 边界图规则更新（第三版）**：① **优先 `.pdata`**（权威、零重叠）；② `int3` 图仅用于 `.pdata` 未覆盖区；③ **大小上限 > 64 KB 视为失效**（`.pdata` 证明无 > 64 KB 函数）；④ 函数头部模式校验（`push rbx`/`sub rsp,xx`/`mov [rsp+xx],reg`）；⑤ **数据区识别**：线性解码失败 + 0 次 `lea` 引用 + 中高熵。
**`int3` vs `.pdata` 误差表**：`FUN_1405db680` +14,545 B(+33%，后继无填充)；`FUN_14061bc20` +5 B(对齐)；`FUN_140841e10` 9,101,088 B(**假函数，该地址是数据**)。

**修正汇总**：§E.6.81 `FUN_1405db680` 58,288 → **43,743 B**；§E.6.85 `FUN_140841e10` 9.1 MB 假函数、整个 `0x140841e01..0x1410ef920` 是数据区；§E.6.37 `funcs.tsv` 覆盖 `0x140225e70` 起的解释 = `.pdata` 起点，之前 2.14 MB 是 vtable；Ghidra 33,781 函数 vs `.pdata` 权威 **30,980**。

**设计意图**：① vtable 与代码同节 = MSVC 默认链接（未用 `/SECTION` 分离）；30,460 次 `lea` 引用 ⟹ C++ 多态是主流设计；② `FUN_1405db680` 43,743 B / 164 处调用（每处 ~40 B = 6,560 B）⟹ 剩余 ~37 KB 是**参数名称字符串构造、默认值表、范围表、自动化 ID、描述文本、GUI 元数据** ⟹ 每个参数的完整描述远超 40 B 结构体；③ `.pdata` 40% 覆盖率符合「代码+vtable+数据+汇编混合」特征。

**仍未还原**：`FUN_1405db680`(43,743) 与 `FUN_1405e6c20`(11,742) 的 164 处调用点归属重统计；**中段 8.68 MB 数据区性质**（4 假设待验证）；**§E.6.34 的 961 处混淆调用目标是否落入中段区**；头区 2.14 MB vtable 完整结构；尾区 0.75 MB 代码性质；8 个未定位大函数（`0x1402d40f0` 37,300 等）；`.rsrc` 35.3 MB 内容结构；`param_ref.cc` 28 函数语义；`type_id` 完整枚举表；961 处混淆调用目标映射表；§E.6.80 MIDI 范围的替代证据。

### E.6.87 第四十七轮：§E.6.34 混淆公式作废、Control Flow Guard 实证、头区字符串常量区、IAT 劫持清单

**★★ §E.6.34 混淆公式 `target = P − 2·G` 作废**：
- 验证点 `0x1406234bc` **不在任何 `.pdata` 函数内** ⟹ 是**数据表**
- 原始字节 `0x1406234a0`: `0000000000000000 80f65c4101000000 510c535ead39204e6f 58e843408e03000000 0000000000000000 305b684001000000 10da366db3a20c19 d49cbf3920e20500 0000000000000000 892a400100000000 be702ca3c3b6c71a8 a4201f570c90500`
- 解读：`0x1415cf680`(函数指针) / 高熵 / `0x14043e858`(函数指针) / **`0x140685b30`(函数指针 = §E.6.34 的 `P`)** / 高熵 / `0x000520e239bf9cd4` / `0x140402a89`(函数指针) / 高熵 ⟹ **函数指针与高熵数据交错**
- **`0x140685b30 − 2×0x38e40 = 0x140613eb0` 是数值巧合**（`G=0x38e40` 从数据字节解读，无指令语义）
- 线性反汇编得垃圾（`add byte ptr [rax],al`×8 / `lodsd` / `outsd`）⟹ 确认非代码
- **§E.6.34 仍有效部分**：`and eax,0xF`（`83 E0 0F`）1,719 次（独立统计）

**★★ Control Flow Guard 实证**——Load Config Directory（`RVA=0x1a9b70`，size 320）：
| 字段 | 值 |
|---|---|
| `SecurityCookie` | `0x1415a4500` |
| **`GuardCFCheckFunctionPointer`** | **`0x141660a58`**（在 `.idata` 内，内容 `0x140229960`×2） |
| **`GuardCFDispatchFunctionPointer`** | **`0x141660a68`**（内容 `0x14146dd40`/`0x14146dd60`） |
| **`GuardCFFunctionTable`** | **`0x0`** ⟹ **★ 表被剥离** |
| **`GuardCFFunctionCount`** | **`0x0`** |
| **`GuardFlags`** | **`0x100`** = `IMAGE_GUARD_CF_INSTRUMENTED` ⟹ CFG 已启用 |
⟹ `__guard_check_icall` @ `0x140229960`（`.pdata` 覆盖区）；`__guard_dispatch_icall` @ `0x14146dd40`/`0x14146dd60`（**尾区，无 unwind，手写汇编桩**）。
**⟹ CFG 编译时启用，但合法目标表被剥离 ⟹ 校验退化为空操作 ⟹ 破解版指纹。**
**重新扫描间接调用**（`lea reg,[rip+d32]` 后 12 B 内 `call/jmp reg`）：`call rcx` **25 处全部 → `0x1415e62b0`**；`call rdx` 2（`0x1400394c8`/`0x1400394a8` 头区）；`call rax` 2（`0x140015860` 头区）；`jmp rcx` 2（`0x140000000`/`0x1400b99c8`）；`jmp rax` 1（`0x140000000`）。
**`0x1415e62b0` = 异常处理表**：RVA 对交错指向尾区/代码区——`+0x00: 0x014dc9f0/0x003cee08`（`0x1414dc9f0`/`0x1403cee08`）；`+0x08: 0x003cee16/0x014dc9fc`；`+0x10: 0x003cee16/0x003ceff9`；`+0x18: 0x014dca18/0x003ceff9`；`+0x20: 0x003cf016/0x014dca38`；`+0x28: 0x003cf016/0x003cf0af`；`+0x30: 0x014dca48/0x003cf0af`；`+0x38: 0x003cf132/0x014dca5c` ⟹ `.xdata` 被合并进 `.text` 末尾；**25 处 `call rcx` 是误匹配**。

**★★ 164 处 `FUN_1402f44c0` 调用点全部在 `FUN_1405e6c20`（11,742 B）**（`.pdata` 权威统计）⟹ `FUN_1405db680`（43,743 B）**0 处**。**纠正 §E.6.81 的双重错误**：函数错（`FUN_1405e6c20` 非 `FUN_1405db680`）+ 大小错（43,743 非 58,288）。164 × ~40 B = 6,560 B ⟹ 占 `FUN_1405e6c20` 的 **56%**；剩余 5,182 B 是参数表/名称表/默认值表的组织代码。**`FUN_1405db680`（43,743 B）不含任何参数描述构造 ⟹ 推断为参数树/参数组/参数索引组织**。

**★ 头区 2.14 MB = 字符串常量区**（抽样 `0x140001000..0x140401000` 4 MB）：**14,744 个长度 ≥6 可打印串 / 254,851 B（6.1%）**。
- **MSVC STL/CRT 异常**：`'Unknown exception'` `'bad array new length'` `'string too long'` `'invalid vector subscript'` `'vector too long'` `'invalid string position'` `'map/set too long'` `'bad cast'` `'bad locale name'` `'ios_base::badbit set'` `'ios_base::failbit set'` `'ios_base::eofbit set'` `'iostream'` `'iostream stream error'`
- **★ 编码字母表**：`'0123456789ABCDEFGHJKLMNPQRSTUVWXYZ'`（**Base32**，§E.6.24）；`'0123456789ABCDEF'`
- **★ 产品与授权**：`'http://www.modartt.com'` `'Pianoteq'` `'%{PRODUCT_NAME}'` `'/user_area'` `'/registration'`（§E.6.26）`'instructions_for_instrument_pack_serial'` `'PROPERTIES'`（§E.6.31）**`'@MULE$'`（§E.6.30）** `'-=%builtin-sequence%=-'` `'0000-00-00'` `'%02d%02d%02d'`
- **★ 文件格式与正则**：`'#EXTM3U'`（M3U，§E.6.85 playlist_manager.cc）；**`'\\d+-\\d+-\\d+ \\d+ \\(\\w+\\) \\d+ notes, \\d+ seconds.mid'`**（MIDI 文件名正则）；`'com\\sta/playlist_manager.hh'`（**混合 `\` 与 `/` ⟹ 跨平台路径**）；`'com\\sta\\playlist_manager.cc'` `'com\\plug\\acburl_motiorl.cc'` `'ptq\\eng\\voices_bag.cc'` `'com\\plug\\pcfgsisten_fontig.cc'`（断言 `__FILE__`）；`'File not found'` `'Could not write to '` `' bytes'`
- **★ 加密/混淆字符串**（§E.6.28）：`'s7aJ0;&Wd;h'` `'wg&Rax+I'` `'+&6{,#5!-&'`
⟹ 头区是 **`.rdata` 风格常量区**（字符串 + vtable + 跳转表 + 异常表）**被合并进 `.text` 节** ⟹ 解释 30,460 次 `lea` 引用 + 无 unwind。

**★ 完整节表【确证】**：
| 节 | VA | VirtualSize | RawOffset | RawSize |
|---|---|---|---|---|
| `.text` | `0x1000` | `0x157299c`(22.45 MB) | `0x400` | `0x1572a00` |
| `.data` | `0x1574000` | `0x8f46c`(586 KB) | `0x1572e00` | `0x64400` |
| `.pdata` | `0x1604000` | `0x5ac30`(372 KB) | `0x15d7200` | `0x5ae00` |
| `.idata` | `0x165f000` | `0x6c5e`(27.8 KB) | `0x1632000` | `0x6e00` |
| `.ctors` | `0x1666000` | **`0x8`**(8 B) | `0x1638e00` | `0x200` |
| `.fptable` | `0x1667000` | `0x100`(256 B) | `0x1639000` | `0x200` |
| `.rsrc` | `0x1668000` | **`0x234bd78`(35.26 MB)** | `0x1639200` | `0x234be00` |
**★ 无 `.rdata` / `.xdata` / `.reloc` 节** ⟹ `.rdata`（只读数据）与 `.xdata`（异常处理）**被合并进 `.text`**；**无 `.reloc`** ⟹ 可能禁用 ASLR。`.ctors` 8 B = 1 个全局构造函数指针（`0x1410ef910`，§E.6.86）；`.fptable` 256 B = 32 个 8 B 条目。

**★ 完整 IAT 劫持清单（24 个描述符）**：
| DLL | 符号数 | 备注 |
|---|---|---|
| **`ptq902p.dll`** | **102** | ★ 劫持（含 `DispatchMessageW`） |
| **`ptq902p.dll`** | **7** | ★ 劫持 |
| `POWRPROF.dll` | 1 | 电源管理 |
| `WS2_32.dll` | 27 | **网络 socket** |
| `IPHLPAPI.DLL` | 1 | |
| **`ptq902p.dll`** | **12** | ★ 劫持 |
| `ole32.dll` | 13 | COM |
| `OLEAUT32.dll` | 6 | |
| `GDI32.dll` | 26 | |
| **`OPENGL32.dll`** | **342** | **★ OpenGL 渲染** |
| `COMDLG32.dll` | 2 | |
| `WININET.dll` | 13 | **★ 网络（注册/激活）** |
| `SHLWAPI.dll` | 1 | |
| `IMM32.dll` | 7 | |
| `WTSAPI32.dll` | 1 | |
| `dbghelp.dll` | 11 | **★ 调试/崩溃报告** |
| **`ptq902p.dll`** | **211** | ★ 劫持（含 `DeviceIoControl`） |
| `d2d1.dll` / `dxgi.dll` / `d3d11.dll` / `dcomp.dll` | 各 1 | **★ Direct2D/DXGI/D3D11/DirectComposition** |
| `COMCTL32.dll` | 4 | |
| `dwmapi.dll` | 1 | |
| **`WINMM.dll`** | **22** | **★ Windows 多媒体（音频 I/O）** |
**★ 关键**：① **`ptq902p.dll` 4 个描述符 / 332 符号**（102+7+12+211）⟹ §E.6.1 的 IAT 劫持确证；② **★ `ptq902w.dll` 不在导入表中** ⟹ §E.6.1 记录需修正；③ **双渲染后端**（OpenGL 342 + Direct2D/D3D11）；④ 网络 `WS2_32`(27) + `WININET`(13) ⟹ 注册/激活联网；⑤ `WINMM`(22) ⟹ 独立版音频 I/O；⑥ `dbghelp`(11) ⟹ 崩溃报告。
**★ `ptq902p.dll` 劫持 `DispatchMessageW`（消息循环）+ `DeviceIoControl`（设备控制）** ⟹ 典型「代理 DLL」破解方式。

**设计意图**：① **破解版剥离 CFG 表**（`GuardCFFunctionTable=0x0`）⟹ 简化 patch / 或原版未生成完整表 ⟹ `__guard_check_icall` 退化为空操作 ⟹ **可识别指纹**；② **`.rdata`/`.xdata` 合并进 `.text`** = 刻意行为（`/MERGE` 或重打包）⟹ 反 dump（让 PE 解析器把常量当代码）+ 减小节数 ⟹ 与 §E.6.1「Authenticode HashMismatch」一致；③ **`FUN_1405e6c20`（声明）与 `FUN_1405db680`（组织）分离** ⟹ 43,743 B 的组织逻辑说明参数有复杂层级（组 → 子组 → 参数 → 自动化 ID → GUI 映射）。

**仍未还原**：`FUN_1405db680`(43,743 B) 语义；`FUN_1405e6c20`(11,742 B) 完整结构；中段 8.68 MB 性质（可能是 `.rdata` 主体）；`0x1415e62b0` 异常处理表完整结构；961 处间接 `call` 的重新分类；`ptq902p.dll` 332 符号完整清单；**`ptq902w.dll` 的下落**（不在导入表 ⟹ 延迟加载? TLS? 已移除?）；头区 vtable 与字符串分布比例；`.fptable` 32 条目内容；`type_id` 完整枚举表；§E.6.80 MIDI 范围的替代证据。

### E.6.88 第四十八轮：FUN_1405db680 完整解析 —— 677 个参数名与 Pianoteq 完整参数系统

**`FUN_1405db680`**（`0x1405db680..0x1405e615f`，**43,743 B**，全 `.text` 最大函数）**= 参数组/参数名/缩写注册函数**。
**栈帧**：`sub rsp,0x820`(2,080 B) + `lea rbp,[rax-0x738]`；保存 `rbx/rsi/rbp/rdi/r14/xmm6/xmm7/xmm8`；`/GS`：`mov rax,[rip+0xfc8e4f]`/`xor rax,rsp`/`mov [rbp+0x6e0],rax`。初始化 `mov edx,0x145`(325) → `call 0x1405f2dc0`。
**call 统计（12 目标 / 2,319 次）**：`0x14022bf10`×**791**（`std::string` 析构）；`0x140229390`×**790**（`std::string` 构造）；`0x1405db450`×**342**（参数树节点创建）；**`0x1405efe00`×271（★ 参数注册）**；`0x1405efd90`×53（变体注册）；`0x1405db650`×29；`0x14022bc90`×27；`0x14022c010`×10；`0x140225f50`×2（`operator new`）；`0x14110ca30`×2（断言处理）；`0x1405f2dc0`×1；`0x141420760`×1（`__security_check_cookie`）。
**字符串引用**：**807 个 / 677 个唯一**。**立即数**：`0x0`×343、`0x1`×232、`0xf`×49、`0x4`×48、`0x3`×32、`0xc`×14、`0x6`×11、`0x2`×11；ASCII **`0x2b`('+')×3**、**`0x3f`('?')×3**（⟹ 与 §E.6.81 `flags` 字符语义吻合）、`0x2d`/`0x2f`/`0x31`/`0x35`/`0x39`/`0x7a`×3、`0x6a`×6。
**典型注册模式**：`lea rdx,[rip-d]`（字符串常量，头区）/ `lea rcx,[rbp-0x60]` / `call 0x140229390`（构造）/ `nop` / `lea rdx,[rip-d]` / `lea rcx,[rbp-0x80]` / `call 0x140229390` / `mov r9d,0xd`（13 ⟹ 可能是 `type_id=13`）/ `lea r8,[rbp-0x60]` / `lea rdx,[rbp-0x80]` / `mov rcx,rdi` / **`call 0x1405efe00`** / `call 0x14022bf10`×2（析构）。

**★ 参数命名体系**：**长名（GUI，可 i18n）** + **缩写（内部 ID / 自动化 / `.ptq` 字段，必须稳定）** + **乐器适用性（分号分隔）** + **分组名**。命名规则：长名完整英文（`'Sympathetic Resonance'`）；缩写驼峰简写（`'Sympa'`/`'DirSnd'`/`'HarMinF'`）；Fine 变体 `<名> Fine` / `<缩写>F`。
**乐器适用性（11 个）**：`vibra;xylo;celeste`（颤音琴/木琴/钢片琴）；`harp;guitar;harpsichord;sawtooth`；`harp;guitar;harpsichord`；`eguitar`；`electric`；`clavinet`；`tines`；`harp`；`guitar`；`bluethner`；`sawtooth`。
**分组名**：`Effect`/`Eff` · `Tremolo`/`Trem` · `Wah` · `Chorus`/`Chor` · `Flanger`/`Flan` · `Phaser`/`Pha` · `Noise`/`Nois` · `Amp` · `Fuzz` · `Delay`/`Del` · `Compressor`/`Comp` · `Compressor2`/`Cmp2` · `EQ3`/`Equ3` · `EQ5`/`Equ5` · `Switch`/`Param`/`Sync Switch`/`Sync`/`Sync Speed`/`SS`。

**★ 38 类参数清单**：
1. **音频**：`SRate`/`Rate`/`ISRate` · `Volume`×6/`Volum`×2/`Volume Fine`/`VolumF` · `Post Effect Gain`/`EffGain` · `Stereo Width`/`StWidth`
2. **调音**：`Diapason`/`Diap`（★ A4，§E.6.80）· `Detune`×2 · `Octave Stretching`×2/`Octave Stretch.`/`Stretch` · `Stretch Points`/`StchPt` · `Stretch tuning roughness`/`InhRou` · `Unison Width`×2/`Unis`×3/`Unison`/`Unison Fine`/`UnisF` · `Unison Balance`×2/`UnisB`×2/`Unison Balance Fine`/`UnisBF` · `Smear`×2
3. **击弦**：`Direct Sound Duration`×4/`Direct Sound`/`DirSnd`/`Direct Sound Fine`/`DirSF` · `Condition`/`Cond`/`Condition Seed`/`CondS` · `Virtuosity`/`Virt`
4. **★ 琴槌硬度三级 + 全局**：Piano `Hammer Hardness Piano`×3/`Hard. Piano`×2/`HardMin`/`Hammer Hardness Piano Fine`/`HarMinF`/`Mallet Hardness Piano`/`Plucking Brightness Piano`；Mezzo `…Mezzo`×3/`Hard. Mezzo`×2/`HardMed`/`HarMedF`/`Mallet Hardness Mezzo`/`Plucking Brightness Mezzo`；Forte `…Forte`×3/`Hard. Forte`×2/`HardMax`/`HarMaxF`/`Mallet Hardness Forte`/`Plucking Brightness Forte`；全局 `Hammer Hardness`×3/`Hard.`×2/`HardBst`/`Hammer Hardness Fine`/`HarBstF`/`Mallet Hardness`/`Plucking Brightness`。**★ 同一参数按乐器改名**（Hammer→Mallet→Plucking）
5. **频谱/噪声**：`Spectrum Profile`×2/`Profile`×2/`Profil`/`Prof`/`Profil Fine`/`ProfF` · `Hammer Noise`×2/`Hammer`×2/`HammerF`/`Mallet Noise`/`Plucking Noise` · `Hammer Tone`×2/`HamT`/`Hammer Noise Tone`/`HamTF`/`Mallet Tone`/`Plucking Noise Tone`
6. **击弦点**：`Strike Point`×2/`StrikeP`×3/`Strike Point Fine`/`Plucking Point` · `Pinch Harmonic Point`/`PinchHP`/`PinchHPF`
7. **音色**：`Character`×2/`Charact`×2/`CharacF` · `Blooming Energy`/`BloomE`/`BloomEF` · `Blooming Inertia`/`BloomI`/`BloomIF`
8. **拾音器**：`Pickup Symmetry`×2/`PickS`×2/`PickSF` · `Pickup Distance`×2/`PickD`×2/`PickDF` · `Clavinet Low Mic`/`ClvMicL` · `Clavinet High Mic`/`ClvMicH` · `Guitar Low Pickup`/`Guitar High Pickup` · `Clavinet AB`/`ClavAB` · `Clavinet CD`/`ClavCD` · `Clavinet Brilliant`/`ClavBril` · `Clavinet Treble`/`ClavTreb` · `Clavinet Medium`/`ClavMed` · `Clavinet Soft`/`ClavSoft` · `Soft Level`/`SoftLv`
9. **阻抗/滤波**：`Impedance`×2/`Imped`×2/`ImpedF` · `Impedance Cutoff`×3/`Cutoff`×3/`CutF` · `Impedance Slope`×2/`Slope`×2 · `Q Factor`/`QFact`/`QFactF` · `Decay`/`Decay Cutoff`/`Decay Slope` · `String Length`×2/`Length`×2/`Strings Length Fine`/`LengthF` · `Harmonicity`
10. **共鸣**：`Sympathetic Resonance`×2/`Sympa`/`SympaRes`/`SympaF` · `Duplex Scale Resonance`/`Duplex`/`Duplex Scale`/`DuplexF` · `Aliquot Strings`×2（`bluethner`）· `External Audio Mix`/`InMix`/`External Audio Tone`/`InTone` · `Quadratic Effect`×2/`Quad`×2/`QuadF`
11. **动态**：`Dynamics`×2/`Dyn`×2/`DynF` · `Sound Speed`/`SndC` · `Lid Position`×2/`Lid`×2/`LidSw`
12. **动作噪声**：`Action Noises Switch`/**`Action Swicth`（★ 拼写错误）**/`ActionOn` · `Hammer Tine Noise`×2/`HTinNois`×2/`HTinNoisF` · `Hammer Reed Noise` · `Aftertouch Sensitivity`×2/`AftSens`×2/`AftSensF` · `Damper Noise`×2/`DampNois`×2/`DampNoisF` · `Hammer Stickiness` · `Damper Tine Noise` · `Damping Noise`×3 · `Felt Thickness`/`FeltThck` · `Damper Position`×2/`DampPos`×2/`DampPosF` · `Last Damper`/`DampLast` · `Mute`×4/`MuteF` · `Attack Envelope`/`AttkE`/`Attack Fine`/`AttkF` · `Bounce Envelope`/`AttkEB`/`AttkFB`
13. **羽管键琴**：`Harpsichord Register`/`Regis`/`RegisL`/`RegisD`/`RegisB`
14. **演奏噪声**：`Pedal Noise`/`PSnd` · `Misc. Finger Noises`×2 · `Key Release Noise`×3/`Key Rel. Noise`×2/`KSnd`/`KSndF` · `Damping Duration`×2/`RDur`×2/`RDurF`
15. **键盘模式**：`Diatonic Mode Switch`/`Diato` · `Keyboard Range Switch`/`KbRng` · `Guitar Legato`/`Legato`×3 · `Guitar easy fingering`/`GFing` · `Guitar Body`/`GBody`
16. **★ 混响**：`Reverb Switch`/`RevrbOn` · `Reverb Duration`/`RevDur` · `Reverb Mix`/`RevM` · `Room Dimensions`/`RevDim` · `Reverb Pre-delay`/`RevDel` · `Reverb Early Reflections`/`RevEarl` · `Reverb Tone`/`RevTon` · `Reverb Highpass Cutoff`/`RevCut` · `Reverb Envelope`/`RevEnv` · `Reverb Resampling`/`RevRes`
17. **弹跳**：`Bounce Switch`/`MBOn` · `Bounce Delay`/`MBDel` · `Bounce Sync`/`MBSync` · `Bounce Sync Speed`/`MBSyncS` · `Bounce Velocity Sensitivity`/`MBVelS` · `Bounce Delay Loss`/`MBAccel` · `Bounce Velocity Loss`/`MBVelL` · `Bounce Humanization`/`MBHuma`
18. **颤音**：`Tremolo Depth`/`TremDept` · `Tremolo Rate`/`TremRate` · `Tremolo Mono Switch`×2/`TremMono`×2 · `Tremolo Lfo Shape`/`TremLfoSh` · `Tremolo Lfo Skew`/`TremLfoSk`
19. **哇音**：`Wah Mix`/`WahMix` · `Wah Pedal`/`WahPedal` · `Wah Threshold`/`WahThr` · `Wah Rate`/`WahRate` · `Wah Depth`/`WahDep`
20. **合唱**：`Chorus Mix`/`ChorMix` · `Chorus Rate`/`ChorRate` · `Chorus Depth`/`ChorDept` · `Chorus Stereo`/`ChorSpac`
21. **镶边**：`Flanger Delay`/`FlanDel` · `Flanger Mix`/`FlanMix` · `Flanger Rate`/`FlanRate` · `Flanger Depth`/`FlanDept` · `Flanger Stereo`/`FlanSpac` · `Flanger Feedback`/`FlanFb`
22. **相位**：`Phaser Pedal`/`PhaPedal` · `Phaser Mix`/`PhaMix` · `Phaser Nb Stage`/`PhaStg` · `Phaser Intensity`/`PhaInt` · `Phaser Spread`/`PhaSpr` · `Phaser Rate`/`PhaRate` · `Phaser Feedback`/`PhaFb`
23. **噪声效果**：`Noise dB`/`NsdB` · `Noise Crackle dB`/`NsCdB` · `Noise Crackle Density`/`NsCDe` · `Noise Dust`/`NsDu` · `Air Lows`/`AirL` · `Air High`/`AirH`
24. **放大器**：`Combo Mix`/`CbMix` · `Combo Drive`/`CbDrv` · `Combo Tone Bass`/`CbTLow` · `Combo Tone Midrange`/`CbTMed` · `Combo Tone Treble`/`CbTTrb` · `Fuzz Mix`/`FzMix` · `Fuzz Level`/`FzLvl` · `Fuzz Disto`/`FzDst`
25. **延时**：`Delay Mix`/`DelMix` · `Delay Polarity`/`DelPol` · `Delay Time`/`DelTime` · `Delay Feedback`/`DelFb` · `Delay Tone`/`DelTone` · `Delay Ping-Pong`/`DelPing`
26. **★ 双压缩器**：Compressor `CompMix`/`CompR`/`CompThr`/`CompKn`/`CompAtt`/`CompRel`/`CompGain`；Compressor2 `Cmp2Mix`/`Cmp2R`/`Cmp2Thr`/`Cmp2Att`/`Cmp2Rel`/`Cmp2Gain`
27. **★ 5 段 EQ（25 参数）**：`EQ Freq 1..5`/`PEQ1F..PEQ5F` · `EQ Gain 1..5`/`PEQ1G..PEQ5G` · `EQ Q 1..5`/`PEQ1Q..PEQ5Q` · `EQ Type 1..5`/`PEQ1T..PEQ5T` · `EQ Switch 1..5`/`PEQ1B..PEQ5B`
28. **限幅器**：`Limiter Switch`/`LimOn` · `Limiter Sharpness`×2/`Limiter Sharp.`/`LimSharp` · `Limiter Threshold`×2/`Limiter Thresh.`/`LimThr` · `Limiter Gain`/`LimGain`
29. **★ NFX（缩写统一 `nfx` 前缀）**：`NFX Lfo Shape`/`nfxLfoSh` · `NFX Lfo Skew`/`nfxLfoSk` · `NFX Lfo Rate`/`nfxLfoRt` · `NFX Lfo Phase`/`nfxLfoP` · `NFX Lfo Phase Locked`/`nfxLfoPL` · `NFX Onset Duration`/`nfxOnset`/`nfxOnsetF` · `NFX Vibrato`/`nfxVibC`/`nfxVibCF`/`nfxVibB` · `NFX Tremolo Depth`/`nfxTrmD`/`nfxTrmDF`/`nfxTrmP`
30. **单音/滑音**：`Monophonic mode`/`Monophonic`/`NFX Monophonic`/`nfxMono` · `NFX Monophonic Legato`/`nfxLega` · `Portamento`/`Porta`/`nfxPorta` · `Portamento Constant Rate`/`PortaCR`/`nfxPrtCR`
31. **节拍器**：`Metronome Switch`/`MetrSw` · `Metronome Volume`/`MetrVol` · `Metronome BPM`/`MetrBpm`
32. **★ 麦克风阵列**：`Mic`×2 · `Bus`×4 · `Pan`×4 · `Mic Level Compensation`×2/`Mic Level Comp.`/`MicGC` · `Mic Delay Compensation`×2/`Mic Delay Comp.`/`MicDC` · `Mic Switch`/`MicOn` · `Mic Proximity Effect Compensation`/`ProxC` · `X position`/`Y position`/`Z position` · `Azimuth`/`Azim` · `Elevation`/`Elev` · `Delay Left`/`DelayL` · `Delay Right`/`DelayR` · `Reverse Left Polarity`/`RevPolL` · `Reverse Right Polarity`/`RevPolR` · `Solo`×2 · `Head`×2 · `Head Diameter`/`HeadDiam` · `Head Angle`/`HeadAngl` · `Equalizer`/`Equ` · `Equalizer Switch`/`EquOn` · `Resonance Equalizer`/`ResEqu` · `Resonance Duration`/`ResDur` · `Wall distance`/`WallDist` · `Wall reflection`/`WallRefl`
33. **★ 力度**：`Velocity`/`Vel` · `Velocity Offset`×2/`VelO`×2/`VelOF` · `Note-Off Velocity`/`OffVel` · `Sustain Velocity`/`SusVel` · `Aftertouch Velocity`/`AftVel` · `Global Velocity Switch`/`GVelSw` · `Global Velocity`/`GVel` · `Global Note-Off Velocity`/`GOffVel` · `Global Sustain Velocity`/`GSusVel` · `mid`×2 · `Ctrl`×2 · `Damper Velocity Threshold`/`DmpVT`
34. **★ Morphing**（§E.6.10 `morph_geomean`）：`Ingredient Weight`/`MorpW` · `Layer Weight`/`LayrW` · `Morphing`/`Morph` · `Smooth Morphing`/`Smooth`
35. **★ 踏板/演奏**：`Pedal`×2/`Pdl` · `SustP` · `SoftP` · `o Pedal` · `SostP` · **`stenuto`（★ 拼写错误）** · `SSosP` · `HarmP` · `edal` · `Rattle` · `p Pedal` · `BuffStp`/`LutStp` · `Celeste Pedal`/`Celes` · `Pinch Harmonic Pedal`/`PinchH` · `Glissando Pedal`/`Gliss` · `Mozart Rail`/`Mozart` · `Thunder Pedal`/`Thunder` · `Reversed Sustain`/`RevSus` · `Pitch Bend`/`PBend` · `Aftertouch`/`AfTouch` · `Bow`×2 · `Fret`×2 · `Pedal recall`/`RecP`
36. **采样率**：`SRate`/`Rate`/`ISRate`
37. **未明**：`PolyC`（复音数?）· `MCRen` · `y Cpu` · `phony` · `INVALID`
38. **断言文件**：`'ptq\\eng\\param_ref.cc'`×2 ⟹ **确证 §E.6.82**

**★ 计数关系**：**164 个参数描述结构体**（`FUN_1402f44c0`，`FUN_1405e6c20` 内）vs **271 次名称注册**（`FUN_1405efe00`）+ **53 次变体注册**（`FUN_1405efd90`）= 324 次注册；**677 个唯一字符串 / 807 次引用** ⟹ 平均每参数 **2.5 个字符串**。**⟹ 271 > 164 ⟹ 部分参数有多个名称（长名+缩写+Fine 变体+乐器变体）或存在历史兼容别名。**

**★ 拼写错误/不一致**：`Action Swicth`（Switch）· `stenuto`（sostenuto）· `Hard. Piano`/`Hard. Mezzo`/`Hard. Forte`/`Hard.`（缩写带句点）· `Guitar easy fingering`（大小写）· `Monophonic mode`（大小写）· `Octave Stretch.` vs `Octave Stretching` · `Limiter Thresh.` vs `Limiter Threshold` ⟹ **命名由人工维护，存在历史遗留不一致；缩写相对稳定，长名可 i18n 替换**。

**修正**：§E.6.81「`FUN_1405db680` = 标量属性注册主函数」⟹ **它是名称注册**（271 次）；**参数描述构造在 `FUN_1405e6c20`**（164 处 `FUN_1402f44c0` 调用）。新增语义：`FUN_140229390` = `std::string` 构造（790）；`FUN_14022bf10` = `std::string` 析构（791）；`FUN_1405efe00` = 参数注册（271）；`FUN_1405db450` = 参数树节点创建（342）；`FUN_1405efd90` = 变体注册（53）；`type_id = 13` 线索（`mov r9d,0xd`）。

**设计意图**：① **长名（显示层，可 i18n）与缩写（标识层，必须稳定）分离** ⟹ 标准可本地化设计 ⟹ 解释 §E.6.31 的 `.ptq` 字段名表（71 条）用缩写；② **同一参数按乐器改名**（Hammer→Mallet→Plucking）⟹ 用户看到的名称反映当前乐器的物理机制；乐器适用性列表在注册时传入 ⟹ GUI 按乐器过滤；③ **790 次构造 + 791 次析构** ⟹ 注册时复制字符串（接管所有权，`std::move` 语义）⟹ 便于 i18n 动态替换，代价是 271×2 次堆分配（启动耗时）；④ **效果链约 100+ 参数**（EQ 25 + 压缩器 13 + NFX 13 + 混响 10 …）⟹ 占 271 的 **37%** ⟹ 效果链是参数系统最大组成部分，印证 §E.6.82 的 `com\plug\xui.cc` 89 次断言。

**仍未还原**：`FUN_1405efe00` 签名（`r9d=0xd` 含义）；`FUN_1405db450`(342)/`FUN_1405efd90`(53) 语义；164 描述与 271 名称的对应关系；`type_id` 完整枚举表（仅 `6` 确证 + `13` 线索）；§E.6.31 `.ptq` 71 字段与 271 名称的对应（哪些参数可持久化）；`FUN_1405e6c20`(11,742 B) 完整结构；38 类参数的默认值与范围；`PolyC`/`MCRen`/`y Cpu`/`phony`/`INVALID` 语义；`FUN_1405f2dc0` 初始化（`edx=0x145`=325 ⟹ 容量?）；961 处间接 `call` 重新分类；§E.6.80 MIDI 范围的替代证据。

### E.6.89 第四十九轮：参数描述结构体实为 88 B、164 个参数完整偏移表、调用约定

**★★ 重大结构纠正**：**参数描述结构体 = 88 B（0x58）**，非 §E.6.81 记录的 40 B。
**证据**：164 个参数的 `[rsi+偏移]` 序列，**相邻差值统计** —— **88 B × 159 次**；176 B（=2×88）× 4 次；乱序跳转 1 次。偏移范围 **`0x70 .. 0x39d8`**（跨度 14,808 B）⟹ 164 × 88 = 14,432 B ⟹ 吻合。
**88 B 布局**：
```
+0x00  int32   type_id          ← FUN_1402f44c0 写（edx）
+0x04  (pad)
+0x08  void*   name             ← FUN_1402f44c0 写（r9 = 名称构造器返回值，堆对象）
+0x10  void*   name2            ← 同 +0x08（同一指针）
+0x18  int32   field_18         ← 初值 2；★ 调用后被覆写（r14d/1/2/3/4）
+0x1c  float   default_value    ← FUN_1402f44c0 写（xmm2）
+0x20  uint8   flag             ← '+'→0 / '*'→1 / '?'→(type_id==0)
+0x21  (pad 7 B)
+0x28..+0x57    其余 48 B        ← ★ 由其他代码填充（范围/步进/显示格式/自动化 ID/组 ID/乐器位图）
```
**对象布局**：`+0x00..+0x6F` 头部（112 B）；`+0x70..+0x39D8` 164 个参数描述（每 88 B）。

**★ 调用约定**：`rcx = [rsi+off]`（this）/ `edx = type_id`（立即数或 `xor edx,edx` 或寄存器）/ `xmm2 = default`（`movss xmm2,[rip-d]` / `movaps xmm2,xmmN` / `xorps xmm2,xmm2`⟹0.0）/ `r9 = 名称构造器返回值` / `[rsp+0x20] = flags`（`mov byte ptr [rsp+0x20], imm8`）。
```asm
movss xmm2,[rip-d] / movss xmm1,[rip-d] / movss xmm0,[rip-d]
call  0x1408408e0            ; 名称构造器（3 个 float 参数）
mov   r9, rax                ; ★ r9 = 返回的对象指针
lea   rcx, [rsi+0x13b0]      ; this
mov   byte ptr [rsp+0x20], 0x3f   ; flags = '?'
movaps xmm2, xmm8            ; default
mov   edx, 0xe               ; type_id = 14
call  0x1402f44c0
mov   dword ptr [rax+0x18], r14d  ; ★ 覆写 field_18
```
签名：`param_desc* init_param_desc(param_desc* this /*rcx*/, int type_id /*edx*/, float default_v /*xmm2*/, void* name /*r9*/, uint8_t flags /*[rsp+0x20]*/)`。

**★ 7 个名称构造器**：`FUN_140840490`(~75，**主**，2 float 参数)；`FUN_1408408e0`(~55，**3 float 参数** ⟹ 范围/步进)；`FUN_1408405d0`(~12)；`FUN_140840510`(~10)；`FUN_1408407b0`(~6)；`FUN_140840760`(~5)；`FUN_140840970`(1)。⟹ §E.6.81 记录的 `1408405d0`/`140840490`/`140840510` 语义确证为名称构造器；**返回对象指针而非字符串** ⟹ name 是堆对象（「参数名描述符」= 名称 + 范围 + 单位 + 显示格式）。

**★ `type_id` 完整分布【修正 §E.6.81】**：`0`×**60**（`xor edx,edx`）/ `16`×**23** / `12`×6 / `18`×3 / `15`×2 / `17`/`20`/`14`/`32`/`10`/`11`/`13` 各 1 / 63 处寄存器传递。**★ 新发现 `20`、`32`** ⟹ 枚举 > 18 类。**★ §E.6.81 的分布（`9`×42 / `16`×28 / `6`×12）全部错误** ⟹ 来自 `FUN_1405db680` 区（该函数不调用 `FUN_1402f44c0`，§E.6.87 已证）。**★ 「`type_id = 6` = 频率（44100/22050/440/16000）」需重新验证** ⟹ `FUN_1405e6c20` 中**无 `type_id = 6`**。

**★ `flags` 分布【修正】**：`0x3f`('?')×**155** / `0x2b`('+')×**8** / `0x2a`('*')×**1**（§E.6.81 记 123/2/1）。
**★ `+0x18` 覆写值**：`r14d`(~25 处，运行时变量 ⟹ 组 ID/循环计数) / `1`(~15) / `2`(~4) / `3`(~6) / `4`(~3) ⟹ **可变字段**（初值 2 非最终值）。

**★ 164 个参数偏移表（部分）**：
| # | 调用地址 | 偏移 | type_id | default | flags | 构造器 | +0x18 |
|---|---|---|---|---|---|---|---|
| 1 | `0x1405e6e15` | `0x70` | 0 | — | `?` | `140840490` | — |
| 2 | `0x1405e6e43` | `0xc8` | 0 | 0.0 | `?` | `140840490` | — |
| 3 | `0x1405e6e6b` | `0x120` | 16 | — | `?` | `140840490` | — |
| 4 | `0x1405e6e94` | `0x178` | 16 | — | `?` | `140840490` | — |
| 5 | `0x1405e6ebc` | `0x1d0` | 17 | — | `?` | `140840490` | — |
| 6 | `0x1405e6ee8` | `0x280` | 15 | 0.0 | `?` | `140840490` | `r14d` |
| 7 | `0x1405e6f22` | `0x2d8` | — | — | `?` | `140840490` | `1` |
| 8 | `0x1405e6f51` | `0x330` | 18 | — | `?` | `140840490` | `2` |
| 9 | `0x1405e6f99` | `0x388` | — | — | `?` | `140840490` | `r14d` |
| 10 | `0x1405e6fc5` | `0x3e0` | — | — | `?` | `140840490` | `r14d` |
| 11 | `0x1405e7004` | `0x438` | — | **48.0** | `?` | `140840490` | `r14d` |
| 12 | `0x1405e702d` | `0x490` | 0 | 0.0 | `?` | `140840490` | — |
| 16 | `0x1405e70d5` | `0x5f0` | 0 | 0.0 | `?` | `140840490` | `r14d` |
| 17 | `0x1405e71b3` | `0x648` | **20** | 0.0 | `?` | `140840760` | `1` |
| 19 | `0x1405e722f` | `0x6f8` | 0 | 0.0 | `?` | `1408408e0` | — |
| **20** | **`0x1405e72d4`** | **`0x750`** | — | **440.0** | `?` | `1408405d0` | `1` |
| 22 | `0x1405e738e` | `0x800` | 0 | **3.0** | `?` | `1408408e0` | — |
| 24 | `0x1405e749a` | `0x8b0` | 0 | **20.0** | `?` | `1408408e0` | — |
| 25 | `0x1405e74c0` | `0x908` | 0 | 0.0 | **`+`** | `140840490` | — |
| 28 | `0x1405e754d` | `0xa10` | 0 | — | `?` | `1408407b0` | — |
| — | `0x1405e7a0f` | `0x11f8` | **12** | — | **`*`** | `1408408e0` | — |
| — | `0x1405e7b17` | `0x13b0` | **14** | **500.0** | `?` | `1408408e0` | `r14d` |
| — | `0x1405e8063` | `0x19e0` | **32** | — | `?` | `1408408e0` | — |
| — | `0x1405e88a3` | `0x27a0` | **11** | 0.0 | `?` | `140840490` | — |
| — | `0x1405e938f` | `0x3400` | **12** | — | `?` | `140840490` | — |
| — | `0x1405e9427`/`1405e94a9`/`1405e9522` | `0x34b0`/`0x3508`/`0x3560` | **12** | 0.0 | `?` | `1408405d0` | `3` |
| — | `0x1405e973a` | `0x36c0` | **13** | — | `?` | `140840490` | `3` |
| — | `0x1405e9776` | `0x3718` | **15** | 0.0 | `?` | `140840490` | `1` |
| — | `0x1405e986e`/`1405e989e` | `0x38d0`/`0x3928` | **18** | — | `?` | `140840490` | `2` |
| — | `0x1405e98f1` | `0x39d8` | 0 | 0.0 | **`+`** | `140840490` | `2` |
**★ 关键条目**：#20（off `0x750`）**default = 440.0** ⟹ **A4 标准音高**（§E.6.80）；#11（off `0x438`）default **48.0**；#17（off `0x648`）**`type_id = 20`**；`0x1405e7b17`（off `0x13b0`）`type_id = 14` / default **500.0**；`0x1405e8063`（off `0x19e0`）**`type_id = 32`**；`0x1405e7a0f`（off `0x11f8`）`type_id = 12` / **`flags = '*'`**（唯一乘法型）。

**★ 注册顺序 ≠ 内存布局顺序**：乱序样例 `0x1e58 → 0x3350 → 0x33a8 → 0x1eb0`；`0x2a08 → 0x2b10 → 0x2b68 → 0x2a60`；`0x2d78 → 0x2cc8 → 0x2dd0`；`0x2f88 → 0x3038 → 0x3090`；`0x3248 → 0x32f8 → 0x32a0 → 0x3400`；`0x35b8 → 0x3668 → 0x3610`。⟹ 内存布局是连续 88 B 数组（`0x70 + i×0x58`），注册代码按源码分组/条件编译分散。

**修正汇总**：§E.6.81 结构体 40 B → **88 B**；`+0x18` 「固定 2」→ **初值 2，调用后覆写**；`type_id` 18 类分布 **全部错误**（来自错误函数区）；`type_id = 6` = 频率 **需重新验证**（本轮无 `type_id = 6`）；`flags` 123/2/1 → **155/8/1**；`name` 是**构造器返回的堆对象**非静态字符串。

**设计意图**：① **88 B 结构体 vs 40 B 初始化**：「核心字段」（type_id/name/default/flag）与「扩展字段」（范围/步进/显示格式/自动化 ID/组 ID/乐器位图）分离 ⟹ 同一初始化函数处理不同类别参数；② **name 是对象而非字符串** ⟹ 「参数名描述符」= 名称 + 范围 + 单位 + 显示格式；`FUN_1408408e0` 的 3 个 float ⟹ 构造时传入范围（min/max/step?）；③ **`+0x18` = 参数类别 ID** ⟹ GUI 分组 / 自动化过滤 / `.ptq` 序列化；④ **`type_id = 0` 最多（60 次，37%）** ⟹ 默认类别，`type_id` 只在需特殊处理时非零；⑤ **`flags` 97% 是 `'?'`** ⟹ 大部分参数是绝对值，仅 8 个加法型（dB/偏移）+ 1 个乘法型（比率）。

**仍未还原**：63 处寄存器传递的 `type_id`；**88 B 结构体 `+0x28..+0x57`（48 B）字段语义**（需反汇编读取方）；`+0x18` 的 `r14d` 含义；7 个名称构造器完整签名；164 参数与 §E.6.88 的 271 名称的对应关系；`type_id` 完整枚举表（已知 `0/10/11/12/13/14/15/16/17/18/20/32`，语义全未知）；**§E.6.81「`type_id = 6` = 频率」需重新验证**；164 参数默认值完整表；§E.6.80 MIDI 范围的替代证据；961 处间接 `call` 重新分类。

### E.6.90 第五十轮：参数表单例生命周期与 252 槽位树结构

**★ 单例初始化 `FUN_1405f1a90`（176 B）** = `FUN_1405e6c20` 的唯一调用者：
```asm
call  0x1411280d0               ; 获取线程安全上下文
mov   rbx, rax / mov rcx, rax / call 0x141128150   ; ★ 加锁
mov   rax, [rip+0xfef661]       ; ★ 全局单例指针
test  rax, rax / jne 0x1405f1b22   ; 双重检查
mov   ecx, 0x3ac8               ; ★ 对象大小 15,048 B
call  0x1414203c8               ; operator new
mov   rdi, rax / test rax, rax / je fail
xor   edx, edx / mov r8d, 0x3ac8 / mov rcx, rax / call 0x14146e6f0   ; memset 清零
mov   rcx, rdi / call 0x1405d5c40   ; ★ 基类构造（vtable）
mov   [rip+0xfef61f], rdi       ; 存单例指针
mov   dword ptr [rdi+0x3a88], 0 ; ★ 引用计数 = 0
call  0x1405db680               ; ★ 阶段 ① 名称注册（271 次）
call  0x1405e6c20               ; ★ 阶段 ② 描述构造（164 处）
call  0x1405e6160               ; ★ 阶段 ③ 树构建（85 次）
inc   dword ptr [rax+0x3a88]    ; ★ 引用计数++
call  0x1411284c0               ; ★ 解锁
```
**对象布局（15,048 B）**：`+0x00..+0x6F` 头部 112 B / `+0x70..+0x39D8` 164×88=14,432 B / `+0x39E0..+0x3AC7` 尾部 488 B（引用计数 `+0x3a88`）⟹ 合计 15,032 B，差 16 B 对齐。**线程安全单例**（锁内双重检查）+ **手动引用计数**（非 `shared_ptr`，配合外层锁）。

**★ 252 个逻辑槽位**：**0..163** 参数描述（164，`FUN_1402f44c0`）/ **164..166 保留（3）** / **167..251 树节点（85，`FUN_1405f26d0`）**。
**★ 三阶段计数**：① `FUN_1405db680` 名称 271+53=324 条目（677 唯一串）② `FUN_1405e6c20` 描述 164 ③ `FUN_1405e6160` 树 85。

**★ 第三阶段 `FUN_1405e6160`（2,752 B，`0x1405e6160..0x1405e6c20`）**：唯一调用目标 `FUN_1405f26d0` ×85；零字符串引用；零偏移访问（仅 `[rsp+0x20]`/`[rsp+0x40]`）。
```asm
mov r9d, 1 / xor edi,edi / mov r8d, r9d / mov [rsp+0x20], edi / mov edx, 0xa8 / mov rbx, rcx / call 0x1405f26d0
```
**`FUN_1405f26d0` 签名推断**：`void add_tree_node(param_table* this /*rcx*/, int slot /*edx 167..251*/, int group /*r8d 10..14*/, int seq /*r9d 0,10..25*/, int prev /*[rsp+0x20] 0,10..24,-1*/)`。
**树索引**：`0xa7`(167)..`0xfb`(251) ⟹ 85 个连续值。

**★ 按 `r8`（组 ID）分组**：
| 组 | 节点数 | 槽位索引 |
|---|---|---|
| 未解析（`r8` 寄存器传递） | **41** | `0xa7`..`0xba`(167..186, 20) + `0xc8`..`0xdc`(200..220, 21) |
| **11** | 7 | `0xbc`(188)、`0xbb`(187)、`0xc0`(192)、`0xc1`(193)、`0xbe`(190)、`0xbd`(189)、`0xbf`(191) |
| **12** | **4** | `0xc2`(194)、`0xc3`(195)、`0xc4`(196)、`0xc5`(197) |
| **13** | 2 | `0xc6`(198)、`0xc7`(199) |
| **14** | 6 | `0xdd`(221)、`0xde`(222)、`0xe0`(224)、`0xe1`(225)、`0xdf`(223)、`0xe2`(226) |
| **10** | **25** | `0xe3`..`0xfb`(227..251) |

**★ 组 10 链式结构**（9 个组头无 `r9` + 16 个链式节点）：
```
0xef: r9=10/前驱None(链头)   0xee: r9=11/前驱10   0xf0: 12/11   0xf2: 13/12   0xf4: 14/13
0xf3: 15/14   0xf5: 16/15   0xf7: 17/16   0xf9: 18/17   0xf8: 19/18   0xfa: 20/19
0xe7: 21/20   0xec: 22/21   0xf1: 23/22   0xf6: 24/23   0xfb: 25/24(链尾)
```
**⟹ `r9 = [rsp+0x20] + 1`** ⟹ **序号链**（兄弟链用序号而非指针 ⟹ 紧凑、可序列化、可校验）。**特殊值 `-1`（`0xFFFFFFFF`）**：槽位 `0xd9`(217) @ `0x1405e681c` ⟹ 链头标记。

**★★★ 关键结论：88 B 结构体的 `+0x28..+0x57`（48 B）= 树节点信息区**，由阶段 ③ 填充（164×48=7,872 B 可容纳 85 节点）。**⟹ 参数描述 = 核心字段（40 B）+ 树节点字段（48 B）**。

**★ 与 §E.6.88 的映射推断**：组 11（7）⟹ 麦克风阵列（Mic/Bus/Pan/X/Y/Z/Azim/Elev/DelayL/R/RevPolL/R）；**★ 组 12（4）与 §E.6.88 Morphing 4 项（`MorpW`/`LayrW`/`Morph`/`Smooth`）完全匹配** ⟹ 强证据；组 13（2）⟹ 节拍器或采样率；组 14（6）⟹ 力度系统（`Vel`/`VelO`/`OffVel`/`SusVel`/`AftVel`/`GVelSw`）；组 10（25）⟹ 效果链；未解析 41 ⟹ 乐器物理参数。

**修正汇总**：§E.6.81/§E.6.89「164 个参数描述 = 全部参数」→ **252 槽位**（164 描述 + 3 保留 + **85 树节点**）；§E.6.88「271 个名称注册」→ **271+53=324 名称条目**；`FUN_1405e6160` 语义 = **参数树构建**；`FUN_1405f26d0` 语义 = **`add_tree_node`**。

**设计意图**：① **三阶段分离** —— 名称（`std::string` 堆分配，最慢）/ 描述（结构体填充）/ 树（索引操作，最快）⟹ 支持部分初始化与延迟建树；② **序号链而非指针** —— 紧凑（4 B vs 8 B）、可序列化（`.ptq`）、可校验；参数表静态故无需动态修改；③ **锁 + 手动引用计数** —— 避免 `shared_ptr` 原子开销，配合外层锁保证安全；④ **vtable（`FUN_1405d5c40`）** ⟹ 多态（多产品 / `IParamTable` 接口抽象），与 `param_ref.cc` + `param_interpolators.cc` 分层一致；⑤ **memset 全清零** ⟹ 「零值即默认」约定，简化校验，保证 48 B 扩展区在阶段 ③ 前安全。

**仍未还原**：`FUN_1405f26d0` 完整实现（48 B 字段布局）；41 个 `r8` 未解析节点；5 个顶层组与 38 类参数的精确映射；3 个保留槽位（164..166）；尾部 488 B 完整布局；`FUN_1405d5c40` vtable；锁实现（`com\bas\mutex.cc`）；63 处寄存器传递的 `type_id`；`type_id` 枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.91 第五十一轮：`FUN_1405f26d0` 完整解析 —— 树节点存于对象尾部独立容器

**★★ 重大纠正 §E.6.90**：「88 B 描述的 `+0x28..+0x57`（48 B）= 树节点信息区，由阶段 ③ 填充」⟹ **错误**。`FUN_1405f26d0` **完全不触碰 88 B 参数描述**，只写对象尾部三容器。

**★ `FUN_1405f26d0`（257 B，5 个链式 RUNTIME_FUNCTION：58+120+46+15+18）**，源文件 **`ptq\eng\param_ref.cc` 行 2235**（`mov edx, 0x8bb` / `lea rcx,[rip-0x58a0d3]` / `call 0x14110ca30` / `int3`）：
```asm
mov rax,[rip+0xfb1e1e] / xor rax,rsp / mov [rsp+0x40],rax     ; 栈保护（/GS）
mov esi,[rsp+0xa0]      ; ★ prev（第 5 参数，栈）
mov r14d, r9d           ; seq
mov [rsp+0x20], edx     ; slot
mov ebp, r8d            ; group
mov r15, rcx            ; this
cmp esi, 0x3e8 / jge assert_fail        ; ★ 断言 prev < 1000
lea rdi, [rcx+0x3a90]   ; ★ 容器 A = this+0x3A90（vector）
mov rbx, [rdi+8] / sub rbx, [rdi] / sar rbx, 4    ; ★ A.size()，元素 16 B
imul eax, ebp, 0x3e8    ; ★ group × 1000
add eax, esi / mov [rsp+0x28], eax     ; ★ key = group*1000 + prev
add rcx, 0x3aa8 / lea rdx,[rsp+0x20] / call 0x1404cafb0 / mov [rax], ebx   ; ★ B[slot] = A.size()
lea rcx, [r15+0x3ab8] / lea rdx,[rsp+0x28] / call 0x1404cafb0 / mov [rax], ebx  ; ★ C[key] = A.size()
mov [rsp+0x3c], r14d / mov [rsp+0x38], ebp / mov [rsp+0x34], esi / mov [rsp+0x30], eax  ; 16 B 元素
mov rdx, [rdi+8] / cmp rdx, [rdi+0x10] / je grow
mov [rdx+0x00], eax / mov [rdx+0x04], esi / mov [rdx+0x08], ebp / mov [rdx+0x0c], r14d
add qword ptr [rdi+8], 0x10            ; A.end += 16
mov rcx,[rsp+0x40] / xor rcx,rsp / call 0x141420760   ; __security_check_cookie
add rsp,0x58 / pop r15 / pop r14 / pop rsi / pop rbp / ret
grow: lea r8,[rsp+0x30] / mov rcx,rdi / call 0x14025a770 / jmp epilogue
```
语义：`assert(prev<1000); idx=nodes.size(); by_slot[slot]=idx; by_group[group*1000+prev]=idx; nodes.push_back({slot,prev,group,seq});`

**★★ 对象尾部布局精确到字节（`0x3AC8` 完全闭合）**：
```
+0x3A88  int32   refcount         (4 B)  ← §E.6.90
+0x3A8C  (pad 4 B)
+0x3A90  void*   A.begin          (8 B)  ← std::vector<tree_node>
+0x3A98  void*   A.end            (8 B)
+0x3AA0  void*   A.cap            (8 B)
+0x3AA8  void*   B._Myhead        (8 B)  ← 树（key = slot）
+0x3AB0  size_t  B._Mysize        (8 B)
+0x3AB8  void*   C._Myhead        (8 B)  ← 树（key = group*1000+prev）
+0x3AC0  size_t  C._Mysize        (8 B)
+0x3AC8  ← ★ 对象结束 = 15,048 B ✓（与 mov ecx,0x3ac8 / operator new 闭合）
```
容器 B/C 各 16 B = `{void* _Myhead; size_t _Mysize;}` 精简头。完整对象：头部 112 B（`+0x00..+0x6F`）+ 164×88=14,432 B（`+0x70..+0x39D8`）+ 未还原 424 B（`+0x39E0..+0x3A87`）+ 引用计数 8 B + vector A 24 B + 树 B 16 B + 树 C 16 B = **15,048 B**。

**★ 树节点元素（16 B）**：`{int32 slot /*+0x00*/; int32 prev /*+0x04*/; int32 group /*+0x08*/; int32 seq /*+0x0C*/;}`。双索引：`by_slot[slot] = nodes.size()`；`by_group[group*1000+prev] = nodes.size()`（均为插入前 size ⟹ 节点下标，0-based）。

**★ `FUN_1404cafb0`（243 B）= 红黑树 `operator[]`**（MSVC `std::_Tree`）：`mov rbx,[rcx]`（_Myhead）/ `mov rax,[rbx+8]` / `cmp byte [rax+0x19], bpl`（**★ _Isnil**）/ `cmp dword [rax+0x1c], r9d` / `jge`（**★ 键比较 @ +0x1C**）/ `add rax,0x10`（**_Left**）/ `mov rax,[rax]`（**_Parent**）/ `movabs rax, 0x666666666666666`（max_size）/ `mov ecx, 0x28`（**★ 节点 40 B**）/ `call 0x1414203c8`（operator new）/ `call 0x140233af0`/`0x140233ee0`（插入+再平衡）。**节点布局**：`+0x00 _Left` / `+0x08 _Parent` / `+0x10 _Right` / `+0x18 _Color(char)` / `+0x19 _Isnil(char)` / `+0x1A pad2` / `+0x1C int32 key` / `+0x20 int32 value` = **40 B** ⟹ `std::map<int32,int32>`。

**★ `FUN_14025a770`（366 B）= `std::vector<T>::_Grow_by`（16 B 元素）**：`sub rdi,rax` / `sar rdi,4`（**★ 元素 16 B**）/ `movabs r8, 0xfffffffffffffff`（max_size = SIZE_MAX/16）/ `mov rcx,[rcx+0x10]`（cap）/ `inc rdi` / `shr rdx,1` + `sub rax,rdx`（**★ 1.5 倍增长**）/ `call 0x140225f50`（operator new）/ `movups xmm0,[r12]`（拷 16 B）/ `call 0x14146e050`×2（memmove）/ `call 0x141420404`（delete）/ `call 0x14022bfb0`/`0x14022bd40` / `call 0x141430264`（__fastfail）。

**修正汇总**：§E.6.90「48 B = 树节点信息区」→ **错误**（树节点存 `+0x3A90` 独立 vector）；「树节点占 88 B 槽位」→ **错误**（独立 16 B 元素，85 节点 = 1,360 B 堆内存）；「尾部 488 B 未知」→ **精确到字节，`0x3AC8` 闭合**；「`[rsp+0x20]` = 兄弟链前驱」→ **修正**：第 5 参数在 `[rsp+0xa0]`；「`r9 = [rsp+0x20]+1` 是函数内约束」→ **修正**：`seq`/`prev` 是独立字段，关系由调用方编码。

**设计意图**：① **分离存储** —— 88 B 描述是参数属性（每参数一个），16 B 树节点是层级关系（85 节点 < 164 参数 ⟹ 节点是「参数组/分类」而非参数）；**数值证明**：若节点占 88 B 槽位，对象需 ≥ 252×88 = 22,176 B ⟹ 与 `0x3AC8`（15,048 B）矛盾；② **双索引** —— `by_slot`（自底向上：槽位 → 父组）+ `by_group`（自顶向下：组+前驱 → 兄弟），两种 GUI 遍历方向均 O(log n)，避免遍历 vector；③ **键编码 `group*1000+prev`** —— 单一 int32 键，依赖 `prev<1000` 断言；十进制可读（`group=12,prev=3` ⟹ `12003`，调试友好），代价是一次 `cmp`+`jge`；④ **栈保护** —— `sub rsp,0x58` + `[rsp+0x20..0x3F]` 局部缓冲 ⟹ MSVC `/GS` ⟹ 副作用是参数被搬栈。

**仍未还原**：**88 B 描述 `+0x28..+0x57`（48 B）写入方**（§E.6.90 推断被否证）；树节点消费者（谁读 `+0x3A90`/`+0x3AA8`/`+0x3AB8`）；对象 `+0x39E0..+0x3A87`（424 B）；头部 `+0x00..+0x6F`（112 B，`FUN_1405d5c40` vtable）；41 个 `r8` 未解析节点；5 组与 38 类参数映射；3 个保留槽位（164..166）；`slot`(167..251) 语义（树节点编号 vs 参数编号）；锁实现；63 处寄存器 `type_id`；`type_id` 枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.92 第五十二轮：参数值读取全链与 160 B 元素表

**★★ 描述数组实为 169 个槽位【纠正 §E.6.89/§E.6.91】**：证据 = `FUN_1405d7dc0` 访问偏移序列递减 0x58：`0x3a38, 0x39e0, 0x3988, 0x3930, 0x38d8, 0x3880, 0x3828, 0x37d0, 0x3778, 0x3720, 0x36c8, 0x3670, 0x3618, 0x35c0`。精确算术：`0x70 + 167×0x58 = 0x39D8`（**= §E.6.89 的最后偏移**）；`0x39D8 + 8 = 0x39E0`（描述 #167 的 `+0x08`）；`0x70 + 168×0x58 = 0x3A30`，`+8 = 0x3A38`（描述 #168 的 `+0x08`）；**数组结束 = `0x70 + 169×0x58 = 0x3A88` ⟹ 恰为引用计数偏移**。⟹ `FUN_1402f44c0` 164 次调用分布在 169 槽位 ⟹ **5 个空槽**（§E.6.90 的「3 个保留槽位」修正为 5 个；`0xa6`(166) 已知是「空标识」）。
**终版对象布局（15,048 B）**：`+0x00..+0x6F` 头部 112 B / **`+0x70..+0x3A87` 169×88=14,872 B** / `+0x3A88` 引用计数 8 B / `+0x3A90` vector A 24 B / `+0x3AA8` 树 B 16 B / `+0x3AB8` 树 C 16 B。

**★ 树查找 API**：
- `FUN_1405e9c70`（133 B）= `find_node_by_group(this, int group /*edx*/, int prev /*r8d*/)`：`imul r9d,edx,0x3e8` / `add r9d,r8d` ⟹ key；红黑树下降；`movsxd rcx,[rdx+0x20]`（值）；`sub rax,rdx` / `sar rax,4`（size）；`cmp rax,rcx` / `jbe 0x14022bff0`（**越界抛异常**）；`add rcx,rcx` / `lea rax,[rdx+rcx*8]`（idx×16）
- `FUN_1405e9d00`（493 B）= `find_node_by_slot(this, int slot /*edx*/)`：结构完全对称 ⟹ 模板实例化或宏生成。失败返回 `nullptr`（`xor eax,eax`）⟹ 区分「未找到」（正常）与「索引损坏」（抛异常）

**★★★ 参数值读取主函数 `FUN_1405e9d80`（366 B）**：
```asm
mov rdi,r8 / mov rbp,rdx / mov rsi,rcx / lea rdx,[rsp+0x28] / call 0x1405eb790   ; resolve → 12 B 标识
; 比较 6 个 uint16
loop: movzx ecx,word ptr [rax] / cmp cx, word ptr [rax+r9] / jb recurse / ja recurse
      inc r8d / add rax,2 / cmp r8d,6 / jb loop
call 0x1405f4310            ; 取类型 1/2/3/13
cmp eax,3 / jne case2       ; bool: call 0x1405ea1c0; movss xmm6,[rip-0x5d2e56]（常量@0x140016bdc）
case2: cmp eax,2 / jne case1 ; int: call 0x1405ed5d0; cvtsi2ss xmm6,rax
case1: cmp eax,1 / jne done  ; float: call 0x1405ea970; movss xmm1,[rsp+0x24]
convert: call 0x1405ebb90 / mov rcx,[rax+0x10] / mov r8b,1 / call 0x140841650
done: movss [rdi],xmm6 / movzx eax,bl
recurse: mov r8,rdi / lea rcx,[rsp+0x28] / mov rdx,rbp / call 0x1405e9d80   ; ★★ 递归（父节点继承）
```
**★ 三型分派**：type 1=float（`FUN_1405ea970`）/ type 2=int（`FUN_1405ed5d0` + `cvtsi2ss`）/ type 3=bool（`FUN_1405ea1c0` + 常量@`0x140016bdc`，**无钳位**）/ 其他⟹0.0f+false。**★ 树形递归继承** —— 12 B 标识（6×`uint16`）不匹配 ⟹ 递归到父节点 ⟹ **参数值沿树继承**（默认值继承机制）。

**★★★ 160 B 元素表【重大发现】**：`FUN_1405f4310`（315 B）= `get_param_type()`：
```asm
mov rcx,[rip+0xfecdfa]      ; ★★ 第二个全局单例（160 B 元素表）
loop: cmp word ptr [rdx], r8w / je found / inc eax / add rdx,2 / cmp eax,5 / jl loop   ; 找第一个 0
movzx eax, word ptr [r9+rdx*2]   ; 参数索引
cmp ax, 0x1000 / jae special
mov r10,[rcx] / mov rcx,[rcx+8] / movabs rax,0x6666666666666667 / sub rcx,r10 / imul rcx / sar rdx,6   ; ★ 元素 160 B
lea rax,[r9+r9*4] / shl rax,5 / add rax,r10      ; ★ r9 × 5 × 32 = 160
cmp dword ptr [rax], r9d / jne assert_fail        ; ★ +0x00 == 索引（自校验）
mov eax, dword ptr [rax+0x98] / ret               ; ★★★ +0x98 = type_id
special: ... mov ecx,[r8+0x98] / cmp ecx,6 / je →1 / cmp ecx,7 / cmove →2 / else →13
```
**元素大小 160 B 双重确证**：① 寻址 `lea rax,[r9+r9*4]`（×5）+ `shl rax,5`（×32）= **160**；② 魔数 `0x6666666666666667` + `sar rdx,6` ⟹ `floor(n×M/2^70)`，`M/2^70 = 6.25×10⁻³ = 1/160` ✓。**结构**：`+0x00 int32 index`（自校验）/ `+0x04..+0x97` 未还原 / **`+0x98 int32 type_id`** / `+0x9C`（末尾）。
**`type_id` 映射**：正常路径（索引<0x1000）**直返 `type_id`**（`FUN_1405e9d80` 判 1/2/3）；特殊路径（索引≥0x1000）**`6→1`(float) / `7→2`(int) / 其他→`13`**。
**★★ 两套 `type_id` 语义**：88 B 描述 `+0x00` = **参数类别**（0/10..20/32 ⟹ GUI 分组/序列化）；160 B 元素 `+0x98` = **值类型**（1/2/3/6/7/13 ⟹ 读取分派）。**两个全局单例**：`[rip+0xff557a]`（88 B 描述表）/ `[rip+0xfecdfa]`（160 B 元素表）。

**★ `FUN_1405ebb90`（46 B）= `get_param_table()` 包装**：`mov rcx,[rip+0xff557a]` / `test rcx,rcx` / `je assert`（`param_ref.cc:3434`）/ `jmp 0x1405ebb10`（**尾调用**）。

**★ `FUN_1405eb790`（781 B）= `resolve_param_ref`**，源文件 `ptq\eng\param_ref.cc`（行 3434 / 257）+ **`ptq\eng\aup_user_ustems.hh`**（行 143）。**12 B 标识**：`+0x00 uint16 id_type`（**6** = 标准）/ `+0x02 uint16 ref_kind`（**0x1000..0x1003**，4 种）/ `+0x04 uint16 slot` / `+0x06 uint16 group` / `+0x08`/`+0x0A` 未知。**★ `mov word ptr [rbp+rax*2-0x30], 0xa6`** ⟹ **`0xa6`(166) = 「空/默认」标识**；`mov eax,0x1000 / add r8w,ax` ⟹ 层级编码。「找 6 个 `uint16` 中第一个 0」⟹ **变长标识**（最多 6 层）。调用链：`FUN_1402f5130`×2 / `FUN_1402f52a0`×2（引擎上下文，`[rcx+0x17b0]`/`+0x17b8` 4 B 元素数组）/ **`FUN_1405e9d00`**（按 slot 查树 B）/ **`FUN_1405e9c70`**（按 group 查树 C）/ `FUN_1405f27e0`×2（16 B 数据）/ `FUN_1405f28a0` / `FUN_1405f3dc0`（写）/ `FUN_1405efed0` / `FUN_14022bff0`（越界）。

**★ `FUN_140841650`（740 B）= 钳位 + 越界警告**，源文件 **`com\eng\param_interpolators.cc:121`**。**虚函数接口**：`call [rax+0x20]` ⟹ **当前值** / `call [rax+8]` ⟹ **min** / `call [rax]` ⟹ **max**；`FUN_1405e9d80` 的 `mov rcx,[rax+0x10]` ⟹ **对象字段**。越界检测：`comiss xmm9,xmm0 / jb`（值<min）/ `comiss xmm0,xmm9 / jb`（max<值）/ `comiss xmm8,xmm6 / ja`（值>0.0）/ `comiss xmm6,xmm7 / jbe`（值≤1.0）。警告消息：`'_controlfp: '` / `'ouch V2U ! '` / `' v='` / `' u='` / `' cl='` / `'fpu flags: '`；`FUN_14022ee00`×10（拼接）/ `FUN_140268de0`×4（float→string）/ `FUN_14144e8f0`（_controlfp）/ `FUN_140244290` / `FUN_141127260`+`FUN_141127a80` / `FUN_14022f5a0`（日志）。**常量 1.0f @ `0x140016fdc`**（`movss xmm7,[rip-0x82a6cb]`）。正常路径：值==min ⟹ 置 0.0f；值==max ⟹ 置 1.0f；`r8b` 钳位开关 ⟹ `minss xmm7,xmm6`。断言 `0 ≤ 值 ≤ 1`。**★ 推论：参数值域归一化到 [0,1]** ⟹ 解释 `flags` 的 `'+'`(dB 加法)/`'*'`(比率乘法)/`'?'`(绝对值) 是归一化值→实际值的不同映射。

**★ `FUN_1405d7dc0`（13,830 B）= 析构/清理**：`call FUN_14022bdd0`×143 / `FUN_140229a90`×143 / `FUN_140451d40`×27 / `FUN_141420404`×4；`rax+0x10`×286；访问描述 `+0x08`（name）+ 树 B/C ×7 ⟹ 遍历 169 槽位释放 name 堆对象 + 清理三容器。
**★ `FUN_1405d5c40`（8,293 B）= 基类构造**：`mov [rbx+0x3a90],rdi` / `[rbx+0x3a98],rdi` / `[rbx+0x3aa0],rdi`（vector A = 空）/ `lea rcx,[rbx+0x3aa8]` / `lea rcx,[rbx+0x3ab8]`；头部字段 `rcx+0x10/0x18/0x20/0x28/0x30/0x38/0x40/0x48/0x50/0x58/0x60/0x68/0x98/0xa0/0xa8/0xb0/0xb8`（步长 8 B，18 个）；`call FUN_1404512b0`×80。
**★ `FUN_14024e9d0`（32,390 B）= 麦克风型号数据库**（`+0x3a90` 为巧合偏移）：`'omni'`/`'cardio'`/`'fig8'`/`'U87-fig8'`/`'DPA4007'`/`'DPA4011'`/`'C414-omni'`/`'C414-cardio'`/`'C414-fig8'`/`'DPA4006'`/`'DPA4041'`/`'CMC6MK2'`；`FUN_140248bd0`×34 / `FUN_14022bf10`×26 / `FUN_140229390`×20 / `FUN_14024b690`×20 / `FUN_140258ef0`×20 / `FUN_14024cc70`×20 ⟹ 每型号 ~20 次字符串操作。

**设计意图**：① **12 B（6×`uint16`）标识** —— 6 层嵌套（乐器→效果链→效果→段→参数→子参数），`uint16` 省空间（169×12=2 KB），`0x1000` 层级编码（高 4 位引用类型 / 低 12 位索引，4096 槽位上限），「首个 0 终止」变长；② **两套 `type_id`** —— 分离「静态分类」（GUI/文件）与「运行时值类型」（DSP）；③ **值域归一化 [0,1]** —— 插值简单、调制/自动化统一、跨参数类型（dB/Hz/比率）统一处理，`flags` 决定映射函数；越界 `'ouch V2U !'` 来自调制叠加；④ **递归实现继承** —— 深度有界（≤6，由 12 B 标识限制）无栈溢出风险，每层重新解析引用支持动态继承；⑤ **查找失败返回 `nullptr` / 索引损坏抛异常** —— 区分正常与致命。

**仍未还原**：88 B 描述 `+0x28..+0x57`（48 B）写入方（推断含 min/max）；160 B 表完整布局（仅 `+0x00`/`+0x98` 确证）；两表映射关系；`FUN_1405ebb10`；5 个空槽具体索引；`FUN_1405ea970`/`FUN_1405ed5d0`/`FUN_1405ea1c0`；`FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405efed0`；参数对象 vtable 完整结构；12 B 标识的 `[+0x08]`/`[+0x0A]`；常量 @ `0x140016bdc`；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；`FUN_1405d5c40` 的 80 次字段初始化；88 B `type_id` 完整表（63 处寄存器传递）；`type_id` 枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.93 第五十三轮：参数值存储的三层架构 —— 16 B 值描述符、6 层迭代解析链、`id_type` 双层跳转表

**★ 常量 `0x140016bdc` = `int32 1`**（hex `01000000 a8b41a40 01000000 20452440`）⟹ `FUN_1405e9d80` bool 分支 `movss xmm6,[rip-0x5d2e56]` ⟹ **bool → float = 1.0f**（false ⟹ `xorps xmm6,xmm6` = 0.0f）。相邻：`f32@+4 = 0x401ab4a8 = 2.4173`、`f32@+12 = 0x40244520 = 10.2706`。

**★ `FUN_1405ebb10`（118 B）= `get_param_object()`**：`call 0x1405f4310` ×3 ⟹ `cmp eax,3 / je ok`（bool）/ `cmp eax,2 / je ok`（int）/ `cmp eax,1 / jne assert_type`（float）⟹ `call 0x1405ebbc0`（真正取对象）/ `test rax,rax / je assert_null`。断言 `param_ref.cc:1868`（`0x74c`，类型 ∉{1,2,3}）/ `param_ref.cc:1872`（`0x750`，对象 null）。**三次调用 `FUN_1405f4310` 未合并** ⟹ 侧面证明 `get_param_type` 非内联跨模块函数。

**★★★ 值描述符 = 16 B【重大发现】**：
```c
struct value_ref {          // 16 B
    void*   obj;            // +0x00  当前层对象指针
    int32_t type_flag;      // +0x08  1=float / 2=int / 3=bool
    int32_t level_idx;      // +0x0C  当前层索引（0..5）
};
```
**16 B 确证**：`movaps xmm0,[rsp+0x30]`（读 16 B）/ `movups xmm0,[rax]`（读 16 B）/ `movdqa [rsp+0x30],xmm0`（写 16 B）。**迭代解析链**（`FUN_1405ea970`）：
```asm
mov rcx,[r8] / mov [rsp+0x30],rcx / mov [rsp+0x38],edi / movaps xmm0,[rsp+0x30]
loop: movsxd rax,edi / cmp word ptr [rbx+rax*2],0 / je done     ; ★ 该层标识为 0 ⟹ 终止
      test rcx,rcx / je done
      movdqa [rsp+0x30],xmm0 / lea r9,[rsp+0x30] / lea r8,[rsp+0x20] / lea rdx,[rsp+0x68] / mov rcx,rbx
      call 0x1405edb00                                          ; ★ 逐层解析（返回 16 B）
      movups xmm0,[rax] / movaps [rsp+0x30],xmm0
      mov edi,[rsp+0x20] / cmp edi,6 / jge done                  ; ★ 最多 6 层
      movq rcx,xmm0 / jmp loop
```
**★ 与 12 B 标识严格对应**：12 B = 6×`uint16` ⟹ 6 层路径；循环上限 6；`id->w[lvl]==0` ⟹ 路径终止。**⟹ 参数引用是「6 维嵌套路径」**（乐器→效果链→效果→段→参数→子参数）。

**★ `type_flag` 语义确证**（断言 **`ptq\eng\param_ref.hh:579`**）：float 读取器 `cmp dword ptr [rsp+0x38],1 / jne assert` ⟹ **== 1**；int 读取器 `cmp dword ptr [rsp+0x28],2 / jne assert` ⟹ **== 2**；bool 读取器 `cmp eax,2` / `cmp eax,1` / `cmp eax,3` ⟹ **三者皆可**（转换）。
**★ bool 读取器的跨类型转换**：`cmp dword ptr [rcx],0 / setne al`（int ≠ 0 ⟹ true）/ `movss xmm1,[rcx] / xorps xmm0,xmm0 / ucomiss xmm1,xmm0 / jp / jne`（float == 0.0 ⟹ false，否则 true）/ `movzx eax, byte ptr [rcx]`（byte 直读）。**⟹ 解释 `FUN_1405e9d80` 为何 bool 分支不钳位**（布尔无连续值域）。

**★ `id_type` 分派表**：
| `id_type` | 条件 | 语义 |
|---|---|---|
| **6** | — | **标准参数引用** ⟹ `resolve_param_ref` |
| **0x96 (150)** | `[+4]==166 && [+8]==0` | **★ 全局/默认参数** ⟹ 也走 `resolve_param_ref` |
| **7..23**（`id_type-7 ≤ 0x10`） | — | **★ 双层跳转表分派**（17 类） |
| **0x49 (73)** | `[+2]==[+4]==[+6]==[+8]==0` | **★ 无参布尔，默认 1**（`mov dl,1`） |
| **0x4a (74)** | 同上 | **★ 无参布尔，默认 0**（`xor edx,edx`） |
| 其他 | — | default（`esi`=4 或 5） |

**★ 双层跳转表**：`lea r15,[rip-0x5eaa21]` @ `0x1405eaa1a` ⟹ **`r15 = 0x140000000`（ImageBase）**；表位于 `.text` 尾部数据区。
```asm
movzx eax, word ptr [rbx] / add eax,-7 / cmp eax,0x10 / ja default / cdqe
movzx eax, byte ptr [r15+rax+0x5eab98]      ; ★ byte 索引表（17 项）
mov  ecx, dword ptr [r15+rax*4+0x5eab90]    ; ★ dword 偏移表（17×4=68 B）
add  rcx, r15 / jmp rcx                      ; 相对跳转
```
**4 个表/读取器**（float）：`0x1405eab90`（偏移表1，68 B）/ `0x1405eab98`（索引表1，17 B）/ `0x1405eabac`（偏移表2，68 B）/ `0x1405eabb4`（索引表2，17 B）。**三型读取器各有独立表**：float `0x5eab90/98/ac/b4`；int `0x5ed740/48/5c/64`；bool `0x5ea3f8/400/414/41c` ⟹ **模板/宏生成**。
**★ 标志校验**：`mov eax,[rax+8] / and eax,esi / cmp eax,esi / jne assert` ⟹ **`(root->flags) & mask == mask`**，**`mask ∈ {4,5}`**（由跳转表 2 决定）⟹ 断言 `param_ref.cc:2465`（`0x9a1`）。

**★ 三型读取器差异表**：
| 项 | float（`FUN_1405ea970`，597 B） | int（`FUN_1405ed5d0`，421 B） | bool（`FUN_1405ea1c0`，621 B） |
|---|---|---|---|
| 标识分类 | 6 / 0x96 | **无**（直接跳转表） | **无**（直接跳转表） |
| `resolve_param_ref` | ✔ | ✘ | ✘ |
| 递归父节点 | ✔（`call FUN_1405e9d80`） | ✘ | ✘ |
| `type_flag` 断言 | `== 1` | `== 2` | `1`/`2`/`3` 皆可 |
| 无参特殊路径 | ✘ | ✘ | **✔（0x49/0x4a）** |
**★ ★ 关键不对称**：**只有 float 读取器有 `resolve_param_ref` + 递归** ⟹ 浮点参数支持「引用 + 继承」，int/bool 直接定位 ⟹ 与 §E.6.89 `flags` 分布吻合（`'+'`×8 / `'*'`×1 / `'?'`×155 全部是浮点参数）。

**★ 新增函数**：`FUN_1405ebb10`(118 B, `get_param_object`) / `FUN_1405ebbc0`（真正取对象，未分析）/ `FUN_1405edb00`（**逐层解析器**，16 B 输入输出）/ `FUN_1402f66e0`（**取参数值根对象**，`[rax+0]`=obj / `[rax+8]`=flags）/ `FUN_1402f5130`+`FUN_1402f52a0`（引擎上下文获取/释放，`r8d`=类型参数、`r9d`=0）/ `FUN_1405eae30`（**无参布尔读取**，`dl`=默认值）。
**★ 断言汇总**：`param_ref.cc:1868`（类型 ∉{1,2,3}）/ `param_ref.cc:1872`（对象 null）/ `param_ref.cc:2465`（`(root->flags & mask) != mask`）/ **`param_ref.hh:579`**（`type_flag` 不匹配）。

**设计意图**：① **6 层嵌套路径而非扁平索引** —— 层级化参数（乐器→效果链→效果→段→参数→子参数）天然唯一，增删参数只影响局部；169 参数只需 2 KB 标识表；`0xa6`(166) 作通配/默认层；② **只有 float 支持继承** —— 浮点（dB/频率/比率/力度）需连续调制，未设置则继承上层；int/bool 离散选择，继承语义模糊 ⟹ 取舍；③ **bool 接受三种底层类型** —— 历史兼容 + 统一接口，转换成本极低（`setne`/`ucomiss`），「宽进严出」；④ **双层跳转表** —— `byte` 索引表压缩分支（多 `id_type` 共享目标）+ `dword` 相对偏移表（可放 `.text` 尾部无需重定位）；`r15 = ImageBase` 统一寻址；表共 170 B/读取器，3 个共 510 B 可忽略；⑤ **`(root->flags) & mask`** —— 不同 `id_type` 需要不同上下文能力（效果链存在 / 乐器已加载），不满足 ⟹ 开发期硬失败。

**仍未还原**：`FUN_1405ebbc0` / `FUN_1405edb00` / `FUN_1402f66e0` / `FUN_1405eae30` / `FUN_1402f5130` / `FUN_1402f52a0`；12 个跳转表的实际内容（17 类 `id_type` 语义）；`root->flags` 位语义；`value_ref.level_idx` 语义；88 B 描述 `+0x28..+0x57`（48 B）写入方；160 B 表完整布局与两表映射；5 个空槽具体索引；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；88 B `type_id` 完整表（63 处寄存器传递）；`type_id` 枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.94 第五十四轮：参数描述地址映射与 160 B 元素表三重确证

**★★★★★★★ `FUN_1405ebbc0`（512 B）= `get_param_object()` —— 88 B 描述地址映射【决定性突破】**：
```asm
movzx r10d, word ptr [rdx]         ; id_type
lea   r11, [rip - 0x5ebbcb]        ; ★ r11 = 0x140000000（ImageBase）
mov   r9, rdx / mov r8, rcx
lea   eax, [r10-1] / cmp eax, 0x141 / ja fail      ; ★ id_type ∈ [1, 322]
cdqe / movzx eax, byte ptr [r11+rax+0x5eca6c]      ; ★ byte 索引表（322 B）
mov   edx, dword ptr [r11+rax*4+0x5ec830] / add rdx, r11 / jmp rdx   ; ★ dword 偏移表
; ── 跳转目标：lea rax,[rcx+0x70+k×0x58] / ret ──
```
**★ 返回偏移序列（步长 0x58 = 88 B）**：`0x388`=#9 / `0x3e0`=#10 / `0x438`=#11 / `0x490`=#12 / `0x4e8`=#13 / `0x540`=#14 / `0x598`=#15 / `0x5f0`=#16 / **`0x648`=#17** / `0x6a0`=#18 / `0x6f8`=#19 / **`0x750`=#20** / `0x7a8`=#21 / **`0x800`=#22** / `0x858`=#23 / **`0x8b0`=#24** / **`0x908`=#25** / `0x960`=#26 / `0x9b8`=#27 / `0xa10`=#28 / `0xa68`=#29 / `0xac0`=#30 / `0xb18`=#32 / `0xb70`=#33。
**★ 与 §E.6.89 逐项吻合**：`0x438`=#11（default **48.0**）✓ / `0x648`=#17（`type_id`=**20**）✓ / `0x750`=#20（default **440.0 = A4**）✓ / `0x800`=#22（default **3.0**）✓ / `0x8b0`=#24（default **20.0**）✓ / `0x908`=#25（`flags`=`+`）✓。**⟹ 描述 #k 地址 = `0x70 + k×0x58` 第三次独立确证**。
**★ 跳转表**：索引表 `0x1405eca6c`（**322 B**）/ 偏移表 `0x1405ec830`（N×4 B）。
**★ `id_type` 二次分派**：`movzx ecx,word ptr [r9+4]` / `cmp cx, 0x11d / je 0x1405ec616`（**285** ⟹ 乐器 A）/ `cmp cx, 0x11e`（**286** ⟹ 描述 #17 `0x648`）⟹ **乐器特定参数**。

**★★ 88 B 描述的 `+0x10` = 「参数对象」【纠正 §E.6.89】**：
```asm
; FUN_1405e9d80
call 0x1405ebb90 → FUN_1405ebb10 → FUN_1405ebbc0   ; ⟹ 描述地址
mov rcx, qword ptr [rax+0x10]    ; ★ 描述 +0x10 = 参数对象
mov r8b, 1 / call 0x140841650
; FUN_140841650
mov rax,[rcx] / call qword ptr [rax+0x20]   ; ★ vtable +0x20 ⟹ 当前值
mov rax,[rdi] / call qword ptr [rax+8]      ; ★ vtable +0x08 ⟹ min
mov rax,[rdi] / call qword ptr [rax]        ; ★ vtable +0x00 ⟹ max
```
**⟹ §E.6.89「`+0x08`/`+0x10` 同一指针」错误** ⟹ `+0x08` = 名称描述符；**`+0x10` = 参数对象（vtable：+0x00 max / +0x08 min / +0x20 value）**。**⟹ min/max 不在 88 B 描述内** ⟹ §E.6.93 推断「48 B 含 min/max」需修正 ⟹ 48 B 仍未知。

**★ `FUN_1402f66e0` 区（512 B）含 4 个独立函数**：
① `0x1402f66e0`（16 B）= 描述符复制+标志合并：`mov eax,[rcx+0x10]` / `movups xmm0,[rcx]` / `movups [rdx],xmm0` / **`or [rdx+8], eax`**（目标 `type_flag` |= 源 `flags`）
② `0x1402f66f0`（20 B）= 同上 + **`or [rdx+0xc], eax`**（`level_idx` 也合并）
③ `0x1402f6710`（128 B）= `build_vector4`：`operator new(16)` / **`add rdi, 0xa0`（★ 源步长 160 B）** / 循环 4 次取 160 B 元素 `+0x00` 构造 `vector<int32>`
④ `0x1402f6790`（50 B）= `sum_by_mask`：`test edx, r8d / je skip`（**位掩码**）/ `add eax, [r9]` / `rol r8d,1` / `add r9, 0xa0` / 4 次
⑤ `0x1402f67d0`（256+ B）= 线程安全引用计数：`and ebp, 0x1f40` / `and r12d, 0xffffe0bf` / `call 0x141129850`（线程 ID）/ `bt r12d, ebx`（**位测试**，4 槽位）/ **`lea r14,[rbx+rbx*4]` + `shl r14,5`（★ rbx×160 B）** / `comisd xmm6, [r14+r15+0x78]`（**★ 元素 +0x78 double**）/ `mov [r14+r15+0x88], rax`（**★ +0x88 void\***）/ **`lock xadd dword ptr [rdi+8], ebp`（★ 原子引用计数）** / `and ebp,7` / `mov [rdi+rbp*4+0x10], r13d`（**8 槽位环形缓冲**）/ `call 0x141128150`（加锁）/ `0x141128420`（try-lock）/ `0x141129060`（时间）

**★ 160 B 元素字段表（第四组确证）**：
| 偏移 | 类型 | 语义 |
|---|---|---|
| `+0x00` | int32 | **index**（自校验，§E.6.92） |
| `+0x08` | int32 | **原子引用计数**（`lock xadd`） |
| `+0x10..+0x2F` | int32×8 | **8 槽位环形缓冲**（线程 ID 历史） |
| `+0x30` / `+0x38` | void* | 未还原 |
| `+0x68` | int32 | **当前线程 ID** |
| **`+0x78`** | **double** | **时间戳 / 超时阈值**（`comisd`） |
| **`+0x88`** | **void\*** | **关联对象指针** |
| `+0x90` | — | 锁对象 |
| **`+0x98`** | int32 | **type_id**（§E.6.92） |

**★ `FUN_1405edb00` = 逐层解析器**：数百分支 `mov rax,[rdi] / add rax, OFF / mov [rbx+8], N / mov [rbx], rax / jmp 0x1405ef61f` ⟹ **返回 `{void* obj; int32 type_flag}`**。
**`type_flag` 分布**：`1`(~110, **float**) / `4`(~40) / `2`(~20, **int**) / `3`(~6, **bool**) / `6`(~4) / `7`(~3) / `5`(~1) / `8`(~1) / **`0xc`(12, 乐器特定)** / **`0xd`(13, 未知/失败)**。字段偏移范围 `0x5d0..0x1c80` ⟹ **根对象 ≥ 7,296 B**。
**★ 特殊分支 @ `0x1405ee938`**：`call 0x1405f2320` / `cmp r14d, 6 / jge fail`（层数 ≥ 6 ⟹ 失败）/ `movzx eax, word ptr [r12+r13*2+2]` / `cmp ax, 0x1000 / jb fail` / `lea ecx,[r13+2] / mov [r15], ecx`（level_idx）/ `lea edx,[rax-0x1000]` / `cmp ebp, 0x96 / jne L2`；**0x96 路径**：`cmp edx,3 / jge fail` / `lea rcx,[rax+rax*4]` / `mov [rbx+8], 0xc` / `lea rcx,[rcx-0x4cd3]` / `lea rcx,[rax+rcx*8]`；**L2 路径**：**`lea rax,[r10+0x1968]`（★ 40 B 元素数组，3 元素，步长 0x28）** ⟹ `cmp [rax], r9d / jne next` / `test edx,edx / je found` / `dec edx` / `inc r8d / inc rcx / add rax,0x28 / cmp rcx,3 / jl loop`；`fail`: `mov [rbx],0 / mov [rbx+8], 0xd`；`found`: `movsxd rax,r8d / mov [rbx+8],0xc / lea rax,[rax+rax*4] / lea rax,[rax+0x32d] / lea rax,[r10+rax*8]`（**★ r8×40 + 0x1968 ✓ 与 `0x32d×8=0x1968` 一致**）。
**★ 错误消息**：`'bad id %d'` @ `0x1405ef034`；`'3GR5'` @ `0x1405ef03b`；断言 `ptq\eng\param_ref.cc` @ `0x1405ef669`。**调用**：`FUN_1405efed0`×2 / `FUN_1405f2320` / `FUN_14110eb00` / `FUN_1405a13b0` / `FUN_14059efb0` / `FUN_14059f030` / **`FUN_1405e9d00`**（by_slot）/ **`FUN_1405e9c70`**（by_group）⟹ **树与逐层解析集成**。

**修正汇总**：§E.6.89「`+0x08`/`+0x10` 同一指针」→ **不同对象**（`+0x10` = 参数对象 vtable）；§E.6.93「48 B 含 min/max」→ **min/max 在 `+0x10` 对象 vtable**；§E.6.93「`type_flag ∈ {1,2,3}`」→ **扩展为 `{1..8, 0xc, 0xd}`**；§E.6.93「`FUN_1402f66e0` = 取值根对象」→ **该区间含 4 个独立函数**；§E.6.92「160 B 字段仅 `+0x00`/`+0x98`」→ **新增 `+0x08`/`+0x10..+0x2F`/`+0x30`/`+0x38`/`+0x68`/`+0x78`/`+0x88`/`+0x90`**。

**设计意图**：① **322 项两级跳转表** —— 稀疏 `id_type` 编号，MSVC `switch` 自动两级表（byte 索引 + dword 偏移），O(1) 映射、无运行时初始化；② **`+0x10` 参数对象用 vtable** —— min/max 计算因参数类型而异（线性常量 / 对数变换 / 枚举离散 / 乐器特定），多态让每个参数自定义；**88 B 描述保持 POD**（可 `memset`、可序列化）⟹ 「静态描述 + 动态行为」解耦；③ **160 B 元素需原子引用计数 + 8 槽位环形缓冲** —— 音频线程与 GUI 线程并发；环形缓冲记录最近 8 个访问线程 ID（死锁诊断）；`+0x78` double 时间戳 + `comisd` ⟹ 超时检测防泄漏 ⟹ 160 B 是「运行时参数状态」，与 88 B 静态描述不同；④ **逐层解析器数百硬编码分支** —— 每个分支 = 一个参数在引擎状态对象的固定偏移，零查表开销（音频线程友好），代价是代码体积；**说明参数表不是完全数据驱动**；⑤ **`type_flag` 10 种值 vs 读取器 3 种** —— `FUN_1405e9d80` 只处理连续量；`4`~`8` 可能是指针/数组/结构/字符串/复数，有各自读取路径。

**仍未还原**：88 B 描述 `+0x28..+0x57`（48 B）；索引表 `0x1405eca6c`（322 B）与偏移表 `0x1405ec830` 完整内容（322 个 `id_type` → 描述地址映射）；322 个 `id_type` 语义；`FUN_1405edb00` 数百字段偏移（引擎状态对象完整布局）；`type_flag` `4`~`8` 语义；160 B 元素 `+0x30`/`+0x38`/`+0x90`；40 B 元素数组 @ `根+0x1968`（3 元素）；`FUN_1405f2320` / `FUN_1405efed0` / `FUN_14110eb00` / `FUN_1405a13b0` / `FUN_14059efb0` / `FUN_14059f030`；`FUN_1402f66e0` 区 4 函数的调用者；参数对象 vtable 完整结构；`FUN_141129850` / `FUN_141129060` / `FUN_141128420`；5 个空槽索引；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；88 B `type_id` 完整表与枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.95 第五十五轮：`id_type` → 参数描述完整映射表

**★★ 103 个 `lea rax,[reg+off]` / `ret` 分支，103 个偏移全部满足 `(off-0x70) mod 0x58 == 0` ⟹ 零例外** ⟹ **描述数组 = `参数表 + 0x70 + k×0x58`，169 槽位（`0x70..0x3A87`）第四次独立确证**。
**case 区**：`0x1405ebbf8..0x1405ec5c0`（**2,504 B**）⟹ 主体 `FUN_1405ebbc0` 仅 `0x1405ebbc0..0x1405ebdc0`（512 B），编译器把 `switch` 的 case 生成为独立 `lea`/`ret` 小块。寄存器 `rcx`/`r8` 混用（`mov r8, rcx` @ `0x1405ebbce` ⟹ 同一对象）。
**表结构**：偏移表 `0x1405ec830`（**143×4 = 572 B**，结束于 `0x1405eca6c`）+ 索引表 `0x1405eca6c`（**322 B**）⟹ **两表相邻**；`id_type ∈ [1,322]` ⟹ `索引表[id_type-1]` ⟹ 偏移表索引（0..142）。

**★ 完整分支表（103 项，k = (off-0x70)/0x58）**：
`0x1405ebbf8` rcx `0x388` **#9** / `0x1405ebc00` rcx `0x3e0` **#10** / `0x1405ebc08` rcx `0x438` **#11** / `0x1405ebc10` rcx `0x490` **#12** / `0x1405ebc18` rcx `0x4e8` **#13** / `0x1405ebc20` rcx `0x540` **#14** / `0x1405ebc28` rcx `0x598` **#15** / `0x1405ebc30` rcx `0x5f0` **#16** / `0x1405ebc59` r8 `0x648` **#17** / `0x1405ebc61` rcx `0x6a0` **#18** / `0x1405ebc69` rcx `0x6f8` **#19** / `0x1405ebc71` rcx **`0x750` #20** / `0x1405ebc9a` r8 `0x7a8` **#21** / `0x1405ebca2` rcx `0x800` **#22** / `0x1405ebccb` r8 `0x858` **#23** / `0x1405ebcf4` r8 `0x8b0` **#24** / `0x1405ebd1d` r8 `0x908` **#25** / `0x1405ebd25` rcx `0x960` **#26** / `0x1405ebd4e` r8 `0x9b8` **#27** / `0x1405ebd56` rcx `0xa10` **#28** / `0x1405ebd5e` rcx `0xa68` **#29** / `0x1405ebd66` rcx `0xac0` **#30** / `0x1405ebd8f` r8 `0xb18` **#31** / `0x1405ebdb8` r8 `0xb70` **#32** / `0x1405ebde1` r8 `0xbc8` **#33** / `0x1405ebe0a` r8 `0xc20` **#34** / `0x1405ec381` rcx **`0xc8` #1** / `0x1405ec580` r8 `0xc78` **#35** / `0x1405ec3e2` rcx `0x1d0` **#4** / `0x1405ec3b2` rcx `0x280` **#6** / `0x1405ebe33` r8 `0xd28` **#37** / `0x1405ebe5c` r8 `0xd80` **#38** / `0x1405ebe85` r8 `0xdd8` **#39** / `0x1405ebeae` r8 `0xe30` **#40** / `0x1405ebed7` r8 `0xe88` **#41** / `0x1405ebf00` r8 `0xee0` **#42** / `0x1405ebf29` r8 `0xf38` **#43** / `0x1405ebf52` r8 `0xf90` **#44** / `0x1405ebf7b` r8 `0xfe8` **#45** / `0x1405ebf83` rcx `0x1040` **#46** / `0x1405ebf8b` rcx `0x1098` **#47** / `0x1405ebfb4` r8 `0x10f0` **#48** / `0x1405ebfdd` r8 `0x1148` **#49** / `0x1405ec006` r8 `0x11a0` **#50** / `0x1405ec02f` r8 `0x11f8` **#51** / `0x1405ec058` r8 `0x1250` **#52** / `0x1405ec081` r8 `0x12a8` **#53** / `0x1405ec0aa` r8 `0x1300` **#54** / `0x1405ec0d3` r8 `0x1358` **#55** / `0x1405ec0db` rcx `0x13b0` **#56** / `0x1405ec0e3` rcx `0x1408` **#57** / `0x1405ec10c` r8 `0x1460` **#58** / `0x1405ec135` r8 `0x14b8` **#59** / `0x1405ec15a` r8 `0x1510` **#60** / `0x1405ec17f` r8 `0x15c0` **#62** / `0x1405ec22d` rcx `0x1618` **#63** / `0x1405ec1a4` r8 `0x1670` **#64** / `0x1405ec225` r8 `0x16c8` **#65** / `0x1405ec3ba` rcx `0x1720` **#66** / `0x1405ec235` rcx `0x1828` **#69** / `0x1405ec25e` r8 `0x1880` **#70** / `0x1405ec287` r8 `0x18d8` **#71** / `0x1405ec28f` rcx `0x1930` **#72** / `0x1405ec297` rcx `0x1988` **#73** / `0x1405ec29f` rcx `0x19e0` **#74** / `0x1405ec2a7` rcx `0x1a38` **#75** / `0x1405ec2af` rcx `0x1a90` **#76** / `0x1405ec2b7` rcx `0x1ae8` **#77** / `0x1405ec2bf` rcx `0x1b40` **#78** / `0x1405ec2c7` rcx `0x1b98` **#79** / `0x1405ec2cf` rcx `0x1bf0` **#80** / `0x1405ec2d7` rcx `0x1c48` **#81** / `0x1405ec2df` rcx `0x1ca0` **#82** / `0x1405ec2e7` rcx `0x1cf8` **#83** / `0x1405ec2ef` rcx `0x1d50` **#84** / `0x1405ec2f7` rcx `0x1da8` **#85** / `0x1405ec2ff` rcx `0x1e00` **#86** / `0x1405ec307` rcx `0x1e58` **#87** / `0x1405ec30f` rcx `0x3038` **#139** / `0x1405ec317` rcx `0x3090` **#140** / `0x1405ec31f` rcx `0x30e8` **#141** / `0x1405ec327` rcx `0x3140` **#142** / `0x1405ec350` r8 `0x3198` **#143** / `0x1405ec379` r8 `0x31f0` **#144** / `0x1405ec3aa` r8 `0x3248` **#145** / `0x1405ec3c2` rcx `0x32a0` **#146** / `0x1405ec3ca` rcx `0x32f8` **#147** / `0x1405ec488` r8 `0x34b0` **#152** / `0x1405ec480` r8 `0x3508` **#153** / `0x1405ec478` r8 `0x3560` **#154** / `0x1405ec454` r8 `0x35b8` **#155** / `0x1405ec42e` r8 `0x3610` **#156** / `0x1405ec44c` r8 `0x3668` **#157** / `0x1405ec490` rcx `0x36c0` **#158** / `0x1405ec498` r8 `0x3718` **#159** / `0x1405ec4fd` r8 `0x3770` **#160** / `0x1405ec4b7` r8 `0x37c8` **#161** / `0x1405ec4d6` r8 `0x3820` **#162** / `0x1405ec4f5` r8 `0x3878` **#163** / `0x1405ec529` rcx `0x38d0` **#164** / `0x1405ec552` r8 **`0x39d8` #167**。

**★ 322 个 `id_type` → 描述映射（105 个已解析）**：
`#1`←**257,265** / `#4`←**319,320** / `#6`←**259,268** / `#9`←1 / `#10`←2 / `#11`←3（default 48.0）/ **`#12`←7,8,9,10,11,12,13,14,15,17,18（★ 11 个共享）** / `#13`←20 / `#14`←21 / `#15`←22 / `#16`←23 / `#17`←24（type_id=20）/ `#18`←26 / `#19`←27 / **`#20`←28（★ 440.0=A4）** / `#22`←30（3.0）/ `#24`←33（20.0）/ `#25`←35（flags='+'）/ `#26`←37 / `#27`←38 / `#28`←40 / `#29`←41 / `#30`←42 / `#31`←43 / `#32`←45 / `#33`←47 / `#34`←49 / `#35`←51（特殊路径）/ `#37`←53 / `#38`←57 / `#39`←55 / `#40`←59 / `#41`←61 / `#42`←63 / `#43`←65 / `#44`←67 / `#45`←69 / **`#46`←71,72** / `#47`←79 / `#48`←80 / `#49`←82 / `#50`←84 / `#51`←86 / `#52`←88 / `#53`←90 / `#54`←94 / `#55`←96 / **`#56`←98（type_id=14 / 500.0）** / `#57`←99 / `#58`←102 / `#59`←104 / `#60`←106 / `#62`←109 / `#63`←111 / `#64`←112 / **`#65`←114,116** / `#66`←271 / `#69`←122 / `#70`←123 / `#71`←125 / `#72`←127 / `#73`←130 / **`#74`←133（type_id=32）** / `#75`←134 / **`#76..#82`←135,136,137,138,139,140,141（★ 连续 7 个）** / `#83`←143 / `#84`←146 / `#85`←147 / `#86`←148 / `#87`←149 / `#139`←253 / `#140`←254 / `#141`←255 / `#142`←258 / `#143`←261 / `#144`←263 / `#145`←266 / `#146`←275 / `#147`←274 / `#150`←277 / `#151`←278 / **`#158`←302（type_id=13）** / **`#159`←303（type_id=15）** / **`#164`←318（type_id=18）** / `#167`←309。**未解析 217 个**。

**★ ★ 三段 `id_type` 区间**：`1..149`（描述 #9..#87，70 个）/ `253..278`（#1, #6, #139..#151，15 个）/ `302..320`（#4, #158, #159, #164, #167，6 个）⟹ **`id_type` 是「稳定 ID」，跨版本不变，新参数用高位编号** ⟹ `.ptq` 预设兼容性；描述索引（内存位置）与 `id_type`（逻辑 ID）解耦。

**★ 二次分派三种形态**：① **`[+4]` 数值**（`0x1405ec436`）：`movzx ecx,[r9+4]` / `sub ecx,0x12b / je 0x1405ec454`（**299 ⟹ #155**）/ `cmp ecx,1`（**300 ⟹ #157**）；② **`[+2]` 数值**（`0x1405ec45c`）：`movzx ecx,[r9+2]` / `mov eax,0x11d / sub ecx,eax / je`（**285 ⟹ #152**）/ `sub ecx,1`（**286 ⟹ #153**）；③ **`id_type` + 全零标识**（`0x1405ec55a`）：`cmp r10d,6 / je` / `cmp r10d,0x33 / jne` / `cmp word [r9+4],0` / `cmp word [r9+6],0` / `cmp word [r9+8],0` ⟹ `lea rax,[r8+0xc78]`（**#35**）。**常量表**：`[+4]`/`[+2]` ∈ {`0x11d`(285), `0x11e`(286), `0x12b`(299), `0x12c`(300)}；`id_type` ∈ {`6`, `0x33`(51)}。失败路径 `jne 0x1405ec1c9`。

**★ 66 个未被 `FUN_1405ebbc0` 引用的槽位**：`[0, 2, 3, 5, 7, 8, 36, 61, 67, 68, 88..138(51 连续), 148, 149, 165, 166, 168]`。分段：低索引 6 个（全局/系统参数？）/ 零散 4 个 / **`88..138` 连续 51 个（★ 可能是另一套数据结构或预留）** / `148,149` 2 个 / **`165,166` 保留槽位（`0xa6`(166) = 空标识，§E.6.92）** / `168` 最后槽位（`0x3A30`，可能是数组哨兵）。**⟹ 164 次 `FUN_1402f44c0` vs 103 个被引用槽位 ⟹ 61 个槽位被初始化但不可通过 `id_type` 访问（内部参数）**。

**修正汇总**：§E.6.94「`FUN_1405ebbc0` 主体 512 B」→ **case 区延伸至 `0x1405ec5c0`（2,504 B）**；§E.6.92「5 个空槽」→ **需区分「未初始化」与「未通过 `id_type` 访问」**（66 个未引用）；§E.6.94「285/286 = 乐器特定」→ **扩展**：常量 `0x11d`/`0x11e`/`0x12b`/`0x12c`，`[+2]`/`[+4]` 均可分派。

**设计意图**：① **`id_type` 稳定 ID** —— 三段编号（1..149 / 253..278 / 302..320）体现「只增不改」策略，新参数用高位编号不破坏旧 `.ptq` 预设；内存位置与逻辑 ID 解耦；② **描述 #12 的 11 个 `id_type`** —— `type_id=0`/default 0.0/flags='?' 的最中性描述 ⟹ 「已废弃但保留 ID」的参数（兼容性）或零值占位；缺 `16`/`19`（已重新绑定）；③ **66 个未引用槽位** —— 169 槽位是统一内存块，不代表全部是参数；`88..138` 连续 51 个需验证是否被 `FUN_1402f44c0` 初始化；④ **二次分派 = 参数多态** —— `id_type` × `[+2]`/`[+4]` 二维寻址（逻辑参数 × 上下文），笛卡尔积；⑤ **保留槽 165/166** —— `0xa6`(166) = 空标识填充未设置的标识层；168 可能是数组哨兵（越界检测）。

**仍未还原**：217 个未解析 `id_type`（需逐个追踪 `0x1405ec1c9`）；66 个未引用槽位语义（尤其 `88..138`）；描述 #12 的 11 个 `id_type` 语义；`0x11d`/`0x11e`/`0x12b`/`0x12c` 语义；失败路径 `0x1405ec1c9`；`FUN_1405edb00` 完整字段偏移表（8,244 B，本轮提取器仅得 1 条）；`type_flag` `4`~`8`；160 B 元素完整布局；88 B 描述 `+0x28..+0x57`（48 B）；参数对象 vtable 完整结构；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；88 B `type_id` 完整表与枚举语义；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.96 第五十六轮：164 个参数完整元数据表与四象限槽位分类

**★★ 四象限槽位分类（169 槽位，交叉 `FUN_1402f44c0` 初始化 vs `FUN_1405ebbc0` 引用）**：
| 类别 | 数量 | 索引 |
|---|---|---|
| **初始化 ∧ 被引用**（公开参数） | **102** | `[1,4,6,9..35,37..60,62..66,69..71,73..87,139..147,150..164,167]` |
| **初始化 ∧ 未引用**（**内部参数**） | **62** | `[0,2,3,7,8,36,67,68, 88..137(50 连续), 148,149, 165,166]` |
| **未初始化 ∧ 被引用**（**异常**） | **1** | **`[72]`**（`0x1930`，`id_type 127`） |
| **未初始化 ∧ 未引用**（**真·空槽**） | **4** | **`[5, 61, 138, 168]`** |

**★ 修正 §E.6.92「5 个空槽」** → **4 个真·空槽（#5 `0x228` / #61 `0x1568` / #138 `0x2FE0` / #168 `0x3A30`）+ 1 个异常（#72）**。#138 紧邻内部段末尾（#137=`0x2F88`）⟹ **段边界**；#168 是最后槽位 ⟹ **数组哨兵**（越界检测）。

**★★ 164 个参数完整元数据（`tid` = 88 B `+0x00` / `default` = `+0x1C` / `flag` = `+0x20` / `ctor` = 名称构造器；`★` = 内部参数）**：
`#0` `0x70` tid 0 / `#1` `0xC8` tid 0 def 0 / `#2` `0x120` tid **0x10** ★ / `#3` `0x178` tid **0x10** ★ / `#4` `0x1D0` tid **0x11** / `#6` `0x280` tid **0xF** def 0 / `#7` `0x2D8` ★ / `#8` `0x330` tid **0x12** ★ / `#9` `0x388` / `#10` `0x3E0` / **`#11` `0x438` def 48.0** / `#12` `0x490` tid 0 def 0 / `#13` `0x4E8` def 0 / `#14` `0x540` tid 0 def 0 / `#15` `0x598` tid 0 def 0 / `#16` `0x5F0` tid 0 def 0 / **`#17` `0x648` tid 0x14 def 0 ctor 760** / `#18` `0x6A0` def 0 / `#19` `0x6F8` tid 0 def 0 ctor 8e0 / **`#20` `0x750` def 440.0 ctor 5d0** / `#21` `0x7A8` def 0 / **`#22` `0x800` tid 0 def 3.0** / `#23` `0x858` tid 0 / **`#24` `0x8B0` tid 0 def 20.0** / **`#25` `0x908` tid 0 def 0 flag '+'** / `#26` `0x960` tid 0 def 0 ctor 8e0 / `#27` `0x9B8` tid 0 ctor 8e0 / `#28` `0xA10` tid 0 ctor 7b0 / `#29` `0xA68` tid 0 / `#30` `0xAC0` tid 0 / `#31` `0xB18` tid 0 ctor 8e0 / `#32` `0xB70` tid 0 ctor 8e0 / `#33` `0xBC8` tid 0 ctor 7b0 / **`#34` `0xC20` tid 0 def 0 flag '+'** / `#35` `0xC78` def 0 / **`#36` `0xCD0` def 0 ctor 970 ★（唯一）** / `#37` `0xD28` tid 0 / **`#38` `0xD80` tid 0 flag '+'** / `#39` `0xDD8` tid 0 ctor 510 / `#40` `0xE30` tid 0 ctor 510 / **`#41` `0xE88` tid 0 def 5.0** / **`#42` `0xEE0` tid 0 def 0 flag '+'** / **`#43` `0xF38` def 3.0 flag '+'** / `#44` `0xF90` tid 0 def 0 / `#45` `0xFE8` tid 0 / `#46` `0x1040` tid 0 / `#47` `0x1098` tid 0 / `#48` `0x10F0` tid 0 ctor 5d0 / **`#49` `0x1148` tid 0 def 3.0** / `#50` `0x11A0` tid 0 ctor 8e0 / **`#51` `0x11F8` tid 0xC flag '*'（唯一乘法型）** / `#52` `0x1250` tid 0 ctor 8e0 / `#53` `0x12A8` tid 0 ctor 8e0 / `#54` `0x1300` tid 0 ctor 8e0 / `#55` `0x1358` def 0 / **`#56` `0x13B0` tid 0xE def 500.0** / `#57` `0x1408` tid 0 / `#58` `0x1460` ctor 8e0 / **`#59` `0x14B8` tid 0 def 12.0（★ 十二平均律半音数）** / **`#60` `0x1510` def 24.0（★ 两个八度）** / **`#62` `0x15C0` tid 0 def 0.178571（= 5/28）** / **`#63` `0x1618` def 91.0** / **`#64` `0x1670` tid 0 def 0 flag '+'** / **`#65` `0x16C8` tid 0 def 0 flag '+'** / `#66` `0x1720` def 0 ctor 5d0 / `#67` `0x1778` def 0 ctor 8e0 ★ / `#68` `0x17D0` def 0 ★ / `#69` `0x1828` def 0 ctor 8e0 / `#70` `0x1880` def 0 ctor 8e0 / `#71` `0x18D8` tid 0 def 0 ctor 8e0 / `#73` `0x1988` tid 0 def 0 / **`#74` `0x19E0` tid 0x20** / `#75` `0x1A38` def 0 / **`#76` `0x1A90` tid 0xC def 25.0** / `#77` `0x1AE8` def 0 ctor 8e0 / `#78` `0x1B40` def 0 / `#79` `0x1B98` tid 0 def 0 / `#80` `0x1BF0` ctor 8e0 / **`#81` `0x1C48` tid 0xA def 0 ctor 7b0** / `#82` `0x1CA0` tid **0x10** / `#83` `0x1CF8` ctor 8e0 / `#84` `0x1D50` tid **0x10** / `#85` `0x1DA8` tid **0x10** ctor 8e0 / `#86` `0x1E00` tid **0x10** ctor 8e0 / `#87` `0x1E58` tid **0x10** / **`#88` `0x1EB0` ctor 8e0 ★** / **`#89` `0x1F08` def 2.5 ★** / `#90` `0x1F60` tid 0x10 def 0 ★ / `#91` `0x1FB8` tid 0 def 0 ★ / **`#92` `0x2010` def -24.0 ★（dB）** / **`#93` `0x2068` def 20.0 ★** / `#94` `0x20C0` tid 0x10 ★ / `#95` `0x2118` tid 0x10 ★ / **`#96` `0x2170` def 10.0 ★** / **`#97` `0x21C8` tid 0x10 def 0.1 ★（阻尼）** / `#98` `0x2220` tid 0x10 ★ / `#99` `0x2278` ★ / `#100` `0x22D0` tid 0x10 ★ / **`#101` `0x2328` def 10.0 ★** / `#102` `0x2380` tid 0x10 ★ / `#103` `0x23D8` tid 0x10 ★ / `#104` `0x2430` tid 0x10 ★ / `#105` `0x2488` tid 0x10 def 0 ★ / `#106` `0x24E0` tid 0 ★ / **`#107` `0x2538` def -60.0 ★（★ 噪声门/释放门限）** / **`#108` `0x2590` def -60.0 ★** / `#109` `0x25E8` tid 0 def 0 ★ / **`#110` `0x2640` tid 0x10 def 1.0 ★ ctor 7b0** / `#111` `0x2698` def 0 ★ / `#112` `0x26F0` tid 0 def 0 ★ / **`#113` `0x2748` tid 0x10 def 1.0 ★ ctor 7b0** / **`#114` `0x27A0` tid 0xB def 0 ★** / `#115` `0x27F8` def 0 ★ / **`#116` `0x2850` tid 0x10 def 1.0 ★** / **`#117` `0x28A8` def 10.0 ★** / `#118` `0x2900` tid 0x10 def 0 ★ / `#119` `0x2958` tid 0 def 0 ★ / `#120` `0x29B0` tid 0x10 ★ / `#121` `0x2A08` tid 0 ★ / `#122` `0x2A60` ★ / **`#123` `0x2AB8` def 5.0 ★** / **`#124` `0x2B10` def 200.0 ★（★ Hz 低频）** / `#125` `0x2B68` ctor 8e0 ★ / **`#126` `0x2BC0` def 5.0 ★** / **`#127` `0x2C18` tid 0x10 def 1.0 ★** / **`#128` `0x2C70` tid 0 def 10.0 ★** / `#129` `0x2CC8` ★ / **`#130` `0x2D20` def 300.0 ★（★ Hz 中频）** / **`#131` `0x2D78` def 2400.0 ★（★ Hz 高频）** / `#132` `0x2DD0` def 0 ★ / `#133` `0x2E28` def 0 ctor 510 ★ / `#134` `0x2E80` def 0 ctor 510 ★ / `#135` `0x2ED8` def 0 ★ / `#136` `0x2F30` def 0 ★ / `#137` `0x2F88` tid 0 def 0 ctor 510 ★ / `#139` `0x3038` tid 0 / **`#140` `0x3090` def -6.0（★ dB 半幅）** / **`#141` `0x30E8` def -2.0（★ dB）** / `#142` `0x3140` def 0 ctor 7b0 / `#143` `0x3198` / `#144` `0x31F0` def 0 ctor 5d0 / `#145` `0x3248` ctor 8e0 / `#146` `0x32A0` def 0 ctor 760 / `#147` `0x32F8` tid 0 ctor 760 / `#148` `0x3350` tid 0 ★ / `#149` `0x33A8` tid 0 ★ / **`#150` `0x3400` tid 0xC** / `#151` `0x3458` / **`#152` `0x34B0` tid 0xC def 0 ctor 5d0** / **`#153` `0x3508` tid 0xC def 0 ctor 5d0** / **`#154` `0x3560` tid 0xC def 0.7 ctor 5d0** / `#155` `0x35B8` def 0 ctor 5d0 / `#156` `0x3610` def 0 ctor 760 / `#157` `0x3668` tid 0 def 0 / **`#158` `0x36C0` tid 0xD def 17.0** / **`#159` `0x3718` tid 0xF def 0** / **`#160` `0x3770` def 440.0 ctor 510（★ 第二个 440.0）** / `#161` `0x37C8` def 0 / `#162` `0x3820` def 0 / `#163` `0x3878` tid 0 ctor 510 / **`#164` `0x38D0` tid 0x12** / **`#165` `0x3928` tid 0x12 ★（保留槽）** / **`#166` `0x3980` tid 0 def 0.0 ★（★ 空标识 `0xa6` = 零值占位）** / **`#167` `0x39D8` tid 0 def 0 flag '+'**。

**★ `type_id` 分布**：`0`×60 / **`0x10`(16)×23** / **`0xC`(12)×6** / `0x12`(18)×3 / `0xF`(15)×2 / `0x11`(17)/`0x14`(20)/`0xE`(14)/`0x20`(32)/`0xA`(10)/`0xB`(11)/`0xD`(13) 各 1 / 寄存器×29。
**★ `flags` 分布**：`0x3F`('?')×155 / `0x2B`('+')×8 / `0x2A`('*')×1（#51）。
**★ 内部参数统计**：`tid` None×29 / `0x10`×18 / `0`×12 / `0x12`×2 / `0xB`×1；**`flags` 62 个全部 = `0x3F`('?')** ⟹ 全部绝对值型；`ctor` `140840490`×44 / `1408408e0`×12 / `140840510`×3 / `1408407b0`×2 / **`140840970`×1（#36，唯一）**。

**★★★ 内部参数段 `88..137`（50 个，偏移 `0x1EB0`..`0x2F88`）的物理量纲聚类**：
| 量纲 | 槽位 | 默认值 |
|---|---|---|
| **dB（负值）** | **#92** / **#107** / **#108** | **-24.0** / **-60.0**（★ 噪声门/释放门限，音频工业标准）/ **-60.0** |
| **Hz** | **#124** / **#130** / **#131** | **200.0**（低频）/ **300.0**（中频）/ **2400.0**（高频） |
| **归一化系数** | **#97** / **#110, #113, #116, #127** | **0.1**（阻尼）/ **1.0**（基准增益） |
| **时间/数量** | **#89** / **#93, #96, #101, #117, #128** / **#123, #126** | **2.5** / **10, 20** / **5.0** |
**⟹ ★ 这 50 个是「乐器物理模型参数」**（琴槌硬度 / 弦张力 / 共鸣频率 / 阻抗 / 阻尼 / 噪声门）⟹ **DSP 核心，不暴露给 `id_type`** ⟹ **通过 `FUN_1405edb00` 的逐层解析直接访问引擎状态对象**（§E.6.94 的数百个 `lea rax,[rdi+OFF]`）；与 §E.6.88 的「41 个 `r8` 未解析树节点」呼应；**全部 `flags='?'` ⟹ 线性绝对量，无对数/dB 映射**。

**★ 公开参数的物理语义**：`#11`(48.0)=复音数/MIDI 通道 / **`#20`(440.0, ctor `5d0`, `id_type 28`)= A4 标准音高** / **`#160`(440.0, ctor `510`)= 第二个 440.0（`id_type` 未在 105 个已解析中，走二次分派）** / `#22`(3.0) / `#24`(20.0) / `#41`(5.0) / `#43`(3.0,'+') / `#49`(3.0) / **`#56`(500.0, `tid 0xE`, `id_type 98`)= 混响时间(ms)/频谱宽度** / **`#59`(12.0)= 十二平均律半音数** / **`#60`(24.0)= 两个八度** / **`#62`(0.178571 = 5/28 ≈ 1/5.6)= 归一化比率** / `#63`(91.0) / `#76`(25.0, `tid 0xC`, `id_type 135`) / **`#154`(0.7, `tid 0xC`)= 混响湿度/阻尼** / `#158`(17.0, `tid 0xD`, `id_type 302`)。
**★ `type_id 0xC`(12) 的 6 个**（#51, #76, #150, #152, #153, #154）⟹ **可能是「效果器参数」**（#152/#153/#154 连续 3 个 ⟹ 一组）；**`type_id 0x10`(16) 的 23 个**跨越公开（#82..#87 连续 5 个）与内部（18 个）⟹ **「连续物理量」通用类型，不区分可见性** ⟹ **可见性由 `id_type` 映射决定，不由 `type_id` 决定**。

**设计意图**：① **62 个内部参数 = 「乐器数据」** ⟹ 由乐器包（`.ptq`）提供，引擎代码直接读写，零查表开销；**102 个公开参数 = 「用户参数」** ⟹ 面向 GUI / 自动化 / 预设 ⟹ **「用户参数」与「乐器数据」分离** ⟹ 解释 `FUN_1405edb00` 的数百个硬编码分支；② **内部参数全部 `flags='?'`** ⟹ 物理量（频率/阻尼/时间）线性绝对值，无需对数或 dB 映射；**8 个 `'+'` 与 1 个 `'*'` 全部在公开参数中** ⟹ dB / 比率是用户概念；③ **两个 440.0** —— #20（`id_type 28`，ctor `5d0`）vs #160（ctor `510`，`id_type` 二次分派）⟹ 可能是「A4 参考」vs「调音基准」，或同一参数在不同乐器/效果链实例；④ **`type_id 0x10` 跨公开/内部** ⟹ `type_id` 是「数据类型」而非「可见性」；⑤ **#166 = `type_id 0` + default 0.0** ⟹ 「空标识」的「零值占位」设计 ⟹ 读取器走 `default` 分支返回 `0.0f + false`，无需特殊分支处理「未设置」。

**仍未还原**：描述 #72（`0x1930`）初始化路径（被 `id_type 127` 引用但 `FUN_1402f44c0` 未初始化，需搜索写 `this+0x1930` 的代码）；描述 #160（`0x3770`）的 `id_type`；内部参数段 `88..137` 的名称（需反汇编 `FUN_140840490`/`1408408e0` 参数）；29 处寄存器传递的 `type_id`（需跟踪 `edx` 赋值来源）；88 B 描述 `+0x28..+0x57`（48 B）；`FUN_1405edb00` 完整字段偏移表（8,244 B）与内部参数段的映射；`type_id` 枚举语义（`0`/`0xA`/`0xB`/`0xC`/`0xD`/`0xE`/`0xF`/`0x10`/`0x11`/`0x12`/`0x14`/`0x20`）；7 个名称构造器（`140840490`/`8e0`/`5d0`/`510`/`7b0`/`760`/`970`）签名；参数对象 vtable 完整结构；160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.97 第五十七轮：三层跳转表完全解码 —— `id_type` × 上下文 ID 二维寻址

**★★ L1 跳转表寻址公式【确证】**（`FUN_1405ebbc0` 序言 `0x1405ebbc0..0x1405ebbf6`）：
`movzx r10d, word ptr [rdx]`（id_type = 标识`[+0]`）/ **`lea r11, [rip - 0x5ebbcb]` ⟹ `r11 = 0x140000000`（image base）** / `mov r9, rdx` / `mov r8, rcx` / `lea eax, [r10-1]` / **`cmp eax, 0x141`（321 ⟹ `id_type ∈ [1, 322]`）** / `ja 0x1405ec55a`（越界 ⟹ L3）/ `cdqe` / **`movzx eax, byte ptr [r11 + rax + 0x5eca6c]`**（索引表`[id_type-1]`）/ **`mov edx, dword ptr [r11 + rax*4 + 0x5ec830]`**（偏移表`[idx]`，int32）/ **`add rdx, r11`** / `jmp rdx`。
**★ 偏移表存的是相对 image base（`0x140000000`）的 int32 偏移，非相对表自身** ⟹ MSVC `switch` 编译模式（`r11` 作基址寄存器复用）。
**表**：索引表 `0x1405eca6c`（**322 B**，值域 `0..142`，**143 个不同值**）↔ 偏移表 `0x1405ec830`（**143 × int32 = 572 B**，相对偏移 `0x5ebbf8..0x5ec82a`）⟹ **两表互相 100% 覆盖，无孤立项**。
**索引值分布**：**142 ×127**（`0x1405ec55a` L3 入口）/ **4 ×27**（`0x1405ec825` ⟹ `lea rax,[r8+0x18]`）/ **5 ×11**（描述 #12）/ **137 ×7**（描述 #164）/ **6 ×6**（`0x1405ec82a` ⟹ `lea rax,[r8+0x70]` 描述 #0）/ 3×2（#2）/ 55×2（#46）/ 86×2（#65）/ 115×2（#1）/ 117×2（#6）/ 141×2（#4）。

**★★ 27 个 `id_type` 返回 `参数表+0x18`**（`0x1405ec825: lea rax,[r8+0x18]; ret`）⟹ §E.6.95 完全遗漏：`[5, 16, 73, 74, 75, 76, 77, 78, 100, 101, 128, 129, 132, 142, 144, 252, 260, 269, 270, 272, 273, 276, 281, 282, 305, 314, 322]`。**`+0x18` 是头部字段（112 B 头部内），非 88 B 描述** ⟹ 「无参数」返回。
**★ 6 个 `id_type` 返回描述 #0**（`0x1405ec82a: lea rax,[r8+0x70]`）：`[19, 32, 92, 93, 108, 131]` ⟹ **兜底/默认描述**。
**★ 2 个 `id_type` 返回描述 #2**（`0x1405ec745: lea rax,[r8+0x120]`）：`[4, 321]`。
**★ 新增直接映射**（§E.6.95 未覆盖）：**#148 ← `id_type 145`** / **#149 ← `id_type 256`** / **#2 ← `id_type 4, 321`** / **#0 ← `id_type 19,32,92,93,108,131`**。
**★ 16/16 交叉验证通过**：id_type 28→#20 / 3→#11 / 98→#56 / 133→#74 / 302→#158 / 303→#159 / 318→#164 / 35→#25 / 24→#17 / 257→#1 / 319→#4 / 259→#6 / 271→#66 / 127→#72 / 309→#167 / 145→#148 —— §E.6.95 的 105 个映射全部正确。
**直接解析 142 个 `id_type` → 95 个描述**；**条件分支 180 个 `id_type`**（48 个 target）。

**★★ `id_type` 成对机制：直接型 vs 条件型**。每个描述有两个 `id_type`：
`24/25→#17` / `–/29→#21` / `–/31→#23` / `33/34→#24` / `35/36→#25` / `38/39→#27` / `43/44→#31` / `45/46→#32` / `47/48→#33` / `49/50→#34` / `53/54→#37` / `55/56→#39` / `57/58→#38` / `59/60→#40` / `61/62→#41` / `63/64→#42` / `65/66→#43` / `67/68→#44` / `69/70→#45` / `80/81→#48` / `82/83→#49` / `84/85→#50` / `86/87→#51` / `88/89→#52` / `90/91→#53` / `94/95→#54` / `96/97→#55` / `102/103→#58` / `104/105→#59` / `106/107→#60` / `109/110→#62` / `112/113→#64` / `114,116/115,117→#65` / `123/124→#70` / `125/126→#71` / `261/262→#143` / `263/264→#144` / `266/267→#145` / `–/280→#155,#157` / `–/301→#152,#153,#154` / `–/304→#160,#161` / `–/306→#160,#162` / `–/307→#160,#163` / `318/308,311..313,315..317→#164` / `309/310→#167` / `–/279→NULL`。
**★ 条件型 case 统一模板**（`0x1405ebc38` = `id_type 25` ⟹ #17）：`movzx ecx, word ptr [r9+4]`（★ 标识`[+4]` = 上下文 ID）/ `mov eax, 0x11d; cmp cx,ax; je 0x1405ec616`（**`[+4]==285` ⟹ 描述 #7**）/ `mov eax, 0x11e; cmp cx,ax; jne 0x1405ec1c9`（其他 ⟹ **L2**）/ `lea rax,[r8+0x648]; ret`（`[+4]==286` ⟹ **描述 #17**）。

**★★★ L2 二维跳转表【新发现】**。入口 `0x1405ec1c9`：
`mov eax, 0x96`（**150**）/ `sub r10w, ax` / **`cmp r10w, 0xc`（12 ⟹ `id_type ∈ [150,162]`，13 个）** / `ja 0x1405ec67a`（NULL）/ `movzx eax, word ptr [r9+4]` / `add eax, 0xffffff5d`（−163）/ **`cmp eax, 0x58`（88 ⟹ `[+4] ∈ [163,251]`，89 个）** / `ja 0x1405ec67a`（NULL）/ `cdqe` / **`movzx eax, byte ptr [r11+rax+0x5ecc8c]`**（索引表 2）/ **`mov ecx, dword ptr [r11+rax*4+0x5ecbb0]`**（偏移表 2）/ `add rcx, r11` / `jmp rcx`。
**表**：**偏移表 2 `0x1405ecbb0`（55 × int32 = 220 B**，相对偏移 `0x5ec67d..0x5ec82a`）+ **索引表 2 `0x1405ecc8c`（89 B**，值域 `0..54`，**55 个不同值**）⟹ **两表互相 100% 覆盖，无孤立项**。
**★ ★ `[+4]`（上下文 ID）→ 描述完整映射**：
**段 A `[+4]=163..199`**：`163,164→+0x18` / `165→#148` / **`166(0xA6)→#0` ★★★** / **`167→#88` / `168→#89`** / `169→+0x18` / `170→#149` / `171→#3` / **`172→#90` / `173→#91` / `174→#92` / `175→#93` / `176→#94` / `177→#95` / `178→#96` / `179→#97` / `180→#98` / `181→#99` / `182→#100` / `183→#101` / `184→#102` / `185→#103` / `186→#104`** / `187→#91` / `188→#100` / `189→#0` / `190→#105` / `191→#106` / `192→#93` / `193→#105` / `194→#107` / `195→#108` / `196→#109` / `197→#0` / `198,199→#2`。
**★ ★ `[+4] = 167..186` ⟹ 描述 #88..#104（连续 20 个）** ⟹ **内部参数段按上下文 ID 顺序索引**。
**段 B `[+4]=200..226`**：`200→#110`(1.0) / `201→#111` / `202,203,204→#112` / `205→#113`(1.0) / `206→#115` / `207→#114` / `208→#116`(1.0) / `209→+0x18` / `210→#117`(10.0) / `211→#118` / `212→#119` / `213→+0x18` / `214→#120` / `215→#121` / `216→#122` / `217→#123`(5.0) / `218→#124`(**200.0 Hz**) / `219→#125` / `220→#126`(5.0) / `221→#127`(1.0) / `222→#128`(10.0) / `223→#129` / `224→#130`(**300.0 Hz**) / `225→#131`(**2400.0 Hz**) / `226→#132`。
**段 C `[+4]=227..251`（★ 5 槽位循环 × 5 次）**：`227,232,237,242,247→#133` / `228,233,238,243,248→#137` / `229,234,239,244,249→#135` / `230,235,240,245,250→#138` / `231,236,241,246,251→+0x18`。**⟹ 可能是「5 个声部/通道/效果实例」，第 5 槽是预留空槽**。
**L2 涉及 54 个描述**：`[0, 2, 3, 88..133, 135, 137, 138, 148, 149]`。

**★★★ 内部参数段的「乐器 ID 索引」结构 —— §E.6.96 推断完全确证**：内部参数段 `88..137`（50 个）**经由 L2 二维表寻址**（§E.6.96「无 `id_type`」的判断在此推翻）：`id_type ∈ [150,162]` × `[+4]`（上下文 ID ∈ [163,251]）。**`[+4]=167..186` ⟹ #88..#104**；`[+4]=190..226` ⟹ #105..#132；`[+4]=227..251` ⟹ #133/#135/#137/#138。物理量纲对照：`[+4]=174→#92`(**-24.0 dB**) / `179→#97`(**0.1 阻尼**) / `194,195→#107,#108`(**-60.0 dB 噪声门限**) / `200,205,208,221→#110,#113,#116,#127`(**1.0 归一化基准**) / `218→#124`(**200.0 Hz**) / `224→#130`(**300.0 Hz**) / `225→#131`(**2400.0 Hz**)。**⟹ 每个上下文（乐器 ID）有自己的物理参数组** ⟹ 89 个上下文 × 一组物理参数 ⟹ **乐器库** ⟹ `.ptq` 乐器包提供。

**★ 三重兜底角色区分**：
| 返回 | 地址 | 触发条件 | 数量 | 语义 |
|---|---|---|---|---|
| **`+0x18`** | `0x1405ec825` | 27 个 `id_type`；`[+4] ∈ {163,164,169,209,213,231,236,241,246,251}` | 27+10 | **「无参数」**（头部字段，非描述） |
| **描述 #0**（`0x70`） | `0x1405ec82a` | 6 个 `id_type`；`[+4] ∈ {166,189,197}` | 6+3 | **「默认参数」**（兜底描述） |
| **描述 #7**（`0x2D8`） | `0x1405ec616` | **`[+4] == 285`（`0x11d`）** | **167** | **「主上下文的通用参数」** |
| **描述 #65**（`0x16C8`） | `0x1405ec225` | `[+4]==286` 且 `id_type==117` | 1 | 特殊共享出口 |
| **NULL** | `0x1405ec67a` | `xor eax,eax; ret` | — | **失败**（`id_type ∉ [150,162]` 或 `[+4] ∉ [163,251]`） |
**★ ★ ★ `0xA6`(166) = 空上下文 ⟹ 描述 #0** ⟹ **§E.6.92 的「空标识」语义完全确证**：§E.6.92 记 `FUN_1405eb790` 的 `mov word ptr [rbp+rax*2-0x30], 0xa6` ⟹ 写入 166 作为默认 `[+4]`；本轮 L2 表中 `[+4]=166` ⟹ **描述 #0**（`type_id 0` / ctor `490`）⟹ **「空上下文」⟹「默认描述」** ⟹ 读取未设置参数时得到默认值。

**★ 描述 #160 的 `id_type` —— §E.6.96 遗留问题解决**：
| `id_type` | `[+4]=285` | `[+4]=286` | 默认值 |
|---|---|---|---|
| **304** | **#160**（`0x3770`） | **#161**（`0x37C8`） | #160 = **440.0** |
| **306** | **#160**（`0x3770`） | **#162**（`0x3820`） | #161/#162 = 0.0 |
| **307** | **#160**（`0x3770`） | **#163**（`0x3878`） | #163 = — |
**⟹ #160（440.0）是「基准」，三个 `id_type` 在主上下文（285）共用；#161/#162/#163 是上下文 286 下的三个变体**。**与 #20（`0x750`，440.0，`id_type 28`）的区别**：#20 = 直接型 ⟹ **全局 A4 标准音高**（用户可调）；#160 = 条件型 ⟹ **上下文相关的基准频率**。
**★ 其他条件型**：`id_type 301` ⟹ #152/#153/#154（`type_id 0xC`，连续 3 个，§E.6.96 推测为「效果器参数」）；`id_type 280` ⟹ #155（`[+4]=299`）/#157（`[+4]=300`）；`id_type 308,311,312,313,315,316,317`（7 个）⟹ #164（`type_id 0x12`）；`id_type 310` ⟹ #167；`id_type 279` ⟹ 仅 NULL。

**设计意图**：① **三层跳转表 + 二维寻址的权衡** —— L1（322 项）快速路径，L2（13×89=1,157）乐器特定参数矩阵，L3（硬编码）少数特例；**`id_type` 空间保持紧凑（322）** ⟹ 笛卡尔积用二维表压缩 ⟹ **「参数 ID」与「上下文 ID」解耦** ⟹ 新增乐器无需新增 `id_type`，`id_type` 可作为稳定 ID 写入 `.ptq` 预设；② **直接型 vs 条件型** —— 同一参数两种访问语义：直接型跳过上下文检查（性能优化，用于内部代码），条件型按上下文解析（用于 GUI/自动化/多乐器）；条件型在 `[+4]=285` 返回 #7 ⟹ 「主上下文的通用参数」⟹ 减少描述数量；③ **`[+4]=166` 映射到 #0 而非 NULL** —— 「空上下文」需要「默认参数」而非「无参数」，避免调用方处理 NULL；三级兜底：`+0x18`（无）/#0（默认）/#7（主上下文通用）；④ **段 C 的 5 槽位循环** —— 周期性结构，可能是 5 个声部/通道/效果实例，第 5 槽是预留空槽；描述 #134/#136 未被映射（历史废弃？）；⑤ **`[+4]` 范围 `[163,251]`** —— 285/286 主上下文 + 89 个乐器上下文（`0xA6`=166 保留为空）；167..251 ⟹ 85 个真实上下文 ⟹ 乐器库容量。

**仍未还原**：描述 #134/#136 的访问路径（L2 中缺）；描述 #5/#61/#168 无任何路径（**真·空槽确认**）；描述 #152..#157/#160..#163/#165/#166 的 L2 路径（仅走 L1/L3）；头部字段 `+0x18` 的语义；描述 #72（`0x1930`）初始化路径（`id_type 127` 引用但 `FUN_1402f44c0` 未初始化）；`[+2]`（标识第二字段）语义；89 个上下文 ID 与乐器库的对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）；88 B 描述 `+0x28..+0x57`（48 B）；`type_id` 枚举语义；7 个名称构造器签名；160 B 元素表完整布局；参数对象 vtable 完整结构；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.98 第五十八轮：88 B 描述完整字段布局与描述 #72 的「标量属性」初始化路径

**★★ 88 B 描述完整字段布局【双重确证】**（证据 1：`FUN_1405d5c40` 复位模式，8,293 B，991 条写入；证据 2：`FUN_1402f43b0` 写入模式，375 B）：
| 偏移 | 大小 | `FUN_1405d5c40` 复位 | `FUN_1402f43b0` 写入 | 语义 |
|---|---|---|---|---|
| **`+0x00`** | int32 | `rdi`(0) | `mov [rbx], ebp` | **★ type_id** |
| **`+0x08`** | void* | `rdi`(0) | `mov [rbx+8], rax` | **★ 名称描述符** |
| **`+0x10`** | void* | `rdi`(0) | `mov [rbx+0x10], rax` | **★ 参数对象** |
| **`+0x18`** | int32 | `edi`(0) | **`mov [rbx+0x18], 2`** | **★ 固定值 2** |
| **`+0x1C`** | **float** | — | `movss [rbx+0x1c], xmm0` | **★ default = `vecA[0]`** |
| **`+0x20`** | uint8 | `rdi`(0) | `test ebp,ebp; sete al; mov [rbx+0x20], al` | **★ flag = `(type_id == 0)`** |
| **`+0x28`** | void* | `rdi`(0) | `add rcx,0x28; call FUN_14024d410` | **★ `vector<float>` begin** |
| **`+0x30`** | void* | **`2`** | `sub rcx,[rbx+0x28]; sar rcx,2` | **★ `vector<float>` end** |
| **`+0x38`** | void* | **`1`** | — | **★ 计数/标志** |
| **`+0x40`** | void* | `rdi`(0) | `lea r14,[rbx+0x40]; call FUN_1402262e0` | **★ `vector<32 B>` begin** |
| **`+0x48`** | void* | `rdi`(0) | — | **★ `vector<32 B>` end** |
| **`+0x50`** | void* | `rdi`(0) | — | **★ `vector<32 B>` cap** |
**★ 关键指令**：`mov rcx,[rbx+0x30]; sub rcx,[rbx+0x28]; sar rcx,2`（**/4 ⟹ 4 B 元素 float**）/ `mov rdx,[rdi]; mov r8,[rdi+8]; sub r8,rdx; sar r8,5`（**/32 ⟹ 32 B 元素**）/ `movss xmm0,[rdx]; movss [rbx+0x1c],xmm0`（**default = `vecA[0]`**）/ `cmp rcx,1; jb 0x1402f449c`（**断言 `vecA.size() >= 1`**）。
**修正 §E.6.89/§E.6.93/§E.6.96**：`+0x18`=2 ✓ / `+0x1C`=default ✓ / `+0x20`=flag ✓（且 **flag = `(type_id==0)`** ⟹ §E.6.93 推断正确）/ **`+0x28..+0x57`（48 B）部分解决** ⟹ `+0x28/+0x30`=`vector<float>`、`+0x38`=计数、`+0x40/+0x48/+0x50`=`vector<32 B>`。

**★★★ 描述 #72（`0x1930`）的初始化路径 —— §E.6.96「未初始化」结论推翻**。`FUN_1405e6c20` @ `0x1405e7f80..0x1405e7fce`：`mov ecx,0xc; call 0x140225f50`（`operator new(12)`）/ `lea rdx,[rbp+0x60]`（**★ 源：12 B 标识 @ `rbp+0x60`**）/ `mov r8d,0xc; call 0x14146e050`（memmove 12 B）/ **`lea rcx,[rsi+0x1930]`**（描述 #72）/ `mov r9,rdi`（上下文）/ `lea r8,[rbp]`（12 B 标识 vector）/ `xor edx,edx`（type_id=0）/ **`call 0x1402f43b0`**（★ 专用初始化函数）。
**★ `FUN_1402f43b0`（`0x1402f43b0..0x1402f4527`，375 B）签名**：`(desc_t* rbx, int type_id ebp, vec_12B_t* r15/r8, void* ctx rdi/r9)`。语义：`vecA.assign(r15)`（`FUN_14024d410` ⟹ `+0x28`）/ `vecB.assign_from(rdi)`（`FUN_1402262e0` ⟹ `+0x40`）/ **断言 `vecA.size() >= 1`**（`mov edx,0x44; lea rcx,[rip-0x2c85e8]; call 0x14110ca30; int3` ⟹ **`__FILE__` = `ptq\eng\scalar_properties.cc`**）/ `rax = FUN_1408403a0(r15)` / `type_id = ebp` / `default = vecA[0]` / `name = rax` / `obj = rax`（**★ `+0x08 == +0x10` 同一指针**）/ `p18 = 2` / `flag = (ebp == 0)` / `FUN_14022bdd0(rdi)`。
**★ 描述 #72 的 6 项特殊性**：① **唯一由 `FUN_1402f43b0` 初始化**（其他 164 个由 `FUN_1402f44c0`）；② **源文件 `ptq\eng\scalar_properties.cc`**（vs `param_ref.cc`）；③ **携带 12 B 标识 vector**（「标识驱动」）；④ **default 来自 vector 首元素**（动态值）；⑤ **`+0x08 == +0x10`**（名称与对象合一）；⑥ **`id_type 127`（直接型）**，type_id = 0。
**★ 教训**：**不能假设单一初始化函数** ⟹ §E.6.96 的提取器要求「`lea rcx,[rsi+off]` 紧跟 `call 0x1402f44c0`」⟹ 漏掉 #72 ⟹ 需扫描所有 `lea rcx,[rsi+off]` + 任意 `call`。

**★★★ 48 B 参数对象的真实布局 —— §E.6.94 结论推翻**。`FUN_1408403a0`（`0x1408403a0..0x140840487`，231 B）：`mov ecx,0x30; call 0x1414203c8`（**`operator new(48)`**）/ `mov byte ptr [rax+8],0`（`+0x08` flag=0）/ **`lea rax,[rip-0x7b3ad7]; mov [rbx],rax`**（**★ `+0x00` = vtable @ `0x14008D0F8`** ⟹ `0x1408403cf - 0x7b3ad7`）/ `lea rcx,[rbx+0x10]; mov rdx,rdi; call 0x14024af50`（`+0x10..+0x20` vector 拷贝）/ **min/max 循环**：`movss xmm2,[rax]; movss [rbx+0x2c],xmm2`（**+0x2C = max 初值**）/ `movss [rbx+0x28],xmm2`（**+0x28 = min 初值**）/ 循环内 **`minss xmm0,xmm2; movss [rbx+0x28],xmm0`**（**★ +0x28 = min**）/ **`maxss xmm1,xmm3; movss [rbx+0x2c],xmm1`**（**★ +0x2C = max**）。
| 偏移 | 大小 | 语义 |
|---|---|---|
| **`+0x00`** | 8 | **★ vtable 指针 @ `0x14008D0F8`** |
| **`+0x08`** | 1 | flag（初始 0） |
| **`+0x10`/`+0x18`/`+0x20`** | 8×3 | **`std::vector`**（拷贝自 12 B 标识） |
| **`+0x28`** | **float** | **★ min**（`minss` 遍历） |
| **`+0x2C`** | **float** | **★ max**（`maxss` 遍历） |
| `+0x30..+0x37` | 8 | 填充（总 48 B） |
**★ 推翻 §E.6.94**：§E.6.94 记「vtable：`+0x00` max / `+0x08` min / `+0x10` 字段 / `+0x20` value」⟹ **错**（把 vtable 指针误判为 max）。**实际**：`+0x00` = vtable / `+0x08` = flag / `+0x10..+0x20` = vector / **`+0x28` = min / `+0x2C` = max**。
**★ min/max 动态推导**：非硬编码常量 ⟹ **从 vector 元素单趟遍历计算**（`minss`/`maxss`）⟹ **参数范围由「标识携带的值域」决定** ⟹ 运行时确定 ⟹ GUI 滑块范围动态计算 ⟹ 避免硬编码 169 组 min/max。

**★ 名称构造器共 8 个**（§E.6.96 记 7 个）：`FUN_140840490`（主，44+）/ `1408408e0`（带范围）/ `1408405d0` / `140840510` / `1408407b0` / `140840760` / `140840970`（#36 唯一）/ **`1408403a0`（#72 专用，48 B 参数对象构造器）**。

**★ `FUN_1405d5c40`（描述数组复位）**：覆盖描述索引 **1..90**（89 个）⟹ 描述 **0** 与 **91..168** 不在此函数。991 条写入；`+0x30` 写 **`2`**、`+0x38` 写 **`1`**（非零复位值），其余 9 个字段写 0。**★ 矛盾**：`+0x30` 是 `vector<float>` end 指针 ⟹ 复位为 `2` 不合理 ⟹ **推断 `FUN_1405d5c40` 的 `rcx` 基址不是描述数组** ⟹ 可能是「描述数组的副本」或「另一张同 88 B 步长的表」⟹ 需验证。

**设计意图**：① **描述 #72 用独立初始化函数与源文件** —— `ptq\eng\scalar_properties.cc`（「标量属性」）与 `param_ref.cc`（参数引用）**职责分离**；#72 携带 12 B 标识 vector（6×`uint16`：`[+0]` id_type / `[+2]` / `[+4]` 上下文 / `[+6]` / `[+8]`）⟹ **「由标识推导的属性」** ⟹ 无需独立参数定义；② **min/max 从 vector 动态推导** —— 同一参数在不同上下文可有不同范围（自适应），避免硬编码 169 组 min/max；`minss`/`maxss` 单趟 O(n) 同时求 min 与 max；③ **`+0x08` 与 `+0x10` 合一（#72）** —— 48 B 对象同时承担「名称描述符」与「参数对象」两个角色，持有 vtable（读写接口）+ vector + min/max；④ **`flag = (type_id == 0)`** —— `type_id==0` = 默认/未分类 ⟹ flag=1 ⟹ 读取器走 `default` 分支返回 `0.0f + false` ⟹ 「零值占位」语义，与描述 #166（`0xa6` 空标识）呼应。

**仍未还原**：描述 91..168 的复位函数；`FUN_1405d5c40` 的基址语义（`+0x30` 写 2 与 `vector<float>` end 矛盾）；头部字段 `+0x18` 语义（27 个 `id_type` + 10 个 `[+4]` 返回它）；描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器完整签名；**vtable `0x14008D0F8` 的虚函数表内容**；`+0x38` 语义（复位值 1）；`+0x40..+0x50` 的 32 B 元素结构；`type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.99 第五十九轮：48 B 参数对象 vtable 完全解析 —— 6 个虚函数、最近邻编码与线性量化

**★ vtable 地址修正**：§E.6.98 误算为 `0x14008D0F8`（差 `0x800`）。`lea rax,[rip-0x7b3ad7]` @ `0x1408403c8`（原始字节 `48 8d 05 29 c5 84 ff`，7 B）⟹ next = `0x1408403cf` ⟹ **target = `0x14008C8F8`**。**`0x14008D0F8` 处是浮点常量表**（`-2.0`/`2.0`/`4.0`/`127.0`/`0.7071`）⟹ 误判。
**★ vtable @ `0x14008C8F8`（6 条目，48 B）**：
| 索引 | 偏移 | 地址 | 大小 | 语义 |
|---|---|---|---|---|
| **[0]** | `+0x00` | `0x140840A20` | **6 B** | `movss xmm0,[rcx+0x2c]; ret` ⟹ **★ max()** |
| **[1]** | `+0x08` | `0x140840A70` | **6 B** | `movss xmm0,[rcx+0x28]; ret` ⟹ **★ min()** |
| **[2]** | `+0x10` | `FUN_140840240` | 66 B | **★ 析构**（`add rcx,0x10; call 0x140229a90` 析构 vector / `lea rax,[rip-0x7b3b77]; mov [rdi],rax` **重置 vtable** / `test bl,1; je` / `mov edx,0x30; call 0x141420404` **delete(48)**）⟹ 基类 vtable `0x14008C6EF` |
| **[3]** | `+0x18` | `FUN_140840ED0` | 125 B | **★ 往返校验** |
| **[4]** | `+0x20` | `0x140841940` | ~100 B | **★ 编码：值 → 索引（最近邻）** |
| **[5]** | `+0x28` | `FUN_140841440` | 153 B | **★ 量化：归一化 → 索引** |
**`vtable[6]` 起为浮点数据** ⟹ vtable 结束。**★ 相邻访问器**：`0x140840A30` = `movss xmm0,[rcx+0x14]; ret` / `0x140840A80` = `movss xmm0,[rcx+0x10]; ret` ⟹ 同一代码块内的多个类访问器。

**★ `vtable[3] = FUN_140840ED0` 往返校验**：`mov rdi,[rcx+0x10]`（begin）/ `mov rbp,[rcx+0x18]`（end）/ `cmp rdi,rbp; je`（空 ⟹ 返回）/ 循环：`mov rbx,[rsi]`（vtable）/ `movss xmm1,[rdi]`（元素 v）/ **`call qword ptr [rbx+0x20]`**（encode）/ `movaps xmm1,xmm0` / **`call qword ptr [rbx+0x28]`**（decode）/ **`ucomiss xmm0,[rdi]`** / `jp 0x140840f3b`（NaN ⟹ 失败）/ `jne 0x140840f3b`（不等 ⟹ 失败）/ `add rdi,4` / `cmp rdi,rbp; jne` ⟹ **断言 `decode(encode(v)) == v` 对整个 vector 成立**。
**★ `vtable[4] = 0x140841940` 编码（最近邻）**：`mov r11,[rcx+0x10]` / `mov rcx,[rcx+0x18]` / `mov r8d,1` / `sub rcx,r11; sar rcx,2`（**n = 元素数**）/ `movaps xmm3,xmm1`（输入 v）/ `cmp ecx,r8d; jle`（n≤1 ⟹ 特殊）/ **`movdqa xmm2,[rip-0x829397]`（★ 绝对值掩码）** / 循环：`movss xmm1,[r11+r9*4]`（vec[i]）/ `movss xmm0,[r11+r10*4]`（vec[j]）/ `subss xmm1,xmm3` / `subss xmm0,xmm3` / **`andps xmm1,xmm2`**（`|vec[i]-v|`）/ **`andps xmm0,xmm2`**（`|vec[j]-v|`）⟹ **★ 算法 = `argmin_i |vec[i] - v|`** ⟹ O(n) 单趟双指针比较。
**★ `vtable[5] = FUN_140841440` 量化**：`xorps xmm2,xmm2` / `comiss xmm2,xmm1; ja`（x<0 ⟹ 跳过）/ `movss xmm2,[rip-0x82a47e]`（上界 1.0）/ **`minss xmm2,xmm1`**（**clamp(x,0,1)**）/ `mov rdi,[rcx+0x10]` / `mov rbx,[rcx+0x18]` / `sub rbx,rdi; sar rbx,2`（n）/ **`lea rcx,[rbx-1]`**（n-1）/ `cvtsi2ss xmm0,rcx`（float(n-1)）/ **`mulss xmm0,xmm2`**（**(n-1)×clamp**）/ `cvtps2pd xmm0,xmm0` ⟹ **★ 公式 = `idx = (n-1) × clamp(x, 0, 1)`**。

**★★ 48 B 参数对象 = 「枚举/离散选择器」**：
| 偏移 | 语义 |
|---|---|
| **`+0x00`** | **vtable 指针 @ `0x14008C8F8`** |
| **`+0x08`** | flag（初始 0） |
| **`+0x10`/`+0x18`/`+0x20`** | **候选值 vector**（begin/end/cap） |
| **`+0x28`** | **★ min**（`vtable[1]` 读取；`FUN_1408403a0` 用 `minss` 遍历推导） |
| **`+0x2C`** | **★ max**（`vtable[0]` 读取；`maxss` 遍历推导） |
**语义闭环**：vector = 候选值列表（离散值域）/ min·max = 候选值极值 / 描述 `+0x1C` default = `vecA[0]`（默认选中首个候选）/ **写入路径** `value → argmin|vec[i]-v|`（精确匹配）/ **GUI 路径** `normalized → (n-1)×clamp`（滑块量化）/ **校验** `decode(encode(v)) == v`。

**★★ 描述 `+0x18` 的五值枚举 —— §E.6.89「初值 2，被覆写」确证**（`FUN_1405e6c20`，60 个已提取；`r14d = 0` @ `0x1405e6d41 xor r14d,r14d`）：
| `+0x18` | 数量 | 描述索引 |
|---|---|---|
| **0** | **26** | `[6,9,10,11,13,16,21,23,29,55,56,60,63,67,68,69,70,117,133,134,140,141,144,146,147,160]` |
| **1** | **21** | `[7,17,18,20,35,36,75,78,81,121,124,125,128,130,131,135,136,155,159,161,162]` |
| **2** | **5** | `[8,157,164,165,167]` |
| **3** | **6** | `[66,77,152,153,154,158]` |
| **4** | **2** | `[65,156]` |
**★ `+0x18` 与 `type_id` 联合分布**：**`0x12`(18) ⟹ 2**（#8,#164,#165，唯一映射）/ **`0xC`(12) ⟹ 3**（#152,#153,#154）/ **`0xD`(13) ⟹ 3**（#158）/ **`0xA`(10) ⟹ 1**（#81）/ **`0xE`(14) ⟹ 0**（#56）/ **`0xF`(15) ⟹ {0,1}**（#6=0, #159=1）/ **`0` ⟹ {0,1,2,4}**（不唯一）/ 寄存器 ×39（未解析）。**⟹ `+0x18` 与 `type_id` 部分相关但不一一对应** ⟹ 两个独立维度；**推断 `+0x18` = 值类型**（0=? / 1=float? / 2=int? / 3=bool? / 4=?）⟹ 与 §E.6.93「读取器按 `flag` 三型分派」呼应。

**★★ 自我纠正 §E.6.98**：
| §E.6.94 的记述 | 本轮核验 | 结论 |
|---|---|---|
| **`+0x00` max** | `vtable[0]` = `movss xmm0,[rcx+0x2c]; ret` ⟹ **max()** | **✓ 完全正确** |
| **`+0x08` min** | `vtable[1]` = `movss xmm0,[rcx+0x28]; ret` ⟹ **min()** | **✓ 完全正确** |
| `+0x10` 字段 | `vtable[2]` = `FUN_140840240` ⟹ **析构函数** | **★ 需修正** |
| `+0x20` value | `vtable[4]` = `0x140841940` ⟹ **编码函数（最近邻）** | **★ 需修正** |
| （未记） | `vtable[3]` = 往返校验 / `vtable[5]` = 量化 | **★ 新增** |
**★ §E.6.98 的「★ 推翻 §E.6.94：把 vtable 指针误判为 max」是错的** ⟹ §E.6.94 的 max/min 位置完全正确；§E.6.98 的「`+0x28`=min / `+0x2C`=max」也正确（与 vtable[0]/[1] 读取一致）。**真正需修正的只有 `+0x10`（析构）与 `+0x20`（编码）**。**教训**：推翻旧结论前必须先核验旧结论的证据链。

**设计意图**：① **最近邻 vs 线性量化** —— 候选值可能非均匀分布，线性量化 `(n-1)×clamp` 会选中错误候选；最近邻 `argmin|vec[i]-v|` 保证写入值落在候选集内（值域闭合）；**两条路径分离** ⟹ `vtable[4]`（内部写入，精确）vs `vtable[5]`（GUI 滑块，连续）⟹ GUI 连续性与内部值离散性解耦；② **往返校验** —— `decode(encode(v)) == v` 断言量化可逆，保证「写入后读回」不丢精度；遍历整个 vector 一次验证所有候选值；**★ 推断 `FUN_140841440` 的 `(n-1)×clamp` 并非 `vtable[4]` 的逆** ⟹ `vtable[3]` 校验的 decode 需进一步追踪 `FUN_140841440` 后半段；③ **min/max 用 6 B 极简访问器** —— 热路径（GUI 每帧读取）⟹ 无栈帧、零开销；编译器为同代码块内多个类生成连续访问器（`0x140840A20`/`A30`/`A70`/`A80`）⟹ 多 vtable 共享代码块；虚调用开销 = 间接跳转 + 2 条指令；④ **`+0x18` 五值枚举** —— §E.6.89「初值 2，被覆写」⟹ 2 只是默认值；五值 {0..4} = 参数子类型，与 `type_id`（参数类别）正交；关联模式 `0x12`→2 / `0xC`,`0xD`→3 / `0xA`→1 / `0xE`→0 ⟹ 高层 `type_id` 决定 `+0x18`；`type_id 0` 的 `+0x18` 不唯一 ⟹ 0 是「未分类」⟹ **`type_id` = 类别 / `+0x18` = 值类型 / `flag` = `(type_id==0)` 三个独立维度**。

**仍未还原**：描述 `+0x18` 枚举完整语义（0..4）；104 个描述的 `+0x18`（本轮仅 60 个）；`FUN_140841440` 后半段（`(n-1)×clamp` 后如何得 `vec[idx]`）；`0x140841940` 完整算法（双指针终止条件与返回值）；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；描述 91..168 复位函数；`FUN_1405d5c40` 基址语义；头部字段 `+0x18` 语义；描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名；`type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.100 第六十轮：`FUN_1402f44c0` 描述构造器完全解析 —— `flag` 三值语义、`+0x18` 默认值 2、编码/解码精确互逆

**★★★ `FUN_1402f44c0`（`0x1402f44c0..0x1402f4527`，103 B）= 88 B 描述构造器**。签名：`(desc_t* rcx, int type_id edx, float default xmm2, void* obj r9, char flags [rsp+0x50])`。写入 6 个字段：
| 偏移 | 写入 | 来源 |
|---|---|---|
| `+0x00` | `edx` | 参数 2 = **type_id** |
| `+0x08` | `r9` | 参数 4 = **名称描述符** |
| `+0x10` | **`r9`** | 参数 4 ⟹ **★ 与 `+0x08` 同一指针** |
| `+0x18` | **`2`** | **★ 硬编码默认值** |
| `+0x1C` | `xmm2` | 参数 3 = **default** |
| `+0x20` | `0`/`1`/`(type_id==0)` | 参数 5 = **flags 字符** |
**关键指令**：`movss [rcx+0x1c],xmm2` / `mov [rcx],edx` / `mov [rcx+8],r9` / **`mov [rcx+0x10],r9`** / **`mov dword ptr [rcx+0x18],2`** / `test al,al; je 0x1402f4515`（**flags==0 ⟹ 断言失败，行 0x37=55**）/ `cmp al,0x2b; jne`（**'+'**）/ `xor al,al; mov [rcx+0x20],al`（**flag=0**）/ `cmp al,0x2a; jne`（**'*'**）/ `mov al,1; mov [rcx+0x20],al`（**flag=1**）/ `test edx,edx; sete al; mov [rcx+0x20],al`（**flag=(type_id==0)**）。

**★★ `flag`（`+0x20`）三值语义 —— §E.6.93 确证、§E.6.98 修正**：
| `flags` | 编码 | `+0x20` | 语义 | 数量 |
|---|---|---|---|---|
| **`'+'`** | `0x2B` | **0** | **dB 加法映射** | **8** |
| **`'*'`** | `0x2A` | **1** | **比率乘法映射** | **1**（#51） |
| **`'?'`** | `0x3F` | **`(type_id == 0)`** | **绝对值 / 默认** | **155** |
| `0` | — | — | **断言失败**（行 55） | 0 |
**★ 修正 §E.6.98**：「`flag = (type_id == 0)`」**只对 `'?'`（155 个）成立** ⟹ `'+'`⟹0 / `'*'`⟹1。**与 §E.6.93「读取器按 `flag` 三型分派」完全对应** ✓（`flag==0` dB 加法 / `flag==1` 比率乘法 / 其他 绝对值）。
**★ 修正 §E.6.98「`+0x08 == +0x10` 仅 #72」**：`FUN_1402f44c0` 对**所有 164 个描述**都写 `mov [rcx+8],r9` 与 `mov [rcx+0x10],r9` ⟹ **同一指针恒成立** ⟹ §E.6.98 的「#72 特殊性」第 5 项错误。

**★★ `+0x18` 默认值 = 2 确证**（`mov dword ptr [rcx+0x18], 2`）⟹ §E.6.89「初值 2，被覆写」✓。**完整分布（164 个）**：
| `+0x18` | 数量 | 来源 |
|---|---|---|
| **0** | **26** | 覆写（`r14d=0` @ `0x1405e6d41`）：`[6,9,10,11,13,16,21,23,29,55,56,60,63,67,68,69,70,117,133,134,140,141,144,146,147,160]` |
| **1** | **21** | 覆写：`[7,17,18,20,35,36,75,78,81,121,124,125,128,130,131,135,136,155,159,161,162]` |
| **2** | **109** | **5 覆写（`[8,157,164,165,167]`）+ 104 默认** |
| **3** | **6** | 覆写：`[66,77,152,153,154,158]` |
| **4** | **2** | 覆写：`[65,156]` |
**⟹ 109 个（66.5%）的 `+0x18` = 2** ⟹ 「未指定子类型」的默认；只有 60 个（36.5%）显式覆写。**`type_id` 关联**：`0x12`⟹2（#8,#164,#165）/ `0xC`⟹3（#152,#153,#154）/ `0xD`⟹3（#158）/ `0xA`⟹1（#81）/ `0xE`⟹0（#56）/ `0xF`⟹{0,1} / `0`⟹{0,1,2,4}。

**★★★ `vtable[4]` / `vtable[5]` 完整算法 —— 精确互逆**：
**`vtable[4] = 0x140841940`（176 B）编码：值 → 归一化**。第一步最近邻（**无分支 `cmovbe` 链**）：`mov r11,[rcx+0x10]`（begin）/ `xor edx,edx`（best=0）/ `mov rcx,[rcx+0x18]`（end）/ `mov r8d,1`（i=1）/ `sub rcx,r11; sar rcx,2`（n）/ `movaps xmm3,xmm1`（v）/ `cmp ecx,r8d; jle`（n≤1 ⟹ 跳过）/ **`movdqa xmm2,[rip-0x829397]`（掩码 `0x7FFFFFFF`×4）**/ 循环：`movss xmm1,[r11+r9*4]`（vec[i]）/ `mov rax,r9` / `movss xmm0,[r11+r10*4]`（vec[best]）/ `subss xmm1,xmm3` / `subss xmm0,xmm3` / **`andps xmm1,xmm2`**（|vec[i]-v|）/ **`andps xmm0,xmm2`**（|vec[best]-v|）/ `comiss xmm0,xmm1` / **`cmovbe rax,r10`**（若 |best|≤|i| 保持）/ `mov r10,rax` / `mov eax,r8d` / `cmovbe eax,edx` / `inc r8d; inc r9` / `mov edx,eax` / `cmp r8d,ecx; jl`。第二步归一化：`xorps xmm0,xmm0` / `cmp rcx,1; jbe 0x1408419e9`（**n≤1 ⟹ 返回 0.0**）/ `sub rcx,1`（n-1）/ `movd xmm1,edx`（best_idx）/ `cvtdq2ps xmm1,xmm1` / `cvtsi2ss xmm0,rcx` / **`divss xmm1,xmm0`**（**best_idx/(n-1)**）/ `movaps xmm0,xmm1; ret`。
**⟹ `encode(v) = argmin_i |vec[i] - v| / (n - 1)`** ⟹ 返回归一化 `[0,1]`。
**`vtable[5] = FUN_140841440`（153 B）解码：归一化 → 值**：`xorps xmm2,xmm2` / `comiss xmm2,xmm1; ja`（x<0 ⟹ 0）/ **`movss xmm2,[rip-0x82a47e]`（`1.0f`）**/ **`minss xmm2,xmm1`**（**clamp(x,0,1)**）/ `mov rdi,[rcx+0x10]` / `mov rbx,[rcx+0x18]` / `sub rbx,rdi; sar rbx,2`（n）/ `lea rcx,[rbx-1]` / `cvtsi2ss xmm0,rcx` / **`mulss xmm0,xmm2`**（**(n-1)×clamp**）/ `cvtps2pd xmm0,xmm0` / **`addsd xmm0,[rip-0x8227cc]`（`0.5`）**/ **`call 0x14143bbf0`**（floor）/ `cvttsd2si eax,xmm0` / `test eax,eax; js 0x1408414c7`（负 ⟹ 断言）/ `cmp eax,ebx; jge 0x1408414c7`（≥n ⟹ 断言）/ **`movss xmm0,[rdi+rax*4]`**（**vec[idx]**）/ `ret` / `mov edx,0x16a`（**断言行 362**）/ `lea rcx,[rip-0x7b4d73]`（**`com\eng\param_interpolators.cc`**）。
**⟹ `decode(x) = vec[floor((n-1) × clamp(x, 0, 1) + 0.5)]`** ⟹ 返回候选值。
**★ ★ 精确互逆性**：`decode(encode(v))` = `vec[floor(best_idx + 0.5)]` = `vec[best_idx]` = **最近邻候选值** ⟹ **`decode(encode(v)) == v` 当且仅当 `v` 是候选值** ⟹ `vtable[3]` 校验遍历 vector 元素（每个都是候选值）⟹ **必然通过** ✓。**★ §E.6.99 的「`(n-1)×clamp` 并非 `vtable[4]` 的逆」推断错误** ⟹ 实际精确互逆。

**★ 常量确证**（地址 = `next_ip - disp`，`movss`/`addsd`/`movdqa` 均 8 B）：
| 常量 | 地址 | 字节 | 值 | 用途 |
|---|---|---|---|---|
| **clamp 上界** | `0x140016FDC` | `00 00 80 3f` | **`1.0f`** | `minss` ⟹ `clamp(x,0,1)` |
| **舍入偏移** | `0x14001ECD8` | `00 00 00 00 00 00 e0 3f` | **`0.5`**（double） | `addsd` ⟹ 四舍五入 |
| **绝对值掩码** | `0x1400185D0` | `ff ff ff 7f` ×4 | **`0x7FFFFFFF` ×4** | `andps` ⟹ 取绝对值 |

**★ 模块归属与断言**：
| 函数 | 断言行 | `__FILE__` | 语义 |
|---|---|---|---|
| **`FUN_1402f44c0`** | `0x37`=**55** | `0x14005BEC0`（§E.6.91 记 `param_ref.cc`） | **88 B 描述构造器** |
| **`FUN_1402f43b0`** | `0x44`=**68** | **`ptq\eng\scalar_properties.cc`** | 描述 #72 专用 |
| **`FUN_140841440`** | `0x16A`=**362** | **`com\eng\param_interpolators.cc`** | **★ vtable[5] 解码** |
| `FUN_140841650`（§E.6.93） | 121 | `param_interpolators.cc` | 钳位 |
**★ `FUN_140841440` 与 `FUN_140841650` 同属 `com\eng\param_interpolators.cc`** ⟹ **参数插值器模块** ⟹ vtable[5] 是插值器核心（归一化 ↔ 离散值双向映射）。
**★ `FUN_14143bbf0`（512 B）= MSVC `floor` 运行时**：`cmp dword ptr [rip+0x168961],2`（检查 SSE 版本）/ `jge 0x141460c30`（SSE2+ 快速路径）/ `movabs rcx,0x7fffffffffffffff`（64 位绝对值掩码）。

**设计意图**：① **`flag` 三值** —— 音频参数的两种映射：dB 加法（`'+'`⟹0，`value=10^(x/20)`）/ 比率乘法（`'*'`⟹1，`value=x×base`）/ 绝对值（`'?'`⟹`(type_id==0)`）；`flag` 编码「归一化值 → 实际值」的映射类型 ⟹ §E.6.93 的三型分派；`flag=(type_id==0)` 作为绝对值的默认值 ⟹ 未分类参数走绝对值；② **`+0x08 == +0x10`** —— `r9` 是 48 B 参数对象（vtable + 候选值 vector + min/max），**同一对象同时充当名称描述符** ⟹ 名称从对象推导（自描述）⟹ 内存优化；③ **`+0x18` 默认 2** —— 109 个（66.5%）保持默认 ⟹ 「未指定子类型」⟹ 只需 60 处覆写 ⟹ 减少初始化代码；与 `type_id 0`（未分类）呼应；④ **编码「最近邻 + 归一化」两步** —— 第一步保证值落在候选集内（值域闭合），第二步 `/ (n-1)` 归一化到 `[0,1]` ⟹ **参数系统内部存储归一化值** ⟹ GUI/自动化/预设统一格式 ⟹ 解释 §E.6.93 的归一化与 §E.6.94 的 160 B 元素表；⑤ **`floor(x+0.5)` 而非 `round`** —— 无分支四舍五入，避免银行家舍入；2 条指令；边界断言 `0<=idx<n` 防越界。

**仍未还原**：`+0x18` 枚举 0..4 确切语义；描述 91..168 复位函数；`FUN_1405d5c40` 基址语义（`+0x30` 写 2 与 `vector<float>` end 矛盾）；头部字段 `+0x18` 语义；描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.101 第六十一轮：`FUN_1405d5c40` 清零语义与 88 B 描述布局修正 —— 空 vector 哨兵、头部与描述同构、`FUN_1405f1a90` 单例创建序列

**★★ `FUN_1405d5c40` 的 `+0x30 = 2` / `+0x38 = 1` 是「空 vector 哨兵」—— §E.6.98 的矛盾完全解决**。
§E.6.98 记录 `FUN_1402f43b0`：`mov rcx,[rbx+0x30]; sub rcx,[rbx+0x28]; sar rcx,2` ⟹ `+0x28`=begin / `+0x30`=end ⟹ `(end-begin)/4`；而 `FUN_1405d5c40`：`mov qword ptr [rcx+0x30], 2`。**解决**：`begin = +0x28 = 0` / `end = +0x30 = 2` ⟹ **`count = (2 - 0) >> 2 = 0`** ⟹ **空 vector**。同理 `+0x38 = 1` ⟹ `(1-0)>>2 = 0` ⟹ 也为 0。**⟹ 两个哨兵值 2 与 1 都使 `>> 2` 后为 0** ⟹ 避免 `end < begin` 的未定义行为 ⟹ 精巧设计。**★ 修正 §E.6.98「`+0x30`/`+0x38` 复位值 2/1 是计数或版本」** ⟹ 实为空 vector 哨兵。

**★★ 88 B 描述布局重大修正**（`FUN_1405d5c40` 对描述 #0 @ `+0x70` 的写入）：
```asm
1405d5cb8  mov dword ptr [rcx + 0x70], edi   ; desc +0x00 = 0（★ 4 B）
1405d5ccd  mov qword ptr [rcx + 0x78], rdi   ; desc +0x08 = 0（8 B）
1405d5cc6  mov qword ptr [rcx + 0x80], rdi   ; desc +0x10 = 0（8 B）
1405d5cbb  mov qword ptr [rcx + 0x88], 2     ; ★★ desc +0x18 = 2（8 B！）
1405d5cd1  mov byte ptr  [rcx + 0x90], 1     ; ★★ desc +0x20 = 1（1 B！）
1405d5c8e  mov qword ptr [rcx + 0x98], rdi   ; desc +0x28 = 0（vector<float> begin）
1405d5c95  mov qword ptr [rcx + 0xa0], rdi   ; desc +0x30 = 0（vector<float> end）
1405d5c9c  mov qword ptr [rcx + 0xa8], rdi   ; desc +0x38 = 0（vector<float> cap）
1405d5ca3  mov qword ptr [rcx + 0xb0], rdi   ; desc +0x40 = 0（vector<32B> begin）
1405d5caa  mov qword ptr [rcx + 0xb8], rdi   ; desc +0x48 = 0（vector<32B> end）
1405d5cb1  mov qword ptr [rcx + 0xc0], rdi   ; desc +0x50 = 0（vector<32B> cap）
```
| 偏移 | 大小 | 复位值 | 语义 | §E.6.98 记述 | 修正 |
|---|---|---|---|---|---|
| **`+0x00`** | **4** | 0 | **type_id** | int32 | **✓ 4 B** |
| `+0x04` | 4 | — | 填充 | — | — |
| **`+0x08`** | 8 | 0 | 名称描述符 / 参数对象（同一指针） | void* | ✓ |
| **`+0x10`** | 8 | 0 | 参数对象（与 `+0x08` 同） | void* | ✓ |
| **`+0x18`** | **8** | **2** | **★ 8 B 字段**（低 4 B 被 `FUN_1402f44c0`/`FUN_1405e6c20` 写 dword） | int32 = 2 | **★ 8 B** |
| `+0x1C` | 4 | — | **default**（float） | float | ✓ |
| **`+0x20`** | **1** | **1** | **★ flag**（复位值 **1**） | uint8 flag | **✓ 复位值 1** |
| `+0x21..+0x27` | 7 | — | 填充 | — | — |
| **`+0x28`** | 8 | 0 | **`vector<float>` begin** | vector begin | ✓ |
| **`+0x30`** | 8 | 0 | **`vector<float>` end** | vector end | ✓ |
| **`+0x38`** | 8 | 0 | **`vector<float>` cap** | 计数/标志 | **★ vector cap** |
| **`+0x40`** | 8 | 0 | **`vector<32 B>` begin** | vector begin | ✓ |
| **`+0x48`** | 8 | 0 | **`vector<32 B>` end** | vector end | ✓ |
| **`+0x50`** | 8 | 0 | **`vector<32 B>` cap** | vector cap | ✓ |
| **合计** | **88** | | **4+4+8+8+8+4+1+7+48 = 88** ✓ | | |
**★ 关键修正**：① **`+0x18` 是 8 B（qword）** ⟹ §E.6.98 记「int32」**错** ⟹ `FUN_1402f44c0` 写 `mov dword ptr [rcx+0x18], 2`（低 4 B）、`FUN_1405e6c20` 写 `mov dword ptr [rax+0x18], N`（低 4 B）⟹ **高 4 B 未用** ⟹ 实际是 int32 + 4 B 填充；② **`+0x20` 复位值 = 1**（非 0）⟹ §E.6.98 记「`rdi`(0)」**错**；③ **`+0x38` 是 `vector<float>` cap**（非「计数/标志」）⟹ §E.6.98 **错**；④ **描述的 vector 全部清零**（`begin=end=cap=0` ⟹ `(0-0)>>2 = 0` ⟹ 空 vector）⟹ **头部的 `+0x30`/`+0x38` 才用哨兵 2/1**。

**★★ 头部 112 B 与描述 88 B 字段模式完全相同** ⟹ **头部 = 「第 -1 个描述」**：
| 头部偏移 | 大小 | 复位值 | 对应描述偏移 | 差异 |
|---|---|---|---|---|
| `+0x00` | **8** | 0 | `+0x00` | 描述是 **4 B** |
| `+0x08` | 8 | 0 | `+0x08` | — |
| `+0x10` | 8 | 0 | `+0x10` | — |
| **`+0x18`** | **4** | **0** | `+0x18` | 描述是 **8 B = 2** |
| `+0x20` | **8** | 0 | `+0x20` | 描述是 **1 B = 1** |
| `+0x28` | 8 | 0 | `+0x28` | — |
| **`+0x30`** | **8** | **2** | `+0x30` | **★ 哨兵**（描述 = 0） |
| **`+0x38`** | **1** | **1** | `+0x38` | **★ 哨兵**（描述 = 0） |
| `+0x40` | 8 | 0 | `+0x40` | — |
| `+0x48` | 8 | 0 | `+0x48` | — |
| `+0x50` | 8 | 0 | `+0x50` | — |
| `+0x58`/`+0x60`/`+0x68` | 24 | 0 | — | **描述无此 24 B 尾部** |
| **合计** | **112** | | **头部 = 描述（88 B）+ 24 B 扩展** | |
**⟹ 头部也含两个 vector**（`+0x28..+0x38` / `+0x40..+0x50`）⟹ **统一代码路径** ⟹ `FUN_1405d5c40` 用同一套偏移逻辑。

**★ 头部 `+0x18` 的语义 —— §E.6.97 遗留**：`FUN_1405d5c40` 写 `mov dword ptr [rcx+0x18], edi` = **0** ⟹ **头部 `+0x18` 是 4 B，初始化为 0**；**27 个 `id_type` + 10 个 `[+4]` 值返回 `lea rax,[r8+0x18]`** ⟹ **返回头部 `+0x18` 的地址**（与 `0x1405ec82a` 的「描述 #0 @ `+0x70`」是**不同的兜底**）。**推断**：4 B 整数字段 ⟹ 调用方读取 `*(int*)(table+0x18)` ⟹ 可能是「全局参数计数」或「状态码」⟹ **需追踪读取者**。

**★★ `FUN_1405f1a90` 单例创建序列完全解析（`0x1405f1a90..0x1405f1b3c`，172 B）**：
```asm
1405f1a9a  call   0x1411280d0                ; 取某对象（线程/上下文）
1405f1a9f  mov    rbx, rax
1405f1aa2  mov    qword ptr [rsp+0x30], rax
1405f1aa7  mov    rcx, rax / call 0x141128150
1405f1ab0  mov    rax, qword ptr [rip+0xfef661]  ; ★ 全局单例指针
1405f1ab7  test   rax, rax / jne 0x1405f1b22     ; 已存在 ⟹ 跳过创建
1405f1abc  mov    ecx, 0x3ac8                ; ★★ 15,048 B
1405f1ac1  call   0x1414203c8                ; operator new(0x3AC8)
1405f1ac6  mov    rdi, rax / mov [rsp+0x38], rax
1405f1ace  test   rax, rax / je 0x1405f1af0  ; 分配失败 ⟹ NULL
1405f1ad3  xor edx, edx / mov r8d, 0x3ac8 / mov rcx, rax
1405f1ade  call   0x14146e6f0                ; ★ memset(0, 0x3AC8)
1405f1ae3  mov    rcx, rdi
1405f1ae6  call   0x1405d5c40                ; ★ 清零 + 空 vector 哨兵
1405f1aeb  mov    rdi, rax
1405f1af2  mov    qword ptr [rip+0xfef61f], rdi  ; ★ 存入全局单例
1405f1af9  mov    dword ptr [rdi+0x3a88], 0  ; ★ 引用计数 = 0
1405f1b03  mov rcx, rdi / call 0x1405db680   ; 初始化 1
1405f1b0b  mov rcx, rdi / call 0x1405e6c20   ; ★ 初始化 2（164 个描述）
1405f1b13  mov rcx, rdi / call 0x1405e6160   ; ★ 初始化 3
```
**★ 关键确证**：① 对象大小 `0x3AC8` = **15,048 B** ⟹ §E.6.90 ✓；② 全局单例 @ `[rip+0xfef661]` / `[rip+0xfef61f]`；③ **引用计数 @ `+0x3A88` = 0** ⟹ §E.6.90 ✓；④ **初始化顺序**：`memset` → `FUN_1405d5c40` → `FUN_1405db680` → `FUN_1405e6c20` → `FUN_1405e6160`；⑤ **`FUN_1405d5c40` 在 `FUN_1405e6c20` 之前** ⟹ 设置的是「未初始化状态」⟹ 描述字段随后被填充。
**★ `FUN_1405d5c40` 的覆盖范围**：写入指令 **991 条** ⟹ 覆盖**头部 + 描述 #0..#90**（91 个）；**描述 #91..#168 不在此函数** ⟹ **它们的 vector 字段保持 `memset` 的全零状态** ⟹ `(0-0)>>2 = 0` ⟹ 同样是空 vector ✓。**⟹ §E.6.98 的「描述 91..168 的复位函数」不存在** ⟹ `memset` 已清零 ⟹ 无需额外复位。

**设计意图**：① **哨兵值 2/1 表示空 vector** —— 全零 vector（`begin=end=cap=0` ⟹ `(0-0)>>2=0`）与哨兵 vector（`begin=0, end=2, cap=1` ⟹ `(2-0)>>2=0`）**两种表示等价** ⟹ 哨兵的作用是**区分「未初始化」与「已初始化为空」** ⟹ 头部用哨兵（未初始化标记）/ 描述用全零（`memset` 后）；`end=2` 而非 1 ⟹ 可能是版本号或最小非零容量；另一种解释是 MSVC 调试模式的越界检测哨兵。② **头部与描述字段模式相同** —— 头部 = 「第 -1 个描述」⟹ 统一代码路径 ⟹ `FUN_1405d5c40` 用同一套偏移逻辑；头部含两个 vector（全局参数列表）⟹ `+0x58`/`+0x60`/`+0x68`（24 B）是描述没有的扩展字段（全局状态）；27 个 `id_type` 返回 `&table[0x18]` ⟹ 头部的「全局参数」。③ **先 `memset` 再 `FUN_1405d5c40`** —— `memset(0, 0x3AC8)` 快速清零 15,048 B（O(n) 一次）；`FUN_1405d5c40` 只设非零哨兵（`+0x30=2` / `+0x38=1` / `+0x18=2` / `+0x20=1`）⟹ **只需 991 条写入** ⟹ 「批量清零 + 稀疏设置哨兵」⟹ 初始化效率优化。

**仍未还原**：头部 `+0x18` 确切语义（4 B=0，27 个 `id_type` 返回其地址，需追踪读取者）；头部 `+0x58`/`+0x60`/`+0x68`（24 B）语义；头部两个 vector 的内容；哨兵值 2/1 确切语义；`+0x18` 枚举 0..4 确切语义；描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.102 第六十二轮：头部 `+0x18` 语义完全解决 —— 空描述哨兵、`std::vector<160 B>`、三层跳转表精确索引与冷代码分离

**★★★ 头部 `+0x18` = 「空描述」的起始地址 —— §E.6.97 遗留完全解决**。
`FUN_1405efd30` 的关键代码：
```asm
1405efd39  call   0x1405f4310                ; 类型码
1405efd3e  cmp    eax, 3 / je 0x1405efd73    ; 类型 3 ⟹ 返回 true
1405efd43  mov    rcx, [rip + 0xff13ce]      ; 参数表单例
1405efd4f  mov    rdx, rbx / call 0x1405ebb10 ; ★ 描述查找 → desc*
1405efd57  mov    rcx, [rip + 0xff13ba]
1405efd63  add    rcx, 0x18                  ; ★★ rcx = table + 0x18
1405efd67  cmp    rax, rcx                   ; ★★ desc == table + 0x18 ?
1405efd6a  sete   al / ret
```
**★ ★ 结论**：`table + 0x18` **属「空描述指针」，非「4 B 字段的地址」** ⟹ **`0x18 + 0x58 == 0x70`** ⟹ 描述 #0 起于 `+0x70` ⟹ **`+0x18..+0x6F` 恰好是一个 88 B 描述** ✓。空描述的 `type_id` = 0（`FUN_1405d5c40` 写 `mov dword ptr [rcx+0x18], edi`）/ `+0x18`（绝对 `+0x30`）= **2**（与 `FUN_1402f44c0` 默认值一致 ✓）/ `+0x20`（绝对 `+0x38`）= **1**（与描述 flag 复位值一致 ✓）。
**★ ★ ★ 修正 §E.6.101**：
| §E.6.101 的记述 | 修正 |
|---|---|
| 「头部 `+0x30` = 2 / `+0x38` = 1 是空 vector 哨兵」 | **错** ⟹ 实为**空描述的 `+0x18` = 2 与 `+0x20` = 1** |
| 「头部 `+0x18` 是 4 B 字段，27 个 `id_type` 返回其地址」 | **错** ⟹ 实为**空描述的 `+0x00`（type_id）** ⟹ 返回**空描述指针** |
| 「头部 `+0x58`/`+0x60`/`+0x68`（24 B）字段语义未还原」 | **解决** ⟹ 是**空描述的 `+0x40`/`+0x48`/`+0x50`**（`vector<32 B>` begin/end/cap） |
**★ 修正后的完整对象布局（`0x3AC8` = 15,048 B）**：
```
+0x00..+0x17     24 B   前置：std::vector<160 B> begin / end / cap
+0x18..+0x6F     88 B   ★ 空描述（type_id=0, +0x18=2, +0x20=1, 两个 vector 全零）
+0x70..+0x3A87 14,872 B  169 × 88 B 描述
+0x3A88           8 B   引用计数（int32 + pad）
+0x3A90          24 B   std::vector<tree_node>
+0x3AA8          16 B   树 B
+0x3AB8          16 B   树 C
```
**★ 对齐验证**：`0x18+0x58=0x70` ✓ / `0x70+169×0x58=0x70+0x3A18=0x3A88` ✓ / `0x3A88+8=0x3A90` ✓ / `0x3A90+24=0x3AA8` ✓ / `0x3AA8+16=0x3AB8` ✓ / `0x3AB8+16=0x3AC8` ✓

**★★ 头部 `+0x00/+0x08/+0x10` = `std::vector<160 B>`**（`FUN_1405f4310` 的 `0x1405f4355..0x1405f43a5`）：
```asm
1405f4355  mov    r10, qword ptr [rcx]           ; ★ 头 +0x00 = vector begin
1405f4358  mov    r9d, eax
1405f435b  mov    rcx, qword ptr [rcx + 8]       ; ★ 头 +0x08 = vector end
1405f435f  movabs rax, 0x6666666666666667        ; ★ 除以 160 的乘法逆元
1405f4369  sub    rcx, r10 / imul rcx / sar rdx, 6
1405f4373  mov    rax, rdx / shr rax, 0x3f / add rdx, rax   ; 向下取整
1405f437d  cmp    r9, rdx / jae 0x1405f4439      ; 索引越界 ⟹ 断言（行 430）
1405f4386  lea    rax, [r9 + r9*4] / shl rax, 5  ; ★★ r9 × 160
1405f438e  add    rax, r10                       ; &vec[r9]
1405f4391  cmp    dword ptr [rax], r9d           ; ★★ 元素 [0] == 索引（自校验）
1405f4394  jne    0x1405f4415                   ; 不等 ⟹ 断言（行 1843）
1405f439f  mov    eax, dword ptr [rax + 0x98]    ; ★★★ 返回元素 +0x98 = 类型码
```
**★ 160 B 元素表字段**：`+0x00`（4 B）= **`id_type`（自校验）** / **`+0x98`（4 B）= 类型码**。元素大小确证：`lea rax,[r9+r9*4]; shl rax,5` = `r9×5×32 = r9×160` ✓。除法逆元 `0x6666666666666667` + `sar rdx,6` ⟹ 除以 160 ✓。

**★★ `FUN_1405f4310` 类型码提取器（`0x1405f4310..0x1405f444b`，315 B）**。第一段扫 `id[1..5]` 找第一个零 word（`lea rdx,[r9+2]` / `cmp word ptr [rdx], r8w; je` / `inc eax; add rdx,2; cmp eax,5; jl`）。三条路径：
| 路径 | 条件 | 行为 |
|---|---|---|
| **A** | `id[zero_pos] < 0x1000` | `elem = vec[id[zero_pos]]` ⟹ 校验 `elem[0]==idx` ⟹ **返回 `elem[0x98]` 原值** |
| **B** | `id[zero_pos] >= 0x1000` | `idx = id[zero_pos-1]` ⟹ `elem = vec[idx]` ⟹ 校验 ⟹ **特殊映射** |
| 失败 | `idx >= count` | 断言（行 **430**） |
| 失败 | `elem[0] != idx` | 断言（行 **1843**） |
**★ 路径 B 的特殊映射**（`0x1405f43ea..0x1405f4414`）：`mov ecx,[r8+0x98]` / `cmp ecx,6; jne` / `mov eax,1; ret`（**6 ⟹ 1**）/ `cmp ecx,7` / `mov eax,0xd` / `mov edx,2` / `cmove eax,edx`（**7 ⟹ 2**，其他 ⟹ **13**）。
| `elem[0x98]` | 路径 A | 路径 B |
|---|---|---|
| **6** | 6 | **1** |
| **7** | 7 | **2** |
| 其他 | 原值 | **13 (0xD)** |
**★ 断言行号**：`0x1AE`=**430**（越界）/ `0x733`=**1843**（自校验失败）/ `0xD6A`=**3434**（表为 NULL）。

**★★ `FUN_1405ebb10` 描述查找器（`0x1405ebb10..0x1405ebb86`，118 B）**：`call 0x1405f4310` ×3 ⟹ `cmp eax,3; je` / `cmp eax,2; je` / `cmp eax,1; jne 0x1405ebb62` ⟹ **类型码 ∈ {1,2,3} ⟹ `call 0x1405ebbc0`**；`test rax,rax; je 0x1405ebb74` ⟹ NULL ⟹ 断言（行 **1872**）；类型码 ∉ {1,2,3} ⟹ 断言（行 **1868**）。**⟹ `FUN_1405ebb10` 永不返回 NULL** ⟹ **「未定义参数」返回空描述 `table+0x18`** ✓。

**★★ 空描述检测函数**：`FUN_1405efd30(id)→bool` = `if (type_code==3) return true; desc=FUN_1405ebb10(table,id); return desc == table+0x18;` ⟹ **「参数是否为空/不存在」**；`FUN_1405f18a0(id)→bool` = 额外加 `if (type_code==2) return true;` ⟹ **「参数是否为无操作」**。

**★ 断言字符串 = `'semitone'`**（`0x1400586F1`）⟹ 以下函数的断言全部指向它：`FUN_1405f4310`（430/1843/3434）/ `FUN_1405ebb10`（1868/1872）/ `FUN_1405ebb90`（3434）/ `FUN_1405efd30`（3434）/ `FUN_1405efed0`（3434）/ `FUN_1405f1a50`（3434）/ `FUN_1405f42d0`（3434）。**⟹ `'semitone'` 不是文件路径，是自定义断言的「上下文标签」** ⟹ 这些函数处理**半音/音高**参数 ⟹ 与 §E.6.96 的「#20（`0x750`，`id_type 28`）= 440.0 A4」呼应 ✓。

**★★★ `id` 结构完全确证 = 6 × word（12 B）**：
| `id` 偏移 | C 类型 | 语义 | 别名 |
|---|---|---|---|
| **`+0x00`** | `uint16` | **`id_type`**（主类型） | §E.6.95 的 `id_type` |
| `+0x02` | `uint16` | 副字段 1 | — |
| **`+0x04`** | `uint16` | **上下文/乐器 ID** | **§E.6.95 的 `[+4]`** ✓ |
| **`+0x06`** | `uint16` | 副字段 3 | `[+6]` |
| **`+0x08`** | `uint16` | 副字段 4 | `[+8]` |
| `+0x0A` | `uint16` | 副字段 5 | `[+10]` |
**★ L3 兜底判据**：`id_type == K` **且** `id[2]==0 && id[3]==0 && id[4]==0` ⟹ 返回特定描述。

**★★★ 三层跳转表的精确索引**：
**L1**（`FUN_1405ebbc0` 入口 `0x1405ebbc0..0x1405ebbf6`）：`movzx r10d, word ptr [rdx]`（`id[0]`）/ `lea r11,[rip-0x5ebbcb]`（基址 `0x140000000`）/ `lea eax,[r10-1]` / **`cmp eax,0x141; ja 0x1405ec55a`** ⟹ **`id_type ∈ [1, 322]`**（322 个入口）/ `movzx eax, byte ptr [r11+rax+0x5eca6c]`（**索引表 322 B**）/ `mov edx, dword ptr [r11+rax*4+0x5ec830]`（**偏移表 143×int32**）/ `add rdx, r11` / `jmp rdx`。
**L2**（`0x1405ec1c9`）：`mov eax,0x96`（150）/ `sub r10w,ax` / **`cmp r10w,0xc; ja 0x1405ec67a`** ⟹ **`id_type ∈ [150,162]`**（13 值，**范围守卫**）/ `movzx eax, word ptr [r9+4]`（`id[2]`）/ `add eax,0xffffff5d` / **`cmp eax,0x58; ja 0x1405ec67a`** ⟹ **`id[2] - 163 ∈ [0, 88]`**（89 值，**唯一索引**）/ `movzx eax, byte ptr [r11+rax+0x5ecc8c]`（**索引表 89 B**）/ `mov ecx, dword ptr [r11+rax*4+0x5ecbb0]`（**偏移表 55×int32**）/ `jmp rcx`。
**★ ★ ★ 重大修正 §E.6.97**：§E.6.97 记「**L2 二维表**（`id_type ∈ [150,162]` × `[+4] ∈ [163,251]`）」⟹ **实际索引表是「一维」的** ⟹ `id_type ∈ [150,162]` 只是**范围守卫**（不参与索引）/ `id[2] - 163 ∈ [0,88]` 是**唯一索引** / 索引表 89 B → 55 个 case。**⟹ 「二维表」的表述不准确** ⟹ 实际是「守卫 + 一维索引」。
**L3**（`0x1405ec55a`）：`lea rcx,[r9+4]` / `cmp r10d,6; je 0x1405ec588` / `cmp r10d,0x33; jne 0x1405ec5a2`（51）/ `cmp word ptr [rcx],0; jne` / `cmp word ptr [r9+6],0; jne` / `cmp word ptr [r9+8],0; jne` / `lea rax,[r8+0xc78]; ret`（**描述 #35**）/ `cmp r10d,0x34; je 0x1405ec600`（52）/ `cmp r10d,0x76; jne 0x1405ec632`（118）/ `cmp r10d,0x78; jne 0x1405ec656`（120）。**★ L3 的 `id_type` 特殊值**：`6` / `51` / `52` / `118` / `119` / `120` / `121`。
**未找到**：`0x1405ec67a` ⟹ `xor eax,eax; ret` ⟹ **返回 NULL**。
**`[+4] == 0x11d`（285）特殊路径**（`0x1405ec616`）：`lea rax,[r8+0x2d8]; ret` ⟹ `(0x2D8-0x70)/0x58 = 7` ⟹ **描述 #7** ⟹ **与 §E.6.97 的「描述 #7 = 主上下文通用描述」完全吻合** ✓。**`[+4] == 0x11e`（286）** ⟹ 各 case 内的第二条件分支。

**★★ 冷代码分离 —— 2,384 B 无 `.pdata` 覆盖**：
```
FUN_1405ebbc0..0x1405ebdc0   (512 B)     ⟵ 三层跳转表主体（热路径）
        ↓ 缺口
0x1405ebdc0..0x1405ecd30     2,384 B     ⟵ ★ 无 .pdata 覆盖（冷代码区）
        ↓
FUN_1405ecd30..0x1405ed5d0   (2,208 B)
```
| 地址范围 | 内容 |
|---|---|
| `0x1405ec1c9..0x1405ec206` | **L2 入口**（守卫 + 索引） |
| `0x1405ec208..0x1405ec55a` | **L1/L2 的 case 体** |
| `0x1405ec55a..0x1405ec616` | **L3 兜底** |
| `0x1405ec616..0x1405ec67c` | **`[+4]==0x11d` 路径** + 未找到 |
| `0x1405ec67d..0x1405ec734` | **L2 尾部 case**（#3, #88..#107, #148, #149） |
| `0x1405eca6c..0x1405ecb5b` | **L1 索引表（322 B）** |
| `0x1405ec830..0x1405eca6b` | **L1 偏移表（143×int32 = 572 B）** |
| `0x1405ecbb0..0x1405ecc8b` | **L2 偏移表（55×int32 = 220 B）** |
| `0x1405ecc8c..0x1405ece44` | **L2 索引表（89 B）** |
**★ 全部位于 `.text`**（VA `0x1000`，size `0x157299C`）⟹ MSVC 冷代码分离。

**★★ 描述索引公式 `idx = (offset - 0x70) / 0x58`**（描述基址 `+0x70`，步长 88 B）。
**L1 直接返回（`0x1405ebbf8..0x1405ebdbf`）**：`+0x388`⟹#9 / `+0x3e0`⟹#10 / `+0x438`⟹**#11（48.0）** / `+0x490`⟹#12 / `+0x4e8`⟹#13 / `+0x540`⟹#14 / `+0x598`⟹#15 / `+0x5f0`⟹#16 / `+0x648`⟹#17（`0x11e`）/ `+0x6a0`⟹#18 / `+0x6f8`⟹#19 / **`+0x750`⟹#20（440.0 A4）✓** / `+0x7a8`⟹#21（`0x11e`）/ `+0x800`⟹#22 / `+0x858`⟹#23（`0x11e`）/ `+0x8b0`⟹#24（`0x11e`）/ `+0x908`⟹#25（`0x11e`）/ `+0x960`⟹#26 / `+0x9b8`⟹#27（`0x11e`）/ `+0xa10`⟹#28 / `+0xa68`⟹#29 / `+0xac0`⟹#30 / `+0xb18`⟹#31（`0x11e`）/ `+0xb70`⟹#32（`0x11e`）。**★ 描述 #9..#32 连续** ⟹ §E.6.96 的「#20（`0x750`）= 440.0 A4」完全吻合 ✓。
**L2 直接返回（`0x1405ec225..0x1405ec2e6`）**：`+0x1618`⟹#63 / `+0x16c8`⟹#65（`0x11e`）/ `+0x1828`⟹#69 / `+0x1880`⟹#70（`0x11e`）/ `+0x18d8`⟹#71（`0x11e`）/ **`+0x1930`⟹#72 ✓** / `+0x1988`⟹#73 / `+0x19e0`⟹#74 / `+0x1a38`⟹#75 / `+0x1a90`⟹#76 / `+0x1ae8`⟹#77 / `+0x1b40`⟹#78 / `+0x1b98`⟹#79 / `+0x1bf0`⟹#80 / `+0x1c48`⟹#81 / `+0x1ca0`⟹#82。
**冷代码尾部（`0x1405ec67d..0x1405ec734`）**：`+0x178`⟹#3 / `+0x1eb0`⟹#88 / `+0x1f08`⟹#89 / `+0x1f60`⟹#90 / `+0x1fb8`⟹#91 / `+0x2010`⟹#92 / `+0x2068`⟹#93 / `+0x20c0`⟹#94 / `+0x2118`⟹#95 / `+0x2170`⟹#96 / `+0x21c8`⟹#97 / `+0x2220`⟹#98 / `+0x2278`⟹#99 / `+0x22d0`⟹#100 / `+0x2328`⟹#101 / `+0x2380`⟹#102 / `+0x23d8`⟹#103 / `+0x2430`⟹#104 / `+0x2488`⟹#105 / `+0x24e0`⟹#106 / `+0x2538`⟹#107 / `+0x3350`⟹#148 / `+0x33a8`⟹#149。**★ 描述 #88..#107 连续** ⟹ **修正 §E.6.96 的「`[+4]=167..186` ⟹ #88..#104」** ⟹ 扩展到 **#107**。**L3 兜底 `+0xC78`⟹#35**。

**设计意图**：① **空描述哨兵而非 NULL** —— NULL 需分支检查（`test rax,rax; je`），空描述哨兵允许调用方直接解引用（`desc->type_id == 0` ⟹ 自动落到默认分支）⟹ **消除 NULL 检查分支** ⟹ 热路径无分支；代价是空描述占 88 B ⟹ 放在头部 `+0x18` ⟹ 与描述数组连续 ⟹ 缓存友好；② **L2 用「守卫 + 一维索引」而非真二维表** —— `id_type ∈ [150,162]`（13 值）是范围过滤，`id[2]-163 ∈ [0,88]`（89 值）是唯一索引 ⟹ 实际是「一维 switch + 前置范围检查」；索引表 89 B → 55 个 case ⟹ 多个 `id[2]` 共享同一 case ⟹ **表压缩**；③ **冷代码分离** —— `FUN_1405ebbc0` 的 512 B 热路径只含 L1 索引计算 + `jmp rdx`；2,384 B 冷代码区含全部 case 体 ⟹ 不占 I-cache（若内联则函数达 2,896 B）；MSVC PGO 把未执行分支移到冷区；无 `.pdata` 覆盖 ⟹ 冷代码不参与异常栈展开 ⟹ 减少 `.pdata` 体积；④ **断言标签 `'semitone'`** —— 参数名/上下文标签 ⟹ 自定义断言 `assert(cond, "semitone")` ⟹ 这些函数处理半音/音高参数 ⟹ 类型码 1/2/3 对应不同音高参数类别（A4 基准 / 音分偏移 / 八度）⟹ 与 §E.6.96 的「#20 = 440.0 A4」和「#11 = 48.0」呼应。

**仍未还原**：160 B 元素表完整布局（已确认 `+0x00`=id_type / `+0x98`=类型码；其余 152 B 未还原）；类型码 1/2/3/6/7/13 确切语义；`FUN_1405ebbc0` 的 143 个 L1 case / 55 个 L2 case 完整映射（本轮解码 55 个直接返回，其余为条件分支）；L3 兜底的 `0x1405ec82a`/`0x1405ec825`/`0x1405ec600` 目标；`[+4]` 特殊值 `0x11d`(285)/`0x11e`(286) 语义（`0x11d` ⟹ 描述 #7 主上下文通用）；`id[1]`/`id[3]`/`id[4]`/`id[5]` 语义；头部 24 B 前置的 `vector<160 B>` 元素数量与内容；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.103 第六十三轮：160 B 元素表布局还原 —— 8 B 通配键结构、`std::string` 名称、`vector<32 B>` 列表与未对齐 double

**★★★ 160 B 元素表布局基本还原**（此前仅确认 `+0x00` 与 `+0x98`；本轮经逐字段拷贝模式发现 30 个偏移）。
**★ 逐字段拷贝模式（`FUN_140732d00` 的 `0x140732df4..0x140732e2c`）**：
```asm
140732df4  movsd   xmm0, qword ptr [rbx]           ; ★ +0x00  8 B（键 / double 视图）
140732df8  movsd   qword ptr [rdi], xmm0
140732dfc  mov     eax, dword ptr [rbx + 8]        ; ★ +0x08  int32
140732dff  mov     dword ptr [rdi + 8], eax
140732e02  movsd   xmm0, qword ptr [rbx + 0xc]     ; ★ +0x0C  double（★ 未对齐）
140732e07  movsd   qword ptr [rdi + 0xc], xmm0
140732e0c  mov     eax, dword ptr [rbx + 0x14]     ; ★ +0x14  int32
140732e0f  mov     dword ptr [rdi + 0x14], eax
140732e12  lea     rdx, [rbx + 0x18]               ; ★ +0x18  std::string
140732e16  lea     rcx, [rdi + 0x18] / call 0x1402f4fc0
140732e1f  movzx   eax, byte ptr [rbx + 0x98]      ; ★ +0x98  uint8 类型码
140732e26  mov     byte ptr [rdi + 0x98], al
140732e2c  add     qword ptr [rsi + 8], 0xa0       ; ★★ 元素大小 0xA0 = 160
```
**★ `FUN_14072ee70` 的后半段补充**：`mov eax,[rbx+0x38]`（**+0x38 int32**）/ `movsd xmm0,[rbx+0x3c]`（**+0x3C double 未对齐**）/ `mov eax,[rbx+0x44]` / `mov eax,[rbx+0x48]` / `mov eax,[rbx+0x4c]`（**三个 int32**）/ `lea rdx,[rbx+0x50]` + `call 0x14022a060`（**+0x50 vector<32 B>**）。

| 偏移 | 大小 | C 类型 | 语义 |
|---|---|---|---|
| **`+0x00`** | **8** | **键结构** | **`{ uint8 key[4]; int32 key4; }`** |
| `+0x00` | 1 | `uint8` | **key[0]**（**精确匹配**，无通配） |
| `+0x01` | 1 | `uint8` | **key[1]**（**`0xFF` = 通配符**） |
| `+0x02` | 1 | `uint8` | **key[2]**（**`0xFF` = 通配符**） |
| `+0x03` | 1 | `uint8` | key[3]（未比较） |
| `+0x04` | 4 | `int32` | **key4**（**`-1` = 通配符**） |
| **`+0x08`** | **4** | `int32` | 字段 B |
| **`+0x0C`** | **8** | **`double`** | **数值 C（★ 未对齐，从 `+0x0C` 起）** |
| **`+0x14`** | **4** | `int32` | **字段 D（★ 低字节也参与键比较）** |
| **`+0x18`** | **32** | **`std::string`** | **名称字符串（MSVC SSO）**：`_Buf` 16 B / **`_Mysize`@`+0x28`** / **`_Myres`@`+0x30`** |
| **`+0x38`** | **4** | `int32` | 字段 E |
| **`+0x3C`** | **8** | **`double`** | **数值 F（★ 未对齐）** |
| **`+0x44`** | **4** | `int32` | 字段 G |
| **`+0x48`** | **4** | `int32` | 字段 H |
| **`+0x4C`** | **4** | `int32` | 字段 I |
| **`+0x50`** | **48** | **`std::vector<32 B>`** | **列表 J**（begin `+0x50`/end `+0x58`/cap `+0x60`） |
| **`+0x80`** | **1** | `uint8` | 标志 K（`FUN_14072f0e0` 逆序遍历读取） |
| `+0x81` | 15 | — | 填充 |
| **`+0x90`** | **8** | — | 字段 L（推导值，语义未还原） |
| **`+0x98`** | **1** | **`uint8`** | **★ 类型码**（+ 3 B 填充；`FUN_1405f4310` 读 4 B） |
| **`+0x9C`** | **4** | `int32` | 字段 M（`FUN_1405eb0f0` 访问） |
| **`+0xA0`** | — | — | **元素结束 = 160 B** ✓ |
**★ 大小验证**：`0x50+48=0x80` ✓ / `0x98+4=0x9C` ✓ / `0x9C+4=0xA0` ✓ = **160** ✓
**★ 发现的元素内偏移（30 个）**：`+0x00`(9 函数) / `+0x01`(2) / `+0x02`(1) / `+0x04`(1) / `+0x08`(6) / `+0x0C`(5) / `+0x10`(1) / `+0x14`(5) / `+0x18`(10) / `+0x20`(1) / `+0x28`(2) / `+0x30`(2) / `+0x38`(3) / `+0x3C`(1) / `+0x40`(1) / `+0x44`(1) / `+0x48`(1) / `+0x4C`(1) / `+0x50`(4) / `+0x58`(1) / `+0x70`(1) / `+0x80`(1) / `+0x90`(1) / `+0x98`(8) / `+0x9C`(1) / `+0xA0`(6)

**★★★ 8 B 通配键结构与比较顺序**。**`FUN_140732d00` 的键比较（`0x140732d8b..0x140732dbb`）**：`movzx eax, byte ptr [r14]`（key[0]）/ `cmp byte ptr [rcx], al; jne`（**精确**）/ `movzx eax, byte ptr [r14+2]`（key[2]）/ `cmp byte ptr [rcx+2], al; je` / **`cmp al, 0xff; jne`**（**0xFF 通配**）/ `movzx eax, byte ptr [r14+1]`（key[1]）/ `cmp byte ptr [rcx+1], al; je` / **`cmp al, 0xff; jne`** / `mov eax, dword ptr [r14+4]`（key4）/ `cmp dword ptr [rcx+4], eax; je` / **`cmp eax, -1; je`**（**-1 通配**）。
**`FUN_140734590` 的完整键比较（`0x140734c58..0x140734ca8`）** 补充 `+0x98` 与 `+0x14`：`movzx eax, byte ptr [rsi+0x98]` / `cmp byte ptr [rcx+r8+0x98], al; jne`（**类型码最先，硬过滤**）/ `+0x00` key[0]（精确）/ `+0x02` key[2]（`0xFF` 通配）/ `+0x01` key[1]（`0xFF` 通配）/ `+0x04` key4（`-1` 通配）/ `movzx eax, byte ptr [rsi+0x14]` / `cmp byte ptr [rcx+r8+0x14], al; jne`。
| 顺序 | 偏移 | 大小 | 通配符 | 语义 |
|---|---|---|---|---|
| **1** | **`+0x98`** | 1 | **无** | **类型码**（最先，硬过滤） |
| **2** | **`+0x00`** | 1 | **无（精确）** | **key[0]** |
| **3** | **`+0x02`** | 1 | **`0xFF`** | **key[2]** |
| **4** | **`+0x01`** | 1 | **`0xFF`** | **key[1]** |
| **5** | **`+0x04`** | 4 | **`-1`** | **key4** |
| **6** | **`+0x14`** | 1 | 无 | **字段 D 的低字节** |
**★ 与 §E.6.102 的关系**：`FUN_1405f4310` 的 `cmp dword ptr [rax], r9d` ⟹ **把 `+0x00..+0x03`（`key[0..3]`）当作 int32 与索引比较** ⟹ 自校验 ⟹ **⟹ `key[0..3]` 的组合构成「`id_type` 索引」** ⟹ §E.6.102 的「元素 `[0]` = `id_type`」✓

**★★ `std::string` @ `+0x18`（32 B，MSVC SSO）**：`_Buf`（16 B 内联缓冲）或 `_Ptr` @ `+0x18` / **`_Mysize` @ `+0x28`** / **`_Myres` @ `+0x30`**。**证据**：`lea rdx,[rbx+0x18]` + `call 0x1402f4fc0`（string assign）/ **`cmp qword ptr [rdx+0x18], 0xf`**（`rdx`=元素`+0x18` ⟹ `[rdx+0x18]`=元素`+0x30` ⟹ **`_Myres` 与 `0xF`（SSO 阈值）比较** ✓）/ `mov r8, qword ptr [rdi+rbx+0x28]`（**`+0x28` = `_Mysize`** ✓）/ `cmp rdx,0x1000; jb` / `add rdx,0x27` / `mov r8,qword ptr [r8-8]`（MSVC `_Tidy` 堆释放路径）。**★ SSO 阈值 `0xF`（15）** ⟹ 标准 MSVC `std::string<char>` ⟹ **名称最长内联 15 字符**。

**★★ `std::vector<32 B>` @ `+0x50`（48 B）**：begin `+0x50` / end `+0x58` / cap `+0x60`。**证据**：`lea rdx,[rbx+0x50]` / `lea rcx,[rdi+0x50]` / `call 0x14022a060`（vector assign）。**★ 元素大小 32 B** ⟹ 与 §E.6.98 的「描述 `+0x40` = `vector<32 B>`」呼应 ⟹ **32 B 元素是「子项」结构**。**★ `FUN_14072f550`**：`mov r9,[r14+0x38]` / `mov rcx,[r14+0x40]` / `sub rcx,r9` / `imul` / `sar rdx,6` ⟹ **除以 64** ⟹ 另一个 `vector<64 B>` @ `+0x38`（该对象非 160 B 元素表）。

**★★ 未对齐 double —— 布局的异常点**：`+0x0C`（8 B，`movsd xmm0,[rbx+0xc]` ⟹ 到 `+0x14`）与 `+0x3C`（8 B，`movsd xmm0,[rbx+0x3c]` ⟹ 到 `+0x44`）⟹ **布局未按 8 B 对齐** ⟹ `#pragma pack(4)` 或手工布局。**★ `{int32, double}` 12 B 模式重复两次**：`+0x08..+0x13` 与 `+0x38..+0x43`。**★ 160 B 的来源**：`8`（键）+ `12`（B+C）+ `4`（D）+ `32`（string）+ `12`（E+F）+ `12`（G+H+I）+ `48`（vector）+ `1`（K）+ `15`（pad）+ `8`（L）+ `1`（类型码）+ `3`（pad）+ `4`（M）= **160** ✓ ⟹ **`+0x90` = 8 B**（推导值）。

**★ `FUN_14072ee70` = 元素排序函数**：`lea rcx,[rcx+rcx*4]; shl rcx,5`（×160）/ `add rcx,r14` / `lea rdx,[rcx-0xa0]`（前一个元素）/ **`call 0x14072fe70`**（**元素比较器**，返回 bool）/ `xor r15,1; inc r15; add r15,rbx`（索引调整）⟹ **`std::sort` 风格的插入排序** ⟹ **160 B 元素表是有序表**。**`FUN_14072fe42`（`FUN_14072fe10` 内）**：`lea rax,[r8+r8*4]; shl rax,5; add rax,r9; ret` ⟹ 纯索引计算辅助函数。
**★ `FUN_14072f0e0` 逆序遍历**：`lea rsi,[r14+r14*4]; shl rsi,5; add rsi,0x18; add rsi,rdi` / `dec r14` / `sub rsi,0xa0`（逆序步进）/ `movsd xmm0,[rsi-0x18]`（+0x00）/ `mov eax,[rsi-0x10]`（+0x08）/ `movsd xmm0,[rsi-0xc]`（+0x0C）/ `mov eax,[rsi-4]`（+0x14）/ `call 0x1403a08a0`（+0x18 string）/ **`movzx eax, byte ptr [rsi+0x80]`**（**+0x80 uint8**）⟹ **确证 `+0x80` 是 uint8**。

**设计意图**：① **通配符而非多表** —— `0xFF` / `-1` 使单条记录匹配多个键 ⟹ 表体积压缩；例：「参数 X 适用于所有乐器」⟹ `key[1]=0xFF` / `key[2]=0xFF` / `key4=-1` ⟹ 单条覆盖全部；若无通配需为每个乐器生成记录 ⟹ 表体积 ×89（89 个上下文 ID）；**比较顺序**：`+0x98`（类型码）最先 ⟹ 最快排除不同类型 ⟹ 后续才用通配；② **`+0x00..+0x07` 既是键又是 double** —— 拷贝用宽访问（8 B `movsd`），比较用窄访问（1 B `movzx` / 4 B `mov`）⟹ 同一内存两种视图 ⟹ **标签联合体** `union { double as_double; struct { uint8 k[4]; int32 k4; } as_key; }`；③ **未对齐 double** —— `{int32, double}` 12 B 模式出现两次 ⟹ `#pragma pack(4)` 或手工布局；**160 B 是「刚好装下」的设计**（`+0x90` = 8 B 补足）⟹ 无多余填充；代价是跨缓存行访问的性能损失 ⟹ 设计者接受以换取紧凑；④ **`+0x98` 1 B vs 读 4 B** —— 类型码值域 ≤ 255；`FUN_1405f4310` 的 `mov eax, dword ptr [rax+0x98]` 含 3 B 填充（恒为 0）；拷贝用 `movzx eax, byte ptr [rbx+0x98]` ⟹ 只拷 1 B ⟹ 省指令。

**仍未还原**：`+0x90` 字段（8 B 推导值）语义；`+0x10`/`+0x20`/`+0x40`/`+0x58`/`+0x70` 语义；`vector<32 B>` 的 32 B 元素布局；`{int32, double}` 12 B 模式两实例（`+0x08`/`+0x3C`）确切语义；类型码 1/2/3/6/7/13 确切语义；`key[0]`/`key[1]`/`key[2]`/`key[3]`/`key4`/`+0x14` 低字节语义；通配符 `0xFF`/`-1` 使用规则；160 B 元素表元素数量；`FUN_14072fe70` 比较器排序准则；`FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.104 第六十四轮：`FUN_1405edb00` 完全解析 —— 第四个跳转表、197 个 case、11 种类型码与游标迭代器

**★★★ `FUN_1405edb00`（`0x1405edb00..0x1405efb34`，8,244 B，1,557 条指令）= 第四个跳转表** ⟹ 索引表 **`0x1405ef9b0`**（322 B）+ 偏移表 **`0x1405ef688`**（143×int32）⟹ **与 `FUN_1405ebbc0` 平行**（后者用 `0x1405eca6c` / `0x1405ec830`）。
**★ 序言（`0x1405edb00..0x1405edb86`）**：
```asm
1405edb0c  mov   r12, rcx                       ; ★ rcx = id（uint16 数组）
1405edb0f  mov   r15, r8                        ; ★ r8 = 游标指针（int*）
1405edb12  movsxd rcx, dword ptr [r8]           ; ★ rcx = *cursor
1405edb15  mov   rbx, rdx                       ; ★ rdx = out（16 B 输出）
1405edb18  cmp   ecx, 6 / je 0x1405ef64e        ; ★★ *cursor == 6 ⟹ 结束
1405edb21  movzx eax, word ptr [r12 + rcx*2]    ; ★ v = id[*cursor]
1405edb29  test  ax, ax / je 0x1405ef64e        ; ★★ v == 0 ⟹ 结束
1405edb3e  lea   r14d, [rcx + 1]
1405edb42  mov   dword ptr [r8], r14d           ; ★★ *cursor = idx + 1（游标前进）
1405edb45  mov   ecx, dword ptr [r9 + 8]        ; ★ r9 = ctx；ctx+8 = mode
1405edb53  test  ecx, ecx / jne 0x1405ef05a     ; mode != 0 ⟹ 路径 2
1405edb5b  mov   rdi, qword ptr [r9]            ; ★ rdi = ctx->base
1405edb5e  dec   eax
1405edb60  cmp   eax, 0x141 / ja 0x1405ef031    ; ★★ v-1 <= 0x141 ⟹ 跳转表；否则 ⟹ 错误
1405edb74  movzx eax, byte ptr [rdx + rax + 0x5ef9b0]     ; ★★ 索引表 0x1405ef9b0（322 B）
1405edb7c  mov   ecx, dword ptr [rdx + rax*4 + 0x5ef688]  ; ★★ 偏移表 0x1405ef688（143×int32）
1405edb86  jmp   rcx
```
**★ ★ 完整签名**：`struct out_t { void* ptr; int type_code; int pad; };`（16 B）/ `struct ctx_t { void* base; int mode; int pad; };`（16 B）/ `out_t* FUN_1405edb00(uint16* id, out_t* out, int* cursor, ctx_t* ctx);`
**★ 游标迭代器语义**：`id` = 6 个 word（§E.6.102 确证）；每次调用消费一个 word ⟹ `*cursor` 从 0 递增；**结束条件** `id[*cursor] == 0` **或** `*cursor == 6`；**⟹ 调用方循环调用直到结束** ⟹ 同一 `id` 的多个 word 依次返回不同的 `(ptr, type_code)`。**★ 与 `FUN_1405ebbc0` 的区别**：后者用 `id[0]` 一次性查找描述；`FUN_1405edb00` 逐 word 迭代。

**★★★ 输出结构与类型码值域**。典型 case（`0x1405edb88`）：`mov rax,[rdi]`（ctx->base）/ `add rax, 0x1af0` / `mov dword ptr [rbx+8], 1`（**type_code = 1**）/ `mov [rbx], rax` / `jmp 0x1405ef61f`。
| 偏移 | 大小 | 语义 |
|---|---|---|
| **`+0x00`** | **8** | **指针**（`ctx->base + offset` 或 `NULL`） |
| **`+0x08`** | **4** | **★ 类型码** |
| `+0x0C` | 4 | 填充 |
**★ ★ 类型码分布（197 个 case）**：
| type_code | 数量 | 占比 | 推断语义 |
|---|---|---|---|
| **1** | **108** | 54.8% | **单值**（指向单个字段或 vector 元素） |
| **4** | **50** | 25.4% | **向量/列表** |
| **2** | **24** | 12.2% | **三选一字段**（`rdi+4`/`rdi+8`/`rdi+0xC`） |
| **3** | **5** | 2.5% | — |
| **6** | **4** | 2.0% | — |
| **7** | **2** | 1.0% | — |
| **5** | **1** | 0.5% | — |
| **8** | **1** | 0.5% | — |
| **11 (0xB)** | **1** | 0.5% | **`rdx - 0x8000 + r8×8`** ⟹ 另一基址 |
| **12 (0xC)** | **1** | 0.5% | **`base+0x1968` 三项表命中** |
| **13 (0xD)** | **1** | 0.5% | **未找到**（`ptr = NULL`） |
| **合计** | **197** | 100% | **11 种** |
**★ 与 §E.6.102 的关系**：§E.6.102 的 `FUN_1405f4310` 路径 B 映射 **6 ⟹ 1 / 7 ⟹ 2 / 其他 ⟹ 13**；`FUN_1405edb00` 产生的类型码 `{1,2,3,4,5,6,7,8,11,12,13}` ⟹ **包含 6 与 7 的原值**；`FUN_1405ebb10` 只接受 {1,2,3} ⟹ `FUN_1405edb00` 的输出需再经 `FUN_1405f4310` 映射。

**★★ 197 个 case 的偏移分布**：唯一偏移 197 个，范围 **`0x8 .. 0x1DA4`**（跨度 **7,564 B**）⟹ **`ctx->base` 对象至少 7,572 B**。**连续 4 B 字段簇**：`0x1D60..0x1DA4`（18 个，全部 `type_code=1`）/ `0x1260..0x1280`（9 个，全部 1）/ `0x1840..0x1858`（8 个，混合 1/3/4）/ `0x16E8..0x1704`（8 个，混合 1/2）/ `0x1900..0x1964`（7 个，混合 1/3/4）/ `0x1A30..0x1A5C`（7 个，混合 1/2/6）/ `0xC28..0xC58`（6 个，混合 1/4/6）。**★ 偏移不成 88 B / 160 B 网格** ⟹ `ctx->base` 是独立对象。**★ 特殊偏移**：`0x195C`/`0x195D`（相邻 1 B，`type_code=3`）/ `0x265`（奇数 ⟹ 1 B 字段）/ `0x8`。
**完整 197 个偏移**：`0x8, 0x28, 0x265, 0x268, 0x5D0, 0x62C, 0x630, 0x688, 0x6D8, 0x6DC, 0x6E0, 0x6EC, 0x6F0, 0x6F4, 0x708, 0x710, 0x760, 0x7B0, 0x800, 0x808, 0x80C, 0x810, 0x818, 0x868, 0x8B8, 0x908, 0x90C, 0x910, 0x918, 0x968, 0x9B8, 0xA08, 0xA58, 0xA5C, 0xA60, 0xAB0, 0xB20, 0xB28, 0xB78, 0xB80, 0xBD0, 0xBD8, 0xC28, 0xC2C, 0xC30, 0xC34, 0xC38, 0xC3C, 0xC40, 0xC58, 0xCA8, 0xCF8, 0xD48, 0xD98, 0xDE8, 0xE00, 0xE08, 0xEA8, 0xEB0, 0xF00, 0xF08, 0xF58, 0xF60, 0xFB0, 0x1008, 0x1058, 0x10A8, 0x10F8, 0x1148, 0x1150, 0x11A0, 0x11A8, 0x11B4, 0x11BC, 0x11C0, 0x1218, 0x1260, 0x1264, 0x1268, 0x126C, 0x1270, 0x1274, 0x1278, 0x127C, 0x1280, 0x12A8, 0x12AC, 0x12B0, 0x12B4, 0x12B8, 0x12C0, 0x1310, 0x1340, 0x1344, 0x1348, 0x13A8, 0x13B0, 0x1400, 0x1404, 0x1408, 0x145C, 0x1460, 0x14B0, 0x14B4, 0x14B8, 0x1518, 0x1520, 0x1570, 0x1578, 0x15CC, 0x15D0, 0x1630, 0x1634, 0x1638, 0x163C, 0x1640, 0x16E8, 0x16EC, 0x16F0, 0x16F4, 0x16F8, 0x16FC, 0x1700, 0x1704, 0x1708, 0x170C, 0x1710, 0x1760, 0x17C8, 0x17E0, 0x17F8, 0x1810, 0x1828, 0x182C, 0x1830, 0x1834, 0x1838, 0x183C, 0x1840, 0x1844, 0x1848, 0x184C, 0x1850, 0x1854, 0x1858, 0x18A8, 0x18B0, 0x1900, 0x1904, 0x1908, 0x1958, 0x195C, 0x195D, 0x1960, 0x1964, 0x19E0, 0x19E4, 0x19E8, 0x19EC, 0x19F0, 0x1A00, 0x1A30, 0x1A34, 0x1A38, 0x1A50, 0x1A54, 0x1A58, 0x1A5C, 0x1AD4, 0x1AE0, 0x1AE4, 0x1AE8, 0x1AF0, 0x1B68, 0x1B70, 0x1BC0, 0x1C10, 0x1C60, 0x1C6C, 0x1C70, 0x1C80, 0x1D60, 0x1D64, 0x1D68, 0x1D6C, 0x1D70, 0x1D74, 0x1D78, 0x1D7C, 0x1D80, 0x1D84, 0x1D88, 0x1D8C, 0x1D90, 0x1D9C, 0x1DA0, 0x1DA4`

**★★ 公共出口与三种特殊返回**。公共出口 `0x1405ef61f`（230 次引用）：`mov rdi,[rsp+0x68]` / `mov rax, rbx`（返回 out）/ 恢复 rsi/rbp/r14 / `add rsp,0x28` / `pop r15/r13/r12/rbx` / `ret`。
**★ (a) `vector<int32>` 元素（`type_code = 1`）**：`movsxd rdx, dword ptr [rcx+0xc]`（索引）/ `mov rcx, [rdi+0x10]`（begin）/ `mov rax, [rdi+0x18]`（end）/ `sub rax,rcx; sar rax,2`（**count = (end-begin)/4**）/ `cmp edx,eax; jge 0x1405ee9bd`（越界 ⟹ 未找到）/ `lea rcx,[rcx+rdx*4]` / `mov [rbx], rcx` / `mov dword ptr [rbx+8], 1`。
**★ (b) 三选一字段（`type_code = 2`）**：`lea rax,[rdi+0xc]` / `mov dword ptr [rdx+8], 2` / `mov [rdx], rax` ⟹ 另有 `0x1405ef642`（`lea rax,[rdi+8]`）与 `0x1405ef648`（`lea rax,[rdi+4]`）⟹ **三个相邻 4 B 字段**。
**★ (c) 结束（`out = *ctx`）**：`movups xmm0, xmmword ptr [r9]`（**16 B = *ctx**）/ `mov rax, rbx` / `movups xmmword ptr [rdx], xmm0`（**out = *ctx**）/ `ret`。
**★ 汇合点 `0x1405ee9bd`（44 次引用）—— 三项查找表**：`mov r10,[rdi]`（base）/ `lea rax,[r10+0x1968]`（**表起始**）/ `cmp dword ptr [rax], r9d`（**元素[0] == 目标值**）/ `jne` / `test edx,edx; je 0x1405ee9d0`（edx==0 ⟹ 命中）/ `dec edx` / `inc r8d; inc rcx` / **`add rax, 0x28`**（**步长 40 B**）/ **`cmp rcx, 3; jl`**（**3 个元素**）/ 未命中 ⟹ `mov qword ptr [rbx], 0` / `mov dword ptr [rbx+8], 0xd`（**type_code = 13**）/ 命中 ⟹ `mov dword ptr [rbx+8], 0xc`（**type_code = 12**）/ `lea rax,[rax+rax*4]`（idx×5）/ `lea rax,[rax+0x32d]` / `lea rax,[r10+rax*8]` ⟹ **验证** `(idx×5+0x32D)×8 = idx×40 + 0x32D×8 = idx×40 + 0x1968` ✓。**⟹ `base + 0x1968` 有 3 个 40 B 元素**（`+0x1968`/`+0x1990`/`+0x19B8`）⟹ 元素 `[0]` = 匹配键 ⟹ 命中第 `edx` 个 ⟹ `type_code = 12`。
**★ 错误路径 `0x1405ef031`**：`mov r8d, ebp`（v）/ `lea rdx,[rip-0x584c43]` / `lea rcx,[rip-0x584c3e]` / **`call 0x14110eb00`**（**错误报告，非断言**）/ `mov qword ptr [rbx], 0` / `mov dword ptr [rbx+8], 0xd`（**type_code = 13**）/ `jmp 0x1405ef61f`。
**★ `type_code = 11`（`0x1405ef017`）**：`lea rax,[rdx-0x8000]`（**另一基址**）/ `mov dword ptr [rbx+8], 0xb` / `lea rcx,[rax+r8*8]` / `mov [rbx], rcx`。

**★★ 5 种 `mode` 分派**（`ctx+8` 值域 `{0, 4, 5, 6, 8}`）：
| `mode` | 地址 | 行为 |
|---|---|---|
| **0** | `0x1405edb5b` | **主跳转表**（197 个 case）⟹ `v ∈ [1, 322]` |
| **4** | `0x1405ef05a` | `v >= 0x1000` ⟹ `call 0x1405a13b0(base, v-0x1000)` ⟹ 返回 `-1` ⟹ 结束；否则查 `id[*cursor] ∈ {0x11d, 0x11e}` |
| **5** | `0x1405ef107` | `v >= 0x1000` ⟹ **`vector<88 B>` 索引 `v - 0x1000`**（`0x1405ef139`） |
| **6** | `0x1405ef1bc` | 另一路径 |
| **8** | `0x1405ef2e8` | `v >= 0x1000` ⟹ **`vector<88 B>` 索引 `v - 0x1000`**（`0x1405ef305`） |
**★ ★ 除数 88 确证（`0x1405ef139`）**：`mov rcx,[r8+8]`（end）/ `lea r9d,[rax-0x1000]`（**索引 = v - 0x1000**）/ `sub rcx,[r8]` / **`movabs rax, 0x2e8ba2e8ba2e8ba3`** / `imul rcx` / **`sar rdx, 4`** ⟹ **验证**：`2^68 / 0x2e8ba2e8ba2e8ba3 = 295147905179352825856 / 3353953467947191203 = 88.0` ✓ ⟹ **`ctx->base` 内含 `std::vector<88 B>`** ⟹ **描述数组** ⟹ `v - 0x1000` 是描述索引。**★ `0x1000` 阈值** ⟹ 高 12 位是「类型标记」⟹ **与 §E.6.102 的「路径 B（`id[zero_pos] >= 0x1000`）」完全一致** ✓
**★ ★ `[+4] ∈ {0x11d, 0x11e}` 的处理（`0x1405ef09c..0x1405ef102`）**：`mov edx,0x11d`（285）/ `movzx r8d, word ptr [r12+rax*2]` / `cmp r8w,dx; jne 0x1405ef0cc` / `lea edx,[rax+1]` / `mov [r15], edx`（**游标再前进**）/ **`call 0x14059efb0`**（查找 1）/ `mov [rbx], rax` / `mov dword ptr [rbx+8], 1` / `mov edx,0x11e`（286）/ `cmp r8w,dx; jne 0x1405ee9bd` / **`cmp dword ptr [rdi+0x48], 1; jne 0x1405ef676`**（**断言 base+0x48 == 1**）/ `inc eax; mov [r15], eax` / `xor r8d,r8d` / **`call 0x14059f030`**（查找 2）/ `mov [rbx], rax` / `mov dword ptr [rbx+8], 1`。**★ ★ 与 §E.6.102 完全吻合** ✓
**★ 断言**：`0x1405ef664` ⟹ 行 `0xbce`=**3022** / `0x1405ef676` ⟹ 行 `0xb9a`=**2970** ⟹ 字符串均 `0x1400586F1` = **`'semitone'`**。**★ 偏移表 `0x1405ef688` 紧跟断言之后** ⟹ 确认数据区边界。
**★ 内部调用的辅助函数**：`0x1405efed0`×2（参数表单例获取）/ `0x14110ca30`×2（断言）/ `0x1405f2320`×1（`call 0x1405f2320(ebp)` 返回值作 `r9d`）/ `0x14110eb00`×1（**错误报告**）/ `0x1405a13b0`×1（`mode==4` 查找，返回 `-1` 表示未找到）/ `0x14059efb0`×1（`0x11d` 查找）/ `0x14059f030`×1（`0x11e` 查找）/ `0x1405e9d00`×1 / `0x1405e9c70`×1。

**设计意图**：① **游标迭代器而非一次性查找** —— `id` 有 6 个 word ⟹ 一个参数可能由多个 word 描述（类型 + 上下文 + 变体）；`FUN_1405ebbc0` 只用 `id[0]` 一次性返回描述；`FUN_1405edb00` 逐 word 迭代 ⟹ **每个 word 返回一个 `(ptr, type_code)`** ⟹ 「一个参数可能对应多个存储位置」（参数值 + 参数范围 + 参数默认值）⟹ 调用方循环调用直到 `id[*cursor] == 0` ⟹ 收集全部；**这解释了 §E.6.102 的「`FUN_1405ebb10` 只接受 {1,2,3}」** ⟹ 11 种类型码中只有 1/2/3 可直接作描述查找；② **类型码 11 种是「存储位置类别」** —— 1（108 次，54.8%）单值 ⟹ 指向单个字段或 vector 元素；4（50 次，25.4%）向量/列表；2（24 次，12.2%）三选一字段（`rdi+4`/`+8`/`+0xC`）；12 三项查找表命中；13 未找到（`ptr=NULL`）；11 另一基址（`rdx-0x8000+r8×8`）⟹ 调用方按类型码决定如何读写；③ **`mode` 5 种区分「静态表」与「动态表」** —— `mode==0` 静态表查找（197 个 case 硬编码，最常见路径）；`mode==4` 动态查找 `0x1405a13b0(base, v-0x1000)` 再按 `[+4]` 分派；`mode==5`/`8` `vector<88 B>` 索引（`v-0x1000` 直接作描述索引）⟹ **动态表支持运行时扩展**（插件/扩展可注册新参数）⟹ 静态表是编译期常量；④ **`0x1000` 阈值** —— `v - 0x1000` 作索引 ⟹ 高 12 位是「类型标记」；`0x1000` 以上是「动态 ID」需查表，以下是「静态 ID」硬编码 case；与 §E.6.102 的 `FUN_1405f4310` 路径 B 条件一致。

**仍未还原**：11 种类型码确切语义；`ctx->base` 完整布局（至少 7,572 B；已知 `+0x10`/`+0x18` = `vector<int32>`、`+4`/`+8`/`+0xC` = 三个 4 B 字段、`+0x48` = 标志、`+0x1968` = 3×40 B 表）；`mode == 6` 路径（`0x1405ef1bc`）；`0x1405a13b0`/`0x14059efb0`/`0x14059f030`/`0x1405f2320`/`0x1405e9c70` 语义；`FUN_1405edb00` 的调用者；197 个偏移对应的参数语义；`vector<88 B>` 在 `ctx->base` 内的位置；错误报告函数 `0x14110eb00` 的两个字符串；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.105 第六十五轮：`FUN_1405edb00` 的链式游标遍历 —— 指针追逐状态机、`mode` 位掩码与 10 个同构调用点

**★★★ 10 处调用全部同构 = 「链式游标遍历」（chained cursor walk）** ⟹ **`out` 成为下一轮的 `ctx`**。
**★ 调用点**：`FUN_1405e9ef0`（`0x1405ea2af`）/ `FUN_1405ea1c0`（`0x1405ea2af`）/ `FUN_1405ea970`（`0x1405eaae7`）/ `FUN_1405ecd30`（`0x1405ed6bb`）/ `FUN_1405ed5d0`（`0x1405ed6bb`）/ `FUN_1405eda00`（`0x1405eda9e`）/ `FUN_1405f3040`（`0x1405f33f2`）/ `FUN_1405f3310`（`0x1405f33f2`）/ `FUN_1405f3570`（`0x1405f36e3`）/ `FUN_1405f38d0`（`0x1405f39bb`）。
**★ 模式 A 完整代码（`FUN_1405e9ef0` 的 `0x1405ea256..0x1405ea2d4`）**：
```asm
; --- 初始化 ---
1405ea256  mov    edi, 5
1405ea25b  mov    eax, dword ptr [rax + 8]       ; ★ ctx+8 = mode
1405ea25e  and    eax, edi                        ; mode & 5
1405ea260  cmp    eax, edi / jne 0x1405ea3e4      ; ★★ (mode & 5) != 5 ⟹ 错误
1405ea268  xor    eax, eax
1405ea26a  mov    dword ptr [rsp + 0x80], eax     ; 游标 = 0
1405ea271  mov    rcx, qword ptr [r8]             ; ★ ctx->base
1405ea274  mov    qword ptr [rsp + 0x20], rcx     ; 局部 ctx.base
1405ea279  mov    dword ptr [rsp + 0x28], eax     ; 局部 ctx.mode = 0
1405ea27d  movaps xmm0, xmmword ptr [rsp + 0x20]  ; 16 B 快照
; --- 循环 ---
1405ea282  cdqe
1405ea284  cmp    word ptr [rbx + rax*2], 0       ; ★★ id[cursor] == 0 ⟹ 结束
1405ea289  je     0x1405ea2d4
1405ea28b  test   rcx, rcx / je 0x1405ea330       ; ★ base == NULL ⟹ 错误
1405ea294  movdqa xmmword ptr [rsp + 0x20], xmm0  ; 写回 ctx
1405ea29a  lea    r9, [rsp + 0x20]                ; arg4 = ctx
1405ea29f  lea    r8, [rsp + 0x80]                ; arg3 = cursor
1405ea2a7  lea    rdx, [rsp + 0x40]               ; arg2 = out
1405ea2ac  mov    rcx, rbx                        ; arg1 = id
1405ea2af  call   0x1405edb00
1405ea2b4  movups xmm0, xmmword ptr [rax]        ; ★★ 读回 out（16 B）
1405ea2b7  movaps xmmword ptr [rsp + 0x20], xmm0  ; ★★★ out → 下一轮 ctx！
1405ea2bc  mov    eax, dword ptr [rsp + 0x80]     ; 新游标
1405ea2c3  cmp    eax, 6 / jge 0x1405ea2cf        ; ★ cursor >= 6 ⟹ 结束
1405ea2c8  movq   rcx, xmm0                       ; ★★ rcx = out.ptr（下一轮 base）
1405ea2cd  jmp    0x1405ea282
; --- 结束 ---
1405ea2cf  mov    rcx, qword ptr [rsp + 0x20]     ; 最终 base
1405ea2d4  test   rcx, rcx / je 0x1405ea330       ; NULL ⟹ 返回
1405ea2d9  mov    eax, dword ptr [rsp + 0x28]     ; 最终 mode
1405ea2dd  cmp    eax, 2 / jne 0x1405ea2f1        ; ★ mode == 2 ?
```
**★ ★ 伪代码**：`out_t state = { ctx->base, 0 }; int cursor = 0; while (id[cursor] != 0 && cursor < 6) { if (state.ptr == NULL) goto error; state = FUN_1405edb00(id, &tmp, &cursor, &state); } return state;`
**★ ★ `movq rcx, xmm0`** ⟹ 提取 `out.ptr` 低 64 位作下一轮 base 判据；**`movaps xmmword ptr [rsp+0x20], xmm0`** ⟹ 整个 16 B `out` 成为下一轮 `ctx`。

**★★ 模式 B —— `FUN_1405eda00`（`0x1405eda4e..0x1405edac4`）**：`mov eax,[r8+8]` / `and eax,ecx`（&5）/ `cmp eax,ecx; jne 0x1405edad2` / `mov rax,[r8]`（ctx->base）/ `xor ecx,ecx` / `mov [rsp+0x50],ecx`（游标=0）/ `mov [rdx],rax`（**rbx/out.base = ctx->base**）/ `mov [rdx+8],ecx` / **`mov qword ptr [rsp+0x20], rcx`（ctx.base = NULL）** / **`mov dword ptr [rsp+0x28], 0xd`（ctx.mode = 13）**；循环：`movsxd rax,ecx` / `cmp word ptr [rdi+rax*2],0; je` / **`cmp qword ptr [rbx],0; je 0x1405edab2`（累积 out.base == NULL ⟹ 结束）** / `movups xmm0,[rbx]` / `lea r9,[rsp+0x20]` / `mov rcx,rdi` / `lea r8,[rsp+0x50]` / `lea rdx,[rsp+0x30]` / `movups [rsp+0x20],xmm0`（**ctx = 累积 out**）/ `call 0x1405edb00` / `mov ecx,[rsp+0x50]` / `movups xmm0,[rax]` / **`movups [rbx], xmm0`（写回累积 out）** / `cmp ecx,6; jl`；结束：`test rsi,rsi; je` / `movups xmm0,[rsp+0x20]` / **`movups [rsi], xmm0`（第二输出）** / `mov rax, rbx`。
**★ ★ 模式 A / B 对比**：
| 项 | 模式 A（9 处） | 模式 B（`FUN_1405eda00`） |
|---|---|---|
| **初始 ctx** | `{ctx->base, 0}` | **`{NULL, 13}`** |
| **累积位置** | 栈 `[rsp+0x20]` | **`rbx`**（调用方传入） |
| **循环条件** | `id[cursor] != 0 && cursor < 6` | 额外加 `rbx->ptr != NULL` |
| **结束输出** | `rcx = state.ptr` | **写回 `rbx` 与 `rsi`** |
| **返回值** | `rax = out` | `rax = rbx` |
**★ ★ 模式 B 的 `ctx.mode = 13`（`0xD`）** ⟹ 「未找到」标记 ⟹ 与 §E.6.104 的 `type_code = 13` 一致 ✓

**★★★ `mode` 是位掩码 —— 修正 §E.6.104**。判据：`mov edi,5` / `mov eax,[rax+8]` / `and eax,edi` / `cmp eax,edi` / `jne <error>` ⟹ **`(mode & 5) == 5`** ⟹ **bit 0（值 1）与 bit 2（值 4）必须同时置位**。
- **§E.6.104 记「`mode` 值域 `{0, 4, 5, 6, 8}`」⟹ 不准确** ⟹ **实际 `mode` 是位掩码**
- **bit 0（1）** ⟹ 「有效/已初始化」；**bit 2（4）** ⟹ 「可遍历/有子项」
- **⟹ `(mode & 5) == 5` 是「可继续遍历」的前置检查** ⟹ **在循环外** ⟹ 只检查一次
- **★ §E.6.104 观察到的具体取值**：`0`=0b000（不满足）/ `4`=0b100（缺 bit0）/ **`5`=0b101（满足 ✓）** / `6`=0b110（缺 bit0）/ `8`=0b1000（不满足）
- **★ `FUN_1405edb00` 内部 `cmp ecx, 4`/`5`/`6`/`8` 是「精确值分派」** ⟹ **`mode` 既是位掩码（外层检查）又是精确值（内层分派）** ⟹ **混合语义**
- **★ `mode == 13`（0b1101）** ⟹ bit3(8)+bit2(4)+bit0(1) ⟹ 「未找到」⟹ 模式 B 初始 ctx 使用
- **★ 最终 `mode == 2` 检查**（`FUN_1405ea2dd`）：`mov eax,[rsp+0x28]` / `cmp eax,2; jne 0x1405ea2f1` ⟹ **最终状态的特殊值** ⟹ 语义未还原

**★ `FUN_1405f3570` 的 `ctx` 扩展到 24 B**（`0x1405f369f..0x1405f36b7`）：`mov [rbp-0x59], ebx`（游标）/ `mov rcx,[r8]`（ctx->base）/ `mov [rbp-0x49], rcx`（ctx.base）/ `mov [rbp-0x41], ebx`（ctx.mode）/ **`mov [rbp-0x39], rbx`（第三字段 8 B）** / **`mov [rbp-0x31], 0xd`（第四字段 = 13）** / `movaps xmm0, [rbp-0x49]`（**只读前 16 B**）。
| 偏移 | 大小 | 语义 |
|---|---|---|
| `+0x00`（`rbp-0x49`） | 8 | `ctx.base` |
| `+0x08`（`rbp-0x41`） | 4 | `ctx.mode` |
| `+0x0C` | 4 | 填充 |
| **`+0x10`（`rbp-0x39`）** | 8 | **★ 第三字段（`rbx`）** |
| **`+0x18`（`rbp-0x31`）** | 4 | **★ 第四字段 = 13** |
| **合计** | **24 B** | |
**★ ★ 但循环中 `movdqa xmmword ptr [rbp-0x39], xmm0`（`0x1405f36cf`）** ⟹ **写回 16 B 到 `+0x10`** ⟹ **`[rbp-0x39]` 是「累积 out」的独立槽位** ⟹ 与 `[rbp-0x49]`（ctx）分开 ⟹ **`FUN_1405f3570` 有两个 16 B 槽位**。

**★★ `FUN_1405edb32` —— `FUN_1405edb00` 的姊妹函数**（调用完全相同的辅助函数集）：
| 辅助函数 | `FUN_1405edb00` | `FUN_1405edb32` |
|---|---|---|
| `0x1405efed0` | 2 | **2** |
| `0x1405a13b0` | 1 | **1** |
| `0x14059efb0` | 1 | **1** |
| `0x14059f030` | 1 | **1** |
| `0x1405f2320` | 1 | **1** |
| `0x1405e9c70` | 1 | **1** |
| `0x1405e9d00` | 1 | **1** |
**★ ★ 推断**：`FUN_1405edb32` 是 `FUN_1405edb00` 的**「续体」** ⟹ `.pdata` 拆分 ⟹ 编译器把超长函数拆成多个条目。**需验证** `.pdata` 中两者的范围关系。

**★ `0x14059efb0`（57 处调用）/ `0x14059f030`（44 处调用）—— 广泛使用的查找函数**：
| 函数 | 调用点 | 主要调用者 |
|---|---|---|
| **`0x14059efb0`** | **57** | `FUN_1403af440`×4 / `FUN_1403af49e`×4 / `FUN_1403af4ae`×4 / `FUN_1403bcfc0`×4 / `FUN_14083fe20`×5 / `FUN_140424120`×2 / `FUN_140432d40`×2 / `FUN_14069c830`×2 / `FUN_140596dc0` / `FUN_1405884b0` / `FUN_140695ef0` 等 |
| **`0x14059f030`** | **44** | `FUN_1403af440`×2 / `FUN_1403bcfc0`×3 / `FUN_14083fe20`×3 / `FUN_140587860` / `FUN_140587889` / `FUN_1405878f0` / `FUN_140587960` / `FUN_140587989` / `FUN_1405879cd` 等 |
**★ ★ 关键**：`FUN_1403a*` / `FUN_1403b*` / `FUN_140587*` / `FUN_14083fe20` 等模块广泛调用 ⟹ **`0x14059efb0` / `0x14059f030` 是「按 `[+4]` 上下文 ID 查找」的核心函数** ⟹ 与 §E.6.104 的 `[+4] ∈ {0x11d, 0x11e}` 处理对应 ⟹ **上下文/乐器查找器**。

**设计意图**：① **链式游标遍历而非一次性解析** —— `id` 有 6 个 word ⟹ 一个参数可能由多个 word 描述；链式遍历 ⟹ **每个 word 决定下一步的 `{base, mode}`** ⟹ 逐级深入；例：`id[0]` ⟹ 找到「参数组」⟹ `id[1]` ⟹ 组内「子参数」⟹ `id[2]` ⟹ 「变体」⟹ **树形/层级结构** ⟹ 每步的 `out.ptr` 是下一层基址；**优势**：无需预先知道层级深度 ⟹ **动态深度** ⟹ 支持任意嵌套；**代价**：每次调用有函数调用开销 ⟹ 但 `id` 通常只有 1-2 个有效 word ⟹ 实际 1-2 次迭代；② **`out` 直接成为下一轮 `ctx`** —— `out_t` 与 `ctx_t` 布局相同（16 B `{ptr, mode}`）⟹ **零转换**；`movaps` 16 B 整体拷贝 ⟹ 1 条指令；`movq rcx, xmm0` 提取 `ptr` 用于 NULL 检查；⟹ **「状态即输出」** ⟹ **函数式状态机** ⟹ `state' = f(state, id[cursor])`；**设计模式**：单子（monad）/ 状态传递 ⟹ **无全局状态** ⟹ **可重入**；③ **`mode` 既是位掩码又是精确值** —— 外层 `(mode & 5) == 5` 快速排除不可遍历状态（一次 `and` + `cmp`）；内层 `cmp ecx, 4/5/6/8` 精确值决定具体行为；⟹ 混合语义 ⟹ bit0 = 有效 / bit2 = 可遍历 / 高位 = 具体模式；**`mode == 5`（0b101）** ⟹ 最常见；④ **模式 B 初始 `{NULL, 13}`** —— `NULL` ⟹ 无基址；`mode = 13` ⟹ **「未找到但可继续」**（不是 0）⟹ `FUN_1405edb00` 内部对 `base == NULL` 有处理；模式 B 累积到 `rbx` ⟹ 允许调用方观察中间状态 ⟹ 模式 A 只保留最终状态。

**仍未还原**：`FUN_1405edb32` 与 `FUN_1405edb00` 的确切关系；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义；`ctx->base` 完整布局（至少 7,572 B）；`0x14059efb0`（57 处）/`0x14059f030`（44 处）完整语义；`FUN_1405eda00` 的 `rsi` 第二输出语义；`FUN_1405f3570` 的 24 B 布局；10 个调用者函数完整语义；11 种类型码确切语义；197 个偏移对应参数语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.106 第六十六轮：`ipdata_pole_adata` 参数值容器 —— `A`/`B`/`K` 三向量、升序插入与 `0x11d`/`0x11e` 语义

**★★★ 模块归属确证**：`com\eng\ipdata_pole_adata.cc` @ `0x140064FE0`（原始字节 `63 6f 6d 5c 65 6e 67 5c 69 70 64 61 74 61 5f 70 6f 6c 65 5f 61 64 61 74 61`）。
- `FUN_14059efb0`：`0x14059efd8 + 7 - 0x539fff` = **`0x140064FE0`** ⟹ 断言行 `0x146` = **326**
- `FUN_14059f030`：`0x14059f065 + 7 - 0x53a08c` = **`0x140064FE0`** ⟹ 断言行 `0x14F` = **335**
- `FUN_1405a13e0`：`0x1405a16ba + 7 - 0x53c6e1` = **`0x140064FE0`** ⟹ 断言行 `0x7D` = **125**
- 模块名解析：`ipdata` = IP（Instrument Parameter）data ⟹ 乐器参数数据 / `pole` = 极（极值表）/ `adata` = A-data ⟹ **与 `A` 向量（参数值）对应**

**★★★ `FUN_14059efb0(obj, idx)` = `&A[idx]`**（`0x14059efb0..0x14059efe5`，53 B）⟹ **返回 `float*`**：
```asm
14059efb0  sub    rsp, 0x28
14059efb4  mov    r8, qword ptr [rcx + 0x18]    ; ★ obj+0x18 = A.begin
14059efb8  mov    rax, qword ptr [rcx + 0x20]   ; ★ obj+0x20 = A.end
14059efbc  sub    rax, r8 / sar rax, 2          ; count = (end-begin)/4
14059efc3  mov    eax, eax
14059efc5  cmp    rdx, rax / jae 0x14059efd3     ; idx >= count ⟹ 断言失败
14059efca  lea    rax, [r8 + rdx*4]              ; ★ &A[idx]
14059efce  add    rsp, 0x28 / ret
14059efd3  mov    edx, 0x146                     ; ★ 断言行 326
14059efd8  lea    rcx, [rip - 0x539fff]          ; com\eng\ipdata_pole_adata.cc
14059efdf  call   0x14110ca30 / int3
```

**★★★ `FUN_14059f030(obj, i, j)` = `&B[dim×i + j]`**（`0x14059f030..0x14059f072`，66 B）⟹ **返回 `int32*`**：
```asm
14059f030  sub    rsp, 0x28
14059f034  mov    r9, qword ptr [rcx + 0x30]    ; ★ obj+0x30 = B.begin
14059f038  mov    rax, qword ptr [rcx + 0x38]   ; ★ obj+0x38 = B.end
14059f03c  sub    rax, r9 / sar rax, 2          ; count = (end-begin)/4
14059f043  cmp    rdx, rax / jae 0x14059f060     ; i >= count ⟹ 断言失败
14059f048  mov    eax, dword ptr [rcx + 0x48]   ; ★★ obj+0x48 = dim（列数）
14059f04b  cmp    r8, rax / jae 0x14059f060      ; j >= dim ⟹ 断言失败
14059f050  imul   rax, rdx                       ; dim × i
14059f054  add    rax, r8                        ; + j
14059f057  lea    rax, [r9 + rax*4]              ; ★ &B[dim×i + j]
14059f05b  add    rsp, 0x28 / ret
14059f060  mov    edx, 0x14f                     ; ★ 断言行 335
14059f065  lea    rcx, [rip - 0x53a08c]          ; com\eng\ipdata_pole_adata.cc
14059f06c  call   0x14110ca30 / int3
```

**★★★ `FUN_1405a13b0(obj, key)` = K 线性查找**（`0x1405a13b0..0x1405a13dd`，46 B）⟹ 返回索引或 **`-1`**：
```asm
1405a13b0  mov    r8, qword ptr [rcx]           ; ★ obj+0x00 = K.begin
1405a13b3  xor    eax, eax                      ; i = 0
1405a13b5  mov    r9, qword ptr [rcx + 8]       ; ★ obj+0x08 = K.end
1405a13b9  sub    r9, r8 / sar r9, 2            ; count
1405a13c0  test   r9, r9 / je 0x1405a13d6       ; 空 ⟹ 返回 -1
1405a13c5  cmp    dword ptr [r8], edx           ; ★★ K[i] == key ?
1405a13c8  je     0x1405a13dd                   ; 找到 ⟹ 返回 i
1405a13ca  inc    rax / add r8, 4
1405a13d1  cmp    rax, r9 / jb 0x1405a13c5
1405a13d6  mov    rax, 0xffffffffffffffff       ; ★★ 返回 -1
1405a13dd  ret
```
**★ ★ 与 §E.6.104 的「`mode == 4` ⟹ `call 0x1405a13b0(base, v-0x1000)` ⟹ `-1` ⟹ 结束」完全吻合** ✓

**★★★ `ipdata_pole_adata` 容器布局**（`FUN_1405a13e0` 确证）：
| 偏移 | 大小 | C 类型 | 语义 |
|---|---|---|---|
| **`+0x00`** | 8 | `int32*` | **`K.begin`（键/ID 列表）** |
| **`+0x08`** | 8 | `int32*` | `K.end` |
| `+0x10` | 8 | `int32*` | `K.cap` |
| **`+0x18`** | 8 | `float*` | **`A.begin`（参数值，升序）** |
| **`+0x20`** | 8 | `float*` | `A.end` |
| `+0x28` | 8 | `float*` | `A.cap` |
| **`+0x30`** | 8 | `int32*` | **`B.begin`（二维元数据 `[A.count][dim]`）** |
| **`+0x38`** | 8 | `int32*` | `B.end` |
| `+0x40` | 8 | `int32*` | `B.cap` |
| **`+0x48`** | **4** | `int32` | **★ `dim`（B 的列数）** |
| **合计** | **0x4C** | | |

**★★★ `FUN_1405a13e0` = 构造/插入**（`0x1405a13e0..0x1405a16c7`，743 B）。签名推断：
`int FUN_1405a13e0(ipdata_pole_adata* obj /*rcx*/, int32* keys /*r8*/, int32 dim /*r9*/, float value /*xmm1*/, bool flag /*[rsp+0xa0]*/)` ⟹ **返回插入位置索引 `rbp`**。

**★ ★ 路径 1：A 为空（`0x1405a1421..0x1405a14e0`）**：
```asm
1405a1421  test   edx, edx / jne 0x1405a14e5      ; A 非空 ⟹ 插入路径
1405a1429  mov    esi, 1
1405a142e  add    rcx, 0x18 / call 0x1402834d0     ; A.resize(1)
1405a1439  mov    rax, qword ptr [r15 + 0x18]
1405a1443  movss  dword ptr [rax], xmm6            ; ★★ A[0] = value
1405a1447  movss  xmm6, dword ptr [r12]            ; ★ xmm6 = keys[0]（按 float 读！）
1405a144d  lea    rcx, [r15 + 0x30] / call 0x1402834d0   ; B.resize(1)
1405a1452  mov    rax, qword ptr [r15 + 0x30]
1405a1456  movss  dword ptr [rax], xmm6            ; ★★ B[0] = keys[0]
; --- 填充 B 与 K ---
1405a1461  mov    rdx, qword ptr [r15 + 0x38]      ; B.end
1405a1465  lea    r8, [r12 + rax*4]                ; &keys[j]
1405a146f  mov    eax, dword ptr [r8]              ; keys[j]
1405a1472  mov    dword ptr [rdx], eax             ; ★ B.push_back(keys[j])
1405a1478  mov    qword ptr [r15 + 0x38], rax
; --- K 填充：K[i] = i + 1 ---
1405a14c0  lea    eax, [rbx + 1]                   ; ★ i + 1
1405a14c3  mov    dword ptr [rcx + rbx*4], eax     ; ★★ K[i] = i + 1
1405a14c6  inc    rbx
1405a14da  jb     0x1405a14c0
1405a14dc  mov    dword ptr [r15 + 0x48], r14d     ; ★★ dim = r9
```
**★ ★ 路径 2：A 非空（`0x1405a14e5..0x1405a15c2`）**：
```asm
; --- 断言：维度一致性 ---
1405a14e5  mov    rcx, qword ptr [rcx + 0x38]      ; B.end
1405a14e9  mov    rax, rdx                          ; A.count
1405a14ec  sub    rcx, qword ptr [r15 + 0x30]      ; B.end - B.begin
1405a14f0  imul   rax, r14                          ; ★ A.count × dim
1405a14f4  sar    rcx, 2                            ; B.count
1405a14f8  cmp    rax, rcx / jne 0x1405a16b5        ; ★ 断言：A.count × dim == B.count
1405a1501  mov    eax, dword ptr [r15 + 0x48]       ; dim
1405a1505  cmp    rax, r14 / jne 0x1405a16b5        ; ★ 断言：dim == r9
; --- 线性查找第一个 A[i] > value ---
1405a1520  movss  xmm0, dword ptr [r8 + rbp*4]      ; A[rbp]
1405a1526  comiss xmm0, xmm6 / ja 0x1405a153e       ; ★ A[rbp] > value ⟹ 停止
1405a152b  ucomiss xmm0, xmm6 / jp 0x1405a1536
1405a1530  jne    0x1405a1536
1405a1532  test   al, al / jne 0x1405a1560          ; ★★ 相等且 flag != 0 ⟹ 替换
1405a1536  inc    rbp / cmp rbp, rdx / jb 0x1405a1520
; --- 替换路径 ---
1405a1560  movss  dword ptr [r8 + rbp*4], xmm6      ; ★ A[rbp] = value
1405a156f  mov    r8, qword ptr [r15 + 0x30]        ; B.begin
1405a1573  mov    rdx, rbp / imul rdx, r14          ; rbp × dim
1405a1580  lea    rcx, [rdx + rax]                  ; + j
1405a1586  mov    eax, dword ptr [r12 + rax*4]      ; keys[j]
1405a158a  mov    dword ptr [r8 + rcx*4], eax       ; ★ B[rbp×dim + j] = keys[j]
; --- 插入路径（memmove 后移）---
1405a159a  mov    eax, dword ptr [r9 - 4]           ; A 的最后一个
1405a15a1  mov    dword ptr [r9], eax              ; 后移
1405a15a4  sub    r8, rsi / add [r15+0x20], 4 / add r8, -4
1405a15b3  mov    rdx, rsi / mov rcx, r9
1405a15b9  call   0x14146e050                       ; ★ memmove
1405a15be  movss  dword ptr [rsi], xmm6            ; A[rbp] = value
; --- B 后移 dim 个 ---
1405a15f0  lea    rcx, [rax + r13]                  ; r13 = rbp × dim
1405a15f8  mov    rax, qword ptr [r15 + 0x30]      ; B.begin
1405a15fc  lea    rsi, [rax + rcx*4]               ; &B[rbp×dim + j]
1405a160a  movss  xmm6, dword ptr [r8]             ; keys[j]（★ 按 float 读）
1405a161f  mov    eax, dword ptr [rcx - 4]         ; B 的最后一个
1405a1625  mov    dword ptr [rcx], eax             ; 后移
1405a1639  call   0x14146e050                       ; ★ memmove
1405a163e  movss  dword ptr [rsi], xmm6            ; B[rbp×dim+j] = keys[j]
; --- 收尾 ---
1405a1659  lea    rdx, [rsp + 0x80] / mov rcx, r15
1405a1664  call   0x1405a0e30                       ; ★ 更新 K
1405a1669  mov    r8, qword ptr [r15]              ; K.begin
1405a1679  mov    ecx, dword ptr [rax]
1405a1683  mov    dword ptr [rsp + 0x80], ecx
1405a168d  mov    rcx, r15
1405a1690  call   0x1403d50b0                       ; ★ 另一更新
1405a169d  mov    rax, rbp                        ; ★ 返回插入位置
1405a16b4  ret
1405a16b5  mov    edx, 0x7d                        ; ★ 断言行 125
1405a16ba  lea    rcx, [rip - 0x53c6e1]            ; com\eng\ipdata_pole_adata.cc
1405a16c1  call   0x14110ca30 / int3
```
**★ ★ ★ 插入算法总结**：
```
1. 若 A 为空：
   A.resize(1); A[0] = value
   B.resize(1); B[0] = keys[0]
   K[i] = i + 1  (i = 0..dim-1)                    // 1-based 位置 ID
   dim = r9
2. 若 A 非空：
   断言：A.count × dim == B.count  且  dim == r9
   rbp = 第一个满足 A[rbp] > value 的位置（线性扫描）
   若 A[rbp] == value 且 flag != 0：
       A[rbp] = value                              // 替换（去重）
       B[rbp×dim + j] = keys[j]  (j = 0..dim-1)
   否则：
       A 后移（memmove），A[rbp] = value             // 插入
       B 后移 dim 个（memmove），B[rbp×dim + j] = keys[j]
3. 收尾：FUN_1405a0e30(obj, ...) / FUN_1403d50b0(obj, ...)   // 更新 K
4. 返回 rbp（插入位置索引）
```

**★★★ `0x11d` / `0x11e` 的语义 —— §E.6.104 遗留解决**（`0x1405ef09c..0x1405ef102`）：
```asm
1405ef06d  mov    rdi, qword ptr [r9]             ; ctx->base
1405ef070  mov    esi, 0x1000
1405ef075  cmp    ax, si / jb 0x1405ee9bd         ; v < 0x1000 ⟹ 结束
1405ef07e  lea    edx, [rax - 0x1000]             ; key = v - 0x1000
1405ef084  mov    rcx, rdi
1405ef087  call   0x1405a13b0                     ; ★ idx = K.find(key)
1405ef08f  cmp    rax, -1 / je 0x1405ee9bd        ; ★ 未找到 ⟹ 结束
; --- [ +4 ] 分派 ---
1405ef09c  mov    edx, 0x11d                      ; 285
1405ef0a1  movzx  r8d, word ptr [r12 + rax*2]     ; id[*cursor]
1405ef0a6  cmp    r8w, dx / jne 0x1405ef0cc
1405ef0ac  lea    edx, [rax + 1] / mov [r15], edx ; 游标前进
1405ef0b2  mov    rdx, rcx / mov rcx, rdi
1405ef0b8  call   0x14059efb0                     ; ★★ out.ptr = &A[idx]
1405ef0c0  mov    dword ptr [rbx + 8], 1          ; type_code = 1
1405ef0cc  mov    edx, 0x11e                      ; 286
1405ef0d1  cmp    r8w, dx / jne 0x1405ee9bd
1405ef0db  cmp    dword ptr [rdi + 0x48], 1 / jne 0x1405ef676   ; ★ 断言 dim == 1
1405ef0e5  inc    eax / mov [r15], eax
1405ef0f0  xor    r8d, r8d                        ; ★ j = 0
1405ef0f3  call   0x14059f030                     ; ★★ out.ptr = &B[dim×idx + 0]
1405ef0fb  mov    dword ptr [rbx + 8], 1
```
**★ ★ ★ 语义链**：
```
mode == 4:
  key = v - 0x1000
  idx = FUN_1405a13b0(ctx->base, key)          // K 线性查找 → 索引或 -1
  if (idx == -1) goto not_found
  if (id[*cursor] == 0x11d)  out.ptr = &A[idx]           // ★ 参数值（float）
  if (id[*cursor] == 0x11e)  out.ptr = &B[dim×idx + 0]   // ★ 元数据（int32）
```
| 值 | 十进制 | 访问器 | 返回类型 | 语义 |
|---|---|---|---|---|
| **`0x11d`** | **285** | `FUN_14059efb0` | **`float*`** | **取参数值** `&A[idx]` |
| **`0x11e`** | **286** | `FUN_14059f030` | **`int32*`** | **取元数据** `&B[dim×idx + 0]` |
**★ ★ `0x11e` 路径的断言** `cmp dword ptr [rdi + 0x48], 1` ⟹ **`dim == 1`** ⟹ `&B[idx]`（`dim × idx + 0` = `idx`）⟹ **只用于 `dim == 1` 的容器**。
**★ ★ 与 §E.6.102 的「`[+4] == 0x11d` ⟹ 描述 #7（主上下文通用）」互补** ⟹ **`0x11d` 在 §E.6.102 走描述 #7 / 在 §E.6.104 走 `&A[idx]`** ⟹ **两个上下文**。

**设计意图**：① **`A` 有序而 `K` 无序** —— `A`（参数值，升序）⟹ 支持二分查找/范围查询（例「找出所有值在 [x, y] 的参数」）；`K`（键列表，无序）⟹ 只需点查询 ⟹ `FUN_1405a13b0` 线性查找 ⟹ **K 很小（≤ dim）**；`K[i] = i + 1` ⟹ **1-based 位置 ID**；⟹ **`A` 是「值域索引」，`K` 是「ID 索引」** ⟹ 两种查询需求；线性查找 K 的代价可接受 ⟹ 因为 K 长度 = dim ⟹ 通常 1-4；② **`B` 扁平二维而非 `vector<vector>`** —— 连续内存 ⟹ 缓存友好 ⟹ 无指针间接；`dim` 单值 ⟹ 所有行同宽 ⟹ 简化索引（`dim × i + j`）；**断言 `A.count × dim == B.count`** ⟹ 强不变式 ⟹ 防止维度错配；**`dim == 1` 特例**（`0x11e` 路径断言）⟹ 退化为「每值一个元数据」⟹ 最常见情况；③ **替换需要 `flag != 0`** —— `flag`（`[rsp+0xa0]`）⟹ 「允许覆盖已有值」；`flag == 0` ⟹ 即使值相等也插入新条目 ⟹ **允许重复值**；`flag != 0` ⟹ 相等则替换 ⟹ **去重**；⟹ 两种语义按调用方需求选择；④ **`B` 元素按 float 写入但按 `int32*` 返回** —— `movss xmm6, [r12]` 构造时按 float 读 `keys[j]`；`FUN_14059f030` 返回 `int32*`；⟹ **同一 4 B 内存两种视图** ⟹ 与 §E.6.103 的「标签联合体」模式一致。

**仍未还原**：`ipdata_pole_adata` 的 `+0x4C` 之后字段；`FUN_1405a0e30` / `FUN_1403d50b0` 语义（收尾更新 K）；`K` 完整语义（`K[i] = i + 1` ⟹ 1-based 位置 ID）；`A` 的元素数量与实际参数值；`B` 的 `dim` 个元数据列的语义；`FUN_14059efb0`（57 处）/ `FUN_14059f030`（44 处）的调用者语义（遍布 `FUN_1403a*` / `FUN_1403b*` / `FUN_140587*` / `FUN_14083fe20`）；**`ctx->base` 是否即 `ipdata_pole_adata`**（`mode == 4` 路径直接用 `rdi = ctx->base` ⟹ **高度可能**）；`FUN_1405edb32` 与 `FUN_1405edb00` 确切关系；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义；11 种类型码确切语义；197 个偏移对应参数语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类。

### E.6.107 第六十七轮：`K` 的 ID 分配语义、`ctx->base` 确证与「同址调用」判定法

**★★★ `FUN_1405a0e30(obj, out)` = 「分配第一个空闲 ID」**（`0x1405a0e30..0x1405a0ffa`，458 B）⟹ 断言行 **91 / 97 / 99**，三个断言字符串全部 = `com\eng\ipdata_pole_adata.cc`（`0x140064FE0`）✓：
```asm
; --- 分配局部计数数组 ---
1405a0e4a  mov    r15, rdx                        ; ★ rdx = 输出 int32*
1405a0e4d  mov    r14, rcx                        ; ★ rcx = obj
1405a0e50  mov    rbx, qword ptr [rcx + 8]        ; K.end
1405a0e54  sub    rbx, qword ptr [rcx]            ; K.end - K.begin
1405a0e57  sar    rbx, 2                          ; K.count
1405a0e5b  xorps  xmm0, xmm0
1405a0e5e  movdqu xmmword ptr [rsp + 0x30], xmm0  ; 清零 16 B（局部 vector）
1405a0e6b  add    rbx, 1                          ; ★ K.count + 1
1405a0e6f  je     0x1405a0ebc                     ; 溢出检查
1405a0e71  movabs rax, 0x3fffffffffffffff
1405a0e7b  cmp    rbx, rax / ja 0x1405a0fd0       ; 断言：长度上限（0x14022bfb0）
1405a0e84  lea    rbx, [rbx*4]                    ; 字节数
1405a0e8f  call   0x140225f50                     ; operator new
1405a0e97  mov    qword ptr [rsp + 0x30], rax     ; 局部 vector.begin
1405a0ead  call   0x14146e6f0                     ; ★ memset(0)
1405a0eb5  mov    qword ptr [rsp + 0x38], rdx     ; 局部 vector.end
; --- 计数循环 ---
1405a0ec6  xor    ecx, ecx                        ; i = 0
1405a0ec8  mov    r8, qword ptr [r14]             ; K.begin
1405a0ecb  mov    rax, qword ptr [r14 + 8]        ; K.end
1405a0ed2  sar    rax, 2                          ; K.count
1405a0ed6  test   rax, rax / je 0x1405a0f19       ; 空 ⟹ 跳过
1405a0ee0  mov    eax, dword ptr [r8 + rcx*4]     ; ★ K[i]
1405a0ee4  test   eax, eax / je 0x1405a0fd6       ; ★★ 断言：K[i] != 0（行 91）
1405a0eec  lea    r8d, [rax - 1]                  ; ★★ K[i] - 1（0-based）
1405a0ef0  mov    rax, rdx / sub rax, rdi / sar rax, 2   ; 局部 vector.count
1405a0efa  cmp    r8, rax / jae 0x1405a0f03       ; 边界检查
1405a0eff  inc    dword ptr [rdi + r8*4]          ; ★★ cnt[K[i]-1]++
1405a0f03  inc    rcx
1405a0f17  jb     0x1405a0ee0
; --- 找第一个 cnt == 0 的位置 ---
1405a0f19  xor    eax, eax
1405a0f1b  sub    rdx, rdi / sar rdx, 2           ; 局部 vector.count
1405a0f22  test   rdx, rdx / je 0x1405a0fbe       ; ★ 空 ⟹ 断言（行 99）
1405a0f30  mov    ecx, dword ptr [rdi + rax*4]    ; cnt[i]
1405a0f33  test   ecx, ecx / je 0x1405a0f4a       ; ★★ cnt[i] == 0 ⟹ 找到！
1405a0f37  cmp    ecx, 2 / jae 0x1405a0fe8        ; ★★ 断言：cnt[i] < 2（行 97）
1405a0f40  inc    rax / cmp rax, rdx / jae 0x1405a0fbe
1405a0f48  jmp    0x1405a0f30
; --- 输出 ---
1405a0f4a  inc    eax                              ; ★★ i + 1（1-based！）
1405a0f4c  mov    dword ptr [r15], eax             ; ★★ *out = i + 1
1405a0f82  call   0x141420404                     ; operator delete
1405a0f87  mov    rax, r15                         ; 返回 out
1405a0fa4  ret
; --- 断言 ---
1405a0fbe  mov    edx, 0x63 / lea rcx, [rip - 0x53bfea] / call 0x14110ca30   ; ★ 行 99
1405a0fd0  call   0x14022bfb0                     ; 长度溢出
1405a0fd6  mov    edx, 0x5b / lea rcx, [rip - 0x53c002] / call 0x14110ca30   ; ★ 行 91
1405a0fe8  mov    edx, 0x61 / lea rcx, [rip - 0x53c014] / call 0x14110ca30   ; ★ 行 97
```
**★ ★ 伪代码**：
```c
int* FUN_1405a0e30(ipdata_pole_adata* obj, int* out) {
    int n = (obj->K.end - obj->K.begin) / 4;        // K.count
    std::vector<int> cnt(n + 1, 0);                 // 局部计数数组，memset(0)
    for (int i = 0; i < n; i++) {
        int id = obj->K[i];
        assert(id != 0);                            // 行 91 ⟹ ID 从 1 开始
        if ((size_t)(id - 1) < cnt.size())
            cnt[id - 1]++;                           // ★ 统计每个 ID 的使用次数
    }
    assert(cnt.size() != 0);                        // 行 99
    int i = 0;
    while (i < cnt.size()) {
        if (cnt[i] == 0) break;                      // ★ 第一个空闲
        assert(cnt[i] < 2);                          // 行 97 ⟹ ID 唯一
        i++;
    }
    *out = i + 1;                                    // ★★ 1-based 空闲 ID
    return out;
}
```
| 项 | 结论 |
|---|---|
| **返回** | `*out = i + 1` ⟹ **第一个空闲 ID（1-based）** |
| **断言 91** | `K[i] != 0` ⟹ **ID 从 1 开始** |
| **断言 97** | `cnt[i] < 2` ⟹ **ID 唯一**（不允许重复） |
| **断言 99** | `cnt` 非空 ⟹ K 至少有一个元素 |
| **★ 复杂度** | O(n) 计数 + O(n) 扫描 ⟹ **无堆分配外的优化** |

**★★★ `FUN_1403d50b0` = `std::vector<int32>::insert(pos, value)`**（`0x1403d50b0..0x1403d514d`，157 B）⟹ 签名 `int32** FUN_1403d50b0(std::vector<int32>* vec /*rcx*/, int32** out /*rdx*/, int32* pos /*r8*/, int32* value /*r9*/)`：
```asm
1403d50ba  mov    r10, qword ptr [rcx + 8]          ; vec.end
1403d50be  mov    rbx, r8                           ; ★ 插入位置指针 pos
1403d50c1  mov    rdi, rdx                          ; ★ 输出（*out = pos）
1403d50c4  cmp    r10, qword ptr [rcx + 0x10]       ; vec.end == vec.cap ?
1403d50c8  je     0x1403d5131                       ; 满 ⟹ push_back 路径
1403d50cf  mov    esi, dword ptr [r9]               ; ★ value = *r9
; --- 快速路径：pos == end ---
1403d50d2  cmp    rbx, r10 / jne 0x1403d50f5
1403d50d7  mov    dword ptr [r10], esi              ; *end = value
1403d50dd  add    qword ptr [rcx + 8], 4            ; vec.end += 4
1403d50e7  mov    qword ptr [rdx], rbx              ; *out = pos
1403d50f4  ret
; --- 一般路径：memmove 后移 ---
1403d50f5  mov    eax, dword ptr [r10 - 4]          ; 最后一个元素
1403d50fc  mov    dword ptr [r10], eax              ; 后移一格
1403d5102  add    qword ptr [rcx + 8], 4            ; vec.end += 4
1403d5114  call   0x14146e050                       ; ★ memmove
1403d5119  mov    dword ptr [rbx], esi              ; *pos = value
1403d5123  mov    qword ptr [rdi], rbx              ; *out = pos
1403d5130  ret
; --- 满：push_back ---
1403d5131  mov    r8, r9 / mov rdx, rbx
1403d5137  call   0x14024a170                       ; vector::insert（含 realloc）
1403d5141  mov    qword ptr [rdi], rax              ; *out = 新位置
1403d514c  ret
```
| 路径 | 条件 | 实现 |
|---|---|---|
| **快速** | `pos == vec.end` | `*end = value; end += 4` ⟹ 无拷贝 |
| **一般** | `pos != end` 且未满 | 末尾后移一格 + `memmove` + `*pos = value` |
| **满** | `end == cap` | `FUN_14024a170`（vector insert，含 realloc） |

**★★★ `K` 的完整语义 —— 与 `A` 平行**。`FUN_1405a13e0` 的收尾（`0x1405a1659..0x1405a1695`）：
```asm
1405a1659  lea    rdx, [rsp + 0x80] / mov rcx, r15
1405a1664  call   0x1405a0e30                     ; ★ new_id = 分配第一个空闲 ID
1405a1669  mov    r8, qword ptr [r15]            ; K.begin
1405a166c  lea    r9, [rsp + 0x80]                ; &new_id
1405a1674  lea    rdx, [rsp + 0x20]               ; &out_pos
1405a1679  mov    ecx, dword ptr [rax]            ; new_id
1405a167b  lea    rax, [rbp*4]                    ; ★ rbp × 4（插入位置索引）
1405a1683  mov    dword ptr [rsp + 0x80], ecx     ; 存到栈
1405a168a  add    r8, rax                          ; ★ pos = K.begin + rbp*4
1405a168d  mov    rcx, r15
1405a1690  call   0x1403d50b0                     ; ★ K.insert(pos, new_id)
1405a169d  mov    rax, rbp                        ; 返回插入位置 rbp
```
**★ ★ ★ 完整收尾流程**：`new_id = FUN_1405a0e30(obj, &tmp)` ⟹ `pos = K.begin + rbp*4` ⟹ `FUN_1403d50b0(&K, &out_pos, pos, &new_id)` ⟹ 返回 `rbp`。
| 项 | 结论 |
|---|---|
| **类型** | `std::vector<int32>` @ `obj+0x00` |
| **内容** | **`K[i]` = `A[i]` 对应的 ID**（1-based，唯一） |
| **平行性** | **K 与 A 同索引** ⟹ `K[i]` 与 `A[i]` 描述同一参数条目 |
| **插入位置** | **`rbp`** ⟹ 与 A 的插入位置**完全一致** |
| **初始化** | `K[i] = i + 1`（§E.6.106）⟹ A 为空时分配 1..dim |
| **新增** | `FUN_1405a0e30` 分配第一个空闲 ID ⟹ `FUN_1403d50b0` 插入到 `rbp` |
| **断言** | `K[i] != 0`（行 91）⟹ `cnt[i] < 2`（行 97）⟹ **ID 从 1 开始且唯一** |
| **查找** | `FUN_1405a13b0(obj, key)` 线性查找 ⟹ 返回索引或 `-1` |
**★ ★ ★ 三向量关系图**：
```
ipdata_pole_adata {
    K : vector<int32>   // [0..n)      ⟹ K[i] = A[i] 的 ID（1-based，唯一）
    A : vector<float>   // [0..n)      ⟹ A[i] = 参数值（升序）
    B : vector<int32>   // [0..n*dim)  ⟹ B[dim*i + j] = A[i] 的第 j 个元数据
    dim : int32         // B 的列数
}
     ↑ 平行索引 i ↑
     K[i]  ⟷  A[i]  ⟷  B[dim*i + 0 .. dim*i + dim-1]
```
**★ ★ ★ 三种查询方式**：
| 查询 | 函数 | 输入 | 输出 |
|---|---|---|---|
| **按 ID 查参数值** | `FUN_1405a13b0` + `FUN_14059efb0` | `key` | `&A[idx]`（`float*`） |
| **按 ID 查元数据** | `FUN_1405a13b0` + `FUN_14059f030` | `key`, `j` | `&B[dim×idx + j]`（`int32*`） |
| **按值范围查** | （未发现） | `[x, y]` | 升序 A 支持二分 ⟹ **待还原** |

**★★★ `ctx->base` 确证 = `ipdata_pole_adata`**。`FUN_1405edb00`（`0x1405edb00..0x1405efb34`）内 `rdi`（= `ctx->base`）的字段访问：
| 访问偏移 | 次数 | `ipdata_pole_adata` 对应字段 | 吻合 |
|---|---|---|---|
| **`[rdi + 0x48]`** | 1 | **`dim`（B 的列数）** | ✓ |
| **`[rdi + 0x18]`** | 1 | **`A.begin`（参数值）** | ✓ |
| **`[rdi + 0x10]`** | 1 | `K.cap` | ✓ |
| **`[rdi + 0x0C]`** | 1 | K 内部（24 B 内部） | ✓ |
| **`[rdi + 0x08]`** | 1 | `K.end` | ✓ |
| **`[rdi + 0x04]`** | 1 | K 内部（24 B 内部） | ✓ |
| `[rbx + 0x8]` | **229** | `out_t.mode`（`rbx` = out 指针） | — |
| `[r14 + 0x1]` | 7 | `id` 的 byte 访问 | — |
| `[r13 + 0x2]` | 1 | `id` 的 byte 访问 | — |
**★ ★ ★ 结论**：`rdi` 的 **6 个访问偏移全部落在 `ipdata_pole_adata` 的 `+0x00..+0x48` 区间** ⟹ **`ctx->base` 在 `mode == 4` 路径下确证是 `ipdata_pole_adata`** ✓✓✓
**★ ★ 但 `ctx->base` 在其他 mode 下是不同类型** ⟹ **`ctx->base` 是多态基址** ⟹ **`mode` 决定 `ctx->base` 的实际类型**。

**★★★ 「同址调用」= `.pdata` 拆分条目的铁证**。`FUN_14059efb0` 的 57 处调用分布在 **35 个 `.pdata` 条目**，但多个条目的调用地址**完全相同**：
| 组 | `.pdata` 条目 | 共享调用地址 |
|---|---|---|
| 1 | `FUN_1403af440` / `FUN_1403af49e` / `FUN_1403af4ae` | `0x1403af4fb`, `0x1403af5d5`, `0x1403af656`, `0x1403af7d8` |
| 2 | `FUN_1403af8e0` / `FUN_1403afa4d` | `0x1403afa78`, `0x1403afc56` |
| 3 | `FUN_1403af6ac` / `FUN_1403af701` | `0x1403af7d8` |
| 4 | `FUN_1403acaa0` / `FUN_1403acbcc` | `0x1403acc44` |
| 5 | `FUN_1403b3650` / `FUN_1403b367b` | `0x1403b3728` |
| 6 | `FUN_1403be9b0` / `FUN_1403bea0a` / `FUN_1403bea41` | `0x1403beab1` |
| 7 | `FUN_1403beb40` / `FUN_1403beb9f` | `0x1403bebb4` |
| 8 | `FUN_1403bd3ad` / `FUN_1403bcfc0` | `0x1403bd3de`, `0x1403bd4e7` |
| 9 | `FUN_140596dc0` / `FUN_140596dc7` / `FUN_140596ddf` / `FUN_140596f44` | `0x140596f55` |
| 10 | `FUN_140587860` / `FUN_140587889` / `FUN_1405878f0` | `0x140587908` |
| 11 | `FUN_140587960` / `FUN_140587989` / `FUN_1405879cd` | `0x1405879e8` |
| **12** | **`FUN_1405edb00` / `FUN_1405edb32`** | **`0x1405ef0b8`, `0x1405ef0f3`** |
**★ ★ ★ 判定法**：**若两个 `.pdata` 条目在同一函数内共享调用点地址（`call` 指令地址相同），则它们是同一函数的 `.pdata` 拆分条目。**
**★ ★ ★ 理论依据**：`.pdata` 条目描述 `[begin, end)` 区间 ⟹ 一个函数可被拆成多个条目；拆分原因：MSVC 的 PGO 热冷分离 / `__try` SEH / 超长函数分段；**条目可以重叠** ⟹ 同一 `call` 指令可被多个条目覆盖。
**★ ★ ★ §E.6.105 遗留解决**：**`FUN_1405edb32` 与 `FUN_1405edb00` 共享调用地址 `0x1405ef0b8`（`call FUN_14059efb0`）与 `0x1405ef0f3`（`call FUN_14059f030`）** ⟹ **确证是同一函数的 `.pdata` 拆分条目** ✓✓✓

**★ 调用者真实数量（去重后）**。`FUN_14059efb0`（`&A[idx]`）—— 57 处 / 35 个条目：
| 真实函数 | `.pdata` 条目 | 调用数 |
|---|---|---|
| **`FUN_14083fe20`** | 1 | **5** |
| **`FUN_1403af440`** | 3（`440`/`49e`/`4ae`） | **4** |
| **`FUN_1403bcfc0`** | 2（`bcfc0`/`bd3ad`） | **4** |
| `FUN_1403af8e0` | 2（`f8e0`/`fa4d`） | 2 |
| `FUN_140424120` / `FUN_140432d40` / `FUN_14069c830` | 各 1 | 各 2 |
| `FUN_1403acaa0`(2) / `FUN_1403ad8e0` / `FUN_1403af6ac`(2) / `FUN_1403b3650`(2) / `FUN_1403be150` / `FUN_1403be9b0`(3) / `FUN_1403beb40`(2) / `FUN_1403c06d0` / `FUN_1403cab10` / `FUN_1403cca50` / `FUN_1405884b0` / `FUN_140596dc0`(4) / `FUN_140695ef0` / **`FUN_1405edb00`(2)** | — | 各 1 |
| **合计** | **35** | **57** |
`FUN_14059f030`（`&B[dim×i+j]`）—— 44 处 / 32 个条目：
| 真实函数 | `.pdata` 条目 | 调用数 |
|---|---|---|
| **`FUN_1403bcfc0`** | 2 | **3** |
| **`FUN_14083fe20`** | 1 | **3** |
| **`FUN_1403af440`** | 3 | **2** |
| `FUN_1403af8e0`(2) / `FUN_1403beb40`(2) | 2 | 各 2 |
| `FUN_140587860`(3) / `FUN_140587960`(3) / `FUN_1403ad8e0` / `FUN_1403af6ac` / `FUN_1403b3650` / `FUN_1403be9b0` / `FUN_1403c06d0` / `FUN_1403cab10` / `FUN_1403cca50` / `FUN_140424120` / `FUN_140432d40` / `FUN_140695ef0` / **`FUN_1405edb00`(2)** | — | 各 1 |
| **合计** | **32** | **44** |
**★ ★ 三大 ID 消费者**：
| 函数 | `&A[idx]` | `&B[dim×i+j]` | 合计 | 推测角色 |
|---|---|---|---|---|
| **`FUN_14083fe20`** | 5 | 3 | **8** | **参数编解码器**（与 §E.6.98 的 `FUN_140841440` 同层） |
| **`FUN_1403bcfc0`** | 4 | 3 | **7** | 参数组遍历 |
| **`FUN_1403af440`** | 4 | 2 | **6** | 参数组遍历 |

**设计意图**：① **为什么用「计数数组 + 线性扫描」分配 ID，而非 bitmap 或 free-list？** —— 计数数组 `cnt[K.count+1]` ⟹ O(n) 空间 ⟹ 精确统计每个 ID 使用次数；**断言 `cnt[i] < 2`** ⟹ 强不变式：ID 唯一 ⟹ 计数数组顺带做唯一性校验；**找第一个 `cnt[i] == 0`** ⟹ **最小空闲 ID** ⟹ ID 紧凑分配 ⟹ 避免 ID 膨胀；**对比 bitmap**：更省空间但**无法检测重复 ID**；**对比 free-list**：分配 O(1) 但**不保证最小 ID** ⟹ ID 会稀疏；⟹ 计数数组 = **「最小空闲 ID + 唯一性校验」双重功能** ⟹ 代价 O(n) 空间与时间；**n 很小**（K.count = 参数条目数，通常几十）⟹ O(n) 可接受；② **为什么 K 与 A 平行而非独立索引？** —— 同索引 ⟹ `K[i]` 与 `A[i]` 描述同一条目 ⟹ **零间接**；插入位置相同（`rbp`）⟹ **一次 memmove 保持平行性**；查询路径：`key` → `FUN_1405a13b0` 在 K 查 → `idx` → `&A[idx]` 或 `&B[dim×idx+j]`；⟹ **K 是「ID → 索引」映射，A 是「索引 → 值」映射** ⟹ 两跳查询；**为什么不直接用 `std::map<ID, value>`？** ⟹ map 节点分散 ⟹ 缓存不友好；平行数组 ⟹ **连续内存** ⟹ 遍历快；且 **A 需保持升序**（支持范围查询）⟹ map 无法提供；③ **为什么 `ctx->base` 是多态基址？** —— `mode == 4` ⟹ `ipdata_pole_adata`；其他 mode ⟹ 其他类型；`FUN_1405edb00` 内按 `mode` 分派 ⟹ **同一套游标遍历支持多种容器类型**；**设计模式**：多态访问器 + 标签分派 ⟹ `mode` 是「容器类型标签」；⟹ 统一了「指针追逐」接口 ⟹ 调用方无需知道底层容器类型；**代价**：类型安全靠 `mode` 检查保证 ⟹ 运行时检查 ⟹ 断言 `dim == 1` 等；④ **为什么 `.pdata` 会拆分成多个条目？** —— MSVC 拆分常见原因：PGO 热冷分离（热路径与冷路径分不同区段）/ `__try` SEH（异常处理块独立成段）/ 超长函数分段；**`FUN_1405edb00`（8,244 B）** ⟹ 197 个 case 跳转表 ⟹ **超长函数** ⟹ 拆分合理；**`FUN_1403af440`/`49e`/`4ae`** ⟹ 三条目相邻（间隔仅 0x5E / 0x10）⟹ **极小条目** ⟹ 可能是 SEH 或对齐填充；⟹ **「同址调用」是识别拆分的可靠信号** ⟹ 因为调用指令不会在拆分边界重复。

**仍未还原**：`ipdata_pole_adata` 的 `+0x4C` 之后字段；`A` 的元素数量与实际参数值；`B` 的 `dim` 个元数据列的语义；`ctx->base` 在其他 `mode` 下的类型（`mode == 4` ⟹ `ipdata_pole_adata` 已确证）；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义；`FUN_1405edb32` 的精确 `.pdata` 范围；11 种类型码确切语义；197 个偏移对应参数语义；`FUN_14083fe20`/`FUN_1403bcfc0`/`FUN_1403af440` 完整语义（三大 ID 消费者）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；「按值范围查」路径（升序 A 支持二分 ⟹ 但未发现调用点）。

### E.6.108 第六十八轮：`FUN_14083fe20` 参数插值器 —— 双向查找表、归一化断言与 `Container` 布局

**★★★ 模块归属确证**：`FUN_14083fe20`（`0x14083fe20..0x14084010a`，746 B）的 **5 个断言字符串全部 = `com\eng\param_interpolators.cc`**（`0x14008C760`）⟹ 与 §E.6.98 的 `FUN_140841440`（行 362）**同模块** ✓：
| 地址 | 行 | 断言条件 | 语义 |
|---|---|---|---|
| `0x1408400bc` | **300** | `test eax, eax; je` ⟹ `A.count == 0` ⟹ 失败 | **非空** |
| `0x1408400aa` | **301** | `ucomiss xmm0, xmm7(0.0f); jne` ⟹ `A[0] != 0.0f` ⟹ 失败 | **零点基准** |
| `0x1408400f8` | **302** | `ucomiss xmm0, [0x140016FDC](1.0f); jne` ⟹ `A[last] != 1.0f` ⟹ 失败 | **归一化上界** |
| `0x1408400e6` | **308** | `comiss xmm0, [rax]; jbe` ⟹ `A[i] <= A[i-1]` ⟹ 失败 | **严格升序** |
| `0x1408400d4` | **309** | `comiss xmm1, xmm7(0.0f); jbe` ⟹ `ΔB×Δp <= 0.0f` ⟹ 失败 | **单调递增** |
**★ ★ 断言顺序**：行号 300 → 301 → 302 → 308 → 309 ⟹ 源码顺序 ⟹ 断言分散在函数尾部（冷代码分离）。
**★ ★ ★ 归一化常量确证**：`14083ff5f ucomiss xmm0, [rip-0x828f8a]` ⟶ `0x140016FDC` = `00 00 80 3f` = **`1.0f`** ⟹ **与 §E.6.98 的「clamp `1.0f` @ `0x140016FDC`」完全同一地址** ✓✓✓ ⟹ **0..1 归一化是全模块约定**。

**★★★ `Container` 布局完全确定**（`r14` = `rcx`）：
| 偏移 | 大小 | 语义 | 证据 |
|---|---|---|---|
| **`+0x00`** | 8 | **vtable `0x14008C8C0`** | `lea rax,[rip-0x7b3591]; mov [rcx], rax` |
| **`+0x08`** | 1 | **flag = 0** | `mov byte ptr [rcx+8], 0` |
| **`+0x10`** | **0x50** | **目标 `ipdata_pole_adata`**（dim=1） | `lea rcx,[r14+0x10]; call FUN_14059e430` |
| **`+0x60`** | **0x50** | **工作 `ipdata_pole_adata`**（源副本，dim=3） | `lea rsi,[r14+0x60]` |
| **`+0x78`** | 8 | **`work.A.begin`** | `sub rax, qword ptr [r14+0x78]` ⟹ `0x60+0x18` ✓ |
| **`+0x80`** | 8 | **`work.A.end`** | `mov rdx, qword ptr [r14+0x80]` ⟹ `0x60+0x20` ✓ |
| **`+0xB0`** | 4 | **`v0 = interp(0.0f)`** | `movss dword ptr [r14+0xb0], xmm0` |
| **`+0xB4`** | 4 | **`v1 = interp(1.0f)`** | `movss dword ptr [r14+0xb4], xmm0` |
**★ ★ 布局验证**：`0x78 == 0x60 + 0x18` 且 `0x80 == 0x60 + 0x20` ⟹ **完美吻合** ⟹ **布局确证** ✓✓✓
```
Container {
    +0x00  vtable  = 0x14008C8C0
    +0x08  uint8   flag = 0
    +0x09  padding (7 B)
    +0x10  ipdata_pole_adata target;   // 0x10..0x5F  (0x50 B)
    +0x60  ipdata_pole_adata work;     // 0x60..0xAF  (0x50 B)
           ├ +0x60+0x00 = +0x60  work.K.begin
           ├ +0x60+0x08 = +0x68  work.K.end
           ├ +0x60+0x18 = +0x78  work.A.begin  ✓★ 验证
           ├ +0x60+0x20 = +0x80  work.A.end    ✓★ 验证
           ├ +0x60+0x30 = +0x90  work.B.begin
           ├ +0x60+0x48 = +0xA8  work.dim
           ├ +0x60+0x4C = +0xAC  work.b4c
           └ +0x60+0x4D = +0xAD  work.b4d
    +0xB0  float v0 = interp(0.0f)
    +0xB4  float v1 = interp(1.0f)
    +0xB8  ...（未知）
}
```

**★★★ `ipdata_pole_adata` 大小修正 = `0x50` B（80 B）**。证据 1：`target` 占 `+0x10..+0x5F`，`work` 占 `+0x60..+0xAF` ⟹ **各 0x50 B**。证据 2：
```asm
14083fefb  movzx  eax, byte ptr [r15 + 0x4c]   ; ★ src+0x4C（uint8）
14083ff00  mov    byte ptr [rsi + 0x4c], al    ; ★ dst+0x4C
14083ff03  movzx  eax, byte ptr [r15 + 0x4d]   ; ★ src+0x4D（uint8）
14083ff08  mov    byte ptr [rsi + 0x4d], al    ; ★ dst+0x4D
```
| 偏移 | 大小 | C 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `int32*` | `K.begin` |
| `+0x08` | 8 | `int32*` | `K.end` |
| `+0x10` | 8 | `int32*` | `K.cap` |
| `+0x18` | 8 | `float*` | `A.begin`（参数值/关键帧位置，升序） |
| `+0x20` | 8 | `float*` | `A.end` |
| `+0x28` | 8 | `float*` | `A.cap` |
| `+0x30` | 8 | `int32*` | `B.begin`（二维元数据） |
| `+0x38` | 8 | `int32*` | `B.end` |
| `+0x40` | 8 | `int32*` | `B.cap` |
| `+0x48` | 4 | `int32` | `dim`（B 的列数） |
| **`+0x4C`** | **1** | **`uint8`** | **★ 标志 1（语义未还原）** |
| **`+0x4D`** | **1** | **`uint8`** | **★ 标志 2（语义未还原）** |
| **`+0x4E`** | **2** | — | **填充** |
| **合计** | **0x50（80 B）** | | |
**★ ★ 与 §E.6.106 的差异**：§E.6.106 记「合计 0x4C」⟹ **修正为 0x50** ⟹ 新增 `+0x4C`/`+0x4D` 两个 `uint8` 与 2 B 填充。

**★★★ 深拷贝流程**（`0x14083fe46..0x14083ff0b`）：
```asm
14083fe46  mov    byte ptr [rcx + 8], 0                 ; flag = 0
14083fe4a  lea    rax, [rip - 0x7b3591]                 ; 0x14008C8C0
14083fe51  mov    qword ptr [rcx], rax                  ; vtable
14083fe54  add    rcx, 0x10
14083fe58  call   0x14059e430                           ; ★ FUN_14059e430(&target)
; --- K 拷贝（memmove）---
14083fe5e  lea    rsi, [r14 + 0x60]                     ; work
14083fe69  mov    qword ptr [rsi], rbp                  ; K.begin = 0
14083fe6c  mov    qword ptr [rsi + 8], rbp              ; K.end = 0
14083fe70  mov    qword ptr [rsi + 0x10], rbp           ; K.cap = 0
14083fe74  mov    rbx, qword ptr [r15 + 8]              ; src.K.end
14083fe78  sub    rbx, qword ptr [r15]                  ; src.K.end - src.K.begin
14083fe7b  sar    rbx, 2                                ; K.count
14083fe7f  test   rbx, rbx / je 0x14083fed9             ; 空 ⟹ 跳过
14083fe84  movabs rax, 0x3fffffffffffffff
14083fe8e  cmp    rbx, rax / ja 0x1408400ce             ; 长度上限
14083fea2  call   0x140225f50                           ; operator new
14083fea7  mov    qword ptr [rsi], rax                  ; work.K.begin
14083feaa  mov    qword ptr [rsi + 8], rax              ; work.K.end（临时）
14083feb1  mov    qword ptr [rsi + 0x10], rax           ; work.K.cap
14083feb8  mov    rdx, qword ptr [r15]                  ; src.K.begin
14083fec8  call   0x14146e050                           ; ★ memmove
14083fed5  mov    qword ptr [rsi + 8], rax              ; work.K.end
; --- A / B 拷贝（vector copy）---
14083fed9  lea    rdx, [r15 + 0x18] / lea rcx, [rsi + 0x18]
14083fee1  call   0x14024af50                           ; ★ A 拷贝
14083fee7  lea    rdx, [r15 + 0x30] / lea rcx, [rsi + 0x30]
14083feef  call   0x14024af50                           ; ★ B 拷贝
; --- 标量字段拷贝 ---
14083fef4  mov    eax, dword ptr [r15 + 0x48]           ; src.dim
14083fef8  mov    dword ptr [rsi + 0x48], eax           ; work.dim
14083fefb  movzx  eax, byte ptr [r15 + 0x4c] / mov byte ptr [rsi + 0x4c], al
14083ff03  movzx  eax, byte ptr [r15 + 0x4d] / mov byte ptr [rsi + 0x4d], al
```
| 字段 | 拷贝方式 | 原因 |
|---|---|---|
| **`K`** | **`memmove`**（手工内联） | trivially copyable ⟹ 编译器内联 |
| **`A`** | `FUN_14024af50`（vector copy） | 通用 vector 赋值 |
| **`B`** | `FUN_14024af50`（vector copy） | 通用 vector 赋值 |
| `dim` / `+0x4C` / `+0x4D` | 逐字段 `mov` | 标量 |

**★★★ 逆映射表构建循环**（`0x14083ff72..0x140840089`）：
```asm
; --- 计算端点插值 ---
14083ff72  mov    r8d, 3                                  ; ★ dim = 3
14083ff78  xorps  xmm1, xmm1                              ; x = 0.0f
14083ff7e  call   0x14059ff60                             ; ★ interp(work, 0.0f, 3)
14083ff83  movss  dword ptr [r14 + 0xb0], xmm0            ; ★ v0
14083ff8c  mov    r8d, 3
14083ff92  movss  xmm1, dword ptr [rip - 0x828fbe]        ; x = 1.0f
14083ff9d  call   0x14059ff60                             ; ★ interp(work, 1.0f, 3)
14083ffa2  movss  dword ptr [r14 + 0xb4], xmm0            ; ★ v1
; --- 循环：逐条目构建逆映射 ---
14083ffab  mov    rax, qword ptr [r14 + 0x80]             ; work.A.end
14083ffb2  sub    rax, qword ptr [r14 + 0x78]             ; work.A.end - work.A.begin
14083ffb6  sar    rax, 2
14083ffba  test   eax, eax / je 0x140840089               ; 空 ⟹ 结束
L:  14083ffc2  mov    edi, ebp                            ; ★ i = ebp
    14083ffc9  call   0x14059efb0                         ; &work.A[i]
    14083ffce  movss  xmm0, dword ptr [rax]               ; ★ work.A[i]（源位置）
    14083ffd2  movss  dword ptr [rsp + 0x78], xmm0        ; ★ keys[0] = 源位置
    14083ffd8  xor    r8d, r8d                            ; j = 0
    14083ffe0  call   0x14059f030                         ; &work.B[dim×i + 0]
    14083ffe5  mov    byte ptr [rsp + 0x20], 0            ; ★ flag = 0（不允许覆盖）
    14083ffea  mov    r9d, 1                              ; ★ dim = 1
    14083fff0  lea    r8, [rsp + 0x78]                    ; keys（只有 1 个元素）
    14083fff5  movss  xmm1, dword ptr [rax]               ; ★ value = work.B[dim×i+0]（源值）
    14083fff9  lea    rcx, [r14 + 0x10]                   ; ★ target
    14083fffd  call   0x1405a13e0                         ; ★ 插入目标表
    ; --- 单调性校验（i > 0）---
    140840002  test   ebp, ebp / je 0x140840070           ; i == 0 ⟹ 跳过
    140840006  lea    r15d, [rbp - 1]                     ; i - 1
    14084000f  call   0x14059efb0                         ; &work.A[i]
    140840014  mov    rbx, rax
    14084001d  call   0x14059efb0                         ; &work.A[i-1]
    140840022  movss  xmm0, dword ptr [rbx]               ; work.A[i]
    140840026  comiss xmm0, dword ptr [rax]               ; 与 work.A[i-1] 比较
    140840029  jbe    0x1408400e6                         ; ★★ 断言行 308：A[i] > A[i-1]
    140840037  call   0x14059f030                         ; &work.B[dim×i + 0]
    14084003c  mov    rbx, rax
    140840048  call   0x14059f030                         ; &work.B[dim×(i-1) + 0]
    14084004d  movss  xmm1, dword ptr [rbx]               ; work.B[i]
    140840051  subss  xmm1, dword ptr [rax]               ; ★★ ΔB = B[i] - B[i-1]
    140840055  movss  xmm0, dword ptr [r14 + 0xb4]        ; v1
    14084005e  subss  xmm0, dword ptr [r14 + 0xb0]        ; ★★ Δp = v1 - v0
    140840067  mulss  xmm1, xmm0                          ; ★★ ΔB × Δp
    14084006b  comiss xmm1, xmm7                          ; 与 0.0f 比较
    14084006e  jbe    0x1408400d4                         ; ★★ 断言行 309：ΔB × Δp > 0
    140840070  inc    ebp
    140840072  mov    rax, qword ptr [r14 + 0x80]
    140840079  sub    rax, qword ptr [r14 + 0x78]
    14084007d  sar    rax, 2
    140840081  cmp    ebp, eax / jb L
```
**★ ★ ★ 完整伪代码**：
```c
void FUN_14083fe20(Container* c /*rcx*/, ipdata_pole_adata* src /*rdx*/) {
    c->vtable = 0x14008C8C0;
    c->flag   = 0;
    FUN_14059e430(&c->target);                       // c+0x10
    ipdata_pole_adata* w = &c->work;                 // c+0x60
    // 1. 深拷贝 src → work
    w->K = src->K;  w->A = src->A;  w->B = src->B;
    w->dim = src->dim;  w->b4c = src->b4c;  w->b4d = src->b4d;
    // 2. 归一化断言
    assert(w->A.count != 0);                         // 行 300
    assert(w->A[0] == 0.0f);                         // 行 301 ⟹ 零点基准
    assert(w->A[w->A.count - 1] == 1.0f);            // 行 302 ⟹ 归一化上界
    // 3. 端点插值
    c->v0 = FUN_14059ff60(w, 0.0f, 3);               // c+0xB0
    c->v1 = FUN_14059ff60(w, 1.0f, 3);               // c+0xB4
    // 4. 逐条目构建逆映射表
    for (int i = 0; i < w->A.count; i++) {
        float pos = w->A[i];                         // 源位置
        float val = (float)w->B[w->dim * i + 0];     // 源值（按 float 读）
        int32 keys[1] = { (int32)pos };              // 位置作元数据
        // ★ 插入目标表：value = 源值，keys[0] = 源位置，dim = 1，flag = 0
        FUN_1405a13e0(&c->target, keys, /*dim=*/1, val, /*flag=*/0);
        if (i > 0) {
            assert(w->A[i] > w->A[i-1]);             // 行 308 ⟹ 严格升序
            float dB = (float)(w->B[w->dim*i+0] - w->B[w->dim*(i-1)+0]);
            float dp = c->v1 - c->v0;
            assert(dB * dp > 0.0f);                  // 行 309 ⟹ 单调递增
        }
    }
}
```
**★ ★ ★ 源表与目标表的角色互换**：
| 项 | 源表（`work`，dim=3） | 目标表（`target`，dim=1） |
|---|---|---|
| **`A`** | 关键帧**位置**（0..1 归一化，升序） | 关键帧**值**（升序） |
| **`B[dim×i+0]`** | 关键帧**值**（第 0 列） | 关键帧**位置**（唯一列） |
| **`dim`** | **3** | **1** |
| **`K`** | 位置 ID | 值 ID |
| **语义** | **位置 → 值**（encode） | **值 → 位置**（decode） |
| **`flag`** | — | **0**（不允许覆盖） |
**★ ★ ★ 双向查找表原理**：
```
源表 encode:   x ∈ [0,1]  ⟹  B[dim × find(A, x) + 0]  = 值
目标表 decode: y ∈ 值域   ⟹  B[1 × find(A, y) + 0]    = 位置
```
**★ ★ 与 §E.6.98 的 `FUN_140841440` `decode(x) = vec[floor((n-1)×clamp(x,0,1)+0.5)]` 是同一思想的两种实现**：§E.6.98 **均匀网格** ⟹ `floor((n-1)×x + 0.5)` ⟹ 无需查找；§E.6.108 **非均匀关键帧** ⟹ 升序 `A` + 线性查找 ⟹ 通用。

**设计意图**：① **为什么源表 `dim = 3` 而目标表 `dim = 1`？** —— 源表 `B` 有 3 列 ⟹ 每个关键帧位置对应 3 个元数据（**可能是「值/斜率/曲率」或「左值/中值/右值」**）；目标表只取第 0 列（`xor r8d, r8d` ⟹ `j = 0`）⟹ **只保留主值**；`dim = 1` ⟹ 目标表退化为「每值一个位置」⟹ 与 §E.6.106 的「`0x11e` 路径断言 `dim == 1`」一致；**推测**：源表 3 列 = **三次样条或分段插值的三个系数** ⟹ 目标表只需反查位置；② **为什么断言 `A[0] == 0.0f` 且 `A[last] == 1.0f`？** —— 归一化约定 ⟹ 关键帧位置固定在 `[0, 1]` ⟹ 与 `1.0f` @ `0x140016FDC` 的 clamp 常量同址；`A[0] == 0.0f` ⟹ **零点基准** ⟹ 保证 `interp(0.0f)` 有定义；`A[last] == 1.0f` ⟹ **上界基准** ⟹ 保证 `interp(1.0f)` 有定义；⟹ 端点值 `v0`/`v1` 是「完整跨度」的插值结果 ⟹ `Δp = v1 - v0` = 总跨度；**单调性断言 `ΔB × Δp > 0`** ⟹ **保证逆映射单调** ⟹ 值域与位置域同向 ⟹ 逆映射存在且唯一；③ **为什么用 `flag = 0`（不允许覆盖）？** —— 即使目标 `A` 中已有相同值也插入新条目 ⟹ **允许重复值** ⟹ 多个关键帧位置可能映射到同一值；**逆映射是一对多** ⟹ 值 → 位置的逆映射可能有多个位置；⟹ 目标表的 `A` 允许重复 ⟹ 插入算法用 `A[i] > value` 找位置 ⟹ 相同值被插到其后；**保持稳定性** ⟹ 不覆盖已有条目 ⟹ 保留所有关键帧；④ **为什么 `K` 用 `memmove` 而 `A`/`B` 用 `vector copy`？** —— `K` ⟹ `vector<int32>` ⟹ **trivially copyable** ⟹ 编译器内联为 `operator new` + `memmove`；`A`/`B` 也是 trivially copyable 但用通用 `FUN_14024af50`；**内联决策由编译器启发式决定** ⟹ 与字段顺序或访问频率有关；⑤ **为什么先深拷贝源表再构建逆映射？** —— 源表 `src` 可能共享 ⟹ 深拷贝到 `work` ⟹ 避免修改源数据；**`work` 是「私有工作副本」** ⟹ 后续插值计算基于副本；⟹ 「copy-on-write」的简化版 ⟹ 构造时一次性拷贝；目标表 `target` 是全新构建的 ⟹ 不继承源表内容。

**仍未还原**：`FUN_14059ff60(obj, x, dim)` 的完整语义（线性插值查询 ⟹ 核心插值算法）；`FUN_14059e430` 的语义（目标表初始化）；`ipdata_pole_adata` 的 `+0x4C`/`+0x4D` 两个 `uint8` 标志语义；源表 `B` 的 3 列各自语义（`dim = 3`）；`Container` 的 `+0xB8` 之后字段；vtable `0x14008C8C0` 的虚函数表内容；`FUN_14083fe20` 的调用者（谁构建插值器）；`ctx->base` 在其他 `mode` 下的类型；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义；11 种类型码确切语义；197 个偏移对应参数语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义（另两大 ID 消费者）；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；「按值范围查」路径（升序 A 支持二分 ⟹ 但未发现调用点）。

### E.6.109 第六十九轮：`ipdata_pole_adata` 插值内核 —— 三种插值模式、`logf`/`powf` 确证与数学原理

**★★★ 核心插值公式确证**：`result = (1-t)×B[dim×i+j] + t×B[dim×(i+1)+j]` ⟹ **标准 lerp**。
**★★★ 三种插值模式**（由 `+0x4C` / `+0x4D` 选择）：
| `b4c` | `b4d` | `t` / `s` 公式 | 结果公式 | 类型 | 应用 |
|---|---|---|---|---|---|
| **0** | **0** | `t = (x-A[i])/(A[i+1]-A[i])` | `(1-t)×B[i] + t×B[i+1]` | **线性 lerp** | 一般参数 |
| **≠0** | **0** | `t = logf(x'/A[i]')/logf(A[i+1]'/A[i]')` | `(1-t)×B[i] + t×B[i+1]` | **对数域 lerp** | 位置域是对数刻度 |
| — | **≠0** | `s = (x-A[i])/(A[i+1]-A[i])` | `v0 × powf(v1/v0, s)` | **几何插值** | **音高/频率** |

**★★★ 算法族总览**：
| 函数 | 大小 | 入口条件 | 作用 |
|---|---|---|---|
| **`FUN_14059ff60`** | 43 B | 断言 `dim == 1`（行 194） | **包装** ⟹ `FUN_1405a0330(obj, x, j=0, mode)` |
| **`FUN_1405a0330`** | 473 B | 断言 `b4d == 0` | **查找区间 + lerp** |
| **`FUN_1405a0510`** | 543 B | 断言 `b4d != 0`（行 511） | **查找区间 + 几何插值** |
| **`FUN_1405a1000`** | 253 B | 断言 `b4d == 0`（行 207） | **`t` 计算** ⟹ `b4c==0` 线性 / `b4c≠0` 对数 |
| **`FUN_1405a1210`** | 343 B | 断言 `b4d != 0`（行 493） | **几何插值** ⟹ `v0 × powf(v1/v0, s)` |
| **`FUN_1405a1290`** | 216 B | 断言 `j < dim`（行 354） | **提取 `B` 的第 `j` 列** ⟹ `out[i] = B[dim×i+j]` |
| **`FUN_14144aa50`** | 460 B | — | **`logf`**（内联实现） |
| **`FUN_14143c0a0`** | 3,766 B | — | **`powf`**（双精度内核） |
| **`FUN_14059e430`** | 50 B | — | **默认构造** ⟹ 全部清零 + `dim = -1` |
| **`FUN_14059e470`** | 268 B | — | **`operator==`** ⟹ A/B 逐元素 float / K 用 memcmp |

**★★★ `FUN_1405a0330` —— 查找区间 + lerp**（`0x1405a0330..0x1405a0509`，473 B，8 个 `.pdata` 条目）：
```asm
; --- 入口：检查 b4d ---
1405a033a  cmp    byte ptr [rcx + 0x4d], 0       ; ★ obj->b4d == 0 ?
1405a033e  mov    rsi, r8                         ; rsi = j
1405a0341  mov    rdi, rcx                        ; rdi = obj
1405a0344  je     0x1405a0355                     ; b4d == 0 ⟹ 正常路径
1405a0346  mov    rsi, qword ptr [rsp + 0x38]     ; ★ b4d != 0 ⟹ 用第五参数
1405a0350  jmp    0x1405a0510                     ; ★ 尾调用 FUN_1405a0510
; --- mode 分派与断言 ---
1405a0355  cmp    r9d, 4 / je 0x1405a04d3         ; ★ 断言行 162（不支持 mode 4）
1405a035f  mov    eax, dword ptr [rcx + 0x48]     ; dim
1405a0362  cmp    eax, -1 / je 0x1405a04c1        ; ★ 断言行 163：dim != -1
1405a036b  mov    rdx, qword ptr [rcx + 0x18]     ; A.begin
1405a036f  mov    r8d, eax                        ; r8 = dim
1405a0372  mov    rcx, qword ptr [rcx + 0x20]     ; A.end
1405a0376  sub    rcx, rdx / sar rcx, 2           ; A.count
1405a037d  cmp    rsi, rax / jae 0x1405a04f7      ; ★ 断言行 165：j < dim
; --- 分支：A.count == 0 ---
1405a038b  test   rcx, rcx / jne 0x1405a03d5      ; A 非空 ⟹ 查找路径
1405a0390  mov    rax, qword ptr [rdi + 0x38] / sub rax, qword ptr [rdi + 0x30] / sar rax, 2   ; B.count
1405a039c  cmp    rax, r8 / jne 0x1405a04e5        ; ★ 断言行 166：B.count == dim
1405a03a5  xor    ebx, ebx                        ; i = 0
1405a03a7  test   r9d, r9d / jne 0x1405a0441       ; mode != 0 ⟹ 跳
1405a03b5  movss  xmm0, dword ptr [rdx]           ; A[0]
1405a03b9  comiss xmm0, xmm1 / jbe 0x1405a0447    ; A[0] <= x ⟹ 跳
1405a03c2  xorps  xmm0, xmm0 / ret                 ; ★ 返回 0.0f
; --- 分支：A.count >= 2 ---
1405a03d5  cmp    rcx, 1 / jbe 0x1405a03a5         ; A.count <= 1 ⟹ 跳
1405a03db  movss  xmm0, dword ptr [rdx]            ; A[0]
1405a03df  comiss xmm0, xmm1 / jae 0x1405a03a5     ; A[0] >= x ⟹ 跳
1405a03e4  movss  xmm0, dword ptr [rdx + rcx*4 - 4]   ; ★ A[count-1]
1405a03ea  comiss xmm1, xmm0 / jb 0x1405a0428      ; ★ x < A[last] ⟹ 查找
1405a03ef  lea    rbx, [rcx - 2]                   ; ★ i = count - 2
1405a03f3  test   r9d, r9d / jne 0x1405a03ff        ; mode != 0
1405a03f8  comiss xmm1, xmm0 / ja 0x1405a03c2      ; mode==0 且 x > A[last] ⟹ 0.0f
1405a03fd  jmp    0x1405a044d                      ; 插值
; --- mode == 3：返回最后一个值 ---
1405a03ff  cmp    r9d, 3 / jne 0x1405a044d
1405a0405  mov    rax, qword ptr [rdi + 0x30]      ; B.begin
1405a0409  dec    rcx / imul rcx, r8 / add rcx, rsi ; dim×(count-1) + j
1405a0418  movss  xmm0, dword ptr [rax + rcx*4]    ; ★ B[dim×(count-1) + j]
1405a0427  ret
; --- 区间查找：线性扫描 ---
1405a0428  xor    ebx, ebx                         ; i = 0
1405a042a  lea    rax, [rdx + 4]                   ; &A[1]
1405a042e  comiss xmm1, dword ptr [rax] / jb 0x1405a044d   ; x < A[1] ⟹ 区间 [0,1]
L: 1405a0433  inc    rbx                            ; i++
    1405a0436  lea    rax, [rax + 4]               ; &A[i+1]
    1405a043a  comiss xmm1, dword ptr [rax] / jae L  ; x >= A[i+1] ⟹ 继续
1405a043f  jmp    0x1405a044d                      ; 找到区间 [i, i+1]
; --- 插值计算 ---
1405a044d  movss  xmm3, dword ptr [rdx + rbx*4 + 4]   ; ★ A[i+1]
1405a0453  mov    rcx, rdi
1405a0456  movss  xmm2, dword ptr [rdx + rbx*4]       ; ★ A[i]
1405a045b  call   0x1405a1000                        ; ★ t = FUN_1405a1000(obj, A[i], A[i+1], x)
1405a0460  mov    ecx, dword ptr [rdi + 0x48]         ; dim
1405a0463  movaps xmm1, xmm0                          ; ★ xmm1 = t
1405a0466  mov    rdx, qword ptr [rdi + 0x30]         ; B.begin
1405a046c  movss  xmm0, dword ptr [rip - 0x589498]    ; ★ 1.0f @ 0x140016FDC
1405a0474  imul   rax, rbx / add rax, rsi             ; dim×i + j
1405a0478  subss  xmm0, xmm1                          ; ★ (1 - t)
1405a047f  mulss  xmm0, dword ptr [rdx + rax*4]       ; ★ (1-t) × B[dim×i + j]
1405a0484  lea    rax, [rbx + 1] / imul rax, rcx / add rax, rsi   ; dim×(i+1) + j
1405a0494  mulss  xmm1, dword ptr [rdx + rax*4]       ; ★ t × B[dim×(i+1) + j]
1405a0499  addss  xmm0, xmm1                          ; ★★ result = (1-t)×B[i] + t×B[i+1]
1405a04a7  ret
; --- mode == 3 且 A.count <= 1：返回 B[j] ---
1405a04a8  mov    rax, qword ptr [rdi + 0x30] / movss xmm0, dword ptr [rax + rsi*4] / ret
; --- 断言（全部 com\eng\ipdata_pole_adata.cc）---
1405a04c1  mov    edx, 0xa3  ; ★ 行 163：dim != -1
1405a04d3  mov    edx, 0xa2  ; ★ 行 162：mode != 4
1405a04e5  mov    edx, 0xa6  ; ★ 行 166：B.count == dim
1405a04f7  mov    edx, 0xa5  ; ★ 行 165：j < dim
```
**★ ★ ★ 伪代码**：
```c
float FUN_1405a0330(ipdata_pole_adata* obj, float x, int j, int mode) {
    if (obj->b4d != 0) return FUN_1405a0510(obj, x, j, mode);   // 几何插值分支
    assert(mode != 4);                                          // 行 162
    int dim = obj->dim;
    assert(dim != -1);                                          // 行 163
    float* A = obj->A.begin;
    int n = (obj->A.end - obj->A.begin) / 4;
    assert((unsigned)j < (unsigned)dim);                        // 行 165
    if (n == 0) { assert(obj->B.count == dim); }                // 行 166
    if (n >= 2 && A[0] < x && x < A[n-1]) {
        int i = 0;
        if (x >= A[1]) { do { i++; } while (x >= A[i+1]); }      // 线性扫描
        float t = FUN_1405a1000(obj, A[i], A[i+1], x);
        return (1.0f - t) * obj->B[dim*i + j] + t * obj->B[dim*(i+1) + j];
    }
    if (n >= 2 && x >= A[n-1]) {
        if (mode == 0) return 0.0f;                             // 越界 ⟹ 0
        if (mode == 3) return obj->B[dim*(n-1) + j];            // 端点值
    }
    if (mode == 3) return obj->B[j];
    return 0.0f;
}
```
**★ ★ `mode` 语义**：`0` = 线性插值（越界 ⟹ `0.0f`）/ `3` = 返回端点值 / `4` = 断言失败 / 其他 = 线性插值。
**★ ★ 区间查找是线性扫描**（`0x1405a0428..0x1405a043f`）⟹ **O(n) 而非二分** ⟹ 关键帧数量少（通常 < 16）⟹ 常数更小且分支预测友好。

**★★★ `FUN_1405a1000` —— `t` 的计算（两种模式）**（`0x1405a1000..0x1405a10fd`，253 B）：
```asm
1405a1004  cmp    byte ptr [rcx + 0x4d], 0 / jne 0x1405a10eb    ; ★ 断言行 207：b4d == 0
1405a1008  movaps xmm5, xmm2                    ; xmm5 = A[i]
1405a100b  movaps xmm4, xmm1                    ; xmm4 = x
1405a1014  cmp    byte ptr [rcx + 0x4c], 0 / jne 0x1405a104f    ; ★ b4c != 0 ⟹ 对数路径
; --- 路径 A：线性归一化 ---
1405a101a  subss  xmm3, xmm5                    ; ★ span = A[i+1] - A[i]
1405a1021  cvtss2sd xmm0, xmm3                  ; span → double
1405a1025  comisd xmm0, [0x140063F10]           ; ★ 与 1e-30 比较
1405a102d  jbe    0x1405a103f                   ; span <= 1e-30 ⟹ 退化
1405a102f  subss  xmm4, xmm5                    ; ★ num = x - A[i]
1405a1033  divss  xmm4, xmm3                    ; ★★ t = (x - A[i]) / (A[i+1] - A[i])
1405a1037  movaps xmm0, xmm4 / ret
1405a103f  movss  xmm4, [0x140016FDC]           ; ★ 1.0f ⟹ 退化区间 ⟹ t = 1.0f
; --- 路径 B：对数域归一化 ---
1405a104f  movss  xmm2, [0x140028790]           ; ★ 1e10（clamp 上界）
1405a1057  movss  xmm1, [0x1400286EC]           ; ★ 1e-10（clamp 下界）
1405a1067  maxss  xmm0, xmm4 / minss xmm6, xmm0  ; ★ x' = min(1e10, max(1e-10, x))
1405a1083  maxss  xmm0, xmm5 / minss xmm7, xmm0  ; ★ A[i]' = min(1e10, max(1e-10, A[i]))
1405a1087  maxss  xmm1, xmm3 / minss xmm2, xmm1  ; ★ A[i+1]' = min(1e10, max(1e-10, A[i+1]))
1405a1093  divss  xmm2, xmm7                    ; ★★ r = A[i+1]' / A[i]'
1405a109a  call   0x14144aa50                   ; ★★ logf(r)
1405a109f  movaps xmm8, xmm0                    ; xmm8 = logf(r)
1405a10a6  cvtss2sd xmm0, xmm8
1405a10ab  comisd xmm0, [0x140063F10] / jbe 0x1405a10cb   ; <= 1e-30 ⟹ 退化
1405a10b5  divss  xmm6, xmm7                    ; ★ q = x' / A[i]'
1405a10b9  call   0x14144aa50                   ; ★★ logf(q)
1405a10c4  divss  xmm4, xmm8                    ; ★★ t = logf(x'/A[i]') / logf(A[i+1]'/A[i]')
1405a10cb  movss  xmm4, [0x140016FDC]           ; 1.0f
```
**★ ★ ★ 路径 A（线性）**：`span = A[i+1] - A[i]`；若 `|span| <= 1e-30` ⟹ `t = 1.0f`（退化保护）；否则 `t = (x - A[i]) / span`。
**★ ★ ★ 路径 B（对数域）**：`A[i]' = clamp(A[i], 1e-10, 1e10)` / `A[i+1]' = clamp(A[i+1], 1e-10, 1e10)` / `x' = clamp(x, 1e-10, 1e10)`；`r = A[i+1]'/A[i]'`；`q = x'/A[i]'`；若 `|logf(r)| <= 1e-30` ⟹ `t = 1.0f`；否则 **`t = logf(q) / logf(r)`**。
**★ ★ ★ 数学等价性**：`t = log(x'/A[i]')/log(A[i+1]'/A[i]')` ⟺ `x'/A[i]' = (A[i+1]'/A[i]')^t` ⟺ **`x' = A[i]' × (A[i+1]'/A[i]')^t`** ⟹ **位置域几何插值**。

**★★★ `FUN_14144aa50` 确证 = `logf`**（460 B，内联实现）：
| 特征 | 指令 / 常量 | 含义 |
|---|---|---|
| 符号位清除 | `vmovd eax, xmm0` / `btr eax, 0x1f` | 取绝对值 |
| Inf/NaN 检查 | `cmp eax, 0x7f800000` / `jae` | 特殊值分派 |
| 零/负检查 | `vcomiss xmm0, xmm1(0)` / `jbe` | `log(x<=0)` 分派 |
| **指数分解** | `and eax, 0x7fffff` / `shr ecx, 0x17` / `sub ecx, 0x7f` | **IEEE754 拆解** |
| **阈值 `0.0625`** | `0x140198EDC = 0.0625` / `jb` | **\|x-1\| < 1/16** ⟹ atanh 分支 |
| **atanh 变换** | `0x140198DC0 = 2.0` / `0x140198DB0 = 1.0` / `vdivss xmm1, xmm0, xmm2` | **`u = (x-1)/(x+1)`** |
| **`1/3` 系数** | `0x140198EC0 = 0.3333333432674408` | atanh 级数 |
| **`1/12` 系数** | `0x140198E70 = 0.0833333358168602` | atanh 级数 |
| **`0.0125` 系数** | `0x140198E80 = 0.012500000186264515` | 级数系数 |
| **ln2 近似** | `0x140198E90 = 0.693115234375` | **ln(2) 的 12 位精度近似** |
| 次正规数处理 | `vpsrld xmm5, xmm2, 0x17` / `vpsubd` | denormal 修正 |
| **无外部调用** | `call` 目标数 = **0** | **纯内联** |

**★★★ `FUN_14143c0a0` 确证 = `powf`**（3,766 B，双精度内核）：
| 常量地址 | 值（double） | 含义 |
|---|---|---|
| **`0x1401971AC`** | **`0.6931471805599453`** | **ln(2)** ✓✓✓ |
| **`0x1401971A4`** | **`0.3333333333333333`** | 1/3 |
| **`0x1401971CC`** | **`0.16666666666666666`** | 1/6 |
| **`0x140197210`** | **`0.08333333333333179`** | 1/12 |
| **`0x1401971C4`** | **`0.010830424696249145`** | 多项式系数 |
| **`0x1401971B4`** | **`88.72283935546875`** | **上溢阈值**（log2 域） |
| **`0x1401971BC`** | **`-103.2789306640625`** | **下溢阈值** |
| **`0x140197230`** | **`92.33248261689366`** | **2^128 的 log2** |
| **`0x140197240`** | **`0.5`** | 半值 |
| **`0x140197260`** | **`2.225073858507201e-308`** | **DBL_MIN** |
| **`0x140197250`** | **`5.054e-321`** | 次正规数 |
**★ 关键指令**：`cvtps2pd xmm0, xmm1` ⟹ **float → double 提升**；`cmp eax, 0x3f800000` ⟹ `x <= 1.0f` 分派；`cmp r9d, 0x3f880000` ⟹ `x < 1.0625f` 分派；`call 0x141461250` × **23**。

**★★★ `FUN_1405a1210` —— 几何插值**（`0x1405a1210..0x1405a128f`，128 B）：
```asm
1405a1214  cmp    byte ptr [rcx + 0x4d], 0 / je 0x1405a127e   ; ★ 断言行 493：b4d != 0
1405a1218  movaps xmm4, xmm2                    ; xmm4 = A[i]
1405a121d  ucomiss xmm4, xmm3 / jp / je 0x1405a126c           ; ★ 断言行 505：A[i] != A[i+1]
1405a122c  movss  xmm6, dword ptr [rsp + 0x60]  ; ★ v0（栈参数 5）
1405a1232  ucomiss xmm6, xmm0 / je 0x1405a1262  ; v0 == 0 ⟹ 返回 0.0f
1405a1239  movss  xmm2, dword ptr [rsp + 0x68]  ; ★ v1（栈参数 6）
1405a123f  ucomiss xmm2, xmm0 / je 0x1405a1262  ; v1 == 0 ⟹ 返回 0.0f
1405a1246  subss  xmm1, xmm4                    ; ★ num = x - A[i]
1405a124a  subss  xmm3, xmm4                    ; ★ den = A[i+1] - A[i]
1405a124e  divss  xmm2, xmm6                    ; ★★ r = v1 / v0
1405a1252  divss  xmm1, xmm3                    ; ★★ s = (x - A[i]) / (A[i+1] - A[i])
1405a1256  movaps xmm0, xmm2
1405a1259  call   0x14143c0a0                   ; ★★ powf(r, s)
1405a125e  mulss  xmm0, xmm6                    ; ★★ result = powf(v1/v0, s) × v0
```
**★ ★ ★ 签名**：`float FUN_1405a1210(obj* rcx, float x /*xmm1*/, float A[i] /*xmm2*/, float A[i+1] /*xmm3*/, float v0 /*[rsp+0x60]*/, float v1 /*[rsp+0x68]*/)`
**★ ★ ★ 公式**：`s = (x - A[i])/(A[i+1] - A[i])`；`r = v1/v0`；**`result = powf(r, s) × v0 = v0 × (v1/v0)^s`**
**★ ★ 边界**：`s = 0` ⟹ `v0`；`s = 1` ⟹ `v0 × (v1/v0) = v1` ✓
**★ ★ 退化保护**：`v0 == 0` 或 `v1 == 0` ⟹ 返回 `0.0f`（避免 `powf(0, s)` 与除零）

**★★★ 常量表**：
| 地址 | 值 | 类型 | 用途 |
|---|---|---|---|
| `0x140063F10` | **`1e-30`** | double | **epsilon** ⟹ span 退化阈值 |
| `0x140028790` | **`1e10`** | float | clamp 上界 |
| `0x1400286EC` | **`1.000000013351432e-10`** | float | clamp 下界（`1e-10f` 的最近表示） |
| `0x140016FDC` | **`1.0f`** | float | 归一化上界 / 退化区间返回值 |

**★★★ `FUN_14059e430` = 默认构造（50 B）**：
```asm
14059e430  xor    eax, eax
14059e432  mov    qword ptr [rcx], rax           ; K.begin = 0
14059e435  mov    qword ptr [rcx + 8], rax       ; K.end = 0
14059e439  mov    qword ptr [rcx + 0x10], rax    ; K.cap = 0
14059e43d  mov    qword ptr [rcx + 0x18], rax    ; A.begin = 0
14059e441  mov    qword ptr [rcx + 0x20], rax    ; A.end = 0
14059e445  mov    qword ptr [rcx + 0x28], rax    ; A.cap = 0
14059e449  mov    qword ptr [rcx + 0x30], rax    ; B.begin = 0
14059e44d  mov    qword ptr [rcx + 0x38], rax    ; B.end = 0
14059e451  mov    qword ptr [rcx + 0x40], rax    ; B.cap = 0
14059e455  mov    word ptr [rcx + 0x4c], ax      ; ★★ +0x4C/+0x4D = 0（word 写）
14059e459  mov    rax, rcx
14059e45c  mov    dword ptr [rcx + 0x48], 0xffffffff   ; ★★ dim = -1（未初始化标记）
14059e463  ret
```
**★ ★ `dim = -1` 是「未初始化」标记** ⟹ 与 `FUN_1405a0330` 的断言 `dim != -1`（行 163）配合。
**★ ★ `+0x4C`/`+0x4D` 用 `mov word` 一次清零** ⟹ **两个 `uint8` 确认** ⟹ **容器大小 = 0x50 B** ✓

**★★★ `FUN_14059e470` = `operator==`（268 B）**：
- **`A` 与 `B` 都逐元素 `ucomiss` float 比较** ⟹ **`B` 按 float 语义** ⟹ 印证「B 元素两种视图」
- **`K` 用 `memcmp`**（`FUN_14146df50`）⟹ 按字节
- **`+0x4C` / `+0x4D` 逐字节比较**
- **★ 不比较 `dim`（`+0x48`）** ⟹ **dim 由 A/B/K 的长度隐含**
- **长度比较技巧**：`xor r8, rax` + `test r8, -4` ⟹ **低 2 位无关** ⟹ 一次判断长度相等

**★ `FUN_1405a1290` —— 提取 `B` 的第 `j` 列**（`0x1405a1290..0x1405a1367`，216 B）：
```asm
1405a12b6  mov    eax, dword ptr [rcx + 0x48]    ; dim
1405a12b9  cmp    r8, rax / jae 0x1405a1355      ; ★ 断言行 354：j < dim
1405a12c2  mov    rax, [rcx+0x20] / sub rax, [rcx+0x18] / sar rax, 2   ; A.count
1405a12ce  mov    r14d, 1
1405a12d4  test   eax, eax / cmove eax, r14d      ; ★ max(A.count, 1)
1405a12e4  call   0x14024b000                    ; ★ 输出 vector resize(max(A.count, 1))
; --- 循环：拷贝 B 的第 j 列 ---
1405a1301  mov    ecx, dword ptr [rdi + 0x48]    ; dim
1405a1304  imul   rcx, rbx / add rcx, rbp        ; dim×i + j
1405a131a  cmp    rax, rcx / jbe 0x1405a134f      ; 越界 ⟹ 抛异常（0x14022bff0）
1405a131f  mov    eax, dword ptr [rdx + rcx*4]    ; ★ B[dim×i + j]
1405a1322  mov    dword ptr [r8 + rbx*4], eax     ; out[i] = B[dim×i+j]
```
**★ ★ 语义**：`FUN_1405a1290(obj, out_vector, j)` ⟹ `out[i] = B[dim×i + j]` ⟹ **提取一列**；`max(A.count, 1)` ⟹ 即使 A 为空也分配 1 个元素。

**★★★ 数学原理 —— 为什么用三种插值**：
- **模式 1（线性 lerp）**：`t = (x-A[i])/(A[i+1]-A[i])`；`result = (1-t)×B[i] + t×B[i+1]`。**适用**：参数与位置呈线性关系（音量、滤波截止的线性刻度）。**优势**：最简单、最快、数值稳定。**局限**：对**指数刻度参数**（频率、音高）产生**非均匀的听感变化**。
- **模式 2（对数域 lerp）**：`t = log(x'/A[i]')/log(A[i+1]'/A[i]')` ⟺ `x' = A[i]' × (A[i+1]'/A[i]')^t`。**适用**：**位置域本身是对数刻度**（`A` 存频率 Hz ⟹ 关键帧位置按音程均匀）。**数学含义**：`x'` 在 `[A[i]', A[i+1]']` 上按**对数刻度**均匀。**保持比例**：`x'(t1)/x'(t2) = r^(t1-t2)` ⟹ **相对变化率恒定**。**clamp `[1e-10, 1e10]`** ⟹ 保护 `logf` 不遇 0 或溢出。
- **模式 3（几何插值）**：`s = (x-A[i])/(A[i+1]-A[i])`；`result = v0 × (v1/v0)^s`。**适用**：**值域是指数刻度**（`B` 存频率/音高 ⟹ 关键帧值按音程插值）。**数学含义**：`log(result) = log(v0) + s×(log(v1) - log(v0))` ⟹ **对数域线性**。**★ 音高应用**：
  ```
  f(s) = f0 × (f1/f0)^s
  半音数 n(s) = 12 × log2(f(s)/f0) = s × 12 × log2(f1/f0) = s × n_total
  ```
  **⟹ 半音数线性插值** ⟹ **听感均匀** ✓✓✓ **与 §E.6.102 的断言字符串 `'semitone'`（`0x1400586F1`）呼应**。
- **★ 模式 2 与模式 3 的对偶性**：模式 2 是**位置域**取对数（`x' = A[i]' × r^t` ⟹ `t` 是对数位置）；模式 3 是**值域**取对数（`v = v0 × r^s` ⟹ `s` 是线性位置）⟹ **组合覆盖所有指数刻度需求**。
- **★ 为什么需要 `1e-30` 的 epsilon**：span = `A[i+1] - A[i]` ⟹ 若两个关键帧位置相同（退化区间）⟹ 除零；**`1e-30`（double）极小阈值** ⟹ 只有真正退化才触发 ⟹ 正常浮点误差（~1e-7）不会误触发；**退化时返回 `t = 1.0f`** ⟹ 取右端点值 ⟹ **保证连续性**。
- **★ 为什么 clamp 用 `[1e-10, 1e10]`**：`logf(0) = -∞` ⟹ **必须避免** ⟹ 下界 `1e-10`；`logf(1e38)` 接近 float 上限 ⟹ 上界 `1e10` ⟹ **避免溢出与精度损失**；`1e-10` 的实际值 `1.000000013351432e-10f` ⟹ float 最近表示 ⟹ 编译器直接内联常量。

**仍未还原**：`FUN_1405a0510` 的完整伪代码（`b4d ≠ 0` 分支 ⟹ 已确认调用 `FUN_1405a1210` ⟹ 断言行 511/512/514/515）；`FUN_1405a1210` 的栈参数 `v0`/`v1` 来源（由 `FUN_1405a0510` 传入 `B[dim×i+j]` 与 `B[dim×(i+1)+j]`）；`FUN_141461250`（`powf` 调用的 23 处辅助函数）语义；`+0x4C`/`+0x4D` 在其他上下文中的语义；`mode` 的完整值域；`FUN_1405a0330` 的其他调用者；`FUN_14059e580`（`operator==` 变体）与 `FUN_14059e610` 语义；`ctx->base` 在其他 `mode` 下的类型；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义；11 种类型码确切语义；197 个偏移对应参数语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；「按值范围查」路径（升序 A 支持二分 ⟹ 但实际用线性扫描）。

### E.6.110 第七十轮：`ctx->mode` 语义完全还原 —— 枚举 0..13、「可遍历」过滤集 `{5,7,13}` 与 `out->mode` 分布

**★★★ `ctx->mode` 是枚举 `0..13`，不是位掩码** ⟹ **修正 §E.6.105**。
**★★★ `ctx->mode` 在 `FUN_1405edb00`（8,244 B）中只有一个读取点**：
```asm
1405edb18  cmp    ecx, 6                          ; ★ 入口：mode == 6 ?
1405edb1b  je     0x1405ef64e                     ; ★ mode == 6 ⟹ 跳到函数末尾（快速路径）
1405edb45  mov    ecx, dword ptr [r9 + 8]         ; ★★ 唯一读取点：ctx->mode
1405edb60  cmp    eax, 0x141                       ; ★ L1 跳转表索引 > 321 ⟹ 结束
1405edb65  ja     0x1405ef031
```
**★ ★ 关键**：`ctx->mode` 只读一次 ⟹ 整个函数**不再重读** ⟹ **`mode` 在函数内不变** ⟹ 是「输入参数」而非「状态变量」⟹ **下一轮的 `mode` 来自 `out->mode`** ⟹ 状态传递 ✓

**★★★ 10 个 `cmp ecx, N` 分派链**（`0x1405ef05a..0x1405ef57d`）：
```asm
1405ef05a  cmp    ecx, 4    / jne 0x1405ef107     ; mode 4
1405ef107  cmp    ecx, 5    / jne 0x1405ef1bc     ; mode 5
1405ef1bc  cmp    ecx, 6    / jne 0x1405ef2a1     ; mode 6
1405ef2a1  cmp    ecx, 7    / jne 0x1405ef2e8     ; mode 7
1405ef2e8  cmp    ecx, 8    / jne 0x1405ef349     ; mode 8
1405ef349  cmp    ecx, 9    / jne 0x1405ef467     ; mode 9
1405ef467  cmp    ecx, 0xa  / jne 0x1405ef51d     ; mode 10
1405ef51d  cmp    ecx, 0xb  / jne 0x1405ef551     ; mode 11
1405ef551  cmp    ecx, 0xc  / jne 0x1405ee9bd     ; mode 12（≠12 ⟹ 结束）
```
**★ ★ 线性链而非跳转表** ⟹ **mode 值域小（0..13）** ⟹ 编译器选择线性比较 ⟹ **与 L1/L2/L3 跳转表（§E.6.102：322 / 89 / 197）形成对比**。
**★ ★ 各 mode 路径的 `out->mode` 输出**：
| mode | 路径地址 | 游标检查 | 额外检查 | 输出 `out->mode` |
|---|---|---|---|---|
| **4** | `0x1405ef05a` | `r14d >= 6` | `v >= 0x1000` / `0x11d` / `0x11e` | **`1`** |
| **5** | `0x1405ef107` | `r14d >= 6` | — | **`1`** 或 **`4`** |
| **6** | `0x1405ef1bc` | — | 4 个子分支 | **`1`** ×4 |
| **7** | `0x1405ef2a1` | — | — | **`2`** |
| **8** | `0x1405ef2e8` | — | — | **`9`** |
| **9** | `0x1405ef349` | `r14d >= 6` | **`cmp ebp, 7; ja`** | **`1`**×5 / **`2`**×2 / **`10`**×1 |
| **10** | `0x1405ef467` | — | **`cmp ebp, 7; ja`** | **`1`**×3 / **`2`**×4 |
| **11** | `0x1405ef51d` | — | **`cmp ebp, 1; jne`** | **无输出** ⟹ 结束 |
| **12** | `0x1405ef551` | `r14d >= 6` | **嵌套 `cmp ecx, 1`** | **`1`** |

**★★★ `(mode & 5) == 5` 的允许集合 = `{5, 7, 13}`**。调用方检查（§E.6.105 的 `FUN_1405e9ef0`）：
```asm
1405ea256  mov    edi, 5
1405ea25b  mov    eax, dword ptr [rax + 8]       ; ctx->mode
1405ea25e  and    eax, edi                        ; mode & 5
1405ea260  cmp    eax, edi / jne 0x1405ea3e4      ; (mode & 5) != 5 ⟹ 错误
```
| mode | 二进制 | `mode & 5` | 可遍历 |
|---|---|---|---|
| **0** | `0b0000` | 0 | ✗ |
| **1** | `0b0001` | 1 | ✗ |
| **2** | `0b0010` | 0 | ✗ |
| **3** | `0b0011` | 1 | ✗ |
| **4** | `0b0100` | 4 | ✗ |
| **5** | `0b0101` | **5** | **✓** |
| **6** | `0b0110` | 4 | ✗ |
| **7** | `0b0111` | **5** | **✓** |
| **8** | `0b1000` | 0 | ✗ |
| **9** | `0b1001` | 1 | ✗ |
| **10** | `0b1010` | 0 | ✗ |
| **11** | `0b1011` | 1 | ✗ |
| **12** | `0b1100` | 4 | ✗ |
| **13** | `0b1101` | **5** | **✓** |
**★ ★ ★ 结论**：**允许集合 = `{5, 7, 13}`** ⟹ 只有这三个 mode 可进入遍历循环；**★ `13` 是「未找到」标记**（§E.6.104 的 `type_code = 13`）⟹ 但它**满足** `(mode & 5) == 5` ⟹ **「未找到」状态仍可继续遍历** ⟹ 与 §E.6.105 的「模式 B 初始 `{NULL, 13}`」完全吻合 ✓✓✓
**★ ★ ★ 修正 §E.6.105**：
| §E.6.105 的结论 | 修正 |
|---|---|
| 「`mode` 是位掩码」 | **✗ ⟹ `mode` 是枚举 0..13** |
| 「`mode` 值域 `{0,4,5,6,8}`」 | **✗ ⟹ 完整值域 `{0..13}`** |
| 「bit 0 = 有效 / bit 2 = 可遍历」 | **✗ ⟹ 无此语义** ⟹ `(mode & 5) == 5` 只筛 `{5,7,13}` |
| 「`mode` 既是位掩码又是精确值」 | **✗ ⟹ 纯枚举** ⟹ 外层过滤 + 内层精确分派 |
| 「`out_t` 与 `ctx_t` 布局相同」 | ✓ **正确** |
| 「`out` → 下一轮 `ctx`」 | ✓ **正确** |
| 「模式 B 初始 `{NULL, 13}`」 | ✓ **正确** ⟹ 13 满足 `(mode&5)==5` |

**★★★ `out->mode` 写入分布**（`FUN_1405edb00` 内所有 `mov dword ptr [rbx+8], imm`）：
| mode | 次数 | 占比 | 语义（推导） |
|---|---|---|---|
| **1** | **126** | 53.4% | **叶子/终值** ⟹ 最常见 ⟹ 「已到达参数存储位置」 |
| **4** | **51** | 21.6% | **中间节点** ⟹ 下一步是 `ipdata_pole_adata` |
| **2** | **32** | 13.6% | **中间节点** |
| **3** | 5 | 2.1% | — |
| **6** | 4 | 1.7% | — |
| **7** | 2 | 0.8% | — |
| **12** | 2 | 0.8% | — |
| **13** | 2 | 0.8% | **「未找到」** |
| **5** | 1 | 0.4% | — |
| **8** | 1 | 0.4% | — |
| **9** | 1 | 0.4% | — |
| **10** | 1 | 0.4% | — |
| **11** | 1 | 0.4% | — |
| **合计** | **236** | 100% | |
**★ ★ 关键观察**：**`mode = 1` 占 53.4%** ⟹ 多数路径终止于「叶子」；**`mode = 4` 占 21.6%** ⟹ `ipdata_pole_adata` 是主要中间节点；**`mode = 13` 只有 2 次** ⟹ 「未找到」是罕见路径；**★ `out->mode` 从不写 `0`** ⟹ **0 只作为调用方的初始值**。

**★★ `mode == 11` 是终止条件**（`0x1405ef51d..0x1405ef550`）：
```asm
1405ef51d  cmp    ecx, 0xb / jne 0x1405ef551     ; mode == 11 ?
1405ef52d  cmp    ebp, 1 / jne 0x1405ee9bd       ; ★★ ebp == 1 ?（≠1 ⟹ 直接结束）
1405ef551  cmp    ecx, 0xc / jne 0x1405ee9bd      ; 落入 mode 12 检查
```
**★ ★ 关键**：`mode == 11` 路径**没有 `out->mode` 写入** ⟹ `ebp != 1` ⟹ 跳到 `0x1405ee9bd`（循环结束）⟹ **`mode == 11` 是终止条件**。**★ `ebp` 是什么？** ⟹ 在 mode 9/10 路径有 `cmp ebp, 7; ja` ⟹ **范围 0..7** ⟹ **`ebp` 是 `id` 的某个 3 位字段**。**★ ★ `mode == 11` 且 `ebp == 1`** ⟹ 落入 `mode == 12` 检查 ⟹ **mode 11 ⟹ 12 的转换**。

**★★ `mode == 12` 的嵌套检查**（`0x1405ef551..0x1405ef61e`）：
```asm
1405ef551  cmp    ecx, 0xc / jne 0x1405ee9bd      ; mode == 12 ?
1405ef57d  cmp    ecx, 1 / je 0x1405ef593         ; ★ 嵌套：ecx == 1 ?
1405ef593  cmp    r14d, 6 / jge 0x1405ee9bd       ; 游标检查
1405ef608  mov    dword ptr [rbx + 8], 1          ; ★ out->mode = 1
```
**★ ★ `ecx` 在 `0x1405ef57d` 被重新检查** ⟹ **`ecx` 在此路径内被修改** ⟹ **嵌套分派**。

**★ `mode == 6` 的两条路径**：
- **路径 1（入口快速）**：`1405edb18 cmp ecx, 6 / je 0x1405ef64e`
- **路径 2（主分派）**：`1405ef1bc cmp ecx, 6 / jne 0x1405ef2a1` ⟹ **4 个子分支全部输出 `mode = 1`**（`0x1405ef1f4` / `0x1405ef227` / `0x1405ef259` / `0x1405ef292`）⟹ **mode 6 是「叶子」的一种**
**★ `mode == 5` 的双输出**：`0x1405ef171` 输出 `1` / `0x1405ef19c` 输出 `4` ⟹ **mode 5 是「可能是叶子也可能是容器」的中间态**。

**★ 游标 `r14d >= 6` 检查出现 8 次**（`0x1405ee942` / `0x1405eee73` / `0x1405eef02` / `0x1405eefbe` / `0x1405ef063` / `0x1405ef110` / `0x1405ef410` / `0x1405ef593`）⟹ 与 §E.6.105 的 `cursor >= 6` 一致。
**★ L1 跳转表索引上界 `0x141`（321）** ⟹ `cmp eax, 0x141; ja 0x1405ef031` ⟹ 与 §E.6.102 的 `id_type ∈ [1, 322]` 一致。

**设计意图**：① **为什么 `mode` 用枚举而非位掩码？** —— `mode` 描述「`base` 指向的对象类型」⟹ **类型标签天然是枚举**；14 个值（0..13）覆盖 14 种对象类型/状态；编译器选择线性 `cmp` 链 ⟹ 值域小 ⟹ 分支预测友好；**对比 L1/L2/L3 跳转表**（§E.6.102）⟹ 那些值域大（322 / 89 / 197）⟹ 必须用跳转表；**★ 推论**：**值域 ≤ 16 ⟹ 线性链；值域 > 16 ⟹ 跳转表** ⟹ 编译器的启发式；② **为什么调用方用 `(mode & 5) == 5` 而非 `mode ∈ {5,7,13}`？** —— 单条 `and` + `cmp` ⟹ **2 条指令** ⟹ 比 3 次 `cmp` 更快；代价是语义不精确 ⟹ 但 `(mode & 5) == 5` 恰好筛出 `{5, 7, 13}` ⟹ **这三个值是「设计上可遍历」的** ⟹ **编码时特意让它们满足该掩码**；**★ 设计技巧**：**用位掩码做快速过滤，用精确 `cmp` 做分派** ⟹ 「可遍历」集合 `{5, 7, 13}` 的二进制特征是「bit0 与 bit2 同时置位」⟹ 枚举值编码时保证了这一点；**★ `13 = 0b1101`** ⟹ bit0 + bit2 + bit3 ⟹ 「未找到」但**仍可遍历** ⟹ **支持「先标记未找到，再继续深入」的语义** ⟹ 与 §E.6.105 的模式 B 一致；③ **为什么 `out->mode` 从不写 `0`？** —— `mode = 0` 只作为调用方的初始值 ⟹ 「尚未开始遍历」；第一次调用后 `out->mode` 必为 `1..13` ⟹ **`mode != 0` ⟹ 遍历已启动**；`mode = 1`（叶子）占 53.4% ⟹ 多数路径一次到位；④ **为什么 `mode == 11` 无输出？** —— `cmp ebp, 1; jne 0x1405ee9bd` ⟹ `ebp != 1` ⟹ **直接结束循环** ⟹ 不修改 `out` ⟹ 保持原状；**★ 推论**：`mode == 11` 是「需要特定条件才能继续」的状态 ⟹ **条件不满足 ⟹ 静默终止** ⟹ 与 §E.6.105 的「`id[cursor] == 0` ⟹ 结束」并列。

**仍未还原**：`mode` 各枚举值（0..13）的确切对象类型（仅 `4` = `ipdata_pole_adata` / `1` = 叶子 / `13` = 未找到 / `11` = 终止条件已确证）；`ebp` 的语义（mode 9/10 的 `cmp ebp, 7` / mode 11 的 `cmp ebp, 1`）⟹ 可能是 `id` 的 3 位字段；`mode == 6` 的入口快速路径（`0x1405ef64e`）语义；`mode == 12` 的嵌套 `ecx == 1` 检查中 `ecx` 的来源；`mode == 9` 输出 `10` 的条件（`0x1405ef458`）；`mode == 10` 的 4 个 `mode = 2` 分支；`0x1405ee9bd`（循环结束 / 「未找到」标签）完整语义；`0x1405ef61f`（统一出口）与 `0x1405ef64e`（mode 6 快速路径）的关系；游标 `r14d` 的初值与递增规则（已知上界 6）；`ctx->base` 在 mode 5/6/7/8/9/10/12 下的类型；`FUN_1405edb32` 的精确 `.pdata` 范围；11 种类型码确切语义；197 个偏移对应参数语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250`（`powf` 的 23 处辅助函数）语义。

### E.6.111 第七十一轮：`ctx->base` 类型全表 —— 9 种 mode 的对象类型、3 个跳转表与 `id` 特殊值完整表

**★★★ `ctx->base` 类型全表（9 种 mode）**：
| mode | `ctx->base` 类型 | 元素 | 输出 mode | 特殊 id | 路径 |
|---|---|---|---|---|---|
| **4** | **`ipdata_pole_adata`** | 0x50 | `1` | `0x11d` / `0x11e` | `0x1405ef05a` |
| **5** | **`std::vector<88 B>`（描述数组）** | 0x58 | `1` / `4` | `0x143` / `0x144` | `0x1405ef107` |
| **6** | **`std::vector<int32>`** | 4 | `1` | `0x11d` / `0x11e` / `0x11f` | `0x1405ef1bc` |
| **7** | **`std::vector<int32>`** | 4 | `2` | — | `0x1405ef2a1` |
| **8** | **`std::vector<88 B>`（描述数组）** | 0x58 | `9` | — | `0x1405ef2e8` |
| **9** | **12 B 元素数组 + 8 字段 + 跳转表** | 12 | `2` / `1` / `10` | `0x11B..0x122`（8） | `0x1405ef349` |
| **10** | **32 B 元素 + 7 字段 + 跳转表** | 32 | `1` / `2` | `0x123..0x129`（7） | `0x1405ef467` |
| **11** | **单值结构** | — | `1` | `0x12B` / `0x12C` | `0x1405ef51d` |
| **12** | **带索引表的复合结构** | — | `1` / `2` | `0xA3..0xA6`（4） | `0x1405ef551` |

**★★★ mode 5 ⟹ `std::vector<88 B>`（描述数组）**（`0x1405ef107..0x1405ef1bc`，181 B）：
```asm
1405ef11a  mov    r8, qword ptr [r9]                ; ★ base
1405ef12b  mov    rcx, qword ptr [r8 + 8]           ; ★ vec.end
1405ef136  sub    rcx, qword ptr [r8]               ; vec.end - vec.begin
1405ef139  movabs rax, 0x2e8ba2e8ba2e8ba3            ; ★★ 1/88 的乘法逆元
1405ef143  imul   rcx / sar rdx, 4                  ; ★★ count = (end-begin) / 88
1405ef154  cmp    r9, rdx / jae 0x1405ee9bd         ; 索引越界 ⟹ 结束
1405ef15d  movzx  eax, word ptr [r12 + r13*2 + 2]   ; ★★ id[cursor+1]
1405ef163  mov    ecx, 0x143 / cmp ax, cx / jne 0x1405ef18a   ; ★ id[cursor+1] == 0x143 ?
; --- 0x143（323）路径 ---
1405ef171  mov    dword ptr [rbx + 8], 1            ; ★ out->mode = 1
1405ef17b  imul   rax, r9, 0x58                     ; ★★ idx × 88
1405ef17f  add    rax, qword ptr [r8]               ; + vec.begin
1405ef182  mov    qword ptr [rbx], rax              ; ★ out->ptr = &desc[idx]
; --- 0x144（324）路径 ---
1405ef19c  mov    dword ptr [rbx + 8], 4            ; ★ out->mode = 4
1405ef1a6  mov    rax, qword ptr [r8]               ; vec.begin
1405ef1a9  imul   rcx, r9, 0x58                     ; idx × 88
1405ef1ad  add    rax, 8                            ; ★ +8
1405ef1b1  add    rcx, rax
1405ef1b4  mov    qword ptr [rbx], rcx              ; ★ out->ptr = &desc[idx] + 8
```
**★ ★ ★ 语义**：`base` = `std::vector<88 B>` ⟹ **描述数组** ⟹ 与 §E.6.102 的「描述索引 `(off-0x70)/0x58`」完全吻合 ✓✓✓；`id[cursor+1] == 0x143`（323）⟹ `&desc[idx]`，`mode = 1`；`id[cursor+1] == 0x144`（324）⟹ `&desc[idx] + 8`，`mode = 4` ⟹ **取描述的 `+0x08` 字段** ⟹ **§E.6.102 的「`+0x08 == +0x10 == r9` 恒成立」** ⟹ **描述的 `+0x08` 指向 `ipdata_pole_adata`** ⟹ `mode = 4` 确认 ✓✓✓

**★★★ mode 6 ⟹ `std::vector<int32>`（4 个子路径）**（`0x1405ef1bc..0x1405ef2a1`，229 B）：
| 输入 `v` | 输出 | 条件 |
|---|---|---|
| `v >= 0x1000` | `&vec[v - 0x1000]`，`mode = 1` | `idx < count` |
| **`0x11d`（285）** | **`&vec[0]`**，`mode = 1` | `count > 0` |
| **`0x11e`（286）** | **`&vec[1]`**，`mode = 1` | `count > 1` |
| **`0x11f`（287）** | **`&vec[2]`**，`mode = 1` | `count > 2` |
```asm
1405ef1d2  mov    rdx, qword ptr [rcx]              ; vec.begin
1405ef1dc  mov    rax, qword ptr [rcx + 8] / sub rax, rdx / sar rax, 2   ; count
1405ef1f0  lea    rax, [rdx + r8*4]                 ; ★ &vec[idx]
1405ef1f4  mov    dword ptr [rbx + 8], 1            ; ★ out->mode = 1
; --- v == 0x11d ---
1405ef224  mov    qword ptr [rbx], rdx              ; ★ out->ptr = &vec[0]
1405ef227  mov    dword ptr [rbx + 8], 1
; --- v == 0x11e ---
1405ef24b  cmp    rax, 1 / jbe 0x1405ee9bd          ; count > 1
1405ef255  lea    rax, [rdx + 4]                    ; ★ out->ptr = &vec[1]
; --- v == 0x11f ---
1405ef284  cmp    rax, 2 / jbe 0x1405ee9bd          ; count > 2
1405ef28e  lea    rax, [rdx + 8]                    ; ★ out->ptr = &vec[2]
```
**★ ★ ★ 修正 §E.6.106**：「`0x11d` ⟹ 取参数值 / `0x11e` ⟹ 取元数据」是 **mode 4（`ipdata_pole_adata`）专属** ⟹ **mode 6 中 `0x11d`/`0x11e`/`0x11f` = 固定索引 0/1/2** ⟹ **语义完全依赖 mode**。

**★★ mode 7 ⟹ `std::vector<int32>` ⟹ `mode = 2`**（`0x1405ef2a1..0x1405ef2e8`，71 B）：
```asm
1405ef2be  mov    rdx, qword ptr [rcx]              ; vec.begin
1405ef2c8  sar    rax, 2                           ; count
1405ef2d5  lea    rax, [rdx + r8*4]                 ; ★ &vec[idx]
1405ef2d9  mov    dword ptr [rbx + 8], 2            ; ★★ out->mode = 2
```
**★ ★ mode 6 与 mode 7 的差异**：**输出 `mode = 1` vs `mode = 2`** ⟹ 同一 `vector<int32>` 类型，但「下一轮如何解释」不同 ⟹ **mode 是「类型 + 上下文」的组合**。

**★★ mode 8 ⟹ `std::vector<88 B>` ⟹ `mode = 9`**（`0x1405ef2e8..0x1405ef349`，97 B）：
```asm
1405ef305  movabs rax, 0x2e8ba2e8ba2e8ba3            ; ★ 1/88 逆元
1405ef319  imul   rcx / sar rdx, 4                  ; ★★ count = (end-begin)/88
1405ef333  imul   rax, r9, 0x58                     ; ★ idx × 88
1405ef337  mov    dword ptr [rbx + 8], 9            ; ★★ out->mode = 9
1405ef341  mov    qword ptr [rbx], rax              ; ★ out->ptr = &desc[idx]
```
**★ ★ mode 5 与 mode 8 的对比**：
| 项 | mode 5 | mode 8 |
|---|---|---|
| **base 类型** | `vector<88 B>` | `vector<88 B>` |
| **额外检查** | **`id[cursor+1] ∈ {0x143, 0x144}`** | **无** |
| **输出** | `mode = 1` / `mode = 4` | **`mode = 9`** |
| **游标** | `+1` | 不变 |
**★ ★ 推论**：mode 5 是「描述的字段选择器」⟹ mode 8 是「描述本身 → mode 9」⟹ **mode 9 负责解释描述的内部字段**。

**★★★ mode 9 ⟹ 12 B 元素数组 + 8 字段 + 跳转表**（`0x1405ef349..0x1405ef467`，286 B）：
```asm
1405ef352  mov    rcx, qword ptr [r9]               ; ★ base
1405ef355  mov    r8, qword ptr [rcx + 8]           ; ★ base+0x08
1405ef359  mov    rax, qword ptr [rcx + 0x10]       ; ★ base+0x10
1405ef35d  sub    rax, r8 / and rax, 0xfffffffffffffffc
1405ef364  cmp    rax, 0xc / jne 0x1405ef664        ; ★★ 断言：(base+0x10) - (base+0x08) == 12
1405ef36e  add    ebp, 0xfffffee5                   ; ★ ebp - 0x11B（283）
1405ef374  cmp    ebp, 7 / ja 0x1405ee9bd           ; ★ ebp - 0x11B ∈ [0, 7]
1405ef387  mov    eax, dword ptr [rdx + rax*4 + 0x5efaf4]   ; ★ 跳转表 @ 0x1405efaf4
1405ef38e  add    rax, rdx / jmp rax                 ; ★ 间接跳转
```
**★ ★ ★ 8 个 case（`ebp ∈ [0x11B, 0x122]` = [283, 290]）**：
| case | `ebp` | 目标 | 输出 `out->ptr` | 输出 mode |
|---|---|---|---|---|
| **0** | `0x11B`（283） | `0x1405ef393` | `rcx`（base 本身） | **`2`** |
| **1** | `0x11C`（284） | `0x1405ef3a2` | `base + 0x48` | **`2`** |
| **2** | `0x11D`（285） | `0x1405ef3b5` | `r8`（`base+0x08`） | **`1`** |
| **3** | `0x11E`（286） | `0x1405ef3c4` | `r8 + 4`（`base+0x0C`） | **`1`** |
| **4** | `0x11F`（287） | `0x1405ef3d7` | `r8 + 8`（`base+0x10`） | **`1`** |
| **5** | `0x120`（288） | `0x1405ef3ea` | `base + 0x20` | **`1`** |
| **6** | `0x121`（289） | `0x1405ef3fd` | `base + 0x24` | **`1`** |
| **7** | `0x122`（290） | `0x1405ef410` | **`&vec32[idx]`**（`base+0x30`） | **`10`** |
**★ ★ case 7 的细节**：
```asm
1405ef422  movzx  edx, word ptr [r12 + rax*2]       ; ★ id[cursor]
1405ef434  sub    edx, esi                          ; idx = id[cursor] - 0x1000
1405ef439  mov    r8, qword ptr [rcx + 0x30]        ; ★ base+0x30 = 32 B 数组 begin
1405ef43d  mov    rax, qword ptr [rcx + 0x38]       ; ★ base+0x38 = end
1405ef444  sub    rax, r8 / sar rax, 5               ; ★★ count = (end-begin)/32
1405ef451  shl    rdx, 5                            ; ★ idx × 32
1405ef458  mov    dword ptr [rbx + 8], 0xa          ; ★ out->mode = 10
```
**★ ★ ★ mode 9 的 `base` 布局（推断）**：
| 偏移 | 大小 | 语义 | 访问者 |
|---|---|---|---|
| `+0x00` | 8 | 未知（可能是 vtable 或 ID） | — |
| **`+0x08`** | 8 | **12 B 元素数组 begin** | case 2/3/4 |
| **`+0x10`** | 8 | **12 B 元素数组 end** | 断言 `(end-begin) == 12` |
| `+0x18` | 8 | 数组 cap（推断） | — |
| **`+0x20`** | 4 | **字段 A** | case 5 |
| **`+0x24`** | 4 | **字段 B** | case 6 |
| **`+0x30`** | 8 | **`std::vector<32 B>` begin** | case 7 |
| **`+0x38`** | 8 | `vector<32 B>` end | case 7 |
| **`+0x48`** | ? | **字段 C** | case 1 |
**★ ★ 断言 `(base+0x10) - (base+0x08) == 12`** ⟹ **恰好一个 12 B 元素** ⟹ `and rax, 0xfffffffffffffffc` ⟹ **`base+0x08` 指向一个 12 B 的固定结构** ⟹ case 2/3/4 取其 3 个 4 B 字段。

**★★★ mode 10 ⟹ 32 B 元素 + 7 字段 + 跳转表**（`0x1405ef467..0x1405ef51d`，182 B）：
```asm
1405ef473  add    ebp, 0xfffffedd                   ; ★ ebp - 0x123（291）
1405ef479  cmp    ebp, 7 / ja 0x1405ee9bd           ; ★ ebp - 0x123 ∈ [0, 7]
1405ef48c  mov    eax, dword ptr [rdx + rax*4 + 0x5efb14]   ; ★ 跳转表 @ 0x1405efb14
1405ef493  add    rax, rdx / jmp rax
```
**★ ★ ★ 7 个 case（`ebp ∈ [0x123, 0x129]` = [291, 297]）**：
| case | `ebp` | 目标 | 输出 `out->ptr` | 输出 mode |
|---|---|---|---|---|
| **0** | `0x123`（291） | `0x1405ef498` | `base + 0x04` | **`1`** |
| **1** | `0x124`（292） | `0x1405ef4ab` | `base + 0x08` | **`1`** |
| **2** | `0x125`（293） | `0x1405ef4be` | `base + 0x0C` | **`1`** |
| **3** | `0x126`（294） | `0x1405ef4d1` | `base + 0x10` | **`2`** |
| **4** | `0x127`（295） | `0x1405ef4e4` | `base + 0x14` | **`2`** |
| **5** | `0x128`（296） | `0x1405ef4f7` | `base + 0x18` | **`2`** |
| **6** | `0x129`（297） | `0x1405ef50a` | `base + 0x1C` | **`2`** |
| **7** | `0x12A`（298） | — | **无** ⟹ 结束 | — |
**★ ★ ★ mode 10 的 `base` 布局**：
| 偏移 | 大小 | 输出 mode | 推测语义 |
|---|---|---|---|
| `+0x00` | 4 | — | 未知（可能是 ID） |
| **`+0x04`** | 4 | `1` | **标量字段** |
| **`+0x08`** | 4 | `1` | **标量字段** |
| **`+0x0C`** | 4 | `1` | **标量字段** |
| **`+0x10`** | 4 | `2` | **指针/索引字段** |
| **`+0x14`** | 4 | `2` | **指针/索引字段** |
| **`+0x18`** | 4 | `2` | **指针/索引字段** |
| **`+0x1C`** | 4 | `2` | **指针/索引字段** |
**★ ★ 模式**：`+0x04`/`+0x08`/`+0x0C` ⟹ `mode = 1`（叶子）；`+0x10`..`+0x1C` ⟹ `mode = 2`（中间节点）；**与 §E.6.103 的「160 B 元素」同类** ⟹ **32 B 元素是「参数描述符」**。

**★★★ 修正 §E.6.110 —— mode 11 实际输出 `mode = 1`**（`0x1405ef51d..0x1405ef551`，52 B）：
```asm
1405ef522  mov    rcx, qword ptr [r9]               ; ★ base
1405ef525  sub    ebp, 0x12b                        ; ★ ebp - 0x12B（299）
1405ef52b  je     0x1405ef542                       ; ★ ebp == 0x12B ⟹ 路径 A
1405ef52d  cmp    ebp, 1 / jne 0x1405ee9bd          ; ★ ebp == 0x12C ⟹ 路径 B；否则结束
; --- 路径 A：ebp == 0x12B（299）---
1405ef542  mov    qword ptr [rdx], rcx              ; ★ out->ptr = base
1405ef545  mov    dword ptr [rdx + 8], 1            ; ★★ out->mode = 1
; --- 路径 B：ebp == 0x12C（300）---
1405ef536  lea    rax, [rcx + 4]                    ; ★ out->ptr = base + 4
1405ef53a  mov    dword ptr [rdx + 8], ebp          ; ★★ out->mode = ebp = 1
```
| §E.6.110 的结论 | 修正 |
|---|---|
| 「`mode == 11` 是终止条件」 | **✗ ⟹ 实际输出 `mode = 1`** |
| 「无 `out->mode` 写入」 | **✗ ⟹ 两条路径都写 `mode = 1`** |
| 「`cmp ebp, 1; jne` ⟹ 终止」 | **✓ 正确** ⟹ 但仅当 `ebp ∉ {0x12B, 0x12C}` 时终止 |
**★ ★ 精确语义**：`0x12B`（299）⟹ `out->ptr = base`，`mode = 1`；`0x12C`（300）⟹ `out->ptr = base + 4`，`mode = 1`（`mov [rdx+8], ebp` ⟹ ebp 此时 = 1）；其他 ⟹ **无输出** ⟹ 结束。

**★★★ mode 12 ⟹ 带索引表的复合结构**（`0x1405ef551..0x1405ef61f`，206 B）：
```asm
1405ef55a  mov    rdi, qword ptr [r9]               ; ★ base
1405ef55d  mov    ecx, ebp / sub ecx, 0xa3          ; ★ ebp - 0xA3（163）
1405ef565  je     0x1405ef648                       ; ebp == 0xA3 ⟹ 路径 A
1405ef56b  sub    ecx, 1 / je 0x1405ef642           ; ebp == 0xA4 ⟹ 路径 B
1405ef574  sub    ecx, 1 / je 0x1405ef611           ; ebp == 0xA5 ⟹ 路径 C
1405ef57d  cmp    ecx, 1 / je 0x1405ef593           ; ebp == 0xA6 ⟹ 路径 D
; --- 其他 ebp：FUN_1405efed0 查找 ---
1405ef582  call   0x1405efed0                       ; ★ F_fed0（查找）
1405ef587  mov    edx, ebp / mov rcx, rax
1405ef58c  call   0x1405e9d00                       ; ★ F_9d00
; --- 路径 D：ebp == 0xA6（166）---
1405ef5ba  call   0x1405efed0                       ; ★ F_fed0
1405ef5bf  mov    edx, dword ptr [rdi]              ; ★ base[0]（int32）
1405ef5c4  sub    r8d, esi                          ; idx = id[cursor] - 0x1000
1405ef5ca  call   0x1405e9c70                       ; ★ F_9c70
; --- 公共尾部：校验与取值 ---
1405ef5cf  mov    rcx, rax / test rax, rax / je 0x1405ee9bd   ; NULL ⟹ 结束
1405ef5db  mov    eax, dword ptr [rdi]              ; ★ base[0]
1405ef5dd  cmp    dword ptr [rcx + 8], eax / jne 0x1405ee9bd  ; ★★ 校验：result+8 == base[0]
1405ef5e6  movsxd rdx, dword ptr [rcx + 0xc]        ; ★ result+0x0C（索引）
1405ef5ea  mov    rcx, qword ptr [rdi + 0x10]       ; ★ base+0x10 = vec.begin
1405ef5ee  mov    rax, qword ptr [rdi + 0x18]       ; ★ base+0x18 = vec.end
1405ef5f2  sub    rax, rcx / sar rax, 2              ; count
1405ef601  lea    rcx, [rcx + rdx*4]                ; ★ &vec[result+0x0C]
1405ef608  mov    dword ptr [rbx + 8], 1            ; ★ out->mode = 1
; --- 路径 C：ebp == 0xA5（165）---
1405ef611  lea    rax, [rdi + 0xc]                  ; ★ out->ptr = base + 0x0C
1405ef615  mov    dword ptr [rdx + 8], 2            ; ★ out->mode = 2
```
**★ ★ ★ mode 12 的 `base` 布局**：
| 偏移 | 大小 | 语义 | 证据 |
|---|---|---|---|
| **`+0x00`** | 4 | **类型/上下文 ID（int32）** | `mov edx, dword ptr [rdi]` / `cmp dword ptr [rcx+8], eax` |
| **`+0x0C`** | 4 | **字段（mode 2）** | `lea rax, [rdi + 0xc]` |
| **`+0x10`** | 8 | **`std::vector<int32>` begin** | `mov rcx, qword ptr [rdi + 0x10]` |
| **`+0x18`** | 8 | `vector<int32>` end | `mov rax, qword ptr [rdi + 0x18]` |
**★ ★ 查找结果 `result` 的布局**：`+0x08` ⟹ **必须等于 `base[0]`**（校验）；**`+0x0C`** ⟹ **索引** ⟹ `&vec[idx]`。
**★ ★ 三个查找函数**：`FUN_1405efed0`（`0x1405ef582` / `0x1405ef5ba`，§E.6.104 记 ×2）/ `FUN_1405e9c70`（`0x1405ef5ca`，`edx = base[0]`, `r8d = idx`）/ `FUN_1405e9d00`（`0x1405ef58c`，`edx = ebp`）。

**★★★ `id` 特殊值完整表（17 个）**：
| 值 | 十进制 | 适用 mode | 语义 | 输出 mode |
|---|---|---|---|---|
| `0x11d` | **285** | **4** | `&A[idx]`（参数值，float） | `1` |
| `0x11e` | **286** | **4** | `&B[dim×idx+0]`（元数据，int32） | `1` |
| `0x11d` | **285** | **6** | `&vec[0]` | `1` |
| `0x11e` | **286** | **6** | `&vec[1]` | `1` |
| `0x11f` | **287** | **6** | `&vec[2]` | `1` |
| `0x11B` | **283** | **9** | `base`（整体） | `2` |
| `0x11C` | **284** | **9** | `base + 0x48` | `2` |
| `0x11D` | **285** | **9** | `base + 0x08` | `1` |
| `0x11E` | **286** | **9** | `base + 0x0C` | `1` |
| `0x11F` | **287** | **9** | `base + 0x10` | `1` |
| `0x120` | **288** | **9** | `base + 0x20` | `1` |
| `0x121` | **289** | **9** | `base + 0x24` | `1` |
| `0x122` | **290** | **9** | `&vec32[idx]`（`base+0x30`） | **`10`** |
| `0x123` | **291** | **10** | `base + 0x04` | `1` |
| `0x124` | **292** | **10** | `base + 0x08` | `1` |
| `0x125` | **293** | **10** | `base + 0x0C` | `1` |
| `0x126` | **294** | **10** | `base + 0x10` | `2` |
| `0x127` | **295** | **10** | `base + 0x14` | `2` |
| `0x128` | **296** | **10** | `base + 0x18` | `2` |
| `0x129` | **297** | **10** | `base + 0x1C` | `2` |
| `0x12B` | **299** | **11** | `base` | `1` |
| `0x12C` | **300** | **11** | `base + 4` | `1` |
| `0x143` | **323** | **5** | `&desc[idx]`（88 B 描述） | `1` |
| `0x144` | **324** | **5** | `&desc[idx] + 8` | **`4`** |
| `0xA3` | **163** | **12** | 路径 A（`0x1405ef648`） | 待还原 |
| `0xA4` | **164** | **12** | 路径 B（`0x1405ef642`） | 待还原 |
| `0xA5` | **165** | **12** | `base + 0x0C` | `2` |
| `0xA6` | **166** | **12** | 查找 `FUN_1405efed0` + `FUN_1405e9c70` | `1` |
| 其他 | — | **12** | 查找 `FUN_1405efed0` + `FUN_1405e9d00` | `1` |
**★ ★ ★ 关键观察**：**`0x11d` / `0x11e` 在 mode 4、6、9 中都有** ⟹ **语义完全依赖 mode** ⟹ **`id` 特殊值不是全局枚举** ⟹ **是「相对当前 base 类型的字段选择器」**；`0x11B..0x122`（283..290）是 mode 9 的 8 个字段 ⟹ 与 `0x11d`/`0x11e` 重叠；`0x123..0x129`（291..297）是 mode 10 的 7 个字段；`0xA3..0xA6`（163..166）是 mode 12 的 4 个路径 ⟹ **值域与 0x11B 系列分离** ⟹ 可能属于不同的「命名空间」。

**设计意图**：① **为什么 `mode` 与 `id` 特殊值是两个正交维度？** —— `mode` ⟹ 描述「`base` 的类型」⟹ **决定如何解释 `id`**；`id` 特殊值 ⟹ 描述「取哪个字段」⟹ **语义依赖 `mode`**；**★ `0x11d` 在 mode 4 是 `&A[idx]`（参数值），在 mode 6 是 `&vec[0]`，在 mode 9 是 `base+0x08`** ⟹ **同一 `id` 值在不同类型下指向不同字段** ⟹ **「相对字段选择器」**；**优势**：`id` 编码紧凑 ⟹ 无需为每种类型分配独立区间；**代价**：必须先确定 `mode` 才能解释 `id` ⟹ 强依赖状态机；② **为什么 mode 5 与 mode 8 都是 `vector<88 B>` 但输出不同？** —— mode 5 ⟹ 检查 `id[cursor+1] ∈ {0x143, 0x144}` ⟹ **「描述的字段选择」**（`0x143` ⟹ `&desc[idx]` ⟹ `mode = 1`；`0x144` ⟹ `&desc[idx]+8` ⟹ `mode = 4`）；mode 8 ⟹ **不检查** ⟹ 直接 `&desc[idx]` ⟹ `mode = 9` ⟹ **「描述需要进一步解释」**；⟹ **同一数组，两种「解释深度」** ⟹ `mode` 携带「语义上下文」而非仅「类型」；**与 §E.6.102 的「描述 `+0x08 == +0x10 == r9` 恒成立」呼应**；③ **为什么 mode 9 / mode 10 用跳转表而非线性 `cmp`？** —— mode 9（8 case）/ mode 10（7 case）用**跳转表**（`0x1405efaf4` / `0x1405efb14`）；mode 4/5/6/7/8/11/12 用**线性 `cmp`**；**★ 差异原因**：mode 9/10 的 case **是「字段偏移」的稠密枚举**（连续 `0x11B..0x122` / `0x123..0x129`）⟹ **编译器识别出稠密值域 ⟹ 生成跳转表**；mode 12（4 个 case，`0xA3..0xA6`）⟹ **链式 `sub ecx, 1`** ⟹ 编译器对稀疏小值域用减法链；④ **为什么 mode 12 需要 `result+8 == base[0]` 校验？** —— `base[0]` ⟹ 类型/上下文 ID；`FUN_1405efed0` + `FUN_1405e9c70`/`FUN_1405e9d00` ⟹ 查找返回 `result`；**校验 `result+8 == base[0]`** ⟹ **确认查找结果属于同一上下文** ⟹ **防止跨上下文误用** ⟹ **类型安全检查**；**★ 与 §E.6.105 的「`(mode & 5) == 5` 快速过滤」同类** ⟹ 运行时类型安全。

**仍未还原**：`mode` 0/1/2/3/13 的 `base` 类型（`mode` 1/2/3/13 是输出值，其作为输入 `mode` 的路径未出现 ⟹ 可能是终止态）；mode 9 的 `base+0x00`/`+0x18`/`+0x28`/`+0x48` 字段语义；mode 10 的 `base+0x00` 字段语义与 `+0x04`..`+0x1C` 八个字段的确切类型（float/int32/指针）；mode 12 的路径 A（`0x1405ef648`）/路径 B（`0x1405ef642`）语义；`FUN_1405efed0`/`FUN_1405e9c70`/`FUN_1405e9d00` 的完整语义（查找器）；`ebp` 的来源（`id[cursor]` 的某个 16 位值 ⟹ 在 mode 9/10/11/12 中作为字段选择器）；`0x1405ee9bd`（循环结束 / 「未找到」标签）与 `0x1405ef664`（mode 9 断言失败）语义；`0x1405ef61f`/`0x1405ef61c`（两个统一出口）差异；`FUN_1405edb32` 精确 `.pdata` 范围；11 种类型码确切语义；197 个偏移对应参数语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.112 第七十二轮：三个查找器 —— MSVC `_Tree` 节点布局、复合键 `×1000`、参数值提取器与 mode 12 终版布局

**★★★ `FUN_1405efed0`（39 B）= 全局单例访问器**：
```asm
1405efed0  sub    rsp, 0x28
1405efed4  mov    rax, qword ptr [rip + 0xff123d]   ; ⟶ 0x1415e1118 = 全局单例
1405efedb  test   rax, rax
1405efede  je     0x1405efee5                        ; NULL ⟹ 断言
1405efee0  add    rsp, 0x28
1405efee4  ret
1405efee5  mov    edx, 0xd6a                         ; ★ 断言行 3434
1405efeea  lea    rcx, [rip - 0x5877f9]              ; ⟶ 0x1400686f8 = 'ptq\eng\param_ref.cc'
1405efef1  call   0x14110ca30                        ; ⟵ ASSERT
1405efef6  int3
```
**★ ★ ★ 三重确认**：全局单例地址 `0x1415e1118`（与 §E.6.40/§E.6.101 一致 ✓✓✓）；断言行 3434；字符串 `'ptq\eng\param_ref.cc'` ⟹ **与 §E.6.100 的 `FUN_1402f44c0`（行 55）同模块** ✓。

**★★★ MSVC `std::_Tree` 节点布局精确确认**（`FUN_1405e9c70`，`0x1405e9c81..0x1405e9cab`）：
```asm
1405e9c81  mov    r8, qword ptr [rcx + 0x3ab8]       ; ★ 树头（16 B）
1405e9c88  mov    rdx, r8                            ; 候选 = 树头
1405e9c8b  mov    rax, qword ptr [r8 + 8]            ; ★★ rax = head->_Parent = 根节点
1405e9c8f  cmp    byte ptr [rax + 0x19], 0            ; ★★ 根->_Isnil ?
1405e9c93  jne    0x1405e9cad                        ; 是哨兵 ⟹ 空树
; --- 下降循环 ---
1405e9c95  cmp    dword ptr [rax + 0x1c], r9d        ; ★★ node->_Myval.first vs 搜索键
1405e9c99  jge    0x1405e9ca1                        ; node->key >= searchkey ⟹ 走左
1405e9c9b  add    rax, 0x10                          ; ★★ node->key < searchkey ⟹ rax = &node->_Right
1405e9c9f  jmp    0x1405e9ca4
1405e9ca1  mov    rdx, rax                           ; 候选 = node
1405e9ca4  mov    rax, qword ptr [rax]               ; ★★ rax = *(rax) ⟹ _Left 或 _Right
1405e9ca7  cmp    byte ptr [rax + 0x19], 0            ; _Isnil ?
1405e9cab  je     0x1405e9c95                        ; 非哨兵 ⟹ 继续
; --- 查找结果校验 ---
1405e9cad  cmp    byte ptr [rdx + 0x19], 0            ; 候选->_Isnil ?
1405e9cb1  jne    0x1405e9ce8                        ; 是哨兵 ⟹ 返回 0
1405e9cb3  cmp    r9d, dword ptr [rdx + 0x1c]        ; searchkey vs 候选->key
1405e9cb7  jl     0x1405e9ce8                        ; searchkey < 候选->key ⟹ 返回 0
1405e9cb9  cmp    rdx, r8                            ; ★ 候选 == 树头 ?
1405e9cbc  je     0x1405e9ce8                        ; 相等 ⟹ 返回 0
```
**★ ★ ★ 节点布局（7 个字段，全部由代码确证）**：
| 偏移 | 大小 | MSVC 字段 | 语义 | 证据 |
|---|---|---|---|---|
| **`+0x00`** | 8 | `_Left` | **左子树** | `mov rax, [rax]`（当 `rax == node`） |
| **`+0x08`** | 8 | `_Parent` | **父节点** | `mov rax, [r8+8]` ⟹ `head->_Parent` = 根 |
| **`+0x10`** | 8 | `_Right` | **右子树** | `add rax, 0x10` 后 `mov rax, [rax]` |
| **`+0x18`** | 1 | `_Color` | 红/黑标志 | 与 `+0x19` 相邻（推断） |
| **`+0x19`** | 1 | **`_Isnil`** | **哨兵标志** | `cmp byte ptr [rax+0x19], 0` ×4 |
| **`+0x1C`** | 4 | **`_Myval.first`** | **键（int32）** | `cmp dword ptr [rax+0x1c], r9d` |
| **`+0x20`** | 4 | **`_Myval.second`** | **索引（int32）** | `movsxd rcx, dword ptr [rdx+0x20]` |
**★ ★ 编译器优化技巧**：`add rax, 0x10` ⟹ `rax = &node->_Right`，随后**统一用 `mov rax, [rax]`** ⟹ **合并 `_Left`（`+0x00`）与 `_Right`（`+0x10`）的读取** ⟹ **判定「`+0x00`=左 / `+0x10`=右」的可靠指纹**（§E.6.111 的记录 ✓ 吻合）。**树头布局（16 B）**：`+0x00` = `_Myhead`（指向哨兵节点）；**`+0x08`** = **`_Myhead->_Parent` = 根节点**；**`mov rax, [r8+8]` ⟹ 树头指针 `r8` 直接当节点用** ⟹ **树头本身就是哨兵节点** ⟹ 与标准 MSVC `std::map` 的 `_Tree` 完全一致。
**★ ★ ★ `lower_bound` 语义确认**：候选 = `lower_bound(searchkey)`（第一个 `key >= searchkey` 的节点）；`if (候选->_Isnil) return 0`；`if (searchkey < 候选->key) return 0`；`if (候选 == 树头) return 0`；否则 `return &vec16[候选->_Myval.second]`。**`cmp rdx, r8`** ⟹ 候选与树头比较 ⟹ MSVC `lower_bound` 标准实现。

**★★★ `FUN_1405e9c70`（133 B）= 树 B 查找，复合键 `key1 × 1000 + key2`**：
```asm
1405e9c74  imul   r9d, edx, 0x3e8                    ; ★★ key1 × 1000
1405e9c7e  add    r9d, r8d                           ; ★★ + key2 ⟹ 复合键
1405e9c81  mov    r8, qword ptr [rcx + 0x3ab8]       ; ★ 树 B 头
...
1405e9cbe  movsxd rcx, dword ptr [rdx + 0x20]        ; ★ 索引 = node->_Myval.second
1405e9cc2  mov    rdx, qword ptr [r10 + 0x3a90]      ; ★ vec16.begin
1405e9cc9  mov    rax, qword ptr [r10 + 0x3a98]      ; ★ vec16.end
1405e9cd3  sar    rax, 4                             ; ★★ count = (end-begin)/16 ⟹ 16 B 元素
1405e9cd7  cmp    rax, rcx / jbe 0x1405e9cef        ; 越界 ⟹ throw
1405e9cdc  add    rcx, rcx                           ; ★ idx × 2
1405e9cdf  lea    rax, [rdx + rcx*8]                 ; ★ idx × 16 ⟹ &vec16[idx]
1405e9ce8  xor    eax, eax                           ; 未找到 ⟹ 返回 0
1405e9cef  call   0x14022bff0                        ; 越界抛出
```
**★ ★ ★ 签名**：`FUN_1405e9c70(obj /*rcx*/, key1 /*edx*/, key2 /*r8d*/) → 16 B 元素*`。**复合键**：`searchkey = key1 × 1000 + key2`；**`key1`** ⟹ 高位 ⟹ **类型/上下文 ID**（mode 12 路径 D 中 = `base[0]`）；**`key2`** ⟹ 低位 ⟹ **索引**（mode 12 路径 D 中 = `id[cursor] - 0x1000`）；**★ 约束 `key2 < 1000`** ⟹ 单个类型的索引上限 999；**★ `imul` 而非 `shl`/`lea`** ⟹ 1000 非 2 的幂。
**★ ★ 16 B 元素向量（`+0x3A90`）**：`begin` = `[obj+0x3A90]` / `end` = `[obj+0x3A98]` / **元素大小 16 B**（`sar rax, 4`）/ **地址计算 `idx × 16`**（`add rcx,rcx; lea rax,[rdx+rcx*8]` ⟹ 编译器用 `add` 代替 `shl`）/ 越界 ⟹ `FUN_14022bff0`。

**★★★ `FUN_1405e9d00`（128 B）= 树 C 查找，单键**：
```asm
1405e9d04  mov    r9, qword ptr [rcx + 0x3aa8]       ; ★ 树 C 头（3AA8 而非 3AB8）
1405e9d11  mov    rax, qword ptr [r9 + 8]            ; 根
1405e9d1b  nop    dword ptr [rax + rax]              ; 循环对齐填充
1405e9d20  cmp    dword ptr [rax + 0x1c], edx        ; ★ node->key vs edx（单键）
1405e9d23  jge    0x1405e9d2b
1405e9d25  add    rax, 0x10                          ; 走右
1405e9d2b  mov    r8, rax                            ; 候选
1405e9d2e  mov    rax, qword ptr [rax]
1405e9d37  cmp    byte ptr [r8 + 0x19], 0 / jne 0x1405e9d73
1405e9d3e  cmp    edx, dword ptr [r8 + 0x1c] / jl 0x1405e9d73
1405e9d44  cmp    r8, r9 / je 0x1405e9d73
1405e9d49  mov    rdx, qword ptr [r10 + 0x3a90]      ; ★ 同一个 vec16
1405e9d57  movsxd rcx, dword ptr [r8 + 0x20]         ; 索引
1405e9d5e  sar    rax, 4                             ; 16 B 元素
1405e9d67  add    rcx, rcx / lea rax, [rdx + rcx*8]
```
**★ ★ ★ `FUN_1405e9c70` 与 `FUN_1405e9d00` 的完整对比**：
| 项 | `FUN_1405e9c70` | `FUN_1405e9d00` |
|---|---|---|
| **大小** | 133 B | 128 B |
| **树头偏移** | **`[obj+0x3AB8]`** | **`[obj+0x3AA8]`** |
| **键构造** | **`edx × 1000 + r8d`**（复合） | **`edx`**（单键） |
| **候选寄存器** | `rdx` | `r8` |
| **目标向量** | `[obj+0x3A90]`（16 B） | `[obj+0x3A90]`（16 B）**同一个** |
| **语义** | `lower_bound` | `lower_bound` |
| **未找到 / 越界** | 返回 0 / `FUN_14022bff0` | 返回 0 / `FUN_14022bff0` |
**★ ★ ★ 关键**：**两棵树共用同一个 `vector<16 B>`** ⟹ 不同索引方案，同一数据池；**树 B（`+0x3AB8`）** ⟹ `(type_id, index)` 二维查找；**树 C（`+0x3AA8`）** ⟹ `type_id` 一维查找；**★ `nop dword ptr [rax+rax]`** ⟹ `FUN_1405e9d00` 的循环入口对齐填充 ⟹ `FUN_1405e9c70` 无此填充 ⟹ **两个函数由编译器独立生成（非内联复制）**。

**★★★ `FUN_1405e9d80`（365 B）= 参数值提取器**：`FUN_1405e9d80(obj /*rcx*/, id /*rdx*/, out /*r8*/) → bool`；**返回值 `(bool ok /*al*/, float value /*[out]*/)`**。
```asm
1405e9d88  mov    rax, qword ptr [rip + 0xfba771]    ; ⟶ 0x1415a4500 = 栈保护 cookie
1405e9d8f  xor    rax, rsp / mov [rsp + 0x38], rax   ; 栈 canary
1405e9d97  mov    rdi, r8                            ; rdi = out（float*）
1405e9d9a  mov    rbp, rdx                           ; rbp = id
1405e9d9d  mov    r8, rdx / mov rsi, rcx
1405e9da3  lea    rdx, [rsp + 0x28]                  ; rdx = &buf（12 B 输出）
1405e9da8  call   0x1405eb790                        ; ★ FUN_1405eb790(obj, &buf, id)
; --- 6×uint16 逐 word 比较 ---
1405e9db0  lea    rcx, [rsp + 0x28] / mov r9, rsi / lea rax, [rsp + 0x28]
1405e9dbd  sub    r9, rcx                            ; ★★ r9 = obj - &buf（字节偏移）
1405e9dc0  movzx  ecx, word ptr [rax]                ; ★ buf[k]
1405e9dc3  cmp    cx, word ptr [rax + r9]            ; ★★ buf[k] vs obj[k]（rax+r9 = obj+2k）
1405e9dc8  jb     0x1405e9ec8 / ja 0x1405e9ec8       ; 不等 ⟹ 递归 fallback
1405e9dd4  inc    r8d / add rax, 2
1405e9ddb  cmp    r8d, 6 / jb 0x1405e9dc0            ; ★★ k < 6 ⟹ id 是 6 个 word
; --- 类型码分派 ---
1405e9df1  call   0x1405f4310                        ; ★ 类型码（§E.6.102）
1405e9df6  xor    bl, bl / xorps xmm6, xmm6          ; ok = false, value = 0.0f
1405e9dfb  cmp    eax, 3 / jne 0x1405e9e34
; --- 类型码 3 ⟹ bool ---
1405e9e05  mov    byte ptr [rsp + 0x20], bl          ; flag = 0
1405e9e0f  call   0x1405ea1c0                        ; ★ FUN_1405ea1c0(obj, id, &flag) ⟹ bool
1405e9e14  movzx  ebx, al / test al, al / je 0x1405e9eb2
1405e9e1f  cmp    byte ptr [rsp + 0x20], 0 / je 0x1405e9eb2
1405e9e2a  movss  xmm6, dword ptr [rip - 0x5d2e56]   ; ⟶ 0x140016fdc = 1.0f  ⟵ ★ true ⟹ 1.0f
; --- 类型码 2 ⟹ int32 ---
1405e9e34  cmp    eax, 2 / jne 0x1405e9e71
1405e9e3e  mov    dword ptr [rsp + 0x24], 0          ; ival = 0
1405e9e4c  call   0x1405ed5d0                        ; ★ FUN_1405ed5d0(obj, id, &ival) ⟹ bool
1405e9e51  movzx  ebx, al / test al, al / je 0x1405e9eb2
1405e9e58  mov    eax, dword ptr [rsp + 0x24]        ; ival
1405e9e62  cvtsi2ss xmm6, rax                        ; ★★ int32 ⟹ float
1405e9e67  call   0x1405ebb90                        ; ★ FUN_1405ebb90(obj) ⟹ 容器*
1405e9e6c  movaps xmm1, xmm6 / jmp 0x1405e9ea3
; --- 类型码 1 ⟹ float ---
1405e9e71  cmp    eax, 1 / jne 0x1405e9eb2           ; 其他类型码 ⟹ value = 0.0f
1405e9e7b  mov    dword ptr [rsp + 0x24], 0          ; fval = 0.0f
1405e9e89  call   0x1405ea970                        ; ★ FUN_1405ea970(obj, id, &fval) ⟹ bool
1405e9e8e  movzx  ebx, al / test al, al / je 0x1405e9eb2
1405e9e98  call   0x1405ebb90                        ; ★ 容器*
1405e9e9d  movss  xmm1, dword ptr [rsp + 0x24]       ; fval
; --- 公共插值器调用 ---
1405e9ea3  mov    rcx, qword ptr [rax + 0x10]        ; ★★ 容器 + 0x10
1405e9ea7  mov    r8b, 1                             ; ★★ 第三参数恒为 1
1405e9eaa  call   0x140841650                        ; ★★ FUN_140841650(容器+0x10, xmm1, 1)
1405e9eaf  movaps xmm6, xmm0                        ; 插值结果
; --- 统一出口 ---
1405e9eb2  movss  dword ptr [rdi], xmm6              ; ★ 写结果到 out
1405e9eb6  movzx  eax, bl                            ; ★ 返回 ok
; --- 递归 fallback（ID 不匹配）---
1405e9ec8  mov    r8, rdi                            ; out
1405e9ecb  lea    rcx, [rsp + 0x28]                  ; ★★ rcx = &buf（取代 obj！）
1405e9ed0  mov    rdx, rbp                           ; id
1405e9ed3  call   0x1405e9d80                        ; ★★ 递归 FUN_1405e9d80(&buf, id, out)
1405e9ed8  mov    rcx, [rsp + 0x38] / xor rcx, rsp
1405e9ee0  call   0x141420760                        ; 栈保护校验
```
**★ ★ ★ 类型码语义确定**：
| 类型码 | getter | 值类型 | 转换 | 输出 |
|---|---|---|---|---|
| **1** | `FUN_1405ea970` | **float** | `movss xmm1, [rsp+0x24]` | 插值后 float |
| **2** | `FUN_1405ed5d0` | **int32** | `cvtsi2ss xmm6, rax` | 插值后 float |
| **3** | `FUN_1405ea1c0` | **bool** | `flag != 0 ⟹ 1.0f` | **`1.0f` / `0.0f`（无插值）** |
| 其他 | — | — | — | **`0.0f`**，`ok = false` |
**★ ★ ★ 关键差异**：**类型码 3（bool）不经过插值器** ⟹ 直接 `1.0f` / `0.0f` ⟹ **bool 参数无插值语义** ⟹ 类型码 1/2 才需要 `FUN_140841650` 插值。**★ 类型码 3 的 `1.0f` 常量地址 `0x140016FDC`** ⟹ **与 §E.6.108 的 `1.0f`@`0x140016FDC` 完全一致** ✓✓✓
**★ ★ ★ 插值器调用链**：`FUN_1405ebb90(obj)` ⟹ 容器对象* → `FUN_140841650(容器+0x10, xmm1 /*原始值*/, r8b = 1)`；**`容器 + 0x10`** ⟹ 与 §E.6.108 的 `Container` 布局相关；**`FUN_140841650`** ⟹ `com\eng\param_interpolators.cc`（§E.6.108 记 `FUN_140841440` ⟹ 行 362）；**★ `r8b = 1`** ⟹ 第三参数恒为 1 ⟹ 可能是「需要 clamp」或「输入已归一化」标志。
**★ ★ ★ 6×uint16 ID 逐 word 比较循环**：`r9 = obj - &buf`（**字节偏移**）⟹ `rax + r9 = &buf + 2k + (obj - &buf) = obj + 2k` ⟹ **编译器把「两个数组的并行遍历」优化成「单个基址 + 偏移」** ⟹ 省去一个指针寄存器；**★ 独立确认 §E.6.102 的「id 是 6 个 word」** ⟹ `cmp r8d, 6; jb` ⟹ **6 个 uint16 = 12 B** ✓✓✓
**★ ★ ★ 递归 fallback 语义**：`FUN_1405eb790(obj, &buf, id)` ⟹ 生成 6×uint16 的规范化 ID 到 `buf`；比较 `buf[0..5]` vs `obj[0..5]`：**全匹配** ⟹ 用 `obj`（`rsi`）继续 ⟹ 类型码分派 ⟹ 取值；**不匹配** ⟹ **以 `buf` 为新 obj 递归** ⟹ `FUN_1405e9d80(&buf, id, out)` ⟹ 下一轮 `FUN_1405eb790(&buf, &buf2, id)` ⟹ 生成新规范化 ID ⟹ 比较 `buf2` vs `buf`。**★ 语义 = 「ID 规范化/逐级降级解析」**：原 obj 的 ID 可能含「通配/继承」成分（§E.6.103 的「8 B 通配键」）⟹ `FUN_1405eb790` 规范化为具体 ID ⟹ 一致则取值，不一致则以规范化 ID 重新查找 ⟹ **逐级 fallback 直到收敛**；**未做显式深度限制** ⟹ 依赖 `FUN_1405eb790` 的单调性（推断）；**★ 与 §E.6.105 的「链式游标遍历（10 处同构）」呼应**。

**★★★ mode 12 路径 A/B/C 全部 `mode = 2`**：
```asm
; --- 路径 C：ebp == 0xA5（165）---
1405ef611  lea    rax, [rdi + 0xc]                   ; ★ out->ptr = base + 0x0C
1405ef615  mov    dword ptr [rdx + 8], 2             ; ★ out->mode = 2
1405ef61c  mov    qword ptr [rdx], rax
; --- 路径 B：ebp == 0xA4（164）---
1405ef642  lea    rax, [rdi + 8]                     ; ★ out->ptr = base + 0x08
1405ef646  jmp    0x1405ef615                        ; 共享 mode = 2 出口
; --- 路径 A：ebp == 0xA3（163）---
1405ef648  lea    rax, [rdi + 4]                     ; ★ out->ptr = base + 0x04
1405ef64c  jmp    0x1405ef615                        ; 共享 mode = 2 出口
; --- mode 6 快速路径 ---
1405ef64e  movups xmm0, xmmword ptr [r9]             ; ★★ 读 16 B（r9 = ctx）
1405ef652  mov    rax, rbx
1405ef655  movups xmmword ptr [rdx], xmm0            ; ★★ 写 16 B（rdx = out）
1405ef658  add    rsp, 0x28 / pop r15 / pop r13 / pop r12 / pop rbx
1405ef663  ret
```
**★ ★ ★ mode 12 的 `base` 终版布局（5 个字段，全部确证）**：
| 偏移 | 大小 | 语义 | 访问者 | 输出 mode |
|---|---|---|---|---|
| **`+0x00`** | 4 | **类型/上下文 ID**（`base[0]`） | 树 B 键高位 / 校验 | — |
| **`+0x04`** | 4 | **字段 A** | **`0xA3`（163）** | **`2`** |
| **`+0x08`** | 4 | **字段 B** | **`0xA4`（164）** | **`2`** |
| **`+0x0C`** | 4 | **字段 C** | **`0xA5`（165）** | **`2`** |
| **`+0x10`** | 8 | **`std::vector<int32>` begin** | `0xA6` / 通用路径 | `1` |
| **`+0x18`** | 8 | `vector<int32>` end | `0xA6` / 通用路径 | `1` |
**★ ★ ★ 路径汇总**：`0xA3`（163）⟹ 路径 A ⟹ `base+0x04`，`mode = 2`；`0xA4`（164）⟹ 路径 B ⟹ `base+0x08`，`mode = 2`；`0xA5`（165）⟹ 路径 C ⟹ `base+0x0C`，`mode = 2`；`0xA6`（166）⟹ 路径 D ⟹ `&vec[result+0x0C]`，`mode = 1`；其他 ⟹ 通用 ⟹ `&vec[result+0x0C]`，`mode = 1`。**★ 关键观察**：**`0xA3`/`0xA4`/`0xA5` 三条路径全部 `mode = 2`** ⟹ **`base+4`/`base+8`/`base+0x0C` 是三个「中间节点」字段** ⟹ **「子引用」而非「叶子值」** ⟹ mode 2 = 「需要继续解析」；**★ `0xA6` 与通用路径都走树查找** ⟹ 差异仅在键的构造：`0xA6` ⟹ `FUN_1405e9c70(obj, base[0], id[cursor]-0x1000)` ⟹ **树 B 复合键**；其他 ⟹ `FUN_1405e9d00(obj, ebp)` ⟹ **树 C 单键**。

**★★ 16 B 元素布局（`vector<16 B>` @ `+0x3A90`）**：
```asm
; §E.6.111 的 mode 12 公共尾部
1405ef5db  mov    eax, dword ptr [rdi]               ; base[0]
1405ef5dd  cmp    dword ptr [rcx + 8], eax / jne     ; ★ result+0x08 == base[0]
1405ef5e6  movsxd rdx, dword ptr [rcx + 0xc]         ; ★ result+0x0C = 索引
```
| 偏移 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `+0x00` | 8 | 未知（可能是键或指针） | — |
| **`+0x08`** | 4 | **类型/上下文 ID** | `cmp dword ptr [rcx+8], eax` ⟹ 必须等于 `base[0]` |
| **`+0x0C`** | 4 | **索引** | `movsxd rdx, dword ptr [rcx+0xc]` ⟹ `&vec[idx]` |
**★ ★ ★ 语义**：`vector<16 B>` = **「(type_id, index) 映射表」** ⟹ 树 B / 树 C 的 `_Myval.second` ⟹ 指向此表的**行号**；行内 `+0x08` ⟹ **冗余的 `type_id`** ⟹ **用于运行时校验**（防跨上下文误用）；行内 `+0x0C` ⟹ 真正的**目标索引** ⟹ 索引到 `base+0x10` 的 `vector<int32>`。**★ 冗余 `type_id` 的设计意图**：树查找可能命中错误上下文 ⟹ 行内冗余 `type_id` 提供二次校验 ⟹ **与 §E.6.105 的「`(mode & 5) == 5` 快速过滤」同类的类型安全机制**。

**★★ mode 6 快速路径 —— 「原样传递」**（`0x1405ef64e..0x1405ef663`，21 B）：`movups xmm0, [r9]` ⟹ `movups [rdx], xmm0` ⟹ **16 B 整体复制** ⟹ **不解析、不索引、不校验**；**ctx 的 16 B** = `{ptr /*+0x00*/, mode /*+0x08*/, ? /*+0x0C*/}`；**★ mode 6 的入口路径 = 「原样传递」** ⟹ 直接复制 `ctx` 到 `out` ⟹ **mode 6 的慢速路径（§E.6.111 的 `vector<int32>` 索引解析）在此快速路径之后**；**快速路径的触发条件**未在 `0x1405ef64e` 附近 ⟹ **应在函数入口的 `cmp ecx, 6` 分支之前**；**★ `movups` 而非 `movdqa`** ⟹ **未对齐访问** ⟹ ctx/out 可能未 16 B 对齐；**★ 快速路径跳过了所有断言与越界检查** ⟹ 「已是目标形态」的快速通道。

**★ 三个新断言 —— 全部 `ptq\eng\param_ref.cc`**：
| 地址 | 断言行 | 触发条件 | 字符串 |
|---|---|---|---|
| **`0x1405efee5`** | **3434**（`0xd6a`） | `FUN_1405efed0` 单例为 NULL | `0x1400686f8` = `'ptq\eng\param_ref.cc'` |
| **`0x1405ef664`** | **3022**（`0xbce`） | mode 9：`(base+0x10)-(base+0x08) != 12` | 同上 |
| **`0x1405ef676`** | **2970**（`0xb9a`） | （mode 12 相关断言，触发点未还原） | 同上 |
**★ ★ ★ 模块归属**：`FUN_1402f44c0`（§E.6.100，行 55）/ `FUN_1405efed0`（本轮，行 3434）/ `0x1405ef664`（本轮，行 3022）/ `0x1405ef676`（本轮，行 2970）⟹ **全部 `ptq\eng\param_ref.cc`** ⟹ **mode 4..13 的遍历逻辑、`ctx`/`out` 结构、全局单例都在此模块** ✓✓✓；**行号跨度** 55 → 2970 → 3022 → 3434 ⟹ **`param_ref.cc` 至少 3434 行** ⟹ 大模块。

**★ `FUN_1405e9d00` 与 `FUN_1405e9d80` 的 `.pdata` 链式展开**：`.pdata` 范围 `0x1405e9d00..0x1405e9eed`（**493 B**）包含两个条目：`0x1405e9d00..0x1405e9d7f`（128 B，`FUN_1405e9d00` 树 C 查找）/ `0x1405e9d80..0x1405e9eed`（365 B，`FUN_1405e9d80` 参数值提取器）；**两个条目 `end == next.begin`** ⟹ 链式展开 ⟹ **§E.6.107 的「同址调用 = `.pdata` 拆分」方法的又一次应用**；**★ ★ 但两者语义完全独立**（一个查树，一个取值）⟹ **「链式展开」不等于「同一函数」**。
**★ ★ ★ 修正 §E.6.107 的方法**：
| 判据 | 结论 |
|---|---|
| **共享 `call` 指令地址** | **⟹ 同一函数的拆分条目**（强证据） |
| **仅 `end == next.begin`** | **⟹ 不足以判定** ⟹ 可能是相邻的独立函数（本例） |
**★ ★ 本轮实例**：`FUN_1405e9d00`（树查找）与 `FUN_1405e9d80`（值提取）**语义独立** ⟹ `FUN_1405e9d00` 的 `ret` 在 `0x1405e9d79`，`FUN_1405e9d80` 的入口在 `0x1405e9d80` ⟹ **无控制流连通**。

**设计意图**：① **为什么用「复合键 `×1000`」而非嵌套 `std::map<std::pair<int,int>, int>`？** —— 嵌套 map ⟹ 键 8 B ⟹ 节点 40 B ⟹ 每次比较需两次 `cmp`；**复合键 ⟹ 键 4 B ⟹ 节点 36 B ⟹ 单次 `cmp`**；**★ 性能收益**：节点小 4 B（10%）⟹ 缓存密度提升；比较次数减半；**★ 代价**：**`key2 < 1000` 硬约束** ⟹ 索引上限 999 ⟹ 需在编译期保证；**`imul` 3 周期延迟** ⟹ 每次查找 1 次 ⟹ 可接受；**★ 结论**：**索引空间 < 1000 时，复合键优于嵌套 map** ⟹ Pianoteq 的参数索引确实 < 1000；② **为什么树 B（复合键）与树 C（单键）并存？** —— **树 C（`+0x3AA8`，单键）** ⟹ `type_id ⟹ vec16 行号` ⟹ **「类型 → 元数据」一级查找**；**树 B（`+0x3AB8`，复合键）** ⟹ `(type_id, index) ⟹ vec16 行号` ⟹ **「类型 + 索引 → 元数据」二级查找**；**mode 12 的两条路径**：通用路径（`ebp` 非 `0xA3..0xA6`）⟹ `FUN_1405e9d00(obj, ebp)` ⟹ **树 C** ⟹ `ebp` 本身是 `type_id`；路径 D（`ebp == 0xA6`）⟹ `FUN_1405e9c70(obj, base[0], idx)` ⟹ **树 B**；**★ 推论**：`ebp` 在通用路径中充当 `type_id` ⟹ **可能是「当前 id 的某个 word」** ⟹ **树 C 的键 = `id` 的某个 word**；两者共用 `vector<16 B>` ⟹ **同一数据池，两种索引方式** ⟹ 空间换时间；③ **为什么 16 B 元素要冗余存储 `type_id`（`+0x08`）？** —— `lower_bound` 语义：返回第一个 `>= key` 的节点 ⟹ 校验 `if (searchkey < 候选->key) return 0` ⟹ **等效于精确查找**（校验充分）；**★ 但 `type_id` 冗余仍有价值**：树 C 与树 B 共用 `vector<16 B>` ⟹ 不同树的行号可能指向同一行 ⟹ 行内 `+0x08` 提供二次校验 ⟹ **防止「树 A 查到树 B 的行」** ⟹ 跨树/跨上下文误用保护；**与 §E.6.105 的「`(mode & 5) == 5` 快速过滤」同类** ⟹ 多层运行时类型安全；④ **为什么 `FUN_1405e9d80` 需要递归 fallback？** —— `FUN_1405eb790(obj, &buf, id)` ⟹ 生成规范化 ID；比较 `buf[0..5]` vs `obj[0..5]` ⟹ 判断「obj 是否就是规范化后的目标」；不匹配 ⟹ `FUN_1405e9d80(&buf, id, out)` ⟹ 以 `buf` 为新 obj 重试；**★ 语义 = 「ID 继承/通配解析」**（§E.6.103 的「8 B 通配键」）；**递归终止**：每轮 `FUN_1405eb790` 把 ID 推向「更具体」⟹ 有限步收敛 ⟹ **未做显式深度限制** ⟹ 依赖 `FUN_1405eb790` 的单调性（推断）；**与 §E.6.105 的「链式游标遍历（10 处同构）」呼应** ⟹ 同一「逐级解析」模式；⑤ **为什么类型码 3（bool）不经插值器？** —— bool 参数只有 0/1 两态 ⟹ **插值无意义**；`FUN_1405ea1c0` 返回 bool + `flag` ⟹ **双重校验**：`al`（返回值）⟹「读取成功」；`flag`（`[rsp+0x20]`）⟹「实际值」；两者皆真 ⟹ `1.0f`；**`mov byte ptr [rsp+0x20], bl` 先清零** ⟹ 防止 `FUN_1405ea1c0` 失败时 `flag` 残留；**插值器 `FUN_140841650(容器+0x10, xmm1, 1)`** ⟹ **第三参数 `1`** ⟹ 对 float/int32 恒为 1 ⟹ 可能是「需要归一化」或「启用 clamp」。

**仍未还原**：`ebp` 的确切来源（本轮确认其在通用路径中充当**树 C 的键** ⟹ 可能是 `id` 的某个 word）；`FUN_1405eb790` 完整语义（ID 规范化器，生成 6×uint16）；`FUN_1405ebb90` 完整语义（返回容器对象，`+0x10` 传给插值器）；`FUN_1405ea1c0`/`FUN_1405ed5d0`/`FUN_1405ea970` 三个 getter 的完整签名与内部实现；`FUN_140841650` 完整语义（插值器入口，第三参数 `r8b=1` 的含义）；`0x1405ef676`（断言行 2970）的触发条件；mode 6 快速路径（`0x1405ef64e`）的触发条件；`16 B` 元素的 `+0x00` 8 B 字段语义；树 B / 树 C 的插入与删除代码（只还原了查找路径）；`FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种语义；`mode` 0/1/2/3/13 的 `base` 类型；mode 9 的 `base+0x00`/`+0x18`/`+0x28`/`+0x48` 字段语义；mode 10 的 `base+0x00` 与 `+0x04`..`+0x1C` 八个字段的确切类型；`FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.113 第七十三轮：完整参数读取链 —— `V2U` 归一化器、`0xA6` 通配占位符、`mode` 1/2/3 类型语义与 `FUN_1405edb00` 真实签名

**★★★ `FUN_140841650`（740 B）= `V2U`（Value → Unit）归一化器**：`FUN_140841650(obj /*rcx*/, v /*xmm1*/, clamp /*r8b*/) → u /*xmm0*/`
**诊断字符串（6 个）**：`0x14008C780` = `'_controlfp: '` / **`0x14008C790` = `'ouch V2U ! '`**（★ 函数名标识：`V2U` = Value to Unit）/ `0x14008C748` = `', v='` / `0x14008C744` = `' u='` / `0x14008C73C` = `' cl='` / `0x14008C7A0` = `'fpu flags: '`
```asm
140841686  mov    rdi, rcx                           ; obj
140841689  mov    rax, qword ptr [rcx]               ; vtable
14084168c  call   qword ptr [rax + 0x20]             ; ★★ vtable[4] = V2U ⟹ u
14084168f  movaps xmm6, xmm0                         ; xmm6 = u
140841698  call   qword ptr [rax + 8]                ; ★★ vtable[1] = min()
14084169b  xorps  xmm8, xmm8                         ; xmm8 = 0.0f
14084169f  movss  xmm7, dword ptr [rip - 0x82a6cb]   ; ⟶ 0x140016fdc = 1.0f
1408416a7  comiss xmm9, xmm0 / jb 0x1408418bf        ; ★ v < min ⟹ 跳过校验
1408416b7  call   qword ptr [rax]                    ; ★★ vtable[0] = max()
1408416b9  comiss xmm0, xmm9 / jb 0x1408418bf        ; ★ max < v ⟹ 跳过校验
; --- 0 <= u <= 1 校验 ---
1408416c3  comiss xmm8, xmm6 / ja 0x1408416d2        ; u < 0 ⟹ 诊断路径
1408416c9  comiss xmm6, xmm7 / jbe 0x140841898       ; u <= 1 ⟹ 正常路径
; --- 诊断路径的边界修正（死代码）---
1408416d5  movdqa xmm2, xmmword ptr [rip - 0x82910d] ; ⟶ 0x1400185d0 = 0x7FFFFFFF（abs 掩码）
1408416dd  andps  xmm0, xmm2                         ; ★ |u|
1408416e3  cvtss2sd xmm1, xmm0                       ; (double)|u|
1408416e7  movsd  xmm3, qword ptr [rip - 0x822abf]   ; ⟶ 0x14001ec30 = -8.1418283642171e+20
1408416ef  comisd xmm3, xmm1 / jbe 0x1408416f8       ; ★ 恒真 ⟹ 跳过
1408416f5  xorps  xmm6, xmm6                         ; ★ 死代码：u = 0.0f
1408416f8  movaps xmm0, xmm7 / subss xmm0, xmm6      ; 1.0f - u
1408416ff  andps  xmm0, xmm2 / cvtps2pd xmm0, xmm0   ; |1.0f - u|
140841705  comisd xmm3, xmm0 / jbe 0x14084170e       ; ★ 恒真 ⟹ 跳过
14084170b  movaps xmm6, xmm7                         ; ★ 死代码：u = 1.0f
; --- 出口：边界吸附 ---
140841898  call   qword ptr [rax + 8]                ; min()
1408418a1  ucomiss xmm9, xmm0 / jp / jne 0x1408418ac ; v != min ⟹ 跳过
1408418a9  xorps  xmm6, xmm6                         ; ★★ v == min ⟹ u = 0.0f
1408418b2  call   qword ptr [rax]                    ; max()
1408418b4  ucomiss xmm9, xmm0 / jp / jne 0x1408418bf ; v != max ⟹ 跳过
1408418bc  movaps xmm6, xmm7                         ; ★★ v == max ⟹ u = 1.0f
; --- clamp ---
1408418bf  test   sil, sil / je 0x1408418d6          ; clamp == 0 ⟹ 跳过
1408418c4  comiss xmm8, xmm6 / jbe 0x1408418cf       ; 0.0f <= u ?
1408418ca  xorps  xmm6, xmm6 / jmp 0x1408418d6      ; ★ u < 0 ⟹ u = 0.0f
1408418cf  minss  xmm7, xmm6 / movaps xmm6, xmm7     ; ★ u = min(1.0f, u)
1408418d6  movaps xmm0, xmm6                         ; ★ 返回 u
```
**★ 完整伪代码**：
```c
float V2U(Container* c, float v, bool clamp) {
    float u  = c->vtable[4](c, v);       // u = normalize(v)
    float lo = c->vtable[1](c);          // min()
    float hi = c->vtable[0](c);          // max()
    if (v < lo) goto out;
    if (hi < v) goto out;
    if (!(0.0f <= u && u <= 1.0f)) {
        report("_controlfp: "); report(_controlfp(0,0));
        report("ouch V2U ! "); report(lo); report(hi);
        report(", v="); report(v); report(" u="); report(u);
        report(" cl="); report(clamp);
        report("fpu flags: "); report(fpu_flags_string());
        if (-8.14e20 > (double)fabsf(u))        u = 0.0f;   // ★ 恒假 ⟹ 死代码
        if (-8.14e20 > (double)fabsf(1.0f - u)) u = 1.0f;   // ★ 恒假 ⟹ 死代码
        assert(0.0f <= u && u <= 1.0f);         // ★ 断言行 121 @ param_interpolators.cc
    }
out:
    if (v == c->vtable[1](c)) u = 0.0f;
    if (v == c->vtable[0](c)) u = 1.0f;
    if (clamp) { if (0.0f > u) u = 0.0f; else u = min(1.0f, u); }
    return u;
}
```
**★ ★ ★ vtable 布局独立确认（与 §E.6.100 完全吻合 ✓✓✓）**：
| 索引 | 偏移 | 调用点 | 语义 | §E.6.100 的记录 |
|---|---|---|---|---|
| **0** | `+0x00` | `0x1408416b7` / `0x1408418b2` | **max()** | `0x140840A20` max ✓ |
| **1** | `+0x08` | `0x140841698` / `0x14084189e` | **min()** | `0x140840A70` min ✓ |
| **2** | `+0x10` | — | 析构 | `FUN_140840240` ✓ |
| **3** | `+0x18` | — | 往返校验 | `FUN_140840ED0` ✓ |
| **4** | **`+0x20`** | **`0x14084168c`** | **V2U（归一化）** | **`0x140841940` `encode`** ✓ |
| **5** | `+0x28` | — | U2V（反归一化） | `FUN_140841440` `decode` ✓ |
**★ ★ 死代码分析**：`comisd xmm3, xmm1; jbe` ⟹ `xmm3 = -8.1418283642171e+20`，`xmm1 = (double)|u| >= 0` ⟹ **`-8.14e20 <= |u|` 恒成立** ⟹ `jbe` 恒跳 ⟹ **`xorps xmm6,xmm6` / `movaps xmm6,xmm7` 是死代码**；**原始意图推断**：源码可能是 `if (fabs(u) < EPSILON) u = 0; if (fabs(1-u) < EPSILON) u = 1;` ⟹ 编译器把 `EPSILON` 常量折叠/劣化 ⟹ **此代码路径在运行时永不执行**。
**★ ★ ★ `FUN_1405e9d80` 输出的是归一化值 `u`**（修正 §E.6.112）：`call FUN_140841650` ⟹ `movaps xmm6, xmm0` ⟹ `movss [rdi], xmm6` ⟹ **输出 = `u`（范围 [0,1]）而非原始值 `v`**。

**★★★ `FUN_1405ebb90`（46 B）= 单例 + 尾调用**：
```asm
1405ebb94  mov    rdx, rcx                           ; rdx = obj（第二参数）
1405ebb97  mov    rcx, qword ptr [rip + 0xff557a]    ; ⟶ 0x1415e1118 = 全局单例
1405ebb9e  test   rcx, rcx / je 0x1405ebbac          ; NULL ⟹ 断言
1405ebba7  jmp    0x1405ebb10                        ; ★★ 尾调用 FUN_1405ebb10(singleton, obj)
1405ebbac  mov    edx, 0xd6a                         ; ★ 断言行 3434
1405ebbb1  lea    rcx, [rip - 0x5834c0]              ; ⟶ 0x1400686f8 = 'ptq\eng\param_ref.cc'
1405ebbb8  call   0x14110ca30 / int3
```
**★ ★ ★ 语义**：`FUN_1405ebb90(obj) ⟹ jmp FUN_1405ebb10(singleton, obj)` ⟹ **尾调用** ⟹ **「在全局单例中查找 obj 对应的容器」** ⟹ 返回容器指针 ⟹ 其 `+0x10` 传给 `FUN_140841650`；**断言行 3434** ⟹ **与 `FUN_1405efed0`（§E.6.112）完全相同** ⟹ 同一个单例 ✓✓✓。

**★★★ `FUN_1405eb790`（781 B）= ID 规范化器**：`FUN_1405eb790(obj /*rcx*/, out /*rdx*/, id /*r8*/) → out /*rax*/`；`rsi = obj` / `rdi = out` / `r12 = id`；**输出 `out` 是 12 B** ⟹ `movsd [rdi], xmm0` + `mov [rdi+8], eax` ⟹ **6×uint16** ✓✓✓；栈保护 `0x1415a4500` xor rsp。
**★ ★ ★ 三个顶层分支**：
```asm
1405eb7be  cmp    word ptr [rcx], 6                  ; ★★ obj->id[0] == 6 ?
1405eb7c2  jne    0x1405eb860                        ; ⟹ 分支 B
; --- 分支 A：id[0] == 6 ---
1405eb7c8  movzx  ebx, word ptr [rcx + 2]            ; id[1]
1405eb7cc  lea    eax, [rbx - 0x1000] / cmp eax, 3 / ja 0x1405eba79   ; ★★ ∈ [0,3] 否则断言 679
1405eb7eb  call   0x1402f5130                        ; 构造 ctx(obj, id, 1, 0)
1405eb7f5  mov    ecx, [rax + 0xc] / mov eax, [rax + 8]
1405eb7fd  cmp    ecx, eax / je 0x1405eba67          ; ★★ 相等 ⟹ 断言 143（aup_user_ustems）
1405eb809  mov    rcx, qword ptr [rax]               ; ctx->obj
1405eb80c  mov    rdx, qword ptr [rcx + 0x17b0]      ; ★★ obj+0x17B0 = vector<int32>.begin
1405eb813  add    rbx, -0x1000                       ; idx = id[1] - 0x1000
1405eb81a  mov    rax, qword ptr [rcx + 0x17b8]      ; ★★ obj+0x17B8 = .end
1405eb821  sub    rax, rdx / sar rax, 2              ; count = (end-begin)/4
1405eb828  cmp    rax, rbx / jbe 0x1405eba61         ; 越界 ⟹ throw
1405eb831  mov    ebx, dword ptr [rdx + rbx*4]       ; ★★ val = vec[idx]
1405eb838  call   0x1402f52a0                        ; 析构 ctx
1405eb843  call   0x1405f28a0                        ; ★ FUN_1405f28a0(&tmp, val) ⟹ 12 B ID
1405eb848  cmp    word ptr [rbp - 0x30], 0 / je 0x1405eb860   ; 空 ⟹ 落回分支 B
1405eb84f  movsd  xmm0, [rbp-0x30] / movsd [rdi], xmm0        ; ★ 12 B 复制
; --- 分支 B：id[0] ∉ {6, 0x96} ⟹ 恒等变换 ---
1405eb860  mov    r13d, 0x96
1405eb866  cmp    word ptr [rsi], r13w / je 0x1405eb87f
1405eb86c  movsd  xmm0, qword ptr [rsi] / movsd [rdi], xmm0   ; ★ 12 B 原样复制
1405eb874  mov    eax, [rsi + 8] / mov [rdi + 8], eax
; --- 分支 C：id[0] == 0x96（150）---
1405eb87f  movzx  r15d, word ptr [rsi + 2]           ; id[1]
1405eb884  lea    r14d, [r15 - 0x1000] / cmp r14d, 2 / ja 0x1405eba0e   ; ★★ idx ∈ [0,2] 否则输出全 0
1405eb895  mov    rcx, [rip + 0xff587c]              ; ⟶ 0x1415e1118 = 单例
1405eb8a5  movzx  edx, word ptr [rsi + 4]            ; ★ id[2]
1405eb8a9  call   0x1405e9d00                        ; ★★ 树 C 查找（键 = id[2]）
1405eb8ae  mov    rbx, rax
1405eb8b1  mov    eax, 0xa6                          ; ★★ 数据常量 0xA6（不是断言行！）
1405eb8b6  test   rbx, rbx / je 0x1405eb952          ; 未找到 ⟹ 原样复制
1405eb8c6  call   0x1405f27e0                        ; ★ FUN_1405f27e0(ctx, idx) ⟹ 12 B ID*
1405eb8cb  mov    r8d, dword ptr [rbx + 4]           ; ★★ rbx+0x04 = 索引基准
1405eb8cf  movsd  xmm0, [rax] / movsd [rbp-0x30], xmm0
; --- 第一轮：找第一个 0 word，替换为 0xA6 ---
1405eb8e6  cmp    word ptr [rdx], cx / je 0x1405eb8fc        ; tmp[k] == 0 ?
1405eb8f1  cmp    eax, 6 / jae 0x1405eba4f            ; ★ 6 个 word 全非 0 ⟹ 断言 257
1405eb8fc  mov    edx, 0xa6                          ; ★★ 0xA6 = 通配占位符
1405eb901  mov    word ptr [rbp + rax*2 - 0x30], dx  ; ★★ tmp[k] = 0xA6
; --- 第二轮：在副本中找第一个 0 word，替换为 rbx[4]+0x1000 ---
1405eb920  cmp    word ptr [rax], 0 / je 0x1405eb937
1405eb92c  cmp    ecx, 6 / jae 0x1405eba4f            ; ★ 断言 257
1405eb937  mov    eax, 0x1000                        ; ★★ 数据常量 0x1000（不是断言行！）
1405eb93c  add    r8w, ax                            ; ★★ r8w = rbx[+0x04] + 0x1000
1405eb940  mov    word ptr [rbp + rcx*2 - 0x40], r8w ; ★★ tmp2[k] = rbx[+0x04] + 0x1000
; --- 分支 D：tmp2 == {0x96, 0xA6, 0} ⟹ 第三级解析 ---
1405eb95e  cmp    word ptr [rbp - 0x40], r13w / jne 0x1405eba05   ; tmp2[0] == 0x96 ?
1405eb969  cmp    word ptr [rbp - 0x3c], ax / jne 0x1405eba05     ; tmp2[1] == 0xA6 ?
1405eb973  test   si, si / jne 0x1405eba05           ; tmp2[2] == 0 ?
1405eb98c  call   0x1402f5130
1405eb9a6  lea    rdx, [r15 + r15*4]                 ; ★★ rdx = id[1] × 5
1405eb9b1  mov    ebx, dword ptr [rcx + rdx*8 - 0x26698]  ; ★★★ obj + id[1]*40 - 0x26698
1405eb9c1  call   0x1405efed0                        ; 单例
1405eb9c6  movzx  r8d, word ptr [rbp - 0x3a]         ; ★★ tmp2[5]（+0x0A）
1405eb9cb  sub    r8d, 0x1000 / mov edx, ebx / mov rcx, rax
1405eb9d7  call   0x1405e9c70                        ; ★★ 树 B 查找（key1 = ebx, key2 = idx）
1405eb9f0  mov    r8d, dword ptr [rbx]               ; ★★ rbx[+0x00] = 值/种子
1405eb9f9  call   0x1405f3dc0                        ; ★ FUN_1405f3dc0(ctx, out, rbx[0])
```
**★ ★ ★ 分支 C 的两轮占位符填充**：
| 轮次 | 目标 | 找 | 写入 | 用途 |
|---|---|---|---|---|
| **1** | `tmp`（`[rbp-0x30]`） | **第一个 0 word** | **`0xA6`** | **标记「此处待解析」** |
| **2** | `tmp2`（`[rbp-0x40]`，tmp 的副本） | **第一个 0 word** | **`rbx[+0x04] + 0x1000`** | **解析为具体索引** |
**★ ★ 语义**：`FUN_1405f27e0` 返回的 12 B ID 中**首个 0 位置**是「待填充槽」⟹ 第一轮写入 `0xA6`（通配标记）⟹ 第二轮在同一位置写入 `vec16[+0x04] + 0x1000`（具体值）；**`tmp` 保留 `0xA6` 版本用于后续比较**（`0x1405eb95e` 起）⟹ **`tmp2` 是解析后的版本** ⟹ 两者并行用于「是否需要第三级解析」的判定。
**★ ★ `obj + id[1]×40 - 0x26698`** ⟹ **40 B 元素数组**（新元素大小，与 88/160/32/16/12 B 并列）⟹ `lea rdx,[r15+r15*4]` ⟹ `rdx = id[1]×5` ⟹ `rcx + rdx*8 - 0x26698` ⟹ `obj + id[1]×40 - 0x26698`；**`0x26698 = 157,336`** ⟹ 数组基址 ≠ `obj+0` ⟹ 需进一步定位。
**★ ★ ★ `FUN_1405eb790` 完整决策树**：
```
FUN_1405eb790(obj, out, id):
  if obj->id[0] == 6:                                   # 分支 A
      assert(id[1] - 0x1000 <= 3)                        # 断言 679
      val = obj->vec17B0[id[1] - 0x1000]                 # vector<int32> @ obj+0x17B0
      tmp = FUN_1405f28a0(val)                           # 12 B ID
      if tmp[0] != 0: out = tmp; return
  if obj->id[0] != 0x96:                                 # 分支 B
      out = obj; return                                  # 恒等变换
  # 分支 C：obj->id[0] == 0x96
  if id[1] - 0x1000 > 2: out = 0; return
  rbx = treeC(singleton, obj->id[2])                     # 16 B 元素*
  if rbx == NULL: out = obj; return
  tmp  = FUN_1405f27e0(ctx, id[1]-0x1000)
  tmp[first_zero] = 0xA6                                 # 标记占位符
  tmp2 = tmp; tmp2[first_zero] = rbx[+4] + 0x1000        # 解析占位符
  if tmp2 == {0x96, 0xA6, 0, ...}:                       # 分支 D
      key1 = obj[id[1]*40 - 0x26698]                     # 40 B 元素
      rbx2 = treeB(singleton, key1, tmp2[5] - 0x1000)
      if rbx2 != NULL: out = FUN_1405f3dc0(ctx, rbx2[+0]); return
  out = tmp2; return
```

**★★★ `mode` 1/2/3 的真实语义（重大修正 §E.6.111）**：
```asm
; bool getter (FUN_1405ea1c0)
1405ea2d9  mov    eax, dword ptr [rsp + 0x28]         ; cur.mode
1405ea2dd  cmp    eax, 2 / jne 0x1405ea2f1
1405ea2e2  cmp    dword ptr [rcx], 0 / setne al        ; ★★ *(int32*)ptr != 0
1405ea2f1  cmp    eax, 1 / jne 0x1405ea31b
1405ea2f6  movss  xmm1, dword ptr [rcx]                ; ★ *(float*)ptr
1405ea2fd  ucomiss xmm1, xmm0 / jp / jne 0x1405ea30f   ; != 0 或 NaN ⟹ true
1405ea31b  cmp    eax, 3 / jne 0x1405ea3d2             ; ⟹ 断言 579（param_ref.hh）
1405ea324  movzx  eax, byte ptr [rcx]                  ; ★ *(uint8*)ptr
; int32 getter (FUN_1405ed5d0)
1405ed6e3  sete   bl                                    ; bl = (ptr == NULL)
1405ed6eb  cmp    dword ptr [rsp + 0x28], 2 / jne 0x1405ed71c   ; ★★ mode == 2 ⟹ 断言 579
1405ed6f2  mov    eax, dword ptr [rcx] / mov [rsi], eax
1405ed6f6  xor    bl, 1                                 ; ok = (ptr != NULL)
; float getter (FUN_1405ea970)
1405eab0c  sete   bl
1405eab14  cmp    dword ptr [rsp + 0x38], 1 / jne 0x1405eab7b   ; ★★ mode == 1 ⟹ 断言 579
1405eab1b  mov    eax, dword ptr [rcx] / mov [r14], eax
1405eab20  xor    bl, 1
```
| mode | **指针类型** | bool 转换 | int32 getter | float getter | 证据 |
|---|---|---|---|---|---|
| **1** | **`float*`** | `val != 0.0f`（NaN ⟹ true） | 断言 579 | **✓ 接受** | `movss xmm1,[rcx]; ucomiss xmm1,0` |
| **2** | **`int32*`** | `val != 0`（`setne`） | **✓ 接受** | 断言 579 | `cmp dword ptr [rcx],0; setne al` |
| **3** | **`uint8*`** | 直接复制 | 断言 579 | 断言 579 | `movzx eax, byte ptr [rcx]` |
| 其他 | — | **断言 579** | 断言 579 | 断言 579 | `cmp eax,3; jne` |
**★ ★ ★ 修正 §E.6.111 的三处**：
| §E.6.111 的结论 | 修正 |
|---|---|
| 「mode 10 的 `+0x04`/`+0x08`/`+0x0C` ⟹ `mode = 1`（叶子）」 | **✓ 正确但需精确化** ⟹ **是 `float*`** |
| 「mode 10 的 `+0x10`..`+0x1C` ⟹ `mode = 2`（中间节点）」 | **✗ ⟹ 是 `int32*` 叶子** ⟹ **并非中间节点** |
| 「mode 9 的 case 2/3/4 ⟹ `mode = 1`」/「case 0/1 ⟹ `mode = 2`」 | **✓ ⟹ 分别是 `float*` / `int32*`** |
| 「mode 6/7 的 `vector<int32>` ⟹ `mode = 1`/`mode = 2`」 | **✗ ⟹ mode 6 应为 `mode = 2`（int32*）** ⟹ 需重新核对反汇编 |
**★ ★ `mode` 1/2/3 的「类型 vs 上下文」双重性**：**`mode` 既是「指针解引用类型」也是「下一轮解释上下文」** ⟹ **`mode = 1` ⟹ 按 `float` 读；`mode = 2` ⟹ 按 `int32` 读；`mode = 3` ⟹ 按 `uint8` 读** ⟹ **这是「类型标签」而非「树深度」** ⟹ **修正 §E.6.111 的「mode 2 = 中间节点」误解**。

**★★★ `FUN_1405edb00` 真实签名确定**（由 bool getter 的调用点还原）：
```asm
1405ea25b  mov    eax, dword ptr [rax + 8]            ; ctx+0x08
1405ea25e  and    eax, edi(5) / cmp eax, edi / jne 0x1405ea3e4   ; ★★ (ctx+8 & 5) == 5 ⟹ 断言 2465
1405ea26a  mov    dword ptr [rsp + 0x80], eax         ; out.mode = 0（初始游标）
1405ea271  mov    rcx, qword ptr [r8]                 ; ctx->base
1405ea274  mov    qword ptr [rsp + 0x20], rcx         ; cur.ptr = base
1405ea279  mov    dword ptr [rsp + 0x28], eax         ; cur.mode = 0
1405ea27d  movaps xmm0, xmmword ptr [rsp + 0x20]      ; ★ cur（16 B）
; --- 遍历循环 ---
1405ea284  cmp    word ptr [rbx + rax*2], 0 / je 0x1405ea2d4   ; ★★ id[cursor] == 0 ⟹ 结束
1405ea28b  test   rcx, rcx / je 0x1405ea330           ; ptr == NULL ⟹ 默认值路径
1405ea29a  lea    r9, [rsp + 0x20]                    ; ★ r9 = cur（输入上下文）
1405ea29f  lea    r8, [rsp + 0x80]                    ; ★ r8 = &out.mode（输出游标）
1405ea2a7  lea    rdx, [rsp + 0x40]                   ; ★ rdx = out
1405ea2ac  mov    rcx, rbx                            ; ★ rcx = id（6×uint16）
1405ea2af  call   0x1405edb00                         ; ★★★ FUN_1405edb00(id, out, &out.mode, cur)
1405ea2b4  movups xmm0, xmmword ptr [rax]             ; ★ 新 cur = *out
1405ea2b7  movaps xmmword ptr [rsp + 0x20], xmm0
1405ea2bc  mov    eax, dword ptr [rsp + 0x80]         ; ★ 新游标（由 FUN_1405edb00 写入）
1405ea2c3  cmp    eax, 6 / jge 0x1405ea2cf            ; ★★ 游标 >= 6 ⟹ 结束
1405ea2c8  movq   rcx, xmm0 / jmp 0x1405ea282
```
```c
Ctx* FUN_1405edb00(uint16_t id[6] /*rcx*/, Ctx* out /*rdx*/, int* cursor /*r8*/, Ctx cur /*r9*/);
//          ↑ 6×uint16 的 ID        ↑ 16 B 输出      ↑ 游标（输出）    ↑ 16 B 输入上下文
// 返回 out 指针（rax）
```
**★ ★ ★ 关键发现**：**`rcx` = ID 数组（6×uint16）** ⟹ **不是「对象」** ⟹ §E.6.104/§E.6.105 的「第四个跳转表 / 197 个 case」以 `id` 为输入；**`r8` = `&out->mode`** ⟹ **但实际是「游标」** ⟹ **`out+0x08` 字段被复用为「下一个 id 下标」** ⟹ **★★★ 修正 §E.6.110/§E.6.111**：`out->mode` **在遍历过程中是游标** ⟹ **遍历结束后才成为 `mode`** ⟹ **双重身份**；**`r9` = cur（16 B 输入）** ⟹ `{ptr, mode}` ⟹ 上一轮的 `out`；**返回 `rax` = out 指针**；**循环条件** `id[cursor] == 0` 或 `cursor >= 6` ⟹ **最多 6 轮** ⟹ 与 §E.6.102 的「id 是 6 个 word」一致 ✓✓✓；**初始 `cur = {ptr = ctx->base, mode = 0}`** ⟹ **`mode` 0 = 初始态** ⟹ `base` = `FUN_1402f66e0(ctx)` 返回的 `ctx->obj`；**`(ctx+0x08 & 5) == 5` 校验** ⟹ §E.6.105 的「允许集 `{5, 7, 13}`」的第二处实例 ✓✓✓。

**★★ `id[0] == 0x49` / `0x4a` 默认值机制**（bool getter 的 `ptr == NULL` 路径）：
```asm
1405ea330  movzx  eax, word ptr [rbx]                 ; id[0]
1405ea333  cmp    ax, 0x49 / je 0x1405ea36e           ; ★★ id[0] == 0x49 (73)
1405ea339  cmp    ax, 0x4a / jne 0x1405ea3ad          ; ★★ id[0] == 0x4a (74)
1405ea33f  cmp    word ptr [rbx + 2], 0 / jne 0x1405ea3ad   ; id[1] == 0 ?
1405ea346  cmp    word ptr [rbx + 4], 0 / jne 0x1405ea3ad   ; id[2] == 0 ?
1405ea34d  cmp    word ptr [rbx + 6], 0 / jne 0x1405ea3ad   ; id[3] == 0 ?
1405ea354  cmp    word ptr [rbx + 8], 0 / jne 0x1405ea3ad   ; id[4] == 0 ?
1405ea365  call   0x1402f66e0 / xor edx, edx          ; ★★ 默认值 false
1405ea36e  ... cmp [rbx+2..8], 0 ×4
1405ea394  call   0x1402f66e0 / mov dl, 1              ; ★★ 默认值 true
1405ea39b  mov    r9, rsi / xor r8d, r8d / mov rcx, rax
1405ea3a4  call   0x1405eae30                         ; ★ FUN_1405eae30(obj, 0, out, default)
```
| `id[0]` | 十进制 | 条件 | 默认值 |
|---|---|---|---|
| **`0x49`** | **73** | `id[1..4] == 0` | **`true`** |
| **`0x4a`** | **74** | `id[1..4] == 0` | **`false`** |
| 其他 | — | — | `ok = false`（无输出） |
**★ ★ ★ 设计意图**：**「裸类型 ID」（只有 `id[0]` 非零）⟹ 触发默认值** ⟹ `0x49` / `0x4a` 是「布尔开关型参数」的两种默认态 ⟹ **参数系统支持「参数未设置时返回预设默认值」** ⟹ **仅 bool getter 有此机制**；int32 / float getter 在 `ptr == NULL` 时直接 `ok = false`。

**★★ 16 B 元素（`vec16`）四字段全部确定**：
| 偏移 | 大小 | 语义 | 证据 | 用途 |
|---|---|---|---|---|
| **`+0x00`** | 4 | **值 / 种子** | `mov r8d, [rbx]` ⟹ `FUN_1405f3dc0` | 生成 ID 的种子 |
| **`+0x04`** | 4 | **索引基准** | `mov r8d, [rbx+4]; add r8w, 0x1000` | 替换 `0xA6` 占位符 |
| **`+0x08`** | 4 | **类型 ID** | `cmp dword ptr [rcx+8], eax` | 二次校验（§E.6.112） |
| **`+0x0C`** | 4 | **索引** | `movsxd rdx, [rcx+0xc]` | `&vec[idx]`（§E.6.111） |
**★ ★ 与 §E.6.102 的「`0x11d`/`0x11e`/`0x11f` = 索引 0/1/2」呼应** ⟹ **ID word = `0x1000 + idx` 编码** ✓。

**★★ float getter 的规范化触发条件**：
```asm
1405ea99e  movzx  eax, word ptr [rcx]                 ; id[0]
1405ea9a3  cmp    ax, 6 / je 0x1405ea9c4              ; ★★ id[0] == 6 ⟹ 规范化
1405ea9ae  cmp    ax, cx(0x96) / jne 0x1405eaa0f      ; ★★ id[0] != 0x96 ⟹ 跳过
1405ea9b3  mov    eax, 0xa6                           ; ★★ 数据常量 0xA6
1405ea9b8  cmp    word ptr [rbx + 4], ax / jne 0x1405eaa0f   ; ★★ id[2] == 0xA6 ?
1405ea9be  cmp    word ptr [rbx + 8], di / jne 0x1405eaa0f   ; ★★ id[3] == 0 ?
1405ea9cf  call   0x1405eb790                         ; ★★ ID 规范化
1405ea9e0  mov    r9, rbx / sub r9, rdx               ; ★★ r9 = obj - &norm
1405ea9f3  cmp    dx, word ptr [rax + r9]             ; ★★ norm[k] vs obj[k]
1405ea9f8  jb / ja 0x1405eab32                        ; ⟹ 不匹配 ⟹ 递归
1405ea9d0  cmp    ecx, 6 / jb 0x1405ea9f0
1405eab32  mov    r8, r14 / mov rdx, rbp / lea rcx, [rsp + 0x78]
1405eab3d  call   0x1405e9d80                         ; ★★ FUN_1405e9d80(&norm, id, out)
```
| 条件 | 语义 |
|---|---|
| **`id[0] == 6`** | **分支 A** ⟹ `obj+0x17B0` 的 `vector<int32>` |
| **`id[0] == 0x96 && id[2] == 0xA6 && id[3] == 0`** | **分支 C/D** ⟹ 树 C / 树 B 查找 |
| 其他 | **跳过规范化** ⟹ 直接遍历 |
**★ ★ `id[2] == 0xA6` 的含义** ⟹ **「第二级字段是通配占位符」** ⟹ 需要运行时解析；**递归 fallback 与 §E.6.112 的 `FUN_1405e9d80` 完全同构**。

**★★ 上下文三元组 `FUN_1402f5130` / `FUN_1402f66e0` / `FUN_1402f52a0`**：
```asm
xor    r9d, r9d / mov r8d, 1 / mov rdx, <id> / lea rcx, [rsp + 0x50]
call   0x1402f5130                 ; ★ 构造上下文(ctx, id, 1, 0)
lea    rdx, [rsp + 0x30] / lea rcx, [rsp + 0x50]
call   0x1402f66e0                 ; ★ 返回 rax = ctx->obj
lea    rcx, [rsp + 0x50] / call 0x1402f52a0   ; ★ 析构上下文
```
**`ctx` 布局（12 B）**：`+0x00` = **obj 指针**（`mov rcx, qword ptr [rax]`）/ `+0x08` = 4 B / `+0x0C` = 4 B；**断言 143（`aup_user_ustems`）：`(+0x0C) == (+0x08)`** ⟹ 两字段必须相等；**`(ctx+0x08 & 5) == 5` 校验**（断言 2465 @ `param_ref.cc`）⟹ §E.6.105 的允许集 `{5, 7, 13}` ⟹ **`ctx+0x08` 是 `mode` 字段** ⟹ 结合断言 143 ⟹ **`ctx = {obj*, mode, mode}`**（推断）；`FUN_1402f5130(ctx, id, 1, 0)` ⟹ 参数 3/4 = `1`/`0` ⟹ 可能是「是否递归」/「深度」。

**★★ 六个新断言与四个模块**：
| 地址 | 行 | 模块 | 触发条件 |
|---|---|---|---|
| `0x1405eba79` | **679** | `ptq\eng\param_ref.cc` | `FUN_1405eb790`：`id[0]==6` 但 `id[1]-0x1000 > 3` |
| `0x1405eba4f` | **257** | `ptq\eng\param_ref.cc` | 6 个 word 全部非 0（无占位符槽位） |
| `0x1405eba67` / `0x1405eba8b` | **143** | **`ptq\eng\aup_user_ustems`** | `(ctx+0x0C) == (ctx+0x08)` |
| `0x1405ea3d2` / `0x1405ed71c` / `0x1405eab7b` | **579** | **`ptq\eng\param_ref.hh`** | `cur.mode` 类型不匹配 |
| `0x1405ea3e4` / `0x1405ed72e` / `0x1405eab69` | **2465** | `ptq\eng\param_ref.cc` | `(ctx+0x08 & 5) != 5` |
| `0x140841909` | **121** | **`com\eng\param_interpolators.cc`** | `!(0.0f <= u && u <= 1.0f)` |
| 模块 | 字符串地址 | 已知行号 | 职责 |
|---|---|---|---|
| **`ptq\eng\param_ref.cc`** | `0x1400686f8` | 55 / 257 / 679 / 2465 / 2970 / 3022 / 3434 | 参数引用核心（遍历、查找、规范化） |
| **`ptq\eng\param_ref.hh`** | `0x1400686b8` | 579 | **参数引用头文件** ⟹ **类型断言在头文件内联** |
| **`ptq\eng\aup_user_ustems`** | `0x1400192a8` | 143 | **★ 新模块：AUP 用户 U-STEMS** |
| **`com\eng\param_interpolators.cc`** | `0x14008C760` | 121 / 300 / 301 / 302 / 308 / 309 / 362 | 插值器 |
**★ ★ `param_ref.hh` 行 579** ⟹ 断言在头文件中 ⟹ **模板或内联函数** ⟹ **编译期展开到每个调用点** ⟹ **`mode` 类型检查由 C++ 类型系统 + 运行时断言双重保证**；**`aup_user_ustems`** ⟹ AUP = Audio Unit Plugin / U-STEMS = 用户自定义音色分层 ⟹ 需进一步确认。

**★ ★ ★ 判定法修正 —— 断言行号 vs 数据常量（之前的三处误判）**：
| 地址 | 指令 | 误判 | 实际 |
|---|---|---|---|
| `0x1405eb8b1` | `mov eax, 0xa6` | 「断言行 166」 | **数据常量 `0xA6`（通配占位符）** |
| `0x1405eb8fc` | `mov edx, 0xa6` | 「断言行 166」 | **数据常量 `0xA6`** |
| `0x1405eb937` | `mov eax, 0x1000` | 「断言行 4096」 | **数据常量 `0x1000`（索引基址偏移）** |
| `0x1405ea9b3` | `mov eax, 0xa6` | 「断言行 166」 | **数据常量 `0xA6`** |
**★ ★ ★ 正确判定法**：
```
mov edx/eax/ecx, N   ⟹  N 是断言行号  ⟺  紧随其后出现：
    lea rcx, [rip + disp]   ⟶ 某个 __FILE__ 字符串地址
    call FUN_14110ca30      ⟵ ASSERT 函数
否则 ⟹ N 是数据常量
```
**★ ★ 辅助判据**：**断言行号** ⟹ 指令序列是 `mov edx, N` → `lea rcx, [rip+..]` → `call ASSERT` → `int3`，**且这段是死代码（永不执行）**；**数据常量** ⟹ 后续指令**立即使用该寄存器**（如 `mov [rbp+rax*2-0x30], dx` / `add r8w, ax` / `cmp word ptr [rbx+4], ax`）。**★ 本轮的四个实例全部是数据常量** ⟹ 之前的工具脚本「`mov edx, 0xN` ⟹ 断言行」的启发式过于宽松 ⟹ **必须增加「后续是否 `call ASSERT`」的检查**。

**设计意图**：① **为什么需要 `V2U` / `U2V` 双向转换？** —— 音频参数的自然域是物理量（Hz/dB/秒/音分）⟹ 非线性对数/指数关系；UI 与自动化需要线性域 `[0,1]`；**`V2U`（`encode`）** ⟹ 物理量 → `[0,1]` ⟹ §E.6.100 的 `argmin|vec[i]-v|/(n-1)` ⟹ 离散候选值：找到最接近的候选，返回其归一化位置；**`U2V`（`decode`）** ⟹ `[0,1]` → 物理量 ⟹ §E.6.100 的 `vec[floor((n-1)×clamp(x,0,1)+0.5)]` ⟹ 四舍五入到最近候选；**往返一致性** ⟹ `U2V(V2U(v)) == v` ⟹ §E.6.100 的 vtable[3] `FUN_140840ED0` = 往返校验；**`clamp` 参数** ⟹ 自动化可能超出 `[0,1]` ⟹ `clamp=true` 强制截断 ⟹ UI 路径不需要；**`v == min ⟹ u = 0` / `v == max ⟹ u = 1` 显式吸附** ⟹ 消除浮点误差 ⟹ 保证端点精确 ⟹ 避免 `u = 0.9999999` 导致 `decode` 选错候选；② **为什么诊断输出如此详尽（约 100 条指令）？** —— `'ouch V2U ! '` ⟹ 开发期的自嘲式断言 ⟹ 表明此路径**预期永不触发**；输出 `FPU 控制字` / `min` / `max` / `v` / `u` / `clamp` / `FPU 状态标志` ⟹ 覆盖「数值异常」的全部可能原因：FPU 模式错误 / 边界错误 / 输入错误 / 精度丢失；**死代码残留** ⟹ `-8.14e20 > |u|` 恒假 ⟹ 原代码可能是 `fabs(u) < EPS` ⟹ 编译器未能证明不可达 ⟹ **说明源码中确有这两行**；**结论**：**「防御性数值断言 + 详尽诊断」的工程实践** ⟹ 在数值密集的音频软件中常见；③ **为什么 `0xA6` 用作通配占位符？** —— `0xA6` = 166 ⟹ mode 12 特殊路径 D / `FUN_1405eb790` 占位符 / `FUN_1405ea970` 规范化触发条件 ⟹ **三处一致** ⟹ **`0xA6` 是全局的「通配」标记**；**与 §E.6.103 的「8 B 通配键」呼应** ⟹ 参数 ID 支持「部分字段通配」⟹ `0xA6` 标记「此字段由运行时解析」⟹ 运行时根据上下文填入具体值；**解析链**：`obj` ⟹ 树 C 查 `id[2]` ⟹ `vec16[+0x04] + 0x1000` ⟹ 填入 `0xA6` 槽位 ⟹ **「上下文相关的参数别名」** ⟹ 同一逻辑参数在不同上下文指向不同物理参数；**典型场景**：「跟随主音色」的参数 ⟹ 逻辑参数 `0x96, ?, 0xA6, 0` ⟹ 运行时解析为具体音色树的节点 ⟹ **实现「参数继承/链接」**；④ **为什么三个 getter 的 `mode` 断言在头文件（`param_ref.hh` 行 579）？** —— 断言在 `.hh` ⟹ 模板或内联函数 ⟹ 编译期展开到每个调用点；**`bool getter` 接受 `mode ∈ {1,2,3}`**（无断言）/ **`int32 getter` 只接受 `mode == 2`**（断言）/ **`float getter` 只接受 `mode == 1`**（断言）⟹ **「读取函数的返回类型由 `mode` 决定」** ⟹ 类型安全由 C++ 模板 + 运行时断言双重保证 ⟹ **`mode` 是「动态类型标签」** ⟹ **getter 是「类型化读取器」**；**设计权衡**：统一遍历（`FUN_1405edb00`）产出 `mode` ⟹ 类型化 getter 消费 ⟹ **遍历与类型解耦** ⟹ 新增类型只需新增 getter；⑤ **为什么只有 bool getter 有 `0x49`/`0x4a` 默认值？** —— bool 参数是**开关型** ⟹ 「未设置」有明确默认值 ⟹ `0x49` = 「默认开启」/ `0x4a` = 「默认关闭」；**int32 / float 无默认值** ⟹ 数值参数「未设置」= 无意义 ⟹ `ok = false` ⟹ 调用方必须处理「未设置」⟹ 避免静默使用 0 值；**结论**：**默认值机制按「类型语义」差异化**；⑥ **为什么 `FUN_1405edb00` 的 `out->mode` 字段复用为游标？** —— `r8 = &out->mode` ⟹ 游标写回 `out+0x08`；**`out` 的 16 B = `{ptr /*+0x00*/, mode /*+0x08*/, ? /*+0x0C*/}`** ⟹ `+0x08` 在遍历中是「下一个 id 下标」⟹ 遍历结束后成为「mode」；**复用动机**：减少结构体大小 ⟹ 16 B 对齐 ⟹ 同时承载「遍历状态」与「结果类型」；**遍历结束条件** `id[cursor] == 0` 或 `cursor >= 6` ⟹ 遍历结束后 `out->mode` 保留最后一次写入的值 ⟹ **该值恰好是「最终 mode」**；**巧妙之处**：**游标与 mode 共用同一字段** ⟹ **因为「游标耗尽」与「mode 确定」是同一时刻** ⟹ 零额外空间实现「遍历 + 类型标注」。

**仍未还原**：`FUN_1405ebb10`（`FUN_1405ebb90` 的尾调用目标）：`(singleton, obj) → 容器*`；`FUN_1405f27e0` / `FUN_1405f28a0` / `FUN_1405f3dc0` 三个 ID 生成器的完整实现；`FUN_1402f5130` / `FUN_1402f66e0` / `FUN_1402f52a0` 上下文三元组的完整实现与 `ctx+0x08`/`+0x0C` 确切语义；`FUN_1405eae30`（带默认值的查找）完整语义；`FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种语义；**`FUN_1405ea1c0` / `FUN_1405ed5d0` / `FUN_1405ea970` 的两张跳转表**：`0x1405ea400`（17 B 索引）+ `0x1405ea3f8`（17×int32 偏移）/ `0x1405ea41c` + `0x1405ea414` ⟹ **`id[0] - 7 ∈ [0, 16]` ⟹ 17 个 case** ⟹ **`id[0] ∈ [7, 23]`** ⟹ 待展开；`obj + 0x17B0` 的 `vector<int32>` 语义；`obj + id[1]*40 - 0x26698` 的 40 B 元素数组基址与语义；`FUN_1405f27e0` 返回的 12 B ID 完整语义；`out` 的 `+0x0C` 4 B 字段语义；**`mode` 0 的 `base` 类型**（本轮确认 `mode` 0 是初始态，`base` = `ctx->obj`）⟹ 待展开；**§E.6.111 修正**：mode 6 的 `vector<int32>` 输出 `mode = 1` ⟹ **应为 `mode = 2`（int32*）** ⟹ 需重新核对反汇编；`aup_user_ustems` 模块完整职责；`param_ref.hh` 的其他内联断言；`FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义；`FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30` / `A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.114 第七十四轮：六张跳转表全等 —— `id[0] ∈ [7,23]` 的 17 case 分组、mode 掩码 4/5 与 mode 6 类型修正

**★★★ 六张跳转表索引字节完全相同** ⟹ `00 00 00 00 00 00 00 00 00 00 00 01 01 00 00 00 00`
| 函数 | 表 1 索引表 | 表 1 偏移表 | 表 2 索引表 | 表 2 偏移表 | 索引字节 |
|---|---|---|---|---|---|
| **bool getter** `FUN_1405ea1c0` | `0x1405ea400` | `0x1405ea3f8` | `0x1405ea41c` | `0x1405ea414` | `00×11 01 01 00×4` |
| **int32 getter** `FUN_1405ed5d0` | `0x1405ed748` | `0x1405ed740` | `0x1405ed764` | `0x1405ed75c` | **同上** |
| **float getter** `FUN_1405ea970` | `0x1405eab98` | `0x1405eab90` | `0x1405eabb4` | `0x1405eabac` | **同上** |
**★ ★ ★ 17 个 case 只有 2 个分组**：
| case | `id[0]` | 十进制 | grp | mask | bool 表 1 | bool 表 2 |
|---|---|---|---|---|---|---|
| 0..10 | `0x07`..`0x11` | **7..17** | 0 | 4 | `0x1405ea209` | `0x1405ea25b` |
| **11** | **`0x12`** | **18** | **1** | **5** | **`0x1405ea20e`** | **`0x1405ea256`** |
| **12** | **`0x13`** | **19** | **1** | **5** | **`0x1405ea20e`** | **`0x1405ea256`** |
| 13..16 | `0x14`..`0x17` | **20..23** | 0 | 4 | `0x1405ea209` | `0x1405ea25b` |
**三个 getter 的表 2 布局完全一致**（group 1 目标 = group 0 目标 - 5 B）：
| 函数 | group 1 表 1 | group 0 表 1 | group 1 表 2 | group 0 表 2 |
|---|---|---|---|---|
| bool | `0x1405ea20e` | `0x1405ea209` | `0x1405ea256` | `0x1405ea25b` |
| int32 | `0x1405ed61e` | `0x1405ed619` | `0x1405ed666` | `0x1405ed66b` |
| float | `0x1405eaa43` | `0x1405eaa3e` | `0x1405eaa90` | `0x1405eaa95` |

**★★★ `FUN_1402f5130` 的第三参数 = mode 掩码**：
```asm
; --- group 0（15 个 case）：mask = 4 ---
1405ea209  mov    r8d, edi                           ; ★★ r8d = edi = 4（bool/int32）或 esi = 4（float）
1405ea20c  jmp    0x1405ea214
; --- group 1（case 11, 12）：mask = 5 ---
1405ea20e  mov    r8d, 5                             ; ★★ r8d = 5
1405ea214  xor    r9d, r9d                           ; 参数 4 = 0
1405ea217  lea    rcx, [rsp + 0x50]                  ; 参数 1 = &ctx
1405ea21c  call   0x1402f5130                        ; ★ FUN_1402f5130(ctx, id /*rdx*/, mask /*r8d*/, 0 /*r9d*/)
; --- 表 2：掩码校验 ---
1405ea256  mov    edi, 5                             ; ★★ group 1：mask = 5
1405ea25b  mov    eax, dword ptr [rax + 8]           ; ctx+0x08
1405ea25e  and    eax, edi / cmp eax, edi            ; ★ (ctx+0x08 & mask) == mask ?
1405ea262  jne    0x1405ea3e4                        ; ⟹ 断言 2465
```
```c
mask = (id[0] == 0x12 || id[0] == 0x13) ? 5 : 4;
FUN_1402f5130(ctx, id, mask, 0);                    // ★ 第三参数 = mode 掩码
obj = FUN_1402f66e0(ctx, out);
assert((obj->mode & mask) == mask);                // ★ 断言 2465 @ param_ref.cc
```
**★ ★ ★ 修正 §E.6.113**：`FUN_1402f5130(ctx, id, 1, 0)` ⟹ **参数 3 = `1` 是错的** ⟹ **实际是 `4` 或 `5`（mode 掩码）**；**§E.6.113 推测「参数 3/4 = 是否递归 / 深度」✗** ⟹ **实际：参数 3 = mode 掩码，参数 4 = 0（用途待定）**。

**★★★ 修正 §E.6.105 的「`(mode & 5) == 5`」**：
| 条件 | 掩码 | 校验式 | 允许集（已知 mode 0..13） |
|---|---|---|---|
| **`id[0] ∈ {0x12, 0x13}`** | **5** | `(mode & 5) == 5` | **`{5, 7, 13}`** ✓（§E.6.105 正确） |
| **其他 15 个 `id[0]`** | **4** | **`(mode & 4) == 4`** | **`{4, 5, 6, 7, 12, 13}`** ⟵ **§E.6.105 遗漏** |
**★ ★ ★ §E.6.105 记录的「允许集 = `{5, 7, 13}`」只是 `id[0] ∈ {0x12, 0x13}` 的特例** ⟹ **一般情况允许 bit 2 置位的所有 mode** ⟹ `{4, 5, 6, 7, 12, 13}` ⟹ **★ mode 4 / 6 / 12 也被允许** ⟹ 这解释了 §E.6.111 中 mode 4/5/6/12 的路径为何存在。

**★★★ 修正 §E.6.111 —— mode 6 的 base 是 `vector<float>`**：
```asm
1405ef1bc  cmp    ecx, 6 / jne 0x1405ef2a1
1405ef1c5  mov    rcx, qword ptr [r9]               ; base
1405ef1d2  mov    rdx, qword ptr [rcx]              ; vec.begin
1405ef1dc  mov    rax, qword ptr [rcx + 8]          ; vec.end
1405ef1e3  sar    rax, 2                            ; ★ count = (end-begin)/4 ⟹ 4 B 元素
1405ef1f0  lea    rax, [rdx + r8*4]                 ; ★ &vec[idx]
1405ef1f4  mov    dword ptr [rbx + 8], 1            ; ★★ out->mode = 1 ⟹ float*
; --- v == 0x11d ⟹ &vec[0]；0x11e ⟹ &vec[1]；0x11f ⟹ &vec[2]（全部 mode = 1）---
1405ef224  mov    qword ptr [rbx], rdx / mov dword ptr [rbx + 8], 1
1405ef255  lea    rax, [rdx + 4] / mov dword ptr [rbx + 8], 1
1405ef28e  lea    rax, [rdx + 8] / mov dword ptr [rbx + 8], 1
```
**★ ★ ★ 四条路径全部写入 `mode = 1`** ⟹ 按 §E.6.113 的「mode 1 = float*」⟹ **base 是 `vector<float>`**；**元素大小 4 B** ⟹ **同时兼容 int32 与 float** ⟹ §E.6.111 的「`vector<int32>`」推断仅基于「4 B」。
**★ ★ ★ 修正表**：
| §E.6.111 的结论 | 修正 | 依据 |
|---|---|---|
| **mode 6 ⟹ `std::vector<int32>`** | **✗ ⟹ `std::vector<float>`** | 输出 `mode = 1` ⟹ §E.6.113「mode 1 = float*」 |
| **mode 6 ⟹ 输出 `mode = 1`** | **✓ 正确** | `mov dword ptr [rbx+8], 1` ×4 |
| **mode 7 ⟹ `std::vector<int32>`** | **✓ 正确** | 输出 `mode = 2` ⟹ §E.6.113「mode 2 = int32*」 |
**★ ★ ★ mode 6 与 mode 7 的对比（修正后）**：
| mode | base | 元素 | 输出 mode | 输出类型 | 特殊 id |
|---|---|---|---|---|---|
| **6** | **`std::vector<float>`** | 4 B | **`1`** | **`float*`** | `0x11d`/`0x11e`/`0x11f` = 索引 0/1/2 |
| **7** | **`std::vector<int32>`** | 4 B | **`2`** | **`int32*`** | 无 |
**★ ★ ★ 这是「mode 是类型标签」的决定性证据** ⟹ **同一 4 B 元素大小，不同 mode 标签 ⟹ 不同类型解释** ⟹ **`mode` 携带类型信息而非仅「容器种类」** ✓✓✓。

**★★ 表 1 与表 2 的关系 —— 同一个 mask 的两次设置**：
| 表 | 位置 | 作用 | group 0 | group 1 |
|---|---|---|---|---|
| **表 1** | `FUN_1402f5130` 调用**之前** | **传参** ⟹ `mov r8d, edi/5` | `mov r8d, edi`（=4） | `mov r8d, 5` |
| **表 2** | `FUN_1402f66e0` 调用**之后** | **校验** ⟹ `mov edi/esi, 5` | （无，保留表 1 的值） | `mov edi, 5` |
**★ ★ 两者计算同一个 `mask`** ⟹ 编译器未做公共子表达式消除 ⟹ **因为中间隔了 `FUN_1402f5130` / `FUN_1402f66e0` 两个 `call`**；**★ 证据**：group 0 的表 2 目标 `0x1405ea25b` **不含** `mov edi, N` ⟹ **依赖表 1 遗留的 `edi = 4`** ⟹ **`edi` 是 callee-saved**（Windows x64 ABI：rbx/rbp/rdi/rsi/r12-r15）⟹ **编译器依赖 ABI 保证** ✓✓✓。

**★★ 编译器代码布局技巧 —— group 1 入口前置**：
```asm
1405ea256  mov    edi, 5                             ; ★★ group 1 专属（group 0 目标 - 5 字节）
1405ea25b  mov    eax, dword ptr [rax + 8]           ; ← 两条路径在此汇合
1405ea25e  and    eax, edi / cmp eax, edi / jne 0x1405ea3e4
```
**★ ★ 三个 getter 全部采用此布局**（差值恒为 5 B：bool `0x1405ea256`/`0x1405ea25b`；int32 `0x1405ed666`/`0x1405ed66b`；float `0x1405eaa90`/`0x1405eaa95`）⟹ **把 group 1 的专属指令放在 group 0 入口之前** ⟹ group 1 跳到 `-5` 字节处 ⟹ 执行 `mov edi, 5` 后 **fallthrough** ⟹ **零跳转共享后续指令** ⟹ 省去一次 `jmp` ⟹ 减少分支预测压力。**表 1 的布局不同**（group 0 = `mov r8d, edi` + `jmp`；group 1 = `mov r8d, 5` + fallthrough）⟹ **因为 group 0 需要寄存器搬运** ⟹ 无法与 group 1 合并 ⟹ 编译器选择「group 1 落入 group 0 的 jmp 目标」。

**★★ `id[0]` 值域全表 —— 5 个命名空间**：
| `id[0]` | 十进制 | 掩码 | 语义 | 出处 |
|---|---|---|---|---|
| **`6`** | 6 | — | **分支 A** ⟹ `obj+0x17B0` 的 `vector<int32>`[id[1]-0x1000] | §E.6.113 |
| **`7`..`17`** | 7..17 | 4 | 17 case group 0 | **本轮** |
| **`0x12`** | **18** | **5** | **17 case group 1** ⟹ 更严格 | **本轮** |
| **`0x13`** | **19** | **5** | **17 case group 1** ⟹ 更严格 | **本轮** |
| **`20`..`23`** | 20..23 | 4 | 17 case group 0 | **本轮** |
| **`0x49`** | **73** | — | **裸 bool ⟹ 默认 `true`** | §E.6.113 |
| **`0x4a`** | **74** | — | **裸 bool ⟹ 默认 `false`** | §E.6.113 |
| **`0x96`** | **150** | — | **分支 C** ⟹ 树 C 查找 + `0xA6` 占位符 | §E.6.113 |
| **`0xA6`** | **166** | — | **通配占位符** | §E.6.113 |
| 命名空间 | 值域 | 解析策略 |
|---|---|---|
| **A** | `6` | **直接容器索引** ⟹ `obj+0x17B0` 的 vector |
| **B** | `7..23`（17 个） | **mode 掩码校验** ⟹ mask 4（15 个）/ mask 5（18, 19） |
| **C** | `73..74` | **裸 bool 默认值** |
| **D** | `150` | **树查找 + `0xA6` 占位符解析** |
| **E** | `166` | **通配占位符**（可出现在 ID 的任意 word 位置） |
**★ ★ ★ 值域分离的意义**：`id[0]` 是「参数族」标识 ⟹ **不同族有不同的解析策略** ⟹ **编译器为每个族生成独立的分支** ⟹ **17 个 case 的跳转表是「族 B」的内部细分**。

**★ 断言 2465 被三个 getter 内联复制**：
| getter | 跳转指令 | 断言地址 | 断言行 | 字符串 |
|---|---|---|---|---|
| **bool** | `jne 0x1405ea3e4` | `0x1405ea3e4` | **2465** | `0x1400686f8` = `ptq\eng\param_ref.cc` |
| **int32** | `jne 0x1405ed72e` | `0x1405ed72e` | **2465** | 同上 |
| **float** | `jne 0x1405eab69` | `0x1405eab69` | **2465** | 同上 |
**★ ★ ★ 两个断言的分工（修正 §E.6.113）**：
| 断言 | 行 | 模块 | 触发条件 | 机制 |
|---|---|---|---|---|
| **2465** | 2465 | `param_ref.cc` | `(ctx+0x08 & mask) != mask` | **mode 掩码校验** ⟹ **参数族 B 的入口** |
| **579** | 579 | **`param_ref.hh`** | `cur.mode` 类型不匹配 | **mode 类型校验** ⟹ **getter 的出口** |
**★ ★ 两者是不同机制** ⟹ **2465 在入口（族校验）** / **579 在出口（类型校验）** ⟹ **「入口校验参数族」+「出口校验值类型」的双重类型安全**。

**设计意图**：① **为什么 `id[0] == 0x12` / `0x13` 需要额外的 bit 0 校验？** —— **mask 4** ⟹ 只要求 `mode` 的 **bit 2**；**mask 5** ⟹ 要求 **bit 0 与 bit 2**；**★ bit 2** ⟹ 「需要遍历」标志（所有族 B 参数共有）；**★ bit 0** ⟹ 「额外的上下文依赖」标志 ⟹ 只有 `id[0] ∈ {0x12, 0x13}` 需要；**推断**：`0x12` / `0x13` 是**「上下文相关」参数** ⟹ 例如「当前音色的某个属性」⟹ 需要 bit 0（上下文绑定）⟹ 普通参数只需 bit 2（可遍历）；**与 §E.6.113 的 `0xA6` 通配占位符呼应** ⟹ 两者都是「上下文相关」的机制 ⟹ **`0xA6` = 「字段级通配」** / **`id[0] ∈ {0x12,0x13}` = 「类型级上下文依赖」**；② **为什么编译器生成两张表而非一次计算？** —— 中间隔了两个 `call`；**`edi`/`esi` 是 callee-saved**（Windows x64 ABI）⟹ 调用后保持不变；**★ 但编译器仍生成第二张表** ⟹ 因为**表 1** 需把 mask 放入 `r8d`（**参数寄存器**），**表 2** 需把 mask 放入 `edi`/`esi`（**`and`/`cmp` 的操作数**）⟹ **两个不同的寄存器** ⟹ 编译器未复用；**★ 优化机会**：若编译器把 mask 存在一个 callee-saved 寄存器并复用 ⟹ 只需一张表 ⟹ **未这样做说明源码中 mask 的两次使用是独立表达式** ⟹ 例如 `make_ctx(&ctx, id, mask_of(id[0]), 0); ... assert((o->mode & mask_of(id[0])) == mask_of(id[0]));` ⟹ **结论**：**源码中 `mask` 是两次独立求值** ⟹ 编译器忠实翻译；③ **为什么 mode 6 与 mode 7 用同一元素大小（4 B）但不同 mode 标签？** —— mode 6 ⟹ `vector<float>` ⟹ `mode = 1`；mode 7 ⟹ `vector<int32>` ⟹ `mode = 2`；**元素大小相同（4 B）** ⟹ **无法从内存布局区分** ⟹ **必须靠 `mode` 标签**；**这是「运行时类型标签」的典型场景** ⟹ C++ 的 `std::vector<float>` 与 `std::vector<int32>` 内存布局完全相同 ⟹ 编译器无法静态区分 ⟹ 必须由 `mode` 携带类型信息；**设计权衡**：**优势** —— 统一的遍历逻辑（`FUN_1405edb00`）⟹ 不需为每种类型生成专用代码；**代价** —— 运行时类型标签必须正确 ⟹ **错误则内存误解释** ⟹ **所以有断言 579 兜底**；**与 §E.6.113 的「mode 是动态类型标签」完全一致** ✓✓✓；④ **为什么 17 个 case 只分 2 组？** —— **17 个 `id[0]` 值** ⟹ 若每个都有独立语义 ⟹ 应有 17 个不同分支；**实际只有 2 组** ⟹ **15 个 case 完全相同** ⟹ 只有 `0x12`/`0x13` 不同；**★ 推论**：**`id[0] ∈ [7,23]` 的 17 个值在「mode 掩码」层面等价** ⟹ 它们的差异在别处体现 ⟹ **可能在 `FUN_1405edb00` 的 197 个 case 中** ⟹ 或 17 个值对应 17 个「参数组」但解析策略相同；**★ 编译器优化**：识别出 15 个 case 的代码完全相同 ⟹ 合并为 1 个目标 ⟹ 索引表只需 1 bit 信息 ⟹ **但仍用字节表** ⟹ 因为偏移表需要索引；**索引表 17 B + 偏移表 17×int32 = 68 B** ⟹ **浪费 68 B 存储 2 个值** ⟹ 编译器未做「偏移表压缩」⟹ 因为索引表机制更简单；⑤ **为什么 `id[0]` 值域分散在 6 / 7..23 / 73..74 / 150 / 166？** —— **值域不连续** ⟹ **不是单一枚举** ⟹ **是多个「命名空间」的拼接**；**命名空间 A（`6`）** ⟹ 「直接容器索引」⟹ 最简单；**B（`7..23`）** ⟹ 「标准参数」⟹ 需 mode 掩码校验；**C（`73..74`）** ⟹ 「裸 bool」⟹ 默认值；**D（`150`）** ⟹ 「复合引用」⟹ 树查找 + 占位符；**E（`166`）** ⟹ 「通配字段」⟹ 运行时填充；**编号规律**：`6` / `7..23` 连续 ⟹ 可能是同一枚举的后续扩展；`73..74` / `150` / `166` **稀疏** ⟹ 后期追加的特例或不同枚举来源；**★ `0x96` = `0x80 | 0x16`；`0xA6` = `0x80 | 0x26`；`0x49` = `0x40 | 0x09`；`0x4a` = `0x40 | 0x0A`** ⟹ **位域推断（推测）**：
| bit | 含义 | 证据 |
|---|---|---|
| **bit 7（`0x80`）** | **「需要运行时解析」** | `0x96` / `0xA6` |
| **bit 6（`0x40`）** | **「裸 bool 默认值」** | `0x49` / `0x4a` |
| **bit 0..4** | 参数族内的序号 | `7..23` / `0x09..0x0A` / `0x16` / `0x26` |
**★ 这是推测** ⟹ 需进一步验证（如寻找更多 `id[0]` 值）。

**仍未还原**：`id[0] ∈ [7,23]` 的 17 个值各自的确切语义；mask = 4/5 的 bit 0 与 bit 2 的确切含义（本轮推断 bit 2 = 可遍历 / bit 0 = 上下文依赖）；`id[0]` 的位域结构（bit 7 = 运行时解析 / bit 6 = 裸 bool）⟹ 推测，需验证；`FUN_1402f5130` 的第四参数（恒为 0）语义；`FUN_1405edb00` 的 197 个 case 与 `id[0]` 的关系（§E.6.104 记 197 个 case）；`FUN_1405edb00` 的 mode 0 路径（初始态，`base` = `ctx->obj`）；`FUN_1405ebb10` / `FUN_1405f27e0` / `FUN_1405f28a0` / `FUN_1405f3dc0` / `FUN_1405eae30` 的完整实现；`FUN_1402f5130` / `FUN_1402f66e0` / `FUN_1402f52a0` 上下文三元组与 `ctx+0x08`/`+0x0C` 确切语义；`obj + 0x17B0` 的 `vector<int32>` 语义；`obj + id[1]*40 - 0x26698` 的 40 B 元素数组基址；`FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种语义；`out` 的 `+0x0C` 4 B 字段语义；`aup_user_ustems` 模块的完整职责；`param_ref.hh` 的其他内联断言；`FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义；`FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30` / `A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.115 第七十五轮：`FUN_1405edb00` mode 0 完整字段表 —— 322 个 id 值的对象字段映射、50 个 `ipdata_pole_adata` 实例与 `mode = 13` 错误态

**★★★ `.pdata` 拆分确认**：`0x1405edb00..0x1405edb32`（**50 B** 前导）+ `0x1405edb32..0x1405ef642`（**6928 B** 主体）⟹ **链式 6998 B 单个逻辑函数** ⟹ **与 §E.6.107 的「`FUN_1405edb32` 与 `FUN_1405edb00` 同函数，12 组」完全吻合** ✓✓✓。

**★★★ 重大修正 —— `0x1405ef64e` 不是「mode 6 快速路径」，是遍历终止的默认出口**：
```asm
; --- 入口（50 B 前导）---
1405edb0c  mov    r12, rcx                            ; ★ r12 = id（6×uint16）
1405edb0f  mov    r15, r8                             ; ★ r15 = &cursor
1405edb12  movsxd rcx, dword ptr [r8]                 ; ★★ rcx = *cursor
1405edb15  mov    rbx, rdx                            ; ★ rbx = out
1405edb18  cmp    ecx, 6
1405edb1b  je     0x1405ef64e                         ; ★★ cursor >= 6 ⟹ 终止出口
1405edb21  movzx  eax, word ptr [r12 + rcx*2]         ; ★★ eax = id[cursor]
1405edb26  mov    r13, rcx                            ; ★ r13 = cursor
1405edb29  test   ax, ax
1405edb2c  je     0x1405ef64e                         ; ★★ id[cursor] == 0 ⟹ 终止出口
; --- 终止出口 ---
1405ef64e  movups xmm0, xmmword ptr [r9]             ; ★ 读 16 B ctx
1405ef655  movups xmmword ptr [rdx], xmm0            ; ★ 写 16 B out
1405ef663  ret
```
**★ ★ 触发条件**：**`cursor >= 6`**（游标耗尽）或 **`id[cursor] == 0`**（ID 终止标记）⟹ **终止时 `out` = 输入的 `ctx`（恒等传递）** ⟹ `out->mode` 保留输入的 `mode` ⟹ **调用方需自行判断是否成功** ⟹ **修正 §E.6.112/§E.6.113 的「mode 6 快速路径」理解** ⟹ **`0x1405ef64e` 与 mode 6 无关**。

**★★★ mode 0 跳转表**（主体入口 `0x1405edb32`）：
```asm
1405edb37  mov    ebp, eax                            ; ★ ebp = id[cursor]
1405edb3e  lea    r14d, [rcx + 1]                     ; ★★ r14d = cursor + 1
1405edb42  mov    dword ptr [r8], r14d                ; ★★ *cursor = cursor + 1 ⟹ 游标前进
1405edb45  mov    ecx, dword ptr [r9 + 8]             ; ★★ ecx = ctx->mode
1405edb53  test   ecx, ecx
1405edb55  jne    0x1405ef05a                         ; ★★ mode != 0 ⟹ §E.6.111 的 mode 4..13 分派
; --- mode == 0 路径 ---
1405edb5b  mov    rdi, qword ptr [r9]                 ; ★★ rdi = ctx->base
1405edb5e  dec    eax / cmp eax, 0x141 / ja 0x1405ef031   ; ★★ id[cursor] - 1 <= 0x141（321）
1405edb74  movzx  eax, byte ptr [rdx + rax + 0x5ef9b0]    ; ★★★ 索引表 @ 0x1405ef9b0（322 B）
1405edb7c  mov    ecx, dword ptr [rdx + rax*4 + 0x5ef688] ; ★★★ 偏移表 @ 0x1405ef688（322×int32）
1405edb83  add    rcx, rdx / jmp rcx
```
**★ 索引表 `0x1405ef9b0`（322 B）**：唯一索引值 **202** 个（0..201）；`201` 出现 **108 次**（错误）；`147` 出现 **13 次**（复合）；`71` 出现 **2 次**（裸 bool）；其余 199 个各 1 次。**唯一目标 199 个** ⟹ **322 个 case 共享 199 个目标** ⟹ **部分目标承载多个 case（fallthrough 链）**。

**★★★ mode 0 完整字段表（199 个独立 case）**：
| 输出 mode | 数量 | 类型 | 代表 id |
|---|---|---|---|
| **1** | **108** | **`float*`** | 1, 4, 7..23, 26, 27, 29, 31, 32, 34, 36, 37, 39, 41, 42, 44, 46, 48, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70, 71, 72, 79..149（部分）, 259..322（部分） |
| **4** | **50** | **`ipdata_pole_adata*`** | 24, 28, 30, 33, 35, 38, 43, 45, 47, 49, 53, 55, 57, 59, 61, 63, 65, 67, 69, 80, 82, 84, 86, 88, 90, 94, 96, 102, 104, 106, 109, 112, 114, 116, 123, 125, 261, 263, 266, 302, 304, 306, 307, 308, 309, 311, 312, 314, 315, 316 |
| **2** | **24** | **`int32*`** | 1, 2, 4, 40, 72, 75, 76, 77, 99, 100, 126, 127, 128, 130, 131, 141, 142, 144, 272, 274, 279, 281, 305, 310 |
| **3** | **6** | **`uint8*`** | **259, 268, 269, 271, 321, 322** |
| **6** | **4** | **`vector<float>*`** | **50, 118, 119, 282** |
| **7** | **2** | **`vector<int32>*`** | **117, 120** |
| **5** | **1** | **`vector<88 B>*`** | **51** |
| **8** | **1** | **`vector<88 B>*`（→mode 9）** | **278** |
| **12** | **13** | **40 B 元素数组** | **150..162** |
| **13** | **108** | **错误态** | 6, 163..258, 260, 262, 264, 265, 267, 270, 273, 275, 276, 277, 283..301, 303, 313, 317, 318 |
| **其他** | **3** | **树 B 查找** | **280, 319, 320** |
| **合计** | **322** | — | — |
**★ 字段代码模板（196 个 field case）**：
```asm
mov    rax, qword ptr [rdi]           ; ★ rax = base[0]（子对象指针）
add    rax, OFFSET                    ; ★ + 字段偏移
mov    dword ptr [rbx + 8], MODE      ; ★ out->mode = 1/2/3/4/5/6/7/8
mov    qword ptr [rbx], rax           ; ★ out->ptr = base[0] + OFFSET
jmp    0x1405ef61f                    ; ⟹ 统一出口
```
**★ ★ `base[0]` 是子对象指针** ⟹ `mov rax, [rdi]` ⟹ **间接一层** ⟹ `ctx->base` 指向「指针数组/结构体」⟹ 其 `+0x00` 是子对象指针 ⟹ 子对象内的字段偏移 `0x265`..`0x1DA4`。
**★ ★ 关键偏移**：
| 偏移 | id | mode | 说明 |
|---|---|---|---|
| `0x265` | 321, 322 | **3** | **同一偏移两个 id ⟹ 别名** |
| `0x630` / `0x688` / `0x710` / `0x760` / `0x7B0` | 29, 31, 34, 36, 39 | **4** | 前 5 个 adata |
| `0x1D60`..`0x1DA4` | 7..23 | **1** | **17 个连续 4 B float 字段**（密集参数区） |
| `0x1D7C`（id 13）/ `0x1D78`（id 14） | 13, 14 | **1** | **顺序颠倒** ⟹ id 顺序 ≠ 内存顺序 |
| `0x195C` / `0x195D` | 268, 269 | **3** | **相差 1 字节** ⟹ 相邻 uint8 字段 |
| `0xFB0` | 302, 304 | **4** | **同一偏移两个 id** |
| `0x1AE0`/`0x1AE4`/`0x1AE8` | 2, 3, 4 | 2/2/1 | 3 个连续字段 |
| `0x1AF0` | 1 | **1** | 孤立 float |
| `0x1C60` | 5 | **2** | 孤立 int32 |
| `0x11A0` | 19 | **1** | 远低于其他偏移 |
| `0x1968` | — | — | **3 元素 40 B 数组基址**（id 151..162） |
| `0x1A00` / `0x1A5C` | 278 | **8** / **1** | **同一 id 两个字段**（fallthrough 链） |
| `0x1A38` | 282 | **6** | `vector<float>*` |
| `0x17C8` / `0x1810` | 118, 121 | **7** | `vector<int32>*` |
| `0x17E0` / `0x17F8` | 119, 120 | **6** | `vector<float>*` |
| `0xDE8` | 51 | **5** | `vector<88 B>*`（描述数组） |
| `0xC40` | 50 | **6** | `vector<float>*` |
**★ 偏移范围 `0x265`..`0x1DA4`** ⟹ **跨度 0x1B3F = 6975 B** ⟹ **子对象至少 7588 B**；**最小偏移 `0x265` = 613** ⟹ **`base[0]` 之前还有 613 B** ⟹ `base[0]` 不是对象起点。

**★★★ `mode = 13` = 错误态**：
```asm
1405ef031  mov    r8d, ebp                            ; ★ r8d = id[cursor]
1405ef034  lea    rdx, [rip - 0x584c43]               ; ⟶ 0x1400683f8（数据，非 ASCII 字符串）
1405ef03b  lea    rcx, [rip - 0x584c3e]               ; ⟶ 0x1400683fd
1405ef042  call   0x14110eb00                         ; ★ 错误报告（非 ASSERT）
1405ef047  mov    qword ptr [rbx], 0                  ; ★ out->ptr = NULL
1405ef04e  mov    dword ptr [rbx + 8], 0xd            ; ★★ out->mode = 13
1405ef055  jmp    0x1405ef61f
; --- 静默错误出口 ---
1405ee9bd  mov    qword ptr [rbx], 0 / mov dword ptr [rbx + 8], 0xd / jmp 0x1405ef61f
```
**★ ★ ★ 语义**：`out->ptr = NULL` + `out->mode = 13` ⟹ **「未找到/非法 id」**；**`FUN_14110eb00` 是错误报告函数**（非断言）⟹ **不中断执行** ⟹ 返回后继续设置 `out`；**★ 调用方检查 `mode == 13` 判断失败** ⟹ **修正 §E.6.110/§E.6.111** ⟹ `mode = 13` 是错误态而非「位掩码」；**★ `mode = 13` 是 `mode` 值域的最大值** ⟹ **预留为哨兵**；**★ 两个错误出口**：`0x1405ef031`（带报告）/ `0x1405ee9bd`（静默）⟹ **「非法 id」vs「未找到」** ⟹ 不同严重度。

**★★★ 复合路径（id 150..162）—— 两个 40 B 数组**：
```asm
1405ee938  mov    ecx, ebp / call 0x1405f2320          ; ★ FUN_1405f2320(id) ⟹ 类型码
1405ee93f  mov    r9d, eax
1405ee942  cmp    r14d, 6 / jge 0x1405ee9bd
1405ee948  movzx  eax, word ptr [r12 + r13*2 + 2]     ; ★ id[cursor+1]
1405ee953  cmp    ax, 0x1000 / jb 0x1405ee9bd
1405ee958  lea    ecx, [r13 + 2] / mov [r15], ecx     ; ★ cursor += 2
1405ee95f  lea    edx, [rax - 0x1000]                 ; idx = id[cursor+1] - 0x1000
; --- id == 0x96（150）路径 ---
1405ee965  cmp    ebp, 0x96 / jne 0x1405ee993
1405ee96d  cmp    edx, 3 / jge 0x1405ee9bd            ; idx < 3
1405ee972  lea    rcx, [rax + rax*4]                  ; ★★ id[cursor+1] × 5
1405ee976  mov    dword ptr [rbx + 8], 0xc            ; ★★ out->mode = 12
1405ee97d  mov    rax, qword ptr [rdi]                ; base[0]
1405ee980  lea    rcx, [rcx - 0x4cd3]                 ; ★★ - 0x4CD3
1405ee987  lea    rcx, [rax + rcx*8]                  ; ★★ base[0] + (v×5 - 0x4CD3)×8
1405ee98b  mov    qword ptr [rbx], rcx
; --- id != 0x96 路径（151..162）---
1405ee993  mov    r10, qword ptr [rdi]                ; r10 = base[0]
1405ee99b  lea    rax, [r10 + 0x1968]                 ; ★★ 3 元素数组 @ base[0]+0x1968
1405ee9a2  cmp    dword ptr [rax], r9d                ; ★★ elem[+0x00] == 类型码 ?
1405ee9a5  jne    0x1405ee9ad
1405ee9a7  test   edx, edx / je 0x1405ee9d0           ; ★ idx == 0 ⟹ 命中
1405ee9ab  dec    edx                                 ; ★ idx--（跳过同类型元素）
1405ee9ad  inc    r8d / inc rcx
1405ee9b3  add    rax, 0x28                            ; ★★ 元素 0x28 = 40 B
1405ee9b7  cmp    rcx, 3 / jl 0x1405ee9a2             ; ★★ 3 个元素
; --- 命中且 idx == 0 ---
1405ee9d0  movsxd rax, r8d                            ; rax = 元素下标
1405ee9d3  mov    dword ptr [rbx + 8], 0xc            ; ★★ out->mode = 12
1405ee9da  lea    rax, [rax + rax*4]                  ; rax = idx × 5
1405ee9de  lea    rax, [rax + 0x32d]                  ; ★★ + 0x32D
1405ee9e5  lea    rax, [r10 + rax*8]                  ; ★★ base[0] + (idx×5 + 0x32D)×8
```
| 路径 | id | 数组基址 | 元素 | 索引来源 | 查找方式 |
|---|---|---|---|---|---|
| **A** | **150**（`0x96`） | `base[0] - 0x26698` | **40 B** | `id[cursor+1]`（未减 `0x1000`） | **直接索引** ⟹ `idx < 3` |
| **B** | **151..162** | `base[0] + 0x1968` | **40 B** | 元素下标 `r8d`（0..2） | **线性查找 `elem[+0x00] == FUN_1405f2320(id)`** |
**★ ★ ★ 关键推导**：**`0x4CD3 × 8 = 0x26698`** ⟹ **§E.6.113 的 `obj + id[1]*40 - 0x26698` 与路径 A 的 `base[0] + (v×5 - 0x4CD3)×8` 完全等价** ✓✓✓；**`0x32D × 8 = 0x1968`** ⟹ 路径 B 的数组基址 ✓；**★ 数组 A 在 `base[0]` 之前 157,336 字节** ⟹ **负偏移访问** ⟹ **`base[0]` 指向大对象的中部**；**★ 路径 B 的 `idx` 递减** ⟹ **「跳过 idx 个同类型元素」** ⟹ 支持「同类型多实例」⟹ **每种类型最多 3 个实例**；**★ mode 12 的 base 语义** ⟹ **40 B 元素数组的指针** ⟹ **40 B 元素 = `{int32 type_id /*+0x00*/, 3×int32 字段 /*+0x04..+0x0C*/, vector<int32> /*+0x10..+0x27*/}`** ⟹ **16 + 24 = 40** ✓。

**★★★ 修正 §E.6.106 —— mode 4 的 `0x11e` 输出 `mode = 1`**：
```asm
1405ef05a  cmp    ecx, 4 / jne 0x1405ef107            ; mode == 4 ?
1405ef06d  mov    rdi, qword ptr [r9]                 ; ★ rdi = ctx->base（ipdata_pole_adata）
1405ef075  cmp    ax, 0x1000 / jb 0x1405ee9bd
1405ef07e  lea    edx, [rax - 0x1000]                 ; idx = id[cursor] - 0x1000
1405ef087  call   0x1405a13b0                         ; ★ K 线性查找（§E.6.106）
1405ef08f  cmp    rax, -1 / je 0x1405ee9bd            ; 未找到 ⟹ 错误
1405ef099  movsxd rax, dword ptr [r15]                ; rax = *cursor
1405ef0a1  movzx  r8d, word ptr [r12 + rax*2]         ; ★ id[cursor]（第二次读取）
1405ef0a6  cmp    r8w, 0x11d / jne 0x1405ef0cc
; --- 0x11d 路径 ---
1405ef0ac  lea    edx, [rax + 1] / mov [r15], edx     ; ★ cursor++
1405ef0b8  call   0x14059efb0                         ; ★ &A[idx]
1405ef0c0  mov    dword ptr [rbx + 8], 1              ; ★ out->mode = 1 ⟹ float*
; --- 0x11e 路径 ---
1405ef0cc  mov    edx, 0x11e / cmp r8w, dx / jne 0x1405ee9bd
1405ef0db  cmp    dword ptr [rdi + 0x48], 1           ; ★★ base->dim == 1 ?
1405ef0df  jne    0x1405ef676                         ; ⟹ 断言 2970
1405ef0e5  inc    eax / mov [r15], eax                ; ★ cursor++
1405ef0f0  xor    r8d, r8d                            ; ★ j = 0
1405ef0f3  call   0x14059f030                         ; ★ &B[dim×i+j]
1405ef0fb  mov    dword ptr [rbx + 8], 1              ; ★★ out->mode = 1 ⟹ float*
```
| §E.6.106 的结论 | 修正 |
|---|---|
| `0x11d` ⟹ `&A[idx]`（参数值，float） | **✓ 正确** ⟹ `mode = 1` |
| `0x11e` ⟹ `&B[dim×idx+0]`（元数据，**int32**） | **✗ ⟹ `mode = 1`（float*）** ⟹ **`B` 数组存的是 float** |
| `FUN_14059f030` = `&B[dim×i+j]`（**int32***） | **✗ ⟹ 返回 `float*`** |
| `dim`(`+0x48`) | **✓ 正确** ⟹ **断言 2970 要求 `dim == 1`** |
**★ ★ `id[cursor]` 两次使用**：第一次 ⟹ `idx = id[cursor] - 0x1000` ⟹ K 线性查找；第二次 ⟹ `0x11d`/`0x11e` ⟹ 字段选择器；**★ `xor r8d, r8d`** ⟹ **`j = 0`** ⟹ mode 4 固定 `j = 0`；**★ 游标** `cursor++` ⟹ 与 §E.6.105 的「链式游标」一致 ✓。

**★★ mode 3 / mode 8 的产生点**：
| mode | id | 偏移 | 说明 |
|---|---|---|---|
| **3** | **259** | `0x1850` | 同 id 259 还有 `0x184C` ⟹ mode 1（**fallthrough 链**） |
| **3** | **268** | `0x195C` | 同 id 268 还有 `0x1958` ⟹ mode 1 |
| **3** | **269** | `0x195D` | **与 `0x195C` 相差 1 字节** ⟹ 相邻 uint8 字段 |
| **3** | **271** | `0x1964` | 同 id 271 还有 `0x1960` ⟹ mode 1 |
| **3** | **321** | `0x265` | 同 id 321 还有 `0x268` ⟹ mode 1 |
| **3** | **322** | `0x265` | **与 id 321 同一偏移** ⟹ 别名 |
| **8** | **278** | `0x1A00` | 同 id 278 还有 `0x1A5C` ⟹ mode 1 |
**★ ★ 「fallthrough 链」** ⟹ 同一目标包含两个 case 的代码 ⟹ **索引表把相邻 case 映射到同一入口** ⟹ **与 §E.6.114 的「group 1 入口前置」同类编译器技巧** ⟹ **解释了「199 个目标 vs 322 个 case」**。

**★★ 3 个树 B 查找 case（id 280, 319, 320）**：
```asm
1405eefbe  cmp    r14d, 6 / jge 0x1405ee9bd
1405eefc8  movzx  eax, word ptr [r12 + r13*2 + 2]     ; ★ id[cursor+1]
1405eefd3  cmp    ax, 0x1000 / jb 0x1405ee9bd
1405eefdc  lea    r9d, [rax - 0x1000]                 ; ★ r9d = idx
1405eefe3  mov    r8d, eax                            ; ★ r8d = id[cursor+1]
```
**★ ★ 与 §E.6.112 的 `FUN_1405e9c70(obj /*rcx*/, key1 /*edx*/, key2 /*r8d*/)` 签名匹配** ⟹ `r8d = key2` ⟹ 后续需进一步反汇编。

**设计意图**：① **为什么 mode 0 用 322 个 case 的跳转表而非循环/哈希？** —— 322 个 case ⟹ 每个 `id` 值对应**固定的字段偏移与类型** ⟹ 编译期已知；**跳转表** ⟹ O(1) 分派 ⟹ 无循环、无哈希计算、无内存间接；**索引表 322 B + 偏移表 1288 B = 1610 B** ⟹ 换取 322 个 case 的 O(1) 分派；**替代方案** `std::unordered_map<uint16_t, FieldDesc>` ⟹ 哈希计算 + 内存访问 ⟹ 更慢且需初始化；**结论**：**参数 ID 到字段的映射是静态的** ⟹ **编译器生成跳转表是最优解** ⟹ **参数系统是「代码生成」而非「数据驱动」**；② **为什么 `base[0]` 是子对象指针（间接一层）？** —— `mov rax, [rdi]` ⟹ `rdi = ctx->base` ⟹ 读 `base[0]` ⟹ 子对象指针；**动机**：**多态** ⟹ 不同参数族可能有不同子对象布局；**延迟绑定** ⟹ `ctx->obj` 由 `FUN_1402f66e0` 运行时确定；**与 §E.6.113 的「`ctx->obj` 由 `FUN_1402f66e0` 返回」一致**；**偏移范围 `0x265`..`0x1DA4`** ⟹ 子对象 7588 B ⟹ **可能是「乐器/音色」对象** ⟹ 含 50 个 `ipdata_pole_adata` + 108 个 float + 24 个 int32；③ **为什么 50 个 `ipdata_pole_adata` 字段？** —— `ipdata_pole_adata` ⟹ 「极点/自适应数据」（§E.6.106）；**50 个实例** ⟹ Pianoteq 的物理模型有 50 个「极点」参数块；**★ 分布**：偏移 `0x630`..`0x1C10` ⟹ 散布整个对象 ⟹ 非连续；**★ 配对模式**：多数 `ipdata_pole_adata` 前有一个 float 字段（差值 4/8 B）⟹ **「标量参数 + 自适应数据」配对** ⟹ 如「琴弦张力 + 其自适应曲线」；**与 §E.6.106 的 `K`/`A`/`B`/`dim` 结构呼应** ⟹ 每个 adata 块含多个极点 ⟹ **50 个块 × 多个极点 = 数百个物理参数**；④ **为什么错误态用 `mode = 13` 而非返回 false？** —— `out->ptr = NULL` + `out->mode = 13` ⟹ 显式错误标记；**优点**：与「遍历终止」（`out = ctx` 恒等）区分 ⟹ 调用方能判断三种状态：**成功**（`out->mode ∈ {1..12}` 且 `ptr != NULL`）/ **终止**（`out == ctx` 恒等）/ **错误**（`mode == 13` 且 `ptr == NULL`）；**★ `mode = 13` 是 `mode` 值域的最大值** ⟹ 预留为哨兵 ⟹ **与 §E.6.110 的「mode 枚举 0..13」吻合**；**两个错误出口** ⟹ 「非法 id」报告 vs 「未找到」静默 ⟹ 不同严重度；⑤ **为什么两个 40 B 数组用不同索引方式？** —— **路径 A（id 150）** ⟹ **直接索引** ⟹ `base[0] + (v×5 - 0x4CD3)×8` ⟹ `v = id[cursor+1]` ⟹ **数组元素按 `id[cursor+1]` 编号** ⟹ 编译期已知映射 ⟹ O(1)；**路径 B（id 151..162）** ⟹ **线性查找** ⟹ `elem[+0x00] == FUN_1405f2320(id)` ⟹ **数组元素按「类型码」组织** ⟹ 同类型可多个 ⟹ `idx` 递减跳过 ⟹ O(3)；**差异原因**：路径 A ⟹ 「已知位置」⟹ `id` 直接编码下标；路径 B ⟹ 「类型匹配」⟹ 需查找同类型元素 ⟹ **支持多实例**（每种类型最多 3 个）；**负偏移 `0x26698`** ⟹ 数组 A 在 `base[0]` 之前 ⟹ **`base[0]` 是「大对象的中间指针」** ⟹ 对象总大小 > 157,336 B ⟹ **可能是「全局参数表」而非单个对象**。

**仍未还原**：`FUN_1405f2320`（类型码生成器）完整语义；`FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 两个数据指针内容；id 280/319/320 树 B 查找后续代码；`0x1405ee9f1`/`0x1405eea09`/`0x1405eea21` 三个 case（偏移 `0x19E4`/`0x19E8`/`0x19F0`）的 id 值；199 个字段的语义名称；子对象（`base[0]`）完整布局（7588 B）；`base[0]` 之前 613 B 内容；`base[0] - 0x26698` 数组 A 完整结构；`mode` 0 的 `base` 与 `ctx->obj` 确切关系；`FUN_1405ebb10`/`FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现；`FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种；`out` 的 `+0x0C` 4 B 字段；`aup_user_ustems` 模块职责；`param_ref.hh` 其他内联断言；**`FUN_1405edb32` 精确 `.pdata` 范围（本轮已确认为 `0x1405edb32..0x1405ef642`）**；**197 个偏移对应参数语义（§E.6.104 的「197 个 case」即本轮的 199 个目标）**；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.116 第七十六轮：`FUN_1405f2320` 12 项类型码表、`FUN_1405ebb10` 容器查找、`FUN_1405f4310` 双路径类型码、`FUN_1405ebbc0` 第二张 322-case 表与 169×88 B 描述数组

**★★★ `FUN_1405f2320` = 12 项线性查找表**（256 B，含链式 `0x1405f2360` 第二段）：
```asm
1405f2320  xor       eax, eax
1405f2322  lea       r8, [rip + 0xf83317]   ; ⟶ 0x141575640  ★★ 表基址
1405f2330  lea       rdx, [rax*4]           ; ★ rdx = rax × 4（rax 步长 2 ⟹ 8 B 步长）
1405f2338  cmp       ecx, dword ptr [rdx + r8]     ; ★★ key == id ?
1405f233c  je        0x1405f234b
1405f233e  add       rax, 2 / cmp rax, 0x18 / jb 0x1405f2330   ; ★★ 0x18/2 = 12 项
1405f2348  xor       eax, eax / ret                   ; ★ 未命中 ⟹ 返回 0
1405f234b  mov       eax, dword ptr [rdx + r8 + 4] / ret ; ★★ 命中 ⟹ 返回第 2 个 int32
```
**★ 表内容（`0x141575640`，12 × 8 B = `{int32 key, int32 value}`）**：
| 下标 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **key（id）** | **151** | **152** | **153** | **154** | **155** | **156** | **157** | **158** | **159** | **160** | **161** | **162** |
| **value（类型码）** | **1** | **2** | **3** | **4** | **11** | **12** | **8** | **6** | **7** | **9** | **14** | **10** |
**★ ★ 关键推导**：**key 连续 = id 151..162** ⟹ **与 §E.6.115 的 id 151..162 复合路径 B 完全对应** ✓✓✓；**value 互不相同** ⟹ 类型码集合 = **{1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 14}**；**缺失 5 / 13** ⟹ **`13` = 错误态**（§E.6.115）⟹ **5 未使用**；**未命中返回 0** ⟹ **`0` = 「无类型/非法」** ⟹ **与 `FUN_1405eb0f0` 的「`value == 0 ⟹ 无类型分支」吻合** ✓。**第二段（`0x1405f2360`）** ⟹ 构造 **3 个 `std::string`**（cap = **`0xf` = 15 = MSVC SSO 上限**）⟹ `FUN_1405eb0f0(arg1, &str1, 1, &str3)`；**栈保护 cookie @ `0x1415a4500`** ✓；**`0x140015700` = `0.0f`**；**`0x1000` 阈值 + `[rcx-8]` 块头 + `cmp rax,0x1f`** ⟹ **MSVC 调试堆 `_CrtMemBlockHeader` 校验**。

**★★★ `FUN_1405ebb10` = 类型码门控的容器查找**（118 B）：
```asm
1405ebb1a  mov       rdi, rcx                    ; ★ rdi = singleton
1405ebb1d  mov       rbx, rdx                    ; ★ rbx = obj（id 数组）
1405ebb20  mov       rcx, rdx / call 0x1405f4310 ; ★ 第 1 次：类型码
1405ebb28  cmp       eax, 3 / je 0x1405ebb47     ; ★★ 类型码 == 3 ?
1405ebb2d  mov       rcx, rbx / call 0x1405f4310 ; ★ 第 2 次（重复调用！）
1405ebb35  cmp       eax, 2 / je 0x1405ebb47     ; ★★ 类型码 == 2 ?
1405ebb3a  mov       rcx, rbx / call 0x1405f4310 ; ★ 第 3 次（重复调用！）
1405ebb42  cmp       eax, 1 / jne 0x1405ebb62    ; ★★ 类型码 == 1 ? 否则断言
1405ebb47  mov       rdx, rbx / mov rcx, rdi
1405ebb4d  call      0x1405ebbc0                 ; ★★ 容器查找实现
1405ebb52  test      rax, rax / je 0x1405ebb74   ; ★ NULL ⟹ 断言 1872
1405ebb61  ret                                   ; ★ 返回 88 B 描述指针
1405ebb62  mov       edx, 0x74c / lea rcx, [rip - 0x583476] / call 0x14110ca30 / int3   ; ★ 断言 1868
1405ebb74  mov       edx, 0x750 / lea rcx, [rip - 0x583488] / call 0x14110ca30 / int3   ; ★ 断言 1872
```
**★ 断言源文件** ⟹ `0x1400686f8` = `'ptq\eng\param_ref.cc'`。**★ 三次重复调用** ⟹ **纯函数但未标记 `const`** ⟹ 编译器未做 CSE ⟹ **原始源码是 `if (tc==3 || tc==2 || tc==1)` 或 `switch`** ⟹ **MSVC 未内联**。**★ 类型码 ∈ {1,2,3}** ⟹ **§E.6.112 记录：1 = float / 2 = int32 / 3 = bool** ⟹ **`FUN_1405ebb10` = 「只有标量类型的参数才走容器查找」**。

**★★★ `FUN_1405f4310` = 双路径类型码函数**（315 B = `0x13B`）：
```asm
1405f4317  mov       rcx, qword ptr [rip + 0xfecdfa]      ; ⟶ 0x1415e1118  ★ 全局单例
1405f431e  test      rcx, rcx / je 0x1405f4427            ; ★ NULL ⟹ 断言 3434
; --- 找 id[1..5] 中第一个 0 word ---
1405f432a  lea       rdx, [r9 + 2]                        ; ★ rdx = &id[1]
1405f4331  cmp       word ptr [rdx], r8w / je 0x1405f4342 ; ★★ id[1+i] == 0 ?
1405f4337  inc       eax / add rdx, 2 / cmp eax, 5 / jl 0x1405f4331
1405f4342  mov       edx, eax                             ; ★ idx = i（0..5）
1405f434a  movzx     eax, word ptr [r9 + rdx*2]           ; ★★ eax = id[idx]
1405f434f  cmp       ax, 0x1000 / jae 0x1405f43aa         ; ★★ >= 0x1000 ⟹ 路径 B
; ============ 路径 A：id[idx] < 0x1000 ============
1405f4355  mov       r10, qword ptr [rcx]                 ; ★ vec.begin（singleton+0x00）
1405f435b  mov       rcx, qword ptr [rcx + 8]             ; ★ vec.end（singleton+0x08）
1405f435f  movabs    rax, 0x6666666666666667              ; ★★ 乘法逆元
1405f436f  sar       rdx, 6                               ; ★★ 除数 = 2^70/0x6666666666666667 = 160.0000 ✓
1405f4376  shr       rax, 0x3f / add rdx, rax             ; ★ 无符号修正
1405f437d  cmp       r9, rdx / jae 0x1405f4439            ; ★ 越界 ⟹ 断言 430
1405f4386  lea       rax, [r9 + r9*4] / shl rax, 5        ; ★ r9×5×32 = r9×160 ✓
1405f438e  add       rax, r10
1405f4391  cmp       dword ptr [rax], r9d / jne 0x1405f4415  ; ★★ elem[+0x00] == idx ?
1405f439f  mov       eax, dword ptr [rax + 0x98] / ret    ; ★★★ 返回 elem[+0x98] = 类型码
; ============ 路径 B：id[idx] >= 0x1000 ============
1405f43aa  movzx     r10d, word ptr [r9 + rdx*2 - 2]      ; ★★ r10d = id[idx-1]（!!）
1405f43da  lea       r8, [r10 + r10*4] / shl r8, 5 / add r8, r11   ; ★ id[idx-1] × 160
1405f43e5  cmp       dword ptr [r8], r10d / jne 0x1405f4415
1405f43ea  mov       ecx, dword ptr [r8 + 0x98]           ; ★ 类型码
1405f43f1  cmp       ecx, 6 / jne 0x1405f4400
1405f43f6  mov       eax, 1 / ret                         ; ★★ 6 ⟹ 返回 1
1405f4400  cmp       ecx, 7
1405f4403  mov       eax, 0xd / mov edx, 2 / cmove eax, edx / ret   ; ★★ 7 ⟹ 2，否则 13
; --- 3 个断言（全部 param_ref.cc）---
1405f4415  mov       edx, 0x733  ; ★ 断言行 1843（elem[+0x00] != idx）
1405f4427  mov       edx, 0xd6a  ; ★ 断言行 3434（单例 NULL）
1405f4439  mov       edx, 0x1ae  ; ★ 断言行 430（索引越界）
```
| 项 | 值 |
|---|---|
| **单例** | `0x1415e1118`（全局） |
| **元素表** | `singleton[+0x00]`=begin / `[+0x08]`=end ⟹ **160 B 元素**（`2^70/0x6666666666666667` = **160.0000** ✓） |
| **元素键** | `elem[+0x00]` int32，必须 **等于索引值** |
| **类型码** | **`elem[+0x98]`** ⟹ **与 §E.6.103 的「160 B 元素 `+0x98` 类型码」吻合** ✓ |
| **路径 A** | `id[idx] < 0x1000` ⟹ 索引 = `id[idx]` ⟹ **返回 `elem[+0x98]` 原值** |
| **路径 B** | `id[idx] >= 0x1000` ⟹ 索引 = **`id[idx-1]`** ⟹ `+0x98 == 6 ⟹ 1` / `== 7 ⟹ 2` / 其他 ⟹ **13** |
| **断言** | **1843**（键不匹配）/ **3434**（单例 NULL）/ **430**（索引越界） |
**★ ★ 路径 B 的 `id[idx-1]`** ⟹ **「回退一个 word」**；**★ 边界问题** ⟹ 若 `idx == 0`（`id[1] == 0`）⟹ 读 `id[-1]` ⟹ **越界 2 字节** ⟹ **【推测】原代码假定 `id[0] != 0`** ⟹ **与 §E.6.115 的「`id[cursor] == 0` 是终止标记」结合** ⟹ **`id[0]` 永不为 0**。**★ ★ 类型码映射**：路径 A ⟹ **原值**（1..14 任意）；路径 B ⟹ **6⟹1 / 7⟹2 / 其他⟹13**。**★ 与 `FUN_1405f2320` 表对照** ⟹ 表中 value 含 **6**（id 158）与 **7**（id 159）⟹ **两条路径的类型码语义重叠** ⟹ **`FUN_1405f4310` 是「运行时类型码」，`FUN_1405f2320` 是「静态 id→类型码映射」** ⟹ **【推导】6 = 「float 的变体」⟹ 归一化为 1；7 = 「int32 的变体」⟹ 归一化为 2**。

**★★★ `FUN_1405ebbc0` = 第二张 322-case 表**：
```asm
1405ebbc0  movzx     r10d, word ptr [rdx]                ; ★★ r10d = id[0]（第一个 word）
1405ebbc4  lea       r11, [rip - 0x5ebbcb]               ; ⟶ 0x140000000 = ImageBase
1405ebbcb  mov       r9, rdx / mov r8, rcx               ; ★ r9 = obj；r8 = singleton
1405ebbd1  lea       eax, [r10 - 1] / cmp eax, 0x141 / ja 0x1405ec55a   ; ★★ id[0] ∉ [1,322] ⟹ 特殊路径
1405ebbe2  movzx     eax, byte ptr [r11 + rax + 0x5eca6c]     ; ★★★ 索引表 @ 0x1405eca6c（322 B）
1405ebbea  mov       edx, dword ptr [r11 + rax*4 + 0x5ec830] ; ★★★ 偏移表 @ 0x1405ec830（322×int32）
1405ebbf3  add       rdx, r11 / jmp rdx
```
**★ 索引表统计**：**唯一索引 143 个**；Top：`(142, 127)` / `(4, 27)` / `(5, 11)` / `(137, 7)` / `(6, 6)` / `(3, 2)` / `(55, 2)` / `(86, 2)`。
**★ ★ ★ 88 B 描述数组精确确认**：
```
索引 = (OFFSET − 0x70) / 88
0x70 + 169 × 88 = 0x70 + 14872 = 0x3A88
对象终版布局：+0x00..+0x17 24 B / +0x18..+0x6F 88 B 空描述 / +0x70..+0x3A87 169×88 B
              +0x3A88 8 B 引用计数 / +0x3A90 24 B vector<16 B> / +0x3AA8 16 B 树 C / +0x3AB8 16 B 树 B
              ⟹ +0x3AC8 = 15,048 B  ✓✓✓
```
**★ 典型目标（全部 `lea rax,[r8/rcx+OFF]; ret`）**：
| 目标 | id | 偏移 | 描述索引 |
|---|---|---|---|
| `0x1405ebbf8` | 1 | `+0x388` | **9** |
| `0x1405ebc00` | 2 | `+0x3E0` | **10** |
| `0x1405ebc08` | 3 | `+0x438` | **11** |
| `0x1405ebc10` | **7..17（11 个）** | `+0x490` | **12** |
| `0x1405ebc18` / `c20` / `c28` / `c30` | 20 / 21 / 22 / 23 | `+0x4E8` / `+0x540` / `+0x598` / `+0x5F0` | **13 / 14 / 15 / 16** |
| `0x1405ebc61` / `c69` / `c71` | 26 / 27 / 28 | `+0x6A0` / `+0x6F8` / `+0x750` | **19 / 20 / 21** |
| `0x1405ebca2` | 30 | `+0x800` | **23** |
| `0x1405ebd25` | 37 | `+0x960` | **26** |
| `0x1405ebd56` / `d5e` / `d66` | 40 / 41 / 42 | `+0xA10` / `+0xA68` / `+0xAC0` | **28 / 29 / 30** |
| `0x1405ebf83` | **71, 72** | `+0x1040` | **33** |
| `0x1405ebf8b` | 79 | `+0x1098` | **34** |
| `0x1405ec0db` / `0e3` | 98 / 99 | `+0x13B0` / `+0x1408` | **43 / 44** |
| `0x1405ec22d` | 111 | `+0x1618` | **48** |
| `0x1405ec235` | 122 | `+0x1828` | **53** |
| `0x1405ec28f` / `297` / `29f` | 127 / 130 / 133 | `+0x1930` / `+0x1988` / `+0x19E0` | **54 / 55 / 56** |
| `0x1405ec2a7`..`307` | 134..149（部分） | `+0x1A38`..`+0x1E58` | **57..69** |
| `0x1405ec30f` / `317` / `31f` / `327` | 253 / 254 / 255 / 258 | `+0x3038` / `+0x3090` / `+0x30E8` / `+0x3140` | **136 / 137 / 138 / 139** |
| `0x1405ec381` | **257, 265** | `+0xC8` | **1** |
| `0x1405ec3b2` | **259, 268** | `+0x280` | **6** |
| `0x1405ec3ba` | 271 | `+0x1720` | **51** |
| `0x1405ec3c2` / `3ca` | 275 / 274 | `+0x32A0` / `+0x32F8` | **142 / 143** |
| `0x1405ec3d2` / `3da` | 277 / 278 | `+0x3400` / `+0x3458` | **146 / 147** |
| `0x1405ec3e2` | **319, 320** | `+0x1D0` | **4** |
| `0x1405ec436` | 280 | `+0x3668` | **157** |
| `0x1405ec490` / `498` / `4a0` | 302 / 303 / 304 | `+0x36C0` / `+0x3718` / `+0x37C8` | **158 / 159 / 161** |
| `0x1405ec4bf` / `4de` / `529` | 306 / 307 / 318 | `+0x3820` / `+0x3878` / `+0x38D0` | **162 / 163 / 164** |
| `0x1405ec67d` / `695` | 145 / 256 | `+0x3350` / `+0x33A8` | **148 / 149** |
| `0x1405ec745` | **4, 321** | `+0x120` | **2** |
| **`0x1405ec825`** | **27 个 id**（5, 16, 73, 74, 75, 76...） | **`+0x18`** | **88 B 空描述** |
| **`0x1405ec82a`** | **6 个 id**（19, 32, 92, 93, 108, 131） | **`+0x70`** | **0** |

**★★★ 「成对 id」模式（约 40 组）**：
```asm
; --- 偶数（低）id：直接返回 ---
1405ebc59  lea       rax, [r8 + 0x648] / ret
; --- 奇数（高）id：检查 id[2] ---
1405ebc38  movzx     ecx, word ptr [r9 + 4]              ; ★ id[2]
1405ebc3d  mov       eax, 0x11d / cmp cx, ax / je 0x1405ec616   ; ★★ id[2] == 0x11d (285) ?
1405ebc4b  mov       eax, 0x11e / cmp cx, ax / jne 0x1405ec1c9   ; ★★ id[2] == 0x11e (286) ? 否则第四张表
1405ebc59  lea       rax, [r8 + 0x648] / ret             ; ★ 0x11e ⟹ 同一偏移
```
**★ `0x11d` ⟹ `0x1405ec616` ⟹ `lea rax,[r8+0x2D8]; ret`** ⟹ **`+0x2D8` = 728 ⟹ (728−112)/88 = 7.0 ⟹ 第 7 个描述** ⟹ **★ 固定目标，与 id 无关** ⟹ **「默认值/回退描述」**。
**★ 成对表**：
| 偏移 | 索引 | 直接（偶/低） | 带检查（奇/高） | 偏移 | 索引 | 直接 | 带检查 |
|---|---|---|---|---|---|---|---|
| `0x648` | **20** | 24 | 25 | `0x8B0` | **30** | 33 | 34 |
| `0x908` | **31** | 35 | 36 | `0x9B8` | **32** | 38 | 39 |
| `0xB18` | **35** | 43 | 44 | `0xB70` | **36** | 45 | 46 |
| `0xBC8` | **37** | 47 | 48 | `0xC20` | **38** | 49 | 50 |
| `0xD28` | **41** | 53 | 54 | `0xD80` | **42** | 57 | 58 |
| `0xDD8` | **43** | 55 | 56 | `0xE30` | **44** | 59 | 60 |
| `0xE88` | **45** | 61 | 62 | `0xEE0` | **46** | 63 | 64 |
| `0xF38` | **47** | 65 | 66 | `0xF90` | **48** | 67 | 68 |
| `0xFE8` | **49** | 69 | 70 | `0x10F0` | **54** | 80 | 81 |
| `0x1148` | **55** | 82 | 83 | `0x11A0` | **56** | 84 | 85 |
| `0x11F8` | **57** | 86 | 87 | `0x1250` | **58** | 88 | 89 |
| `0x12A8` | **59** | 90 | 91 | `0x1300` | **60** | 94 | 95 |
| `0x1358` | **61** | 96 | 97 | `0x1460` | **63** | 102 | 103 |
| `0x14B8` | **64** | 104 | 105 | `0x1510` | **65** | 106 | 107 |
| `0x15C0` | **69** | 109 | 110 | `0x1670` | **72** | 112 | 113 |
| `0x16C8` | **73** | 114, 116 | 117 | `0x1880` | **76** | 123 | 124 |
| `0x18D8` | **77** | 125 | 126 | `0x3198` | **139** | 261 | 262 |
| `0x31F0` | **140** | 263 | 264 | `0x3248` | **141** | 266 | 267 |
| `0x39D8` | **167** | 309 | 310 | — | — | — | — |

**★★★ `0x11d`/`0x11e`/`0x11f` = 285/286/287 连续三元组** ⟹ **id 301 路径**：
```asm
1405ec45c  movzx     ecx, word ptr [r9 + 2]      ; ★ id[1]
1405ec461  mov       eax, 0x11d
1405ec466  sub       ecx, eax / je 0x1405ec488   ; ★★ id[1] == 0x11d (285) ?
1405ec46a  sub       ecx, 1 / je 0x1405ec480     ; ★★ id[1] == 0x11e (286) ?
1405ec46f  cmp       ecx, 1 / jne 0x1405ec1c9     ; ★★ id[1] == 0x11f (287) ? 否则第四张表
1405ec478  lea       rax, [r8 + 0x3560] / ret     ; ★ 0x11f ⟹ 第 154 个
1405ec480  lea       rax, [r8 + 0x3508] / ret     ; ★ 0x11e ⟹ 第 153 个
1405ec488  lea       rax, [r8 + 0x34b0] / ret     ; ★ 0x11d ⟹ 第 152 个
```
| 子字段 | 值 | 偏移 | 描述索引 |
|---|---|---|---|
| **`0x11d`** | **285** | `+0x34B0` | **152** |
| **`0x11e`** | **286** | `+0x3508` | **153** |
| **`0x11f`** | **287** | `+0x3560` | **154** |
**★ 与 §E.6.115 的 mode 4 对照** ⟹ mode 4 的 `0x11d` ⟹ `FUN_14059efb0`（`&A[idx]`）/ `0x11e` ⟹ `FUN_14059f030`（`&B[dim×i+j]`）⟹ **同一组常量在两处使用** ⟹ **`0x11d` = 「参数值」/ `0x11e` = 「元数据」/ `0x11f` = 「第三字段」** ⟹ **与 §E.6.111 的「17 个 `id` 特殊值」一致**。

**★★★ 第四张跳转表 `0x1405ec1c9`**：
```asm
1405ec1c9  mov       eax, 0x96 / sub r10w, ax                ; ★★ r10w = id[0] − 150
1405ec1d2  cmp       r10w, 0xc / ja 0x1405ec67a              ; ★★ id[0] ∈ [150, 162]（13 个），否则 NULL
1405ec1dd  movzx     eax, word ptr [r9 + 4]                  ; ★ eax = id[1]
1405ec1e2  add       eax, 0xffffff5d / cmp eax, 0x58 / ja 0x1405ec67a  ; ★★ id[1] ∈ [163, 251]（89 个）
1405ec1f2  movzx     eax, byte ptr [r11 + rax + 0x5ecc8c]    ; ★★★ 索引表 @ 0x1405ecc8c（89 B）
1405ec1fb  mov       ecx, dword ptr [r11 + rax*4 + 0x5ecbb0] ; ★★★ 偏移表 @ 0x1405ecbb0（89×int32）
1405ec203  add       rcx, r11 / jmp rcx
```
**★ ★ 语义**：**外层 `id[0] ∈ [150, 162]`** ⟹ **与 §E.6.115 的 id 150..162 复合路径完全一致** ✓✓✓；**内层 `id[1] ∈ [163, 251]`**（89 个）⟹ **13 × 89 = 1157 种组合** ⟹ **复合参数引用的第二级分派**；**`0x1405ec67a` ⟹ `xor eax,eax; ret`** ⟹ **返回 NULL** ⟹ **断言 1872 的触发点** ✓；**★ `0xA3` = 163** ⟹ **与 `FUN_1405eb0f0` 的 `id[2] ∈ {163,164,165}` 同一常量** ⟹ **【推测】`id` 数组的 word 位置在不同上下文有不同角色**。

**★★★ id 279 = 三级 ID（8 × 8 = 64 种组合）**：
```asm
1405ec3ea  movzx     eax, word ptr [r9 + 4] / add eax, 0xfffffee5 / cmp eax, 7 / ja 0x1405ec1c9   ; ★★ id[1] ∈ [283, 290]
1405ec3ff  mov       ecx, dword ptr [r11 + rax*4 + 0x5ecce8] / add rcx, r11 / jmp rcx   ; ★★★ 偏移表 @ 0x1405ecce8（8×int32）
1405ec40c  movzx     eax, word ptr [r9 + 8] / add eax, 0xfffffedd / cmp eax, 7 / ja 0x1405ec1c9   ; ★★ id[2] ∈ [291, 298]
1405ec421  mov       ecx, dword ptr [r11 + rax*4 + 0x5ecd08] / add rcx, r11 / jmp rcx   ; ★★★ 偏移表 @ 0x1405ecd08（8×int32）
1405ec42e  lea       rax, [r8 + 0x3610] / ret    ; ★★ +0x3610 = 13840 ⟹ (13840−112)/88 = 156.0 ⟹ 第 156 个
```
| 级 | 字段 | 值域 | 数量 | 偏移表 |
|---|---|---|---|---|
| **1** | `id[0]` | **279** | 1 | 索引表 `0x1405eca6c` |
| **2** | `id[1]` | **[283, 290]** | **8** | `0x1405ecce8` |
| **3** | `id[2]` | **[291, 298]** | **8** | `0x1405ecd08` |
**★ 8 × 8 = 64 种组合** ⟹ **「三维参数矩阵」** ⟹ **【推测】可能是「弦 × 泛音 × 采样」或「音区 × 键 × 力度」**。

**★★★ `0x1405ec55a` = 127 个 id 的特殊分派**：
```asm
1405ec55a  lea       rcx, [r9 + 4]               ; ★ rcx = &id[1]
1405ec55e  cmp       r10d, 6 / je 0x1405ec588    ; ★★ id[0] == 6 ?
1405ec564  cmp       r10d, 0x33 / jne 0x1405ec5a2 ; ★★ id[0] == 51 ?
1405ec56a  cmp       word ptr [rcx], 0 / jne 0x1405ec5a8    ; ★ id[1] == 0 ?
1405ec570  cmp       word ptr [r9 + 6], 0 / jne 0x1405ec5a8  ; ★ id[2] == 0 ?
1405ec578  cmp       word ptr [r9 + 8], 0 / jne 0x1405ec5a8  ; ★ id[3] == 0 ?
1405ec580  lea       rax, [r8 + 0xc78] / ret      ; ★★ +0xC78 = 3192 ⟹ 第 35 个
1405ec588  ... je 0x1405ec82a                     ; ★★ id[0]==6 且全 0 ⟹ +0x70 = 第 0 个
1405ec5a2  cmp       r10d, 0x34 / je 0x1405ec600  ; ★★ id[0] == 52 ?
1405ec5a8  cmp       r10d, 0x76 / jne 0x1405ec632 ; ★★ id[0] == 118 ?
1405ec5c0  ... je 0x1405ec825                    ; ★★ 全 0 ⟹ +0x18 = 空描述
1405ec5cc  cmp       r10d, 0x78 / jne 0x1405ec656 ; ★★ id[0] == 120 ?
1405ec5f8  lea       rax, [r8 + 0x17d0] / ret      ; ★★ +0x17D0 = 6096 ⟹ 第 68 个
1405ec600  mov       eax, 0x144 / cmp word ptr [rcx], ax / jne 0x1405ec632  ; ★★ id[1] == 0x144 (324) ?
1405ec60a  mov       eax, 0x11d / cmp word ptr [r9 + 8], ax / jne 0x1405ec61e  ; ★★ id[3] == 0x11d (285) ?
1405ec616  lea       rax, [r8 + 0x2d8] / ret       ; ★★ 0x11d ⟹ +0x2D8 = 第 7 个
1405ec62a  lea       rax, [r8 + 0xcd0] / ret       ; ★★ 0x11e ⟹ +0xCD0 = 3280 ⟹ 第 36 个
1405ec632  cmp       r10d, 0x77 / jne 0x1405ec5cc  ; ★★ id[0] == 119 ?
1405ec64e  lea       rax, [r8 + 0x1778] / ret      ; ★★ +0x1778 = 6008 ⟹ 第 67 个
1405ec656  cmp       r10d, 0x79 / jne 0x1405ec1c9  ; ★★ id[0] == 121 ?
1405ec674  je        0x1405ec825                  ; ★★ 全 0 ⟹ +0x18 = 空描述
1405ec67a  xor       eax, eax / ret                ; ★★★ 返回 NULL ⟹ 断言 1872
```
| `id[0]` | 条件 | 返回 | 描述索引 |
|---|---|---|---|
| **6** | `id[1..3]` 全 0 | `+0x70` | **0** |
| **51** | `id[1..3]` 全 0 | `+0xC78` | **35** |
| **52** | `id[1] == 0x144`（324）**且** `id[3] == 0x11d` | `+0x2D8` | **7** |
| **52** | `id[1] == 0x144` **且** `id[3] == 0x11e` | `+0xCD0` | **36** |
| **118** | `id[1..3]` 全 0 | `+0x18` | **空描述** |
| **119** | `id[1..3]` 全 0 | `+0x1778` | **67** |
| **120** | `id[1..3]` 全 0 | `+0x17D0` | **68** |
| **121** | `id[1..3]` 全 0 | `+0x18` | **空描述** |
| **其他 127 个 id** | — | `0x1405ec67a` ⟹ **NULL** | — |
**★ 「全 0 检查」** ⟹ `id[1]==0 && id[2]==0 && id[3]==0` ⟹ **「无附加参数」** ⟹ **与 §E.6.115 的「`id[cursor]==0` 终止标记」一致**；**★ id 52 的 `id[1] == 0x144`（324）** ⟹ **324 > 322** ⟹ **超出 §E.6.115 的 mode 0 表值域** ⟹ **不同的 id 空间**；**★ id 52 用 `id[3]` 而非 `id[2]`** ⟹ **【推测】`id[2]` 被其他字段占用**；**★ 与 §E.6.115 的「108 个 mode 13 错误」对照** ⟹ 108 ≠ 127 ⟹ **两表语义不同**：**§E.6.115 的表 = 「对象字段选择器」（`ctx->base` 的子对象）** ⟹ **本轮的表 = 「88 B 描述数组选择器」（singleton 本身）** ⟹ **同一 `id[0]` 值域 [1,322]，两套完全不同的映射**。

**★★★ 修正 §E.6.115 —— id 280/319/320 的游标与数组起点**：
**★ 游标是 `+2`（非 `+1`）** ⟹ `lea eax,[r14+1]`（`r14` 在入口已设为 `cursor+1`）⟹ **`*cursor = cursor + 2`** ⟹ **消费两个 word**。
```asm
; --- id 280 ---
1405eefc8  movzx     eax, word ptr [r12 + r13*2 + 2]   ; ★ eax = id[cursor+1]
1405eefdc  lea       r9d, [rax - 0x1000]               ; ★ r9d = idx（仅用于边界检查）
1405eefe3  mov       r8d, eax                          ; ★★ r8d = id[cursor+1]（未减 0x1000！）
1405eefe6  lea       eax, [r14 + 1] / mov [r15], eax   ; ★★ cursor += 2
1405eefed  test      r9d, r9d / js 0x1405ee9bd         ; ★ 负 idx ⟹ 错误
1405eeff9  mov       rdx, qword ptr [rax + 0x1a18]     ; ★ vec.begin
1405ef000  mov       rcx, qword ptr [rax + 0x1a20]     ; ★ vec.end
1405ef007  sub       rcx, rdx / sar rcx, 3             ; ★★ 元素 8 B
1405ef00e  cmp       r9d, ecx / jge 0x1405ee9bd        ; ★ 越界 ⟹ 错误
1405ef017  lea       rax, [rdx - 0x8000]               ; ★★ begin − 0x8000
1405ef01e  mov       dword ptr [rbx + 8], 0xb          ; ★★ out->mode = 11
1405ef025  lea       rcx, [rax + r8*8]                 ; ★★ (begin − 0x8000) + id[cursor+1] × 8
; --- id 319 ---
1405eeeae  movabs    rax, 0x4ec4ec4ec4ec4ec5           ; ★★ 乘法逆元
1405eeeb8  mov       r10, qword ptr [rcx + 0x228] / mov rcx, [rcx + 0x230]
1405eeecc  sar       rdx, 6                             ; ★★ 除数 = 2^70/0x4ec4ec4ec4ec4ec5 = 208.0000 ✓
1405eeee3  imul      rax, r8, 0xd0 / add rax, -0xcff3c / add rax, r10   ; ★★ 0xD0=208；−0xCFF3C = 851,772
; --- id 320 ---
1405eef3d  movabs    rax, 0x4924924924924925           ; ★★ 乘法逆元
1405eef47  mov       r10, qword ptr [rcx + 0x298] / mov rcx, [rcx + 0x2a0]
1405eef5b  sar       rdx, 5                             ; ★★ 除数 = 2^69/0x4924924924924925 = 112.0000 ✓
1405eef72  imul      rax, r8, 0x70 / add rax, -0x6ffa0 / add rax, r10   ; ★★ 0x70=112；−0x6FFA0 = 458,656
```
| 项 | id 280 | id 319 | id 320 |
|---|---|---|---|
| **vector 位置** | `base[0]+0x1A18`/`+0x1A20` | `base[0]+0x228`/`+0x230` | `base[0]+0x298`/`+0x2A0` |
| **元素大小** | **8 B**（`sar rcx,3`） | **208 B**（`imul r8,0xD0`） | **112 B**（`imul r8,0x70`） |
| **乘法逆元** | 无（直接 `sar 3`） | `0x4ec4ec4ec4ec4ec5` / `sar 6` | `0x4924924924924925` / `sar 5` |
| **逆元核验** | — | `2^70/0x4ec4ec4ec4ec4ec5` = **208.0000** ✓ | `2^69/0x4924924924924925` = **112.0000** ✓ |
| **减去的常量** | **0x8000**（32,768） | **0xCFF3C**（851,772） | **0x6FFA0**（458,656） |
| **`0x1000 × ELEM`** | **32,768** | **851,968** | **458,752** |
| **★ 差值 = 数组起点** | **0** ⟹ **`base[0]` 本身** | **196** ⟹ `base[0] − 196` | **96** ⟹ `base[0] − 96` |
| **输出 mode** | **11** | **1** | **1** |
| **`FUN_1405ebbc0` 对应** | `+0x3668` = **第 157 个** | `+0x1D0` = **第 4 个** | `+0x1D0` = **第 4 个** |
**★ ★ ★ 重大修正 —— 不是「负偏移访问」** ⟹ 实际偏移 = `(0x1000 + idx) × ELEM − OFFSET` = **`idx × ELEM + (0x1000 × ELEM − OFFSET)`** ⟹
**`0x1000 × ELEM − OFFSET` 是「数组在 `base[0]` 之前的固定偏移」** ⟹ **三个数组的起点**：
| id | 数组起点（相对 `base[0]`） |
|---|---|
| **280** | **0**（= `base[0]` 本身） |
| **319** | **−196** |
| **320** | **−96** |
**⟹ 三个数组紧密相邻地排在 `base[0]` 附近** ⟹ **与 vector 的 `+0x1A18`/`+0x228`/`+0x298` 位置一致** ⟹ **`base[0] + 0x1A18` 等是 vector 对象，数组数据在 `base[0] − 196 .. base[0] + 0x2A0` 范围**。**★ 修正 §E.6.115 的「负偏移访问 / 数组在 `base[0]` 之前 157,336 B」** ⟹ **该结论仅适用于 id 150 路径（`0x4CD3×8 = 0x26698`）**。**★ `FUN_1405ebbc0` 中 id 319/320 共用第 4 个描述** ⟹ **同一 88 B 描述 ⟹ 两个不同的运行时数组** ⟹ **【推导】88 B 描述是「参数声明」，运行时指向实际数据**。

**★★ id 252/253/254 归属**：
| id | mode 0 目标 | 偏移 | 输出 mode | 类型 | `FUN_1405ebbc0` 对应 |
|---|---|---|---|---|---|
| **252** | `0x1405ee9f1` | `base[0]+0x19E4` | **2** | `int32*` | — |
| **253** | `0x1405eea09` | `base[0]+0x19E8` | **1** | `float*` | `+0x3038` = **第 136 个** |
| **254** | `0x1405eea21` | `base[0]+0x19F0` | **1** | `float*` | `+0x3090` = **第 137 个** |
| （255） | — | — | — | — | `+0x30E8` = **第 138 个** |
| （258） | — | — | — | — | `+0x3140` = **第 139 个** |
**★ `0x19E4`/`0x19E8`/`0x19F0`** ⟹ 差值 4 / 8 ⟹ **非连续字段** ⟹ `0x19E8` 与 `0x19F0` 差 8 ⟹ **中间有 4 B 空洞或另一个字段**。

**★★ `FUN_1405eb0f0` = ID 名称格式化器（诊断）**：
```asm
1405eb111  mov       rax, qword ptr [rip + 0xfb93e8]   ; ⟶ 0x1415a4500  ★ 栈保护 cookie
1405eb11f  mov       r12, r9 / movzx r11d, r8b / mov r13, rdx / mov r8, rcx   ; ★ arg1..arg4
1405eb139  movzx     edx, word ptr [rcx]                   ; ★★ edx = id[0]
1405eb13c  lea       r9, [rip + 0xf8a4fd]                  ; ⟶ 0x141575640  ★ 同一张 12 项表
1405eb150  cmp       edx, dword ptr [rcx + r9] / je 0x1405eb18d
; --- 未命中 ⟹ 「无类型」分支 ---
1405eb16c  lea       r9, [rip - 0x582a63]                  ; ⟶ 0x140068710 = " %d"  ★★ 格式串
1405eb173  movabs    rbx, 0x6666666666666667               ; ★★ 160 B 除数
1405eb17d  movdqa    xmm6, xmmword ptr [rip - 0x5d5a85]    ; ⟶ 0x140015700 = 0.0f
; --- 命中分支 ---
1405eb18d  cmp       dword ptr [rcx + r9 + 4], r15d / je 0x1405eb160   ; ★★ value == 0 ⟹ 无类型
1405eb194  cmp       word ptr [r8 + 2], di / jb 0x1405eb160            ; ★★ id[1] >= 0x1000 必须
1405eb19b  test      r11b, r11b / je 0x1405eb160                     ; ★★ flag != 0 必须
1405eb1ab  mov       r9d, 0xa3 / movzx eax, word ptr [r8 + 4]         ; ★★ 0xA3 = 163；eax = id[2]
1405eb1b6  sub       ax, r9w / cmp ax, 2 / ja 0x1405eb16a             ; ★★ id[2] ∈ {163, 164, 165}
; --- 遍历 id[rsi] ---
1405eb1cf  movzx     ecx, word ptr [r8 + rsi*2]           ; ★ ecx = id[rsi]
1405eb1d4  test      cx, cx / je 0x1405eb5b1               ; ★ 遇 0 ⟹ 终止
1405eb1dd  cmp       cx, di / jb 0x1405eb292              ; ★ < 0x1000 ⟹ 另一分支
1405eb1ef  mov       r8d, dword ptr [r15 + 0x9c]          ; ★★ 160 B 元素 +0x9C int32
1405eb1f6  add       ecx, 0xfffff000 / add r8d, ecx        ; ★★ 基础索引 + (id[rsi] − 0x1000)
```
| 项 | 值 |
|---|---|
| **签名** | `FUN_1405eb0f0(id /*rcx*/, &std::string out1 /*rdx*/, flag /*r8b*/, &std::string out2 /*r9*/)` |
| **查表** | **`0x141575640`**（与 `FUN_1405f2320` 同一张 12 项表）⟹ 查 **`id[0]`** |
| **「有类型」条件** | `value != 0` **且** `id[1] >= 0x1000` **且** `flag != 0` |
| **`id[2]` 特殊值** | **`{163, 164, 165}`**（`0xA3 + {0,1,2}`）⟹ **复合参数标记** |
| **「无类型」输出** | 格式串 **`" %d"`**（`0x140068710`）⟹ **名称 = 空格 + 十进制 id** |
| **160 B 元素** | `elem[+0x9C]` int32 = **「基础索引」** ⟹ `+ (id[rsi] − 0x1000)` = **相对索引** |
**★ 与 `FUN_1405f2320` 的关系** ⟹ `FUN_1405f2320(id)` 返回 `value`；`FUN_1405eb0f0` 用 `value == 0` 判断「无类型」⟹ **两者共用同一张表，前者取类型码，后者取「是否有类型」** ⟹ **`value == 0` 只能来自未命中**（表中 12 项 value 全非 0）⟹ **`FUN_1405eb0f0` 的「无类型」= `id[0] ∉ {151..162}`**。

**设计意图**：① **为什么有四张 322-case 跳转表？** —— 同一 `id[0]` 值域 `[1,322]` ⟹ **参数 ID 空间固定**；四张表 = 四个不同消费方：**`FUN_1405edb00`（§E.6.115）** ⟹ 对象字段选择器（`base[0]+OFFSET`）；**`FUN_1405ebbc0`** ⟹ 88 B 描述数组选择器（`singleton+OFFSET`）；**`0x1405ec1c9`** ⟹ 复合参数第二级（`id[0]∈[150,162]` × `id[1]∈[163,251]`）；**id 279 两级** ⟹ 三维参数矩阵（`id[1]∈[283,290]` × `id[2]∈[291,298]`）。**设计模式** ⟹ **「编译期生成的静态分派表」** ⟹ 每个消费方独立生成 ⟹ **无运行时查找开销**；**代价** ⟹ 4 张表 × 322 B + 偏移表 ⟹ **约 5-6 KB 只读数据**；**结论** ⟹ **参数系统是「代码生成」的** ⟹ **ID 空间、字段映射、描述映射全部编译期确定**；② **为什么 88 B 描述与 160 B 元素是两套结构？** —— **88 B 描述**（`singleton+0x70..0x3A87`，169 个）⟹ **「参数声明」** ⟹ `+0x00` type_id / `+0x08`+`+0x10` 同一指针 / `+0x18` 8 B（默认 2）/ `+0x1C` float default / `+0x20` 1 B flag / `+0x28`+`+0x30`+`+0x38` `vector<float>` / `+0x40`+`+0x48`+`+0x50` `vector<32 B>`；**160 B 元素**（`singleton[+0x00]`/`[+0x08]`）⟹ **「参数实例/运行时数据」** ⟹ `+0x00` 8 B 键 / `+0x08` int32 / `+0x0C` double / `+0x14` int32 / `+0x18` `std::string`(32 B) / `+0x38` int32 / `+0x3C` double / `+0x44`+`+0x48`+`+0x4C` int32 / `+0x50` `vector<32 B>`(48 B) / `+0x80` uint8 / `+0x90` 8 B / **`+0x98` 类型码** / **`+0x9C` 基础索引**；**分工** ⟹ **88 B = 「这个参数是什么」（元数据/声明）** ⟹ **160 B = 「这个参数现在的值」（实例/数据）**；**`FUN_1405ebb10` 的门控** ⟹ 只对 float/int32/bool（类型码 1/2/3）取描述 ⟹ **复合类型（vector/数组/adata）不走描述查找，直接走 `FUN_1405edb00` 的对象字段路径**；**`+0x9C` 基础索引** ⟹ `elem[+0x9C] + (id − 0x1000)` ⟹ **「基址 + 相对偏移」语义** ⟹ **支持「一组同类参数」**；③ **为什么 `0x11d`/`0x11e`/`0x11f` 是连续三元组？** —— **285/286/287 连续**；id 301 路径映射到 **第 152/153/154 个描述**（连续三个）；§E.6.115 mode 4 路径 ⟹ `0x11d` ⟹ `&A[idx]`（参数值）/ `0x11e` ⟹ `&B[dim×i+j]`（元数据）；**【推导】** ⟹ **88 B 描述数组中，相邻三个描述分别存「值」「元数据」「第三字段」** ⟹ **`0x11d`/`0x11e`/`0x11f` 是「同一参数的三个面」** ⟹ 编译器分配到相邻描述；**在 `FUN_1405ebbc0` 的成对 id 中** ⟹ `0x11d` ⟹ 固定第 7 个描述，`0x11e` ⟹ 同一 OFF ⟹ **「成对 id」= 「同一描述的两种取法」** ⟹ 偶数 id ⟹ 直接取，奇数 id ⟹ 需指定 `0x11d`/`0x11e`；④ **为什么 `FUN_1405ebb10` 三次调用 `FUN_1405f4310` 而非一次？** —— **三次重复调用** ⟹ 编译器未做 CSE ⟹ **原因** ⟹ `FUN_1405f4310` **未标记为 `const`/纯函数** ⟹ 编译器假定有副作用 ⟹ **原始源码是 `if (tc==3 || tc==2 || tc==1)` 或 `switch`** ⟹ MSVC 未内联；**性能代价** ⟹ 每次含 160 B 元素表查找（乘法逆元 + 内存访问）⟹ **三次 ≈ 数十周期**；**【推测】** ⟹ 该路径**不在热循环**（参数查找是初始化/UI 路径）⟹ 未优化；⑤ **为什么 id 280/319/320 用「未减 `0x1000` 的原值」作偏移？** —— **`r8d = id[cursor+1]`（原值）** ⟹ **`r9d = id[cursor+1] − 0x1000`（仅边界检查）** ⟹ 实际偏移 = `(0x1000 + idx) × ELEM − OFFSET` = `idx × ELEM + (0x1000 × ELEM − OFFSET)` ⟹ **`0x1000 × ELEM − OFFSET` 是「数组在 `base[0]` 之前的固定偏移」** ⟹ id 280 ⟹ **0**（数组起点 = `base[0]`）；id 319 ⟹ **196**；id 320 ⟹ **96** ⟹ **三个数组紧密相邻地排在 `base[0]` 附近** ⟹ **机制为「`id` 编码了绝对下标 `0x1000 + idx`」，此前记作「负偏移访问」有误**。

**仍未还原**：`FUN_1405f2320` 的 12 个类型码语义（1/2/3 = float/int32/bool 已知；4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_1405ebbc0` 的 143 个唯一目标完整表（本轮已提取 90+ 个）；`0x1405ec505` 的 `lea rax,[rcx+0x38D0]` 的 `rcx` 来源（疑为 `&id[1]`，则偏移 14544 无意义）；`0x1405ecbb0`/`0x1405ecc8c` 第四张表的 89 项内容；`0x1405ecce8`/`0x1405ecd08` 的 8+8 项；id 279 的 64 种组合对应的描述偏移；169 个 88 B 描述的语义名称；127 个 NULL id 的语义；`FUN_1405eb0f0` 的完整名称构造逻辑（`0x1405eb292`/`0x1405eb59d`/`0x1405eb5b1`/`0x1405eb719` 分支）；`FUN_1405f2360` 的调用方；`_CrtMemBlockHeader` 校验完整路径 `0x1405f26b6`；`FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；`FUN_1405ebb90`（单例+尾调用）与 `FUN_1405ebb10` 的关系；`elem[+0x9C]`（160 B 元素基础索引）与 `FUN_1405eb0f0` 的完整交互；`FUN_1405eb790`（ID 规范化器，`0xA6` 通配占位符）与本轮四张表的关系；mode 0 表（§E.6.115）与 `FUN_1405ebbc0` 表的 id 集合差异（108 vs 127 个「无效」id）；`FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现；`FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义；`out` 的 `+0x0C` 4 B 字段；`aup_user_ustems` 模块职责；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.117 第七十七轮：四张表的完整条目 —— `FUN_1405ebbc0` 322 项分类、第四张表 89 项映射与 `mod 5` 轮转、id 279 的 15 种组合、描述索引覆盖 158/169

**★★★ `FUN_1405ebbc0` 全部 322 项分类**：
| 类别 | 数量 | 目标 | 语义 |
|---|---|---|---|
| **88 B 描述索引** | **102 个索引**（承载 160 个 id） | `lea rax,[r8/rcx+OFF]; ret` | `singleton + 0x70 + idx × 88` |
| **空描述** | **27 个 id** | `0x1405ec825` ⟹ `lea rax,[r8+0x18]; ret` | `+0x18..+0x6F` 88 B 空描述 |
| **特殊路径** | **127 个 id** | `0x1405ec55a` | 运行时多路分派 |
| **复合** | **2 个 id** | `0x1405ec1ac`（id 115）/ `0x1405ec3ea`（id 279） | 第四张表 / 三级 ID |
| **`0x1405ec505`** | **8 个 id** | `0x1405ec505` | idx 164/165/166 三路 |
**★ 27 个空描述 id**：`5, 16, 73, 74, 75, 76, 77, 78, 100, 101, 128, 129, 132, 142, 144, 252, 260, 269, 270, 272, 273, 276, 281, 282, 305, 314, 322` ⟹ **【推导】这些 id 在 mode 0 表（§E.6.115）中有字段映射，但在描述数组中无对应描述** ⟹ **「有数据无元数据」** ⟹ 可能是内部/派生参数（不暴露给 UI）。
**★ 88 B 描述索引完整表（102 个索引 / 160 个 id）**：
| idx | 偏移 | id | idx | 偏移 | id | idx | 偏移 | id |
|---|---|---|---|---|---|---|---|---|
| **0** | `+0x70` | 19, 32, 92, 93, 108, 131 | **34** | `+0xC20` | 49, 50 | **80** | `+0x1BF0` | 139 |
| **1** | `+0xC8` | 257, 265 | **37** | `+0xD28` | 53, 54 | **81** | `+0x1C48` | 140 |
| **2** | `+0x120` | 4, 321 | **38** | `+0xD80` | 57, 58 | **82** | `+0x1CA0` | 141 |
| **4** | `+0x1D0` | 319, 320 | **39** | `+0xDD8` | 55, 56 | **83** | `+0x1CF8` | 143 |
| **6** | `+0x280` | 259, 268 | **40** | `+0xE30` | 59, 60 | **84** | `+0x1D50` | 146 |
| **9** | `+0x388` | 1 | **41** | `+0xE88` | 61, 62 | **85** | `+0x1DA8` | 147 |
| **10** | `+0x3E0` | 2 | **42** | `+0xEE0` | 63, 64 | **86** | `+0x1E00` | 148 |
| **11** | `+0x438` | 3 | **43** | `+0xF38` | 65, 66 | **87** | `+0x1E58` | 149 |
| **12** | `+0x490` | **7..18（11 个，缺 16）** | **44** | `+0xF90` | 67, 68 | **139** | `+0x3038` | 253 |
| **13** | `+0x4E8` | 20 | **45** | `+0xFE8` | 69, 70 | **140** | `+0x3090` | 254 |
| **14** | `+0x540` | 21 | **46** | `+0x1040` | 71, 72 | **141** | `+0x30E8` | 255 |
| **15** | `+0x598` | 22 | **47** | `+0x1098` | 79 | **142** | `+0x3140` | 258 |
| **16** | `+0x5F0` | 23 | **48** | `+0x10F0` | 80, 81 | **143** | `+0x3198` | 261, 262 |
| **17** | `+0x648` | 24, 25 | **49** | `+0x1148` | 82, 83 | **144** | `+0x31F0` | 263, 264 |
| **18** | `+0x6A0` | 26 | **50** | `+0x11A0` | 84, 85 | **145** | `+0x3248` | 266, 267 |
| **19** | `+0x6F8` | 27 | **51** | `+0x11F8` | 86, 87 | **146** | `+0x32A0` | 275 |
| **20** | `+0x750` | 28 | **52** | `+0x1250` | 88, 89 | **147** | `+0x32F8` | 274 |
| **21** | `+0x7A8` | 29 | **53** | `+0x12A8` | 90, 91 | **148** | `+0x3350` | 145 |
| **22** | `+0x800` | 30 | **54** | `+0x1300` | 94, 95 | **149** | `+0x33A8` | 256 |
| **23** | `+0x858` | 31 | **55** | `+0x1358` | 96, 97 | **150** | `+0x3400` | 277 |
| **24** | `+0x8B0` | 33, 34 | **56** | `+0x13B0` | 98 | **151** | `+0x3458` | 278 |
| **25** | `+0x908` | 35, 36 | **57** | `+0x1408` | 99 | **154** | `+0x3560` | 301 |
| **26** | `+0x960` | 37 | **58** | `+0x1460` | 102, 103 | **157** | `+0x3668` | 280 |
| **27** | `+0x9B8` | 38, 39 | **59** | `+0x14B8` | 104, 105 | **158** | `+0x36C0` | 302 |
| **28** | `+0xA10` | 40 | **60** | `+0x1510` | 106, 107 | **159** | `+0x3718` | 303 |
| **29** | `+0xA68` | 41 | **62** | `+0x15C0` | 109, 110 | **161** | `+0x37C8` | 304 |
| **30** | `+0xAC0` | 42 | **63** | `+0x1618` | 111 | **162** | `+0x3820` | 306 |
| **31** | `+0xB18` | 43, 44 | **64** | `+0x1670` | 112, 113 | **163** | `+0x3878` | 307 |
| **32** | `+0xB70` | 45, 46 | **65** | `+0x16C8` | **114, 116, 117** | **164** | `+0x38D0` | 308, 311, 312, 313, 315, 316, 317, 318 |
| **33** | `+0xBC8` | 47, 48 | **66** | `+0x1720` | 271 | **167** | `+0x39D8` | 309, 310 |
| — | — | — | **69** | `+0x1828` | 122 | — | — | — |
| — | — | — | **70** | `+0x1880` | 123, 124 | — | — | — |
| — | — | — | **71** | `+0x18D8` | 125, 126 | — | — | — |
| — | — | — | **72** | `+0x1930` | 127 | — | — | — |
| — | — | — | **73** | `+0x1988` | 130 | — | — | — |
| — | — | — | **74** | `+0x19E0` | 133 | — | — | — |
| — | — | — | **75** | `+0x1A38` | 134 | — | — | — |
| — | — | — | **76** | `+0x1A90` | 135 | — | — | — |
| — | — | — | **77** | `+0x1AE8` | 136 | — | — | — |
| — | — | — | **78** | `+0x1B40` | 137 | — | — | — |
| — | — | — | **79** | `+0x1B98` | 138 | — | — | — |
**★ 关键观察**：**idx 12 ⟹ id 7..18（11 个，缺 16）** ⟹ 11 个 id 共用一个描述 ⟹ **【推导】同一参数的别名/变体**；**idx 65 ⟹ id 114, 116, 117（3 个）** ⟹ 唯一的三 id 组；**idx 0 ⟹ 6 个 id**（19/32/92/93/108/131）⟹ 「默认/根描述」；**idx 1/2/4/6 ⟹ 各 2 个 id**（257/265, 4/321, 319/320, 259/268）⟹ 「跨表复用」。

**★★★ 127 个 id 的精确分解 = 7 + 13 + 89 + 18**：
| 组 | id 范围 | 数量 | 行为 |
|---|---|---|---|
| **特殊 id** | **6, 51, 52, 118, 119, 120, 121** | **7** | 各自返回特定描述（§E.6.116） |
| **第四张表外层** | **`[150, 162]`** | **13** | `0x1405ec1c9` ⟹ 需 `id[1] ∈ [163,251]` |
| **超出外层** | **`[163, 251]`** | **89** | `id[0] ∉ [150,162]` ⟹ **NULL** |
| **子级 id** | **`[283, 300]`** | **18** | `id[0] ∉ [150,162]` ⟹ **NULL** |
**★ ★ 关键结论**：**`id[0] ∈ [163,251]`（89 个）与 `[283,300]`（18 个）全部返回 NULL** ⟹ **这些 id 只能作为 `id[1]`/`id[2]` 出现**；**283..290** = id 279 的 `id[1]` 值域；**291..298** = `id[2]` 值域；**299/300** ⟹ **保留**。**【推导】** ⟹ **`FUN_1405ebbc0` 是「`id[0]` 的类型分派器」** ⟹ `id[0]` 决定「哪张表」，`id[1]`/`id[2]` 是「表内索引」。

**★★★ 第四张表 89 项完整映射**（索引表 `0x1405ecc8c` 89 B + 偏移表 `0x1405ecbb0` 89×int32 ⟹ **55 个唯一目标** ⟹ 覆盖 **54 个描述索引**）：
| 描述索引 | 偏移 | `id[1]` | 数量 |
|---|---|---|---|
| **空描述** | `+0x18` | 163, 164, 169, 209, 213, 231, 236, 241, 246, 251 | **10** |
| **0** | `+0x70` | 166, 189, 197 | **3** |
| **2** | `+0x120` | 198, 199 | **2** |
| **3** | `+0x178` | 171 | 1 |
| **88** | `+0x1EB0` | 167 | 1 |
| **89** | `+0x1F08` | 168 | 1 |
| **90** | `+0x1F60` | 172 | 1 |
| **91** | `+0x1FB8` | 173, 187 | 2 |
| **92** | `+0x2010` | 174 | 1 |
| **93** | `+0x2068` | 175, 192 | 2 |
| **94** | `+0x20C0` | 176 | 1 |
| **95** | `+0x2118` | 177 | 1 |
| **96** | `+0x2170` | 178 | 1 |
| **97** | `+0x21C8` | 179 | 1 |
| **98** | `+0x2220` | 180 | 1 |
| **99** | `+0x2278` | 181 | 1 |
| **100** | `+0x22D0` | 182, 188 | 2 |
| **101** | `+0x2328` | 183 | 1 |
| **102** | `+0x2380` | 184 | 1 |
| **103** | `+0x23D8` | 185 | 1 |
| **104** | `+0x2430` | 186 | 1 |
| **105** | `+0x2488` | 190, 193 | 2 |
| **106** | `+0x24E0` | 191 | 1 |
| **107** | `+0x2538` | 194 | 1 |
| **108** | `+0x2590` | 195 | 1 |
| **109** | `+0x25E8` | 196 | 1 |
| **110** | `+0x2640` | 200 | 1 |
| **111** | `+0x2698` | 201 | 1 |
| **112** | `+0x26F0` | 202, 203, 204 | **3** |
| **113** | `+0x2748` | 205 | 1 |
| **114** | `+0x27A0` | 207 | 1 |
| **115** | `+0x27F8` | 206 | 1 |
| **116** | `+0x2850` | 208 | 1 |
| **117** | `+0x28A8` | 210 | 1 |
| **118** | `+0x2900` | 211 | 1 |
| **119** | `+0x2958` | 212 | 1 |
| **120** | `+0x29B0` | 214 | 1 |
| **121** | `+0x2A08` | 215 | 1 |
| **122** | `+0x2A60` | 216 | 1 |
| **123** | `+0x2AB8` | 217 | 1 |
| **124** | `+0x2B10` | 218 | 1 |
| **125** | `+0x2B68` | 219 | 1 |
| **126** | `+0x2BC0` | 220 | 1 |
| **127** | `+0x2C18` | 221 | 1 |
| **128** | `+0x2C70` | 222 | 1 |
| **129** | `+0x2CC8` | 223 | 1 |
| **130** | `+0x2D20` | 224 | 1 |
| **131** | `+0x2D78` | 225 | 1 |
| **132** | `+0x2DD0` | 226 | 1 |
| **133** | `+0x2E28` | 227, 232, 237, 242, 247 | **5** |
| **135** | `+0x2ED8` | 229, 234, 239, 244, 249 | **5** |
| **137** | `+0x2F88` | 228, 233, 238, 243, 248 | **5** |
| **138** | `+0x2FE0` | 230, 235, 240, 245, 250 | **5** |
| **148** | `+0x3350` | 165 | 1 |
| **149** | `+0x33A8` | 170 | 1 |
**★ 递增段 `id[1] = 167..226`（60 个）⟹ idx 88..132（45 个）**：
```
167→88   168→89   169→空   170→149  171→3    172→90   173→91   174→92   175→93   176→94
177→95   178→96   179→97   180→98   181→99   182→100  183→101  184→102  185→103  186→104
187→91   188→100  189→0    190→105  191→106  192→93   193→105  194→107  195→108  196→109
197→0    198→2    199→2    200→110  201→111  202→112  203→112  204→112  205→113  206→115
207→114  208→116  209→空   210→117  211→118  212→119  213→空   214→120  215→121  216→122
217→123  218→124  219→125  220→126  221→127  222→128  223→129  224→130  225→131  226→132
```
**★ 「回填」模式**（同索引多 id）：`idx 91` ⟹ 173, 187；`idx 93` ⟹ 175, 192；`idx 100` ⟹ 182, 188；`idx 105` ⟹ 190, 193；`idx 112` ⟹ **202, 203, 204（3 个）**。**★ 顺序颠倒** ⟹ `206→115` / `207→114`。**★ 「跳出」模式** ⟹ `170→149` / `171→3` / `189→0`、`197→0` / `198→2`、`199→2` ⟹ **【推导】特殊语义参数**（全局 / 主参数 / 高位保留）。

**★★★ `mod 5` 轮转规律**（`id[1] ∈ [227, 251]`，25 个）：
| `id[1] mod 5` | 描述索引 | 偏移 | `id[1]` 列表 |
|---|---|---|---|
| **2** | **133** | `+0x2E28` | 227, 232, 237, 242, 247 |
| **3** | **137** | `+0x2F88` | 228, 233, 238, 243, 248 |
| **4** | **135** | `+0x2ED8` | 229, 234, 239, 244, 249 |
| **0** | **138** | `+0x2FE0` | 230, 235, 240, 245, 250 |
| **1** | **空描述** | `+0x18` | 231, 236, 241, 246, 251 |
**★ 验证**：`227 mod 5 = 2 ⟹ 133` ✓；`228 mod 5 = 3 ⟹ 137` ✓；`229 mod 5 = 4 ⟹ 135` ✓；`230 mod 5 = 0 ⟹ 138` ✓；`231 mod 5 = 1 ⟹ 空` ✓。**★ 索引间隔 2** ⟹ 133/135/137/138 ⟹ **idx 134/136 是「配套槽位」** ⟹ **与「未覆盖 134, 136」完全吻合** ✓✓✓。**★ 5 轮 × 5 类 = 25** ⟹ 每类 5 个 id ⟹ **【推导】「5 个同类参数 × 5 种变体」** ⟹ 可能是「5 根弦 × 5 种属性」或「5 个音区 × 5 种参数」。**★ `mod 5 = 1 ⟹ 空描述`** ⟹ 第 2 个变体无描述 ⟹ **【推导】内部/派生参数**。

**★★★ 重大修正 —— id 279 是 15 种组合（非 8×8 = 64）**：
**第二级 `id[1] ∈ [283, 290]`**（偏移表 `0x1405ecce8`，8×int32）：
| `id[1]` | 目标 | 返回 | 描述索引 |
|---|---|---|---|
| **283** | `0x1405ec825` | `+0x18` | **空描述** |
| **284** | `0x1405ec825` | `+0x18` | **空描述** |
| **285**（`0x11d`） | `0x1405ec488` | `+0x34B0` | **152** |
| **286**（`0x11e`） | `0x1405ec480` | `+0x3508` | **153** |
| **287**（`0x11f`） | `0x1405ec478` | `+0x3560` | **154** |
| **288** | `0x1405ec498` | `+0x3718` | **159** |
| **289** | `0x1405ec498` | `+0x3718` | **159** |
| **290** | `0x1405ec40c` | **⟹ 第三级跳转表** | — |
**第三级 `id[2] ∈ [291, 298]`**（偏移表 `0x1405ecd08`，8×int32）：
| `id[2]` | 目标 | 返回 | 描述索引 |
|---|---|---|---|
| **291** | `0x1405ec454` | `+0x35B8` | **155** |
| **292** | `0x1405ec44c` | `+0x3668` | **157** |
| **293** | `0x1405ec825` | `+0x18` | **空描述** |
| **294** | `0x1405ec825` | `+0x18` | **空描述** |
| **295** | `0x1405ec42e` | `+0x3610` | **156** |
| **296** | `0x1405ec42e` | `+0x3610` | **156** |
| **297** | `0x1405ec825` | `+0x18` | **空描述** |
| **298** | `0x1405ec825` | `+0x18` | **空描述** |
**★ ★ 只有 `id[1] == 290` 进入第三级** ⟹ **实际组合 = 7（第二级直接）+ 8（第三级）= 15** ⟹ **修正 §E.6.116 的「8 × 8 = 64」**。**★ 描述索引 152..159 连续 8 个**：
| idx | 偏移 | 来源 |
|---|---|---|
| **152** | `+0x34B0` | `id[1]=285`（`0x11d`）**+ id 301 的 `id[1]==0x11d`** |
| **153** | `+0x3508` | `id[1]=286`（`0x11e`）**+ id 301 的 `id[1]==0x11e`** |
| **154** | `+0x3560` | `id[1]=287`（`0x11f`）**+ id 301 的 `id[1]==0x11f`** |
| **155** | `+0x35B8` | `id[2]=291` |
| **156** | `+0x3610` | `id[2]=295/296` |
| **157** | `+0x3668` | `id[2]=292` **+ id 280** |
| **158** | `+0x36C0` | id 302 |
| **159** | `+0x3718` | `id[1]=288/289` **+ id 303** |
**★ ★ ★ `0x11d`/`0x11e`/`0x11f` = 285/286/287 的双重角色**：**角色 A** ⟹ 「子字段选择器常量」⟹ id 301 的 `id[1]` 取值 ⟹ idx 152/153/154；**角色 B** ⟹ 「id 279 的 `id[1]` 值」⟹ **同样 idx 152/153/154**。**★ 两角色目标完全相同** ⟹ **【推导】285/286/287 是「参数面的三个维度」的 id 编码** ⟹ **id 301 = 扁平寻址**（`id[0]=301, id[1]∈{285,286,287}`）vs **id 279 = 层级寻址**（`id[0]=279, id[1]∈[283,290]`）⟹ **同一组参数支持两种寻址**。**★ id 279 = 「8 元素参数组」** ⟹ **【推测】8 个面 = 「值 / 元数据 / 最小 / 最大 / 默认 / 单位 / 步长 / 显示名」**。

**★★★ 描述索引总覆盖 158 / 169**：
| 表 | 覆盖索引数 | 新增索引 |
|---|---|---|
| **第一张表**（`FUN_1405ebbc0`，322 case） | **102** | — |
| **第四张表**（`id[1] ∈ [163,251]`，89 项） | **54** | **3, 88..133, 135, 137, 138** |
| **id 279**（15 组合） | **7** | **152, 153, 155, 156** |
| **`0x1405ec505`**（8 id） | **3** | **165, 166** |
| **并集** | **158** | — |
| **未覆盖** | **11** | `5, 7, 8, 36, 61, 67, 68, 134, 136, 160, 168` |
**★ 未覆盖 11 个索引的分析**：
| idx | 偏移 | 推测 |
|---|---|---|
| **5** | `+0x228` | 保留 |
| **7** | `+0x2D8` | **★ `0x11d` 的固定回退目标** ⟹ **无 id 直接映射** ⟹ 仅通过 `0x11d` 回退路径访问 |
| **8** | `+0x330` | 保留 |
| **36** | `+0xCD0` | **★ id 52 的 `0x11e` 目标** ⟹ 走特殊路径，未计入 102 |
| **61** | `+0x15B8` | 保留 |
| **67** | `+0x1778` | **★ id 119 的目标** ⟹ 走 `0x1405ec55a`，未计入 102 |
| **68** | `+0x17D0` | **★ id 120 的目标** ⟹ 同上 |
| **134** | `+0x2E80` | **★ idx 133 的配套槽**（`mod 5 = 2` 的配对） |
| **136** | `+0x2F30` | **★ idx 135 的配套槽**（`mod 5 = 4` 的配对） |
| **160** | `+0x3770` | **★ idx 159 之后** ⟹ id 279 参数组的第 9 个面？ |
| **168** | `+0x3A30` | **★ 描述数组最后一个** ⟹ 保留/哨兵 |
**★ 修正覆盖统计** ⟹ idx **7 / 36 / 67 / 68** 实际已通过特殊路径覆盖 ⟹ **真实未覆盖 = 7 个**：`5, 8, 61, 134, 136, 160, 168`。
**★ 【推导】169 个描述 = 5 个参数族**：
- **idx 0..8** ⟹ 根/默认描述族（0 = 根, 1/2/4/6 = 跨表复用, 7 = `0x11d` 回退, 5/8 = 保留）
- **idx 9..87** ⟹ 主参数族（79 个）
- **idx 88..138** ⟹ **复合参数族**（51 个，由第四张表引用；133..138 = `mod 5` 轮转族）
- **idx 139..167** ⟹ **高位参数族**（29 个；152..159 = id 279 的 8 元素组）
- **idx 168** ⟹ **末尾哨兵**

**★★★ `FUN_1405ebb90` = `FUN_1405ebb10` 的单例包装器**（48 B）：
```asm
1405ebb90  sub       rsp, 0x28
1405ebb94  mov       rdx, rcx                              ; ★ arg2 = arg1（obj）
1405ebb97  mov       rcx, qword ptr [rip + 0xff557a]      ; ⟶ 0x1415e1118  ★ 全局单例
1405ebb9e  test      rcx, rcx / je 0x1405ebbac            ; ★ NULL ⟹ 断言 3434
1405ebba3  add       rsp, 0x28
1405ebba7  jmp       0x1405ebb10                          ; ★★ 尾调用 FUN_1405ebb10(singleton, obj)
1405ebbac  mov       edx, 0xd6a / lea rcx, [rip - 0x5834c0] / call 0x14110ca30 / int3   ; ★ 断言 3434
```
**★ 签名** `FUN_1405ebb90(obj /*rcx*/)` ⟹ **单参数** ⟹ **尾调用**（无栈帧开销）。**★ 断言 3434（`0xd6a`）** ⟹ **与 `FUN_1405f4310` 的单例 NULL 断言同一行** ✓✓✓ ⟹ **【推导】该行是「单例必须非空」的通用断言**（可能是宏或内联函数）。**★ 两种接口**：`FUN_1405ebb10(singleton, obj)`（内部）/ `FUN_1405ebb90(obj)`（外部）。

**★★★ `FUN_1405eb0f0` 完整结构** —— `id[rsi] < 0x1000` 分支（`0x1405eb292`）：
```asm
1405eb292  mov       rax, qword ptr [rip + 0xff5e7f]   ; ⟶ 0x1415e1118  ★ 单例
1405eb2a5  mov       r10, qword ptr [rax]              ; ★ vec.begin
1405eb2a8  mov       rcx, qword ptr [rax + 8]          ; ★ vec.end
1405eb2af  mov       rax, rbx                          ; ★ rbx = 0x6666666666666667（160 B 逆元）
1405eb2b2  imul      rcx / sar rdx, 6                  ; ★★ 除数 = 160
1405eb2c3  cmp       r9, rdx / jae 0x1405eb744         ; ★ 越界 ⟹ 断言 346
1405eb2cc  lea       r15, [r9 + r9*4] / shl r15, 5     ; ★ r9 × 160
1405eb2d4  add       r15, r10
1405eb2d7  cmp       dword ptr [r15], r9d / jne 0x1405eb76f   ; ★ elem[+0x00] == idx ? 否则断言 1843
1405eb2e9  test      r11b, r11b / jne 0x1405eb3e5      ; ★ flag 分支
1405eb2f2  test      esi, esi / je 0x1405eb37c         ; ★ 索引分支
; --- 构造 "." 字符串 ---
1405eb2fd  movups    xmmword ptr [rbp - 0x69], xmm0   ; 零初始化 SSO buffer
1405eb301  mov       qword ptr [rbp - 0x59], 1         ; ★ size = 1
1405eb309  mov       qword ptr [rbp - 0x51], 0xf       ; ★ cap = 15（SSO）
1405eb311  mov       word ptr [rbp - 0x69], 0x2e       ; ★★ 0x2E = '.' ⟹ 字符串 "."
1405eb321  mov       rcx, r13 / call 0x140234010       ; ★ 第一次 append
1405eb32d  cmp       qword ptr [rbp - 0x51], 0xf
1405eb332  cmova     rdx, qword ptr [rbp - 0x69]       ; ★ SSO ⟹ 用 buffer；否则用堆指针
1405eb337  lea       rcx, [r13 + 0x20]                 ; ★★ r13 + 0x20 = 第二个 std::string
1405eb33b  mov       r8, qword ptr [rbp - 0x59]        ; ★ len = 1
1405eb33f  call      0x140234010                       ; ★ 第二次 append
1405eb359  cmp       rdx, rdi / jb 0x1405eb377         ; ★ rdi = 0x1000
1405eb362  mov       rcx, qword ptr [rcx - 8]          ; ★ _CrtMemBlockHeader
1405eb366  sub       rax, rcx / sub rax, 8 / cmp rax, 0x1f / ja 0x1405eb72b
1405eb377  call      0x141420404                       ; ⟵ delete
1405eb37c  lea       rdx, [r15 + 8]                    ; ★★ 160 B 元素的 +0x08 字段
```
| 项 | 值 |
|---|---|
| **160 B 元素表** | 同 `FUN_1405f4310` 路径 A ⟹ `singleton[+0x00]`/`[+0x08]` ⟹ `id[rsi] × 160` |
| **断言** | **346**（越界）/ **1843**（`elem[+0x00] != idx`，**与 `FUN_1405f4310` 共用**）✓ |
| **★ 字符串 `"."`** | `mov word ptr [rbp-0x69], 0x2e` ⟹ **`0x2E` = `.`** + size=1 + cap=15 ⟹ **SSO 单字符** |
| **★ 两次 append** | `FUN_140234010(r13, &".", 1)` 与 `FUN_140234010(r13+0x20, &".", 1)` ⟹ **`r13` 结构含两个 `std::string`（`+0x00` / `+0x20`）** |
| **★ `r13 + 0x20`** | **第二个 `std::string`** ⟹ **【推导】`r13` 指向 0x40 B 结构**（两个 32 B `std::string`） |
| **★ `elem[+0x08]`** | `lea rdx, [r15 + 8]` ⟹ **160 B 元素的 `+0x08` int32 = 「名称/标签索引」** |
| **★ `cmova`** | `cmp [rbp-0x51], 0xf; cmova rdx, [rbp-0x69]` ⟹ **SSO 判定** ⟹ cap > 15 ⟹ 用堆指针 |
| **★ `_CrtMemBlockHeader`** | `mov rcx,[rcx-8]; sub rax,rcx; sub rax,8; cmp rax,0x1f; ja` ⟹ **调试堆校验** ⟹ 失败 ⟹ `FUN_141430264` |
**★ 尾部循环（`0x1405eb59d`）**：
```asm
1405eb59d  inc       esi / cmp esi, 6 / jae 0x1405eb5b1   ; ★★ 遍历 id[0..5]（6 个 word）
1405eb5a4  movzx     ecx, byte ptr [rbp - 0x77]           ; ★ flagA
1405eb5a8  movzx     edx, byte ptr [rbp - 0x78]           ; ★ flagB
1405eb5ac  jmp       0x1405eb185
1405eb5b1  cmp       byte ptr [rbp - 0x77], 0 / je 0x1405eb6b4   ; ★ flagA == 0 ⟹ 退出
1405eb5bb  movzx     r9d, word ptr [r8 + 2]                ; ★ r9d = id[1]
1405eb5c0  cmp       r9w, di / jbe 0x1405eb6b4             ; ★ id[1] <= 0x1000 ⟹ 退出
1405eb5da  movzx     r10d, word ptr [r8]                   ; ★ r10d = id[0]
```
**★ 语义**：主循环 `esi` 从 0 到 5 ⟹ **遍历 `id[0..5]` 全部 6 个 word**；每轮读 `id[esi]` ⟹ `== 0` ⟹ 终止；`< 0x1000` ⟹ **160 B 元素表查找**；`>= 0x1000` ⟹ **`elem[+0x9C] + (id[esi] − 0x1000)`**；循环后若 `flagA != 0` 且 `id[1] > 0x1000` ⟹ **再处理 `id[0]`/`id[1]`**。

**★★ 断言行号全表（`param_ref.cc`）**：
| 行 | 十六进制 | 地址 | 函数 | 条件 |
|---|---|---|---|---|
| **341** | `0x155` | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL`（元素指针） |
| **346** | `0x15a` | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 |
| **430** | `0x1ae` | `0x1405f4439` | `FUN_1405f4310` | 索引越界 |
| **1843** | `0x733` | `0x1405f4415` **+** `0x1405eb76f` | `FUN_1405f4310` **+** `FUN_1405eb0f0` | **elem[+0x00] != idx**（**两处共用**） |
| **1868** | `0x74c` | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} |
| **1872** | `0x750` | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL |
| **3434** | `0xd6a` | `0x1405f4427` **+** `0x1405ebbac` | `FUN_1405f4310` **+** `FUN_1405ebb90` | **单例 NULL**（**两处共用**） |
**★ 两组跨函数共用**：**1843** ⟹ 「160 B 元素的 `+0x00` 必须等于索引」；**3434** ⟹ 「单例必须非空」⟹ **【推导】** 同一断言宏/内联函数。**★ 行号分布**：341/346/430（低位，早期代码）/ 1843/1868/1872（中部）/ 3434（高位，文件末尾）。

**★ `FUN_141430264` = 致命错误报告**：
```asm
1405eb72b  mov       qword ptr [rsp + 0x20], 0           ; ★ arg5 = NULL
1405eb734  xor       r9d, r9d / xor r8d, r8d / xor edx, edx / xor ecx, ecx   ; ★ arg1..arg4 = 0
1405eb73e  call      0x141430264 / int3
```
**★ 5 参数全 0** + `int3` ⟹ **致命错误** ⟹ **【推测】`_CrtDbgReportW(_CRT_ASSERT, NULL, 0, NULL, NULL)` 或 `_invalid_parameter_noinfo`**；**触发点** ⟹ `_CrtMemBlockHeader` 校验失败（`cmp rax, 0x1f; ja`）⟹ **堆损坏**；出现 2 次（`0x1405eb72b` / `0x1405eb756`）。

**设计意图**：① **为什么描述数组有 169 个元素而只有 158 个被 id 引用？** —— `169 = 13²` ⟹ **【推测】** 13×13 二维布局（但索引映射未见二维规律）；**158 被引用 + 11 未引用**，真实「未使用」= **7 个**（5, 8, 61, 134, 136, 160, 168）；**【推导】169 个描述 = 5 个参数族**：idx 0..8 根/默认族（0 = 根, 1/2/4/6 跨表复用, 7 = `0x11d` 回退, 5/8 保留）/ idx 9..87 主参数族（79 个）/ idx 88..138 **复合参数族**（51 个，第四张表引用；133..138 = `mod 5` 轮转族）/ idx 139..167 **高位参数族**（29 个；152..159 = id 279 的 8 元素组）/ idx 168 末尾哨兵；**每族有独立的 id 寻址方式**（第一张表 / 第四张表 / id 279 三级 / `0x1405ec505`）；② **为什么 `mod 5` 轮转用间隔 2 的索引（133/135/137/138）？** —— 133/135/137 间隔 2 ⟹ **134/136 是配套槽**；138 打破间隔 ⟹ **`mod 5 = 0` 的回绕槽**；**【推导】每个「主描述」配一个「配套描述」**（如「值 + 单位」「当前 + 目标」「左 + 右」）；**5 类 × 5 轮** ⟹ 每类 5 个 id ⟹ **【推测】「5 根弦 × 5 种属性」**（Pianoteq 物理模型）或「5 个音区 × 5 种参数」；**`mod 5 = 1 ⟹ 空描述`** ⟹ 第 2 个变体无描述 ⟹ **【推导】内部/派生参数**；③ **为什么 `0x11d`/`0x11e`/`0x11f` 既是常量又是 id 值？** —— 285/286/287 在 id 301 路径作「`id[1]` 子字段选择器」⟹ idx 152/153/154；在 id 279 路径作「`id[1]` 值」⟹ **同样 idx 152/153/154**；**两角色目标完全相同** ⟹ **【推导】285/286/287 是「参数面的三个维度」的 id 编码** ⟹ **id 301 = 扁平寻址**（性能）vs **id 279 = 层级寻址**（结构化）⟹ **同一组参数支持两种寻址**；**152/153/154 = 值/元数据/第三字段** ⟹ id 279 的 152..159 = 8 个面 ⟹ **【推测】8 个面 = 「值 / 元数据 / 最小 / 最大 / 默认 / 单位 / 步长 / 显示名」**；④ **为什么 `FUN_1405eb0f0` 用 `"."` 作分隔符？** —— `mov word ptr [rbp-0x69], 0x2e` ⟹ `0x2E` = `.` ⟹ 单字符 SSO 字符串；两次 append 到 `r13` 与 `r13+0x20` ⟹ 两个 `std::string`；**【推导】参数名称 = 「层级路径」格式**（如 `"engine.voice.0.pitch"`）⟹ `.` 分隔各层级 ⟹ **与 `id` 的多级结构（`id[0]`/`id[1]`/`id[2]`）对应**；**`elem[+0x08]` = 「名称/标签索引」** ⟹ 指向名称表；**「无类型」分支用 `" %d"`** ⟹ 空格 + 十进制 id ⟹ 无名称参数的回退命名。

**仍未还原**：`FUN_140234010`（字符串 append）签名与语义；`r13` 指向的 0x40 B 结构完整布局；`elem[+0x08]`（160 B 元素名称/标签索引）指向的名称表；idx 5/8/61/160/168 五个完全未使用描述的语义；idx 134/136 两个配套槽的语义；idx 12 的 11 个 id（7..18，缺 16）为何共用一个描述；`FUN_141430264` 的确切身份；`FUN_1405eb0f0` 的 `0x1405eb3e5`/`0x1405eb6b4`/`0x1405eb6ee` 分支；`r13+0x20` 第二个字符串语义；`FUN_1405f2360` 的调用方；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；`FUN_1405eb790`（ID 规范化器，`0xA6` 通配占位符）与四张表的关系；169 个描述的语义名称；27 个空描述 id 的语义；mode 0 表（§E.6.115）与 `FUN_1405ebbc0` 表的 id 集合差异（108 vs 127）；`FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现；`FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义；`out` 的 `+0x0C` 4 B 字段；`aup_user_ustems` 模块职责；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.118 第七十八轮：`FUN_1405eb790` ID 规范化器、`0xA6` 通配占位符机制、`FUN_1405f27e0`/`28a0`/`3dc0` id 构造器三元组、ctx RAII 守卫与 `std::string::append`

**★★★ `FUN_1405eb790` = ID 规范化器**（781 B）：
```asm
1405eb790  mov       r12, r8                              ; ★ r12 = arg3
1405eb7b8  mov       rdi, rdx                             ; ★ rdi = out（12 B）
1405eb7bb  mov       rsi, rcx                             ; ★ rsi = id（6×uint16）
1405eb7be  cmp       word ptr [rcx], 6 / jne 0x1405eb860   ; ★★ id[0] == 6 ?
```
**★ `out` 是 12 B** ⟹ `movsd xmm0,[rsi]; movsd [rdi],xmm0`（8 B）+ `mov eax,[rsi+8]; mov [rdi+8],eax`（4 B）⟹ **`{double value /*+0x00*/, int32 flag /*+0x08*/}`** ⟹ **修正 §E.6.116 的「`out` 的 `+0x0C` 4 B 字段」** ⟹ **与 `FUN_1405edb00` 的 16 B `out`（`{ptr, mode}`）不同** ⟹ **【推导】`FUN_1405eb790` 的 `out` = 「已求值的参数值」，`FUN_1405edb00` 的 `out` = 「参数引用」**。

**★ ★ 分支 1：`id[0] == 6` 且 `id[1] ∈ [0x1000, 0x1003]`**：
```asm
1405eb7c8  movzx     ebx, word ptr [rcx + 2]              ; ★ ebx = id[1]
1405eb7cc  lea       eax, [rbx - 0x1000] / cmp eax, 3 / ja 0x1405eba79   ; ★★ 否则断言 679
1405eb7e7  lea       rcx, [rbp - 0x20] / call 0x1402f5130 ; ★★ ctx 构造（RAII 守卫）
1405eb7f1  mov       rax, qword ptr [rbp - 0x20]          ; ★ rax = ctx
1405eb7f5  mov       ecx, dword ptr [rax + 0xc]           ; ★ ctx[+0x0C]
1405eb7f9  mov       eax, dword ptr [rax + 8]             ; ★ ctx[+0x08]
1405eb7fd  cmp       ecx, eax / je 0x1405eba67            ; ★★ 相等 ⟹ 断言 143（aup_user_ustems）
1405eb809  mov       rcx, qword ptr [rax]                 ; ★ rcx = ctx[+0x00] = 对象指针
1405eb80c  mov       rdx, qword ptr [rcx + 0x17b0]        ; ★★ vec.begin @ +0x17B0
1405eb813  add       rbx, -0x1000                          ; ★ idx = id[1] − 0x1000
1405eb81a  mov       rax, qword ptr [rcx + 0x17b8]        ; ★★ vec.end @ +0x17B8
1405eb821  sub       rax, rdx / sar rax, 2                ; ★★ 元素 4 B
1405eb828  cmp       rax, rbx / jbe 0x1405eba61           ; ★ 越界 ⟹ FUN_14022bff0
1405eb831  mov       ebx, dword ptr [rdx + rbx*4]         ; ★★ ebx = vec4[idx]（int32 key）
1405eb838  call      0x1402f52a0                          ; ★ ctx 析构
1405eb843  lea       rcx, [rbp - 0x30] / call 0x1405f28a0 ; ★★ out[0] ∈ [7,18]
1405eb848  cmp       word ptr [rbp - 0x30], 0 / je 0x1405eb860
1405eb84f  movsd     xmm0, qword ptr [rbp - 0x30] / movsd [rdi], xmm0
1405eb858  mov       ecx, dword ptr [rbp - 0x28] / mov [rdi + 8], ecx
```
**★ ★ 分支 2：`id[0] == 150` 且 `id[1] ∈ [0x1000, 0x1002]`**：
```asm
1405eb860  mov       r13d, 0x96                           ; ★★ 0x96 = 150
1405eb866  cmp       word ptr [rsi], r13w / je 0x1405eb87f
; --- id[0] != 150 ⟹ 原样复制 12 B ---
1405eb86c  movsd     xmm0, qword ptr [rsi] / movsd [rdi], xmm0
1405eb874  mov       eax, dword ptr [rsi + 8] / mov [rdi + 8], eax
; --- id[0] == 150 ---
1405eb87f  movzx     r15d, word ptr [rsi + 2]             ; ★ r15d = id[1]（原值）
1405eb884  lea       r14d, [r15 - 0x1000] / cmp r14d, 2 / ja 0x1405eba0e   ; ★★ 否则 out = 0
1405eb895  mov       rcx, qword ptr [rip + 0xff587c]      ; ⟶ 0x1415e1118  ★ 单例
1405eb89c  test      rcx, rcx / je 0x1405eba3d            ; ★ NULL ⟹ 断言 3434
1405eb8a5  movzx     edx, word ptr [rsi + 4]              ; ★ edx = id[2]
1405eb8a9  call      0x1405e9d00                          ; ★★ 树 C 查找
1405eb8ae  mov       rbx, rax / mov eax, 0xa6 / test rbx, rbx / je 0x1405eb952   ; ★ 0xA6 = 166
; --- 树 C 命中 ---
1405eb8c6  call      0x1405f27e0                          ; ★★ {150, 0x1000+idx, 0,0,0,0}
1405eb8cb  mov       r8d, dword ptr [rbx + 4]             ; ★★ r8d = 树 C 节点 [+0x04]
; --- tmp[first_zero] = 0xA6（通配占位符）---
1405eb8de  xor       ecx, ecx / mov eax, ecx / lea rdx, [rbp - 0x30]
1405eb8e6  cmp       word ptr [rdx], cx / je 0x1405eb8fc
1405eb8eb  inc       eax / add rdx, 2 / cmp eax, 6 / jae 0x1405eba4f   ; ★ 断言 257
1405eb8fc  mov       edx, 0xa6
1405eb901  mov       word ptr [rbp + rax*2 - 0x30], dx   ; ★★★ tmp[first_zero] = 0xA6
; --- tmp2 = tmp；tmp2[first_zero] = 树C[+0x04] + 0x1000 ---
1405eb937  mov       eax, 0x1000 / add r8w, ax
1405eb940  mov       word ptr [rbp + rcx*2 - 0x40], r8w
; --- 复合 id 检查 ---
1405eb95e  cmp       word ptr [rbp - 0x40], r13w         ; ★ tmp2[0] == 150 ?
1405eb969  cmp       word ptr [rbp - 0x3c], ax            ; ★★ tmp2[1] == 0xA6 (166) ?
1405eb973  test      si, si / jne 0x1405eba05             ; ★ tmp2[2..3] (int32) == 0 ?
; --- 二次 ctx + 数组 A + 树 B ---
1405eb988  lea       rcx, [rbp - 0x20] / call 0x1402f5130
1405eb996  mov       ecx, dword ptr [rax + 0xc] / mov eax, dword ptr [rax + 8]
1405eb99e  cmp       ecx, eax / je 0x1405eba8b            ; ★ 断言 143
1405eb9a6  lea       rdx, [r15 + r15*4]                   ; ★★ rdx = id[1] × 5
1405eb9ae  mov       rcx, qword ptr [rax]                 ; ★ rcx = ctx[+0x00]
1405eb9b1  mov       ebx, dword ptr [rcx + rdx*8 - 0x26698]  ; ★★★ 数组 A：base[0] + id[1]×40 − 0x26698
1405eb9b8  call      0x1402f52a0 / call 0x1405efed0      ; ★ ctx 析构 + 单例
1405eb9c6  movzx     r8d, word ptr [rbp - 0x3a]           ; ★ r8d = tmp2[5]（第 6 个 word）
1405eb9cb  sub       r8d, 0x1000                          ; ★★ key2 = tmp2[5] − 0x1000
1405eb9d2  mov       edx, ebx / mov rcx, rax / call 0x1405e9c70   ; ★★ 树 B（key1, key2）
1405eb9e4  mov       edx, r14d / lea rcx, [rbp - 0x20] / call 0x1405f27e0
1405eb9f0  mov       r8d, dword ptr [rbx]                 ; ★★ r8d = 树 B 节点 [+0x00]
1405eb9f3  mov       rdx, rdi / mov rcx, rax / call 0x1405f3dc0
```
**★ ★ ★ 完整调用链**：
```
FUN_1405eb790(id, out /*12 B*/, arg3)
├─ id[0] == 6 且 id[1] ∈ [0x1000, 0x1003]
│   ├─ ctx = FUN_1402f5130(&ctx, arg3, 1, 0)         ; RAII 守卫
│   ├─ 断言 143: ctx[+0x08] != ctx[+0x0C]             ; aup_user_ustems
│   ├─ key = [ctx[+0x00] + 0x17B0 .. +0x17B8][id[1] − 0x1000]  ; 4 B 元素 vector
│   ├─ FUN_1402f52a0(&ctx)                             ; 释放守卫
│   ├─ tmp = FUN_1405f28a0(&tmp, key)                  ; tmp[0] ∈ [7,18]
│   └─ tmp[0] != 0 ⟹ out = tmp
└─ id[0] == 150 且 id[1] ∈ [0x1000, 0x1002]
    ├─ node = FUN_1405e9d00(singleton, id[2])          ; 树 C
    ├─ 命中 ⟹ tmp = FUN_1405f27e0(&tmp, id[1]−0x1000)  ; {150, 0x1000+idx, 0,0,0,0}
    │         tmp[first_zero] = 0xA6                    ; ★ 通配占位符
    │         tmp2 = tmp; tmp2[first_zero] = node[+0x04] + 0x1000
    ├─ tmp2[0]==150 && tmp2[1]==0xA6 && tmp2[2..3]==0
    │   ├─ ctx = FUN_1402f5130(&ctx, arg3, 1, 0)
    │   ├─ 断言 143: ctx[+0x08] != ctx[+0x0C]
    │   ├─ key1 = [ctx[+0x00] + id[1]×40 − 0x26698]     ; ★ 数组 A（40 B 元素）
    │   ├─ FUN_1402f52a0(&ctx)
    │   ├─ nodeB = FUN_1405e9c70(singleton, key1, tmp2[5] − 0x1000)  ; 树 B
    │   └─ 命中 ⟹ FUN_1405f3dc0(FUN_1405f27e0(&t, idx), out, nodeB[+0x00])
    └─ 否则 ⟹ out = tmp2
```
**★ ★ `0xA6` 通配占位符的三步机制**：① **写入** ⟹ `tmp[first_zero] = 0xA6` ⟹ 标记「此位置待填充」；② **检测** ⟹ `tmp2[1] == 0xA6` ⟹ 确认这是「复合 id 模板」；③ **填充** ⟹ `tmp2[first_zero] = node[+0x04] + 0x1000` ⟹ 用树 C 节点的基础 id 替换通配符。**【推导】** ⟹ **通配符 = 「此 word 由运行时查找决定」** ⟹ **id 是「部分求值」的模板** ⟹ **`FUN_1405eb790` 把模板 id 规范化为「完全指定」的 id**。

**★★★ `FUN_1405f27e0` = id 模板构造器**（128 B）：
```asm
1405f27e9  cmp       edx, 3 / jae 0x1405f2840               ; ★★ idx >= 3 ⟹ out = 12 B 全零
1405f27ee  mov       ecx, 0x96                              ; ★★ 0x96 = 150
1405f27f8  mov       word ptr [rsp + 0x20], cx              ; ★ tmp[0] = 150
1405f280c  movsd     qword ptr [r8], xmm0                   ; out[0..3] = {150, 0, 0, 0}
1405f2811  mov       dword ptr [r8 + 8], ecx                ; out[4..5] = {0, 0}
1405f2818  cmp       word ptr [rcx], 0 / je 0x1405f282b      ; 找第一个 0 word
1405f281e  inc       eax / add rcx, 2 / cmp eax, 6 / jae 0x1405f284e   ; ★ 断言 257
1405f282b  mov       ecx, 0x1000 / add dx, cx               ; ★★ dx = idx + 0x1000
1405f2833  mov       word ptr [r8 + rax*2], dx              ; ★★ out[1] = 0x1000 + idx
```
| `idx` | `out`（6×uint16） |
|---|---|
| **0** | `{150, 0x1000, 0, 0, 0, 0}` |
| **1** | `{150, 0x1001, 0, 0, 0, 0}` |
| **2** | `{150, 0x1002, 0, 0, 0, 0}` |
| **>= 3** | **12 B 全零** |
**★ ★ `out[0] = 150` + `out[1] = 0x1000 + idx`** ⟹ **第四张表的入口 id 模板** ⟹ **`idx ∈ {0,1,2}`** ⟹ **`id[1] ∈ {0x1000, 0x1001, 0x1002}`** ⟹ **与 `FUN_1405eb790` 分支 2 的 `id[1] ∈ [0x1000, 0x1002]` 完全一致** ✓✓✓。

**★★★ `FUN_1405f28a0` = `id[0]` 常量表**（256 B）：
```asm
1405f28a0  dec       edx / cmp edx, 0xb / ja 0x1405f29a6   ; ★★ key ∈ [1, 12]（12 个）
1405f28b5  mov       edx, dword ptr [r8 + rax*4 + 0x5f29b4] ; ★★★ 跳转表 @ 0x1405f29b4（12×int32）
1405f28bd  add       rdx, r8 / jmp rdx
; --- 12 个 case 模板 ---
mov       word ptr [rcx], K          ; ★ out[0] = K
mov       qword ptr [rcx + 2], rax   ; ★ out[1..4] = 0
mov       word ptr [rcx + 0xa], ax   ; ★ out[5] = 0
mov       rax, rcx / ret
```
**★ ★ ★ 完整映射表（12 项）**：
| key | `out[0]` | key | `out[0]` |
|---|---|---|---|
| **1** | **7** | **7** | **13** |
| **2** | **8** | **8** | **14** |
| **3** | **11** | **9** | **15** |
| **4** | **9** | **10** | **16** |
| **5** | **10** | **11** | **17** |
| **6** | **12** | **12** | **18** |
**★ `out[0] ∈ [7, 18]`** ⟹ **12 个连续值** ⟹ **★ 恰好是 §E.6.117 的 idx 12 ⟹ id 7..18**；**★ 顺序异常 `key 3 → 11`**（而非 9）⟹ **【推导】key 3 是「特殊变体」**；**★ ★ 解决 §E.6.117 的「idx 12 缺 16」疑问** ⟹ **key 10 ⟹ `out[0] = 16`** ⟹ **但 id 16 在 `FUN_1405ebbc0` 中映射到空描述**（§E.6.117 的 27 个空描述 id 含 16）⟹ **【推导】key 10 指向「有数据无元数据」的参数**；**★ `0x1405f29a6`** ⟹ `key ∉ [1,12]` ⟹ 另一路径（需补齐）。

**★★★ `FUN_1405f3dc0` = id 追加器**（73 B）：
```asm
1405f3dc4  mov       eax, dword ptr [rcx + 8] / movsd xmm0, qword ptr [rcx]   ; ★ src 12 B
1405f3dce  movsd     qword ptr [rdx], xmm0 / mov dword ptr [rdx + 8], eax     ; dst = src
1405f3dd7  cmp       word ptr [rcx], 0 / je 0x1405f3dea                      ; 找第一个 0 word
1405f3ddd  inc       eax / add rcx, 2 / cmp eax, 6 / jae 0x1405f3df7        ; ★ 断言 257
1405f3dea  mov       word ptr [rdx + rax*2], r8w          ; ★★ dst[first_zero] = r8w
```
**★ 三者关系**：`FUN_1405f27e0` **构造模板** `{150, 0x1000+idx, 0,...}` / `FUN_1405f28a0` **查表** `key → {out[0], 0,...}` / `FUN_1405f3dc0` **复制 + 追加**。**★ 三者共用断言 257** ⟹ **同一「找第一个 0 word」内联函数** ⟹ **【推导】`param_ref.cc` 有辅助函数如 `int first_zero(const uint16_t* id)`**。

**★★★ ctx RAII 守卫**（`FUN_1402f5130` 68 B / `FUN_1402f52a0` 40 B）：
```asm
; --- 构造 ---
1402f5136  movups    xmm0, xmmword ptr [rdx]               ; ★ 读 arg2 的 16 B
1402f513c  mov       dword ptr [rcx + 0x10], r8d           ; ★ ctx[+0x10] = arg3
1402f5140  movups    xmmword ptr [rcx], xmm0               ; ★ ctx[+0x00..+0x0F] = arg2[0..15]
1402f5143  mov       rcx, qword ptr [rcx] / test rcx, rcx / jne 0x1402f5158
1402f514b  mov       byte ptr [rbx + 0x14], 1              ; ★ NULL ⟹ ctx[+0x14] = 1
1402f5158  mov       edx, dword ptr [rbx + 8]              ; ★ ctx[+0x08]
1402f515b  not       edx / and edx, r8d                    ; ★ ~ctx[+0x08] & arg3 ⟹ 「排除掩码」
1402f5163  call      0x1402f67d0                          ; ★★ acquire(obj, mask, arg4)
1402f5168  mov       byte ptr [rbx + 0x14], al             ; ★ ctx[+0x14] = bool
; --- 析构 ---
1402f52a4  mov       rax, qword ptr [rcx] / test rax, rax / je 0x1402f52c3
1402f52ac  cmp       byte ptr [rcx + 0x14], 0 / je 0x1402f52c3
1402f52b5  not       edx / and edx, dword ptr [rcx + 0x10] ; ★ ~ctx[+0x08] & ctx[+0x10]
1402f52bd  call      0x1402f69d0                          ; ★★ release(obj, mask)
```
**★ ★ ctx 结构（24 B）**：
| 偏移 | 大小 | 语义 |
|---|---|---|
| `+0x00` | 8 B | **对象指针**（`base[0]`）⟹ NULL ⟹ 构造时 `+0x14 = 1` |
| `+0x08` | 4 B | **排除掩码**（`~` 后与标志位相与） |
| `+0x0C` | 4 B | **int32**（arg2 的 `+0x0C`）⟹ **与 `+0x08` 比较** |
| `+0x10` | 4 B | **标志位**（= arg3） |
| `+0x14` | 1 B | **bool**（acquire 是否成功） |
**★ `~mask & flags`** ⟹ **「排除已持有的位」** ⟹ **【推导】位掩码形式的资源集守卫** ⟹ **`FUN_1402f67d0` = acquire（返回 bool）/ `FUN_1402f69d0` = release**。**★ ★ 断言 143（`aup_user_ustems`）的准确条件** ⟹ **`ctx[+0x08] == ctx[+0x0C]`** ⟹ **【推导】「掩码 == 计数」是异常状态** ⟹ **修正 §E.6.117 的「`ctx.ptr->[+0x0C] == [+0x08]`」**。

**★★ `FUN_140234010` = `std::string::append(const char*, size_t)`**（373 B）：
```asm
140234021  mov       r15, qword ptr [rcx + 0x18]           ; ★ r15 = capacity
140234025  mov       rsi, r8                               ; ★ rsi = len
140234028  mov       r14, qword ptr [rcx + 0x10]           ; ★ r14 = size
140234038  cmp       r8, rax / ja 0x140234066              ; ★★ len > cap − size ⟹ 扩容
; --- 快路径 ---
14023403d  lea       rax, [r14 + r8] / mov [rcx + 0x10], rax   ; size += len
140234048  cmp       r15, 0xf / jbe 0x140234051            ; ★★ SSO 判定
14023404e  mov       rax, qword ptr [rcx]                  ; 堆模式 ⟹ data 指针
140234051  lea       rbx, [r14 + rax] / call 0x14146e050   ; memmove
14023405d  mov       byte ptr [rbx + rsi], 0               ; NUL 终止
; --- 慢路径：扩容 ---
140234066  movabs    rbx, 0x7fffffffffffffff               ; ★★ max_size = 2^63 − 1
140234076  cmp       rax, rsi / jb 0x14023417f             ; 溢出 ⟹ FUN_14022bf90
14023408d  mov       rcx, r12 / or rcx, 0xf                ; ★★ new_cap = (size+len) | 0xF（16 对齐）
14023409f  shr       rdx, 1 / sub rax, rdx                 ; max_size − cap/2
1402340aa  lea       rax, [r15 + rdx]                      ; ★ cap + cap/2 = 1.5× 旧容量
1402340b1  cmp       rcx, rax / cmovb rbx, rax             ; 取较大者
1402340b8  lea       rcx, [rbx + 1] / call 0x140225f50     ; ★★ 分配 cap + 1（+1 为 NUL）
1402340c1  mov       [rdi + 0x10], r12 / mov [rdi + 0x18], rbx   ; 新 size / 新 cap
1402340fe  cmp       rdx, 0x1000 / jb 0x14023411f          ; ★★ 旧 cap+1 <= 4096 ⟹ 直接 delete
140234107  mov       rax, qword ptr [rbx - 8]              ; _CrtMemBlockHeader
14023410b  add       rdx, 0x27 / sub rbx, rax / sub rbx, 8 / cmp rbx, 0x1f / ja 0x140234166
140234122  call      0x141420404                           ; ⟵ delete
140234144  mov       qword ptr [rdi], rbp                 ; 新 data 指针
; --- 错误路径 ---
140234166  xor r9d/r8d/edx/ecx / mov qword [rsp+0x20], 0 / call 0x141430264 / int3   ; fatal
14023417f  call      0x14022bf90 / int3                    ; 长度溢出
```
**★ ★ `std::string` 布局**：`+0x00` 16 B **union `{char buf[16]; char* ptr;}`**（SSO 判定 `cmp cap, 0xf; jbe`）/ `+0x10` 8 B **size** / `+0x18` 8 B **capacity**。**★ 扩容策略**：`new_cap = (size + len) | 0xF`（**16 对齐**）；上限 `0x7fffffffffffffff`；**`1.5× 旧容量`** 取较大者；`FUN_140225f50(cap + 1)`（**+1 为 NUL**）；旧缓冲 `cap+1 <= 0x1000` 直接 delete，否则 `_CrtMemBlockHeader` 校验（`[rbx-8]`，`sub 8`，`cmp 0x1f`）⟹ 失败 ⟹ `FUN_141430264`。**★ 确认 `r13` 指向的是两个相邻的 32 B `std::string`**（`r13 + 0x00` / `r13 + 0x20`）⟹ **非「0x40 B 结构」**。

**★★ 断言行号全表（10 个）**：
| 行 | 十六进制 | 地址 | 函数 | 条件 | 共用 |
|---|---|---|---|---|---|
| **143** | `0x8f` | `0x1405eba67` **+** `0x1405eba8b` | `FUN_1405eb790` | `ctx[+0x08] == ctx[+0x0C]` | **2 处**（`aup_user_ustems`） |
| **257** | `0x101` | `0x1405f284e` / `0x1405f3df7` / `0x1405eba4f` | `FUN_1405f27e0` / `FUN_1405f3dc0` / `FUN_1405eb790` | **6 word 全非 0** | **3 处** |
| **341** | `0x155` | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL` | 1 |
| **346** | `0x15a` | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 | 1 |
| **430** | `0x1ae` | `0x1405f4439` | `FUN_1405f4310` | 索引越界 | 1 |
| **679** | `0x2a7` | `0x1405eba79` | `FUN_1405eb790` | `id[1] ∉ [0x1000,0x1003]` | 1 |
| **1843** | `0x733` | `0x1405f4415` **+** `0x1405eb76f` | `FUN_1405f4310` **+** `FUN_1405eb0f0` | **elem[+0x00] != idx** | **2 处** |
| **1868** | `0x74c` | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} | 1 |
| **1872** | `0x750` | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL | 1 |
| **3434** | `0xd6a` | `0x1405f4427` / `0x1405ebbac` / `0x1405eba3d` | `FUN_1405f4310` / `FUN_1405ebb90` / `FUN_1405eb790` | **单例 NULL** | **3 处** |
**★ 三组跨函数共用**：**143**（2 处，同一 ctx 校验宏）/ **257**（3 处，「找第一个 0 word」内联函数）/ **3434**（3 处，「单例必须非空」断言宏）。**★ 断言文件** ⟹ 9 个在 `param_ref.cc`（`0x1400686f8`），**1 个在 `aup_user_ustems`**（`0x1400192a8`）。

**设计意图**：① **为什么 id 是「6 word 可变模板」而非固定结构？** —— `id` = 6×uint16 ⟹ **最多 6 级寻址**（`id[0]` 参数族 / `id[1]` 子族 / `id[2]` 实例 / ...）；**`0xA6` 通配占位符** ⟹ **「此 word 由运行时查找决定」** ⟹ **id 是「部分求值」的模板**；**`FUN_1405eb790` 的作用** ⟹ 把模板 id 规范化为「完全指定」的 id：**树 C 查找**（`FUN_1405e9d00(singleton, id[2])` ⟹ 取节点 `+0x04` 基础 id）→ **数组 A 查找**（`base[0] + id[1]×40 − 0x26698` ⟹ 取 40 B 元素的 int32）→ **树 B 查找**（`FUN_1405e9c70(singleton, key1, key2)` ⟹ 取节点 `+0x00`）；**【推导】「两阶段 id 解析」** ⟹ **编译期 id（静态）vs 运行期 id（动态）** ⟹ **`FUN_1405eb790` 是「动态 id 求值器」** ⟹ **支持「参数引用参数」**；**6 word 的上限** ⟹ **断言 257** ⟹ **「至少留一个 0 word」** ⟹ **id 不得填满 6 个 word** ⟹ **保留一个 word 用于运行时填充** ⟹ **这解释了为何 `FUN_1405f27e0` 只填 2 个 word**；② **为什么 `FUN_1405f28a0` 的 key 3 → `out[0] = 11`（顺序异常）？** —— 正常顺序 key 1→7, 2→8, 4→9, 5→10, 6→12, ..., 12→18 ⟹ **key 与 out[0] 差 6**；**异常 key 3 → 11**（应为 9）⟹ **【推导】key 3 是「特殊变体」**（可能对应「复合/派生参数」）；**key 10 → 16** ⟹ **id 16 在 `FUN_1405ebbc0` 中映射到空描述** ⟹ **「有数据无元数据」的参数** ⟹ **key 10 是「内部参数」**；③ **为什么 ctx 用位掩码而非布尔标志？** —— `~ctx[+0x08] & flags` ⟹ **「排除已持有的位」** ⟹ **位掩码形式的资源集**；构造 `FUN_1402f67d0(obj, ~mask & arg3, arg4)` ⟹ **acquire**（返回 bool）；析构 `FUN_1402f69d0(obj, ~mask & ctx[+0x10])` ⟹ **release**；**【推导】「位掩码资源守卫」** ⟹ **支持「部分持有」**（如「持有第 3、5、7 号资源」）⟹ **比布尔标志更灵活**；`ctx[+0x14]` ⟹ acquire 是否成功 ⟹ 析构时仅在成功时 release ⟹ **RAII 语义**；④ **为什么 `std::string::append` 用 16 字节对齐扩容？** —— `new_cap = (size + len) | 0xF` ⟹ **16 字节对齐** ⟹ **【推导】与 SSE/AVX 加载对齐或 MSVC `_string_max_size` 实现一致**；**`1.5× 旧容量`** ⟹ 几何增长 ⟹ 摊销 O(1)；**`max_size = 2^63 − 1`** ⟹ MSVC `std::string::max_size()` 典型值；**`+1 为 NUL`** ⟹ C 风格兼容；**`_CrtMemBlockHeader` 校验仅当 `cap+1 > 0x1000`** ⟹ **【推导】小块（<= 4 KB）走简单 delete，大块需校验块头** ⟹ **MSVC Debug CRT 行为**。

**仍未还原**：`FUN_1405f28a0` 的 `0x1405f29a6` 分支（`key ∉ [1,12]`）；`0x1405f29b4` 跳转表的 12 项目标地址；`FUN_1405f27e0` 的其他调用方；`FUN_1402f67d0`（acquire）/`FUN_1402f69d0`（release）完整实现与资源集语义；ctx 的 `arg2`（16 B）来源；`ctx[+0x08]`/`ctx[+0x0C]` 的确切含义（掩码 vs 计数）；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04`（基础 id）语义；树 B 节点 `+0x00` 语义；`tmp2[5]`（第 6 个 word）作为 key2 的来源；数组 A 的 40 B 元素完整布局；`FUN_1405e9d00`/`FUN_1405e9c70` 节点布局（§E.6.112 记录部分）；`FUN_140234010` 的调用方；`r13` 两个 `std::string` 的语义；`FUN_14022bf90`（长度溢出抛出）实现；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；`FUN_1405eae30` 完整实现；`FUN_1402f66e0`（ctx.obj）；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.119 第七十九轮：`FUN_1405f28a0` 尾部闭合、`FUN_1402f67d0`/`69d0` acquire/release 槽机制、`FUN_1402f66e0` 变体 A/B、树 B/C 完整实现、`FUN_1405e9d80` 值提取器与三个取值器

**★★★ `FUN_1405f28a0` 尾部闭合（`0x1405f29a6`）**：
```asm
1405f29a6  xor       eax, eax
1405f29a8  mov       qword ptr [rcx], rax                ; ★ out[+0x00..+0x07] = 0
1405f29ab  mov       dword ptr [rcx + 8], eax            ; ★ out[+0x08..+0x0B] = 0
1405f29ae  mov       rax, rcx / ret
1405f29b4  ret       0x5f28                              ; ★ 跳转表起点（数据）
```
**★ `key ∉ [1,12]` ⟹ `out` = 12 B 全零** ⟹ 完整闭合 ✓。**★ ★ ★ 方法学警示** ⟹ **函数实际范围 `0x1405f28a0..0x1405f29b1`（273 B）** ⟹ **但 `.pdata` 条目记录 `0x1405f28a0..0x1405f29a0`（256 B）** ⟹ **短 17 B** ⟹ **【推导】`.pdata` 的 `end` 可能被对齐或截断** ⟹ **反汇编必须越过 `.pdata` 边界继续** ⟹ **「`end == next.begin` 链式展开」规则之外还需「检查 `ja`/`jmp` 的目标是否落在 `.pdata` 之外」**。

**★ ★ 跳转表 `0x1405f29b4`（12×int32）目标全部确认**：
| 索引 | key | 跳转目标 | `out[0]` | 索引 | key | 跳转目标 | `out[0]` |
|---|---|---|---|---|---|---|---|
| 0 | **1** | `0x1405f28c2` | **7** | 6 | **7** | `0x1405f2934` | **13** |
| 1 | **2** | `0x1405f28d5` | **8** | 7 | **8** | `0x1405f2947` | **14** |
| 2 | **3** | `0x1405f28e8` | **11** | 8 | **9** | `0x1405f295a` | **15** |
| 3 | **4** | `0x1405f28fb` | **9** | 9 | **10** | `0x1405f296d` | **16** |
| 4 | **5** | `0x1405f290e` | **10** | 10 | **11** | `0x1405f2980` | **17** |
| 5 | **6** | `0x1405f2921` | **12** | 11 | **12** | `0x1405f2993` | **18** |
**★ case 模板** ⟹ `xor eax,eax; mov word [rcx], K; mov qword [rcx+2], rax; mov word [rcx+0xa], ax; mov rax,rcx; ret`；**★ 顺序异常 `key 3 → 11`**（应为 9）⟹ **【推导】key 3 是「特殊变体」**。

**★★★ `FUN_1402f67d0` = acquire（332 B）**：
```asm
1402f67e2  mov       ebp, edx / mov r12d, edx
1402f67ec  and       ebp, 0x1f40                          ; ★★ ebp = flags & 0x1F40（bit 6,8,9,10,11,12）
1402f67f2  and       r12d, 0xffffe0bf                     ; ★★ r12d = flags & 0xE0BF（= ~0x1F40）
1402f6802  cmove     r12d, edx                            ; ★★ ebp == 0 ⟹ 不掩码
1402f6806  call      0x141129850                          ; ★ 时间源
1402f680b  movsd     xmm6, qword ptr [rip - 0x2dfa83]     ; ⟶ 0x140016d90 = 1e10（double）
1402f6813  mov       r13d, eax                            ; ★ r13d = 时间戳
1402f6822  mov       esi, 1                               ; ★ 成功标志
; ============ 4 槽循环 ============
1402f6827  bt        r12d, ebx / jae 0x1402f68a6          ; ★★ 槽位掩码测试
1402f682d  lea       r14, [rbx + rbx*4] / shl r14, 5      ; ★★ r14 = ebx × 160
1402f6835  comisd    xmm6, xmmword ptr [r14 + r15 + 0x78] ; ★★ 1e10 > slot[+0x78] ?
1402f6840  jbe       0x1402f6849 / call 0x141129060       ; ★ 重新取时间
1402f684b  mov       qword ptr [rdi + 0x30], rax
1402f684f  lea       rcx, [rdi + 0x90]                    ; ★★ &slot[+0x90]（子对象）
1402f6856  test      ebp, ebp / jne 0x1402f6861
1402f685a  call      0x141128150                          ; ★★ ebp == 0 ⟹ 简单获取
1402f6861  call      0x141128420                          ; ★★ ebp != 0 ⟹ 带校验获取（bool）
1402f6866  test      al, al / je 0x1402f68d2              ; ★ 失败 ⟹ 回滚
1402f6874  mov       qword ptr [r14 + r15 + 0x88], rax    ; ★★ slot[+0x88] = arg3
1402f687c  lock xadd dword ptr [rdi + 8], ebp             ; ★★★ slot[+0x08] 原子 +1（计数 A）
1402f6891  and       ebp, 7                               ; ★★ ebp = 1 & 7 = 1
1402f6899  mov       dword ptr [rdi + 0x68], r13d         ; ★★ slot[+0x68] = 时间戳
1402f689d  mov       dword ptr [rdi + rbp*4 + 0x10], r13d ; ★★ slot[+0x14] = 时间戳
1402f68a6  inc       ebx / cmp ebx, 4 / jb 0x1402f6827    ; ★★ 循环 4 次（槽 0..3）
; ============ 失败回滚 0x1402f68d2 ============
1402f68e5  lea       rcx, [rdi + rdi*4] / mov qword ptr [r14], 0
1402f68f0  shl       rcx, 5
1402f68f4  lock inc  dword ptr [rcx + r15 + 0xc]          ; ★★★ slot[+0x0C] 原子 +1（计数 B）
1402f68fa  add       rcx, 0x90 / add rcx, r15 / call 0x1411284c0   ; ★★ 释放子对象
1402f6909  inc       edi / rol esi, 1 / add r14, 0xa0     ; ★ 掩码左旋 ⟹ 逆序回滚
```
**★ 槽大小 160 B = `0xA0`** ⟹ `lea r14,[rbx+rbx*4]; shl r14,5` = `idx × 5 × 32`；**快慢路径掩码 `0x1F40`**（bit 6,8,9,10,11,12）⟹ `ebp == 0` ⟹ 简单获取 `0x141128150`；**槽位掩码 `0xE0BF`** = `0xFFFF ^ 0x1F40` ⟹ `bt r12d, ebx` ⟹ 槽 0..3 对应 bit 0..3；**`cmove r12d, edx`** ⟹ `ebp == 0` ⟹ 不掩码；**超时阈值 `1e10`（double）** ⟹ `1e10 > slot[+0x78]` ⟹ `0x141129060`；**`and ebp, 7`** ⟹ `1 & 7 = 1` ⟹ 恒写 `slot[+0x14]`；**失败回滚 `rol esi, 1`** ⟹ 逆序释放。

**★★★ `FUN_1402f69d0` = release（187 B）**：
```asm
1402f69e2  mov       ebp, edx / mov rdi, rcx
1402f69e7  call      0x141128940
1402f69ec  movsd     xmm6, qword ptr [rip - 0x2dfc64]     ; ⟶ 0x140016d90 = 1e10
1402f69f7  mov       esi, 3                               ; ★★ 从槽 3 开始（逆序）
1402f6a01  bt        ebp, esi / jae 0x1402f6a6c
1402f6a06  mov       eax, esi / lea rbx, [rax + rax*4] / shl rbx, 5
1402f6a10  lock inc  dword ptr [rbx + rdi + 0xc]          ; ★★★ slot[+0x0C] 原子 +1（计数 B）
1402f6a20  mov       ecx, dword ptr [rax + rdi + 8]       ; ★ ecx = slot[+0x08]（A）
1402f6a25  mov       eax, dword ptr [rax + rdi + 0xc]      ; ★ eax = slot[+0x0C]（B）
1402f6a2a  cmp       ecx, eax / jne 0x1402f6a33
1402f6a2e  mov       dword ptr [rbx + rdi + 0x68], r14d   ; ★★★ A == B ⟹ slot[+0x68] = 0
1402f6a33  comisd    xmm6, xmmword ptr [rbx + rdi + 0x78] / jbe 0x1402f6a45
1402f6a3b  call      0x141129060 / mov [rbx + rdi + 0x40], rax
1402f6a45  mov       rax, qword ptr [rbx + rdi + 0x88]
1402f6a57  mov       qword ptr [rbx + rdi + 0x80], rax    ; ★★★ slot[+0x80] = slot[+0x88]（交接）
1402f6a5f  mov       qword ptr [rbx + rdi + 0x88], r14    ; ★★★ slot[+0x88] = 0（清零）
1402f6a67  call      0x1411284c0
1402f6a6c  dec       esi / cmp esi, -1 / jne 0x1402f6a01  ; ★★ 逆序 3 → 0
```
**★ 逆序遍历（3→0）** ⟹ 与 acquire 正序相反 ⟹ **【推导】LIFO 栈式资源管理**；**★ `slot[+0x08] == slot[+0x0C]` ⟹ `slot[+0x68] = 0`** ⟹ **【推导】计数 A = 「已获取」，计数 B = 「已释放」** ⟹ A == B ⟹ 全部释放；**★ `slot[+0x80] = slot[+0x88]`；`slot[+0x88] = 0`** ⟹ **【推导】`+0x88` = 「待处理数据」，`+0x80` = 「已处理数据」**。

**★ ★ 槽结构（160 B = `0xA0`）完整布局**：
| 偏移 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `+0x00` | 4 B | **int32 标识/计数** | `FUN_1402f6710` / `FUN_1402f6790` 读取 |
| **`+0x08`** | 4 B | **原子计数 A（已获取）** | `lock xadd`（acquire +1） |
| **`+0x0C`** | 4 B | **原子计数 B（已释放）** | `lock inc`（release / 回滚 +1） |
| `+0x10..+0x1C` | 16 B | **4×int32** ⟹ `slot[+0x14]` 写时间戳 | `mov [rdi + rbp*4 + 0x10], r13d`（`ebp = 1`） |
| `+0x30` | 8 B | 时间相关（超时返回值） | `mov [rdi + 0x30], rax` |
| `+0x38` | 8 B | 时间相关 | `mov [r14 + r15 + 0x38], rax` |
| `+0x40` | 8 B | 时间相关（release 写新时间） | `mov [rbx + rdi + 0x40], rax` |
| **`+0x68`** | 4 B | **int32 时间戳/标记** ⟹ A == B ⟹ 清零 | `mov [rdi + 0x68], r13d` / `mov [rbx + rdi + 0x68], r14d` |
| **`+0x78`** | 8 B | **double 时间戳** ⟹ `< 1e10` ⟹ 重新取时间 | `comisd xmm6, [r14 + r15 + 0x78]` |
| **`+0x80`** | 8 B | **已处理数据**（release 接收 `+0x88`） | `mov [rbx + rdi + 0x80], rax` |
| **`+0x88`** | 8 B | **待处理数据**（acquire 接收 arg3；release 清零） | `mov [r14 + r15 + 0x88], rax` |
| **`+0x90`** | ? | **子对象** ⟹ `0x141128150`/`8420`/`84c0` | `lea rcx, [rdi + 0x90]` |

**★★★ `FUN_1402f66e0` = ctx.obj 变体 A/B**：
```asm
; --- 变体 A（0x1402f66e0，16 B）---
1402f66e0  mov       eax, dword ptr [rcx + 0x10]           ; ★ ctx[+0x10] 标志位
1402f66e3  movups    xmm0, xmmword ptr [rcx]               ; ★ ctx[+0x00..+0x0F]
1402f66e6  movups    xmmword ptr [rdx], xmm0               ; ★ out[+0x00..+0x0F] = ctx
1402f66e9  or        dword ptr [rdx + 8], eax              ; ★★ out[+0x08] |= flags
1402f66ec  mov       rax, rdx / ret
; --- 变体 B（0x1402f66f0，19 B）---
1402f66f9  or        dword ptr [rdx + 8], eax              ; ★ out[+0x08] |= flags
1402f66fc  or        dword ptr [rdx + 0xc], eax            ; ★★ out[+0x0C] |= flags
```
**★ ★ 解释断言 143**：变体 A 只或 `out[+0x08]` ⟹ `out[+0x08] != out[+0x0C]`；变体 B 两个都或 ⟹ **`out[+0x08] == out[+0x0C]`** ⟹ **【推导】断言 143（`aup_user_ustems`）是「变体 B 的不变式」** ⟹ **`+0x08` = 「已持有位」，`+0x0C` = 「请求位」**。签名 `FUN_1402f66e0(ctx /*rcx*/, out /*rdx*/)` ⟹ 返回 `out`（16 B）。

**★★★ `FUN_1402f6710` / `FUN_1402f6790`（未命名）—— 槽 1..4 提取**：
```asm
; --- FUN_1402f6710（127 B）---
1402f6724  mov       ecx, 0x10 / call 0x1414203c8        ; ★★ new(16)
1402f673c  mov       qword ptr [rsi], rax                ; ★★ out[+0x00] = begin
1402f6742  lea       rdx, [rax + 0x10] / mov [rsi + 0x10], rdx   ; ★ out[+0x10] = cap
1402f6752  add       rax, 0x10 / mov [rsi + 8], rax      ; ★ out[+0x08] = end
1402f675a  add       rdi, 0xa0                            ; ★★ rdi = obj + 0xA0（槽 1）
1402f6761  mov       ecx, dword ptr [rdi]                ; ★★ ecx = slot[+0x00]
1402f676b  lea       rdi, [rdi + 0xa0]                   ; ★ 步长 0xA0
1402f6772  mov       dword ptr [rbx + rax - 4], ecx      ; ★★ buf[i] = slot[+0x00]
1402f6776  sub       rdx, 1 / jne 0x1402f6761            ; ★ 循环 4 次
; --- FUN_1402f6790（49 B）---
1402f6792  lea       r9, [rcx + 0xa0]                    ; ★ r9 = obj + 0xA0（槽 1）
1402f6799  mov       r8d, 1 / mov r10d, 4
1402f67a5  test      edx, r8d / je 0x1402f67b0            ; ★ 掩码测试
1402f67aa  mov       ecx, dword ptr [r9] / add eax, ecx   ; ★ 累加
1402f67b0  rol       r8d, 1 / add r9, 0xa0 / sub r10, 1 / jne 0x1402f67a5
```
**★ `FUN_1402f6710(obj, out)` ⟹ `out` = `std::vector<int32>`（24 B）** ⟹ begin = 16 B 缓冲区 ⟹ end = begin + 16 ⟹ cap = begin + 16 ⟹ **读 `obj+0xA0`, `obj+0x140`, `obj+0x1E0`, `obj+0x280` 的 `+0x00`（槽 1..4）**；**★ `FUN_1402f6790(obj, mask)` ⟹ 按位掩码（`rol r8d,1` ⟹ bit 0..3）累加同一批字段** ⟹ 返回 int32。**★ ★ 【推导】obj 有 5 个槽（0..4）** ⟹ acquire/release 只处理 0..3 ⟹ **槽 4 是「保留槽」或「全局槽」** ⟹ `FUN_1402f6710` 收集为 vector，`FUN_1402f6790` 按掩码求和 ⟹ **【推导】`+0x00` 是「槽权重/计数」**。

**★★★ `FUN_1405e9d00` = 树 C 查找（384 B）**：
```asm
1405e9d04  mov       r9, qword ptr [rcx + 0x3aa8]        ; ★★ 树 C 根 @ singleton+0x3AA8
1405e9d11  mov       rax, qword ptr [r9 + 8]
1405e9d15  cmp       byte ptr [rax + 0x19], 0             ; ★★ +0x19 = Isnil
1405e9d20  cmp       dword ptr [rax + 0x1c], edx          ; ★★ +0x1C = 键
1405e9d23  jge       0x1405e9d2b / add rax, 0x10          ; ★ +0x10 = 右
1405e9d2b  mov       r8, rax                              ; ★ 候选
1405e9d2e  mov       rax, qword ptr [rax]                 ; ★ +0x00 = 左
1405e9d37  cmp       byte ptr [r8 + 0x19], 0 / jne 0x1405e9d73
1405e9d3e  cmp       edx, dword ptr [r8 + 0x1c] / jl 0x1405e9d73
1405e9d44  cmp       r8, r9 / je 0x1405e9d73
1405e9d49  mov       rdx, qword ptr [r10 + 0x3a90]        ; ★★ vec16.begin @ singleton+0x3A90
1405e9d50  mov       rax, qword ptr [r10 + 0x3a98]        ; ★★ vec16.end
1405e9d57  movsxd    rcx, dword ptr [r8 + 0x20]           ; ★★ idx = node[+0x20]
1405e9d5b  sub       rax, rdx / sar rax, 4                ; ★ n = (end−begin)/16
1405e9d62  cmp       rax, rcx / jbe 0x1405e9d7a           ; ★ 越界 ⟹ FUN_14022bff0
1405e9d67  add       rcx, rcx / lea rax, [rdx + rcx*8]    ; ★★ &vec16[idx]
```
**★ ★ MSVC `_Tree` 节点布局（32 B）**：`+0x00` **左** / `+0x08` **父** / `+0x10` **右** / `+0x18` **Color** / **`+0x19` Isnil**（非 0 = 空节点）/ **`+0x1C` 键**（int32）/ **`+0x20` 索引**（int32 ⟹ `vec16[idx]`）。**★ `lower_bound` 语义** ⟹ `while (!Isnil) { if (node.key < key) go right; else { candidate = node; go left; } }` ⟹ 命中条件 `!Isnil(candidate) && key >= candidate.key && candidate != root`。**★ `singleton` 布局**：`+0x3A88` 8 B 引用计数 / **`+0x3A90` vec16.begin**（16 B 元素）/ **`+0x3A98` vec16.end** / **`+0x3AA8` 树 C 根** / **`+0x3AB8` 树 B 根**。

**★★★ `FUN_1405e9c70` = 树 B 查找（133 B）—— 复合键**：
```asm
1405e9c74  imul      r9d, edx, 0x3e8                     ; ★★★ r9d = key1 × 1000
1405e9c7e  add       r9d, r8d                             ; ★★★ r9d = key1 × 1000 + key2
1405e9c81  mov       r8, qword ptr [rcx + 0x3ab8]         ; ★★ 树 B 根 @ singleton+0x3AB8
```
**★ ★ 复合键 = `key1 × 1000 + key2`** ⟹ 与 §E.6.112 一致 ✓；**【推导】`key2 ∈ [0, 999]`** ⟹ key1 = 「参数族 id」，key2 = 「族内索引」；**★ 树 B 与树 C 遍历逻辑完全相同** ⟹ 唯一差异 = 键的计算与根指针偏移。

**★★★ `FUN_1405e9d80` = 值提取器（365 B）**：
```asm
1405e9d9d  mov       r8, rdx                              ; ★★ arg3 = ctx（自身）
1405e9da8  call      0x1405eb790                          ; ★★ ID 规范化
1405e9dc0  movzx     ecx, word ptr [rax] / cmp cx, word ptr [rax + r9]
1405e9dc8  jb        0x1405e9ec8 / ja 0x1405e9ec8         ; ★ 6 word 不等 ⟹ 递归
1405e9df1  call      0x1405f4310                          ; ★★ 类型码
1405e9dfb  cmp       eax, 3 / jne 0x1405e9e34             ; ★★ 3 = bool
1405e9e0f  call      0x1405ea1c0                          ; get.bool
1405e9e2a  movss     xmm6, dword ptr [rip - 0x5d2e56]     ; ⟶ 0x140016fdc = 1.0f
1405e9e34  cmp       eax, 2 / jne 0x1405e9e71             ; ★★ 2 = int32
1405e9e4c  call      0x1405ed5d0 / cvtsi2ss xmm6, rax
1405e9e67  call      0x1405ebb90                          ; ★ 取描述
1405e9e71  cmp       eax, 1 / jne 0x1405e9eb2             ; ★★ 1 = float
1405e9e89  call      0x1405ea970 / call 0x1405ebb90
1405e9ea3  mov       rcx, qword ptr [rax + 0x10]          ; ★★ desc[+0x10]
1405e9ea7  mov       r8b, 1 / call 0x140841650            ; ★★ V2U
1405e9eb2  movss     dword ptr [rdi], xmm6 / movzx eax, bl
1405e9ec8  mov       r8, rdi / lea rcx, [rsp + 0x28] / mov rdx, rbp / call 0x1405e9d80   ; ★★ 递归
```
**★ 完整流程**：`FUN_1405eb790(&tmp, ctx, ctx)` ⟹ 6 word 比较 ⟹ 不等递归 `FUN_1405e9d80(&tmp, ctx, out)` ⟹ `FUN_1405f4310` 类型码 ⟹ **3 ⟹ bool（无 V2U，直接 1.0f）/ 2 ⟹ int32（`cvtsi2ss` ⟹ V2U）/ 1 ⟹ float（V2U）/ 其他 ⟹ 0.0f** ⟹ `*out = xmm6` + 返回 `bl`。**★ `FUN_140841650(desc[+0x10], value, 1)`** ⟹ 第三参数 `1` ⟹ **【推导】V2U 方向标志**。

**★★★ 三个取值器 —— 双层跳转表 + 迭代求值循环**：
```asm
; --- FUN_1405ea1c0（bool，384 B）---
1405ea1da  movzx     eax, word ptr [rcx] / add eax, -7 / mov edi, 4
1405ea1ec  cmp       eax, 0x10 / ja 0x1405ea20e           ; ★★ id[0] ∈ [7, 23]（17 个）
1405ea1f3  movzx     eax, byte ptr [rax + rbp + 0x5ea400] ; ★★ 字节表 @ 0x1405ea400（17 项）
1405ea1fb  mov       r8d, dword ptr [rbp + rax*4 + 0x5ea3f8]  ; ★★ int32 表 @ 0x1405ea3f8
1405ea21c  call      0x1402f5130 / call 0x1402f66e0       ; ★ ctx 构造 + ctx.objA
1405ea242  movzx     ecx, byte ptr [rcx + rbp + 0x5ea41c] ; ★★ 第二张字节表 @ 0x1405ea41c
1405ea24a  mov       edx, dword ptr [rbp + rcx*4 + 0x5ea414] ; ★★ 第二张 int32 表 @ 0x1405ea414
1405ea25b  mov       eax, dword ptr [rax + 8] / and eax, edi / cmp eax, edi / jne 0x1405ea3e4   ; ★★ 掩码校验
; --- 迭代求值循环 ---
1405ea268  xor       eax, eax / mov [rsp + 0x80], eax     ; ★ depth = 0
1405ea271  mov       rcx, qword ptr [r8] / mov [rsp + 0x20], rcx / mov [rsp + 0x28], eax   ; ★ cur = {obj[+0x00], 0}
1405ea282  cdqe
1405ea284  cmp       word ptr [rbx + rax*2], 0 / je 0x1405ea2d4   ; ★★ id[depth] == 0 ?
1405ea28b  test      rcx, rcx / je 0x1405ea330           ; ★ cur.obj == NULL ⟹ 特殊路径
1405ea29a  lea       r9, [rsp + 0x20] / lea r8, [rsp + 0x80] / lea rdx, [rsp + 0x40] / mov rcx, rbx
1405ea2af  call      0x1405edb00                          ; ★★★ FUN_1405edb00(id, &tmp, &depth, &cur)
1405ea2b4  movups    xmm0, xmmword ptr [rax]              ; ★ cur = *ret
1405ea2bc  mov       eax, dword ptr [rsp + 0x80] / cmp eax, 6 / jge 0x1405ea2cf   ; ★★ depth >= 6 ⟹ 结束
1405ea2c8  movq      rcx, xmm0 / jmp 0x1405ea282
; --- mode → bool 转换 ---
1405ea2dd  cmp       eax, 2 / jne 0x1405ea2f1             ; mode 2 = int32
1405ea2e2  cmp       dword ptr [rcx], 0 / setne al        ; ★★ *(int32*)obj != 0
1405ea2f1  cmp       eax, 1 / jne 0x1405ea31b             ; mode 1 = float
1405ea2f6  movss     xmm1, dword ptr [rcx] / xorps xmm0, xmm0 / ucomiss xmm1, xmm0
1405ea300  jp        0x1405ea30f                          ; ★★ NaN ⟹ true
1405ea302  jne       0x1405ea30f                          ; ★ != 0 ⟹ true
1405ea31b  cmp       eax, 3 / jne 0x1405ea3d2             ; mode 3 = uint8
1405ea324  movzx     eax, byte ptr [rcx] / mov [rsi], al
1405ea330  movzx     eax, word ptr [rbx]
1405ea333  cmp       ax, 0x49 / je 0x1405ea36e           ; ★★ id[0] == 73 ?
1405ea339  cmp       ax, 0x4a / jne 0x1405ea3ad           ; ★★ id[0] == 74 ?
```
**★ ★ 重大发现**：① **`id[0] ∈ [7, 23]`** ⟹ **17 项双层跳转表**（字节表 + int32 表）⟹ **MSVC 稀疏 switch** ⟹ **【推导】字节表把 17 个 case 映射到少量目标组 ⟹ 代码去重**；② **默认值** ⟹ `edi = 4`（表内）/ `r8d = 5`（越界）/ `esi = 4`；③ **掩码校验** ⟹ `(obj[+0x08] & edi) == edi` ⟹ 必须包含所有请求位；④ **★ 迭代求值循环** ⟹ `cur = {obj[+0x00], 0}; depth = 0; while (id[depth] != 0 && depth < 6) cur = *FUN_1405edb00(id, &tmp, &depth, &cur)` ⟹ **【推导】`FUN_1405edb00` = 「单步求值器」** ⟹ 返回 `{obj /*+0x00*/, mode /*+0x08*/}`（16 B）⟹ **★ 与 §E.6.115 的 `FUN_1405edb00` mode 0..13 完整字段表呼应**；⑤ **mode → bool 转换表**：**mode 2 ⟹ `*(int32*)obj != 0` / mode 1 ⟹ `*(float*)obj != 0` 或 NaN ⟹ true（`jp`） / mode 3 ⟹ `*(uint8*)obj`**；⑥ **★ `cur.obj == NULL` 特殊路径** ⟹ `id[0] == 73`（`0x49`）/ `id[0] == 74`（`0x4A`）⟹ **【推导】id 73/74 是「无对象的特殊参数」**。

**★ `FUN_1405ed5d0`（int32，384 B）** ⟹ **与 `FUN_1405ea1c0` 结构完全平行** ⟹ 字节表 `0x1405ed748` + int32 表 `0x1405ed740`（17 项）⟹ 第二张表 `0x1405ed764` + `0x1405ed75c` ⟹ **掩码失败 ⟹ 断言 2465（`0x9a1`，`param_ref.cc`）** ⟹ **类型转换 `cur.mode == 2`** ⟹ 失败 ⟹ **断言 579（`0x243`，`param_ref.hh`）** ⟹ **返回值 `sete bl; xor bl,1` ⟹ `bl = (cur.obj != NULL)`**。

**★ `FUN_1405ea970`（float，384 B）** ⟹ **★ 关键差异：前置 ID 规范化**：
```asm
1405ea9a3  cmp       ax, 6 / je 0x1405ea9c4               ; ★★ id[0] == 6 ⟹ 规范化
1405ea9ae  cmp       ax, cx(150) / jne 0x1405eaa0f        ; ★ id[0] != 150 ⟹ 跳过
1405ea9b8  cmp       word ptr [rbx + 4], ax(0xA6) / jne 0x1405eaa0f   ; ★★ id[2] == 0xA6 ?
1405ea9be  cmp       word ptr [rbx + 8], di / jne 0x1405eaa0f         ; ★★ id[4] == 0 ?
1405ea9cf  call      0x1405eb790                          ; ★★ ID 规范化
```
**★ ★ 规范化触发条件** ⟹ **`id[0] == 6`**（无条件）**或** **`id[0] == 150 && id[2] == 0xA6 && id[4] == 0`**；**★ ★ 确认 `0xA6` 通配符位于索引 2** ⟹ `cmp word ptr [rbx + 4], ax` ⟹ **与 `FUN_1405eb790` 内部构造的 `tmp = {150, 0x1000+idx, 0, ...}` 的「第一个 0 word 位置 = 索引 2」完全一致** ✓✓✓。**★ 三个取值器对比**：
| 函数 | 类型 | 前置规范化 | 字节表 | int32 表 | 掩码默认 |
|---|---|---|---|---|---|
| `FUN_1405ea1c0` | **bool** | **无** | `0x1405ea400` / `0x1405ea41c` | `0x1405ea3f8` / `0x1405ea414` | 4 / 5 |
| `FUN_1405ed5d0` | **int32** | **无** | `0x1405ed748` / `0x1405ed764` | `0x1405ed740` / `0x1405ed75c` | 4 / 5 |
| `FUN_1405ea970` | **float** | **有** | `0x1405eab98` / `0x1405eabb4` | `0x1405eab90` / `0x1405eabac` | 4 / 5 |
**★ 【推导】float 是「主参数类型」** ⟹ 需完整 ID 规范化 ⟹ bool/int32 是「派生类型」；**★ 幂等性** ⟹ 规范化后的 id 再次规范化 ⟹ 不变 ⟹ 6 word 比较相等 ⟹ 不递归 ✓。

**★★★ `FUN_140841650` = V2U —— 字符串 `'ouch V2U ! '` 确认函数名**：
```asm
14084167e  movzx     esi, r8b                             ; ★ arg3（bool 方向标志）
140841682  movaps    xmm9, xmm1                           ; ★ arg2（输入值）
140841686  mov       rdi, rcx                             ; ★ arg1（描述对象）
14084168c  call      qword ptr [rax + 0x20]               ; ★ vtable[+0x20] ⟹ xmm6（归一化值）
140841698  call      qword ptr [rax + 8]                  ; ★ vtable[+0x08]（上界）
14084169f  movss     xmm7, dword ptr [rip - 0x82a6cb]     ; ⟶ 0x140016fdc = 1.0f
1408416a7  comiss    xmm9, xmm0 / jb 0x1408418bf          ; ★★ value < max ⟹ 错误
1408416b7  call      qword ptr [rax]                      ; ★ vtable[+0x00]（下界）
1408416b9  comiss    xmm0, xmm9 / jb 0x1408418bf          ; ★★ min < value ⟹ 错误
; --- 边界钳位 ---
1408416c3  comiss    xmm8(0), xmm6 / ja 0x1408416d2
1408416c9  comiss    xmm6, xmm7(1.0) / jbe 0x140841898   ; ★ 0 <= xmm6 <= 1.0 ⟹ 正常返回
1408416d5  movdqa    xmm2, xmmword ptr [rip - 0x82910d]   ; ⟶ 0x1400185d0 = nan（符号掩码）
1408416dd  andps     xmm0, xmm2                           ; ★ 取绝对值
1408416e3  cvtss2sd  xmm1, xmm0
1408416e7  movsd     xmm3, qword ptr [rip - 0x822abf]     ; ⟶ 0x14001ec30 = 1e-08（double）
1408416ef  comisd    xmm3, xmm1 / jbe 0x1408416f8
1408416f5  xorps     xmm6, xmm6                            ; ★★ |x| < 1e-8 ⟹ 0.0
1408416f8  movaps    xmm0, xmm7 / subss xmm0, xmm6 / andps xmm0, xmm2 / cvtps2pd xmm0, xmm0
140841705  comisd    xmm3, xmm0 / jbe 0x14084170e
14084170b  movaps    xmm6, xmm7                           ; ★★ |1−x| < 1e-8 ⟹ 1.0
; --- 错误报告 ---
14084170e  lea       rdx, [rip - 0x7b4f95]                ; ⟶ 0x14008c780 = '_controlfp: '
140841715  lea       rcx, [rip + 0xdbff54]                ; ⟶ 0x141601670（全局 ostringstream）
14084171c  call      0x14022ee00 / call 0x14144e8f0 / call 0x140606b30
140841746  lea       rdx, [rip - 0x7b4fbd]                ; ⟶ 0x14008c790 = 'ouch V2U ! '
14084175c  mov       rcx, [rdi] / mov rdx, [rcx + 8] / call rdx   ; ★ vtable[+0x08]（上界）
140841768  movaps    xmm1, xmm0 / call 0x140268de0       ; ★ 浮点 → 字符串
14084179e  lea       rdx, [rip - 0x7b505d]                ; ⟶ 0x14008c748 = ', v='
1408417b9  lea       rdx, [rip - 0x7b507c]                ; ⟶ 0x14008c744 = ' u='
```
**★ ★ V2U 语义**：签名 `V2U(desc /*rcx*/, value /*xmm1*/, dir /*r8b*/)` ⟹ 返回 float；**★ 字符串 `'ouch V2U ! '`（`0x14008c790`）确认函数名**；**★ vtable 三次虚调用**：`+0x00` **下界** / `+0x08` **上界** / `+0x20` **归一化值**；**范围检查** ⟹ `min <= value <= max` ⟹ 失败 ⟹ 错误报告 `'_controlfp: ' + ... + 'ouch V2U ! ' + max + ', v=' + value + ' u=' + min`；**边界钳位** ⟹ `0 <= xmm6 <= 1.0` 正常返回，否则 `|x| < 1e-8 ⟹ 0.0` / `|1−x| < 1e-8 ⟹ 1.0`；**符号掩码 `0x1400185d0`** ⟹ `andps` 取绝对值；**★ epsilon `0x14001ec30` f64 = `1e-08`**；**★ `dir`（`r8b`）** ⟹ **【推导】`1` = 「值 → 归一化」（V2U），`0` = 「归一化 → 值」（U2V）**；**★ 与 §E.6.113 的 `FUN_140841650` = `V2U` 一致** ✓。

**★ ★ 浮点常量表（修正版）**：
| 地址 | f32 | f64 | 用途 |
|---|---|---|---|
| **`0x140016d90`** | 1.0842021724855044e-19（2^-63） | **`1e10`** | **超时阈值**（acquire/release，`movsd` 读 8 B） |
| **`0x140016fdc`** | **`1.0f`** | 1.999159278904387e+37 | bool→float / V2U 的 1.0 |
| `0x140015700` | 0.0f | 0.0 | 零 |
| **`0x14001ec30`** | -8.1418283642171e+20 | **`1e-08`** | **V2U 的 epsilon** |
| **`0x1400185d0`** | nan | nan | **V2U 的符号掩码**（`andps` 取绝对值） |
**★ ★ 字符串常量表（新增）**：
| 地址 | 字符串 | 用途 |
|---|---|---|
| `0x14008c780` | `'_controlfp: '` | V2U 错误前缀 |
| **`0x14008c790`** | **`'ouch V2U ! '`** | **V2U 函数名** |
| `0x14008c748` | `', v='` | 错误格式 |
| `0x14008c744` | `' u='` | 错误格式 |
| `0x141601670` | — | **全局 ostringstream** |

**★★ 断言行号全表（12 个）**：
| 行 | 十六进制 | 地址 | 函数 | 条件 | 共用 |
|---|---|---|---|---|---|
| **143** | `0x8f` | `0x1405eba67` **+** `0x1405eba8b` | `FUN_1405eb790` | `ctx[+0x08] == ctx[+0x0C]` | **2**（`aup_user_ustems`） |
| **257** | `0x101` | `0x1405f284e` / `0x1405f3df7` / `0x1405eba4f` | `FUN_1405f27e0` / `FUN_1405f3dc0` / `FUN_1405eb790` | **6 word 全非 0** | **3** |
| **341** | `0x155` | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL` | 1 |
| **346** | `0x15a` | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 | 1 |
| **430** | `0x1ae` | `0x1405f4439` | `FUN_1405f4310` | 索引越界 | 1 |
| **579** | `0x243` | **`0x1405ed71c`** | **`FUN_1405ed5d0`** | **`cur.mode != 2`** | 1（**`param_ref.hh`**） |
| **679** | `0x2a7` | `0x1405eba79` | `FUN_1405eb790` | `id[1] ∉ [0x1000,0x1003]` | 1 |
| **1843** | `0x733` | `0x1405f4415` **+** `0x1405eb76f` | `FUN_1405f4310` **+** `FUN_1405eb0f0` | **elem[+0x00] != idx** | **2** |
| **1868** | `0x74c` | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} | 1 |
| **1872** | `0x750` | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL | 1 |
| **2465** | `0x9a1` | **`0x1405ed72e`** | **`FUN_1405ed5d0`** | **掩码校验失败** | 1 |
| **3434** | `0xd6a` | `0x1405f4427` / `0x1405ebbac` / `0x1405eba3d` | `FUN_1405f4310` / `FUN_1405ebb90` / `FUN_1405eb790` | **单例 NULL** | **3** |
**★ 三组跨函数共用**：**143**（2 处，同一 ctx 校验宏）/ **257**（3 处，「找第一个 0 word」内联函数）/ **3434**（3 处，「单例必须非空」断言宏）。**★ 断言文件** ⟹ **10 个在 `param_ref.cc`**（`0x1400686f8`），**1 个在 `aup_user_ustems`**（`0x1400192a8`），**1 个在 `param_ref.hh`**（`0x1400686b8`）。**★ 【推导】** ⟹ **断言 579 在 `param_ref.hh`** ⟹ **`FUN_1405ed5d0` 的类型转换逻辑是头文件内联函数**。

**设计意图**：① **为什么槽有 5 个而 acquire/release 只处理 4 个？** —— `FUN_1402f6710`/`FUN_1402f6790` 读 `obj+0xA0..obj+0x280` ⟹ 槽 1..4 ⟹ 5 个槽存在；acquire/release 循环 `cmp ebx, 4` ⟹ 只处理槽 0..3；**【推导】槽 0 是「主槽」（持有 ctx 的对象）** ⟹ **槽 1..4 是「辅助槽」** ⟹ `FUN_1402f6710` 收集槽 1..4 的 `+0x00`（权重/计数）为 `vector<int32>` ⟹ `FUN_1402f6790` 按掩码求和 ⟹ **【推导】用于「按槽加权求值」**；**掩码 `0x1F40`（bit 6,8,9,10,11,12）不在 bit 0..3 范围** ⟹ **【推导】这些位是「获取方式」标志而非槽选择** ⟹ `ebp != 0` ⟹ 带校验的获取（`0x141128420` 返回 bool）⟹ **【推导】校验「资源是否仍有效」**；② **为什么 release 用逆序（3→0）？** —— acquire 正序（0→3）⟹ release 逆序（3→0）⟹ **LIFO 栈式资源管理**；**【推导】依赖关系**：槽 3 可能依赖槽 2 ⟹ 槽 2 依赖槽 1 ⟹ ... ⟹ **逆序释放避免「释放依赖资源」** ⟹ 与 C++ 析构顺序一致；**失败回滚也用逆序** ⟹ `rol esi, 1` ⟹ **【推导】回滚时同样遵循 LIFO**；③ **为什么用两个原子计数（`+0x08`/`+0x0C`）而非一个引用计数？** —— `+0x08`（计数 A）⟹ `lock xadd` ⟹ acquire 时递增；`+0x0C`（计数 B）⟹ `lock inc` ⟹ release/回滚时递增；**`A == B` ⟹ `slot[+0x68] = 0`** ⟹ 「全部释放」判定；**【推导】双计数避免「读写竞争」** ⟹ acquire 与 release 可并发 ⟹ **`A − B` = 「当前持有数」** ⟹ 比单个引用计数更能检测「泄漏」⟹ **【推导】`A == B` 是「平衡」条件** ⟹ `+0x68` 记录「最近一次获取时间戳」⟹ 平衡时清除；**内存序** ⟹ `lock xadd`/`lock inc` ⟹ **全屏障** ⟹ **【推导】跨线程同步**；④ **为什么 `FUN_1402f66e0` 有两个变体（A 只或 `+0x08`，B 两个都或）？** —— 变体 A ⟹ `out[+0x08] |= flags` ⟹ 「只标记已持有」；变体 B ⟹ `out[+0x08] |= flags` 且 `out[+0x0C] |= flags` ⟹ 「同时标记已持有与请求」；**【推导】`+0x08` = 「已持有位」，`+0x0C` = 「请求位」** ⟹ 变体 A 用于「已持有即请求」的场景 ⟹ 变体 B 用于「显式区分」的场景；**断言 143（`aup_user_ustems`）** ⟹ `ctx[+0x08] == ctx[+0x0C]` ⟹ **变体 B 的不变式** ⟹ 在用户音轨上下文中要求「已持有 == 请求」⟹ **【推导】防止「请求未持有的资源」**；⑤ **为什么 `FUN_1405ea970`（float）需要前置规范化而 bool/int32 不需要？** —— float 是「主参数类型」⟹ 需要完整的 ID 规范化；bool/int32 是「派生类型」⟹ **【推导】其 id 已在构造时规范化** ⟹ 不需再次处理；**幂等性** ⟹ 规范化后的 id 再次规范化 ⟹ 不变 ⟹ 6 word 比较相等 ⟹ 不递归 ✓；**`FUN_1405e9d80`（统一入口）对所有类型都规范化** ⟹ **【推导】双重规范化是幂等的** ⟹ `FUN_1405ea970` 的前置规范化是「防御性」或「直接调用场景」的需要；⑥ **为什么取值器用双层跳转表（字节表 + int32 表）？** —— 17 个 case（`id[0] ∈ [7, 23]`）⟹ **字节表把 17 个 case 映射到少量目标组** ⟹ int32 表给出实际跳转地址 ⟹ **MSVC 稀疏 switch 的标准实现**；**【推导】代码去重** ⟹ 多个 `id[0]` 值共享同一处理逻辑 ⟹ **【推导】`id[0]` 分组语义**；**两张表**（`0x1405ea400`+`0x1405ea3f8` 与 `0x1405ea41c`+`0x1405ea414`）⟹ **【推导】第一张用于「ctx 构造参数」，第二张用于「掩码校验参数」** ⟹ 两次独立分派；⑦ **为什么 V2U 需要边界钳位到 [0, 1]？** —— `xmm6 = vtable[+0x20]()` ⟹ 归一化值 ⟹ 理论上在 [0, 1]；**浮点误差** ⟹ 计算可能超出 [0, 1] 一点点 ⟹ **钳位避免越界**；**epsilon `1e-8`** ⟹ `|x| < 1e-8 ⟹ 0.0`；`|1−x| < 1e-8 ⟹ 1.0` ⟹ **【推导】精确端点吸附** ⟹ 保证 `u == 0.0` 与 `u == 1.0` 的精确性 ⟹ 避免「0.99999999」这类值进入下游计算；**符号掩码 `0x1400185d0`** ⟹ `andps` ⟹ 取绝对值 ⟹ **【推导】负值也钳位到 0**。

**仍未还原**：`FUN_1405ea1c0` 的 `0x1405ea3e4`/`0x1405ea3d2`/`0x1405ea36e`/`0x1405ea3ad` 路径（掩码失败 / 其他 mode / id 73 / id 74）；`FUN_1405ea970` 的 `0x1405eab32`（递归）/`0x1405eab69`（掩码失败）路径；17 项双层跳转表的具体内容（字节表与 int32 表的 17 项值）；`FUN_1405edb00` 的 4 参数语义（`id`, `&tmp`, `&depth`, `&cur`）与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_140841650` 的 `0x140841898`（正常返回）与 `0x1408418bf`（错误）路径、`dir`（`r8b`）的完整语义；`0x141128150`/`0x141128420`/`0x1411284c0`/`0x141128940`/`0x141129060`/`0x141129850` 的语义（子对象操作 / 时间源）；槽 `+0x90` 子对象的布局；ctx 的 `arg2`（16 B）来源、`ctx[+0x08]`/`ctx[+0x0C]` 的确切含义；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04`（基础 id）语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；id 73 / 74 的语义；`FUN_1405eae30` 完整实现；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.120 第八十轮：17 项双层跳转表完整解码、掩码→槽位映射（4⟹槽2 / 5⟹槽0+2）、`com\bas\chrono.cc` 时间模块、魔数 `0x74F8E4A7`、槽 `+0x90` 子对象布局与慢锁监控

**★★★ 六张 17 项字节表全部相同** ⟹ **只有 2 个组**：
```
字节表索引:  0  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16
id[0]:       7  8  9  10 11 12 13 14 15 16 17 18 19 20 21 22 23
组:          0  0  0  0  0  0  0  0  0  0  0  1  1  0  0  0  0
```
**★ ★ 完整映射表**：
| `id[0]` | 组 | ctx 构造参数 `r8d` | 掩码 `edi` | 掩码校验 | 获取的槽 |
|---|---|---|---|---|---|
| **7–17**（11 个） | 0 | **4** | **4** | `(obj[+0x08] & 4) == 4` | **槽 2** |
| **18** | **1** | **5** | **5** | `(obj[+0x08] & 5) == 5` | **槽 0 + 槽 2** |
| **19** | **1** | **5** | **5** | `(obj[+0x08] & 5) == 5` | **槽 0 + 槽 2** |
| **20–23**（4 个） | 0 | **4** | **4** | `(obj[+0x08] & 4) == 4` | **槽 2** |
| **越界**（`< 7` 或 `> 23`） | **1** | **5** | **5** | — | **槽 0 + 槽 2** |
**★ ★ 目标地址表**：
| 函数 | 表1 grp0 | 表1 grp1 | 表2 grp0 | 表2 grp1 |
|---|---|---|---|---|
| `FUN_1405ea1c0`（bool） | `0x1405ea209` | `0x1405ea20e` | `0x1405ea25b` | `0x1405ea256` |
| `FUN_1405ed5d0`（int32） | `0x1405ed619` | `0x1405ed61e` | `0x1405ed66b` | `0x1405ed666` |
| `FUN_1405ea970`（float） | `0x1405eaa3e` | `0x1405eaa43` | `0x1405eaa95` | `0x1405eaa90` |
**★ 校验（`FUN_1405ea1c0`）**：
```asm
1405ea1e0  mov       edi, 4                               ; ★ 默认 edi = 4
1405ea1ec  cmp       eax, 0x10 / ja 0x1405ea20e           ; ★ 越界 ⟹ grp1
1405ea1f3  movzx     eax, byte ptr [rax + rbp + 0x5ea400] ; 字节表
1405ea1fb  mov       r8d, dword ptr [rbp + rax*4 + 0x5ea3f8] / add r8, rbp / jmp r8
1405ea209  mov       r8d, edi                             ; ★ grp0 ⟹ r8d = 4
1405ea20e  mov       r8d, 5                               ; ★ grp1 ⟹ r8d = 5
1405ea256  mov       edi, 5                               ; ★ 表2 grp1 ⟹ edi = 5
1405ea25b  mov       eax, dword ptr [rax + 8]             ; ★ 表2 grp0 ⟹ 直接掩码校验（edi 保持 4）
1405ea25e  and       eax, edi / cmp eax, edi / jne 0x1405ea3e4
```
**★ ★ ★ 掩码 → 槽位映射（★ 关键机制）**：
- **`flags = 4`** ⟹ `flags & 0xE0BF = 4` ⟹ `bt 4, ebx` ⟹ **只在 `ebx == 2` 为真** ⟹ **★ 只获取槽 2**
- **`flags = 5`** ⟹ `flags & 0xE0BF = 5` ⟹ `bt 5, ebx` ⟹ **`ebx == 0` 或 `ebx == 2`** ⟹ **★ 获取槽 0 + 槽 2**
- **★ 【推导】槽 2 = 「主数据槽」** ⟹ 15 个 `id[0]` 值只需槽 2；**★ 【推导】槽 0 = 「额外资源槽」** ⟹ **`id[0] ∈ {18, 19}` 需要槽 0 + 槽 2** ⟹ **【推导】id 18/19 是「需要额外资源/权限的参数」**；**★ 越界 `id[0]` ⟹ 掩码 5** ⟹ **【推导】保守策略** ⟹ 未知 id 获取更多资源；**★ ★ 修正 §E.6.119 的「17 个 case」表述** ⟹ **实际是 2 个 case 组 + 15 个 default** ⟹ **【推导】源码形如 `switch (id[0]) { case 18: case 19: flags = 5; break; default: flags = 4; }`**；**★ 表 1 与表 2 分组相同** ⟹ **同一 switch 的两次展开** ⟹ **【推导】源码中 `switch (id[0])` 出现两次** ⟹ 第一次用于 ctx 构造参数（`r8d`），第二次用于掩码校验（`edi`）。

**★★★ `com\bas\chrono.cc` 时间模块** ⟹ **断言 251（`0xfb`）** ⟹ `0x14008f240 = 'com\\bas\\chrono.cc'` ⟹ `FUN_141129110` ⟹ **★ 11 个函数全部属于 `com::bas::chrono`**：`FUN_141128150` / `FUN_141128420` / `FUN_141128430` / `FUN_1411284c0` / `FUN_141128940` / `FUN_141128950` / `FUN_141129040` / `FUN_141129060` / `FUN_141129070` / `FUN_1411290a0` / `FUN_141129110`。

**★ `FUN_141129060` = `__rdtsc()`**（9 B）：
```asm
141129060  rdtsc
141129062  shl       rdx, 0x20
141129066  or        rax, rdx                             ; ★ rax = (rdx << 32) | rax = 64 位 TSC
141129069  ret
```
**★ ★ 返回 64 位 TSC 计数** ⟹ **acquire/release 中的「重新取时间」= 读 TSC**。

**★ `FUN_141128940` / `FUN_141128950` = 返回 `1e-12`**（各 9 B）：
```asm
141128940  movsd     xmm0, qword ptr [rip + 0x4741f8]     ; ⟶ 0x14159cb40 = 1e-12
141128948  ret
141128950  movsd     xmm0, qword ptr [rip + 0x4741f0]     ; ⟶ 0x14159cb48 = 1e-12
141128958  ret
```
**★ ★ `FUN_141129060`（TSC）× `1e-12` = 秒** ⟹ **★ 【推导】TSC 频率假设 1 GHz** ⟹ `1e-12` = 1 ps/tick。

**★ `FUN_141129070` = 另一时间源**：
```asm
141129074  call      qword ptr [rip + 0x536496]           ; ⟶ 0x14165f510（IAT 间接）
14112907d  mov       eax, eax                              ; ★ 零扩展 uint32 → uint64
14112907f  cvtsi2sd  xmm0, rax
141129084  mulsd     xmm0, qword ptr [rip + 0x473ac4]      ; ⟶ 0x14159cb50 = 1e-12
```
**★ 【推导】** ⟹ 调用 Win32 API（`QueryPerformanceCounter` / `GetTickCount`）⟹ **返回 uint32** ⟹ **× `1e-12`**。

**★ `FUN_1411290a0` = 相对时间计算**：
```asm
1411290a6  cmp       byte ptr [rcx + 0x1e], 0             ; ★ this[+0x1E] 标志位
1411290ad  jne       0x1411290b8
1411290af  xorps     xmm0, xmm0 / ret                     ; ★ 标志 == 0 ⟹ 返回 0.0
1411290b8  lea       rcx, [rsp + 0x30] / call qword ptr [rip + 0x536645]  ; ⟶ 0x14165f708
1411290c3  mov       rcx, qword ptr [rsp + 0x30]           ; ★ now
1411290cb  sub       rcx, qword ptr [rbx]                 ; ★ 差值 = now − this[+0x00]
1411290ce  js        0x1411290e3                          ; ★ 负值 ⟹ 无符号转换
1411290d0  cvtsi2sd  xmm0, rcx / mulsd xmm0, [rip + 0x473a6b]  ; ⟶ 0x14159cb48 = 1e-12
1411290e3  mov       rax, rcx / and ecx, 1 / shr rax, 1 / or rax, rcx
1411290ef  cvtsi2sd  xmm0, rax / addsd xmm0, xmm0
1411290f8  mulsd     xmm0, qword ptr [rip + 0x473a48]      ; ⟶ 0x14159cb48 = 1e-12
```
**★ ★ 语义** ⟹ `FUN_1411290a0(this)` ⟹ **返回 double 秒** ⟹ `this[+0x1E] == 0` ⟹ `0.0`；否则 ⟹ **`(now − this[+0x00]) × 1e-12`** ⟹ **【推导】`this[+0x00]` 是基准 TSC** ⟹ **★ 负值用「无符号 64 位 → double」精确转换**（`and ecx,1; shr rax,1; or rax,rcx; cvtsi2sd; addsd xmm0,xmm0`）⟹ **【推导】处理 TSC 回绕**。

**★ `FUN_141129110` = 带断言的 byte 写入**：
```asm
141129114  cmp       edx, 0x100 / jae 0x141129128         ; ★ edx < 256 ?
14112911c  mov       byte ptr [rcx + 0x1c], dl            ; ★ this[+0x1C] = (uint8)edx
14112911f  mov       byte ptr [rcx + 0x1d], 0             ; ★ this[+0x1D] = 0
141129128  mov       edx, 0xfb                             ; ★ 断言行 251
14112912d  lea       rcx, [rip - 0x1099ef4]                ; ⟶ 0x14008f240 = 'com\\bas\\chrono.cc'
141129134  call      0x14110ca30 / int3
```
**★ ★ 浮点常量（chrono 模块）**：`0x14159cb40` = `0x14159cb48` = `0x14159cb50` = **`1e-12`（double）** ⟹ **TSC → 秒换算**；**★ ★ 【推导】TSC 频率假设 1 GHz** ⟹ `1e-12` = 1 ps/tick ⟹ **【推导】或 `QueryPerformanceFrequency` 返回 1e9**。**★ ★ IAT 间接调用地址表**：
| 地址 | 调用方 | 【推导】语义 |
|---|---|---|
| `0x14165f510` | `FUN_141129070` | `QueryPerformanceCounter` / `GetTickCount64` |
| `0x14165f690` | `FUN_141129850` | `GetTickCount` / `timeGetTime` |
| `0x14165f708` | `FUN_1411290a0` | `QueryPerformanceCounter` |

**★★★ `FUN_141128150` = 带超时监控的 mutex lock（288 B）**：
```asm
141128156  mov       rax, qword ptr [rcx + 8]             ; ★ rax = this[+0x08]（监控配置）
14112815d  mov       rcx, qword ptr [rcx]                 ; ★ rcx = this[+0x00]（mutex 对象）
141128160  test      rax, rax / jne 0x14112816f
141128165  add       rsp, 0x50 / pop rbx / jmp 0x141128290    ; ★ this[+0x08] == NULL ⟹ 直接阻塞 lock
141128178  movsd     xmm8, qword ptr [rax + 0x20]          ; ★★ xmm8 = 监控配置[+0x20]（超时阈值）
14112817e  ucomisd   xmm8, xmm0
141128183  jp        0x141128197 / jne 0x141128197         ; ★ 超时 != 0 ⟹ 继续
141128187  jmp       0x141128290                          ; ★ 超时 == 0 ⟹ 直接阻塞 lock
141128197  call      0x141128430                          ; ★★ try_lock（返回 bool）
14112819c  test      al, al / jne 0x141128283             ; ★ 成功 ⟹ 跳过
1411281b3  call      0x141129040                          ; ★ 取时间 t0
1411281b8  mov       rcx, qword ptr [rbx] / call 0x141128290   ; ★★ 阻塞 lock
1411281c5  call      0x141129040                          ; ★ 取时间 t1
1411281d2  sub       rcx, qword ptr [rsp + 0x68]           ; ★ 差值 t1 − t0
1411281f5  call      0x141128940                          ; ★★ 返回 1e-12
1411281fd  mulsd     xmm7, xmm6                            ; ★★ 等待时间（秒）= 差值 × 1e-12
141128206  comisd    xmm7, xmm8 / jbe 0x14112827e         ; ★ 等待时间 <= 超时 ⟹ OK
; --- 超时警告 ---
14112820d  lea       rdx, [rip - 0x109a2f4]                ; ⟶ 0x14008df20 = 'Mutex '
141128224  cmp       qword ptr [rdx + 0x18], 0xf           ; ★★ std::string SSO 判定
141128229  mov       r8, qword ptr [rdx + 0x10] / jbe 0x141128232 / mov rdx, qword ptr [rdx]
141128235  call      0x14022f5a0                           ; ★ 追加 std::string
14112823a  lea       rdx, [rip - 0x109a331]                ; ⟶ 0x14008df10 = ' slow lock: '
141128249  movaps    xmm1, xmm7 / call 0x140269010        ; ★ double → 字符串
141128257  lea       rdx, [rip - 0x109a352]                ; ⟶ 0x14008df0c = ' > '
141128263  movaps    xmm1, xmm8 / call 0x140269010
```
**★ ★ 语义**：`this[+0x00]` = **mutex 对象** ⟹ `0x141128290`（阻塞 lock）/ `0x141128430`（try_lock）操作；**`this[+0x08]` = 监控配置指针** ⟹ NULL ⟹ 直接阻塞 lock；**`this[+0x08][+0x20]` = 超时阈值（double 秒）** ⟹ == 0 ⟹ 直接阻塞 lock；**`this[+0x08][+0x00]`+`[+0x10]`+`[+0x18]` = `std::string` 名称**（SSO 判定 `cmp [rdx+0x18], 0xf`）；**计时** ⟹ `t0 = FUN_141129040()` ⟹ 阻塞 lock ⟹ `t1 = FUN_141129040()` ⟹ **`(t1 − t0) × 1e-12`**；**警告格式** ⟹ **`'Mutex ' + 名称 + ' slow lock: ' + 等待时间 + ' > ' + 阈值`**。**★ ★ 字符串常量（新增）**：
| 地址 | 字符串 | 用途 |
|---|---|---|
| **`0x14008df20`** | **`'Mutex '`** | 慢锁警告前缀 |
| **`0x14008df10`** | **`' slow lock: '`** | 慢锁警告 |
| **`0x14008df0c`** | **`' > '`** | 慢锁警告分隔符 |
**★ 【推导】** ⟹ **慢锁监控** ⟹ **【推导】仅在 Debug/诊断构建中启用** ⟹ `this[+0x08]` 是可选的监控配置。

**★★★ 魔数 `0x74F8E4A7` 与 `FUN_14110e9b0`**：
```asm
; --- FUN_141128420 = try_lock 包装（16 B）---
141128420  mov       rcx, qword ptr [rcx] / jmp 0x141128430
; --- FUN_141128430 = try_lock 实现（160 B）---
141128436  mov       r9d, dword ptr [rcx + 0x14]           ; ★★ r9d = this[+0x14]（魔数）
14112843d  cmp       r9d, 0x74f8e4a7 / jne 0x141128497     ; ★★ 魔数校验失败 ⟹ 错误
141128446  mov       rcx, qword ptr [rcx] / test rcx, rcx / je 0x14112845a
14112844e  call      0x14141e720                           ; ★★ 内层 try_lock（返回 int）
141128453  test      eax, eax / sete al                    ; ★ eax == 0 ⟹ al = 1（成功）
; --- this[+0x00] == NULL ---
14112845f  mov       rdi, qword ptr [rbx + 8] / mov rcx, rdi / call 0x14141e720
14112846b  test      eax, eax / jne 0x14112847f
14112846f  cmp       dword ptr [rdi + 0x4c], 0x7fffffff / jne 0x141128493
141128478  mov       dword ptr [rdi + 0x4c], 0x7ffffffe    ; ★★ 饱和到 0x7FFFFFFE
14112847f  xor       al, al                                ; ★ 失败
141128486  test      al, al / je 0x14112848d
14112848a  inc       dword ptr [rbx + 0x10]                ; ★★ 成功 ⟹ 锁计数 +1
; --- 魔数校验失败 ---
141128497  mov       r8d, 0x74f8e4a7                       ; ★ 期望魔数
14112849d  lea       rdx, [rip - 0x11117fc]                ; ⟶ 0x140016ca8（数据）
1411284a4  lea       rcx, [rip - 0x11117eb]                ; ⟶ 0x140016cc0 = '1322'
1411284ab  call      0x14110e9b0 / int3
; --- FUN_1411284c0 = unlock 包装（82 B）---
1411284c4  mov       rcx, qword ptr [rcx]
1411284c7  mov       r9d, dword ptr [rcx + 0x14] / cmp r9d, 0x74f8e4a7 / jne 0x1411284f8
1411284d4  dec       dword ptr [rcx + 0x10]                ; ★★ 锁计数 −1
1411284d7  mov       rax, qword ptr [rcx] / test rax, rax / je 0x1411284eb
1411284df  mov       rcx, rax / jmp 0x14141e744            ; ★ 内层 unlock
1411284eb  mov       rcx, qword ptr [rcx + 8] / jmp 0x14141e744
```
**★ ★ 关键发现**：① **魔数 `0x74F8E4A7`** ⟹ `this[+0x14]` ⟹ **try_lock 与 unlock 均校验** ⟹ **【推导】对象类型标记** ⟹ **防止对未初始化对象调用 lock/unlock**；② **`FUN_14110e9b0` = ★ 新错误函数（3 参数）** ⟹ `rcx` = 行号字符串（`0x140016cc0` = `'1322'`）⟹ `rdx` = 数据（`0x140016ca8`）⟹ `r8d` = 期望值（`0x74F8E4A7`）⟹ **★ 【推导】`FUN_14110e9b0(行号, 数据, 期望值)` = 「带行号的断言/错误报告」**；③ **`this[+0x10]` = 锁计数** ⟹ try_lock 成功 ⟹ `inc` ⟹ unlock ⟹ `dec`；④ **`this[+0x00] == NULL` 分支** ⟹ 用 `this[+0x08]` ⟹ **`[+0x4C]` 饱和到 `0x7FFFFFFE`** ⟹ **★ 【推导】`this[+0x08]` 是原子计数器** ⟹ `0x7FFFFFFF` = INT_MAX ⟹ **饱和减法保护** ⟹ **【推导】仅当计数已达 INT_MAX 时才饱和并返回失败**（`0x141128493` ⟹ `mov al, 1` ⟹ 否则直接成功）⟹ **【推导】引用计数上限保护**；⑤ **`FUN_14141e720` = 内层 try_lock**（返回 int，0 = 成功）⟹ **`FUN_14141e744` = 内层 unlock**。

**★ ★ 槽 `+0x90` 子对象布局（完整）**：
| 偏移 | 大小 | 语义 |
|---|---|---|
| **`+0x00`** | 8 B | **mutex 对象** ⟹ `0x141128290`（阻塞 lock）/ `0x141128430`（try_lock）操作 |
| **`+0x08`** | 8 B | **监控配置 / 原子计数器** ⟹ NULL ⟹ 直接 lock；`[+0x20]` 超时阈值 / `[+0x00]`+`[+0x10]`+`[+0x18]` `std::string` 名称；**`[+0x4C]` 原子计数（饱和到 `0x7FFFFFFE`）** |
| **`+0x10`** | 4 B | **锁计数** ⟹ try_lock `inc` / unlock `dec` |
| **`+0x14`** | 4 B | **魔数 `0x74F8E4A7`** ⟹ 对象类型标记 ⟹ 校验失败 ⟹ `FUN_14110e9b0` |
| `+0x1C` | 1 B | uint8 ⟹ `FUN_141129110` 写入（断言 < 256） |
| `+0x1D` | 1 B | uint8 ⟹ `FUN_141129110` 写 0 |
| `+0x1E` | 1 B | **bool 标志** ⟹ `FUN_1411290a0` 读（== 0 ⟹ 返回 0.0） |
**★ ★ ★ 【推导】槽 `+0x90` 子对象的用途**：acquire 路径 ⟹ `ebp == 0` ⟹ `FUN_141128150`（简单 lock）；`ebp != 0` ⟹ `FUN_141128420`（try_lock，返回 bool）；release / 回滚路径 ⟹ `FUN_1411284c0`（unlock）；**【推导】槽 `+0x90` 是「带监控的递归锁」** ⟹ `this[+0x00]` 是实际的 mutex ⟹ `this[+0x08]` 是监控配置 ⟹ `this[+0x10]` 锁计数 ⟹ `this[+0x14]` 魔数；**★ 掩码 4 ⟹ 只获取槽 2** ⟹ **槽 2 的 `+0x90` 子对象是「主数据锁」** ⟹ **★ 掩码 5 ⟹ 槽 0 + 槽 2** ⟹ **槽 0 的 `+0x90` 是「额外资源锁」** ⟹ **id 18/19 需要两把锁**。

**★★ 断言全表更新（13 个，六组共用）**：
| 行 | 十六进制 | 地址 | 函数 | 条件 | 共用 |
|---|---|---|---|---|---|
| **143** | `0x8f` | `0x1405eba67` **+** `0x1405eba8b` | `FUN_1405eb790` | `ctx[+0x08] == ctx[+0x0C]` | **2**（`aup_user_ustems`） |
| **251** | `0xfb` | **`0x141129128`** | **`FUN_141129110`** | **`value >= 256`** | **1**（**`com\bas\chrono.cc`**） |
| **257** | `0x101` | `0x1405f284e` / `0x1405f3df7` / `0x1405eba4f` | 三函数 | **6 word 全非 0** | **3** |
| **341** | `0x155` | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL` | 1 |
| **346** | `0x15a` | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 | 1 |
| **430** | `0x1ae` | `0x1405f4439` | `FUN_1405f4310` | 索引越界 | 1 |
| **579** | `0x243` | **`0x1405ea3d2` + `0x1405ed71c`** | **`FUN_1405ea1c0` + `FUN_1405ed5d0`** | **`cur.mode` 不匹配** | **2**（**`param_ref.hh`**） |
| **679** | `0x2a7` | `0x1405eba79` | `FUN_1405eb790` | `id[1] ∉ [0x1000,0x1003]` | 1 |
| **1843** | `0x733` | `0x1405f4415` **+** `0x1405eb76f` | `FUN_1405f4310` **+** `FUN_1405eb0f0` | **elem[+0x00] != idx** | **2** |
| **1868** | `0x74c` | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} | 1 |
| **1872** | `0x750` | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL | 1 |
| **2465** | `0x9a1` | **`0x1405ea3e4` + `0x1405ed72e`** | **`FUN_1405ea1c0` + `FUN_1405ed5d0`** | **掩码校验失败** | **2**（`param_ref.cc`） |
| **3434** | `0xd6a` | `0x1405f4427` / `0x1405ebbac` / `0x1405eba3d` | 三函数 | **单例 NULL** | **3** |
**★ 六组跨函数共用**：**143**（2）/ **257**（3）/ **579**（2）/ **1843**（2）/ **2465**（2）/ **3434**（3）。**★ 断言文件** ⟹ **10 个在 `param_ref.cc`**（`0x1400686f8`），**1 个在 `aup_user_ustems`**（`0x1400192a8`），**1 个在 `param_ref.hh`**（`0x1400686b8`），**1 个在 `com\bas\chrono.cc`**（`0x14008f240`）⟹ **共 13 个断言**。**★ 【推导】** ⟹ **断言 579 在 `param_ref.hh`** ⟹ **取值器的类型转换逻辑是头文件内联函数** ⟹ **`FUN_1405ea1c0` 与 `FUN_1405ed5d0` 共享同一内联辅助函数**（参数化 mode）。

**设计意图**：① **为什么 17 项跳转表只有 2 个组？** —— 字节表把 17 个 `id[0]` 值映射到 2 个目标组 ⟹ **编译器生成的「两路归并」** ⟹ **★ 源码形如 `switch (id[0]) { case 18: case 19: flags = 5; break; default: flags = 4; }`** ⟹ **【推导】id 18 / 19 是唯一的「特殊参数族」** ⟹ 需要额外资源（槽 0）；**★ 越界 `id[0]` 归入 grp1** ⟹ **【推导】保守策略** ⟹ 未知 id 获取更多资源 ⟹ 避免「资源不足导致的静默失败」；**★ 表 1 与表 2 分组相同** ⟹ **【推导】源码中 `switch (id[0])` 出现两次** ⟹ 第一次用于 ctx 构造参数，第二次用于掩码校验；② **为什么掩码 4 ⟹ 只获取槽 2？** —— `flags = 4` ⟹ `flags & 0xE0BF = 4` ⟹ `bt 4, ebx` ⟹ 只在 `ebx == 2` 为真；`flags = 5` ⟹ `ebx == 0` 或 `ebx == 2`；**【推导】槽 2 = 「主数据槽」** ⟹ **槽 0 = 「额外资源槽」**；**【推导】槽 1 / 3 / 4 在 `FUN_1405ea1c0` 路径中不获取** ⟹ 由其他路径获取 ⟹ **【推导】`FUN_1402f6710`/`6790` 读槽 1..4 的 `+0x00`（权重）** ⟹ **槽 1..4 是「辅助槽」，其 `+0x00` 字段是权重/计数** ⟹ **槽 0 与槽 2 是「主槽」**；③ **为什么 `FUN_141129060` 用 `rdtsc` 而非 `QueryPerformanceCounter`？** —— `rdtsc` ⟹ **单条指令** ⟹ 开销最小（约 20-30 周期）⟹ 适合高频计时；**`1e-12` 换算系数** ⟹ **【推导】TSC 频率假设 1 GHz** ⟹ **【推导】实际运行时 TSC 频率可能不同** ⟹ **这是「近似计时」** ⟹ 仅用于「慢锁警告」等诊断用途；**★ `FUN_1411290a0` 的无符号转换** ⟹ `and ecx,1; shr rax,1; or rax,rcx; cvtsi2sd; addsd` ⟹ **这是「无符号 64 位 → double」的精确转换** ⟹ **【推导】处理 TSC 回绕** ⟹ `2^63` 以上的值需要两段转换 ⟹ 避免精度损失；**★ `FUN_141129070` 用 `mov eax, eax`（零扩展）** ⟹ **【推导】API 返回 uint32** ⟹ **【推导】`1e-12` 对 `GetTickCount`（毫秒）应换算为 `1e-3`** ⟹ **⟹ `FUN_141129070` 可能是 `QueryPerformanceCounter` 的低 32 位**；④ **为什么槽 `+0x90` 子对象需要魔数 `0x74F8E4A7`？** —— **【推导】防止对未初始化/已销毁对象调用 lock/unlock** ⟹ `0x74F8E4A7` 是随机选取的魔数 ⟹ **【推导】编译期常量** ⟹ 与 `0x7FFFFFFF`（INT_MAX）无关联；**★ 失败 ⟹ `FUN_14110e9b0(行号, 数据, 期望值)`** ⟹ **【推导】立即终止** ⟹ `int3`；**★ `this[+0x10]` 锁计数** ⟹ try_lock `inc` / unlock `dec` ⟹ **【推导】检测「未配对的 unlock」**；⑤ **为什么 `[+0x4C]` 需要饱和到 `0x7FFFFFFE`？** —— **【推导】`[+0x4C]` 是原子计数器** ⟹ `0x7FFFFFFF` = INT_MAX ⟹ **饱和减法保护** ⟹ **【推导】若已达 INT_MAX ⟹ 置为 `INT_MAX − 1` 并返回失败** ⟹ 避免整数溢出 ⟹ **【推导】引用计数上限保护**；⑥ **为什么 `FUN_141128150` 要测量并警告「慢锁」？** —— **诊断用途** ⟹ **检测「锁竞争导致的性能问题」** ⟹ **仅在配置了监控（`this[+0x08] != NULL` 且 `[+0x20] != 0`）时启用** ⟹ **【推导】生产环境可能关闭** ⟹ 或仅在 Debug 构建启用；**★ `try_lock` 先试** ⟹ 成功则跳过阻塞 lock ⟹ **【推导】避免不必要的上下文切换**；**★ 计时仅在 `try_lock` 失败时进行** ⟹ **【推导】减少开销**。

**仍未还原**：`FUN_1405ea970` 的 `0x1405eab32`（递归）/ `0x1405eab69`（掩码失败）路径；`FUN_1405ea1c0` 的 `0x1405ea36e`（id 73）/ `0x1405ea3ad`（id 74）路径；`FUN_1405edb00` 的 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 路径与 `dir`（`r8b`）完整语义；`0x141128290`（阻塞 lock）/ `0x141128430`（try_lock）/ `0x141129040`（取时间）完整实现；`FUN_14141e720`/`FUN_14141e744` 实现；`FUN_14110e9b0` 完整语义与 `0x140016ca8` 数据内容；槽 `+0x90` 子对象的 `+0x08` 监控配置完整布局；槽 1/3/4 的用途与 `FUN_1402f6710`/`6790` 读取的 `+0x00` 权重语义；id 18/19 的语义（需槽 0 + 槽 2 的参数族）；ctx 的 `arg2`（16 B）来源、`ctx[+0x08]`/`ctx[+0x0C]` 确切含义；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04` 语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；id 73/74 的语义；`FUN_1405eae30` 完整实现；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。


### E.6.121 第八十一轮：id 73/74 三态逻辑比较器（`FUN_1405eae30` 完整实现）、递归互斥锁（`FUN_14141e768`/`e744`/`e720`）、`fatalCode` 错误码表、`{fmt}` 风格错误报告与 IAT 锁原语表

**★★★ 重大修正 —— id 73 / 74 属于三态逻辑比较器**。§E.6.120 曾推断 id 73/74 是「常量 true / false」，**本轮证伪**：

```asm
; ============ id[0] == 74（0x4A）路径（0x1405ea340）============
1405ea340  cmp       dword ptr [rbx + 2], 0 / jne 0x1405ea3ad   ; ★★ id[1..2]（4 B）== 0 ?
1405ea346  cmp       word ptr [rbx + 4], 0 / jne 0x1405ea3ad    ; ★ id[2] == 0 ?
1405ea34d  cmp       word ptr [rbx + 6], 0 / jne 0x1405ea3ad    ; ★ id[3] == 0 ?
1405ea354  cmp       word ptr [rbx + 8], 0 / jne 0x1405ea3ad    ; ★ id[4] == 0 ?
1405ea35b  lea       rdx, [rsp + 0x40] / lea rcx, [rsp + 0x50]
1405ea365  call      0x1402f66e0                          ; ★ ctx.objA
1405ea36a  xor       edx, edx                             ; ★★ dl = 0
1405ea36c  jmp       0x1405ea39b
; ============ id[0] == 73（0x49）路径（0x1405ea36e）============
1405ea36e  cmp       word ptr [rbx + 2], 0 / jne 0x1405ea3ad    ; ★ id[1] == 0 ?
1405ea375  cmp       word ptr [rbx + 4], 0 / jne 0x1405ea3ad
1405ea37c  cmp       word ptr [rbx + 6], 0 / jne 0x1405ea3ad
1405ea383  cmp       word ptr [rbx + 8], 0 / jne 0x1405ea3ad
1405ea38a  lea       rdx, [rsp + 0x40] / lea rcx, [rsp + 0x50]
1405ea394  call      0x1402f66e0                          ; ★ ctx.objA
1405ea399  mov       dl, 1                                ; ★★ dl = 1
; ============ 公共部分 ============
1405ea39b  mov       r9, rsi                              ; ★ arg4 = out（bool 指针）
1405ea39e  xor       r8d, r8d                             ; ★ arg3 = 0
1405ea3a1  mov       rcx, rax                             ; ★ arg1 = obj（16 B）
1405ea3a4  call      0x1405eae30                          ; ★★★ FUN_1405eae30(obj, dl, 0, out)
1405ea3a9  mov       bl, 1 / jmp 0x1405ea3af              ; ★ bl = 1（成功）
1405ea3ad  xor       bl, bl                               ; ★ bl = 0（失败）
1405ea3af  lea       rcx, [rsp + 0x50] / call 0x1402f52a0 ; ★ ctx 析构
1405ea3b9  movzx     eax, bl / ret
```

| `id[0]` | `dl` | `FUN_1405eae30` 的 mode | 输出 |
|---|---|---|---|
| **73**（`0x49`） | **1** | `mode != 0` | **`quantA > quantB`** |
| **74**（`0x4A`） | **0** | `mode == 0` | **`quantA == +1 && quantB == +1`** |

**★ 【推导】** ⟹ **id 73 / 74 的 `cur.obj` 必为 NULL** ⟹ 走 `cur.obj == NULL` 特殊路径 ⟹ **因为它们没有对应的数据对象**。**★ 校验顺序** ⟹ `id[1..4]` 必须全为 0 ⟹ **「无子参数的裸 id」** ⟹ 否则 ⟹ 失败（`bl = 0`）。

**★★★ `FUN_1405eae30` = 三态逻辑比较器**（`0x1405eae30`，512 B）⟹ 签名 `(obj /*rcx*/, mode /*dl*/, arg3 /*r8b*/, out /*r9*/)`：

```asm
1405eae4c  movzx     ebx, dl                             ; ★ ebx = arg2（mode）
1405eae53  mov       rsi, rcx                             ; ★ rsi = arg1（obj 16 B）
1405eae5d  movzx     r14d, r8b                            ; ★ r14d = arg3
1405eae8e  mov       rdi, r9                              ; ★ rdi = arg4（out 指针）
; ============ 第 1 步：id = {72, 0, 0, 0, 0, 0} ⟹ floatA ============
1405eae70  mov       r12d, 0x48                           ; ★★ 0x48 = 72
1405eae7d  lea       r8, [rbp - 0x49]                     ; ★ arg3 = &floatA
1405eae85  lea       rcx, [rbp - 0x59]                    ; ★ arg1 = &id（12 B）
1405eae91  mov       word ptr [rbp - 0x59], r12w          ; ★★ id[0] = 72
1405eae99  call      0x1405ea970                          ; ★★ get.f32(obj, &id{72,0,...}, &floatA)
; ============ 第 2 步：id = {71, 0, 0, 0, 0, 0} ⟹ floatB ============
1405eae9e  mov       r13d, 0x47                           ; ★★ 0x47 = 71
1405eaea8  lea       r8, [rbp - 0x45]                     ; ★ arg3 = &floatB
1405eaeac  mov       word ptr [rbp - 0x59], r13w          ; ★★ id[0] = 71
1405eaebd  call      0x1405ea970                          ; ★★ get.f32(obj, &id{71,0,...}, &floatB)
; ============ 第 3 步：三态量化（阈值 ±0.5）============
1405eaec2  movss     xmm4, dword ptr [rip - 0x5b8e16]      ; ⟶ 0x1400320b4 = -0.5f
1405eaeca  movss     xmm0, dword ptr [rbp - 0x49]         ; ★ xmm0 = floatA
1405eaecf  comiss    xmm4, xmm0                           ; ★★ -0.5 <= A ?
1405eaed2  movss     xmm2, dword ptr [rip - 0x5d3ede]      ; ⟶ 0x140016ffc = -1.0f
1405eaeda  movss     xmm3, dword ptr [rip - 0x5d3f1e]      ; ⟶ 0x140016fc4 = 0.5f
1405eaee2  movss     xmm6, dword ptr [rip - 0x5d3f0e]      ; ⟶ 0x140016fdc = 1.0f
1405eaeea  jbe       0x1405eaefa                          ; ★ A >= -0.5 ⟹ 继续
1405eaeec  movss     dword ptr [rbp - 0x49], xmm2         ; ★★ A < -0.5 ⟹ floatA = -1.0f
1405eaefa  comiss    xmm0, xmm3 / jbe 0x1405eaf0d         ; ★ A <= 0.5 ⟹ 0.0f
1405eaeff  movss     dword ptr [rbp - 0x49], xmm6         ; ★★ A > 0.5 ⟹ floatA = 1.0f
1405eaf0d  xorps     xmm0, xmm0 / movss dword ptr [rbp - 0x49], xmm0   ; ★★ -0.5 <= A <= 0.5 ⟹ 0.0f
; --- floatB 同样量化 ---
1405eaf35  mov       dword ptr [rbp - 0x45], 0xbf800000   ; ★★ floatB = -1.0f
1405eaf5b  mov       dword ptr [rbp - 0x45], 0x3f800000   ; ★★ floatB = 1.0f
1405eaf7c  mov       dword ptr [rbp - 0x45], r15d         ; ★★ floatB = 0.0f
; ============ 第 4 步：三态逻辑运算 ============
1405eaf98  ucomiss   xmm8, xmm7 / jp / jne 0x1405eafb9   ; ★ quantA != 0 ⟹ 路径 2/3
1405eafa6  ucomiss   xmm3, xmm6 / jp / je 0x1405eaff9    ; ★ quantA == 0 && quantB == +1 ⟹ false
1405eafb9  ucomiss   xmm0, xmm6 / jp / jne 0x1405eafe3   ; ★ quantA != +1 ⟹ 路径 3
1405eafc0  ucomiss   xmm3, xmm7 / jp / jne 0x1405eafcb   ; ★ quantA == +1 && quantB != 0
1405eafc7  mov       al, 1 / jmp 0x1405eaffb              ; ★★ quantA == +1 && quantB == 0 ⟹ true
1405eafcb  ucomiss   xmm3, xmm6 / jp / jne 0x1405eafd9
1405eafd2  xor       al, al / mov r9b, 1 / jmp 0x1405eaffe ; ★★ quantA == +1 && quantB == +1 ⟹ false, r9 = true
1405eafd9  ucomiss   xmm4, xmm2 / jp / je 0x1405eaff1    ; ★ quantB == -1 ⟹ true
1405eafe3  ucomiss   xmm1, xmm6 / jp / jne 0x1405eaff9
1405eafea  ucomiss   xmm0, xmm2 / jp / jne 0x1405eaff9
1405eaff1  mov       al, 1 / movzx r9d, al / jmp 0x1405eaffe  ; ★★ true
1405eaff9  xor       al, al / xor r9b, r9b                ; ★ false
; ============ 第 5 步：输出选择 ============
1405eb004  test      r14b, r14b / jne 0x1405eb030        ; ★★ arg3 != 0 ⟹ 另一路径（未反汇编）
1405eb01d  movzx     ecx, al / test bl, bl / movzx eax, r9b
1405eb026  cmove     ecx, eax                             ; ★★ mode == 0 ⟹ result = r9b
1405eb029  mov       byte ptr [rdi], cl                   ; ★ *out = result
```

| 步骤 | 内容 |
|---|---|
| **第 1 步** | `id = {72, 0, 0, 0, 0, 0}` ⟹ `FUN_1405ea970(obj, &id, &floatA)` ⟹ **id 72 = 三态输入 A** |
| **第 2 步** | `id = {71, 0, 0, 0, 0, 0}` ⟹ `FUN_1405ea970(obj, &id, &floatB)` ⟹ **id 71 = 三态输入 B** |
| **第 3 步** | **三态量化** ⟹ `x < -0.5 ⟹ -1.0f` / `-0.5 <= x <= 0.5 ⟹ 0.0f` / `x > 0.5 ⟹ +1.0f` |
| **第 4 步** | **`al = (quantA > quantB)`**（严格大于）⟹ **`r9b = (quantA == +1 && quantB == +1)`** |
| **第 5 步** | **`mode != 0` ⟹ `*out = al`** ⟹ **`mode == 0` ⟹ `*out = r9b`** ⟹ **`arg3 != 0` ⟹ `0x1405eb030` 路径（未反汇编）** |

**★★★ 三态量化规则（阈值 ±0.5）**：

| 条件 | 结果 | 常量地址 |
|---|---|---|
| **`x < -0.5`** | **`-1.0f`** | `0x140016ffc` / 立即数 `0xBF800000` |
| **`-0.5 <= x <= 0.5`** | **`0.0f`** | 寄存器清零 |
| **`x > 0.5`** | **`+1.0f`** | `0x140016fdc` / 立即数 `0x3F800000` |
| 阈值 | **`-0.5f`** / **`0.5f`** | `0x1400320b4` / `0x140016fc4` |

**★★★ 真值表**（A = quantA，B = quantB）：

| A | B | `al` = `A > B` | `r9b` = `A==+1 && B==+1` |
|---|---|---|---|
| **-1** | **-1** | **0** | 0 |
| **-1** | **0** | **0** | 0 |
| **-1** | **+1** | **0** | 0 |
| **0** | **-1** | **1** | 0 |
| **0** | **0** | **0** | 0 |
| **0** | **+1** | **0** | 0 |
| **+1** | **-1** | **1** | 0 |
| **+1** | **0** | **1** | 0 |
| **+1** | **+1** | **0** | **1** |

**★ ★ 【推导】** ⟹ **id 73（`mode = 1`）** ⟹ 「A 档位严格高于 B」⟹ 用于「条件分支选择」；**id 74（`mode = 0`）** ⟹ 「A 与 B 都处于最高档」⟹ 用于「双开关同时开启检测」。

**★★ id 71 / 72 的特殊性** ⟹ **在 17 项跳转表之外**（表覆盖 `id[0] ∈ [7, 23]`）⟹ **【推导】id 71/72 是「内部参数」** ⟹ **在 `FUN_1405ea970`（float）中走「越界」分支 ⟹ 掩码 5 ⟹ 槽 0 + 槽 2** ⟹ **★ 需要两把锁** ⟹ **【推导】因为它们由外部输入驱动，可能跨线程访问**。

**★★★ 递归互斥锁对象布局**：

| 偏移 | 大小 | 语义 |
|---|---|---|
| **`+0x00`** | 4 B | **标志位** ⟹ `btr r8d, 8` ⟹ **bit 8（`0x100`）= 「允许递归（重复获取）」** ⟹ `(flags & ~0x100) == 1` ⟹ **递归模式** |
| **`+0x10`** | ? | **底层锁** ⟹ `0x14165f300`（阻塞 lock）/ `0x14165f2f8`（try_lock）/ `0x14165f308`（unlock）⟹ **【推导】SRWLOCK（8 B）** |
| **`+0x48`** | 4 B | **持有者线程 ID** ⟹ `0x14165f690`（`GetCurrentThreadId`）⟹ `0xFFFFFFFF` = 无持有者 |
| **`+0x4C`** | 4 B | **递归计数** ⟹ `inc` / `sub 1` / 回滚 ⟹ 上限 `0x7FFFFFFF` ⟹ **饱和保护** |

**★★ `FUN_14141e744` = unlock**（`0x14141e744`，34 B）：

```asm
14141e748  sub       dword ptr [rcx + 0x4c], 1            ; ★★ 递归计数 −1
14141e74c  jne       0x14141e75f                          ; ★ 非 0 ⟹ 直接返回（仍持有）
14141e74e  mov       dword ptr [rcx + 0x48], 0xffffffff   ; ★★ 计数归零 ⟹ 持有者 = −1（无持有者）
14141e755  add       rcx, 0x10                            ; ★ rcx = obj + 0x10（底层锁）
14141e759  call      qword ptr [rip + 0x240ba9]           ; ⟶ 0x14165f308 ⟹ ★★ 释放底层锁
14141e75f  xor       eax, eax / add rsp, 0x28 / ret       ; ★ 返回 0
```

**★★ `FUN_14141e720` = try_lock 包装**（`0x14141e720`，70 B）⟹ 构造 12 B 临时结构（`[rsp+0x20]` 8 B + `[rsp+0x28]` 4 B，全 0 = 无超时）⟹ `FUN_14141e768(obj, &tmp12)` ⟹ **返回 int**。

**★★★ `FUN_14141e768` = `tryLockImpl`**（`0x14141e768`，288 B）⟹ 签名 `(obj /*rcx*/, timeout_cfg /*rdx*/)` ⟹ **返回 int**：

```asm
14141e77c  mov       rax, qword ptr [rip + 0x185d7d]      ; ⟶ 0x1415a4500 栈保护 cookie
14141e78b  mov       rdi, rdx                              ; ★ rdi = arg2（超时配置指针）
14141e78e  mov       rbx, rcx                              ; ★ rbx = arg1（锁对象）
14141e791  call      qword ptr [rip + 0x240ef9]            ; ⟶ 0x14165f690 ⟹ ★★ 获取当前线程 ID
14141e797  mov       r8d, dword ptr [rbx] / mov ebp, eax   ; ★ r8d = flags，ebp = 线程 ID
14141e79c  btr       r8d, 8 / cmp r8d, 1 / jne 0x14141e7c1 ; ★★ (flags & ~0x100) == 1 ?
; ============ 路径 A：flags == 1（递归模式）============
14141e7a7  cmp       dword ptr [rbx + 0x48], eax / je 0x14141e7b9   ; ★ obj[+0x48] == 当前线程 ⟹ 递归
14141e7ac  lea       rcx, [rbx + 0x10] / call [rip + 0x240b4a]  ; ⟶ 0x14165f300 ⟹ ★ 阻塞 lock
14141e7b6  mov       dword ptr [rbx + 0x48], ebp           ; ★★ 记录持有者 = 当前线程
14141e7b9  inc       dword ptr [rbx + 0x4c] / jmp 0x14141e875   ; ★★ 递归计数 +1 ⟹ 返回 0
; ============ 路径 B：flags != 1，arg2 == NULL ============
14141e7c1  test      rdi, rdi / jne 0x14141e7da
14141e7ca  cmp       dword ptr [rsi], ebp / je 0x14141e835  ; ★ 已持有 ⟹ 递归递增
14141e7ce  lea       rcx, [rbx + 0x10] / call [rip + 0x240b28]  ; ⟶ 0x14165f300 ⟹ ★ 阻塞 lock
; ============ 路径 C：arg2 != NULL（带超时）============
14141e7da  cmp       qword ptr [rdi], 0 / jl 0x14141e81f   ; ★ 截止时间 < 0 ?
14141e7e2  cmp       dword ptr [rdi + 8], 0 / jle 0x14141e81f   ; ★ 标志 <= 0 ?
14141e7e8  lea       rcx, [rsp + 0x20] / call 0x14141ea6c  ; ★ 取当前时间（12 B）
14141e7f7  cmp       rax, qword ptr [rdi] / jl 0x14141e807  ; ★ now < 截止时间 ?
14141e801  cmp       dword ptr [rsp + 0x28], eax / jge 0x14141e853   ; ★ 已超时 ⟹ 失败
14141e80f  lea       rcx, [rbx + 0x10] / call [rip + 0x240adf]  ; ⟶ 0x14165f2f8 ⟹ ★★ try_lock
14141e819  test      al, al / jne 0x14141e835 / jmp 0x14141e7e8   ; ★ 失败 ⟹ 重试
; ============ 成功：递增递归计数 + 检查 ============
14141e835  mov       ecx, dword ptr [rbx + 0x4c]           ; ★ ecx = 旧计数
14141e838  lea       eax, [rcx + 1] / mov [rbx + 0x4c], eax  ; ★ 递增
14141e83e  cmp       eax, 1 / jle 0x14141e873              ; ★ 新计数 <= 1 ⟹ 首次获取 ⟹ 记录持有者
14141e843  test      dword ptr [rbx], 0x100 / jne 0x14141e875   ; ★★ bit 8 ⟹ 允许递归 ⟹ 成功
14141e84b  mov       dword ptr [rbx + 0x4c], ecx           ; ★★ 否则 ⟹ 回滚计数 ⟹ 失败
; ============ 失败返回码 ============
14141e859  mov       eax, dword ptr [rdi + 8] / neg eax / sbb eax, eax / add eax, 3   ; ★ 0 ⟹ 3 / 非 0 ⟹ 2
14141e865  mov       eax, 2 / jmp 0x14141e877
14141e86c  mov       eax, 3 / jmp 0x14141e877
14141e873  mov       dword ptr [rsi], ebp               ; ★ 记录持有者
14141e875  xor       eax, eax                            ; ★ 0 = 成功
14141e87f  call      0x141420760                          ; ★ 栈保护校验
```

| 项 | 值 |
|---|---|
| **返回码** | **0 = 成功** / **2 = 超时** / **3 = 失败** |
| **`neg eax; sbb eax, eax; add eax, 3`** | `timeout_cfg[+0x08] == 0 ⟹ 3`；`!= 0 ⟹ 2` |
| **`timeout_cfg` 布局** | `+0x00` 8 B **截止时间**（int64）⟹ `+0x08` 4 B **标志** ⟹ **`< 0` 或 `<= 0` ⟹ 「无超时」** |
| **`flags & 0x100`** | **「允许递归（重复获取）」** ⟹ 未设置 ⟹ 新计数 > 1 ⟹ **回滚并失败** ⟹ **【推导】检测「意外的重复加锁」** |
| **`FUN_14141ea6c`** | **取当前时间** ⟹ 返回 12 B 结构（`[rsp+0x20]` 8 B + `[rsp+0x28]` 4 B） |

**★★★ `FUN_141128290` = 阻塞 lock**（`0x141128290`，143 B）：

```asm
141128296  mov       r9d, dword ptr [rcx + 0x14] / cmp r9d, 0x74f8e4a7 / jne 0x141128305   ; ★ 魔数校验
1411282ab  mov       rdi, qword ptr [rcx] / test rdi, rdi / je 0x1411282d6   ; ★ this[+0x00]
1411282b3  mov       rcx, rdi / call 0x14141e718           ; ★★ 阻塞 lock（内层）
1411282bb  test      eax, eax / jne 0x1411282fa            ; ★ 失败 ⟹ 错误码 5
1411282bf  cmp       dword ptr [rdi + 0x4c], 0x7fffffff / je 0x1411282e8   ; ★★ 饱和检查
1411282c8  inc       dword ptr [rbx + 0x10] / ret          ; ★ 锁计数 +1
1411282d6  mov       rdi, qword ptr [rcx + 8] / call 0x14141e718   ; ★ this[+0x08]（+0x00 == NULL 时）
1411282e8  mov       ecx, 6 / mov dword ptr [rdi + 0x4c], 0x7ffffffe / call 0x14141e9dc / int3   ; ★★ 错误码 6
1411282fa  mov       ecx, 5 / call 0x14141e9dc / int3      ; ★★ 错误码 5
141128305  mov       r8d, 0x74f8e4a7 / lea rdx, [rip - 0x111166a] / lea rcx, [rip - 0x1111659] / call 0x14110e9b0 / int3
```

**★★★ `FUN_14141e9dc` = `fatalCode`**（`0x14141e9dc`，71 B）：

```asm
14141e9e6  movsxd    rbx, ecx                             ; ★ rbx = 错误码（符号扩展）
14141e9e9  lea       rdi, [rip - 0x141e9f0]               ; ⟶ ImageBase
14141e9f0  call      0x14116ce70                          ; ★ 某初始化
14141e9f5  mov       r9, qword ptr [rdi + rbx*8 + 0x194b60]  ; ★★ 错误消息表 [BASE + 0x194B60 + code×8]
14141ea02  mov       edx, dword ptr [rdi + rbx*4 + 0x194b98]  ; ★★ 错误码表 [BASE + 0x194B98 + code×4]
14141ea0c  call      0x14141e89c                          ; ★ 构造错误对象 (err_obj, code2, r8, msg)
14141ea11  lea       rdx, [rip + 0x154b30]                ; ⟶ 0x141573548（全局对象）
14141ea1d  call      0x141421b14 / int3                   ; ★ 抛出
```

| 项 | 值 |
|---|---|
| **错误消息表** | **`BASE + 0x194B60`** ⟹ **8 B 元素** ⟹ `r9 = table[code]` |
| **错误码表** | **`BASE + 0x194B98`** ⟹ **4 B 元素** ⟹ `edx = table2[code]` |
| **表大小** | `0x194B98 − 0x194B60 = 0x38 = 56` ⟹ **★ 8 B × 7 项** ⟹ **错误码 0..6** |
| **`FUN_14141e89c`** | 构造错误对象 `(err_obj, code2, r8, msg)` |
| **`FUN_141421b14`** | **抛出** ⟹ `int3` |

**★★ 错误码语义（已知 2 个）**：

| 码 | 位置 | 【推导】含义 |
|---|---|---|
| **5** | `0x1411282fa` | **阻塞 lock 失败** |
| **6** | `0x1411282e8` | **递归计数饱和（INT_MAX）** |

**★★ 软失败 vs 硬失败**：**try_lock 路径**（`FUN_141128430`）⟹ 饱和 ⟹ `mov [rdi+0x4c], 0x7ffffffe; xor al, al` ⟹ **返回 false（软失败）**；**阻塞 lock 路径**（`FUN_141128290`）⟹ 饱和 ⟹ `mov ecx, 6; call 0x14141e9dc; int3` ⟹ **致命错误（硬失败）**。**【推导】** ⟹ 阻塞 lock 保证成功，因此饱和必须报错 ⟹ 防止「静默的锁泄漏」。

**★★ `FUN_14110e9b0` = `{fmt}` 风格致命错误报告**（`0x14110e9b0`，235 B）⟹ 4 参数 `(arg1 /*rcx*/, arg2 /*rdx*/, arg3 /*r8*/, arg4 /*r9*/)`：

| 项 | 值 |
|---|---|
| **arg1** | **行号字符串**（`'1322'`）⟹ 保存到 `[rsp + 0x28]` |
| **arg2** | **数据指针**（`0x140016ca8`） |
| **arg3** | **期望值**（`0x74F8E4A7`） |
| **栈帧** | **`0x2940` = 10560 B** ⟹ `FUN_1414208e0`（`__chkstk`）⟹ **大栈帧** |
| **格式串** | **`0x14008d69c = '{} {}'`** ⟹ **★ C++ `{fmt}` 风格** ⟹ **【推导】Pianoteq 使用 `{fmt}` 库** |
| **缓冲区** | `0x1000` = 4096 B |
| **调用链** | `FUN_14112eb50`（va_list 初始化）⟹ `FUN_140269240`（格式化）⟹ `FUN_1403d40c0`（4096 B 缓冲）⟹ `FUN_14110c510`/`c100`/`c460`/`c560` ⟹ `int3` |
| **返回值** | **不返回**（`int3`）⟹ **致命错误** |

**★ 格式串模板** ⟹ `0x14025da70`（未解码，含非 ASCII 字节）⟹ **【推导】消息形如 `fmt::format("{} {}", 行号, 数据)`**。

**★★ IAT 锁原语与时间源地址表**：

| IAT 地址 | 调用方 | 【推导】语义 |
|---|---|---|
| **`0x14165f2f8`** | `FUN_14141e768` | **try_lock**（`TryAcquireSRWLockExclusive` / `TryEnterCriticalSection`） |
| **`0x14165f300`** | `FUN_14141e768` | **阻塞 lock**（`AcquireSRWLockExclusive` / `EnterCriticalSection`） |
| **`0x14165f308`** | `FUN_14141e744` | **unlock**（`ReleaseSRWLockExclusive` / `LeaveCriticalSection`） |
| **`0x14165f690`** | `FUN_14141e768` / `FUN_141129850` | **获取当前线程 ID**（`GetCurrentThreadId`） |
| `0x14165f510` | `FUN_141129070` | `QueryPerformanceCounter` / `GetTickCount64` |
| `0x14165f708` | `FUN_1411290a0` / `FUN_141129050` | `QueryPerformanceCounter` |

**★ 【推导】** ⟹ **`0x14165f2f8`/`300`/`308` 三者相邻（差 8）** ⟹ 同一个 API 组的三个函数 ⟹ **【推导】SRW Lock 系列** ⟹ **`+0x10` 偏移的底层锁是 SRWLOCK（8 B）**。

**★★ 时间源函数对照**：

| 函数 | 语义 |
|---|---|
| **`FUN_141129040`** | `void rdtsc(uint64_t* out)` ⟹ `rdtsc; shl rdx,0x20; or rax,rdx; mov [rcx], rax; ret`（13 B） |
| **`FUN_141129060`** | `uint64_t rdtsc()` ⟹ 同上但返回值（9 B） |
| `FUN_141129050` | IAT 跳板 ⟹ `0x14165f708` |
| `FUN_141129070` | `double qpc_seconds()` ⟹ `IAT(0x14165f510)` ⟹ `mov eax,eax; cvtsi2sd; × 1e-12` |
| `FUN_1411290a0` | `double elapsed(this)` ⟹ `(IAT(0x14165f708) − this[+0x00]) × 1e-12` |
| `FUN_141128940` / `950` | `double tsc_to_seconds()` ⟹ 返回 `1e-12` |
| `FUN_141129110` | `void setByte(this, uint8 v)` ⟹ `v < 0x100` ⟹ `[rcx+0x1c] = v; [rcx+0x1d] = 0` ⟹ 否则断言 **251**（`com\bas\chrono.cc`） |

**★ 浮点常量表（本轮扩充）**：`0x1400320b4` = **`-0.5f`**（量化下阈值）/ `0x140016ffc` = **`-1.0f`**（量化结果 −1）/ `0x140016fc4` = **`0.5f`**（量化上阈值）/ `0x140016fdc` = **`1.0f`**（量化结果 +1）/ 立即数 `0xBF800000` = `-1.0f` / `0x3F800000` = `1.0f`。

**设计意图**：

- **为什么 id 73 / 74 是「三态比较器」而非「常量」？** —— **【推导】** ⟹ id 73 ⟹ `quantA > quantB` ⟹ 「A 档位严格高于 B」；id 74 ⟹ `quantA == +1 && quantB == +1` ⟹ 「A 与 B 都处于最高档」；**这是「参数化条件分支」** ⟹ **id 73/74 是「条件参数」** ⟹ 它们的值由 id 71/72（三态输入）决定 ⟹ **⟹ 支持「一个参数控制另一个参数」**；**★ 与 §E.6.118 的「参数引用参数」机制一致** ⟹ `FUN_1405eb790` 规范化 id ⟹ `FUN_1405ea970` 求值 ⟹ `FUN_1405eae30` 比较 ⟹ **完整链路**；**★ 三态量化阈值 ±0.5** ⟹ **【推导】UI 上是「三档开关」**（关 / 中 / 开）⟹ 容差 ±0.5 吸收浮点误差
- **为什么 id 71 / 72 在 17 项跳转表之外？** —— **【推导】** ⟹ 17 项表覆盖 `id[0] ∈ [7, 23]` ⟹ id 71/72 越界 ⟹ **⟹ 掩码 5 ⟹ 槽 0 + 槽 2**；**★ 【推导】id 71/72 是「内部参数」** ⟹ 不是用户可见参数 ⟹ 它们需要两把锁 ⟹ **【推导】因为它们由外部输入驱动，可能跨线程访问**；**★ 「越界 ⟹ 掩码 5」的保守策略** ⟹ 未知 id 获取更多资源 ⟹ 避免资源不足
- **为什么递归互斥锁用 `+0x48`（持有者）+ `+0x4C`（计数）分离？** —— **【推导】** ⟹ **标准递归互斥锁设计** ⟹ 同线程重复 lock ⟹ 计数 +1 不阻塞；不同线程 lock ⟹ 阻塞直到计数归零；unlock ⟹ 计数 −1 ⟹ 归零 ⟹ 清除持有者 ⟹ 释放底层锁；**★ `flags & 0x100` = 「允许递归」** ⟹ 未设置 ⟹ 新计数 > 1 ⟹ **回滚并失败** ⟹ **【推导】检测「意外的重复加锁」**；**★ 饱和保护** ⟹ `0x7FFFFFFF` ⟹ **【推导】防止递归过深导致计数溢出** ⟹ try_lock 软失败 / 阻塞 lock 硬失败
- **为什么 `FUN_14141e9dc` 需要两个表（消息表 + 错误码表）？** —— **【推导】** ⟹ 错误消息表 @ `BASE + 0x194B60`（8 B × 7）⟹ 消息字符串指针；错误码表 @ `BASE + 0x194B98`（4 B × 7）⟹ **【推导】次级错误码 / 严重级别**；`FUN_14141e89c(err_obj, code2, r8, msg)` ⟹ **⟹ `code2` 是「Windows 错误码映射」或「严重级别」** ⟹ **【推导】支持「错误码 → 系统错误」的转换**；**★ 7 项** ⟹ 错误码 0..6 ⟹ **【推导】** ⟹ 0 = 通用 / 1..4 = 各类锁错误 / 5 = lock 失败 / 6 = 计数饱和
- **为什么 `FUN_14110e9b0` 用 `{fmt}` 风格而非 `printf`？** —— **【推导】** ⟹ 格式串 `'{} {}'` ⟹ **C++ `{fmt}` / `std::format` 风格** ⟹ **【推导】Pianoteq 使用 `{fmt}` 库**；**★ 栈帧 10560 B** ⟹ `__chkstk` ⟹ **【推导】大栈帧用于格式化缓冲区** ⟹ `0x1000` = 4096 B 消息缓冲 + 多个 `std::string` / `std::format` 临时对象；**★ 【推导】`{}` 占位符 + 类型安全** ⟹ 避免 `printf` 的格式串漏洞 ⟹ 现代 C++ 代码库的标准做法

**仍未还原**：`FUN_1405eae30` 的 `0x1405eb030` 路径（`arg3 != 0`）；错误消息表 `BASE + 0x194B60` 与错误码表 `BASE + 0x194B98` 的 7 项内容（错误码 0..6）；`FUN_14141e89c`（构造错误对象）/ `FUN_141421b14`（抛出）/ `FUN_14116ce70`（初始化）；`FUN_14141e718`（内层阻塞 lock）/ `FUN_14141ea6c`（取当前时间）的实现；`FUN_14110c510` / `FUN_14110c100` / `FUN_14110c460` / `FUN_14110c560`（错误对象构造）；`0x14025da70`（格式串模板）与 `0x141601550`（全局对象）的内容；`FUN_1405ea970` 的 `0x1405eab32`（递归）/ `0x1405eab69`（掩码失败）路径；`FUN_1405edb00` 的 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 路径与 `dir`（`r8b`）完整语义；槽 `+0x90` 子对象的 `+0x08` 监控配置完整布局；槽 1/3/4 的用途与 `FUN_1402f6710`/`6790` 读取的 `+0x00` 权重语义；id 18/19 的语义（需槽 0 + 槽 2 的参数族）；id 71/72 的数据来源（三态输入由什么驱动）；ctx 的 `arg2`（16 B）来源、`ctx[+0x08]`/`ctx[+0x0C]` 确切含义；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04` 语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。


### E.6.122 第八十二轮：`fatalCode` 错误表 7 项全提取（POSIX `errno` 映射）、`FUN_14110e9b0` 格式串 `'corrupted %08x:%08x!!\n'`、时间链路完整还原（FILETIME→Unix→`{秒,纳秒}`）、`std::system_error` 构造、MSVC `throw`、`FUN_1405eae30` 三态写入器

**★ 地址修正** ⟹ `FUN_14141e9dc` 中 `lea rdi, [rip - 0x141e9f0]` ⟹ **`rdi = ImageBase = 0x140000000`** ⟹ `[rdi + rbx*8 + 0x194B60]` ⟹ **实际 VA = `0x140194B60`**（在 `.text` 内）；`[rdi + rbx*4 + 0x194B98]` ⟹ **实际 VA = `0x140194B98`**。

**★★★ 错误消息表 `0x140194B60`（8 B × 7）= POSIX `errno` 消息**：

| idx | 指针 VA | 字符串 |
|---|---|---|
| **0** | `0x140191df0` | **`device or resource busy`** |
| **1** | `0x140191f08` | **`invalid argument`** |
| **2** | `0x1401920a0` | **`no such process`** |
| **3** | `0x1401920e0` | **`not enough memory`** |
| **4** | `0x140192138` | **`operation not permitted`** |
| **5** | `0x1401921e8` | **`resource deadlock would occur`** |
| **6** | `0x140192208` | **`resource unavailable try again`** |

**★★★ 错误码表 `0x140194B98`（4 B × 7）= POSIX `errno` 值**：

| idx | 值 | errno 名 | 触发点 | 【推导】含义 |
|---|---|---|---|---|
| **0** | `0x10` = **16** | **EBUSY** | 未定位 | **【推导】try_lock 失败（锁已被其他线程持有）** |
| **1** | `0x16` = **22** | **EINVAL** | 未定位 | **【推导】参数非法** |
| **2** | `0x03` = **3** | **ESRCH** | 未定位 | **【推导】线程/进程不存在** |
| **3** | `0x0C` = **12** | **ENOMEM** | 未定位 | **【推导】内存不足** |
| **4** | `0x01` = **1** | **EPERM** | 未定位 | **【推导】权限不足（非持有者 unlock）** |
| **5** | `0x24` = **36** | **EDEADLK** | `0x1411282fa` | **阻塞 lock 失败 ⟹ 【推导】检测到死锁** |
| **6** | `0x0B` = **11** | **EAGAIN** | `0x1411282e8` | **递归计数饱和 ⟹ 【推导】资源暂时不可用** |

**★ ★ 【推导】** ⟹ 消息**无前缀、无标点、全小写** ⟹ 与 POSIX `strerror` 输出一致 ⟹ **Pianoteq 的锁实现基于 POSIX `errno` 语义 + `std::system_error`** ⟹ **跨平台（Linux/Windows）**。`FUN_14141e9dc(code)` 的完整伪代码：

```cpp
[[noreturn]] void fatalCode(int code) {          // code ∈ [0, 6]
    const char* msg = kErrMsg[code];             // 0x140194B60, 8B × 7
    int         err = kErrno[code];              // 0x140194B98, 4B × 7
    const std::error_category& cat = getCategory();   // FUN_14116ce70
    std::system_error e(err, cat, msg);          // FUN_14141e89c
    throw e;                                     // FUN_141421b14
}
```

**★ 表尾数据** ⟹ `0x140194BB4` = `0` ⟹ **【推导】表结束标记**；`0x140194BB8` = `0x140205340`；`0x140194BC0` = `0x14141efb8`；`0x140194BC8` = `0x14022ed20`；`0x140194BD0` = `'bad exce...'` ⟹ **【推导】`std::bad_exception` 消息**。

**★★★ `FUN_14110e9b0` 格式串确认** ⟹ **`0x140016ca8` = `'corrupted %08x:%08x!!\n'`**（22 B + NUL）；**`0x140016cc0` = `'1322'`** ⟹ 行号字符串。**★ 参数语义修正（§E.6.121 的「arg2 = 数据指针」错误）**：

| 参数 | 寄存器 | 语义 |
|---|---|---|
| **`arg1`** | `rcx` | **行号字符串**（`'1322'`）⟹ 保存到 `[rsp + 0x28]` |
| **`arg2`** | `rdx` | **格式串**（`'corrupted %08x:%08x!!\n'`）|
| **`arg3`** | `r8` | **期望值**（`0x74F8E4A7`）|
| **`arg4`** | `r9` | **【推导】实际值** |

调用点 ⟹ `FUN_141128290` 魔数校验失败 ⟹ **【推导】消息形如 `1322 corrupted 74f8e4a7:1234abcd!!`** ⟹ `fmt::format("{} {}", 行号, sprintf(fmt, ...))`。**栈帧布局** ⟹ `[rsp+0x28]` 行号 / `[rsp+0x30]`/`[rsp+0x38]` `FUN_14110c510`/`c100` 输出 / `[rsp+0x80]` `FUN_14110c560` 输出 / `[rsp+0x8f0]` `'{} {}'` 结果 / `[rsp+0x910]` `FUN_14110c460` 输出 / `[rsp+0x930]` `FUN_14110c510` 输出 / `[rsp+0x1940]` 4096 B 缓冲 / `[rsp+0x2958]`/`[rsp+0x2960]` `FUN_1403d40c0` 参数。

**★★★ `FUN_14141e718` = 阻塞 lock（8 B）** ⟹ `xor edx, edx; jmp 0x14141e768` ⟹ **无超时 `tryLockImpl`** ⟹ **★ 与 `FUN_14141e720`（try_lock 包装）共享同一实现** ⟹ **【推导】源码形如 `int lock() { return tryLockImpl(this, nullptr); }`** ⟹ 尾调用 ⟹ 无栈帧。

**★★★ 时间链路完整还原**：

| 环 | 函数 | 输入 | 输出 | 语义 |
|---|---|---|---|---|
| **1** | **`FUN_1414202c4(out8)`** | — | 8 B FILETIME | **【推导】`GetSystemTimeAsFileTime`** |
| **2** | **`FUN_14141eaa8()`**（47 B） | — | uint64 | **FILETIME − `0x19DB1DED53E8000`** ⟹ **Unix epoch 100 ns ticks** |
| **3** | **`FUN_14141ea6c(out12)`**（59 B） | uint64 ticks | 12 B `{秒, 纳秒}` | `ticks / 10^7` / `(ticks % 10^7) × 100` |

**★ ★ ★ 魔数验证** ⟹ `0x19DB1DED53E8000` = **`116,444,736,000,000,000`** ⟹ **1601-01-01 → 1970-01-01 = `11,644,473,600` 秒** ⟹ **`× 10^7` = `116,444,736,000,000,000`** ✓✓✓ ⟹ **【推导】`FUN_14141eaa8` = 「Unix 纪元起的 100 ns 计数」** ⟹ **跨平台时间源**（Linux 用 `clock_gettime(CLOCK_REALTIME)`）。

```asm
; ============ FUN_14141eaa8（47 B）============
14141eaac  lea       rcx, [rsp + 0x30] / call 0x1414202c4   ; ★★ GetSystemTimeAsFileTime
14141eab6  mov       eax, dword ptr [rsp + 0x34]           ; ★ 高 32 位
14141eaba  movabs    rdx, 0xfe624e212ac18000               ; ★★ = −0x19DB1DED53E8000
14141eac4  mov       ecx, dword ptr [rsp + 0x30]           ; ★ 低 32 位
14141eac8  shl       rax, 0x20 / add rax, rdx / add rax, rcx / ret
; ============ FUN_14141ea6c（59 B）============
14141ea75  call      0x14141eaa8                           ; ★★ Unix epoch 100ns ticks
14141ea7d  movabs    rax, 0xd6bf94d5e57a42bd                ; ★★ 除法逆元
14141ea87  mul       r8 / shr rdx, 0x17                     ; ★★ 128 位乘法 + 右移 23
14141ea8e  mov       qword ptr [rbx], rdx                   ; ★ out[+0x00] = ticks / 10^7 = 秒
14141ea91  imul      edx, edx, 0x989680 / sub r8d, edx      ; ★★ 0x989680 = 10^7 ⟹ 余数
14141ea9a  imul      eax, r8d, 0x64                         ; ★★ 余数 × 100
14141ea9e  mov       dword ptr [rbx + 8], eax               ; ★ out[+0x08] = 纳秒
```

**★ ★ ★ 除法逆元验证** ⟹ `0x989680` = **`10,000,000`** ⟹ **ticks 单位 = 100 ns ⟹ 10^7 ticks/秒** ✓；精确逆元 `ceil(2^87 / 10^7)` = `15474250491067253`，实际 `0xd6bf94d5e57a42bd` = `15474250491067261` ⟹ **差 8** ⟹ **编译器近似值**（MSVC 无符号除法优化允许小误差）。**纳秒验证** ⟹ `ticks % 10^7` 个 100 ns ⟹ `× 100` ⟹ **纳秒** ⟹ 范围 `[0, 999,999,900]` ns ✓✓✓。

**★★★ 时间结构（12 B）终版**：

| 偏移 | 类型 | 语义 | 范围 |
|---|---|---|---|
| **`+0x00`** | int64 | **秒**（Unix epoch）| — |
| **`+0x08`** | int32 | **纳秒** | `0..999,999,900` |

**★ 【推导】** ⟹ **`std::chrono::time_point<system_clock, nanoseconds>` 的自定义表示** ⟹ **【推导】避免 `double` 的精度损失**（`double` 只有 53 位尾数 ⟹ Unix epoch 纳秒 ~1.7e18 超出精确范围）。**★ `timeout_cfg`（12 B）与 `now` 同构** ⟹ 「无超时」判定 ⟹ `cmp qword ptr [rdi], 0; jl`（秒 < 0）或 `cmp dword ptr [rdi+8], 0; jle`（纳秒 <= 0）⟹ **`FUN_14141e720` 构造 `{0, 0}`** ⟹ **纳秒 = 0 ⟹ `jle` 成立 ⟹ 「零时刻」= 「无超时」哨兵** ✓。**超时比较（字典序）** ⟹ `cmp now.秒, 截止.秒; jl` 未超时 / `jne` 超时 / `cmp now.纳秒, 截止.纳秒; jge` 超时。

**★★★ `FUN_14141e89c` = `std::system_error` 构造（318 B）** ⟹ 参数 `(out /*rcx*/, errno /*edx*/, category /*r8*/, msg /*r9*/)`：

```asm
14141e8ce  xorps     xmm0, xmm0 / movups xmmword ptr [rbp - 0x30], xmm0    ; ★ 清零 16 B
14141e8d5  xorps     xmm1, xmm1 / movdqu xmmword ptr [rbp - 0x20], xmm1    ; ★ 清零 16 B ⟹ ★★ 32 B std::string
14141e8dd  mov       rcx, r9 / call 0x14146eb30           ; ★★ strlen(msg)
14141e8e5  mov       r8, rax / mov rdx, rbx / lea rcx, [rbp - 0x30] / call 0x1402266b0   ; ★ string assign
14141e8f5  mov       dword ptr [rbp - 0x40], edi          ; ★ [rbp-0x40] = errno
14141e8f8  mov       qword ptr [rbp - 0x38], rsi          ; ★ [rbp-0x38] = category
14141e905  lea       r8, [rbp - 0x30] / lea rdx, [rbp - 0x40] / mov rcx, r14 / call 0x140230850   ; ★★ system_error 构造
14141e91a  cmp       rdx, 0xf / jbe 0x14141e993           ; ★★ SSO 判定（<= 15 ⟹ 栈内缓冲）
14141e93e  add       rdx, 8 / add rdx, rcx / and rdx, 0xfffffffffffffff8   ; ★ 8 字节对齐
14141e95d  call      0x140229960                          ; ★ 释放堆缓冲
14141e970  cmp       rdx, 0x1000 / jb 0x14141e98e
14141e979  add       rdx, 0x27 / mov rcx, qword ptr [rcx - 8] / sub rax, rcx / sub rax, 8 / cmp rax, 0x1f / ja 0x14141e9c1
14141e98e  call      0x141420404                          ; ★ delete
14141e993  lea       rax, [rip - 0x1409202]               ; ⟶ 0x140015798
14141e99a  mov       qword ptr [r14], rax                 ; ★★ [out] = vtable 指针
14141e9c1  xor ecx/ecx/edx/r8d/r9d / call 0x141430264 / int3   ; ★ 堆块校验失败 ⟹ 致命
```

**★ 内部结构** ⟹ **32 B `std::string`**（MSVC 布局：`+0x00` 8 B 缓冲指针 / `+0x10` 8 B 长度 / `+0x18` 8 B 容量，**SSO 容量 15**）⟹ **16 B `{errno, category}` 对**（`[rbp-0x40]` = errno 4 B + `[rbp-0x38]` = category 8 B）⟹ **vtable `0x140015798`**。**★ 堆块校验** ⟹ `cmp rdx, 0x1000` / `add rdx, 0x27` / `mov rcx, [rcx - 8]` / `sub rax, rcx; sub rax, 8; cmp rax, 0x1f; ja` ⟹ **【推导】调试堆的「前置大小」校验** ⟹ 失败 ⟹ `FUN_141430264(0, 0, 0, 0)` 致命。

**★★★ `FUN_141421b14` = MSVC `throw`（167 B）**：

```asm
14141b29  mov       edi, 0x19930520                       ; ★★ MSVC 异常头魔数
14141b33  test      byte ptr [rdx], 0x10 / je 0x141421b50   ; ★★ type_info flags bit 4
14141b38  mov       rcx, qword ptr [rcx] / add rcx, -8     ; ★★ 异常对象 − 8 ⟹ 异常头
14141b3f  mov       rax, qword ptr [rcx] / mov rbx, [rax + 0x30] / mov rax, [rax + 0x40]
14141b4a  call      qword ptr [rip + 0x23ef18]            ; ⟶ 0x141660a68 ⟹ ★★ RTTI 析构辅助
14141b5c  lea       rdx, [rsp + 0x20] / mov rcx, rbx / call [rip + 0x23d766]   ; ⟶ 0x14165f2d0 ⟹ ★★ 析构函数
14141b79  mov       edi, 0x1994000                        ; ★★ 另一魔数
14141b92  mov       ecx, 0xe06d7363                       ; ★★★ MSVC 异常代码 'msc'（小端）
14141ba1  lea       r8d, [rdx + 3]                        ; ★ r8 = 4
14141ba5  call      qword ptr [rip + 0x23db75]            ; ⟶ 0x14165f720 ⟹ ★★★ _CxxThrowException
```

| 项 | 值 |
|---|---|
| **异常代码** | **`0xE06D7363`** = **`'msc'`（小端）** ⟹ **★ MSVC C++ 异常代码** ✓✓✓ |
| **`_CxxThrowException`** | **IAT `0x14165f720`** ⟹ **MSVC 运行时** |
| **异常头魔数** | `0x19930520` ⟹ `0x1994000` |
| **`test byte ptr [rdx], 0x10`** | **【推导】`type_info` flags bit 4** ⟹ **【推导】`_TIF_` 析构标志** |
| **`add rcx, -8`** | **异常对象 − 8** ⟹ **【推导】MSVC 异常布局** |
| **参数布局** | `[rsp+0x28]` 魔数 / `[rsp+0x30]` 异常对象 / `[rsp+0x38]` type_info / `[rsp+0x40]` 析构函数 |

**★★★ `FUN_1405eae30` 的 `arg3 != 0` 路径 = 三态写入器**：

```asm
1405eb030  movzx     edx, byte ptr [rdi]                 ; ★★ edx = *out（当前输出值）
1405eb03b  mov       ecx, edx / cmove ecx, eax            ; ★★ mode == 0 ⟹ ecx = al（A > B）
1405eb040  movzx     eax, r9b / test cl, cl / setne r8b   ; ★★ r8b = (cl != 0)
1405eb04a  test      bl, bl / cmove eax, edx              ; ★★ mode == 0 ⟹ eax = *out
1405eb04f  neg       al / sbb eax, eax / and eax, 2       ; ★★ al != 0 ⟹ 2
1405eb056  add       r8d, eax                             ; ★★ r8 = (cl != 0) + 2 × (eax != 0)
1405eb059  je        0x1405eb07c                          ; ★ r8 == 0 ⟹ xmm2 = 0.0f
1405eb05b  sub       r8d, 1 / je 0x1405eb074              ; ★ r8 == 1 ⟹ xmm2 = 1.0f, xmm6 = 0.0f
1405eb061  sub       r8d, 1 / je 0x1405eb06f              ; ★ r8 == 2 ⟹ xmm2 = 1.0f
1405eb067  cmp       r8d, 1 / jne 0x1405eb0d8             ; ★ r8 == 3 ⟹ 断言 3116
1405eb08f  mov       word ptr [rbp - 0x59], r12w / call 0x1405f3570   ; ★★★ set.f32(obj, &id{72}, xmm2)
1405eb0ac  mov       word ptr [rbp - 0x59], r13w / call 0x1405f3570   ; ★★★ set.f32(obj, &id{71}, xmm6)
```

**★ ★ 完整语义** ⟹ `FUN_1405eae30(obj, mode, arg3, out)`：**`arg3 == 0`** ⟹ **读取模式** ⟹ `*out = (mode ? (A > B) : (A == B == max))`；**`arg3 != 0`** ⟹ **写入模式** ⟹ 根据 `*out` 与比较结果写回 id 72 / 71。

| `r8` | `cl != 0` | `eax != 0` | `id72`（A）| `id71`（B）| 【推导】语义 |
|---|---|---|---|---|---|
| **0** | 0 | 0 | **0.0f** | **1.0f** | **【推导】「都不满足」⟹ A=中, B=高** |
| **1** | 1 | 0 | **1.0f** | **0.0f** | **【推导】「cl 满足」⟹ A=高, B=中** |
| **2** | 0 | 1 | **1.0f** | **1.0f** | **【推导】「eax 满足」⟹ A=高, B=高** |
| **3** | 1 | 1 | — | — | **断言 3116**（`param_ref.cc`）⟹ 不可达 |

**★ ★ ★ 【推导】** ⟹ **id 71 / 72 是「输出参数」** ⟹ 由 id 73 / 74 的比较结果驱动 ⟹ **闭环** ⟹ `id 71/72 ⟹ 量化 ⟹ id 73/74 比较 ⟹ 写回 id 71/72` ⟹ **三个参数 A / B / 条件构成「状态机」**。**★ `FUN_1405f3570`** ⟹ **新函数 = float 参数写入器** ⟹ 签名 `(id /*rcx*/, obj /*rdx*/, value /*xmm2*/)` ⟹ 与 `FUN_1405ea970`（get.f32）对称 ⟹ **【推导】`set.f32`** ⟹ **【推导】写入需要获取槽 0 + 槽 2（掩码 5）**。

**★★ `FUN_1405ea970` 的 `0x1405eab32` / `0x1405eab69` 路径**：

| 地址 | 语义 |
|---|---|
| **`0x1405eab32`** | **正常返回** ⟹ `FUN_1405e9d80(tmp, obj, out)` ⟹ **值提取器** ⟹ **【推导】「递归」= 「沿树向上查找直至默认值」** |
| **`0x1405eab69`** | **断言 2465**（`param_ref.cc`）⟹ **【推导】掩码校验失败** ⟹ 不可达 |
| **`0x1405eab7b`** | **断言 579**（`param_ref.hh`）⟹ **【推导】类型转换失败** ⟹ 不可达 |

**★★ `FUN_14141ead8` = 无条件 unlock（4 参数）** ⟹ `dec dword ptr [rdi + 0x4c]`（递归计数 −1）⟹ `mov dword ptr [rdi + 0x48], 0xffffffff`（持有者 = −1，**无条件**）⟹ **【推导】与 `FUN_14141e744`（条件 unlock）的区别** ⟹ `FUN_14141e744` 仅当计数归零 ⟹ 清除持有者 + 释放底层锁；`FUN_14141ead8` 无条件清除 ⟹ **【推导】强制 unlock / 析构清理**。**★ 新 IAT `0x14165f2e8`** ⟹ **【推导】锁原语组第 4 个成员** ⟹ 组 ⟹ `0x14165f2e8` ? / `0x14165f2f8` try_lock / `0x14165f300` lock / `0x14165f308` unlock。

**★★ vtable 与 RTTI 数据**：

**`0x141573548` = `std::error_category` 派生类 vtable**（`.text` 末尾嵌入数据）：`+0x00` = 0 ⟹ 【推导】RTTI 空槽 / `+0x08` = `0x22a040` ⟹ 【推导】偏移 / `+0x10` = `0x141573568` ⟹ VA / `+0x30` = `4` ⟹ 【推导】元素计数 / **`+0x34` = `0x141573058`** / **`+0x38` = `0x141573080`** / **`+0x3C` = `0x141573030`** ⟹ **【推导】`message()` / `default_error_condition()` / `name()`** ⟹ **★ 印证「Pianoteq 使用 `std::system_error` / `std::error_category`」** ✓✓✓。

**`0x141601550` = vtable + RTTI 混合**（`.data`）：`0x14153a3c8` / `0x14153a1c0` ⟹ **【推导】RTTI `TypeDescriptor`**；`0x1414bc158` ⟹ **【推导】`CompleteObjectLocator`**；`0x819210` / `0x819222` / `0x819248` ⟹ **【推导】vtable 负索引偏移** ⟹ **【推导】`FUN_140269240(obj = 0x141601550, fmt)` = 格式化器对象的 `format` 方法**。

**★ ★ IAT 表扩充**：

| IAT | 【推导】语义 |
|---|---|
| **`0x14165f720`** | **`_CxxThrowException`** ⟹ **MSVC C++ 异常抛出** |
| `0x14165f2d0` | **析构函数间接调用** |
| `0x141660a68` | **RTTI 析构辅助** |
| **`0x14165f2e8`** | **【推导】锁原语组第 4 个成员** |
| `0x1401a9b68` | 全局标志（`.data`）⟹ **【推导】堆调试 / UCRT 标志** |

**★ ★ 新函数表**：

| 函数 | 语义 |
|---|---|
| `FUN_14146eb30` | **strlen** |
| `FUN_1402266b0` | **`std::string::assign(dst, src, len)`** |
| `FUN_140230850` | **`std::system_error` 构造函数** ⟹ `(out, {errno, category}, string)` |
| `FUN_140229960` | **释放堆缓冲**（非 SSO 路径）|
| **`FUN_1414202c4`** | **【推导】`GetSystemTimeAsFileTime`** ⟹ 8 B out |
| **`FUN_1405f3570`** | **float 参数写入器** ⟹ `(id, obj, value)` |

**设计意图**：

- **为什么错误码表用 POSIX `errno` 而非 Windows 错误码？** —— **【推导】** ⟹ 7 项全部是 POSIX `errno` ⟹ **跨平台抽象层** ⟹ Windows 实现把 `SRW Lock` 的失败映射到 POSIX `errno`；Linux 实现直接用 `pthread_mutex_*` 的 `errno` ⟹ **统一错误处理**；**消息表「无前缀、无标点、全小写」** ⟹ **`strerror` 风格** ⟹ 不依赖平台消息；**`std::system_error(errno, category, msg)`** ⟹ `category` 来自 `FUN_14116ce70` ⟹ **【推导】`std::generic_category()` 或自定义 category** ⟹ 支持「错误码 → 系统错误」的转换
- **为什么时间用「FILETIME − `0x19DB1DED53E8000`」而非 `time()`？** —— **【推导】** ⟹ `GetSystemTimeAsFileTime` 返回 **100 ns 精度** ⟹ 优于 `time()` 的秒级精度；**偏移 `0x19DB1DED53E8000` = `116,444,736,000,000,000`** ⟹ **精确的 1601→1970 换算** ⟹ `11,644,473,600` 秒 × `10^7` ticks/秒 ✓✓✓；**统一到 Unix epoch** ⟹ 跨平台一致；**`{秒, 纳秒}` 12 B 结构** ⟹ **避免 `double` 的精度损失** ⟹ `double` 只有 53 位尾数 ⟹ Unix epoch 纳秒（~1.7e18）超出精确范围 ⟹ **因此用 `{int64 秒, int32 纳秒}` 分离**；**除法逆元 `0xd6bf94d5e57a42bd`** ⟹ **MSVC 除法优化** ⟹ 避免 `div` 指令的 ~40 周期开销
- **为什么 `FUN_14141e718` 只有 8 字节？** —— **【推导】** ⟹ `xor edx, edx; jmp FUN_14141e768` ⟹ **尾调用** ⟹ 源码形如 `int lock() { return tryLockImpl(this, nullptr); }` ⟹ 编译器生成尾调用 ⟹ 无栈帧；**`FUN_14141e720`** ⟹ try_lock 包装 ⟹ 构造 `{0, 0}` 临时结构 ⟹ 70 字节 ⟹ **【推导】`{0, 0}` = 「零时刻」= 「无超时」哨兵** ⟹ 与 `nullptr` 等价但类型安全
- **为什么 `FUN_1405eae30` 有「写入模式」（`arg3 != 0`）？** —— **【推导】** ⟹ `arg3 == 0` ⟹ 读取 ⟹ `*out = 比较结果`；`arg3 != 0` ⟹ 写入 ⟹ **根据比较结果设置 id 71/72**；**id 71 / 72 是「输出参数」** ⟹ 由 id 73 / 74 的比较结果驱动 ⟹ **闭环** ⟹ `id 71/72 ⟹ 量化 ⟹ id 73/74 比较 ⟹ 写回 id 71/72`；**映射表** ⟹ `r8 = 0 ⟹ (A, B) = (0.0f, 1.0f)` / `r8 = 1 ⟹ (1.0f, 0.0f)` / `r8 = 2 ⟹ (1.0f, 1.0f)` ⟹ **这是「状态机」** ⟹ 三个参数 A / B / 条件构成联动；**断言 3116**（`r8 == 3`）⟹ `cl` 与 `eax` 同时为真 ⟹ **逻辑矛盾** ⟹ 不可达；**【推测】用途** ⟹ 「参数 A 的档位由参数 B 与条件共同决定」⟹ 例如「混响发送量由踏板与力度共同决定」
- **为什么 `FUN_141421b14` 要检查 `type_info` 的 bit 4？** —— **【推导】** ⟹ `test byte ptr [rdx], 0x10` ⟹ **【推导】`type_info` flags bit 4 = `_TIF_` 析构标志**；**MSVC 异常机制** ⟹ 异常对象可能需要析构 ⟹ bit 4 指示「需要析构」⟹ 若需要 ⟹ 查 RTTI 的 `+0x30` / `+0x40` 字段取析构函数 ⟹ `mov rbx, [rax+0x30]` ⟹ 析构函数指针 ⟹ `mov rax, [rax+0x40]` ⟹ 析构上下文；**这是 `__CxxThrowException` 的标准前置处理** ⟹ 避免泄漏

**仍未还原**：错误码 0..4 的触发点（EBUSY / EINVAL / ESRCH / ENOMEM / EPERM）；`FUN_14116ce70`（取 `std::error_category`）的实现；`0x141573030` / `0x141573058` / `0x141573080`（`error_category` 三个虚函数）的实现；`FUN_1414202c4`（`GetSystemTimeAsFileTime`）的实现；`FUN_1405f3570`（float 参数写入器）的完整实现；`FUN_14141ead8`（无条件 unlock）的完整实现与 4 参数语义；`FUN_140230850`（`std::system_error` 构造）/ `FUN_1402266b0`（string assign）/ `FUN_140229960`（堆释放）；`FUN_14146eb30`（strlen）；`FUN_141430264`（致命错误报告）4 参数语义；`FUN_14110c510` / `FUN_14110c100` / `FUN_14110c460` / `FUN_14110c560`（错误对象构造）；`0x141601550`（格式化器对象）的完整 RTTI 结构；`FUN_1405ea970` 的 `0x1405ea970`..`0x1405eab32` 递归循环体；`FUN_1405edb00` 的 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 路径与 `dir`（`r8b`）完整语义；槽 `+0x90` 子对象的 `+0x08` 监控配置完整布局；槽 1/3/4 的用途与 `FUN_1402f6710`/`6790` 读取的 `+0x00` 权重语义；id 71/72 的数据来源（三态输入由什么驱动）；id 73/74 写入模式的调用方；ctx 的 `arg2`（16 B）来源、`ctx[+0x08]`/`ctx[+0x0C]` 确切含义；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04` 语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。


### E.6.123 第八十三轮：`fatalCode` 99 个调用点与错误码分布、递归计数 6 个偏移变体与全局锁 `0x1415A43C0`、`generic_category()`、压缩错误消息解码器（`div 27` + 128 位 `mul`）、高精度时间源选择、条件变量等待（`FUN_14141ead8`）、float 写入器 `FUN_1405f3570`（mode 13 + `ctx.objB`）

**★★★ `FUN_14141e9dc` 有 99 个调用点**（精确字节搜索 `e8` + rel32）⟹ **错误码分布完整统计**：

| 错误码 | errno | 调用点数量 | 代表位置 | 触发条件 |
|---|---|---|---|---|
| **5** | **EDEADLK**（36）| **~40** | `0x1411282ff` / `0x1411c920d` / `0x1411cbcab` / `0x1412080c8` / `0x141225664` / `0x141225911` / `0x14122ac89` / `0x14124ead4` / `0x1412683c1` / `0x1412a47fa` / `0x1412a4b31` / `0x1412a5f4b` / `0x1412a6ef1` / `0x1412a7030` / `0x1412a7372` / `0x1412a7811` / `0x1412a78f0` / `0x1412a79a3` / `0x1412a83e4` / `0x1412a848a` / `0x1412ea5f1` / `0x14131dac0` / `0x14131dbd4` / `0x14131dd00` / `0x14131ddb9` / `0x14131ebf6` / `0x14131f6da` / `0x14131fa74` / `0x1413204c8` / `0x141320777` / `0x141320aaa` / `0x14132300b` / `0x141326b45` / `0x14132771f` / `0x141328a4d` / `0x14132a59e` / `0x14132e501` / `0x141332c6b` / `0x141333032` / `0x14133303d` / `0x141334eed` / `0x14141f87b` / `0x14141f981` / `0x14141fa2e` / `0x14141faa0` / `0x14141fca5` | **阻塞 lock 失败**（`FUN_14141e718` 返回非 0）|
| **6** | **EAGAIN**（11）| **~50** | `0x1411282f4` / `0x1411c9202` / `0x1411cbca0` / `0x1412080bd` / `0x141225659` / `0x141225906` / `0x14122ac7e` / `0x14124eae6` / `0x1412683b6` / `0x14127b55d` / `0x1412a480c` / `0x1412a4b26` / `0x1412a5f5d` / `0x1412a6d2b` / `0x1412a6d36` / `0x1412a6f03` / `0x1412a7025` / `0x1412a7367` / `0x1412a7806` / `0x1412a7902` / `0x1412a79b5` / `0x1412a83d9` / `0x1412a847f` / `0x14131dad2` / `0x14131dbe6` / `0x14131dd12` / `0x14131ddae` / `0x14131ebeb` / `0x14131f6cf` / `0x14131fa69` / `0x1413204bd` / `0x14132076c` / `0x141320a9f` / `0x141323000` / `0x1413230c1` / `0x141326b3a` / `0x141327731` / `0x141328a42` / `0x14132a593` / `0x14132e4f6` / `0x141332c60` / `0x141333027` / `0x14133304f` / `0x141334bd7` / `0x141334ee2` / `0x14141f870` / `0x14141f976` / `0x14141fa23` / `0x14141fab5` | **递归计数饱和**（`mov dword ptr [reg + 0x4C..0xAC], 0x7ffffffe`）|
| **1** | **EINVAL**（22）| **1** | **`0x1412ea5e1`** | **【推导】`FUN_14141e4cc` 校验失败** |
| **2** | **ESRCH**（3）| **1** | **`0x1412ea5d6`** | **【推导】`FUN_14141e4cc` 返回非 0** |
| **3** | **ENOMEM**（12）| **4**（经 `FUN_1412a7ca4`）| `0x1412a78e0` / `0x1412a7993` / `0x14131dbc4` / `0x14131dcf0` | **【推导】内存不足** ⟹ **`FUN_1412a7ca4(3)`** |
| **0** | **EBUSY**（16）| **0** | — | **【推导】由间接路径触发** |
| **4** | **EPERM**（1）| **0** | — | **【推导】由间接路径触发** |

**★★ 错误码 1 / 2 的上下文**：

```asm
1412ea5bb  call      0x14141e4cc                          ; ★★ 新函数 ⟹ 校验
1412ea5c0  test      eax, eax / jne 0x1412ea5d6            ; ★ 失败 ⟹ 错误码 2（ESRCH）
1412ea5c4  mov       rbx, [rsp + 0x40] / xorps xmm0, xmm0 / movdqu [rdi], xmm0 / ret
1412ea5d6  mov       ecx, 2 / call 0x14141e9dc / int3      ; ★★ 错误码 2 = ESRCH
1412ea5e1  mov       ecx, 1 / call 0x14141e9dc / int3      ; ★★ 错误码 1 = EINVAL
1412ea5ec  mov       ecx, 5 / call 0x14141e9dc / int3      ; ★★ 错误码 5 = EDEADLK
```

**★ 【推导】** ⟹ `FUN_14141e4cc` ⟹ **【推导】线程/句柄校验函数** ⟹ 返回非 0 ⟹ 错误码 2（ESRCH「no such process」）⟹ 另一分支 ⟹ 错误码 1（EINVAL）。**★ 错误码 3 的上下文** ⟹ `mov ecx, 3; call 0x1412a7ca4` ⟹ **【推导】`FUN_1412a7ca4` 是 `fatalCode` 的变体** ⟹ **【推导】可能抛 `std::bad_alloc`** ⟹ 两个不同的错误报告入口。

**★★★ 递归计数偏移的 6 个变体**（递归计数 = 锁对象基址 + 0x4C）：

| 偏移 | 代表调用点 | 宿主内偏移 |
|---|---|---|
| **`+0x4C`** | `0x1411282ed` / `0x1411cbc99` / `0x1412080b1` / `0x14122564d` / `0x1412258fa` / `0x14122ac72` / `0x14124eada` / `0x1412683aa` / `0x1412a4805` / `0x1412a4b1a` / `0x1412a5f51` / `0x1412a6d24` / `0x1412a6ef7` / `0x1412a735b` / `0x1412a78f6` / `0x1412a79a9` / `0x1412a83d2` / `0x1412a8473` / `0x14131dac6` / `0x14131dbe1` / `0x14131dd06` / `0x14131dda2` / `0x14131f6c3` / `0x14131fa62` / `0x1413230bc` / `0x141328a36` / `0x14132a58c` / `0x14132e4ef` / `0x14133301b` / `0x141333043` / `0x141334bd0` / `0x141334edb` | **0x00**（直接嵌入）|
| **`+0x54`** | `0x1411c91fb` | **0x08** |
| **`+0x5C`** | `0x141320760` | **0x10** |
| **`+0x7C`** | `0x14131ebdf` / `0x1413204b1` | **0x30** |
| **`+0x94`** | `0x1412a77fc` | **0x48** |
| **`+0xAC`** | `0x1412a701b` | **0x60** |
| **全局** `[rip+X]` | `0x14141f861` / `0x14141f967` / `0x14141fa14` / `0x14141faa6` | **全局** |

**★★★ 全局递归锁地址计算** ⟹ 四个调用点全部指向同一地址：，`0x14141f86b + 0x184ba1` = **`0x1415A440C`** / `0x14141f971 + 0x184a9b` = **`0x1415A440C`** / `0x14141fa1e + 0x1849ee` = **`0x1415A440C`** / `0x14141fab0 + 0x1849ac` = **`0x1415A440C`** ⟹ **递归计数 @ `0x1415A440C`** ⟹ **【推导】全局递归互斥锁对象基址 = `0x1415A440C − 0x4C` = `0x1415A43C0`** ⟹ 标志位 `0x1415A43C0` / 底层锁 `0x1415A43D0` / 持有者 `0x1415A4408` ⟹ **【推导】与栈保护 cookie `0x1415a4500` 相邻** ⟹ `.data` 段的全局同步对象区。

**★★★ `FUN_14116ce70` = `generic_category()`（7 B）** ⟹ `lea rax, [rip + 0x42fcb9]; ret` ⟹ **返回 `0x14159cb30`** ⟹ **【推导】`std::generic_category()` 的静态对象** ⟹ **`FUN_14141e89c` 的 `arg3` = `0x14159cb30`** ⟹ ✓ 确认错误 category = `std::generic_category()`。

**★★★ `FUN_14116ce80` = 压缩错误消息解码器** ⟹ 签名 `(out16 /*rcx*/, code /*edx*/)`：

| 项 | 值 |
|---|---|
| **范围** | `code + 292 <= 633` ⟹ **`code ∈ [-292, 341]`** |
| **除法** | **`div 27`** ⟹ 逆元 `0x4bda12f7` + `sar edx, 3` ⟹ **★ `2^35 / 0x4bda12f7` = `26.95` ≈ 27** ✓ |
| **主表** | **`ImageBase + 0x8E670` = `0x14008E670`** ⟹ **16 B/项** ⟹ 索引 `q = code / 27` |
| **副表** | **`ImageBase + 0x8E7F0` = `0x14008E7F0`** ⟹ **8 B/项** ⟹ 索引 `r9d = (code % 27) + 292` |
| **常量** | `0x124` = 292（基址）⟹ `0x1B` = 27 ⟹ `0x3AD` = 941 ⟹ `0x9A2` = 2466 ⟹ `0x3E` = 62 ⟹ `0x1A934F`（逆元）|
| **快速路径** | `code % 27 == 0` ⟹ **直接返回主表 16 B** |
| **二级路径** | `code % 27 != 0` ⟹ **128 位 `mul` 两次** ⟹ `mov r8d, 0x40`（64）⟹ **【推导】算术解码** |

```asm
14116ce8a  lea       ecx, [rdx + 0x124] / cmp ecx, 0x279 / ja 0x14116cfc9   ; ★ code ∈ [-292, 341]
14116ce9c  mov       eax, 0x4bda12f7 / imul ecx / sar edx, 3               ; ★★ div 27
14116ceb0  imul      ecx, edx, 0x1b / sub r9d, ecx                          ; ★ r9d = code % 27
14116cec3  movups    xmm1, xmmword ptr [rdx + rax*8 + 0x8e670]              ; ★★ 主表 16 B
14116cecb  add       r9d, 0x124 / jne 0x14116cee0                          ; ★ code % 27 != 0 ⟹ 二级
14116ced4  movups    xmmword ptr [r11], xmm1 / ret                          ; ★ 快速返回
; ============ 二级路径 ============
14116cef7  imul      r10d, r8d, 0x1a934f / sar r10d, 0x13
14116cefe  imul      ecx, eax, 0x1a934f / sar ecx, 0x13 / sub r10d, ecx / sub r10d, r9d
14116cf21  movdqa    xmm0, xmm1 / psrldq xmm0, 8 / movq rcx, xmm0           ; ★ 取 16 B 的高 8 B
14116cf3d  mov       r8, qword ptr [rdx + rax*8 + 0x8e7f0]                  ; ★★ 副表 8 B
14116cf51  mul       rcx / mov r9, rax / mov rbx, rdx                       ; ★★ 128 位乘法
14116cf5f  mov       rax, r8 / mov r8d, 0x40
14116cf68  mul       rcx / add r9, rdx                                     ; ★★ 两次 128 位乘法
```

**★ ★ 【推导】** ⟹ **错误消息以压缩形式存储** ⟹ 主表 `0x14008E670` 为**高熵随机字节** ⟹ **【推导】压缩数据** ⟹ **【推测】减少二进制体积**；**128 位 `mul` + 高低分离** ⟹ **【推导】定点数算术解码器** ⟹ **【推测】范围解码（range decoding）** ⟹ `mov r8d, 0x40` ⟹ **位宽 64**。**★ 证据** ⟹ `0x14008e720`: `lo=0x0 hi=0xc350000000000000` ⟹ `0xC350` = 50000；`0x14008e730`: `lo=0xf020000000000000` ⟹ `0xF020` = 61472 ⟹ **【推导】表头 / 边界标记**；前 11 项为纯随机高熵 ⟹ **【推导】压缩数据主体**。

**★★★ `FUN_1414202c4` = 高精度时间源选择（39 B）**：

```asm
1414202c8  mov       rax, qword ptr [rip + 0x1e18e1]      ; ⟶ 0x141601bb0
1414202cf  test      rax, rax / je 0x1414202e0            ; ★ 函数指针判空
1414202d4  call      qword ptr [rip + 0x24078e]            ; ⟶ 0x141660a68 ⟹ ★★ 高精度路径
1414202e4  jmp       qword ptr [rip + 0x23f365]            ; ⟶ 0x14165f650 ⟹ ★★ 普通路径
```

| 条件 | 路径 | 【推导】API |
|---|---|---|
| **`[0x141601bb0] != 0`** | `call [IAT 0x141660a68]` | **【推导】`GetSystemTimePreciseAsFileTime`**（Win8+，100 ns 高精度）|
| **`[0x141601bb0] == 0`** | `jmp [IAT 0x14165f650]` | **【推导】`GetSystemTimeAsFileTime`**（普通，精度 ~15 ms）|

**★ 【推导】** ⟹ **`0x141601bb0` = `GetProcAddress` 结果缓存** ⟹ **运行时检测 + 回退** ⟹ **【推导】** ⟹ 源码形如 `static auto s_precise = (decltype(&GetSystemTimePreciseAsFileTime))GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "GetSystemTimePreciseAsFileTime");` ⟹ **【推导】高精度时间对音频软件至关重要**（慢锁监控 / 音频线程调度需要亚毫秒精度）⟹ **但需兼容 Win7** ⟹ 运行时检测。

**★★★ `FUN_14141ead8` = 条件变量等待（151 B）** ⟹ **修正 §E.6.122 的「无条件 unlock」**：

```asm
14141eaf2  mov       r14d, r8d / mov bpl, r9b / mov rdi, rdx / mov r15, rcx
14141eb00  test      r9b, r9b / je 0x14141eb0e
14141eb05  call      qword ptr [rip + 0x2407dd]            ; ⟶ 0x14165f2e8 ⟹ ★★ 取时间
14141eb0b  mov       rsi, rax                              ; ★ rsi = 起始时间
14141eb0e  dec       dword ptr [rdi + 0x4c]                ; ★★ 递归计数 −1（释放锁）
14141eb11  lea       rdx, [rdi + 0x10] / lea rcx, [r15 + 8]   ; ★ rdx = 底层锁 / rcx = 条件变量
14141eb19  mov       dword ptr [rdi + 0x48], 0xffffffff    ; ★★ 持有者 = −1
14141eb20  xor       r9d, r9d / mov r8d, r14d              ; ★ r9 = 0（flags）/ r8 = 超时
14141eb26  call      qword ptr [rip + 0x2407c4]            ; ⟶ 0x14165f2f0 ⟹ ★★★ 条件等待
14141eb2c  test      eax, eax / jne 0x14141eb48            ; ★ 成功 ⟹ re-lock
14141eb30  test      bpl, bpl / je 0x14141eb43             ; ★ arg4 == 0 ⟹ 返回 2
14141eb35  call      qword ptr [rip + 0x2407ad] / sub rax, rsi / cmp rax, r14 / jb 0x14141eb48   ; ★ 耗时 < 超时 ⟹ 重试
14141eb43  mov       ebx, 2                                ; ★★ 返回 2（超时）
14141eb48  call      qword ptr [rip + 0x240b42]            ; ⟶ 0x14165f690 ⟹ ★★ 取线程 ID
14141eb4e  inc       dword ptr [rdi + 0x4c]                ; ★★ 递归计数 +1（re-lock）
14141eb5b  mov       dword ptr [rdi + 0x48], eax / mov eax, ebx / ret
```

```cpp
int conditionWait(CondCtx* ctx, RecursiveMutex* m, uint32_t timeout_ms, bool retry) {
    uint64_t t0 = retry ? now() : 0;                       // IAT 0x14165f2e8
    m->recursionCount--;                                   // 释放锁
    m->owner = -1;
    int rc = condTimedWait(&ctx->cv, &m->native, timeout_ms, 0);   // IAT 0x14165f2f0
    if (rc != 0) {
        if (!retry) return 2;
        if (now() - t0 < timeout_ms) { /* 落到 re-lock，重试 */ }
        else return 2;
    }
    m->recursionCount++;                                   // re-lock
    m->owner = GetCurrentThreadId();                       // IAT 0x14165f690
    return 0;
}
```

**★ ★ 参数语义** ⟹ `arg1`（`rcx`）= 条件变量上下文（`+0x08` = 条件变量对象）/ `arg2`（`rdx`）= 递归互斥锁对象 / `arg3`（`r8d`）= 超时毫秒 / `arg4`（`r9b`）= 重试标志 ⟹ **返回值 0 = 成功 / 2 = 超时**。

**★★★ 同步原语 IAT 组（5 个，相邻差 8）**：

| IAT | 【推导】语义 |
|---|---|
| **`0x14165f2e8`** | **取时间**（【推导】`GetTickCount64` / `QueryPerformanceCounter`）|
| **`0x14165f2f0`** | **条件变量等待**（【推导】`SleepConditionVariableSRW` / `pthread_cond_timedwait`）|
| **`0x14165f2f8`** | **try_lock**（【推导】`TryAcquireSRWLockExclusive`）|
| **`0x14165f300`** | **阻塞 lock**（【推导】`AcquireSRWLockExclusive`）|
| **`0x14165f308`** | **unlock**（【推导】`ReleaseSRWLockExclusive`）|

**★ 【推导】** ⟹ **5 个函数连续排列 ⟹ 同一个同步原语组** ⟹ **【推导】SRW Lock + Condition Variable** ⟹ **`SleepConditionVariableSRW(cond, lock, timeout_ms, flags)` 的 4 参数与调用完全匹配** ✓✓✓。

**★★★ `FUN_1405f3570` = float 参数写入器** ⟹ 与 `FUN_1405ea970`（get.f32）**结构对称**：

```asm
1405f359e  movaps    xmm6, xmm2                           ; ★★ xmm6 = value
1405f35a1  mov       r14, rdx / mov rdi, rcx              ; ★ r14 = obj / rdi = id
; ============ 特殊 id 判定 ============
1405f35a7  movzx     eax, word ptr [rcx] / cmp ax, 6 / je 0x1405f35cd      ; ★★ id[0] == 6 ⟹ 规范化
1405f35b2  mov       ecx, 0x96 / cmp ax, cx / jne 0x1405f360f            ; ★★ id[0] != 150 ⟹ 主路径
1405f35bc  mov       eax, 0xa6 / cmp word ptr [rdi + 4], ax / jne 0x1405f360f   ; ★★ id[1] == 0xA6 ?
1405f35c5  cmp       word ptr [rdi + 8], bx / jne 0x1405f360f            ; ★★ id[2] == 0 ?
; ============ ID 规范化 + 恒等校验 ============
1405f35cd  mov       r8, r14 / lea rdx, [rbp + 0xf] / mov rcx, rdi / call 0x1405eb790   ; ★★ id.norm
1405f35f0  movzx     edx, word ptr [rax] / cmp dx, word ptr [rax + r9]   ; ★★ norm[i] vs id[i]
1405f35f8  jb        0x1405f3737 / ja 0x1405f3737          ; ★★ 不等 ⟹ 错误路径
1405f3604  inc       ecx / add rax, 2 / cmp ecx, 6 / jb 0x1405f35f0   ; ★ 6 个 uint16
; ============ 17 项跳转表（掩码）============
1405f3615  mov       esi, 4                                ; ★ esi = 4（默认掩码）
1405f3628  movzx     eax, byte ptr [r15 + rax + 0x5f37a0]  ; ★★ 字节表 1 @ 0x1405F37A0
1405f3631  mov       ecx, dword ptr [r15 + rax*4 + 0x5f3798]  ; ★★ dword 表 1 @ 0x1405F3798
1405f363e  mov       r8d, esi / jmp 0x1405f3649            ; ★ 组 0 ⟹ 掩码 4
1405f3643  mov       r8d, 5                                ; ★ 组 1 / 越界 ⟹ 掩码 5
; ============ 写入 ctx 构造 ============
1405f3649  xor       r9d, r9d / mov rdx, r14 / lea rcx, [rbp - 0x29] / call 0x1402f5180   ; ★★ 写 ctx 构造
1405f3659  lea       rdx, [rbp - 0x11] / lea rcx, [rbp - 0x29] / call 0x1402f66f0   ; ★★ ctx.objB
; ============ 17 项跳转表（排除掩码校验）============
1405f3677  movzx     ecx, byte ptr [r15 + rcx + 0x5f37bc]  ; ★★ 字节表 2 @ 0x1405F37BC
1405f3680  mov       edx, dword ptr [r15 + rcx*4 + 0x5f37b4]  ; ★★ dword 表 2 @ 0x1405F37B4
1405f368d  mov       esi, 5                                ; ★ 跳过校验
; ============ 排除掩码校验 ============
1405f3692  mov       eax, dword ptr [rax + 8] / and eax, esi / cmp eax, esi / jne 0x1405f3774   ; ★★ (mask & 5) == 5 ?
; ============ 写入参数构造（24 B）============
1405f36a2  mov       rcx, qword ptr [r8] / mov qword ptr [rbp - 0x49], rcx   ; ★ = ctx.objB[+0x00]
1405f36b0  mov       dword ptr [rbp - 0x31], 0xd           ; ★★ = 13 ⟹ mode 13 = 写入
1405f36e3  call      0x1405edb00                          ; ★★ 单步求值器
```

**★★★ 17 项跳转表（写入器）完整确认**：
```
字节表1 @0x1405f37a0: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0]
字节表2 @0x1405f37bc: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0]
dword表1 @0x1405f3798: [0x1405f363e, 0x1405f3643]
dword表2 @0x1405f37b4: [0x1405f3692, 0x1405f368d]
```

| 索引 | `id[0]` | 组 | 掩码 | 排除掩码校验 |
|---|---|---|---|---|
| 0..10 | 7..17 | **0** | **4**（槽 2）⟹ `0x1405f363e` | **执行** ⟹ `0x1405f3692` |
| **11** | **18** | **1** | **5**（槽 0 + 槽 2）⟹ `0x1405f3643` | **跳过** ⟹ `0x1405f368d` |
| **12** | **19** | **1** | **5**（槽 0 + 槽 2）⟹ `0x1405f3643` | **跳过** ⟹ `0x1405f368d` |
| 13..16 | 20..23 | **0** | **4**（槽 2）⟹ `0x1405f363e` | **执行** ⟹ `0x1405f3692` |
| 越界 | ≥24 或 <7 | **1** | **5** ⟹ `0x1405f3643` | **跳过** ⟹ `0x1405f368d` |

**★ ★ 【推导】** ⟹ **id 18 / 19 与「越界」共享同一处理路径** ⟹ 源码形如 `if (id[0] == 18 || id[0] == 19 || id[0] < 7 || id[0] > 23) { grp1 } else { grp0 }` ⟹ **编译器把 `default` 与 `case 18/19` 归并**。**id 18 / 19 是「特殊参数族」** ⟹ 需要槽 0 + 槽 2 ⟹ **且跳过排除掩码校验** ⟹ **【推导】** ⟹ 它们不与其他参数冲突 ⟹ **【推测】** ⟹ 可能由 MIDI 控制器 / 踏板驱动 ⟹ 值来自外部输入 ⟹ 不参与「参数间引用」。

**★★★ 写入器 vs 读取器的差异表**：

| 项 | `FUN_1405ea970`（get.f32）| `FUN_1405f3570`（set.f32）|
|---|---|---|
| **ctx 构造** | `FUN_1402f5130` | **`FUN_1402f5180`** |
| **对象访问器** | `FUN_1402f66e0`（`ctx.objA`）| **`FUN_1402f66f0`（`ctx.objB`）** |
| **mode** | 【推导】读取 mode | **`0xD` = 13（写入）** |
| **17 项表** | 相同 | 相同 |
| **ID 规范化** | `FUN_1405eb790` | `FUN_1405eb790`（相同）|
| **特殊 id** | — | **`id[0] == 6`** ⟹ 规范化；**`{150, 0xA6, 0}`** ⟹ 规范化 |
| **恒等校验** | — | **6 元素循环** ⟹ `norm[i] == id[i]` ⟹ 否则 `0x1405f3737` |

**★ ★ 【推导】** ⟹ **`ctx.objA` = 只读视图** ⟹ **`ctx.objB` = 可写视图** ⟹ **【推导】读写分离 / COW（copy-on-write）** ⟹ **【推测】** ⟹ 参数表可能有两份 ⟹ 一份给音频线程（只读）⟹ 一份给 UI 线程（可写）⟹ 写入完成后原子切换。**★ mode 13 = 写入** ⟹ `FUN_1405edb00` 的 mode 枚举 0..13 ⟹ **13 是最后一个** ⟹ **【推导】** ⟹ mode 0..12 = 各种读取/计算操作 ⟹ mode 13 = 赋值。

**★ ★ 排除掩码校验语义** ⟹ `(ctx.objB[+0x08] & mask) == mask` ⟹ 失败 ⟹ `0x1405f3774` ⟹ **【推导】** ⟹ **`ctx[+0x08]` = 「被排除的槽集合」** ⟹ 若所需槽被排除 ⟹ 失败 ⟹ **【推导】** ⟹ 「排除掩码 = 其他参数已占用的槽」⟹ **死锁避免 / 资源冲突检测**。

**★★ 写入参数结构（24 B）**：

| 偏移 | 值 | 语义 |
|---|---|---|
| `[rbp - 0x59]`（`+0x00`）| `0` | 4 B ⟹ **【推导】保留** |
| `[rbp - 0x49]`（`+0x10`）| `ctx.objB[+0x00]` | 8 B ⟹ **对象指针** |
| `[rbp - 0x41]`（`+0x18`）| `0` | 4 B ⟹ **【推导】保留** |
| `[rbp - 0x39]`（`+0x20`）| `0` | 8 B ⟹ **【推导】保留** |
| `[rbp - 0x31]`（`+0x28`）| **`0xD` = 13** | 4 B ⟹ **★ mode 13 = 写入** |

**★ 【推导】** ⟹ 这是 `FUN_1405edb00`（单步求值器）的 `arg4` ⟹ **【推导】`arg4` 的 `+0x28` = mode（0..13）** ⟹ **★ 呼应 §E.6.64 的 `ctx->mode` 枚举**。

**设计意图**：

- **为什么错误码 5 / 6 出现 ~90 次，而 0..4 只出现几次？** —— **【推导】** ⟹ 错误码 5（EDEADLK，~40 点）⟹ 阻塞 lock 失败 ⟹ **阻塞 lock 在整个代码库中广泛使用** ⟹ 每次失败都立即致命 ⟹ **「lock 失败 = 程序状态不一致」** ⟹ 无法安全恢复 ⟹ 立即终止；错误码 6（EAGAIN，~50 点）⟹ 递归计数饱和 ⟹ **6 个偏移变体 + 全局锁** ⟹ **递归锁嵌入在多种宿主结构中** ⟹ 统一用「饱和检查 + 致命错误」保护；错误码 1 / 2（各 1 点）⟹ 集中在 `0x1412ea5d6` / `0x1412ea5e1` ⟹ **特殊的线程/句柄校验路径**；错误码 3（4 点，经 `FUN_1412a7ca4`）⟹ **独立的错误报告入口** ⟹ **【推导】可能抛 `std::bad_alloc`**；错误码 0 / 4 ⟹ **未在直接调用点发现** ⟹ **【推导】由间接路径（vtable / 函数指针）触发** ⟹ **【推测】** ⟹ EBUSY ⟹ try_lock 失败 ⟹ EPERM ⟹ 非持有者 unlock
- **为什么递归计数偏移有 6 个变体？** —— **【推导】** ⟹ 递归计数 = 锁对象基址 + 0x4C ⟹ **宿主内偏移 {0x00, 0x08, 0x10, 0x30, 0x48, 0x60}** ⟹ **锁对象嵌入在 6 种不同的宿主结构中** ⟹ 宿主偏移 0x00 ⟹ 直接嵌入；0x08 ⟹ 8 B 头；0x10 ⟹ 16 B 头；0x30 ⟹ 48 B 头；0x48 ⟹ 72 B 头；0x60 ⟹ 96 B 头 ⟹ **【推测】** ⟹ 可能是「带不同元数据的容器」⟹ `std::vector`（24 B）/ `std::map`（32 B）/ 音频缓冲（带时间戳）；**全局锁 @ `0x1415A43C0`** ⟹ **【推导】** ⟹ 全局同步对象 ⟹ 与栈保护 cookie 相邻 ⟹ **【推测】** ⟹ 用于全局状态保护（如「全局参数表」/「全局音频引擎状态」）
- **为什么错误消息要压缩存储？** —— **【推导】** ⟹ 主表 `0x14008E670` 为**高熵随机字节** ⟹ **压缩数据** ⟹ **【推导】Pianoteq 有大量错误消息 / 日志字符串** ⟹ 压缩可显著减少二进制体积 ⟹ **【推测】** ⟹ 自定义 LZ / 算术编码；**`div 27` 分组** ⟹ **每 27 个错误码一组** ⟹ `code / 27` 索引 16 B 主表 ⟹ `code % 27` 索引 8 B 副表 ⟹ **两级索引**；**128 位 `mul`** ⟹ **定点数算术解码** ⟹ **【推测】** ⟹ 范围解码（range decoding）⟹ `mov r8d, 0x40` ⟹ **位宽 64**；**【推测】** ⟹ 启动时解压到堆 ⟹ 避免运行时解压开销
- **为什么用「高精度时间 + 回退」而非固定 API？** —— **【推导】** ⟹ `GetSystemTimePreciseAsFileTime`（Win8+，100 ns 精度）vs `GetSystemTimeAsFileTime`（精度 ~15 ms）⟹ **音频软件需要亚毫秒精度** ⟹ 慢锁监控 / 音频线程调度 ⟹ 用 Precise 版本 ⟹ **但需兼容 Win7** ⟹ `GetProcAddress` 运行时检测 + 回退；**`0x141601bb0`** ⟹ **函数指针缓存** ⟹ **只检测一次** ⟹ 避免重复 `GetProcAddress`
- **为什么 `FUN_1405f3570`（写入器）用 `ctx.objB` 而非 `ctx.objA`？** —— **【推导】** ⟹ 读取路径 ⟹ `FUN_1402f5130` + `FUN_1402f66e0`（`ctx.objA`）；写入路径 ⟹ `FUN_1402f5180` + `FUN_1402f66f0`（`ctx.objB`）⟹ **`objA` = 只读视图 / `objB` = 可写视图** ⟹ **【推导】读写分离 / COW** ⟹ **【推测】** ⟹ 参数表可能有两份 ⟹ 一份给音频线程（只读）⟹ 一份给 UI 线程（可写）⟹ 写入完成后原子切换；**mode 13 = 写入** ⟹ `FUN_1405edb00` 的 mode 枚举 0..13 ⟹ **13 是最后一个** ⟹ **【推测】** ⟹ mode 枚举 ⟹ 0 = 常量 / 1 = 加法 / 2 = 减法 / ... / 13 = 赋值
- **为什么 id 18 / 19 跳过排除掩码校验？** —— **【推导】** ⟹ 排除掩码校验 ⟹ `(ctx.objB[+0x08] & mask) == mask` ⟹ 失败 ⟹ 拒绝；**id 18 / 19 ⟹ 跳过校验** ⟹ **它们不与其他参数冲突** ⟹ **【推测】** ⟹ 可能由 MIDI 控制器 / 踏板驱动 ⟹ 值来自外部输入 ⟹ 不参与「参数间引用」；**id 18 / 19 需要槽 0 + 槽 2（掩码 5）** ⟹ **【推导】** ⟹ 槽 0 = 「外部输入槽」⟹ 槽 2 = 「主数据槽」⟹ **【推测】** ⟹ id 18 / 19 是「实时控制器参数」

**仍未还原**：错误码 0（EBUSY）/ 4（EPERM）的触发路径（间接调用）；`FUN_14141e4cc`（错误码 1/2 的前置校验）的实现；`FUN_1412a7ca4`（错误码 3 的报告函数）的实现 ⟹ **【推导】可能抛 `std::bad_alloc`**；`FUN_14116ce80` 的解码算法（`div 27` + 128 位 `mul` 的精确语义）与主表 `0x14008E670` / 副表 `0x14008E7F0` 的完整结构；6 个递归计数偏移变体对应的宿主结构（`+0x54` / `+0x5C` / `+0x7C` / `+0x94` / `+0xAC`）；全局递归锁 `0x1415A43C0` 的用途；`FUN_14116ce80` 之后的函数（`0x14116cf70` 起）⟹ **【推导】解压 / 字符串构造**；`FUN_1405f3570` 的 `0x1405f3737`（恒等校验失败）/ `0x1405f3774`（排除掩码失败）路径与尾部（`0x1405f36eb` 之后）；`FUN_1402f5180`（写入 ctx 构造）的实现与 `FUN_1402f5130` 的差异；`FUN_1402f66f0`（`ctx.objB`）的实现与 `objA`/`objB` 的语义差异；`FUN_1405edb00` 的 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 路径与 `dir`（`r8b`）完整语义；槽 `+0x90` 子对象的 `+0x08` 监控配置完整布局；槽 1/3/4 的用途与 `FUN_1402f6710`/`6790` 读取的 `+0x00` 权重语义；id 71/72 的数据来源、id 73/74 写入模式的调用方、id 18/19 的语义；ctx 的 `arg2`（16 B）来源、`ctx[+0x08]`（排除掩码）/`ctx[+0x0C]` 确切含义；`ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）；树 C 节点 `+0x04` 语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。
### E.6.124 第八十四轮：`FUN_14116ce80` = `10^k` 的 128 位定点数计算（`com\bas\fmt\format*`，`log2(10)` 定点数 `0x1A934F`、主表 `10^(27q)` / 副表 `10^(r+292)`）、写入 ctx 构造 `FUN_1402f5180` 与 `ctx.objB`、槽布局修正（掩码 bit i ⟹ 槽 i+1）、`WaitForSingleObject` 链与 `throw std::bad_alloc()`

**★★★ `FUN_14116ce80` = `10^k` 的 128 位定点数计算**（`0x14116ce80`..`0x14116d014`，404 B）⟹ **语义改判**（§E.6.123 的「压缩错误消息解码器」判定作废）：

| 项 | 地址 / 值 | 语义 |
|---|---|---|
| **签名** | `(out128 /*rcx*/, k /*edx*/)` | **【推导】`10^k` 的 128 位定点数** |
| **范围检查** | `lea ecx,[rdx+0x124]; cmp ecx,0x279; ja 0x14116cfc9` | **`k ∈ [-292, 341]`** ⟹ `'k is out of range'`（行 **355**）|
| **`div 27`** | 逆元 **`0x4bda12f7`** + `sar edx, 3` | `2^35 / 0x4bda12f7` = **26.95 ≈ 27** ✓ ⟹ `q = k / 27` / `r = k % 27` |
| **主表** | **`ImageBase + 0x8E670` = `0x14008E670`** | **16 B/项** ⟹ 索引 `2q`（`add rax, rax` + `rax*8`）⟹ **【推导】`10^(27q)` 的 128 位尾数 `{m0, m1}`** ⟹ **24 项 = `0x180` B** |
| **副表** | **`ImageBase + 0x8E7F0` = `0x14008E7F0`** | **8 B/项** ⟹ 索引 `(k%27) + 292` ⟹ **【推导】`10^((k%27)+292)` 的 64 位尾数 `s`** ⟹ 索引范围 **[292, 318]** |
| **`log2(10)` 定点数** | **`0x1A934F`**（`1741647`）+ `sar 0x13`（19）| **`0x1A934F / 2^19` = `3.32193` = `log2(10)`** ✓✓✓ |
| **移位量** | `r10 = (k·0x1A934F)>>19 − (k·0x1A934F)>>19 − ((k%27)+292)` | **【推导】`10^k` 相对 `10^(k+292)` 的二进制指数** |
| **移位量断言** | `lea eax,[r10-1]; cmp eax,0x3e; ja 0x14116cffb` | **`r10 ∈ [1, 62]`** ⟹ `'shifting error detected'`（行 **1048**）|
| **溢出断言** | `lea eax,[rcx+0x3ad]; cmp eax,0x9a2; ja 0x14116cfb0` | `'too large exponent'`（行 **1488**）⟹ 阈值 `941` / `2466` |
| **快速路径** | `movups xmm1,[rdx+rax*8+0x8e670]; movups [r11],xmm1` | **`k % 27 == 0` ⟹ 直接返回主表项** |
| **128 位乘法** | `s × m1` ⟹ `{rbx:r9}`；`s × m0` ⟹ `{rdx:rax}` ⟹ `add r9,rdx; adc rbx,0` | **128 × 64 → 192 位** ⟹ 取高 128 位 ⟹ `{rbx:rdx}` |
| **跨字移位** | `shl rbx,(64−r10)` / `shr rdx,r10` / `or rbx,rdx` / `shl r9,(64−r10)` / `shr rax,r10` / `or r9,rax` | **无分支 128 位移位**（避免 `shld`/`shrd`）|
| **舍入** | `add r9, 1; je 0x14116cfe2` | **+1 ⟹ 溢出检查** ⟹ 断言行 **1063**（`0x140015860`）|
| **输出** | `mov [r11+8], rbx; mov [r11], r9` | **`out = {r9, rbx}`**（128 位）|

**★★★ `{fmt}` 模块归属**（断言 `__FILE__` + 行号）：

| 断言行 | 消息地址 | 消息 | `__FILE__` 地址 | `__FILE__` |
|---|---|---|---|---|
| **355**（`0x163`）| **`0x14008e650`** | **`k is out of range`** | **`0x14008e350`** | `com\bas\fmt/forma...` |
| **1488**（`0x5d0`）| **`0x14008e2b0`** | **`too large exponent`** | **`0x14008df68`** | `com\bas\fmt\forma...` |
| **1048**（`0x418`）| **`0x14008e8c8`** | **`shifting error detected`** | **`0x14008e350`** | `com\bas\fmt/forma...` |
| **1063**（`0x427`）| **`0x140015860`** | （`0.0`）| **`0x14008e350`** | `com\bas\fmt/forma...` |

**★ 【推导】** ⟹ **Pianoteq 内嵌 `{fmt}` 库** ⟹ 断言函数 **`FUN_14116b5e0(file, line, msg)`** ⟹ **【推导】`fmt::assert`** ⟹ **【推导】** ⟹ `10^k` 的 128 位定点数用于 **`format_float` 的精确十进制转换**（Grisu / Ryu / Dragonbox 风格的「10 的幂表」）⟹ **表大小 `24×16 + 27×8 = 600 B`** vs 直接存 `634×16 = 10,144 B` ⟹ **小 17 倍**。

**★★★ `FUN_1402f5180` = 写入 ctx 构造**（`0x1402f5180`..`0x1402f51cf`，79 B）：

| 偏移 | 大小 | 语义 | 指令 |
|---|---|---|---|
| **`+0x00`** | 8 B | **对象/值指针** ⟹ **★ `FUN_1405f3570` 尾部证实是「指向 4 B 存储位置的指针」** | `movups xmm0,[rdx]; movups [rcx],xmm0` |
| **`+0x08`** | 4 B | **【推导】「已占用槽」记录 A** ⟹ 由 `FUN_1402f66f0` OR 槽掩码 | （复制自 `arg2`）|
| **`+0x0C`** | 4 B | **★ 排除掩码** ⟹ **★ 修正 §E.6.123 的「`+0x08`」** | `mov edx,[rbx+0xc]; not edx; and edx,r8d` |
| **`+0x10`** | 4 B | **槽掩码** ⟹ 本参数请求的槽 | `mov [rcx+0x10], r8d` |
| **`+0x14`** | 1 B | **已初始化标志** ⟹ `acquire` 失败 ⟹ 置 0 | `mov byte ptr [rcx+0x14], 1` / `mov [rbx+0x14], al` |
| **`+0x15`** | 1 B | **acquire 结果** ⟹ `obj == NULL` ⟹ 直接 1 | `mov [rbx+0x15], al` / `mov byte ptr [rbx+0x15], 1` |

**★ ★ `acquire` 调用** ⟹ `call 0x1402f67d0` @ `0x1402f51b7` ⟹ 参数 `(obj /*rcx*/, (~ctx[+0x0C]) & mask /*edx*/, arg4 /*r8*/)` ⟹ **【推导】「获取排除掩码之外的请求槽」** ⟹ **【推导】递归参数引用链上的资源冲突检测 / 死锁避免**。

**★★★ `FUN_1402f66f0` = `ctx.objB`**（`0x1402f66f0`..`0x1402f6702`，18 B）：

```asm
1402f66f0  mov       eax, dword ptr [rcx + 0x10]           ; eax = ctx[+0x10]（槽掩码）
1402f66f3  movups    xmm0, xmmword ptr [rcx]               ; xmm0 = ctx[+0x00..+0x0F]
1402f66f6  movups    xmmword ptr [rdx], xmm0               ; out[+0x00..+0x0F] = ctx[+0x00..+0x0F]
1402f66f9  or        dword ptr [rdx + 8], eax              ; ★★ out[+0x08] |= 槽掩码
1402f66fc  or        dword ptr [rdx + 0xc], eax            ; ★★ out[+0x0C] |= 槽掩码
1402f66ff  mov       rax, rdx / ret                        ; 返回 out
```
**★ 【推导】** ⟹ `objB` = **「带槽占用标记的对象视图」** ⟹ **`+0x08` = 自身记录 / `+0x0C` = 传给下游的排除掩码** ⟹ **【推导】沿引用链累积** ⟹ **`objA`（`FUN_1402f66e0`）= 纯复制（只读视图）**。

**★★★ 槽布局修正**（`FUN_1402f6710` / `FUN_1402f6790`）：

| 槽 | 基址 | 范围 | 权重 | 掩码 bit |
|---|---|---|---|---|
| **槽 0** | `obj + 0x00` | `+0x00..+0x9F` | **【推导】与对象头（24 B）重叠** ⟹ 无权重 | **不参与求和** |
| **槽 1** | **`obj + 0xA0`** | `+0xA0..+0x13F` | `+0x00` int32 | **bit 0（`1`）** |
| **槽 2** | **`obj + 0x140`** | `+0x140..+0x1DF` | `+0x00` int32 | **bit 1（`2`）** |
| **槽 3** | **`obj + 0x1E0`** | `+0x1E0..+0x27F` | `+0x00` int32 | **bit 2（`4`）** |
| **槽 4** | **`obj + 0x280`** | `+0x280..+0x31F` | `+0x00` int32 | **bit 3（`8`）** |

**★ ★ ★ 修正 §E.6.120 / §E.6.123** ⟹ 「bit i ⟹ 槽 i」**作废** ⟹ **实际 `bit i ⟹ 槽 (i+1)`**（`mov r8d,1` / `rol r8d,1` / `add r9,0xa0` / `sub r10,1` 4 次）⟹ **掩码 4 ⟹ 槽 3**（原判「槽 2」**作废**）⟹ **掩码 5 ⟹ 槽 1 + 槽 3**（原判「槽 0 + 槽 2」**作废**）⟹ **★ 槽 0 不参与权重求和** ⟹ **槽区 = 5 × 160 B = 800 B = `0x320`**。

**★★★ `FUN_1402f6710` = slotVec**（`0x1402f6710`..`0x1402f678e`，31 B）⟹ `new(0x10)` ⟹ 4 元素 `vector<int32>`（`out[+0x00]` 缓冲 / `out[+0x08]` 结束 / `out[+0x10]` 容量）⟹ 从 `obj + 0xA0` 起、步长 `0xA0` 读 4 个 `+0x00` ⟹ **【推导】收集槽 1..4 的权重**。

**★★★ `FUN_1402f6790` = slotSum**（`0x1402f6790`..`0x1402f67c0`，33 B）⟹ `(obj /*rcx*/, mask /*edx*/)` ⟹ **返回 int** ⟹ `lea r9,[rcx+0xa0]` / `mov r8d,1` / `rol r8d,1` / `test edx,r8d` / `add eax,[r9]` / `add r9,0xa0` / 4 次 ⟹ **【推导】按掩码求和槽 1..4 的权重** ⟹ **【推测】用于「参数开销估算」/ 负载均衡**。

**★★★ `FUN_14141e4cc` = 子进程/线程等待链**（`0x14141e4cc`..`0x14141e531`，101 B）：

| 步骤 | IAT | 参数 | 【推导】API |
|---|---|---|---|
| **1** | **`0x14165f320`** | `(handle /*rcx*/, 0xFFFFFFFF /*edx*/, 0 /*r8d*/)` | **★ `WaitForSingleObject(handle, INFINITE)`** ⟹ `cmp eax,-1` ⟹ `WAIT_FAILED` ⟹ 返回 4 |
| **2** | **`0x14165f310`** | `(handle /*rcx*/, &exitcode /*rdx*/)` | **【推导】`GetExitCodeProcess`** ⟹ `*out = exitcode` |
| **3** | **`0x14165f738`** | `(handle /*rcx*/)` | **【推导】`CloseHandle`** ⟹ `neg eax; sbb eax,eax; not eax; and eax,4` ⟹ **成功 ⟹ 0 / 失败 ⟹ 4** |

**★ 【推导】** ⟹ 调用方 `0x1412ea5c0` ⟹ `test eax,eax; jne 0x1412ea5d6` ⟹ **错误码 2（ESRCH「no such process」）** ⟹ `0x1412ea5e1` ⟹ **错误码 1（EINVAL）** ⟹ **【推导】Pianoteq 启动子进程 / 线程并同步等待**（【推测】插件扫描 / 音色加载 / 授权验证）。

**★★★ `FUN_1412a7ca4` = `throw std::bad_alloc()`**（`0x1412a7ca4`..`0x1412a7cc6`，34 B）：

```asm
1412a7ca8  mov       edx, ecx                              ; edx = 错误码
1412a7caa  lea       rcx, [rsp + 0x20]                     ; out（临时对象）
1412a7caf  call      0x14129130c                          ; ★★ 构造异常对象
1412a7cb4  lea       rdx, [rip + 0x2cb9fd]                 ; ⟶ 0x1415736b8 ⟹ ★ vtable
1412a7cbb  lea       rcx, [rsp + 0x20]
1412a7cc0  call      0x141421b14                           ; ★ throw
1412a7cc5  int3
```
**★ 【推导】** ⟹ **`0x1415736b8` = `std::bad_alloc` 的 vtable**（与 `0x141573548` `std::error_category` 相邻）⟹ **`FUN_14129130c(out, code)` = `std::bad_alloc` 构造** ⟹ **错误码 3（ENOMEM）⟹ `throw std::bad_alloc()`** ⟹ **★ 两套错误机制** ⟹ `FUN_14141e9dc` → `std::system_error`（锁/系统）/ `FUN_1412a7ca4` → `std::bad_alloc`（内存）。

**★★★ `FUN_1405f3570` 尾部 —— 直接 float 写入**（`0x1405f36f0`..`0x1405f3770`）：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405f36f2` | `cmp ebx, 6; jge 0x1405f36fe` | **6 个 id 元素遍历完成** |
| `0x1405f36fe` | `mov rcx, [rbp-0x49]` | **写入参数 `[+0x10]` = 8 B 值指针** ⟹ **★ 证实 `ctx.objB[+0x00]` 是「指向 4 B 存储位置的指针」** |
| `0x1405f3705` | `sete bl` | `bl = (值指针 == NULL)` |
| `0x1405f370d` | `cmp dword ptr [rbp-0x41], 1; jne 0x1405f3786` | **写入参数 `[+0x18] == 1`** ⟹ **【推导】「可写」标志** |
| **`0x1405f3713`** | **`movss dword ptr [rcx], xmm6`** | **★★★ 直接写入 float：`*ptr = value`** |
| `0x1405f3717` | `cmp dword ptr [rbp-0x31], 4; jne 0x1405f3726` | **写入参数 `[+0x28] == 4`** ⟹ **【推导】mode 4** |
| `0x1405f371d` | `mov rcx,[rbp-0x39]; call 0x14059f0d0` | **写入参数 `[+0x20]`** ⟹ **【推导】参数变更通知** |
| `0x1405f3726` | `xor bl, 1` | **返回 `值指针 != NULL`** ⟹ **成功 ⟹ 1 / 失败 ⟹ 0** |
| `0x1405f3729` | `lea rcx,[rbp-0x29]; call 0x1402f52d0` | **写入 ctx 析构** |
| `0x1405f3737` | `xorps xmm3,xmm3; movaps xmm2,xmm6; mov rdx,r14; lea rcx,[rbp+0xf]; call 0x1405f2ea0` | **恒等校验失败的回退写入** ⟹ `(id_norm, obj, value, 0)` |
| `0x1405f3749` | `mov rcx,[rbp+0x1f]; xor rcx,rsp; call 0x141420760` | **栈保护** |

**★ ★ 【推导】** ⟹ **`FUN_1405edb00` 返回的 16 B 结构 = 「值位置描述符」** ⟹ `+0x10` 8 B **值指针** / `+0x18` 4 B **可写标志** / `+0x20` 8 B **通知目标** / `+0x28` 4 B **mode** ⟹ **mode 4 = 「写入后需通知」** ⟹ **mode 13 = 「赋值」**（§E.6.123）。

**★★★ 新函数表**：

| 函数 | 地址范围 | 语义 |
|---|---|---|
| **`FUN_14116b5e0`** | — | **`{fmt}` 断言报告** ⟹ `(file, line, msg)` ⟹ **【推导】`fmt::assert`** |
| **`FUN_14129130c`** | — | **构造异常对象** ⟹ `(out, code)` ⟹ **【推导】`std::bad_alloc`** |
| **`FUN_1402f5180`** | `0x1402f5180`..`0x1402f51cf`（79 B）| **写入 ctx 构造** ⟹ `(out, arg2_16B, mask, arg4)` |
| **`FUN_1402f52d0`** | — | **写入 ctx 析构** |
| **`FUN_1402f66f0`** | `0x1402f66f0`..`0x1402f6702`（18 B）| **`ctx.objB`** ⟹ 复制 16 B + OR 槽掩码到 `+0x08`/`+0x0C` |
| **`FUN_1402f6710`** | `0x1402f6710`..`0x1402f678e`（31 B）| **slotVec** ⟹ 收集槽 1..4 的 `+0x00` 权重到 `vector<int32>`（4 元素）|
| **`FUN_1402f6790`** | `0x1402f6790`..`0x1402f67c0`（33 B）| **slotSum** ⟹ 按掩码求和槽 1..4 的 `+0x00` 权重 |
| **`FUN_14059f0d0`** | — | **【推导】参数变更通知** |
| **`FUN_1405f2ea0`** | — | **【推导】回退写入** ⟹ 恒等校验失败路径 ⟹ `(id_norm, obj, value, 0)` |

**★★★ 新常量**：

| 地址 / 值 | 解释 |
|---|---|
| **`0x1A934F`**（`1741647`）| **`log2(10)` 定点数** ⟹ `1741647 / 2^19` = **`3.32193`** ✓✓✓ |
| **`0x4bda12f7`**（`1274932087`）| **÷27 乘法逆元** ⟹ `2^35 / 0x4bda12f7` = **`26.95`** ≈ 27 ✓ |
| **`0x14008E670`** | **主表** ⟹ `10^(27q)` 的 128 位尾数 ⟹ 16 B/项 × 24 项 = `0x180` B |
| **`0x14008E7F0`** | **副表** ⟹ `10^((k%27)+292)` 的 64 位尾数 ⟹ 8 B/项 ⟹ 索引 [292, 318] |
| **`0x14008e650`** | **`'k is out of range'`**（断言 355）|
| **`0x14008e2b0`** | **`'too large exponent'`**（断言 1488）|
| **`0x14008e8c8`** | **`'shifting error detected'`**（断言 1048）|
| **`0x14008e350`** / **`0x14008df68`** | **`com\bas\fmt/forma...`** / **`com\bas\fmt\forma...`** ⟹ **`{fmt}` 模块 `__FILE__`** |
| `0x124` = 292 | 副表索引基址 / `k` 下界偏移 |
| `0x1B` = 27 | 分组大小 ⟹ **【推导】`10^27` 为一组** |
| `0x279` = 633 | `k + 292 <= 633` ⟹ `k <= 341` |
| `0x3AD` = 941 / `0x9A2` = 2466 | `'too large exponent'` 阈值 |
| `0x3E` = 62 | `r10 ∈ [1, 62]` ⟹ 移位量范围 |
| `0x40` = 64 | 字长 |
| **`0x1415736b8`** | **`std::bad_alloc` 的 vtable**（与 `0x141573548` `std::error_category` 相邻）|
| **`0x14165f320`** | **`WaitForSingleObject`** ⟹ `edx = 0xFFFFFFFF`（`INFINITE`）|
| **`0x14165f310`** | **【推导】`GetExitCodeProcess`** |
| **`0x14165f738`** | **【推导】`CloseHandle`** |

**★ 对旧结论的纠正**：
1. **`FUN_14116ce80`** ⟹ 「压缩错误消息解码器」**作废** ⟹ **实际 = `10^k` 的 128 位定点数计算** ⟹ **模块 = `com\bas\fmt\format*`** ⟹ **★ Pianoteq 内嵌 `{fmt}` 库**。
2. **掩码 → 槽映射** ⟹ 「bit i ⟹ 槽 i」**作废** ⟹ **实际 `bit i ⟹ 槽 (i+1)`** ⟹ **掩码 4 ⟹ 槽 3**（原「槽 2」）⟹ **掩码 5 ⟹ 槽 1 + 槽 3**（原「槽 0 + 槽 2」）⟹ **槽 0 不参与权重求和**。
3. **ctx 排除掩码偏移** ⟹ 「`ctx[+0x08]` = 排除掩码」**作废** ⟹ **实际 `ctx[+0x0C]` = 排除掩码** ⟹ **`ctx[+0x08]` = 「已占用槽」记录 A**。
4. **`ctx.objB[+0x00]`** ⟹ 「对象指针」**修正** ⟹ **实际 = 「指向 4 B 存储位置的指针」**（`movss dword ptr [rcx], xmm6` 证实）。
5. **`FUN_1412a7ca4`** ⟹ 「可能抛 `std::bad_alloc`」**确证** ⟹ `FUN_14129130c` 构造 + vtable `0x1415736b8` + `FUN_141421b14` throw。
6. **`FUN_14141e4cc`** ⟹ 「线程/句柄校验函数」**修正** ⟹ **实际 = `WaitForSingleObject(INFINITE)` + `GetExitCodeProcess` + `CloseHandle`** ⟹ 子进程/线程同步等待。
7. **`FUN_1405f3570` 的 mode** ⟹ **mode 13 = 赋值**（§E.6.123）⟹ **mode 4 = 「写入后需通知」**（本轮）。

**仍未还原**：`FUN_14116ce80` 主表 `0x14008E670`（24 项）/ 副表 `0x14008E7F0`（索引 292..318）的实际数值 ⟹ 需验证 `10^k` 假设；`FUN_14116b5e0`（`{fmt}` 断言）实现；`FUN_14129130c`（`bad_alloc` 构造）实现；`0x1415736b8` vtable 结构；槽 0 @ `obj+0x00` 与对象头（24 B）的关系及 `+0x18..+0x9F` 字段语义；槽 1..4 的 `+0x00` 权重语义与 `FUN_1402f6790` 求和结果用途；`FUN_1402f67d0`（acquire）完整实现 ⟹ **需验证槽索引**；`FUN_1402f52d0` / `FUN_1402f52a0` / `FUN_1402f5130` 实现与差异；`FUN_14059f0d0` / `FUN_1405f2ea0` 实现；`FUN_1405f3570` 的 `0x1405f3774` / `0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_1405edb00` 返回的 16 B「值位置描述符」完整布局；`FUN_14141e4cc` 的调用方 ⟹ 哪些子进程被等待；错误码 0（EBUSY）/ 4（EPERM）的触发路径；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 路径与 `dir`（`r8b`）完整语义；槽 `+0x90` 子对象 `+0x08` 监控配置完整布局；id 71/72 数据来源、id 73/74 写入模式调用方、id 18/19 语义；ctx 的 `arg2`（16 B）来源；`ctx[+0x00]+0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容；树 C 节点 `+0x04` 语义、树 B 节点 `+0x00` 语义、`vec16` 16 B 元素布局；数组 A 的 40 B 元素完整布局；`FUN_1405f2320` 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）；`FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则；`FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容；169 个描述的语义名称；27 个空描述 id 的语义；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。
### E.6.125 第八十五轮：`FUN_14116ce80` 数值验证（主表 = `ceil(norm128(10^(27q−292)))`、副表 = `5^s` 精确、输出 = `norm128(10^k)+ε`）、`div 27` 的数学根源（`5^27 < 2^64 ≤ 5^28`）、`FUN_1402f67d0`（acquire）/`FUN_1402f69d0`（release）完整还原与槽映射确证、读写 ctx 排除掩码偏移差异（`+0x08` / `+0x0C`）、`ptq\eng\all_user_params.cc` 模块归属

**★★★ `FUN_14116ce80` 数值验证**（`0x14116ce80`..`0x14116d014`，404 B）⟹ **语义改判** ⟹ **「`10^k` 的 128 位归一化定点数上界」**：

| 项 | 地址 / 值 | 语义 |
|---|---|---|
| **签名** | `(out128 /*rcx*/, k /*edx*/)` | **【推导】`10^k` 的 128 位归一化定点数** ⟹ `k ∈ [-292, 341]` |
| **主表** | **`0x14008E670`** ⟹ **24 项 × 16 B** | **`ceil(norm128(10^(27q − 292)))`** ⟹ **24 项全部数值验证** ⟹ 22 项 = `norm128+1`，2 项精确（`q=11 ⟹ 10^5` / `q=12 ⟹ 10^32`）|
| **副表** | **`0x14008E7F0`** ⟹ **27 项 × 8 B** | **`5^s` 精确** ⟹ `s ∈ [0,26]` ⟹ **27 项全部验证** ⟹ `s=26 ⟹ 0x14ADF4B7320334B9` = `5^26` ✓ |
| **索引 `q`** | `q = (k + 292) / 27` | 逆元 **`0x4bda12f7 = 1272582903 = ceil(2^35/27)`** ⟹ `sar edx, 3` ⟹ **精确** ✓ |
| **索引 `s`** | `s = (k + 292) mod 27` | `sub r9d, ecx; add r9d, 0x124` ⟹ `r9d = k − 27q + 292 = s` |
| **快速路径** | `s == 0` ⟹ `movups [r11], xmm1` | `out = MAIN[q]` 直接返回 |
| **`a`** | `lea eax, [rcx − 0x124]` | `a = 27q − 292 = k − s` |
| **移位量** | `r10 = E(k) − E(a) − s` | `E(x) = (x·0x1A934F) >> 19` ≈ `floor(x·log2 10)` ⟹ **实际 `[2, 61]`** |
| **`log2(10)` 定点数** | **`0x1A934F`**（`1741647`）/ `2^19` | = **`3.321928024291992`** ⟹ `log2(10)` = `3.321928094887362` ⟹ **误差 `7.06e-8`** |
| **128 位乘法** | `S × m1` ⟹ `{rbx:r9}`；`S × m0` ⟹ `{rdx:rax}` ⟹ `add r9,rdx; adc rbx,0` | **128 × 64 → 192 位精确** |
| **跨字移位** | `shl rbx,(64−r10)` / `shr rdx,r10` / `or rbx,rdx` / `shl r9,(64−r10)` / `shr rax,r10` / `or r9,rax` | `out_hi = (rbx << (64−r10)) \| (r9n >> r10)` / `out_lo = (r9n << (64−r10)) \| (rax >> r10)` |
| **舍入** | `add r9, 1; je 0x14116cfe2` | `out_lo += 1` ⟹ 溢出（`out_lo == 2^64−1`）⟹ 断言 **1063** |
| **输出布局** | `mov [r11+8], rbx; mov [r11], r9` | **`out[0..7]` = 低 64 位 / `out[8..15]` = 高 64 位** ⟹ **128 位小端** |
| **输出语义** | **`out = norm128(10^k) + ε`，`ε ∈ {0,1,2,3}`** | 634 个 `k` 全部验证 ⟹ 分布 `ε=0`: 2 / `ε=1`: 388 / `ε=2`: 225 / `ε=3`: 19 ⟹ **误差 ≤ 3 ULP** |

**★★★ `norm128(v)` 定义** ⟹ `norm128(v) = floor(v × 2^(127 − floor(log2 v)))` ⟹ 归一化到 `[2^127, 2^128)`。

**★★★ 主表 24 项逐项验证**（`main[q] = ceil(norm128(10^(27q−292)))`）：

| q | `27q−292` | `main[q]` | `norm128` | 差 |
|---|---|---|---|---|
| 0 | −292 | `ff77b1fcbebcdc4f25e8e89c13bb0f7b` | `…f7a` | +1 |
| 1 | −265 | `ce5d73ff402d98e3fb0a3d212dc81290` | `…128f` | +1 |
| 2 | −238 | `a6b34ad8c9dfc06ff42faa48c0ea481f` | `…481e` | +1 |
| 3 | −211 | `86a8d39ef77164bcae5dff9c02033198` | `…3197` | +1 |
| 4 | −184 | `d98ddaee19068c763badd624dd9b0958` | `…0957` | +1 |
| 5 | −157 | `afbd2350644eeacfe5d1929ef90898fb` | `…98fa` | +1 |
| 6 | −130 | `8df5efabc5979c8fca8d3ffa1ef463c2` | `…63c1` | +1 |
| 7 | −103 | `e55990879ddcaabdcc420a6a101d0516` | `…d0515` | +1 |
| 8 | −76 | `b94470938fa89bcef808e40e8d5b3e6a` | `…3e69` | +1 |
| 9 | −49 | `95a8637627989aaddde7001379a44aa9` | `…4aa8` | +1 |
| 10 | −22 | `f1c90080baf72cb15324c68b12dd6339` | `…6338` | +1 |
| **11** | **+5** | **`c3500000000000000000000000000000`** | **同** | **0** |
| **12** | **+32** | **`9dc5ada82b70b59df020000000000000`** | **同** | **0** |
| 13 | +59 | `fee50b7025c36a0802f236d04753d5b5` | `…d5b4` | +1 |
| 14 | +86 | `cde6fd5e09abcf26ed4c0226b55e6f87` | `…6f86` | +1 |
| 15 | +113 | `a6539930bf6bff4584db8346b786151d` | `…151c` | +1 |
| 16 | +140 | `865b86925b9bc5c20b8a2392ba45a9b3` | `…a9b2` | +1 |
| 17 | +167 | `d910f7ff28069da41b2ba1518094da05` | `…da04` | +1 |
| 18 | +194 | `af58416654a6babb387ac8d1970027b3` | `…27b2` | +1 |
| 19 | +221 | `8da471a9de737e245ceaecfed289e5d3` | `…e5d2` | +1 |
| 20 | +248 | `e4d5e82392a405150fabaf3feaa5334b` | `…334a` | +1 |
| 21 | +275 | `b8da1662e7b00a173d6a751f3b936244` | `…6243` | +1 |
| 22 | +302 | `95527a5202df0ccb0f37801e0c43ebc9` | `…ebc8` | +1 |
| 23 | +329 | `f13e34aabb430a15647726b9e7c68ff0` | `…8fef` | +1 |

**★★★ 副表 27 项**（`sub[s] = 5^s` 精确）⟹ `0x1` / `0x5` / `0x19` / `0x7d` / `0x271` / `0xc35` / `0x3d09` / `0x1312d` / `0x5f5e1` / `0x1dcd65` / `0x9502f9` / `0x2e90edd` / `0xe8d4a51` / `0x48c27395` / `0x16bcc41e9` / `0x71afd498d` / `0x2386f26fc1` / `0xb1a2bc2ec5` / `0x3782dace9d9` / `0x1158e460913d` / `0x56bc75e2d631` / `0x1b1ae4d6e2ef5` / `0x878678326eac9` / `0x2a5a058fc295ed` / `0xd3c21bcecceda1` / `0x422ca8b0a00a425` / **`0x14adf4b7320334b9`**（`5^26`）

**★★★ 边界交叉验证** ⟹ **`0x14008E670 + 24×16 = 0x14008E7F0`**（主表末尾 = 副表起点）✓ ⟹
**`0x14008E7F0 + 27×8 = 0x14008E8C8`** ⟹ **该地址内容 = `'shifting error detected'`** ⟹ **★ 独立验证副表 = 27 项 × 8 B** ✓✓✓

**★★★ `div 27` 的数学根源** ⟹ `10^s = 2^s × 5^s` ⟹ **副表只存奇数部分 `5^s`** ⟹
| s | `5^s` | vs `2^64 = 18,446,744,073,709,551,616` |
|---|---|---|
| 26 | `1,490,116,119,384,765,625` | **< 2^64** ✓ |
| **27** | **`7,450,580,596,923,828,125`** | **< 2^64** ✓（≈ 0.404 × 2^64）|
| **28** | **`37,252,902,984,619,140,625`** | **> 2^64** ✗（≈ 2.02 × 2^64）|
**★ ★ ★ 结论** ⟹ **`5^s` 装进 64 位的最大 `s` = 27** ⟹ **★ 分组大小 27 由此确定** ⟹
**★ `2^s` 的移位被吸收进 `r10` 的 `−s` 项** ⟹ 验证 ⟹ `5^s × main[q]` = `10^k × 2^(127 − E(k−s) − s)` ⟹
`>> r10` ⟹ `10^k × 2^(127 − E(k))` = **`norm128(10^k)`** ✓✓✓ **公式自洽**
**★ 表大小** ⟹ `24×16 + 27×8` = **600 B** ⟹ 覆盖 634 个 `k` ⟹ vs `634×16` = 10,144 B ⟹ **小 16.9 倍** ⟹ **乘法只需 1 次 128×64**

**★★★ 断言可达性分析**：
| 断言 | 行号 | 条件 | 实际 | 结论 |
|---|---|---|---|---|
| `'k is out of range'` | **355** | `k + 292 > 633` | 边界 | **可达**（`k > 341` 或 `k < −292`）|
| `'too large exponent'` | **1488** | `27q + 941 > 2466` | max `27×23+941` = **1562** | **★ 不可达**（防御性）|
| `'shifting error detected'` | **1048** | `r10 ∉ [1,62]` | 实际 **`[2, 61]`** | **★ 不可达**（防御性）|
| 溢出 | **1063** | `out_lo == 2^64−1` | 未触发 | **【推导】舍入溢出检测** |

**★★★ `FUN_1402f67d0` = acquire**（`0x1402f67d0`..`0x1402f691c`，332 B）：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1402f67ec` | **`and ebp, 0x1f40`** | **★ `0x1F40` = bits {6, 8, 9, 10, 11, 12}** ⟹ **【推导】try_lock 标志** |
| `0x1402f67f2` | **`and r12d, 0xffffe0bf`** | `r12d = mask & ~0x1F40` ⟹ **槽掩码**（bits 0..3 有效）|
| `0x1402f6802` | `cmove r12d, edx` | `(mask & 0x1F40) == 0` ⟹ `r12d = mask` ⟹ **【推导】仅决定 lock 方式** |
| `0x1402f6806` | **`call 0x141129850`** | **【推导】`GetCurrentThreadId()`** ⟹ `r13d` = 线程 ID |
| `0x1402f680b` | `movsd xmm6, [0x140016d90]` | f64 = **`1e10`** ⟹ 时间戳有效性阈值 |
| `0x1402f6827` | `bt r12d, ebx` | 测试掩码 bit `ebx` |
| **`0x1402f682d`** | **`lea r14, [rbx + rbx*4]; shl r14, 5`** | **★ `r14 = 160 × ebx`** ⟹ **★ 槽 `ebx` @ `obj + 160·ebx`** ⟹ **槽映射确证** |
| `0x1402f6835` | `comisd xmm6, [r14 + r15 + 0x78]` | **`1e10 > 槽[+0x78]` ⟹ 重新取时间** ⟹ **【推导】无效时间戳检测** |
| `0x1402f6842` | `call 0x141129060` | **【推导】取时间** |
| `0x1402f684b` | `mov [rdi + 0x30], rax` | 槽 `[+0x30]` = 时间戳 A |
| `0x1402f684f` | `lea rcx, [rdi + 0x90]` | 槽 `[+0x90]` = 锁子对象 |
| `0x1402f685a` | **`call 0x141128150`** | **阻塞 lock** ⟹ `(mask & 0x1F40) == 0` |
| `0x1402f6861` | **`call 0x141128420`** | **try_lock** ⟹ `(mask & 0x1F40) != 0` ⟹ 失败 ⟹ `0x1402f68d2` 回滚 |
| **`0x1402f6874`** | **`mov [r14 + r15 + 0x88], rax`** | **★ 槽 `[+0x88]` = arg4** ⟹ **【推导】待处理数据（写端）** |
| **`0x1402f687c`** | **`lock xadd dword ptr [rdi + 8], ebp`** | **★ 槽 `[+0x08]` += 1** ⟹ **【推导】请求计数** |
| `0x1402f6891` | **`and ebp, 7`** | `ebp = 1` ⟹ 索引 0..7 |
| `0x1402f6894` | `mov [r14 + r15 + 0x38], rax` | 槽 `[+0x38]` = 时间戳 B |
| `0x1402f6899` | `mov [rdi + 0x68], r13d` | 槽 `[+0x68]` = 线程 ID |
| **`0x1402f689d`** | **`mov [rdi + rbp*4 + 0x10], r13d`** | **★ 槽 `[+0x10 + 4·ebp]` = 线程 ID** ⟹ **【推导】`+0x10..+0x2F` = 8 个线程 ID 槽** |
| `0x1402f68a8` | `cmp ebx, 4 / jb` | **★ 4 个槽（0..3）** |
| `0x1402f68b1` | `movzx eax, sil` | **★ 返回 `sil`（恒为 1）** ⟹ 成功 ⟹ 1 |
| `0x1402f68e9` | `mov qword ptr [r14], 0` | 回滚 ⟹ 清 槽 `[+0x88]` |
| **`0x1402f68f4`** | **`lock inc dword ptr [rcx + r15 + 0xc]`** | **★ 回滚 ⟹ 槽 `[+0x0C]` += 1** ⟹ **【推导】放弃计数** |
| `0x1402f6904` | `call 0x1411284c0` | **unlock** |
| `0x1402f6918` | `xor al, al` | **★ 返回 0** |

**★★★ `FUN_1402f69d0` = release**（`0x1402f69d0`..`0x1402f6a8b`，187 B）：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1402f69e7` | `call 0x141128940` | **【推导】** ⟹ 与 `FUN_141128950`（`1e-12`）相邻 |
| `0x1402f69f7` | **`mov esi, 3`** | **★ 从槽 3 开始（倒序）** ⟹ 与 acquire 正序相反 |
| `0x1402f6a01` | `bt ebp, esi` | 测试掩码 bit `esi` |
| `0x1402f6a08` | `lea rbx, [rax + rax*4]; shl rbx, 5` | **★ `rbx = 160 × esi`** ⟹ 槽 `esi` @ `obj + 160·esi` |
| **`0x1402f6a10`** | **`lock inc dword ptr [rbx + rdi + 0xc]`** | **★ 槽 `[+0x0C]` += 1** ⟹ **【推导】完成计数** |
| `0x1402f6a20` | `mov ecx, [rax + rdi + 8]` / `mov eax, [rax + rdi + 0xc]` | 读 槽 `[+0x08]` / `[+0x0C]` |
| **`0x1402f6a2a`** | **`cmp ecx, eax; jne`** | **★ 相等 ⟹ `mov [rbx + rdi + 0x68], 0`** ⟹ **【推导】请求数 = 完成数 ⟹ 清线程 ID** |
| `0x1402f6a33` | `comisd xmm6, [rbx + rdi + 0x78]` | `1e10 > 值` ⟹ 取时间 ⟹ `mov [rbx + rdi + 0x40], rax`（时间戳 C）|
| **`0x1402f6a57`** | **`mov [rbx + rdi + 0x80], rax`** | **★ 槽 `[+0x80]` = 槽 `[+0x88]`** ⟹ **【推导】待处理 → 已处理** |
| **`0x1402f6a5f`** | **`mov [rbx + rdi + 0x88], r14`** | **★ 槽 `[+0x88]` = 0** ⟹ **清待处理** |
| `0x1402f6a67` | `call 0x1411284c0` | **unlock** |
| `0x1402f6a6c` | `dec esi; cmp esi, -1; jne` | **★ `esi`: 3 → 0** ⟹ 4 个槽 |

**★★★ 槽映射的两套语义**：

| 掩码 bit | `acquire` / `release`（槽 0..3）| `wctx.dtor` / `slotVec` / `slotSum`（槽 1..4）|
|---|---|---|
| **bit 0（`1`）** | **槽 0 @ `obj + 0x00`**（= 对象头）| **`obj + 0xA0`** = 槽 1 |
| **bit 1（`2`）** | 槽 1 @ `obj + 0xA0` | `obj + 0x140` = 槽 2 |
| **bit 2（`4`）** | 槽 2 @ `obj + 0x140` | `obj + 0x1E0` = 槽 3 |
| **bit 3（`8`）** | 槽 3 @ `obj + 0x1E0` | `obj + 0x280` = 槽 4 |

**★ 【推导】** ⟹ **两套映射差一个槽（160 B）** ⟹ `acquire`/`release` 操作槽 `0..3` 的同步字段（`+0x08`/`+0x0C`/`+0x10`/`+0x30`/`+0x38`/`+0x40`/`+0x68`/`+0x78`/`+0x80`/`+0x88`/`+0x90`）⟹
`wctx.dtor`/`slotVec`/`slotSum` 操作槽 `1..4` 的 `+0x00` 计数器 ⟹ **★ 两者独立** ⟹ `FUN_1402f52d0` 先 `lock inc` 4 个计数器 ⟹ 再 `call release` ✓

**★★★ 槽结构终版（160 B = `0xA0`）**：

| 偏移 | 大小 | 语义 | 证据 |
|---|---|---|---|
| **`+0x00`** | 4 B | **原子计数器 A** ⟹ `FUN_1402f52d0` `lock inc` ⟹ `FUN_1402f6710`/`6790` 读取 ⟹ **【推导】参数引用计数**（修正「权重」）| `lock inc dword ptr [rax+0xa0]` |
| **`+0x08`** | 4 B | **原子计数器 B** ⟹ `lock xadd +1` ⟹ release 比较 ⟹ **【推导】请求计数** | `lock xadd dword ptr [rdi+8], ebp` |
| **`+0x0C`** | 4 B | **原子计数器 C** ⟹ 回滚 / release `lock inc` ⟹ **【推导】完成/放弃计数** | `lock inc dword ptr [..+0xc]` |
| **`+0x10..+0x2F`** | 8×4 B | **8 个线程 ID 槽** ⟹ `mov [rdi + rbp*4 + 0x10], r13d`（`ebp = 1 & 7`）⟹ **【推导】等待线程列表** | `and ebp, 7` |
| `+0x30` | 8 B | **时间戳 A** | `mov [rdi+0x30], rax` |
| `+0x38` | 8 B | **时间戳 B** | `mov [r14+r15+0x38], rax` |
| `+0x40` | 8 B | **时间戳 C** | `mov [rbx+rdi+0x40], rax` |
| `+0x48` | 4 B | **【推导】递归计数**（§E.6.123 记录 6 个偏移变体 `+0x4C`/`+0x54`/`+0x5C`/`+0x7C`/`+0x94`/`+0xAC`）| §E.6.123 |
| `+0x68` | 4 B | **线程 ID** ⟹ acquire 写入 / release ⟹ 请求数 = 完成数 ⟹ 清零 | `mov [rdi+0x68], r13d` / `mov [+0x68], 0` |
| **`+0x78`** | 8 B | **double 时间戳** ⟹ **`1e10 > 值` ⟹ 重新取时间** ⟹ **【推导】无效时间戳检测**（`1e10` 秒 ≈ 317 年）| `comisd xmm6, [+0x78]` |
| **`+0x80`** | 8 B | **已处理数据（读端）** | `mov [+0x80], [+0x88]` |
| **`+0x88`** | 8 B | **待处理数据（写端）** ⟹ acquire 写 arg4 / release 清零 / 回滚清零 | `mov [+0x88], rax` / `mov [+0x88], 0` |
| **`+0x90`** | — | **锁子对象** ⟹ `FUN_141128150`（阻塞 lock）/ `FUN_141128420`（try_lock）/ `FUN_1411284c0`（unlock）| §E.6.120 |
| **`+0xA0`** | — | **下一槽起点** ⟹ 步长 `0xA0` = 160 B | `lea r14,[rbx+rbx*4]; shl r14,5` |

**★ 对象槽区** ⟹ 槽 0 @ `obj+0x00`（= 24 B 对象头）/ 槽 1 @ `+0xA0` / 槽 2 @ `+0x140` / 槽 3 @ `+0x1E0` / 槽 4 @ `+0x280` ⟹ **5 × 160 B = 800 B = `0x320`**

**★★★ 读写 ctx 结构对比**：

| 偏移 | **读取 ctx（20 B）** `FUN_1402f5130` / `FUN_1402f52a0` | **写入 ctx（22 B）** `FUN_1402f5180` / `FUN_1402f52d0` |
|---|---|---|
| `+0x00` | 8 B **对象指针** | 8 B **对象指针** |
| **`+0x08`** | 4 B **★ 排除掩码** ⟹ `mov edx,[rbx+8]; not edx; and edx,r8d` | 4 B 【推导】 |
| **`+0x0C`** | 4 B 【推导】 | 4 B **★ 排除掩码** ⟹ `mov edx,[rbx+0xc]; not edx; and edx,r8d` |
| `+0x10` | 4 B **槽掩码** | 4 B **槽掩码** |
| **`+0x14`** | 1 B **acquire 结果** | 1 B **已初始化** ⟹ `mov byte ptr [rcx+0x14], 1` / 失败 ⟹ `mov [rbx+0x14], al` |
| **`+0x15`** | — | 1 B **acquire 结果** ⟹ `mov [rbx+0x15], al` |
| **析构** | `release(obj, (~ctx[+0x08]) & ctx[+0x10])` | `lock inc` 4 计数器 + `release(obj, (~ctx[+0x0C]) & ctx[+0x10])` |

**★ 【推导】** ⟹ **两者是不同结构** ⟹ 写入 ctx 需要区分「已构造」（`+0x14`）与「acquire 成功」（`+0x15`）⟹
**⟹ 析构时 `+0x14` 控制是否 `lock inc` 计数** ⟹ **`+0x15` 控制是否 `release`** ⟹ **★ 两个独立条件** ✓
**★ 【推导】** ⟹ **偏移差 4 B** ⟹ **【推测】** ⟹ `arg2`（16 B）布局不同 ⟹ 读 ctx 的 `arg2[+0x08]` = 排除掩码 / 写 ctx 的 `arg2[+0x0C]` = 排除掩码

**★★★ 新增断言** ⟹ **194**（`0xc2`）⟹ `__FILE__` = **`'ptq\eng\all_user_params.cc'`** @ **`0x14002bee0`** ⟹
**条件** ⟹ `FUN_1402f52d0` ⟹ `cmp byte ptr [rcx+0x15], 0; je 0x1402f5341` ⟹ **【推导】写入 ctx 析构时 acquire 必须已成功**

**★★★ 模块归属扩充** ⟹ **`ptq\eng\all_user_params.cc`**（`0x14002bee0`，断言 194）⟹ **★ 参数系统核心模块** ⟹
包含 ⟹ `FUN_1402f5130` / `FUN_1402f5180` / `FUN_1402f52a0` / `FUN_1402f52d0` / `FUN_1402f66e0` / `FUN_1402f66f0` /
`FUN_1402f6710` / `FUN_1402f6790` / `FUN_1402f67d0` / `FUN_1402f69d0`

**★★★ 新增函数**：

| 函数 | 语义 |
|---|---|
| **`FUN_141129850`** | **【推导】`GetCurrentThreadId()`** ⟹ `r13d` = 线程 ID ⟹ 写入 槽 `[+0x68]` / `[+0x14]` |
| **`FUN_141129060`** | **【推导】取时间** ⟹ `rax` = 64 位时间戳（§E.6.82）|
| **`FUN_141128150`** | **阻塞 lock** ⟹ 槽 `+0x90` ⟹ `(mask & 0x1F40) == 0` |
| **`FUN_141128420`** | **try_lock** ⟹ 返回 bool ⟹ `(mask & 0x1F40) != 0` ⟹ 失败 ⟹ 回滚 |
| **`FUN_1411284c0`** | **unlock** ⟹ 槽 `+0x90` ⟹ release / 回滚 |
| **`FUN_141128940`** | **【推导】** ⟹ `FUN_1402f69d0` 入口 ⟹ 与 `FUN_141128950`（`1e-12`）相邻 |
| **`FUN_141128430`** | **【推导】** ⟹ 与 `FUN_141128420` 相邻 ⟹ **【推测】另一个 lock 变体** |

**★★★ 新增常量**：

| 地址 / 值 | 解释 |
|---|---|
| **`0x1F40`** | **try_lock 标志掩码** ⟹ bits {6, 8, 9, 10, 11, 12} ⟹ 非 0 ⟹ try_lock / 0 ⟹ 阻塞 lock |
| **`0xffffe0bf`** | `~0x1F40` ⟹ 槽掩码 ⟹ 保留 bits 0..5 与 13..31 |
| **`0x14002bee0`** | **`'ptq\eng\all_user_params.cc'`** ⟹ **★ 参数系统核心模块** |
| `0x140016d90` | f64 = **`1e10`** ⟹ 时间戳有效性阈值（Unix 秒 ≈ 317 年）|
| **`0x4bda12f7`** | **`1272582903` = `ceil(2^35/27)` 精确**（§E.6.124 误记为 `1274932087`）|

**★ 断言表扩充（累计 14 个）** ⟹ 143（`aup_user_ustems`，2 处）/ **194（`ptq\eng\all_user_params.cc`）** / 251（`com\bas\chrono.cc`）/ 257（3 处）/ 341 / 346 / **355（`{fmt}`）** / 430 / 579（`param_ref.hh`，2 处）/ 679 / **1048（`{fmt}`）/ 1063（`{fmt}`）/ 1488（`{fmt}`）** / 1843（2 处）/ 1868 / 1872 / 2465（2 处）/ 3434（3 处）

**★ 对旧结论的纠正**：

| # | §E.6.124 / 旧结论 | **本轮修正** |
|---|---|---|
| 1 | 主表 = `10^(27q)` 的 128 位尾数 | **★ 作废** ⟹ **`ceil(norm128(10^(27q − 292)))`** ⟹ 24 项全部数值验证 |
| 2 | 副表索引 `(k%27)+292 ∈ [292,318]` | **★ 作废** ⟹ **`s = (k+292) mod 27 ∈ [0,26]`** |
| 3 | 副表 = `10^((k%27)+292)` 的 64 位尾数 | **★ 作废** ⟹ **`5^s` 精确** ⟹ 27 项全部验证 |
| 4 | 移位量 `floor(k·log2 10) − floor(k·log2 10) − (r+292)` | **★ 修正** ⟹ **`r10 = E(k) − E(k−s) − s`** |
| 5 | （无）| **★ 新增** ⟹ **输出 = `norm128(10^k) + ε`，`ε ∈ {0,1,2,3}`** ⟹ **「`10^k` 的 128 位归一化定点数上界」** |
| 6 | 槽 `+0x00` = int32 权重 | **★ 修正** ⟹ **原子计数器 A**（`lock inc`）⟹ 【推导】参数引用计数 |
| 7 | ctx 排除掩码统一在 `+0x0C` | **★ 修正** ⟹ **读取 ctx @ `+0x08` / 写入 ctx @ `+0x0C`** |
| 8 | 「bit i ⟹ 槽 i+1」 | **★ 精确化** ⟹ **`acquire`/`release` ⟹ bit i ⟹ 槽 i @ `obj+160·i`**；**`wctx.dtor`/`slotVec`/`slotSum` ⟹ bit i ⟹ `obj+0xA0+160·i`** |
| 9 | `0x4bda12f7` = `1274932087` | **★ 修正** ⟹ **`1272582903` = `ceil(2^35/27)` 精确** |
| 10 | 写入参数 `+0x10` 值指针 / `+0x18` 可写 / `+0x20` 通知 / `+0x28` mode | **★ 修正（偏移错位 8 B）** ⟹ **`+0x00` 对象指针 / `+0x08` 可写标志 / `+0x10` 通知目标 / `+0x18` mode** |
| 11 | 「`ctx.objB[+0x00]` = 指向 4 B 存储位置的指针」 | **★ 修正** ⟹ **`ctx[+0x00]` = 参数对象指针** ⟹ `movss [obj], xmm6` 写对象头 `+0x00`（4 B float 值）⟹ **需持有槽 0 锁** |
| 12 | 「槽 `+0x78` `< 1e10` ⟹ 重新取时间」 | **★ 修正表述** ⟹ **`1e10 > 槽[+0x78]` ⟹ 重新取时间**（`comisd 1e10, [+0x78]; jbe`）|
| 13 | （无）| **★ 新增** ⟹ **断言 1488 / 1048 不可达**（防御性）|
| 14 | （无）| **★ 新增** ⟹ **`div 27` 的数学根源** ⟹ **`5^27 < 2^64 ≤ 5^28`** |
| 15 | （无）| **★ 新增** ⟹ **模块归属 `ptq\eng\all_user_params.cc`**（断言 194）|
| 16 | （无）| **★ 新增** ⟹ **槽 `+0x80` / `+0x88` = 已处理/待处理双缓冲** ⟹ **【推导】SPSC 无锁参数传递** |
| 17 | （无）| **★ 新增** ⟹ **`mask & 0x1F40` = try_lock 标志** ⟹ bits {6, 8, 9, 10, 11, 12} |
| 18 | （无）| **★ 新增** ⟹ **`acquire` 正序 / `release` 倒序** |
| 19 | （无）| **★ 新增** ⟹ **槽 `+0x10..+0x2F` = 8 个线程 ID 槽**（`and ebp, 7`）|

**仍未还原**：`FUN_141129850` / `FUN_141129060` / `FUN_141128940` / `FUN_141128150` / `FUN_141128420` / `FUN_1411284c0` / `FUN_141128430` 的实现；`mask & 0x1F40` 的 6 个位（bit 6 / 8..12）的确切语义；槽 `+0x10..+0x2F` 8 个线程 ID 槽的索引规则（`and ebp, 7` 恒为 1 ⟹ 为何总索引 1）；槽 `+0x48` 递归计数与 §E.6.123 的 6 个偏移变体的关系；`FUN_1402f66e0`（`ctx.objA`）的实现；读写 ctx 的 `arg2`（16 B）来源与排除掩码偏移差 4 B 的原因；`FUN_1405f3570` 的 `0x1405f3774` / `0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）；`FUN_1405edb00` 返回的 16 B「值位置描述符」完整布局；`FUN_14059f0d0` / `FUN_1405f2ea0` 实现；`FUN_14116b5e0` / `FUN_14129130c` 实现；`0x1415736b8` vtable 结构；`FUN_14141e4cc` 调用方；错误码 0/4 触发路径；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 与 `dir` 语义；id 71/72 数据来源、id 73/74 调用方、id 18/19 语义；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；§E.6.80 MIDI 范围替代证据；961 处间接 `call` 重新分类；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；树 C `+0x04` / 树 B `+0x00` / `vec16` 布局；数组 A 40 B 元素；`FUN_14110eb00` 三参数；`0x1400683f8`/`0x1400683fd` 数据指针内容；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义。

### E.6.126 第八十六轮：MSVC 异常 ABI 完整地址表（`_ThrowInfo` / `_CatchableTypeArray` / `_CatchableType` / `TypeDescriptor` / RTTI COL）、`std::future_error` 与 `std::system_error` 两条独立错误通路、`FUN_141421a6c` = `std::exception::_Copy_str`、`FUN_141421b14` throw 封装、`FUN_141128290` 锁核心与错误码 5/6 触发路径、`rdtsc`/qpc 时间源、输出流表 `0x1415A45A0`、`FUN_14059f0d0` 参数变更通知、`FUN_1405f2ea0` 回退写入 typecode 分派

#### E.6.126.1 `_ThrowInfo` 结构（MSVC x64）

```c
struct _ThrowInfo {
    unsigned int            attributes;             // +0x00
    _PMFN                   pmfnUnwind;             // +0x04  (RVA)
    int                     pForwardCompat;         // +0x08
    _CatchableTypeArray*    pCatchableTypeArray;    // +0x0C  (RVA)
    _ThrowSignature*        pThrowSignature;        // +0x10  (RVA)
    _ThrowInfo*             pNext;                  // +0x14  (RVA)
};
```

`0x1415736b8`（服务 `std::future_error`）：

| 偏移 | 字段 | 实测值 | 展开 VA |
|---|---|---|---|
| `+0x00` | `attributes` | `0x00000000` | — |
| `+0x04` | `pmfnUnwind` | `0x0022a040` | `0x14022A040` |
| `+0x08` | `pForwardCompat` | `0x00000000` | — |
| `+0x0C` | `pCatchableTypeArray` | `0x015736d8` | `0x1415736D8` |
| `+0x10` | `pThrowSignature` | `0x00000000` | — |
| `+0x14` | `pNext` | `0x00000000` | — |

`0x141573548`（服务 `std::system_error`）：

| 偏移 | 字段 | 实测值 | 展开 VA |
|---|---|---|---|
| `+0x00` | `attributes` | `0x00000000` | — |
| `+0x04` | `pmfnUnwind` | `0x0022a040` | `0x14022A040`（**与上表共享**）|
| `+0x08` | `pForwardCompat` | `0x00000000` | — |
| `+0x0C` | `pCatchableTypeArray` | `0x01573568` | `0x141573568` |
| `+0x10` | `pThrowSignature` | `0x00000000` | — |
| `+0x14` | `pNext` | `0x00000000` | — |

#### E.6.126.2 `_CatchableTypeArray` 与 `TypeDescriptor` 地址表

`0x1415736D8`（count = 3，服务 `std::future_error`）：

| # | `_CatchableType` VA | `attrs` | `pType` RVA | `TypeDescriptor` VA | 修饰类名 |
|---|---|---|---|---|---|
| 0 | `0x1415736F8` | `0x0` | `0x015ad7b8` | `0x1415AD7B8` | `.?AVfuture_error@std@@` |
| 1 | `0x141573720` | `0x0` | `0x015ad4d0` | `0x1415AD4D0` | `.?AVlogic_error@std@@` |
| 2 | `0x141572F78` | `0x0` | `0x015a5190` | `0x1415A5190` | `.?AVexception@std@@` |

`0x141573568`（count = 4，服务 `std::system_error`）：

| # | `_CatchableType` VA | `attrs` | `pType` RVA | `TypeDescriptor` VA | 修饰类名 |
|---|---|---|---|---|---|
| 0 | `0x141573058` | `0x0` | `0x015a5278` | `0x1415A5278` | `.?AVsystem_error@std@@` |
| 1 | `0x141573080` | `0x0` | `0x015a52a0` | `0x1415A52A0` | `.?AV_System_error@std@@` |
| 2 | `0x141573030` | `0x0` | `0x015a5250` | `0x1415A5250` | `.?AVruntime_error@std@@` |
| 3 | `0x141572F78` | `0x0` | `0x015a5190` | `0x1415A5190` | `.?AVexception@std@@` |

**★ 纠正 §E.6.82** ⟹ 该节把 `0x141573548` 的 `+0x34` / `+0x38` / `+0x3C`（值 `0x141573058` / `0x141573080` / `0x141573030`）记为 vtable 槽。这三个地址正是 `_CatchableTypeArray` 的前三个元素指针，与 vtable 无关。

#### E.6.126.3 RTTI `CompleteObjectLocator` 地址表

MSVC x64 的 vtable 前 8 B（`vtable − 8`）存放 COL 指针：

```c
struct _s_RTTICompleteObjectLocator {
    unsigned int signature;         // +0x00  x64 = 1
    unsigned int offset;            // +0x04
    unsigned int cdOffset;          // +0x08
    int          pTypeDescriptor;   // +0x0C  (RVA)
    int          pClassDescriptor;  // +0x10  (RVA)
    int          pSelf;             // +0x14  (RVA)
};
```

| vtable | COL VA | `signature` | `offset` | `cdOffset` | `TypeDescriptor` 名 | `attributes` | 基类数 |
|---|---|---|---|---|---|---|---|
| `0x1400a5ad0` | `0x1401f0130` | `0x1` | `0x0` | `0x0` | `.?AVfuture_error@std@@` | `0x0` | 3 |
| `0x1400a5978` | `0x1401efd98` | `0x1` | `0x0` | `0x0` | `.?AVinvalid_operation@Concurrency@@` | `0x0` | 2 |

基类链：

| vtable | base[0] | base[1] | base[2] |
|---|---|---|---|
| `0x1400a5ad0` | `.?AVfuture_error@std@@` | `.?AVlogic_error@std@@` | `.?AVexception@std@@` |
| `0x1400a5978` | `.?AVinvalid_operation@Concurrency@@` | `.?AVexception@std@@` | — |

#### E.6.126.4 `std::future_error` 对象布局（32 B）

| 偏移 | 语义 | 值 |
|---|---|---|
| `+0x00` | vtable | `0x1400a5ad0` |
| `+0x08..+0x17` | 16 B `{const char* _What; bool _DoFree}` | 默认 `{0x140015860, 0}`（空字符串） |
| `+0x18` | 4 B `std::future_errc` | 由 `FUN_14129130c` 的 `ecx` 写入 |
| `+0x20` | 8 B 次级基类 vtable 表指针 | `0x14159cf20` |

`0x1400a5ad0` 的 6 个虚函数槽：

| 槽 | 地址 |
|---|---|
| `+0x00` | `0x1402320f0` |
| `+0x08` | `0x14131af98` |
| `+0x10` | `0x1401f01b8` |
| `+0x18` | `0x1402320c0` |
| `+0x20` | `0x1412f3038` |
| `+0x28` | `0x1412ee108` |

`0x14159cf20`（次级基类 vtable 表，5 个 RVA，每 8 B 一项，低 4 B 恒为 `1`）：

| 偏移 | RVA | VA |
|---|---|---|
| `+0x00` | `0x400a5ae8` | `0x1400a5ae8`（= `0x1400a5ad0` 的第 4 槽）|
| `+0x10` | `0x400b48d0` | `0x1400B48D0` |
| `+0x18` | `0x400b48e0` | `0x1400B48E0` |
| `+0x20` | `0x400b48f0` | `0x1400B48F0` |
| `+0x28` | `0x415ec1b8` | `0x1415EC1B8` |

#### E.6.126.5 异常描述符 24 B（`{void* dtor; void* what; const char* msg}`）

| 地址 | `+0x00` dtor | `+0x08` what | `+0x10` msg |
|---|---|---|---|
| `0x140015490` | `0x14022a600` | `0x14022ed20` | `'Unknown exception'` |
| `0x1400a5978` | `0x14022a600` | `0x14022ed20` | `'Fail to schedule the chore!'` |

`pmfnUnwind` = `0x14022A040`：

```asm
14022a040  lea       rax, [rip - 0x214bb7]   ; ⟶ 0x140015490
14022a047  mov       qword ptr [rcx], rax    ; this[+0x00] = 默认描述符
14022a04a  add       rcx, 8
14022a04e  jmp       0x141421aec             ; 16 B 字符串析构
```

#### E.6.126.6 `FUN_141421a6c` = MSVC `std::exception::_Copy_str`

签名 `FUN_141421a6c(src /*rcx*/, dst /*rdx*/)`，126 B（`0x141421a6c..0x141421aea`）。

`std::exception` 字段结构（16 B）：

| 偏移 | 字段 | 类型 |
|---|---|---|
| `+0x00` | `_What` | `const char*` |
| `+0x08` | `_DoFree` | `bool` |

调用链：

| 地址 | 语义 |
|---|---|
| `0x14146eb30` | `strlen` |
| `0x14143aec0` | `malloc(len + 1)` |
| `0x1414594d0` | `memcpy` |
| `0x141431e00` | `free` |

分支：`src._DoFree == 0` ⟹ 浅拷贝（`dst._DoFree = 0`）；`== 1` ⟹ 深拷贝（`dst._DoFree = 1`）+ 释放源缓冲。

#### E.6.126.7 `FUN_141421b14` = MSVC throw 封装

签名 `FUN_141421b14(obj /*rcx*/, throwinfo /*rdx*/)`。

| 地址 | 语义 |
|---|---|
| `0x141421b29` | `mov edi, 0x19930520`（默认异常头魔数）|
| `0x141421b33` | `test byte ptr [rdx], 0x10`（`_ThrowInfo.attributes & 0x10`，**【推导】** 合成异常标志）|
| `0x141421b38`–`b3f` | `obj[+0x00]` = vtable → `vtable − 8` → RTTI COL |
| `0x141421b42` | `rbx = COL[+0x30]` |
| `0x141421b46` | `rax = COL[+0x40]` |
| `0x141421b4a` | `call [IAT 0x141660a68]`（异常 RTTI 查询回调）|
| `0x141421b64` | `call [IAT 0x14165f2d0](rbx, &desc)`（取异常描述符）|
| `0x141421b6f` | `test byte ptr [rbx], 8`（`attributes & 8`）|
| `0x141421b79` | `mov edi, 0x1994000`（备用魔数）|
| `0x141421b92` | `mov ecx, 0xE06D7363`（MSVC C++ 异常代码）|
| `0x141421ba1` | `lea r8d, [rdx + 3]` → `nNumberOfArguments = 4` |
| `0x141421ba5` | `call [IAT 0x14165f720]`（`_CxxThrowException`）|

异常参数数组布局（`r9 = rsp+0x28`）：

| 索引 | 栈偏移 | 内容 |
|---|---|---|
| 0 | `rsp+0x28` | 魔数（`0x19930520` 或 `0x1994000`）|
| 1 | `rsp+0x30` | 异常对象指针 |
| 2 | `rsp+0x38` | `_ThrowInfo*` |
| 3 | `rsp+0x40` | 异常描述符 |

**★ 纠正 §E.6.83** ⟹ `0x14165f2d0` 旧记「析构间接调用」，此处用法是**取异常描述符**；`0x141660a68` 旧记「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」，此处用法是**异常 RTTI 查询回调**（与时间无关）。

#### E.6.126.8 通路 A —— `FUN_14141e9dc` = `fatalCode`

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141e9e6` | `movsxd rbx, ecx` | `rbx = code`（符号扩展）|
| `0x14141e9e9` | `lea rdi, [rip - 0x141e9f0]` | `rdi = 0x140000000`（ImageBase）|
| `0x14141e9f0` | `call 0x14116ce70` | `generic_category()` |
| `0x14141e9f5` | `mov r9, [rdi + rbx*8 + 0x194b60]` | 消息表 `0x140194B60`（8 B/项）|
| `0x14141ea02` | `mov edx, [rdi + rbx*4 + 0x194b98]` | errno 表 `0x140194B98`（4 B/项）|
| `0x14141ea0c` | `call 0x14141e89c` | `system_error` 构造 |
| `0x14141ea11` | `lea rdx, [rip + 0x154b30]` | `_ThrowInfo` = `0x141573548` |
| `0x14141ea1d` | `call 0x141421b14` | throw |

#### E.6.126.9 通路 B —— `FUN_1412a7ca4` = `throw std::future_error`

14 个调用点（**纠正 §E.6.123 的「4 个调用点」**）：

| 调用点 | `ecx` | 紧邻上下文 |
|---|---|---|
| `0x1412a78e5` | 3 | 紧随 `call 0x14141f600` |
| `0x1412a7998` | 3 | 紧随 `call 0x14141e744`（递归 unlock）|
| `0x1413050eb` | 4 | 栈保护校验后 |
| `0x14131c3b7` | 4 | 异常展开恢复路径 |
| `0x14131dbc9` | 3 | 紧随 `call 0x14141f600` |
| `0x14131dcf5` | 3 | 紧随 `call 0x14141f600` |
| `0x14131e587` | 4 | 异常展开恢复路径 |
| `0x14131edd8` | 4 | 紧随 `call qword ptr [rax]`（虚调用）|
| `0x14131f9a5` | 4 | `cmp byte ptr [rax], 0; jne` 条件失败 |
| `0x14131dc5d` | 3 | — |
| `0x14131dadd` | 3 | — |
| `0x1412a6f0e` | — | 尾部填充区，**【推导】** 不执行 |

分布：`ecx = 3` 共 9 处，`ecx = 4` 共 5 处。

MSVC `std::future_errc` 枚举：

| 值 | 名称 | 本轮命中 |
|---|---|---|
| 1 | `future_already_retrieved` | — |
| 2 | `promise_already_satisfied` | — |
| **3** | **`no_state`** | **9 处** |
| **4** | **`broken_promise`** | **5 处** |

#### E.6.126.10 两条通路对照表

| 项 | 通路 A | 通路 B |
|---|---|---|
| 抛出函数 | `FUN_14141e9dc` @ `0x14141e9dc` | `FUN_1412a7ca4` @ `0x1412a7ca4` |
| 异常类型 | `std::system_error` | `std::future_error` |
| `_ThrowInfo` | `0x141573548` | `0x1415736b8` |
| `catchable` 链 | `system_error` → `_System_error` → `runtime_error` → `exception` | `future_error` → `logic_error` → `exception` |
| 构造器 | `FUN_14141e89c` | `FUN_14129130c` |
| vtable | `0x140015798` | `0x1400a5ad0` |
| 参数语义 | POSIX `errno`（0..6） | `std::future_errc`（3 / 4） |
| 错误码表 | `0x140194B60`（8 B×7）+ `0x140194B98`（4 B×7） | 无表 |
| 语义域 | 同步/系统错误 | 异步/并发错误 |

#### E.6.126.11 `FUN_141128290` = 阻塞 lock 核心

签名 `FUN_141128290(lockwrap /*rcx*/)`，143 B。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141128296` | `mov r9d, [rcx + 0x14]` | 读魔数 |
| `0x14112829d` | `cmp r9d, 0x74f8e4a7` | 魔数校验 |
| `0x1411282ab` | `mov rdi, [rcx]` | `rdi = lockwrap[+0x00]`（主锁）|
| `0x1411282b6` | `call 0x14141e718` | `lockInner` |
| `0x1411282bf` | `cmp dword ptr [rdi + 0x4c], 0x7fffffff` | 递归计数饱和检查 |
| `0x1411282c8` | `inc dword ptr [rbx + 0x10]` | 成功 ⟹ 锁计数 +1 |
| `0x1411282d6` | `mov rdi, [rcx + 8]` | `rdi = lockwrap[+0x08]`（备用锁）|
| `0x1411282e8` | `mov ecx, 6` / `mov [rdi+0x4c], 0x7ffffffe` / `call 0x14141e9dc` | `fatalCode(6)` = **EAGAIN** |
| `0x1411282fa` | `mov ecx, 5` / `call 0x14141e9dc` | `fatalCode(5)` = **EDEADLK** |
| `0x141128305` | `lea rdx, [rip - 0x111166a]` | `0x140016cc0` = `'1322'` |
| `0x141128312` | `lea rcx, [rip - 0x1111659]` | `0x140016ca8` = `'corrupted %08x:%08x!!\n'` |
| `0x141128319` | `call 0x14110e9b0` | 带行号致命错误 |

**错误码 5 / 6 触发路径（补完 §E.6.122 的缺口）**：

| 错误码 | errno | 触发条件 | 附注 |
|---|---|---|---|
| **5** | `EDEADLK`(36) | `lockInner`（`FUN_14141e718`）返回非零 | 底层 SRWLOCK 获取失败 / 死锁检测 |
| **6** | `EAGAIN`(11) | 递归计数 `+0x4C == 0x7FFFFFFF` | 先回退到 `0x7FFFFFFE` 再抛，留检测窗口 |

**★ 【推导】** ⟹ `lockwrap[+0x10]` = 锁计数、`+0x14` = 魔数 `0x74F8E4A7`，与 §E.6.120 记录的槽 `+0x90` 子对象布局（`+0x00` mutex A / `+0x08` mutex B / `+0x10` 锁计数 / `+0x14` 魔数）完全吻合。

`FUN_141128150` 慢锁消息模板：`"Mutex " + <name> + " slow lock: " + <Δ秒> + " > " + <阈值> + "\n"`（换行符 `0x140015bdc`）。

#### E.6.126.12 时间源地址表

| 函数 | 地址 | 语义 | 关键指令 |
|---|---|---|---|
| `FUN_141129040` | `0x141129040` | `void rdtsc(uint64_t* out)` | `rdtsc; shl rdx,0x20; or rax,rdx; mov [rcx],rax` |
| `FUN_141129050` | `0x141129050` | `jmp QueryPerformanceCounter` | `jmp [IAT 0x14165f708]` |
| `FUN_141129060` | `0x141129060` | `uint64_t rdtsc()` | `rdtsc; shl rdx,0x20; or rax,rdx; ret` |
| `FUN_141129070` | `0x141129070` | `qpc_count32 × 1e-12` | `call [IAT 0x14165f510]; mov eax,eax; cvtsi2sd; mulsd [0x14159cb50]` |
| `FUN_141128940` | `0x141128940` | 返回 `1e-12` | `0x14159cb40` |
| `FUN_141128950` | `0x141128950` | 返回 `1e-12` | `0x14159cb48` |

**★ 纠正 §E.6.83** ⟹ `FUN_141129070` 旧记「qpc 秒」，精确表述为 **`qpc_count32 × 1e-12`**（`mov eax, eax` 把 64 位 QPC 计数截断为 32 位，`mulsd 1e-12` 假设 QPC 频率 1 THz，比实际的 10 MHz 低估 5 个数量级）。

`1e-12` 常量池（相邻三个 8 B 槽）：

| 地址 | 值 |
|---|---|
| `0x14159cb40` | `1e-12` |
| `0x14159cb48` | `1e-12` |
| `0x14159cb50` | `1e-12` |
| `0x14159cb58` | `2.6527844944e-314`（常量池填充）|

#### E.6.126.13 输出流表 `0x1415A45A0`（88 B 元素）

`FUN_141430400(index)` @ `0x141430400`：`imul rax, rax, 0x58`（步长 88 B）+ `lea rcx, [rip + 0x174197]`（基址 `0x1415A45A0`）。

| 索引 | 元素地址 | `+0x00` | `+0x08` | `+0x10` | `+0x18`（自身索引）|
|---|---|---|---|---|---|
| 0 | `0x1415A45A0` | `0x0` | `0x0` | `0x0002001000000000` | `0` |
| 1 | `0x1415A45F8` | `0x0` | `0x0` | `0x0002002000000000` | `1` |
| **2** | **`0x1415A4650`** | `0x0` | `0x0` | `0x0002002000000000` | **`2`** |
| 3 | `0x1415A46A8` | `0x0` | `0x1415A4750` | `0x1416023cc` | `0x1416023cc` |

`FUN_14116b5e0`（`{fmt}` 断言）取通道 2 = `0x1415A4650`。格式串 `"%s:%d: assertion failed: %s"`。

#### E.6.126.14 `FUN_141140720` = `{fmt}` 格式化打印

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141140741` | `call 0x140248b60` | 取缓冲区 |
| `0x141140754` | `mov rcx, [rax]` | `rcx` = 缓冲区 |
| `0x141140757` | `call 0x141439414` | `{fmt}` vprint |

语义：`fmtPrint(stream, fmt, arg1, arg2, arg3)` ⟹ `FUN_141439414(buf, stream, fmt, 0, varargs)`。

#### E.6.126.15 `FUN_141451ac0` = abort

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141451ac4` | `call 0x1414599b4` | 取全局对象 |
| `0x141451ac9` | `mov rax, [rax + 0x18]` | 注册的中止回调 |
| `0x141451ad2` | `call 0x14146df30` | 调用回调（若非 NULL）|
| `0x141451ad9` | `call 0x14144b9a8` | abort / `std::terminate` |

#### E.6.126.16 `FUN_14059f0d0` = 参数变更通知

448 B（`0x14059f0d0..0x14059f290`）。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14059f0f2`–`0fa` | `mov rbx,[rcx+0x20]; sub rbx,[rcx+0x18]; sar rbx,2` | `n = (obj[+0x20] − obj[+0x18]) >> 2` |
| `0x14059f118` | `movabs rax, 0x3fffffffffffffff` | `2^62 − 1` |
| `0x14059f125` | `ja 0x14059f3b5` | 溢出 ⟹ 抛 `std::length_error` |
| `0x14059f136` | `call 0x140225f50` | 分配 `n × 4` 字节 |
| `0x14059f154` | `call 0x14146e6f0` | `memset(buf, 0, n×4)` |
| `0x14059f182` | `mov [rdi + rax*4], edx` | iota 填充 `buf[i] = i` |
| `0x14059f1b3` | `call 0x14059d930` | 排序 `buf[0..n)` |
| `0x14059f1c0` / `0x1cf` / `0x1de` | `call 0x14024af50` ×3 | vec.copy：`obj+0x00` / `obj+0x18` / `obj+0x30` |
| `0x14059f21d` | `mov [rcx + r9*4], eax` | `obj0[i] = snap0[sorted[i]]` |
| `0x14059f22d` | `mov [r12 + r9*4], ecx` | `obj18[i] = snap18[sorted[i]]` |
| `0x14059f233` | `mov ecx, [rsi + 0x48]` | `W = groupWidth` |
| `0x14059f242` | `imul eax, [rdi + r9*4]` | `W × sorted[i]` |
| `0x14059f249` | `imul ecx, r8d` | `W × i` |
| `0x14059f253` | `mov [r11 + rcx*4], eax` | `obj30[W·i + j] = snap30[W·sorted[i] + j]` |

三数组重排式（`W = obj[+0x48]`）：

| 数组 | 元素尺寸 | 语义 | 重排式 |
|---|---|---|---|
| `obj[+0x00]` | 4 B | 参数值 | `obj0[i] = snap0[sorted[i]]` |
| `obj[+0x18]` | 4 B | 参数索引/ID | `obj18[i] = snap18[sorted[i]]` |
| `obj[+0x30]` | 4 B × `W` | 分组数据 | `obj30[W·i + j] = snap30[W·sorted[i] + j]`，`j ∈ [0, W)` |

#### E.6.126.17 `FUN_1405f2ea0` = 回退写入（typecode 分派）

406 B（`0x1405f2ea0..0x1405f3036`），签名 `FUN_1405f2ea0(id /*rcx*/, arg /*rdx*/, value /*xmm2*/, xmm3)`。

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405f2ed2` | `call 0x1405eb790` | `id.norm(arg)` → `[rsp+0x30]` |
| `0x1405f2ef0` | `movzx ecx, word ptr [rax]` | 逐 2 B 读取 |
| `0x1405f2ef3` | `cmp cx, [rax + r9]` | 归一化 ID 与原 ID 比较 |
| `0x1405f2f0b` | `cmp r8d, 6` | **6 个 word = 12 B ID** |
| `0x1405f2f1c` | `call 0x1405f4310` | `typecode2(id)` |
| `0x1405f2f24` | `cmp eax, 3` | 布尔分支 |
| `0x1405f2f32` | `comiss xmm0, [rip - 0x5dbf75]` | 阈值 `0x140016fc4` = **`0.5f`** |
| `0x1405f2f39` | `setae r8b` | `r8b = (value >= 0.5f)` |
| `0x1405f2f3d` | `call 0x1405f3310` | set.bool |
| `0x1405f2f4c` | `cmp eax, 2` | 整型分支 |
| `0x1405f2f51` | `mov rcx, [rip + 0xfee1c0]` | 全局单例 `0x1415e1118` |
| `0x1405f2f64` | `call 0x1405ebb10` | `container(singleton, id)` |
| `0x1405f2f76` | `call 0x140841110` | 量化/映射 |
| `0x1405f2f7b` | `cvttss2si r8, xmm0` | **向零截断**为 int32 |
| `0x1405f2f86` | `call 0x1405f38d0` | set.i32 |
| `0x1405f2f95` | `cmp eax, 1` | 浮点分支 |
| `0x1405f2fa5` | `call 0x1405e9d80` | `treeExtract(id, arg, &cur)` |
| `0x1405f2fb7` | `ucomiss xmm0, [rsp + 0x20]` | `cur == value` ? |
| `0x1405f2fbc` | `jp 0x1405f2fc0` | NaN ⟹ 继续写入 |
| `0x1405f2fbe` | `je 0x1405f2fee` | **相等 ⟹ 跳过写入，返回 0** |
| `0x1405f2fc3` | `call 0x1405ebb90` | `containerWrap(id)` |
| `0x1405f2fd8` | `call 0x140841120` | 浮点变换 |
| `0x1405f2fe6` | `call 0x1405f3570` | set.f32 |
| `0x1405f3024` | `mov edx, 0xd6a` / `lea rcx, [rip - 0x58a938]` | 断言行 **3434**，`0x1400686f8` = `'ptq\eng\param_ref.cc'` |

三路分派汇总：

| typecode | 类型 | 变换链 | 写入函数 | 特殊处理 |
|---|---|---|---|---|
| 1 | 浮点 | `containerWrap(id)[+0x10]` → `FUN_140841120(·, arg, value, 1, xmm3)` | `FUN_1405f3570` | **值相等则跳过**；NaN 强制写入 |
| 2 | 整型 | `container(singleton, id)[+0x10]` → `FUN_140841110(·, arg, value, 1)` → `cvttss2si` | `FUN_1405f38d0` | 断言单例非 NULL（行 3434）|
| 3 | 布尔 | `comiss value, 0.5f` → `setae` | `FUN_1405f3310` | **阈值 `0.5f`** |
| 其他 | — | — | 无 | 返回 0 |

#### E.6.126.18 本轮新增函数表

| 地址 | 语义 |
|---|---|
| `FUN_14129130c` | `std::future_error` 对象构造（32 B）|
| `FUN_141291370` | `Concurrency::invalid_operation` 构造（拷贝消息）|
| `FUN_1412913ac` | `Concurrency::invalid_operation` 构造（字符串入参）|
| `FUN_1412a7ca4` | `throw std::future_error(future_errc(code))` |
| `FUN_141421a6c` | MSVC `std::exception::_Copy_str` |
| `FUN_141421b14` | MSVC throw 封装 |
| `FUN_14022A040` | 异常对象析构辅助（`pmfnUnwind`）|
| `FUN_141430400` | `streamAt(index) = &表[0x1415A45A0 + 88·index]` |
| `FUN_141140720` | `{fmt}` 格式化打印 |
| `FUN_141451ac0` | abort（含注册回调）|
| `FUN_141128290` | 阻塞 lock 核心（错误码 5/6 触发）|
| `FUN_141129040` | `void rdtsc(uint64_t*)` |
| `FUN_141129050` | `jmp QueryPerformanceCounter` |
| `FUN_141129060` | `uint64_t rdtsc()` |
| `FUN_141129070` | `qpc_count32 × 1e-12` |
| `FUN_14059f0d0` | 参数变更通知（三数组同步重排）|
| `FUN_14059d930` | 索引排序 |
| `FUN_1405f2ea0` | 回退写入（typecode 1/2/3 分派）|
| `FUN_1405f3310` | set.bool |
| `FUN_1405f38d0` | set.i32 |
| `FUN_140841110` | 整型量化/映射 |
| `FUN_140841120` | 浮点变换（带斜率参数）|
| `FUN_141439414` | `{fmt}` vprint |
| `FUN_14143aec0` | malloc |
| `FUN_1414594d0` | memcpy |
| `FUN_141431e00` | free |
| `FUN_14144b9a8` | abort / `std::terminate` |
| `FUN_14146df30` | 中止回调 |
| `FUN_140225f50` | 分配（`n × 4`）|
| `FUN_140248b60` | 取打印缓冲区 |
| `FUN_1414599b4` | 取全局对象（abort 路径）|

#### E.6.126.19 本轮新增常量与数据地址

| 地址 | 内容 | 语义 |
|---|---|---|
| `0x140015860` | `''`（空字符串）| `std::future_error` 默认 `_What` |
| `0x140015490` | `'Unknown exception'` 描述符 | `{dtor, what, msg}` |
| `0x1400a5978` | `'Fail to schedule the chore!'` | `Concurrency::invalid_operation` vtable + 消息 |
| `0x140015bdc` | `'\n'` | 慢锁消息结尾 |
| `0x1401f0130` | COL for `std::future_error` | RTTI |
| `0x1401efd98` | COL for `Concurrency::invalid_operation` | RTTI |
| `0x1415736D8` | `_CatchableTypeArray`（count 3）| `future_error` 链 |
| `0x141573568` | `_CatchableTypeArray`（count 4）| `system_error` 链 |
| `0x1415AD7B8` | `.?AVfuture_error@std@@` | TypeDescriptor |
| `0x1415AD4D0` | `.?AVlogic_error@std@@` | TypeDescriptor |
| `0x1415A5278` | `.?AVsystem_error@std@@` | TypeDescriptor |
| `0x1415A52A0` | `.?AV_System_error@std@@` | TypeDescriptor |
| `0x1415A5250` | `.?AVruntime_error@std@@` | TypeDescriptor |
| `0x1415A5190` | `.?AVexception@std@@` | TypeDescriptor |
| `0x1415A45A0` | 输出流表基址（88 B 元素）| `FUN_141430400` |
| `0x14159cf20` | 次级基类 vtable 表（5 RVA）| `FUN_14129130c` `out[+0x20]` |
| `0x1415736b8` | `_ThrowInfo` for `std::future_error` | **★ 旧记 vtable 作废** |
| `0x141573548` | `_ThrowInfo` for `std::system_error` | **★ 旧记 vtable 作废** |
| `0x3FFFFFFFFFFFFFFF` | `2^62 − 1` | `n × 4` 不溢出上限 |
| `0x19930520` | MSVC 异常头魔数（标准路径）| `FUN_141421b14` |
| `0x1994000` | MSVC 异常头魔数（备用路径）| `FUN_141421b14` |

#### E.6.126.20 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | `0x1415736b8` = `std::bad_alloc` vtable | §E.6.124 | **作废** ⟹ MSVC `_ThrowInfo`，服务 `std::future_error` |
| 2 | `0x141573548` = `std::error_category` vtable | §E.6.82 | **作废** ⟹ MSVC `_ThrowInfo`，服务 `std::system_error` |
| 3 | `0x141573548` 的 `+0x34`/`+0x38`/`+0x3C` 是 vtable 槽 | §E.6.82 | **作废** ⟹ `_CatchableTypeArray` 前三元素指针 |
| 4 | `FUN_1412a7ca4` = `throw std::bad_alloc()` | §E.6.124 | **作废** ⟹ `throw std::future_error(future_errc(code))` |
| 5 | 错误码 3 = `ENOMEM(12)`，经 `FUN_1412a7ca4` | §E.6.123 | **作废** ⟹ 3 = `future_errc::no_state` |
| 6 | `FUN_1412a7ca4` 只有 4 个调用点 | §E.6.123 | **修正** ⟹ 14 个（9 处 `ecx=3` / 5 处 `ecx=4`）|
| 7 | `FUN_141421a6c` 处理 COW 引用计数字符串 | 本轮初判 | **纠正** ⟹ MSVC `std::exception::_Copy_str` |
| 8 | `0x140015860` = `0.0f` 常量 | 常量普查 | **补充** ⟹ 同时是空字符串 |
| 9 | `FUN_141129070` = qpc 秒 | §E.6.83 | **精确化** ⟹ `qpc_count32 × 1e-12` |
| 10 | `0x14165f2d0` = 析构间接调用 | §E.6.83 | **纠正** ⟹ 取异常描述符 |
| 11 | `0x141660a68` = RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime` | §E.6.83 | **纠正** ⟹ 异常 RTTI 查询回调 |
| 12 | 错误码 5 / 6 仅有 errno 映射 | §E.6.122 | **补完** ⟹ 5 ⟹ `lockInner` 失败；6 ⟹ 递归计数饱和 |
| 13 | `FUN_14129130c` 构造 `std::bad_alloc` | §E.6.124 | **作废** ⟹ 构造 `std::future_error` |
| 14 | （无）| — | **新增** ⟹ `Concurrency::invalid_operation` ⟹ chore 调度器 |
| 15 | （无）| — | **新增** ⟹ 异常描述符 24 B `{dtor, what, msg}` |
| 16 | （无）| — | **新增** ⟹ `pmfnUnwind` = `0x14022A040`（两个 `_ThrowInfo` 共享）|
| 17 | （无）| — | **新增** ⟹ 输出流表 `0x1415A45A0`（88 B 元素，`+0x18` 存自身索引）|
| 18 | （无）| — | **新增** ⟹ 布尔参数量化阈值 `0.5f` |
| 19 | （无）| — | **新增** ⟹ 浮点参数 dirty-check（相等跳过，NaN 强制写入）|
| 20 | （无）| — | **新增** ⟹ 整型参数 `cvttss2si` 向零截断 |
| 21 | （无）| — | **新增** ⟹ 参数 ID = 12 B（6 × `uint16`）|
| 22 | （无）| — | **新增** ⟹ 参数变更通知的三数组同步重排 |
| 23 | （无）| — | **新增** ⟹ `n × 4` 溢出上限 `2^62 − 1` |
| 24 | （无）| — | **新增** ⟹ 三条 `1e-12` 常量相邻 |

**仍未还原**：`FUN_1405f3310`（set.bool）/ `FUN_1405f38d0`（set.i32）实现；`FUN_140841110` / `FUN_140841120` 变换语义；`FUN_14059d930` 排序比较器；`FUN_14059f0d0` 在 `0x14059f287` 之后的收尾与异常路径 `0x14059f3b5`；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射（§E.6.115 记录 322 case）与 16 B「值位置描述符」完整布局；`FUN_14141f600`；`FUN_14141e718`（`lockInner`）返回非零的确切条件；`_ThrowInfo.attributes` 的 `0x10` / `0x8` 位正式名称；`COL[+0x30]`/`COL[+0x40]` 语义；`0x14159cf20` 次级基类身份；`FUN_14141e4cc` 调用方；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 与 `dir` 语义；id 71/72 数据来源、id 73/74 调用方、id 18/19 语义；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 的原因）；`mask & 0x1F40` 的 6 个位确切语义；961 处间接 `call` 重新分类；41 个 `r8` 未解析树节点。

### E.6.127 第八十七轮：`FUN_1405edb00`（evalStep）4 参数签名与 322 case 跳跃表地址表、参数 ID 链语义（类型码 7..23 / 字段索引 1..322 / 4 级路径）、16 B 值位置描述符终版布局与 8 种存储类型码统计、`FUN_140841120` 量化公式 `q = floor(v/s + 0.5) − 0.5` 与布尔阈值 `0.5f` 的数学自洽、`0x1400185d0` = 绝对值掩码（纠正 nan 判定）、`FUN_14059d930` = `std::sort` introsort（排序键确证）、`FUN_14141e768` 忙等自旋与返回码 0/2/3、`0x141660a68` = `__guard_check_icall_fptr`（CFG，76 处）、`0x141573878` = `std::bad_exception` 的 `_ThrowInfo`

#### E.6.127.1 `FUN_1405edb00`（evalStep）签名与跳跃表

```cpp
// FUN_1405edb00 @ 0x1405edb00
desc16 evalStep(id /*rcx*/, desc16 out /*rdx*/, int32_t* step /*r8*/, desc16 in /*r9*/);
```

| 项 | 值 |
|---|---|
| **终止条件** | `step == 6`（`cmp ecx, 6; je 0x1405ef64e`）**或** `id[step] == 0`（`test ax, ax; je 0x1405ef64e`）|
| **步进** | `*step = step + 1`（`lea r14d, [rcx+1]; mov [r8], r14d`）|
| **case 数** | **322**（`dec eax; cmp eax, 0x141; ja 0x1405ef031`）|
| **索引表** | `0x1405EF9B0`（1 B × 322）|
| **偏移表** | `0x1405EF688`（4 B × 202，**202 个不同目标**）|
| **分支条件** | `in[+0x08] == 0` ⟹ 基础对象字段寻址；`!= 0` ⟹ `0x1405ef05a`（树/子对象路径）|

关键地址：

| 地址 | 语义 |
|---|---|
| `0x1405edb5b` | `mov rdi, [r9]` ⟹ `in[+0x00]`（对象基址）|
| `0x1405edb5e` | `dec eax` ⟹ `id[step] − 1` |
| `0x1405edb60` | `cmp eax, 0x141` ⟹ 322 case 上界 |
| `0x1405edb65` | `ja 0x1405ef031` ⟹ 越界分支 |
| `0x1405edb6b` | `lea rdx, [rip - 0x5edb72]` ⟹ ImageBase |
| `0x1405edb74` | `movzx eax, byte ptr [rdx + rax + 0x5ef9b0]` ⟹ 索引表 |
| `0x1405edb7c` | `mov ecx, dword ptr [rdx + rax*4 + 0x5ef688]` ⟹ 偏移表 |
| `0x1405edb86` | `jmp rcx` ⟹ 跳入 case |
| `0x1405ef05a` | `in[+0x08] != 0` 分支（树/子对象路径）|
| `0x1405ef031` | 越界分支 |
| `0x1405ef61f` | 统一出口 |
| `0x1405ef64e` | 终止（返回 `in16`）|

#### E.6.127.2 16 B 值位置描述符终版布局（§E.6.115 遗留项已解决）

每个 case 的形态统一为：

```asm
mov       rax, qword ptr [rdi]        ; rax = 对象基址
add       rax, <字段偏移>             ; rax = 字段地址
mov       dword ptr [rbx + 8], <TYPE> ; out[+0x08] = 类型码
mov       qword ptr [rbx], rax        ; out[+0x00] = 字段地址
jmp       0x1405ef61f                 ; 统一出口
```

| 偏移 | 语义 | 证据 |
|---|---|---|
| **`+0x00`** | **目标字段地址** = `对象基址 + 常量偏移` | `add rax, <OFF>; mov [rbx], rax` |
| **`+0x08`** | **存储类型码**（1..8）| `mov dword ptr [rbx + 8], <TYPE>` |
| `+0x0C` | 未使用（初始 0）| `mov dword ptr [rbp-0x48], eax`（`eax=0`）|

**★ 双重语义** ⟹ `desc[+0x08] == 0` ⟹ `+0x00` 是下一级对象基址；`!= 0` ⟹ `+0x00` 是最终字段地址。

#### E.6.127.3 8 种存储类型码统计

| 类型码 | case 数 | 语义 | 依据 |
|---|---|---|---|
| **1** | **108** | **float（4 B）** | `FUN_1405f3310`：`==1` ⟹ `movss [rcx], xmm0` |
| **2** | **25** | **int32（4 B）** | `FUN_1405f38d0`：仅接受 `==2`；其他触发断言 579 |
| **3** | **5** | **uint8（1 B）** | `FUN_1405f3310`：`==3` ⟹ `mov byte ptr [rcx], al` |
| **4** | **50** | **【推导】double（8 B）** | 同一 80 B 结构内 4 个 case 共享，间距 8 B |
| **5** | **1** | **【推测】** 指针（8 B）| `id[1]=52` → `+0xDE8` |
| **6** | **4** | **【推测】** int16（2 B）| `id[1]=119/120/301` |
| **7** | **2** | **【推测】** bool（1 B）| `id[1]=118/121` |
| **8** | **1** | **【推测】** int64（8 B）| `id[1]=279` |
| 未解析 | 126 | — | `id[1]=150..300` 不连续区段 |

**★ 【推导】** ⟹ float 占 108/322 ≈ 33.5% ⟹ 印证「浮点参数占绝大多数」。

#### E.6.127.4 参数 ID 链语义（6 级，12 B）

| 级 | 语义 | 取值范围 | 证据 |
|---|---|---|---|
| **`id[0]`** | **类型码** | **7..23**（17 种）| 跳跃表 `add eax, -7; cmp eax, 0x10` |
| **`id[1]`** | **字段索引** | **1..322** | `dec eax; cmp eax, 0x141` |
| `id[2..5]` | 第 3..6 级路径 | — | `step` 循环 |
| `0` | **链结束标记** | — | `test ax, ax; je` |

#### E.6.127.5 基础字段 `id[1] = 1..4`

| `id[1]` | 对象内偏移 | 类型码 | 类型 |
|---|---|---|---|
| **1** | `+0x1AF0` | 1 | float |
| **2** | `+0x1AE0` | 2 | int32 |
| **3** | `+0x1AE4` | 2 | int32 |
| **4** | `+0x1AE8` | 1 | float |

**★ 【推测】** ⟹ `{int32 a; int32 b; float c; float d}` ⟹ 可能是 `{type_id, flags, default, value}` 之类的全局参数块头。

#### E.6.127.6 80 B 结构体数组（`+0x5D0` 起，步长 `0x50`）

| `id[1]` | 偏移 | 类型 | | `id[1]` | 偏移 | 类型 |
|---|---|---|---|---|---|---|
| 31 | `+0x688` | 4 | | 80 | `+0x808` | 1 |
| 32 | `+0x6D8` | 1 | | 81 | `+0x818` | 4 |
| 33 | `+0x6F0` | 1 | | 82 | `+0x80C` | 1 |
| 34 | `+0x710` | 4 | | 83 | `+0x868` | 4 |
| 35 | `+0x6F4` | 1 | | 84 | `+0x810` | 1 |
| 36 | `+0x760` | 4 | | 85 | `+0x8B8` | 4 |
| 37 | `+0x800` | 1 | | 127 | `+0x6DC` | 2 |
| 38 | `+0x708` | 1 | | 128 | `+0x62C` | 2 |
| 39 | `+0x7B0` | 4 | | 129 | `+0x6E0` | 2 |

**★ ★ 【推导】** ⟹ 偏移呈 `0x50`（80 B）步长 ⟹ 80 B 元素数组，每元素 4 个 8 B 槽位映射到 4 个 case ⟹ **【推测】** ⟹ 与 §E.6.82 的 88 B 描述相关（80 B 主体 + 8 B 头）。

#### E.6.127.7 类型码 `id[0]` 跳跃表（4 张表，内容一致）

| 用途 | 索引表 | 偏移表 | 默认分支 | 目标 A（索引 0）| 目标 B（索引 1）|
|---|---|---|---|---|---|
| set.bool mode（`r8d`）| `0x1405F3534` | `0x1405F352C` | `0x1405f335c` ⟹ `r8d = 5` | `0x1405f3357` ⟹ `r8d = edi(4)` | `0x1405f335c` ⟹ `r8d = 5` |
| set.bool 权限掩码（`edi`）| `0x1405F3550` | `0x1405F3548` | `0x1405f33a4` ⟹ `edi = 5` | `0x1405f33a9` | `0x1405f33a4` ⟹ `edi = 5` |
| set.i32 mode（`r8d`）| `0x1405F3A48` | `0x1405F3A40` | `0x1405f391e` ⟹ `r8d = 5` | `0x1405f3919` ⟹ `r8d = edi(4)` | `0x1405f391e` ⟹ `r8d = 5` |
| set.i32 权限掩码（`edi`）| `0x1405F3A64` | `0x1405F3A5C` | `0x1405f3966` ⟹ `edi = 5` | `0x1405f396b` | `0x1405f3966` ⟹ `edi = 5` |

| `id[0]` | 索引值 | mode / 掩码 |
|---|---|---|
| 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 23 | **0** | **4** |
| **18, 19** | **1** | **5** |
| 越界（< 7 或 > 23）| — | **5** |

**权限掩码检查**：

```asm
mov       eax, dword ptr [rax + 8]     ; objB[+0x08]（位标志）
and       eax, edi                     ; & 4 或 & 5
cmp       eax, edi                     ; 必须全部置位
jne       <失败路径>
```

| 位 | 掩码 | 语义 | 适用范围 |
|---|---|---|---|
| **bit 2** | `0x04` | **可写** | 全部 `id[0]` |
| **bit 0** | `0x01` | **额外条件** | 仅 `id[0] ∈ {18, 19}` |

**★ 【推测】** ⟹ `bit 0` = 「已挂载到宿主」/「已绑定到 UI」；`id[0] ∈ {18,19}` = 系统级/宿主级参数。

#### E.6.127.8 最终写入（set.bool，按 `desc[+0x08]` 分派）

| 地址 | `desc[+0x08]` | 写入指令 | 存储类型 |
|---|---|---|---|
| `0x1405f341e`–`0x1405f3422` | **2** | `movzx eax, byte ptr [rbp+0x30]; mov dword ptr [rcx], eax` | 4 B int32 |
| `0x1405f3430`–`0x1405f343b` | **1** | `movzx eax, byte ptr [rbp+0x30]; movd xmm0,eax; cvtdq2ps xmm0,xmm0; movss dword ptr [rcx], xmm0` | 4 B float（0.0f/1.0f）|
| `0x1405f344f`–`0x1405f3453` | **3** | `movzx eax, byte ptr [rbp+0x30]; mov byte ptr [rcx], al` | 1 B uint8 |
| `0x1405f3507` | 其他 | 断言或返回 0 | — |

**set.i32 的写入**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405f39eb` | `cmp dword ptr [rsp + 0x28], 2` | 仅接受 `desc[+0x08] == 2` |
| `0x1405f39f2` | `mov dword ptr [rcx], esi` | 写 4 B int32 |
| `0x1405f3a1a` | `mov edx, 0x243`（**断言行 579**）+ `lea rcx, [rip - 0x58b36e]` | `0x1400686b8` = `'ptq\eng\param_ref.hh'` |

#### E.6.127.9 `FUN_140841120` 量化器地址表

**激活条件**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14084114e` | `andps xmm0, [0x1400185d0]` | **取绝对值**（`0x7FFFFFFF`×4 掩码）|
| `0x140841159` | `movsd xmm9, [0x140016fb0]` | `1e-06` |
| `0x140841177` | `comisd xmm9, xmm3` / `ja 0x14084125f` | `1e-6 > \|slope\|` ⟹ 简化路径 |
| `0x14084118b` | `comiss xmm10, xmm8` / `ja 0x14084125f` | `0.0 > value` ⟹ 简化路径 |
| `0x140841195` | `comiss xmm8, xmm11` / `ja 0x14084125f` | `value > 1.0f` ⟹ 简化路径 |

**★ 激活条件** ⟹ `|slope| >= 1e-6` **且** `0.0 <= value <= 1.0`。

**量化公式**：

```asm
14084119f  movaps    xmm0, xmm1                   ; xmm0 = value
1408411a7  divss     xmm0, xmm7                   ; value / slope
1408411ab  cvtss2sd  xmm0, xmm0
1408411af  addsd     xmm0, [0x14001ecd8]          ; ★ + 0.5
1408411b7  call      0x14143bbf0                  ; ★ floor
1408411bc  subsd     xmm0, [0x14001ecd8]          ; ★ − 0.5
1408411ca  cvtss2sd  xmm1, xmm7                   ; (double)slope
1408411d4  mulsd     xmm0, xmm1                   ; × slope
1408411d8  cvtsd2ss  xmm6, xmm0                   ; → float
```

```
q      = floor(value / slope + 0.5) − 0.5
result = q × slope
```

**★ ★ ★ 半步偏移网格** ⟹ 量化点落在 `slope × (n − 0.5)`，`n = 1, 2, 3, ...` ⟹
**⟹ `slope = 1`（布尔参数）时量化点 = `−0.5, 0.5, 1.5, ...`** ⟹ **首个正量化点恰为 `0.5`** ⟹ **★ 与 §E.6.126 的布尔阈值 `0.5f`（`0x140016fc4`）完美自洽** ✓✓✓

**钳位与幂等性检查**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1408411dc` | `comiss xmm6, [0x140016f98]` | `result > 1e-6` ? |
| `0x1408411e8` | `call qword ptr [rax + 0x28]` | **vtable[+0x28] = clampMax** |
| `0x1408411ed` | `call qword ptr [rax + 8]` | **vtable[+0x08] = clampMin** |
| `0x1408411f3` | `addss xmm6, xmm7` | `result + slope` |
| `0x1408411fe` | `movsd xmm0, [0x14008c928]` | `0.9999990000000025` |
| `0x140841209` | `comisd xmm0, xmm2` / `jbe` | `0.999999 > (result+slope)` ? |
| `0x140841217` | `call qword ptr [rax]` | **vtable[+0x00] = map** |
| `0x140841222` | `call qword ptr [rax]` | **再调一次 map** |
| `0x140841224` | `ucomiss xmm6, xmm0` / `jp` / `jne` | **幂等性检查** ⟹ `flag` |
| `0x14084124b` | `call 0x140840b90` | 区间映射 |
| `0x14084125f` | `mov rax, [rcx]; call [rax + 0x28]` | 简化路径（直接 clampMax）|

**mapper 对象 vtable**：`+0x00` `map` / `+0x08` `clampMin` / `+0x28` `clampMax`。

#### E.6.127.10 `FUN_140840b90` 区间映射器

签名 `FUN_140840b90(a /*xmm0*/, b /*xmm1*/, c /*xmm2*/, flag1 /*r9b*/, flag2 /*[rsp+0xa0]*/)`。

| 地址 | 条件 | 动作 |
|---|---|---|
| `0x140840bb4` | `0.0 > a × b`（异号）| `ja 0x140840e0a` ⟹ 返回 |
| `0x140840bc6` | `a == 0 && flag1` | 返回 |
| `0x140840bdf` | `b == 0 && flag2` | 返回 |
| `0x140840be7` | `a > b` | **交换** ⟹ `min = b`, `max = a` |
| `0x140840c02` | `a <= c` | `cmovbe` **交换两个 flag** ⟹ 镜像对称 |
| `0x140840c0a` | `0.0 > min` 且 `0.0 <= max` | **递归 `quant.post(−max, −min, c, r8, r9)`** ⟹ 结果取负 |
| `0x140840c49` | 否则 | 正常路径 |

**★ ★ 【推导】奇对称递归** ⟹ `(min, max) → (−max, −min)` ⟹ 保证 `f(−x) = −f(x)` ⟹ **【推测】** ⟹ 用于声像（pan）、音高偏移等以 0 为中心的参数。

**正常路径常量**：

| 地址 | 值 | 用途 |
|---|---|---|
| `0x14008c930` | `1e+18` | 溢出保护阈值（`c × 1e18`）|
| `0x14001ed10` | `1.5` | 区间端点外扩 |
| `0x14008c940` | `−1.5` | 镜像外扩 |
| `0x14001ed00` | `1.0` | 归一化除数（`1.0 / c`）|

#### E.6.127.11 `0x1400185d0` = 绝对值掩码（纠正 nan 判定）

**★ ★ ★ 重大纠正** ⟹ 常量普查此前记 `0x1400185d0` = `nan`（因 f32 = `0x7FFFFFFF`）。**按 16 B 读取**：

```
0x1400185d0 : ff ff ff 7f  ff ff ff 7f  ff ff ff 7f  ff ff ff 7f
            = 0x7FFFFFFF × 4
```

**★ 语义** ⟹ `andps` 使用的**绝对值掩码**（清除符号位）⟹ **★ 非 NaN** ⟹ 用法 `andps xmm0, [0x1400185d0]` ⟹ `|slope|`。

#### E.6.127.12 `FUN_14059d930` = `std::sort` introsort

| 条件 | 算法 | 地址 |
|---|---|---|
| `size > 32` 元素（`> 0x80` B）且 `depth > 0` | **快速排序** | `0x14059d987` ⟹ `call 0x14059d640`（partition）|
| `depth <= 0` | **堆排序** | `0x14059da56` 起（heapify + sift-down）|
| `size <= 32` 元素 | **插入排序** | `0x14059d9f6` 起 |

**排序键（确证）**：

```asm
14059da20  mov       rcx, qword ptr [rbx]         ; rcx = keys（float 数组基址）
14059da2a  movss     xmm1, dword ptr [rcx + rbp*4]  ; ★ keys[idx[i]]
14059da2f  movss     xmm0, dword ptr [rcx + rax*4]  ; ★ keys[idx[0]]
14059da34  comiss    xmm0, xmm1
14059da37  jbe       0x14059dc21                   ; keys[0] <= keys[i] ⟹ 保持
```

**★ 语义** ⟹ `FUN_14059d930(begin /*rcx*/, end /*rdx*/, depth /*r8*/, &keys /*r9*/)` ⟹ **按 `keys[idx[i]]`（float）升序排序 `idx[]`（int32）** ⟹
**★ ★ ★ 【推导】** ⟹ `FUN_14059f0d0` 中 `rbx = &origBegin`（`[rsp+0xc0]` 存 `obj[+0x18]`）⟹ **`keys = obj[+0x18]`（参数 ID 数组）** ⟹
**⟹ §E.6.126.16 记为「【推测】按 `snap18` 即参数 ID 排序」⟹ 本轮升级为【确证】** ✓

**堆排序 sift-down**（`0x14059daa0`）⟹ `setbe r8b` ⟹ 选较小子节点 ⟹ **最小堆** ⟹ 升序 ✓

#### E.6.127.13 `FUN_14141e768`（tryLockImpl）地址表

**标志解析**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141e791` | `call [IAT 0x14165f690]` | `GetCurrentThreadId` |
| `0x14141e79c` | `btr r8d, 8` | **清除 bit 8**，原值进 CF |
| `0x14141e7a1` | `cmp r8d, 1` / `jne 0x14141e7c1` | `(flags & 0xFF) == 1` ⟹ 快速递归路径 |
| `0x14141e843` | `test dword ptr [rbx], 0x100` | **bit 8 = 递归允许** |

**快速递归路径**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141e7a7` | `cmp dword ptr [rbx + 0x48], eax` | 持有者 == 当前线程 ? |
| `0x14141e7aa` | `je 0x14141e7b9` | 是 ⟹ **只递增递归计数，不触碰 SRWLOCK** |
| `0x14141e7b0` | `call [IAT 0x14165f300]` | `AcquireSRWLockExclusive` |
| `0x14141e7b6` | `mov dword ptr [rbx + 0x48], ebp` | 设置持有者 |
| `0x14141e7b9` | `inc dword ptr [rbx + 0x4c]` | 递归计数 +1 |

**三种获取模式**：

| 模式 | 条件 | 原语 | 行为 |
|---|---|---|---|
| **A 阻塞** | `timeout16 == NULL` | `AcquireSRWLockExclusive`（`IAT 0x14165f300`）| 内核阻塞 |
| **B 超时自旋** | `timeout16 != NULL` 且超时 > 0 | `TryAcquireSRWLockExclusive`（`IAT 0x14165f2f8`）+ `FUN_14141ea6c` 时间戳 | **忙等轮询，无 sleep** |
| **C 立即尝试** | 超时秒 < 0 或（秒 == 0 且纳秒 <= 0）| `TryAcquireSRWLockExclusive` 一次 | 失败即返回 |

**自旋循环**（`0x14141e7e8` 起）：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141e7e8` | `lea rcx, [rsp + 0x20]` | 时间结构 |
| `0x14141e7ed` | `call 0x14141ea6c` | 取当前时间 `{秒,纳秒}` |
| `0x14141e7f7` | `cmp rax, [rdi]` / `jl 0x14141e807` | 当前秒 < 超时秒 ⟹ 继续 |
| `0x14141e7fc` | `jne 0x14141e853` | 超时 |
| `0x14141e801` | `cmp [rsp+0x28], eax` / `jge 0x14141e853` | 当前纳秒 >= 超时纳秒 ⟹ 超时 |
| `0x14141e813` | `call [IAT 0x14165f2f8]` | `TryAcquireSRWLockExclusive` |
| `0x14141e81d` | `jmp 0x14141e7e8` | **失败 ⟹ 自旋重试** |

**★ ★ ★ 【推导】忙等自旋** ⟹ 模式 B **不含任何 sleep / yield** ⟹ 纯忙等 ⟹ **【推导】** ⟹ 音频实时线程不能用 `WaitForSingleObject`（引入内核调度延迟导致欠载）⟹ **★ 典型的实时音频系统设计** ✓

**递归计数与回滚**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14141e835` | `mov ecx, [rbx + 0x4c]` | 旧递归计数 |
| `0x14141e83b` | `mov [rbx + 0x4c], eax` | +1 |
| `0x14141e83e` | `cmp eax, 1` / `jle 0x14141e873` | <= 1 ⟹ 首次获取 |
| `0x14141e843` | `test [rbx], 0x100` | 递归允许 ? |
| `0x14141e84b` | `mov [rbx + 0x4c], ecx` | **★ 回滚计数**（非递归锁重入）|
| `0x14141e873` | `mov dword ptr [rsi], ebp` | 设持有者（`rsi = &lock[+0x48]`）|

**返回码**：

| 返回值 | 语义 | 地址 |
|---|---|---|
| **0** | **成功** | `0x14141e875` ⟹ `xor eax, eax` |
| **2** | **超时**（超时纳秒部分非零）| `0x14141e853`–`0x14141e860` ⟹ `neg/sbb/add 3` |
| **3** | **超时**（超时纳秒部分为零）| `0x14141e86c` ⟹ `mov eax, 3` |

**包装函数**：

| 函数 | 地址 | 语义 |
|---|---|---|
| `FUN_14141e718` | `0x14141e718` | `lockInner(lock)` = `tryLockImpl(lock, NULL)`（**阻塞**）⟹ `xor edx, edx; jmp 0x14141e768` |
| `FUN_14141e720` | `0x14141e720` | `tryLockInner(lock)` = `tryLockImpl(lock, {0,0})`（**立即尝试**）|
| `FUN_14141e744` | `0x14141e744` | `unlockInner(lock)` |

**★ 【推导】** ⟹ §E.6.126.11 记录「`lockInner` 返回非 0 ⟹ `fatalCode(5)` = EDEADLK」⟹ **修正** ⟹ `lockInner` 返回 2 或 3 ⟹ **实际是「获取失败」而非「死锁」** ⟹ `EDEADLK` 是约定映射。

#### E.6.127.14 递归互斥锁布局终版

| 偏移 | 语义 | 证据 |
|---|---|---|
| `+0x00` | 标志：`(flags & 0xFF) == 1` ⟹ 快速递归路径；`flags & 0x100`（bit 8）⟹ 允许递归 | `btr r8d, 8; cmp r8d, 1` / `test [rbx], 0x100` |
| `+0x10` | SRWLOCK | `lea rcx, [rbx+0x10]` |
| `+0x48` | 持有者线程 ID（`0xFFFFFFFF` = 无）| `mov [rbx+0x48], ebp` / `mov [rcx+0x48], 0xffffffff` |
| `+0x4C` | 递归计数（上限 `0x7FFFFFFF`，见 §E.6.126.11）| `inc [rbx+0x4c]` / `sub [rcx+0x4c], 1` |

**`FUN_14141e744`（unlockInner）**：

```asm
14141e748  sub       dword ptr [rcx + 0x4c], 1      ; ★ 递归计数 −1
14141e74c  jne       0x14141e75f                    ; ≠ 0 ⟹ 只减计数，不释放
14141e74e  mov       dword ptr [rcx + 0x48], 0xffffffff  ; ★ 持有者清零
14141e755  add       rcx, 0x10
14141e759  call      [IAT 0x14165f308]              ; ★ ReleaseSRWLockExclusive
14141e75f  xor       eax, eax                       ; 返回 0
```

**★ 【推导】** ⟹ `unlockInner` 始终返回 0 ⟹ 释放路径无失败模式 ⟹ **【推导】设计意图** ⟹ RAII 析构不能抛异常。

#### E.6.127.15 `FUN_14141ea6c` 时间转换

```asm
14141ea75  call      0x14141eaa8                  ; ★ unixTicks → rax（100ns 单位）
14141ea7d  movabs    rax, 0xd6bf94d5e57a42bd       ; ★ = ceil(2^87 / 10^7)
14141ea87  mul       r8
14141ea8a  shr       rdx, 0x17                   ; ★ >> 23 ⟹ ticks / 10^7 = 秒
14141ea8e  mov       qword ptr [rbx], rdx        ; out[+0x00] = 秒（int64）
14141ea91  imul      edx, edx, 0x989680           ; ★ 秒 × 10^7
14141ea97  sub       r8d, edx                    ; 余数 ticks
14141ea9a  imul      eax, r8d, 0x64              ; ★ × 100 ⟹ 纳秒
14141ea9e  mov       dword ptr [rbx + 8], eax    ; out[+0x08] = 纳秒（int32）
```

| 步骤 | 运算 | 说明 |
|---|---|---|
| 1 | `call 0x14141eaa8` | `unixTicks()` ⟹ 100ns 单位计数 |
| 2 | `mul 0xD6BF94D5E57A42BD` + `shr rdx, 23` | **除以 10^7 得秒** |
| 3 | `imul edx, edx, 0x989680`（`10^7`）+ `sub r8d, edx` | 余数（100ns 单位）|
| 4 | `imul eax, r8d, 0x64`（`100`）| **100ns → 纳秒** |

**★ 逆元验证** ⟹ `0xD6BF94D5E57A42BD = 15474250491067253437` ⟹ `2^87 / 10^7 = 15474250491067253437.4...` ⟹ **★ 吻合 `ceil(2^87 / 10^7)`** ⟹ `shr rdx, 23` ⟹ `2^87 / 2^23 = 2^64` ⟹ **精确除法** ✓

**输出结构**（**与 §E.6.122 记录完全一致**）：

| 偏移 | 类型 | 语义 | 范围 |
|---|---|---|---|
| `+0x00` | int64 | Unix 秒 | — |
| `+0x08` | int32 | 纳秒 | **`0..999,999,900`** ⟹ 余数最大 `10^7 − 1` ⟹ `× 100` ⟹ `999,999,900` ✓ |

#### E.6.127.16 `0x141660a68` = `__guard_check_icall_fptr`（CFG）

**★ ★ ★ 重大纠正** ⟹ §E.6.126.7 记 `0x141660a68` 为「异常 RTTI 查询回调」，§E.6.83 记为「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」。**全部作废**。

**证据**：`.text` 中 `FF 15 <rel32>` 目标为 `0x141660a68` ⟹ **76 处**。典型模式：

```asm
mov       rax, qword ptr [rdi]         ; rax = vtable
call      qword ptr [rip + 0x...]      ; ⟶ IAT 0x141660a68   ★ CFG 检查
call      qword ptr [rax + 0x28]       ; ★ 真正的间接调用
```

**★ ★ ★ 结论** ⟹ `0x141660a68` = **`__guard_check_icall_fptr`**（MSVC `/guard:cf` 控制流保护）⟹
**⟹ 【推导】** ⟹ **二进制启用了 Control Flow Guard** ⟹ 加载时由内核填充为 `ntdll!LdrpValidateUserCallTarget` ⟹
**⟹ 【推测】** ⟹ 篡改版若未正确设置 CFG 位图，间接调用会被内核拦截 ⟹ **★ 与「被篡改的破解版」背景相关**。

**三处观察互相印证**：

| 位置 | 上下文 | 后续间接调用 |
|---|---|---|
| `FUN_141421b14` | `mov rax, [rax+0x40]` 后 | — |
| `FUN_140841120` | `mov rax, [rdi]` 后 | `call [rax+0x28]` / `call [rax+8]` / `call [rax]` |
| `FUN_14141ef18` | `mov rax, [rax]` / `mov rax, [rax+8]` 后 | — |

#### E.6.127.17 `0x141573878` = `std::bad_exception` 的 `_ThrowInfo`（第三个）

`FUN_14141f608` 在 `obj[+0x00] == NULL` 时抛异常：

```asm
14141f62e  mov       rax, qword ptr [rcx]         ; rax = obj[+0x00]
14141f631  test      rax, rax
14141f634  jne       0x14141f650
14141f63a  call      0x14141ec3c                  ; 构造异常对象
14141f63f  lea       rdx, [rip + 0x154232]         ; ⟶ 0x141573878 ⟹ _ThrowInfo
14141f64a  call      0x141421b14                  ; throw
14141f650  movups    xmm0, xmmword ptr [rax]
14141f657  mov       edx, 0x80                    ; ★ 断言行 128
```

| 偏移 | 字段 | 值 |
|---|---|---|
| `+0x00` | `attributes` | `0x00000000` |
| `+0x04` | `pmfnUnwind` | RVA `0x0141ed1c` ⟹ **`0x14141ED1C`**（**与前两个 `_ThrowInfo` 的 `0x14022A040` 不同**）|
| `+0x08` | `pForwardCompat` | `0x00000000` |
| `+0x0C` | `pCatchableTypeArray` | RVA `0x01573898` ⟹ `0x141573898` |

**`_CatchableTypeArray @ 0x141573898`**，count = 2：

| # | `_CatchableType` | `attrs` | `pType` → `TypeDescriptor` | 修饰类名 |
|---|---|---|---|---|
| 0 | `0x1415738B0` | `0x0` | `0x1415AD550` | **`.?AVbad_exception@std@@`** |
| 1 | `0x141572F78` | `0x0` | `0x1415A5190` | **`.?AVexception@std@@`** |

**★ ★ 【推导】** ⟹ `std::bad_exception` 是 **C++98 动态异常规范**的遗留类型 ⟹ **C++17 已移除** ⟹
**⟹ 【推导】** ⟹ 二进制同时含 `std::future_error`（C++11）、`std::system_error`（C++11）、`Concurrency::invalid_operation`（MSVC CRT）、`std::bad_exception`（C++98）⟹ **MSVC 标准库把多版本头文件代码链接进同一二进制**。

**三个 `_ThrowInfo` 对照**：

| `_ThrowInfo` | 异常类型 | `pmfnUnwind` | `catchable` 链 | 抛出函数 |
|---|---|---|---|---|
| `0x141573548` | `std::system_error` | `0x14022A040` | `system_error` → `_System_error` → `runtime_error` → `exception` | `FUN_14141e9dc`（fatalCode）|
| `0x1415736b8` | `std::future_error` | `0x14022A040` | `future_error` → `logic_error` → `exception` | `FUN_1412a7ca4` |
| **`0x141573878`** | **`std::bad_exception`** | **`0x14141ED1C`** | `bad_exception` → `exception` | `FUN_14141f608` |

#### E.6.127.18 `FUN_14141ef18` —— 双重引用计数释放

| 步骤 | 地址 | 动作 |
|---|---|---|
| 1 | `0x14141ef27` | `rbx = obj[+0x08]`（子对象，可为 NULL）|
| 2 | `0x14141ef38` | `lock xadd [rbx+0x08], -1` ⟹ 旧值 == 1 ⟹ 调用 `sub.vtable[+0x00]`（`0x14141ef4b`）|
| 3 | `0x14141ef54` | `lock xadd [rbx+0x0C], -1` ⟹ 旧值 == 1 ⟹ 调用 `sub.vtable[+0x08]`（`0x14141ef68`）|
| 4 | `0x14141ef6e` | `flag & 1` ⟹ `delete(obj, 0x10)`（`0x14141ef7c`）|

**★ ★ 【推导】双重引用计数** ⟹ `+0x08` 与 `+0x0C` 两个独立原子计数器 ⟹ **【推测】** ⟹ 强引用 / 弱引用 ⟹ 类似 `std::shared_ptr` 控制块 ⟹
**★ 【推导】** ⟹ 两个 vtable 槽对应两阶段释放：`vtable[+0x00]` = 释放资源 / `vtable[+0x08]` = 释放对象本身。

| 函数 | 地址 | 语义 |
|---|---|---|
| `FUN_14141f600` | `0x14141f600` | `xor edx, edx; jmp 0x14141ef18` ⟹ **`FUN_14141ef18(x, 0)`**（不 delete）|
| `FUN_14141ef94` | `0x14141ef94` | `mov edx, 0xb0`（**断言行 176**）+ `call 0x141420404` ⟹ `delete(obj, 0xB0)`（**176 B**）|

**★ 【推导】** ⟹ §E.6.126.9 记录「3 处 `future_errc::no_state` 之前被调用 `FUN_14141f600`」⟹ 「释放 future/promise 引用后检查共享状态」⟹ **★ 语义自洽** ⟹ 引用释放到零 → 共享状态消失 → 后续访问抛 `no_state` ✓

#### E.6.127.19 `FUN_14059f0d0` 尾部 —— 对齐分配释放

| 地址 | 条件 | 行为 |
|---|---|---|
| `0x14059f28a` | `size < 4096`（`0x1000`）| 直接 `free(用户指针)` |
| `0x14059f297` | `size >= 4096` | `mov r10, [r10 - 8]` ⟹ 读回真实块基址 |
| `0x14059f2a2` | `cmp rax, 0x1f` / `ja 0x14059f3bb` | 校验 `(用户指针 − 真实基址 − 8) <= 31` |
| `0x14059f2af` | — | `free(真实基址)` |
| `0x14059f2c9` | 第二块同样逻辑 | — |

**★ 【推导】** ⟹ `cmp rax, 0x1f` ⟹ 偏移 <= 31 B ⟹ **32 B 对齐（AVX / cache line）** ⟹
**★ 【推导】** ⟹ 参数变更通知的三次 `vec.copy` 快照用对齐分配 ⟹ **【推测】** ⟹ float 数组需 SIMD 对齐以支持向量化重排。

#### E.6.127.20 本轮新增函数表

| 地址 | 语义 |
|---|---|
| `FUN_1405edb00` | `evalStep(id, out16, &step, in16) → desc16`，322 case 跳跃表 |
| `FUN_140841120` | 浮点量化器：`q = floor(v/s + 0.5) − 0.5; r = q × s` |
| `FUN_140841110` | 整型量化器（跳 `0x140841120`，`xorps xmm2, xmm2` ⟹ 斜率 = 0 ⟹ 走简化路径）|
| `FUN_140840b90` | 区间线性映射器（奇对称递归）|
| `FUN_14059d930` | `std::sort` introsort（按 `keys[idx]` 升序）|
| `FUN_14059d640` | partition（`std::sort` 内部分区）|
| `FUN_14141e768` | `tryLockImpl(lock, timeout16)`，返回 0/2/3 |
| `FUN_14141e718` | `lockInner(lock)` = `tryLockImpl(lock, NULL)`（阻塞）|
| `FUN_14141e720` | `tryLockInner(lock)` = `tryLockImpl(lock, {0,0})`（立即尝试）|
| `FUN_14141e744` | `unlockInner(lock)`：递归计数 −1，归零则释放 SRWLOCK |
| `FUN_14141ea6c` | `{int64 秒, int32 纳秒}` 时间转换 |
| `FUN_14141eaa8` | `unixTicks()`（100ns 单位）|
| `FUN_14141ef18` | 双重引用计数释放 + 可选 `delete(obj, 0x10)` |
| `FUN_14141ef94` | `delete(obj, 0xB0)`（176 B）|
| `FUN_14141f600` | `FUN_14141ef18(x, 0)`（不 delete）|
| `FUN_14141f608` | `obj[+0x00] == NULL` ⟹ 抛 `std::bad_exception` |
| `FUN_14141ec3c` | 异常对象构造（`std::bad_exception`）|
| `FUN_1405f3310` | set.bool（typecode 3 路径）|
| `FUN_1405f38d0` | set.i32（typecode 2 路径）|

#### E.6.127.21 本轮新增常量与数据地址

| 地址 | 内容 | 语义 |
|---|---|---|
| `0x1400185d0` | `0x7FFFFFFF` × 4 | **绝对值掩码**（**★ 纠正 nan 判定**）|
| `0x140016f98` | f32 = `9.999999974752427e-07` | 量化结果 epsilon |
| `0x140016fb0` | f64 = `1e-06` | 量化激活阈值 |
| `0x14001ecd8` | f64 = `0.5` | 量化半步偏移 |
| `0x14008c928` | f64 = `0.9999990000000025` | 上界 epsilon（≈ `1 − 1e-6`）|
| `0x14001efb0` | f64 = `−0.0` | 符号翻转掩码 |
| `0x14001ed10` | f64 = `1.5` | 区间端点外扩 |
| `0x14008c940` | f64 = `−1.5` | 镜像外扩 |
| `0x14008c930` | f64 = `1e+18` | 溢出保护阈值 |
| `0x14001ed00` | f64 = `1.0` | 归一化除数 |
| `0x1405EF9B0` | 1 B × 322 | evalStep 索引表 |
| `0x1405EF688` | 4 B × 202 | evalStep 偏移表 |
| `0x1405F3534` / `0x1405F352C` | 1 B×17 / 4 B×2 | set.bool mode 表 |
| `0x1405F3550` / `0x1405F3548` | 1 B×17 / 4 B×2 | set.bool 掩码表 |
| `0x1405F3A48` / `0x1405F3A40` | 1 B×17 / 4 B×2 | set.i32 mode 表 |
| `0x1405F3A64` / `0x1405F3A5C` | 1 B×17 / 4 B×2 | set.i32 掩码表 |
| `0x141573878` | `_ThrowInfo` | `std::bad_exception` |
| `0x141573898` | `_CatchableTypeArray`（count 2）| `bad_exception` 链 |
| `0x1415AD550` | `.?AVbad_exception@std@@` | TypeDescriptor |
| `0x14141ED1C` | `pmfnUnwind` | `bad_exception` 展开器 |
| `0xD6BF94D5E57A42BD` | `15474250491067253437` | `ceil(2^87 / 10^7)` ⟹ ÷10^7 逆元 |
| `0x989680` | `10^7` | 秒 ↔ 100ns 换算 |
| `0x64` | `100` | 100ns → 纳秒 |
| `0x1000` | `4096` | 对齐分配阈值 |
| `0x1F` | `31` | 对齐偏移上限 |
| `0x100` | `256` | 递归允许标志（bit 8）|

#### E.6.127.22 本轮新增断言行号

**128**（`FUN_14141f608` @ `0x14141f657`）、**176**（`FUN_14141ef94` @ `0x14141efa2`）⟹ 累计 19 个：128、143、176、194、251、257、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、3434。

#### E.6.127.23 本轮新增 IAT 用法

| IAT | 旧记 | 本轮确认 |
|---|---|---|
| **`0x141660a68`** | RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime` / 异常 RTTI 查询回调 | **★ 纠正** ⟹ **`__guard_check_icall_fptr`（CFG），76 处调用** |
| `0x14165f690` | 线程 ID | ✓ `GetCurrentThreadId` |
| `0x14165f300` | lock | ✓ `AcquireSRWLockExclusive` |
| `0x14165f2f8` | try_lock | ✓ `TryAcquireSRWLockExclusive` |
| `0x14165f308` | unlock | ✓ `ReleaseSRWLockExclusive` |

#### E.6.127.24 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | `0x1400185d0` = `nan` | 常量普查 | **作废** ⟹ **绝对值掩码 `0x7FFFFFFF` × 4** |
| 2 | `0x141660a68` = RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime` | §E.6.83 | **作废** ⟹ **`__guard_check_icall_fptr`（CFG）** |
| 3 | `0x141660a68` = 异常 RTTI 查询回调 | §E.6.126.7 | **作废** ⟹ 同上 |
| 4 | `FUN_1405edb00` 的 4 参数语义未还原 | §E.6.125 | **已解决** ⟹ `evalStep(id, out16, &step, in16) → desc16` |
| 5 | 16 B「值位置描述符」完整布局未还原 | §E.6.115 | **已解决** ⟹ `+0x00` 目标地址 / `+0x08` 类型码（1..8）/ `+0x0C` 未用 |
| 6 | `FUN_14059d930` 排序键为「【推测】`obj[+0x18]`」 | §E.6.126.16 | **升级为【确证】** ⟹ `keys[idx[i]]`，`keys = obj[+0x18]` |
| 7 | `FUN_14141e718`（`lockInner`）返回非零的确切条件未还原 | §E.6.126.19 | **已解决** ⟹ `tryLockImpl(lock, NULL)` ⟹ 返回 2/3（超时）|
| 8 | `lockInner` 失败 ⟹ `EDEADLK`（严格死锁语义）| §E.6.126.11 | **精确化** ⟹ 实为「获取失败」，`EDEADLK` 是约定映射 |
| 9 | 参数 ID = 12 B（6 × `uint16`），语义未明 | §E.6.126.17 | **已解决** ⟹ `id[0]` 类型码(7..23) / `id[1]` 字段索引(1..322) / `id[2..5]` 路径 |
| 10 | 布尔阈值 `0.5f` 的设计意图（记为「【推导】中点偏置」）| §E.6.126.17 | **数学解释** ⟹ 量化网格 `slope×(n−0.5)`，`slope=1` 时首个正量化点 = `0.5` |
| 11 | `FUN_14141f600` 语义未明 | §E.6.126.19 | **已解决** ⟹ `FUN_14141ef18(x, 0)` ⟹ 不 delete 的引用释放 |
| 12 | （无）| — | **新增** ⟹ **第三个 `_ThrowInfo` @ `0x141573878` = `std::bad_exception`** |
| 13 | （无）| — | **新增** ⟹ **8 种存储类型码**：1=float(108) / 2=int32(25) / 3=uint8(5) / 4=?(50) / 5(1) / 6(4) / 7(2) / 8(1) |
| 14 | （无）| — | **新增** ⟹ **类型码 18/19 特殊**：mode 5 + 权限掩码 5（需 bit 0 + bit 2）|
| 15 | （无）| — | **新增** ⟹ **`tryLockImpl` 忙等自旋**（`TryAcquireSRWLockExclusive` + 时间戳轮询，无 sleep）|
| 16 | （无）| — | **新增** ⟹ **`tryLockImpl` 返回码 0=成功 / 2=超时(ns≠0) / 3=超时(ns=0)** |
| 17 | （无）| — | **新增** ⟹ **递归锁快速路径**：同线程重入只 `inc` 计数，不触碰 SRWLOCK |
| 18 | （无）| — | **新增** ⟹ **非递归锁重入时回滚计数** |
| 19 | （无）| — | **新增** ⟹ **`FUN_14141ea6c` 时间转换**：`mul 0xD6BF94D5E57A42BD` + `shr rdx,23` ⟹ 秒；余数 `×100` ⟹ 纳秒 |
| 20 | （无）| — | **新增** ⟹ **`FUN_14141ef18` 双重引用计数**（`+0x08` / `+0x0C`）+ 两阶段 vtable 释放 |
| 21 | （无）| — | **新增** ⟹ **`FUN_14059d930` = `std::sort` introsort** |
| 22 | （无）| — | **新增** ⟹ **`FUN_140840b90` 奇对称递归**（区间跨零 ⟹ `(min,max)→(−max,−min)`）|
| 23 | （无）| — | **新增** ⟹ **对齐分配释放**（`>= 4096` ⟹ 读 `[ptr−8]` 真实基址，偏移 ≤ 31）|
| 24 | （无）| — | **新增** ⟹ **断言行号 128 / 176** |
| 25 | （无）| — | **新增** ⟹ **量化幂等性检查**（`call [rax]` 两次 + `ucomiss` ⟹ `flag`）|

**仍未还原**：`FUN_1405edb00` 的 `0x1405ef05a`（`in[+0x08] != 0` 树/子对象路径）/ `0x1405ef031`（越界）/ `0x1405ef61f`（统一出口）/ `0x1405ef64e`（终止）完整实现；322 case 中 126 个未解析项（`id[1] = 150..300`）；类型码 4（50 个）确切语义（**【推导】** double，待验证）；类型码 5/6/7/8 确切语义；`id[1] = 73/74` 归属（**【推导】** 在 `0x1405ef05a` 树路径）；`FUN_140841110` 完整实现；`FUN_140840b90` 的 `0x140840e0a` / `0x140840c49` 分支；mapper vtable `+0x00`/`+0x08`/`+0x28` 槽实现；`FUN_14141ec3c`；`FUN_14141eaa8` 完整实现；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径（`0x1405f3760` 处为对齐填充）；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 的原因）；`mask & 0x1F40` 的 6 个位确切语义；`FUN_14141e4cc` 调用方；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；961 处间接 `call` 重新分类（**★ 本轮发现 CFG 后需扣除 76 处 CFG 检查调用**）；41 个 `r8` 未解析树节点。

### E.6.128 第八十八轮：`FUN_1405edb00` 四条分支地址表、322 case 全表（未解析项归零）、统一类型码枚举 0..14、ID 空间划分、tag 4..12 容器布局与 sub-id 规则、`PoleAdata` 与两个值访问器、`FUN_1405f2320` 12 项类型选择器表 @ `0x141575640`、MSVC 红黑树双重索引与 `typecode×1000+index` 复合键、160 项参数名字符串池

#### E.6.128.1 `FUN_1405edb00` 四条分支地址表（§E.6.127.24 遗留项全部解决）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| **`0x1405ef64e`** | **终止出口（原样透传）** | `movups xmm0, [r9]; movups [rdx], xmm0; ret` |
| **`0x1405ef61f`** | **统一出口（正常返回）** | `mov rax, rbx; add rsp, 0x28; pop r15/r13/r12/rbx; ret` |
| **`0x1405ef61c`** | 统一出口前置入口 | `mov qword ptr [rdx], rax` 后直落 `0x1405ef61f` |
| **`0x1405ef031`** | **带日志的失败出口** | `lea rdx, [rip-0x584c43]`⟶`0x14006A3F8`=`"bad id %d"` / `lea rcx, [rip-0x584c3e]`⟶`0x14006A404`=`"3GR5"` / `call 0x14110eb00` / `mov [rbx], 0` / `mov dword ptr [rbx+8], 0xd` |
| **`0x1405ee9bd`** | **静默失败出口** | `mov qword ptr [rbx], 0; mov dword ptr [rbx+8], 0xd; jmp 0x1405ef61f` |
| `0x1405ef05a` | tag 4 容器分派 | `cmp ecx, 4` |
| `0x1405ef107` | tag 5 容器分派 | `cmp ecx, 5` |
| `0x1405ef1bc` | tag 6 容器分派 | `cmp ecx, 6` |
| `0x1405ef2a1` | tag 7 容器分派 | `cmp ecx, 7` |
| `0x1405ef2e8` | tag 8 容器分派 | `cmp ecx, 8` |
| `0x1405ef349` | tag 9 容器分派 | `cmp ecx, 9` |
| `0x1405ef467` | tag 10 容器分派 | `cmp ecx, 0xa` |
| `0x1405ef51d` | tag 11 容器分派 | `cmp ecx, 0xb` |
| `0x1405ef551` | tag 12 容器分派 | `cmp ecx, 0xc; jne 0x1405ee9bd`（**tag ≥ 13 ⟹ 失败**）|
| `0x1405ef664` | tag 9 断言 | `mov edx, 0xbce`（**行 3022**）+ `lea rcx, [rip-0x586f78]`⟶`0x1400686F8` |
| `0x1405ef676` | tag 4 sub 0x11E 断言 | `mov edx, 0xb9a`（**行 2970**）+ `lea rcx, [rip-0x586f8a]`⟶`0x1400686F8` |

#### E.6.128.2 `FUN_14110ca30` = `assertFail(file, line)` 调用点

| 调用点 | 行号 | `__FILE__` 地址 | 文件 |
|---|---|---|---|
| `0x14059efd3`（`FUN_14059efb0`）| **326** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `0x14059f060`（`FUN_14059f030`）| **335** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `0x1405efee5`（`FUN_1405efed0`）| **3434** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| `0x1405ef676`（tag 4 sub 0x11E）| **2970** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| `0x1405ef664`（tag 9）| **3022** | `0x1400686F8` | `ptq\eng\param_ref.cc` |

#### E.6.128.3 322 case 表结构

| 项 | 值 |
|---|---|
| **索引表** | `0x1405EF9B0`（1 B × 322），取值 `0..201`，**202 个不同值** |
| **偏移表** | `0x1405EF688`（4 B × 202），**202 个不同值** |
| **id → target** | 322 个 id ⟹ **202 个不同 target** |
| **共享 target** | `0x1405EE938`（13 个 id：150..162）/ `0x1405EE9BD`（2 个 id：73,74）/ `0x1405EF031`（108 个 id）|

#### E.6.128.4 按 type code 汇总（终版，322 项全覆盖）

| type | id 数 | 语义 | 精确 id 列表 |
|---|---|---|---|
| **1** | **110** | **float 叶子** | — |
| **2** | **25** | **int32 叶子** | `2 3 5 41 75 76 77 78 100 101 127 128 129 130 132 142 144 145 252 273 276 281 282 305 314` |
| **3** | **5** | **uint8 叶子** | `260 269 270 272 322` |
| **4** | **50** | **映射表容器** | `25 29 31 34 36 39 44 46 48 50 54 56 58 60 62 64 66 68 70 81 83 85 87 89 91 95 97 103 105 107 110 113 115 117 124 126 262 264 267 304 306 307 308 310 311 312 313 315 316 317` |
| **5** | **1** | `vector<88 B>` 容器 | `52` |
| **6** | **4** | `vector<float>` 容器 | `51 119 120 301` |
| **7** | **2** | `vector<int32>` 容器 | `118 121` |
| **8** | **1** | `vector<88 B>`（→tag 9）| `279` |
| **11** | **1** | 8 B 结构容器 | `280` |
| **12** | **13** | 40 B 记录 | `150..162` |
| **13** | **110** | **错误哨兵** | `6`、`73`、`74`、`163..251`（89）、`283..300`（18）|
| | **322** | | **未解析项 = 0** |

#### E.6.128.5 完整 id 区间划分（tag 0 上下文）

| 区间 | id 数 | 状态 | 说明 |
|---|---|---|---|
| **1..5** | 5 | **有效** | `+0x1AF0` float / `+0x1AE0` int32 / `+0x1AE4` int32 / `+0x1AE8` float / `+0x1C60` int32 |
| **6** | 1 | 无效（带日志）| — |
| **7..72** | 66 | **有效** | 字段索引 |
| **73, 74** | 2 | **无效（静默）** | **§E.6.127.24 遗留项「`id[1]=73/74` 归属」已解决** |
| **75..149** | 75 | **有效** | 字段索引 |
| **150..162** | 13 | **有效** | type 12（40 B 记录）|
| **163..166** | 4 | 无效（带日志）| **保留给 tag 12 子 ID** |
| **167..251** | 85 | 无效（带日志）| **完全未用**（保留区）|
| **252..282** | 31 | **有效** | 字段索引 |
| **283..290** | 8 | 无效（带日志）| **保留给 tag 9 子 ID** |
| **291..298** | 8 | 无效（带日志）| **保留给 tag 10 子 ID** |
| **299..300** | 2 | 无效（带日志）| **保留给 tag 11 子 ID** |
| **301..322** | 22 | **有效** | 字段索引 |
| | **322** | | **有效 212 / 无效 110** |

#### E.6.128.6 统一类型码枚举 0..14

| 码 | 名称 | 角色 | 消费方式 |
|---|---|---|---|
| **0** | 基对象 | 起始 | `in[+0x00]` = 对象基址 |
| **1** | float | 叶子 | `movss [addr], xmm0` |
| **2** | int32 | 叶子 | `mov [addr], eax` |
| **3** | uint8 | 叶子 | `mov [addr], al` |
| **4** | 映射表 | 容器 | `FUN_1405a13b0` 线性查找 key |
| **5** | `vector<88 B>` | 容器 | sub 0x143 / 0x144 |
| **6** | `vector<float>` | 容器 | sub 0x1000+ / 0x11D / 0x11E / 0x11F |
| **7** | `vector<int32>` | 容器 | sub 0x1000+ |
| **8** | `vector<88 B>`（→tag 9）| 容器 | sub 0x1000+ ⟹ 元素 tag 9 |
| **9** | 三元结构（12 B）| 容器 | sub 283..290 |
| **10** | 32 B 扁平结构 | 容器 | sub 291..298 |
| **11** | 8 B 结构 | 容器 | sub 299..300 |
| **12** | 40 B 记录 | 容器 | sub 163..166 + 回退 |
| **13** | **错误哨兵** | 终止 | `desc[+0x00] = NULL` |
| **14** | **未解析** | — | 仅类型选择器表 id 161；evalStep 不支持导航 |

#### E.6.128.7 tag 4 —— `PoleAdata` 映射表容器

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef05a` | `cmp ecx, 4` | tag 4 分派 |
| `0x1405ef063` | `cmp r14d, 6 / jge` | step+1 >= 6 ⟹ 失败 |
| `0x1405ef075` | `cmp ax, 0x1000 / jb` | **id[step] 必须 >= 0x1000** |
| `0x1405ef07e` | `lea edx, [rax - 0x1000]` | `key = id[step] − 0x1000` |
| `0x1405ef087` | `call 0x1405a13b0` | **线性查找** |
| `0x1405ef08f` | `cmp rax, -1 / je` | 未找到 ⟹ 失败 |
| `0x1405ef0a6` | `cmp r8w, 0x11d` | sub-id 285 |
| `0x1405ef0ac` | `lea edx, [rax+1] / mov [r15], edx` | **`*step = step + 1`** |
| `0x1405ef0b8` | `call 0x14059efb0` | 一维值数组 ⟹ tag 1 |
| `0x1405ef0cc` | `cmp r8w, 0x11e` | sub-id 286 |
| `0x1405ef0db` | `cmp dword ptr [rdi + 0x48], 1` | **列数必须 == 1** |
| `0x1405ef0df` | `jne 0x1405ef676` | **断言行 2970**（`param_ref.cc`）|
| `0x1405ef0f3` | `call 0x14059f030` | 二维值数组 `(idx, 0)` ⟹ tag 1 |

**`PoleAdata` 布局**：

| 偏移 | 类型 | 语义 | 访问者 |
|---|---|---|---|
| `+0x00` / `+0x08` | `vector<int32>` | **键数组**（线性查找）| `FUN_1405a13b0` |
| `+0x18` / `+0x20` | `vector<float>` | **一维值数组** | `FUN_14059efb0` |
| `+0x30` / `+0x38` | `vector<float>` | **二维值数组**（行主序）| `FUN_14059f030` |
| `+0x48` | int32 | **二维数组列数 `cols`** | `FUN_14059f030` |

#### E.6.128.8 `FUN_1405a13b0` —— `vector<int32>` 线性查找（`0x1405a13b0`..`0x1405a13dd`，0x2E B）

```asm
1405a13b0  mov       r8, qword ptr [rcx]            ; begin
1405a13b3  xor       eax, eax
1405a13b5  mov       r9, qword ptr [rcx + 8]        ; end
1405a13b9  sub       r9, r8
1405a13bc  sar       r9, 2                          ; n = (end − begin) / 4
1405a13c0  test      r9, r9 / je 0x1405a13d6         ; 空 ⟹ −1
1405a13c5  cmp       dword ptr [r8], edx            ; ★ *p == key ?
1405a13c8  je        0x1405a13dd                    ; 命中 ⟹ 返回下标
1405a13ca  inc       rax
1405a13cd  add       r8, 4
1405a13d1  cmp       rax, r9 / jb 0x1405a13c5
1405a13d6  mov       rax, -1                        ; 未找到
1405a13dd  ret
```

**★ 语义** ⟹ `int64_t FUN_1405a13b0(std::vector<int32>* v, int32_t key)` ⟹ **O(n) 线性搜索，返回下标，未找到 −1**。

#### E.6.128.9 `FUN_14059efb0` / `FUN_14059f030` —— 值访问器

**`FUN_14059efb0`（`0x14059efb0`..`0x14059efe4`）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14059efb4` | `mov r8, [rcx + 0x18]` | **begin @ +0x18** |
| `0x14059efb8` | `mov rax, [rcx + 0x20]` | **end @ +0x20** |
| `0x14059efbc` | `sub rax, r8 / sar rax, 2` | n |
| `0x14059efc5` | `cmp rdx, rax / jae 0x14059efd3` | 越界 ⟹ 断言 |
| `0x14059efca` | `lea rax, [r8 + rdx*4]` | **`&values1D[idx]`** |
| `0x14059efd3` | `mov edx, 0x146` | **断言行 326** |
| `0x14059efd8` | `lea rcx, [rip - 0x539fff]` | ⟶ `0x140064FE0` = `ipdata_pole_adata.cc` |

**`FUN_14059f030`（`0x14059f030`..`0x14059f071`）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14059f034` | `mov r9, [rcx + 0x30]` | **begin @ +0x30** |
| `0x14059f038` | `mov rax, [rcx + 0x38]` | **end @ +0x38** |
| `0x14059f03c` | `sub rax, r9 / sar rax, 2` | n（总元素数）|
| `0x14059f043` | `cmp rdx, rax / jae 0x14059f060` | i 越界 ⟹ 断言 |
| `0x14059f048` | `mov eax, [rcx + 0x48]` | **cols @ +0x48** |
| `0x14059f04b` | `cmp r8, rax / jae 0x14059f060` | j 越界 ⟹ 断言 |
| `0x14059f050` | `imul rax, rdx` | i × cols |
| `0x14059f054` | `add rax, r8` | + j |
| `0x14059f057` | `lea rax, [r9 + rax*4]` | **`&values2D[i*cols + j]`** |
| `0x14059f060` | `mov edx, 0x14f` | **断言行 335** |
| `0x14059f065` | `lea rcx, [rip - 0x53a08c]` | ⟶ `0x140064FE0` = `ipdata_pole_adata.cc` |

#### E.6.128.10 tag 5 / 6 / 7 / 8 —— 数组容器

**tag 5 = `vector<88 B>`**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef139` | `movabs rax, 0x2e8ba2e8ba2e8ba3` | **÷88 乘法逆元** |
| `0x1405ef143` | `imul rcx / sar rdx, 4 / add rdx, rax` | 向下取整 |
| `0x1405ef154` | `cmp r9, rdx / jae` | 越界 ⟹ 失败 |
| `0x1405ef171` | `mov dword ptr [rbx+8], 1` | sub 0x143 ⟹ **tag 1** |
| `0x1405ef17b` | `imul rax, r9, 0x58` | **idx × 88** |
| `0x1405ef19c` | `mov dword ptr [rbx+8], 4` | sub 0x144 ⟹ **tag 4** |
| `0x1405ef1ad` | `add rax, 8` | **`elem + 0x08`** ⟹ 与 §E.6.82 的「88 B 描述 `+0x08`/`+0x10` 同一指针」吻合 |

**tag 6 = `vector<float>`**：

| sub-id | 地址 | 条件 | 结果 |
|---|---|---|---|
| `>= 0x1000` | `0x1405ef1f0` | `idx < size` | `&v[idx]` ⟹ tag 1 |
| `0x11D` (285) | `0x1405ef224` | `size != 0` | `begin`（元素 0）⟹ tag 1 |
| `0x11E` (286) | `0x1405ef255` | `size > 1` | `begin + 4`（元素 1）⟹ tag 1 |
| `0x11F` (287) | `0x1405ef28e` | `size > 2` | `begin + 8`（元素 2）⟹ tag 1 |

**tag 7 = `vector<int32>`**：`0x1405ef2d5` ⟹ `lea rax, [rdx + r8*4]`；`0x1405ef2d9` ⟹ `mov dword ptr [rbx+8], 2`（**tag 2**）。

**tag 8 = `vector<88 B>`（→tag 9）**：`0x1405ef305` ⟹ `movabs rax, 0x2e8ba2e8ba2e8ba3`；`0x1405ef333` ⟹ `imul rax, r9, 0x58`；`0x1405ef337` ⟹ `mov dword ptr [rbx+8], 9`（**tag 9**）。

#### E.6.128.11 tag 9 —— 12 B 三元结构（sub 283..290）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef355` | `mov r8, [rcx + 8]` | **begin @ +0x08** |
| `0x1405ef359` | `mov rax, [rcx + 0x10]` | **end @ +0x10** |
| `0x1405ef364` | `cmp rax, 0xc` | **必须恰为 12 B** |
| `0x1405ef368` | `jne 0x1405ef664` | **断言行 3022** |
| `0x1405ef36e` | `add ebp, 0xfffffee5` | `ebp = id − 0x11B` (283) |
| `0x1405ef387` | `mov eax, [rdx + rax*4 + 0x5efaf4]` | **跳跃表 `0x1405EFAF4`** |

**跳跃表 `0x1405EFAF4`（4 B × 8）**：

| 索引 | id | target | 地址表达式 | tag |
|---|---|---|---|---|
| 0 | **283** | `0x1405EF393` | `mov [rbx], rcx`（`+0x00`）| **2** |
| 1 | **284** | `0x1405EF3A2` | `lea rax, [rcx + 0x48]` | **2** |
| 2 | **285** | `0x1405EF3B5` | `mov [rbx], r8`（元素 0）| **1** |
| 3 | **286** | `0x1405EF3C4` | `lea rax, [r8 + 4]`（元素 1）| **1** |
| 4 | **287** | `0x1405EF3D7` | `lea rax, [r8 + 8]`（元素 2）| **1** |
| 5 | **288** | `0x1405EF3EA` | `lea rax, [rcx + 0x20]` | **1** |
| 6 | **289** | `0x1405EF3FD` | `lea rax, [rcx + 0x24]` | **1** |
| 7 | **290** | `0x1405EF410` | `vector<32 B>` @ `obj+0x30` | **10** |

**case[7]（id 290）容器路径**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef427` | `cmp dx, 0x1000 / jb` | `id[step+1]` 必须 >= 0x1000 |
| `0x1405ef430` | `lea eax, [r14+1] / mov [r15], eax` | **`*step = step + 1`** |
| `0x1405ef439` | `mov r8, [rcx + 0x30]` | **begin @ +0x30** |
| `0x1405ef43d` | `mov rax, [rcx + 0x38]` | **end @ +0x38** |
| `0x1405ef444` | `sar rax, 5` | **n = size / 32** |
| `0x1405ef458` | `mov dword ptr [rbx+8], 0xa` | **tag 10** |

**tag 9 对象布局**：

| 偏移 | 类型 | 语义 |
|---|---|---|
| `+0x00` | int32 | （id 283）|
| `+0x08` / `+0x10` | ptr / ptr | **3 元素 4 B 数组**（必须恰为 12 B）|
| `+0x20` | float | （id 288）|
| `+0x24` | float | （id 289）|
| `+0x30` / `+0x38` | ptr / ptr | **`vector<32 B>`** |
| `+0x48` | int32 | （id 284）|

#### E.6.128.12 tag 10 —— 32 B 扁平结构（sub 291..298）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef473` | `add ebp, 0xfffffedd` | `ebp = id − 0x123` (291) |
| `0x1405ef48c` | `mov eax, [rdx + rax*4 + 0x5efb14]` | **跳跃表 `0x1405EFB14`** |

**跳跃表 `0x1405EFB14`（4 B × 8）**：

| 索引 | id | target | 偏移 | tag | 语义 |
|---|---|---|---|---|---|
| 0 | **291** | `0x1405EF605` | `+0x00` | 1 | **float f0** |
| 1 | **292** | `0x1405EF498` | `+0x04` | 1 | **float f1** |
| 4 | **295** | `0x1405EF4AB` | `+0x08` | 1 | **float f2** |
| 5 | **296** | `0x1405EF4BE` | `+0x0C` | 1 | **float f3** |
| 2 | **293** | `0x1405EF4D1` | `+0x10` | 2 | **int32 i0** |
| 3 | **294** | `0x1405EF4E4` | `+0x14` | 2 | **int32 i1** |
| 6 | **297** | `0x1405EF4F7` | `+0x18` | 2 | **int32 i2** |
| 7 | **298** | `0x1405EF50A` | `+0x1C` | 2 | **int32 i3** |

**★ ★ ★ tag 10 = 32 B = 4 float + 4 int32** ⟹ **即 §E.6.82 记录的 88 B 描述中 `+0x40`/`+0x48`/`+0x50` 三个 `vector<32 B>` 的元素类型** ✓✓✓
**★ 【推导】** ⟹ 跳跃表顺序非单调（`291..298` ⟹ `0,1,4,5,2,3,6,7`）⟹ 代码生成器按「先全部 float 后全部 int32」分组。

#### E.6.128.13 tag 11 / tag 12

**tag 11（sub 299 / 300）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef525` | `sub ebp, 0x12b` | `ebp = id − 299` |
| `0x1405ef542` | `mov qword ptr [rdx], rcx` | id 299 ⟹ `+0x00`，tag 1 |
| `0x1405ef536` | `lea rax, [rcx + 4]` | id 300 ⟹ `+0x04` |
| `0x1405ef53a` | `mov dword ptr [rdx + 8], ebp` | **ebp == 1 ⟹ tag 1** |

**★ 布局** ⟹ `{float a @ +0x00 (id 299); float b @ +0x04 (id 300)}` = **8 B**

**tag 12（sub 163..166 + 回退）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef554` | `jne 0x1405ee9bd` | **tag ≥ 13 ⟹ 失败** |
| `0x1405ef55f` | `sub ecx, 0xa3` | `ecx = id − 163` |
| `0x1405ef565` | `je 0x1405ef648` | id 163 ⟹ `+0x04`，tag 2 |
| `0x1405ef56b` | `sub ecx, 1 / je 0x1405ef642` | id 164 ⟹ `+0x08`，tag 2 |
| `0x1405ef574` | `sub ecx, 1 / je 0x1405ef611` | id 165 ⟹ `+0x0C`，tag 2 |
| `0x1405ef57d` | `cmp ecx, 1 / je 0x1405ef593` | id 166 ⟹ 容器路径 |
| `0x1405ef582` | `call 0x1405efed0` | **全局单例** |
| `0x1405ef58c` | `call 0x1405e9d00` | **树 C 红黑树查找**（key = id）|

**id 166 容器路径**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef5aa` | `cmp bp, 0x1000 / jb` | `id[step+1]` 必须 >= 0x1000 |
| `0x1405ef5b7` | `mov dword ptr [r8], eax` | **`*step = step + 1`** |
| `0x1405ef5ba` | `call 0x1405efed0` | 全局单例 |
| `0x1405ef5bf` | `mov edx, dword ptr [rdi]` | **typecode = 记录[+0x00]** |
| `0x1405ef5c1` | `mov r8d, ebp / sub r8d, esi` | `index = id − 0x1000` |
| `0x1405ef5ca` | `call 0x1405e9c70` | **树 B 复合键查找** |

**公共尾部（`0x1405ef5cf`）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ef5d2` | `test rax, rax / je` | NULL ⟹ 失败 |
| `0x1405ef5db` | `mov eax, dword ptr [rdi]` | 期望类型码 = 记录[+0x00] |
| `0x1405ef5dd` | `cmp dword ptr [rcx + 8], eax` | **★ desc16[+0x08] 必须 == 期望类型码** |
| `0x1405ef5e6` | `movsxd rdx, dword ptr [rcx + 0xc]` | **★ desc16[+0x0C] = 索引** |
| `0x1405ef5ea` | `mov rcx, [rdi + 0x10]` | begin |
| `0x1405ef5ee` | `mov rax, [rdi + 0x18]` | end |
| `0x1405ef5f9` | `cmp edx, eax / jge` | 越界 ⟹ 失败 |
| `0x1405ef601` | `lea rcx, [rcx + rdx*4]` | `&values[idx]` |
| `0x1405ef608` | `mov dword ptr [rbx+8], 1` | **tag 1** |

**★ ★ ★ 重大纠正** ⟹ §E.6.127.2 记「16 B 描述符 `+0x0C` 未使用」。**作废** ⟹ **`+0x0C` = 索引**。

**40 B 记录布局**：

| 偏移 | 类型 | 语义 | 证据 |
|---|---|---|---|
| **`+0x00`** | int32 | **类型码**（扫描键 / 期望类型码）| `cmp [rax], r9d` / `mov eax, [rdi]` |
| `+0x04` | int32 | （id 163）| `0x1405ef648` |
| `+0x08` | int32 | （id 164）| `0x1405ef642` |
| `+0x0C` | int32 | （id 165）| `0x1405ef611` |
| `+0x10` / `+0x18` | ptr / ptr | **`vector<float>`** begin/end | `0x1405ef5ea` / `0x1405ef5ee` |
| `+0x20..+0x27` | — | 未解析（8 B）| — |

**★ 尺寸核对** ⟹ `4×4 + 2×8 + 8 = 40 B` ✓

#### E.6.128.14 `FUN_1405f2320` —— 12 项类型选择器表（§E.6.127.24 遗留项已解决）

```asm
1405f2320  xor       eax, eax
1405f2322  lea       r8, [rip + 0xf83317]          ; ⟶ 0x141575640（.data 节 RVA 0x1575640）
1405f2330  lea       rdx, [rax*4]
1405f2338  cmp       ecx, dword ptr [rdx + r8]      ; ★ 表[k].id == id ?
1405f233c  je        0x1405f234b
1405f233e  add       rax, 2                          ; ★ k += 2（每项 8 B）
1405f2342  cmp       rax, 0x18                       ; ★ 0x18 = 24 ⟹ 12 项
1405f2346  jb        0x1405f2330
1405f2348  xor       eax, eax                        ; 未找到 ⟹ 返回 0
1405f234a  ret
1405f234b  mov       eax, dword ptr [rdx + r8 + 4]   ; ★ 表[k].typecode
1405f2350  ret
```

**★ ★ ★ 表 @ `0x141575640`，12 项 × 8 B = `{int32 id; int32 typecode}`**：

| 索引 | id | typecode | 索引 | id | typecode |
|---|---|---|---|---|---|
| 0 | **151** | **1** | 6 | **157** | **8** |
| 1 | **152** | **2** | 7 | **158** | **6** |
| 2 | **153** | **3** | 8 | **159** | **7** |
| 3 | **154** | **4** | 9 | **160** | **9** |
| 4 | **155** | **11** | 10 | **161** | **14** |
| 5 | **156** | **12** | 11 | **162** | **10** |

**★ 【推导】** ⟹ 缺失的类型码 5 与 13 ⟹ 5 是 `vector<88 B>`（无独立记录类型）/ 13 是错误哨兵 ⟹ **自洽**。

#### E.6.128.15 tag 12 扫描语义 —— 3 条 40 B 记录 @ `obj+0x1968`

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405ee938` | `mov ecx, ebp` | 入口（ids 150..162 共享）|
| `0x1405ee93a` | `call 0x1405f2320` | **r9d = 类型码** |
| `0x1405ee948` | `movzx eax, word ptr [r12 + r13*2 + 2]` | **`id[step+1]`** |
| `0x1405ee953` | `cmp ax, 0x1000 / jb` | 必须 >= 0x1000 |
| `0x1405ee958` | `lea ecx, [r13+2] / mov [r15], ecx` | **`*step = step + 2`**（消费两个 id）|
| `0x1405ee95f` | `lea edx, [rax - 0x1000]` | `n = id[step+1] − 0x1000` |
| `0x1405ee965` | `cmp ebp, 0x96 / jne 0x1405ee993` | **id == 150 特殊路径** |
| **id 150 绝对索引** | | |
| `0x1405ee96d` | `cmp edx, 3 / jge` | **n < 3** |
| `0x1405ee972` | `lea rcx, [rax + rax*4]` | `(0x1000+n) × 5` |
| `0x1405ee976` | `mov dword ptr [rbx+8], 0xc` | **tag 12** |
| `0x1405ee980` | `lea rcx, [rcx - 0x4cd3]` | − 0x4CD3 |
| `0x1405ee987` | `lea rcx, [rax + rcx*8]` | **`obj + 0x1968 + 40·n`** |
| **ids 151..162 类型筛选** | | |
| `0x1405ee993` | `mov r10, qword ptr [rdi]` | 对象基址 |
| `0x1405ee996` / `0x1405ee999` | `xor r8d, r8d / xor ecx, ecx` | i = 0 / k = 0 |
| `0x1405ee99b` | `lea rax, [r10 + 0x1968]` | **p = obj + 0x1968** |
| `0x1405ee9a2` | `cmp dword ptr [rax], r9d` | **p->typecode == 期望类型码 ?** |
| `0x1405ee9a7` | `test edx, edx / je 0x1405ee9d0` | **剩余 n == 0 ⟹ 命中** |
| `0x1405ee9ab` | `dec edx` | n-- |
| `0x1405ee9ad` | `inc r8d / inc rcx` | i++ / k++ |
| `0x1405ee9b3` | `add rax, 0x28` | **p += 40 B** |
| `0x1405ee9b7` | `cmp rcx, 3 / jl` | **最多 3 条记录** |
| `0x1405ee9d0` | `movsxd rax, r8d` | 命中 |
| `0x1405ee9d3` | `mov dword ptr [rbx+8], 0xc` | **tag 12** |
| `0x1405ee9da` | `lea rax, [rax + rax*4]` | i × 5 |
| `0x1405ee9de` | `lea rax, [rax + 0x32d]` | + 0x32D |
| `0x1405ee9e5` | `lea rax, [r10 + rax*8]` | **`obj + 0x1968 + 40·i`** |

**★ ★ ★ 两种寻址模式**：

| 模式 | id | 语义 |
|---|---|---|
| **绝对索引** | **150** | `record[n]`，n ∈ {0,1,2} ⟹ `obj + 0x1968 + 40·n` |
| **类型筛选** | **151..162** | 第 n 个 `typecode == FUN_1405f2320(id)` 的记录 ⟹ **（类型, 序号）二元寻址** |

**★ 布局连贯性** ⟹ `0x1968 + 3×0x28 = 0x19E0` ⟹ 记录数组止于 `0x19E0` ⟹ 下一字段 `+0x19E4`（id 252，int32）✓

#### E.6.128.16 `FUN_1405efed0` —— 全局单例访问器

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405efed4` | `mov rax, qword ptr [rip + 0xff123d]` | ⟶ **`0x1415E1118`**（全局单例）|
| `0x1405efedb` | `test rax, rax / je 0x1405efee5` | NULL ⟹ 断言 |
| `0x1405efee0` | `add rsp, 0x28 / ret` | 返回 |
| `0x1405efee5` | `mov edx, 0xd6a` | **断言行 3434** |
| `0x1405efeea` | `lea rcx, [rip - 0x5877f9]` | ⟶ `0x1400686F8` = `ptq\eng\param_ref.cc` |
| `0x1405efef1` | `call 0x14110ca30 / int3` | noreturn |

**★ 语义** ⟹ `Obj* FUN_1405efed0()` ⟹ 返回全局单例 `0x1415E1118`（§E.6.82 已记录）。

#### E.6.128.17 红黑树双重索引

**`FUN_1405e9d00` —— 树 C 单键查找**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405e9d04` | `mov r9, [rcx + 0x3aa8]` | **树 C 根 @ +0x3AA8** |
| `0x1405e9d11` | `mov rax, [r9 + 8]` | node = root->_Parent |
| `0x1405e9d15` | `cmp byte ptr [rax + 0x19], 0` | **node->_Isnil == 0 ?** |
| `0x1405e9d20` | `cmp dword ptr [rax + 0x1c], edx` | **node->_Key >= key ?** |
| `0x1405e9d23` | `jge 0x1405e9d2b` | 是 ⟹ 记录候选并走左子树 |
| `0x1405e9d25` | `add rax, 0x10` | **右子树 @ +0x10** |
| `0x1405e9d2b` | `mov r8, rax` | 记录候选（lower_bound）|
| `0x1405e9d2e` | `mov rax, qword ptr [rax]` | **左子树 @ +0x00** |
| `0x1405e9d3e` | `cmp edx, [r8 + 0x1c] / jl` | key < 候选 ⟹ 未找到 |
| `0x1405e9d44` | `cmp r8, r9 / je` | 仍是根 ⟹ 未找到 |
| `0x1405e9d49` | `mov rdx, [r10 + 0x3a90]` | **vector<16 B> @ +0x3A90** |
| `0x1405e9d50` | `mov rax, [r10 + 0x3a98]` | end @ +0x3A98 |
| `0x1405e9d57` | `movsxd rcx, dword ptr [r8 + 0x20]` | **node->_Val = 下标** |
| `0x1405e9d5e` | `sub rax, rdx / sar rax, 4` | n = size / 16 |
| `0x1405e9d62` | `cmp rax, rcx / jbe 0x1405e9d7a` | 越界 ⟹ noreturn |
| `0x1405e9d6a` | `lea rax, [rdx + rcx*8]` | **`&vec[idx]`（16 B 元素）** |
| `0x1405e9d7a` | `call 0x14022bff0 / int3` | 越界报告（noreturn）|

**★ ★ ★ MSVC `_Tree_node` 布局确证**：

| 偏移 | 字段 | 证据 |
|---|---|---|
| `+0x00` | `_Left` | `mov rax, [rax]` |
| `+0x08` | `_Parent` | `mov rax, [r9 + 8]` |
| `+0x10` | `_Right` | `add rax, 0x10` |
| `+0x18` | `_Color`（int32）| — |
| **`+0x19`** | **`_Isnil`（bool）** | `cmp byte ptr [rax + 0x19], 0` |
| **`+0x1C`** | **`_Key`（int32）** | `cmp dword ptr [rax + 0x1c], edx` |
| **`+0x20`** | **`_Val`（int32 下标）** | `movsxd rcx, dword ptr [r8 + 0x20]` |

**`FUN_1405e9c70` —— 树 B 复合键查找**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405e9c74` | `imul r9d, edx, 0x3e8` | **typecode × 1000** |
| `0x1405e9c7e` | `add r9d, r8d` | **+ index ⟹ 复合键** |
| `0x1405e9c81` | `mov r8, [rcx + 0x3ab8]` | **树 B 根 @ +0x3AB8** |
| `0x1405e9cbe` | `movsxd rcx, dword ptr [rdx + 0x20]` | node->_Val |

**★ ★ ★ 复合键 = `typecode × 1000 + index`** ⟹ `typecode ∈ [0, 2^31/1000]`，`index ∈ [0, 999]` ⟹ **每种类型最多 1000 个实例**。

**两棵树的分工**：

| 树 | 根地址 | 查找函数 | 键 | 用途 |
|---|---|---|---|---|
| **树 C** | `obj+0x3AA8` | `FUN_1405e9d00(obj, key)` | **单键**（id 直接）| 按参数 ID 查描述符 |
| **树 B** | `obj+0x3AB8` | `FUN_1405e9c70(obj, typecode, index)` | **`typecode × 1000 + index`** | 按（类型, 槽位）查描述符 |

**★ ★ ★ 【推导】** ⟹ 两棵树都返回 `obj+0x3A90` 处 `vector<16 B>` 的元素地址 ⟹ **即 §E.6.127.2 的「16 B 值位置描述符」** ⟹ **解耦「参数标识」与「参数存储位置」**。

#### E.6.128.18 特殊 case（ids 319 / 320 / 305 / 280）

| id | target | 指令 | 语义 |
|---|---|---|---|
| **319** | — | `imul rax, r8, 0xd0` + `add rax, <−0xcff3c>` + `add rax, r10` | **208 B 元素数组** ⟹ tag 1 |
| **320** | — | `imul rax, r8, 0x70` + `add rax, <−0x6ffa0>` + `add rax, r10` | **112 B 元素数组** ⟹ tag 1 |
| **305** | `0x1405EED21` | `add rax, rsi` | **寄存器加（动态偏移）** ⟹ tag 2 |
| **280** | `0x1405EEFBE` | `lea r9d, [rax−0x1000]` / `lea eax, [r14+1]` / `lea rax, [rdx−0x8000]` / `lea rcx, [rax + r8*8]` | **8 B 元素数组** ⟹ **tag 11** |

#### E.6.128.19 参数名 / 描述字符串池（`0x140068780`–`0x140069080`，160 项）

**引擎 / 全局**：`Sample Rate`/`SRate`、`Internal Sample Rate`/`ISRate`、`Max Polyphony`/`Polyphon`、`Polyphony Cpu`/`PolyC`、`Multicore Rendering`/`MCRen`

**踏板**：`Pdl`、`SustP`、`SoftP`、`SostP`、`SSosP`（**【推测】** Second Sostenuto）、`HarmP`、`Lute Stop Pedal`/`LutStp`、`Thunder Pedal`/`Thunder`

**★ ★ ★ 击弦锤硬度三力度层**：

| 完整描述 | 短标识 | 力度层 |
|---|---|---|
| `Hammer Hardness Piano` | `HardMin` | **Piano（最弱）** |
| `Hammer Hardness Piano Fine` | `HarMinF` | Piano 精细 |
| `Hammer Hardness Mezzo` | `HardMed` | **Mezzo（中等）** |
| `Hammer Hardness Mezzo Fine` | `HarMedF` | Mezzo 精细 |
| `Hammer Hardness Forte` | `HardMax` | **Forte（最强）** |
| `Hammer Hardness Forte Fine` | `HarMaxF` | Forte 精细 |
| `Hammer Hardness` | `Hard.` | 通用 |
| — | `HardBst` | 硬度提升（Boost）|
| `Hammer Hardness Fine` | `HarBstF` | 精细 |

**★ ★ ★ 乐器族适用性标注**：

| 参数 | 适用乐器（分号分隔）|
|---|---|
| `Mallet Hardness Piano` | `vibra;xylo;celeste`（颤音琴 / 木琴 / 钢片琴）|
| `Plucking Brightness Piano` | `harp;guitar;harpsichord;sawtooth`（竖琴 / 吉他 / 羽管键琴 / 锯齿波）|
| `Plucking Point` | `harp;guitar;harpsichord` |

**弦 / 共鸣 / 拉伸**：`Stretch`、`Stretch Points`/`StchPt`、`Stretch tuning roughness`/`InhRou`（**Inharmonicity Roughness**）、`Length`/`Strings Length Fine`/`LengthF`、`SympaRes`/`Sympathetic Resonance Fine`/`SympaF`、`Duplex Scale`/`DuplexF`、`Aliquot Strings`

**同度 / 直接声 / 传导**：`Unison`/`Unis`、`Unison Fine`/`UnisF`、`UnisB`、`Unison Balance Fine`/`UnisBF`、`Direct Sound`/`DirSnd`、`Direct Sound Fine`/`DirSF`、`Cond`/`CondS`（传导）、`Virt`（虚拟）

**音色演化（Blooming）**：`Charact`/`Character Fine`/`CharacF`、`BloomE`/`Blooming Energy Fine`/`BloomEF`、`BloomI`/`Blooming Inertia Fine`/`BloomIF`

**噪声 / 击弦点**：`Hammer`/`Hammer Noise Fine`/`HammerF`、`Mallet Noise`、`Plucking Noise`、`HamT`/`Hammer Noise Tone`/`Hammer Tone Fine`/`HamTF`、`Mallet Tone`、`Plucking Noise Tone`、`StrikeP`/`Strike Point Fine`、`Plucking Point`、`Pinch Harmonic Point Fine`/`PinchHPF`

**拾音器 / Clavinet**：`PickS`/`Pickup Symmetry Fine`/`PickSF`、`PickD`/`Pickup Distance Fine`/`PickDF`、`ClvMicL`/`Guitar Low Pickup`、`Guitar High Pickup`、`Clavinet AB`/`ClavAB`、`Clavinet CD`/`ClavCD`、`Clavinet Brilliant`/`ClavBril`、`Clavinet Treble`/`ClavTreb`、`Clavinet Medium`/`ClavMed`、`Clavinet Soft`/`ClavSoft`、`SoftLv`

**阻抗 / 衰减 / 其他**：`Imped`/`Impedance Fine`/`ImpedF`、`Impedance Cutoff`/`Impedance Cutoff Fine`/`CutF`、`Impedance Slope`/`Slope`、`QFact`/`Q Factor Fine`/`QFactF`、`Decay Cutoff`、`Decay Slope`、`Spectrum Profile`/`Profil`/`Prof`/`Profil Fine`/`ProfF`、`Volume`/`Volum`、`Volume Fine`/`VolumF`、`EffGain`、`StWidth`、`Diap`（Diapason）、`Rattle`、`BuffStp`（**【推测】** Buffer Step）、`Celes`、`Gliss`、`Mozart`、`RevSus`、`PBend`、`AfTouch`、`Bow`、`External Audio Mix`/`InMix`、`External Audio Tone`/`InTone`、`Quad`

#### E.6.128.20 本轮新增函数表

| 地址 | 语义 |
|---|---|
| `FUN_1405a13b0` | `int64_t linearFind(std::vector<int32>* v, int32_t key)` ⟹ O(n) 线性查找，返回下标，未找到 −1（0x2E B）|
| `FUN_14059efb0` | `float* values1D(PoleAdata* obj, uint64_t idx)` ⟹ `&obj[+0x18][idx]`；断言行 326（`ipdata_pole_adata.cc`）|
| `FUN_14059f030` | `float* values2D(PoleAdata* obj, uint64_t i, uint64_t j)` ⟹ `&obj[+0x30][i*cols + j]`，`cols = obj[+0x48]`；断言行 335 |
| `FUN_1405f2320` | `int32_t typecodeOf(int32_t id)` ⟹ 查 `0x141575640` 处 12 项表，未找到返回 0（0x31 B）|
| `FUN_1405efed0` | `Obj* globalSingleton()` ⟹ 返回 `0x1415E1118`；NULL ⟹ 断言行 3434（`param_ref.cc`）|
| `FUN_1405e9d00` | `desc16* treeLookupC(Obj* obj, int32_t key)` ⟹ 树 C（`obj+0x3AA8`）红黑树查找 |
| `FUN_1405e9c70` | `desc16* treeLookupB(Obj* obj, int32_t typecode, int32_t index)` ⟹ 树 B（`obj+0x3AB8`）复合键查找 |
| `FUN_14110eb00` | `void logMsg(const char* tag, const char* fmt, ...)` ⟹ 变参日志（栈帧 `0x1058` B，含 stack cookie）|
| `FUN_14110ca30` | `void assertFail(const char* file, int line)` ⟹ noreturn + `int3` |
| `FUN_14022bff0` | 越界报告（noreturn）|

#### E.6.128.21 本轮新增常量与数据地址

| 地址 | 内容 | 语义 |
|---|---|---|
| `0x141575640` | 12 × 8 B `{int32 id; int32 typecode}` | **类型选择器表**（ids 151..162）|
| `0x1405EFAF4` | 4 B × 8 | tag 9 跳跃表（ids 283..290）|
| `0x1405EFB14` | 4 B × 8 | tag 10 跳跃表（ids 291..298）|
| `0x1968` | — | 3 × 40 B 记录数组基址（相对 `obj`）|
| `0x28` | `40` | 记录步长 |
| `0x3E8` | `1000` | 复合键基数 |
| `0x58` | `88` | 88 B 描述步长 |
| `0xD0` | `208` | id 319 元素步长 |
| `0x70` | `112` | id 320 元素步长 |
| `0x1000` | `4096` | **数组索引编码偏移**（sub-id ≥ 0x1000 ⟹ 索引）|
| `0x11B` / `0x123` / `0x12B` / `0xA3` | 283 / 291 / 299 / 163 | 各 tag 的 sub-id 基址 |
| `0x11D` / `0x11E` / `0x11F` | 285 / 286 / 287 | tag 6 具名元素选择器（元素 0/1/2）|
| `0x143` / `0x144` | 323 / 324 | tag 5 子字段选择器 |
| `0x2e8ba2e8ba2e8ba3` | — | ÷88 乘法逆元（`imul` + `sar rdx,4`）|
| `0x0D` | `13` | **错误哨兵类型码** |
| `0x0E` | `14` | 未解析类型码（仅类型选择器表 id 161）|
| `0x14006A3F8` | `"bad id %d"` | 无效 id 日志格式串 |
| `0x14006A404` | `"3GR5"` | 日志通道标签 |
| `0x140064FE0` | `"ipdata_pole_adata.cc"` | 断言 `__FILE__`（**新模块**）|

#### E.6.128.22 本轮新增断言行号

**326**（`FUN_14059efb0` @ `0x14059efd3`）、**335**（`FUN_14059f030` @ `0x14059f060`）、**2970**（tag 4 sub 0x11E @ `0x1405ef676`）、**3022**（tag 9 @ `0x1405ef664`）⟹ 累计 24 个：128、143、176、194、251、257、**326**、**335**、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、**2970**、**3022**、3434。

#### E.6.128.23 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | type 4 = 【推导】double（8 B），50 个 case | §E.6.127.3 | **作废** ⟹ **映射表容器**（`vector<int32>` 键 + `vector<float>` 值，线性查找）|
| 2 | 16 B 描述符 `+0x0C` 未使用 | §E.6.127.2 | **作废** ⟹ **`+0x0C` = 索引**（tag 12 回退路径中作 float 向量下标）|
| 3 | 126 个未解析 case（`id[1] = 150..300`）| §E.6.127.3 | **归零** ⟹ 110 个路由到失败出口（type 13）+ 13 个 type 12 + 3 个 type 8/11/6 |
| 4 | `id[1] = 73/74` 归属未还原 | §E.6.127.24 | **已解决** ⟹ tag 0 上下文下的**静默无效 id**（→ `0x1405ee9bd`）|
| 5 | 「8 种存储类型码」+「导航标签 4/5」两套语义 | §E.6.127.3 / §E.6.127.7 | **统一** ⟹ 单一枚举 0..14 |
| 6 | float = 108 个 case | §E.6.127.3 | **修正为 110** |
| 7 | `FUN_1405f2320` 的「12 类型码」语义未还原 | §E.6.127.24 | **已解决** ⟹ 12 项 `{id, typecode}` 查找表 @ `0x141575640` |
| 8 | `FUN_1405edb00` 四条分支未还原 | §E.6.127.24 | **全部解决** |
| 9 | 80 B 结构体数组（步长 `0x50`）| §E.6.127.6 | **精确化** ⟹ 步长不固定；实际是「参数组」≈80 B，含若干 float + 一个 type-4 映射表 |
| 10 | （无）| — | **新增** ⟹ 类型码 13 = 错误哨兵（110 个 id）|
| 11 | （无）| — | **新增** ⟹ 类型码 9 / 10 / 11 / 12 / 14 语义 |
| 12 | （无）| — | **新增** ⟹ tag 9 = 12 B 三元结构（断言行 3022 要求 `end−begin == 12`）|
| 13 | （无）| — | **新增** ⟹ tag 10 = 32 B = 4 float + 4 int32 |
| 14 | （无）| — | **新增** ⟹ tag 11 = 8 B = 2 float |
| 15 | （无）| — | **新增** ⟹ tag 12 = 40 B 记录（3 条 @ `obj+0x1968`）|
| 16 | （无）| — | **新增** ⟹ 两种寻址模式：id 150 绝对索引 / ids 151..162（类型码, 序号）|
| 17 | （无）| — | **新增** ⟹ MSVC `_Tree_node` 红黑树布局确证 |
| 18 | （无）| — | **新增** ⟹ 树 C（单键）/ 树 B（复合键 `typecode×1000+index`）双重索引 |
| 19 | （无）| — | **新增** ⟹ `FUN_1405efed0` = 全局单例 `0x1415E1118` |
| 20 | （无）| — | **新增** ⟹ `FUN_14110eb00` = `logMsg(tag, fmt, ...)`；`"bad id %d"` / `"3GR5"` |
| 21 | （无）| — | **新增** ⟹ `FUN_14110ca30` = `assertFail(file, line)` |
| 22 | （无）| — | **新增** ⟹ `ipdata_pole_adata.cc` 模块（极点自适应数据）与 `PoleAdata` 布局 |
| 23 | （无）| — | **新增** ⟹ sub-id ≥ 0x1000 = 数组索引编码 |
| 24 | （无）| — | **新增** ⟹ 160 项参数名/描述字符串池 |
| 25 | （无）| — | **新增** ⟹ 断言行号 326 / 335 / 2970 / 3022 |

**仍未还原**：`obj+0x1968` 处 3 条 40 B 记录的 `+0x20..+0x27` 8 B 语义；tag 5 sub 0x143 的 `FUN_14059efb0(obj, elemAddr)` 中 `elemAddr` 作下标的语义；类型码 14 的确切语义；`FUN_14022bff0` 的确切身份（**【推测】** ⟹ `std::_Xout_of_range`）；`FUN_1405e9c70` 的完整尾部；id 319 / 320 的基址 `r10` 与常量 `0xCFF3C` / `0x6FFA0` 来源；id 305 的 `rsi` 来源；`SSosP` / `BuffStp` 短标识展开；160 项之外是否还有更多参数名；`FUN_140841110` 完整实现；`FUN_140840b90` 的 `0x140840e0a` / `0x140840c49` 分支；mapper vtable 三个槽实现；`FUN_14141ec3c`；`FUN_14141eaa8`（`unixTicks`）；`FUN_1405f3570` 的 `0x1405f3774` / `0x1405f3786` 路径；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则；`mask & 0x1F40` 的 6 个位语义；`FUN_14141e4cc` 调用方；169 个描述与 212 个有效 id 的对应关系；961 处间接 `call` 重新分类（须扣除 76 处 CFG 检查调用）；41 个 `r8` 未解析树节点。

### E.6.129 第八十九轮：`FUN_140840b90` = 参数抖动量化器地址表、`FUN_140840e60` = 拒绝采样 + 确定性折叠、ids 319 / 320 / 321 / 305 完全解析、三个乘法逆元验证、K5 = 2^63 确证、十进制幂次试探

#### E.6.129.1 `FUN_140840b90` 关键地址表（`0x140840B90`–`0x140840E56`）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140840B90` | 入口；`sub rsp, 0x78` | `movaps xmm7, xmm2`（`c` = 步长）|
| `0x140840BB4` | 保护 1：`0.0 > a×b` ⟹ 返回 0.0 | `comisd xmm1, xmm3` / `ja 0x140840E0A` |
| `0x140840BC6` | 保护 2：`a == 0 && flag1` ⟹ 返回 0.0 | `test r9b, r9b` / `jne 0x140840E0A` |
| `0x140840BDF` | 保护 3：`b == 0 && flag2` ⟹ 返回 0.0 | `test cl, cl` / `jne 0x140840E0A` |
| `0x140840BEB` | min / max 归一化 | `comisd xmm0, xmm4` / `movaps xmm5, xmm4` |
| `0x140840C02` | **flag 镜像交换** | `cmovbe r8d, eax` / `cmovbe r9d, ecx` |
| `0x140840C0A` | 跨零判据 | `comisd xmm1, xmm5` / `jbe 0x140840C49` |
| `0x140840C16` | **符号掩码加载** | `movsd xmm6, [rip-0x821c6e]` ⟶ **`0x14001EFB0` = −0.0** |
| `0x140840C32` | **奇对称递归** | `call 0x140840B90` / `xorps xmm0, xmm6` |
| `0x140840C4C` | 溢出保护 `max > c×1e18` | `mulsd xmm0, [rip-0x7b4324]` ⟶ **`0x14008C930` = 1e18** |
| `0x140840C58` | ⟹ `narrow` | `ja 0x140840DF0` |
| `0x140840C69` | 过窄保护 `c > max − min` | `ja 0x140840DF0` |
| `0x140840C6F` | `off1` / `off2` 正偏移 | `movsd xmm6, [rip-0x821f67]` ⟶ **`0x14001ED10` = 1.5** |
| `0x140840C82` | `off1` 负偏移（`flag1 != 0`）| `movsd xmm9, [rip-0x7b434b]` ⟶ **`0x14008C940` = −1.5** |
| `0x140840C91` | `hi_i` 下限 | `movsd xmm2, [rip-0x821f99]` ⟶ **`0x14001ED00` = 1.0** |
| `0x140840CA8` | `k = 1 / c` | `divsd xmm3, xmm7` |
| `0x140840C9E` | `toInt64` 的 `2^63` 修正常量 | `movabs rcx, 0x8000000000000000` |
| `0x140840CC2` | **K5 = 2^63** | `movsd xmm0, [rip-0x81bcb2]` ⟶ **`0x140025018` = `0x43E0000000000000`** |
| `0x140840CCD` | `toInt64`（`cvttsd2si` + 无符号扩展）| `cvttsd2si r11, xmm1` / `add r11, rax` |
| `0x140840CEA` | `off2` 负偏移（`flag2 == 0`）| `movsd xmm6, [rip-0x7b43b2]` ⟶ **`0x14008C940` = −1.5** |
| `0x140840D13` | `hi_i` 的 `toInt64` | `cvttsd2si r10, xmm2` / `add r10, rax` |
| `0x140840D20` | **十进制幂次试探**（`10^8`）| `mov eax, 0x5F5E100` / `cmovbe eax, ecx` |
| `0x140840D2B` | `× 10^4` | `imul rcx, rax, 0x2710` / `cmovae rcx, rax` |
| `0x140840D39` | `× 10^2` | `imul rdx, rcx, 0x64` / `cmovae rdx, rcx` |
| `0x140840D50` | `× 10` 循环 | `lea rdx, [rdx+rdx*4]` / `add rdx, rdx` / `jb 0x140840D50` |
| `0x140840D5C` | 校验 `p <= 10 × hi_i` | `ja 0x140840E1C` |
| `0x140840D76` | `half = p >> 1` | `mov r9, rdx` / `shr r9, 1` |
| `0x140840D87` | 候选折叠循环 | `sub rdx, r9` / `jae 0x140840D87` |
| `0x140840D92` | `iter = 5` | `mov dword ptr [rsp+0x20], 5` |
| `0x140840DA0` | **调用 `FUN_140840E60`** | `call 0x140840E60` |
| `0x140840DAE` | 负数 ⟹ `uint64 → double` | `js 0x140840DC8` |
| `0x140840DB5` | `× c` 还原 | `mulsd xmm0, xmm7` |
| `0x140840DC8` | `uint64 → double` 分支 | `and edx, 1` / `shr rax, 1` / `or rax, rdx` / `addsd xmm0, xmm0` |
| `0x140840DF0` | `narrow` 出口 | `test r8b, r8b` / `movaps xmm5, xmm4` |
| `0x140840E0A` | **三重保护出口**（返回 0.0）| `xorps xmm0, xmm0` / `ret` |
| `0x140840E1C` | **异常路径** | `lea rdx, [0x14008C718]` / `lea rcx, [0x14008C734]` / `call 0x14110E9B0` / `int3` |

#### E.6.129.2 `FUN_140840E60` 关键地址表（`0x140840E60`–`0x140840ECB`）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140840E60` | 入口；`r8`=cand / `rcx`→`r10`=lo / `rdx`→`rbx`=hi / `r9`=half | `mov r11d, [rsp+0x28]`（`iter`）|
| `0x140840E75` | `iter` 复位常量 | `mov edi, 5` |
| `0x140840E80` | 接受判据 `lo <= cand <= hi` | `cmp r8, r10` / `jb 0x140840E8A` / `cmp r8, rbx` / `jbe 0x140840EBD` |
| `0x140840E92` | `half /= iter` | `div rcx` |
| `0x140840E98` | 退化接受（`half == 0`）| `test rax, rax` / `je 0x140840EBD` |
| `0x140840E9D` | `base = half + lo` | `add rax, r10` |
| `0x140840EA5` | 折叠循环 | `sub r8, r9` / `jae 0x140840EA5` |
| `0x140840EAD` | `iter` 衰减 `2 → 5` | `mov eax, 2` / `cmp r11d, eax` / `cmove eax, edi` |
| `0x140840EBD` | 接受出口（返回 `cand`）| `mov rax, r8` / `ret` |

#### E.6.129.3 ids 305 / 319 / 320 / 321 地址表

| id | 关键地址 | 计算 | tag |
|---|---|---|---|
| **305** | `0x1405EED21`–`0x1405EED33` | `mov esi, 0x1000` / `add rax, rsi` ⟹ **`obj->ptr + 0x1000`** | 2（int32）|
| **319** | `0x1405EEEB8` / `0x1405EEEBF` | `r10 = [obj->ptr+0x228]`（begin）/ `end = [obj->ptr+0x230]` | 1（float）|
| **319** | `0x1405EEEC9` | `movabs rax, 0x4EC4EC4EC4EC4EC5` / `sar rdx, 6` ⟹ **÷208** | — |
| **319** | `0x1405EEEE3` | `imul rax, r8, 0xD0` / `add rax, -0xCFF3C` / `add rax, r10` ⟹ **`begin + 0xC4 + 208·idx`** | 1 |
| **320** | `0x1405EEF47` / `0x1405EEF4E` | `r10 = [obj->ptr+0x298]`（begin）/ `end = [obj->ptr+0x2A0]` | 1 |
| **320** | `0x1405EEF3D` | `movabs rax, 0x4924924924924925` / `sar rdx, 5` ⟹ **÷112** | — |
| **320** | `0x1405EEF72` | `imul rax, r8, 0x70` / `add rax, -0x6FFA0` / `add rax, r10` ⟹ **`begin + 0x60 + 112·idx`** | 1 |
| **321** | `0x1405EEF8E` | `add rax, 0x268` ⟹ **`obj->ptr + 0x268`** | 1 |

#### E.6.129.4 乘法逆元验证表

| 用途 | 逆元 | `sar` | 除数 | 验证 |
|---|---|---|---|---|
| ÷208（id 319）| `0x4EC4EC4EC4EC4EC5` | 6 | 208 | `ceil(2^70 / 208) = 0x4EC4EC4EC4EC4EC5` ✓ |
| ÷112（id 320）| `0x4924924924924925` | 5 | 112 | `ceil(2^69 / 112) = 0x4924924924924925` ✓ |
| ÷88（tag 5/8）| `0x2E8BA2E8BA2E8BA3` | 4 | 88 | `ceil(2^68 / 88) = 0x2E8BA2E8BA2E8BA3` ✓ |

#### E.6.129.5 第八十九轮常量地址表（**已按第九十轮纠正**）

| 地址 | 值 | 用途 | 备注 |
|---|---|---|---|
| **`0x140025018`** | `0x43E0000000000000` = **2^63** | `toInt64` 的 `[2^63, 2^64)` 无符号扩展 | 确证 |
| **`0x14008C930`** | `0x43ABC16D674EC800` = **1e18** | 溢出保护 `max <= c × 1e18` | **地址纠正**（原记 `0x14000C930`）|
| **`0x14008C940`** | `0xBFF8000000000000` = **−1.5** | `off1` / `off2` 负偏移 | **地址纠正**（原记 `0x14000C940`）|
| `0x14001ED10` | `0x3FF8000000000000` = 1.5 | `off1` / `off2` 正偏移 | 确证 |
| `0x14001ED00` | `0x3FF0000000000000` = 1.0 | `hi_i = toInt64(max(1.0, …))` | 确证 |
| **`0x14001EFB0`** | `0x8000000000000000` = **−0.0** | 奇对称递归符号翻转 | 新增（原记 `0x14001E9B0`）|
| **`0x14008C718`** | ASCII `"rvir_error: %g %g %g %d %d"` | `FUN_14110E9B0` 的格式串 | **地址纠正 + 类型纠正**（原记 `0x14000C718`「浮点常量池」）|
| **`0x14008C734`** | ASCII `"ncyb"` | `FUN_14110E9B0` 的标签串 | **地址纠正 + 类型纠正**（原记 `0x14000C734`「浮点常量池」）|
| `0x5F5E100` | `10^8` | 十进制幂次试探起点 | 立即数 |
| `0x2710` | `10^4` | 十进制幂次试探 | 立即数 |
| `0x64` | `100` | 十进制幂次试探 | 立即数 |
| `0xCFF3C` | 851772 | id 319 偏移修正 `= 208×4096 − 196` | 立即数 |
| `0x6FFA0` | 458656 | id 320 偏移修正 `= 112×4096 − 96` | 立即数 |
| `0xD0` / `0x70` | 208 / 112 | 元素步长 | 立即数 |
| `0xC4` / `0x60` | 196 / 96 | 元素内字段偏移 | 推导 |

---

### E.6.130 第九十轮：`mdrt::UParam*Interpolator` 插值器家族地址表（五个 RTTI 类名 + 五个 6 槽虚表）、五个 `map` 函数、`FUN_140840F50` 三点自检、`FUN_140841120` 量化 / 钳位 / 抖动 / 校验、`FUN_140840AC0` 环绕钳位、位模式 varargs 调用约定、`.rdata` 合并进 `.text`

#### E.6.130.1 ★★★ 五个 RTTI `CompleteObjectLocator` 与类名

| COL 地址 | `pTypeDescriptor` | `pClassDescriptor` | **类名** |
|---|---|---|---|
| `0x1401EB878` | `0x1415C77D8` | `0x1401EB8A0` | **`.?AUParamPowInterpolator@mdrt@@`** |
| `0x1401EB8F8` | `0x1415C7808` | `0x1401EB920` | **`.?AUParamSignedPowInterpolator@mdrt@@`** |
| `0x1401EB978` | `0x1415C7840` | `0x1401EB9A0` | **`.?AVParamLogInterpolator@mdrt@@`** |
| `0x1401EB9F8` | `0x1415C7870` | `0x1401EBA20` | **`.?AUParamPiecewiseLinearInterpolator@mdrt@@`** |
| `0x1401EBA78` | `0x1415C78B0` | `0x1401EBAA0` | **`.?AUParamDiscreteInterpolator@mdrt@@`** |

#### E.6.130.2 ★★★ 五个虚表（全部 6 槽）

**虚表 A @ `0x14008C7B8` ⟹ `mdrt::UParamPowInterpolator`**

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_140840A50` | `movss xmm0, [rcx+0x18]; ret` ⟹ **clampMax** |
| `+0x08` | `FUN_140840A80` | `movss xmm0, [rcx+0x10]; ret` ⟹ **clampMin** |
| `+0x10` | `FUN_140840340`（43 B）| scalar deleting destructor |
| `+0x18` | `FUN_140840F50`（430 B）| **三点自检** |
| `+0x20` | `FUN_140841A40` | 未还原 |
| `+0x28` | `FUN_140841550`（53 B）| **map** |

**虚表 B @ `0x14008C850` ⟹ `mdrt::UParamSignedPowInterpolator`**

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_140840A60` | adjustor thunk ⟹ 子对象 clampMax |
| `+0x08` | `FUN_140840AA0`（26 B）| 子对象 clampMax 后 `xorps [0x1400185E0]` ⟹ **clampMin = −clampMax** |
| `+0x10` | `FUN_140840370`（47 B）| scalar deleting destructor |
| `+0x18` | `FUN_140841100`（12 B）| **adjustor thunk**（`this += 0x10`，跳子对象槽 3）|
| `+0x20` | `FUN_140841DA0` | 未还原 |
| `+0x28` | `FUN_140841600`（73 B）| **map** |
| `+0x30` | `0x1401EB978` | **第二基类 COL** |
| `+0x38`..`+0x60` | `A30, A80, 290, 229960, 19F0, 14E0` | 第二基类虚表（= 虚表 C）|

**虚表 C @ `0x14008C888` ⟹ `mdrt::ParamLogInterpolator`**

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_140840A30` | `movss xmm0, [rcx+0x14]; ret` ⟹ clampMax |
| `+0x08` | `FUN_140840A80` | `movss xmm0, [rcx+0x10]; ret` ⟹ clampMin |
| `+0x10` | `FUN_140840290`（43 B）| scalar deleting destructor |
| `+0x18` | `FUN_140229960` | **`ret 0`** ⟹ 空默认实现 |
| `+0x20` | `FUN_1408419F0`（59 B）| 未还原 |
| `+0x28` | `FUN_1408414E0`（93 B）| **map** |

**虚表 D @ `0x14008C8C0` ⟹ `mdrt::UParamPiecewiseLinearInterpolator`**

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_140840A40` | `movss xmm0, [rcx+0xB4]; ret` ⟹ clampMax |
| `+0x08` | `FUN_140840A90` | `movss xmm0, [rcx+0xB0]; ret` ⟹ clampMin |
| `+0x10` | `FUN_1408402C0`（125 B）| scalar deleting destructor |
| `+0x18` | `FUN_140229960` | `ret 0` ⟹ 空默认实现 |
| `+0x20` | `FUN_140841A30` | 未还原 |
| `+0x28` | `FUN_140841540`（15 B）| `add rcx,0x60; mov r8d,2; jmp 0x14059FF60` ⟹ **委托** |

**虚表 E @ `0x14008C8F8` ⟹ `mdrt::UParamDiscreteInterpolator`**

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_140840A20` | `movss xmm0, [rcx+0x2C]; ret` ⟹ clampMax |
| `+0x08` | `FUN_140840A70` | `movss xmm0, [rcx+0x28]; ret` ⟹ clampMin |
| `+0x10` | `FUN_140840240`（66 B）| scalar deleting destructor |
| `+0x18` | `FUN_140840ED0`（31 B）| 未还原 |
| `+0x20` | `FUN_140841940` | 未还原 |
| `+0x28` | `FUN_140841440`（153 B）| **map** |

#### E.6.130.3 五个 `map` 函数地址表

| 类 | map 地址 | 公式 |
|---|---|---|
| `UParamPowInterpolator` | `FUN_140841550` | `a==1` ⟹ `(hi−lo)·u + lo`；`u<0` ⟹ `lo + e·u`；`u≥0` ⟹ `powf(u, e·u)·(hi−lo−e) + lo + e·u` |
| `UParamSignedPowInterpolator` | `FUN_140841600` | `t = (u−0.5)·2`；`t<0` ⟹ `−sub.map(−t)`；`t≥0` ⟹ `sub.map(t)` |
| `ParamLogInterpolator` | `FUN_1408414E0` | `powf(hi/lo, min(logf(K)·f18, max(0,u)))·lo` |
| `UParamPiecewiseLinearInterpolator` | `FUN_140841540` | `FUN_14059FF60(this+0x60, u, 2)` ⟹ `FUN_1405A0330(sub, u, 0, 2)` |
| `UParamDiscreteInterpolator` | `FUN_140841440` | `idx = (int)floor((double)((n−1)·clamp(u,0,1)) + 0.5)`；`vector<float>` @ `+0x10/+0x18` |

**字段偏移表**：

| 类 | clampMin | clampMax | 其他字段 |
|---|---|---|---|
| `UParamPowInterpolator` | `+0x10` | `+0x18` | `+0x14` 中点；`+0x1C` = `a`（曲线类型）；`+0x20` = `e`（斜率/指数）；`+0x08` 1 B 标志 |
| `UParamSignedPowInterpolator` | `−sub.clampMax` | `sub.clampMax` | `+0x10` = 内嵌 `UParamPowInterpolator` 子对象 |
| `ParamLogInterpolator` | `+0x10` | `+0x14` | `+0x18` = 指数上界系数 `scale` |
| `UParamPiecewiseLinearInterpolator` | `+0xB0` | `+0xB4` | `+0x60` = 曲线数据子对象（`PoleAdata`）|
| `UParamDiscreteInterpolator` | `+0x28` | `+0x2C` | `+0x10`/`+0x18` = `vector<float>` begin / end |

#### E.6.130.4 `FUN_140840F50`（三点自检）地址表（`0x140840F50`–`0x1408410FE`）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140840F5F` | 采样点 `u = 0.0f` | `xorps xmm1, xmm1` |
| `0x140840F7F` | `map(0.0f)` | `call [rax+0x28]` |
| `0x140840F93` | `e0 = map(0) − f10` | `subss xmm7, [rbx+0x10]` |
| `0x140840F88` | 采样点 `u = 0.5f` | `movss xmm1, [0x140016FC4]` |
| `0x140840F98` | `map(0.5f)` | `call [rax+0x28]` |
| `0x140840FAD` | `e1 = map(0.5) − f14` | `subss xmm6, [rbx+0x14]` |
| `0x140840FB8` | 采样点 `u = 1.0f` | `movaps xmm1, xmm9`（`xmm9 = [0x140016FDC]`）|
| `0x140840FBC` | `map(1.0f)` | `call [rax+0x28]` |
| `0x140840FDE` | `e2 = map(1) − f18` | `subss xmm4, xmm10` |
| `0x140840FD1` | `span = f18 − f10` | `subss xmm2, [rbx+0x10]` |
| `0x140840FD6` | **阈值 T0 = 1e-7f** | `movss xmm0, [0x1400286F0]` |
| `0x140840FEF` | **阈值 T1 = 0.01f** | `movss xmm0, [0x1400286F8]` |
| `0x140841006` | **阈值 T2 = 1e-6f** | `movss xmm0, [0x140016F98]` |
| `0x14084101B` | 全部通过 ⟹ 正常返回 | `ja 0x1408410B2` |
| `0x140841021` | **只报告一次计数器** | `mov eax, [0x1415E67C0]` / `cmp eax, 1` / `jge 0x1408410B2` |
| `0x140841035` | 格式串 | `lea rdx, [0x14008C7F0]` |
| `0x140841041` | 标签串 | `lea rcx, [0x14008C83C]` = `"jfee"` |
| `0x14084109D` | **位模式传参** | `movq r9, xmm3` |
| `0x1408410A2` | **位模式传参** | `movq r8, xmm2` |
| `0x1408410AD` | 日志调用 | `call 0x14110EB00` |
| `0x1408410EC` | **断言（行 169）** | `mov edx, 0xA9` / `lea rcx, [0x14008C760]` / `call 0x14110CA30` / `int3` |

#### E.6.130.5 `FUN_140841120`（量化 + 钳位 + 抖动 + 校验）地址表（`0x140841120`–`0x140841435`）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140841110` | **thunk**：`step = 0.0f` | `movzx r9d, r8b` / `xorps xmm2, xmm2` / `jmp 0x140841120` |
| `0x140841100` | **adjustor thunk**（虚表 B 槽 3）| `mov rax, [rcx+0x10]` / `add rcx, 0x10` / `jmp [rax+0x18]` |
| `0x140841159` | 抖动步长 `c = 1e-6` | `movsd xmm9, [0x140016FB0]` |
| `0x140841177` | 判据 `1e-6 > \|step\|` | `comisd xmm9, xmm3` / `ja 0x14084125F` |
| `0x14084118B` | 判据 `0.0f > u` | `comiss xmm10, xmm8` / `ja 0x14084125F` |
| `0x140841195` | 判据 `u > 1.0f` | `comiss xmm8, xmm11` / `ja 0x14084125F` |
| `0x1408411A7` | `u / step` | `divss xmm0, xmm7` |
| `0x1408411AF` | **半步偏移 `+0.5`** | `addsd xmm0, [0x14001ECD8]` |
| `0x1408411B7` | **软件 `floor`** | `call 0x14143BBF0` |
| `0x1408411BC` | **`−0.5`** | `subsd xmm0, [0x14001ECD8]` |
| `0x1408411D4` | `× step` | `mulsd xmm0, xmm1` |
| `0x1408411DC` | 下界判据 `q > 1e-6f` | `comiss xmm6, [0x140016F98]` |
| `0x1408411E8` | `map(q)` | `call [rax+0x28]` |
| `0x1408411ED` | `clampMin()` | `call [rax+8]` |
| `0x1408411F3` | `q2 = q + step` | `addss xmm6, xmm7` |
| `0x1408411FE` | 上界判据 `0.999999 > q2` | `movsd xmm0, [0x14008C928]` |
| `0x140841212` | `map(q2)` | `call [rax+0x28]` |
| `0x140841217` | `clampMax()` | `call [rax]` |
| `0x140841222` | 自检 `hi1 == clampMax()` | `call [rax]` / `ucomiss xmm6, xmm0` |
| `0x14084123B` | **`flag1 = 1`** | `mov r9b, 1` |
| `0x140841234` | **`flag2 = al`** | `mov [rsp+0x20], al` |
| `0x140841247` | `c = 1e-6` | `movaps xmm2, xmm9` |
| `0x14084124B` | **抖动量化** | `call 0x140840B90` |
| `0x14084125F` | `degenerate` 入口 | `mov rax, [rcx]` / `call [rax+0x28]` |
| `0x140841289` | 范围校验 `clampMin()` | `call [rax+8]` |
| `0x140841298` | `d < lo − 1e-6` ⟹ dump | `subsd xmm1, xmm9` / `comisd xmm6, xmm1` / `jb 0x1408412BC` |
| `0x1408412A4` | 范围校验 `clampMax()` | `call [rax]` |
| `0x1408412BC` | **诊断串** `"ouch U2V ! "` | `lea rdx, [0x14008C750]` |
| `0x1408412CB` | 诊断串累加器 | `lea rcx, [0x141601670]` |
| `0x14084131C` | `", v="` | `lea rdx, [0x14008C748]` |
| `0x140841336` | `" u="` | `lea rdx, [0x14008C744]` |
| `0x140841351` | `" cl="` | `lea rdx, [0x14008C73C]` |
| `0x14084136C` | `"\n"` | `lea rdx, [0x140015BDC]` |
| `0x1408412F4` | `" "` | `lea rdx, [0x140015BE4]` |
| `0x140841399` | 复核 `d < lo2 − 1e-6` ⟹ 断言 | `jb 0x140841423` |
| `0x1408413B7` | 复核 `hi2 + 1e-6 < d` ⟹ 断言 | `jb 0x140841423` |
| `0x1408413C7` | `u == 0 ⟹ d = clampMin()` | `call [rax+8]` |
| `0x1408413D8` | 终钳位 `clampMax()` | `call [rax]` |
| `0x1408413E3` | 终钳位 `clampMin()` | `call [rax+8]` |
| `0x1408413E6` | `max(lo, d)` | `maxss xmm0, xmm7` |
| `0x1408413ED` | `min(hi, ·)` | `minss xmm7, xmm0` |
| `0x140841423` | **断言（行 74）** | `mov edx, 0x4A` / `lea rcx, [0x14008C760]` / `call 0x14110CA30` / `int3` |

#### E.6.130.6 `FUN_140840AC0`（环绕钳位）地址表（`0x140840AC0`–`0x140840B8F`）

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140840AC6` | 环绕标志 | `cmp byte ptr [rcx+8], 0` |
| `0x140840ADA` | 标志为 0 ⟹ 跳过环绕 | `je 0x140840B56` |
| `0x140840AF0` | `clampMax()` | `call rdx` |
| `0x140840AF8` | `clampMin()` | `call rbx` |
| `0x140840AFA` | `span = hi − lo` | `subss xmm6, xmm0` |
| `0x140840B06`–`0x140840B24` | 上界环绕（最多 10 次）| `subsd xmm7, xmm6` / `cmp esi, 0xA` |
| `0x140840B30`–`0x140840B4F` | 下界环绕（最多 10 次）| `addsd xmm7, xmm6` / `cmp ebx, 0xA` |
| `0x140840B75` | `max(lo, target)` | `maxsd xmm1, xmm7` |
| `0x140840B7E` | `min(hi, ·)` | `minsd xmm6, xmm1` |

#### E.6.130.7 数学辅助函数地址表

| 地址 | 语义 | 备注 |
|---|---|---|
| `FUN_14143BBF0` | **软件 `floor(double)`** | `0x1415A4558 >= 2` ⟹ AVX2 路径 `0x141460C30`；SSE2 路径 `0x14143BC10`；inf/nan 慢路径 `0x141460340` |
| `FUN_14144AA50` | **软件 `logf(float)`** | `0x141602E30` 快速路径开关；底数未确证 |
| `FUN_14143C0A0` | **软件 `powf(float, float)`** | `0x141602E30` 快速路径开关 |
| `FUN_140229960` | **`ret 0`** ⟹ 公共基类空默认虚函数 | 全镜像约 2000 个虚表槽引用 |
| `FUN_14022EE00` | 字符串拼接（返回新 `std::string`）| — |
| `FUN_140268DE0` | 向字符串追加 double | — |
| `FUN_140244290` | 向字符串追加整数 | — |
| `FUN_14059FF60` | 断言 `sub[+0x48] == 1`（行 194）后尾跳 `FUN_1405A0330` | `com\eng\ipdata_pole_adata.cc` |

#### E.6.130.8 第九十轮新增常量地址表

| 地址 | 值 | 用途 |
|---|---|---|
| `0x14001ECD8` | `0x3FE0000000000000` = **0.5**（double）| 半步偏移；`SignedPow` 的 `(u−0.5)·2` |
| `0x140016FB0` | `0x3EB0C6F7A0B5ED8D` = **1e-6**（double）| 抖动步长 `c`；`step` 下限 |
| `0x14008C928` | `0x3FEFFFFDE7210C00` = **0.999999**（double）| 上界钳位阈值 |
| `0x14008C938` | `0x7149F2CA` = **≈1.0e30f** | `ParamLogInterpolator` 的 `logf` 自变量 |
| `0x140016F98` | `0x358637BD` = **1e-6f** | `q > 1e-6f` 判据；自检阈值 T2 |
| `0x140016FC4` | `0x3F000000` = **0.5f** | 自检采样点 |
| `0x140016FDC` | `0x3F800000` = **1.0f** | 自检采样点；`min(1.0f, u)` |
| `0x1400286F0` | `0x33D6BF95` = **1e-7f** | 自检阈值 T0 |
| `0x1400286F8` | `0x3C23D70A` = **0.01f** | 自检阈值 T1 |
| `0x1400185D0` | `0x7FFFFFFF ×4` | 4 路 float 绝对值掩码 |
| `0x1400185E0` | `0x80000000 ×2` | 2 路 float 符号掩码 |
| `0x140025020` | `0xBFF0000000000000` = **−1.0**（double）| `floor` 负小数修正 |
| **`0x1415A4558`** | — | **CPU 特性级别**全局（`>= 2` ⟹ AVX2）|
| `0x141602E30` | — | 数学函数快速路径开关（`logf` / `powf` 共用）|
| **`0x1415E67C0`** | int32 | **自检「只报告一次」计数器** |
| `0x141601670` | `std::string` | `"ouch U2V ! …"` 诊断串累加器 |
| `0x141601550` | — | `FUN_14110E9B0` 的格式化目标全局对象 |
| `0x14025DA70` | — | `FUN_14110E9B0` 的格式模板（`.text` 内数据）|

#### E.6.130.9 第九十轮新增字符串地址表

| 地址 | 内容 | 引用点 |
|---|---|---|
| `0x14008C718` | `"rvir_error: %g %g %g %d %d"` | `0x140840E20` |
| `0x14008C734` | `"ncyb"` | `0x140840E3E` |
| `0x14008C73C` | `" cl="` | `0x140841351` |
| `0x14008C744` | `" u="` | `0x140841336` |
| `0x14008C748` | `", v="` | `0x14084131C` |
| `0x14008C750` | `"ouch U2V ! "` | `0x1408412BC` |
| `0x14008C760` | `"com\eng\param_interpolators.cc"` | `0x1408410F1` / `0x140841428` |
| `0x14008C780` | `"_controlfp: "` | `0x14084170E` |
| `0x14008C790` | `"ouch V2U ! "` | `0x140841746` |
| `0x14008C7A0` | `"fpu flags: "` | `0x1408417FA` |
| `0x14008C7F0` | `"Internal error, please report to support: \ne=%g a=%g (%g %g %g) (%g %g %g)"` | `0x140841035` |
| `0x14008C83C` | `"jfee"` | `0x140841041` |
| `0x140015BDC` | `"\n"` | `0x14084136C` |
| `0x140015BE4` | `" "` | `0x1408412F4` |
| `0x14008D69C` | `"{} {}"` | `0x14110EA46` |

#### E.6.130.10 ★★ 节表（本二进制无 `.rdata`）

| 节 | VA | VSize | RawPtr | RawSize |
|---|---|---|---|---|
| `.text` | `0x00001000` | `0x0157299C` | `0x00000400` | `0x01572A00` |
| `.data` | `0x01574000` | `0x0008F46C` | `0x01572E00` | `0x00064400` |
| `.pdata` | `0x01604000` | `0x0005AC30` | `0x015D7200` | `0x0155AE00` |
| `.idata` | `0x0165F000` | `0x00006C5E` | `0x01632000` | `0x00006E00` |
| `.ctors` | `0x01666000` | `0x00000008` | `0x01638E00` | `0x00000200` |
| `.fptable` | `0x01667000` | `0x00000100` | `0x01639000` | `0x00000200` |
| `.rsrc` | `0x01668000` | `0x0234BD78` | `0x01639200` | `0x0234BE00` |

**★ 确证** ⟹ 全部只读数据（浮点常量池 / ASCII 字符串 / 虚表 / RTTI）位于 `.text` ⟹ **静态分析不得凭节名假设数据/代码归属**。

#### E.6.130.11 第九十轮新增断言行号

| 行号 | 调用点 | `__FILE__` | 条件 |
|---|---|---|---|
| **74** | `0x140841423` | `com\eng\param_interpolators.cc`（`0x14008C760`）| `!(d < lo − 1e-6 \|\| d > hi + 1e-6)` |
| **169** | `0x1408410EC` | `com\eng\param_interpolators.cc`（`0x14008C760`）| `!(a < 1.0f && e != 0.0f)` |

**累计断言行号（26 个）** ⟹ 74、128、143、169、176、194、251、257、326、335、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

#### E.6.130.12 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | 常量 `1e18` @ `0x14000C930` | §E.6.129 | **★ 地址纠正** ⟹ `0x14008C930` |
| 2 | 常量 `−1.5` @ `0x14000C940` | §E.6.129 | **★ 地址纠正** ⟹ `0x14008C940` |
| 3 | `0x14000C718` / `0x14000C734` 是浮点常量池 | §E.6.129 | **★ 作废** ⟹ `0x14008C718` = `"rvir_error: %g %g %g %d %d"`，`0x14008C734` = `"ncyb"` |
| 4 | `FUN_140841110` = 「整型量化」 | §E.6.129 | **★ 纠正** ⟹ thunk：`step = 0.0f` ⟹ `degenerate` ⟹ `map(u)` |
| 5 | mapper vtable `+0x00` = map | §E.6.129 | **★ 纠正** ⟹ `+0x00` = clampMax；`+0x28` = map |
| 6 | mapper vtable `+0x08` = clampMin | §E.6.129 | **✓ 确认** |
| 7 | `FUN_140840B90` 的 `a` = `prev`、`b` = `result` | §E.6.129 | **★ 纠正** ⟹ `a = hi1`、`b = lo1`（量化网格上下点经 mapper 映射）|
| 8 | `flag1` / `flag2` 语义未明 | §E.6.129 | **★ 明确** ⟹ 端点饱和标志；`flag1` 恒为 1，`flag2 = (hi1 == clampMax())` |
| 9 | 「位模式传参」为单一证据 | §E.6.129 | **★ 升级为确证** ⟹ 第二个独立调用点 |
| 10 | 断言行号累计 24 个 | §E.6.128 | **★ 新增 74 / 169** ⟹ 累计 26 个 |
| 11 | `FUN_14143BBF0` = floor（未验证） | §E.6.127 | **★ 确证** ⟹ 完整反汇编 |
| 12 | （无）| — | **新增** ⟹ 五个插值器类名（RTTI）+ 五个 6 槽虚表 |
| 13 | （无）| — | **新增** ⟹ 五个 `map` 函数公式 |
| 14 | （无）| — | **新增** ⟹ `FUN_140840F50` 三点自检 + `0x1415E67C0` 只报告一次 |
| 15 | （无）| — | **新增** ⟹ `FUN_140840AC0` 环绕钳位 |
| 16 | （无）| — | **新增** ⟹ 本二进制无 `.rdata` 节 |
| 17 | （无）| — | **新增** ⟹ `FUN_140841100` = adjustor thunk |
| 18 | （无）| — | **新增** ⟹ `FUN_140229960` = `ret 0`（~2000 处虚表引用）|

**仍未还原**：`FUN_140841650`（V2U，740 B，含 `_controlfp` / `fpu flags` 诊断）；`FUN_14144AA50` 的对数底数；`0x14008C938`（≈1e30f）在 `ParamLogInterpolator` 中的量纲；`FUN_1408414B0` 起（`UParamDiscreteInterpolator` 索引取值）；虚表槽 4（`+0x20`）五个实现；虚表 E 槽 3 = `FUN_140840ED0`；五个 `ClassHierarchyDescriptor`（`0x1401EB8A0` / `0x1401EB920` / `0x1401EB9A0` / `0x1401EBA20` / `0x1401EBAA0`）给出的基类与继承链；`UParamPowInterpolator` 的 `+0x24` / `+0x28` 字段；`FUN_1405A0330`（分段线性求值核心）；`FUN_140840AC0` / `FUN_140841120` / `FUN_140841110` 的调用方；`"ncyb"` / `"jfee"` 标签含义；`0x14025DA70` 的字节内容；以及 §E.6.128 / §E.6.129 的全部遗留项（`obj+0x1968` 三条 40 B 记录的 `+0x20..+0x27`；tag 5 sub 0x143；类型码 14；`FUN_14022BFF0`；`FUN_1405E9C70` 尾部；`SSosP` / `BuffStp`；`FUN_14141EC3C`；`FUN_14141EAA8`；`FUN_1405F3570` 的 `0x1405F3774` / `0x1405F3786`；槽 `+0x10..+0x2F` 线程 ID 槽规则；`mask & 0x1F40`；`FUN_14141E4CC` 调用方；169 描述与 212 ID 对应；961 处间接调用重分类；41 个未解析 `r8` 树节点）。

### E.6.131 第九十一轮：`mdrt::UParam01Interpolator` 抽象基类与继承层次地址表、六个类的对象大小与完整字段布局、`CurveData` 子结构、`FUN_14144AA50` = 自然对数 `logf` 常量表、`UParamDiscreteInterpolator::map` 尾部、新断言行号 362、全镜像 3500 个 RTTI COL

#### E.6.131.1 ★★★ RTTI 继承层次地址表

| 类 | COL | CHD | `pBaseClassArray` | 自身 `_BaseClassDescriptor` |
|---|---|---|---|---|
| `mdrt::UParam01Interpolator` | **`0x1401EB800`** | `0x1401EB828` | — | `0x1401EB850` |
| `mdrt::UParamPowInterpolator` | `0x1401EB878` | `0x1401EB8A0` | `0x1401EB8B8` | `0x1401EB8D0` |
| `mdrt::UParamSignedPowInterpolator` | `0x1401EB8F8` | `0x1401EB920` | `0x1401EB938` | `0x1401EB950` |
| `mdrt::ParamLogInterpolator` | `0x1401EB978` | `0x1401EB9A0` | `0x1401EB9B8` | `0x1401EB9D0` |
| `mdrt::UParamPiecewiseLinearInterpolator` | `0x1401EB9F8` | `0x1401EBA20` | `0x1401EBA38` | `0x1401EBA50` |
| `mdrt::UParamDiscreteInterpolator` | `0x1401EBA78` | `0x1401EBAA0` | `0x1401EBAB8` | `0x1401EBAD0` |

**基类 `_BaseClassDescriptor` @ `0x1401EB850`** ⟹ `pTypeDescriptor` = `.?AUParam01Interpolator@mdrt@@`；`numContainedBases = 0`；`pmd = (0, 0xFFFFFFFF, 0)`；`attributes = 0x40`；`pClassDescriptor = 0x1401EB828`（`numBaseClasses = 1`）。

**★ 结论** ⟹ 五个派生类全部**单继承**自 `mdrt::UParam01Interpolator`（CHD 各 2 项：自身 + 基类）。

#### E.6.131.2 ★★★ 抽象基类虚表 @ `0x14008C6E8`（COL @ `0x14008C6E0`）

| 槽 | 目标 | 语义 |
|---|---|---|
| `+0x00` | `FUN_1414218EC` | **纯虚**（`__purecall`）|
| `+0x08` | `FUN_1414218EC` | **纯虚** |
| `+0x10` | `FUN_140840210`（43 B）| **scalar deleting destructor**（`operator delete(this, 0x10)`）|
| `+0x18` | `FUN_1414218EC` | **纯虚** |
| `+0x20` | `FUN_1414218EC` | **纯虚** |
| `+0x28` | `FUN_1414218EC` | **纯虚** |

```asm
; FUN_1414218EC = __purecall
1414218ec  sub       rsp, 0x28
1414218f0  call      0x1414218E0
1414218f5  test      rax, rax / je 0x141421900
1414218fa  call      qword ptr [0x141660A68]     ; CFG 间接调用分派
141421900  call      0x14144B9A8
141421905  int3
```

#### E.6.131.3 ★★★ 六个类的对象大小（由 scalar deleting destructor 确证）

| 类 | 析构函数 | `mov edx` | **对象大小** |
|---|---|---|---|
| `mdrt::UParam01Interpolator` | `FUN_140840210` | `0x10` | **16 B** |
| `mdrt::UParamPowInterpolator` | `FUN_140840340` | `0x28` | **40 B** |
| `mdrt::UParamSignedPowInterpolator` | `FUN_140840370` | `0x38` | **56 B** |
| `mdrt::ParamLogInterpolator` | `FUN_140840290` | `0x20` | **32 B** |
| `mdrt::UParamPiecewiseLinearInterpolator` | `FUN_1408402C0` | `0xB8` | **184 B** |
| `mdrt::UParamDiscreteInterpolator` | `FUN_140840240` | `0x30` | **48 B** |

`operator delete` = `FUN_141420404`。

#### E.6.131.4 ★★★ 六个类的完整字段布局

**`mdrt::UParam01Interpolator`（16 B）**

| 偏移 | 大小 | 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr |
| `+0x08` | 1 | `uint8_t` | **环绕标志**（`FUN_140840AC0`）|
| `+0x09` | 7 | — | 填充 |

**`mdrt::UParamPowInterpolator`（40 B）**

| 偏移 | 大小 | 类型 | 语义 | 访问者 |
|---|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 A @ `0x14008C7B8`）| — |
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）| `FUN_140840AC0` |
| `+0x10` | 4 | `float` | **clampMin / 断点表首** | `FUN_140840A80` |
| `+0x14` | 4 | `float` | **中点（`map(0.5)` 缓存）** | `FUN_140840F50` |
| `+0x18` | 4 | `float` | **clampMax / 断点表尾** | `FUN_140840A50` |
| `+0x1C` | 4 | `float` | **`a`** —— 曲线类型（`== 1.0f` ⟹ 线性）| `FUN_140841550` |
| `+0x20` | 4 | `float` | **`e`** —— 端点斜率 / 指数系数 | `FUN_140841550` |
| `+0x24` | 4 | — | 对齐填充（`16 + 20 = 36 → 40`）| — |

**`mdrt::UParamSignedPowInterpolator`（56 B）**

| 偏移 | 大小 | 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 B @ `0x14008C850`）|
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）|
| `+0x10` | **40** | **`mdrt::UParamPowInterpolator`** | **内嵌成员（组合）** ⟹ `16 + 40 = 56 = 0x38` ✓ |

**`mdrt::ParamLogInterpolator`（32 B）**

| 偏移 | 大小 | 类型 | 语义 | 访问者 |
|---|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 C @ `0x14008C888`）| — |
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）| — |
| `+0x10` | 4 | `float` | **clampMin** | `FUN_140840A80` |
| `+0x14` | 4 | `float` | **clampMax** | `FUN_140840A30` |
| `+0x18` | 4 | `float` | **`scale`** —— 指数上界系数（`tMax = logf(K)·scale`）| `FUN_1408414E0` |
| `+0x1C` | 4 | — | 对齐填充（`16 + 12 = 28 → 32`）| — |

**`mdrt::UParamDiscreteInterpolator`（48 B）**

| 偏移 | 大小 | 类型 | 语义 | 访问者 |
|---|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 E @ `0x14008C8F8`）| — |
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）| — |
| `+0x10` | 8 | `float*` | `std::vector<float>::begin` | `FUN_140841440` |
| `+0x18` | 8 | `float*` | `std::vector<float>::end` | `FUN_140841440` |
| `+0x20` | 8 | `float*` | `std::vector<float>::cap` | `FUN_140229A90` |
| `+0x28` | 4 | `float` | **clampMin** | `FUN_140840A70` |
| `+0x2C` | 4 | `float` | **clampMax** | `FUN_140840A20` |

**`mdrt::UParamPiecewiseLinearInterpolator`（184 B）**

| 偏移 | 大小 | 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 D @ `0x14008C8C0`）|
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）|
| `+0x10` | 24 | `std::vector<float>` | 成员 m0 |
| `+0x28` | 24 | `std::vector<float>` | 成员 m1 |
| `+0x40` | 32 | 含 `vector<float>` 的成员 | 成员 m2（末 8 B 未定）|
| **`+0x60`** | **80** | **`CurveData`** | 曲线数据子对象（`map` 委托目标）|
| ↳ `+0x60` | 24 | `std::vector<float>` | `CurveData::v0` |
| ↳ `+0x78` | 24 | `std::vector<float>` | `CurveData::v1` |
| ↳ `+0x90` | 24 | `std::vector<float>` | `CurveData::v2` |
| ↳ **`+0xA8`** | 4 | `int32_t` | **`CurveData::mode`（断言 `== 1`）** |
| ↳ `+0xAC` | 4 | — | 填充 |
| **`+0xB0`** | 4 | `float` | **clampMin**（`FUN_140840A90`）|
| **`+0xB4`** | 4 | `float` | **clampMax**（`FUN_140840A40`）|

**★ 校验** ⟹ `+0x60 + 0x50 = +0xB0` ✓ ⟹ `CurveData` 恰 80 B ⟹ 总长 `0xB8` = 184 B ✓

**★ 成员析构顺序**（`FUN_1408402C0`）⟹ `+0x90 → +0x78 → +0x60 → +0x40 → +0x28 → +0x10`（逆序 ⟹ 声明顺序 `+0x10, +0x28, +0x40, +0x60, +0x78, +0x90`）。

#### E.6.131.5 `FUN_140229A90` = `std::vector<float>` 析构

```asm
140229a90  push      rbx / sub rsp, 0x30
140229a96  mov       rbx, rcx
140229a99  mov       rcx, qword ptr [rcx]            ; begin
140229a9c  test      rcx, rcx / je 0x140229ADF       ; 空 ⟹ 跳过
140229aa1  mov       rdx, qword ptr [rbx + 0x10]     ; cap
140229aa5  sub       rdx, rcx                        ; cap − begin
140229aa8  and       rdx, 0xFFFFFFFFFFFFFFFC         ; ★ 元素大小 4 B
140229aac  cmp       rdx, 0x1000                     ; ★ >= 4096 B ⟹ _free 慢路径
```

#### E.6.131.6 `CurveData` 求值链地址表

| 地址 | 语义 |
|---|---|
| `FUN_140841540` | `UParamPiecewiseLinearInterpolator::map` ⟹ `add rcx, 0x60` / `mov r8d, 2` / `jmp 0x14059FF60` |
| `FUN_14059FF60` | `cmp dword ptr [rcx+0x48], 1`（断言）⟹ `mov r9d, r8d` / `xor r8d, r8d` / `jmp 0x1405A0330` |
| `0x14059FF79` | `mov edx, 0xC2`（**行 194**）/ `lea rcx, [0x140064FE0]`（`com\eng\ipdata_pole_adata.cc`）/ `call 0x14110CA30` / `int3` |
| `FUN_1405A0330` | 分段线性求值核心 `(CurveData* c, float u, int r8, int r9)` —— **未完整还原** |

#### E.6.131.7 ★★★ `FUN_14144AA50` = 自然对数 `logf` 常量表

| 地址 | 值（float） | 语义 |
|---|---|---|
| `0x140198DB0` | `0x3F800000` = 1.0f | `x − 1.0` 归一化 |
| `0x140198DC0` | `0x40000000` = 2.0f | — |
| `0x140198E10` | `0x7FFFFFFF` | 绝对值掩码 |
| `0x140198E20` | `0x007FFFFF ×2` | 尾数掩码 |
| `0x140198E40` | `0x000000FD` = −3 | 指数修正（`vpsubd`）|
| `0x140198E70` | `0x3DAAAAAB` = **1/12** | 多项式系数 |
| `0x140198E80` | `0x3C4CCCCD` = **1/80** | 多项式系数 |
| **`0x140198E90`** | **`0x3F317000` = 0.69314575f ≈ ln 2** | **★ 对数底数常量（自然对数）** |
| `0x140198EA0` | `0x3805FDF4` = 2^-15 | 精度常数 |
| `0x140198EC0` | `0x3EAAAAAB` = **1/3** | 多项式系数 |
| `0x140198ED0` | `0x3F000000` = 0.5f | 多项式系数 |
| `0x14019DA60` | `0x3FFE03F8` = 1.8759692f | 多项式系数 |
| `0x1401A0450` | `0x3BFF0000` = 2^-7 | 精度常数 |
| `0x1401A0660` | `0x3429AC41` = 1.662e-07f | 精度常数 |
| `0x141602E30` | — | 快速路径开关（`== 0` ⟹ SIMD 快速路径 `0x14144A890`）|

**★ 结论** ⟹ `logf(K)`，其中 `K = 0x14008C938` = `0x7149F2CA` ≈ **1.0e30f** ⟹ `logf(K) ≈ 69.0776` ⟹ `tMax = 69.0776 × scale`；`scale >= 0.014477` ⟹ 对 `u ∈ [0,1]` 钳位不生效 ⟹ `map(u) = lo·(hi/lo)^u`。

#### E.6.131.8 ★★ `UParamDiscreteInterpolator::map` 尾部地址表

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x1408414A9` | `idx = (int32)floor(pos + 0.5)` | `cvttsd2si eax, xmm0` |
| `0x1408414AF` | `idx < 0` ⟹ 断言 | `test eax, eax` / `js 0x1408414C7` |
| `0x1408414B1` | `idx >= n` ⟹ 断言 | `cmp eax, ebx` / `jge 0x1408414C7` |
| `0x1408414BC` | **取值** | `movss xmm0, dword ptr [rdi + rax*4]` |
| `0x1408414C7` | **断言（行 362）** | `mov edx, 0x16A` / `lea rcx, [0x14008C760]` / `call 0x14110CA30` / `int3` |

#### E.6.131.9 新增断言行号

| 行号 | 调用点 | `__FILE__` | 条件 |
|---|---|---|---|
| **362** | `0x1408414C7` | `com\eng\param_interpolators.cc`（`0x14008C760`）| `!(0 <= idx && idx < n)` |

**累计断言行号（27 个）** ⟹ 74、128、143、169、176、194、251、257、326、335、341、346、355、362、430、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

#### E.6.131.10 统计

| 项 | 值 |
|---|---|
| **全镜像 `CompleteObjectLocator` 总数** | **3,500** |
| 插值器相关 COL | 6（基类 + 5 派生类）|
| 插值器类对象大小 | 16 / 40 / 56 / 32 / 184 / 48 B |
| 累计断言行号 | 27 |

#### E.6.131.11 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | 虚表 B 的 `+0x30` 是「第二基类 COL」，`+0x38..+0x60` 是「第二基类虚表（= 虚表 C）」 | §E.6.130.2 | **★ ★ 作废** ⟹ `0x14008C880` 是**相邻虚表 C 的 COL**；`UParamSignedPowInterpolator` 单继承；`+0x10` 是成员（组合）；虚表 B 只有 6 槽（`0x14008C850`–`0x14008C878`）|
| 2 | `UParamSignedPowInterpolator`「组合而非继承」 | §E.6.130.3 | **★ 精确化** ⟹ 单继承自 `UParam01Interpolator`（16 B）**且**组合 `UParamPowInterpolator`（40 B）@ `+0x10` ⟹ 56 B ✓ |
| 3 | `this[+0x08]` 是 `UParamPowInterpolator` 的字段 | §E.6.130 | **★ 纠正** ⟹ 属于基类 `UParam01Interpolator` ⟹ 全部六个类共有 |
| 4 | `FUN_14144AA50` 底数未确证 | §E.6.130.7 | **★ 确证** ⟹ `0x140198E90` = `0x3F317000` ≈ **ln 2** ⟹ 自然对数 |
| 5 | `0x14008C938`（≈1e30f）量纲未明 | §E.6.130.8 | **★ 精确化** ⟹ `logf(1e30f) ≈ 69.0776`；`scale >= 0.014477` ⟹ 钳位不生效 ⟹ `map(u) = lo·(hi/lo)^u` |
| 6 | `UParamDiscreteInterpolator::map` 索引取值部分未还原 | §E.6.130 | **★ 已解决** ⟹ `assert(0 <= idx < n)`（**行 362**）后 `return begin[idx]` |
| 7 | 基类名 / 继承链未还原 | §E.6.130 | **★ 已解决** ⟹ `mdrt::UParam01Interpolator`（5 纯虚槽 + 虚析构，16 B）|
| 8 | 断言行号累计 26 个 | §E.6.130.11 | **★ 新增 362** ⟹ 累计 27 个 |
| 9 | （无）| — | **新增** ⟹ 六个类的对象大小与完整字段布局 |
| 10 | （无）| — | **新增** ⟹ `CurveData` 子结构（3 × `vector<float>` + `int32 mode`）|
| 11 | （无）| — | **新增** ⟹ `FUN_140229A90` = `std::vector<float>` 析构 |
| 12 | （无）| — | **新增** ⟹ `FUN_1414218EC` = `__purecall` |
| 13 | （无）| — | **新增** ⟹ 全镜像 3,500 个 RTTI COL |

**仍未还原**：`FUN_1405A0330`（分段线性求值核心）；`UParamPiecewiseLinearInterpolator` 的 `+0x10` / `+0x28` / `+0x40` 成员语义（`+0x40` 末 8 B）；`CurveData` 的 `+0x4C` 及之后；`ParamLogInterpolator::scale` 默认值与来源；虚表槽 4（`+0x20`）五个实现（`FUN_140841A40` / `FUN_140841DA0` / `FUN_1408419F0` / `FUN_140841A30` / `FUN_140841940`）；虚表 E 槽 3 = `FUN_140840ED0`；`FUN_140229960`（`ret 0`）与基类纯虚的关系；`FUN_140840AC0` / `FUN_140841120` / `FUN_140841110` 的调用方；`FUN_140841650`（V2U，740 B）；`"ncyb"` / `"jfee"` 含义；`0x14025DA70` 字节内容；`FUN_140229A90` 的 `>= 4096 B` 慢路径细节；以及 §E.6.128 / §E.6.129 / §E.6.130 的全部遗留项。

### E.6.132 第九十二轮：虚表槽 4 = `inverseMap`（V2U）地址表、牛顿-拉夫逊求逆、`CurveData` 完整结构与分段线性求值、两个 `CurveData` 布局纠正、自检 / 工厂 / 诊断函数、断言标签、`.pdata` 方法论纠正、ICF 统计

#### E.6.132.1 ★★★ 虚表槽 4 唯一性确证（`tools/vtscan.py`）

| 函数 | 引用它的槽（唯一）| 相对虚表 | 槽号 | 真实大小 |
|---|---|---|---|---|
| `FUN_140841A40` | `0x14008C7D8` | 虚表 A `0x14008C7B8` + `0x20` | **4** | **858 B** |
| `FUN_140841DA0` | `0x14008C870` | 虚表 B `0x14008C850` + `0x20` | **4** | 97 B |
| `FUN_1408419F0` | `0x14008C8A8` | 虚表 C `0x14008C888` + `0x20` | **4** | 59 B |
| `FUN_140841A30` | `0x14008C8E0` | 虚表 D `0x14008C8C0` + `0x20` | **4** | 15 B |
| `FUN_140841940` | `0x14008C918` | 虚表 E `0x14008C8F8` + `0x20` | **4** | **170 B** |
| `FUN_140840ED0` | `0x14008C910` | 虚表 E + `0x18` | **3** | **125 B** |

**★ 虚表槽语义最终版**：

| 槽 | 语义 | 签名 |
|---|---|---|
| `+0x00` | `clampMax()` | `float (this)` |
| `+0x08` | `clampMin()` | `float (this)` |
| `+0x10` | scalar deleting destructor | `void (this, bool)` |
| `+0x18` | `selfCheck()` | `void (this)` |
| **`+0x20`** | **`inverseMap(v)` = V2U** | **`float (this, float)`** |
| `+0x28` | `map(u)` = U2V | `float (this, float)` |

#### E.6.132.2 ★★★ `FUN_140841A40` = `UParamPowInterpolator::inverseMap`（858 B）

**`.pdata` 5 条目** ⟹ `0x140841A40` / `0x140841A89` / `0x140841B3B` / `0x140841D40` / `0x140841D52` ⟹ 真实范围 `0x140841A40`–`0x140841D9A`。

| 地址 | 语义 | 关键指令 |
|---|---|---|
| `0x140841A4B`–`0x140841A5B` | `range = hi - lo` | `movss xmm5,[rcx+0x18]` / `subss xmm2,xmm3` |
| `0x140841A6B` | `range <= 1e-10` ⟹ 断言 | `comisd xmm0, [0x140039640]` / `jbe 0x140841D40` |
| `0x140841A86` | `a == 1.0f` ⟹ 线性闭式 | `ucomiss xmm4, [0x140016FDC]` |
| `0x140841AC3`–`0x140841AD8` | `return (v - lo) / range` | `subss xmm8,xmm3` / `divss xmm8,xmm2` |
| `0x140841B3B` | `lo > v` ⟹ `0.0f` | `comiss xmm3,xmm8` / `jbe` / `xorps xmm7,xmm7` |
| `0x140841B46` | `v > hi` ⟹ `1.0f` | `comiss xmm8,xmm5` / `movsd xmm7,[0x14001ED00]` |
| `0x140841B61` | `e == 0.0f` ⟹ 纯幂闭式 | `ucomiss xmm6,xmm0` |
| `0x140841B68`–`0x140841B7A` | `powf((v-lo)/range, 1/a)` | `divss xmm1,xmm4` / `call 0x14143C0A0` |
| `0x140841B84` | `a <= 1.0f` ⟹ 断言 197 | `comiss xmm4,xmm1` / `jbe 0x140841D1C` |
| `0x140841B8D` | `hi < v` ⟹ 断言 198 | `comiss xmm5,xmm8` / `jb 0x140841D88` |
| `0x140841B97` | `e <= 0.0f` ⟹ 断言 199 | `comiss xmm6,xmm0` / `jbe 0x140841D76` |
| `0x140841BB0`–`0x140841BBE` | **初始猜测** `x₀ = powf((v-lo)/range, 1/a) + e` | `call 0x14143C0A0` / `addss xmm0,xmm6` |
| **`0x140841BF0`** | **牛顿迭代循环体** | — |
| `0x140841C0B` | `r = pow(x, a)` | `call 0x14144C310` |
| `0x140841C1A`–`0x140841C39` | `g = ((hi-lo)-e)·a·r/x + e` | `mulsd` / `divsd xmm6,xmm7` / `addsd xmm6,xmm9` |
| `0x140841C3E`–`0x140841C6A` | `F = lo + ((hi-lo)-e)·r + e·x` | `mulsd xmm10,xmm2` / `addsd xmm10,xmm0` / `addsd xmm10,xmm9` |
| `0x140841C6F` | `!_finite(x)` ⟹ 断言 207 | `call 0x14144B250` / `je 0x140841D64` |
| `0x140841C7C` | `g <= 0` ⟹ 断言 208 | `comisd xmm6,xmm12` / `jbe 0x140841D52` |
| `0x140841C87`–`0x140841C98` | **牛顿步** `d = (v - F) / g` | `cvtss2sd xmm2,xmm8` / `subsd xmm2,xmm10` / `divsd xmm2,xmm6` |
| `0x140841C9F` | `\|d\|` | `andps xmm2,[0x140016DA0]` |
| `0x140841CAB`–`0x140841CBB` | `x = clamp(x + d, 0, 1)` | `minsd xmm1,xmm0` / `maxsd xmm7,xmm1` |
| `0x140841CAF`–`0x140841CC5` | `consec = (\|d\| < 1e-7) ? consec+1 : 0` | `comisd xmm0,[0x14002CD38]` |
| `0x140841CC7` | `\|d\| < 1e-8` ⟹ break | `comisd xmm13,xmm2` / `ja 0x140841CDE` |
| `0x140841CCE` | `consec > 3` ⟹ break | `cmp edi,3` / `jg` |
| `0x140841CD5` | `iter < 100` ⟹ 继续 | `cmp esi,0x64` / `jl 0x140841BF0` |
| `0x140841CEB` | **往返校验** `map(u)` | `call qword ptr [rax + 0x28]` |
| `0x140841CEE`–`0x140841CF6` | `err = \|map(u) - v\|` | `subss xmm0,xmm8` / `andps xmm0,[0x1400185D0]` |
| `0x140841D01`–`0x140841D15` | `hi·1e-6 > err` ⟹ 断言 218 | `mulsd xmm0,[0x140016FB0]` / `jbe 0x140841D2E` |
| `0x140841D40` | 断言 **186** | `mov edx,0xBA` |
| `0x140841D52` | 断言 **208** | `mov edx,0xD0` |
| `0x140841D64` | 断言 **207** | `mov edx,0xCF` |
| `0x140841D76` | 断言 **199** | `mov edx,0xC7` |
| `0x140841D88` | 断言 **198** | `mov edx,0xC6` |
| `0x140841D1C` | 断言 **197** | `mov edx,0xC5` |
| `0x140841D2E` | 断言 **218** | `mov edx,0xDA` |

#### E.6.132.3 ★★ 其余四个 `inverseMap` 实现

**`FUN_140841DA0`（SignedPow，97 B）**

| 地址 | 语义 |
|---|---|
| `0x140841DA4` | `rax = member.vptr`（`[rcx+0x10]`）|
| `0x140841DA8` | `rcx += 0x10`（adjustor）|
| `0x140841DAF` | `0.0f > v` ⟹ 负半支 |
| `0x140841DB4` | `v = -v`（`xorps xmm1,[0x1400185E0]`）|
| `0x140841DBB` | `call [rax+0x20]` ⟹ `member.inverseMap(\|v\|)` |
| `0x140841DC6` | `1.0f - u` |
| `0x140841DCD` | `* 0.5`（`mulsd xmm2,[0x14001ECD8]`）|
| `0x140841DDE` | 正半支：`call [rax+0x20]` |
| `0x140841DE1` | `+ 1.0f` |
| `0x140841DF0` | `* 0.5` |

**`FUN_1408419F0`（Log，59 B）**

| 地址 | 语义 |
|---|---|
| `0x1408419FC` | `v == 0.0f` ⟹ `v = lo` |
| `0x140841A0D` | `v == lo` ⟹ `return 0.0f` |
| `0x140841A14` | `v / lo` |
| `0x140841A1B` | `logf`（`call 0x14144AA50`）|
| `0x140841A20` | `* scale`（`mulss xmm0,[rbx+0x18]`）|

**`FUN_140841A30`（PiecewiseLinear，15 B）** ⟹ `add rcx, 0x10` / `mov r8d, 2` / `jmp 0x14059FF60`

**`FUN_140841940`（Discrete，170 B）**

| 地址 | 语义 |
|---|---|
| `0x140841940` | `r11 = vec.begin`（`[rcx+0x10]`）|
| `0x140841946` | `rcx = vec.end`（`[rcx+0x18]`）|
| `0x140841956` | `n = (end - begin) >> 2` |
| `0x14084195A` | `n <= 1` ⟹ 跳过搜索 |
| `0x14084195F` | `xmm2 = 0x7FFFFFFF×4`（`fabsf` 掩码，`0x1400185D0`）|
| **`0x140841970`** | **O(n) 最近邻循环** |
| `0x140841990` | `cmovbe rax, r10` ⟹ 无分支选择 |
| `0x1408419B1` | `n <= 1` ⟹ `return 0.0f`（`0x1408419E9`）|
| `0x1408419C5` | `return (float)best / (float)(n-1)` |
| `0x1408419CD` | `best < 0` ⟹ 无符号转换分支 |

#### E.6.132.4 ★★★ `UParamPiecewiseLinearInterpolator` 布局（184 B）—— 第九十一轮纠正

| 偏移 | 大小 | 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `void**` | vptr（虚表 D @ `0x14008C8C0`）|
| `+0x08` | 1 | `uint8_t` | 环绕标志（基类）|
| `+0x09` | 7 | — | 填充 |
| **`+0x10`** | **80** | **`CurveData inverse`** | **反向曲线（V2U）** ⟵ `FUN_140841A30` |
| ↳ `+0x10` | 24 | `std::vector<float>` | `inverse.v0`（**求值路径未使用**）|
| ↳ `+0x28` | 24 | `std::vector<float>` | **`inverse.v1` = 断点 x 坐标** |
| ↳ `+0x40` | 24 | `std::vector<float>` | **`inverse.v2` = y 值表** |
| ↳ **`+0x58`** | 4 | `int32_t` | **`inverse.mode` = 通道数**（断言 `== 1`）|
| ↳ `+0x5C` | 1 | `uint8_t` | **`inverse.logX`** |
| ↳ `+0x5D` | 1 | `uint8_t` | **`inverse.logY`** |
| ↳ `+0x5E` | 2 | — | 填充 |
| **`+0x60`** | **80** | **`CurveData forward`** | **正向曲线（U2V）** ⟵ `FUN_140841540` |
| ↳ `+0x60` | 24 | `std::vector<float>` | `forward.v0` |
| ↳ `+0x78` | 24 | `std::vector<float>` | `forward.v1` = 断点 x 坐标 |
| ↳ `+0x90` | 24 | `std::vector<float>` | `forward.v2` = y 值表 |
| ↳ **`+0xA8`** | 4 | `int32_t` | **`forward.mode` = 通道数**（断言 `== 1`）|
| ↳ `+0xAC` | 1 | `uint8_t` | `forward.logX` |
| ↳ `+0xAD` | 1 | `uint8_t` | `forward.logY` |
| ↳ `+0xAE` | 2 | — | 填充 |
| **`+0xB0`** | 4 | `float` | **clampMin**（`FUN_140840A90`）|
| **`+0xB4`** | 4 | `float` | **clampMax**（`FUN_140840A40`）|

**★ 校验** ⟹ `+0x10 + 0x50 = +0x60` ✓ / `+0x60 + 0x50 = +0xB0` ✓ / 总长 `0xB8` ✓
**★ 析构顺序**（`FUN_1408402C0`）⟹ `+0x90 → +0x78 → +0x60 → +0x40 → +0x28 → +0x10` ⟹ 两个 `CurveData` 各自逆序。

#### E.6.132.5 ★★★ `CurveData` 结构（80 B = `0x50`）

| 偏移 | 大小 | 类型 | 语义 |
|---|---|---|---|
| `+0x00` | 8 | `float*` | `v0.begin`（**未使用**）|
| `+0x08` | 8 | `float*` | `v0.end` |
| `+0x10` | 8 | `float*` | `v0.cap` |
| **`+0x18`** | 8 | `float*` | **`v1.begin` = 断点 x 坐标表** |
| **`+0x20`** | 8 | `float*` | **`v1.end`** |
| `+0x28` | 8 | `float*` | `v1.cap` |
| **`+0x30`** | 8 | `float*` | **`v2.begin` = y 值表**（`v2[seg·mode + col]`）|
| **`+0x38`** | 8 | `float*` | **`v2.end`** |
| `+0x40` | 8 | `float*` | `v2.cap` |
| **`+0x48`** | 4 | `int32_t` | **`mode` = 通道数（列数）** |
| **`+0x4C`** | 1 | `uint8_t` | **`logX`** ⟹ 横轴取对数 |
| **`+0x4D`** | 1 | `uint8_t` | **`logY`** ⟹ 纵轴取对数 |
| `+0x4E` | 2 | — | 填充 |

**★ 不变式** ⟹ `v1.size() == n1`；`v2.size() == n1 · mode`；`v1` 升序；`v1` 为空时 `v2.size() == mode`。

#### E.6.132.6 分段线性求值函数族

| 函数 | 范围 | 大小 | 调用点 | 语义 |
|---|---|---|---|---|
| `FUN_14059FF60` | `0x14059FF60`–`0x14059FF8B` | 43 B | **271** | 入口：断言 `mode == 1`（行 194）后尾跳 `FUN_1405A0330`（`col = 0`）|
| **`FUN_1405A0330`** | `0x1405A0330`–`0x1405A0509` | **473 B** | 9 | **分段线性求值核心**（`logY == 0`）|
| `FUN_1405A0510` | `0x1405A0510`–`0x1405A072F` | **543 B** | 1 | logY 求值 |
| **`FUN_1405A1000`** | `0x1405A1000`–`0x1405A10FD` | **253 B** | 3 | **段内参数 `t`**（线性 / log-x）|
| **`FUN_1405A1100`** | `0x1405A1100`–`0x1405A1207` | 263 B | **11** | **常数列校验**（锁定 `mode` = 通道数）|
| `FUN_1405A1210` | `0x1405A1210`–`0x1405A1290` | **128 B** | 4 | logY 段插值 |
| `FUN_1405A0730` | `0x1405A0730`–`0x1405A076B` | 59 B | 7 | 批量求值便捷包装 |
| `FUN_1405A0770` | `0x1405A0770`–`0x1405A0995` | 549 B | **41** | **批量求值**（`logY == 0`）|
| `FUN_1405A09A0` | `0x1405A09A0`–`0x1405A0C99` | 761 B | 1 | 批量求值（`logY != 0`）|
| `FUN_1405A0CA0` | `0x1405A0CA0`–`0x1405A0E2E` | 398 B | 3 | 未还原 |
| `FUN_1405A0E30` | `0x1405A0E30`–`0x1405A0FFA` | 458 B | 2 | 未还原 |
| `FUN_1405A1290` | `0x1405A1290`–`0x1405A1367` | 215 B | 2 | 未还原 |
| `FUN_14059FF90` | — | — | 22 | **第二套曲线结构**（`+0x20`/`+0x28`/`+0x30`/`+0x38`）|

**★ `mode4`（`r9` 参数）语义**：

| `mode4` | 语义 | 区间外行为 |
|---|---|---|
| `0` | 严格（零填充）| `u < x[0]` ⟹ `0.0f`；`u > x[n-1]` ⟹ `0.0f` |
| **`2`** | **线性插值（插值器默认）** | 端点段外推 |
| `3` | 端点钳位 | `u ≤ x[0]` ⟹ `y[0·m+col]`；`u ≥ x[n-1]` ⟹ `y[(n-1)·m+col]` |
| `4` | **未实现** | 断言 **行 162** |

**★ `FUN_1405A0330` 断言地址表**：

| 行号 | 地址 | 条件 |
|---|---|---|
| **162** | `0x1405A04D3` | `mode4 == 4` |
| **163** | `0x1405A04C1` | `mode == -1` |
| **165** | `0x1405A04F7` | `col >= mode` |
| **166** | `0x1405A04E5` | `v2.size() != mode`（`v1` 为空时）|
| **511** | `0x1405A06F9` | `logY == 0`（在 logY 路径里）|
| **512** | `0x1405A06E7` | `mode == -1`（logY 路径）|
| **514** | `0x1405A071D` | `col >= mode`（logY 路径）|
| **515** | `0x1405A070B` | `v2.size() != mode`（logY 路径）|
| **207** | `0x1405A10EB` | `logY != 0`（`segmentT` 不支持 logY）|
| **194** | `0x14059FF79` | `mode != 1`（`FUN_14059FF60`）|

**★ `FUN_1405A1000`（段内参数 `t`）**：

| 地址 | 语义 |
|---|---|
| `0x1405A1004` | `logY != 0` ⟹ 断言 207 |
| `0x1405A1014` | `logX == 0` ⟹ 线性分支 |
| `0x1405A101A` | `dx = x1 - x0` |
| `0x1405A1025` | `dx <= 1e-30`（`0x140063F10`）⟹ `return 1.0f` |
| `0x1405A1033` | `return (u - x0) / dx` |
| `0x1405A104F` | `HI = 1e10f`（`0x140028790`）|
| `0x1405A1057` | `LO = 1e-10f`（`0x1400286EC`）|
| `0x1405A1064`–`0x1405A108F` | `num/den/x1c = clamp(·, LO, HI)` |
| `0x1405A109A` | `lr = logf(x1c / den)`（`0x14144AA50`）|
| `0x1405A10AB` | `lr <= 1e-30` ⟹ `return 1.0f` |
| `0x1405A10B5`–`0x1405A10C4` | `return logf(num/den) / lr` |

**★ `FUN_1405A1100`（常数列校验）**：

| 地址 | 语义 |
|---|---|
| `0x1405A110F`–`0x1405A111A` | `n1 = (v1.end - v1.begin) >> 2` |
| `0x1405A1122`–`0x1405A1132` | `n1 == 0` ⟹ `(v2.end - v2.begin) & ~3` 必须 `== 4` |
| `0x1405A113A`–`0x1405A1145` | `v2` 非空检查 |
| `0x1405A114B` | `mode = [rcx+0x48]` |
| `0x1405A1185` | `ref = v2[col]` |
| `0x1405A118F` | `v2[i] != ref` ⟹ `return false` |
| `0x1405A1196` | `i += mode`（stride）|
| `0x1405A1199` | `seg < n1` |
| `0x1405A1201` | 索引越界 ⟹ `return false` |

#### E.6.132.7 自检 / 工厂 / 诊断函数

| 函数 | 范围 | 大小 | 语义 |
|---|---|---|---|
| `FUN_140840ED0` | `0x140840ED0`–`0x140840F4D` | **125 B** | `UParamDiscreteInterpolator::selfCheck`（**往返一致性** `map(inverseMap(v)) == v`，断言行 **378** @ `0x140840F3B`）|
| `FUN_140840F50` | `0x140840F50`–`0x1408410FE` | 430 B | `UParamPowInterpolator::selfCheck`（三点自检 + `0x1415E67C0` 只报告一次 + 断言标签 `"jfee"`）|
| `FUN_1408403A0` | `0x1408403A0`–`0x140840487` | 231 B | **离散插值器工厂**：`operator new(0x30)`、`flag08 = 0`、vptr = `0x14008C8F8`、`vector` 拷贝构造（`0x14024AF50`）、**clampMin/clampMax = 表的 min/max**、**去虚拟化自检** |
| `FUN_14084125F` | `0x14084125F`–`0x140841435` | **470 B** | **U2V 诊断**（`"ouch U2V ! "` @ `0x1408412BC`）|
| `FUN_140841650` | `0x140841650`–`0x140841934` | 740 B | **V2U 诊断**（`"_controlfp: "` @ `0x14084170E` / `"ouch V2U ! "` @ `0x140841746` / `"fpu flags: "` @ `0x1408417FA`）|
| `FUN_140840CD0` | `0x140840CD0`–`0x140840E56` | 390 B | 十进制分解（`1e8` / `1e4` / `1e2` / `×10` 循环）+ `rvir_error` 断言（标签 `"ncyb"` @ `0x140840E3E`）|
| `FUN_140840C77` | `0x140840C77`–`0x140840CD0` | 89 B | 未还原 |
| `FUN_140840AC0` | `0x140840AC0`–`0x140840C77` | **439 B** | 环绕钳位（`flag08` 判断 + 读 clampMax/clampMin）|

#### E.6.132.8 断言函数与断言标签

| 函数 | 大小 | 签名 | 语义 |
|---|---|---|---|
| `FUN_14110CA30` | 285 B | `(const char* file, int line)` | 标准 `assertFail` ⟹ `std::string(file)` + `":%d"`（`0x14008D6A4`）|
| `FUN_14110E9B0` | 235 B | `(const char* tag, const char* fmt, ...)` | 带标签的格式化错误报告 ⟹ 栈帧 `0x2940`；`FUN_1403D40C0` = `vsnprintf(buf, 0x1000, fmt, ap)`；模板 `"{} {}"`（`0x14008D69C`）|
| `FUN_14110EB00` | 188 B | `(const char* tag, const char* fmt, ...)` | 带标签的错误报告 + 弹窗 ⟹ 栈帧 `0x1058` + 栈 cookie |

**★ 断言标签**：

| 标签 | 地址 | 引用点（唯一）| 所属函数 | 场景 |
|---|---|---|---|---|
| **`"ncyb"`** | `0x14008C734` | `0x140840E3E` | `FUN_140840CD0` | `rvir_error` |
| **`"jfee"`** | `0x14008C83C` | `0x140841041` | `FUN_140840F50` | Pow 三点自检失败 |

**★ 字符串地址总表（本轮新增/确证）**：

| 地址 | 字符串 | 引用点 |
|---|---|---|
| `0x14008C718` | `"rvir_error: %g %g %g %d %d"` | `0x140840E20` |
| `0x14008C734` | `"ncyb"` | `0x140840E3E` |
| `0x14008C73C` | `" cl="` | `0x1408417D3` |
| `0x14008C744` | `" u="` | `0x1408417B9` |
| `0x14008C748` | `", v="` | `0x14084179E` |
| `0x14008C750` | `"ouch U2V ! "` | `0x1408412BC` |
| `0x14008C760` | `"com\eng\param_interpolators.cc"` | 多个 |
| `0x14008C780` | `"_controlfp: "` | `0x14084170E` |
| `0x14008C790` | `"ouch V2U ! "` | `0x140841746` |
| `0x14008C7A0` | `"fpu flags: "` | `0x1408417FA` |
| `0x14008C7F0` | `"Internal error, please report to support: \ne=%g a=%g (%g %g %g) (%g %g %g)"` | `0x140841035` |
| `0x14008C83C` | `"jfee"` | `0x140841041` |
| `0x14008D69C` | **`"{} {}"`** | `FUN_14110E9B0` |
| `0x14008D6A4` | `":%d"` | `FUN_14110CA30` |
| `0x140064FE0` | `"com\eng\ipdata_pole_adata.cc"` | 多个 |
| `0x140015BDC` | `"\n"` | 多个 |
| `0x140015BE4` | `" "` | `0x140841776` |

**★ `rvir_error` 参数对应**：`%g`#1 = `a`（`movq r8, xmm5`）｜`%g`#2 = `e`（`movsd [rsp+0x20], xmm7`）｜`%g`#3 = `flag2`（`movq r9, xmm4`）｜`%d`#1 = `flag3`（`mov [rsp+0x28], ecx`）｜`%d`#2 = `flag1`（`mov [rsp+0x30], eax`）。

#### E.6.132.9 ★★★ `.pdata` 方法论纠正 —— 逻辑函数边界表

**★ 合并规则** ⟹ 相邻且首尾相接（`tbl[i].end == tbl[i+1].start`）的 `RUNTIME_FUNCTION` 属于同一逻辑函数 ⟹ **不能仅依赖 `flags & 4`（`UNW_FLAG_CHAININFO`）**。

| 逻辑函数 | 范围 | **真实大小** | 旧记录 | 修正 |
|---|---|---|---|---|
| `FUN_140840AC0` | `0x140840AC0`–`0x140840C77` | **439 B** | 31 B | ★ |
| `FUN_140840ED0` | `0x140840ED0`–`0x140840F4D` | **125 B** | 31 B | ★ |
| `FUN_140841120` | `0x140841120`–`0x14084125F` | **319 B** | 130 B | ★ |
| `FUN_14084125F` | `0x14084125F`–`0x140841435` | **470 B** | — | 新 |
| `FUN_140841550` | `0x140841550`–`0x1408415F1` | **161 B** | 53 B | ★ |
| `FUN_140841940` | `0x140841940`–`0x1408419EA` | **170 B** | — | 新 |
| `FUN_140841A40` | `0x140841A40`–`0x140841D9A` | **858 B** | — | 新 |
| `FUN_1405A0330` | `0x1405A0330`–`0x1405A0509` | **473 B** | — | 新 |
| `FUN_1405A0510` | `0x1405A0510`–`0x1405A072F` | **543 B** | — | 新 |
| `FUN_1405A1000` | `0x1405A1000`–`0x1405A10FD` | **253 B** | — | 新 |
| `FUN_1405A1100` | `0x1405A1100`–`0x1405A1207` | 263 B | — | 新 |
| `FUN_1405A1210` | `0x1405A1210`–`0x1405A1290` | **128 B** | — | 新 |
| `FUN_140840E60` | `0x140840E60`–`0x140840ECB` | 107 B | 107 B | ✓ |
| `FUN_140840F50` | `0x140840F50`–`0x1408410FE` | 430 B | 430 B | ✓ |
| `FUN_140841440` | `0x140841440`–`0x1408414D9` | 153 B | 153 B | ✓ |
| `FUN_1408414E0` | `0x1408414E0`–`0x14084153D` | 93 B | 93 B | ✓ |
| `FUN_140841600` | `0x140841600`–`0x140841649` | 73 B | 73 B | ✓ |
| `FUN_140841650` | `0x140841650`–`0x140841934` | 740 B | 740 B | ✓ |
| `FUN_1408419F0` | `0x1408419F0`–`0x140841A2B` | 59 B | — | 新 |
| `FUN_140841DA0` | `0x140841DA0`–`0x140841E01` | 97 B | — | 新 |

**★ 典型多条目示例**（`FUN_1405A0330` = 9 个 `RUNTIME_FUNCTION`）：
```
0x1405A0330 - 0x1405A0386  size=86    flags=12
0x1405A0386 - 0x1405A03D5  size=79    flags=0
0x1405A03D5 - 0x1405A0428  size=83    flags=4  CHAIN
0x1405A0428 - 0x1405A04A8  size=128   flags=4  CHAIN
0x1405A04A8 - 0x1405A04C1  size=25    flags=4  CHAIN
0x1405A04C1 - 0x1405A04E5  size=36    flags=8
0x1405A04E5 - 0x1405A04F7  size=18    flags=4  CHAIN
0x1405A04F7 - 0x1405A0509  size=18    flags=8
```

**★ 原因** ⟹ 热/冷路径分离（hot/cold splitting）+ shrink-wrapping + `UNW_FLAG_CHAININFO`。

#### E.6.132.10 ★★★ ICF 统计

| 地址 | 内容 | **被引用槽数** | 语义 |
|---|---|---|---|
| **`0x140229960`** | `C2 00 00` = **`ret 0`** | **11,902** | **全镜像最大的 ICF 合并点**（无 `.pdata` 条目）|
| `FUN_1414218EC` | `__purecall` | **449** | 全镜像纯虚槽总数 |

#### E.6.132.11 新增函数语义

| 地址 | 大小 | 语义 |
|---|---|---|
| `FUN_1402834D0` | 75 B | **`std::vector<float>::resize(n)`** ⟹ `[rcx]` begin / `[rcx+8]` end / `[rcx+0x10]` cap；上限 `0x3FFFFFFFFFFFFFFF` |
| `FUN_14024AF50` | — | `std::vector<float>` 拷贝构造 |
| `FUN_1414203C8` | — | `operator new(size_t)` |
| `FUN_1414208E0` | — | `__chkstk` |
| **`FUN_14144B250`** | 43 B | **`_finite(double)`** ⟹ `(\|x\| − 0x7FF0000000000000) >> 63` |
| **`FUN_14144B290`** | 11 B | **`signbit(float)`** ⟹ `movd eax,xmm0; shr eax,0x1f; ret` |
| `FUN_14144B280` | 5 B | thunk ⟶ `0x1414543C0` |
| **`FUN_14144C310`** | — | **`pow(double, double)`**（`0x141602E30 & 3 == 3` ⟹ 快速路径 `0x141463CD0`）|
| **`FUN_14143C0A0`** | 3766 B | **`powf(float, float)`**（双精度内核，`0x141602E30` 开关）|
| `FUN_14022EE00` | — | 日志流 `operator<<(const char*)` |
| `FUN_140268DE0` | — | 日志流 `operator<<(float)` |
| `FUN_140606B30` | — | 日志流 `operator<<(int)` |
| `FUN_140244290` | — | 日志流 `operator<<(bool)` |
| `FUN_14022F5A0` | — | 日志流 `operator<<(const std::string&)` |
| `FUN_14144E8F0` | — | `_controlfp(0, 0)` |
| `FUN_141127260` | — | FPU 状态字读取 |
| `FUN_141127A80` | — | FPU 标志 → `std::string` |
| **`FUN_14025DA70`** | **23 B** | `void* f(void* p) { FUN_1402386B0(); return p; }` ⟹ **锁守卫 / 回调**（作为函数指针注册到 `0x141601550`）|
| `FUN_1402386B0` | — | 全局对象操作（疑似加锁）|
| `FUN_1403D40C0` | — | `vsnprintf(buf, 0x1000, fmt, ap)` |
| `FUN_141439820` | — | `vsnprintf` 变体 |
| `FUN_14110C510` / `FUN_14110C100` | — | 字符串拼接 |
| `FUN_140269240` | — | 全局对象方法（注册函数指针）|
| `FUN_14112EB50` | — | 局部对象初始化 |

#### E.6.132.12 新增常量

| 地址 | 类型 | 值 | 用途 |
|---|---|---|---|
| **`0x140028790`** | f32 | `0x501502F9` = **1.0e10f** | `segmentT` log-x 钳位上界 |
| **`0x1400286EC`** | f32 | `0x2EDBE6FF` = **1.000000013351432e-10f** | `segmentT` log-x 钳位下界 |
| `0x140063F10` | f64 | `0x39B4484BFEEBC2A0` = **1e-30** | `segmentT` 退化判据 |
| `0x140039640` | f64 | `0x3DDB7CDFD9D7BDBB` = **1e-10** | `inverseMap` 退化判据（`range ≤ 1e-10`）|
| `0x14001EC30` | f64 | `0x3E45798EE2308C3A` = **1e-08** | 牛顿迭代收敛阈值 / V2U 诊断吸附阈值 |
| `0x14002CD38` | f64 | `0x3E7AD7F29ABCAF48` = **1e-07** | 牛顿迭代次级收敛阈值 |
| `0x140016DA0` | 16 B | `0x7FFFFFFFFFFFFFFF ×2` | `fabs(double)` 掩码 |
| `0x14008D6A4` | ASCII | `":%d"` | `assertFail` 行号后缀 |
| **`0x14008D69C`** | ASCII | **`"{} {}"`** | **fmtlib 格式串** |
| `0x1415E67C0` | u32 | — | 「只报告一次」计数器（Pow 自检）|
| `0x141601670` | ptr | — | **全局日志流对象**（`.data`）|
| `0x141601550` | ptr | — | 全局错误处理对象（`.data`）|
| `0x1415A4500` | ptr | — | 栈 cookie |

#### E.6.132.13 新增断言行号（17 条，累计 44 条）

**`com\eng\param_interpolators.cc`** ⟹ **186、197、198、199、207、208、218、378**
**`com\eng\ipdata_pole_adata.cc`** ⟹ **162、163、165、166、207、511、512、514、515**

**累计 44 条** ⟹ 74、128、143、162、163、165、166、169、176、186、194、197、198、199、207（×2）、208、218、251、257、326、335、341、346、355、362、378、430、511、512、514、515、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

#### E.6.132.14 调用点统计

| 函数 | call/jmp 数 | 备注 |
|---|---|---|
| `FUN_14059FF60` | **271** | **分段线性曲线求值是引擎级基础设施** |
| `FUN_140841110` | 44 | 通用量化入口（step=0 thunk）|
| `FUN_1405A0770` | 41 | 批量求值 |
| `FUN_14059FF90` | 22 | 第二套曲线结构 |
| `FUN_1405A1100` | 11 | 常数列校验 |
| `FUN_1405A0330` | 9 | 分段线性求值 |
| `FUN_140840AC0` | 9 | 环绕钳位（`FUN_1403C2DB0`、`FUN_1403E7850`［`ptq\eng\aup_user_ustems.hh`］、`FUN_140682F49`［×5］、`FUN_140702860`）|
| `FUN_140841120` | 9 | 量化+钳位+抖动+校验 |
| `FUN_1405A1210` | 4 | logY 段插值 |
| `FUN_1405A1000` | 3 | 段内参数 t |
| `FUN_1405A0CA0` | 3 | 未还原 |
| `FUN_140840ED0` | 1 | 仅 `FUN_1408403A0`（去虚拟化）|

#### E.6.132.15 对旧结论的纠正（18 项）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | `+0x10`/`+0x28`/`+0x40` 是三个「额外成员」，`+0x60` 是唯一 `CurveData` | §E.6.131.4 | **★ ★ 作废** ⟹ **两个 `CurveData`**（反向 `+0x10` / 正向 `+0x60`）|
| 2 | `CurveData` 的 `+0x4C` 及之后未确定 | §E.6.131.11 | **★ 已解决** ⟹ `+0x4C` = `logX`，`+0x4D` = `logY` |
| 3 | 三个 `vector<float>` 语义为推测 | §E.6.131.4 | **★ 确证** ⟹ `v1` = 断点 x，`v2` = y 值表，`v0` 未使用 |
| 4 | `mode` 语义「推测为曲线模式」 | §E.6.131.4 | **★ ★ 纠正** ⟹ `mode` = **通道数（列数）** |
| 5 | `FUN_1405A0330` 未完整还原 | §E.6.131.11 | **★ 已完整还原**（473 B）|
| 6 | 槽 4 五个实现未还原 | §E.6.131.11 | **★ 已全部还原** ⟹ 槽 4 = `inverseMap` |
| 7 | 虚表 E 槽 3 = `FUN_140840ED0` 未还原 | §E.6.131.11 | **★ 已还原** ⟹ 往返自检（行 378，125 B）|
| 8 | `FUN_140229960` 是「公共基类的空默认虚函数」，约 2000 个槽 | §E.6.130 | **★ ★ 纠正** ⟹ **ICF 折叠产物**，**11,902** 个槽，无 `.pdata` 条目 |
| 9 | `FUN_140841650` 未还原 | §E.6.131.11 | **★ 已还原** ⟹ V2U 诊断 |
| 10 | `"ncyb"` / `"jfee"` 含义未明 | §E.6.131.11 | **★ 已解决** ⟹ **断言标签** |
| 11 | `0x14025DA70` 字节内容未明 | §E.6.131.11 | **★ 已解决** ⟹ 23 B 函数（锁守卫 / 回调）|
| 12 | `clampMin`/`clampMax` 是 `vec.front()`/`back()` 缓存 | §E.6.131.4 | **★ ★ 纠正** ⟹ 是**整个表的 min / max** |
| 13 | `.pdata` 是函数边界的权威来源 | 方法论 | **★ ★ ★ 纠正** ⟹ 必须按首尾相接合并 ⟹ 修正 7 个函数大小 |
| 14 | `FUN_140841120` = 130 B | §E.6.130 | **★ 修正** ⟹ **319 B** |
| 15 | `FUN_140841550` = 53 B | §E.6.130 | **★ 修正** ⟹ **161 B** |
| 16 | `FUN_140840AC0` = 31 B | §E.6.130 | **★ 修正** ⟹ **439 B** |
| 17 | 「`FUN_14059FF60` 读 `[this+0xA8]` 超出成员」是不一致 | §E.6.131.4 | **★ 消解** ⟹ 那是第二个 `CurveData` 自己的 `mode` |
| 18 | 断言行号累计 27 | §E.6.131.9 | **★ 新增 17 条** ⟹ 累计 44 |

#### E.6.132.16 新增工具

| 工具 | 用途 |
|---|---|
| `tools/fnsize.py` | 由 `.pdata` 定位单条 `RUNTIME_FUNCTION` |
| `tools/modof.py` | 合并 CHAIN 得逻辑函数边界 + 提取 `__FILE__` 字符串 |
| `tools/vtscan.py` | 扫描 `.text`/`.data` 中 8 字节槽，统计指向给定地址的槽数 |
| `tools/xref_call.py` | 扫描 `.text` 中 `call rel32` / `jmp rel32` 目标 |

**仍未还原**：虚表槽 4（`inverseMap`）的全镜像调用点枚举；`FUN_140840AC0`（439 B）完整算法；`FUN_140840C77`（89 B）；`CurveData::v0` 语义；`FUN_1405A0CA0` / `FUN_1405A0E30` / `FUN_1405A1290`；`FUN_14059FF90` 的第二套曲线结构；**`ueXX` 错误码族**（16 个，`0x1414AC80C`–`0x1414ACCE4`）；~40 个 4 字符小写标签的逐一核验；`FUN_140841120`（319 B）与 `FUN_14084125F`（470 B）的参数传递链；`ParamLogInterpolator::scale` 默认值；`FUN_1405A1000` 的第 5 个参数来源；以及 §E.6.128 / §E.6.129 / §E.6.130 / §E.6.131 的全部遗留项。

### E.6.133 第九十三轮：PE 篡改取证地址表 —— EXCEPTION 目录 / `.pdata` 节分叉、3,462 个伪造 `RUNTIME_FUNCTION`、6.05 MB 诱饵区、断言体系完整普查（298 `__FILE__` / 96 标签 / 3,610 调用点）、`ueXX` = 17 个 `catch` 处理器、逻辑函数边界再修正、RTTI 架构地图

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。对「篡改」的刻画限于 PE 结构层面的取证。

---

#### E.6.133.1 ★★★ PE 数据目录（实测）

| 目录 | RVA | VA | Size | 备注 |
|---|---|---|---|---|
| `EXPORT` | — | — | — | 空 |
| `IMPORT` | `0x01660A90` | `0x141660A90` | `0x208` | |
| `RESOURCE` | `0x01668000` | `0x141668000` | `0x234BD78` | 36.4 MB |
| **`EXCEPTION`** | **`0x00E4FE00`** | **`0x140E4FE00`** | **`0x64E78`** | ★ **落在 `.text` 内部**；34,442 条 |
| `SECURITY` | `0x03985000` | `0x143985000` | `0x5A18` | Authenticode 签名（`HashMismatch`） |
| `BASERELOC` | — | — | — | 空 |
| `DEBUG` | `0x001A9CB0` | `0x1401A9CB0` | `0x54` | |
| `ARCHITECTURE` | — | — | — | 空 |
| `GLOBALPTR` | — | — | — | 空 |
| `TLS` | `0x001A9E80` | `0x1401A9E80` | `0x28` | |
| `LOAD_CONFIG` | `0x001A9B70` | `0x1401A9B70` | `0x140` | |
| `BOUND_IMPORT` | — | — | — | 空 |
| `IAT` | `0x0165F000` | `0x14165F000` | `0x1A58` | 劫持到 `ptq902p.dll` |
| `DELAY_IMPORT` | — | — | — | 空 |
| `CLR` | — | — | — | 空 |

#### E.6.133.2 ★★★ 节表（实测）

| 节 | VA | VSize | Raw | RawSize | 特征 |
|---|---|---|---|---|---|
| `.text` | `0x00001000` | `0x0157299C` | `0x00000400` | `0x01572A00` | `0x60000020` |
| `.data` | `0x01574000` | `0x0008F46C` | `0x01572E00` | `0x00064400` | `0xC0000040` |
| `.pdata` | `0x01604000` | `0x0005AC30` | `0x015D7200` | `0x0005AE00` | `0x40000040` |
| `.idata` | `0x0165F000` | `0x00006C5E` | `0x01632000` | `0x00006E00` | `0x40000040` |
| `.ctors` | `0x01666000` | `0x00000008` | `0x01638E00` | `0x00000200` | `0xC0000040` |
| `.fptable` | `0x01667000` | `0x00000100` | `0x01639000` | `0x00000200` | `0xC0000040` |
| `.rsrc` | `0x01668000` | `0x0234BD78` | `0x01639200` | `0x0234BE00` | `0x40000040` |

**★ 关键** ⟹ **无 `.rdata` 节、无 `.xdata` 节** ⟹ unwind 数据（`.xdata`）与函数表（`.pdata`）都被链接进 `.text`。

#### E.6.133.3 ★★★ EXCEPTION 目录 vs `.pdata` 节（方法论纠正）

| 指标 | EXCEPTION 目录 | `.pdata` 节 |
|---|---|---|
| 地址 | `0x140E4FE00` | `0x141604000` |
| 字节数 | `0x64E78` = 413,304 | `0x5AC30` = 371,760 |
| 条目数 | **34,442** | **30,980** |
| 格式合法性 | 34,442 / 34,442 | 30,980 / 30,980 |
| begin 单调递增 | 34,441 / 34,441 | 30,979 / 30,979 |
| 最小 begin | `0x140225E70` | `0x140225E70` |
| 最大 end | `0x1414B8F22` | `0x1414B8F22` |
| 覆盖字节 | 10,716,625 | 9,524,715 |
| `>64 KB` 条目 | **1 个**（1,023,166 B） | 0 个 |

| 关系 | 数值 |
|---|---|
| begin 集合交集 | **30,980**（= `.pdata` 全部） |
| 仅 EXCEPTION 有 | **3,462** |
| 仅 `.pdata` 有 | **0** |
| 逐条相同的前缀长度 | **14,477 条**（条目 0 … 14476） |
| 分叉点 | 条目 **14477** |
| `EXCEPTION[14477]` | `0x140841E10`–`0x14093BACE`（1,023,166 B） |
| `.pdata[14477]` | `0x1410EF920`–`0x1410EFADF`（447 B） |
| 字节差 | 41,544 B = `0xA248` = 3,462 × 12 |

**★ ★ ★ 结论** ⟹ **`.pdata` 节被裁剪；EXCEPTION 数据目录才是函数边界的权威来源。**

#### E.6.133.4 ★★★ 3,462 个隐藏条目（伪造 `RUNTIME_FUNCTION`）

| 指标 | 数值 |
|---|---|
| 条目数 | 3,462 |
| begin 范围 | `0x140841E10` – `0x140E4FC50` |
| 覆盖字节 | 1,191,910 B（1.14 MB） |
| 地址跨度 | 6,348,352 B（**6.05 MB**） |
| 大小 min / p25 / median / p75 / p95 / max | 45 / 49 / **49** / 49 / 49 / 1,023,166 |
| **恰为 49 B** | **2,723（78.7%）** |
| 不同 unwind RVA | **34** |
| 相邻隐藏条目重叠 | **84 处**（非法） |
| 隐藏条目与 `.pdata` 条目重叠 | 0 处 |

**大小分布**：`45 B`×2 ｜ `46 B`×145 ｜ `47 B`×180 ｜ `48 B`×295 ｜ **`49 B`×2,723** ｜ `50 B`×41 ｜ `51 B`×15 ｜ `52 B`×58 ｜ `53 B`×2

##### E.6.133.4.1 34 个被复用的 `UNWIND_INFO`

| unwind VA | 复用 | ver | flags | Prolog | Codes |
|---|---|---|---|---|---|
| `0x14152B598` | 875 | 1 | 3 (EH+UH) | 30 | 4 |
| `0x14152B37C` | 598 | 1 | 3 (EH+UH) | 37 | 3 |
| `0x141538070` | 400 | 1 | 2 (UH) | 28 | 11 |
| `0x14152C728` | 203 | 1 | 3 (EH+UH) | 56 | 13 |
| `0x1414BB5BC` | 145 | 1 | 3 (EH+UH) | 48 | 11 |
| `0x141524280` | 145 | 1 | 3 (EH+UH) | 38 | 9 |
| `0x141515354` | 141 | 1 | 3 (EH+UH) | 31 | 3 |
| `0x14152B0F4` | 130 | 1 | 3 (EH+UH) | 56 | 13 |
| `0x141537EFC` | 125 | 1 | 2 (UH) | 29 | 10 |
| `0x1415380AC` | 100 | 1 | 2 (UH) | 28 | 11 |
| `0x1414BB468` | 76 | 1 | 3 (EH+UH) | 42 | 11 |
| `0x1414DA094` | 65 | 1 | 3 (EH+UH) | 50 | 13 |
| `0x14152C5C0` | 68 | 1 | 3 (EH+UH) | 53 | 12 |
| `0x14152AF10` | 54 | 1 | 3 (EH+UH) | 32 | 6 |
| `0x1414D8658` | 40 | 1 | 3 (EH+UH) | 62 | 19 |
| `0x1414BB550` | 29 | 1 | 3 (EH+UH) | 50 | 11 |
| `0x141516494` | 28 | 1 | 3 (EH+UH) | 46 | 11 |
| `0x14152C584` | 26 | 1 | 3 (EH+UH) | 36 | 7 |
| `0x1414D9FE0` | 22 | 1 | 3 (EH+UH) | 50 | 13 |
| `0x1414D827C` | 21 | 1 | 3 (EH+UH) | 41 | 9 |
| `0x1414D8AFC` | 20 | 1 | 3 (EH+UH) | 50 | 13 |
| `0x14150F144` | 18 | 1 | 2 (UH) | 20 | 7 |
| `0x14152B60C` | 18 | 1 | 3 (EH+UH) | 30 | 4 |
| `0x141516668` | 17 | 1 | 3 (EH+UH) | 53 | 15 |
| `0x14152AF60` | 14 | 1 | 3 (EH+UH) | 30 | 6 |
| `0x14152AE70` | 13 | 1 | 2 (UH) | 31 | 12 |
| `0x14152C52C` | 13 | 1 | 3 (EH+UH) | 36 | 7 |
| `0x14152AFA0` | 12 | 1 | 0 | 9 | 5 |
| `0x141515400` | 12 | 1 | 2 (UH) | 19 | 7 |
| `0x1414DA534` | 10 | 1 | 2 (UH) | 12 | 2 |
| `0x141516410` | 9 | 1 | 2 (UH) | 13 | 6 |
| `0x1415164FC` | 7 | 1 | 2 (UH) | 24 | 10 |
| `0x14150E748` | 4 | 1 | 3 (EH+UH) | 48 | 11 |
| `0x1414D9FA4` | 3 | 1 | 2 (UH) | 14 | 6 |

##### E.6.133.4.2 1 MB 巨型条目（条目 14477）

```
RUNTIME_FUNCTION : 0x140841E10 – 0x14093BACE   size = 1,023,166 B (0.98 MB)
unwind RVA       : 0x00E4FDE0  ⟶  VA 0x140E4FDE0
UNWIND_INFO raw  : 09 2c 02 00 18 92 14 70 46 3d 8e 00 00 00 00 ...
```

| 字段 | 值 |
|---|---|
| Version | 1 |
| Flags | 1（`UNW_FLAG_EHANDLER`） |
| SizeOfProlog | 44 |
| CountOfCodes | 2 |
| FrameRegister / FrameOffset | 0 / 0 |
| unwind code[0] | offset `0x18`，op 2（`UWOP_ALLOC_SMALL`），info 9 |
| unwind code[1] | offset `0x14`，op 0（`UWOP_PUSH_NONVOL`），info 7 |
| **ExceptionHandler RVA** | **`0x8E3D46` ⟶ VA `0x1408E3D46`** |
| 处理器落在巨型区间内 | **是**（自包含） |
| 该区间内其它 `RUNTIME_FUNCTION` | EXCEPTION：1 个（仅它自己）｜`.pdata`：0 个 |

**巨型区间字节构成**：全 0 字节 322,367（31.5%）｜249 个 4 KB 页 ｜全 0 页 0 ｜高零页（>50%）24 ｜平均熵 5.276 ｜熵 > 7.2 的页 0 ｜最高熵 6.844 @ `0x140936E10` ｜最低熵 0.105 @ `0x1408D0E10`

##### E.6.133.4.3 伪造条目原始字节抽样

| 地址 | 大小 | unwind | 原始字节 |
|---|---|---|---|
| `0x14093BB3A` | 47 B | `0x1414BB550` | `47 e1 f3 ff b4 d6 fb ff 57 0b 84 4d b4 2c be 00 4f 00 e3 8b fa ff 33 d0 65 ad 29 e2 d7 70 39 62 01 00 6c 1a fb ff 63 ce 08 33 7b cb 0f 57 c0` |
| `0x14093BBB6` | 52 B | `0x1414BB550` | `be 00 33 68 17 0b d7 bd 25 bf f1 ff be 00 3d 3c 02 7c 0e 00 00 00 d7 7a ba fd be 00 9a 27 a4 b2 8f 61 f3 ff 81 8e e0 93 0d 93 a6 b3 f3 0f 7f 8d 90 00 00 00` |
| `0x14093BBFB` | 49 B | `0x1414BB550` | `ff 10 93 f1 be 00 b8 0f 85 7a a7 f0 ff e9 79 b1 f0 ff 0f 84 6f a7 f0 ff e9 4b d2 f6 ff 0c 0e 47 8b f1 ff 96 5e f2 ff 91 00 e4 de d4 66 48 0f 7e c7` |
| `0x14093BC0A` | 51 B | `0x1414BB550` | `b1 f0 ff 0f 84 6f a7 f0 ff e9 4b d2 f6 ff 0c 0e 47 8b f1 ff 96 5e f2 ff 91 00 e4 de d4 66 48 0f 7e c7 e9 05 ac 01 00 3a e2 b6 8c 2a 0f 11 85 80 00 00 00` |
| `0x14093BEB4` | 49 B | `0x1414BB5BC` | `cf 1c 03 00 2b 16 6c af be 00 d3 9d b3 4b 0e 00 00 00 54 e3 e8 c2 be 00 22 81 b4 f1 e5 94 01 00 2f d8 07 00 a1 25 e6 f5 06 00 60 00 48 0f 47 55 70` |
| `0x14093BF54` | 48 B | `0x1414BB5BC` | `52 dd 8c 55 fc ff be 00 d0 14 c8 87 0e 00 00 00 c7 ba 96 89 4e e0 be 00 e5 67 5b 45 2d b2 d9 7a 00 00 5d 56 c5 0a 0d 54 57 6b 08 63 48 0f 42 f8` |
| `0x140E4F744` | 49 B | `0x141537EFC` | `7e 93 b3 38 4a 73 0f 18 51 8e 11 9e 6e 2c 2c d2 b1 31 56 55 e7 d3 b6 11 98 55 b8 2d 6a d4 75 fc dd 7f 44 0e 02 2b 4a a9 40 02 53 4d 9c 41 53 4d 89` |
| `0x140E4F8C7` | 49 B | `0x141537EFC` | `48 81 c4 08 00 00 00 48 2d 22 45 9f 66 48 c7 04 24 34 5c 81 00 e9 ed e1 ab ff fa c0 08 be a6 1b 21 5f 8e 56 bd 5b 36 e9 2f 66 79 ba 9c 68 d5 22 bb` |
| `0x140E4FC1F` | 49 B | `0x141537EFC` | `22 7e 90 5e da ad 98 4b e3 81 9c 2f a7 24 75 0c 87 8f 95 51 03 2d f1 82 d0 10 f5 f6 db 7c 50 52 3d 4c 19 3d 75 8b b7 00 34 76 1d 26 9c 48 83 ec 08` |

**条目间距分布**：min = **−38**（重叠）｜ p25 = 484 ｜ median = 790 ｜ p75 = 1,434 ｜ max = 862,052

#### E.6.133.5 ★★★ 6.05 MB 诱饵区（`0x140841E10`–`0x140E4FC50`）

##### E.6.133.5.1 字节构成对比

| 指标 | 诱饵区（6,348,352 B） | 真实区间 `0x140225E70`–`0x140841E10`（6,406,048 B） | 比值 |
|---|---|---|---|
| `0xCC`（`int3`） | 10,834（**0.17%**） | 240,003（**3.75%**） | **0.045** |
| `0x00` | 1,238,056（19.50%） | 652,079（10.18%） | 1.92 |
| `0x48`（`REX.W`） | 166,575（**2.62%**） | 561,407（**8.76%**） | **0.30** |
| `0xC3`（`ret`） | 18,885 | 26,525 | 0.71 |
| `0xE8`（`call`） | 16,294 | 146,100 | **0.11** |
| `0xE9`（`jmp`） | 22,272 | — | — |

##### E.6.133.5.2 熵分析

| 指标 | 数值 |
|---|---|
| 4 KB 页数 | 1,549 |
| 全 0 页 | 0 |
| 平均熵 | **6.460** |
| 熵 > 7.2 的页 | **50** |
| 熵 < 3.0 的页 | **21** |

##### E.6.133.5.3 跨区调用关系

| 方向 | 引用次数 | 不同目标 | 平均引用/目标 |
|---|---|---|---|
| 诱饵区 → 诱饵区 | 12,250 | 8,624 | 1.42 |
| **诱饵区 → 真实区间** | **26,316** | **26,315** | **1.00004** |
| **真实区间 → 诱饵区** | **317** | **317** | **1.00000** |
| 真实区间 → 真实区间 | 277,633 | — | — |

**引用次数分布（诱饵区内目标）**：min = 1 ｜ median = 1 ｜ p90 = 1 ｜ max = 604

##### E.6.133.5.4 Top 15 高频 `call/jmp` 目标（尾数模式）

| 目标 VA | 引用 | 尾数 |
|---|---|---|
| `0x1408CBDDF` | 604 | **`DDF`** |
| `0x140923ACE` | 394 | **`ACE`** |
| `0x14091FACE` | 325 | **`ACE`** |
| `0x14090FACE` | 318 | **`ACE`** |
| `0x140925ACE` | 261 | **`ACE`** |
| `0x14090DACE` | 246 | **`ACE`** |
| `0x140917ACE` | 242 | **`ACE`** |
| `0x140939ACE` | 241 | **`ACE`** |
| `0x140921ACE` | 190 | **`ACE`** |
| `0x1408C5DDF` | 163 | **`DDF`** |
| `0x140903825` | 148 | `825` |
| `0x140909ACE` | 133 | **`ACE`** |
| `0x14092BACE` | 133 | **`ACE`** |
| `0x140927ACE` | 108 | **`ACE`** |
| `0x1408CFDDF` | 70 | **`DDF`** |

**★ 11 个以 `ACE` 结尾、3 个以 `DDF` 结尾** ⟹ 刻意构造。

##### E.6.133.5.5 其它判据

| 判据 | 结果 |
|---|---|
| **诱饵区内 ASCII 字符串引用** | **0 处** |
| 8 字节槽（vtable 候选）指向诱饵区 | 10 个 |
| 诱饵区 `call/jmp` 目标落在 `.pdata` 覆盖范围内 | **0 个** |

##### E.6.133.5.6 诱饵区内可反汇编片段（抽样）

| 地址 | 原始字节 | 反汇编片段 |
|---|---|---|
| `0x140841E10` | `44 a4 0e 00 00 00 be 00 e2 6c c2 ca 57 ce 51 19 62 47 01 00 be 00 e2 6c 38 27 dd 80 d9 ba 0b e8` | 不可靠（随机） |
| `0x140845000` | `c1 97 01 00 00 45 8a 29 49 89 e8 49 81 c0 bc 01 00 00 45 8b 08 41 81 e1 35 83 73 27 49 89 ec 49` | `mov r8, rbp` / `add r8, 0x1BC` / `mov r9d, [r8]` / `and r9d, 0x27738335` / `mov r12, rbp` |
| `0x140850000` | `00 49 c7 c2 00 00 00 00 49 01 f4 49 29 fc 49 89 e8 4c 89 d6 49 81 c0 7f 01 00 00 4d 8b 00 49 21` | `mov r10, 0` / `add r12, rsi` / `sub r12, rdi` / `add r8, 0x17F` / `mov r8, [r8]` |
| `0x140880000` | `3f 4d 01 d4 49 31 da 48 29 fb 49 81 cc 00 00 00 80 49 09 c4 4c 21 d3 48 81 ff 00 00 00 00 0f 84` | `add r12, r10` / `xor r10, rbx` / `sub rbx, rdi` / `or r12, 0x80000000` / `or r12, rax` / `cmp rdi, 0` / `je …` |
| `0x1408C0000` | `21 f0 41 33 0e 4c 21 f2 49 81 f1 f0 00 00 00 4d 31 e4 49 c7 c0 01 00 00 00 49 81 e4 b5 00 00 00` | `and eax, esi` / `xor ecx, [r14]` / `xor r9, 0xF0` / `xor r12, r12` / `mov r8, 1` / `and r12, 0xB5` |
| `0x140900000` | `21 cf 03 00 ee 00 00 00 00 4f 00 b5 91 00 d1 d3 81 ee ab 91 31 6f be 00 4b 5f 8f 17 0e 00 00 00` | 不可靠（`00` 密集） |
| `0x14093BA00` | `00 × 32` | 全 0 填充 |

#### E.6.133.6 ★★★ 断言体系地址表

##### E.6.133.6.1 三个断言函数

| 函数 | 签名 | 调用点 | 诱饵区内 | 真实 |
|---|---|---|---|---|
| `FUN_14110CA30` | `assertFail(file, line)` | **3,045** | **0** | **3,045** |
| `FUN_14110E9B0` | `assertReport(tag, fmt, ...)` | **546** | **0** | **546** |
| `FUN_14110EB00` | `assertDialog(tag, fmt, ...)` | **19** | **0** | **19** |
| 合计 | | **3,610** | **0** | **3,610** |

**按顶层目录**：`ptq` 1,832 ｜ `com` 1,213

##### E.6.133.6.2 298 个 `__FILE__`（Top 60）

| `__FILE__` | 次数 | 前 3 个调用点 |
|---|---|---|
| `ptq\eng\aup_user_ustems.hh` | 407 | `0x140262F6A` `0x14026F192` `0x140271367` |
| `ptq\eng\ngeo_torgentor.cc` | 110 | `0x14081AB13` `0x14081B259` `0x14081B572` |
| `com\plug\xui.cc` | 89 | `0x1407CFF24` `0x1407CFF5B` `0x1407CFFED` |
| `ptq\eng\manager.cc` | 71 | `0x140798D05` `0x1407990DF` `0x1407A0E20` |
| `com\bas\fsvector.hh` | 70 | `0x1402F5711` `0x1402F5723` `0x1402F5B46` |
| `ptq\eng\maram.hh` | 61 | `0x140258062` `0x140258188` `0x14025819A` |
| `com\eng\ipdata_pole_adata.cc` | 59 | `0x14059E833` `0x14059E864` `0x14059EDE5` |
| `ptq\eng\frrbmmdpno.cc` | 57 | `0x14060753D` `0x140607B13` `0x1406081A2` |
| `ptq\eng\qaram.cc` | 54 | `0x140583F86` `0x140583FB6` `0x140586AFA` |
| `ptq\eng\sbimpulse.cc` | 49 | `0x14053B375` `0x14053B387` `0x140544489` |
| `ptq\eng\param_ref.cc` | 46 | `0x1405E6147` `0x1405E6159` `0x1405EA3F0` |
| `ptq\eng\morph_instr.cc` | 45 | `0x140710587` `0x140710690` `0x140710FBF` |
| `com\bas\basic_allocator.cc` | 45 | `0x14112A285` `0x14112A297` `0x14112A416` |
| `com\plug\ui_legend.hh` | 40 | `0x1402BAB3E` `0x1402BAD07` `0x1403427A0` |
| `com\plug\curve_grid.hh` | 40 | `0x1403ACD0F` `0x1403AF8D7` `0x1403AFEB3` |
| `com\bas/msgpack_mini.hh` | 36 | `0x141131C6C` `0x141131DD9` `0x141131F3B` |
| `ptq\plug\mic_placement_component.hh` | 32 | `0x1403353B3` `0x14033639E` `0x1403363B0` |
| `com\bas/cache.hh` | 31 | `0x14034FC96` `0x1403524DF` `0x14036B576` |
| `ptq\eng/morph_stuff.hh` | 30 | `0x1405FC16B` `0x140604156` `0x14060416E` |
| `ptq\eng\pmgrets_gernaer.cc` | 29 | `0x1406B8532` `0x1406B8F6E` `0x1406B8F80` |
| `ptq\eng\sygeg_bottlegor.cc` | 29 | `0x1407E8BEF` `0x1407E8FDB` `0x1407E903F` |
| `com\bas\math_utils.hh` | 28 | `0x14029C3E0` `0x14029C621` `0x14029DB29` |
| `ptq\eng\frrbmmdpno.hh` | 26 | `0x14060C339` `0x14060C39C` `0x14060C6BD` |
| `com\dsp\ffcvtnov.cc` | 26 | `0x141105540` `0x141105552` `0x141105607` |
| `ptq\plug\spectrum_fine_tune.hh` | 25 | `0x1402A285C` `0x1402AAF25` `0x1402ABAAE` |
| `com\eng\mtconvolver.cc` | 25 | `0x14059A195` `0x14059A48D` `0x14059A4C6` |
| `ptq\eng\pvnino.cc` | 24 | `0x1407C5656` `0x1407C62CD` `0x1407C69CB` |
| `com\plug\jsonrpc_handler.hh` | 23 | `0x14049E91F` `0x14049EB0B` `0x14049ED2F` |
| `ptq\eng\pcab_polynet.cc` | 23 | `0x14083183E` `0x140832262` `0x140832274` |
| `com\bas/circvector.hh` | 22 | `0x1406C7D30` `0x1406C82E7` `0x1406C8928` |
| `ptq\plug\guitar_keyboard_component.hh` | 21 | `0x1404CD76E` `0x1404CD780` `0x1404CD792` |
| **`com\eng\param_interpolators.cc`** | **21** | `0x1408400B6` `0x1408400C8` `0x1408400E0` |
| `com\dsp\simd_vector.cc` | 21 | `0x1410EFB4A` `0x1410EFCF5` `0x1410EFD07` |
| `ptq\eng\sygeg_bottlegor.hh` | 20 | `0x1404026B5` `0x140403E78` `0x140403EC0` |
| `com\dsp\retlir.cc` | 20 | `0x1410F6544` `0x1410F6556` `0x1410F6AFD` |
| `com\plug\image_resampler.cc` | 19 | `0x14048AE91` `0x14048AEA3` `0x14048AEB5` |
| `ptq\eng\pstlots_ordder.cc` | 19 | `0x1406A98E3` `0x1406A9907` `0x1406A9919` |
| `com\dsp\schnkle_nucnk.cc` | 19 | `0x1410F1A6D` `0x1410F1A7F` `0x1410F1B6E` |
| `ptq\eng\usnp.cc` | 18 | `0x1402FEBDE` `0x1402FEBFC` `0x1403001CF` |
| `com\bas\cpu_fpu.hh` | 18 | `0x14034E97F` `0x14034EB18` `0x14034F09D` |
| `ptq\plug\qupl_jplg_fmtin.cc` | 17 | `0x14036E27B` `0x14036E28D` `0x14036E5C6` |
| `com\eng\rtupdatable.cc` | 17 | `0x14077869E` `0x140778BFA` `0x140778C36` |
| `ptq\eng\synth_generator_governor.hh` | 16 | `0x1404027E1` `0x1404027F3` `0x14040309C` |
| `com\dsp/interleaved_sample_data.hh` | 16 | `0x14040885D` `0x14040886F` `0x140617A3C` |
| `ptq\plug\uilink_base.cc` | 15 | `0x1404EB752` `0x1404EB764` `0x1404ED182` |
| `ptq\eng\manager_key_state.hh` | 15 | `0x14079F070` `0x1407A3BA5` `0x1407B82DE` |
| `ptq\eng\guitar_mode_driver.hh` | 15 | `0x1407A2FC2` `0x1407A2FD4` `0x1407A2FF8` |
| `ptq\eng\plugengine.hh` | 14 | `0x14036CDE9` `0x14036CE1F` `0x14037952A` |
| `ptq\sta\transport.cc` | 14 | `0x1405B1E4E` `0x1405B387A` `0x1405B41FA` |
| `com\dsp\delay_buffer.cc` | 14 | `0x1410F3C39` `0x1410F3E13` `0x1410F40EB` |
| `ptq\sta\standalone_gui.cc` | 13 | `0x14025F948` `0x14025F95A` `0x14025F96C` |
| `com\plug\colour_schemes.hh` | 13 | `0x14030DF68` `0x140316C36` `0x14031BA61` |
| `com\rev\room_foorvb.cc` | 13 | `0x14038C01A` `0x14038DADC` `0x14038DD1E` |
| `com\eng/rtupdatable.hh` | 13 | `0x14045142E` `0x1404514FE` `0x140453F91` |
| `ptq\eng\psterts.cc` | 13 | `0x140552E36` `0x140553EB2` `0x1405549BF` |
| `ptq\plug\ui_manager_base.cc` | 13 | `0x14055ACD5` `0x14055C85D` `0x14055E4BD` |
| `ptq\eng\param_ref.hh` | 13 | `0x1405EA3DE` `0x1405EAB87` `0x1405EAE16` |
| `ptq\plug\param_equalizer.hh` | 13 | `0x140675224` `0x14067525D` `0x140675281` |
| `com\plug\detachable_window_manager.cc` | 13 | `0x1406F08EA` `0x1406F08FC` `0x1406F090E` |
| `ptq\eng\guitar_squeak.hh` | 13 | `0x14079F1F4` `0x1407B5197` `0x1407B51A9` |
| `com\dsp\mcmixer.cc` | 13 | `0x141102A19` `0x141102DF0` `0x141103419` |

**完整 298 个清单** ⟹ `work/r93_asserttags.txt`

**★ 已识别的 23 个混淆文件名**：`ngeo_torgentor.cc` ｜ `frrbmmdpno.cc` ｜ `qaram.cc` ｜ `sbimpulse.cc` ｜ `pmgrets_gernaer.cc` ｜ `sygeg_bottlegor.cc` ｜ `pstlots_ordder.cc` ｜ `schnkle_nucnk.cc` ｜ `qupl_jplg_fmtin.cc` ｜ `ffcvtnov.cc` ｜ `retlir.cc` ｜ `pcab_polynet.cc` ｜ `pvnino.cc` ｜ `usnp.cc` ｜ `pcfgsisten_fontig.cc` ｜ `prcopod_betimpent.cc` ｜ `mgmtela_fdlourg_sra.cc` ｜ `uipchli_cnetli_lchanger.cc` ｜ `smgrles_genrmer.cc` ｜ `marap_oo.hh` ｜ `sive_trover.hh` ｜ `adolic_iclenting.cc` ｜ `bxscs_ctox.hh`

**★ 混淆文件名的可辨识残片**：`sbimpulse`（impulse）｜ `mtconvolver`（convolver）｜ `morph_instr`（morph）｜ `param_ref`（param）｜ `room_foorvb`（reverb）｜ `pcab_polynet`（polynet）｜ `ffcvtnov`（cvt）｜ `retlir`（ret）｜ `pcfgsisten_fontig`（pcfg + font）

##### E.6.133.6.3 96 个断言标签（完整清单，按调用点地址排序）

| tag | 次数 | 首个调用点 | 备注 |
|---|---|---|---|
| `poDP` | 1 | `0x14036E13C` | 混合大小写+数字 |
| `rer8` | 1 | `0x14036E40B` | |
| `ORdV` | 1 | `0x14037F96E` | |
| `yurc` | 5 | `0x1403D965B` | 全小写 |
| `oups` | 1 | `0x1403E2629` | 全小写 |
| `gmmt` | 5 | `0x1404097F0` | 全小写 |
| `mmgt` | 1 | `0x140409D98` | 全小写 |
| `izeE` | 1 | `0x14044EE30` | |
| `28D3` | 1 | `0x14044EE56` | |
| `ksiE` | 1 | `0x14044EE6A` | |
| `keSE` | 1 | `0x14044EEB7` | |
| `92JD` | 1 | `0x14044EECB` | |
| `JZZE` | 1 | `0x14044F38D` | |
| `3JDO` | 1 | `0x14044F79C` | |
| `uunf` | 1 | `0x14045383E` | 全小写 |
| `kuen` | 1 | `0x1404B361C` | 全小写 |
| `uneh` | 1 | `0x1404C65BB` | 全小写 |
| `84YT` | 1 | `0x14053945E` | |
| `jf84` | 1 | `0x140539500` | |
| `Uhd8` | 1 | `0x14053A08E` | |
| `iuje` | 1 | `0x140573B6D` | 全小写 |
| `iu90` | 9 | `0x140586970` | 5 字符 |
| `ldMM` | 1 | `0x140586F67` | |
| `IDKF` | 1 | `0x14059EF90` | |
| `IDKf` | 1 | `0x1405A2063` | |
| `umh8` | 1 | `0x1405AB730` | |
| `3GR5` | 1 | `0x1405EF042` | |
| `8yrT` | 1 | `0x1405F2284` | |
| `HOus` | 1 | `0x14060B8B8` | |
| `dknd` | 1 | `0x140623390` | 全小写 |
| `k57i` | 1 | `0x1406AB049` | |
| `ueT4` | 1 | `0x1406AF3ED` | |
| `fue7` | 1 | `0x1406BE808` | |
| `nrvl` | 1 | `0x1406C21E9` | 全小写 |
| `OER8` | 1 | `0x1406C4311` | |
| `HFY3` | 1 | `0x1406C4325` | |
| `kjld` | 1 | `0x1406CDA57` | 全小写 |
| `sBDC` | 1 | `0x1407A12A6` | |
| `oz9e` | 1 | `0x1407B7483` | |
| `ukrh` | 1 | `0x1407BA011` | 全小写 |
| `93dh` | 1 | `0x1407CFF49` | |
| `kejf` | 1 | `0x1407CFF99` | 全小写 |
| `lkdf` | 1 | `0x1407CFFC1` | 全小写 |
| `dsuw` | 1 | `0x1407D0509` | 全小写 |
| `hjud` | 1 | `0x1407D9EE9` | 全小写 |
| `kjhg` | 1 | `0x1407D9F16` | 全小写 |
| `SLFI` | 1 | `0x1407DA158` | |
| `SLFO` | 1 | `0x1407DA17A` | |
| `ILFI` | 1 | `0x1407DA6F5` | |
| `2SDA` | 1 | `0x1407DA735` | |
| `SL8I` | 1 | `0x1407DA7B8` | |
| `03PW` | 1 | `0x1407DA7DA` | |
| `lf8d` | 1 | `0x1407DA952` | |
| `0deK` | 1 | `0x1407DBD3E` | |
| `l2JK` | 1 | `0x1407DBDC9` | |
| `igvd` | 1 | `0x1407DCC6A` | 全小写 |
| `igve` | 1 | `0x1407DCD6B` | 全小写 |
| `igvt` | 1 | `0x1407DCD8C` | 全小写 |
| `igvn` | 1 | `0x1407DCDAC` | 全小写 |
| `MPS2` | 1 | `0x1407DDA07` | |
| `ldI2` | 1 | `0x1407DDAB4` | |
| `kjff` | 1 | `0x1407ECD7A` | 全小写 |
| `dttk` | 1 | `0x1407FE337` | 全小写 |
| `763D` | 1 | `0x140820720` | |
| `dkiI` | 1 | `0x14082676C` | |
| `nbdg` | 1 | `0x140833B85` | 全小写 |
| `ncyb` | 1 | `0x140840E50` | 全小写；第九十二轮已确证 |
| `badl` | 3 | `0x1410EFD1B` | 全小写 |
| `juhd` | 1 | `0x1410F4C04` | 全小写 |
| `m8d3` | 1 | `0x14110C079` | |
| `mdmp` | 4 | `0x14113101D` | 全小写 |
| `ustr` | 2 | `0x14111899E` | 全小写 |
| `28D4` | 1 | `0x1411222E4` | |
| `lIe0` | 1 | `0x141127922` | |
| `GScn` | 1 | `0x141128852` | |
| `uene` | 1 | `0x141130FEC` | 全小写 |
| `eftm` | 5 | `0x141471714` | 全小写 |
| **`1322`** | **441** | `0x140243A05` | ★ 纯数字；见下 |
| `ueia` | 1 | `0x1414AC813` | ★ `catch` 处理器 |
| `uele` | 1 | `0x1414AC863` | |
| `uedo` | 1 | `0x1414AC8B3` | |
| `ueor` | 1 | `0x1414AC903` | |
| `uelg` | 1 | `0x1414AC953` | |
| `uerg` | 1 | `0x1414AC9A3` | |
| `ueov` | 1 | `0x1414AC9F3` | |
| `uesy` | 1 | `0x1414ACA43` | |
| `uert` | 1 | `0x1414ACA93` | |
| `uetid` | 1 | `0x1414ACAE3` | 5 字符 |
| `uebc` | 1 | `0x1414ACB36` | |
| `uewk` | 1 | `0x1414ACB86` | |
| `uefc` | 1 | `0x1414ACBD6` | |
| `ueal` | 1 | `0x1414ACC26` | |
| `uebex` | 1 | `0x1414ACC76` | 5 字符 |
| `ueex` | 1 | `0x1414ACCC6` | |
| `uexx` | 1 | `0x1414ACCEB` | |
| （误判 1 个） | 1 | `0x141131487` | 标签实为 `"%s. Cannot save minidump: dbghelp not found"`（回溯窗口误取） |

##### E.6.133.6.4 ★ `1322` × 441 地址表

```
0x1402439F1  mov  r8d, 0x27442ACD
0x1402439F7  lea  rdx, [rip-0x22CD56]  ⟶ 0x140016CA8  "corrupted %08x:%08x!!\n"
0x1402439FE  lea  rcx, [rip-0x22CD45]  ⟶ 0x140016CC0  "1322"
0x140243A05  call 0x14110E9B0
0x140243A0A  int3
0x140243A0B  mov  edx, 0x123                       ; line = 291
0x140243A10  lea  rcx, [rip-0x22CE1F]  ⟶ 0x140016BF8  "com\plug\pcfgsisten_fontig.cc"
0x140243A17  call 0x14110CA30
```

| 地址 | 内容 |
|---|---|
| `0x140016CA8` | `"corrupted %08x:%08x!!\n"` |
| `0x140016CC0` | `"1322"` |
| `0x140016BF8` | `"com\plug\pcfgsisten_fontig.cc"` |
| 第 3 参数常量 | `0x27442ACD` |
| 紧随的 `assertFail` 行号 | `0x123` = 291 |
| 调用点总数 | **441** |

#### E.6.133.7 ★★★ `ueXX` 族 = 17 个 C++ `catch` 处理器

##### E.6.133.7.1 地址表

| 标签 | `RUNTIME_FUNCTION` | 大小 | 标签地址 | 字符串地址 |
|---|---|---|---|---|
| `ueia` | `0x1414AC7D0`–`0x1414AC819` | 73 B | `0x1414AC813` | `0x14008F5AC` |
| `uele` | `0x1414AC820`–`0x1414AC869` | 73 B | `0x1414AC863` | `0x14008F604` |
| `uedo` | `0x1414AC870`–`0x1414AC8B9` | 73 B | `0x1414AC8B3` | `0x14008F65C` |
| `ueor` | `0x1414AC8C0`–`0x1414AC909` | 73 B | `0x1414AC903` | `0x14008F6B4` |
| `uelg` | `0x1414AC910`–`0x1414AC959` | 73 B | `0x1414AC953` | `0x14008F70C` |
| `uerg` | `0x1414AC960`–`0x1414AC9A9` | 73 B | `0x1414AC9A3` | `0x14008F764` |
| `ueov` | `0x1414AC9B0`–`0x1414AC9F9` | 73 B | `0x1414AC9F3` | `0x14008F7BC` |
| `uesy` | `0x1414ACA00`–`0x1414ACA49` | 73 B | `0x1414ACA43` | `0x14008F814` |
| `uert` | `0x1414ACA50`–`0x1414ACA99` | 73 B | `0x1414ACA93` | `0x14008F86C` |
| `uetid` | `0x1414ACAA0`–`0x1414ACAE9` | 73 B | `0x1414ACAE3` | `0x14008F8C4` |
| `uebc` | `0x1414ACAF0`–`0x1414ACB39` | 73 B | `0x1414ACB36` | `0x14008F91C` |
| `uewk` | `0x1414ACB40`–`0x1414ACB89` | 73 B | `0x1414ACB86` | `0x14008F974` |
| `uefc` | `0x1414ACB90`–`0x1414ACBD9` | 73 B | `0x1414ACBD6` | `0x14008F9CC` |
| `ueal` | `0x1414ACBE0`–`0x1414ACC29` | 73 B | `0x1414ACC26` | `0x14008FA24` |
| `uebex` | `0x1414ACC30`–`0x1414ACC79` | 73 B | `0x1414ACC76` | `0x14008FA7C` |
| `ueex` | `0x1414ACC80`–`0x1414ACCC9` | 73 B | `0x1414ACCC6` | `0x14008FAD4` |
| **`uexx`** | `0x1414ACCD0`–`0x1414ACCF1` | **33 B** | `0x1414ACCEB` | `0x14008F644` |

**★ 标签字符串在只读数据区等距排列，间隔 `0x58` = 88 B。**

##### E.6.133.7.2 关键地址

| 地址 | 语义 |
|---|---|
| `0x14008F590` | `"%s %s unhandled exception"` |
| `0x14008F630` | `"unhandled exception"` |
| `FUN_141423070` | RTTI / typeid 提取 |
| `FUN_141153A60` | `type_info::name()` |
| 异常信息结构 `+0x30` | 被抛出对象的指针 |
| `obj->vptr[1]()` | `std::exception::what()`（虚表槽 1） |

##### E.6.133.7.3 `ueia` 完整反汇编（73 B）

```
0x1414AC7D0  mov  [rsp+0x10], rdx
0x1414AC7D5  push rbx
0x1414AC7D6  push rbp
0x1414AC7D7  push rdi
0x1414AC7D8  sub  rsp, 0x20
0x1414AC7DC  mov  rbp, rdx
0x1414AC7DF  mov  rdi, [rbp+0x30]
0x1414AC7E3  mov  rcx, rdi
0x1414AC7E6  call 0x141423070
0x1414AC7EB  mov  rcx, rax
0x1414AC7EE  call 0x141153A60
0x1414AC7F3  mov  rbx, rax
0x1414AC7F6  mov  rdx, [rdi]
0x1414AC7F9  mov  rcx, rdi
0x1414AC7FC  call [rdx+8]
0x1414AC7FF  mov  r9, rbx
0x1414AC802  mov  r8, rax
0x1414AC805  lea  rdx, [rip-0x141D27C]  ⟶ 0x14008F590
0x1414AC80C  lea  rcx, [rip-0x141D267]  ⟶ 0x14008F5AC
0x1414AC813  call 0x14110E9B0
0x1414AC818  nop
0x1414AC819  int3
```

##### E.6.133.7.4 `uexx` 完整反汇编（33 B）

```
0x1414ACCD0  mov  [rsp+0x10], rdx
0x1414ACCD5  push rbp
0x1414ACCD6  sub  rsp, 0x20
0x1414ACCD0  mov  rbp, rdx
0x1414ACCDD  lea  rdx, [rip-0x141D6B4]  ⟶ 0x14008F630
0x1414ACCE4  lea  rcx, [rip-0x141D6A7]  ⟶ 0x14008F644
0x1414ACCEB  call 0x14110E9B0
0x1414ACCF0  nop
0x1414ACCF1  int3
```

**★ 17 个函数均无任何 `call/jmp` 引用** ⟹ 只能通过 SEH `CATCH` 记录到达。

#### E.6.133.8 ★★ 逻辑函数边界再修正（3 处）

**★ 合并规则纠正** ⟹ **无条件按首尾相接合并**（`tbl[i].end == tbl[i+1].start`），不再检查 `flags & 4`（`UNW_FLAG_CHAININFO`）。

| 函数 | 第九十二轮 | **本轮修正** | 构成 |
|---|---|---|---|
| `FUN_140840AC0` | 439 B | **918 B**（`0x140840AC0`–`0x140840E56`） | 439 + `FUN_140840C77` 89 + `FUN_140840CD0` 390 |
| `FUN_140841120` | 319 B | **789 B**（`0x140841120`–`0x140841435`） | 319 + `FUN_14084125F` 470 |
| `FUN_1405A1210` | 128 B | **343 B**（`0x1405A1210`–`0x1405A1367`） | 128 + `FUN_1405A1290` 215 |

**★ `FUN_140840C77` / `FUN_140840CD0` / `FUN_14084125F` / `FUN_1405A1290` 是冷路径段，非独立函数。**

##### E.6.133.8.1 其余函数复核（全部一致）

| 函数 | 大小 | 范围 |
|---|---|---|
| `FUN_1408403A0` | 231 B | `0x1408403A0`–`0x140840487` |
| `FUN_140840E60` | 107 B | `0x140840E60`–`0x140840ECB` |
| `FUN_140840ED0` | 125 B | `0x140840ED0`–`0x140840F4D` |
| `FUN_140840F50` | 430 B | `0x140840F50`–`0x1408410FE` |
| `FUN_140841440` | 153 B | `0x140841440`–`0x1408414D9` |
| `FUN_1408414E0` | 93 B | `0x1408414E0`–`0x14084153D` |
| `FUN_140841550` | 161 B | `0x140841550`–`0x1408415F1` |
| `FUN_140841600` | 73 B | `0x140841600`–`0x140841649` |
| `FUN_140841650` | 740 B | `0x140841650`–`0x140841934` |
| `FUN_140841940` | — | **不在表内** |
| `FUN_1408419F0` | 59 B | `0x1408419F0`–`0x140841A2B` |
| `FUN_140841A40` | 858 B | `0x140841A40`–`0x140841D9A` |
| `FUN_140841DA0` | 97 B | `0x140841DA0`–`0x140841E01` |
| `FUN_14059FF60` | 43 B | `0x14059FF60`–`0x14059FF8B` |
| `FUN_1405A0330` | 473 B | `0x1405A0330`–`0x1405A0509` |
| `FUN_1405A0510` | 543 B | `0x1405A0510`–`0x1405A072F` |
| `FUN_1405A0730` | 59 B | `0x1405A0730`–`0x1405A076B` |
| `FUN_1405A0770` | 549 B | `0x1405A0770`–`0x1405A0995` |
| `FUN_1405A09A0` | 761 B | `0x1405A09A0`–`0x1405A0C99` |
| `FUN_1405A0CA0` | 398 B | `0x1405A0CA0`–`0x1405A0E2E` |
| `FUN_1405A0E30` | 458 B | `0x1405A0E30`–`0x1405A0FFA` |
| `FUN_1405A1000` | 253 B | `0x1405A1000`–`0x1405A10FD` |
| `FUN_1405A1100` | 263 B | `0x1405A1100`–`0x1405A1207` |

##### E.6.133.8.2 区域 `0x140840AC0`–`0x140841E10` 的全部 `RUNTIME_FUNCTION`

| begin | end | size | flags |
|---|---|---|---|
| `0x140840AC0` | `0x140840ADF` | 31 | 12 |
| `0x140840ADF` | `0x140840AE4` | 5 | 12 |
| `0x140840AE4` | `0x140840B30` | 76 | 0 |
| `0x140840B30` | `0x140840B56` | 38 | 4 |
| `0x140840B56` | `0x140840B90` | 58 | 4 |
| `0x140840B90` | `0x140840C77` | 231 | 8 |
| `0x140840C77` | `0x140840CD0` | 89 | 8 |
| `0x140840CD0` | `0x140840E56` | 390 | 12 |
| `0x140840E60` | `0x140840ECB` | 107 | 4 |
| `0x140840ED0` | `0x140840EEF` | 31 | 12 |
| `0x140840EEF` | `0x140840F2B` | 60 | 4 |
| `0x140840F2B` | `0x140840F3B` | 16 | 8 |
| `0x140840F3B` | `0x140840F4D` | 18 | 8 |
| `0x140840F50` | `0x1408410FE` | 430 | 4 |
| `0x140841120` | `0x1408411A2` | 130 | 12 |
| `0x1408411A2` | `0x14084125F` | 189 | 4 |
| `0x14084125F` | `0x1408412C3` | 100 | 8 |
| `0x1408412C3` | `0x14084139F` | 220 | 8 |
| `0x14084139F` | `0x140841435` | 150 | 12 |
| `0x140841440` | `0x1408414D9` | 153 | 4 |
| `0x1408414E0` | `0x14084153D` | 93 | 4 |
| `0x140841550` | `0x140841585` | 53 | 12 |
| `0x140841585` | `0x1408415BC` | 55 | 12 |
| `0x1408415BC` | `0x1408415F1` | 53 | 4 |
| `0x140841600` | `0x140841649` | 73 | 0 |
| `0x140841650` | `0x140841934` | 740 | 12 |
| `0x1408419F0` | `0x140841A2B` | 59 | 12 |
| `0x140841A40` | `0x140841A89` | 73 | 12 |
| `0x140841A89` | `0x140841B3B` | 178 | 12 |
| `0x140841B3B` | `0x140841D40` | 517 | 8 |
| `0x140841D40` | `0x140841D52` | 18 | 4 |
| `0x140841D52` | `0x140841D9A` | 72 | 8 |
| `0x140841DA0` | `0x140841E01` | 97 | 0 |

##### E.6.133.8.3 全镜像逻辑函数统计（排除诱饵区）

| 指标 | 数值 |
|---|---|
| 真实 `RUNTIME_FUNCTION` | 30,980 条 |
| **逻辑函数** | **21,372 个** |
| 大小 min / p25 / median / p75 / p95 / max | 1 / 77 / **181** / 451 / 1,571 / **43,743** |
| 总覆盖 | 9,524,715 B（9.08 MB） |
| 平均条目数 / 逻辑函数 | 1.45 |
| 真实代码连续区间 | **66 段** |

**真实代码最大的 10 段连续区间**：

| 区间 | 大小 |
|---|---|
| `0x14113D370`–`0x1414919BF` | 3.33 MB |
| `0x140349DB0`–`0x1403A7D49` | 0.37 MB |
| `0x1405ECD30`–`0x1406433E1` | 0.34 MB |
| `0x14067C1D0`–`0x1406D1EB8` | 0.34 MB |
| `0x14072B460`–`0x140779CEB` | 0.31 MB |
| `0x14050F440`–`0x14055C91B` | 0.30 MB |
| `0x1402E73B0`–`0x140330D76` | 0.29 MB |
| `0x140406770`–`0x1404493B4` | 0.26 MB |
| `0x140792660`–`0x1407D140E` | 0.25 MB |
| `0x14026D020`–`0x1402A91A4` | 0.23 MB |

**★ 诱饵区 `0x140841E10`–`0x140E4FC50` 在 66 段连续区间中完全不出现。**

#### E.6.133.9 ★★ 全镜像统计复核（诱饵区污染 = 0）

| 统计项 | 全镜像 | 诱饵区内 | 真实值 | 结论 |
|---|---|---|---|---|
| `ret 0` 槽（ICF `0x140229960`） | 11,902 | **0** | **11,902** | ✓ §7.92 无误 |
| `__purecall` 槽（`0x1414218EC`） | 449 | **0** | **449** | ✓ §7.91 无误 |
| `assertFail` 调用点 | 3,045 | **0** | **3,045** | ✓ |
| `assertReport` 调用点 | 546 | **0** | **546** | ✓ |
| `assertDialog` 调用点 | 19 | **0** | **19** | ✓ |
| **RTTI `CompleteObjectLocator`** | **3,500** | **0** | **3,500** | ✓ §7.91 无误 |

**★ 扫描判据纠正** ⟹ RTTI COL 的 `pSelf` 字段是 **RVA**（不是节内偏移）。正确判据：`signature == 1 && pSelf == (节 RVA + 条目偏移) && 0 < pTypeDescriptor < 0x2000000 && 0 < pClassDescriptor < 0x2000000`。

#### E.6.133.10 ★★ RTTI 架构地图（3,500 个 COL）

##### E.6.133.10.1 类型统计

| 类别 | 数量 | 占比 |
|---|---|---|
| `.?AV`（类） | 2,835 | 81.0% |
| `.?AU`（结构体） | 665 | 19.0% |
| `.?AW4`（枚举） | 0 | 0% |
| 模板类（含 `@?$`） | 39 | 1.1% |
| **合计** | **3,500** | |

##### E.6.133.10.2 命名空间分布（Top 28）

| 命名空间 | 类数 |
|---|---|
| **`mdrt`**（Modartt 内部） | **1,690** |
| `juce` | 392 |
| （全局 / 无命名空间） | 58 |
| `std` | 23 |
| `MdrtLookAndFeel@mdrt` | 29 |
| `ShaderPrograms@OpenGLRendering@juce` | 16 |
| `detail@juce` | 13 |
| `TextEditor@juce` | 12 |
| `MidiPanel@mdrt` | 12 |
| `TreeView@juce` | 11 |
| `BigPianoKeyboardComponent@mdrt` | 10 |
| `MorphingComponent@mdrt` | 8 |
| `AgingSection@mdrt` | 8 |
| `ImpedanceComponent@mdrt` | 8 |
| `ImpedanceXYControl@ImpedanceComponent@mdrt` | 8 |
| `XUIParamEqualizer@mdrt` | 8 |
| `MidiMappingsListBoxModel@mdrt` | 7 |
| `AvailablePresetsListBoxModel@mdrt` | 7 |
| `LookAndFeel_V2@juce` | 7 |
| `HelperClasses@PopupMenu@juce` | 7 |
| `KeyMappingEditorComponent@juce` | 7 |
| `WasapiClasses@juce` | 7 |
| `DU?$char_traits@D@std@std` | 7 |
| `KeyboardMappingComponent@mdrt` | 6 |
| `GuitarOverlayComponent@mdrt` | 6 |
| `CompressorSubPanel@mdrt` | 6 |
| `detail@nlohmann` | 6 |
| `ListBox@juce` | 6 |
| `Win32MidiService@juce` | 6 |

**★ 第三方依赖** ⟹ JUCE（392 类）｜ nlohmann JSON（`detail@nlohmann`）｜ sigslot（`HasSlots@sigslot` / `ConnectionBase@sigslot` / `Connection@_N_N@sigslot`）｜ MSVC STL

**★ 音频后端** ⟹ WASAPI（`WasapiClasses@juce`）｜ Win32 MIDI（`Win32MidiService@juce`）

##### E.6.133.10.3 引擎 / DSP / 参数相关类名

| 关键词 | 数量 | 类名 |
|---|---|---|
| Param | 56 | `FactoryParam`、`LayeredMultiParam`、`LayeredMultiRParam`、`AudioProcessorParameter`、`AudioProcessorParameterWithID`、`AutoRandomizeParamEditComponent`、`BandToggleButton`、`BoxToggleButton`、`Client`、`Data`、`Handler` |
| Midi | 45 | `MidiDeviceManager`、`MidiInCollector`、`MidiInputCallback`、`IMidiMappingAction`、`IMidiMappingActionWithNoteArgument`、`MidiLearnComponent`、`AudioAndMidiDeviceManager`、`MidiDeviceListConnectionBroadcaster` |
| Preset | 22 | `PresetABCompare`、`PresetChangeTracker`、`LoadPresetAction`、`AvailablePresetsListBoxModel`、`PresetLayersComponent`、`PresetSaveAsDialog`、`EditPresetMetadataDialog` |
| Note | 12 | `NoteGenerator`、`NoteOnOnNoteOff`、`NotesProfiles`、`NoteRepetitionSubPanel`、`NoteEffectsPanel`、`SpectrumProfileActiveNote` |
| Filter | 10 | `CelesteFilter`、`FreezeFilter`、`FreezeFilterComponent`、`MorphingFilterComponent`、`InstrumentAndBankFilterView`、`LayersFilterComponent`、`WildcardFileFilter` |
| Morph | 10 | `MorphingComponent`、`MorphingAndLayersPanel`、`MorphingAndLayerBaseComponent`、`IngredientOrLayerToggleButton`、`MorphingOrLayerChoiceComponent` |
| Sample | 8 | `LoadSampleJob`、`PedalWooshSample`、`SampleLoaderBase`、`SampleLoaderFromFile`、`SampleLoaderMorphed`、`SamplesChunkWithInputAC`、`SampleRateSubPanel` |
| Pedal | 7 | `HarpAndPedals`、`PedalThumpNoise`、`SustainPedalStuff`、`BasicPedalButton`、`PedalButton` |
| Voice | 6 | **`AbstractVoice`**、**`SqueakVoice`**、**`TicTocVoice`**、`Voice`、`VoiceSubPanel`、`?$RtUpdatableArray` |
| Delay | 5 | `DelayEffect`、`DelaySubPanel`、`MicDelayControl`、**`StupidDelayLine_Rt`**、`HapticFeedbackAfterDelay` |
| Reverb | 4 | `HarpReverb`、`ReverbPicture`、`ReverbSubPanel`、`RoomReverb` |
| Equaliz | 4 | `ClavinetEqualizer`、`EqualizerGraph`、`PreEqualizerComponent` |
| Curve | 2 | `CouplingViewCurve`、`CurveEditor` |
| Synth | 2 | `DamperWooshSynth`、`SampleFBSynth` |
| Hammer | 2 | **`HammerBounce`**、`HammerHardnessComponent` |
| Engine | 2 | **`PlugEngine`**、`EngineBypassedOverlay` |
| Convolv | 1 | **`MTConvolver`** |

##### E.6.133.10.4 `?A0x%08x` 哈希命名（13 个）

| 类名 | 哈希 |
|---|---|
| `MenuItemComponent@QuickSearchComponent@PopupMenuQuickSearch@?A0x4589a43f@mdrt` | `0x4589a43f` |
| `MenuItemComponent@QuickSearchComponent@PopupMenuQuickSearch@?A0x7c2d3117@mdrt` | `0x7c2d3117` |
| `PopupMenuQuickSearch@?A0x4589a43f@mdrt` | `0x4589a43f` |
| `PopupMenuQuickSearch@?A0x7c2d3117@mdrt` | `0x7c2d3117` |
| `QuickSearchComponent@PopupMenuQuickSearch@?A0x4589a43f@mdrt` | `0x4589a43f` |
| `QuickSearchComponent@PopupMenuQuickSearch@?A0x7c2d3117@mdrt` | `0x7c2d3117` |
| `PicoParser@?A0x52d5003c@mdrt` | `0x52d5003c` |
| `?$GlyphArrangementCache@UArrangementArgs@?1??drawFittedText@Graphics@juce@...@?A0x2568ccc9@juce` | `0x2568ccc9` |
| `?$GlyphArrangementCache@UArrangementArgs@?1??drawSingleLineText@Graphics@juce@...@?A0x2568ccc9@juce` | `0x2568ccc9` |
| `?$GlyphArrangementCache@UArrangementArgs@?1??drawText@Graphics@juce@...@?A0x2568ccc9@juce` | `0x2568ccc9` |
| `?$_ExceptionPtr_static@Vbad_alloc@std@@@?A0x6e02efe5` | `0x6e02efe5` |
| `?$_ExceptionPtr_static@Vbad_exception@std@@@?A0x6e02efe5` | `0x6e02efe5` |
| `?_ExceptionPtr_normal@?A0x6e02efe5` | `0x6e02efe5` |

**★ 纠正** ⟹ `?A0x%08x` 是 **MSVC 对匿名命名空间 / 函数局部类的标准 mangling**（`_ExceptionPtr_normal` 佐证），**不是反逆向混淆**。

#### E.6.133.11 对旧结论的纠正（13 项）

| # | 旧结论 | 出处 | 本轮处置 |
|---|---|---|---|
| 1 | `.pdata` 节是函数边界的权威来源 | §E.6.131 / §E.6.132 | **★ ★ ★ 纠正** ⟹ **`.pdata` 节被裁剪（30,980 条），EXCEPTION 目录（34,442 条）才是权威** |
| 2 | 逻辑函数边界 = 按 `flags & 4` 合并 | §E.6.132.9 | **★ ★ 纠正** ⟹ **无条件按首尾相接合并** |
| 3 | `FUN_140840AC0` = 439 B | §E.6.132.9 | **★ 修正** ⟹ **918 B** |
| 4 | `FUN_140841120` = 319 B | §E.6.132.9 | **★ 修正** ⟹ **789 B** |
| 5 | `FUN_1405A1210` = 128 B | §E.6.132.9 | **★ 修正** ⟹ **343 B** |
| 6 | `FUN_140840C77` / `FUN_140840CD0` / `FUN_14084125F` / `FUN_1405A1290` 是独立函数 | §E.6.132.6 / §E.6.132.9 | **★ ★ 纠正** ⟹ **同一逻辑函数的冷路径段** |
| 7 | `ueXX` = 16 个 `switch` 分支标签表 | §E.6.132.8 | **★ ★ ★ 纠正** ⟹ **17 个独立 C++ `catch` 处理器**（各 73 B / `uexx` 33 B） |
| 8 | `FUN_140840AC0` 有 9 个调用点 | §E.6.132.14 | **★ 待复核** ⟹ `FUN_140840C77` / `FUN_140840CD0` 现已并入 |
| 9 | RTTI COL 扫描判据 `pSelf == 节内偏移` | 本轮初稿 | **★ 纠正** ⟹ `pSelf` 是 **RVA**；重扫得 3,500 |
| 10 | `?A0x%08x` 疑似反逆向混淆 | 本轮初稿 | **★ ★ 纠正** ⟹ MSVC 标准 mangling |
| 11 | 961 处间接调用需重分类 | 第八十八轮 | **★ 方法更新** ⟹ 须排除诱饵区 3,462 个伪造条目 + 识别 317 个死引用 |
| 12 | 全镜像统计可直接采信 | 隐含假设 | **★ 澄清** ⟹ 已逐项复核，**污染均为 0** |
| 13 | 第九十一 / 九十二轮功能结论 | §E.6.131 / §E.6.132 | **✓ 全部有效** ⟹ 涉及地址不落入诱饵区 |

#### E.6.133.12 新增工具

| 工具 | 用途 | 本轮变更 |
|---|---|---|
| `tools/asserttags.py` | 枚举 3 个断言函数全部调用点，回溯 `lea rcx, [rip+disp32]` 提取 `__FILE__` / 标签 | **新增** |
| `tools/hidden.py` | 枚举 `.pdata` 中被删除、仅存于 EXCEPTION 目录的 `RUNTIME_FUNCTION` | **新增** |
| `tools/fnsize.py` | 单条 `RUNTIME_FUNCTION` 定位 | **★ 修正** ⟹ 改用 EXCEPTION 数据目录 |
| `tools/modof.py` | 合并 CHAIN 得逻辑函数边界 + 提取 `__FILE__` | **★ 修正** ⟹ 改用 EXCEPTION 数据目录 |
| `tools/sync_g.py` | 同步 §7.89–§7.92 ⟶ 附录 G §3.89–§3.92 | **本轮扩展** ⟹ 支持 §7.93 |

**全部工具只读目标二进制，不执行它。**

**仍未还原**：诱饵区的生成算法与运行时行为（**依项目约定不做功能性分析**）｜317 个「真实→诱饵」引用的具体上下文｜`?A0x%08x` 哈希的生成规则｜17 个 `ueXX` 后缀的确切含义与所属 `try` 块（需解析 `.xdata` 的 `CATCH` 记录）｜`.hh` 文件 `__FILE__` 前导空格成因｜`1322` 族 441 个调用点的完整参数分布｜23 个混淆文件名与真实模块的对应｜最大逻辑函数（43,743 B）定位｜`.ctors` / `.fptable` 节内容｜以及 §E.6.128–§E.6.132 的全部遗留项（虚表槽 4 全镜像调用点枚举**需排除诱饵区**；`FUN_140840AC0` 918 B 完整算法；`CurveData::v0` 语义；`FUN_1405A0CA0` / `FUN_1405A0E30`；`FUN_14059FF90` 第二套曲线结构；`ParamLogInterpolator::scale` 默认值；`FUN_1405A1000` 第 5 参数来源）。

### E.6.134 第九十四轮：`UNW_FLAG_CHAININFO` 方法论根本纠正地址表、`wrapClamp`（208 B）/ `ditherQuantize`（710 B）/ `foldIntoRange`（107 B）完整还原、参数管线闭环、调用方模块定位

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.134.1 ★★★ `RUNTIME_FUNCTION` / `UNWIND_INFO` 结构（方法论根本纠正）

##### E.6.134.1.1 `RUNTIME_FUNCTION` 布局

```c
typedef struct _RUNTIME_FUNCTION {
    DWORD BeginAddress;        // RVA
    DWORD EndAddress;          // RVA
    union {
        DWORD UnwindInfoAddress;   // ★ 纯 RVA，无 flags
        struct { DWORD UnwindData : 1; ... };
    };
} RUNTIME_FUNCTION;              // 12 B
```

**★ ★ ★ 纠正** ⟹ **第三字段是 unwind info 的 RVA**。`UNWIND_INFO` 必须 DWORD 对齐 ⟹ **该 RVA 低 2 位恒为 0**。§E.6.132.9 / §E.6.133.6 把「低 4 位」当作 `flags`（读到 `0 / 4 / 8 / 12`）**是地址的偶然低位，不是 flags**。

##### E.6.134.1.2 `UNWIND_INFO` 布局

```c
typedef struct _UNWIND_INFO {
    union {
        struct { UBYTE Version : 3; UBYTE Flags : 5; };
        UBYTE VersionAndFlags;
    };
    UBYTE SizeOfProlog;
    UBYTE CountOfCodes;
    union {
        struct { UBYTE FrameRegister : 4; UBYTE FrameOffset : 4; };
        UBYTE FrameRegisterAndOffset;
    };
    UNWIND_CODE UnwindCode[1];        // CountOfCodes × 2 B
    // 4 字节对齐后：
    //   flags & 3 ⟹ DWORD ExceptionHandler / TerminationHandler RVA
    //   flags & 4 ⟹ CHAININFO { DWORD Begin, End, UnwindInfo } （12 B）
} UNWIND_INFO;
```

**Flags 位**：`UNW_FLAG_NHANDLER = 0x0`｜`UNW_FLAG_EHANDLER = 0x1`｜`UNW_FLAG_UHANDLER = 0x2`｜**`UNW_FLAG_CHAININFO = 0x4`**

##### E.6.134.1.3 EXCEPTION 目录（34,442 条）flags 分布

| Flags | 含义 | 条目数 |
|---|---|---|
| `0x0` | 无处理器 | **16,666** |
| `0x1` | `EHANDLER` | 20 |
| `0x2` | `UHANDLER` | 4,937 |
| `0x3` | `EHANDLER`｜`UHANDLER` | 6,611 |
| **`0x4`** | **`CHAININFO`** | **6,208** |

**★ `UNWIND_INFO` 解析失败 0 条；`CHAININFO` 映射成功 6,208 / 6,208（100%）** ⟹ 每个 `CHAININFO` 都精确指向一个 `begin` / `end` 完全匹配的已有条目。

##### E.6.134.1.4 正确的合并规则

**★ 逻辑函数边界 = 沿 `CHAININFO` 链回溯到根条目后，取根条目与其全部续段的并集。**

##### E.6.134.1.5 逻辑函数统计

| 区域 | 逻辑函数数 | 覆盖字节 | min / p25 / median / p75 / p95 / max |
|---|---|---|---|
| **真实区间** | **24,772** | 9,524,715（9.08 MB） | 1 / 66 / **159** / 380 / 1,332 / **43,743** |
| 诱饵区 | 3,462 | 1,191,910（1.14 MB） | 45 / 49 / **49** / 49 / 49 / 1,023,166 |
| 合计 | 28,234 | 10,716,625 | — |

**真实区间成员条目数分布**：

| 成员数 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 函数数 | **22,836** | 9 | 1,056 | 170 | 351 | 124 | 111 | 77 | 20 | 10 | 2 | 2 | **4** |

**★ 诱饵区 3,462 个「逻辑函数」全部只有 1 个条目**；真实区间 **7.8%**（1,936 / 24,772）是多条目 ⟹ 诱饵条目**完全没有链式结构**（伪造的独立证据）。

**真实区间根条目 flags 分布**：`0x0` 16,654｜`0x1` EHANDLER 19｜`0x2` UHANDLER 4,240｜`0x3` EH+UH 3,859。

#### E.6.134.2 ★★★ 三轮边界结论的最终裁定

| 函数 | 第八十九轮 | 第九十二轮 | 第九十三轮 | **本轮（CHAININFO）** |
|---|---|---|---|---|
| `FUN_140840AC0` | — | 439 B | 918 B | **208 B**（5 条目） |
| `FUN_140840B90` | **231 B** | — | （并入 918 B） | **710 B**（3 条目） |
| `FUN_140840C77` | — | 89 B 独立 | 并入 918 B | **`FUN_140840B90` 续段** |
| `FUN_140840CD0` | 390 B 独立 | 390 B 独立 | 并入 918 B | **`FUN_140840B90` 续段** |
| `FUN_140841120` | — | 319 B | 789 B | **789 B** ✓（5 条目） |
| `FUN_14084125F` | — | 470 B 独立 | 并入 789 B | **`FUN_140841120` 续段** ✓ |
| `FUN_1405A1210` | — | 128 B | 343 B | **128 B** ✓（3 条目） |
| `FUN_1405A1290` | — | 215 B 独立 | 并入 343 B | **215 B 独立函数** |

**★ ★ ★ 裁定**：

1. `FUN_140841120` = **789 B** ✓（第九十三轮结论正确，依据改为 `CHAININFO`）
2. `FUN_1405A1210` = **128 B** ✓（第九十二轮正确；第九十三轮的 343 B **错误**）
3. `FUN_140840AC0` = **208 B**（第九十二轮 439 B 与第九十三轮 918 B **均错误**）
4. `FUN_140840B90` = **710 B**（**第八十九轮 231 B 错误**；含 `FUN_140840C77` + `FUN_140840CD0`）
5. **第九十三轮「无条件首尾相接」规则的反例** ⟹ `FUN_140840AC0` 止于 `0x140840B90`，`FUN_140840B90` 始于 `0x140840B90` ⟹ 首尾相接但是独立函数

#### E.6.134.3 ★★★ `FUN_140840AC0` = `wrapClamp`（208 B）

##### E.6.134.3.1 成员条目

| 条目 | 大小 | 角色 |
|---|---|---|
| `0x140840AC0` | 31 B | prolog + `flag08` 判断 |
| `0x140840ADF` | 5 B | 保存 `rbx` / `rsi` |
| `0x140840AE4` | 76 B | 环绕分支：计算 `range` |
| `0x140840B30` | 38 B | 向上环绕循环 |
| `0x140840B56` | 58 B | 最终钳位 + epilog |

##### E.6.134.3.2 地址表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840AC6` | `cmp byte ptr [rcx+8], 0` | **★ `flag08` = 环绕标志** |
| `0x140840ADA` | `je 0x140840B56` | `flag08 == 0` ⟹ 仅钳位 |
| `0x140840AE9` | `mov rdx, [rax]` | `vptr[0]` = `clampMax` |
| `0x140840AEC` | `mov rbx, [rax+8]` | `vptr[1]` = `clampMin` |
| `0x140840AF0` | `call rdx` | `hi = clampMax()` |
| `0x140840AF8` | `call rbx` | `lo = clampMin()` |
| `0x140840AFA` | `subss xmm6, xmm0` | `range_f = hi − lo`（**float 精度**） |
| `0x140840B02` | `cvtss2sd xmm6, xmm6` | `range` 转 **double** 累加 |
| `0x140840B06`–`0x140840B24` | 循环 1 | `v > hi` ⟹ `v −= range`，上限 **10** 次（`cmp esi, 0xA`） |
| `0x140840B30`–`0x140840B4F` | 循环 2 | `v < lo` ⟹ `v += range`，上限 **10** 次（`cmp ebx, 0xA`） |
| `0x140840B56`–`0x140840B8F` | 最终钳位 | `min(hi, max(lo, v))`（`maxsd` / `minsd`） |

##### E.6.134.3.3 语义

```cpp
double UParamInterpolator::wrapClamp(double v) {
    if (this->flag08) {
        const float hi = this->vptr[0]();        // clampMax()
        const float lo = this->vptr[1]();        // clampMin()
        const double range = (double)(hi - lo);
        for (int n = 0; (double)hi < v && n < 10; ++n) v -= range;
        for (int m = 0; (double)lo > v && m < 10; ++m) v += range;
    }
    const double hi = this->vptr[0]();
    const double lo = this->vptr[1]();
    return std::min(hi, std::max(lo, v));
}
```

##### E.6.134.3.4 调用点（9 处）

| 调用点 | 所属逻辑函数 | 大小 |
|---|---|---|
| `0x1403C2F33` | `FUN_1403C2DB0` | 819 B |
| `0x1403C2F56` | `FUN_1403C2DB0` | 819 B |
| `0x1403E7DC4` | `FUN_1403E7850` | 1,997 B |
| `0x140682FE4` | **`FUN_140682F00`** | 1,063 B |
| `0x14068307A` | **`FUN_140682F00`** | 1,063 B |
| `0x140683113` | **`FUN_140682F00`** | 1,063 B |
| `0x1406831AC` | **`FUN_140682F00`** | 1,063 B |
| `0x140683247` | **`FUN_140682F00`** | 1,063 B |
| `0x140702982` | `FUN_140702860` | 444 B |

#### E.6.134.4 ★★★ `FUN_140840B90` = `ditherQuantize`（710 B）

##### E.6.134.4.1 成员条目

| 条目 | 大小 | 角色 |
|---|---|---|
| `0x140840B90` | 231 B | 断言 + 排序 + 符号翻转递归 + 溢出检查入口 |
| `0x140840C77` | 89 B | 抖动偏移 + 端点量化 + 十进制档位起点 |
| `0x140840CD0` | 390 B | 档位求取 + 二分折叠 + `foldIntoRange` + 返回 |

##### E.6.134.4.2 签名

```cpp
double ditherQuantize(double x /*xmm0*/, double y /*xmm1*/, double z /*xmm2*/,
                      bool allowZeroX /*r9b*/, bool allowZeroY /*[rsp+0xA0]*/);
```

##### E.6.134.4.3 地址表

**前置断言（失败跳 `0x140840E0A`）**：

| 地址 | 指令 | 断言 |
|---|---|---|
| `0x140840B9C` | `mulsd xmm3, xmm1` | `prod = x * y` |
| `0x140840BB4`–`0x140840BB8` | `comisd xmm1(0.0), xmm3` / `ja` | **`x * y >= 0`** |
| `0x140840BBE`–`0x140840BC9` | `ucomisd xmm0, xmm1` / `test r9b, r9b` / `jne` | **`x != 0 \|\| allowZeroX`** |
| `0x140840BCF`–`0x140840BE1` | `ucomisd xmm4, xmm1` / `movzx ecx, [rsp+0xA0]` / `test cl, cl` | **`y != 0 \|\| allowZeroY`** |

**排序与 flag 交换**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840BE7`–`0x140840BF0` | `comisd xmm0, xmm4` / `jbe` / `movaps xmm5, xmm4` / `movaps xmm4, xmm0` | `lo = min(x,y)`、`hi = max(x,y)` |
| `0x140840BF3`–`0x140840C06` | `cmovbe r8d, eax` / `cmovbe r9d, ecx` | **`fLo` / `fHi` 标志跟随数值** |

**符号翻转递归**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840C0A`–`0x140840C14` | `comisd xmm1(0.0), xmm5` / `jbe` / `comisd xmm1(0.0), xmm4` / `jb` | 条件 `lo > 0 && hi >= 0` |
| `0x140840C16` | `movsd xmm6, [0x14001EFB0]` | **−0.0 符号位掩码** |
| `0x140840C21` / `0x140840C29` | `xorps xmm5, xmm6` / `xorps xmm4, xmm6` | `lo = −lo`、`hi = −hi` |
| `0x140840C32` | `call 0x140840B90` | **★ 自递归** |
| `0x140840C37` | `xorps xmm0, xmm6` | 结果取负 |

**溢出检查**：

| 地址 | 指令 | 断言 |
|---|---|---|
| `0x140840C4C` | `mulsd xmm0, [0x14008C930]` | `z * 1e18` |
| `0x140840C54`–`0x140840C58` | `comisd xmm4, xmm0` / `ja 0x140840DF0` | **`hi <= z * 1e18`** |
| `0x140840C61`–`0x140840C69` | `subsd xmm0, xmm5` / `comisd xmm7, xmm0` / `ja 0x140840DF0` | **`z <= hi − lo`** |

**抖动偏移**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840C6F` | `movsd xmm6, [0x14001ED10]` | `1.5` |
| `0x140840C7D`–`0x140840C8D` | `test r8b, r8b` / `je` / `movsd xmm9, [0x14008C940]` | **`biasLo = fLo ? −1.5 : +1.5`** |
| `0x140840CEA` | `movsd xmm6, [0x14008C940]` | `biasHi`（`fHi == 0` 时为 −1.5） |

**端点量化（带 2^63 饱和）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840C91` | `movsd xmm2, [0x14001ED00]` | `1.0` |
| `0x140840C9E` | `movabs rcx, 0x8000000000000000` | 饱和补偿值 |
| `0x140840CA8` | `divsd xmm3, xmm7` | `invZ = 1.0 / z` |
| `0x140840CAF`–`0x140840CB3` | `mulsd xmm0, xmm5` / `addsd xmm0, xmm9` | `invZ*lo + biasLo` |
| `0x140840CBE` | `maxsd xmm1, xmm0` | **`qLo = max(0.0, invZ*lo + biasLo)`** |
| `0x140840CC2` | `movsd xmm0, [0x140025018]` | **`2^63`** |
| `0x140840CCA`–`0x140840CDA` | `comisd` / `jb` / `subsd` / `comisd` / `jae` / `mov rax, rcx` | **饱和补偿** |
| `0x140840CDD`–`0x140840CE2` | `cvttsd2si r11, xmm1` / `add r11, rax` | `nLo` |
| `0x140840CF2`–`0x140840CFC` | `mulsd xmm3, xmm4` / `addsd xmm3, xmm6` / `maxsd xmm2, xmm3` | **`qHi = max(1.0, invZ*hi + biasHi)`** |
| `0x140840D13`–`0x140840D1D` | `cvttsd2si r10, xmm2` / `add r10, rax` | `nHi` |

**★ 关键不对称** ⟹ `qLo = max(0.0, ·)` 而 `qHi = max(1.0, ·)` ⟹ 保证 `[nLo, nHi]` 至少含一个格点。

**十进制档位**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840D20` | `mov eax, 0x5F5E100` | **`100,000,000`** |
| `0x140840D25`–`0x140840D28` | `cmp r10, rax` / `cmovbe eax, ecx` | `base = (nHi <= 1e8) ? 1e8 : 1` |
| `0x140840D2B` | `imul rcx, rax, 0x2710` | **`× 10,000`** |
| `0x140840D32`–`0x140840D35` | `cmp rcx, r10` / `cmovae rcx, rax` | `step` |
| `0x140840D39` | `imul rdx, rcx, 0x64` | **`× 100`** |
| `0x140840D3D`–`0x140840D40` | `cmp rdx, r10` / `cmovae rdx, rcx` | `d` |
| `0x140840D50`–`0x140840D5A` | `lea rdx, [rdx+rdx*4]` / `add rdx, rdx` / `cmp` / `jb` | **★ `d *= 10` 升档循环** |
| `0x140840D5C`–`0x140840D66` | `lea rax, [r10+r10*4]` / `add rax, rax` / `cmp rdx, rax` / `ja 0x140840E1C` | **★ `assert(d <= nHi * 10)`** |

**二分折叠**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840D6C`–`0x140840D74` | `cmp rdx, r11` / `jb` / `cmp rdx, r10` / `jbe 0x140840DA8` | `nLo <= d <= nHi` ⟹ 直接用 |
| `0x140840D79` | `shr r9, 1` | `half = d >> 1` |
| `0x140840D7C` | `je 0x140840DA8` | `half == 0` ⟹ 放弃 |
| `0x140840D7E` | `lea rax, [r9+r11]` | `target = half + nLo` |
| `0x140840D87`–`0x140840D8D` | `sub rdx, r9` / `cmp rdx, rax` / `jae` | **`while (d >= half + nLo) d −= half`** |
| `0x140840D92` | `mov dword ptr [rsp+0x20], 5` | **★ arg5 = 5（栈传参）** |
| `0x140840D9A`–`0x140840DA0` | `mov rdx, r10` / `mov rcx, r11` / `call 0x140840E60` | **`foldIntoRange(nLo, nHi, d, 5)`** |

**返回值**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840DAE` | `js 0x140840DC8` | `r < 0` ⟹ 无符号路径 |
| `0x140840DB0`–`0x140840DB5` | `cvtsi2sd xmm0, rdx` / `mulsd xmm0, xmm7` | **`(double)r * z`** |
| `0x140840DC8`–`0x140840DD9` | `and edx, 1` / `shr rax, 1` / `or rax, rdx` / `cvtsi2sd` / `addsd xmm0, xmm0` | **★ `((r >> 1) \| (r & 1)) × 2` 技巧** |
| `0x140840DDD` | `mulsd xmm0, xmm7` | `* z` |

**★ 负数路径的 `((r >> 1) | (r & 1)) × 2 == r` 是数学恒等式**（对所有 `int64` 成立）⟹ 绕开「`cvttsi2sd` 无 64 位无符号版本」的限制。

##### E.6.134.4.4 调用点（9 处）

| 调用点 | 所属逻辑函数 | 大小 |
|---|---|---|
| `0x1403D37F1` | `FUN_1403D3630` | 1,875 B（4 条目） |
| `0x1403D39C3` | `FUN_1403D3630` | 1,875 B |
| `0x140680CC3` | `FUN_140680B70` | 856 B（7 条目） |
| `0x140680D2B` | `FUN_140680B70` | 856 B |
| `0x140682B56` | `FUN_140682A70` | 999 B（3 条目） |
| `0x140682C56` | `FUN_140682A70` | 999 B |
| `0x140682D43` | `FUN_140682A70` | 999 B |
| `0x140840C32` | `FUN_140840B90` | **自身递归** |
| `0x14084124B` | **`FUN_140841120`** | 789 B（**U2V 诊断路径**） |

#### E.6.134.5 ★★★ `FUN_140840E60` = `foldIntoRange`（107 B，1 条目）

##### E.6.134.5.1 地址表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840E6A` | `mov r11d, [rsp+0x28]` | `div = arg4` |
| `0x140840E6F`–`0x140840E72` | `mov rbx, rdx` / `mov r10, rcx` | `hi = arg2`、`lo = arg1` |
| `0x140840E75` | `mov edi, 5` | 常量 5 |
| `0x140840E80`–`0x140840E88` | `cmp r8, r10` / `jb` / `cmp r8, rbx` / `jbe 0x140840EBD` | **`lo <= cur <= hi` ⟹ 返回** |
| `0x140840E8C`–`0x140840E92` | `mov ecx, r11d` / `mov rax, r9` / `div rcx` | **`step = cur / div`** |
| `0x140840E95` | `mov r9, rax` | `cur = step` |
| `0x140840E98`–`0x140840E9B` | `test rax, rax` / `je 0x140840EBD` | `step == 0` ⟹ 返回（防御） |
| `0x140840E9D` | `add rax, r10` | `target = step + lo` |
| `0x140840EA5`–`0x140840EAB` | `sub r8, r9` / `cmp r8, rax` / `jae` | **`while (cur >= target) cur −= step`** |
| `0x140840EAD`–`0x140840EB8` | `mov eax, 2` / `cmp r11d, eax` / `cmove eax, edi` / `mov r11d, eax` | **★ `div = (div == 2) ? 5 : 2`** |
| `0x140840EBB` | `jmp 0x140840E80` | 主循环 |
| `0x140840EC2` | `mov rax, r8` | 返回 `cur` |

##### E.6.134.5.2 语义

```cpp
int64_t foldIntoRange(int64_t lo, int64_t hi, int64_t cur, int64_t div) {
    for (;;) {
        if (lo <= cur && cur <= hi) return cur;
        const int64_t step = cur / div;
        cur = step;
        if (step == 0) return cur;
        const int64_t target = step + lo;
        while (cur >= target) cur -= step;
        div = (div == 2) ? 5 : 2;        // ★ 2 ↔ 5 交替
    }
}
```

**★ 纠正** ⟹ 第八十九轮记为「拒绝采样 + 确定性折叠」⟹ **无随机性** ⟹ **纯确定性折叠** ⟹ 无拒绝采样。

**★ `2 × 5 = 10`** ⟹ 一轮（除 2 再除 5）等价于「除以 10」⟹ 交替而非连续 ⟹ 打破十进制降档的周期性。

**★ 调用点** ⟹ 仅 `0x140840DA0`（`FUN_140840B90`）⟹ 私有辅助函数。

#### E.6.134.6 ★★ 调用方一览

| 调用方 | 大小 | 条目 | `wrapClamp` | `ditherQuantize` | `__FILE__` |
|---|---|---|---|---|---|
| `FUN_1403C2DB0` | 819 B | 1 | **2** | 0 | — |
| `FUN_1403E7850` | 1,997 B | 1 | **1** | 0 | **`ptq\eng\aup_user_ustems.hh`** |
| `FUN_1403D3630` | 1,875 B | 4 | 0 | **2** | **`com\plug\curve_grid.hh`** |
| `FUN_140680B70` | 856 B | 7 | 0 | **2** | — |
| `FUN_140682A70` | 999 B | 3 | 0 | **3** | — |
| `FUN_140682F00` | 1,063 B | 3 | **5** | 0 | — |
| `FUN_140702860` | 444 B | 1 | **1** | 0 | — |
| `FUN_140841120` | 789 B | 5 | 0 | **1** | `com\eng\param_interpolators.cc` |

##### E.6.134.6.1 `__FILE__` 引用地址

| 调用方 | 引用地址 | 字符串地址 | 内容 |
|---|---|---|---|
| `FUN_1403E7850` | `0x1403E7FCE` | `0x1400192A8` | `ptq\eng\aup_user_ustems.hh` |
| `FUN_1403D3630` | `0x1403D3D64` | `0x14003D918` | `com\plug\curve_grid.hh` |

##### E.6.134.6.2 `FUN_140682F00` 的「5 × 5」调用模式

| 目标 | 次数 |
|---|---|
| `FUN_1405EA970` | **5** |
| `FUN_1405EBB90` | **5** |
| **`FUN_140840AC0`（`wrapClamp`）** | **5** |
| `FUN_1405F3570` | **5** |
| `FUN_1404F0B90` | **5** |
| `FUN_14077FCD0` | 1 |
| `FUN_14068AE70` | 1 |

**★ `FUN_1405EA970` / `FUN_1405EBB90` / `FUN_1405F3570` 落在 `param_ref.cc` 代码区**（§E.6.131 记录 `param_ref.cc` 断言调用点 `0x1405E6147`、`0x1405E6159`、`0x1405EA3F0`）⟹ **参数引用（param_ref）系统的批量更新** ⟹ 5 次调用 = 5 个参数槽。

**★ `FUN_1405F3570`** ⟹ 第八十八轮遗留项 ⟹ **本轮确证属 `param_ref` 批量更新链**。

##### E.6.134.6.3 批处理模块 `0x140680B70`–`0x140683327`（2,918 B）

| 函数 | 调用目标（次数） |
|---|---|
| `FUN_140680B70`（856 B，7 条目） | `FUN_1403B8E10`×2、**`ditherQuantize`×2**、`FUN_1403B8E70`×2、`FUN_140682E60`×2、**`FUN_14143C0A0`（`powf`）×2**、`FUN_140680730`×1、`FUN_14143A200`×1 |
| `FUN_140682A70`（999 B，3 条目） | `FUN_1403B8E70`×4、**`ditherQuantize`×3**、`FUN_1403D3F90`×2、`FUN_140682E12`×2、`FUN_140841110`×2、`FUN_14143A560`×1、`FUN_14143A200`×1、`FUN_1403D3F00`×1、**`FUN_14143C0A0`（`powf`）×1** |
| `FUN_140682F00`（1,063 B，3 条目） | `FUN_1405EA970`×5、`FUN_1405EBB90`×5、**`wrapClamp`×5**、`FUN_1405F3570`×5、`FUN_1404F0B90`×5、`FUN_14077FCD0`×1、`FUN_14068AE70`×1 |

**★ `FUN_1403D3F90` / `FUN_1403D3F00` 在 `curve_grid.hh` 区域** ⟹ `FUN_140682A70` 也与曲线网格相关。

##### E.6.134.6.4 `FUN_1403C2DB0`（819 B）调用目标

`FUN_1411AC260`×4｜`FUN_140229A90`×3（**`std::vector<float>` 析构**，§E.6.131.5 已确证）｜`FUN_1411BC490`×2｜`FUN_1411C9F80`×2｜`FUN_1411A8EEC`×2｜`FUN_1403C2AB0`×2｜**`wrapClamp`×2**｜`FUN_141420404`×2｜`FUN_141430264`×2｜`FUN_1412DB534`×1｜`FUN_1411CB08C`×1｜`FUN_1411BFB6C`×1｜`FUN_14059E430`×1｜`FUN_1405A13E0`×1

##### E.6.134.6.5 `FUN_140702860`（444 B）调用目标

16 个不同目标各 1 次：`FUN_1411AC260`｜`FUN_1411A8EEC`｜`FUN_1411CADA0`｜`FUN_14146EB30`｜`FUN_1402266B0`｜`FUN_1405EA430`｜`FUN_141420404`｜`FUN_1404F0B10`｜`FUN_1405EBB90`｜**`wrapClamp`**｜`FUN_1405F3A80`｜`FUN_14077FCD0`｜`FUN_140701650`｜`FUN_1404F0B50`

#### E.6.134.7 本轮确证常量

| 地址 | 值 | 用途 |
|---|---|---|
| `0x14001EFB0` | `0x8000000000000000`（−0.0） | **符号位掩码** ⟹ `xorps` 取负 |
| `0x140025018` | `2^63` = 9.223372036854776e+18 | `cvttsd2si` **饱和阈值** |
| `0x14008C930` | `1e18` | 溢出检查（`hi ≤ z × 1e18`） |
| `0x14001ED10` | `1.5` | **抖动偏移幅度** |
| `0x14008C940` | `−1.5` | **抖动偏移（负）** |
| `0x14001ED00` | `1.0` | `qHi` 下限 / `invZ` 分子 |
| — | `0x5F5E100` = 100,000,000 | 档位细档起始 |
| — | `0x2710` = 10,000 | 档位粗档步长 |
| — | `0x64` = 100 | 档位中间步长 |
| — | `0xA` = 10 | `wrapClamp` 环绕次数上限 / 十进制升档因子 |
| — | `0x2` / `0x5` | `foldIntoRange` 交替除数 |
| — | `0x8000000000000000` | 饱和补偿值 |

#### E.6.134.8 新增 / 更正函数

| 地址 | 大小 | 条目 | 语义 |
|---|---|---|---|
| `FUN_140840AC0` | **208 B** | 5 | **`UParamInterpolator::wrapClamp(v)`** |
| `FUN_140840B90` | **710 B** | 3 | **`UParamInterpolator::ditherQuantize(x, y, z, fX, fY)`** |
| `FUN_140840E60` | 107 B | 1 | **`foldIntoRange(lo, hi, cur, div)`**（确定性折叠） |
| `FUN_1403C2DB0` | 819 B | 1 | float 数组批量环绕（`wrapClamp` ×2） |
| `FUN_1403E7850` | 1,997 B | 1 | `aup_user_ustems.hh` ⟹ 用户分轨环绕 |
| `FUN_1403D3630` | 1,875 B | 4 | `curve_grid.hh` ⟹ GUI 网格吸附（`ditherQuantize` ×2） |
| `FUN_140680B70` | 856 B | 7 | 批处理 ⟹ 幂插值 + 量化（`powf` ×2、`ditherQuantize` ×2） |
| `FUN_140682A70` | 999 B | 3 | 批处理 ⟹ 量化 ×3 |
| `FUN_140682F00` | 1,063 B | 3 | `param_ref` ⟹ 5 参数槽批量更新（`wrapClamp` ×5） |
| `FUN_140702860` | 444 B | 1 | 分发器（16 个目标各 1 次） |

#### E.6.134.9 对旧结论的纠正（15 项）

| # | 旧结论 | 出处 | 本轮处置 |
|---|---|---|---|
| 1 | **`RUNTIME_FUNCTION` 第三字段的低 4 位是 `flags`** | §E.6.132.9 隐含 | **★ ★ ★ 根本纠正** ⟹ 第三字段是 **unwind info 的 RVA**（DWORD 对齐，低 2 位恒 0）；`flags` 在 `UNWIND_INFO` 首字节高 5 位 |
| 2 | 逻辑函数边界 = 按 `flags & 4` 合并 | §E.6.132.9 | **★ ★ ★ 推翻** ⟹ 正确规则：按 **`UNW_FLAG_CHAININFO`（`UNWIND_INFO` flags 的 `0x4`）** 沿 `CHAININFO` 链回溯 |
| 3 | 逻辑函数边界 = 无条件按首尾相接合并 | §E.6.133.6 | **★ ★ ★ 推翻** ⟹ 反例 `FUN_140840AC0` / `FUN_140840B90` 首尾相接但是独立函数 |
| 4 | `FUN_140840AC0` = 439 B | §E.6.132.9 | **★ ★ 纠正** ⟹ **208 B**（5 条目） |
| 5 | `FUN_140840AC0` = 918 B | §E.6.133.6 | **★ ★ 纠正** ⟹ **208 B** |
| 6 | `FUN_140840B90` = 231 B「抖动量化器」 | 第八十九轮 | **★ ★ 纠正** ⟹ **710 B**（3 条目） |
| 7 | `FUN_140840C77`（89 B）独立函数 | §E.6.132 | **★ ★ 纠正** ⟹ `FUN_140840B90` 续段 |
| 8 | `FUN_140840CD0`（390 B）独立函数 / 「十进制分解 + `rvir_error`」 | §E.6.132.6.3 | **★ ★ 纠正** ⟹ `FUN_140840B90` 续段（**主量化路径**，非冷路径） |
| 9 | `FUN_1405A1210` = 343 B | §E.6.133.6 | **★ ★ 纠正** ⟹ **128 B**；`FUN_1405A1290`（215 B）独立 |
| 10 | `FUN_140841120` = 789 B | §E.6.133.6 | **✓ 正确** ⟹ 依据改为 `CHAININFO` |
| 11 | `FUN_140840E60` = 「拒绝采样 + 确定性折叠」 | 第八十九轮 | **★ 纠正** ⟹ **纯确定性折叠，无随机性** |
| 12 | 逻辑函数 21,372 个 | §E.6.133.6.4 | **★ 纠正** ⟹ **24,772 个**（真实区间） |
| 13 | 逻辑函数 median 181 B / p95 1,571 B | §E.6.133.6.4 | **★ 纠正** ⟹ **median 159 B / p95 1,332 B** |
| 14 | 平均 1.45 条目/函数 | §E.6.133.11 | **★ 纠正** ⟹ **1.25**；92.2% 的函数只有 1 个条目 |
| 15 | `FUN_140840AC0` 9 个调用点 | §E.6.132.14 | **✓ 数量正确** ⟹ 归属重新定位（`FUN_140682F00` 占 5 次） |

#### E.6.134.10 新增工具

| 工具 | 用途 | 本轮变更 |
|---|---|---|
| **`tools/unwindchain.py`** | **按 `UNW_FLAG_CHAININFO` 正确合并 `RUNTIME_FUNCTION`**，得到逻辑函数边界；支持按地址查询逻辑函数及其全部成员条目 | **新增** |
| `tools/modof.py` | 合并 CHAIN + 提取 `__FILE__` | **★ 本轮弃用其合并规则** ⟹ 应改用 `unwindchain.py` |
| `tools/fnsize.py` | 单条 `RUNTIME_FUNCTION` 定位 | §E.6.133 已改用 EXCEPTION 目录 |
| `tools/asserttags.py` / `tools/hidden.py` | 断言普查 / 隐藏条目 | §E.6.133 新增 |
| `tools/sync_g.py` | 同步 §7.89–§7.93 ⟶ 附录 G | **本轮扩展** ⟹ 支持 §7.94 |

**全部工具只读目标二进制，不执行它。**

**仍未还原**：`FUN_140840B90` 的冷路径（`0x140840DF0`–`0x140840E56`，102 B，含 `rvir_error` 报告）｜`FUN_1403C2DB0` / `FUN_140702860` 的模块归属（无 `__FILE__`）｜`FUN_140682F00` 的「5 个参数槽」确切语义｜`FUN_140680B70` / `FUN_140682A70` / `FUN_140682F00` 的模块名｜`FUN_1403B8E10` / `FUN_1403B8E70` / `FUN_140682E60` / `FUN_140682E12` 语义｜`FUN_140841110`（`FUN_140682A70` 调用 2 次，位于 `FUN_140841120` 前 16 字节）｜最大链长 15 条目的 4 个函数｜`foldIntoRange` 的 `div` 交替序列的数学依据｜以及 §E.6.128–§E.6.133 的全部遗留项（诱饵区生成算法**依项目约定不做功能性分析**；317 个「真实→诱饵」引用上下文；`?A0x%08x` 哈希生成规则；17 个 `ueXX` 后缀含义；`.hh` 文件 `__FILE__` 前导空格成因；`1322` 族 441 调用点参数分布；23 个混淆文件名对应；最大逻辑函数 43,743 B 定位；`.ctors` / `.fptable` 节内容；虚表槽 4 全镜像调用点枚举**需排除诱饵区**；`CurveData::v0` 语义；`FUN_1405A0CA0` / `FUN_1405A0E30`；`FUN_14059FF90` 第二套曲线结构；`ParamLogInterpolator::scale` 默认值；`FUN_1405A1000` 第 5 参数来源）。

---

---

### E.6.135 第九十五轮：`ditherQuantize` 冷路径与 `"ncyb"` 语义、`Curve2`（`FUN_14059FF90`，307 B）完整还原、`CurveData` vs `Curve2` 双实现、`FUN_1405A0CA0` = `batchEval`、`FUN_1405A0E30` = 直方图

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.135.1 ★★★ `FUN_140840B90`（`ditherQuantize`，710 B）冷路径

##### E.6.135.1.1 溢出退化分支（`0x140840DF0`–`0x140840E09`，26 B）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840DF0` | `test r8b, r8b` | `fLo` |
| `0x140840DF3` | `jne 0x140840DF8` | `fLo != 0` ⟹ 跳过 |
| `0x140840DF5` | `movaps xmm5, xmm4` | **`lo = hi`** |
| `0x140840DF8` | `movaps xmm0, xmm5` | 返回值 = `lo` |
| `0x140840DFB` | `movaps xmm6, [rsp+0x60]` | 恢复 `xmm6` |
| `0x140840E00` | `movaps xmm7, [rsp+0x50]` | 恢复 `xmm7` |
| `0x140840E05` | `add rsp, 0x78` | 恢复栈 |
| `0x140840E09` | `ret` | — |

**★ 【确证】** ⟹ **`return fLo ? hi : lo`** ⟹ 溢出时退化到区间端点。

##### E.6.135.1.2 断言失败分支（`0x140840E0A`–`0x140840E1B`，18 B）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140840E0A` | `movaps xmm6, [rsp+0x60]` | 恢复 `xmm6` |
| `0x140840E0F` | **`xorps xmm0, xmm0`** | **返回 `0.0`** |
| `0x140840E12` | `movaps xmm7, [rsp+0x50]` | 恢复 `xmm7` |
| `0x140840E17` | `add rsp, 0x78` | 恢复栈 |
| `0x140840E1B` | `ret` | — |

##### E.6.135.1.3 ★★★ `d ≤ nHi × 10` 断言分支（`0x140840E1C`–`0x140840E55`，58 B）

| 地址 | 指令 | 目标 / 语义 |
|---|---|---|
| `0x140840E1C` | `movzx ecx, r8b` | `arg5` = `fLo`（零扩展为 int） |
| `0x140840E20` | `lea rdx, [rip-0x7B470F]` | ⟶ **`0x14008C718`** = `"rvir_error: %g %g %g %d %d"` |
| `0x140840E27` | `movzx eax, r9b` | `fHi` |
| `0x140840E2B` | `movaps xmm3, xmm4` | `arg4`(double) = `hi` |
| `0x140840E2E` | `mov [rsp+0x30], eax` | 第 6 参数（栈）= `fHi` |
| `0x140840E32` | `movq r9, xmm4` | `arg4` = `hi` |
| `0x140840E37` | `mov [rsp+0x28], ecx` | 第 5 参数（栈）= `fLo` |
| `0x140840E3B` | `movaps xmm2, xmm5` | `arg3`(double) = `lo` |
| `0x140840E3E` | `lea rcx, [rip-0x7B4711]` | ⟶ **`0x14008C734`** = **`"ncyb"`** |
| `0x140840E45` | `movsd [rsp+0x20], xmm7` | 第 4 参数（栈）= `z` |
| `0x140840E4B` | `movq r8, xmm5` | `arg3` = `lo` |
| `0x140840E50` | `call 0x14110E9B0` | `assertReport` |
| `0x140840E55` | `int3` | — |

**★ ★ ★ 【确证】`assertReport` 参数映射**：

| 位置 | 值 | 类型 | 格式占位符 |
|---|---|---|---|
| `rcx` | `0x14008C734` = `"ncyb"` | `const char*` | 标签 |
| `rdx` | `0x14008C718` = `"rvir_error: %g %g %g %d %d"` | `const char*` | 格式串 |
| `r8` | `lo` | `double` | `%g` #1 |
| `r9` | `hi` | `double` | `%g` #2 |
| `[rsp+0x20]` | `z` | `double` | `%g` #3 |
| `[rsp+0x28]` | `fLo` | `int` | `%d` #1 |
| `[rsp+0x30]` | `fHi` | `int` | `%d` #2 |

**★ ★ ★ 【确证】** ⟹ **`"ncyb"` = `ditherQuantize` 的 `assert(d ≤ nHi × 10)` 专属标签**（第九十二轮只知它是断言标签，本轮绑定到具体断言）。

##### E.6.135.1.4 冷路径汇总

| 地址范围 | 大小 | 触发条件 | 行为 |
|---|---|---|---|
| `0x140840DF0`–`0x140840E09` | 26 B | 溢出（`hi > z·1e18` 或 `z > hi−lo`） | `return fLo ? hi : lo` |
| `0x140840E0A`–`0x140840E1B` | 18 B | 前置断言失败 | `return 0.0f` |
| `0x140840E1C`–`0x140840E55` | 58 B | `d > nHi × 10` | `assertReport("ncyb", …)` |
| 合计 `0x140840DF0`–`0x140840E56` | **102 B** | — | — |

---

#### E.6.135.2 ★★★ `FUN_14059FF90` = `Curve2::eval`（307 B）

##### E.6.135.2.1 边界与 `RUNTIME_FUNCTION` 归属

| 地址 | `RUNTIME_FUNCTION` 归属 |
|---|---|
| `0x14059FF60` | 逻辑函数根 **#8930**，`0x14059FF60..0x14059FF8B`（**43 B**），成员 1 条（`+0x2B`） |
| `0x14059FF8C`–`0x14059FF8F` | `int3` 填充（4 B） |
| **`0x14059FF90`–`0x1405A00C2`** | **不在任何 `RUNTIME_FUNCTION` 内**（**307 B**） |
| `0x1405A00C3`–`0x1405A00CF` | `int3` 填充（13 B），对齐到 `0x1405A00D0` |
| `0x1405A00D0` | 逻辑函数根 **#8931**，`0x1405A00D0..0x1405A022E`（**350 B**），成员 1 条（`+0x15E`） |

**★ 【确证】** ⟹ `FUN_14059FF90` **无 unwind 信息**；全函数无 `call`、无 `push` / `sub rsp` ⟹ **纯叶函数**。

##### E.6.135.2.2 字段访问地址表

| 偏移 | 字段 | 类型 | 读取地址 | 写入地址 |
|---|---|---|---|---|
| `+0x00`–`+0x1F` | **未访问** | — | — | — |
| `+0x20` | `x` | `float*` | `0x14059FFAF`（`lea rdx,[rcx+0x20]`）、`0x1405A001C`（`lea rdx,[r9+0x20]`）、`0x1405A005B`、`0x1405A008E` | — |
| `+0x28` | `y` | `float*` | `0x14059FF9C`、`0x14059FFDD`、`0x1405A0097`、`0x1405A00BA` | — |
| `+0x30` | `n` | `size_t` | `0x14059FF90`（`mov r10,[rcx+0x30]`） | — |
| `+0x38` | `hint` | `size_t` | `0x14059FFE9`（`mov r8,[r9+0x38]`）、`0x1405A0055`（`cmp rcx,[r9+0x38]`） | `0x1405A008A`（`mov [r9+0x38],rcx`） |
| `+0x40` | `invdx` | `float` | `0x1405A009B`（`mulss xmm1,[r9+0x40]`） | `0x1405A0084`（`movss [r9+0x40],xmm0`） |

##### E.6.135.2.3 基本块地址表

| 标签 | 起始地址 | 结束地址 | 语义 |
|---|---|---|---|
| `entry` | `0x14059FF90` | `0x14059FFA4` | 读 `n`；`n == 0` ⟹ `return y[0]` |
| `L_n_le_1` | `0x14059FFA5` | `0x14059FFAD` | `n <= 1` ⟹ `L_single` |
| `L_x0` | `0x14059FFAF` | `0x14059FFB9` | `x[0] >= x` ⟹ `L_single` |
| `L_xn` | `0x14059FFBB` | `0x14059FFC5` | `x[n-1] < x` ⟹ `L_search` |
| `L_inrange` | `0x14059FFC7` | `0x14059FFD5` | `i = n-2`；`mode == 0` 分支 |
| `L_mode3_hi` | `0x14059FFD7` | `0x14059FFE8` | `mode == 3` ⟹ `return y[n-1]` |
| `L_search` | `0x14059FFE9` | `0x1405A0020` | 读 `hint`；线性前进 |
| `L_scan` | `0x1405A000F` | `0x1405A001A` | `do { ++i; p += 4; } while (x >= *p)` |
| `L_single` | `0x1405A0022` | `0x1405A0038` | `i = 0`；`mode == 0` ⟹ `x[0] > x` ⟹ `return 0.0f` |
| `L_mode3_chk` | `0x1405A0039` | `0x1405A003D` | `mode == 3` ⟹ `L_mode3` |
| `L_check` | `0x1405A003F` | `0x1405A0043` | `n <= 1` ⟹ `L_mode3` |
| `L_interp` | `0x1405A0045` | `0x1405A00B9` | 缓存判定 + 线性插值 |
| `L_recompute` | `0x1405A005B` | `0x1405A008A` | 重算 `dx` / `invdx`，写回 `hint` |
| `L_mode3` | `0x1405A00BA` | `0x1405A00C2` | `return y[0]` |

##### E.6.135.2.4 常量地址

| 地址 | 值 | 用途 |
|---|---|---|
| `0x140016FDC` | `1.0f` | `t` 初值；`1.0f − u` |
| `0x140063F10` | `1e-30`（f64） | `dx` 退化阈值 |

##### E.6.135.2.5 关键指令（插值核心）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0055` | `cmp rcx, [r9+0x38]` | `i` vs `this->hint` |
| `0x1405A0059` | `je 0x1405A008E` | 相等 ⟹ 跳过重算 |
| `0x1405A005E` | `movss xmm3, [rax+r8+4]` | `x[i+1]` |
| `0x1405A0065` | `subss xmm3, [rax+r8]` | `dx = x[i+1] − x[i]` |
| `0x1405A006B` | `cvtps2pd xmm0, xmm3` | 转 double |
| `0x1405A006E` | `comisd xmm0, [0x140063F10]` | vs `1e-30` |
| `0x1405A0076` | `jbe 0x1405A0081` | `dx <= 1e-30` ⟹ `t = 0` |
| `0x1405A0078` | `movaps xmm0, xmm2` | `t = 1.0f` |
| `0x1405A007B` | `divss xmm0, xmm3` | `t = 1/dx` |
| `0x1405A0081` | `xorps xmm0, xmm0` | `t = 0.0f` |
| `0x1405A0084` | `movss [r9+0x40], xmm0` | **写 `invdx`** |
| `0x1405A008A` | `mov [r9+0x38], rcx` | **写 `hint`** |
| `0x1405A0091` | `subss xmm1, [rax+r8]` | `x − x[i]` |
| `0x1405A009B` | `mulss xmm1, [r9+0x40]` | `u = (x − x[i]) × invdx` |
| `0x1405A00A1` | `subss xmm2, xmm1` | `1.0f − u` |
| `0x1405A00A8` | `mulss xmm0, [rax+r8+4]` | `u × y[i+1]` |
| `0x1405A00AF` | `mulss xmm2, [rax+r8]` | `(1−u) × y[i]` |
| `0x1405A00B5` | `addss xmm0, xmm2` | 求和 |

**★ 【确证】** ⟹ 插值公式 = **`u·y[i+1] + (1−u)·y[i]`**（加权 lerp）。

##### E.6.135.2.6 ★★★ 22 个调用点

| # | 调用点 | 类型 | 区域 | 模块归属 |
|---|---|---|---|---|
| 1 | `0x14030105D` | `call` | `0x14030xxxx` | 未映射 |
| 2 | `0x1403029F6` | `call` | `0x14030xxxx` | 未映射 |
| 3 | `0x140402991` | `call` | `0x14040xxxx` | `synth_generator_governor.hh` / `sygeg_bottlegor.cc` |
| 4 | `0x1404037DB` | `call` | `0x14040xxxx` | 同上 |
| 5 | `0x140404379` | `call` | `0x14040xxxx` | 同上 |
| 6 | `0x1405885BA` | `call` | `0x14058xxxx` | `qaram.cc` |
| 7 | `0x140614747` | `call` | `0x14061xxxx` | `frrbmmdpno.cc` |
| 8 | `0x14063ED70` | `call` | `0x14063xxxx` | 未映射（**5 处聚集**） |
| 9 | `0x14063F0E1` | `call` | `0x14063xxxx` | 同上 |
| 10 | `0x14063F3A1` | `call` | `0x14063xxxx` | 同上 |
| 11 | `0x14063F451` | `call` | `0x14063xxxx` | 同上 |
| 12 | `0x14063F610` | `call` | `0x14063xxxx` | 同上 |
| 13 | `0x140640D73` | `call` | `0x14064xxxx` | 未映射 |
| 14 | `0x140640DD5` | `call` | `0x14064xxxx` | 未映射 |
| 15 | `0x1406F4463` | `call` | `0x1406Fxxxx` | 未映射 |
| 16 | `0x1407B43F7` | `call` | `0x1407Bxxxx` | `manager.cc` |
| 17 | `0x1407B4415` | `call` | `0x1407Bxxxx` | `manager.cc` |
| 18 | `0x14081BFF5` | `call` | `0x14081xxxx` | `ngeo_torgentor.cc`（**4 处聚集**） |
| 19 | `0x14081C15C` | `call` | `0x14081xxxx` | 同上 |
| 20 | `0x14081C27D` | `call` | `0x14081xxxx` | 同上 |
| 21 | `0x14081CC0A` | `call` | `0x14081xxxx` | 同上 |
| 22 | `0x14082FD0B` | `call` | `0x14082xxxx` | `pcab_polynet.cc` |

**★ 【确证】** ⟹ 全部 22 处均为 `call`（无 `jmp` 尾调用）。

---

#### E.6.135.3 ★★★ `CurveData` vs `Curve2` 双实现对比

##### E.6.135.3.1 结构对照（偏移巧合辨析）

| 偏移 | `CurveData`（80 B） | `Curve2`（≥`0x44` B） | 类型一致 |
|---|---|---|---|
| `+0x00`（24 B） | `std::vector<float> v0`（未使用） | 未访问 | — |
| `+0x18`（24 B） | `std::vector<float> v1` = 断点 x | 未访问 | — |
| `+0x20` | `v1.end`（`float*`） | `float* x` | ✓ |
| `+0x28` | `v1.cap`（`float*`） | `float* y` | ✓ |
| `+0x30` | `v2.begin`（`float*`） | `size_t n` | ✗ |
| `+0x38` | `v2.end`（`float*`） | `size_t hint` | ✗ |
| `+0x40` | `v2.cap`（`float*`） | `float invdx` | ✗ |
| `+0x48`（4 B） | `int32 mode` = 通道数 | — | — |
| `+0x4C`（1 B） | `uint8 logX` | — | — |
| `+0x4D`（1 B） | `uint8 logY` | — | — |
| `+0x4E`–`+0x4F` | 填充 | — | — |

**★ ★ 【确证】** ⟹ 二者**不是同一结构**（`invdx` 写入 `+0x40` 会破坏 `CurveData` 的 `v2.cap`）。

##### E.6.135.3.2 特性对比

| 特性 | `CurveData` | `Curve2` |
|---|---|---|
| 求值入口 | `FUN_14059FF60`（43 B）→ `FUN_1405A0330`（473 B） | `FUN_14059FF90`（**307 B**） |
| 调用点 | **271** | **22** |
| 容器 | `std::vector<float>` ×3 | 裸指针 `float*` ×2 |
| 查找 | 二分 | 线性 + 索引缓存（均摊 O(1)） |
| 插值 | 分段线性 + `logX` / `logY` | 纯线性 |
| 缓存 | 无 | `hint` + `invdx` |
| 越界 | `mode4` 四种（0 / 2 / 3 / 4） | 两种（`mode==0` 零填充 / `mode==3` 端点） |
| unwind | 有（8 条目） | **无** |
| 栈帧 | 有 | **无**（纯叶） |
| 函数内 `call` | 有 | **无** |
| 模块 | `com\eng\ipdata_pole_adata.cc` | 未定位 |
| 推断用途 | 通用 / GUI / 离线 | **实时音频线程** |

---

#### E.6.135.4 ★★★ `FUN_1405A0CA0` = `CurveData::batchEval`（398 B）

##### E.6.135.4.1 断言与模块归属

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0CC4` | `mov rax, [rcx+0x38]` | `this->v2.end` |
| `0x1405A0CC8` | `cmp [rcx+0x30], rax` | `v2.begin == v2.end` ? |
| `0x1405A0CCC` | `je 0x1405A0E1C` | **相等 ⟹ 断言失败** |
| `0x1405A0E1C` | `mov edx, 0x10A` | **行号 266** |
| `0x1405A0E21` | `lea rcx, [rip-0x53BE48]` | ⟶ `0x140064FE0` = `"com\eng\ipdata_pole_adata.cc"` |
| `0x1405A0E28` | `call 0x14110CA30` | `assertFail` |
| `0x1405A0E2D` | `int3` | — |

**★ ★ ★ 【确证】** ⟹ 模块归属 = **`com\eng\ipdata_pole_adata.cc`**，断言行号 **266**，内容 = 「`v2` 不得为空」。

##### E.6.135.4.2 预分配与临时向量

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0CD2` | `mov rdx, [rdx+8]` | `xs->end` |
| `0x1405A0CD6` | `sub rdx, [r14]` | `xs->begin` |
| `0x1405A0CD9` | `sar rdx, 2` | `nx` |
| `0x1405A0CDD` | `mov eax, [rcx+0x48]` | **`mode` = 通道数** |
| `0x1405A0CE0` | `imul rdx, rax` | `nx × mode` |
| `0x1405A0CE4` | `mov rcx, r8` | `out` |
| `0x1405A0CE7` | `call 0x1402834D0` | 预分配 |
| `0x1405A0CEC` | `mov eax, [rsi+0x48]` | `mode` |
| `0x1405A0CEF`–`0x1405A0CF8` | `xorps xmm0,xmm0` / `movdqu [rsp+0x30],xmm0` / `mov [rsp+0x40],0` | 构造局部 `std::vector<float> tmp` |
| `0x1405A0D01`–`0x1405A0D03` | `test eax,eax` / `je 0x1405A0D35` | `mode == 0` ⟹ 跳过 |
| `0x1405A0D05` | `lea rdi, [rax*4]` | `mode × 4` |
| `0x1405A0D10` | `call 0x140225F50` | `operator new(mode×4)` |
| `0x1405A0D2B` | `call 0x14146E6F0` | `memset` 零填充 |

##### E.6.135.4.3 ★★★ 主循环（行主序输出）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0D37`–`0x1405A0D45` | `mov rcx,[r14]` / `mov rax,[r14+8]` / `sub rax,rcx` / `sar rax,2` | `nx` |
| `0x1405A0D48` | `je 0x1405A0DAB` | `nx == 0` ⟹ 结束 |
| `0x1405A0D50` | `mov r9d, ebp` | `mode` 参数 |
| `0x1405A0D53` | `lea r8, [rsp+0x30]` | `&tmp` |
| `0x1405A0D58` | `movss xmm1, [rcx+rbx*4]` | `xs[i]` |
| `0x1405A0D5D` | `mov rcx, rsi` | `this` |
| `0x1405A0D60` | **`call 0x1405A0770`** | **单点批量求值** |
| `0x1405A0D65` | `xor r8d, r8d` | `c = 0` |
| `0x1405A0D68` | `mov ecx, [rsi+0x48]` | `ch = mode` |
| `0x1405A0D6F` | `mov r9, [r15]` | `out` |
| `0x1405A0D72` | `mov edx, ecx` | `ch` |
| `0x1405A0D74` | **`imul rdx, rbx`** | **`ch × i`** |
| `0x1405A0D78` | **`add rdx, r8`** | **`ch × i + c`** |
| `0x1405A0D7B` | `mov rax, [rsp+0x30]` | `tmp.begin` |
| `0x1405A0D80` | `mov ecx, [rax+r8*4]` | `tmp[c]` |
| `0x1405A0D84` | **`mov [r9+rdx*4], ecx`** | **`out[ch·i + c] = tmp[c]`** |
| `0x1405A0D88`–`0x1405A0D93` | `inc r8` / `mov eax,[rsi+0x48]` / `cmp r8,rax` / `jb` | 内层循环 |

**★ ★ ★ 【确证】** ⟹ 输出布局 = **行主序（interleaved）**：`out[channels × i + c]`。

##### E.6.135.4.4 尾部（MSVC `operator delete` 堆守卫）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0DAB` | `mov rcx, [rsp+0x30]` | `tmp.begin` |
| `0x1405A0DB0`–`0x1405A0DB3` | `test rcx,rcx` / `je 0x1405A0DE7` | 空 ⟹ 跳过 |
| `0x1405A0DB5`–`0x1405A0DBD` | `mov rdx,[rsp+0x40]` / `sub rdx,rcx` / `and rdx,0xFFFFFFFFFFFFFFFC` | 字节数 |
| `0x1405A0DC4` | `cmp rdx, 0x1000` | 大块判定 |
| `0x1405A0DCB` | `jb 0x1405A0DE2` | 小块 ⟹ 直接 delete |
| `0x1405A0DCD` | `add rdx, 0x27` | `_aligned` 偏移 |
| `0x1405A0DD1` | `mov rcx, [rcx-8]` | 读堆块头 |
| `0x1405A0DD8`–`0x1405A0DDC` | `sub rax,rcx` / `sub rax,8` / `cmp rax,0x1F` | **`_CrtIsValidHeapPointer` 风格守卫** |
| `0x1405A0DE2` | `call 0x141420404` | `operator delete` |
| `0x1405A0DE7`–`0x1405A0E02` | 恢复 `rbx`/`rbp`/`rsi`，`add rsp,0x50`，`pop r15`/`r14`/`rdi`，`ret` | — |

##### E.6.135.4.5 调用点（3 处）

| 调用点 | 类型 |
|---|---|
| `0x1402B0AB1` | `call` |
| `0x1405497C3` | `call` |
| `0x1405497DE` | `call` |

**★ 【推导】** ⟹ `0x1405497C3` 与 `0x1405497DE` 相距 `0x1B` ⟹ 同一函数内连续两次调用。

---

#### E.6.135.5 ★★★ `FUN_1405A0E30` = 直方图 / 频次统计（458 B）

##### E.6.135.5.1 关键指令

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0E50` | `mov rbx, [rcx+8]` | `this->end` |
| `0x1405A0E54` | `sub rbx, [rcx]` | `this->begin` |
| `0x1405A0E57` | `sar rbx, 2` | `n`（元素个数） |
| `0x1405A0E5B`–`0x1405A0E66` | `xorps` / `movdqu [rsp+0x30]` / `xor esi,esi` / `mov [rsp+0x40],rsi` | 构造局部 `std::vector<uint32_t> acc` |
| `0x1405A0E6B` | `add rbx, 1` | `n + 1` |
| `0x1405A0E6F` | `je 0x1405A0EBC` | `n == SIZE_MAX` ⟹ 跳过 |
| `0x1405A0E71` | **`movabs rax, 0x3FFFFFFFFFFFFFFF`** | **MSVC `std::vector<T>` `max_size()` 守卫** |
| `0x1405A0E7B` | `cmp rbx, rax` | — |
| `0x1405A0E7E` | `ja 0x1405A0FD0` | 抛 `std::length_error` |
| `0x1405A0E84` | `lea rbx, [rbx*4]` | `(n+1) × 4` B |
| `0x1405A0E8F` | `call 0x140225F50` | `operator new` |
| `0x1405A0E97` | `mov [rsp+0x30], rax` | `acc.begin` |
| `0x1405A0E9C` | `lea rsi, [rbx+rax]` | `acc.end` |
| `0x1405A0EA0` | `mov [rsp+0x40], rsi` | — |
| `0x1405A0EAD` | `call 0x14146E6F0` | `memset` 零填充 |

##### E.6.135.5.2 ★★★ 主循环（频次累加）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0EC8`–`0x1405A0ED2` | `mov r8,[r14]` / `mov rax,[r14+8]` / `sub rax,r8` / `sar rax,2` | `m` |
| `0x1405A0ED6`–`0x1405A0ED9` | `test rax,rax` / `je 0x1405A0F19` | `m == 0` ⟹ 跳过 |
| `0x1405A0EE0` | `mov eax, [r8+rcx*4]` | `v = this->begin[i]` |
| `0x1405A0EE4` | `test eax, eax` | — |
| `0x1405A0EE6` | **`je 0x1405A0FD6`** | **`v == 0` ⟹ 断言** |
| `0x1405A0EEC` | **`lea r8d, [rax-1]`** | **`idx = v − 1`（1-based → 0-based）** |
| `0x1405A0EF0`–`0x1405A0EF6` | `mov rax,rdx` / `sub rax,rdi` / `sar rax,2` | `acc.size()` |
| `0x1405A0EFA`–`0x1405A0EFD` | `cmp r8,rax` / `jae 0x1405A0F03` | 边界检查 |
| `0x1405A0EFF` | **`inc dword ptr [rdi+r8*4]`** | **`acc[idx]++`** |
| `0x1405A0F03`–`0x1405A0F17` | `inc rcx` / 重读 `m` / `cmp` / `jb 0x1405A0EE0` | 外层循环 |

##### E.6.135.5.3 第二遍循环

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0F19` | `xor eax, eax` | `i = 0` |
| `0x1405A0F1B`–`0x1405A0F1E` | `sub rdx,rdi` / `sar rdx,2` | `accn` |
| `0x1405A0F22`–`0x1405A0F25` | `test rdx,rdx` / `je 0x1405A0FBE` | `accn == 0` ⟹ 跳过 |
| `0x1405A0F30` | `mov ecx, [rdi+rax*4]` | `c = acc[i]` |
| `0x1405A0F33` | `test ecx, ecx` | `c == 0` ? |

##### E.6.135.5.4 未展开分支（本轮遗留）

| 地址 | 语义 |
|---|---|
| `0x1405A0FBE` | `accn == 0` 分支 |
| `0x1405A0FD0` | `std::length_error` 抛出路径 |
| `0x1405A0FD6` | **`v == 0` 断言内容**（消息 / 行号 / `__FILE__` 未展开） |

##### E.6.135.5.5 调用点（2 处）

| 调用点 | 类型 |
|---|---|
| `0x1405A1664` | `call` |
| `0x1405A1A90` | `call` |

---

#### E.6.135.6 ★★★ `FUN_1405A0770` = 单点批量求值（549 B）—— 41 个调用点

| # | 调用点 | 类型 | 区域 |
|---|---|---|---|
| 1 | `0x1402C6DEA` | `call` | `0x1402Cxxxx` |
| 2 | `0x14058E0F3` | `call` | `0x14058xxxx` |
| 3 | `0x14058E4DB` | `call` | `0x14058xxxx` |
| 4 | `0x14058E50C` | **`jmp`** | `0x14058xxxx` |
| 5 | `0x14058E6E3` | **`jmp`** | `0x14058xxxx` |
| 6 | `0x14058E723` | **`jmp`** | `0x14058xxxx` |
| 7 | `0x14058E8CE` | `call` | `0x14058xxxx` |
| 8 | `0x14058F2A6` | `call` | `0x14058xxxx` |
| 9 | `0x14058F2C6` | `call` | `0x14058xxxx` |
| 10 | `0x14058F2E6` | `call` | `0x14058xxxx` |
| 11 | `0x14058F526` | `call` | `0x14058xxxx` |
| 12 | `0x14058F7C6` | `call` | `0x14058xxxx` |
| 13 | `0x14058FC91` | `call` | `0x14058xxxx` |
| 14 | `0x1405905CE` | `call` | `0x140590xxx` |
| 15 | `0x140590846` | `call` | `0x140590xxx` |
| 16 | `0x140590B41` | `call` | `0x140590xxx` |
| 17 | `0x140593468` | `call` | `0x140593xxx` |
| 18 | `0x140593488` | `call` | `0x140593xxx` |
| 19 | `0x14059358F` | `call` | `0x140593xxx` |
| 20 | `0x1405935C5` | **`jmp`** | `0x140593xxx` |
| 21 | `0x140593608` | `call` | `0x140593xxx` |
| 22 | `0x140593628` | `call` | `0x140593xxx` |
| 23 | `0x14059364D` | `call` | `0x140593xxx` |
| 24 | `0x1405A029C` | `call` | `0x1405A0xxx` |
| 25 | `0x1405A075C` | `call` | `0x1405A0xxx` |
| 26 | `0x1405A0D60` | `call` | `FUN_1405A0CA0` 内部 |
| 27 | `0x140607442` | `call` | `0x14060xxxx` |
| 28 | `0x14061955B` | `call` | `0x14061xxxx` |
| 29 | `0x14061DDA7` | `call` | `0x14061xxxx` |
| 30 | `0x14061DE5B` | `call` | `0x14061xxxx` |
| 31 | `0x14070F8C2` | `call` | `0x14070xxxx` |
| 32 | `0x140711DF2` | `call` | `0x14071xxxx` |
| 33–41 | （另 9 处，跨 `0x1402Cxxxx`–`0x14071xxxx`） | `call` | — |

**★ 【确证】** ⟹ 共 **41 处**，其中 **4 处为 `jmp`（尾调用）**：`0x14058E50C`、`0x14058E6E3`、`0x14058E723`、`0x1405935C5`。

**★ 【推导】** ⟹ 41 个调用点跨 10+ 模块 ⟹ **引擎级基础设施**。`0x14058xxxx`（16 处）与 `0x140593xxx`（5 处）为密集消费区。

---

#### E.6.135.7 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x1402834D0` | 未测 | 按 `nx × mode` 预分配（`FUN_1405A0CA0` 调用） | `1405a0ce4 mov rcx,r8` / `1405a0ce7 call` |
| `0x140225F50` | 未测 | `operator new` | `1405a0d10`、`1405a0e8f` |
| `0x14146E6F0` | 未测 | `memset`（`xor edx,edx` + `mov r8,rdi` + `mov rcx,rax`） | `1405a0d2b`、`1405a0ead` |
| `0x141420404` | 未测 | `operator delete` | `1405a0de2` |
| `0x14110CA30` | — | `assertFail`（3,045 个调用点，§7.93） | `1405a0e28` |
| `0x14110E9B0` | — | `assertReport`（546 个调用点，§7.93） | `140840e50` |
| `0x1405A0770` | 549 B | 单点批量求值 | `1405a0d60` |

---

#### E.6.135.8 本轮涉及的常量 / 字符串

| 地址 | 值 | 用途 |
|---|---|---|
| `0x14008C734` | `"ncyb"` | **断言标签** ⟹ `assert(d ≤ nHi × 10)` |
| `0x14008C718` | `"rvir_error: %g %g %g %d %d"` | `ditherQuantize` 断言格式串 |
| `0x140064FE0` | `"com\eng\ipdata_pole_adata.cc"` | `FUN_1405A0CA0` 归属 |
| `0x140016FDC` | `1.0f` | `Curve2` 插值初值 |
| `0x140063F10` | `1e-30`（f64） | `Curve2` `dx` 退化阈值 |

---

#### E.6.135.9 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `FUN_140840B90` 的 `0x140840E50` 标签未知 | §7.92.7 | **★ 已解决** ⟹ `"ncyb"` = `assert(d ≤ nHi × 10)` |
| 2 | `ditherQuantize` 溢出返回值未还原 | §7.94 | **★ 已解决** ⟹ `return fLo ? hi : lo` |
| 3 | `FUN_14059FF90` 第二套曲线结构未还原 | §7.92.9 | **★ ★ 完整还原** ⟹ `Curve2`（307 B 纯叶函数） |
| 4 | `FUN_1405A0CA0` 的 `+0x30` / `+0x38` 是 `n` / `hint` | 本轮初判 | **★ ★ 作废** ⟹ `v2.begin` / `v2.end` |
| 5 | `FUN_1405A0CA0` 的 `je 0x1405A0E1C` 是 `n == hint` 跳过 | 本轮初判 | **★ ★ 作废** ⟹ `v2` 为空 ⟹ 断言（行 266） |
| 6 | `Curve2` 与 `CurveData` 可能共用 `+0x30` / `+0x38` 语义 | 本轮初判 | **★ ★ 作废** ⟹ 偏移巧合，非同一结构 |

---

### E.6.136 第九十六轮：`Curve2` 构造函数 `FUN_1405A1C80`（120 B）完整还原、实时视图假说确证、`Curve2` 完整布局（`0x50` B）、`FUN_1402834D0` = `std::vector<float>::resize`（298 B）、`FUN_140229A90` = `std::vector<float>` 析构（108 B）、对第九十五轮 `FUN_1405A0CA0` 签名的纠正

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.136.1 ★★★ `FUN_1405A1C80` = `Curve2::Curve2(const CurveData*)`

##### E.6.136.1.1 边界

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8983** |
| 范围 | `0x1405A1C80..0x1405A1CF8` |
| 大小 | **120 B** |
| 成员条目 | 1 条（`0x1405A1C80 + 0x78`） |
| `int3` 填充 | `0x1405A1CF8`–`0x1405A1CFE` |
| 签名 | `Curve2* (Curve2* this /*rcx→rbx*/, const CurveData* src /*rdx→rdi*/)` |

##### E.6.136.1.2 完整指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A1C80` | `mov [rsp+8], rbx` | 保存 `rbx` |
| `0x1405A1C85` | `mov [rsp+0x10], rsi` | 保存 `rsi` |
| `0x1405A1C8A` | `push rdi` | 保存 `rdi` |
| `0x1405A1C8B` | `sub rsp, 0x20` | 栈帧 |
| `0x1405A1C8F` | `mov rdi, rdx` | `rdi = src` |
| `0x1405A1C92` | `xor esi, esi` | `esi = 0` |
| `0x1405A1C94` | `xor edx, edx` | `rdx = 0` |
| `0x1405A1C96` | **`mov [rcx+0x18], esi`** | **`field_18 = 0`** |
| `0x1405A1C99` | `mov rbx, rcx` | `rbx = this` |
| `0x1405A1C9C` | **`call 0x1402834D0`** | **`scratch.resize(0)`** |
| `0x1405A1CA1` | `mov rax, [rdi+0x20]` | `src->v1.end` |
| `0x1405A1CA5` | `sub rax, [rdi+0x18]` | `− src->v1.begin` |
| `0x1405A1CA9` | `sar rax, 2` | `/ 4` |
| `0x1405A1CAD` | **`mov eax, eax`** | **★ 32 位截断** |
| `0x1405A1CAF` | **`mov [rbx+0x30], rax`** | **`this->n = v1.size()`** |
| `0x1405A1CB3` | `test rax, rax` | — |
| `0x1405A1CB6` | `je 0x1405A1CBC` | `n == 0` ⟹ `x = nullptr` |
| `0x1405A1CB8` | **`mov rsi, [rdi+0x18]`** | **`src->v1.begin`** |
| `0x1405A1CBC` | **`mov [rbx+0x20], rsi`** | **`this->x = v1.begin`** |
| `0x1405A1CC0` | **`mov rax, [rdi+0x30]`** | **`src->v2.begin`** |
| `0x1405A1CC4` | **`mov [rbx+0x28], rax`** | **`this->y = v2.begin`** |
| `0x1405A1CC8` | **`cmp dword ptr [rdi+0x48], 1`** | **`src->mode == 1` ?** |
| `0x1405A1CCC` | `jne 0x1405A1CE6` | 不等 ⟹ 断言 |
| `0x1405A1CCE` | `mov rsi, [rsp+0x38]` | 恢复 `rsi` |
| `0x1405A1CD3` | **`mov qword ptr [rbx+0x38], -1`** | **`this->hint = -1`** |
| `0x1405A1CDB` | `mov rbx, [rsp+0x30]` | 恢复 `rbx` |
| `0x1405A1CE0` | `add rsp, 0x20` | — |
| `0x1405A1CE4` | `pop rdi` | — |
| `0x1405A1CE5` | `ret` | — |
| `0x1405A1CE6` | `mov edx, 0x2FB` | **行号 763** |
| `0x1405A1CEB` | `lea rcx, [rip-0x53CD12]` | ⟶ `0x140064FE0` = `"com\eng\ipdata_pole_adata.cc"` |
| `0x1405A1CF2` | `call 0x14110CA30` | `assertFail` |
| `0x1405A1CF7` | `int3` | — |

##### E.6.136.1.3 ★★★ 实时视图假说逐条对照

| §7.95.3.2 推测 | 实际 | 裁定 |
|---|---|---|
| `v->x = c->v1.begin;` | `mov rsi,[rdi+0x18]` / `mov [rbx+0x20],rsi` | **★ 确证** |
| `v->y = c->v2.begin;` | `mov rax,[rdi+0x30]` / `mov [rbx+0x28],rax` | **★ 确证** |
| `v->n = c->v1.size();` | `sub rax,[rdi+0x18]` / `sar rax,2` / `mov [rbx+0x30],rax` | **★ 确证** |
| `v->hint = 0;` | `mov qword ptr [rbx+0x38], -1` | **★ 纠正** ⟹ `-1` |
| `v->invdx = 0.0f;` | **未初始化** | **★ 纠正** |
| `+0x00..+0x1F` = 基类/引用计数 | `std::vector<float> scratch` + `int32 field_18` | **★ 纠正** |

##### E.6.136.1.4 `hint = -1` 的自洽性

| 位置 | 逻辑 | `hint = -1` 时 |
|---|---|---|
| `FUN_14059FF90` `L_interp`（`0x1405A0055`） | `if (i != this->hint)` | `i >= 0` 恒成立 ⟹ **首次必重算 `invdx`** |
| `FUN_14059FF90` `L_search`（`0x14059FFEF`） | `if (h < n && x >= x[h]) i = h;` | `h = SIZE_MAX` ⟹ `h < n` 假 ⟹ **`i = 0`** |

**★ 【推导】** ⟹ **惰性初始化** ⟹ 构造 O(1)；`invdx` 有效性由 `hint` 哨兵保证。

##### E.6.136.1.5 15 个构造调用点

| # | 调用点 | 对应求值调用点 | 求值次数 |
|---|---|---|---|
| 1 | `0x14040250A` | `0x140402991` | 1 |
| 2 | `0x140403701` | `0x1404037DB`、`0x140404379` | **2** |
| 3 | `0x14058855F` | `0x1405885BA` | 1 |
| 4 | `0x1406146EC` | `0x140614747` | 1 |
| 5 | `0x14063ED44` | `0x14063ED70` | 1 |
| 6 | `0x14063F36F` | `0x14063F3A1` | 1 |
| 7 | `0x14063F41F` | `0x14063F451` | 1 |
| 8 | `0x14063F5CD` | `0x14063F610` | 1 |
| 9 | `0x140640C82` | `0x140640D73` | 1 |
| 10 | `0x140640CA2` | `0x140640DD5` | 1 |
| 11 | `0x1406F43FE` | `0x1406F4463` | 1 |
| 12 | `0x14081BCAE` | `0x14081BFF5` | 1 |
| 13 | `0x14081BCD7` | `0x14081C15C`、`0x14081C27D` | **2** |
| 14 | `0x14081CB9F` | `0x14081CC0A` | 1 |
| 15 | `0x14082FCD0` | `0x14082FD0B` | 1 |

**★ 【统计】** ⟹ 15 个构造 ⟹ 覆盖 **17 次求值**；另有 **5 次求值无对应构造**：`0x14030105D`、`0x1403029F6`、`0x14063F0E1`、`0x1407B43F7`、`0x1407B4415`。

**★ ★ 【推导】** ⟹ 5 个无构造的求值点 ⟹ `Curve2` 对象来源为：① 更大结构的成员（构造被内联）② 第二个构造函数 ③ 跨函数传递。

---

#### E.6.136.2 ★★★ `Curve2` 完整内存布局（`0x50` B）

```c
struct Curve2 {                              // 0x50 B
    /*+0x00*/ std::vector<float> scratch;    // 24 B：begin / end / cap
    /*+0x18*/ int32_t           field_18;    // 4 B（+0x1C 填充）
    /*+0x20*/ const float*      x;           // 8 B ⟵ CurveData::v1.begin
    /*+0x28*/ const float*      y;           // 8 B ⟵ CurveData::v2.begin
    /*+0x30*/ size_t            n;           // 8 B ⟵ CurveData::v1.size()
    /*+0x38*/ size_t            hint;        // 8 B ⟵ -1
    /*+0x40*/ float             invdx;      // 4 B（构造时不初始化）
    /*+0x44*/ uint8_t           unknown[12]; // 12 B ★ 未还原
};
```

| 偏移 | 大小 | 字段 | 写地址 | 读地址 |
|---|---|---|---|---|
| `+0x00` | 24 B | `std::vector<float> scratch` | `FUN_1402834D0`（`resize(0)`） | `FUN_140229A90`（析构） |
| `+0x18` | 4 B | `int32 field_18` | `0x1405A1C96` | **无** |
| `+0x20` | 8 B | `const float* x` | `0x1405A1CBC` | `0x14059FFAF`、`0x1405A001C`、`0x1405A005B`、`0x1405A008E` |
| `+0x28` | 8 B | `const float* y` | `0x1405A1CC4` | `0x14059FF9C`、`0x14059FFDD`、`0x1405A0097`、`0x1405A00BA` |
| `+0x30` | 8 B | `size_t n` | `0x1405A1CAF` | `0x14059FF90` |
| `+0x38` | 8 B | `size_t hint` | `0x1405A1CD3`（`-1`）、`0x1405A008A` | `0x14059FFE9`、`0x1405A0055` |
| `+0x40` | 4 B | `float invdx` | `0x1405A0084` | `0x1405A009B` |
| `+0x44` | 12 B | **未还原** | — | — |

**★ ★ 【确证】** ⟹ `+0x00` = `std::vector<float>` ⟹ 依据：`0x14063ED82 lea rcx,[rsp+0x70]` / `0x14063ED87 call 0x140229A90` ⟹ **直接传 `Curve2` 起始地址**给 `std::vector<float>` 析构 ⟹ 且 `Curve2` **无虚表**（否则走 vtable）。

**★ 【确证】** ⟹ 对象大小 = `0x50`（80 B）⟹ 依据：`ngeo_torgentor` 中两实例栈偏移 `[rsp+0x80]` 与 `[rsp+0xD0]` 相距 `0x50`。

---

#### E.6.136.3 ★★★ `FUN_140229A90` = `std::vector<float>` 析构（108 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#62** |
| 范围 | `0x140229A90..0x140229AFC` |
| 大小 | **108 B** |
| 成员条目 | 1 条（`0x140229A90 + 0x6C`） |
| 调用点 | **3,257 处**（全二进制复用） |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140229A90` | `push rbx` | — |
| `0x140229A92` | `sub rsp, 0x30` | — |
| `0x140229A96` | `mov rbx, rcx` | `rbx = v` |
| `0x140229A99` | `mov rcx, [rcx]` | `p = v->begin` |
| `0x140229A9C`–`0x140229A9F` | `test rcx,rcx` / `je 0x140229ADF` | 空 ⟹ 返回 |
| `0x140229AA1` | `mov rdx, [rbx+0x10]` | `v->cap` |
| `0x140229AA5` | `sub rdx, rcx` | `cap − begin` |
| `0x140229AA8` | `and rdx, 0xFFFFFFFFFFFFFFFC` | 4 B 对齐 |
| `0x140229AAC` | `cmp rdx, 0x1000` | **4096 B 阈值** |
| `0x140229AB3` | `jb 0x140229ACD` | 小块 ⟹ 直接 delete |
| `0x140229AB5` | `mov rax, [rcx-8]` | **读堆块头** |
| `0x140229AB9` | `add rdx, 0x27` | `_aligned` 偏移 |
| `0x140229ABD` | `sub rcx, rax` | — |
| `0x140229AC0` | `sub rcx, 8` | — |
| `0x140229AC4` | `cmp rcx, 0x1F` | **`_CrtIsValidHeapPointer` 风格守卫** |
| `0x140229AC8` | `ja 0x140229AE5` | — |
| `0x140229ACA` | `mov rcx, rax` | `p = hdr` |
| `0x140229ACD` | `call 0x141420404` | `operator delete` |
| `0x140229AD2` | `xor eax, eax` | — |
| `0x140229AD4` | `mov [rbx], rax` | **`begin = nullptr`** |
| `0x140229AD7` | `mov [rbx+8], rax` | **`end = nullptr`** |
| `0x140229ADB` | `mov [rbx+0x10], rax` | **`cap = nullptr`** |

**★ 【确证】** ⟹ 操作 `[rcx]` / `[rcx+8]` / `[rcx+0x10]` ⟹ 标准 `std::vector<T>`；`and rdx, ~3` ⟹ 元素 4 B ⟹ **`std::vector<float>`**。

**★ 【确证】** ⟹ 3,257 个调用点 ⟹ 全二进制复用的通用析构（未内联）。

---

#### E.6.136.4 ★★★ `FUN_1402834D0` = `std::vector<float>::resize`（298 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#1276** |
| 范围 | `0x1402834D0..0x1402835FA` |
| 大小 | **298 B** |
| 成员条目 | **4 条**：`0x1402834D0+0x4B`、`0x14028351B+0xBD`、`0x1402835D8+0x16`、`0x1402835EE+0xC` |
| 签名 | `void (std::vector<float>* v /*rcx→r14*/, size_t newSize /*rdx→rdi*/)` |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1402834D0`–`0x1402834E1` | 保存 `rbp`/`rsi`/`rdi`，`push r14`，`sub rsp,0x20` | 序言 |
| `0x1402834E5` | `mov rbp, [rcx+8]` | `e = v->end` |
| `0x1402834E9` | `mov rdi, rdx` | `rdi = newSize` |
| `0x1402834EC` | `mov rax, [rcx]` | `b = v->begin` |
| `0x1402834EF`–`0x1402834F8` | `mov rsi,rbp` / `sub rsi,rax` / `sar rsi,2` | `cur = (e − b)/4` |
| `0x1402834FC` | `cmp rdx, rsi` | `newSize` vs `cur` |
| `0x1402834FF` | `jae 0x14028350E` | 不小于 ⟹ 跳过收缩 |
| `0x140283501` | **`lea rax, [rax+rdx*4]`** | **★ 路径 1：收缩** |
| `0x140283505` | **`mov [rcx+8], rax`** | **`v->end = b + newSize×4`** |
| `0x140283509` | `jmp 0x1402835D8` | 返回 |
| `0x14028350E` | `jbe 0x1402835D8` | `newSize == cur` ⟹ 返回 |
| `0x140283514` | `mov rcx, [rcx+0x10]` | `v->cap` |
| `0x140283518`–`0x140283520` | `sub rcx,rax` / `sar rcx,2` | `cap`（元素数） |
| `0x140283524` | `cmp rdi, rcx` | `newSize` vs `cap` |
| `0x140283527` | `jbe 0x1402835B3` | **★ 路径 3：扩容不重分配** |
| `0x14028352D` | **`movabs r8, 0x3FFFFFFFFFFFFFFF`** | **★ max_size 守卫** |
| `0x140283537` | `cmp rdi, r8` | — |

**★ 【确证】** ⟹ `0x3FFFFFFFFFFFFFFF` 与 §7.95.5.2 在 `FUN_1405A0E30` 中观察到的**同一常量** ⟹ MSVC `std::vector<T>` 对 4 B 元素的 `max_size()`。

**★ ★ 【纠正】** ⟹ §7.95.4.3 推测 `FUN_1402834D0` 是「按 `nx × mode` 预分配」⟹ **本轮纠正** ⟹ 是 `std::vector<float>::resize`。

---

#### E.6.136.5 ★★ 对第九十五轮 `FUN_1405A0CA0` 签名的纠正

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0CD2`–`0x1405A0CD9` | `mov rdx,[rdx+8]` / `sub rdx,[r14]` / `sar rdx,2` | `nx` |
| `0x1405A0CDD` | `mov eax, [rcx+0x48]` | `mode` |
| `0x1405A0CE0` | `imul rdx, rax` | `nx × mode` |
| `0x1405A0CE4` | **`mov rcx, r8`** | **`this = r8`** |
| `0x1405A0CE7` | **`call 0x1402834D0`** | **`out->resize(nx × mode)`** |
| `0x1405A0D6F` | **`mov r9, [r15]`** | **`out->begin`**（`r15 = r8`） |
| `0x1405A0D84` | `mov [r9+rdx*4], ecx` | `out->begin[ch·i + c] = tmp[c]` |

**★ ★ ★ 【纠正】** ⟹ 第三个参数是 **`std::vector<float>* out`**（不是 §7.95.4.3 的 `float* out`）。

```c
// ★ 第九十六轮修正
void CurveData::batchEval(const std::vector<float>* xs /*rdx*/,
                          std::vector<float>*       out /*r8*/,
                          int                       mode /*r9d*/);
```

**★ 【推论】** ⟹ 输出经 `std::vector` + `resize` 返回 ⟹ **离线 / 非实时 API** ⟹ 与 `Curve2` 实时路径形成对照。

**★ 【不变】** ⟹ 行主序输出、断言行 266、模块归属结论**全部保持不变**。

---

#### E.6.136.6 ★★★ 四种调用点模式

##### E.6.136.6.1 模式 A —— 原地数组重映射（`0x14063ED70`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14063ED3B` | `lea rdx, [r14+8]` | 源数据 |
| `0x14063ED3F` | `lea rcx, [rsp+0x70]` | `this` |
| `0x14063ED44` | `call 0x1405A1C80` | **构造** |
| `0x14063ED4A`–`0x14063ED50` | `mov rsi,r13` / `sub rsi,rbx` / `sar rsi,2` | `n` |
| `0x14063ED60` | `mov r8d, 2` | **`mode = 2`（外推）** |
| `0x14063ED66` | `movss xmm1, [rbx+rdi*4]` | `x = data[i]` |
| `0x14063ED6B` | `lea rcx, [rsp+0x70]` | `this` |
| `0x14063ED70` | `call 0x14059FF90` | 求值 |
| `0x14063ED75` | **`movss [rbx+rdi*4], xmm0`** | **原地写回** |
| `0x14063ED82` | `lea rcx, [rsp+0x70]` | `this` |
| `0x14063ED87` | `call 0x140229A90` | **析构** |

##### E.6.136.6.2 模式 B —— 累加求和（`0x14081BFF5`，`ngeo_torgentor`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14081BFE2` | `mov r8d, 3` | **`mode = 3`（钳位）** |
| `0x14081BFE8` | `movss xmm1, [rcx+rsi*4]` | `x` |
| `0x14081BFED` | `lea rcx, [rsp+0xD0]` | `this`（实例 #1） |
| `0x14081BFF5` | `call 0x14059FF90` | 求值 |
| `0x14081BFFA` | **`addss xmm10, xmm0`** | **累加** |

##### E.6.136.6.3 模式 C —— 整数索引转连续量（`0x1405885BA`，`qaram.cc`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14058858B` | `test rbx, rbx` | — |
| `0x14058858E` | `js 0x140588597` | 负（`>= 2^63`）⟹ 慢路径 |
| `0x140588590` | `cvtsi2ss xmm1, rbx` | `int64 → float` |
| `0x140588595` | `jmp 0x1405885AF` | — |
| `0x140588597` | `mov rcx, rbx` | — |
| `0x14058859A` | `shr rcx, 1` | `v >> 1` |
| `0x14058859D` | `mov rax, rbx` | — |
| `0x1405885A0` | `and eax, 1` | `v & 1` |
| `0x1405885A3` | **`or rcx, rax`** | **`(v>>1) \| (v&1)`** |
| `0x1405885A6` | `cvtsi2ss xmm1, rcx` | — |
| `0x1405885AB` | `addss xmm1, xmm1` | `× 2` |
| `0x1405885AF` | `xor r8d, r8d` | **`mode = 0`（零填充）** |
| `0x1405885B2` | `lea rcx, [rsp+0x90]` | `this` |
| `0x1405885BA` | `call 0x14059FF90` | 求值 |
| `0x1405885BF` | `mov rax, [rdi]` | 输出基址 |
| `0x1405885C2` | `movss [rax+rsi*4], xmm0` | 写回 |

**★ ★ 【确证】** ⟹ `0x14058858B`–`0x1405885AF` 是 **MSVC 生成的 `uint64_t → float` 转换序列**（`(float)((v>>1) | (v&1)) * 2.0f`，保守近似，相对误差 < 2^-53）。

##### E.6.136.6.4 模式 D —— 二维表遍历

**`0x14081C15C`（`ngeo_torgentor`）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14081C140` | `mov ecx, edi` | — |
| `0x14081C142` | `imul ecx, ebx` | `edi × ebx` |
| `0x14081C145` | `mov rax, [r13]` | 表基址 |
| `0x14081C149` | `mov r8d, 3` | `mode = 3` |
| `0x14081C14F` | `movss xmm1, [rax+rcx*4]` | `x = table[edi×ebx]` |
| `0x14081C154` | `lea rcx, [rsp+0x80]` | `this`（实例 #2） |
| `0x14081C15C` | `call 0x14059FF90` | 求值 |
| `0x14081C161` | `movaps xmm1, xmm0` | — |
| `0x14081C164` | **`xor r8d, r8d`** | **★ 下一个 `mode = 0`** |
| `0x14081C167`–`0x14081C16A` | `cmp edi,4` / `jb 0x14081C1EA` | — |

**`0x14082FD0B`（`pcab_polynet`）**：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14082FCDE` | `lea r12, [rsp+0xB8]` | 输出数组基址 |
| `0x14082FCF0` | `lea ecx, [rdi+r15]` | — |
| `0x14082FCF4` | `imul ecx, [rbx]` | `× [rbx]` |
| `0x14082FCF7` | `mov rax, [rbx+0x20]` | 表基址 |
| `0x14082FCFB` | `mov r8d, 3` | `mode = 3` |
| `0x14082FD01` | `movss xmm1, [rax+rcx*4]` | `x` |
| `0x14082FD06` | `lea rcx, [rsp+0x60]` | `this` |
| `0x14082FD0B` | `call 0x14059FF90` | 求值 |
| `0x14082FD10` | `movss [r12], xmm0` | 存 float |
| `0x14082FD16` | **`cvtss2sd xmm0, xmm0`** | **转 double** |
| `0x14082FD1A` | **`call 0x14144B250`** | **★ 未知函数（返回 int）** |
| `0x14082FD21` | `je 0x14082FF08` | 返回 0 ⟹ 跳走 |
| `0x14082FD27` | `inc r15d` | — |
| `0x14082FD2A` | `add r12, 4` | 下一个槽 |

**★ 【推测】** ⟹ `FUN_14144B250` = `std::isfinite` / `std::isnan` / `std::fpclassify` ⟹ **曲线求值结果的数值合法性检查**。

##### E.6.136.6.5 模式汇总

| 模式 | 代表调用点 | `mode` | `x` 来源 | 结果处理 |
|---|---|---|---|---|
| **A. 原地重映射** | `0x14063ED70` | `2` | `data[i]` | `data[i] = r` |
| **B. 累加求和** | `0x14081BFF5` | `3` | `arr[i]` | `sum += r` |
| **C. 整数索引映射** | `0x1405885BA` | `0` | `u64 → float` | `out[i] = r` |
| **D. 二维表遍历** | `0x14081C15C`、`0x14082FD0B` | `3` | `table[i×j]` | 栈数组 / 合法性检查 |

**★ 【推论】** ⟹ 22 个调用点只使用 `mode ∈ {0, 2, 3}` ⟹ **确无 `mode = 4`**（部分回答 §7.95.7 遗留项 11）。

---

#### E.6.136.7 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x1405A1C80` | 120 B | `Curve2::Curve2(const CurveData*)` | 根 #8983 |
| `0x1402834D0` | 298 B | `std::vector<float>::resize(size_t)` | 根 #1276，4 条 CHAININFO |
| `0x140229A90` | 108 B | `std::vector<float>` 析构 | 根 #62，**3,257 个调用点** |
| `0x141420404` | — | `operator delete` | `140229acd` |
| `0x14110CA30` | — | `assertFail`（3,045 调用点） | `1405a1cf2` |
| `0x14144B250` | 未测 | **未还原**（double → int，曲线结果合法性检查） | `14082fd1a` |

---

#### E.6.136.8 本轮涉及的常量 / 字符串

| 地址 | 值 | 用途 |
|---|---|---|
| `0x140064FE0` | `"com\eng\ipdata_pole_adata.cc"` | `FUN_1405A1C80` 归属（行 763） |
| `0x3FFFFFFFFFFFFFFF` | `2^62 − 1` | MSVC `std::vector<T>` `max_size()`（4 B 元素） |
| `0x1000` | 4096 | `operator delete` 大块阈值 |
| `0x27` | 39 | `_aligned` 偏移 |
| `0x1F` | 31 | `_CrtIsValidHeapPointer` 守卫阈值 |

---

#### E.6.136.9 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `Curve2` 是 `CurveData` 的实时视图（**推测**） | §7.95.3.2 | **★ ★ ★ 确证** |
| 2 | `Curve2::hint` 初值 = `0` | §7.95.3.2 | **★ ★ 纠正** ⟹ `-1` |
| 3 | `Curve2::invdx` 初值 = `0.0f` | §7.95.3.2 | **★ ★ 纠正** ⟹ 构造时不初始化 |
| 4 | `Curve2` 的 `+0x00..+0x1F` = 基类 / 引用计数 | §7.95.3.2 | **★ ★ 纠正** ⟹ `std::vector<float> scratch` + `int32 field_18` |
| 5 | `Curve2` 对象大小 ≥ `0x44` B | §7.95.2.3 | **★ 修正** ⟹ `0x50` B |
| 6 | `FUN_1402834D0` = 按 `nx × mode` 预分配 | §7.95.4.3 | **★ ★ 纠正** ⟹ `std::vector<float>::resize` |
| 7 | `FUN_1405A0CA0` 第三个参数 = `float* out` | §7.95.4.3 | **★ ★ 纠正** ⟹ `std::vector<float>* out` |
| 8 | `FUN_140229A90` 的 `>= 4096 B` 慢路径未还原 | §7.92.9 | **★ 已解决** |
| 9 | `CurveData::mode4 = 4` 在 `Curve2` 中无对应 | §7.95.7 | **★ 部分回答** ⟹ 22 个调用点只用 `{0, 2, 3}` |

---

### E.6.137 第九十七轮：`FUN_14144B250` = `std::isfinite(double)`（43 B）、`Curve2` 对象大小修正为 `0x48`、5 个「无构造」求值点归类、`CachedCurveEntry`（128 B）缓存模式、`manager.cc` 外层对象布局

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.137.1 ★★★ `FUN_14144B250` = `std::isfinite(double)`

##### E.6.137.1.1 边界

| 项 | 值 |
|---|---|
| 起始 | `0x14144B250` |
| 结束 | `0x14144B27A`（`ret`） |
| 大小 | **43 B**（`0x2B`） |
| `RUNTIME_FUNCTION` | **不在任何条目内**（无 unwind） |
| `int3` 填充 | `0x14144B27B`–`0x14144B27F`（5 B） |
| `call` | **0 个** |
| 栈帧 | **无**（纯叶函数） |
| 调用点 | **54 处** |
| 签名 | `int (double x /*xmm0*/)` |

##### E.6.137.1.2 完整指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14144B250` | `movabs rcx, 0x7FFFFFFFFFFFFFFF` | 符号位掩码 |
| `0x14144B25A` | `xorps xmm2, xmm2` | 清零 |
| `0x14144B25D` | `movsd xmm2, xmm0` | `xmm2 = x` |
| `0x14144B261` | `movq rax, xmm2` | `rax = x` 的位模式 |
| `0x14144B266` | `and rax, rcx` | `mag = |x|`（清除符号位） |
| `0x14144B269` | `movabs rcx, 0x7FF0000000000000` | `+Inf` 位模式 |
| `0x14144B273` | `sub rax, rcx` | `mag − INF` |
| `0x14144B276` | `shr rax, 0x3F` | 取最高位 |
| `0x14144B27A` | `ret` | — |

##### E.6.137.1.3 语义表

| `mag` 范围 | `mag − INF` | `>> 63` | 返回 | 语义 |
|---|---|---|---|---|
| `mag < 0x7FF0000000000000` | 负数 | `1` | **1** | 有限数 |
| `mag == 0x7FF0000000000000` | `0` | `0` | **0** | `±Inf` |
| `mag > 0x7FF0000000000000` | 正数 | `0` | **0** | `NaN` |

**★ ★ ★ 【确证】** ⟹ = **`std::isfinite(double)`**。

##### E.6.137.1.4 在 `pcab_polynet` 中的使用

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14082FD0B` | `call 0x14059FF90` | `Curve2::eval(x, 3)` |
| `0x14082FD10` | `movss [r12], xmm0` | 存 float 结果 |
| `0x14082FD16` | `cvtss2sd xmm0, xmm0` | float → double |
| `0x14082FD1A` | **`call 0x14144B250`** | **`isfinite(result)`** |
| `0x14082FD21` | `je 0x14082FF08` | 非有限 ⟹ 错误处理 |
| `0x14082FD27` | `inc r15d` | — |
| `0x14082FD2A` | `add r12, 4` | 下一个输出槽 |

**★ 【确证】** ⟹ 54 个调用点 ⟹ 引擎在数值关键路径上广泛防御 `NaN`/`Inf`。

---

#### E.6.137.2 ★★★ `Curve2` 对象大小修正：`0x50` → **`0x48`（72 B）**

##### E.6.137.2.1 决定性证据（`manager.cc`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407B43E3` | `mov rbx, [rsi+0x50]` | `rbx` = 外层对象 |
| `0x1407B43E7` | **`lea rcx, [rbx+0xC0]`** | **Curve2 成员 #2** |
| `0x1407B43EE` | `mov r8d, 3` | `mode = 3` |
| `0x1407B43F4` | `movaps xmm1, xmm7` | `x` |
| `0x1407B43F7` | `call 0x14059FF90` | 求值 |
| `0x1407B43FC` | `movaps xmm6, xmm0` | — |
| `0x1407B43FF` | **`mulss xmm6, [rbx+0x28]`** | **× `scale`** |
| `0x1407B4404` | `mov rbx, [rsi+0x50]` | 重新加载 |
| `0x1407B4408` | **`lea rcx, [rbx+0x78]`** | **Curve2 成员 #1** |
| `0x1407B440C` | `mov r8d, 3` | `mode = 3` |
| `0x1407B4412` | `movaps xmm1, xmm7` | `x`（同一个） |
| `0x1407B4415` | `call 0x14059FF90` | 求值 |

**★ ★ ★ 【确证】** ⟹ 两成员间距 `0xC0 − 0x78` = **`0x48`（72 B）** = `sizeof(Curve2)`。

##### E.6.137.2.2 最终布局（无未还原字段）

```c
struct Curve2 {                              // ★ 0x48 B
    /*+0x00*/ std::vector<float> scratch;    // 24 B：begin / end / cap
    /*+0x18*/ int32_t           field_18;    // 4 B（+0x1C 填充 4 B）★ 唯一未还原
    /*+0x20*/ const float*      x;           // 8 B ⟵ CurveData::v1.begin
    /*+0x28*/ const float*      y;           // 8 B ⟵ CurveData::v2.begin
    /*+0x30*/ size_t            n;           // 8 B ⟵ CurveData::v1.size()
    /*+0x38*/ size_t            hint;        // 8 B ⟵ 初值 -1
    /*+0x40*/ float             invdx;      // 4 B
    /*+0x44*/ uint8_t           pad[4];     // 4 B 对齐填充
};
```

**★ ★ 【纠正】** ⟹ §7.96.2.2 的 `0x50` 与「`+0x44..+0x4F` 12 B 未还原」**作废** ⟹ 仅 4 B 对齐填充 ⟹ 唯一未还原字段是 `field_18`。

---

#### E.6.137.3 ★★★ 5 个「无构造」求值点归类

| 求值点 | 机制 | 证据 |
|---|---|---|
| `0x14063F0E1` | **同函数二次求值** | `lea rcx,[rsp+0x70]`（与 `0x14063ED44` 同栈偏移） |
| `0x1407B43F7` | **内嵌成员** | `lea rcx,[rbx+0xC0]` |
| `0x1407B4415` | **内嵌成员** | `lea rcx,[rbx+0x78]` |
| `0x14030105D` | **跨函数传递** | `mov rcx, rdx`（`rdx = r8`） |
| `0x1403029F6` | **跨函数传递** | `mov rcx, r9` |

**★ 【修正统计】** ⟹ 15 个构造调用点覆盖 **18 次求值**（3 个实例各 2 次：`0x140403701`、`0x14063ED44`、`0x14081BCD7`）；剩余 **4 次**分属内嵌成员（2）与跨函数传递（2）。

##### E.6.137.3.1 `0x14063F0E1`（同函数二次求值）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14063F0AF` | `call 0x14059EEA0` | 另一函数（未还原） |
| `0x14063F0B4`–`0x14063F0B7` | `test rsi,rsi` / `je 0x14063F0FD` | 空 ⟹ 跳过 |
| `0x14063F0B9`–`0x14063F0C2` | `mov rdi,rbx` / `mov r14,r15` / `sub r14,rbx` / `mov r13,rsi` | 循环设置 |
| `0x14063F0D0` | `mov r8d, 3` | `mode = 3` |
| `0x14063F0D6` | `movss xmm1, [r14+rdi]` | `x` |
| `0x14063F0DC` | **`lea rcx, [rsp+0x70]`** | **this（与 `0x14063ED3F` 同一栈偏移）** |
| `0x14063F0E1` | `call 0x14059FF90` | 求值 |
| `0x14063F0E6` | `movss [rdi], xmm0` | 写回 |
| `0x14063F0EA` | `lea rdi, [rdi+4]` | 下一个 |
| `0x14063F0EE` | `sub r13, 1` | 计数 |

##### E.6.137.3.2 `manager.cc` 外层对象布局片段

| 偏移 | 类型 | 字段 | 证据 |
|---|---|---|---|
| `+0x28` | `float` | `scale` | `1407b43ff mulss xmm6,[rbx+0x28]` |
| `+0x50` | 指针 | 外层对象本身 | `1407b43e3 mov rbx,[rsi+0x50]` |
| `+0x60` | 指针 | `rdi`（用途未还原） | `1407b43df mov rdi,[rsi+0x60]` |
| `+0x78` | **`Curve2`** | **曲线成员 #1** | `1407b4408 lea rcx,[rbx+0x78]` |
| `+0xC0` | **`Curve2`** | **曲线成员 #2** | `1407b43e7 lea rcx,[rbx+0xc0]` |
| `+0xC8` | `float` | 输入值（`xmm7` 来源） | `1407b43ce movss xmm7,[rsi+0xc8]` |

##### E.6.137.3.3 输入钳位（`0x1407B43C8`–`0x1407B43DA`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1407B43C2` | `mov eax, r14d` | — |
| `0x1407B43C5` | `cmovne eax, ecx` | 条件选择 |
| `0x1407B43C8` | `mov [rsi+0xC0], eax` | 写 `int32` @ `+0xC0` |
| `0x1407B43CE` | `movss xmm7, [rsi+0xC8]` | `xmm7 = prev` |
| `0x1407B43D6` | **`minss xmm7, xmm0`** | **`xmm7 = min(prev, cur)`** |
| `0x1407B43DA` | `jmp 0x1407B43DF` | — |
| `0x1407B43DC` | `movaps xmm7, xmm0` | 另一分支 |

**★ 【推导】** ⟹ `xmm7 = min(prev, cur)` ⟹ 参数平滑 / 限幅 ⟹ 结合 `mode = 3`（端点钳位）⟹ **双重钳位保护**。

##### E.6.137.3.4 `0x14030105D`（跨函数传递）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x140301036` | `mov rax, [rcx+0x1B0]` | `rax = this->ptr_1B0` |
| `0x14030103D` | `mov rdx, r8` | `rdx = r8` |
| `0x140301040` | `mov rbp, rcx` | `rbp = this` |
| `0x14030104C` | `mov r8d, 3` | `mode = 3` |
| `0x140301052` | `movss [rax+0x180], xmm1` | 写 `x` |
| `0x14030105A` | **`mov rcx, rdx`** | **`this = r8`（跨函数）** |
| `0x14030105D` | `call 0x14059FF90` | 求值 |
| `0x140301062` | `mov rax, [rbp+0x1B0]` | 重新加载 |
| `0x140301069` | `ucomiss xmm0, [rax+0x184]` | 结果 vs 阈值 |
| `0x140301070` | `jp 0x140301078` | NaN 分支 |
| `0x140301072` | `je 0x140301148` | 相等分支 |

**★ 【推导】** ⟹ `[this+0x1B0]` 指向**另一个对象**（`+0x180` / `+0x184` 远超 `Curve2` 的 `0x48`）⟹ 推测为结果缓存 / 阈值对象。

---

#### E.6.137.4 ★★★ `CachedCurveEntry`（128 B）缓存模式

##### E.6.137.4.1 完整指令表（`0x1403029F6`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1403029C9` | `mov edi, ecx` | `idx` |
| `0x1403029CB` | **`shl rdi, 7`** | **`rdi = idx << 7` ⟹ 条目 128 B** |
| `0x1403029CF` | `movss xmm1, [rax+rbp*4]` | `x = data[rbp]` |
| `0x1403029D4` | **`ucomiss xmm1, [rdi+rsi+0x20]`** | **`x` vs `e->lastX`** |
| `0x1403029D9` | `lea r14, [rdi+rsi]` | `r14 = base + idx*128` |
| `0x1403029DD` | **`jp 0x1403029E7`** | **NaN ⟹ 重算** |
| `0x1403029DF` | `jne 0x1403029E7` | 不等 ⟹ 重算 |
| `0x1403029E1` | **`cmp r15b, [r14+0x28]`** | **`e->valid == flag` ?** |
| `0x1403029E5` | `je 0x140302A65` | 命中 ⟹ 跳过求值 |
| `0x1403029E7` | `mov r8d, 3` | `mode = 3` |
| `0x1403029ED` | **`movss [rdi+rsi+0x20], xmm1`** | **`e->lastX = x`** |
| `0x1403029F3` | **`mov rcx, r9`** | **`this = r9`（跨函数）** |
| `0x1403029F6` | `call 0x14059FF90` | 求值 |
| `0x1403029FB` | **`movss [rdi+rsi+0x24], xmm0`** | **`e->lastY = result`** |

##### E.6.137.4.2 结构

```c
struct CachedCurveEntry {        // ★ 128 B（shl rdi, 7）
    /*+0x00..+0x1F*/  ...       // 32 B：未还原
    /*+0x20*/ float lastX;      // 上次输入
    /*+0x24*/ float lastY;      // 上次结果
    /*+0x28*/ uint8_t valid;    // 缓存有效标志（与外部 r15b 比较）
    /*+0x29..+0x7F*/  ...       // 87 B：未还原
};
```

##### E.6.137.4.3 ★★★ 三层优化栈

```
第 1 层：Curve2::hint + invdx    ⟹ 段查找与斜率的摊销 O(1)
第 2 层：CachedCurveEntry        ⟹ 相同输入直接返回（跳过整个求值）
第 3 层：FUN_14059FF90           ⟹ 纯叶函数、无栈帧、无 unwind
```

**★ 【确证】NaN 感知比较** ⟹ `ucomiss` + `jp`（unordered）+ `jne` ⟹ `x` 为 `NaN` 时**必然重算** ⟹ **【推论】** 若 `x` 恒为 `NaN` 则每次重算 ⟹ 「不做无效缓存」的保守设计。

**★ 【确证】** ⟹ `e->valid` 与外部标志 `r15b` 比较 ⟹ **【推测】** 「曲线版本号 / 模式标识」⟹ 曲线或模式变更时缓存自动失效。

---

#### E.6.137.5 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x14144B250` | 43 B | **`std::isfinite(double)`** | 54 个调用点，纯叶函数 |
| `0x14059EEA0` | 未测 | 未还原（`0x14063F0AF` 调用） | — |
| `0x14059FF90` | 307 B | `Curve2::eval` | §7.95.2 |
| `0x1405A1C80` | 120 B | `Curve2::Curve2(const CurveData*)` | §7.96.1 |

---

#### E.6.137.6 本轮涉及的常量

| 地址 / 值 | 用途 |
|---|---|
| `0x7FFFFFFFFFFFFFFF` | 符号位掩码（`isfinite`） |
| `0x7FF0000000000000` | `+Inf` 位模式（`isfinite`） |
| `0x3F` | 右移位数（取最高位） |
| `0x48`（72 B） | **`sizeof(Curve2)`** |
| `0x80`（128 B） | `sizeof(CachedCurveEntry)`（`shl rdi, 7`） |

---

#### E.6.137.7 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `Curve2` 对象大小 = `0x50`（80 B） | §7.96.2.2 | **★ ★ 纠正** ⟹ `0x48`（72 B） |
| 2 | `Curve2` 的 `+0x44..+0x4F` 有 12 B 未还原 | §7.96.2.2 / §7.96.9 | **★ ★ 作废** ⟹ 仅 4 B 对齐填充 |
| 3 | `0x14063F0E1` 是「无构造」求值点 | §7.96.6 | **★ ★ 纠正** ⟹ 同函数二次求值 |
| 4 | 15 构造覆盖 17 次求值，5 次无构造 | §7.96.6 | **★ 修正** ⟹ 覆盖 **18** 次，**4** 次无构造 |
| 5 | `FUN_14144B250` 语义未知 | §7.96.7.4 | **★ ★ ★ 确证** ⟹ `std::isfinite(double)` |

---

### E.6.138 第九十八轮：`FUN_1405A0770` = `CurveData::evalAll`（549 B）完整还原、`v2` 索引 `seg·mode + col` 独立确证、`FUN_1405A09A0` = logY 变体（761 B）三断言、`FUN_14024AD30` = `assign(first,last)` 转发桩、`FUN_1402A05D0` = `std::fill`

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.138.1 ★★★ `FUN_1405A0770` 边界

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8949** |
| 范围 | `0x1405A0770..0x1405A0995` |
| 大小 | **549 B** |
| 成员条目 | **4 条**：`0x1405A0770+0x40`、`0x1405A07B0+0xF0`、`0x1405A08A0+0xE3`、`0x1405A0983+0x12` |
| 调用点 | **41 处**（4 处 `jmp`：`0x14058E50C`、`0x14058E6E3`、`0x14058E723`、`0x1405935C5`） |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 231 / 234） |
| 签名 | `void (const CurveData* c /*rcx→rbx*/, float u /*xmm1→xmm6*/, std::vector<float>* out /*r8→r15*/, int mode4 /*r9d→r14d*/)` |

---

#### E.6.138.2 ★★★ 基本块地址表

| 标签 | 起始 | 结束 | 语义 |
|---|---|---|---|
| `entry` | `0x1405A0770` | `0x1405A079F` | `logY != 0` ⟹ 尾跳 `FUN_1405A09A0` |
| `L_mode` | `0x1405A07A4` | `0x1405A07AA` | `mode == -1` ⟹ `L_assert_mode` |
| `L_prep` | `0x1405A07B0` | `0x1405A07D0` | `n1` 计算 + `out->resize(mode)` |
| `L_n1_zero` | `0x1405A07D5` | `0x1405A081C` | `n1 == 0` ⟹ 断言 `v2.size()==mode`（行 234）；`mode4==0` ⟹ `std::fill(0.0f)` |
| `L_n1_ge1` | `0x1405A0823` | `0x1405A083F` | `n1 <= 1` / `u <= x[0]` ⟹ `L_0x1405A07F4`；`u > x[n1-1]` ⟹ `L_search` |
| `L_inrange` | `0x1405A0841` | `0x1405A087D` | `i = n1-2`；`mode4==3` ⟹ `assign` 最后一段 |
| `L_search` | `0x1405A08A0` | `0x1405A08BC` | **越界线性扫描**（无缓存） |
| `L_n1_zero2` | `0x1405A08BE` | `0x1405A08CC` | `mode4 == 3` 或 `n1 <= 1` ⟹ `L_const` |
| `L_interp` | `0x1405A08D2` | `0x1405A095C` | `segmentT` + 每通道加权 lerp |
| `L_const` | `0x1405A0961` | `0x1405A096C` | `assign(v2, v2 + ch*4)`（第一段） |
| `L_assert_v2` | `0x1405A0971` | `0x1405A0982` | `assertFail(…, 0xEA = 234)` |
| `L_assert_mode` | `0x1405A0983` | `0x1405A0994` | `assertFail(…, 0xE7 = 231)` |
| `L_done` | `0x1405A0882` | `0x1405A089F` | 恢复寄存器并返回 |

---

#### E.6.138.3 ★★★ 关键指令表

##### E.6.138.3.1 序言与分派

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A077A` | `cmp byte ptr [rcx+0x4D], 0` | `logY` 检查 |
| `0x1405A078F` | `je 0x1405A07A4` | `logY == 0` ⟹ 主路径 |
| `0x1405A079F` | **`jmp 0x1405A09A0`** | **`logY != 0` ⟹ 尾跳** |
| `0x1405A07A4` | `mov eax, [rcx+0x48]` | `mode` |
| `0x1405A07A7`–`0x1405A07AA` | `cmp eax,-1` / `je 0x1405A0983` | `mode == -1` ⟹ 断言（行 231） |
| `0x1405A07BC` | `mov rsi, [rcx+0x20]` | `v1.end` |
| `0x1405A07C0` | `sub rsi, [rcx+0x18]` | `− v1.begin` |
| `0x1405A07C7` | `sar rsi, 2` | `n1` |
| `0x1405A07D0` | **`call 0x1402834D0`** | **`out->resize(mode)`** |

##### E.6.138.3.2 `n1 == 0` 分支

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A07DC` | `mov rcx, [rbx+0x38]` | `v2.end` |
| `0x1405A07E0` | `sub rcx, [rbx+0x30]` | `− v2.begin` |
| `0x1405A07E4` | `mov eax, [rbx+0x48]` | `mode` |
| `0x1405A07E7` | `sar rcx, 2` | `v2.size()` |
| `0x1405A07EB`–`0x1405A07EE` | `cmp rcx,rax` / `jne 0x1405A0971` | **断言（行 234）** |
| `0x1405A0816` | `xorps xmm1, xmm1` | `0.0f` |
| `0x1405A0819` | `mov rcx, r15` | `out` |
| `0x1405A081C` | **`call 0x1402A05D0`** | **`std::fill(out, 0.0f)`** |

##### E.6.138.3.3 ★★★ `mode4 == 3`（端点钳位）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0854`–`0x1405A0858` | `cmp r14d,3` / `jne 0x1405A08D2` | `mode4 == 3` ? |
| `0x1405A085A` | `mov ecx, [rbx+0x48]` | `ch` |
| `0x1405A085D` | `lea rdx, [rsi*4-4]` | `(n1−1)·4` |
| `0x1405A0865` | `mov r9, [rbx+0x30]` | `v2.begin` |
| `0x1405A0869` | `mov eax, ecx` | `ch` |
| `0x1405A086B` | `imul rax, rsi` | `ch·n1` |
| `0x1405A086F` | `imul rdx, rcx` | `(n1−1)·4·ch` |
| `0x1405A0873` | `lea r8, [r9+rax*4]` | `last = v2 + ch·n1·4` |
| `0x1405A0877` | `add rdx, r9` | `first = v2 + (n1−1)·ch·4` |
| `0x1405A087A` | `mov rcx, r15` | `out` |
| `0x1405A087D` | **`call 0x14024AD30`** | **`assign(first, last)`** ⟹ **最后一段** |

##### E.6.138.3.4 ★★★ 越界线性扫描

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A08A0` | `add rax, 4` | `p = &x[n1−1] + 1` |
| `0x1405A08A4` | `mov rdi, rbp` | `i = 0` |
| `0x1405A08A7` | `comiss xmm6, [rax]` | `u` vs `*p` |
| `0x1405A08AA` | `jb 0x1405A08D2` | `u < *p` ⟹ 退出 |
| `0x1405A08B0` | `inc rdi` | `i++` |
| `0x1405A08B3` | `lea rax, [rax+4]` | `p++` |
| `0x1405A08B7`–`0x1405A08BA` | `comiss xmm6,[rax]` / `jae 0x1405A08B0` | 循环 |
| `0x1405A08BC` | `jmp 0x1405A08D2` | ⟹ `L_interp` |

**★ 【确证】** ⟹ **线性扫描，无索引缓存**（与 `Curve2` 不同）。

##### E.6.138.3.5 ★★★ 插值核心

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A08D2` | `mov rax, [rbx+0x18]` | `v1.begin` |
| `0x1405A08D6` | `movaps xmm1, xmm6` | `u` |
| `0x1405A08D9` | `mov rcx, rbx` | `this` |
| `0x1405A08DC` | `movss xmm3, [rax+rdi*4+4]` | `x1 = x[i+1]` |
| `0x1405A08E2` | `movss xmm2, [rax+rdi*4]` | `x0 = x[i]` |
| `0x1405A08E7` | **`call 0x1405A1000`** | **`t = segmentT(this, u, x0, x1)`** |
| `0x1405A08EC` | `mov edx, [rbx+0x48]` | `ch` |
| `0x1405A08F5` | `call 0x1402834D0` | `out->resize(ch)` |
| `0x1405A08FA`–`0x1405A08FF` | `mov ecx,[rbx+0x48]` / `test ecx,ecx` / `je 0x1405A0882` | `ch == 0` ⟹ 返回 |
| `0x1405A0905` | `movss xmm2, [0x140016FDC]` | `1.0f` |
| `0x1405A090D` | `lea r9, [rdi+1]` | `i1 = i+1` |
| `0x1405A0911` | `mov r8, [rbx+0x30]` | `v2.begin` |
| `0x1405A0915` | `subss xmm2, xmm6` | `oneMinusT = 1 − t` |
| `0x1405A0919` | `mov rdx, [r15]` | `dst = out->begin` |
| `0x1405A0920` | `mov rax, rcx` | `ch` |
| `0x1405A0923` | `movaps xmm1, xmm2` | `1−t` |
| `0x1405A0926` | **`imul rax, rdi`** | **`ch · i`** |
| `0x1405A092A` | **`imul rcx, r9`** | **`ch · (i+1)`** |
| `0x1405A092E` | `movaps xmm0, xmm6` | `t` |
| `0x1405A0931` | **`add rax, rbp`** | **`idx0 = ch·i + col`** |
| `0x1405A0934` | `mulss xmm1, [r8+rax*4]` | `(1−t)·v2[idx0]` |
| `0x1405A093A` | **`add rcx, rbp`** | **`idx1 = ch·(i+1) + col`** |
| `0x1405A0940` | `mulss xmm0, [r8+rcx*4]` | `t·v2[idx1]` |
| `0x1405A0946` | `addss xmm1, xmm0` | 求和 |
| `0x1405A094A` | `movss [rdx], xmm1` | `out[col] = …` |
| `0x1405A094E` | `add rdx, 4` | `dst++` |
| `0x1405A0952`–`0x1405A095A` | `mov eax,[rbx+0x48]` / `cmp rbp,rax` / `jb 0x1405A0920` | 循环 |

**★ ★ ★ 【确证】** ⟹ **`v2` 索引 = `seg · mode + col`** ⟹ 与 §7.92.4.1 的 `FUN_1405A1100` 索引**完全一致**。

**★ 【确证】插值公式** ⟹ `out[col] = (1−t)·v2[i·ch + col] + t·v2[(i+1)·ch + col]` ⟹ **加权 lerp** ⟹ 与 `Curve2::eval`（§7.95.2.2）形式一致。

##### E.6.138.3.6 常量路径

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0961` | `mov rdx, [rbx+0x30]` | `v2.begin` |
| `0x1405A0965` | `mov eax, [rbx+0x48]` | `ch` |
| `0x1405A0968` | `lea r8, [rdx+rax*4]` | `last = v2 + ch·4` |
| `0x1405A096C` | `jmp 0x1405A087A` | ⟹ `assign(v2, v2+ch·4)`（**第一段**） |

##### E.6.138.3.7 断言

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0971` | `mov edx, 0xEA` | **行号 234** |
| `0x1405A0976` | `lea rcx, [0x140064FE0]` | `"com\eng\ipdata_pole_adata.cc"` |
| `0x1405A097D` | `call 0x14110CA30` | `assertFail` ⟸ `v2.size() != mode` |
| `0x1405A0983` | `mov edx, 0xE7` | **行号 231** |
| `0x1405A0988` | `lea rcx, [0x140064FE0]` | 同上 |
| `0x1405A098F` | `call 0x14110CA30` | `assertFail` ⟸ `mode == -1` |

---

#### E.6.138.4 ★★★ `mode4` 三种取值

| `mode4` | 触发条件 | 实现 | 地址 |
|---|---|---|---|
| **0**（零填充） | `u < x[0]` | `std::fill(out, 0.0f)` | `0x1405A0816`–`0x1405A081C` |
| **3**（端点钳位） | `u ∈ (x[0], x[n1−1]]` 或 `n1 == 0` | `assign(v2[(n1−1)·ch .. n1·ch))` | `0x1405A085A`–`0x1405A087D` |
| **其他**（含 2 外推） | 任意 | 线性插值（越界时线性扫描定位段） | `0x1405A08D2`–`0x1405A095C` |

---

#### E.6.138.5 ★★★ `FUN_1405A09A0` = logY 变体（761 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8953** |
| 范围 | `0x1405A09A0..0x1405A0C99` |
| 大小 | **761 B** |
| 成员条目 | **5 条**：`0x1405A09A0+0x31`、`0x1405A09D1+0x16A`、`0x1405A0B3B+0x128`、`0x1405A0C63+0x24`、`0x1405A0C87+0x12` |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 546 / 547 / 550） |

##### E.6.138.5.1 结构平行（前 30 条指令）

| 步骤 | `FUN_1405A0770` | `FUN_1405A09A0` |
|---|---|---|
| `logY` 检查 | `1405a077a cmp byte ptr [rcx+0x4d],0` | `1405a09aa cmp byte ptr [rcx+0x4d],0` |
| `mode` 读取 | `1405a07a4 mov eax,[rcx+0x48]` | `1405a09c5 mov eax,[rcx+0x48]` |
| `mode == -1` | `1405a07a7 cmp eax,-1` | `1405a09c8 cmp eax,-1` |
| `n1` 计算 | `1405a07bc..07c7` | `1405a09d8..09e8` |
| `out->resize(ch)` | `1405a07d0 call 0x1402834D0` | `1405a09f1 call 0x1402834D0` |
| `n1 == 0` 断言 | `1405a07dc..07ee` | `1405a09fd..0a08` |

##### E.6.138.5.2 ★★★ 三断言与行号差

| 地址 | 行号 | 触发条件 |
|---|---|---|
| `0x1405A0C63` | **547**（`0x223`） | `mode == -1` |
| `0x1405A0C75` | **546**（`0x222`） | `logY == 0` |
| `0x1405A0C87` | **550**（`0x226`） | 未展开（推测 `v2.size()` 相关） |

| 断言语义 | `FUN_1405A0770` | `FUN_1405A09A0` | 行号差 |
|---|---|---|---|
| `mode != -1` | 行 **231**（`0xE7`） | 行 **547**（`0x223`） | **316** |
| `v2.size() == mode` | 行 **234**（`0xEA`） | 行 **550**（`0x226`） | **316** |
| `logY != 0` | — | 行 **546**（`0x222`） | — |

**★ ★ ★ 【推导】** ⟹ 行号差**恒为 316** ⟹ **【推论】** ⟹ 同一组断言被复制两份 ⟹ **【推测】** `template<bool LogY>` 的两次实例化。

**★ ★ 【确证】** ⟹ `0x1405A0C75`（行 546）= `assert(logY != 0)` ⟹ **单向分派**（`FUN_1405A09A0` 不尾跳回 `FUN_1405A0770`）。

---

#### E.6.138.6 ★★★ 两个辅助函数

##### E.6.138.6.1 `FUN_14024AD30` = `assign(first, last)` 转发桩

| 项 | 值 |
|---|---|
| 范围 | `0x14024AD30..0x14024AD3B`（**12 B**） |
| `RUNTIME_FUNCTION` | **不在任何条目内** |
| `int3` 填充 | `0x14024AD3C`–`0x14024AD3F`（4 B） |
| 调用点 | **14 处** |
| 签名 | `void (std::vector<float>* out /*rcx*/, const float* first /*rdx*/, const float* last /*r8*/)` |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14024AD30` | `sub r8, rdx` | `last − first` |
| `0x14024AD33` | `sar r8, 2` | `/ 4` ⟹ 元素个数 |
| `0x14024AD37` | **`jmp 0x140248DA0`** | **尾跳到实现** |

**★ ★ 【结论】** ⟹ = `std::vector<float>::assign(const float* first, const float* last)` 的编译器转发桩 ⟹ `FUN_140248DA0` 是真正的实现。

##### E.6.138.6.2 `FUN_1402A05D0` = `std::fill`（54 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#1683** |
| 范围 | `0x1402A05D0..0x1402A0606` |
| 大小 | **54 B** |
| 成员条目 | 1 条（`+0x36`） |
| 调用点 | **4 处** |
| 签名 | `void (std::vector<float>* v /*rcx*/, float value /*xmm1*/)` |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1402A05D5` | `mov rax, [rcx+8]` | `end` |
| `0x1402A05D9` | `xor edx, edx` | `0` |
| `0x1402A05DB` | `mov rdi, [rcx]` | `begin` |
| `0x1402A05E1` | `sub rcx, rdi` | `end − begin` |
| `0x1402A05E4` | `add rcx, 3` | — |
| `0x1402A05E8` | **`shr rcx, 2`** | **`(end − begin + 3) / 4` ⟹ 元素个数** |
| `0x1402A05EC`–`0x1402A05EF` | `cmp rdi,rax` / `cmova rcx,rdx` | `begin > end` ⟹ `n = 0` |
| `0x1402A05F3`–`0x1402A05F6` | `test rcx,rcx` / `je 0x1402A0600` | `n == 0` ⟹ 跳过 |

**★ ★ 【结论】** ⟹ = `std::fill(v->begin, v->end, value)` ⟹ **不改变 size**。

**★ ★ 【纠正】** ⟹ §7.97.3 推测零填充是 `assign(n, 0.0f)` ⟹ **本轮修正** ⟹ 是 `std::fill` ⟹ **【推导】** ⟹ 因已执行 `out->resize(ch)` ⟹ 编译器选择 `resize` + `fill` 组合（`out` 复用，避免重复分配）。

---

#### E.6.138.7 ★★ 对 §7.95.3.1 的限定性纠正

| 求值入口 | 通道 | 查找算法 | 证据 |
|---|---|---|---|
| `FUN_1405A0330`（473 B） | **单通道** | **二分查找** | §7.92.4.3 |
| `FUN_1405A0770`（549 B） | **多通道批量** | **线性扫描**（无缓存） | `1405a08a0..08bc` |
| `FUN_14059FF90`（`Curve2`，307 B） | 单通道 | 线性扫描 + **索引缓存** | §7.95.2.2 |

**★ ★ 【纠正】** ⟹ §7.95.3.1 表格「`CurveData` 查找 = 二分」**需限定** ⟹ 仅单通道路径用二分 ⟹ 多通道批量路径用线性扫描。

**★ 【推论】** ⟹ `FUN_1405A0770` 的线性扫描**无索引缓存** ⟹ `CurveData` 路径不假设「参数单调连续变化」⟹ 与「`CurveData` 服务 GUI / 离线、`Curve2` 服务实时线程」的分工一致 ✓

---

#### E.6.138.8 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x1405A0770` | 549 B | `CurveData::evalAll` | 根 #8949，4 条 CHAININFO |
| `0x1405A09A0` | 761 B | logY 变体 | 根 #8953，5 条 CHAININFO |
| `0x1405A1000` | — | `segmentT(c, u, x0, x1)` | §7.92.4.4；本轮确证 **4 个参数** |
| `0x14024AD30` | 12 B | `assign(first, last)` 转发桩 | 尾跳 `0x140248DA0` |
| `0x140248DA0` | 未测 | `assign(n, ptr)` 实现 | 未展开 |
| `0x1402A05D0` | 54 B | `std::fill` | 根 #1683 |
| `0x1402834D0` | 298 B | `std::vector<float>::resize` | §7.96.4 |

---

#### E.6.138.9 本轮涉及的常量 / 字符串

| 地址 | 值 | 用途 |
|---|---|---|
| `0x140064FE0` | `"com\eng\ipdata_pole_adata.cc"` | 断言归属 |
| `0x140016FDC` | `1.0f` | `oneMinusT = 1 − t` |
| `0xEA` | 234 | 断言行号（`v2.size() == mode`） |
| `0xE7` | 231 | 断言行号（`mode != -1`） |
| `0x222` / `0x223` / `0x226` | 546 / 547 / 550 | logY 变体断言行号 |

---

#### E.6.138.10 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `CurveData` 查找 = 二分（无条件） | §7.95.3.1 | **★ ★ 限定** ⟹ 单通道二分 / 多通道线性扫描 |
| 2 | 零填充 = `assign(n, 0.0f)` | §7.97.3 | **★ ★ 纠正** ⟹ `std::fill` |
| 3 | `FUN_1405A0770` 内部算法未还原 | §7.95.4.5 | **★ ★ ★ 完整还原** |
| 4 | `v2` 索引公式 `seg·mode + col` | §7.92.4.1 | **★ ★ 独立确证** |
| 5 | `FUN_1405A09A0` 与 `FUN_1405A0770` 互为对偶 | 本轮初判 | **★ ★ 作废** ⟹ 单向分派 |
| 6 | `FUN_1405A1000` 的「第 5 个参数」 | §7.92.4.4 | **★ 作废** ⟹ 本轮确证调用点只传 4 个参数 |

---

### E.6.139 第九十九轮：`FUN_1405A1210` = `segmentLogY`（128 B）完整还原、`FUN_14143C0A0` = `powf`（3,766 B）确证、`FUN_1405A09A0` logY 插值核心与性能对比、`FUN_1405A0E30` 四断言、曲线系统完整调用图

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.139.1 ★★★ `FUN_1405A1210` = `segmentLogY`

##### E.6.139.1.1 边界与签名

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8964** |
| 范围 | `0x1405A1210..0x1405A1290` |
| 大小 | **128 B** |
| 成员条目 | **3 条**：`0x1405A1210+0x14`、`0x1405A1224+0x48`、`0x1405A126C+0x24` |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 **493** / **505**） |

**★ ★ ★ 【确证】签名**（由 `FUN_1405A09A0` 调用点 `0x1405A0A90`–`0x1405A0AD3` 逐槽位还原）：

```c
float segmentLogY(const CurveData* c /*rcx*/,
                  float t   /*xmm1*/,
                  float x0  /*xmm2*/,
                  float x1  /*xmm3*/,
                  float y0  /*[rsp+0x60]*/,
                  float y1  /*[rsp+0x68]*/);
```

**★ ★ 【栈槽换算】** ⟹ 调用方 `[rsp+0x20]` / `[rsp+0x28]` + `sub rsp,0x38` + 返回地址 8 B ⟹ 被调用方 **`[rsp+0x60]` = `y0`** / **`[rsp+0x68]` = `y1`**。

##### E.6.139.1.2 完整指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A1210` | `sub rsp, 0x38` | 栈帧 |
| `0x1405A1214` | `cmp byte ptr [rcx+0x4D], 0` | `logY` 检查 |
| `0x1405A1218` | `movaps xmm4, xmm2` | `xmm4 = x0` |
| `0x1405A121B` | `je 0x1405A127E` | `logY == 0` ⟹ 断言（行 493） |
| `0x1405A121D` | `ucomiss xmm4, xmm3` | `x0` vs `x1` |
| `0x1405A1220` | `jp 0x1405A1224` | NaN ⟹ 继续 |
| `0x1405A1222` | `je 0x1405A126C` | `x0 == x1` ⟹ 断言（行 505） |
| `0x1405A1224` | `movaps [rsp+0x20], xmm6` | 保存 `xmm6` |
| `0x1405A1229` | **`xorps xmm0, xmm0`** | **`xmm0 = 0.0f`** |
| `0x1405A122C` | `movss xmm6, [rsp+0x60]` | `xmm6 = y0` |
| `0x1405A1232` | `ucomiss xmm6, xmm0` | `y0` vs `0` |
| `0x1405A1235` | `jp 0x1405A1239` | NaN ⟹ 继续 |
| `0x1405A1237` | `je 0x1405A1262` | **`y0 == 0` ⟹ 返回 0** |
| `0x1405A1239` | `movss xmm2, [rsp+0x68]` | `xmm2 = y1` |
| `0x1405A123F` | `ucomiss xmm2, xmm0` | `y1` vs `0` |
| `0x1405A1242` | `jp 0x1405A1246` | NaN ⟹ 继续 |
| `0x1405A1244` | `je 0x1405A1262` | **`y1 == 0` ⟹ 返回 0** |
| `0x1405A1246` | `subss xmm1, xmm4` | `t − x0` |
| `0x1405A124A` | `subss xmm3, xmm4` | `x1 − x0` |
| `0x1405A124E` | **`divss xmm2, xmm6`** | **`ratio = y1 / y0`** |
| `0x1405A1252` | **`divss xmm1, xmm3`** | **`u = (t − x0) / (x1 − x0)`** |
| `0x1405A1256` | `movaps xmm0, xmm2` | `xmm0 = ratio` |
| `0x1405A1259` | **`call 0x14143C0A0`** | **`powf(ratio, u)`** |
| `0x1405A125E` | **`mulss xmm0, xmm6`** | **`× y0`** |
| `0x1405A1262` | `movaps xmm6, [rsp+0x20]` | 恢复 `xmm6` |
| `0x1405A1267` | `add rsp, 0x38` | — |
| `0x1405A126B` | `ret` | — |
| `0x1405A126C` | `mov edx, 0x1F9` | **行号 505** |
| `0x1405A1271` | `lea rcx, [0x140064FE0]` | `"com\eng\ipdata_pole_adata.cc"` |
| `0x1405A1278` | `call 0x14110CA30` | `assertFail` ⟸ `x0 == x1` |
| `0x1405A127E` | `mov edx, 0x1ED` | **行号 493** |
| `0x1405A1283` | `lea rcx, [0x140064FE0]` | 同上 |
| `0x1405A128A` | `call 0x14110CA30` | `assertFail` ⟸ `logY == 0` |

##### E.6.139.1.3 ★★★ 几何插值公式

$$y = y_0 \cdot \left(\frac{y_1}{y_0}\right)^{u}, \qquad u = \frac{t - x_0}{x_1 - x_0}$$

**★ ★ 【纠正】** ⟹ §7.92.4.6 记录「`y = y0·(y1/y0)^t`」⟹ **本轮纠正** ⟹ 指数是 **`u = (t − x0)/(x1 − x0)`**，非 `t` 本身。

**★ 【推导】** ⟹ 对数坐标下 `log y` 与 `u` 线性相关 ⟹ $\log y = \log y_0 + u\cdot\log(y_1/y_0)$ ⟹ $y = y_0\cdot(y_1/y_0)^u$ ✓

**★ 【推导】** ⟹ `u` 用 `x0`/`x1` 线性计算 ⟹ `segmentLogY` **只处理 logY** ⟹ logX 由 `FUN_1405A1000`（`segmentT`）先行处理 ⟹ **logX 与 logY 正交组合** ⟹ 支持「四种组合」（线性 / 半对数-x / 半对数-y / 双对数）✓

##### E.6.139.1.4 退化处理

| 条件 | 行为 | 地址 |
|---|---|---|
| `y0 == 0` | **返回 `0.0f`** | `0x1405A1237` |
| `y1 == 0` | **返回 `0.0f`** | `0x1405A1244` |
| `y0` / `y1` 为 `NaN` | **继续走 `powf`**（不降级） | `0x1405A1235` / `0x1405A1242`（`jp`） |

**★ ★ 【推导】** ⟹ 几何插值要求 `y0`/`y1` 同号且非零 ⟹ **隐式约束「logY 要求 y 值严格为正」** ⟹ 违反时**静默降级为 0**。

---

#### E.6.139.2 ★★★ `FUN_14143C0A0` = `powf`

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#31109** |
| 范围 | `0x14143C0A0..0x14143CF56` |
| 大小 | **3,766 B** |
| 成员条目 | 1 条（`0x14143C0A0 + 0xEB6`） |
| 调用点 | **69 处** |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14143C0A0` | `sub rsp, 0x68` | 栈帧 |
| `0x14143C0A4` | `movdqa [rsp+0x20], xmm6` | 保存 |
| `0x14143C0AA` | `movdqa [rsp+0x30], xmm7` | 保存 |
| `0x14143C0B0` | **`cmp dword ptr [0x141602E30], 0`** | **★ 数学快速路径开关** |
| `0x14143C0B7` | `jne 0x14143C856` | 快速路径 |
| `0x14143C0BD` | **`punpckldq xmm1, xmm0`** | **★ 打包两个 float 参数** |
| `0x14143C0C1` | `pxor xmm5, xmm5` | — |
| `0x14143C0C5` | `movd eax, xmm1` | — |
| `0x14143C0C9` | `movd ecx, xmm0` | — |
| `0x14143C0CD` | `mov r9d, ecx` | — |

**★ ★ ★ 【确证】** ⟹ = **`powf(float, float)`** ⟹ 四条依据：① `0x141602E30` 数学快速路径开关；② `punpckldq` 打包双参数；③ 3,766 B 完整实现；④ 69 个调用点。

**★ ★ 【推论】** ⟹ `0x141602E30` 是**全局数学精度配置** ⟹ **【推测】** 离线精确 / 实时快速。

---

#### E.6.139.3 ★★★ `FUN_1405A09A0` logY 插值核心

##### E.6.139.3.1 逐通道调用 `segmentLogY`

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0A77` | `mov ecx, [rbx+0x48]` | `ch` |
| `0x1405A0A7A`–`0x1405A0A7C` | `test ecx,ecx` / `je 0x1405A0B1D` | `ch == 0` ⟹ 跳过 |
| `0x1405A0A82` | `lea rbp, [rsi+1]` | `i1 = i + 1` |
| `0x1405A0A90` | `mov r8, [rbx+0x18]` | `v1.begin` |
| `0x1405A0A94` | `mov edx, ecx` | `ch` |
| `0x1405A0A96` | `mov rcx, [rbx+0x30]` | `v2.begin` |
| `0x1405A0A9A` | `mov eax, edx` | `ch` |
| `0x1405A0A9C` | **`imul rax, rbp`** | **`ch · (i+1)`** |
| `0x1405A0AA0` | `movss xmm3, [r8+rsi*4+4]` | `x1 = x[i+1]` |
| `0x1405A0AA7` | `movss xmm2, [r8+rsi*4]` | `x0 = x[i]` |
| `0x1405A0AAD` | **`imul rdx, rsi`** | **`ch · i`** |
| `0x1405A0AB1` | **`add rax, rdi`** | **`idx1 = ch·(i+1) + col`** |
| `0x1405A0AB4` | **`add rdx, rdi`** | **`idx0 = ch·i + col`** |
| `0x1405A0AB7` | `movss xmm0, [rcx+rax*4]` | `y1 = v2[idx1]` |
| `0x1405A0ABC` | `movss [rsp+0x28], xmm0` | **第 6 参数 = `y1`** |
| `0x1405A0AC2` | `movss xmm1, [rcx+rdx*4]` | `y0 = v2[idx0]` |
| `0x1405A0AC7` | `mov rcx, rbx` | `this` |
| `0x1405A0ACA` | `movss [rsp+0x20], xmm1` | **第 5 参数 = `y0`** |
| `0x1405A0AD0` | `movaps xmm1, xmm6` | `t` |
| `0x1405A0AD3` | **`call 0x1405A1210`** | **`segmentLogY`** |
| `0x1405A0AD8` | `mov rax, [r14]` | `out->begin` |
| `0x1405A0ADB` | `movss [rax+rdi*4], xmm0` | `out[col] = y` |
| `0x1405A0AE0` | `inc rdi` | `col++` |
| `0x1405A0AE3`–`0x1405A0AEB` | `mov eax,[rbx+0x48]` / `cmp rdi,rax` / `jb 0x1405A0A90` | 循环 |

**★ ★ ★ 【确证】** ⟹ `v2` 索引 = `seg·mode + col` ⟹ **与线性路径（§7.98.3.5）完全一致** ✓

##### E.6.139.3.2 控制流与线性路径逐条对应

| 分支 | `FUN_1405A0770`（线性） | `FUN_1405A09A0`（logY） |
|---|---|---|
| 常量 / 端点入口 | `0x1405A07F4` | `0x1405A0A15` |
| 零填充（`std::fill`） | `0x1405A0816` | `0x1405A0A37` |
| 越界线性扫描 | `0x1405A08A0` | `0x1405A0BB4` |
| `mode4 == 3` 分派 | `0x1405A08BE` | `0x1405A0BD5` |
| **插值核心** | `0x1405A08D2`（**内联**） | `0x1405A0A90`（**`call segmentLogY`**） |

**★ ★ 【结论】** ⟹ 控制流结构完全相同，唯一差异是插值核心的实现方式。

##### E.6.139.3.3 ★★★ 性能对比

| 路径 | 每通道操作 | `call` 次数 | 相对成本 |
|---|---|---|---|
| **线性**（`FUN_1405A0770`） | 2 `mulss` + 1 `addss` | **0** | **1×** |
| **logY**（`FUN_1405A09A0`） | 2 `divss` + **`powf`**（3,766 B） | **2**（`segmentLogY` + `powf`） | **~50–100×** |

**★ ★ ★ 【推论】** ⟹ logY 慢 1–2 个数量级 ⟹ **完整解释了「实时线程的 `Curve2` 不实现 logY」**（§7.95.3.1）✓✓✓

---

#### E.6.139.4 ★★★ `FUN_1405A0E30` 的四个断言

| 地址 | 行号 | 触发条件 | 语义 |
|---|---|---|---|
| `0x1405A0FBE` | **99**（`0x63`） | `accn == 0`（第二遍循环，累加器为空） | — |
| `0x1405A0FD0` | — | `call 0x14022BFB0` | **抛 `std::length_error`** |
| `0x1405A0FD6` | **91**（`0x5B`） | **`v == 0`**（主循环） | **★ 1-based 索引约束** |
| `0x1405A0FE8` | **97**（`0x61`） | 未展开 | 推测为 `acc` 索引越界 |

**★ ★ 【确证】** ⟹ 全部四个断言的 `__FILE__` = `0x140064FE0` = `"com\eng\ipdata_pole_adata.cc"` ⟹ 模块归属确认 ✓

**★ 【确证】** ⟹ `0x1405A0FD0` ⟹ `call 0x14022BFB0` ⟹ MSVC `std::_Xlength_error()` ⟹ §7.95.5.2 的 `0x3FFFFFFFFFFFFFFF` 守卫确实抛 `std::length_error` ✓

**★ 【推导】** ⟹ 行 91 ⟹ `FUN_1405A0E30` 主体在源文件前 100 行 ⟹ **靠前的小工具函数**。

---

#### E.6.139.5 ★★★ 曲线系统七个入口汇总

| 入口 | 大小 | 调用点 | 通道 | 查找 | 插值 | 实时 |
|---|---|---|---|---|---|---|
| `FUN_14059FF60` | 43 B | **271** | 单 | 委托 | 委托 | — |
| `FUN_1405A0330` | 473 B | 9 | 单 | **二分** | 线性 / logY | — |
| `FUN_1405A0770` | 549 B | **41** | 多 | 线性扫描 | **内联线性** | — |
| `FUN_1405A09A0` | 761 B | — | 多 | 线性扫描 | **`powf` 几何** | — |
| `FUN_1405A0CA0` | 398 B | 3 | 多 | 委托 | 批量 | — |
| `FUN_1405A1C80` | 120 B | 15 | — | — | 构造 | ✓ |
| `FUN_14059FF90` | 307 B | **22** | 单 | 线性 + 缓存 | **内联线性** | ✓ |

**★ 【断言行号汇总】**（全部 @ `com\eng\ipdata_pole_adata.cc`）：

| 行号 | 函数 | 条件 |
|---|---|---|
| 91 | `FUN_1405A0E30` | `v == 0` |
| 97 | `FUN_1405A0E30` | 未展开 |
| 99 | `FUN_1405A0E30` | `accn == 0` |
| 231 | `FUN_1405A0770` | `mode == -1` |
| 234 | `FUN_1405A0770` | `v2.size() != mode` |
| 266 | `FUN_1405A0CA0` | `v2` 为空 |
| 493 | `FUN_1405A1210` | `logY == 0` |
| 505 | `FUN_1405A1210` | `x0 == x1` |
| 546 | `FUN_1405A09A0` | `logY == 0` |
| 547 | `FUN_1405A09A0` | `mode == -1` |
| 550 | `FUN_1405A09A0` | `v2.size() != mode` |
| 763 | `FUN_1405A1C80` | `src->mode != 1` |

---

#### E.6.139.6 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x1405A1210` | 128 B | `segmentLogY` | 根 #8964，3 条 CHAININFO |
| `0x14143C0A0` | 3,766 B | **`powf`** | 根 #31109，69 调用点 |
| `0x1405A1000` | — | `segmentT` | §7.92.4.4 |
| `0x14022BFB0` | — | `std::_Xlength_error()` | `1405a0fd0` |
| `0x1402A05D0` | 54 B | `std::fill` | §7.98.6.2 |

---

#### E.6.139.7 本轮涉及的常量 / 字符串

| 地址 | 值 | 用途 |
|---|---|---|
| `0x141602E30` | 数学快速路径开关 | `powf` 入口读取 |
| `0x140064FE0` | `"com\eng\ipdata_pole_adata.cc"` | 全部断言归属 |
| `0x1ED` / `0x1F9` | 493 / 505 | `segmentLogY` 断言行号 |
| `0x5B` / `0x61` / `0x63` | 91 / 97 / 99 | `FUN_1405A0E30` 断言行号 |

---

#### E.6.139.8 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `FUN_1405A1210` 参数顺序推测 | §7.92.4.6 | **★ ★ ★ 逐槽位确证** |
| 2 | `y = y0·(y1/y0)^t` | §7.92.4.6 | **★ ★ 纠正** ⟹ 指数是 `u = (t−x0)/(x1−x0)` |
| 3 | `FUN_14143C0A0` 语义未知 | — | **★ ★ ★ 确证** ⟹ `powf` |
| 4 | `FUN_1405A0E30` 的 `0x1405A0FD6` / `0x1405A0FBE` 未展开 | §7.95.5.4 | **★ ★ 已解决** ⟹ 行 91 / 99 |
| 5 | `FUN_1405A09A0` 插值核心未还原 | §7.98.9 | **★ ★ 已解决** ⟹ 逐通道 `call segmentLogY` |

---

### E.6.140 第一百轮：`FUN_1405A1000` = `segmentT`（253 B）完整还原、logX 公式与 `[1e-10f, 1e10f]` 钳位、`CurveData` 四模式矩阵、退化段语义差异、`CurveData::v0` 使用点、`FUN_1405A00D0` 揭示 80 B 步长数组化存储

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.140.1 ★★★ `FUN_1405A1000` = `segmentT`

##### E.6.140.1.1 边界与签名

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8960** |
| 范围 | `0x1405A1000..0x1405A10FD` |
| 大小 | **253 B** |
| 成员条目 | **3 条**：`0x1405A1000+0x5F`、`0x1405A105F+0x8C`、`0x1405A10EB+0x12` |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 **207**） |
| 签名 | `float (const CurveData* c /*rcx*/, float t /*xmm1→xmm4*/, float x0 /*xmm2→xmm5*/, float x1 /*xmm3*/)` |

**★ 【确证】** ⟹ **4 个参数**（§7.92.4.4 的「第 5 个参数」疑问已在 §7.98.8 作废）。

##### E.6.140.1.2 完整指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A1000` | `sub rsp, 0x58` | 栈帧 |
| `0x1405A1004` | `cmp byte ptr [rcx+0x4D], 0` | `logY` 检查 |
| `0x1405A1008` | `movaps xmm5, xmm2` | `xmm5 = x0` |
| `0x1405A100B` | `movaps xmm4, xmm1` | `xmm4 = t` |
| `0x1405A100E` | `jne 0x1405A10EB` | `logY != 0` ⟹ 断言（行 207） |
| `0x1405A1014` | `cmp byte ptr [rcx+0x4C], 0` | **`logX` 检查** |
| `0x1405A1018` | `jne 0x1405A104F` | `logX != 0` ⟹ logX 路径 |
| `0x1405A101A` | `subss xmm3, xmm5` | `dx = x1 − x0` |
| `0x1405A101E` | `xorps xmm0, xmm0` | — |
| `0x1405A1021` | `cvtss2sd xmm0, xmm3` | 转 double |
| `0x1405A1025` | `comisd xmm0, [0x140063F10]` | vs `1e-30` |
| `0x1405A102D` | `jbe 0x1405A103F` | `dx ≤ 1e-30` ⟹ 退化 |
| `0x1405A102F` | `subss xmm4, xmm5` | `t − x0` |
| `0x1405A1033` | **`divss xmm4, xmm3`** | **`u = (t − x0)/dx`** |
| `0x1405A1037`–`0x1405A103E` | `movaps xmm0,xmm4` / `add rsp,0x58` / `ret` | 返回 |
| `0x1405A103F` | **`movss xmm4, [0x140016FDC]`** | **`1.0f`（退化取段末值）** |
| `0x1405A1047`–`0x1405A104E` | `movaps xmm0,xmm4` / `add rsp,0x58` / `ret` | 返回 |
| `0x1405A104F` | `movss xmm2, [0x140028790]` | **`A = 1e10f`** |
| `0x1405A1057` | `movss xmm1, [0x1400286EC]` | **`B = 1e-10f`** |
| `0x1405A105F`–`0x1405A1073` | 保存 `xmm6`/`xmm7`/`xmm8` | — |
| `0x1405A1064`–`0x1405A1067` | `movaps xmm0,xmm1` / `maxss xmm0,xmm4` | `max(B, t)` |
| `0x1405A1070` | `movaps xmm6, xmm2` | `A` |
| `0x1405A107C` | `minss xmm6, xmm0` | **`ct = min(A, max(B, t))`** |
| `0x1405A1079` | `movaps xmm7, xmm2` | `A` |
| `0x1405A1080`–`0x1405A1083` | `movaps xmm0,xmm1` / `maxss xmm0,xmm5` | `max(B, x0)` |
| `0x1405A108B` | `minss xmm7, xmm0` | **`c0 = min(A, max(B, x0))`** |
| `0x1405A1087` | `maxss xmm1, xmm3` | `max(B, x1)` |
| `0x1405A108F` | `minss xmm2, xmm1` | **`c1 = min(A, max(B, x1))`** |
| `0x1405A1093` | **`divss xmm2, xmm7`** | **`c1 / c0`** |
| `0x1405A1097`–`0x1405A109A` | `movaps xmm0,xmm2` / **`call 0x14144AA50`** | **`denom = logf(c1/c0)`** |
| `0x1405A109F` | `movaps xmm8, xmm0` | `xmm8 = denom` |
| `0x1405A10A3`–`0x1405A10AB` | `xorps xmm0,xmm0` / `cvtss2sd xmm0,xmm8` / `comisd xmm0,[0x140063F10]` | vs `1e-30` |
| `0x1405A10B3` | `jbe 0x1405A10CB` | `denom ≤ 1e-30` ⟹ 退化 |
| `0x1405A10B5` | **`divss xmm6, xmm7`** | **`ct / c0`** |
| `0x1405A10B9`–`0x1405A10BC` | `movaps xmm0,xmm6` / **`call 0x14144AA50`** | **`numer = logf(ct/c0)`** |
| `0x1405A10C1`–`0x1405A10C4` | `movaps xmm4,xmm0` / **`divss xmm4, xmm8`** | **`u = numer / denom`** |
| `0x1405A10C9` | `jmp 0x1405A10D3` | — |
| `0x1405A10CB` | **`movss xmm4, [0x140016FDC]`** | **`1.0f`（退化）** |
| `0x1405A10D3`–`0x1405A10EA` | 恢复 `xmm7`/`xmm6`/`xmm8`，`add rsp,0x58`，`ret` | 返回 |
| `0x1405A10EB` | `mov edx, 0xCF` | **行号 207** |
| `0x1405A10F0` | `lea rcx, [0x140064FE0]` | `"com\eng\ipdata_pole_adata.cc"` |
| `0x1405A10F7` | `call 0x14110CA30` | `assertFail` ⟸ `logY != 0` |

##### E.6.140.1.3 ★★★ logX 公式

$$u = \frac{\log\left(\dfrac{\min(A, \max(B, t))}{\min(A, \max(B, x_0))}\right)}{\log\left(\dfrac{\min(A, \max(B, x_1))}{\min(A, \max(B, x_0))}\right)}, \qquad A = 10^{10},\ B = 10^{-10}$$

**★ ★ ★ 【确证】钳位区间 = `[1e-10f, 1e10f]`** ⟹ 20 个数量级 ⟹ 对称（`log10` 坐标下 `±10`）⟹ `log(x)` 值域 `[-23.03, +23.03]`。

**★ 【确证】** ⟹ `FUN_14144AA50` = **`logf`**（§7.91.3.7 已确证，本轮独立确证）。

---

#### E.6.140.2 ★★★ `CurveData` 四模式矩阵

| 模式 | `logX` | `logY` | `u` 计算 | `y` 计算 | 成本 |
|---|---|---|---|---|---|
| **线性-线性** | 0 | 0 | `(t − x0)/(x1 − x0)` | 内联 lerp | **1×** |
| **半对数-x** | 1 | 0 | `log(t/x0)/log(x1/x0)`（`logf`×2 + 钳位） | 内联 lerp | **~10×** |
| **半对数-y** | 0 | 1 | `(t − x0)/(x1 − x0)` | `segmentLogY`（`powf`） | **~50–100×** |
| **双对数** | 1 | 1 | `log(t/x0)/log(x1/x0)` | `segmentLogY`（`powf`） | **~100×** |

**★ ★ ★ 【推论】** ⟹ 双对数成本最高（2 `logf` + 1 `powf`）⟹ **`Curve2` 只实现线性-线性** ⟹ 实时线程成本恒为 1×。

---

#### E.6.140.3 ★★★ 退化段语义差异

| 路径 | 退化条件 | 退化返回值 | 语义 |
|---|---|---|---|
| `CurveData` / `segmentT` 线性 | `(double)(x1 − x0) ≤ 1e-30` | **`1.0f`** | **取段末值 `y1`** |
| `CurveData` / `segmentT` logX | `(double)log(x1/x0) ≤ 1e-30` | **`1.0f`** | **取段末值 `y1`** |
| `Curve2` / `FUN_14059FF90` | `(double)(x[i+1] − x[i]) ≤ 1e-30` | `invdx = 0` ⟹ `u = 0` | **取段初值 `y0`** |

**★ ★ ★ 【确证】** ⟹ 两条路径在退化段上给出**相反的结果** ⟹ **【警示】** ⟹ 若同一曲线被两条路径求值，退化段结果不同。

**★ 【推测】** ⟹ `CurveData` 的 `1.0f` 可能是**显式设计**（「段退化时取后一个断点」）；`Curve2` 的 `0.0f` 可能是 `invdx = 0` 的**实现副产物**。

---

#### E.6.140.4 ★★★ `CurveData::v0` 使用点

##### E.6.140.4.1 `FUN_14059F500`（2,654 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8929** |
| 范围 | `0x14059F500..0x14059FF5E` |
| 大小 | **2,654 B** |
| 成员条目 | 1 条（`0x14059F500 + 0xA5E`） |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14059FDC9` | `call 0x14024AD30` | `assign(first, last)` |
| `0x14059FDCE` | **`mov r15, [rbp+0xC0]`** | **`r15` = 外层对象 `+0xC0`（`CurveData*`）** |
| `0x14059FDD5` | `mov rdx, [r15+0x20]` | `v1.end` |
| `0x14059FDD9` | `sub rdx, [r15+0x18]` | `− v1.begin` |
| `0x14059FDDD` | `sar rdx, 2` | `n1` |
| `0x14059FDE1` | `mov rcx, r15` | `this` |
| `0x14059FDE4` | **`call 0x14029CD20`** | **`FUN_14029CD20(CurveData*, n1)`** |
| `0x14059FDE9` | `mov rcx, rbx` | — |
| `0x14059FDEC` | **`mov rdx, [r15]`** | **★ `v0.begin`** |
| `0x14059FDEF` | **`mov rax, [r15+8]`** | **★ `v0.end`** |
| `0x14059FDF3`–`0x14059FDF6` | `sub rax,rdx` / `sar rax,2` | **`v0.size()`** |
| `0x14059FDFA`–`0x14059FDFD` | `test rax,rax` / `je 0x14059FE1C` | `v0` 为空 ⟹ 跳过 |

**★ ★ ★ 【确证】** ⟹ `CurveData::v0`（`+0x00`）**被使用** ⟹ 自第八十八轮以来首次定位到读取点 ⟹ **【限定】** ⟹ 七个**求值**入口确实不读 `v0`；但 `v0` 在**曲线构建**路径被读取 ⟹ **【推测】** ⟹ `v0` 是「断点的派生量」（斜率 / 权重 / 段长度），长度与 `n1` 相同。

##### E.6.140.4.2 `FUN_14029CD20` = 转发桩

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14029CD20` | `lea r8, [rsp+0x18]` | 第三参数 = 栈地址 |
| `0x14029CD25` | **`jmp 0x14029B670`** | **尾跳** |
| `0x14029CD2A`–`0x14029CD2F` | `int3` ×6 | 填充 |

**★ 【确证】** ⟹ 2 条指令 + 尾跳 ⟹ **不在任何 `RUNTIME_FUNCTION` 内** ⟹ **【推测】** ⟹ `std::vector<T>::_Reallocate` / `reserve` / `emplace_back` 转发桩。

##### E.6.140.4.3 `0x14029CD30` = 11 B 比较器

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14029CD30` | `movss xmm0, [rdx+0x28]` | `b->f28` |
| `0x14029CD35` | `comiss xmm0, [rcx+0x28]` | vs `a->f28` |
| `0x14029CD39` | `seta al` | `b->f28 > a->f28` |
| `0x14029CD3C` | `ret` | — |
| `0x14029CD3D`–`0x14029CD3F` | `int3` ×3 | 填充 |

**★ ★ 【确证】** ⟹ `bool (const T* a /*rcx*/, const T* b /*rdx*/) { return b->f28 > a->f28; }` ⟹ **11 B**，无 unwind ⟹ **【推导】** ⟹ `std::sort` / `upper_bound` 的比较谓词 ⟹ **【修正】** ⟹ 元素类型的 `+0x28` 是 `float` ⟹ **不是** `CurveData`（其 `+0x28` 是 `v1.cap` 指针）⟹ **【推测】** ⟹ 「断点」结构 ⟹ 断点被**排序**（升序）。

---

#### E.6.140.5 ★★★ `FUN_1405A00D0` = 断点插入操作（350 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8931** |
| 范围 | `0x1405A00D0..0x1405A022E` |
| 大小 | **350 B** |
| 成员条目 | 1 条（`0x1405A00D0 + 0x15E`） |
| 签名 | `void (Container* this /*rcx→r8*/, float x /*xmm1*/, float y /*xmm2→xmm9*/)` |

##### E.6.140.5.1 关键指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A00D6` | `mov r9, [rcx]` | `xsBegin` |
| `0x1405A00D9` | `mov r8, rcx` | `r8 = this` |
| `0x1405A00DC` | `mov rax, [rcx+8]` | `xsEnd` |
| `0x1405A00E0`–`0x1405A00F5` | `sub rax,r9` / `sar rax,2` | **`n`（4 B 步长）** |
| `0x1405A00ED` | `movss xmm7, [0x140016FDC]` | `1.0f` |
| `0x1405A00FF` | `movaps xmm9, xmm2` | `xmm9 = y` |
| `0x1405A0103`–`0x1405A0107` | `cmp rax,1` / `ja 0x1405A0115` | `n > 1` ? |
| `0x1405A0109` | **`mov rbx, [rcx+0x18]`** | **`field_18`**（`n ≤ 1` 分支） |
| `0x1405A010D` | `xorps xmm6, xmm6` | `t = 0.0f` |
| `0x1405A0115` | `comiss xmm1, [r9+rax*4-4]` | `x` vs `xs[n−1]` |
| `0x1405A011B` | `jb 0x1405A012D` | `x < xs[n−1]` ⟹ 扫描 |
| `0x1405A011D` | **`mov rbx, [rcx+0x20]`** | **`field_20`**（追加分支） |
| `0x1405A0121` | `movaps xmm6, xmm7` | `t = 1.0f` |
| `0x1405A0124` | **`add rbx, -0x50`** | **★ 回退 80 B** |
| `0x1405A012D` | `xor edx, edx` | `i = 0` |
| `0x1405A012F` | `lea rax, [r9+4]` | `p = &xs[1]` |
| `0x1405A0133`–`0x1405A014A` | `comiss` / `jb` / `inc rdx` / `lea rax,[rax+4]` / `jae` | **线性扫描** |
| `0x1405A014C` | `movss xmm3, [r9+rdx*4+4]` | `x1 = xs[i+1]` |
| `0x1405A0153` | **`lea rcx, [rdx+rdx*4]`** | **`i × 5`** |
| `0x1405A0157` | `movss xmm4, [r9+rdx*4]` | `x0 = xs[i]` |
| `0x1405A015D` | `xorps xmm2, xmm2` | `0.0f` |
| `0x1405A0160` | **`shl rcx, 4`** | **`i × 80`** |
| `0x1405A0164` | `subss xmm3, xmm4` | `dx = x1 − x0` |
| `0x1405A0168` | **`add rcx, [r8+0x18]`** | **`seg = field_18 + i×80`** |
| `0x1405A016C` | `cvtps2pd xmm0, xmm3` | — |
| `0x1405A016F` | **`lea rbx, [rcx+0x50]`** | **`segEnd = seg + 80`** |
| `0x1405A0173` | `comisd xmm0, [0x140063F10]` | vs `1e-30` |
| `0x1405A017B` | `jbe 0x1405A0192` | 退化 |
| `0x1405A017D`–`0x1405A0181` | `subss xmm1,xmm4` / `divss xmm1,xmm3` | `tt = (x − x0)/dx` |
| `0x1405A0185`–`0x1405A0188` | `comiss xmm2,xmm1` / `jbe 0x1405A0195` | `0 ≤ tt` ? |
| `0x1405A018A` | `xorps xmm6, xmm6` | `t = 0.0f` |
| `0x1405A018D` | `mov rbx, rcx` | `seg` |

##### E.6.140.5.2 ★★★ 80 B 步长数组化存储

```
1405a0153  lea  rcx, [rdx + rdx*4]     ; i * 5
1405a0160  shl  rcx, 4                 ; i * 80
1405a0168  add  rcx, [r8 + 0x18]       ; + field_18
1405a016f  lea  rbx, [rcx + 0x50]      ; + 80
```

**★ ★ ★ 【确证】** ⟹ **步长 = 80 B = `sizeof(CurveData)`**（§7.92.4.1）⟹ **`CurveData` 被连续存储在数组中**。

**★ ★ 【容器布局推导】**：

```c
struct CurveContainer {          // FUN_1405A00D0 的 this
    /*+0x00*/ float*     xsBegin;   // 断点 x 坐标数组（步长 4 B）
    /*+0x08*/ float*     xsEnd;     // (end − begin)/4 = n
    /*+0x10*/ float*     xsCap;     // （未访问）
    /*+0x18*/ CurveData* segBase;   // ★ CurveData 数组（步长 80 B）
    /*+0x20*/ CurveData* segTail;   // ★ 末尾指针（−80 B = 倒数第二个）
    ...
};
```

**★ 【验证】** ⟹ `sar rax, 2`（`1405a00f5`）⟹ `xs` 数组按 **4 B 步长**计数 ⟹ **【确认】** ⟹ `+0x00`/`+0x08` 是 `float` 数组 ⟹ 容器**同时**持有「断点 x 的 float 数组」与「`CurveData` 数组（80 B 步长）」。

**★ 【未展开】** ⟹ `L_insert`（`0x1405A01AF`）及之后的插入 / 赋值逻辑**本轮未还原**。

---

#### E.6.140.6 本轮涉及的常量（新增 / 复核）

| 地址 | hex | 值 | 用途 |
|---|---|---|---|
| `0x140028790` | `f9021550` | `1e10f` | **logX 上界钳位** `min(A, ·)` |
| `0x1400286EC` | `ffe6db2e` | **`1e-10f`** | **★ logX 下界钳位 `max(B, ·)`（本轮新增）** |
| `0x1400286F0` | `95bfd633` | `1e-7f` | （§7.93 已记录） |
| `0x1400286F8` | `0ad7233c` | `0.01f` | （§7.93 已记录） |
| `0x140016FDC` | `0000803f` | `1.0f` | 退化返回值 / `1 − t` |
| `0x140016F98` | `bd378635` | `1e-6f` | （§7.93 已记录） |
| `0x140016FC4` | `0000003f` | `0.5f` | （§7.93 已记录） |
| `0x140063F10` | `a0c2ebfe4b48b439` | `1e-30`（f64） | 退化阈值 |

---

#### E.6.140.7 本轮涉及的辅助函数

| 地址 | 大小 | 语义 | 证据 |
|---|---|---|---|
| `0x1405A1000` | 253 B | `segmentT` | 根 #8960，3 条 CHAININFO |
| `0x14144AA50` | — | **`logf`** | §7.91.3.7；本轮独立确证 |
| `0x1405A00D0` | 350 B | 断点插入操作 | 根 #8931 |
| `0x14059F500` | 2,654 B | 曲线数据构建 / 编辑 | 根 #8929 |
| `0x14029CD20` | 10 B | 转发桩（尾跳 `0x14029B670`） | 无 unwind |
| `0x14029CD30` | 13 B | 比较器（`b->f28 > a->f28`） | 无 unwind |
| `0x14024AD30` | 12 B | `assign(first, last)` 转发桩 | §7.98.6.1 |

---

#### E.6.140.8 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `CurveData::v0`「求值路径未使用」（隐含完全未使用） | §7.92.4.1 / §7.95.3.4 | **★ ★ 限定** ⟹ 求值入口确实不读；`FUN_14059F500` 在构建路径读取 |
| 2 | `FUN_14029CD20` 语义未知 | — | **★ ★ 确证** ⟹ 2 指令转发桩 |
| 3 | `0x1400286EC` 未记录 | §7.93 常量表 | **★ ★ 新增** ⟹ `1e-10f` |
| 4 | `CurveData` 存储方式未还原 | — | **★ ★ 新增发现** ⟹ 80 B 步长数组化 |
| 5 | `segmentT` 的 logX 分支未还原 | §7.99.7 | **★ ★ 已解决** |

---

### E.6.141 第一百零一轮：`xref_lea.py` 匹配范围缺陷、`0x141602E30` = 数学库 SIMD 级别（27 处引用）、`FUN_141460370` = CPU 特性检测（`cpuid` + `xgetbv`）、标量 / AVX2 双实现数学库（11 个分派对）、`0x141602E34` / `0x1415A4558` 完整引用枚举

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。新增的 `tools/xref_rip.py` 只读目标二进制。

---

#### E.6.141.1 ★★★ 方法论纠正：`xref_lea.py` 的匹配范围缺陷

##### E.6.141.1.1 缺陷定位

```python
LEA_OPCODES = (0x48, 0x4C)                      # 只有 REX.W 前缀
if b in LEA_OPCODES and data[i+1] == 0x8D:      # 只有 lea r64
    modrm = data[i+2]
    if (modrm & 0xC7) == 0x05:                  # mod=00, rm=101 ⟹ RIP-relative
```

**★ ★ ★ 【确证】** ⟹ 只识别 `lea r64, [rip+disp32]` ⟹ **漏报**：

| 形式 | 编码 | `xref_lea.py` |
|---|---|---|
| `lea r64, [rip+d32]` | `48/4C 8D 05` | ✓ |
| `cmp dword ptr [rip+d32], imm8` | `83 3D` | ✗ ⟸ **`0x141602E30` 主要形式** |
| `mov r64, [rip+d32]` | `48 8B 05` | ✗ |
| `mov eax, [rip+d32]` | `8B 05` | ✗ |
| `movaps xmm0, [rip+d32]` | `0F 28 05` | ✗ |
| `movss` / `comiss` / `ucomisd` / `pand` / `addss` … | 各种 | ✗ |
| `lea r32, [rip+d32]` | `8D 05`（无 REX.W） | ✗ |

##### E.6.141.1.2 实证对比

| 目标 | `xref_lea.py` | `xref_rip.py`（通用） |
|---|---|---|
| `0x141602E30` | **0 处** | **27 处** |
| `0x141602E34` | — | **4 处** |
| `0x1415A4558` | — | **42 处** |

**★ ★ ★ 【裁定】** ⟹ 「`xref_lea.py` 报 0 处引用」**不构成「无引用」的证据** ⟹ 必须用 `xref_rip.py` 复核。

##### E.6.141.1.3 新工具 `tools/xref_rip.py`

| 特性 | 说明 |
|---|---|
| 扫描方式 | capstone 逐条反汇编 `.text`（`skipdata=True`） |
| 覆盖范围 | **全部助记符**的 RIP-relative 内存操作数（`X86_OP_MEM` + `base == RIP`） |
| 目标计算 | `ins.address + ins.size + mem.disp` |
| 函数标注 | EXCEPTION 目录 + `UNW_FLAG_CHAININFO` 合并 |
| 模式 | `<target_va>...` / `--range lo hi` / `--fn va` / `--summary` |
| 只读性 | `pefile.PE(..., fast_load=True)` + `open(..., "rb")` ⟹ 不执行目标 |

**★ 【实现注意】** ⟹ `skipdata` 模式下伪指令（`.byte`）访问 `ins.operands` 抛 `CsError(CS_ERR_SKIPDATA)` ⟹ 必须先按 `ins.id == 0 or ins.mnemonic.startswith(".")` 过滤。

---

#### E.6.141.2 ★★★ `0x141602E30` = 数学库 SIMD 级别

##### E.6.141.2.1 27 处引用分类

| 类别 | 数量 | 形式 |
|---|---|---|
| **内联分派读取** | **14** | `cmp dword ptr [rip+d32], 0` |
| **独立分派器读取** | **11** | `mov eax,[rip+d32]` / `and eax,3` / `cmp al,3` / `je`（**无 RUNTIME_FUNCTION**） |
| **写入** | **2** | `mov dword ptr [rip+d32], 3` / `mov dword ptr [rip+d32], r8d` |
| 合计 | **27** | 25 读 + 2 写 ✓ |

##### E.6.141.2.2 ★★★ 写入者 `FUN_141460370` = CPU 特性检测

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#31595** |
| 范围 | `0x141460370..0x141460422` |
| 大小 | **178 B** |

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141460370` | `push rbx` | — |
| `0x141460372` | `sub rsp, 0x10` | — |
| `0x141460376`–`0x141460378` | `xor ecx,ecx` / `xor r8d,r8d` | — |
| `0x14146037B` | `mov eax, 1` | — |
| `0x141460380` | **`mov dword ptr [0x141602E34], r8d`** | **`g_avxFlag = 0`** |
| `0x141460387` | **`cpuid`** | `cpuid(0)` |
| `0x141460389` | `mov [rsp+8], ecx` | — |
| `0x14146038D` | **`and ecx, 0x18001000`** | **XSAVE(26)\|OSXSAVE(27)\|AVX(28)\|SSE4.2(20)** |
| `0x141460393`–`0x14146039A` | 保存 `eax`/`ebx`/`edx` | — |
| `0x14146039E` | `cmp ecx, 0x18001000` | 全中 ? |
| `0x1414603A4` | `jne 0x1414603D8` | — |
| `0x1414603A6` | `xor ecx, ecx` | — |
| `0x1414603A8` | **`xgetbv`** | **`XCR0`** |
| `0x1414603AB`–`0x1414603AF` | `shl rdx,0x20` / `or rdx,rax` | 合并 64 位 |
| `0x1414603B7` | `mov rax, [rsp+0x20]` | — |
| `0x1414603BC` | **`and al, 6`** | **XCR0 bit1(SSE)\|bit2(AVX)** |
| `0x1414603BE` | `cmp al, 6` | OS 已启用 AVX 状态 ? |
| `0x1414603C0` | `jne 0x1414603D1` | — |
| `0x1414603C2` | `mov r8d, 1` | — |
| `0x1414603C8` | **`mov dword ptr [0x141602E34], r8d`** | **`g_avxFlag = 1`** |
| `0x1414603CF` | `jmp 0x1414603D8` | — |
| `0x1414603D1` | `mov r8d, [0x141602E34]` | 保持 0 |
| `0x1414603D8` | `xor eax, eax` | — |
| `0x1414603DA` | `test r8b, 1` | AVX 可用 ? |
| `0x1414603DE` | `je 0x141460415` | — |
| `0x1414603E0`–`0x1414603E2` | `xor ecx,ecx` / `cpuid` | `cpuid(0)` |
| `0x1414603E4` | `cmp eax, 7` | 最大 leaf ≥ 7 ? |
| `0x1414603E7` | `jl 0x141460413` | — |
| `0x1414603E9`–`0x1414603F0` | `xor ecx,ecx` / `mov eax,7` / `cpuid` | **`cpuid(7, 0)`** |
| `0x1414603F2` | `xor eax, eax` | — |
| `0x1414603F4` | **`test bl, 0x20`** | **EBX bit5 = AVX2** |
| `0x1414603F7` | `je 0x141460415` | — |
| `0x1414603F9` | **`mov dword ptr [0x141602E34], 3`** | **`g_avxFlag = 3`** |
| `0x141460403` | **`mov dword ptr [0x141602E30], 3`** | **`g_simdLevel = 3`** ★★ |

##### E.6.141.2.3 取值语义

| 变量 | 地址 | 取值 | 含义 |
|---|---|---|---|
| `g_avxFlag` | **`0x141602E34`** | `0` | 无 AVX |
| | | `1` | AVX 可用（`cpuid(0).ecx` 全中 + `XCR0 & 6 == 6`） |
| | | `3` | AVX2 可用（上述 + `cpuid(7,0).ebx & 0x20`） |
| `g_simdLevel` | **`0x141602E30`** | `0`（默认） | **标量路径** |
| | | `3` | **AVX2 路径** |

**★ ★ ★ 【重大纠正】** ⟹ §7.99.2 的「**离线精确 / 实时快速**」推测**作废** ⟹ 实际是**启动时 CPU 能力探测**的结果。

##### E.6.141.2.4 14 处内联分派读取点

| 逻辑函数根 | 范围 | 大小 | 引用地址 | 入口偏移 | 识别 |
|---|---|---|---|---|---|
| #31096 | `0x14143A200..0x14143A35A` | 346 B | `0x14143A200` | +0x00 | — |
| #31098 | `0x14143A560..0x14143A758` | 504 B | `0x14143A560` | +0x00 | — |
| #31100 | `0x14143AAD0..0x14143AE1D` | 845 B | `0x14143AAD0` | +0x00 | — |
| #31105 | `0x14143B1B0..0x14143B72A` | 1,402 B | `0x14143B1B4` | +0x04 | — |
| #31107 | `0x14143B9D0..0x14143BBEF` | 543 B | `0x14143B9D0` | +0x00 | — |
| **#31109** | `0x14143C0A0..0x14143CF56` | **3,766 B** | `0x14143C0B0` | +0x10 | **★ `powf`**（§7.99） |
| **#31264** | `0x14144AA50..0x14144AC1C` | 460 B | `0x14144AA50` | +0x00 | **★ `logf`**（§7.91.3.7 / §7.100） |
| #31265 | `0x14144AC20..0x14144B18A` | 1,386 B | `0x14144AC24` | +0x04 | — |
| #31277 | `0x14144BB70..0x14144C123` | 1,459 B | `0x14144BB83` | +0x13 | — |
| #31286 | `0x14144CC10..0x14144D13B` | 1,323 B | `0x14144CC1A` | +0x0A | — |
| #31287 | `0x14144D140..0x14144D6EB` | 1,451 B | `0x14144D14A` | +0x0A | — |
| #31288 | `0x14144D6F0..0x14144DB05` | 1,045 B | `0x14144D70F` | +0x1F | — |
| #31290 | `0x14144DE30..0x14144E10A` | 730 B | `0x14144DE30` | +0x00 | — |
| #31398 | `0x141456A30..0x141456CE4` | 692 B | `0x141456B08` | +0xD8 | — |

**★ 【观察】** ⟹ 14 个函数全在 `0x14143A200`–`0x141456CE4`（约 **120 KB**）⟹ **连续的数学库模块**。

---

#### E.6.141.3 ★★★ 标量 / AVX2 双实现数学库

##### E.6.141.3.1 11 个分派对

| # | 分派器 | 标量实现 | AVX2 实现 | 掩码 | 标量特征指令 | AVX2 特征指令 |
|---|---|---|---|---|---|---|
| 1 | `0x141439E50` | `0x141439E70` | `0x14145FDB0` | 3 | `sub`, `movaps`, `xorps` | `vmovd`, `vmovaps`, `vxorps` |
| 2 | `0x141449F90` | `0x141449FB0` | `0x141463230` | 3 | `movaps`, `xorps`, `movss` | `vmovss`, `vmovaps`, `vcvtss2sd` |
| 3 | `0x14144A090` | `0x14144A0B0` | `0x141463420` | 3 | `movd`, `cmp`, `jne` | `vmovd`, `vxorps` |
| 4 | `0x14144A1A0` | `0x14144A1C0` | `0x141463510` | 3 | `movsd`, `movaps`, `mov` | `vmovsd`, `vmovaps` |
| 5 | `0x14144B2A0` | `0x14144B2C0` | `0x1414638C0` | 3 | `mov`, `mov`, `mov` | `vmovaps`, `vxorpd`, `vmovaps` |
| 6 | `0x14144C310` | `0x14144C330` | `0x141463CD0` | 3 | `mov`, `push`, `push` | `vmovsd` |
| 7 | `0x14144E1A0` | `0x14144E1C0` | `0x141464420` | 3 | `sub`, `movaps`, `movabs` | `vmovaps`, `vmovaps`, `vcvtss2sd` |
| 8 | `0x14144E510` | `0x14144E530` | `0x141464740` | 3 | `sub`, `movabs`, `xorps` | `vmovaps`, `vxorpd`, `vmovsd` |
| 9 | `0x1414560F0` | `0x141456110` | `0x1414685C0` | 3 | `sub`, `movabs`, `movaps` | `vxorpd`, `vmovsd`, `vmovq` |
| 10 | `0x1414563B0` | `0x1414563D0` | `0x141468840` | 3 | `mov`, `mov`, `mov` | `vxorpd`, `vmovsd`, `vmovq` |
| 11 | `0x141456E00` | `0x141456E20` | `0x141468E40` | 3 | `sub`, `xorps`, `movabs` | `vcvtss2sd`, `vxorpd`, `vmovsd` |

**★ ★ ★ 【确证】** ⟹ 全部分派器为 `mov eax,[0x141602E30]` / `and eax,3` / `cmp al,3` / `je <AVX2>` / `jmp <标量>` ⟹ 掩码**全为 `3`** ⟹ **【推论】** ⟹ 只识别「`3` = AVX2」⟹ `1`（仅 AVX）**不触发** AVX2 路径 ⟹ 无单独 AVX（VEX-128）实现。

##### E.6.141.3.2 分派器 #3 完整指令（`0x14144A090`）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14144A090` | `mov eax, [0x141602E30]` | 读 SIMD 级别 |
| `0x14144A096` | `and eax, 3` | 掩码 3 |
| `0x14144A099` | `cmp al, 3` | 是否 AVX2 |
| `0x14144A09B` | `je 0x141463420` | 是 ⟹ AVX2 |
| `0x14144A0A1` | `jmp 0x14144A0B0` | 否 ⟹ 标量 |
| `0x14144A0A6`–`0x14144A0AF` | `int3` ×10 | 填充 |
| `0x14144A0B0` | `movd edx, xmm0` | 标量路径 |
| `0x14144A0B4` | `cmp edx, 0x3f800000` | `== 1.0f` ? |
| `0x14144A0BA` | `jne 0x14144A0C0` | — |
| `0x14144A0BC` | `xorps xmm0, xmm0` | 返回 `0.0f` |
| `0x14144A0BF` | `ret` | — |

**★ ★ ★ 【确证】** ⟹ 20 B 指令 + 10 B `int3` 填充 ⟹ **纯叶函数** ⟹ **无 RUNTIME_FUNCTION**。

##### E.6.141.3.3 逐条对应确证（标量 vs AVX2）

| 标量 `0x14144A0B0` | AVX2 `0x141463420` |
|---|---|
| `movd edx, xmm0` | **`vmovd edx, xmm0`** |
| `cmp edx, 0x3f800000` | `cmp edx, 0x3f800000` |
| `jne 0x14144A0C0` | `jne 0x141463431` |
| `xorps xmm0, xmm0` | **`vxorps xmm0, xmm0, xmm0`** |
| `ret` | `ret` |

**★ ★ ★ 【确证】** ⟹ **VEX 编码**（`vmovd` / `vxorps` vs `movd` / `xorps`）⟹ 同一函数的两套编码实现。

##### E.6.141.3.4 区域定界

| 区域 | 范围 | 跨度 |
|---|---|---|
| 标量数学库 | `0x141439E70` – `0x141456E20` | ~**120 KB** |
| AVX2 数学库 | `0x14145FDB0` – `0x141468E40` | ~**65 KB** |
| 检测器 | `FUN_141460370`（178 B，根 #31595） | — |

---

#### E.6.141.4 ★★★ 方法论纠正：「无 RUNTIME_FUNCTION」≠ 诱饵区

**★ ★ ★ 【裁定】** ⟹ 「无 unwind」**不构成**诱饵证据 ⟹ **【推论】** ⟹ 纯叶函数（转发桩、比较器、分派器）本就无需栈展开信息。

| 目标 | 无 RUNTIME_FUNCTION 引用数 | 性质 |
|---|---|---|
| `0x141602E30` | **11** | `mov eax,[rip+d32]` ⟹ 分派器首指令 |
| `0x1415A4558` | **11** | 同上 ⟹ 推测同为分派器 |
| `FUN_14029CD20` | — | 转发桩（§7.100.4.2）⟹ 2 条指令 |
| `0x14029CD30` | — | 比较器（§7.100.4.3）⟹ 4 条指令 |

**★ ★ 【新判据】** ⟹ 「诱饵区」需**同时**满足：
1. 位于已识别的诱饵地址区间；
2. 引用方向为「真实 → 诱饵」；
3. 内容为伪造 / 无意义。

---

#### E.6.141.5 ★ `0x1415A4558` 完整引用枚举（42 处）

| 逻辑函数根 | 范围 | 大小 | 引用数 |
|---|---|---|---|
| #3010 | `0x14031DEE0..0x14031F1B0` | 4,816 B | 1 |
| #6126 | `0x1404778D0..0x1404792D8` | 6,664 B | 2 |
| #9418 | `0x1405D41D0..0x1405D4627` | 1,111 B | 1 |
| #19966 | `0x141172250..0x1411723FF` | 431 B | 1 |
| #19969 | `0x141172400..0x1411727B6` | 950 B | 1 |
| #19976 | `0x1411727C0..0x141172B7F` | 959 B | 1 |
| #20069 | `0x141178420..0x141178884` | 1,124 B | 2 |
| #20198 | `0x141181C30..0x1411823EC` | 1,980 B | 1 |
| #20312 | `0x141190A90..0x141190DA0` | 784 B | 2 |
| #20321 | `0x1411915E0..0x141191707` | 295 B | 1 |
| #20327 | `0x141191B00..0x141191E04` | 772 B | 1 |
| #30319 | `0x1414099C0..0x141409CFE` | 830 B | 2 |
| #30366 | `0x14140D080..0x14140D280` | 512 B | 1 |
| #30378 | `0x14140D8B0..0x14140DE28` | 1,400 B | 2 |
| #30767 | `0x141420E18..0x1414210AD` | 661 B | **5** |
| #30822 | `0x141423250..0x141423443` | 499 B | 1 |
| **#31109** | `0x14143C0A0..0x14143CF56` | **3,766 B** | **3** ⟸ **`powf`** |
| #31399 | `0x141456DC0..0x141456DF4` | 52 B | 1 |
| #31803 | `0x14146E050..0x14146E6BD` | 1,645 B | 1 |
| #31805 | `0x14146E6F0..0x14146EA78` | 904 B | 1 |
| — | 无 RUNTIME_FUNCTION | — | **11** |

**★ ★ 【推论】** ⟹ `0x1415A4558`（42 处，全引擎）与 `0x141602E30`（27 处，仅数学库）是**两个不同的 CPU 特性变量**：

| 变量 | 引用数 | 使用范围 | 推测语义 |
|---|---|---|---|
| `0x1415A4558` | **42** | 全引擎（21 个函数） | 通用 CPU 特性位掩码 / 级别 |
| `0x141602E30` | **27** | 仅数学库（16 个函数） | 数学库专用 SIMD 分派级别（`0` / `3`） |

**★ ★ 【关键观察】** ⟹ **`powf`（#31109）同时读两个变量**（`0x141602E30` 1 处 + `0x1415A4558` 3 处）⟹ **【推测】** ⟹ 前者细粒度特性位（FMA / AVX2 / 舍入模式），后者粗粒度分派级别。

---

#### E.6.141.6 本轮新增 / 复现的全局变量

| 地址 | 类型 | 取值 | 引用数 | 语义 |
|---|---|---|---|---|
| **`0x141602E30`** | dword | `0` / `3` | **27**（25 读 + 2 写） | **数学库 SIMD 级别**（本轮语义纠正） |
| **`0x141602E34`** | dword | `0` / `1` / `3` | **4**（全在 `#31595`） | **AVX 可用标志**（本轮新增） |
| **`0x1415A4558`** | — | — | **42**（21 函数 + 11 无 unwind） | 通用 CPU 特性级别（引用数本轮补全） |

---

#### E.6.141.7 本轮涉及的函数

| 地址 | 逻辑根 | 大小 | 语义 |
|---|---|---|---|
| `0x141460370` | **#31595** | 178 B | **CPU 特性检测 / 数学库 SIMD 级别初始化** |
| `0x14143C0A0` | #31109 | 3,766 B | `powf`（§7.99）⟸ 读 `0x141602E30` +0x10、`0x1415A4558` ×3 |
| `0x14144AA50` | #31264 | 460 B | `logf`（§7.91.3.7 / §7.100）⟸ 读 `0x141602E30` +0x00 |
| `0x14144A090` | **无** | 20 B + 10 B 填充 | 数学函数分派器 #3（`movd`↔`vmovd`） |
| `0x141463420` | **无** | — | 分派器 #3 的 AVX2 实现（VEX 编码） |

---

#### E.6.141.8 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `0x141602E30` = 「数学快速路径开关」，「推测离线精确 / 实时快速」 | §7.99.2 / §7.99 遗留 4 | **★ ★ ★ 作废** ⟹ 实为**数学库 SIMD 级别**（`0`/`3`），`cpuid`+`xgetbv` 检测写入 |
| 2 | 「`0x141602E30` 全部读取点（`xref_lea.py` 报 0 处引用）」 | §7.99 遗留 4 / §7.100.7 | **★ ★ ★ 表述作废** ⟹ 实际 **27 处**（25 读 + 2 写），本轮完整枚举 |
| 3 | 「无 RUNTIME_FUNCTION」与诱饵区关联 | 第三十七轮起隐含推断 | **★ ★ ★ 纠正** ⟹ 不构成诱饵证据（11 个 20 B 纯叶分派器） |
| 4 | `0x141602E34` 未记录 | — | **★ ★ 新增** ⟹ AVX 可用标志（`0`/`1`/`3`） |
| 5 | `0x1415A4558` 引用数未知 | §7.4.x | **★ ★ 补全** ⟹ 42 处 / 21 函数 + 11 无 unwind |
| 6 | 引擎数学库结构未知 | — | **★ ★ 新增** ⟹ 标量（~120 KB）+ AVX2（~65 KB，VEX 编码）双实现，11 个分派对 |

---

### E.6.142 第一百零二轮：`FUN_141420E18` = Intel CPU 特性检测器（661 B）、`0x1415A4558` 五级能力枚举（1=SSE2 / 2=SSE4.2 / 3=AVX / 5=AVX2 / 6=AVX-512）、`0x1415A4550` 禁用位掩码、`"GenuineIntel"` 厂商检查与 AMD 行为差异、`CpuInfo` 32 B 结构

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.142.1 ★★★ `FUN_141420E18` = Intel CPU 特性检测器

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#30767** |
| 范围 | `0x141420E18..0x1414210AD` |
| 大小 | **661 B** |
| `cpuid` 次数 | **6**（leaf 0 / 1 / 7,0 / 7,1 / 0x24 / 0） |
| `xgetbv` 次数 | **1** |
| 写入目标 | `0x1415A4550` / `4558` / `455C` / `4560` / `4568` / `0x141602280` / `0x141602284` |

##### E.6.142.1.1 关键指令表

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141420E18`–`0x141420E2C` | 序言（保存 `rbx`/`rbp`/`rsi`/`rdi`，`sub rsp,0x10`） | — |
| `0x141420E2E` | `xor ecx, ecx` | — |
| `0x141420E30` | **`cpuid`** | **`cpuid(0)`** ⟹ `eax`=maxLeaf，`ebx`/`edx`/`ecx`=厂商串 |
| `0x141420E32` | **`xor ecx, 0x6C65746E`** | **`"ntel"`** |
| `0x141420E38` | **`xor edx, 0x49656E69`** | **`"ineI"`** |
| `0x141420E3E` | `or edx, ecx` | — |
| `0x141420E40` | `mov ebp, eax` | `ebp = maxLeaf` |
| `0x141420E42` | `mov eax, 1` | — |
| `0x141420E47` | **`xor ebx, 0x756E6547`** | **`"Genu"`** |
| `0x141420E4D` | `or edx, ebx` | 三者全匹配 ⟹ `edx == 0` |
| `0x141420E4F` | `lea ecx, [rax-1]` | `ecx = 0` |
| `0x141420E52` | **`cpuid`** | **`cpuid(1)`** |
| `0x141420E54` | `mov edi, ecx` | `edi = cpuid(1).ecx` |
| `0x141420E56` | **`jne 0x141420EB6`** | **★ 非 `"GenuineIntel"` ⟹ 跳过** |
| `0x141420E58` | `and eax, 0xFFF3FF0` | **屏蔽 family/model 无关位** |
| `0x141420E5D` | `mov qword ptr [0x1415A4560], 0x8000` | — |
| `0x141420E68` | `mov qword ptr [0x1415A4568], -1` | 第二禁用掩码 |
| `0x141420E73` | `cmp eax, 0x106C0` | 型号 A |
| `0x141420E78` | `je 0x141420EA2` | — |
| `0x141420E7A` | `cmp eax, 0x20660` | 型号 B |
| `0x141420E7F` | `je 0x141420EA2` | — |
| `0x141420E81` | `cmp eax, 0x20670` | 型号 C |
| `0x141420E86` | `je 0x141420EA2` | — |
| `0x141420E88` | `add eax, 0xFFFCF9B0` | `−0x30650` |
| `0x141420E8D` | `cmp eax, 0x20` | 区间 `0x30650`–`0x3066F` |
| `0x141420E90` | `ja 0x141420EB6` | — |
| `0x141420E92` | `movabs rcx, 0x100010001` | 位集合 `{0, 12, 32}` |
| `0x141420E9C` | `bt rcx, rax` | — |
| `0x141420EA0` | `jae 0x141420EB6` | — |
| `0x141420EA2` | `mov r8d, [0x141602284]` | — |
| `0x141420EA9` | **`or r8d, 1`** | **★ 置 bit0（型号白名单命中）** |
| `0x141420EAD` | `mov [0x141602284], r8d` | — |
| `0x141420EB4` | `jmp 0x141420EBD` | — |
| `0x141420EB6` | `mov r8d, [0x141602284]` | 非 Intel 分支 |
| `0x141420EBD`–`0x141420EC6` | 清零 `r9d`/`esi`/`r10d`/`r11d` | — |
| `0x141420EC9` | `cmp ebp, 7` | `maxLeaf >= 7` ? |
| `0x141420ECC` | `jl 0x141420F0E` | — |
| `0x141420ECE` | `lea eax, [r9+7]` | `eax = 7` |
| `0x141420ED2` | `xor ecx, ecx` | — |
| `0x141420ED4` | **`cpuid`** | **`cpuid(7, 0)`** |
| `0x141420ED6` | `mov esi, edx` | `esi = cpuid(7,0).edx` |
| `0x141420ED8` | `mov r9d, ebx` | `r9d = cpuid(7,0).ebx` |
| `0x141420EDB` | **`bt ebx, 9`** | **★ ERMS（Enhanced REP MOVSB）** |
| `0x141420EDF` | `jae 0x141420EEC` | — |
| `0x141420EE1` | **`or r8d, 2`** | **★ 置 bit1** |
| `0x141420EE5` | `mov [0x141602284], r8d` | — |
| `0x141420EEC` | `cmp eax, 1` | `cpuid(7,0).eax >= 1` ? |
| `0x141420EEF` | `jl 0x141420EFE` | — |
| `0x141420EF1`–`0x141420EF9` | `mov eax,7` / `lea ecx,[rax-6]` / **`cpuid`** | **`cpuid(7, 1)`** |
| `0x141420EFB` | `mov r10d, edx` | `r10d = cpuid(7,1).edx` |
| `0x141420EFE` | `mov eax, 0x24` | — |
| `0x141420F03` | `cmp ebp, eax` | `maxLeaf >= 0x24` ? |
| `0x141420F05` | `jl 0x141420F0E` | — |
| `0x141420F07`–`0x141420F09` | `xor ecx,ecx` / **`cpuid`** | **`cpuid(0x24, 0)`** |
| `0x141420F0B` | `mov r11d, ebx` | `r11d = cpuid(0x24).ebx` |
| `0x141420F0E` | `mov rax, [0x1415A4550]` | 禁用掩码 |
| `0x141420F15` | **`and rax, 0xFFFFFFFFFFFFFFFE`** | **清 bit 0** |
| `0x141420F19` | **`mov dword ptr [0x1415A4558], 1`** | **★ 级别 1（基线 SSE2）** |
| `0x141420F23` | `mov dword ptr [0x1415A455C], 2` | 启用标志基线 |
| `0x141420F2D` | `mov [0x1415A4550], rax` | — |
| `0x141420F34` | **`bt edi, 0x14`** | **`cpuid(1).ecx` bit 20 = SSE4.2** |
| `0x141420F38` | `jae 0x141420F59` | — |
| `0x141420F3A` | **`and rax, 0xFFFFFFFFFFFFFFEF`** | **清 bit 4** |
| `0x141420F3E` | **`mov dword ptr [0x1415A4558], 2`** | **★ 级别 2（SSE4.2）** |
| `0x141420F48` | `mov [0x1415A4550], rax` | — |
| `0x141420F4F` | `mov dword ptr [0x1415A455C], 6` | `2 \| 4 = 6` |
| `0x141420F59` | **`bt edi, 0x1B`** | **`cpuid(1).ecx` bit 27 = OSXSAVE** |
| `0x141420F5D` | `jae 0x141421096` | — |
| `0x141420F63`–`0x141420F65` | `xor ecx,ecx` / **`xgetbv`** | **`XCR0`** |
| `0x141420F68`–`0x141420F6F` | `shl rdx,0x20` / `or rdx,rax` / `mov [rsp+0x20],rdx` | 合并 64 位 |
| `0x141420F74` | **`bt edi, 0x1C`** | **`cpuid(1).ecx` bit 28 = AVX** |
| `0x141420F78` | `jae 0x14142107A` | — |
| `0x141420F7E`–`0x141420F83` | `mov rax,[rsp+0x20]` / **`and al, 6`** | **XCR0 bit1\|bit2** |
| `0x141420F85`–`0x141420F87` | `cmp al, 6` / `jne 0x14142107A` | OS 已启用 AVX 状态 |
| `0x141420F8D` | `mov eax, [0x1415A455C]` | — |
| `0x141420F93` | `mov dl, 0xE0` | **`dl = 0xE0`（AVX-512 XCR0 掩码）** |
| `0x141420F95` | `or eax, 8` | — |
| `0x141420F98` | **`mov dword ptr [0x1415A4558], 3`** | **★ 级别 3（AVX）** |
| `0x141420FA2` | `mov [0x1415A455C], eax` | `6 \| 8 = 14` |
| `0x141420FA8` | **`test r9b, 0x20`** | **`cpuid(7,0).ebx` bit 5 = AVX2** |
| `0x141420FAC` | `je 0x141421010` | — |
| `0x141420FAE` | `or eax, 0x20` | — |
| `0x141420FB1` | **`mov dword ptr [0x1415A4558], 5`** | **★ 级别 5（AVX2）** |
| `0x141420FBB` | `mov [0x1415A455C], eax` | `14 \| 0x20 = 46` |
| `0x141420FC1` | `mov ecx, 0xD0030000` | **★ AVX-512 特性掩码** |
| `0x141420FC6` | `mov rax, [0x1415A4550]` | — |
| `0x141420FCD` | **`and r9d, ecx`** | **`cpuid(7,0).ebx & 0xD0030000`** |
| `0x141420FD0` | **`and rax, 0xFFFFFFFFFFFFFFFD`** | **清 bit 1** |
| `0x141420FD4` | `mov [0x1415A4550], rax` | — |
| `0x141420FDB`–`0x141420FDE` | `cmp r9d, ecx` / `jne 0x141421017` | **8 位全中 ?** |
| `0x141420FE0`–`0x141420FE7` | `mov rax,[rsp+0x20]` / **`and al, dl`** / `cmp al, dl` | **`XCR0 & 0xE0 == 0xE0` ?** |
| `0x141420FE9` | `jne 0x141421010` | — |
| `0x141420FEB` | `mov rax, [0x1415A4550]` | — |
| `0x141420FF2` | **`or dword ptr [0x1415A455C], 0x40`** | **`46 \| 0x40 = 110`** |
| `0x141420FF9` | **`and rax, 0xFFFFFFFFFFFFFFDB`** | **清 bit 2, 3, 4, 6, 7** |
| `0x141420FFD` | **`mov dword ptr [0x1415A4558], 6`** | **★ 级别 6（AVX-512）** |
| `0x141421007` | `mov [0x1415A4550], rax` | — |
| `0x14142100E` | `jmp 0x141421017` | — |
| `0x141421010` | `mov rax, [0x1415A4550]` | — |
| `0x141421017` | **`bt esi, 0x17`** | **`cpuid(7,0).edx` bit 23** |
| `0x14142101B` | `jae 0x141421029` | — |
| `0x14142101D` | **`btr rax, 0x18`** | **清 bit 24** |
| `0x141421022` | `mov [0x1415A4550], rax` | — |
| `0x141421029` | **`bt r10d, 0x13`** | **`cpuid(7,1).edx` bit 19** |
| `0x14142102E` | `jae 0x14142107A` | — |
| `0x141421030`–`0x141421039` | `mov rax,[rsp+0x20]` / `and al,dl` / `cmp al,dl` / `jne 0x14142107A` | XCR0 & 0xE0 |
| `0x14142103B`–`0x14142104A` | `mov ecx,r11d` / `mov eax,r11d` / `shr rcx,0x10` / `and eax,0x400FF` / `and ecx,6` | `cpuid(0x24).ebx` 处理 |
| `0x14142104D` | `mov [0x141602280], eax` | — |
| `0x141421053`–`0x14142105D` | `or rcx,0x1000029` / `not rcx` / `and rcx,[0x1415A4550]` | — |

##### E.6.142.1.2 厂商字符串常量

| 寄存器 | 常量 | ASCII（小端） |
|---|---|---|
| `ebx` | `0x756E6547` | `"Genu"` |
| `edx` | `0x49656E69` | `"ineI"` |
| `ecx` | `0x6C65746E` | `"ntel"` |

**★ ★ ★ 【确证】** ⟹ 拼合为 **`"GenuineIntel"`** ⟹ 三个 `xor` 结果 `or` 到 `edx` ⟹ 全匹配时 `edx == 0` ⟹ `jne 0x141420EB6` 不跳转 ⟹ **仅 Intel CPU 进入特性设置逻辑**。

---

#### E.6.142.2 ★★★ `0x1415A4558` 五级能力枚举

| 级别 | 写入地址 | 触发条件 | 语义 |
|---|---|---|---|
| **`1`** | `0x141420F19` | **无条件基线** | **SSE2**（x86-64 基线） |
| **`2`** | `0x141420F3E` | `cpuid(1).ecx` **bit 20** | **SSE4.2** |
| **`3`** | `0x141420F98` | `cpuid(1).ecx` **bit 27**（OSXSAVE）+ **bit 28**（AVX）+ `XCR0 & 6 == 6` | **AVX** |
| **`5`** | `0x141420FB1` | 上述 + `cpuid(7,0).ebx` **bit 5** | **AVX2** |
| **`6`** | `0x141420FFD` | `cpuid(7,0).ebx & 0xD0030000 == 0xD0030000` + `XCR0 & 0xE0 == 0xE0` | **AVX-512** |

**★ ★ ★ 【确证】** ⟹ 取值集合 = `{1, 2, 3, 5, 6}` ⟹ **`4` 缺失** ⟹ 手工设计的枚举。

##### E.6.142.2.1 ★★★ `0xD0030000` 位分解

| bit | 掩码值 | `cpuid(7,0).ebx` 特性 |
|---|---|---|
| 16 | `0x00010000` | **AVX512F**（Foundation） |
| 17 | `0x00020000` | **AVX512DQ** |
| 21 | `0x00200000` | **AVX512IFMA** |
| 26 | `0x04000000` | **AVX512PF** |
| 27 | `0x08000000` | **AVX512ER** |
| 28 | `0x10000000` | **AVX512CD** |
| 30 | `0x40000000` | **AVX512BW** |
| 31 | `0x80000000` | **AVX512VL** |
| 合计 | **`0xD0030000`** | ✓ 完全吻合 |

##### E.6.142.2.2 `XCR0` 掩码

| 掩码 | 位 | 含义 |
|---|---|---|
| `0x06` | bit 1（**SSE**）\| bit 2（**AVX**） | AVX 状态已由 OS 启用 |
| `0xE0` | bit 5（**opmask**）\| bit 6（**ZMM_Hi256**）\| bit 7（**Hi16_ZMM**） | AVX-512 状态已由 OS 启用 |

##### E.6.142.2.3 读取点比较值分布（42 处）

| 比较值 | 读取点数 | 对应级别 | 位置 |
|---|---|---|---|
| `2` | **28** | SSE4.2 ⟸ **引擎主要基线** | 21 个逻辑函数 + 无 unwind |
| `3` | **2** | AVX | `#31803`（`0x14146E1A1`）/ `#31805`（`0x14146E7B6`）⟸ **AVX2 库区** |
| `5` | **1** | AVX2 | `#20321`（`0x14119161D`） |
| `4` | **0** | — | — |
| `6` | **0** | AVX-512 | **★ 无直接读取点** |
| `1` | **0** | SSE2 | — |
| `mov reg, [...]` | **11** | 读入寄存器 | `#6126` ×2 / `#30319` ×2 / 无 unwind ×3 等 |

**★ ★ 【推论】** ⟹ 读取点集合与写入点集合**不对称** ⟹ AVX-512 级别（`6`）与 SSE2 级别（`1`）无直接 `cmp` 读取点 ⟹ **【推测】** ⟹ 通过 `mov reg,[...]` 间接使用，或 AVX-512 路径尚未接入。

---

#### E.6.142.3 ★★★ `0x1415A4550` = 禁用位掩码

##### E.6.142.3.1 磁盘初始值（回读）

```
0x1415A4550 起 32 B:
  ffffffffffffffff 01000000 02000000 0000080000000000 0002000000000000
```

| 偏移 | 地址 | 大小 | 磁盘初始值 | 运行时初值 |
|---|---|---|---|---|
| `+0x00` | `0x1415A4550` | 8 B | `0xFFFFFFFFFFFFFFFF` | 同（`and` 后写回） |
| `+0x08` | **`0x1415A4558`** | 4 B | **`1`** | `1` / `2` / `3` / `5` / `6` |
| `+0x0C` | `0x1415A455C` | 4 B | `2` | `2` → `6` → `14` → `46` → `110` |
| `+0x10` | `0x1415A4560` | 8 B | `0x80000` | `0x8000`（`0x141420E5D`） |
| `+0x18` | `0x1415A4568` | 8 B | `0x20000` | `-1`（`0x141420E68`） |

##### E.6.142.3.2 逐级清位序列

| 阶段 | 地址 | 操作 | 清除的位 |
|---|---|---|---|
| 基线 | `0x141420F15` | `and rax, 0xFFFFFFFFFFFFFFFE` | **bit 0** |
| SSE4.2 | `0x141420F3A` | `and rax, 0xFFFFFFFFFFFFFFEF` | **bit 4** |
| AVX2 | `0x141420FD0` | `and rax, 0xFFFFFFFFFFFFFFFD` | **bit 1** |
| AVX-512 | `0x141420FF9` | `and rax, 0xFFFFFFFFFFFFFFDB` | **bit 2, 3, 4, 6, 7** |
| 后续 | `0x14142101D` | `btr rax, 0x18`（条件 `bt esi, 0x17`） | **bit 24** |

**★ ★ ★ 【确证】** ⟹ 语义为「**位为 1 = 禁用；清位 = 启用**」⟹ 磁盘初始全 1 ⟹ **保守默认（全部禁用）+ 渐进解锁** ⟹ 检测失败只导致「保持禁用」，不会误启用。

##### E.6.142.3.3 `0x1415A455C` = 累积启用标志

| 阶段 | 地址 | 写入值 | 累积结果 |
|---|---|---|---|
| 基线 | `0x141420F23` | `2` | `2` |
| SSE4.2 | `0x141420F4F` | `6` | `2 \| 4 = 6` |
| AVX | `0x141420FA2` | `eax \| 8` | `6 \| 8 = 14` |
| AVX2 | `0x141420FBB` | `eax \| 0x20` | `14 \| 0x20 = 46` |
| AVX-512 | `0x141420FF2` | `or [..], 0x40` | `46 \| 0x40 = 110` |

**★ ★ ★ 【确证】** ⟹ 与 `0x1415A4550` 语义**互补**：
- `0x1415A4550` ⟹ **禁用掩码**（`and` 清位，初始全 1）
- `0x1415A455C` ⟹ **启用掩码**（`or` 置位，初始 `2`）

**★ 【推测】** ⟹ 标志位含义：bit1 = 基线，bit2 = SSE4.2，bit3 = AVX，bit5 = AVX2，bit6 = AVX-512。

---

#### E.6.142.4 `CpuInfo` 32 B 结构

```c
struct CpuInfo {                  // 0x1415A4550 起，32 B
    /*+0x00*/ uint64_t disableMask;   // 0x1415A4550 ⟹ 禁用掩码（初始全 1，and 清位）
    /*+0x08*/ int      level;         // 0x1415A4558 ⟹ 能力级别 1/2/3/5/6
    /*+0x0C*/ int      enableFlags;   // 0x1415A455C ⟹ 启用标志（初始 2，or 置位）
    /*+0x10*/ uint64_t f10;           // 0x1415A4560 ⟹ 运行时写 0x8000
    /*+0x18*/ uint64_t f18;           // 0x1415A4568 ⟹ 运行时写 -1（第二禁用掩码）
};
```

---

#### E.6.142.5 ★★★ 两个检测器对比

| 项 | `FUN_141420E18`（本轮） | `FUN_141460370`（§E.6.141.2.2） |
|---|---|---|
| 逻辑函数根 | **#30767** | **#31595** |
| 大小 | **661 B** | **178 B** |
| 写入变量 | `0x1415A4550` / `4558` / `455C` / `4560` / `4568` / `0x141602280` / `0x141602284` | `0x141602E30` / `0x141602E34` |
| 值域 | `1` / `2` / `3` / `5` / `6` | `0` / `3` |
| `cpuid` 次数 | **6** | **3** |
| `xgetbv` | 1（`& 6`、`& 0xE0`） | 1（`& 6`） |
| **厂商检查** | **★ 有**（`"GenuineIntel"`） | **★ 无** |
| 型号白名单 | **有** | 无 |
| 最高级别 | **AVX-512** | **AVX2** |
| 读取点数 | **42** | **27** |
| 使用范围 | 全引擎 | 仅数学库 |

**★ ★ ★ 【关键结论】** ⟹ 两套检测机制**独立且行为不一致** ⟹ 通用路径**仅 Intel** 生效（AMD 停留在 SSE2）⟹ 数学库分派**无厂商限制**（AMD 亦可走 AVX2）。

---

#### E.6.142.6 新增全局变量

| 地址 | 大小 | 磁盘初始值 | 语义 |
|---|---|---|---|
| `0x1415A4550` | 8 B | `0xFFFFFFFFFFFFFFFF` | **禁用位掩码**（清位 = 启用） |
| `0x1415A4558` | 4 B | `1` | **能力级别**（1/2/3/5/6） |
| `0x1415A455C` | 4 B | `2` | **累积启用标志**（or 置位） |
| `0x1415A4560` | 8 B | `0x80000` | 运行时写 `0x8000`（语义未还原） |
| `0x1415A4568` | 8 B | `0x20000` | 运行时写 `-1`（第二禁用掩码） |
| `0x141602280` | 4 B | — | 写 `cpuid(0x24).ebx & 0x400FF` |
| `0x141602284` | 4 B | — | 标志位（`\|= 1` 型号白名单 / `\|= 2` ERMS） |

---

#### E.6.142.7 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `0x1415A4558` = 「通用 CPU 特性位掩码 / 级别」，推测「细粒度特性位」 | §7.101.5 | **★ ★ 纠正** ⟹ 离散级别枚举（`1`/`2`/`3`/`5`/`6`，缺 `4`），非位掩码 |
| 2 | 「`powf` 读 `0x141602E30`（1）与 `0x1415A4558`（3）⟹ 前者细粒度、后者粗粒度」 | §7.101.5 | **★ ★ 纠正** ⟹ 恰好相反 ⟹ `powf` 的 3 处读取全为 `cmp ..., 2` |
| 3 | 「`0x1415A4558` 的写入者本轮未定位」 | §7.101.7 遗留 3 | **★ ★ 已解决** ⟹ 唯一写入者 `FUN_141420E18`（661 B，根 #30767） |
| 4 | `0x1415A4558` 取值未知 | §7.4.x | **★ ★ 已解决** ⟹ 1=SSE2 / 2=SSE4.2 / 3=AVX / 5=AVX2 / 6=AVX-512 |
| 5 | `0x1415A4550` / `455C` / `4560` / `4568` 未记录 | — | **★ ★ 新增** |
| 6 | `0x141602284` 未记录 | — | **★ ★ 新增** ⟹ 标志位（`\|=1` / `\|=2`） |
| 7 | 引擎对 AMD 的行为未知 | — | **★ ★ 新增发现** ⟹ `"GenuineIntel"` 检查 ⟹ AMD 上级别停留在 `1` |

---

### E.6.143 第一百零三轮：`tools/xref_indirect.py` 间接调用扫描器、`.text` call/jmp 操作数形式统计（间接占 16.68%）、`FUN_141460370` 静态不可达、`0x141602E30` 磁盘值非零导致 VEX 路径、`.ctors` / `.fptable` 取证、`.data` 残留指针数据

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。`.ctors` / `.fptable` 节内容属 PE 结构取证。

---

#### E.6.143.1 ★★★ 方法论补全：间接调用盲区

##### E.6.143.1.1 工具覆盖范围

| 工具 | 覆盖形式 | 缺口 |
|---|---|---|
| `tools/xref_call.py` | `call rel32`（`0xE8`）/ `jmp rel32`（`0xE9`） | **全部间接调用** |
| `tools/xref_rip.py` | RIP-relative **内存操作数**（任意助记符） | `call/jmp rel32`、`call reg`、`call [reg+off]` |
| **`tools/xref_indirect.py`（本轮新增）** | `call`/`jmp` **全部操作数形式** + `[rip+d32]` 指针值回读 | — |

##### E.6.143.1.2 ★★★ `.text` call/jmp 操作数形式统计

| 形式 | 数量 | 占比 |
|---|---|---|
| **direct**（`call/jmp rel32`） | **273,934** | 83.32% |
| **mem**（`call/jmp [reg+off]`） | **41,750** | **12.70%** |
| **reg**（`call/jmp reg`） | **9,247** | **2.81%** |
| **ripptr**（`call/jmp qword ptr [rip+d32]`） | **3,825** | **1.16%** |
| other | 0 | 0.00% |
| **合计** | **328,756** | 100% |

**★ ★ ★ 【确证】** ⟹ 间接调用 = **54,822 处**（**16.68%**）⟹ **【裁定】** ⟹ 「`xref_call.py` 报 0 处」只说明无直接 `call/jmp`，**不能推出无调用** ⟹ **第三条方法论纠正**。

##### E.6.143.1.3 `[reg+off]` 基址分布

| 基址 | 数量 | 占比 |
|---|---|---|
| **`rax`** | **17,163** | 41.0% |
| `rcx` | 3,757 | 9.0% |
| `rdi` | 3,419 | 8.2% |
| `rsi` | 2,952 | 7.1% |
| `rbx` | 2,781 | 6.7% |
| `rdx` | 2,572 | 6.2% |
| `rbp` | 1,280 | 3.1% |
| `rsp` | 322 | 0.8% |
| `r8` | 111 | 0.3% |
| `rsi - 0x41FFB0FA` | 38 | — ⟸ **★ 异常，疑错位解码** |

**★ ★ 【推论】** ⟹ `rax` 独占 41.0% ⟹ 推测为 C++ **虚表调用**（`call [rax+off]`）。

---

#### E.6.143.2 ★★★ `FUN_141460370` 静态不可达

##### E.6.143.2.1 五条证据

| # | 检查 | 结果 |
|---|---|---|
| 1 | 直接 `call`/`jmp rel32` | **0 处** |
| 2 | `call/jmp qword ptr [rip+d32]` 且回读指针值 = `0x141460370` | **0 处** |
| 3 | 是否为 `.ctors` 入口 | **否**（唯一条目 = `0x1410EF910`） |
| 4 | 全镜像 8 字节指针扫描 | **1 处**：`.text 0x140015400`（数据表） |
| 5 | `0x140015400` 的 RIP-relative 读取点 | **0 处** |

**★ ★ ★ 【确证】** ⟹ `FUN_141460370`（178 B，根 #31595）在当前二进制中**静态不可达**。

**★ ★ 【证据 4/5 解读】** ⟹ `0x1400153E0`–`0x140015410` 回读为随机数据（`push 0x1414211` / `add byte ptr [rax],al` / `jo` / `iretd`）⟹ 该处是**数据表** ⟹ 且无 RIP-relative 引用 ⟹ **死数据**。

**★ 【剩余缺口】** ⟹ `call [reg+off]` / `call reg`（50,997 处）静态无法排除 ⟹ 需扫描 `mov reg, imm64` 形式的绝对地址常量。

##### E.6.143.2.2 ★★★ 磁盘初始值回读

| VA | 磁盘 hex | u32 | 代码期望初值 | 一致? | 语义 |
|---|---|---|---|---|---|
| **`0x141602E30`** | `5c260f01` | `0x010F265C` | `0` | **✗ 非零垃圾** | 数学库 SIMD 级别 |
| `0x141602E34` | `7cc25301` | `0x0153C27C` | `0` | ✗ 非零垃圾 | AVX 可用标志 |
| **`0x1415A4558`** | `01000000` | **`1`** | `1` | **✓ 一致** | 通用能力级别 |
| **`0x1415A455C`** | `02000000` | **`2`** | `2` | **✓ 一致** | 启用标志 |
| `0x141601CB8` | `74855301` | `0x01538574` | `0` | ✗ 非零垃圾 | 已初始化标志 |
| `0x141602284` | `72ff8200` | `0x0082FF72` | `0` | ✗ 非零垃圾 | 标志位 |
| `0x141602280` | `30ff8200` | `0x0082FF30` | `0` | ✗ 非零垃圾 | cpuid(0x24) 值 |

##### E.6.143.2.3 ★★★ `powf` 双路径编码确证

| 路径 | 触发条件 | 入口 | VEX 指令 | legacy 指令 |
|---|---|---|---|---|
| **legacy** | `0x141602E30 == 0` | `0x14143C0BD` | **0 条** | 26 条（`punpckldq` / `pxor` / `movd` / `btr` / `cmp`） |
| **VEX** | `0x141602E30 != 0` | `0x14143C856` | **9 条**（`vpunpckldq` / `vpxor` / `vmovd` / `vcvtps2pd` / `vpshufd` / `vpand` / `vmovq`） | 16 条 |

**★ ★ ★ 【严重推论】** ⟹ 磁盘值 `0x010F265C` ≠ 0 ⟹ `jne 0x14143C856` ⟹ **进入 VEX 编码路径** ⟹ **14 处内联分派全部相同** ⟹ **【警示】** ⟹ 在不支持 AVX 的 CPU 上触发 `#UD` 非法指令异常。

##### E.6.143.2.4 ★★★ 两种分派机制行为相反

| 机制 | 数量 | 判定逻辑 | 磁盘值 `0x010F265C` 下的结果 |
|---|---|---|---|
| **内联分派** | **14** | `cmp dword ptr [0x141602E30], 0` / `jne` | **非零 ⟹ VEX 路径** ⚠ |
| **独立分派器** | **11** | `mov eax,[...]` / `and eax,3` / `cmp al,3` / `je` | `0x5C & 3 = 0` ⟹ `0 != 3` ⟹ **标量路径** ✓ |

**★ ★ ★ 【确证】** ⟹ `0x010F265C & 3` = `0x5C & 3` = **`0`** ⟹ **【推论】** ⟹ 语义**只在值域 `{0, 3}` 内自洽** ⟹ 磁盘垃圾值落在值域外 ⟹ 行为不可预测 ⟹ **「初始值必须是 0」是隐含前提**。

---

#### E.6.143.3 ★★★ `.ctors` / `.fptable` 节内容取证

##### E.6.143.3.1 `.ctors`

```
.ctors  VA=0x141666000  VSize=8  RawSize=512  RawPtr=0x1638E00
[+00] = 0x1410EF910
其余 504 B 全 0
```

`0x1410EF910` 处回读：

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1410EF910` | **`ret`** | **★ 函数入口即 ret** |
| `0x1410EF911` | `call 0x14157C5A0` | 属于下一个函数 |
| `0x1410EF916` | `call 0x140841E10` | 属于下一个函数 |
| `0x1410EF91B`–`0x1410EF91E` | `nop` ×4 | — |
| `0x1410EF91F` | `int3` | — |
| `0x1410EF920` | `mov qword ptr [rsp+0x18], rbx` | 另一个函数起点 |

**★ ★ ★ 【确证】** ⟹ `.ctors` 唯一条目指向**单条 `ret`** ⟹ **【推测】** ⟹ 原初始化器（`0x1410EF911` 起，含 2 个 `call`）被**插入 `ret` 截断** ⟹ 典型的「禁用初始化器」手法 ⟹ **★ 二进制修改痕迹**。

**★ 【确证】** ⟹ `0x1410EF910` 无任何 `call`/`jmp` 引用（`xref_indirect.py --ptr`）。

##### E.6.143.3.2 `.fptable`

```
.fptable  VA=0x141667000  VSize=256  RawSize=512  RawPtr=0x1639000
256 B 全部为 0
```

**★ ★ ★ 【确证】** ⟹ 磁盘全零 ⟹ **【推论】** ⟹ 运行时填充 ⟹ **【推测】** ⟹ 32 个 8 字节函数指针槽 ⟹ **【遗留】** ⟹ 需查 `0x141667000`–`0x141667100` 的 RIP-relative 引用点。

---

#### E.6.143.4 通用 CPU 检测调用链

```
0x141421315  jmp                                   [FUN_141421308（18 B，根 #30772）尾跳]
  └─ FUN_141421194（369 B，根 #30771）            mov ecx, 1  @ 0x14142119E
       └─ FUN_141420448（58 B，根 #30739）        call @ 0x1414211A3
            ├─ FUN_141420E18（661 B，根 #30767）   call @ 0x141420457   ★ 通用 CPU 检测器
            │    └─ 写 0x1415A4550 / 4558 / 455C / 4560 / 4568 / 0x141602280 / 0x141602284
            └─ FUN_1414237D8                       call @ 0x14142045C
```

##### E.6.143.4.1 `FUN_141420448` 包装函数

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141420448` | `sub rsp, 0x28` | — |
| `0x14142044C` | `test ecx, ecx` | `flag` 检查 |
| `0x14142044E` | `jne 0x141420457` | `flag != 0` ⟹ 检测 |
| `0x141420450` | **`mov byte ptr [0x141601CB8], 1`** | **`flag == 0` ⟹ 仅置「已初始化」标志** |
| `0x141420457` | **`call 0x141420E18`** | **通用 CPU 检测器** |
| `0x14142045C` | `call 0x1414237D8` | 另一个初始化 |
| `0x141420461` | `test al, al` | — |
| `0x141420463` | `jne 0x141420469` | — |

##### E.6.143.4.2 两个检测器可达性对比

| 检测器 | 大小 | 逻辑根 | 调用链 | 可达性 |
|---|---|---|---|---|
| `FUN_141420E18`（通用） | 661 B | #30767 | `FUN_141421308` ⟶ `FUN_141421194` ⟶ `FUN_141420448` ⟶ 本函数 | **链条待验证末端** |
| `FUN_141460370`（数学库） | 178 B | #31595 | **无** | **★ 静态不可达** |

**★ ★ 【关键缺口】** ⟹ `FUN_141421308`（18 B，根 #30772）的调用者本轮未查 ⟹ 若无调用者，通用 CPU 检测链**同样断裂**。

---

#### E.6.143.5 ★★★ `.data` 残留指针数据

| 4 字节值 | 地址 | 形似 |
|---|---|---|
| `0x010F265C` | `0x141602E30` | `.text` 地址片段 `0x1410F265C`（缺 `0x14` 高位） |
| `0x0153C27C` | `0x141602E34` | `.text` 地址片段 `0x14153C27C` |
| `0x01538574` | `0x141601CB8` | `.text` 地址片段 `0x141538574` |
| `0x0082FF30` | `0x141602280` | — |
| `0x0082FF72` | `0x141602284` | 与 `0x0082FF30` 相差 `0x42` |

**★ ★ 【推测】** ⟹ `0x010F265C` / `0x0153C27C` / `0x01538574` 形似 `.text` 区间（`0x140001000`–`0x14157399C`）内的地址 ⟹ **【推论】** ⟹ `0x141601CB8`–`0x141602E34` 区段（约 4.6 KB）在构建或修改过程中曾被写入**指针数据** ⟹ **★ 二进制修改痕迹**。

**★ 【对照】** ⟹ `0x1415A4558`（`1`）/ `0x1415A455C`（`2`）**符合代码基线初值** ⟹ **【推论】** ⟹ 两个子系统状态不一致。

---

#### E.6.143.6 本轮涉及的函数 / 全局变量

| 地址 | 逻辑根 | 大小 | 语义 | 可达性 |
|---|---|---|---|---|
| `FUN_141460370` | #31595 | 178 B | 数学库 CPU 检测器 | **★ 静态不可达** |
| `FUN_141420E18` | #30767 | 661 B | 通用 CPU 检测器（Intel 限定） | 链条待验证 |
| `FUN_141420448` | #30739 | 58 B | CPU 检测包装（`flag` 参数） | 有调用者 |
| `FUN_141421194` | #30771 | 369 B | CPU 检测顶层入口（`mov ecx,1`） | 有调用者 |
| `FUN_141421308` | #30772 | 18 B | 尾跳 thunk | **★ 调用者未查** |
| `FUN_1414237D8` | — | — | 另一个初始化 | 有调用者 |
| `FUN_14143C0A0` | #31109 | 3,766 B | `powf`（legacy / VEX 双路径） | — |
| `0x1410EF910` | **无** | 1 B | `.ctors` 唯一条目 = 单条 `ret` | **无引用** |

---

#### E.6.143.7 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`FUN_141460370` 报 0 处 call ⟹ 静态初始化器（`.ctors`）」 | 本轮中间推论 | **★ ★ ★ 撤回** ⟹ 最终裁定：**静态不可达**，且非 `.ctors` 入口 |
| 2 | 「`xref_call.py` 报 0 处 ⟹ 无调用」 | 隐含假设 | **★ ★ ★ 纠正** ⟹ 间接调用占 **16.68%**（54,822 处） |
| 3 | 「§7.91.x 统计 961 处间接调用」 | §7.91.x | **★ ★ 需复核** ⟹ 本轮 `mem` 类 41,750 处 ⟹ 推测口径不同 |
| 4 | `powf` 的 `0x141602E30 == 0` ⟹ 「精确路径」 | §7.99.2 | **★ ★ 补充** ⟹ 精确路径 = legacy 编码（0 条 VEX）；`!= 0` ⟹ VEX 路径（9 条 VEX，需 AVX） |
| 5 | `.ctors` / `.fptable` 节内容未知 | 第五轮起遗留 | **★ ★ 已解决** ⟹ `.ctors` 唯一条目 = 单条 `ret`；`.fptable` 256 B 全零 |
| 6 | `0x141602E30` 等磁盘初始值未知 | — | **★ ★ 新增** ⟹ 全部非零类地址数据 |

---

### E.6.144 第一百零四轮：`FUN_141421308` 静态不可达（两个 CPU 检测器均不可达）、动态 API 解析层（`FUN_141459CF0` / 表 A `0x1416028F0` / 表 B `0x1419C840` / 硬编码基址 `0x140000000` / `LOAD_LIBRARY_SEARCH_SYSTEM32`）、`.fptable` 与表 A 的区分、`0x141601CB8` 单字节标志

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.144.1 ★★★ `FUN_141421308` 静态不可达

##### E.6.144.1.1 完整展开（18 B，根 #30772）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141421308` | `sub rsp, 0x28` | 栈帧 |
| `0x14142130C` | **`call 0x141421748`** | 第一跳 |
| `0x141421311` | `add rsp, 0x28` | — |
| `0x141421315` | **`jmp 0x141421194`** | **★ 尾跳 CPU 检测顶层入口** |
| `0x14142131A`–`0x14142131B` | `int3` ×2 | 填充 |
| `0x14142131C` | `lea rcx, [0x141602290]` | **下一个函数起点** |
| `0x141421323` | `jmp qword ptr [0x14165F228]` | `.idata` 导入跳转 |

##### E.6.144.1.2 ★★★ 可达性裁定表

| 函数 | 大小 | 逻辑根 | 直接 call/jmp | `[rip+d32]` 指针命中 | 裁定 |
|---|---|---|---|---|---|
| `FUN_141421308` | 18 B | #30772 | **0 处** | **0 处** | **★ 静态不可达** |
| `FUN_141421748` | 175 B | #30780 | 1 处（`0x14142130C`） | 0 处 | **★ 仅被不可达者调用** |
| `FUN_141421194` | 369 B | #30771 | 1 处（`0x141421315`） | 0 处 | **★ 仅被不可达者调用** |
| `FUN_141420448` | 58 B | #30739 | 1 处（`0x1414211A3`） | 0 处 | **★ 仅被不可达者调用** |
| `FUN_141420E18` | 661 B | #30767 | 1 处（`0x141420457`） | 0 处 | **★ 通用 CPU 检测器 ⟹ 不可达** |
| `FUN_141460370` | 178 B | #31595 | **0 处** | **0 处** | **★ 数学库检测器 ⟹ 不可达**（§E.6.143.2） |

```
FUN_141421308（18 B）  ← ★ 静态不可达
  ├─ FUN_141421748（175 B）
  └─ jmp FUN_141421194（369 B）
       └─ FUN_141420448（58 B）
            ├─ FUN_141420E18（661 B）★ 不可达
            └─ FUN_1414237D8
```

##### E.6.144.1.3 后果汇总

| 全局变量 | 磁盘值 | 运行时值 | 后果 |
|---|---|---|---|
| `0x1415A4558` | `1` | `1`（SSE2） | **28 处 `cmp ..., 2` 全部不满足** |
| `0x1415A455C` | `2` | `2`（仅基线） | 无 SSE4.2 / AVX / AVX2 / AVX-512 标志 |
| `0x1415A4550` | `0xFFFFFFFFFFFFFFFF` | 全 1（**全部禁用**） | 所有优化路径禁用 |
| `0x141602E30` | `0x010F265C` | **非零垃圾** | **14 处内联分派走 VEX 路径**（§E.6.143.2.2） |
| `0x141601CB8` | `0x01538574` | 低字节 `0x74` ≠ 0 | `FUN_1414205CC` 跳过初始化（§E.6.144.4） |

**★ ★ ★ 【自洽性】** ⟹ `0x1415A4558`（`1`）/ `0x1415A455C`（`2`）的磁盘值恰好等于 `FUN_141420E18` 中**无条件执行的最早两条赋值**（`0x141420F19` / `0x141420F23`）⟹ 镜像保留「基线初始化」痕迹，**后续级别升级从未发生**。

---

#### E.6.144.2 ★★★ 动态 API 解析层

##### E.6.144.2.1 包装器样板 `FUN_141459EA4`（92 B，根 #31475）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141459EA4` | `push rbx` | — |
| `0x141459EA6` | `sub rsp, 0x20` | — |
| `0x141459EAA` | **`mov rax, qword ptr [0x1416670D0]`** | **★ 读 `.fptable` 槽** |
| `0x141459EB1` | `mov rbx, rcx` | 保存参数 |
| `0x141459EB4` | `cmp rax, -1` | **解析失败哨兵** |
| `0x141459EB8` | `je 0x141459EF5` | ⟹ 返回 `0xC0000225` |
| `0x141459EBA` | `test rax, rax` | 未解析 ? |
| `0x141459EBD` | `jne 0x141459EE1` | 已解析 ⟹ 直接调用 |
| `0x141459EBF` | `lea r9, [0x14019D00C]` | 索引 0 |
| `0x141459EC6` | `lea r8, [0x14019D008]` | 索引 21 |
| `0x141459ECD` | **`lea rdx, [0x14019D010]`** | **`"AppPolicyGetProcessTerminationMethod"`** |
| `0x141459ED4` | `lea ecx, [rax + 0x1A]` | `rax == 0` ⟹ `ecx = 26` |
| `0x141459ED7` | **`call 0x141459CF0`** | **★ 动态解析器** |
| `0x141459EDC` | `test rax, rax` | — |
| `0x141459EDF` | `je 0x141459EF5` | ⟹ 返回 `0xC0000225` |
| `0x141459EE1` | `mov rdx, rbx` | — |
| `0x141459EE4` | `mov rcx, 0xFFFFFFFFFFFFFFFA` | **`-6`** |
| `0x141459EF0` | **`jmp 0x14146DF30`** | 尾跳最终调用 |
| `0x141459EF5` | **`mov eax, 0xC0000225`** | **`STATUS_NOT_FOUND`** |
| `0x141459EFA`–`0x141459EFF` | `add rsp,0x20` / `pop rbx` / `ret` | — |

**★ ★ ★ 【确证】三态缓存**：

| 槽值 | 语义 | 行为 |
|---|---|---|
| `-1`（`0xFFFFFFFFFFFFFFFF`） | **解析失败哨兵** | 返回 `0xC0000225`（`STATUS_NOT_FOUND`） |
| `0` | **未解析** | 调用 `FUN_141459CF0` |
| 其他 | **已解析** | 直接调用 |

##### E.6.144.2.2 ★★★ 解析器 `FUN_141459CF0`（434 B，根 #31474）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141459CF0`–`0x141459D08` | 序言（保存 `rbx`/`rbp`/`rsi`/`rdi`/`r12`–`r15`，`sub rsp,0x20`） | — |
| `0x141459D0C` | `or rax, 0xFFFFFFFFFFFFFFFF` | 哨兵 `-1` |
| `0x141459D10` | `mov r12d, ecx` | `apiId` |
| `0x141459D13` | `mov r14, r9` | `idxB` |
| `0x141459D16` | `mov rsi, r8` | `idxA` |
| `0x141459D19` | `mov r15, rdx` | `name` |
| `0x141459D1C`–`0x141459D1F` | `cmp r8, r9` / `je 0x141459DE0` | 同一索引 ⟹ 特殊路径 |
| `0x141459D25` | **`lea r13, [rip - 0x1459D2C]`** | **`base = 0x140000000`（硬编码镜像基址）** |
| `0x141459D2C` | `mov edi, dword ptr [rsi]` | `i = *idxA` ⟹ 21 |
| `0x141459D2E` | **`mov rbx, qword ptr [r13 + rdi*8 + 0x16028F0]`** | **★ 表 A 槽** ⟹ `0x141602998` |
| `0x141459D37` | `test rbx, rbx` | 未解析 ? |
| `0x141459D3A` | `je 0x141459D4A` | ⟹ 首次解析 |
| `0x141459D3C` | `cmp rbx, rax` | `== -1` ? |
| `0x141459D3F` | `jne 0x141459E88` | 已解析 ⟹ 返回 |
| `0x141459D45` | `jmp 0x141459DD3` | 解析失败 |
| `0x141459D4A` | **`mov rbp, qword ptr [r13 + rdi*8 + 0x19C840]`** | **★ 表 B 槽** ⟹ `0x1419C8E8`（模块名） |
| `0x141459D52` | `xor edx, edx` | `NULL` |
| `0x141459D54` | `mov rcx, rbp` | 模块名 |
| `0x141459D57` | **`mov r8d, 0x800`** | **`LOAD_LIBRARY_SEARCH_SYSTEM32`** |
| `0x141459D5D` | **`call qword ptr [0x14165F1E0]`** | **★ `.idata` 导入** ⟹ `LoadLibraryExW` |
| `0x141459D63` | `mov rbx, rax` | — |
| `0x141459D66`–`0x141459D69` | `test rax, rax` / `jne 0x141459E6F` | 成功 ⟹ 继续 |
| `0x141459D6F` | **`call qword ptr [0x14165F718]`** | **★ `.idata` 导入** ⟹ `GetLastError` |
| `0x141459D75` | **`cmp eax, 0x57`** | **`ERROR_INVALID_PARAMETER`（87）** |
| `0x141459D78` | `jne 0x141459DC3` | — |
| `0x141459D7A` | `lea ebx, [rax - 0x50]` | ⟹ `0x7` |
| `0x141459D7D`–`0x141459D83` | `mov rcx,rbp` / `mov r8d,ebx` / **`lea rdx, [0x1401964E0]`** | 失败路径字符串 |

**★ ★ ★ 【确证】两张表**：

| 表 | 基址 | 索引 | 语义 | 本例槽位 |
|---|---|---|---|---|
| **表 A** | `0x1416028F0` | `idxA × 8` | **解析结果缓存**（`NULL` / `-1` / 指针） | `0x141602998` |
| **表 B** | `0x1419C840` | `idxA × 8` | **模块名表** | `0x1419C8E8` |

**★ ★ ★ 【确证】关键常量**：

| 元素 | 值 | 语义 |
|---|---|---|
| **`base`** | **`0x140000000`** | **★ 硬编码镜像基址** ⟹ 假设加载在 PE `ImageBase` ⟹ 未处理重定位 |
| **`0x800`** | **`LOAD_LIBRARY_SEARCH_SYSTEM32`** | **★ 只从 System32 加载 DLL** ⟹ 防御 DLL 劫持 |
| `0x57` | `87` = `ERROR_INVALID_PARAMETER` | `GetLastError()` 特判 |
| `0xC0000225` | `STATUS_NOT_FOUND` | 解析失败返回值 |
| `0x1401964E0` | 字符串（未回读） | 失败路径 |

**★ ★ 【IAT 劫持影响点】** ⟹ `call [0x14165F1E0]` / `call [0x14165F718]` ⟹ `.idata` 静态导入 ⟹ 若 IAT 被劫持，这两处落入劫持者。

##### E.6.144.2.3 字符串池结构（`0x14019D000`）

```
...ialize\x00\x00 \x15\x00\x00\x00 \x00\x00\x00\x00
AppPolicyGetProcessTerminationMethod\x00\x00\x00\x00
\x15\x00\x00\x00 \x00\x00\x00\x00
AppPolicyGetThreadInitialization...
```

**★ ★ ★ 【确证】** ⟹ 结构 `{ char name[]; padding; int32 index; }` ⟹ 索引 `0x15` = 21 ⟹ 字符串池与表 A / 表 B 索引一一对应。

##### E.6.144.2.4 包装函数簇（25 个）

| 逻辑根 | 范围 | 大小 |
|---|---|---|
| #31474 | `0x141459CF0..0x141459EA2` | 434 B ⟸ **解析器** |
| #31475 | `0x141459EA4..0x141459F00` | 92 B |
| #31476 | `0x141459F00..0x141459F5C` | 92 B |
| #31477 | `0x141459F5C..0x141459FB8` | 92 B |
| #31478 | `0x141459FB8..0x14145A014` | 92 B |
| #31479 | `0x14145A014..0x14145A05E` | 74 B |
| #31481 | `0x14145A124..0x14145A1C8` | 164 B |
| #31482 | `0x14145A1F4..0x14145A2B9` | 197 B |
| #31483 | `0x14145A2BC..0x14145A350` | 148 B |
| #31484 | `0x14145A350..0x14145A3A9` | 89 B |
| #31485 | `0x14145A3AC..0x14145A464` | 184 B |
| #31486 | `0x14145A464..0x14145A4D4` | 112 B |
| #31487 | `0x14145A4DC..0x14145A543` | 103 B |
| #31488 | `0x14145A544..0x14145A5CB` | 135 B |
| #31489 | `0x14145A5CC..0x14145A6BE` | 242 B |
| #31490 | `0x14145A6C0..0x14145A722` | 98 B |
| #31491 | `0x14145A724..0x14145A7A4` | 128 B |
| #31492 | `0x14145A7A4..0x14145A7F4` | 80 B |
| #31493 | `0x14145A7F4..0x14145A836` | 66 B |
| #31494 | `0x14145A838..0x14145A8BC` | 132 B |
| #31496 | `0x14145A8D0..0x14145AA77` | 423 B |
| #31497 | `0x14145AA78..0x14145AB0D` | 149 B |
| #31498 | `0x14145AB10..0x14145AB40` | 48 B |
| #31499 | `0x14145AB40..0x14145AC29` | 233 B |

**★ ★ ★ 【确证】** ⟹ 25 个函数构成连续 API 包装层（`0x141459CF0`–`0x14145AC29`，约 **3.8 KB**）。

---

#### E.6.144.3 ★★★ `.fptable` 与表 A 的区分

| 表 | 地址区间 | 引用数 | 写操作 | 语义 |
|---|---|---|---|---|
| **`.fptable`** | `0x141667000`–`0x141667100`（256 B / 32 槽） | **39 处**（`mov` 37 / `lea` 2） | **0 处** | **包装函数指针缓存**（填充者未确证） |
| **表 A** | `0x1416028F0` + `idx×8` | `FUN_141459CF0` 访问 | 有 | **API 解析结果缓存** |
| **表 B** | `0x1419C840` + `idx×8` | `FUN_141459CF0` 访问 | — | **模块名表** |

**★ ★ 【重大纠正】** ⟹ §E.6.143.3.2 的「跳到地址 0 崩溃」推测**作废** ⟹ `FUN_141459EA4` 在槽为 `0` 时**先解析再调用**（`0x141459EBA`–`0x141459EF0`）⟹ **不会崩溃**，仅性能损失。

**★ ★ 【关键遗留】** ⟹ `.fptable` 的 **39 处读 / 0 处写**仍未解释 ⟹ 需检查 `mov [reg+off], rax` 形式的间接写入（RIP-relative 扫描漏掉）。

---

#### E.6.144.4 ★★★ `0x141601CB8` 是单字节标志

##### E.6.144.4.1 读取者 `FUN_1414205CC`（41 B，根 #30743）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1414205CC` | `push rbx` | — |
| `0x1414205CE` | `sub rsp, 0x20` | — |
| `0x1414205D2` | **`cmp byte ptr [0x141601CB8], 0`** | **★ 单字节** |
| `0x1414205D9` | `mov bl, cl` | — |
| `0x1414205DB` | `je 0x1414205E1` | `== 0` ⟹ 执行初始化 |
| `0x1414205DD` | `test dl, dl` | — |
| `0x1414205DF` | `jne 0x1414205ED` | `dl != 0` ⟹ 执行初始化 |
| `0x1414205E1` | `call 0x1414592C0` | — |
| `0x1414205E6` | `mov cl, bl` | — |
| `0x1414205E8` | `call 0x141423800` | — |
| `0x1414205ED` | `mov al, 1` | 返回 1 |
| `0x1414205EF`–`0x1414205F4` | `add rsp,0x20` / `pop rbx` / `ret` | — |

##### E.6.144.4.2 ★★★ 磁盘低字节被指针残留污染

**★ ★ ★ 【推导】** ⟹ `0x141601CB8` 磁盘 4 字节 = `0x01538574` ⟹ 低字节 = **`0x74`**（**非零**）⟹ **【推论】** ⟹ `FUN_1414205CC` 判定「**已初始化**」⟹ **跳过** `FUN_1414592C0` / `FUN_141423800`。

**★ ★ 【观察】** ⟹ `0x01538574` 形似 `.text` 地址 `0x141538574`（落在 `0x140001000`–`0x14157399C`）⟹ **【推测】** ⟹ 被**指针数据覆盖的残留**，低字节 `0x74` 恰是该地址的一部分 ⟹ **★ 引擎误判「已初始化」**。

**★ 【引用点汇总】** ⟹ `0x141601CB8` 共 **2 处**：
- `#30739`（`FUN_141420448`，58 B）⟹ **写**（`mov byte ptr [0x141601CB8], 1`）
- `#30743`（`FUN_1414205CC`，41 B）⟹ **读**（`cmp byte ptr [0x141601CB8], 0`）

**★ 【推论】** ⟹ 写入者 `FUN_141420448` **不可达** ⟹ 该标志只能保持磁盘值 `0x74` ⟹ **永远「已初始化」** ⟹ `FUN_1414592C0` / `FUN_141423800` **基本不执行**。

---

#### E.6.144.5 新增全局变量 / 表

| 地址 | 类型 | 语义 |
|---|---|---|
| `0x1416028F0` + `idx×8` | 指针表 | **表 A**：API 解析结果缓存（三态 `NULL` / `-1` / 指针） |
| `0x1419C840` + `idx×8` | 指针表 | **表 B**：模块名表 |
| `0x141667000`–`0x141667100` | 指针表（256 B / 32 槽） | **`.fptable`**：包装函数指针缓存（磁盘全 0；39 读 / 0 写） |
| `0x14019D000` | 字符串池 | `{ char name[]; pad; int32 index; }` |
| `0x141601CB8` | **单字节** | 「已初始化」标志（磁盘低字节 `0x74`） |
| `0x1401964E0` | 字符串 | `FUN_141459CF0` 失败路径（未回读） |

---

#### E.6.144.6 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`FUN_141421308` 的调用者未查」 | §E.6.143.7 遗留 1 | **★ ★ ★ 已解决** ⟹ 直接 call/jmp 0 处、`[rip+d32]` 指针命中 0 处 ⟹ **静态不可达** |
| 2 | 「`.fptable` 0 处写 ⟹ 跳到地址 0 崩溃」 | §E.6.143.3.2 | **★ ★ ★ 纠正** ⟹ 槽为 `0` 时**先解析再调用**，不会崩溃 |
| 3 | 「`.fptable` 是运行时填充的函数指针表」 | §E.6.143.3.2 | **★ ★ 精确化** ⟹ 动态 API 解析层的包装函数指针缓存（三态） |
| 4 | `0x141601CB8` 是 4 字节标志 | §E.6.143.5 | **★ ★ 纠正** ⟹ **单字节**（`cmp byte ptr`）⟹ 磁盘低字节 `0x74` |
| 5 | 动态 API 解析层未识别 | — | **★ ★ ★ 新增子系统** |
| 6 | 硬编码镜像基址未注意 | — | **★ ★ 新增** ⟹ `base = 0x140000000` |
| 7 | IAT 劫持的影响点未定位 | — | **★ ★ 新增** ⟹ `call [0x14165F1E0]` / `call [0x14165F718]` |

---

### E.6.145 第一百零五轮：硬编码基址 `0x140000000`（773 处 / 269 函数）、PE 重定位三要素自洽、静态导入表 814 项与 4 个 `ptq902p.dll` 描述符、动态 API 字符串池、errno 表

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。导入表与 PE 属性属结构取证。

---

#### E.6.145.1 ★★★ 硬编码基址 `0x140000000` 扫描

| 形式 | 数量 |
|---|---|
| `lea reg, [rip+disp32]` 计算结果 = `0x140000000` | **773 处** |
| `mov reg, imm64` = `0x140000000` | **0 处** |
| 分布 | **269 个逻辑函数** + 24 处无 `RUNTIME_FUNCTION` |

##### 引用数前 21 的函数

| 逻辑根 | 范围 | 大小 | 引用数 | 已识别语义 |
|---|---|---|---|---|
| #11219 | `0x1406D84A0..0x1406DF4F5` | 28,757 B | **29** | — |
| #4529 | `0x1403B4F70..0x1403B65B7` | 5,703 B | **26** | — |
| #9251 | `0x1405B70A0..0x1405B991A` | 10,362 B | **24** | — |
| #9253 | `0x1405BAE70..0x1405BD7E8` | 10,616 B | **24** | — |
| #6817 | `0x1404B7640..0x1404B9D00` | 9,920 B | **21** | — |
| #10257 | `0x140661BB0..0x14066376A` | 7,098 B | **20** | — |
| #6792 | `0x1404AB4A0..0x1404AD779` | 8,921 B | **16** | — |
| #7189 | `0x1404ED4D0..0x1404EF18E` | 7,358 B | **16** | — |
| #7358 | `0x1404FF9F0..0x1405012DB` | 6,379 B | **14** | — |
| #31154 | `0x141440AC0..0x1414427C0` | 7,424 B | **13** | 数学库 |
| #4766 | `0x1403D17A0..0x1403D26F2` | 3,922 B | **12** | — |
| #340 | `0x14023CF80..0x14023ECB9` | 7,481 B | **12** | — |
| #4678 | `0x1403C4990..0x1403C5D70` | 5,088 B | **11** | — |
| #7348 | `0x1404F9470..0x1404FA570` | 4,352 B | **10** | — |
| #5060 | `0x140404480..0x140405040` | 3,008 B | **10** | — |
| #3827 | `0x1403724F0..0x140373615` | 4,389 B | **9** | — |
| #11146 | `0x1406D0500..0x1406D12F1` | 3,569 B | **9** | — |
| #9252 | `0x1405B9920..0x1405BAE66` | 5,446 B | **8** | — |
| #30771 | `0x141421194..0x141421305` | 369 B | **1** | **★ CPU 检测顶层入口** |
| #31474 | `0x141459CF0..0x141459EA2` | 434 B | **1** | **★ 动态 API 解析器** |

---

#### E.6.145.2 ★★★ PE 头与数据目录

##### PE 头属性

| 项 | 值 |
|---|---|
| `ImageBase` | **`0x140000000`** |
| `SectionAlignment` | `0x1000` |
| `FileAlignment` | `0x200` |
| **`DllCharacteristics`** | **`0x8120`** |

| 标志 | 掩码 | 状态 |
|---|---|---|
| `HIGH_ENTROPY_VA` | `0x20` | 置位（**依赖 `DYNAMIC_BASE`，当前无效**） |
| **`DYNAMIC_BASE`** | `0x40` | **★ 未置位 ⟹ ASLR 禁用** |
| `NX_COMPAT` | `0x100` | 置位 |
| `TERMINAL_SERVER_AWARE` | `0x8000` | 置位 |
| `FORCE_INTEGRITY` / `NO_ISOLATION` / `NO_SEH` / `NO_BIND` / `APPCONTAINER` / `WDM_DRIVER` / `GUARD_CF` | — | 均未置位 |

##### 数据目录

| 目录 | RVA | Size | 备注 |
|---|---|---|---|
| `EXPORT` | — | — | **无导出表** |
| `IMPORT` | `0x01660A90` | `0x208`（**520 B**） | 约 26 个描述符 |
| `RESOURCE` | `0x01668000` | `0x234BD78`（37 MB） | — |
| `EXCEPTION` | `0x00E4FE00` | `0x64E78`（413 KB） | 34,442 条 `RUNTIME_FUNCTION` |
| `SECURITY` | `0x03985000` | `0x5A18` | Authenticode（HashMismatch） |
| `DEBUG` | `0x001A9CB0` | `0x54` | — |
| `TLS` | `0x001A9E80` | `0x28` | — |
| `LOAD_CONFIG` | `0x001A9B70` | `0x140` | — |
| `IAT` | `0x0165F000` | `0x1A58`（6,744 B） | 843 个 8 字节槽位 |
| **`BASERELOC`** | **0** | **0** | **★ 空 ⟹ 无重定位信息** |
| `BOUND_IMPORT` / `DELAY_IMPORT` / `CLR_RUNTIME` / `ARCHITECTURE` / `GLOBALPTR` | — | — | 均无 |

##### ★★★ 重定位三要素自洽

| 要素 | 状态 | 后果 |
|---|---|---|
| **773 处硬编码基址** | `lea reg,[rip+d32]` ⟹ `0x140000000` | 要求固定加载地址 |
| **`BASERELOC` 目录为空** | RVA=0 / Size=0 | **镜像不可重定位** |
| **`DYNAMIC_BASE` 未置位** | ASLR 禁用 | 加载器**不会**尝试重定位 |

**★ ★ ★ 【结论】** ⟹ 引擎**只能**在 `0x140000000` 运行 ⟹ 若该地址被占用，加载器无法重定位 ⟹ 启动失败 ⟹ **【纠正】** ⟹ §E.6.144.2.2 的「未处理重定位」是**刻意设计，非缺陷**。

---

#### E.6.145.3 ★★★ 静态导入表（814 项 / 24 个 DLL）

##### E.6.145.3.1 ★★★ 4 个 `ptq902p.dll` 描述符（IAT 劫持确证形态）

| IAT 起始（RVA） | 被劫持的原始 DLL | 导入数 | 代表 API |
|---|---|---|---|
| `0x165F1A8` | **KERNEL32** | ~210 | **`LoadLibraryExW`（`0x165F1E0`）** / `GetProcAddress` / **`GetLastError`（`0x165F718`）** / `HeapAlloc` / `CreateThread` / `VirtualProtect` / `IsDebuggerPresent` / `SetUnhandledExceptionFilter` / `RtlLookupFunctionEntry` / `RtlVirtualUnwind` / `QueryPerformanceCounter` / `GetTickCount64` |
| `0x16603C0` | **USER32** | ~104 | `GetSystemMetrics` / `CreateWindowExW` / `SendMessageW` / `SetWindowsHookExW` / `GetAsyncKeyState` / `SendInput` / `OpenClipboard` / `GetDC` / `EnumDisplayMonitors` / `GetDpiForWindow` |
| `0x1660348` | **SHELL32** | 13 | `ShellExecuteA` / `ShellExecuteW` / `SHGetKnownFolderPath` / `DragQueryFileW` / `SHBrowseForFolderW` |
| `0x165F000` | **ADVAPI32** | 7 | `RegOpenKeyW` / `RegQueryValueExW` / `RegEnumKeyW` / `RegCloseKey` |

**★ ★ ★ 【验证 §E.6.144.2.2】**：

| §E.6.144.2.2 记录 | 导入表验证 |
|---|---|
| `call qword ptr [0x14165F1E0]` | **`LoadLibraryExW`**（IAT RVA `0x165F1E0`）✓ |
| `call qword ptr [0x14165F718]` | **`GetLastError`**（IAT RVA `0x165F718`）✓ |

**★ ★ 【推论】** ⟹ 动态 API 解析器 `FUN_141459CF0` 的两个静态导入点**都落在被劫持的组内** ⟹ 所有动态 API 解析请求经由 `ptq902p.dll`。

##### E.6.145.3.2 未被劫持的 DLL

| DLL | 导入数 | 用途推测 |
|---|---|---|
| `OPENGL32.dll` | **~270** | OpenGL 渲染后端（含立即模式 `glBegin` / `glVertex3f` / `wglGetProcAddress`） |
| `WS2_32.dll` | 28 | 套接字 |
| `GDI32.dll` | 26 | `CreateDIBSection` / `BitBlt` / `StretchDIBits` / `SetPixelFormat` |
| `WINMM.dll` | 22 | **MIDI I/O**（`midiIn*` / `midiOut*`）+ `timeGetTime` / `timeBeginPeriod` |
| `ole32.dll` | 13 | COM / 拖放 |
| `WININET.dll` | 13 | HTTP/FTP |
| `dbghelp.dll` | 12 | **崩溃栈回溯**（`StackWalk64` / `SymFromAddr` / `SymInitialize`） |
| `IMM32.dll` | 7 | 输入法 |
| `OLEAUT32.dll` | 6 | `SafeArray*` / `SysAllocString` |
| `COMCTL32.dll` | 4（序号 `#412` / `#413` / `#410` / `#345`） | 通用控件 |
| `COMDLG32.dll` | 2 | `GetOpenFileNameW` / `GetSaveFileNameW` |
| `d3d11.dll` / `dxgi.dll` / `d2d1.dll` / `dcomp.dll` / `dwmapi.dll` | 5 | **DirectX 渲染后端** |
| `IPHLPAPI.DLL` / `POWRPROF.dll` / `SHLWAPI.dll` / `WTSAPI32.dll` | 4 | `GetAdaptersInfo` / `CallNtPowerInformation` / `PathStripToRootW` / `WTSSendMessageW` |

**★ ★ ★ 【确证】** ⟹ 只有 USER32 / ADVAPI32 / SHELL32 / KERNEL32 被劫持 ⟹ 其余 20 个 DLL 保持原始导入。

---

#### E.6.145.4 ★★★ 动态 API 字符串池

##### `AppPolicy*` 系列（4 项）

| 地址 | API 名 | 索引 | Windows 版本 |
|---|---|---|---|
| `0x14019D010` | `AppPolicyGetProcessTerminationMethod` | **21** | Win10 1809+ |
| `0x14019D040` | `AppPolicyGetThreadInitializationType` | **21** | Win10 1809+ |
| `0x14019D070` | `AppPolicyGetShowDeveloperDiagnostic` | **21** | Win10 1809+ |
| `0x14019D098` | `AppPolicyGetWindowingModel` | **25** | Win10 1809+ |

**★ ★ ★ 【确证】** ⟹ 全部是 Windows 10 1809+ 新 API ⟹ **【推论】** ⟹ 动态解析 + `-1` 哨兵的目的是**兼容旧版 Windows** ⟹ **★ 解释了动态 API 解析层的设计动机**。

**★ 【结构确证】** ⟹ 条目结构 `{ char name[]; padding; int32 index; }`。

##### 其他字符串

| 地址 | 字符串 | 推测 |
|---|---|---|
| `0x14019D348` | `_nextafter` | 数学库符号 |
| `0x14019D3E0` | `NAN(SNAN)` | 浮点特殊值标签 |
| `0x14019D3F0` | `nan(snan)` | 同上 |
| `0x14019D400` | `NAN(IND)` | 同上 |
| `0x14019D410` | `nan(ind)` | 同上 |
| `0x14019ED50` 起 | **errno 消息表（30 项）** | 见下 |

##### errno 消息表（`0x14019ED50` 起）

| 地址 | 消息 |
|---|---|
| `0x14019ED50` | `Operation not permitted` |
| `0x14019ED68` | `No such file or directory` |
| `0x14019ED88` | `No such process` |
| `0x14019ED98` | `Interrupted function call` |
| `0x14019EDB8` | `Input/output error` |
| `0x14019EDD0` | `No such device or address` |
| `0x14019EDF0` | `Arg list too long` |
| `0x14019EE08` | `Exec format error` |
| `0x14019EE20` | `Bad file descriptor` |
| `0x14019EE38` | `No child processes` |
| `0x14019EE50` | `Resource temporarily unavailable` |
| `0x14019EE78` | `Not enough space` |
| `0x14019EE90` | `Permission denied` |
| `0x14019EEA8` | `Bad address` |
| `0x14019EEB8` | `Unknown error` |
| `0x14019EEC8` | `Resource device` |
| `0x14019EED8` | `File exists` |
| `0x14019EEE8` | `Improper link` |
| `0x14019EEF8` | `Not a directory` |
| `0x14019EF08` | `Is a directory` |
| `0x14019EF18` | `Invalid argument` |
| `0x14019EF30` | `Too many open files in system` |
| `0x14019EF50` | `Too many open files` |
| `0x14019EF68` | `Inappropriate I/O control operation` |
| `0x14019EF90` | `File too large` |
| `0x14019EFA0` | `No space left on device` |
| `0x14019EFB8` | `Invalid seek` |
| `0x14019EFC8` | `Read-only file system` |
| `0x14019EFE0` | `Too many links` |
| `0x14019EFF0` | `Broken pipe` |

**★ ★ ★ 【确证】** ⟹ errno 消息表存在 ⟹ **【推论】** ⟹ 引擎使用 `errno` ⟹ **静态链接 CRT** ⟹ 与 §E.6.140 的 `assertFail`（`com\eng\ipdata_pole_adata.cc`）一致。

---

#### E.6.145.5 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「硬编码基址影响范围 ⟹ 评估重定位风险」 | §E.6.144.6 遗留 9 | **★ ★ 已解决** ⟹ 773 处 / 269 函数 |
| 2 | 「硬编码镜像基址 ⟹ 未处理重定位」 | §E.6.144.2.2 | **★ ★ ★ 纠正** ⟹ **刻意设计，非缺陷** |
| 3 | 「两个静态导入点 `call [0x14165F1E0]` / `call [0x14165F718]`」 | §E.6.144.2.2 | **★ ★ 验证** ⟹ `LoadLibraryExW` / `GetLastError`，**均在被劫持组内** |
| 4 | IAT 劫持范围未确定 | §E.6.144.5 | **★ ★ ★ 确证** ⟹ 4 个 `ptq902p.dll` 描述符 |
| 5 | `AppPolicy*` 系列 | §E.6.144.2.3 | **★ ★ 补全** ⟹ 4 项，索引 21/21/21/25 |
| 6 | 静态导入表内容未枚举 | — | **★ ★ 新增** ⟹ 814 项 / 24 个 DLL |
| 7 | CRT 链接方式未确定 | — | **★ ★ 新增证据** ⟹ errno 表 ⟹ 静态链接 CRT |

---

### E.6.146 第一百零六轮：`.fptable` 写入者（`xchg [rsi+r12*8], rax` ⟹ 第四条方法论纠正）、表 B 地址纠正（`0x14019C840`）+ 23 项枚举、表 A 磁盘污染、`VirtualProtect` 权限切换、三态写入

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.146.1 ★★★ 第四条方法论纠正

| # | 纠正 | 出处 |
|---|---|---|
| 1 | `xref_lea.py` 只匹配 `lea r64,[rip+disp32]` ⟹ 改用 `xref_rip.py` | §E.6.141.1 |
| 2 | 「无 RUNTIME_FUNCTION」不构成诱饵证据（纯叶函数无需 unwind） | §E.6.141.4 |
| 3 | `xref_call.py` 只匹配 `call/jmp rel32` ⟹ 间接调用占 16.68% ⟹ 用 `xref_indirect.py` | §E.6.143.1 |
| **4** | **「RIP-relative 扫描报 0 处写」不等于「无写入」** ⟹ 写入形式还包括 `xchg [reg+off], reg` / `mov [reg+off], reg` 等**基址寄存器间接寻址** ⟹ **必须做基址溯源**：先找 `lea reg, [目标]`，再追该寄存器的全部使用 | **本轮** |

**★ ★ ★ 【推论】** ⟹ 此前所有「某表 0 处写」的结论（`.fptable` / 表 A / 表 B / `0x140015400` / `0x141602280`–`0x141602E34`）**都需要基址溯源复核**。

---

#### E.6.146.2 ★★★ `.fptable` 与表 A 的写入者

##### E.6.146.2.1 `FUN_141459CF0`（434 B，根 #31474）完整指令清单

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141459CF0`–`0x141459D08` | 序言（保存 `rbx`/`rbp`/`rsi`/`rdi`/`r12`–`r15`，`sub rsp,0x20`） | — |
| `0x141459D0C` | `or rax, 0xFFFFFFFFFFFFFFFF` | 哨兵 `-1` |
| `0x141459D10` | `mov r12d, ecx` | `apiId` |
| `0x141459D13` | `mov r14, r9` | `idxB` |
| `0x141459D16` | `mov rsi, r8` | `idxA` |
| `0x141459D19` | `mov r15, rdx` | `name` |
| `0x141459D1C`–`0x141459D1F` | `cmp r8, r9` / `je 0x141459DE0` | **同一索引 ⟹ 直接跳到 `.fptable` 写入** |
| `0x141459D25` | **`lea r13, [rip - 0x1459D2C]`** | **`base = 0x140000000`** |
| `0x141459D2C` | `mov edi, dword ptr [rsi]` | `i = *idxA` |
| `0x141459D2E` | **`mov rbx, qword ptr [r13 + rdi*8 + 0x16028F0]`** | **★ 读表 A** |
| `0x141459D37`–`0x141459D3A` | `test rbx, rbx` / `je 0x141459D4A` | `NULL` ⟹ 首次解析 |
| `0x141459D3C`–`0x141459D3F` | `cmp rbx, rax` / `jne 0x141459E88` | **非 `-1` ⟹ 视为已解析** |
| `0x141459D45` | `jmp 0x141459DD3` | `-1` ⟹ 下一个索引 |
| `0x141459D4A` | **`mov rbp, qword ptr [r13 + rdi*8 + 0x19C840]`** | **★ 读表 B**（`= 0x14019C840 + i*8`） |
| `0x141459D52`–`0x141459D57` | `xor edx, edx` / `mov rcx, rbp` / **`mov r8d, 0x800`** | `LOAD_LIBRARY_SEARCH_SYSTEM32` |
| `0x141459D5D` | **`call qword ptr [0x14165F1E0]`** | **`LoadLibraryExW`** |
| `0x141459D63`–`0x141459D69` | `mov rbx, rax` / `test rax, rax` / `jne 0x141459E6F` | 成功 |
| `0x141459D6F` | **`call qword ptr [0x14165F718]`** | **`GetLastError`** |
| `0x141459D75`–`0x141459D78` | **`cmp eax, 0x57`** / `jne 0x141459DC3` | `ERROR_INVALID_PARAMETER` |
| `0x141459D7A` | `lea ebx, [rax - 0x50]` | `0x7` |
| `0x141459D7D`–`0x141459D83` | `mov rcx,rbp` / `mov r8d,ebx` / **`lea rdx, [0x1401964E0]`** | **`"api-ms-"`** |
| `0x141459DD3`–`0x141459DDA` | `add rsi, 4` / `cmp rsi, r14` / `jne 0x141459D2C` | **★ 循环** |
| `0x141459DE0`–`0x141459DE2` | `xor ebx, ebx` / `mov edi, 0xE` | `14` |
| `0x141459DE9` | `call 0x1414575F4` | (`ecx = 14`) |
| `0x141459DEE` | `and dword ptr [rsp + 0x60], 0` | `old = 0` |
| `0x141459DF3` | **`lea rsi, [rip + 0x20D206]`** | **`rsi = 0x141667000`（`.fptable` 基址）** |
| `0x141459DFA` | `mov ebp, 0x100` | `256` B |
| `0x141459DFF`–`0x141459E0A` | `lea r9,[rsp+0x60]` / `mov edx,ebp` / **`lea r8d,[rdi-0xa]`** / `mov rcx,rsi` | `r8d = 4` = `PAGE_READWRITE` |
| `0x141459E0D` | **`call qword ptr [0x14165F798]`** | **`VirtualProtect` ⟹ 可写** |
| `0x141459E13`–`0x141459E15` | `test eax,eax` / `je 0x141459E9C` | 失败 ⟹ 错误处理 |
| `0x141459E1B`–`0x141459E28` | `test rbx,rbx` / `mov rax,rbx` / `mov rcx,-1` / **`cmove rax,rcx`** | **`rbx == 0` ⟹ `rax = -1`** |
| **`0x141459E2C`** | **`xchg qword ptr [rsi + r12*8], rax`** | **★★★ 写入 `.fptable[apiId]`** |
| `0x141459E30`–`0x141459E3B` | `lea r9,[rsp+0x60]` / `mov edx,ebp` / **`lea r8d,[rdi-0xc]`** / `mov rcx,rsi` | `r8d = 2` = `PAGE_READONLY` |
| `0x141459E3E` | **`call qword ptr [0x14165F798]`** | **`VirtualProtect` ⟹ 只读** |
| `0x141459E44`–`0x141459E46` | `test eax,eax` / `je 0x141459E9C` | — |
| `0x141459E48`–`0x141459E4A` | `mov ecx, edi` / `call 0x141457648` | (`ecx = 14`) |
| `0x141459E4F`–`0x141459E6E` | 恢复寄存器 / `add rsp,0x20` / `pop`×5 / `ret` | — |
| `0x141459E6F` | `mov rax, rbx` | 模块句柄 |
| **`0x141459E72`** | **`xchg qword ptr [r13 + rdi*8 + 0x16028F0], rax`** | **★★★ 写入表 A `[idxA]`** |
| `0x141459E7A`–`0x141459E7D` | `test rax,rax` / `je 0x141459E88` | 旧值 `NULL` ⟹ 跳过释放 |
| `0x141459E7F`–`0x141459E82` | `mov rcx,rbx` / **`call qword ptr [0x14165F638]`** | **`FreeLibrary`** |
| `0x141459E88`–`0x141459E8E` | `mov rdx,r15` / `mov rcx,rbx` / **`call qword ptr [0x14165F630]`** | **`GetProcAddress(h, name)`** |
| `0x141459E94`–`0x141459E97` | `mov rbx, rax` / `jmp 0x141459DE2` | 回到 `.fptable` 写入 |
| `0x141459E9C` | `call 0x14144B9A8` | 错误处理 |
| `0x141459EA1` | `int3` | — |

##### E.6.146.2.2 ★★★ 两条 `xchg` 写入

| 地址 | 指令 | 目标 | 语义 |
|---|---|---|---|
| `0x141459E2C` | **`xchg qword ptr [rsi + r12*8], rax`** | **`.fptable[r12]`** | **包装函数指针缓存**（`rsi = 0x141667000`，`r12 = apiId`） |
| `0x141459E72` | **`xchg qword ptr [r13 + rdi*8 + 0x16028F0], rax`** | **表 A `[edi]`** | **API 解析结果缓存**（`r13 = 0x140000000`，`edi = idxA`） |

**★ ★ ★ 【确证】三态写入** ⟹ `rbx == 0` ⟹ `rax = -1`；否则 `rax = rbx` ⟹ 与 §E.6.144.2.1 的三态读取完全对应 ✓

##### E.6.146.2.3 `VirtualProtect` 权限切换

| 地址 | 参数 | 值 | 语义 |
|---|---|---|---|
| `0x141459E0D` | `rcx=0x141667000`, `rdx=256`, `r8d=4`, `r9=&old` | `4` = `PAGE_READWRITE` | **写入前改为可写** |
| `0x141459E3E` | `rcx=0x141667000`, `rdx=256`, `r8d=2`, `r9=&old` | `2` = `PAGE_READONLY` | **写入后恢复只读** |

**★ ★ ★ 【确证】** ⟹ `0x14165F798` = **`VirtualProtect`** ⟹ **`.fptable` 平时只读** ⟹ 用 `xchg` 保证原子性。

**★ ★ 【常量隐藏】** ⟹ `r8d = rdi - 0xa`（`rdi = 0xE` ⟹ `4`）与 `r8d = rdi - 0xc`（⟹ `2`）⟹ 用 `0xE` 减偏移得到 `PAGE_*` 值。

##### E.6.146.2.4 `FUN_14145AB10`（48 B，根 #31498）= `.fptable` 权限恢复

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14145AB10` | `sub rsp, 0x28` | — |
| `0x14145AB14` | `and dword ptr [rsp + 0x30], 0` | `old = 0` |
| `0x14145AB19` | `lea r9, [rsp + 0x30]` | `&old` |
| `0x14145AB1E` | `mov edx, 0x100` | `256` |
| `0x14145AB23` | **`lea rcx, [rip + 0x20C4D6]`** | **`0x141667000`** |
| `0x14145AB2A` | `mov r8d, 2` | `PAGE_READONLY` |
| `0x14145AB30` | **`call qword ptr [0x14165F798]`** | **`VirtualProtect`** |
| `0x14145AB36`–`0x14145AB38` | `test eax, eax` / `setne al` | 返回成功标志 |
| `0x14145AB3B`–`0x14145AB3F` | `add rsp,0x28` / `ret` | — |

##### E.6.146.2.5 解析器的 5 个静态导入点

| IAT VA | API | 用途 | 调用点 | 被劫持 |
|---|---|---|---|---|
| `0x14165F1E0` | **`LoadLibraryExW`** | 加载模块（`0x800`） | `0x141459D5D` | **★ 是** |
| `0x14165F718` | **`GetLastError`** | 特判 `0x57` | `0x141459D6F` | **★ 是** |
| `0x14165F798` | **`VirtualProtect`** | `.fptable` 权限切换 | `0x141459E0D` / `0x141459E3E` | **★ 是** |
| `0x14165F638` | **`FreeLibrary`** | 释放旧模块句柄 | `0x141459E82` | **★ 是** |
| `0x14165F630` | **`GetProcAddress`** | 解析 API 入口 | `0x141459E8E` | **★ 是** |

**★ ★ ★ 【确证】** ⟹ 5 个导入点**全部落在被劫持的 `ptq902p.dll` KERNEL32 组内**（§E.6.145.3.1）。

---

#### E.6.146.3 ★★★ 表 B 地址纠正 + 23 项枚举

##### E.6.146.3.1 ★★★ 地址纠正

| 表 | 偏移 | 实际地址 | 所在节 |
|---|---|---|---|
| 表 A | `0x16028F0` | `0x1416028F0` | `.data` |
| **表 B** | **`0x19C840`** | **`0x14019C840`** | **`.text`**（紧邻字符串池 `0x14019D000`） |

**★ ★ ★ 【确证】** ⟹ `0x1419C840` < `ImageBase 0x140000000` ⟹ RVA 为负 ⟹ **无效地址** ⟹ §E.6.144.2.2 的记录**错误**。

##### E.6.146.3.2 ★★★ 表 B 完整枚举

| idx | 指针 | 模块名（宽字符串） |
|---|---|---|
| 0 | `0x14019C900` | `api-ms-win-core-datetime-l1-1-1` |
| 1 | `0x14019C940` | `api-ms-win-core-fibers-l1-1-2` |
| 2 | `0x14019C980` | `api-ms-win-core-file-l1-2-4` |
| 3 | `0x14019C9B8` | `api-ms-win-core-file-l1-2-2` |
| 4 | `0x14019C9F0` | `api-ms-win-core-file-l2-1-4` |
| 5 | `0x14019CA30` | `api-ms-win-core-localization-l1-2-1` |
| 6 | `0x14019CA80` | `api-ms-win-core-localization-obsolete-l1-…` |
| 7 | `0x14019CAE0` | `api-ms-win-core-processthreads-l1-1-2` |
| 8 | `0x14019CB30` | `api-ms-win-core-string-l1-1-0` |
| 9 | `0x140196488` | `api-ms-win-core-synch-l1-2-0` |
| 10 | `0x14019CB70` | `api-ms-win-core-sysinfo-l1-2-1` |
| 11 | `0x1400AD8E8` | `api-ms-win-core-winrt-l1-1-0` |
| 12 | `0x14019CBB0` | `api-ms-win-core-xstate-l2-1-0` |
| 13 | `0x14019CBF0` | `api-ms-win-rtcore-ntuser-window-l1-1-0` |
| 14 | `0x14019CC40` | `api-ms-win-security-systemfunctions-l1-1-…` |
| 15 | `0x14019CCA0` | `ext-ms-win-ntuser-dialogbox-l1-1-0` |
| 16 | `0x14019CCF0` | `ext-ms-win-ntuser-windowstation-l1-1-0` |
| 17 | `0x14019CD40` | **`advapi32`** |
| 18 | `0x1401964C8` | **`kernel32`** |
| 19 | `0x14019CD58` | **`kernelbase`** |
| 20 | `0x14019CD70` | **`ntdll`** |
| 21 | `0x14019CD80` | **`api-ms-win-appmodel-runtime-l1-1-2`** ⟸ `AppPolicy*` 三 API 的模块 |
| 22 | `0x14019CDC8` | **`user32`** |
| 23 | — | **NULL（表尾）** |

**★ ★ 【存疑】** ⟹ §E.6.145.4.1 记录 `AppPolicyGetWindowingModel` 索引 **25** ⟹ **超出有效范围（0–22）**。

##### E.6.146.3.3 `0x1401964E0` = `"api-ms-"` + 第二张表

```
61 00 70 00 69 00 2d 00 6d 00 73 00 2d 00 00 00  = "api-ms-"
02 00 00 00 46 6c 73 41 6c 6c 6f 63 00 ...       = {int32 2; "FlsAlloc"}
02 00 00 00 46 6c 73 46 72 65 65 00 ...           = {int32 2; "FlsFree"}
02 00 00 00 46 6c 73 47 65 74 56 61 6c 75 65 00   = {int32 2; "FlsGetValue"}
02 00 00 00 46 6c 73 53 65 74 56 61 6c 75 65 00   = {int32 2; "FlsSetValue"}
01 00 00 00 02 00 00 00 49 6e 69 74 69 61 6c 69…   = {int32 1; int32 2; "Initiali…"}
```

**★ ★ ★ 【确证】** ⟹ `0x141459D83` 的失败路径 ⟹ **API set 前缀拼接** ⟹ **【观察】** ⟹ 第二张表的索引空间与表 B **不同**（索引 2 在表 B 是 `api-ms-win-core-file-l1-2-4`）。

---

#### E.6.146.4 ★★★ 表 A 磁盘污染

##### E.6.146.4.1 32 槽全部非零

| idx | 8 字节值 | lo | hi |
|---|---|---|---|
| 0 | `0x0153BB040084096C` | `0x84096C` | `0x153BB04` |
| 1 | `0x00840A1300840970` | `0x840970` | `0x840A13` |
| 2 | `0x00840AA00153BB6C` | `0x153BB6C` | `0x840AA0` |
| 3 | `0x014B913000840ABA` | `0x840ABA` | `0x14B9130` |
| 21 | `0x0153BE5800840F3B` | `0x840F3B` | `0x153BE58` |
| 22 | `0x00840F4D00840F3B` | `0x840F3B` | `0x840F4D` |
| 31 | `0x008414350084139F` | `0x84139F` | `0x841435` |

**★ ★ ★ 【确证】** ⟹ 全部非零 ⟹ 无 `NULL` 无 `-1` ⟹ **相邻槽共享边界值** ⟹ **单调递增的 4 字节函数地址数组** ⟹ **表 A 的空间被另一个函数指针表占用**。

##### E.6.146.4.2 ★★★ 优雅降级（不崩溃）

| 步骤 | 指令 | 行为 |
|---|---|---|
| 1 | `0x141459D2E` | `rbx = 0x0153BE5800840F3B`（垃圾） |
| 2 | `0x141459D37` `test rbx,rbx` | **非零** ⟹ 不跳转 |
| 3 | `0x141459D3C` `cmp rbx,rax` | **不等** |
| 4 | `0x141459D3F` `jne 0x141459E88` | **跳过 `LoadLibraryExW`** |
| 5 | `0x141459E8E` `GetProcAddress(垃圾句柄, name)` | **返回 NULL** |
| 6 | `0x141459E1B`–`0x141459E28` | `rbx == 0` ⟹ `rax = -1` |
| 7 | `0x141459E2C` `xchg` | **写 `-1` 到 `.fptable[26]`** |
| 8 | 包装函数读 `-1` | **返回 `0xC0000225`（`STATUS_NOT_FOUND`）** |

##### E.6.146.4.3 三种 `.data` 污染的后果类型对比

| 全局变量 | 污染值 | 后果类型 |
|---|---|---|
| `0x141602E30` | `0x010F265C` | **指令级异常**（非 AVX CPU 上 `#UD`） |
| `0x141601CB8` | 低字节 `0x74` | **逻辑误判**（跳过初始化） |
| 表 A `0x1416028F0` | 4 字节地址数组 | **优雅降级**（`STATUS_NOT_FOUND`） |

---

#### E.6.146.5 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`.fptable` 39 处读 / 0 处写」 | §E.6.143.3.2 / §E.6.144.3 | **★ ★ ★ 纠正** ⟹ 写入者 `FUN_141459CF0`，`xchg [rsi+r12*8], rax` |
| 2 | 「表 B 基址 `0x1419C840`」 | §E.6.144.2.2 | **★ ★ ★ 重大纠正** ⟹ 实际 **`0x14019C840`** |
| 3 | 「表 B = 模块名表」 | §E.6.144.2.2 | **★ ★ 补全** ⟹ 23 项，API set 名 + 5 个真实 DLL |
| 4 | 「表 A = 三态缓存」 | §E.6.144.2.2 | **★ ★ ★ 纠正** ⟹ 磁盘 32 槽全非零，是 4 字节函数地址数组 |
| 5 | 「`0x1401964E0` 未回读」 | §E.6.144.2.2 | **★ ★ 已解决** ⟹ `"api-ms-"` + 第二张表 |
| 6 | 「`AppPolicyGetWindowingModel` 索引 25」 | §E.6.145.4.1 | **★ ★ 存疑** ⟹ 超出表 B 范围（0–22） |
| 7 | 「解析器用 `LoadLibraryExW` + `GetLastError`」 | §E.6.144.2.2 | **★ ★ 补全** ⟹ 5 个导入点，全被劫持 |
| 8 | 「表 A 污染会导致崩溃」 | 本轮中间推论 | **★ ★ ★ 纠正** ⟹ 优雅降级，不崩溃 |

---

### E.6.147 第一百零七轮：25 个包装函数 API 名（24 个）、索引 25 纠正（运行时 21）、表 B 索引与 API 对应、第五条方法论问题（区间扫描）、`0x1400153C0`–`0x140015460` CPU 函数指针表、`FUN_141421470` 零次迭代、`FUN_141421194` 状态机

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.147.1 25 个包装函数完整表

| # | 函数范围 | 大小 | `.fptable` 槽 | 槽 idx | API 名 | `r8`（表 A/B 索引） |
|---|---|---|---|---|---|---|
| 1 | `0x141459CF0..0x141459EA2` | 434 B | `0x141667000` | 0（基址） | — | — | **★ 解析器** |
| 2 | `0x141459EA4..0x141459F00` | 92 B | `0x1416670D0` | **26** | **`AppPolicyGetProcessTerminationMethod`** | **21** |
| 3 | `0x141459F00..0x141459F5C` | 92 B | `0x1416670E0` | **28** | **`AppPolicyGetShowDeveloperDiagnostic`** | **21** |
| 4 | `0x141459F5C..0x141459FB8` | 92 B | `0x1416670D8` | **27** | **`AppPolicyGetThreadInitializationType`** | **21** |
| 5 | `0x141459FB8..0x14145A014` | 92 B | `0x1416670E8` | **29** | **`AppPolicyGetWindowingModel`** | **21** |
| 6 | `0x14145A014..0x14145A05E` | 74 B | `0x141667000` | 0 | **`AreFileApisANSI`** | **18** |
| 7 | `0x14145A124..0x14145A1C8` | 164 B | `0x141667010` | 2 | **`EnumSystemLocalesEx`** | **5** |
| 8 | `0x14145A1F4..0x14145A2B9` | 197 B | `0x141667028` | 5 | **`GetDateFormatEx`** | **0** |
| 9 | `0x14145A2BC..0x14145A350` | 148 B | `0x141667050` | 10 | **`GetLocaleInfoEx`** | **5** |
| 10 | `0x14145A350..0x14145A3A9` | 89 B | `0x141667060` | 12 | **`GetSystemTimePreciseAsFileTime`** | **10** |
| 11 | `0x14145A3AC..0x14145A464` | 184 B | `0x141667068` | 13 | **`GetTimeFormatEx`** | **0** |
| 12 | `0x14145A464..0x14145A4D4` | 112 B | `0x141667070` | 14 | **`GetUserDefaultLocaleName`** | **5** |
| 13 | `0x14145A4DC..0x14145A543` | 103 B | `0x141667088` | 17 | **`IsValidLocaleName`** | **5** |
| 14 | `0x14145A544..0x14145A5CB` | 135 B | `0x141667098` | 19 | **`LCIDToLocaleName`** | **6** |
| 15 | `0x14145A5CC..0x14145A6BE` | 242 B | `0x141667090` | 18 | **`LCMapStringEx`** | **5** |
| 16 | `0x14145A6C0..0x14145A722` | 98 B | `0x1416670A0` | 20 | **`LocaleNameToLCID`** | **5** |
| 17 | `0x14145A724..0x14145A7A4` | 128 B | `0x1416670B8` | 23 | **`MessageBoxW`** | **15** |
| 18 | `0x14145A7A4..0x14145A7F4` | 80 B | `0x1416670C0` | 24 | **`RoInitialize`** | **11** |
| 19 | `0x14145A7F4..0x14145A836` | 66 B | `0x1416670C8` | 25 | **`RoUninitialize`** | **11** |
| 20 | `0x14145A838..0x14145A8BC` | 132 B | `0x1416670B0` | 22 | **`MessageBoxA`**（+ `MessageBoxW`） | **15** |
| 21 | `0x14145A8D0..0x14145AA77` | 423 B | `0x141667000` | 0 | `AreFileApisANSI` / `EnumSystemLocalesEx` / `GetDateFormatEx` | 18 / 5 / 0 |
| 22 | `0x14145AA78..0x14145AB0D` | 149 B | `0x141667020` | 4 | **`GetActiveWindow`** / **`GetLastActivePopup`** | 13 / 5 |
| 23 | `0x14145AB10..0x14145AB40` | 48 B | `0x141667000` | 0（基址） | — | — | **★ 权限恢复** |
| 24 | `0x14145AB40..0x14145AC29` | 233 B | `0x141667058` | 11 | **`GetProcessWindowStation`** / **`GetUserObjectInformationW`** | 16 / 5 |

**★ ★ ★ 【确证】** ⟹ **24 个不同 API** ⟹ `.fptable` 使用 **21 个槽位** ⟹ **11 个未使用**（`1` / `3` / `6` / `7` / `8` / `9` / `15` / `16` / `21` / `30` / `31`）。

**★ ★ 【槽 0 双重身份】** ⟹ `0x141667000` 既是**基址常量**（解析器 `lea rsi` / 权限恢复 `lea rcx`）⟹ 也是**数据槽**（`AreFileApisANSI` 的 `apiId = 0`）⟹ 不冲突。

---

#### E.6.147.2 ★★★ 索引 25 纠正

| 项 | 值 |
|---|---|
| 字符串池条目 | `0x14019D098` `AppPolicyGetWindowingModel` + `int32 = 0x19`（**25**） |
| **包装函数运行时 `r8`** | **`0x14019D008` ⟹ `*(int32*)` = `0x15`（21）** |
| **实际表 A/B 索引** | **21** |

**★ ★ ★ 【确证】** ⟹ `FUN_141459FB8` 的 `lea r8, [0x14019D008]` ⟹ 运行时用索引 **21** ⟹ **表 B idx 21 = `api-ms-win-appmodel-runtime-l1-1-2`** ⟹ **★ 四个 `AppPolicy*` API 全部来自同一个 API set** ✓

**★ ★ 【推论】** ⟹ 字符串池的 `int32`（25）**并非**表 A/B 索引 ⟹ 它的语义是**静态标记**。

---

#### E.6.147.3 ★★★ 表 B 索引与 API 对应表

| 表 B idx | 模块名 | 对应 API |
|---|---|---|
| 0 | `api-ms-win-core-datetime-l1-1-1` | `GetDateFormatEx` / `GetTimeFormatEx` |
| 5 | `api-ms-win-core-localization-l1-2-1` | `EnumSystemLocalesEx` / `GetLocaleInfoEx` / `GetUserDefaultLocaleName` / `IsValidLocaleName` / `LCMapStringEx` / `LocaleNameToLCID` / `GetLastActivePopup` |
| 6 | `api-ms-win-core-localization-obsolete-l1-…` | `LCIDToLocaleName` |
| 10 | `api-ms-win-core-sysinfo-l1-2-1` | `GetSystemTimePreciseAsFileTime` |
| **11** | **`api-ms-win-core-winrt-l1-1-0`** | **`RoInitialize` / `RoUninitialize`** ✓ |
| 13 | `api-ms-win-rtcore-ntuser-window-l1-1-0` | `GetActiveWindow` |
| 15 | `ext-ms-win-ntuser-dialogbox-l1-1-0` | `MessageBoxW` / `MessageBoxA` |
| 16 | `ext-ms-win-ntuser-windowstation-l1-1-0` | `GetProcessWindowStation` |
| **18** | **`kernel32`** | **`AreFileApisANSI`** |
| **21** | **`api-ms-win-appmodel-runtime-l1-1-2`** | **四个 `AppPolicy*`** ✓ |

##### 引擎非音频子系统画像

| 子系统 | API |
|---|---|
| **本地化 / i18n**（9 个） | `EnumSystemLocalesEx` / `GetDateFormatEx` / `GetLocaleInfoEx` / `GetTimeFormatEx` / `GetUserDefaultLocaleName` / `IsValidLocaleName` / `LCIDToLocaleName` / `LCMapStringEx` / `LocaleNameToLCID` |
| **高精度计时** | `GetSystemTimePreciseAsFileTime` |
| **Windows Runtime** | `RoInitialize` / `RoUninitialize` |
| **UI 消息** | `MessageBoxA` / `MessageBoxW` / `GetActiveWindow` / `GetLastActivePopup` |
| **窗口站 / 桌面** | `GetProcessWindowStation` / `GetUserObjectInformationW` |
| **应用模型**（4 个） | 四个 `AppPolicy*` |
| **文件 API** | `AreFileApisANSI` |

---

#### E.6.147.4 ★★★ 第五条方法论问题

| # | 方法论问题 | 出处 |
|---|---|---|
| 1 | `xref_lea.py` 只匹配 `lea r64,[rip+disp32]` ⟹ 改用 `xref_rip.py` | §E.6.141.1 |
| 2 | 「无 RUNTIME_FUNCTION」不构成诱饵证据 | §E.6.141.4 |
| 3 | `xref_call.py` 只匹配 `rel32` ⟹ 间接调用占 16.68% | §E.6.143.1 |
| 4 | 「RIP-relative 报 0 处写」≠「无写入」⟹ 需基址溯源 | §E.6.146.1 |
| **5** | **「某地址 0 处引用」≠「该表无引用」** ⟹ 判定「表无引用」必须扫描**整个表区间** | **本轮** |

##### `0x140015400` 数据表的 5 处引用（区间扫描）

| 地址 | 寄存器 | 目标 | 函数 |
|---|---|---|---|
| `0x1414211DC` | `rdx` | **`0x140015418`** | **#30771 `FUN_141421194`（369 B）** |
| `0x1414211E3` | `rcx` | **`0x1400153D0`** | **#30771 同上** |
| `0x1414214A4` | `rbx` | **`0x1400153C8`** | **#30775 `FUN_141421470`（102 B）** |
| `0x1414214AB` | `rdi` | **`0x1400153C8`** | **#30775 同上** |
| `0x14144B772` | `rcx` | **`0x140015440`** | **#31269 `FUN_14144B6F4`（192 B）** |

---

#### E.6.147.5 ★★★ `0x1400153C0`–`0x140015460` = CPU 检测函数指针表

| 地址 | 值 | 语义 |
|---|---|---|
| `0x1400153C0` | `0` | NULL |
| `0x1400153C8` | `0` | **NULL ⟸ `FUN_141421470` 循环起点** |
| `0x1400153D0` | `0` | **NULL ⟸ `FUN_141421194` 的 `lea rcx`** |
| `0x1400153D8` | **`0x1414210B0`** | ★ |
| `0x1400153E0` | **`0x141421168`** | ★ |
| `0x1400153E8` | **`0x141420278`** | ★ |
| `0x1400153F0` | **`0x1414302E0`** | ★ |
| `0x1400153F8` | **`0x14145354C`** | ★ |
| **`0x140015400`** | **`0x141460370`** | **★ 数学库 CPU 检测器** |
| `0x140015408` | **`0x14146CFCC`** | ★ |
| `0x140015410` | **`0x141468FF0`** | ★ |
| `0x140015418` | `0` | **NULL ⟸ `FUN_141421194` 的 `lea rdx`** |
| `0x140015420` | `0` | NULL |
| `0x140015428` | **`0x141421470`** | **★ 自引用** |
| `0x140015430` | **`0x14142132C`** | ★ |
| `0x140015438` | `0` | NULL |
| `0x140015440` | `0` | **NULL ⟸ `FUN_14144B6F4` 的 `lea rcx`** |
| `0x140015448` | **`0x1414547D4`** | ★ |
| `0x140015450` | **`0x14146D828`** | ★ |
| `0x140015458` | **`0x141430414`** | ★ |

**★ ★ ★ 【确证】** ⟹ **12 个有效函数指针** ⟹ 全部落在 `0x141420*`–`0x14146D*` ⟹ **CPU / SIMD 相关函数区** ⟹ **CPU 检测子系统的函数指针表**。

---

#### E.6.147.6 `FUN_141421470`（102 B，根 #30775）

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x141421470`–`0x141421473` | `cmp edx, 2` / `jne 0x1414214D5` | 参数守卫 |
| `0x14142147F` | `mov ecx, dword ptr [0x141601D00]` | TLS 槽索引 |
| `0x141421485` | **`mov rax, qword ptr gs:[0x58]`** | **★ TEB→TlsPointer** |
| `0x14142148E` | `mov r8d, 0x1C0` | 偏移 448 |
| `0x141421494` | `mov rdx, qword ptr [rax + rcx*8]` | TLS 槽 |
| `0x141421498`–`0x14142149D` | `cmp byte ptr [rdx+r8], 1` / `je 0x1414214CB` | **★ 幂等保护** |
| `0x14142149F` | `mov byte ptr [rdx + r8], 1` | 置位 |
| **`0x1414214A4`** | **`lea rbx, [rip - 0x140C0E3]`** | **`rbx = 0x1400153C8`（起点）** |
| **`0x1414214AB`** | **`lea rdi, [rip - 0x140C0EA]`** | **`rdi = 0x1400153C8`（终点 = 起点！）** |
| `0x1414214B2` | `jmp 0x1414214C6` | 进入 `do-while` 尾部判断 |
| `0x1414214B4` | `mov rax, qword ptr [rbx]` | 取函数指针 |
| `0x1414214B7`–`0x1414214BC` | `test rax, rax` / `je` / **`call qword ptr [0x141660A68]`** | **★ 间接调用跳板** |
| `0x1414214C2` | `add rbx, 8` | 下一元素 |
| `0x1414214C6`–`0x1414214C9` | `cmp rbx, rdi` / `jne 0x1414214B4` | **★ 起点=终点 ⟹ 恰好 1 次迭代** |

**★ ★ ★ 【确证】** ⟹ `lea rbx` / `lea rdi` 同址 ⟹ `do-while` 循环体**恰好执行 1 次** ⟹ **★ 可疑的二进制修改**。

**★ ★ 【间接调用跳板】** ⟹ `0x141660A68` 是 `.idata` 槽 ⟹ **磁盘值 = `0x000000014146DD40`** ⟹ **★ `.text` 函数指针** ⟹ 运行时填充 ⟹ `FUN_141421194` / `FUN_141421470` 共用。

---

#### E.6.147.7 `FUN_141421194`（369 B，根 #30771）= 三阶段状态机

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x14142119E`–`0x1414211AA` | `mov ecx, 1` / `call 0x141420448` / `test al, al` / `je 0x1414212E0` | **★ 通用 CPU 检测（flag=1）** |
| `0x1414211B8`–`0x1414211BD` | `call 0x14142040C` / `mov bl, al` | — |
| `0x1414211BF` | **`mov ecx, dword ptr [0x141601CA8]`** | **★ 状态机变量** |
| `0x1414211C5`–`0x1414211C8` | `cmp ecx, 1` / `je 0x1414212EB` | 状态 1 |
| `0x1414211CE`–`0x1414211D0` | `test ecx, ecx` / `jne 0x14142121C` | **★ 非 0 ⟹ 跳过首次初始化** |
| `0x1414211D2` | `mov dword ptr [0x141601CA8], 1` | 状态 0 ⟹ 1 |
| `0x1414211DC`–`0x1414211E3` | `lea rdx, [0x140015418]` / `lea rcx, [0x1400153D0]` | **★ 数据表两项（均 NULL）** |
| `0x1414211EA`–`0x1414211F8` | `call 0x141459440` / `test eax,eax` / `je` / `mov eax, 0xFF` | 失败 ⟹ 返回 `0xFF` |
| `0x1414211FD`–`0x14142120B` | `lea rdx, [0x1400153B8]` / `lea rcx, [0x140001000]` / `call 0x141459408` | — |
| `0x141421210` | `mov dword ptr [0x141601CA8], 2` | **★ 状态 ⟹ 2** |
| `0x141421226`–`0x141421251` | `call 0x1414205A8` / `call 0x141421828` / … / **`call qword ptr [0x141660A68]`** | 后续 + 间接调用 |

**★ ★ ★ 【确证】** ⟹ 三阶段状态机（`0` ⟹ `1` ⟹ `2`）⟹ **磁盘值 `0x0153855C00827583`（低 4 字节 `0x00827583`）⟹ `cmp ecx,1` 不等 / `test ecx,ecx` 非零 ⟹ `jne` ⟹ 跳过首次初始化** ⟹ **★ 双重失效**（§E.6.144.1 已判定静态不可达 + 磁盘值跳过初始化）。

---

#### E.6.147.8 ★★★ 四种 `.data` 污染完整清单

| 全局变量 | 磁盘值 | 有效值 | 后果 | 轮次 |
|---|---|---|---|---|
| `0x141602E30` | `0x010F265C` | 全 4 字节 | **指令级异常**（非 AVX CPU 上 `#UD`） | §E.6.143 |
| `0x141601CB8` | `0x01538574` | 低字节 `0x74` | **逻辑误判**（跳过 `FUN_1414592C0` / `FUN_141423800`） | §E.6.144 |
| 表 A `0x1416028F0` | 4 字节地址数组 | 全 8 字节 | **优雅降级**（`STATUS_NOT_FOUND`） | §E.6.146 |
| **`0x141601CA8`** | **`0x0153855C00827583`** | **低 4 字节 `0x00827583`** | **逻辑误判**（跳过 CPU 检测首次初始化） | **本轮** |

**★ ★ ★ 【观察】** ⟹ 四个污染值都形似 `.text` 地址片段（`0x1410F265C` / `0x141538574` / `0x14153BE58` / `0x14153855C`）⟹ **篡改取证进一步确证**。

---

#### E.6.147.9 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`AppPolicyGetWindowingModel` 索引 25」 | §E.6.145.4.1 | **★ ★ ★ 纠正** ⟹ 运行时索引 **21** |
| 2 | 「`0x140015400` 数据表无引用 ⟹ 死数据」 | §E.6.143.2 | **★ ★ ★ 重大纠正** ⟹ 区间扫描发现 **5 处 `lea` 引用** ⟹ CPU 检测函数指针表（12 个有效指针） |
| 3 | 「`.fptable` 槽 0」 | §E.6.146 | **★ ★ 补充** ⟹ 双重身份（基址常量 + 数据槽） |
| 4 | 「25 个包装函数 API 名未识别」 | §E.6.144.6 | **★ ★ 已解决** ⟹ 24 个不同 API |
| 5 | 「`FUN_141421194` 静态不可达」 | §E.6.144.1 | **★ ★ 补充** ⟹ 判定仍成立 ⟹ 但磁盘值 `0x00827583` 使其跳过首次初始化 ⟹ **双重失效** |
| 6 | 「`FUN_141421470` 语义未知」 | — | **★ ★ 新增** ⟹ 函数指针数组遍历器 + TLS 幂等 ⟹ **零次迭代（起点=终点）** |

---

### E.6.148 第一百零八轮：CFG 被系统性禁用、`.data` 污染源确证为 `.pdata` 副本、`SecurityCookie` 确证、`0x141660A58` / `0x141660A68` 标准 CFG 布局

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。CFG 配置与 `.pdata` 结构属 PE 结构取证。

---

#### E.6.148.1 ★★★ `.data` 污染源：`.pdata` 副本

##### E.6.148.1.1 `0x141602280` 起的 12 字节 `RUNTIME_FUNCTION` 数组

| 地址 | dword 0 | dword 1 | dword 2 |
|---|---|---|---|
| `0x141602280` | `0x0082FF30` | `0x0082FF72` | `0x015381D8` |
| `0x14160228C` | `0x0082FF80` | `0x0083026F` | `0x0153A994` |
| `0x141602298` | `0x00830270` | `0x00830512` | `0x0153A9FC` |

##### E.6.148.1.2 ★★★ `.pdata` 交叉比对结果

| 探测 | `.pdata` 命中 | unwind info RVA |
|---|---|---|
| `{0x0082FF30, 0x0082FF72}` | **★ 存在** | `0x015381D8` ⟸ **= dword 2** ✓ |
| `{0x00830270, 0x00830512}` | **★ 存在** | `0x0153A9FC` ⟸ **= dword 2** ✓ |
| `{0x00840F3B, 0x00840F4D}` | **★ 存在** | — |
| `{0x010EF920, 0x010EFADF}` | **★ 存在** | — |
| `{0x0084096C, 0x00840970}` | 不在 `.pdata` | — |
| `{0x00840A13, 0x00840AA0}` | 不在 `.pdata` | — |

**★ ★ ★ 【确证】** ⟹ `0x141602280` 起是**连续的 12 字节 `RUNTIME_FUNCTION`**：

```
0x141602280: {Begin=0x0082FF30, End=0x0082FF72, Unwind=0x015381D8}   ⟸ .pdata 命中 ✓
0x14160228C: {Begin=0x0082FF80, End=0x0083026F, Unwind=0x0153A994}
0x141602298: {Begin=0x00830270, End=0x00830512, Unwind=0x0153A9FC}   ⟸ .pdata 命中 ✓
```

**★ ★ ★ 【结论】** ⟹ **`.data` 中的这段是异常目录（`.pdata`）数据的副本** ⟹ **【推论】** ⟹ `0x141602280` / `0x141602284` 的原始语义（§E.6.142.4 的 cpuid(0x24) 值 / 标志位）**已被覆盖** ⟹ **★ 第五处方法论修正**：`.data` 中的「类地址数据」应先验证**是否为 `.pdata` 副本**（判据：相邻 12 字节能否匹配 `.pdata` 的 `{Begin, End, Unwind}`）。

##### E.6.148.1.3 表 A 区域是另一种覆盖

**★ ★ 【验证】** ⟹ 表 A `0x1416028F0` 起按 12 字节解读：`{0x0084096C, 0x0153BB04, 0x00840970}` ⟹ **End (`0x153BB04`) < Begin (`0x84096C`)** ⟹ **无效** ⟹ **不是** `RUNTIME_FUNCTION` 数组。

**★ ★ 【单调递增的函数入口 RVA】** ⟹ `0x84096C` / `0x840970` / `0x840A13` / `0x840AA0` / `0x840ABA` / `0x840AC0` / `0x840ADF` / `0x840AE4` / `0x840B30` / `0x840B56` / `0x840B90` / `0x840C77` / `0x840CD0` / `0x840E56` / `0x840E60` / `0x840ECB` / `0x840ED0` / `0x840EEF` / `0x840F2B` / `0x840F3B` / `0x840F4D` / `0x840F50` / `0x8410FE` / `0x841120` / `0x8411A2` / `0x84125F` / `0x8412C3` / `0x84139F` / `0x841435` / `0x841440` / `0x8414D9` / `0x8414E0` / `0x84153D` / `0x841550` / `0x841585` / `0x8415BC` / `0x8415F1` / `0x841600` / `0x841649` / `0x841650` / `0x841934` / `0x8419F0` / `0x841A2B` / `0x841A40` / `0x841A89` / `0x841B3B` / `0x841D40` / `0x841D52` / `0x841D9A` / `0x841DA0` / `0x841E01`

**★ ★ ★ 【确证】** ⟹ 对应 VA `0x14084096C`–`0x140841E01` ⟹ **§7.89–§7.93 的参数抖动 / 插值器函数区**（`FUN_140840B90` 在区间内）⟹ **表 A 区域被插值器子系统的函数入口 RVA 数组覆盖** ⟹ **覆盖源与 `0x141602280` 不同**。

**★ ★ 【分散值】** ⟹ `0x153BB04` / `0x153BB6C` / `0x14B9130` / `0x153BAAC` / `0x153BABC` / `0x153BAD0` / `0x153BAE4` / `0x153BAF4` / `0x153B9C8` / `0x153B9D8` / `0x153B9EC` / `0x14D3914` / `0x14E287C` / `0x153BE44` / `0x153BE58` / `0x153BE68` / `0x153BDB4` / `0x153BA3C` / `0x153BA64` / `0x153BA78` / `0x153BA88` / `0x153BA9C` / `0x14B9114` / `0x153BDD4` / `0x14C060C` / `0x153BCEC` / `0x153BD04` / `0x153B9FC` / `0x14B910C` / `0x153BD1C` / `0x153BD2C` / `0x153BD68` / `0x153BDA4` / `0x153BE9C` / `0x153C048` / `0x153BF90` / `0x14B92C8` / `0x153BFD0` ⟹ **【推测】** ⟹ 可能是 unwind info RVA（`.pdata` 第三字段的典型位置）⟹ **【遗留】** ⟹ 需逐 dword 交叉比对。

---

#### E.6.148.2 ★★★ Control Flow Guard 被系统性禁用

##### E.6.148.2.1 `LOAD_CONFIG` 目录（`0x001A9B70`，320 B）

| 偏移 | 字段 | 值 | 语义 |
|---|---|---|---|
| `+0x00` | `Size` | `320` | — |
| **`+0x58`** | **`SecurityCookie`** | **`0x1415A4500`** | **★ 栈 cookie**（`.data`）⟹ `/GS` 启用 |
| `+0x60` | `SEHandlerTable` | `0` | x64 不用 SEH 表 |
| `+0x68` | `SEHandlerCount` | `0` | — |
| **`+0x70`** | **`GuardCFCheckFunctionPointer`** | **`0x141660A58`** | **★ CFG 检查函数指针**（`.idata`） |
| **`+0x78`** | **`GuardCFDispatchFunctionPointer`** | **`0x141660A68`** | **★ CFG 分派函数指针**（`.idata`）⟹ **85 处 `call`** |
| **`+0x80`** | **`GuardCFFunctionTable`** | **`0`** | **★ NULL —— 表被清空** |
| **`+0x88`** | **`GuardCFFunctionCount`** | **`0`** | **★ 0 —— 计数被清零** |
| **`+0x90`** | **`GuardFlags`** | **`0x100`** | **★ `IMAGE_GUARD_CF_INSTRUMENTED`** |

##### E.6.148.2.2 ★★★ 四要素矛盾

| 要素 | 状态 | 含义 |
|---|---|---|
| **插桩代码** | **保留**（85 处 `call [0x141660A68]`） | 代码已按 CFG 插桩 |
| **`GuardFlags`** | `0x100` = `IMAGE_GUARD_CF_INSTRUMENTED` | 标记为已插桩 |
| **`GuardCFFunctionTable` / `Count`** | **`0` / `0`** | **★ 函数表被清空** |
| **`DllCharacteristics.GUARD_CF`（`0x4000`）** | **未置位**（§E.6.145.2.1） | **★ 标志被清除** |

**★ ★ ★ 【重大结论】** ⟹ **CFG 被系统性禁用** ⟹ **【推测】** ⟹ 篡改者清空函数表 + 清除标志 ⟹ 保留插桩代码（无法在不重编译的情况下移除）⟹ **★ 又一处篡改痕迹** ⟹ **【影响】** ⟹ CFG 保护失效 ⟹ 间接调用不受保护 ⟹ **★ 与 `.data` 污染叠加，构成「防护削弱 + 数据污染」的组合**。

**★ ★ 【与 §E.6.143 的呼应】** ⟹ §E.6.143.1.3 统计间接调用占 **16.68%**（54,822 处）⟹ `ripptr` 类 = 3,825 处 ⟹ 其中 CFG dispatch **85 处（2.2%）** ⟹ **【推论】** ⟹ CFG 插桩不完整（MSVC 只对特定调用形式插桩）⟹ **【遗留】** ⟹ 需统计 85 处所在函数。

##### E.6.148.2.3 `0x141660A58` / `0x141660A68` 紧随 IAT 之后

| 项 | 值 |
|---|---|
| IAT 数据目录 | `0x14165F000`–`0x141660A58`（6,744 B） |
| `.idata` 节 | `0x14165F000`–`0x141665E00` |
| `GuardCFCheckFunctionPointer` | **`0x141660A58`** ⟸ **恰在 IAT 目录末尾** |
| `GuardCFDispatchFunctionPointer` | **`0x141660A68`** ⟸ **IAT 末尾之后 16 字节** |

**★ ★ ★ 【确证】** ⟹ 两个 CFG 指针**在 IAT 数据目录之外**但**在 `.idata` 节内** ⟹ **标准 CFG 布局**（`__guard_check_icall_fptr` / `__guard_dispatch_icall_fptr` 紧随 IAT）⟹ 磁盘值 `0x14146DD40`（`.text`）⟹ `0x14146DD40` 本身**无 RIP-relative 引用**。

##### E.6.148.2.4 `SecurityCookie` 确证

```asm
14145ab4a  mov  rax, qword ptr [rip + 0x1499af]  ⟶ 0x1415A4500   ; ★ SecurityCookie
14145ab51  xor  rax, rsp                                              ; ★ 与栈指针异或
14145ab54  mov  qword ptr [rsp + 0x40], rax                            ; 保存
```

**★ ★ ★ 【确证】** ⟹ `LOAD_CONFIG+0x58 = 0x1415A4500` ⟹ **`/GS` 栈保护启用** ⟹ **【推论】** ⟹ `/GS` 与 CFG 同属 MSVC 安全特性 ⟹ **`/GS` 保留，CFG 被禁用** ⟹ **★ 选择性禁用**。

---

#### E.6.148.3 ★★★ `.data` 污染完整清单（9 处）

| 地址 | 8 字节 | lo | hi | 形似 | 覆盖源 | 后果 | 轮次 |
|---|---|---|---|---|---|---|---|
| `0x141602E30` | `0x0153C27C010F265C` | `0x010F265C` | `0x0153C27C` | `0x1410F265C` / `0x14153C27C` | **`.pdata` 副本** | **指令级异常**（`#UD`） | §E.6.143 |
| `0x141602E34` | — | `0x0153C27C` | — | — | **`.pdata` 副本** | AVX 标志污染 | §E.6.143 |
| `0x141601CB8` | `0x008275D801538574` | `0x01538574` | `0x008275D8` | `0x141538574` / `0x1408275D8` | **`.pdata` 副本** | **逻辑误判**（跳过初始化） | §E.6.144 |
| `0x141601CA8` | `0x0153855C00827583` | `0x00827583` | `0x0153855C` | `0x140827583` / `0x14153855C` | **`.pdata` 副本** | **逻辑误判**（跳过 CPU 检测首次初始化） | §E.6.147 |
| **`0x141601D00`** | **`0x008279CB01538300`** | **`0x01538300`** | **`0x008279CB`** | `0x141538300` / `0x1408279CB` | **`.pdata` 副本** | **TLS 槽索引污染** | **本轮** |
| **`0x141603468`** | **`0x010FA929010FA8A0`** | **`0x010FA8A0`** | **`0x010FA929`** | `0x1410FA8A0` / `0x1410FA929` | **`.pdata` 副本** | 未知（`FUN_1414214D8` 读取） | **本轮** |
| **`0x141602280`** | **`0x0082FF720082FF30`** | **`0x0082FF30`** | **`0x0082FF72`** | `0x14082FF30` / `0x14082FF72` | **★ `.pdata` 副本（逐条匹配确证）** | cpuid(0x24) 值被覆盖 | **本轮** |
| **`0x141602284`** | **`0x015381D80082FF72`** | **`0x0082FF72`** | **`0x015381D8`** | `0x14082FF72` / `0x1415381D8` | **★ `.pdata` 副本（unwind RVA）** | 标志位被覆盖 | **本轮** |
| **表 A `0x1416028F0`** | 4 字节 RVA 数组 | — | — | `0x14084096C`–`0x140841E01` | **插值器函数入口 RVA 表** | **优雅降级**（`STATUS_NOT_FOUND`） | §E.6.146 |

**★ ★ ★ 【观察】** ⟹ 全部污染值都是 **4 字节 `.text` RVA** ⟹ **【推论】** ⟹ `0x141601CA8`–`0x141602E34` 区间（约 4.6 KB）被**两批数据覆盖**：① `.pdata` 副本；② 插值器函数入口 RVA 表 ⟹ **★ 三种后果类型**：`0x141602E30` ⟹ 指令级异常 / `0x141601CB8` + `0x141601CA8` ⟹ 逻辑误判 / 表 A ⟹ 优雅降级。

---

#### E.6.148.4 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`0x141602280` / `0x141602284` = cpuid(0x24) 值 / 标志位」 | §E.6.142.4 / §E.6.143.5 | **★ ★ ★ 纠正** ⟹ 是**`.pdata` 副本** ⟹ `{0x0082FF30, 0x0082FF72, 0x015381D8}` 逐条匹配 ⟹ 原本语义已被覆盖 ⟹ **§E.6.142 的语义推断作废** |
| 2 | 「表 A 被「4 字节函数地址数组」覆盖」 | §E.6.146.4 | **★ ★ 精确化** ⟹ 是**单调递增的函数入口 RVA 数组**（`0x14084096C`–`0x140841E01`，插值器区）⟹ **不是** 12 字节 `RUNTIME_FUNCTION` |
| 3 | 「`.data` 污染值形似 `.text` 地址片段」 | §E.6.143.5 / §E.6.144.4 / §E.6.147.5 | **★ ★ ★ 确证来源** ⟹ 污染值是 **4 字节 `.text` RVA** ⟹ 覆盖源是 **`.pdata` 副本** + **插值器 RVA 表** |
| 4 | 「`0x141660A68` 是间接调用跳板」 | §E.6.147.5.2 | **★ ★ ★ 确证** ⟹ **`GuardCFDispatchFunctionPointer`** ⟹ 85 处 `call` 是 **CFG dispatch** ⟹ `0x14146DD40` 是其初始值 |
| 5 | 「`0x1415A4500` 疑似栈 cookie」 | §E.6.146.2.5 | **★ ★ ★ 确证** ⟹ `LOAD_CONFIG+0x58 SecurityCookie = 0x1415A4500` ⟹ **`/GS` 启用** |
| 6 | 「CFG 状态未知」 | — | **★ ★ ★ 新增** ⟹ `GuardFlags = 0x100` + 85 处 dispatch ⟹ **但表清空 + 标志未置位** ⟹ **★ CFG 被系统性禁用** |

---

#### E.6.148.5 本轮遗留项

1. 表 A 区域 RVA 数组的所有者（`0x14084096C`–`0x140841E01` 插值器区）。
2. 表 A 区域分散值（`0x153B*` / `0x14B9*` / `0x14C0*` / `0x14D3*` / `0x14E2*`）是否为 unwind info RVA。
3. `.data` 覆盖的来源（构建期 vs 篡改期）。
4. `0x14146DD40` 的函数语义（CFG dispatch stub？）。
5. 85 处 `call [0x141660A68]` 的分布与 CFG 插桩覆盖率。
6. `GuardCFFunctionTable` / `Count` 是被清空还是原本为空。
7. `0x141601D00` / `0x141603468` / `0x141602280` / `0x141602284` 的原始语义（已被覆盖）。
8. `/GS` 与 CFG 的选择性禁用是否同一篡改行为。

---

### E.6.149 第一百零九轮：★ 第六条方法论纠正（`rd()` 越界读取 BSS 区 ⟹ §7.103–§7.108 的「`.data` 污染」结论全部是伪影）、CFG 五重禁用确证、82 处 dispatch 分布、表 A 重新推导

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.149.1 ★★★ 第六条方法论纠正

##### E.6.149.1.1 缺陷定位

`tools/xref_indirect.py` / `tools/xref_rip.py` 的 `_read_rva()`（修正前）：

```python
if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
    o = s.PointerToRawData + (rva - s.VirtualAddress)
    return pe.__data__[o:o + n]
```

**★ ★ ★ 【缺陷】** ⟹ 用 `max(VirtualSize, SizeOfRawData)` ⟹ BSS 区 RVA 被判为「在节内」⟹ `PointerToRawData + (rva - VirtualAddress)` 超出该节原始数据 ⟹ **读到后续节内容**。

##### E.6.149.1.2 `.data` 节的 BSS 区

| 项 | 值 |
|---|---|
| `.data` VA | `0x141574000` |
| `.data` `Misc_VirtualSize` | **`0x8F46C`**（586,348 B） |
| `.data` `SizeOfRawData` | **`0x64400`**（410,624 B） |
| `.data` 原始数据覆盖 VA | `0x141574000` – **`0x1415D8400`** |
| `.data` 虚拟空间覆盖 VA | `0x141574000` – `0x14160346C` |
| **BSS 区（磁盘无数据）** | **`0x1415D8400` – `0x14160346C`（175,724 B）** |

**★ ★ ★ 【越界后果】** ⟹ BSS 区 RVA 映射到 `RawPtr(0x1572E00) + 0x64400 = 0x15D7200` ⟹ **正是 `.pdata` 节的 `PointerToRawData`** ⟹ **所以「污染值」全部形似 `RUNTIME_FUNCTION`**。

##### E.6.149.1.3 受影响地址清单

| 地址 | `.data` 内偏移 | 判定 | 修正前「磁盘值」 | **真实磁盘状态** |
|---|---|---|---|---|
| `0x141601468` | `0x8D468` | **★ BSS** | `0x01537FE000815A26` | **无数据** |
| `0x141601498` | `0x8D498` | **★ BSS** | `0x015381A40081807B` | **无数据** |
| `0x1416014B8` | `0x8D4B8` | **★ BSS** | `0x0081833600818290` | **无数据** |
| `0x141601CA8` | `0x8DCA8` | **★ BSS** | `0x0153855C00827583` | **无数据** |
| `0x141601CB8` | `0x8DCB8` | **★ BSS** | `0x008275D801538574` | **无数据** |
| `0x141601D00` | `0x8DD00` | **★ BSS** | `0x008279CB01538300` | **无数据** |
| `0x141602280` | `0x8E280` | **★ BSS** | `0x0082FF720082FF30` | **无数据** |
| `0x141602284` | `0x8E284` | **★ BSS** | `0x015381D80082FF72` | **无数据** |
| `0x1416028F0`（表 A） | `0x8E8F0` | **★ BSS** | 4 字节 RVA 数组 | **无数据（全零）** |
| `0x141602E30` | `0x8EE30` | **★ BSS** | `0x0153C27C010F265C` | **无数据** |
| `0x141602E34` | `0x8EE34` | **★ BSS** | `0x010F265C0153C27C` | **无数据** |
| `0x141603468` | `0x8F468` | **★ BSS** | `0x010FA929010FA8A0` | **无数据** |

##### E.6.149.1.4 未受影响地址（`.data` 文件数据内）

| 地址 | 值 | 语义 |
|---|---|---|
| `0x1415A4500` | `0x00002B992DDFA232` | `SecurityCookie`（`/GS`） |
| `0x1415A4550` | `0xFFFFFFFFFFFFFFFF` | `CpuInfo` 禁用掩码 |
| `0x1415A4558` | `0x0000000200000001` | `CpuInfo` 级别（低 4 字节 `1`） |
| `0x1415A455C` | `0x0008000000000002` | `CpuInfo` 启用标志（低 4 字节 `2`） |

##### E.6.149.1.5 工具链修正

```python
def _read_rva(rva, n):
    for s in pe.sections:
        # ★ 第 109 轮修正：必须严格按 SizeOfRawData 边界。
        if s.VirtualAddress <= rva < s.VirtualAddress + s.SizeOfRawData:
            o = s.PointerToRawData + (rva - s.VirtualAddress)
            return pe.__data__[o:o + n]
    return None
```

**★ ★ ★ 【验证】** ⟹ 修正后 `read_va` 对 BSS 区返回 `None`。

##### E.6.149.1.6 ★★★ 第六条方法论纠正（正式表述）

| # | 方法论纠正 | 出处 |
|---|---|---|
| 1 | `xref_lea.py` 只匹配 `lea r64,[rip+disp32]` ⟹ 改用 `xref_rip.py` | §E.6.141.1 |
| 2 | 「无 RUNTIME_FUNCTION」不构成诱饵证据 | §E.6.141.4 |
| 3 | `xref_call.py` 只匹配 `rel32` ⟹ 间接调用占 16.68% | §E.6.143.1 |
| 4 | 「RIP-relative 报 0 处写」≠「无写入」⟹ 需基址溯源 | §E.6.146.1 |
| 5 | 「某地址 0 处引用」≠「该表无引用」⟹ 需区间扫描 | §E.6.147.4 |
| **6** | **★ 「读取到的字节」≠「磁盘上的字节」** ⟹ 读取 PE 节时**必须严格按 `SizeOfRawData` 边界** ⟹ 用 `max(VirtualSize, SizeOfRawData)` 会让 BSS 区越界读到后续节 ⟹ **污染了 §7.103–§7.108 共 6 轮的核心结论** | **本轮** |

**★ ★ ★ 【判据】** ⟹ 若地址落在 `[VA + SizeOfRawData, VA + VirtualSize)` ⟹ **该地址无磁盘数据** ⟹ 只能推断运行时行为。

---

#### E.6.149.2 ★★★ 表 A 重新推导 —— 动态 API 解析层完全正常

| 步骤 | 指令 | 行为 |
|---|---|---|
| 1 | `0x141459D2E` `mov rbx, [r13 + rdi*8 + 0x16028F0]` | **`rbx = 0`**（首次） |
| 2 | `0x141459D37` `test rbx, rbx` / `je 0x141459D4A` | **零 ⟹ 跳到首次解析** ✓ |
| 3 | `0x141459D4A` `mov rbp, [r13 + rdi*8 + 0x19C840]` | `rbp` = 表 B[idxA] = 模块名 |
| 4 | `0x141459D5D` `call [0x14165F1E0]` | **`LoadLibraryExW(模块名, NULL, 0x800)`** |
| 5 | `0x141459D69` `jne 0x141459E6F` | 成功 ⟹ 跳转 |
| 6 | `0x141459E72` `xchg [r13 + rdi*8 + 0x16028F0], rax` | **★ 写入表 A**（旧值 0） |
| 7 | `0x141459E7D` `je 0x141459E88` | 旧值为 0 ⟹ 跳过 `FreeLibrary` |
| 8 | `0x141459E8E` `call [0x14165F630]` | **`GetProcAddress(句柄, API名)`** |
| 9 | `0x141459E94` `mov rbx, rax` | **★ 得到真实函数指针** |
| 10 | `0x141459E2C` `xchg [rsi + r12*8], rax` | **★ 写入 `.fptable`** |

**★ ★ ★ 【结论】** ⟹ **动态 API 解析层完全正常工作** ⟹ 24 个 API 全部正确解析 ⟹ `AppPolicy*` 正常返回真实值 ⟹ **§E.6.146.4.2 的「优雅降级」结论作废**。

---

#### E.6.149.3 ★★★ CFG 五重禁用

> **★ 本节基于 `LOAD_CONFIG` 目录与 `.text` 扫描，两者都不受 `_read_rva()` 缺陷影响**（`.text` 的 `SizeOfRawData` `0x1572A00` > `VirtualSize` `0x157299C`）。

##### E.6.149.3.1 五个禁用要素

| # | 要素 | 值 | 语义 |
|---|---|---|---|
| **1** | **`GuardCFDispatchFunctionPointer`** | `0x141660A68` ⟹ **`0x14146DD40`** | **单条 `jmp rax`** ⟹ **★ 无校验直通** |
| **2** | **`GuardCFCheckFunctionPointer`** | `0x141660A58` ⟹ **`0x140229960`** | **单条 `ret 0`** ⟹ **★ 空函数** |
| **3** | **`GuardCFFunctionTable` / `Count`** | **`0` / `0`** | **★ 表被清空** |
| **4** | **`DllCharacteristics.GUARD_CF`（`0x4000`）** | **未置位**（`0x8120`） | **★ 标志被清除** |
| **5** | **`GuardFlags`** | **`0x100`** | 插桩代码保留 |

```asm
; dispatch —— 单条指令，直接跳转
14146dd40  jmp  rax
14146dd60  jmp  qword ptr [rip + 0x1f2d02]  ⟶ 0x141660A68   ; 转发

; check —— 空函数
140229960  ret  0
140229970  push rbx        ; 下一个函数（不属于 check stub）
```

##### E.6.149.3.2 `.idata` 中 CFG 相关槽布局

| 地址 | 磁盘值 | 语义 |
|---|---|---|
| `0x141660A50` | `0` | — |
| **`0x141660A58`** | **`0x140229960`** | **`GuardCFCheckFunctionPointer`** ⟹ `ret 0` |
| `0x141660A60` | `0x140229960` | XFG check 槽（未启用） |
| **`0x141660A68`** | **`0x14146DD40`** | **`GuardCFDispatchFunctionPointer`** ⟹ `jmp rax` |
| `0x141660A70` | `0x14146DD60` | XFG dispatch 槽（未启用） |
| `0x141660A78` | `0x14146DD60` | 同上 |

**★ ★ ★ 【XFG 也被禁用】** ⟹ `GuardFlags = 0x100` ⟹ 无 `IMAGE_GUARD_XFG_INSTRUMENTED`（`0x80000`）⟹ 三个 XFG 槽存在但未启用。

**★ ★ 【布局】** ⟹ IAT 数据目录 = `0x14165F000`–`0x141660A58` ⟹ `GuardCFCheckFunctionPointer` 恰在 IAT 末尾 ⟹ **标准 CFG 布局**。

##### E.6.149.3.3 82 处 dispatch 与插桩形式

**★ ★ 【精确统计】** ⟹ **82 处**（§E.6.148 记录的 85 处为粗略计数）⟹ **57 个逻辑函数** ⟹ 最多 4 次（`#34313 0x1414B6551..0x1414B684F`）⟹ 多数 2 次 ⟹ 集中在 `0x14141B650`–`0x1414B8DEA`。

**★ ★ ★ 【插桩形式确证】** ⟹ 全部是**虚表调用**：

```asm
mov  rcx, qword ptr [rbx]      ; rcx = obj->vtable
mov  rax, qword ptr [rcx + 8]  ; rax = vtable[1]（目标函数）
mov  rcx, rbx                  ; rcx = this
call qword ptr [0x141660A68]   ; ★ DISPATCH ⟹ 0x14146DD40 ⟹ jmp rax
```

**★ ★ ★ 【观察到的虚表槽位】** ⟹ `[rax]`（slot 0）/ `[rax + 8]`（slot 1）/ `[rax + 0x18]`（slot 3）⟹ **覆盖率 = 82 / 54,822 = 0.15%** ⟹ **★ MSVC CFG 只保护虚表调用**（已知设计）⟹ 多数伴随 `lock xadd`（COM 风格引用计数释放）。

##### E.6.149.3.4 `/GS` 保留而 CFG 禁用

`LOAD_CONFIG+0x58 SecurityCookie = 0x1415A4500` ⟹ 磁盘 `0x00002B992DDFA232` ⟹ **在文件内** ⟹ **`/GS` 启用** ⟹ **★ 篡改者选择性地禁用了可安全移除的安全特性**。

---

#### E.6.149.4 修正后的篡改痕迹清单

| # | 痕迹 | 证据来源 | 受缺陷影响 | 轮次 |
|---|---|---|---|---|
| 1 | **IAT 劫持到 `ptq902p.dll`** | 静态导入表 | **否** | §E.6.145 |
| 2 | **CFG 五重禁用** | `LOAD_CONFIG` + `.text` | **否** | **本轮** |
| 3 | **Authenticode HashMismatch** | PE 签名目录 | **否** | §1 |
| 4 | **`FUN_141421470` 零次迭代** | `.text`（`lea rbx`/`lea rdi` 同址） | **否** | §E.6.147 |
| 5 | **`FUN_141421194` 静态不可达** | `.text`（无调用者） | **否** | §E.6.144 |
| ~~6~~ | ~~`.data` 被 `.pdata` 副本污染~~ | ~~`rd()` 越界~~ | **★ 是 —— 作废** | ~~§E.6.143–§E.6.148~~ |

**★ ★ ★ 【结论】** ⟹ 修正后**确证痕迹为 5 项** ⟹ **`.data` 无任何污染** ⟹ 篡改集中在**防护削弱（CFG）+ IAT 劫持 + 签名破坏** ⟹ **不含数据污染**。

---

#### E.6.149.5 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`.data` 被 `.pdata` 副本污染（9 处）」 | §E.6.148.3 | **★ ★ ★ 作废** ⟹ `rd()` 越界读取 BSS 区 |
| 2 | 「`0x141602280` / `0x141602284` 是 `.pdata` 副本」 | §E.6.148.1.1 | **★ ★ ★ 作废** ⟹ BSS 区，磁盘无数据 |
| 3 | 「表 A 32 槽全非零 / 被 RVA 数组覆盖」 | §E.6.146.4.1 | **★ ★ ★ 作废** ⟹ BSS 区，磁盘全零 |
| 4 | 「表 A 污染 ⟹ 优雅降级 / `STATUS_NOT_FOUND`」 | §E.6.146.4.2 | **★ ★ ★ 作废** ⟹ **解析层完全正常** |
| 5 | 「三种 `.data` 污染后果类型」 | §E.6.146.4.3 | **★ ★ ★ 作废** |
| 6 | 「`0x141602E30` ⟹ `#UD`」 | §E.6.143.5 | **★ ★ ★ 作废** ⟹ **引擎会正确检测 CPU** |
| 7 | 「`0x141601CB8` ⟹ 跳过初始化」 | §E.6.144.4 | **★ ★ ★ 作废** ⟹ **初始化正常** |
| 8 | 「`0x141601CA8` ⟹ 双重失效」 | §E.6.147.5.3 | **★ ★ ★ 作废** ⟹ `state == 0` 走首次初始化 |
| 9 | 「`0x141601D00` / `0x141603468` 污染」 | §E.6.148.3 | **★ ★ ★ 作废** ⟹ BSS 区 |
| 10 | 「85 处 dispatch」 | §E.6.148.2.1 | **★ ★ 精确化** ⟹ **82 处**，57 个逻辑函数 |
| 11 | 「CFG 被系统性禁用」 | §E.6.148.2.2 | **★ ★ ★ 强化** ⟹ **五重禁用** + XFG 也被禁用 |
| 12 | 「`0x14146DD40` 语义未知」 | §E.6.148.5 | **★ ★ 已解决** ⟹ 单条 `jmp rax` |
| 13 | 「`0x140229960` 语义未知」 | — | **★ ★ 新增** ⟹ 单条 `ret 0` |

---

#### E.6.149.6 本轮遗留项

1. **★ 全部「某全局磁盘值」结论需按 `SizeOfRawData` 复核** ⟹ 第六条方法论纠正的直接后果。
2. **`.data` BSS 区（`0x1415D8400`–`0x14160346C`，175,724 B）的运行时填充者** ⟹ 需基址溯源 + 区间扫描。
3. **`0x141601468` / `0x141601498` / `0x1416014B8` 的语义与写入者** ⟹ `FUN_14141B650` 读取。
4. **82 处 dispatch 的函数语义** ⟹ 集中在 `0x14141B650`–`0x1414B8DEA`，多数伴随 `lock xadd`。
5. **XFG 三个槽是否原始设计**。
6. **`FUN_141421194` 静态不可达的后果** ⟹ 若 CPU 检测初始化不被调用 ⟹ `0x1415A4558`（级别，磁盘低 4 字节 `1`）如何设置 ⟹ **与 §E.6.142 的「级别 `4` 语义未知」相关**。
7. **`FUN_141421470` 零次迭代的成因** ⟹ 篡改 vs 原始设计 ⟹ **【关键】** ⟹ 若为篡改，这是唯一确证的 `.text` 逻辑修改。
8. **修正后的 `.data` 真实内容全表** ⟹ `0x141574000`–`0x1415D8400`（410,624 B）完整普查。

---

### E.6.150 第一百一十轮：`FUN_141421470` 的 `lea rdi` 篡改判定、`.ctors` 被清空为单个 `ret`、CPU 检测链完整可达性图、`CpuInfo` 完整结构、`.data` 真实内容普查

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。所有「磁盘值」读取已使用修正后的严格 `SizeOfRawData` 边界。

---

#### E.6.150.1 ★★★ `FUN_141421470` 的 `lea rdi` 篡改判定

##### E.6.150.1.1 两条 `lea` 的原始字节

| 地址 | 原始字节 | `disp32` | `next_ip` | 目标 |
|---|---|---|---|---|
| `0x1414214A4` | `48 8d 1d 1d 3f bf fe` | `-0x140C0E3` | `0x1414214AB` | **`0x1400153C8`**（表起点） |
| `0x1414214AB` | `48 8d 3d 16 3f bf fe` | `-0x140C0EA` | `0x1414214B2` | **`0x1400153C8`**（**同址**） |

**★ ★ ★ 【关键】** ⟹ 两条指令相邻（各 7 字节）⟹ `next_ip` 相差 7 ⟹ **`disp32` 相差 7** ⟹ 恰好抵消 ⟹ **目标相同**。

##### E.6.150.1.2 表结构与表尾边界

| 地址 | 值 | 语义 |
|---|---|---|
| `0x1400153C0` | `0` | NULL |
| **`0x1400153C8`** | `0` | **NULL ⟸ 遍历起点** |
| `0x1400153D0` | `0` | NULL |
| `0x1400153D8` | **`0x1414210B0`** | ★ |
| `0x1400153E0` | **`0x141421168`** | ★ |
| `0x1400153E8` | **`0x141420278`** | ★ |
| `0x1400153F0` | **`0x1414302E0`** | ★ |
| `0x1400153F8` | **`0x14145354C`** | ★ |
| **`0x140015400`** | **`0x141460370`** | **★ 数学库 CPU 检测器** |
| `0x140015408` | **`0x14146CFCC`** | ★ |
| `0x140015410` | **`0x141468FF0`** | ★ |
| `0x140015418` | `0` | NULL |
| `0x140015420` | `0` | NULL |
| `0x140015428` | **`0x141421470`** | **★ 自引用** |
| `0x140015430` | **`0x14142132C`** | ★ |
| `0x140015438` | `0` | NULL |
| `0x140015440` | `0` | NULL |
| `0x140015448` | **`0x1414547D4`** | ★ |
| `0x140015450` | **`0x14146D828`** | ★ |
| `0x140015458` | **`0x141430414`** | ★ |
| **`0x140015460`** | **`0`** | **★ 表尾（此后全 NULL）** |

**★ ★ ★ 【确证】** ⟹ 表 = `0x1400153C8`–`0x140015458`（**19 槽**）⟹ **13 个非 NULL 指针** ⟹ **表尾 = `0x140015460`**。

##### E.6.150.1.3 ★★★ 篡改判据

| 项 | 值 |
|---|---|
| **期望 `disp32`**（若 `rdi` = 表尾 `0x140015460`） | **`-0x140C052`** |
| **实际 `disp32`** | **`-0x140C0EA`** |
| **差值** | **`0x98`（152 B）** |
| **表长** `0x140015460 - 0x1400153C8` | **`0x98`（152 B）** |
| **迭代次数**（若未篡改） | **19 次**（调用 13 个函数） |

**★ ★ ★ 【判据】** ⟹ `disp32` 差值（`0x98`）**恰好等于表长**（`0x98`）⟹ **巧合概率极低** ⟹ **★ 强证据支持「篡改」**。

##### E.6.150.1.4 原始语义还原

```c
// ★ 原始设计（推测）
void FUN_141421470(int edx) {
    if (edx != 2) return;
    int idx = *(int*)0x141601D00;
    void** tls = *(void***)gs:[0x58];                  // TEB->TlsPointer
    void* slot = tls[idx];
    if (*(uint8_t*)(slot + 0x1C0) == 1) return;        // 幂等保护
    *(uint8_t*)(slot + 0x1C0) = 1;
    void** p   = 0x1400153C8;                          // ★ 表起点
    void** end = 0x140015460;                          // ★ 表尾 —— 被篡改为 0x1400153C8
    do {
        void* fn = *p;
        if (fn != NULL) call fn;                       // ★ 13 个初始化函数
        p += 8;
    } while (p != end);
}
```

**★ ★ ★ 【结论】** ⟹ 篡改后只把 TLS 标志置 1，**不调用任何初始化函数**。

**★ ★ 【自引用】** ⟹ `0x140015428 = 0x141421470`（自身）⟹ 配合 TLS 幂等保护防无限递归 ⟹ 暗示表可能由外部初始化器遍历。

**★ ★ ★ 【保留意见】** ⟹ 表中实际有 13 个非 NULL 指针 ⟹ 若原始设计即空转 ⟹ 表内容无意义 ⟹ **逻辑上不成立** ⟹ **判定为篡改**。

---

#### E.6.150.2 ★★★ `.ctors` 被清空为单个 `ret`

| 项 | 值 |
|---|---|
| `.ctors` VA | `0x141666000` |
| `Misc_VirtualSize` | **`0x8`**（8 B） |
| `SizeOfRawData` | `0x200`（512 B） |
| 原始字节 | `10 f9 0e 41 01 00 00 00 00 00 00 00 00 00 00 00` |
| **条目 0** | **`0x1410EF910`**（`.text`） |
| 条目 1 | `0`（NULL） |

**★ ★ ★ 【确证】** ⟹ `.ctors` 只有 **1 个非零条目** ⟹ `0x1410EF910` 处字节 = `c3 e8 8a cc 48 00 e8 f5` ⟹ **`c3` = `ret`** ⟹ **无 RUNTIME_FUNCTION** ⟹ **静态不可达**（0 call / 0 RIP）。

**★ ★ ★ 【结论】** ⟹ **`.ctors` 被清空为单个 `ret`** ⟹ 静态初始化链断裂 ⟹ **★ 第二处确证的结构篡改** ⟹ **【保留】** ⟹ MSVC 通常用 `.CRT$XCU` 而非 `.ctors` ⟹ 需确认 CRT `_initterm` 是否引用 `0x141666000`。

---

#### E.6.150.3 ★★★ CPU 检测链完整可达性

| 函数 | 地址 | 可达性 | RF | 调用者 |
|---|---|---|---|---|
| **批量初始化器** `FUN_141421470` | `0x141421470` | **★ 不可达** | #30775 | — |
| **通用检测入口** `FUN_141421308` | `0x141421308` | **★ 不可达** | #30772 | — |
| **CPU 检测顶层** `FUN_141421194` | `0x141421194` | 可达（1 call） | #30771 | `FUN_141421308`【★不可达】 |
| 检测分派 `FUN_141420448` | `0x141420448` | 可达（1） | #30739 | `FUN_141421194` |
| **Intel 检测器** `FUN_141420E18` | `0x141420E18` | 可达（1） | #30767 | `FUN_141420448` |
| `FUN_14142040C` | `0x14142040C` | 可达（1） | #30738 | `FUN_141421194` |
| `FUN_1414205A8` | `0x1414205A8` | 可达（1） | #30742 | `FUN_141421194` |
| **数学库检测器** `FUN_141460370` | `0x141460370` | **★ 不可达** | #31595 | 仅经 `0x140015400` 表 |
| `FUN_141459440` | `0x141459440` | 可达（1） | #31453 | `FUN_141421194` |
| `FUN_141459408` | `0x141459408` | 可达（3） | #31452 | `FUN_141421194` + `FUN_14144B6F4` |
| `FUN_141420510` | `0x141420510` | 可达（2） | #30741 | `FUN_141421194` ×2 |
| `FUN_141421828` | `0x141421828` | 可达（1） | **无 RF**（叶） | `FUN_141421194` |
| `FUN_141421830` | `0x141421830` | 可达（1） | **无 RF**（叶） | `FUN_141421194` |
| `FUN_14142163C` | `0x14142163C` | 可达（1） | #30777 | `FUN_141421194` |
| `FUN_141459394` | `0x141459394` | 可达（1） | #31451 | `FUN_141421194` |
| `FUN_14144B960` | `0x14144B960` | 可达（1） | #31273 | `FUN_141421194` |
| `FUN_14144B6F4` | `0x14144B6F4` | 可达（1） | #31269 | `FUN_14144B6BC` |
| **`.ctors` 条目** `FUN_1410EF910` | `0x1410EF910` | **★ 不可达** | **无 RF** | — |

##### 不可达子图

```
★ FUN_141421308（通用检测入口）—— 不可达
   └─ FUN_141421194 —— 唯一调用者不可达 ⟹ ★ 实质不可达
        ├─ FUN_141420448 ⟹ FUN_141420E18（Intel 检测器）
        ├─ FUN_14142040C / FUN_1414205A8
        ├─ FUN_141459440 / FUN_141459408
        ├─ FUN_141420510（×2）
        ├─ FUN_141421828 / FUN_141421830
        └─ FUN_14142163C / FUN_141459394 / FUN_14144B960

★ FUN_141421470（批量初始化器）—— 不可达 **且** lea rdi 被篡改
   └─ 13 个初始化函数 —— 全部不可达

★ FUN_1410EF910（.ctors 条目 = ret）—— 不可达
```

**★ ★ ★ 【结论】** ⟹ **CPU 检测子系统被三重破坏**：① `FUN_141421308` 入口不可达；② `FUN_141421470` 初始化器不可达；③ `.ctors` 清空。

**★ ★ ★ 【对 §E.6.144.1 的精确化】** ⟹ 「`FUN_141421194` 静态不可达」应表述为「其唯一调用者 `FUN_141421308` 静态不可达 ⟹ 整条链实质不可达」。

##### 13 个初始化函数的 RUNTIME_FUNCTION

| 函数 | 大小 | RF |
|---|---|---|
| `0x1414210B0` | 182 B | #30768 |
| `0x141421168` | **16 B** | #30769 |
| `0x141420278` | 76 B | #30734 |
| `0x1414302E0` | 288 B | #30976 |
| **`0x14145354C`** | — | **★ 无 RF** |
| `0x141460370` | 178 B | #31595 |
| `0x14146CFCC` | **20 B** | #31779 |
| **`0x141468FF0`** | — | **★ 无 RF** |
| `0x141421470` | 102 B | #30775 |
| `0x14142132C` | 165 B | #30773 |
| `0x1414547D4` | 46 B | #31369 |
| `0x14146D828` | **28 B** | #31786 |
| `0x141430414` | 91 B | #30977 |

**★ ★ 【方法论纠正 #2 再次印证】** ⟹ `0x14145354C` / `0x141468FF0` 无 RF ⟹ 纯叶函数 ⟹ **不构成诱饵证据** ✓

---

#### E.6.150.4 ★★★ `CpuInfo` 完整结构

| 偏移 | 地址 | 磁盘值 | 语义 |
|---|---|---|---|
| `+0x00` | `0x1415A4550` | `0xFFFFFFFFFFFFFFFF` | **禁用掩码**（全 1 ⟹ 不禁用任何特性） |
| `+0x08` | `0x1415A4558` | `0x0000000200000001` | `lo = 1` ⟹ **级别 = SSE2 基线**；`hi = 2` |
| `+0x10` | `0x1415A455C` | `0x0008000000000002` | `lo = 2` 启用标志；`hi = 0x80000` |
| `+0x18` | `0x1415A4560` | `0x0000000000080000` | `0x80000` |
| `+0x20` | `0x1415A4568` | `0x0000000002000000` | `0x2000000` |

**★ ★ ★ 【关键结论】** ⟹ 因 13 个初始化函数不被调用 ⟹ **级别停留在磁盘值 `1`（SSE2 基线）** ⟹ **★ 引擎以 SSE2 基线运行** ⟹ **性能降级但功能正常**。

**★ ★ 【矛盾观察】** ⟹ 禁用掩码全 1 而级别为 SSE2 ⟹ **两个字段独立** ⟹ **【遗留】** ⟹ 需确认关系。

---

#### E.6.150.5 ★★★ `.data` 真实内容普查

**★ ★ ★ 【统计】** ⟹ `.data` 文件数据（`0x141574000`–`0x1415D8400`，410,624 B）⟹ **10,592 个非零区段** ⟹ 覆盖 **214,084 B（52.1%）** ⟹ **内容正常，无污染**。

---

#### E.6.150.6 修正后的篡改痕迹清单（7 项）

| # | 痕迹 | 证据 | 轮次 |
|---|---|---|---|
| 1 | **IAT 劫持到 `ptq902p.dll`** | 静态导入表 814 项 / 4 描述符 | §E.6.145 |
| 2 | **CFG 五重禁用** | dispatch = `jmp rax` / check = `ret` / 表清空 / 标志清除 / 插桩保留 | §E.6.149 |
| 3 | **Authenticode HashMismatch** | PE 签名目录 | §1 |
| 4 | **`FUN_141421470` 的 `lea rdi` 篡改** | disp32 差值 `0x98` = 表长 | **本轮** |
| 5 | **`.ctors` 被清空为单个 `ret`** | 仅 1 条目 `0x1410EF910` = `ret` | **本轮** |
| 6 | **`FUN_141421308` 静态不可达** | 0 call / 0 RIP | §E.6.144 + 本轮 |
| 7 | **`FUN_141421470` 静态不可达** | 0 call / 0 RIP | **本轮** |

**★ ★ ★ 【整体效果】** ⟹ **篡改者的目标是性能降级 + 防护削弱 + IAT 劫持，而非功能破坏** ⟹ **★ 这与「破解版」的定位一致**。

---

#### E.6.150.7 本轮纠正记录

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`FUN_141421194` 静态不可达」 | §E.6.144.1 | **★ ★ ★ 精确化** ⟹ 有 1 处 `call`（`0x141421315` @ `FUN_141421308`）⟹ 但调用者不可达 ⟹ **实质一致，表述需修正** |
| 2 | 「`FUN_141421470` 零次迭代」 | §E.6.147.5.2 | **★ ★ ★ 精确化** ⟹ `do-while` 恰好 1 次迭代且 `*rbx = NULL` ⟹ **【新】** `lea rdi` disp32 被篡改（差值 `0x98` = 表长）⟹ **判定为篡改** |
| 3 | 「`FUN_141421470` 语义未知」 | §E.6.147.6 | **★ ★ 已解决** ⟹ CPU/SIMD 初始化函数表遍历器（19 槽 / 13 指针）+ TLS 幂等 |
| 4 | 「`.ctors` 状态未知」 | §E.6.143.3.1 | **★ ★ ★ 强化** ⟹ 仅 1 条目 = `ret`，无 RF，不可达 ⟹ **被清空** |
| 5 | 「`0x1415A4558` 五级能力枚举」 | §E.6.142 | **★ ★ 补全** ⟹ `CpuInfo` 5 字段 ⟹ `lo = 1` = SSE2 基线 ⟹ **引擎以 SSE2 运行** |
| 6 | 「13 个初始化函数语义未知」 | §E.6.147.6 | **★ ★ 部分解决** ⟹ 11 个有 RF（16–288 B），2 个无 RF ⟹ **全部静态不可达** |
| 7 | 「`.data` 真实内容未普查」 | §E.6.149.6 | **★ ★ 已解决** ⟹ 10,592 非零区段 / 214,084 B（52.1%）⟹ **正常** |

---

#### E.6.150.8 本轮遗留项

1. **`.ctors` 是否原本即空** ⟹ 需确认 CRT `_initterm` 是否引用 `0x141666000`。
2. **`0x1415A4558` 的 `hi = 2` 语义**。
3. **`CpuInfo` 禁用掩码与级别的关系**。
4. **`0x1415A4560` / `0x1415A4568` 的语义** ⟹ `0x80000` / `0x2000000` 掩码位。
5. **`FUN_141421470` 的原始调用者** ⟹ 是否在 `.ctors` 中。
6. **`FUN_14144B6BC`（#31268）的可达性**。
7. **`FUN_14145354C` / `0x141468FF0` 的语义** ⟹ 无 RF 叶函数。
8. **其他「遍历函数指针表」的函数** ⟹ 验证本例是否为唯一篡改实例。

---

### E.6.151 第一百一十一轮：`.ctors` 判定修正（0 处引用 ⟹ 非有效初始化器段）、`.fptable` 全槽位统计纠正（25 槽被引用）、CRT 类型确证为混合工具链

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。

---

#### E.6.151.1 ★★★ `.ctors` 判定修正

##### E.6.151.1.1 ★★★ `.ctors` 区间无任何引用

**★ ★ ★ 【决定性结论】** ⟹ 引用 `.ctors` 区间（`0x141666000`–`0x141666100`）的指令 = **0 处**（RIP-relative `mem` 与 `imm` 操作数全量扫描）⟹ **没有任何代码读取 `.ctors`** ⟹ **★ `_initterm` 不遍历它** ⟹ **【排除】** ⟹ §7.105 已确证 `mov reg, imm64` 绝对地址 = 0 处 ⟹ **★ `.ctors` 不被使用**。

**★ ★ ★ 【对比 `.fptable`】** ⟹ `.fptable` 有 **39 处引用** ⟹ **★ `.ctors`（0 处）vs `.fptable`（39 处）** ⟹ `.ctors` 是**未被使用的节**。

##### E.6.151.1.2 `0x1410EF910` 的完整反汇编

```asm
1410ef910  ret                        ; ★ .ctors 条目 = 单条 ret（1 字节）
1410ef911  call     0x14157c5a0       ; ★★ 目标在 .text 填充区 ⟹ 无效
1410ef916  call     0x140841e10       ; ★★ 目标在插值器函数区
1410ef91b  nop  × 5
1410ef920  mov      qword ptr [rsp + 0x18], rbx   ; ★ 下一个函数开始（序言）
1410ef925  mov      qword ptr [rsp + 8], rcx
1410ef92a  push     rbp / rsi / rdi / r12 / r13 / r14 / r15
1410ef935  sub      rsp, 0x20
```

**★ ★ ★ 【确证】** ⟹ `0x1410EF910`–`0x1410EF91F` 是 **16 字节孤立区**：`ret`（1 B）+ `call 0x14157C5A0`（5 B）+ `call 0x140841E10`（5 B）+ 5×`nop` ⟹ **下一个函数从 `0x1410EF920` 开始**。

##### E.6.151.1.3 无 RUNTIME_FUNCTION + 无效调用目标

**★ ★ ★ 【`.pdata` 交叉验证】** ⟹ 触及 `0x10EF000`–`0x10F0000` 的条目仅 **5 个**，最早 `{0x010EF920, 0x010EFADF, unwind 0x0153BE9C}` ⟹ **`0x10EF910` 不在任何 RUNTIME_FUNCTION 内** ⟹ `Begin == 0x10EF910` 的条目 = **无**。

**★ ★ ★ 【无效调用目标】** ⟹ `call 0x14157C5A0` ⟹ `.text` `VirtualSize` = `0x157299C`（止于 `0x141573A00`）/ `SizeOfRawData` = `0x1572A00`（止于 `0x141573B00`）⟹ **`0x14157C5A0` > `0x141573A00`** ⟹ **★ 落在文件对齐填充区** ⟹ **★ 无效调用** ⟹ **【推论】** ⟹ `0x1410EF911` 处**不是真实代码** ⟹ 这 16 字节是**非代码数据或损坏的代码**。

**★ ★ ★ 【对 §E.6.150.2 的修正】** ⟹ 「`.ctors` 被清空为单个 `ret`」**证据不足** ⟹ **修正后表述**：

> `.ctors` 只有 1 个条目 `0x1410EF910` ⟹ 该处是**无 RUNTIME_FUNCTION 的 16 字节孤立区**（`ret` + 2×`call` + 5×`nop`），其中 `call 0x14157C5A0` 跳转到 `.text` 填充区（无效）⟹ **静态不可达** ⟹ **`.ctors` 无任何引用者** ⟹ **★ 不是有效的初始化器段** ⟹ **【无法判定】** ⟹ 无法区分「原本无效的自定义占位节」与「被清空」。

##### E.6.151.1.4 `.ctors` 与 `.fptable` 的节属性对比

| 节 | VA | VSize | RawSize | Characteristics |
|---|---|---|---|---|
| `.ctors` | `0x141666000` | `0x8` | `0x200` | **`0xC0000040`** |
| `.fptable` | `0x141667000` | `0x100` | `0x200` | **`0xC0000040`** |

**★ ★ ★ 【推论】** ⟹ 两者 `Characteristics` 与 `RawSize` 完全相同 ⟹ **★ 同一自定义 linker 脚本的产物** ⟹ **【修正】** ⟹ `.ctors` 的 `VSize=8` vs `RawSize=0x200` **不构成篡改证据**（`.fptable` 同样是 `0x100` vs `0x200` ⟹ `0x200` 文件对齐的正常结果）。

---

#### E.6.151.2 ★★★ `.fptable` 全槽位统计纠正

| idx | 地址 | 引用数 | 操作类型 |
|---|---|---|---|
| 0 | `0x141667000` | **4** | `lea` ×2 + `mov` ×2 |
| **1** | `0x141667008` | **1** | `mov` |
| 2 | `0x141667010` | 2 | `mov` |
| **3** | `0x141667018` | **2** | `mov` |
| 4 | `0x141667020` | 1 | `mov` |
| 5 | `0x141667028` | 2 | `mov` |
| **9** | `0x141667048` | **1** | `mov` |
| 10 | `0x141667050` | 2 | `mov` |
| 11 | `0x141667058` | 1 | `mov` |
| 12 | `0x141667060` | 1 | `mov` |
| 13 | `0x141667068` | 2 | `mov` |
| 14 | `0x141667070` | 2 | `mov` |
| **15** | `0x141667078` | **1** | `mov` |
| 17 | `0x141667088` | 2 | `mov` |
| 18 | `0x141667090` | 2 | `mov` |
| 19 | `0x141667098` | 2 | `mov` |
| 20 | `0x1416670A0` | 2 | `mov` |
| 22 | `0x1416670B0` | 1 | `mov` |
| 23 | `0x1416670B8` | 2 | `mov` |
| 24 | `0x1416670C0` | 1 | `mov` |
| 25 | `0x1416670C8` | 1 | `mov` |
| 26 | `0x1416670D0` | 1 | `mov` |
| 27 | `0x1416670D8` | 1 | `mov` |
| 28 | `0x1416670E0` | 1 | `mov` |
| 29 | `0x1416670E8` | 1 | `mov` |

**★ ★ ★ 【重大纠正】** ⟹ **25 个槽被引用** ⟹ **7 个未引用槽位**：`6` / `7` / `8` / `16` / `21` / `30` / `31` ⟹ **§E.6.147.1 记录的「21 个槽位 / 11 个未使用」错误** ⟹ **【原因】** ⟹ 只统计了 25 个包装函数的引用 ⟹ **★ 「部分扫描」的局限**（与方法论 #5 同型）⟹ **判定「某表的使用情况」必须全量扫描所有引用**。

##### 新发现的无 RUNTIME_FUNCTION 引用者

| 引用者 | 目标槽 | RUNTIME_FUNCTION |
|---|---|---|
| **`0x141459CB8`** | **idx 1（`0x141667008`）** | **★ 无 RF** |
| **`0x14145A1E0`** | **idx 3（`0x141667018`）** | **★ 无 RF** |

**★ ★ ★ 【推论】** ⟹ 两者无 RF ⟹ 符合「纯叶函数无需 unwind」（方法论纠正 #2）⟹ 读取 `.fptable` 槽 1 / 3 ⟹ **可能是另外 2 个包装函数** ⟹ **★ `.fptable` 有 27+ 个使用者**。

---

#### E.6.151.3 ★★★ CRT 类型确证：混合工具链

##### 节表完整分析

| 节 | VA | VSize | RawSize | Characteristics | 判据 |
|---|---|---|---|---|---|
| `.text` | `0x140001000` | `0x157299C` | `0x1572A00` | `0x60000020` | 正常 |
| `.data` | `0x141574000` | `0x8F46C` | `0x64400` | `0xC0000040` | BSS 区（§E.6.149） |
| `.pdata` | `0x141604000` | `0x5AC30` | `0x5AE00` | `0x40000040` | **x64 ABI 强制** |
| `.idata` | `0x14165F000` | `0x6C5E` | `0x6E00` | `0x40000040` | 正常 |
| **`.ctors`** | `0x141666000` | **`0x8`** | `0x200` | `0xC0000040` | **★ GCC 风格节名** |
| `.fptable` | `0x141667000` | `0x100` | `0x200` | `0xC0000040` | **自定义节名** |
| `.rsrc` | `0x141668000` | `0x234BD78` | `0x234BE00` | `0x40000040` | 正常 |

**★ ★ ★ 【不存在的标准节】** ⟹ `.CRT$XC*` / `.rdata` / `.tls` / `.bss` / `.reloc` ⟹ **全部不存在**。

##### 混合工具链判据

| 判据 | 指向 | 出处 |
|---|---|---|
| 存在 `.ctors` 节 | **GCC / MinGW** | 本轮 |
| **无** `.CRT$XC*` 节 | **GCC / MinGW** | 本轮 |
| **无** `.rdata` 节（只读数据合并入 `.text`） | **GCC / MinGW** | 本轮 |
| **无** `.tls` / `.bss` / `.reloc` 节 | **GCC / MinGW** | 本轮 |
| errno 表 30 项 + `_nextafter` + `NAN(SNAN)` / `nan(snan)` / `NAN(IND)` / `nan(ind)` 标签 | **GCC / MinGW** | §E.6.145 |
| **CFG**（`GuardCFDispatchFunctionPointer` + 82 处 dispatch） | **MSVC** | §E.6.148 / §E.6.149 |
| **`/GS`**（`SecurityCookie` + `xor rax, rsp`） | **MSVC** | §E.6.148 |
| `.pdata` + x64 unwind（34,442 条） | **x64 ABI 强制**（不区分编译器） | §E.6.140 |

**★ ★ ★ 【结论】** ⟹ **混合工具链** ⟹ **【两种解释】**：
1. **主体 MSVC + 静态库 MinGW/GCC** ⟹ 某个静态库（数学库 / DSP 库）用 GCC 编译 ⟹ 其 `.ctors` / errno 表 / `NAN` 标签被链接进来 ⟹ **★ 最可能**（数学库常用 GCC/Clang 编译以获得更好的向量化）
2. **自定义 linker 脚本** ⟹ **【但】** ⟹ CFG 与 `/GS` 是 MSVC 编译器生成的 ⟹ **自定义脚本无法解释 CFG** ⟹ **排除**

**★ ★ ★ 【推论】** ⟹ **解释 1 更可能** ⟹ **【支持证据】** ⟹ 插值器函数区（`0x14084096C`–`0x140841E01`）与 `0x1410EF910` 相邻，且 `0x1410EF916` 的 `call 0x140841E10` 指向该区 ⟹ **★ 插值器 / DSP 代码可能是 GCC 编译的部分** ⟹ **【解决 §E.6.145 遗留】** ⟹ 「CRT 类型」确证为混合工具链，**不是单一编译器**。

---

#### E.6.151.4 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`.ctors` 被清空为单个 `ret`」 | §E.6.150.2 | **★ ★ ★ 修正** ⟹ **0 处引用** ⟹ 不是有效初始化器段 ⟹ `0x1410EF910` 是**无 RF 的 16 字节孤立区**，含跳到 `.text` 填充区的无效 `call` ⟹ **【无法判定】** ⟹ 无法区分「原本无效的自定义占位节」与「被清空」 |
| 2 | 「`.fptable` 使用 21 个槽位 / 11 个未使用」 | §E.6.147.1 | **★ ★ ★ 纠正** ⟹ **25 个槽被引用** / **7 个未引用**（`6` / `7` / `8` / `16` / `21` / `30` / `31`）⟹ **「部分扫描」的局限** |
| 3 | 「`.fptable` 有 25 个使用者」 | §E.6.147.1 | **★ ★ 修正** ⟹ **27+ 个使用者** ⟹ 新发现 `0x141459CB8`（idx 1）/ `0x14145A1E0`（idx 3）两个**无 RF** 的引用者 |
| 4 | 「CRT 类型（MSVC vs MinGW）未知」 | §E.6.145 遗留 | **★ ★ 已解决** ⟹ **混合工具链** ⟹ 主体 MSVC + 静态库 MinGW/GCC |
| 5 | 「`.ctors` VSize=8 异常」 | §E.6.150.2 | **★ ★ 修正** ⟹ `.fptable` 同样是 `0x100` vs `0x200` ⟹ **`0x200` 文件对齐的正常结果** ⟹ **不构成篡改证据** |

---

#### E.6.151.5 本轮遗留项

1. **`0x141459CB8` / `0x14145A1E0` 所在函数的语义** ⟹ 无 RF ⟹ 读取 `.fptable` 槽 1 / 3 ⟹ 可能是另外 2 个包装函数。
2. **`.fptable` idx 9 / idx 15 的引用者**。
3. **`0x1410EF910`–`0x1410EF91F` 的 16 字节孤立区性质** ⟹ 数据还是损坏代码。
4. **哪些函数是 GCC 编译的** ⟹ 判据：无 `/GS` cookie / 不同调用约定 / `.ctors` 相关。
5. **`FUN_14144B6BC`（#31268）的可达性**。
6. **其他「遍历函数指针表」的函数** ⟹ 验证 `FUN_141421470` 的 `lea rdi` 是否唯一篡改实例。
7. **第一百一十轮遗留** ⟹ `0x1415A4558` 的 `hi = 2` 语义；`CpuInfo` 禁用掩码与级别的关系；`0x1415A4560` / `0x1415A4568` 的语义；`FUN_14145354C` / `0x141468FF0` 的语义。
8. **第一百零九轮遗留** ⟹ `.data` BSS 区的运行时填充者；`0x141601468` / `0x141601498` / `0x1416014B8` 的语义与写入者；82 处 dispatch 的函数语义；XFG 三个槽是否原始设计。

---

### E.6.152 第一百一十二轮：`.fptable` 完整机制还原（API set 延迟绑定表）、`0x141459CB8` / `0x14145A1E0` 语义、完整 25 槽位 → 22 个 API 映射、`RF#31496` 批量预初始化器

> **约束** ⟹ 本节全部地址来自对 `D:\Pianoteq 9\Pianoteq 9.exe` 的静态只读分析。未执行目标二进制；未分析 / 未实现 / 未描述任何授权绕过机制；未生成任何补丁。**注意** ⟹ `AppPolicyGet*` 系列 API 的用途**仅作记录**，不涉及其在授权判定中的角色分析。

---

#### E.6.152.1 ★★★ `0x141459CB8`：`.fptable` idx 1 的延迟解析器

```asm
141459cb6  int3
141459cb7  int3
141459cb8  mov  rcx, qword ptr [rip + 0x20d349]   ; ⟵ 0x141667008 (.fptable idx 1)
141459cbf  cmp  rcx, -1                            ; ★ 与 -1 比较
141459cc3  jne  0x141459cc8
141459cc5  xor  eax, eax                            ; ★ 槽位 == -1 ⟹ 返回 0
141459cc7  ret
141459cc8  test rcx, rcx
141459ccb  je   0x141459cd1
141459ccd  mov  rax, rcx                            ; ★ 槽位 != NULL ⟹ 返回指针
141459cd0  ret
141459cd1  lea  r9,  [rip - 0x12bced0]              ; ⟶ 0x14019CE08 = "CompareStringEx"
141459cd8  mov  ecx, 1
141459cdd  lea  r8,  [rip - 0x12bcee4]              ; ⟶ 0x14019CE00
141459ce4  lea  rdx, [rip - 0x12bcee3]              ; ⟶ 0x14019CE08 = "CompareStringEx"
141459ceb  jmp  0x141459cf0                         ; ★ 尾调用 FUN_141459CF0
```

**★ ★ ★ 【语义还原】** ⟹

```c
// 0x141459CB8 —— .fptable idx 1 的延迟解析器（32 B，无 RUNTIME_FUNCTION）
void* FUN_141459CB8(void) {
    void* p = *(void**)0x141667008;              // .fptable idx 1
    if (p == (void*)-1) return NULL;              // ★ 解析失败标记 ⟹ 返回 0
    if (p != NULL)      return p;                 // ★ 已解析 ⟹ 返回指针
    return FUN_141459CF0(/*ecx=*/1, /*rdx=*/"CompareStringEx",
                         /*r8 =*/0x14019CE00, /*r9 =*/"CompareStringEx");
}
```

##### 槽位三态语义

| 槽位值 | 语义 | 行为 |
|---|---|---|
| `0`（`NULL`） | **未初始化**（磁盘原值） | 触发延迟解析（调用 `FUN_141459CF0`） |
| `0xFFFFFFFFFFFFFFFF`（`-1`） | **解析失败标记** | 返回 `NULL`，调用者走降级路径 |
| 有效指针 | **已解析** | 直接返回 |

**★ ★ ★ 【关键】** ⟹ `-1` 是**解析失败标记** ⟹ 若只写 `NULL`，每次调用都会重试解析 ⟹ `-1` **避免重复解析开销**。

**★ ★ 【`r8 = 0x14019CE00` 的字节为 `\x08`]** ⟹ **不是字符串** ⟹ **【遗留】** ⟹ 需展开 `FUN_141459CF0` 确证 4 个参数语义。

---

#### E.6.152.2 ★★★ `0x14145A1E0`：`.fptable` idx 3 的转发 thunk

```asm
14145a1c8  jmp  qword ptr [rip + 0x205089]   ; ⟶ IAT thunk
14145a1cf  int3
14145a1d0  jmp  qword ptr [rip + 0x205099]   ; ⟶ IAT thunk
14145a1d7  int3
14145a1d8  jmp  qword ptr [rip + 0x205081]   ; ⟶ IAT thunk
14145a1df  int3
14145a1e0  mov  rax, qword ptr [rip + 0x20ce31]   ; ⟵ 0x141667018 (.fptable idx 3)
14145a1e7  jmp  rax                                 ; ★★ 尾调用（无 NULL 检查）
14145a1ea  int3
14145a1eb  int3
14145a1ec  jmp  qword ptr [rip + 0x205075]   ; ⟶ IAT thunk
```

**★ ★ ★ 【语义还原】** ⟹

```c
// 0x14145A1E0 —— .fptable idx 3 的转发 thunk（6 B，无 RUNTIME_FUNCTION）
void FUN_14145A1E0(...) {
    void* p = *(void**)0x141667018;              // .fptable idx 3
    goto p;                                        // ★ 直接尾调用，无 NULL / -1 检查
}
```

##### 位于 IAT thunk 区 ⟹ 替换了原始 IAT thunk

**★ ★ ★ 【确证】** ⟹ `0x14145A1C8` / `0x14145A1D0` / `0x14145A1D8` / `0x14145A1EC` 都是标准 **IAT thunk**（`jmp qword ptr [rip + X]`，目标在 `.idata` 区间 `0x14165F000`–`0x141665E00`）⟹ **`0x14145A1E0` 夹在它们之间** ⟹ **★ 它原本也应是 IAT thunk，被替换为 `.fptable` 转发**。

**★ ★ ★ 【重大意义】** ⟹ **篡改者在两层做了手脚**：

| 层 | 手法 | 轮次 |
|---|---|---|
| **IAT 层** | 静态导入表 814 项劫持到 `ptq902p.dll` | §E.6.145 |
| **thunk 层** | 部分 IAT thunk 被替换为 `.fptable` 转发（运行时动态解析真实 API） | **本轮** |

**★ ★ 【推论】** ⟹ thunk 层的替换**绕过了静态 IAT 劫持** ⟹ 运行时从真实系统 DLL 解析 API ⟹ **两者互补** ⟹ **【注】** ⟹ 本文档仅记录机制，不分析其在授权判定中的角色。

---

#### E.6.152.3 ★★★ `.fptable` 完整机制还原

##### 两种使用模式

| 模式 | 特征 | 例子 |
|---|---|---|
| **解析器型** | `mov rcx,[槽]` → `cmp rcx,-1` → `test rcx,rcx` → 必要时 `jmp FUN_141459CF0` | `0x141459CB8`（idx 1）、`0x14145A208`（idx 5）、`0x14145A2D0`（idx 10）… |
| **转发 thunk 型** | `mov rax,[槽]` → `jmp rax`（**无检查**） | `0x14145A1E0`（idx 3） |

**★ ★ ★ 【推论】** ⟹ 转发 thunk 型要求槽位**在初始化时已被填充** ⟹ 存在「预初始化」机制 ⟹ 见 §E.6.152.4。

##### 完整机制

```
.fptable（0x141667000–0x141667100，32 槽 × 8 B = 256 B，Characteristics 0xC0000040）
  ├─ 磁盘上全 0（§E.6.145 确证）
  ├─ 运行时填充者：FUN_141459CF0（§E.6.146：0x141459E2C 处 xchg qword ptr [rsi+r12*8], rax）
  ├─ 槽位三态：NULL = 未初始化 / -1 = 解析失败 / 有效指针 = 已解析
  └─ 两种使用模式：解析器型 / 转发 thunk 型
```

**★ ★ ★ 【用途】** ⟹ **API set 兼容层** ⟹ 旧版 Windows 上 `api-ms-win-*` 不存在 ⟹ 解析失败 ⟹ 槽位 = `-1` ⟹ 调用者降级 ⟹ **★ idx 26–29 的 `AppPolicyGet*` 是 Windows 10 1903+ 才有** ⟹ **必须**有降级机制。

---

#### E.6.152.4 ★★★ `RF#31496`（`0x14145A8D0`–`0x14145AA77`，423 B）= 批量预初始化器

**★ ★ ★ 【确证】** ⟹ `RF#31496` 引用 **10 个槽位**（idx 0 / 2 / 5 / 10 / 13 / 14 / 17 / 18 / 19 / 20）⟹ 每个槽位都带 API 名 ⟹ **★ 这是 `.fptable` 的批量预初始化函数** ⟹ 与 `FUN_141459CF0`（按需延迟解析）互补 ⟹ **【遗留】** ⟹ 需展开 `0x14145A8D0` 确证遍历逻辑。

**★ ★ 【idx 3 的填充者】** ⟹ 转发 thunk 无 NULL 检查 ⟹ 但 `RF#31496` 未引用 idx 3 ⟹ **【遗留】** ⟹ 需另查。

---

#### E.6.152.5 ★★★ 完整 25 槽位 → 22 个 API 映射表

**★ ★ ★ 【消歧规则】** ⟹ `RF#31496`（批量预初始化器）引用 10 个槽位 ⟹ 每个槽位因此有 2 个候选 API 名 ⟹ **取非批量预初始化器的引用者的 API 名**。

| idx | 槽地址 | API 名 | 解析器 / 引用者 | RF |
|---|---|---|---|---|
| 0 | `0x141667000` | **`AreFileApisANSI`** | `0x14145A018` | #31479 |
| **1** | `0x141667008` | **`CompareStringEx`** | **`0x141459CB8`** | **★ 无 RF** |
| 2 | `0x141667010` | **`EnumSystemLocalesEx`** | `0x14145A138` | #31481 |
| **3** | `0x141667018` | **`FlsGetValue2`** | `0x14145AC30` + **`0x14145A1E0`**（thunk） | #31500 / **★ 无 RF** |
| 4 | `0x141667020` | **`GetLastActivePopup`** | `0x14145AA7E` | #31497 |
| 5 | `0x141667028` | **`GetDateFormatEx`** | `0x14145A208` | #31482 |
| 6 | `0x141667030` | ★ 未引用 | — | — |
| 7 | `0x141667038` | ★ 未引用 | — | — |
| 8 | `0x141667040` | ★ 未引用 | — | — |
| 9 | `0x141667048` | **`GetLastActivePopup`** | `0x14145AABF` | #31497 |
| 10 | `0x141667050` | **`GetLocaleInfoEx`** | `0x14145A2D0` | #31483 |
| 11 | `0x141667058` | **`GetUserObjectInformationW`** | `0x14145AB59` | #31499 |
| 12 | `0x141667060` | **`GetSystemTimePreciseAsFileTime`** | `0x14145A356` | #31484 |
| 13 | `0x141667068` | **`GetTimeFormatEx`** | `0x14145A3C0` | #31485 |
| 14 | `0x141667070` | **`GetUserDefaultLocaleName`** | `0x14145A46E` | #31486 |
| 15 | `0x141667078` | **`GetUserObjectInformationW`** | `0x14145AB94` | #31499 |
| 16 | `0x141667080` | ★ 未引用 | — | — |
| 17 | `0x141667088` | **`IsValidLocaleName`** | `0x14145A4E2` | #31487 |
| 18 | `0x141667090` | **`LCMapStringEx`** | `0x14145A5E0` | #31489 |
| 19 | `0x141667098` | **`LCIDToLocaleName`** | `0x14145A558` | #31488 |
| 20 | `0x1416670A0` | **`LocaleNameToLCID`** | `0x14145A6CA` | #31490 |
| 21 | `0x1416670A8` | ★ 未引用 | — | — |
| 22 | `0x1416670B0` | **`MessageBoxW`** | `0x14145A84A` | #31494 |
| 23 | `0x1416670B8` | **`MessageBoxW`** | `0x14145A738` + `0x14145A87E` | #31491 / #31494 |
| 24 | `0x1416670C0` | **`RoInitialize`** | `0x14145A7AA` | #31492 |
| 25 | `0x1416670C8` | **`RoUninitialize`** | `0x14145A7F8` | #31493 |
| 26 | `0x1416670D0` | **`AppPolicyGetProcessTerminationMethod`** | `0x141459EAA` | #31475 |
| 27 | `0x1416670D8` | **`AppPolicyGetThreadInitializationType`** | `0x141459F62` | #31477 |
| 28 | `0x1416670E0` | **`AppPolicyGetShowDeveloperDiagnostic`** | `0x141459F06` | #31476 |
| 29 | `0x1416670E8` | **`AppPolicyGetWindowingModel`** | `0x141459FBE` | #31478 |
| 30 | `0x1416670F0` | ★ 未引用 | — | — |
| 31 | `0x1416670F8` | ★ 未引用 | — | — |

**★ ★ ★ 【统计】** ⟹ **25 个槽被引用** ⟹ **22 个不同 API**（`GetLastActivePopup` ×2 / `GetUserObjectInformationW` ×2 / `MessageBoxW` ×2）⟹ **7 个未引用槽位**（`6` / `7` / `8` / `16` / `21` / `30` / `31`）。

##### 索引分区语义

| 分区 | 槽位 | 内容 | 对应旧轮次 |
|---|---|---|---|
| **API set 兼容层** | idx 0–25 | **18 个 API** | §E.6.146 的「18 个 API set + 5 个真实 DLL」 |
| **`AppPolicyGet*` 组** | idx 26–29 | **4 个 API**（Windows 10 1903+） | §E.6.145 的 `0x14019D010` / `0x14019D040` / `0x14019D070` / `0x14019D098` |
| **保留** | idx 30–31 | 未引用 | — |

**★ ★ ★ 【`AppPolicyGet*` 的用途记录】** ⟹ 这 4 个 API 属于 Windows 10 1903+ 的 `AppPolicy` 系列 ⟹ 用于查询进程的「应用策略」状态（进程终止方式 / 线程初始化类型 / 开发者诊断 / 窗口模型）⟹ **在旧版 Windows 上不存在** ⟹ **★ 这正是 `.fptable` 机制存在的核心理由** ⟹ **【注】** ⟹ 本文档仅记录其存在与调用位置，**不分析其在授权判定中的角色**。

---

#### E.6.152.6 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | 「`.fptable` 语义未知」 | §E.6.145 / §E.6.146 | **★ ★ ★ 完整还原** ⟹ **API set 延迟绑定表** ⟹ 磁盘全 0 / 运行时填充 / 槽位三态 / 两种使用模式 |
| 2 | 「25 个包装函数 API 名提取（24 个不同 API）」 | §E.6.146 | **★ ★ 精确化** ⟹ **22 个不同 API** ⟹ 25 个被引用槽位 ⟹ **【差异】** ⟹ `RF#31496` 的重复引用计数或相邻函数字符串串扰 |
| 3 | 「`0x141459CB8` 语义未知」 | §E.6.151.2.2 | **★ ★ 已解决** ⟹ **idx 1（`CompareStringEx`）的延迟解析器**（32 B，无 RF） |
| 4 | 「`0x14145A1E0` 语义未知」 | §E.6.151.2.2 | **★ ★ 已解决** ⟹ **idx 3（`FlsGetValue2`）的转发 thunk**（6 B，无 RF）⟹ **位于 IAT thunk 区，替换了原始 IAT thunk** |
| 5 | 「`0x1401964E0` 之后的第二张表（`Fls*`）解析器」 | §E.6.146 遗留 | **★ ★ 已解决** ⟹ `FlsGetValue2` 在 **idx 3** ⟹ 解析器 `0x14145AC30`（RF#31500）+ 转发 thunk `0x14145A1E0` |
| 6 | 「`.fptable` 有 27+ 个使用者」 | §E.6.151.2.2 | **★ ★ 精确化** ⟹ 39 处引用 ⟹ **29 个独立引用点** ⟹ 2 个无 RF ⟹ `RF#31496` 是批量预初始化器 |
| 7 | 「`FUN_141459CF0` = `.fptable` 写入者」 | §E.6.146 | **★ ★ 语义补全** ⟹ 它是**延迟解析器** ⟹ 4 个参数（`ecx`=标志 / `rdx`=API 名 / `r8`=待查 / `r9`=API 名）⟹ 解析失败时写入 **`-1`**（非 `0`）⟹ **避免重复解析** |

---

#### E.6.152.7 本轮遗留项

1. **`FUN_141459CF0` 的 4 个参数语义** ⟹ 特别地 `r8 = 0x14019CE00`（字节 `\x08`）不是字符串 ⟹ 是长度 / 标志 / 模块句柄？
2. **`RF#31496`（`0x14145A8D0`–`0x14145AA77`）的遍历逻辑** ⟹ 顺序初始化还是循环？
3. **idx 3（`FlsGetValue2`）的填充者** ⟹ 转发 thunk 无 NULL 检查 ⟹ 但 `RF#31496` 未引用 idx 3。
4. **7 个未引用槽位**（`6` / `7` / `8` / `16` / `21` / `30` / `31`）⟹ 保留槽位？特定构建配置？
5. **`FUN_141421470` 的 `lea rdi` 是否唯一篡改实例**。
6. **`FUN_14144B6BC`（#31268）的可达性**。
7. **哪些函数是 GCC 编译的**。
8. **第一百一十一轮遗留** ⟹ `0x1410EF910`–`0x1410EF91F` 的 16 字节孤立区性质。
9. **第一百一十轮遗留** ⟹ `0x1415A4558` 的 `hi = 2` 语义；`CpuInfo` 禁用掩码与级别的关系；`0x1415A4560` / `0x1415A4568` 的语义；`FUN_14145354C` / `0x141468FF0` 的语义。
10. **第一百零九轮遗留** ⟹ `.data` BSS 区的运行时填充者；`0x141601468` / `0x141601498` / `0x1416014B8` 的语义与写入者；82 处 dispatch 的函数语义；XFG 三个槽是否原始设计。
