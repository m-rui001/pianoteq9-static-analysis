# 归档：主文档 `## 7.15` i18n 子系统（`i18n.db`）

> 由 `docs/Pianoteq9_Deep_Reverse.md` 于压缩时抽出。原行号 L33932–L35601，共 1670 行。
> 归档文件：`docs/archive/Pianoteq9_Deep_Reverse.FULL.md` 为压缩前的完整副本。

---

## 7.15 i18n 子系统（`i18n.db`）

### 7.15.1 旧结论的纠正

此前把 `i18n.db` 的内部结构推测为「4 字节哈希表」。本轮逐函数还原后确认**不存在哈希表**：

| 项 | 旧推测 | 本轮确证 |
|---|---|---|
| 文件格式 | 未知 | **XML**（根节点带 `lang` 属性） |
| 索引结构 | 4 字节哈希表 | **XML 树 + 属性数组线性扫描** |
| 键比较 | 哈希值比较 | **UTF-8 逐码点大小写不敏感比较** |
| 「4 字节」来源 | 哈希值宽度 | `FUN_1411b8658` 返回 `int32` Unicode 码点 |

### 7.15.2 加载链

```
FUN_140564ad0  (544 B)  UIManagerBase::load_i18n      ptq\plug\ui_manager_base.cc:310
  |  0x1415dfda4  一次性守卫（int32，首次置 1 后直接返回 —— 幂等）
  |  FUN_14044f1d0()            取资源管理器
  |  FUN_14044f550(res, "i18n.db")   打开资源（0x140062290 = "i18n.db"）
  |  FUN_1411aa300(stream)      建 XML 解析器
  |  FUN_1402621e0(root, "lang")     取根节点 lang 属性（0x1400300fc）
  |  FUN_1411cada0(...)         取出语言字符串
  |  FUN_14146eb30(str)         strlen
  |  FUN_1402266b0(out, str, n) 构造字符串
  +-> FUN_14056c050(lang)       (768 B)  JUCE 音频设备面板翻译注册
        |  静态表 { 英文原文, 标签 ID }，16 B/项，0x140015860 为 NULL 哨兵
        |  FUN_1411b8118(str, -1)      建 XML 元素（-1 = 长度未知）
        |  FUN_1411ad330/430/390       字符串拼接（分隔符 0x140022880 / "=" / "\""）
        |  FUN_1411addec(root, s)      追加到 XML 文档
        +-> new(0x48) + FUN_1411a958c  建节点
             +-> FUN_1411c82e4(node)  (64 B)  原子替换全局根
                   0x1415e8b20  自旋锁（FUN_1411b6034 加锁 / xchg 解锁）
                   0x1415e8b58  全局翻译表根节点（XmlElement*）
                   FUN_1411ae2a4(old, 1)  旧根引用计数释放
```

`FUN_1411c82e4` 的解锁用 `xchg dword ptr [rip+0x420804], ebx` —— `xchg` 对内存操作数隐含 `LOCK` 前缀，
因此是原子解锁。

### 7.15.3 标签 ID 命名规范

**`@MULE$?<TYPE>$?<KEY>`**

| 字段 | 取值 | 含义 |
|---|---|---|
| 前缀 | `@MULE` | 固定 |
| 分隔符 | `$?` | 固定 |
| `<TYPE>` | `ID` | **Identifier**：键为内部标识符 |
| `<TYPE>` | `ST` | **String**：键为原始英文字符串 |
| `<KEY>` | 任意 | 键本体 |

`FUN_14056c050` 内的 13 项静态表（英文原文 → 标签 ID）：

| 英文原文 | 标签 ID | TYPE |
|---|---|---|
| `audio device type:` | `@MULE$?ID$?juce_audio_device_type` | ID |
| `audio buffer size:` | `@MULE$?ID$?juce_audio_buffer_size` | ID |
| `sample rate:` | `@MULE$?ID$?juce_sample_rate` | ID |
| `device:` | `@MULE$?ID$?juce_device` | ID |
| `active midi inputs:` | `@MULE$?ID$?juce_midi_inputs` | ID |
| `active output channels:` | `@MULE$?ID$?juce_active_output_channels` | ID |
| `output:` | `@MULE$?ID$?juce_audio_output` | ID |
| `Bit depth` | `@MULE$?ST$?Bit depth` | **ST** |
| `Test` | `@MULE$?ID$?juce_test` | ID |
| `show this device's control panel` | `@MULE$?ID$?juce_device_control_panel` | ID |
| `<< none >>` | `@MULE$?ID$?juce_entry_none` | ID |
| `reset to defaults` | `@MULE$?ST$?Reset to defaults` | **ST** |
| `Reset to defaults` | `@MULE$?ST$?Reset to defaults` | **ST** |

`reset to defaults` 与 `Reset to defaults`（大小写不同）映射到**同一个**标签 ID，
说明 ST 类型的键在注册时经过规范化（首字母大写）。

### 7.15.4 查询链

```c
// FUN_1411cafac (132 B) —— 加锁包装
std::string *i18n_translate(std::string *out, const char *key, const std::string &fallback)
{
    spin_lock(&g_i18n_lock);              // 0x1415e8b20
    XmlElement *root = g_i18n_root;       // 0x1415e8b58
    if (root) xml_find(out, key, fallback, root);   // FUN_1411caf20
    else {
        *out = fallback;                   // 浅拷贝 + lock inc 引用计数
    }
    unlock(&g_i18n_lock);                 // xchg
    return out;
}

// FUN_1411caf20 (140 B) —— XML 树递归
std::string *xml_find(std::string *out, const char *key,
                      const std::string &fallback, XmlNode *node)
{
    if (node->first_child /*+0x40*/ != NULL) {
        // FUN_1411bc354(node+0x18, fallback.data, node->flag_38, 0)
        int r = find_attr(node + 0x18, fallback.data, node->flag_38, 0);
        if (r < 0)                         // 最高位 = 1 ⟹ 未命中，继续下钻
            return xml_find(out, key, fallback, node->first_child);
    }
    return get_attr(node + 0x18, out, key, fallback);   // FUN_1411bb9ac
}

// FUN_1411bb9ac (128 B) —— 取属性
std::string *AttrArray::get(std::string *out, const char *key, const std::string &fallback)
{
    bool cs = this->case_sensitive;        // [rcx+0x20]
    int idx = find(this, key, cs, 0);      // FUN_1411bc354
    if (idx >= 0) {
        void *item = FUN_1411ad1f0(this + 0x10, idx);
        *out = *(std::string*)item;         // 浅拷贝 + lock inc
    } else {
        *out = fallback;                    // 浅拷贝 + lock inc
    }
    return out;
}

// FUN_1411bc354 (184 B) —— 属性数组线性扫描
//   返回 >= 0 命中索引；-1 未命中
int AttrArray::find(const char *key, bool case_sensitive, int start)
{
    int count = this->count;               // [rcx+0x0C]
    int i = (start >= 0) ? start : 0;      // xor edi,edi / test r9d,r9d / cmovns edi,r9d
    if (i >= count) return -1;
    if (case_sensitive) {
        do {
            const char *e = this->items[i];         // [base + i*8]
            if (utf8_icmp(e, key) == 0) return i;   // FUN_1411a6b94
            ++i;
        } while (i < count);
        return -1;
    } else {
        // 走同一条比较路径（r8b == 0 分支在 0x1411bc3a6）
        for (; i < count; ++i) {
            if (utf8_icmp(this->items[i], key) == 0) return i;
        }
        return -1;
    }
}
```

**属性数组布局**：

| 偏移 | 类型 | 内容 |
|---|---|---|
| `+0x00` | `void**` | items（元素指针数组基址，8 B 步长） |
| `+0x0C` | int32 | count |
| `+0x10` | — | 元素访问入口（`FUN_1411ad1f0(this+0x10, idx)`） |
| `+0x18` | — | 子容器（`FUN_1411caf20` 传给 `find`） |
| `+0x20` | byte | case_sensitive 标志 |
| `+0x38` | byte | 节点 flag（`FUN_1411caf20` 读 `[rcx+0x38]`） |
| `+0x40` | ptr | first_child |

### 7.15.5 字符串比较：UTF-8 解码 + Unicode 大小写折叠

```c
// FUN_1411b8658 (108 B) —— UTF-8 解码器（不是哈希函数）
//   rcx = const char **游标（原地推进）  返回 int32 Unicode 码点
int utf8_next(const char **p)
{
    const char *s = *p;
    uint8_t b0 = *s++;
    *p = s;
    int cp = b0;
    if ((int8_t)b0 >= 0) return cp;        // ASCII 快速路径（test dl,dl / jns）

    // 非 ASCII：确定后续字节数
    int cont = 0;
    int mask = cont + 0x7f;                 // lea ecx, [r9 + 0x7f]
    int t = mask - 0x3f;                    // lea eax, [rcx - 0x3f]
    while ((t & cp) != 0 && t > 8) {        // test al,r8b / cmp eax,8 / jbe
        mask >>= 1;  ++cont;  t >>= 1;
    }
    cp &= mask;                             // and r8d, ecx —— 去掉 UTF-8 前导位

    // 续字节（continuation bytes）
    do {
        uint8_t b = **p;
        if ((b & 0xC0) != 0x80) break;      // and al,0xc0 / cmp al,0x80 / jne
        ++(*p);
        cp = (cp << 6) | (b & 0x3F);        // shl ecx,6 / or r8d,edx
    } while (--cont >= 0);
    return cp;
}

// FUN_1411a6b94 (108 B) —— UTF-8 感知大小写不敏感比较（三路）
int utf8_icmp(const char *a, const char *b)
{
    for (;;) {
        int ca = utf8_next(&a);
        int cb = utf8_next(&b);
        if (ca == cb) {
            if (ca == 0) return 0;          // 双双到达 NUL
            continue;
        }
        uint16_t fa = unicode_fold((uint16_t)ca);   // FUN_141451c68
        uint16_t fb = unicode_fold((uint16_t)cb);
        int d = fa - fb;
        if (d == 0) { if (ca == 0) return 0; continue; }
        return (d < 0) ? -1 : 1;            // sar eax,0x1f / and eax,~1 / inc eax
    }
}

// FUN_141451c68 (8 B) —— 转发
//   xor edx, edx  /  jmp FUN_141451b70

// FUN_141451b70 (248 B) —— Unicode 大小写折叠（转小写）
uint16_t unicode_fold(uint16_t cp)
{
    if (cp == 0xFFFF) return cp;            // 哨兵直通
    Locale *loc = FUN_141431e08(&ctx);
    void *tbl = ctx.data;                   // [rbp-0x18]
    if (tbl->field_0c == 0xFDE9) {          // 特殊 locale 标记
        if (cp < 0x80) {
            // 0x14019be90 = 2 B/项 属性表，bit 1 = 可折叠
            if (ATTR[cp*2 + 2] & 2) return LOWER[cp];   // [tbl+0x118] + cp
            return cp;
        }
    } else {
        if (cp < 0x100) {
            if (ATTR[cp*2 + 2] & 2) return LOWER[cp];
            return cp;
        }
        if (tbl->wide_table /*+0x138*/ == NULL) return cp;
    }
    // 宽字符路径：Windows API
    uint16_t out = 0;
    int rc = FUN_141464f78(tbl->wide_table, 0x200 /*LCMAP_LOWERCASE*/,
                           &cp, &out, &ctx, 1);
    return rc ? out : cp;
}
```

**关键常量与表**：

| VA | 内容 |
|---|---|
| `0x14019be90` | Unicode 属性表（2 B/项），bit 1 = 可大小写折叠 |
| `[tbl+0x118]` | 单/双字节折叠映射表 |
| `[tbl+0x138]` | 宽字符折叠表（`LCMapStringEx` 输入） |
| `0xFDE9` | locale 特殊标记（单字节页选择） |
| `0x200` | `LCMAP_LOWERCASE` |
| `0xFFFF` | 码点哨兵（直通不折叠） |

`FUN_141464f78` 是 Windows `LCMapStringEx` 的包装 —— 宽字符折叠依赖系统 locale，
单/双字节页走内置查表。

### 7.15.6 两种字符串类型并存

本轮发现二进制中同时存在**两种不兼容的字符串实现**：

| | 参数系统（`FUN_1405db680`） | i18n 子系统（`FUN_1411cafac`） |
|---|---|---|
| 类型 | MSVC `std::string` | COW 引用计数字符串 |
| 大小 | 0x20 B | 0x20 B |
| 布局 | `+0x00` buf / `+0x10` size / `+0x18` capacity | `+0x00` data / `+0x10` size / `+0x18` capacity |
| 短串 | SSO 内联（阈值 15，`cmp [rbp+0x18],0xf` / `cmova`） | 始终 `data` 指向堆/静态区 |
| 拷贝 | 深拷贝（`FUN_14022c010` assign） | **浅拷贝 + `lock inc` 引用计数** |
| 控制块 | 无 | `data - 0x10`，首字段为 int32 引用计数 |
| 空串哨兵 | — | `0x14159cc40`（比较后跳过 `lock inc`） |

i18n 子系统的浅拷贝代码（`FUN_1411cafac` / `FUN_1411bb9ac` 两处一致）：

```asm
mov   rax, qword ptr [rsi]        ; rax = fallback.data
mov   qword ptr [rdi], rax        ; out->data = fallback.data（共享缓冲区）
add   rax, -0x10                  ; rax -> 控制块
lea   rdx, [0x14159cc40]          ; 空串哨兵控制块
cmp   rax, rdx
je    skip                        ; 空串不递增
lock inc dword ptr [rax]          ; 原子引用计数 +1
skip:
```

这一区分对后续分析有直接影响：读到 `lock inc dword ptr [reg-0x10]` 即表明处于 COW 字符串上下文，
读到 `cmp [reg+0x18], 0xf` / `cmova` 即表明处于 MSVC SSO 上下文。

### 7.15.7 全局变量与资源清理

| VA | 类型 | 内容 |
|---|---|---|
| `0x1415dfda4` | int32 | `load_i18n` 一次性守卫（首次置 1） |
| `0x1415e8b20` | int32 | i18n 自旋锁（`FUN_1411b6034` 加锁 / `xchg` 解锁） |
| `0x1415e8b58` | ptr | 全局翻译表根节点（`XmlElement*`） |
| `0x1415e8b70` | — | atexit 静态析构入口 → `FUN_1411ab910` |
| `0x14159cc40` | — | 空串控制块哨兵 |
| `0x14159cc70` / `0x14159cc78` | — | atexit 析构 → `FUN_1411ac260` |

`FUN_1414b72c4`（76 B）是全局析构：`if (g_i18n_root) FUN_1411ae2a4(g_i18n_root, 1);`

### 7.15.8 未找到引用的诊断串

`com\bas\i18n.cc`（`0x14008dc28`）、`Tags mismatch for translation of `（`0x14008dc6a`）、
`Warning: no translation given for `（`0x14008dcd4`）、`corrupt i18n file`（`0x14008dd20`）
四个字符串在 `.text` 中**没有 rip 相对引用**。它们可能通过：

- 虚表或函数指针表间接引用；
- 另一编译单元的静态初始化表；
- 或属于**未被本构建链接进最终路径**的代码分支。

这意味着 `com\bas\i18n.cc` 的完整校验逻辑（标签不匹配 / 缺翻译 / 文件损坏）在当前二进制中
**不可达或已内联消除**，本节只能还原到 `ui_manager_base.cc` 的加载链为止。

### 7.14.27 `morph_geomean` 的数学形式与 `c` 取值域

此前 `FUN_1405fbf90`（496 B）被记为 `morph_geomean`，返回值在当前上下文恒为 1.0，
`c` 的取值范围未定。本轮完整还原数学形式并定位三个调用点。

#### 7.14.27.1 函数签名与逐步还原

源文件：`ptq\eng/morph_stuff.hh` 行 55（`0x37`）。

```c
// FUN_1405fbf90 (496 B)
//   xmm0 -> a (存 xmm9)
//   xmm1 -> b (存 xmm8)
//   xmm2 -> c (存 xmm12)
//   xmm3 -> k
float morph_geomean(float a, float b, float c, float k)
{
    const float  ONE     = 1.0f;          // 0x140016fdc
    const float  K20     = 0.115129255f;  // 0x140016fa4 = ln(10)/20
    const double QUARTER = 0.25;          // 0x140028720
    const float  EPS     = 1e-20f;        // 0x14003962c
    const uint32_t ABSM  = 0x7fffffff;    // 0x1400185d0

    // ---- 步骤 1：k 是分贝 ----
    float g;                               // xmm10
    if (k == 0.0f) g = ONE;                // ucomiss xmm3, 0 / jp+jne
    else          g = expf(k * K20);       // FUN_14143a200 = expf
    // g = exp(k * ln(10)/20) = 10^(k/20)   <<< k 的单位是 dB

    // ---- 步骤 2：两个四次方根 ----
    float e1 = (float)pow((double)c,       QUARTER);   // xmm14
    float w  = ONE - c;                                // xmm11
    float e2 = (float)pow((double)w,       QUARTER);   // xmm13

    // ---- 步骤 3：断言与零值标记 ----
    assert(a >= 0.0f && b >= 0.0f);         // comiss / jb -> morph_stuff.hh:55
    bool az = (a == 0.0f);                 // dil
    bool bz = (b == 0.0f);                 // bl

    float x = a, y = b;
    if (az && !bz) x = g * b;              // a==0 ⟹ 用 g*b 顶替
    if (!az && bz) y = g * a;              // b==0 ⟹ 用 g*a 顶替
    // az && bz ⟹ x = y = 0

    // ---- 步骤 4：加权几何平均 ----
    float la = logf(x);                    // FUN_14144aa50 = logf
    float lb = logf(y);
    float r  = expf(la * w + lb * c);      // r = x^(1-c) * y^c

    // ---- 步骤 5：零值分支的四次方根衰减 + 下界钳位 ----
    if (az) { r *= e2;  if (EPS > fabsf(r)) r = EPS; }   // 乘 (1-c)^(1/4)
    if (bz) { r *= e1;  if (EPS > fabsf(r)) r = EPS; }   // 乘 c^(1/4)
    return r;
}
```

#### 7.14.27.2 闭式表达

设 `g = 10^(k/20)`，

$$x = \begin{cases} g\cdot b & a=0 \\ a & a\neq 0 \end{cases},\qquad
y = \begin{cases} g\cdot a & b=0 \\ b & b\neq 0 \end{cases}$$

$$r = x^{1-c}\cdot y^{c}\cdot
\underbrace{(1-c)^{1/4}}_{a=0}\cdot
\underbrace{c^{1/4}}_{b=0}$$

非零值情形（`a≠0, b≠0`）退化为纯加权几何平均：

$$r = a^{1-c}\cdot b^{c}$$

端点行为：`c=0` ⟹ `r = a`；`c=1` ⟹ `r = b`；`c=0.5` ⟹ `r = √(ab)`。

**四个设计意图**：

1. **零值顶替**：某一侧为 0 时用 `g·对侧` 代替，避免几何平均整体归零。
2. **四次方根衰减**：顶替后仍需在 `c→0` / `c→1` 端点平滑归零，
   `(1-c)^(1/4)` 与 `c^(1/4)` 提供该衰减。
3. **下界钳位**：`1e-20` 防止后续对数运算遇到 0。
4. **分贝增益**：`k` 以 dB 给出，`g = 10^(k/20)`，与音频工程惯例一致。

#### 7.14.27.3 三个调用点

| 调用方 | 调用点 | `a` | `b` | `c` | `k` |
|---|---|---|---|---|---|
| `FUN_1407116e0`（736 B） | `0x140711928` | `xmm8` | `xmm7` | `xmm9` | **−40 dB** |
| `FUN_14081bc10`（引擎入口，2384 B） | `0x14081bdb2` | `xmm8` | `expf(−ln(1000)·…)` | `[obj+0x164]` | **−40 dB** |
| `FUN_1408234a0`（880 B） | `0x140823689` | **0.0f** | **1.0f** | **`sin⁴(θ)`** | **−30 dB** |

两处使用 `k = -40 dB`（`0x14006abac`），一处使用 `k = -30 dB`（`0x140048d88`）。

**调用点 1** 的上下文是 `FUN_1410f0ed0`（`sum_squares`）+ `sqrtss`，即先算能量再取 RMS：

```c
float energy = sum_squares(buf);                    // FUN_1410f0ed0
float rms = (energy > 0.0f) ? sqrtf(energy)         // sqrtss 内联
                               : sqrtf(energy);      // FUN_14143ae20（带 EDOM）
float r = morph_geomean(xmm8, xmm7, xmm9, -40.0f);
```

**调用点 2** 位于已还原的 `ngeo_torgentor.cc` 引擎入口 `FUN_14081bc10`，
`c` 取自 `[rbx+0x164]`（`rbx = [r14+0x1238]`），`b` 为 `expf(−ln(1000)·…)`。

#### 7.14.27.4 `c` 取值域：调用点 3 的完整计算链

```asm
0x14082364b  movss  xmm0, dword ptr [rax + 0x274]    ; base = owner->field_274
0x140823653  mulss  xmm0, dword ptr [0x14001ed64]    ; × π   (3.14159274f)
0x14082365b  mulss  xmm0, dword ptr [0x140016fc4]    ; × 0.5f
0x140823663  call   FUN_14143aad0                    ; sinf
0x14082367b  mulss  xmm0, xmm0                       ; s²
0x14082367f  mulss  xmm0, xmm0                       ; s⁴
0x140823683  movaps xmm2, xmm0                       ; c = sin⁴(θ)
0x140823668  movss  xmm6, dword ptr [0x140016fdc]    ; 1.0f  -> b
0x140823670  movss  xmm3, dword ptr [0x140048d88]    ; -30.0f -> k
0x140823686  xorps  xmm0, xmm0                       ; 0.0f  -> a
0x140823689  call   FUN_1405fbf90
```

$$\theta = \text{field\_274}\cdot\frac{\pi}{2},\qquad c = \sin^{4}\theta \in [0, 1]$$

**关键对应关系**：`morph_geomean` 内部的 `c^(1/4)` 把 `sin⁴θ` 还原为 `|sin θ|`，
`(1-c)^(1/4) = (1 - sin⁴θ)^(1/4)`。因此**四次方是调用方的编码方式**，
函数内部开四次方根得到线性幅度。

代入 `a = 0, b = 1`：

$$r = g^{1-c}\cdot\big(c(1-c)\big)^{1/4} = 10^{-30(1-c)/20}\cdot\big(c(1-c)\big)^{1/4}$$

| `c` | `r` |
|---|---|
| 0 | 0 ⟹ 钳位 `1e-20` |
| 0.5 | `10^{-0.375} · 0.25^{0.25}` = `0.1778 · 0.7071` ≈ **0.1257** |
| 1 | 0 ⟹ 钳位 `1e-20` |
| `sin⁴θ` | `g^{1-sin⁴θ}·|sin θ·cos θ|^{1/2}` |

**对旧结论的纠正**：此前记录「`FUN_1405fbf90` 返回值在当前上下文恒为 1.0」。
由上表可见 `r = 1.0` 只在特定 `c` 值成立（需解 `g^{1-c}·(c(1-c))^{1/4} = 1`），
一般情形 `r` 落在 `[1e-20, ~0.126]` 区间。旧观察应修正为：
**该调用点的返回值随 `owner->field_274` 连续变化，两端钳位到 `1e-20`，峰值约 0.126。**

#### 7.14.27.5 `FUN_14143aad0` = `sinf`

调用点 3 用到的 `FUN_14143aad0`（848 B）是查表 + 多项式的 `sinf`：

| 判据 | 值 | 路径 |
|---|---|---|
| `btr eax,0x1f` 后 `cmp eax, 0x7f800000` | inf / NaN | 直接返回 |
| `cmp eax, 0x3f490fdb` | `|x| > π`（3.14159274f） | 参数归约（`0x14019dcd0` 表 + 指数提取） |
| `cmp eax, 0x3c000000` | `|x| < 0.0078125f` | 线性近似 `x·(x·K1 + K2)`（`0x140196f40` / `0x140196f48`） |
| `cmp eax, 0x39000000` | `|x| < 2^-12` | 三次多项式 `x³·K3 + x`（`0x140198e90`） |
| 其余 | — | 五次多项式（`0x14019dcc0` / `0x14019dcc8` / `0x14019dcb8` / `0x14019dcb0`） |

分派字 `0x141602e30` 与 `expf` 共用（`cmp dword ptr [rip+0x1c8359], 0` / `je 0x14143a760`）。

#### 7.14.27.6 精确常量

| VA | f32 / f64 | 语义 |
|---|---|---|
| `0x140016fa4` | 0.115129255 | `ln(10)/20` |
| `0x140016fc4` | 0.5 | 半周期系数 |
| `0x140016fdc` | 1.0 | 单位元 |
| `0x140028720` | (f64) 0.25 | 四次方根指数 |
| `0x14003962c` | 9.99999968e-21 | 下界 `1e-20` |
| `0x1400185d0` | 0x7fffffff | 绝对值掩码 |
| `0x14006abac` | −40.0 | `k`（调用点 1、2） |
| `0x140048d88` | −30.0 | `k`（调用点 3） |
| `0x14001ed64` | 3.14159274 | π |
| `0x14008ae08` | −6.90775537 | `−ln(1000)` |
| `0x140054554` | 21.0 | 引擎入口系数 |
| `0x14001ec50` | (f64) 1e-4 | — |

#### 7.14.27.7 待定项

调用点 2 的 `c = [obj+0x164]`（`obj = [owner+0x1238]`）语义未定 —— 
该字段的写入方尚未定位。若它同样落在 `[0,1]`，则三处调用的 `c` 语义统一。

### 7.14.28 `VPiano` 虚表槽 0：校验状态机与控制流混淆

`FUN_1407c5750`（480 B）此前语义未还原。本轮还原其结构。

> **范围说明**：本节只记录该函数的控制流与数据结构，
> 不涉及任何授权绕过方法、补丁或密钥推导。间接调用目标 `p + 2n` 由运行时填充，
> 静态不可解，本文档不对其作任何还原尝试。

#### 7.14.28.1 源文件与整体流程

断言点 `0x1407c590f` 引用 `com\ptor/bxscs_ctox.hh` 行 `0x9a`（154）。

```c
// FUN_1407c5750 (480 B) —— VPiano 虚表槽 0
void VPiano::vslot0(VPiano *self)
{
    Obj tmp;                                    // [rbp-0x29]，由 FUN_140743700 构造
    void *ctx = FUN_140776cc0(self);            // 取校验上下文
    Mutex *mtx = (Mutex*)((char*)ctx + 0x80);
    lock(mtx);                                  // FUN_141128150

    // ---- 从 ctx+0x10 快照 0x60 B 到 tmp ----
    void *src = (char*)ctx + 0x10;
    if (src != &tmp) {
        assert(*(void**)src == NULL, "com\\ptor/bxscs_ctox.hh", 154);
        tmp.head1 = src->head1;                 // +0x08..+0x1F（0x18 B）
        tmp.vec1  = vector(src->vec1);          // +0x20（begin/end 迭代器对）
        tmp.head2 = src->head2;                 // +0x38..+0x4F（0x18 B）
        tmp.vec2  = vector(src->vec2);          // +0x50
    }

    FUN_140461d50(&tmp);                        // 预处理 / 规范化

    // ---- 标志位合并（+0x68）----
    uint32_t f_src = *(uint32_t*)((char*)src + 0x68);
    uint32_t f_tmp = *(uint32_t*)((char*)&tmp + 0x68);
    uint32_t v = (f_src & 1) | (f_tmp & 0xFFFFFFFE);
    uint32_t w = ((v ^ f_src) & 2) ^ v;
    *(uint32_t*)((char*)&tmp + 0x68) = w;

    unlock(mtx);                                // FUN_1411284c0

    // ---- 间接调用（地址经混淆计算）----
    int rc = ((int(*)(void*, uint64_t))ADDR)(&tmp, 0x22a52bb7aa4f7492);

    // ---- 状态机（self+0x158）----
    uint32_t st = *(uint32_t*)((char*)self + 0x158);
    if (rc != 0) { if (st == 0) st = 2; }        // 校验失败：0 -> 2
    else         { if (st == 2) st = 1; }        // 校验通过：2 -> 1
    *(uint32_t*)((char*)self + 0x158) = st;

    // ---- 清理 ----
    tmp.vec2.~vector();   // FUN_14022bd60
    tmp.vec1.~vector();   // FUN_14022bd60
    if (tmp.ptr) { FUN_141128020(tmp.ptr); free(tmp.ptr, 0x10); }
}
```

#### 7.14.28.2 状态机

| `self+0x158` | 含义 | 转移 |
|---|---|---|
| **0** | 未校验（初始） | `rc != 0` ⟹ **2** |
| **1** | 校验通过 | 终态 |
| **2** | 校验失败 | `rc == 0` ⟹ **1** |

两条转移都带前置条件，因此 0 无法直达 1 —— 至少需要两次调用（先失败后成功）。

#### 7.14.28.3 标志位合并的等价形式

```c
uint32_t v = (f_src & 1) | (f_tmp & ~1u);      // bit0 取自 src，其余位取自 tmp
uint32_t w = ((v ^ f_src) & 2) ^ v;            // bit1 = v.bit1 ^ src.bit1
```

净效果：**把 `src` 的 bit0 复制到 `tmp`，并按 `src` 的 bit1 翻转 `tmp` 的 bit1**。
`FUN_140461d50` 的调用位于标志位运算之前，因此它先修改 `tmp` 的内容，
随后标志位才被 `src` 的对应位覆盖 / 翻转。

#### 7.14.28.4 控制流混淆：栈地址掩码

`0x1407c583f`–`0x1407c58a0` 的地址计算：

```asm
0x1407c583f  mov   ecx, dword ptr [0x1407cda54]   ; n = 全局计数（int32）
0x1407c5845  mov   rax, qword ptr [0x1407cda60]   ; p = 全局指针（8 B）
0x1407c584c  mov   qword ptr [rbp+0x77], rax      ; [rbp+0x77] = p
0x1407c5850  lea   rax, [rbp+0x77]
0x1407c5854  mov   qword ptr [rbp+0x7f], rax      ; [rbp+0x7f] = &p   <<< 自指
0x1407c5858  mov   rax, qword ptr [rbp+0x7f]
0x1407c585c  and   eax, 0xf                       ; a = (&p) & 0xf    <<< 栈地址低 4 位
0x1407c585f  mov   qword ptr [rbp+0x6f], rax
0x1407c5863  mov   rax, qword ptr [rbp+0x6f]
0x1407c5867  add   rax, qword ptr [rbp+0x77]      ; b = a + p
0x1407c586b  mov   qword ptr [rbp+0x6f], rax
0x1407c586f  lea   eax, [rcx + rcx]               ; 2n
0x1407c5872  movsxd rcx, eax
0x1407c5875  mov   rax, qword ptr [rbp+0x6f]
0x1407c5879  add   rcx, rax                       ; c = 2n + a + p
0x1407c587c  mov   qword ptr [rbp+0x6f], rcx
0x1407c5880  mov   rax, qword ptr [rbp+0x7f]
0x1407c5884  and   eax, 0xf                       ; a（同一值）
0x1407c5887  mov   r8, qword ptr [rbp+0x6f]
0x1407c588b  sub   r8, rax                        ; r8 = 2n + p   <<< a 被消去
0x1407c588e  mov   qword ptr [rbp+0x77], r8
0x1407c5892  movabs rdx, 0x22a52bb7aa4f7492      ; 64 位魔数（第二参数）
0x1407c589c  lea   rcx, [rbp-0x29]                ; 第一参数 = &tmp
0x1407c58a0  call  r8                             ; <<< 间接调用
```

`(&p) & 0xf` 先加后减，净贡献为零。这段代码的作用是**干扰静态分析** —— 
让反编译器把栈地址混入指针运算，从而无法直接看出 `r8 = p + 2n`。

**间接调用目标**：`r8 = p + 2n`，其中

| VA | 类型 | 静态值 |
|---|---|---|
| `0x1407cda54` | int32 | 未初始化（运行时填充） |
| `0x1407cda60` | 8 B 指针 | 未初始化（运行时填充） |

两个全局在 `.data` 中的静态内容不可解读，因此间接调用目标**静态不可解**。
第二参数 `0x22a52bb7aa4f7492` 是 64 位常量，在函数内无其他引用。

#### 7.14.28.5 快照对象的布局

`ctx+0x10` 起 0x60 B 的快照结构：

| 偏移（相对 `ctx+0x10`） | 大小 | 内容 |
|---|---|---|
| `+0x00` | 8 B | 指针（断言必须为 NULL） |
| `+0x08` | 0x18 B | head1（`movups` 整块拷贝 + 两个 dword） |
| `+0x20` | 0x18 B | vec1（`begin` / `end` 迭代器对，`FUN_140259b00` 深拷贝） |
| `+0x38` | 0x18 B | head2 |
| `+0x50` | 0x18 B | vec2 |
| `+0x68` | 4 B | 标志位（bit0 / bit1 参与合并） |

两个 vector 用 `FUN_140259b00(dst, begin, end)` 拷贝，
其中 `end - begin` 作为长度（`mov rdx,[r8]` / `mov r8,[r8+8]` / `sub r8,rdx`）。

#### 7.14.28.6 涉及的辅助函数

| VA | 语义 |
|---|---|
| `0x140743700` | 构造临时对象 |
| `0x140776cc0` | 取校验上下文（`self` → `ctx`） |
| `0x141128150` | 加锁（`ctx+0x80`） |
| `0x1411284c0` | 解锁 |
| `0x140259b00` | vector 深拷贝（`dst, begin, end`） |
| `0x140461d50` | 快照预处理 / 规范化 |
| `0x14022bd60` | vector 析构 |
| `0x141128020` | 对象析构 |
| `0x141420404` | `free` |
| `0x14110ca30` | 断言 |

#### 7.14.28.7 未还原项

- `FUN_140461d50`（快照预处理）的内部逻辑 —— 决定了 `tmp` 在标志位合并前被如何改写。
- `FUN_140776cc0`（取校验上下文）的返回结构全貌。
- 间接调用目标 `p + 2n` 与魔数 `0x22a52bb7aa4f7492` 的语义 —— 运行时填充，静态不可解。
- 源文件 `com\ptor/bxscs_ctox.hh` 中 `bxscs_ctox` 的命名含义。


### 7.88 ★★★★★★★★★★★★ 第八十八轮：`FUN_1405edb00` 四条未解析分支全解、322 case 全表解析（未解析项归零）、统一类型码枚举 0..14（纠正 type 4 判定）、ID 空间划分、tag 4..12 容器语义、两个值访问器与极点自适应数据模块、`FUN_1405f2320` 12 项类型选择器表、红黑树双重索引（树 B / 树 C）、参数名/描述字符串池 160 项

### 7.88.1 一句话结论

本轮把 `FUN_1405edb00`（evalStep）从「322 case 跳跃表」推进到**完整语义**：四条未解析分支全部还原，322 个 case 逐项解析（第八十七轮记为「126 个未解析」的项**全部有归属**），并发现 `desc[+0x08]` 是**单一统一枚举**（0..14）而非「存储类型码 + 导航标签」两套语义。由此纠正第八十七轮「type 4 = double」的判定（实为映射表容器），并把「16 B 描述符 `+0x0C` 未使用」纠正为「索引」。此外首次解析出 `ipdata_pole_adata.cc`（极点自适应数据）模块的两个值访问器、MSVC 红黑树双重索引（树 B / 树 C）、`typecode × 1000 + index` 复合键，以及 160 项参数名/描述字符串池——后者揭示 Pianoteq 的物理模型参数体系（三力度层锤硬度、弦拉伸、同度、阻抗、拾音器、阿里克沃特弦）。

### 7.88.2 ★★★ 四条未解析分支（§7.87.17 遗留项全部解决）

#### 7.88.2.1 `0x1405ef64e` —— 终止出口（原样透传）

```asm
1405ef64e  movups    xmm0, xmmword ptr [r9]      ; xmm0 = in16
1405ef652  mov       rax, rbx                    ; 返回 out
1405ef655  movups    xmmword ptr [rdx], xmm0     ; ★ out16 = in16（原样透传）
1405ef663  ret
```

**★ 语义** ⟹ 当 `step == 6` 或 `id[step] == 0` 时，**把 `in16` 原样复制到 `out16`** ⟹ 链尾不再改变描述符 ⟹ 求值循环的终止状态即最后一次有效结果。

#### 7.88.2.2 `0x1405ef61f` —— 统一出口（正常返回）

```asm
1405ef61f  mov       rdi, qword ptr [rsp + 0x68]  ; 恢复 callee-saved
1405ef624  mov       rax, rbx                     ; ★ 返回 out（rbx）
1405ef627  mov       rsi, qword ptr [rsp + 0x58]
1405ef62c  mov       rbp, qword ptr [rsp + 0x50]
1405ef631  mov       r14, qword ptr [rsp + 0x20]
1405ef636  add       rsp, 0x28
1405ef63a  pop       r15 / r13 / r12 / rbx
1405ef641  ret
```

**★ 语义** ⟹ 所有成功 case 的汇合点，返回 `out16`（`rbx`）。`0x1405ef61c` 是其 3 B 前的入口（`mov qword ptr [rdx], rax` 后直接落到此处）。

#### 7.88.2.3 `0x1405ef031` —— 带日志的失败出口

```asm
1405ef031  mov       r8d, ebp                     ; ★ r8d = id[step]（出错的 id）
1405ef034  lea       rdx, [rip - 0x584c43]        ; ⟶ 0x14006A3F8 = "bad id %d"
1405ef03b  lea       rcx, [rip - 0x584c3e]        ; ⟶ 0x14006A404 = "3GR5"
1405ef042  call      0x14110eb00                  ; ★ logMsg(tag, fmt, id)
1405ef047  mov       qword ptr [rbx], 0           ; desc[+0x00] = NULL
1405ef04e  mov       dword ptr [rbx + 8], 0xd     ; ★ desc[+0x08] = 13（错误哨兵）
1405ef055  jmp       0x1405ef61f
```

**★ ★ ★ `FUN_14110eb00(tag /*rcx*/, fmt /*rdx*/, ...)` = 变参日志函数**：
- `0x14006A3F8` = **`"bad id %d"`**（格式串）
- `0x14006A404` = **`"3GR5"`**（日志通道/类别标签，4 字符）
- 栈帧 `0x1058` B，含 stack cookie

**★ 语义** ⟹ 越界或未定义的 id ⟹ 记录 `"bad id %d"` ⟹ 返回 `{NULL, 13}`。

#### 7.88.2.4 `0x1405ee9bd` —— 静默失败出口

```asm
1405ee9bd  mov       qword ptr [rbx], 0
1405ee9c4  mov       dword ptr [rbx + 8], 0xd     ; ★ 13 = 错误哨兵
1405ee9cb  jmp       0x1405ef61f
```

**★ 语义** ⟹ 所有边界检查失败（`jb` / `jae` / `jge` / `jne` / `je`）的汇合点 ⟹ **不记录日志**直接返回 `{NULL, 13}`。

**★ 【推导】** ⟹ 两种失败路径的区分 ⟹ `0x1405ef031`（**带日志**）用于「id 本身未定义」；`0x1405ee9bd`（**静默**）用于「id 合法但运行期条件不满足」（数组越界、容器为空、类型不匹配）。

#### 7.88.2.5 `FUN_14110ca30` = `assert(file, line)`

多处调用模式统一：

```asm
mov       edx, <行号>
lea       rcx, [rip + <rel32>]      ; ⟶ __FILE__ 字符串
call      0x14110ca30
int3
```

**★ 确证 4 处**：

| 调用点 | 行号 | `__FILE__` 地址 | 文件 |
|---|---|---|---|
| `FUN_14059efb0` @ `0x14059efd3` | **326** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `FUN_14059f030` @ `0x14059f060` | **335** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `FUN_1405efed0` @ `0x1405efee5` | **3434** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| tag 4 sub 0x11E @ `0x1405ef676` | **2970** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| tag 9 @ `0x1405ef664` | **3022** | `0x1400686F8` | `ptq\eng\param_ref.cc` |

### 7.88.3 ★★★ 322 case 全表解析（未解析项归零）

#### 7.88.3.1 表结构确证

| 项 | 值 |
|---|---|
| **索引表** | `0x1405EF9B0`（1 B × 322），取值 `0..201`，**202 个不同值** |
| **偏移表** | `0x1405EF688`（4 B × 202），**202 个不同值** |
| **id → target** | 322 个 id 映射到 **202 个不同 target** |
| **共享 target** | **3 个**：`0x1405EE938`（13 个 id：150..162）、`0x1405EE9BD`（2 个 id：73/74）、`0x1405EF031`（108 个 id）|

#### 7.88.3.2 按 type code 汇总（终版）

| type | id 数 | 语义 | 依据 |
|---|---|---|---|
| **1** | **110** | **float 叶子**（4 B）| `movss` / 直接 `add rax, <off>` |
| **2** | **25** | **int32 叶子**（4 B）| `FUN_1405f38d0` 仅接受 `==2` |
| **3** | **5** | **uint8 叶子**（1 B）| `FUN_1405f3310`：`==3` ⟹ `mov byte ptr [rcx], al` |
| **4** | **50** | **映射表容器**（`vector<int32>` 键 + `vector<float>` 值）| `0x1405ef05a` 分支 |
| **5** | **1** | **`vector<88 B>` 容器**（sub 0x143 / 0x144）| `0x1405ef107` 分支 |
| **6** | **4** | **`vector<float>` 容器**（sub 0x1000+ / 0x11D / 0x11E / 0x11F）| `0x1405ef1bc` 分支 |
| **7** | **2** | **`vector<int32>` 容器**（sub 0x1000+）| `0x1405ef2a1` 分支 |
| **8** | **1** | **`vector<88 B>` 容器**（sub 0x1000+ ⟹ 元素 tag 9）| `0x1405ef2e8` 分支 |
| **11** | **1** | **8 B 结构容器**（2 float，sub 0x12B / 0x12C）| `0x1405ef51d` 分支 |
| **12** | **13** | **40 B 记录**（3 条 @ `obj+0x1968`，sub 0xA3..0xA6）| `0x1405EE938` + `0x1405ef551` |
| **13** | **110** | **错误哨兵**（108 带日志 + 2 静默）| `0x1405ef031` / `0x1405ee9bd` |
| | **322** | | |

**★ ★ ★ 未解析项 = 0** ⟹ 第八十七轮记「126 个未解析（`id[1] = 150..300`）」**全部有归属**：
- **110 个** ⟹ 故意路由到失败出口（type 13）
- **13 个**（150..162）⟹ type 12（40 B 记录）
- **3 个**（279 / 280 / 301）⟹ type 8 / 11 / 6

#### 7.88.3.3 ★★★ 纠正：type 4 = 映射表容器（非 double）

**★ ★ ★ 重大纠正** ⟹ 第八十七轮 §7.87.2.2 记「type 4 = 【推导】double（8 B），50 个 case，同一 80 B 结构内 4 个 case 共享，间距 8 B」。**作废**。

**证据**：`0x1405ef05a` 分支（`in[+0x08] != 0` 时的第一级分派）首条指令即 `cmp ecx, 4` ⟹ **type 4 是容器标签**，其后：
- `id[step] >= 0x1000` ⟹ key
- `call 0x1405a13b0` ⟹ 在 `vector<int32>` 中线性查找 key
- sub-id 0x11D / 0x11E ⟹ 取值

**★ 50 个 type-4 case 的字段偏移规律** ⟹ 与相邻 type-1 字段相差 **8 B**：

| type-1 偏移 | type-4 偏移 | 差 |
|---|---|---|
| `+0xe00` (id 55) | `+0xe08` (id 56) | 8 |
| `+0xea8` (id 57) | `+0xeb0` (id 58) | 8 |
| `+0xb20` (id 61) | `+0xb28` (id 62) | 8 |
| `+0xa58` (id 63) | `+0xa60` (id 64) | 8 |
| `+0xb78` (id 67) | `+0xb80` (id 68) | 8 |
| `+0xbd0` (id 69) | `+0xbd8` (id 70) | 8 |
| `+0x145c` (id 59) | `+0x1460` (id 60) | 4 |
| `+0xc28` (id 53) | `+0xc58` (id 54) | 0x30 |
| `+0xc30` (id 45) | `+0xca8` (id 44) | 0x78 |

**★ 【推导】** ⟹ 一个「参数组」占约 0x50（80 B），内含若干 float 字段与一个 type-4 映射表容器 ⟹ **每个参数组有自己的子参数 ID 映射表**。

#### 7.88.3.4 完整 id 区间划分（tag 0 上下文）

| 区间 | id 数 | 状态 | 说明 |
|---|---|---|---|
| **1..5** | 5 | **有效** | 基础字段（`+0x1AF0` float / `+0x1AE0` int32 / `+0x1AE4` int32 / `+0x1AE8` float / `+0x1C60` int32）|
| **6** | 1 | 无效（带日志）| — |
| **7..72** | 66 | **有效** | 字段索引 |
| **73, 74** | 2 | **无效（静默）** | **★ 第八十七轮遗留项「`id[1]=73/74` 归属」已解决** |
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

**★ ★ ★ 【推导】ID 空间划分的设计意图** ⟹ 每个容器标签的子 ID 占据**互不重叠的专属区间**，且这些区间在 tag 0 上下文下**故意路由到失败出口** ⟹
**⟹ 【推导】** ⟹ 这是**静态命名空间隔离**：编译器/代码生成器把「不同上下文的 ID」放进同一 `uint16` 空间的不同区段，用「当前 tag」消歧 ⟹ **任何跨上下文的 ID 误用都会在编译期/运行期立即暴露** ⟹
**★ 【推导】** ⟹ 285 / 286 / 287 在 tag 6（`0x11D`/`0x11E`/`0x11F`）与 tag 9（283..290）下**含义不同** ⟹ 证实 ID 语义是**标签相关**的。

#### 7.88.3.5 大元素数组（ids 319 / 320）

```asm
; id 319
imul      rax, r8, 0xd0            ; ★ 208 B 元素
add       rax, <const −0xcff3c>
add       rax, r10
; id 320
imul      rax, r8, 0x70            ; ★ 112 B 元素
add       rax, <const −0x6ffa0>
add       rax, r10
```

**★ 【推导】** ⟹ 208 B 与 112 B 元素数组，均返回 tag 1（float）⟹ **【推测】** ⟹ 208 B = 乐器/声部描述，112 B = 参数组描述。
**★ id 305** ⟹ `add rax, rsi`（寄存器加，动态偏移）⟹ **【推导】** ⟹ 运行时计算的偏移。

#### 7.88.3.6 id 280（type 11）

```asm
lea       r9d, [rax - 0x1000]      ; idx = id[step] − 0x1000
lea       eax, [r14 + 1]           ; *step = step + 1
lea       rax, [rdx - 0x8000]      ; 基址 = rdx − 0x8000
lea       rcx, [rax + r8*8]        ; ★ 8 B 元素
```

**★ 语义** ⟹ 8 B 元素数组 ⟹ 返回 tag 11 ⟹ **tag 11 = 8 B 结构 = 2 个 float**（sub 0x12B ⟹ `+0x00`，sub 0x12C ⟹ `+0x04`）✓ 自洽

### 7.88.4 ★★★ 统一类型码枚举 0..14（纠正「两套语义」判定）

**★ ★ ★ 第八十七轮 §7.87.2.2 记「8 种存储类型码」+ §7.87.3.3 记「导航标签 4/5」⟹ 实为同一枚举**：

| 码 | 名称 | 角色 | 叶子/容器 | 消费方式 |
|---|---|---|---|---|
| **0** | 基对象 | 起始状态 | 容器 | `in[+0x00]` = 对象基址 |
| **1** | float | 叶子 | 叶子 | `movss [addr], xmm0` |
| **2** | int32 | 叶子 | 叶子 | `mov [addr], eax` |
| **3** | uint8 | 叶子 | 叶子 | `mov [addr], al` |
| **4** | 映射表 | 容器 | 容器 | `FUN_1405a13b0` 线性查找 key |
| **5** | `vector<88 B>` | 容器 | 容器 | sub 0x143 / 0x144 |
| **6** | `vector<float>` | 容器 | 容器 | sub 0x1000+ / 0x11D / 0x11E / 0x11F |
| **7** | `vector<int32>` | 容器 | 容器 | sub 0x1000+ |
| **8** | `vector<88 B>`（→tag 9）| 容器 | 容器 | sub 0x1000+ ⟹ 元素 tag 9 |
| **9** | 三元结构 | 容器 | 容器 | sub 283..290 |
| **10** | 32 B 扁平结构 | 容器 | 容器 | sub 291..298 |
| **11** | 8 B 结构 | 容器 | 容器 | sub 299..300 |
| **12** | 40 B 记录 | 容器 | 容器 | sub 163..166 + 回退 |
| **13** | **错误哨兵** | 终止 | — | `desc[+0x00] = NULL` |
| **14** | **未解析** | — | — | 仅在类型选择器表 id 161 处出现 |

**★ 【推导】** ⟹ `0x1405ef551` 起 `cmp ecx, 0xc; jne 0x1405ee9bd` ⟹ **tag ≥ 13 作为输入即失败** ⟹
**⟹ tag 14 虽存在于类型选择器表，但 evalStep 不支持导航进入** ⟹ **【推测】** ⟹ 类型 14 的记录在 `obj+0x1968` 数组中占位，但只用于计数/类型统计，不参与求值。

### 7.88.5 ★★★ tag 4 —— 映射表容器（`ipdata_pole_adata`）

#### 7.88.5.1 分派与 step 消耗

```asm
1405ef05a  cmp       ecx, 4
1405ef05d  jne       0x1405ef107
1405ef063  cmp       r14d, 6 / jge 0x1405ee9bd        ; step+1 >= 6 ⟹ 失败
1405ef06d  mov       rdi, qword ptr [r9]             ; rdi = in[+0x00]（容器对象）
1405ef070  mov       esi, 0x1000
1405ef075  cmp       ax, si / jb 0x1405ee9bd          ; ★ id[step] 必须 >= 0x1000
1405ef07e  lea       edx, [rax - 0x1000]              ; key = id[step] − 0x1000
1405ef084  mov       rcx, rdi
1405ef087  call      0x1405a13b0                     ; ★ 线性查找
1405ef08f  cmp       rax, -1 / je 0x1405ee9bd         ; 未找到 ⟹ 失败
1405ef099  movsxd    rax, dword ptr [r15]             ; rax = *step
1405ef0a1  movzx     r8d, word ptr [r12 + rax*2]      ; r8w = id[step]（下一级）
1405ef0a6  cmp       r8w, 0x11d / jne 0x1405ef0cc     ; sub-id 285
1405ef0ac  lea       edx, [rax + 1] / mov [r15], edx  ; ★ *step = step + 1
1405ef0b8  call      0x14059efb0                     ; ★ 一维值数组
1405ef0bd  mov       qword ptr [rbx], rax
1405ef0c0  mov       dword ptr [rbx + 8], 1          ; tag 1
1405ef0cc  cmp       r8w, 0x11e / jne 0x1405ee9bd     ; sub-id 286
1405ef0db  cmp       dword ptr [rdi + 0x48], 1       ; ★ 列数必须 == 1
1405ef0df  jne       0x1405ef676                     ; 断言行 2970（param_ref.cc）
1405ef0e5  inc       eax / mov [r15], eax            ; *step = step + 1
1405ef0f3  call      0x14059f030                     ; ★ 二维值数组 (idx, 0)
1405ef0fb  mov       dword ptr [rbx + 8], 1          ; tag 1
```

**★ tag 4 语义**：

```
tag 4 容器 = PoleAdata 对象
  key = id[step] − 0x1000
  idx = linearFind(keys, key)            // FUN_1405a13b0，未找到 −1
  id[step+1] 决定取哪一组：
    0x11D (285) ⟹ &values1D[idx]            // FUN_14059efb0(obj, idx) ⟹ tag 1
    0x11E (286) ⟹ &values2D[idx * cols + 0] // FUN_14059f030(obj, idx, 0) ⟹ tag 1（需 cols == 1）
    其他        ⟹ 失败
  *step += 2
```

#### 7.88.5.2 `FUN_1405a13b0` = `vector<int32>` 线性查找（0x2E B）

```asm
1405a13b0  mov       r8, qword ptr [rcx]            ; begin
1405a13b3  xor       eax, eax
1405a13b5  mov       r9, qword ptr [rcx + 8]        ; end
1405a13b9  sub       r9, r8
1405a13bc  sar       r9, 2                          ; n = (end − begin) / 4
1405a13c0  test      r9, r9 / je 0x1405a13d6         ; 空 ⟹ −1
1405a13c5  cmp       dword ptr [r8], edx            ; ★ *p == key ?
1405a13c8  je        0x1405a13dd                    ; 命中 ⟹ 返回下标
1405a13ca  inc       rax / add r8, 4
1405a13d1  cmp       rax, r9 / jb 0x1405a13c5
1405a13d6  mov       rax, -1                        ; 未找到
1405a13dd  ret
```

**★ 语义** ⟹ `int64_t FUN_1405a13b0(std::vector<int32>* v, int32_t key)` ⟹ **O(n) 线性搜索，返回下标，未找到 −1** ⟹ **【推导】** ⟹ 键数组规模很小 ⟹ 无需二分。

#### 7.88.5.3 `FUN_14059efb0` = 一维值数组访问

```asm
14059efb4  mov       r8, qword ptr [rcx + 0x18]     ; ★ begin @ +0x18
14059efb8  mov       rax, qword ptr [rcx + 0x20]    ; ★ end   @ +0x20
14059efbc  sub       rax, r8 / sar rax, 2           ; n
14059efc5  cmp       rdx, rax / jae 0x14059efd3     ; 越界 ⟹ 断言
14059efca  lea       rax, [r8 + rdx*4]              ; ★ &values1D[idx]
14059efd3  mov       edx, 0x146                     ; ★ 断言行 326
14059efd8  lea       rcx, [rip - 0x539fff]          ; ⟶ 0x140064FE0 = ipdata_pole_adata.cc
```

#### 7.88.5.4 `FUN_14059f030` = 二维值数组访问（行主序）

```asm
14059f034  mov       r9, qword ptr [rcx + 0x30]     ; ★ begin @ +0x30
14059f038  mov       rax, qword ptr [rcx + 0x38]    ; ★ end   @ +0x38
14059f03c  sub       rax, r9 / sar rax, 2           ; n（总元素数）
14059f043  cmp       rdx, rax / jae 0x14059f060     ; i 越界 ⟹ 断言
14059f048  mov       eax, dword ptr [rcx + 0x48]    ; ★ cols @ +0x48
14059f04b  cmp       r8, rax / jae 0x14059f060      ; j 越界 ⟹ 断言
14059f050  imul      rax, rdx                       ; i × cols
14059f054  add       rax, r8                        ; + j
14059f057  lea       rax, [r9 + rax*4]              ; ★ &values2D[i*cols + j]
14059f060  mov       edx, 0x14f                     ; ★ 断言行 335
14059f065  lea       rcx, [rip - 0x53a08c]          ; ⟶ 0x140064FE0 = ipdata_pole_adata.cc
```

#### 7.88.5.5 ★★★ tag 4 容器对象完整布局（`PoleAdata`）

| 偏移 | 类型 | 语义 | 访问者 |
|---|---|---|---|
| `+0x00` / `+0x08` | `vector<int32>` | **键数组**（线性查找）| `FUN_1405a13b0` |
| `+0x18` / `+0x20` | `vector<float>` | **一维值数组** | `FUN_14059efb0` |
| `+0x30` / `+0x38` | `vector<float>` | **二维值数组**（行主序）| `FUN_14059f030` |
| `+0x48` | int32 | **二维数组列数 `cols`** | `FUN_14059f030` |

**★ ★ ★ 模块归属** ⟹ 两个值访问器的 `__FILE__` 均为 **`ipdata_pole_adata.cc` @ `0x140064FE0`** ⟹
**⟹ 【推导】** ⟹ `ipdata_pole_adata` = **pole adaptive data（极点自适应数据）** ⟹
**⟹ 【推导】** ⟹ 键数组 = 极点/滤波器索引；一维值数组 = 基础极点参数；二维值数组 = **极点随某参数（如力度、键位）变化的自适应表** ⟹
**★ ★ ★ 这是物理模型合成器的核心数据结构** ⟹ **【推测】** ⟹ 钢琴的共振体/弦的极点（谐振频率与阻尼）随音高与力度变化 ⟹ 用二维表做插值 ⟹ **与 §3.87.4 的量化/插值内核形成完整链路** ✓

### 7.88.6 ★★★ tag 5 / 6 / 7 / 8 —— 数组容器

#### 7.88.6.1 tag 5 = `vector<88 B>`（sub 0x143 / 0x144）

```asm
1405ef11a  mov       r8, qword ptr [r9]             ; r8 = 容器对象
1405ef12b  mov       rcx, qword ptr [r8 + 8]        ; end
1405ef136  sub       rcx, qword ptr [r8]            ; − begin
1405ef139  movabs    rax, 0x2e8ba2e8ba2e8ba3        ; ★ ÷88 乘法逆元
1405ef143  imul      rcx
1405ef146  sar       rdx, 4
1405ef151  add       rdx, rax                       ; (n + (n>>63)) >> 4 ⟹ 向下取整
1405ef154  cmp       r9, rdx / jae 0x1405ee9bd      ; 越界 ⟹ 失败
; sub 0x143 (323)
1405ef171  mov       dword ptr [rbx + 8], 1         ; tag 1
1405ef17b  imul      rax, r9, 0x58                  ; ★ idx × 88
1405ef17f  add       rax, qword ptr [r8]            ; + begin
; sub 0x144 (324)
1405ef19c  mov       dword ptr [rbx + 8], 4         ; ★ tag 4（映射表）
1405ef1a6  mov       rax, qword ptr [r8]            ; begin
1405ef1a9  imul      rcx, r9, 0x58                  ; idx × 88
1405ef1ad  add       rax, 8                         ; ★ +0x08
1405ef1b1  add       rcx, rax                       ; begin + 8 + idx×88
```

**★ ★ ★ 88 B 描述与 tag 5 的整合** ⟹ `elem + 0x08` ⟹ **tag 4 映射表** ⟹ **与 §E.6.82 记录的「88 B 描述 `+0x08`/`+0x10` 同一指针」完全吻合** ✓✓✓
**★ 【推导】** ⟹ 88 B 描述 = 参数描述符；`+0x08` 指向它自己的 `PoleAdata` 子参数映射表；sub 0x143 ⟹ `FUN_14059efb0(obj, elem)` ⟹ **注意：`rdx = elem`（88 B 元素地址）被当作 `idx` 传入** ⟹ **【推导】** ⟹ `r8`/`rdi` 在此上下文是 88 B 元素数组对象 ⟹ `FUN_14059efb0(elemArrayObj, elemAddr)` ⟹ **【推测】** ⟹ 此处 `elemAddr` 作为下标语义不合常规 ⟹ **【推导】** ⟹ 更可能是 `rdi` 指向的元素数组基址恰与 `PoleAdata` 布局重合 ⟹ 需进一步验证（列入遗留项）。

#### 7.88.6.2 tag 6 = `vector<float>`（4 个 sub-id 变体）

```asm
; sub >= 0x1000 ⟹ 索引
1405ef1d2  mov       rdx, [rcx] / mov rax, [rcx+8]
1405ef1e0  sub       rax, rdx / sar rax, 2           ; n = size
1405ef1e7  cmp       r8, rax / jae fail              ; 越界
1405ef1f0  lea       rax, [rdx + r8*4]               ; &v[idx]
1405ef1f4  mov       dword ptr [rbx + 8], 1          ; tag 1
; sub == 0x11D (285) ⟹ 元素 0（需 size != 0）
1405ef21b  test      rax, rax / je fail
1405ef224  mov       qword ptr [rbx], rdx            ; begin
1405ef227  mov       dword ptr [rbx + 8], 1
; sub == 0x11E (286) ⟹ 元素 1（需 size > 1）
1405ef24b  cmp       rax, 1 / jbe fail
1405ef255  lea       rax, [rdx + 4]
1405ef259  mov       dword ptr [rbx + 8], 1
; sub == 0x11F (287) ⟹ 元素 2（需 size > 2）
1405ef284  cmp       rax, 2 / jbe fail
1405ef28e  lea       rax, [rdx + 8]
1405ef292  mov       dword ptr [rbx + 8], 1
```

**★ 【推导】** ⟹ 0x11D / 0x11E / 0x11F = 「第 0 / 1 / 2 个元素」的**具名访问器** ⟹ **【推测】** ⟹ 用于 `{min, default, max}` 三元组 ⟹ 与 tag 9 的 12 B 三元结构呼应 ✓

#### 7.88.6.3 tag 7 = `vector<int32>`

```asm
1405ef2b4  mov       rcx, qword ptr [r9]
1405ef2be  mov       rdx, [rcx] / mov rax, [rcx+8]
1405ef2c5  sub       rax, rdx / sar rax, 2           ; n
1405ef2cc  cmp       r8, rax / jae fail
1405ef2d5  lea       rax, [rdx + r8*4]
1405ef2d9  mov       dword ptr [rbx + 8], 2          ; ★ tag 2（int32）
```

#### 7.88.6.4 tag 8 = `vector<88 B>`（⟹ 元素 tag 9）

```asm
1405ef305  movabs    rax, 0x2e8ba2e8ba2e8ba3        ; ÷88
1405ef30f  mov       r8, [rcx] / mov rcx, [rcx+8]
1405ef319  imul      rcx / sar rdx, 4 / add rdx, rax
1405ef32a  cmp       r9, rdx / jae fail
1405ef333  imul      rax, r9, 0x58                  ; idx × 88
1405ef337  mov       dword ptr [rbx + 8], 9          ; ★ tag 9
1405ef33e  add       rax, r8
```

### 7.88.7 ★★★ tag 9 —— 12 B 三元结构（sub 283..290）

#### 7.88.7.1 前置校验

```asm
1405ef352  mov       rcx, qword ptr [r9]            ; 对象
1405ef355  mov       r8, qword ptr [rcx + 8]        ; ★ begin @ +0x08
1405ef359  mov       rax, qword ptr [rcx + 0x10]     ; ★ end   @ +0x10
1405ef35d  sub       rax, r8
1405ef360  and       rax, 0xfffffffffffffffc        ; 4 B 对齐
1405ef364  cmp       rax, 0xc                       ; ★ 必须恰为 12 B（3 个 4 B 元素）
1405ef368  jne       0x1405ef664                    ; ★ 断言行 3022（param_ref.cc）
1405ef36e  add       ebp, 0xfffffee5                ; ebp = id − 0x11B (283)
1405ef374  cmp       ebp, 7 / ja 0x1405ee9bd        ; 8 个 case
1405ef37d  lea       rdx, [rip - 0x5ef384]          ; ImageBase
1405ef387  mov       eax, [rdx + rax*4 + 0x5efaf4]  ; ★ 跳跃表 0x1405EFAF4（4 B × 8）
```

#### 7.88.7.2 跳跃表 `0x1405EFAF4` 与 8 个 case

| 索引 | id | target | 地址表达式 | tag | 语义 |
|---|---|---|---|---|---|
| 0 | **283** | `0x1405EF393` | `mov [rbx], rcx`（对象基址）| **2** | int32 @ `+0x00` |
| 1 | **284** | `0x1405EF3A2` | `lea rax, [rcx + 0x48]` | **2** | int32 @ `+0x48` |
| 2 | **285** | `0x1405EF3B5` | `mov [rbx], r8`（begin）| **1** | float 元素 0 |
| 3 | **286** | `0x1405EF3C4` | `lea rax, [r8 + 4]` | **1** | float 元素 1 |
| 4 | **287** | `0x1405EF3D7` | `lea rax, [r8 + 8]` | **1** | float 元素 2 |
| 5 | **288** | `0x1405EF3EA` | `lea rax, [rcx + 0x20]` | **1** | float @ `+0x20` |
| 6 | **289** | `0x1405EF3FD` | `lea rax, [rcx + 0x24]` | **1** | float @ `+0x24` |
| 7 | **290** | `0x1405EF410` | `vector<32 B>` @ `obj+0x30` | **10** | **★ 容器 case** |

#### 7.88.7.3 case[7]（id 290）—— 容器 case，消耗下一 id

```asm
1405ef410  cmp       r14d, 6 / jge fail
1405ef41a  movsxd    rax, r14d
1405ef422  movzx     edx, word ptr [r12 + rax*2]     ; id[step+1]
1405ef427  cmp       dx, si(0x1000) / jb fail        ; ★ 必须 >= 0x1000
1405ef430  lea       eax, [r14 + 1] / mov [r15], eax ; ★ *step = step + 1
1405ef434  sub       edx, esi                        ; idx = id − 0x1000
1405ef439  mov       r8, qword ptr [rcx + 0x30]      ; ★ begin @ +0x30
1405ef43d  mov       rax, qword ptr [rcx + 0x38]     ; ★ end   @ +0x38
1405ef444  sub       rax, r8 / sar rax, 5            ; ★ n = size / 32
1405ef448  cmp       rdx, rax / jae fail
1405ef451  shl       rdx, 5 / add rdx, r8
1405ef458  mov       dword ptr [rbx + 8], 0xa        ; ★ tag 10
```

**★ ★ ★ tag 9 → tag 10 转移确证** ⟹ `vector<32 B>` 的元素是 tag 10 结构 ✓

#### 7.88.7.4 tag 9 对象布局

| 偏移 | 类型 | 语义 |
|---|---|---|
| `+0x00` | int32 | （id 283）|
| `+0x08` / `+0x10` | ptr / ptr | **3 元素 4 B 数组** begin/end（必须恰为 12 B）|
| `+0x20` | float | （id 288）|
| `+0x24` | float | （id 289）|
| `+0x30` / `+0x38` | ptr / ptr | **`vector<32 B>`** begin/end |
| `+0x48` | int32 | （id 284）|

**★ 【推导】** ⟹ 3 元素数组 + 2 个 float + 1 个 `vector<32 B>` + 2 个 int32 ⟹ **【推测】** ⟹ 「参数组」结构：3 个基础值 + 2 个辅助值 + 一组子参数表。

### 7.88.8 ★★★ tag 10 —— 32 B 扁平结构（sub 291..298）

```asm
1405ef467  cmp       ecx, 0xa
1405ef473  add       ebp, 0xfffffedd                ; ebp = id − 0x123 (291)
1405ef479  cmp       ebp, 7 / ja fail
1405ef48c  mov       eax, [rdx + rax*4 + 0x5efb14]  ; ★ 跳跃表 0x1405EFB14（4 B × 8）
```

**★ 跳跃表 `0x1405EFB14` 与 8 个 case**：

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

**★ ★ ★ tag 10 结构布局（32 B）**：

```
+0x00  float  f0    (id 291)
+0x04  float  f1    (id 292)
+0x08  float  f2    (id 295)
+0x0C  float  f3    (id 296)
+0x10  int32  i0    (id 293)
+0x14  int32  i1    (id 294)
+0x18  int32  i2    (id 297)
+0x1C  int32  i3    (id 298)
```

**★ ★ ★ 【推导】** ⟹ **32 B = 4 float + 4 int32** ⟹ **这正是 §E.6.82 记录的 88 B 描述中 `+0x40`/`+0x48`/`+0x50` 三个 `vector<32 B>` 的元素类型** ✓✓✓
**★ 【推导】** ⟹ 跳跃表顺序非单调（`291,292,293,294,295,296,297,298` 映射到 `0,1,4,5,2,3,6,7`）⟹ **【推导】** ⟹ 代码生成器按「先全部 float 后全部 int32」分组，跳跃表按类型聚类 ⟹ **编译器优化痕迹**。

### 7.88.9 ★★★ tag 11 / tag 12

#### 7.88.9.1 tag 11 = 8 B 结构（sub 299 / 300）

```asm
1405ef522  mov       rcx, qword ptr [r9]
1405ef525  sub       ebp, 0x12b                     ; ebp = id − 299
1405ef52b  je        0x1405ef542                    ; id 299
1405ef52d  cmp       ebp, 1 / jne fail              ; id 300
; id 299
1405ef542  mov       qword ptr [rdx], rcx           ; +0x00
1405ef545  mov       dword ptr [rdx + 8], 1         ; tag 1
; id 300
1405ef536  lea       rax, [rcx + 4]                 ; +0x04
1405ef53a  mov       dword ptr [rdx + 8], ebp       ; ★ ebp == 1 ⟹ tag 1
1405ef53d  jmp       0x1405ef61c
```

**★ 布局** ⟹ `{float a @ +0x00 (id 299); float b @ +0x04 (id 300)}` = **8 B**

#### 7.88.9.2 tag 12 = 40 B 记录（sub 163..166 + 回退）

```asm
1405ef551  cmp       ecx, 0xc
1405ef554  jne       0x1405ee9bd                    ; ★ tag >= 13 ⟹ 失败
1405ef55a  mov       rdi, qword ptr [r9]
1405ef55d  mov       ecx, ebp
1405ef55f  sub       ecx, 0xa3                      ; ecx = id − 163
1405ef565  je        0x1405ef648                    ; id 163 ⟹ +0x04
1405ef56b  sub       ecx, 1 / je 0x1405ef642        ; id 164 ⟹ +0x08
1405ef574  sub       ecx, 1 / je 0x1405ef611        ; id 165 ⟹ +0x0C
1405ef57d  cmp       ecx, 1 / je 0x1405ef593        ; id 166 ⟹ 容器路径
1405ef582  call      0x1405efed0                    ; ★ 全局单例
1405ef587  mov       edx, ebp                       ; key = id
1405ef589  mov       rcx, rax
1405ef58c  call      0x1405e9d00                    ; ★ 红黑树查找（树 C）
```

**★ 4 个显式 case**：

| id | target | 偏移 | tag | 语义 |
|---|---|---|---|---|
| **163** | `0x1405ef648` | `+0x04` | 2 | int32 |
| **164** | `0x1405ef642` | `+0x08` | 2 | int32 |
| **165** | `0x1405ef611` | `+0x0C` | 2 | int32 |
| **166** | `0x1405ef593` | 容器路径 | — | 见下 |

**★ id 166 容器路径**：

```asm
1405ef593  cmp       r14d, 6 / jge fail
1405ef5a5  movzx     ebp, word ptr [r12 + rax*2]     ; id[step+1]
1405ef5aa  cmp       bp, 0x1000 / jb fail            ; 必须 >= 0x1000
1405ef5b7  mov       dword ptr [r8], eax             ; *step = step + 1
1405ef5ba  call      0x1405efed0                    ; 全局单例
1405ef5bf  mov       edx, dword ptr [rdi]            ; ★ typecode = 记录[+0x00]
1405ef5c1  mov       r8d, ebp / sub r8d, esi         ; index = id − 0x1000
1405ef5ca  call      0x1405e9c70                    ; ★ 红黑树查找（树 B，复合键）
```

**★ id 166 之后的公共尾部**（`0x1405ef5cf`）：

```asm
1405ef5cf  mov       rcx, rax                       ; rcx = desc16（红黑树返回）
1405ef5d2  test      rax, rax / je fail             ; NULL ⟹ 失败
1405ef5db  mov       eax, dword ptr [rdi]           ; eax = 记录[+0x00]（期望类型码）
1405ef5dd  cmp       dword ptr [rcx + 8], eax       ; ★ desc16[+0x08] 必须 == 期望类型码
1405ef5e0  jne       fail
1405ef5e6  movsxd    rdx, dword ptr [rcx + 0xc]     ; ★ desc16[+0x0C] = 索引
1405ef5ea  mov       rcx, qword ptr [rdi + 0x10]    ; begin
1405ef5ee  mov       rax, qword ptr [rdi + 0x18]    ; end
1405ef5f5  sar       rax, 2                         ; n
1405ef5f9  cmp       edx, eax / jge fail
1405ef601  lea       rcx, [rcx + rdx*4]
1405ef605  mov       qword ptr [rbx], rcx
1405ef608  mov       dword ptr [rbx + 8], 1         ; tag 1
```

**★ ★ ★ 重大纠正** ⟹ 第八十七轮 §7.87.2.1 记「16 B 描述符 `+0x0C` 未使用」。**作废** ⟹ **`+0x0C` = 索引**（在 tag 12 回退路径中用作 `[rdi+0x10]` float 向量的下标）。

#### 7.88.9.3 40 B 记录布局

| 偏移 | 类型 | 语义 | 证据 |
|---|---|---|---|
| **`+0x00`** | int32 | **类型码**（扫描键 / 期望类型码）| `cmp [rax], r9d` / `mov eax, [rdi]` |
| `+0x04` | int32 | （id 163）| `0x1405ef648` |
| `+0x08` | int32 | （id 164）| `0x1405ef642` |
| `+0x0C` | int32 | （id 165）| `0x1405ef611` |
| `+0x10` / `+0x18` | ptr / ptr | **`vector<float>`** begin/end | `0x1405ef5ea` / `0x1405ef5ee` |
| `+0x20..+0x27` | — | 未解析（8 B）| — |

**★ 尺寸核对** ⟹ `4×4 + 2×8 + 8 = 16 + 16 + 8 = 40 B` ✓

### 7.88.10 ★★★ `FUN_1405f2320` —— 12 项类型选择器表（§7.87.17 遗留项已解决）

```asm
1405f2320  xor       eax, eax
1405f2322  lea       r8, [rip + 0xf83317]          ; ⟶ 0x141575640（.data 节）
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

**★ ★ ★ 表 @ `0x141575640`（`.data` 节 RVA `0x1575640`），12 项 × 8 B = `{int32 id; int32 typecode}`**：

| 索引 | id | typecode | 索引 | id | typecode |
|---|---|---|---|---|---|
| 0 | **151** | **1** | 6 | **157** | **8** |
| 1 | **152** | **2** | 7 | **158** | **6** |
| 2 | **153** | **3** | 8 | **159** | **7** |
| 3 | **154** | **4** | 9 | **160** | **9** |
| 4 | **155** | **11** | 10 | **161** | **14** |
| 5 | **156** | **12** | 11 | **162** | **10** |

**★ ★ ★ 语义** ⟹ `FUN_1405f2320(id)` ⟹ **把 id（151..162）翻译成类型码** ⟹ 未找到返回 0。
**★ 【推导】** ⟹ ids 151..162 是**类型选择器**：每个 id 选一种类型码 ⟹ 12 种可选类型（1,2,3,4,6,7,8,9,10,11,12,14）。
**★ 【推导】** ⟹ 缺失的类型码 5 与 13 ⟹ 5 是 `vector<88 B>`（无独立记录类型）/ 13 是错误哨兵 ⟹ **自洽**。
**★ 【推导】** ⟹ §7.87.17 遗留项「`FUN_1405f2320` 12 类型码」**已解决** ⟹ 实为 12 项查找表。

### 7.88.11 ★★★ tag 12 扫描语义 —— 3 条 40 B 记录 @ `obj+0x1968`

```asm
; 0x1405EE938（ids 150..162 共享）
1405ee938  mov       ecx, ebp
1405ee93a  call      0x1405f2320                    ; ★ r9d = 类型码
1405ee93f  mov       r9d, eax
1405ee942  cmp       r14d, 6 / jge fail
1405ee948  movzx     eax, word ptr [r12 + r13*2 + 2] ; ★ id[step+1]
1405ee953  cmp       ax, 0x1000 / jb fail            ; 必须 >= 0x1000
1405ee958  lea       ecx, [r13 + 2]
1405ee95c  mov       dword ptr [r15], ecx           ; ★ *step = step + 2（消费两个 id）
1405ee95f  lea       edx, [rax - 0x1000]            ; n = id[step+1] − 0x1000
1405ee965  cmp       ebp, 0x96 / jne 0x1405ee993     ; ★ id == 150 特殊路径
; --- id 150：绝对索引 ---
1405ee96d  cmp       edx, 3 / jge fail               ; ★ n < 3
1405ee972  lea       rcx, [rax + rax*4]             ; (0x1000+n) × 5
1405ee976  mov       dword ptr [rbx + 8], 0xc       ; tag 12
1405ee97d  mov       rax, qword ptr [rdi]           ; 对象基址
1405ee980  lea       rcx, [rcx - 0x4cd3]            ; − 0x4CD3
1405ee987  lea       rcx, [rax + rcx*8]             ; ★ obj + 0x1968 + 40·n
; --- ids 151..162：按类型码筛选第 n 个 ---
1405ee993  mov       r10, qword ptr [rdi]           ; 对象基址
1405ee996  xor       r8d, r8d                       ; i = 0
1405ee999  xor       ecx, ecx                       ; k = 0
1405ee99b  lea       rax, [r10 + 0x1968]            ; ★ p = obj + 0x1968
.loop:
1405ee9a2  cmp       dword ptr [rax], r9d           ; ★ p->typecode == 期望类型码 ?
1405ee9a5  jne       0x1405ee9ad
1405ee9a7  test      edx, edx / je 0x1405ee9d0       ; ★ 剩余 n == 0 ⟹ 命中
1405ee9ab  dec       edx                            ; n--
.next:
1405ee9ad  inc       r8d / inc rcx
1405ee9b3  add       rax, 0x28                      ; ★ p += 40 B
1405ee9b7  cmp       rcx, 3 / jl .loop               ; ★ 最多 3 条记录
1405ee9bd  ; 失败 ⟹ {NULL, 13}
1405ee9d0  movsxd    rax, r8d
1405ee9d3  mov       dword ptr [rbx + 8], 0xc       ; tag 12
1405ee9da  lea       rax, [rax + rax*4]             ; i × 5
1405ee9de  lea       rax, [rax + 0x32d]             ; + 0x32D
1405ee9e5  lea       rax, [r10 + rax*8]             ; ★ obj + 0x1968 + 40·i
```

**★ ★ ★ 两种寻址模式**：

| 模式 | id | 语义 |
|---|---|---|
| **绝对索引** | **150** | `record[n]`，n ∈ {0,1,2} ⟹ `obj + 0x1968 + 40·n` |
| **类型筛选** | **151..162** | 第 n 个 `typecode == FUN_1405f2320(id)` 的记录 ⟹ **（类型, 序号）二元寻址** |

**★ ★ ★ 【推导】设计意图** ⟹ 「按类型码 + 序号」寻址比「按全局索引」更**稳定**：新增或删除某类型的记录不会影响其他类型的寻址 ⟹ **参数系统的可扩展性设计** ⟹
**★ 【推导】** ⟹ 3 条记录 ⟹ **【推测】** ⟹ 3 个效果器槽 / 3 个声部 / 3 个力度层（与 `HardMin`/`HardMed`/`HardMax` 呼应）。

**★ 布局连贯性核对** ⟹ `0x1968 + 3×0x28 = 0x1968 + 0x78 = 0x19E0` ⟹ 记录数组止于 `0x19E0` ⟹ 下一字段 `+0x19E4`（id 252，int32）✓ **自洽**

### 7.88.12 ★★★ `FUN_1405efed0` —— 全局单例访问器

```asm
1405efed0  sub       rsp, 0x28
1405efed4  mov       rax, qword ptr [rip + 0xff123d] ; ⟶ 0x1415E1118（全局单例）
1405efedb  test      rax, rax / je 0x1405efee5
1405efee0  add       rsp, 0x28 / ret
1405efee5  mov       edx, 0xd6a                      ; ★ 断言行 3434
1405efeea  lea       rcx, [rip - 0x5877f9]           ; ⟶ 0x1400686F8 = ptq\eng\param_ref.cc
1405efef1  call      0x14110ca30
1405efef6  int3
```

**★ 语义** ⟹ `Obj* FUN_1405efed0()` ⟹ 返回全局单例 `0x1415E1118`（§E.6.82 已记录）⟹ 为 NULL 则断言。
**★ 断言行 3434** ⟹ §E.6.126 已记录 ✓ **归属确证为 `param_ref.cc`**。

### 7.88.13 ★★★ 红黑树双重索引（树 C / 树 B）

#### 7.88.13.1 `FUN_1405e9d00` —— 树 C 单键查找

```asm
1405e9d04  mov       r9, qword ptr [rcx + 0x3aa8]    ; ★ 树 C 根 @ +0x3AA8
1405e9d0b  mov       r10, rcx
1405e9d0e  mov       r8, r9
1405e9d11  mov       rax, qword ptr [r9 + 8]        ; node = root->_Parent?
1405e9d15  cmp       byte ptr [rax + 0x19], 0        ; ★ node->_Isnil == 0 ?
1405e9d19  jne       0x1405e9d37
.loop:
1405e9d20  cmp       dword ptr [rax + 0x1c], edx     ; ★ node->_Key >= key ?
1405e9d23  jge       0x1405e9d2b
1405e9d25  add       rax, 0x10                       ; ★ 右子树 @ +0x10
1405e9d29  jmp       0x1405e9d2e
1405e9d2b  mov       r8, rax                          ; 记录候选（lower_bound）
1405e9d2e  mov       rax, qword ptr [rax]            ; ★ 左子树 @ +0x00
1405e9d31  cmp       byte ptr [rax + 0x19], 0
1405e9d35  je        0x1405e9d20
1405e9d37  cmp       byte ptr [r8 + 0x19], 0 / jne fail    ; 哨兵
1405e9d3e  cmp       edx, dword ptr [r8 + 0x1c] / jl fail   ; key < 候选 ⟹ 未找到
1405e9d44  cmp       r8, r9 / je fail                 ; 仍是根 ⟹ 未找到
1405e9d49  mov       rdx, qword ptr [r10 + 0x3a90]   ; ★ vector<16 B> @ +0x3A90
1405e9d50  mov       rax, qword ptr [r10 + 0x3a98]   ; end @ +0x3A98
1405e9d57  movsxd    rcx, dword ptr [r8 + 0x20]      ; ★ node->_Val = 下标
1405e9d5e  sub       rax, rdx / sar rax, 4           ; n = size / 16
1405e9d62  cmp       rax, rcx / jbe 0x1405e9d7a       ; 越界 ⟹ noreturn
1405e9d67  add       rcx, rcx
1405e9d6a  lea       rax, [rdx + rcx*8]              ; ★ &vec[idx]（16 B 元素）
1405e9d72  ret
1405e9d7a  call      0x14022bff0 / int3              ; ★ noreturn（越界报告）
```

#### 7.88.13.2 ★★★ MSVC `_Tree_node` 布局确证

| 偏移 | 字段 | 证据 |
|---|---|---|
| `+0x00` | `_Left` | `mov rax, [rax]`（左子树）|
| `+0x08` | `_Parent` | `mov rax, [r9 + 8]` |
| `+0x10` | `_Right` | `add rax, 0x10` |
| `+0x18` | `_Color`（int32）| — |
| **`+0x19`** | **`_Isnil`（bool）** | `cmp byte ptr [rax + 0x19], 0` |
| **`+0x1C`** | **`_Key`（int32）** | `cmp dword ptr [rax + 0x1c], edx` |
| **`+0x20`** | **`_Val`（int32 下标）** | `movsxd rcx, dword ptr [r8 + 0x20]` |

**★ ★ ★ 【推导】** ⟹ **标准 MSVC `std::map` 节点布局**（`_Tree_node` 4 B 对齐变体）⟹
**⟹ 【推导】** ⟹ 查找算法是 `lower_bound` 语义：沿树下降，`node->_Key >= key` 时记录候选并走左子树，否则走右子树 ⟹ 最后校验 `key >= 候选._Key` 且候选非根 ⟹ **精确匹配** ✓

#### 7.88.13.3 `FUN_1405e9c70` —— 树 B 复合键查找

```asm
1405e9c74  imul      r9d, edx, 0x3e8                 ; ★ typecode × 1000
1405e9c7e  add       r9d, r8d                         ; ★ + index ⟹ 复合键
1405e9c81  mov       r8, qword ptr [rcx + 0x3ab8]    ; ★ 树 B 根 @ +0x3AB8
...（同 FUN_1405e9d00 的红黑树查找逻辑）
1405e9cbe  movsxd    rcx, dword ptr [rdx + 0x20]     ; node->_Val
```

**★ ★ ★ 复合键 = `typecode × 1000 + index`** ⟹ **【推导】** ⟹ `typecode ∈ [0, 2^31/1000]`，`index ∈ [0, 999]` ⟹ **每种类型最多 1000 个实例** ⟹
**★ 【推导】** ⟹ 与 tag 12 的「（类型, 序号）」语义一致，但用**红黑树**而非 3 元素线性扫描 ⟹ **【推导】** ⟹ 树 B 的规模远大于 3。

#### 7.88.13.4 ★★★ 两棵树的分工

| 树 | 根地址 | 查找函数 | 键 | 用途 |
|---|---|---|---|---|
| **树 C** | `obj+0x3AA8` | `FUN_1405e9d00(obj, key)` | **单键**（id 直接）| 按参数 ID 查描述符 |
| **树 B** | `obj+0x3AB8` | `FUN_1405e9c70(obj, typecode, index)` | **`typecode × 1000 + index`** | 按（类型, 槽位）查描述符 |

**★ ★ ★ 【推导】** ⟹ 两棵树都返回 `obj+0x3A90` 处 `vector<16 B>` 的元素地址 ⟹ **即 §3.87.2.1 的「16 B 值位置描述符」** ⟹
**★ 【推导】设计意图** ⟹ 双重索引支持两种寻址方式：外部（用户可见参数 ID）与内部（类型 + 槽位）⟹ **【推测】** ⟹ 树 C 供 GUI/宿主自动化使用，树 B 供引擎内部使用 ⟹ **★ 解耦「参数标识」与「参数存储位置」** ✓

### 7.88.14 ★★★ 参数名 / 描述字符串池（160 项）

**★ 字符串池位于 `.text` 尾部 / `.rdata` 交界（`0x140068780` 起），成对排列 `{完整描述名, 短标识}`**：

#### 7.88.14.1 引擎 / 全局

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `Sample Rate` | `SRate` | 采样率 |
| `Internal Sample Rate` | `ISRate` | 内部采样率 |
| `Max Polyphony` | `Polyphon` | 最大复音数 |
| `Polyphony Cpu` | `PolyC` | 复音 CPU 占用 |
| `Multicore Rendering` | `MCRen` | 多核渲染 |

#### 7.88.14.2 踏板（Pedal）

| 短标识 | 语义 | 短标识 | 语义 |
|---|---|---|---|
| `Pdl` | Pedal（踏板总称）| `SustP` | Sustain Pedal（延音踏板）|
| `SoftP` | Soft Pedal（柔音踏板）| `SostP` | Sostenuto Pedal（选择延音踏板）|
| `SSosP` | **【推测】** Second Sostenuto | `HarmP` | Harmonic Pedal（泛音踏板）|
| `LutStp` = `Lute Stop Pedal` | 鲁特琴止音踏板 | `Thunder` = `Thunder Pedal` | 雷声踏板 |

**★ 【推导】** ⟹ 6 种踏板 ⟹ **【推测】** ⟹ `SSosP` = 「Second Sostenuto」或「Sustain + Sostenuto」组合 ⟹ 需进一步确认。

#### 7.88.14.3 ★★★ 击弦锤硬度 —— 三力度层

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

**★ ★ ★ 【推导】** ⟹ **Piano / Mezzo / Forte 三层力度曲线** ⟹ 物理模型中锤硬度随力度分层插值 ⟹ `HardMin` / `HardMed` / `HardMax` 命名直接对应「最小 / 中 / 最大力度」⟹
**★ 【推导】** ⟹ 每个力度层有 `Fine` 精细调节 ⟹ **【推测】** ⟹ 精细参数是「相对微调」，主参数是「绝对值」⟹ 与 §3.87.4 的量化机制配合。

#### 7.88.14.4 ★★★ 乐器族适用性标注

| 参数 | 适用乐器（分号分隔）|
|---|---|
| `Mallet Hardness Piano` | `vibra;xylo;celeste`（颤音琴 / 木琴 / 钢片琴）|
| `Plucking Brightness Piano` | `harp;guitar;harpsichord;sawtooth`（竖琴 / 吉他 / 羽管键琴 / 锯齿波）|
| `Plucking Point` | `harp;guitar;harpsichord` |

**★ ★ ★ 【推导】** ⟹ 参数带有「适用乐器集」元数据 ⟹ **三种激励模型**：锤击（hammer）/ 敲击（mallet）/ 拨弦（plucking）⟹
**★ 【推导】** ⟹ 同一参数名（如 `Hardness`）在不同乐器族下对应不同物理量 ⟹ 钢琴 = 锤硬度，木琴 = 槌硬度，竖琴 = 拨弦亮度 ⟹ **统一 UI 抽象 + 差异化物理实现** ✓

#### 7.88.14.5 弦 / 共鸣 / 拉伸

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `Stretch` | — | 弦拉伸（不谐和性）|
| `Stretch Points` | `StchPt` | 拉伸点 |
| `Stretch tuning roughness` | `InhRou` | 拉伸调音粗糙度（**Inharmonicity Roughness**）|
| `Length` / `Strings Length Fine` | `LengthF` | 弦长 |
| `SympaRes` / `Sympathetic Resonance Fine` | `SympaF` | **交感共鸣**（相邻弦共振）|
| `Duplex Scale` | `DuplexF` | **双倍音阶弦** |
| — | `Aliquot Strings` | **阿里克沃特弦**（高音区额外弦）|

**★ ★ ★ 【推导】** ⟹ `Duplex Scale` 与 `Aliquot Strings` 是真实三角钢琴的弦列结构 ⟹ **【推测】** ⟹ 高音区每个音有 3 根弦（trichord），其中一根不击弦仅作共鸣（aliquot）⟹ Pianoteq 对此建模 ⟹ **物理模型的精细度** ✓
**★ 【推导】** ⟹ `InhRou` = **Inharmonicity Roughness** ⟹ 弦的刚度导致泛音偏离整数倍 ⟹ 拉伸调音（stretch tuning）⟹ **钢琴调律的核心物理** ✓

#### 7.88.14.6 同度 / 直接声 / 传导

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `Unison` / `Unison Fine` | `Unis` / `UnisF` | 同度（多弦同音）|
| — / `Unison Balance Fine` | `UnisB` / `UnisBF` | 同度平衡 |
| `Direct Sound` / `Direct Sound Fine` | `DirSnd` / `DirSF` | 直接声 |
| — | `Cond` / `CondS` | **传导（Conductivity）** |
| — | `Virt` | **虚拟（Virtual）** |

#### 7.88.14.7 音色演化（Blooming）

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `Charact` / `Character Fine` | `CharacF` | 音色特征 |
| `BloomE` / `Blooming Energy Fine` | `BloomEF` | **泛音绽放能量** |
| `BloomI` / `Blooming Inertia Fine` | `BloomIF` | **泛音绽放惯性** |

**★ ★ ★ 【推导】** ⟹ **Blooming = 泛音随时间「绽放」** ⟹ 钢琴击弦后高频泛音衰减快、低频泛音衰减慢 ⟹ 音色随时间变暗 ⟹ 用 **Energy（能量）+ Inertia（惯性）** 两个参数描述这一时变过程 ⟹ **【推测】** ⟹ 一阶低通滤波器的两个系数 ⟹ **★ 物理模型中的时变泛音包络** ✓

#### 7.88.14.8 噪声 / 击弦点

| 完整描述 | 短标识 |
|---|---|
| `Hammer` / `Hammer Noise Fine` | `HammerF` |
| `Mallet Noise` / `Plucking Noise` | — |
| `HamT` / `Hammer Noise Tone` / `Hammer Tone Fine` | `HamTF` |
| `Mallet Tone` / `Plucking Noise Tone` | — |
| `StrikeP` / `Strike Point Fine` | — |
| `Plucking Point` / `Pinch Harmonic Point Fine` | `PinchHPF` |

**★ 【推导】** ⟹ `PinchHPF` = **Pinch Harmonic Point Fine** ⟹ 拨弦泛音（pinch harmonic）位置 ⟹ 吉他技巧建模。

#### 7.88.14.9 拾音器 / Clavinet（电声乐器）

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `PickS` / `Pickup Symmetry Fine` | `PickSF` | 拾音器对称性 |
| `PickD` / `Pickup Distance Fine` | `PickDF` | 拾音器距离 |
| `ClvMicL` / `Guitar Low Pickup` | — | 吉他低拾音器 |
| — / `Guitar High Pickup` | — | 吉他高拾音器 |
| `Clavinet AB` | `ClavAB` | Clavinet AB 拾音器组合 |
| `Clavinet CD` | `ClavCD` | Clavinet CD 拾音器组合 |
| `Clavinet Brilliant` | `ClavBril` | Clavinet 明亮 |
| `Clavinet Treble` | `ClavTreb` | Clavinet 高音 |
| `Clavinet Medium` | `ClavMed` | Clavinet 中音 |
| `Clavinet Soft` | `ClavSoft` | Clavinet 柔和 |
| — | `SoftLv` | 柔和电平 |

**★ 【推导】** ⟹ Clavinet 的 AB / CD 拾音器组合是真实 Hohner Clavinet 的两套拾音器配置 ⟹ Pianoteq 对其建模 ⟹ **【推测】** ⟹ AB 与 CD 可独立混合 ⟹ 4 个开关参数。

#### 7.88.14.10 阻抗 / 衰减 / 其他

| 完整描述 | 短标识 | 语义 |
|---|---|---|
| `Imped` / `Impedance Fine` | `ImpedF` | 阻抗 |
| `Impedance Cutoff` / `Impedance Cutoff Fine` | `CutF` | 阻抗截止频率 |
| `Impedance Slope` | `Slope` | 阻抗斜率 |
| `QFact` / `Q Factor Fine` | `QFactF` | **Q 值（品质因数）** |
| `Decay Cutoff` / `Decay Slope` | — | 衰减截止 / 斜率 |
| `Spectrum Profile` / `Profil Fine` | `Profil` / `Prof` / `ProfF` | 频谱轮廓 |
| `Volume` / `Volume Fine` | `Volum` / `VolumF` | 音量 |
| — | `EffGain` | 效果增益 |
| — | `StWidth` | 立体声宽度 |
| — | `Diap` | **Diapason（管风琴音栓）** |
| — | `Rattle` | 嘎吱声（钢琴机械噪声）|
| — | `BuffStp` | **【推测】** Buffer Step |
| — | `Celes` / `Gliss` / `Mozart` | 音色/效果名 |
| — | `RevSus` | 混响延音 |
| — | `PBend` / `AfTouch` / `Bow` | 弯音 / 触后 / 弓 |
| `External Audio Mix` / `External Audio Tone` | `InMix` / `InTone` | 外部音频混合 / 音色 |
| — | `Quad` | 四声道 |

**★ 【推导】** ⟹ `QFact` / `QFactF` = **Q 因子** ⟹ 谐振器的品质因数 ⟹ 与 §7.88.5 的极点自适应数据直接对应 ⟹ **谐振器参数 = 极点（频率 + Q）** ✓

### 7.88.15 新增函数 / 常量 / 断言 / 字符串

**新增函数语义**：

| 地址 | 语义 |
|---|---|
| `FUN_1405a13b0` | `int64_t linearFind(std::vector<int32>* v, int32_t key)` ⟹ O(n) 线性查找，返回下标，未找到 −1（0x2E B）|
| `FUN_14059efb0` | `float* values1D(PoleAdata* obj, uint64_t idx)` ⟹ `&obj[+0x18][idx]`；断言行 326（`ipdata_pole_adata.cc`）|
| `FUN_14059f030` | `float* values2D(PoleAdata* obj, uint64_t i, uint64_t j)` ⟹ `&obj[+0x30][i*cols + j]`，`cols = obj[+0x48]`；断言行 335 |
| `FUN_1405f2320` | `int32_t typecodeOf(int32_t id)` ⟹ 查 `0x141575640` 处 12 项表，未找到返回 0（0x31 B）|
| `FUN_1405efed0` | `Obj* globalSingleton()` ⟹ 返回 `0x1415E1118`；NULL ⟹ 断言行 3434（`param_ref.cc`）|
| `FUN_1405e9d00` | `desc16* treeLookupC(Obj* obj, int32_t key)` ⟹ 树 C（`obj+0x3AA8`）红黑树查找 ⟹ 返回 `obj+0x3A90` 处 `vector<16 B>` 元素 |
| `FUN_1405e9c70` | `desc16* treeLookupB(Obj* obj, int32_t typecode, int32_t index)` ⟹ 树 B（`obj+0x3AB8`）复合键 `typecode×1000+index` 查找 |
| `FUN_14110eb00` | `void logMsg(const char* tag, const char* fmt, ...)` ⟹ 变参日志（栈帧 `0x1058` B，含 stack cookie）|
| `FUN_14110ca30` | `void assertFail(const char* file, int line)` ⟹ noreturn + `int3` |
| `FUN_14022bff0` | 越界报告（noreturn）|

**新增常量与数据地址**：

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

**新增字符串**：

| 地址 | 内容 | 用途 |
|---|---|---|
| `0x14006A3F8` | `"bad id %d"` | 无效 id 日志格式串 |
| `0x14006A404` | `"3GR5"` | 日志通道标签 |
| `0x1400686F8` | `"ptq\eng\param_ref.cc"` | 断言 `__FILE__`（**本轮再次确证**）|
| `0x140064FE0` | `"ipdata_pole_adata.cc"` | 断言 `__FILE__`（**新模块**）|
| `0x140068780`–`0x140069080` | 160 个参数名/描述字符串 | 参数名池 |

**新增断言行号**：**326**、**335**（`ipdata_pole_adata.cc`）、**2970**、**3022**（`param_ref.cc`）⟹ 累计 24 个：128、143、176、194、251、257、**326**、**335**、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、**2970**、**3022**、3434。

### 7.88.16 对旧结论的纠正（汇总）

| # | 旧结论 | 出处 | 本轮纠正 |
|---|---|---|---|
| 1 | type 4 = 【推导】double（8 B），50 个 case | §7.87.2.2 | **作废** ⟹ **映射表容器**（`vector<int32>` 键 + `vector<float>` 值，线性查找）|
| 2 | 16 B 描述符 `+0x0C` 未使用 | §7.87.2.1 | **作废** ⟹ **`+0x0C` = 索引**（tag 12 回退路径中作 float 向量下标）|
| 3 | 126 个未解析 case（`id[1] = 150..300`）| §7.87.2.2 | **归零** ⟹ 110 个路由到失败出口（type 13）+ 13 个 type 12 + 3 个 type 8/11/6 |
| 4 | `id[1] = 73/74` 归属未还原（推测在 `0x1405ef05a` 树路径）| §7.87.17 | **已解决** ⟹ tag 0 上下文下的**静默无效 id**（→ `0x1405ee9bd`）|
| 5 | 「8 种存储类型码」+「导航标签 4/5」两套语义 | §7.87.2.2 / §7.87.3.3 | **统一** ⟹ 单一枚举 0..14，角色由消费者决定 |
| 6 | float = 108 个 case | §7.87.2.2 | **修正为 110** |
| 7 | `FUN_1405f2320` 的「12 类型码」语义未还原 | §7.87.17 | **已解决** ⟹ 12 项 `{id, typecode}` 查找表 @ `0x141575640` |
| 8 | `FUN_1405edb00` 的 `0x1405ef05a` / `0x1405ef031` / `0x1405ef61f` / `0x1405ef64e` 未还原 | §7.87.17 | **全部解决** |
| 9 | 80 B 结构体数组（`+0x5D0` 起，步长 `0x50`）| §7.87.2.5 | **精确化** ⟹ 步长不固定；实际是「参数组」≈80 B，含若干 float + 一个 type-4 映射表 |
| 10 | （无）| — | **新增** ⟹ **类型码 13 = 错误哨兵**（110 个 id）|
| 11 | （无）| — | **新增** ⟹ **类型码 9 / 10 / 11 / 12 / 14** 语义 |
| 12 | （无）| — | **新增** ⟹ **tag 9 = 12 B 三元结构**（断言行 3022 要求 `end−begin == 12`）|
| 13 | （无）| — | **新增** ⟹ **tag 10 = 32 B = 4 float + 4 int32** |
| 14 | （无）| — | **新增** ⟹ **tag 11 = 8 B = 2 float** |
| 15 | （无）| — | **新增** ⟹ **tag 12 = 40 B 记录**（3 条 @ `obj+0x1968`）|
| 16 | （无）| — | **新增** ⟹ **两种寻址模式**：id 150 绝对索引 / ids 151..162（类型码, 序号）|
| 17 | （无）| — | **新增** ⟹ **MSVC `_Tree_node` 红黑树布局确证** |
| 18 | （无）| — | **新增** ⟹ **树 C（单键）/ 树 B（复合键 `typecode×1000+index`）双重索引** |
| 19 | （无）| — | **新增** ⟹ **`FUN_1405efed0` = 全局单例 `0x1415E1118`** |
| 20 | （无）| — | **新增** ⟹ **`FUN_14110eb00` = `logMsg(tag, fmt, ...)`**；`"bad id %d"` / `"3GR5"` |
| 21 | （无）| — | **新增** ⟹ **`FUN_14110ca30` = `assertFail(file, line)`** |
| 22 | （无）| — | **新增** ⟹ **`ipdata_pole_adata.cc` 模块**（极点自适应数据）与 `PoleAdata` 布局 |
| 23 | （无）| — | **新增** ⟹ **sub-id ≥ 0x1000 = 数组索引编码** |
| 24 | （无）| — | **新增** ⟹ **160 项参数名/描述字符串池** |
| 25 | （无）| — | **新增** ⟹ **断言行号 326 / 335 / 2970 / 3022** |

### 7.88.17 反推设计意图【推导】

1. **ID 空间的静态命名空间隔离** ⟹ 每个容器标签的子 ID 占据互不重叠的专属区间（163..166 / 283..290 / 291..298 / 299..300），且这些区间在 tag 0 上下文下故意路由到失败出口。**【推导】** ⟹ 编译期可静态检测跨上下文误用；运行期立即暴露。**【推导】** ⟹ 这是「用单一 `uint16` 承载多级语义」的低成本方案——避免为每级分配独立类型。
2. **`desc[+0x08]` 的单一枚举 vs 双重语义** ⟹ 同一数值在「作为输出」时是叶子存储类型或容器标签，在「作为输入」时决定下一级分派。**【推导】** ⟹ 枚举值本身编码了「角色」，无需额外字段 ⟹ 16 B 描述符的紧凑性达到极致。
3. **两种寻址模式（绝对索引 vs 类型筛选）并存** ⟹ id 150 用绝对索引，ids 151..162 用（类型码, 序号）。**【推导】** ⟹ 绝对索引用于「固定槽位」，类型筛选用于「可扩展槽位」——新增同类型槽位不破坏既有寻址 ⟹ **参数系统的向后兼容设计**。
4. **`typecode × 1000 + index` 复合键** ⟹ 把二元组压进单个 `int32`，用红黑树索引。**【推导】** ⟹ 1000 的基数给了每种类型 1000 个槽位上限，对参数系统绰绰有余，同时保持键的单调可比性（红黑树要求全序）。
5. **两棵树并存（树 C 单键 / 树 B 复合键）** ⟹ 外部寻址（用户可见参数 ID）与内部寻址（类型 + 槽位）分离。**【推导】** ⟹ 解耦「参数标识」与「参数存储位置」⟹ 参数重编号不影响引擎内部。
6. **极点自适应数据（`PoleAdata`）的二维表** ⟹ 键数组（`vector<int32>`）+ 一维值数组 + 二维值数组 + 列数。**【推导】** ⟹ 一维表存基础极点，二维表存「极点随某参数变化」的自适应表 ⟹ **【推测】** ⟹ 钢琴共振体/弦的谐振频率与 Q 值随音高、力度变化 ⟹ 用二维表做线性插值 ⟹ **物理模型的核心数据结构**。
7. **线性查找而非二分** ⟹ `FUN_1405a13b0` 用 O(n) 扫描。**【推导】** ⟹ 键数组规模极小（几十项）⟹ 线性扫描的分支预测与缓存局部性优于二分。
8. **三力度层锤硬度（Piano / Mezzo / Forte）** ⟹ `HardMin` / `HardMed` / `HardMax` + 各自 `Fine` 精细参数。**【推导】** ⟹ 物理模型中锤硬度是力度的函数，分三层锚定 + 插值 ⟹ `Fine` 参数提供层内微调 ⟹ **在「参数数量」与「表达力」之间的折中**。
9. **乐器族适用性元数据** ⟹ 参数携带 `vibra;xylo;celeste` / `harp;guitar;harpsichord;sawtooth` 标注。**【推导】** ⟹ 同一 UI 抽象（Hardness / Brightness）在不同乐器族下映射到不同物理量（锤硬度 / 槌硬度 / 拨弦亮度）⟹ **统一界面 + 差异化物理实现**。
10. **Blooming 的 Energy + Inertia 双参数** ⟹ **【推导】** ⟹ 泛音随时间「绽放」用一阶动力学系统描述 ⟹ 两个参数（能量、惯性）恰好对应一阶低通滤波器的时间常数与增益 ⟹ **用最少参数刻画时变音色**。
11. **`Duplex Scale` / `Aliquot Strings`** ⟹ 真实三角钢琴的弦列结构。**【推导】** ⟹ 高音区 trichord 中不击弦的共鸣弦 ⟹ Pianoteq 对此建模 ⟹ **物理模型的精细度追求**。
12. **两种失败路径（带日志 / 静默）** ⟹ `0x1405ef031` 记录 `"bad id %d"`，`0x1405ee9bd` 静默。**【推导】** ⟹ 「id 未定义」是**编程错误**（需诊断），「运行期条件不满足」是**正常状态**（如数组为空）⟹ 区分二者避免日志噪声。
13. **40 B 记录的 `+0x00` 类型码既是扫描键又是期望类型码** ⟹ 同一字段承担两个角色。**【推导】** ⟹ 记录的「类型」既用于寻址（筛选）又用于校验（`desc16[+0x08] == record[+0x00]`）⟹ **类型安全的双重保障**。

### 7.88.18 仍未还原

- `obj+0x1968` 处 3 条 40 B 记录的 `+0x20..+0x27` 8 B 语义。
- tag 5 sub 0x143 的 `FUN_14059efb0(obj, elemAddr)` 调用中 `elemAddr` 作下标的语义（**【推导】** ⟹ 需确认 `rdi` 指向的对象布局是否与 `PoleAdata` 重合）。
- 类型码 14 的确切语义（仅在类型选择器表 id 161 出现，evalStep 不支持导航进入）。
- `FUN_14022bff0`（越界 noreturn）的确切身份（**【推测】** ⟹ `std::_Xout_of_range` 或 `_invalid_parameter_noinfo_noreturn`）。
- `FUN_1405e9c70` 的完整尾部（`0x1405e9cbe` 之后）。
- id 319（208 B 元素）与 id 320（112 B 元素）的大结构数组基址 `r10` 与常量 `0xCFF3C` / `0x6FFA0` 的来源。
- id 305 的动态偏移 `add rax, rsi` 中 `rsi` 的来源。
- `SSosP` 短标识的确切展开。
- `BuffStp` 短标识的确切展开。
- 160 项字符串池之外是否还有更多参数名（**【推测】** ⟹ 池区可能延续到 `0x14006Axxx`）。
- `FUN_140841110` 完整实现；`FUN_140840b90` 的 `0x140840e0a` / `0x140840c49` 分支；mapper vtable `+0x00`/`+0x08`/`+0x28` 槽实现。
- `FUN_14141ec3c`；`FUN_14141eaa8`（`unixTicks`）完整实现。
- `FUN_1405f3570` 的 `0x1405f3774` / `0x1405f3786` 路径（`0x1405f3760` 处为对齐填充）。
- 槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 的原因）。
- `mask & 0x1F40` 的 6 个位语义；`FUN_14141e4cc` 调用方。
- 169 个描述与 212 个有效 id 的对应关系。
- 961 处间接 `call` 重新分类（**须扣除 76 处 CFG 检查调用**）。
- 41 个 `r8` 未解析树节点。
