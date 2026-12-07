# 归档：MEMORY 第二十七轮 – 第九十九轮

> 由 `MEMORY.md` 于压缩时抽出。原行号 L6609–L13071，共 6463 行。
> 归档文件：`docs/archive/MEMORY.FULL.md` 为压缩前的完整副本。

---

## 第二十七轮（2026-04）

**主题**：`.ptq` 预设文件格式解析器 + `Select9` 完整 switch + 字段编号枚举

### 核心发现
1. **`FUN_1402333e0` = `Select9` 完整 switch 确证**：`sel = [rsp+0x58]`，`sel % 10` 经 `imul 0x66666667` + `sar edx,2` + 符号修正 + `lea [rdx+rdx*4]` + `add eax,eax` 求得。映射：0/9→`[rsp+0x50]`(default) / 1→`rdx` / 2→`r8` / 3→`r9` / 4→`[rsp+0x28]` / 5→`[rsp+0x30]` / 6→`[rsp+0x38]` / 7→`[rsp+0x40]` / 8→`[rsp+0x48]`。`rcx` 未被读取。
2. **`FUN_1404ab4a0` = `.ptq` 预设文件格式解析器**：每字段 8 条记录（6 真实编码 + 2 诱饵），地址装入 `Select9` 的 8 个候选槽（`rdx`/`r8`/`r9` + `[rsp+0x28..0x48]`）。**8 = `Select9` 的候选槽数** —— 解释了 §3.25.6/§3.26.12 的「8 条记录」成因。
3. **字段编号枚举**（`mov dword ptr [rsp+0x50], <编号>`）：`collection`=554(`0x22a`) / `license`=556(`0x22c`) / `license_status`=558(`0x22e`) / `ok`=559(`0x22f`) / `demo`=560(`0x230`)。`ok`/`demo` 紧随 `license_status` ⟹ 是其取值枚举，共用编号空间。
4. **编号 ↔ 一致性检查格式串**：`consistency check %d '%s' failed` 的 `%d`=字段编号、`'%s'`=字段名（解答 §3.26.7 的遗留问题）。
5. **段 2 索引 0–7 = `Select9` 候选 1–8**：编码 `add1`/诱饵/`sub5`/`sub3`/`xor`/`sub1`/诱饵/`add3`；索引 8/9 是 `Select9` 之外的额外诱饵。与 §3.26.4 的「索引 0/2/3/4/5/7」完全一致。
6. **记录格式代码级确证**：`+0x00` 大端 u16 `len` = `movzx hi; shl 8; movzx lo; add`；`len==0` ⟹ `test eax,eax / je` 跳过。
7. **解密循环结构确证**：清 `std::string` → SSO 容量 `0xF` → `lea eax,[i+8]` → `movzx edi,[rax+r12+<rec>]` → `cmp esi,0xfe01 / jb` 路径分支 → 路径 B `test dil,dil / je` 遇 NUL 终止。

### 关键站点
- `0x1404acd75`（collection / 554）、`0x1404ad0d4`（license / 556）、`0x1404ad3c6`（license_status / 558）、`0x1404ad1f8`（ok / 559）、`0x1404ad2d4`（demo / 560）
- `len` 读取样例：`0x1404ab771`(bank@`0x1400508d8`)、`0x1404bc940`(serial@`0x140050dc0`)、`0x1404b8c84`(class@`0x140050990`)

### 工具/方法教训
- `funcs.tsv` 只覆盖 `0x140225e70..0x1415f23d2`，`FUN_1404ab4a0` 不在其中 → `fsize()` 返回错误值；改用固定区间线性反汇编 + 指令模式匹配。
- 字符串记录区的引用点大量落在 `.text` 早期数据区（`0x140001000`–`0x140225e70`），线性反汇编会得到「伪指令」，须靠 `rip` 相对寻址反查真实引用点。
- 「6 个 `lea rax,[rip]` + `mov [rsp+0x48..0x20],rax` + `lea r9/r8`」是 8 候选装载的固定模式。

### 仍未还原
- `FUN_1404ab4a0` 完整函数边界；字段编号完整枚举（`name`/`bank`/`file`/`comment`/`author`/`class`/`serial` 的编号）
- `.ptq` 具体语法（XML / 键值 / 二进制）与字段数据类型
- `license_status` 完整取值集合；一致性检查的具体校验项
- `FUN_1404ab4a0` 与 `FUN_1404b09d0` 的关系

---

## 第二十八轮（2026-04）

**主题**：10 候选装载模型 + 函数边界图 + `0x140050000` 区域的三重内容

### 核心发现
1. **10 候选（非 8）**：6×`rax`→`[rsp+0x48/0x40/0x38/0x30/0x28/0x20]` + `r9` + `r8` + `rdx` + `rcx`。`Select9` **不读 `rcx`、不读 `[rsp+0x20]`** ⟹ **10 = 8 可达 + 2 死槽**。记录步长 `0x18`（24 B），每组 `0xF0`。
2. **`FUN_1404ab4a0` 真实边界**：`0x1404ab4a0`–`0x1404ad778`，**size `0x22D8`**（8,920 B）。前导 `int3` `0x1404ab492`–`0x1404ab4a0`；序言 `mov [rsp+0x20],rbx` + 7×`push`；前一函数以 `call 0x1400a9f70`（noreturn）结束。
3. **`ok` 字段只有 3 个真实编码**（`add1`@`0x140050c80` / `sub5`@`0x140050ca0` / `sub3`@`0x140050cb0`），其余 7 条诱饵 ⟹ **编码数 = 该字段的解密点数量**，因字段而异（修正 §3.25.2 的「6 编码」）。
4. **区域函数边界图**（`0x1404a9000`–`0x1404c0000`，50 个 `int3` 边界，7 个相关函数）：`FUN_1404ab4a0`(`0x22D8`, 预设解析器) / `FUN_1404af7dc`(`0x258`) / `FUN_1404afa34`(`0x3D6`) / `FUN_1404afe0a`(`0x2D9`) / `FUN_1404b0396`(`0x630`) / `FUN_1404b09d0`(`0x32F5`) / `FUN_1404bd801`(`0x1DB1`, 脚本命令表)。后 5 个中的 4 个是 HTML 模板函数。
5. **`0x140050060`–`0x140050840` = 明文脚本命令表**（38 条引用 / 37 条明文）：预设管理（`loadFile`/`Save the`/`Load the`/`Load any`/`Delete t`/`Copy cur`）、编辑（`Undo las`/`Redo las`/`Reset al`）、导航（`Return t`×5/`Change t`×2/`Change p`/`Return i`）、MIDI 传输（`Play MID`+`midiPlay`/`Stop MID`+`midiStop`/`Pause MI`+`midiPaus`/`Rewind M`+`midiRewi`/`Record M`+`midiReco`/`midiSeek`/`send raw`/`RT:midiS`/`panic()\0`）、节拍器（`getMetro`/`setMetro`）、音序器（`getSeque`）、音频（`getAudio`）。**命名对偶**：英文标签 + 内部标识。
6. **`0x140050e70`–`0x140050f78` = 明文 HTML 模板**：`HELLLLLLO`（8 B，6 个 `L` 的诱饵）、`<br/><a `、` version`、`<html>He`、`full_ver`、`build_ui`、`NOT FOUN`、` v\0\0<h1>`。
7. **两种字符串表格式并存于同一 4 KB 页**：加密表（`+0x00` BE u16 `len` / `+0x02 key[4]` / `+0x06 pad[2]` / `+0x08 data`）vs 明文表（无头，直接 ASCII，NUL 结尾，8 B 对齐）。判据：头 2 字节作 BE u16 `≤ 0x00FF` ⟹ 加密表；`> 0x2000`（ASCII）⟹ 明文表。

### 关键修正
- §3.25.6/§3.26.12/§3.27.3 的「8 条记录」→ **10 条**（8 可达 + 2 死槽）
- §3.26.12/§3.27.5 的「段 2 比参数表多 2 条」→ **两者同为 10 条**
- §3.25.2 的「`ok` 有 6 编码」→ **3 编码**
- §3.27.11 的「`FUN_1404ab4a0` 边界未还原」→ **已还原（`0x22D8`）**
- §3.27.11 的「`FUN_1404b09d0` 关系未明」→ **HTML 模板函数，与预设解析器无关**
- §3.25.6 隐含的「`0x140050000` 整体为加密表」→ **混合三种内容**

### 方法教训
- `funcs.tsv` 不覆盖 `0x140001000`–`0x140225e70`；须自建 `int3` 连续块（≥4 B）边界图。`int3` 块的**起点**比真实函数入口早若干字节（填充长度不定），须结合序言（`mov [rsp+..],rbx` + `push` 序列）确认入口。
- 加密表判据须先验证头 2 字节作 BE u16 是否 `≤ 0x00FF`；否则可能是明文表（ASCII 头）。
- `good()` 判据对 2 字符串（`ok`）失效（要求 alnum≥3）⟹ 须用放宽版（alnum≥2）。

### 仍未还原
- `name`/`bank`/`file`/`comment`/`author`/`class`/`serial` 的字段编号（它们的 10 候选组不在 `FUN_1404ab4a0` 内）
- `class`（`0x1404b8c83`）与 `serial`（`0x1404bc93f`）所在函数的边界与编号
- `.ptq` 具体语法与字段数据类型
- 脚本命令表的完整清单与 `FUN_1404bd801` 的注册/解释机制
- `HELLLLLLO` 诱饵串用途；HTML 模板的拼装逻辑与 5 个模板函数分工
- `ok` 只有 3 个真实编码的 3 个解密点位置

---

## 第二十九轮（2026-04）

**主题**：字段名表 71 条记录完整还原 + 记录数 ↔ 解密点数模型

### 核心发现
1. **字段名表 `0x1400508b8`–`0x140050e60`（936 B）= 71 条记录 / 14 个字段组**（逐条槽公式步进扫描）。
2. **14 个字段组**：`name`(2) / `bank`(2) / `file`(2) / `(builtin)`(2) / `comment`(1) / `author`(3) / `class`(2) / `collection`(10) / `license`(10) / `license_status`(10) / `ok`(10) / `demo`(10) / `serial`(4) / `Invalid serial.`(3)。
3. **槽公式 `slot = 8×(1+⌈(len+2)/8⌉)` 在 71 条记录上全部验证成立**。步长分布：`0x10`（len 2/4/5/6，27 条）、`0x18`（len 7/9/10/14，32 条）、`0x20`（len 15/18，3 条）。
4. **修正 §3.28.3**：`ok` **5 编码**（`add1`@c80/`sub5`@ca0/`sub3`@cb0/`xor`@cc0/`sub1`@cd0，缺 `add3`）；`demo` 也是 5 编码（缺 `add3`）。
5. **修正 §3.28.2**：记录步长随 `len` 变化（`0x10`/`0x18`/`0x20`），非固定 `0x18`。
6. **记录数 ↔ 解密点数模型**：10 记录字段 = 5–6 真实编码 + 4–5 诱饵（填满 `Select9` 的 8 可达 + 2 死槽）；少记录字段 = 1–3 真实编码 + 0–2 诱饵（单记录直接引用，不经 `Select9`）。
7. **`.ptq` 预设字段清单 = 11 个字段 + 1 个错误串**：`name`/`bank`/`file`/`(builtin)`/`comment`/`author`/`class`/`collection`/`license`/`license_status`/`serial`；`Invalid serial.` 是诊断消息串。
8. **诱饵记录的 `len` 与真实记录不同**（`Invalid serial.` 真实 15 / 诱饵 18；`author` 真实 6 / 诱饵 5）⟹ 诱饵是独立生成的随机数据，非拷贝。
9. **槽公式 `+2` 的来源**：为 `pad[2]` 留位，避免 `len mod 8 == 7` 时数据溢出对齐边界。
10. **`Select9` 模式的字段只有 5 个**（授权相关），其余 9 个字段组是单记录直接引用。

### 关键地址
- 10 记录组起点：`collection` `0x1400509b0` / `license` `0x140050aa0` / `license_status` `0x140050b90` / `ok` `0x140050c80` / `demo` `0x140050d20`
- 少记录组：`name` `0x1400508b8` / `bank` `0x1400508d8` / `file` `0x1400508f8` / `(builtin)` `0x140050918` / `comment` `0x140050948` / `author` `0x140050960` / `class` `0x140050990` / `serial` `0x140050dc0` / `Invalid serial.` `0x140050e00`
- 宿主：`FUN_1404ab4a0`(`0x22D8`, 10 候选模式) / `FUN_1404b763c`(`0x28A0`, 含 `class`/`(builtin)`/`comment`/`license`) / `FUN_1404bc722`(`0xD48`, 含 `serial`/`Invalid serial.`)

### 方法教训
- **逐条槽公式步进扫描**是还原加密表的最可靠方法：从已知起点按 `slot = 8×(1+⌈(len+2)/8⌉)` 步进，遇 `len==0` 或 `len>0xFE00` 终止。字段名表 71 条记录无一条步长异常。
- 放宽 `good()` 判据（alnum≥2）后 `ok`/`demo` 的 `xor`/`sub1` 编码才显现 —— §3.28.3 用旧判据漏掉 2 个编码。
- 按「连续相同明文」分组可自动识别字段边界，但诱饵的 `len` 差异会打断分组 ⟹ 须结合槽公式步进。

### 仍未还原
- 前 7 个字段（`name`/`bank`/`file`/`(builtin)`/`comment`/`author`/`class`）与 `serial` 的**字段编号**
- 少记录字段的宿主函数归属（`FUN_1404b763c` 与 `FUN_1404bc722` 的分工）
- `.ptq` 具体语法与字段数据类型；`class` 取值域；`license_status` 完整取值集合
- 一致性检查的具体校验项；`Invalid serial.` 的触发条件
- 诱饵记录的生成算法（`len`/key/data 的随机性来源）
- 槽公式 `⌈(len+2)/8⌉` 与 `⌈(len+8)/8⌉` 在 `len mod 8 == 7` 时的差异

---

## 第三十轮（2026-04）

**主题**：源码模块清单（155 文件）+ `.ptq` = XML 确证 + 预设存储布局

### 核心发现
1. **`.ptq` 是 XML【确证】**：`<?xml version="1.0" encoding="UTF-8"?>` @ `0x14005fed0` + `<?xml` 嗅探 @ `0x140016370` + `.xml` @ `0x140021acc` + WebDAV `multistatus` @ `0x140024000`。**解答 §3.27.11/§3.28.11/§3.29.10 的「`.ptq` 语法未还原」。**
2. **预设磁盘布局**：`${HOME_FOLDER}/`(`0x140016f88`) + `${PRESET_FOLDER}/`(`0x140016f70`) + `<bank>/`（子目录，`0x14006cc4b` `The name '%{BANK_NAME}' cannot be used as a folder name`）+ `<preset>.ptq`。备份机制 `Load backup copy #%{NUMBER}`(`0x14006e133`)。
3. **源码模块清单 155 个文件**（`__FILE__` 断言串）：
   - `ptq\eng\` **87** 个：效果器 14 / 吉他 7 / 物理建模 8 / 参数系统 8 / 预设 6 / 其他
   - `ptq\plug\` **56** 个：含 `osc_server.hh`(OSC)、`nks_handler_ptq.cc`(NKS)、`app_store_purchases.cc`、`instrument_packs.cc`、`teq_juce_*`(TEQ EQ 插件)、`ui_manager_{base,ptq,windows_ptq}.cc`、`uilink_base`
   - `ptq\sta\` **12** 个：含 **`web_server.hh`**(内置 Web 服务器)、`bounce_task.hh`、`sequence_document.cc`、`total_midi_recall.hh`、`transport.cc`
4. **混淆文件名 → 推测真实名**：`psterts`=`presets` / `tuning_psterts`=`tuning_presets` / `pstlots_ordder`=`presets_order` / `pmgrets_gernaer`=`presets_manager` / `sygeg_bottlegor`≈`synth_generator_governor` / `maram`·`marap_oo`·`qaram`=`param` 变体 / `pcab_polynet`=cabinet 多项式网络 / `sbimpulse`=impulse response / `fsnn_nsoise_strse`=噪声 / `ngeo_torgentor`=几何音板。
5. **混淆手法**：局部字符重排（`presets`→`psterts`，位置 2–5 重排，1/6/7 不变）；长度可变化（`presets_order` 13 → `pstlots_ordder` 15）⟹ **生成式混淆**，非 Caesar 移位。**混淆集中在引擎核心**（预设/物理建模/参数），GUI 模块保持原名 ⟹ 目标是隐藏算法实现位置。
6. **i18n 条件语法**：`%{:IF:`(`0x1400886a8`) + `%{:END}`(`0x1400886b0`)。交互占位符命名规范：空格→下划线。
7. **外部文件格式**：WAV/AIFF（脉冲响应，`0x14006824b`）、MIDI（`0x1400685b3`）、Scala SCL/KBM（`0x14007ec3b`/`0x14007ec73`）、XML、WebDAV。
8. **乐器包机制**：`%{INSTR_PACK}` 引用 + 未解锁回退 demo 模式（`0x14002d23b`）+ 多包需全部解锁（`0x14002d2db`）+ add-on 目录（`0x14006f76b`）+ 隐藏未解锁预设（`0x140067f4b`）。
9. **预设三种形态**：简单预设 / 扁平化 morph 预设（`0x14002b63b`）/ morph recipe + 多 layers（`0x14002b6cb`）。预设可内嵌 MIDI 演示（`Preset demo` @ `0x14001b230`，`preset_midi_demo_seq.cc`）。
10. **环境变量/开关**：`PTQ_SHOW_NOAUDIO`(`0x14001e4e0`) / `PTQ_PARAM_GROUPS`(`0x140037a08`) / `PTQ_AUDIO_INPUT`(`0x140037a20`) / 安全模式(`0x14004fa7b`)。
11. **占位符约 68 个**，三类命名：`%{UPPER_SNAKE}`（变量）/ `%{Mixed_Case_With_Underscores}`（交互描述）/ `${UPPER_SNAKE}/`（路径前缀）。

### 方法教训
- **`.text` 段的 `__FILE__` 断言串是还原源码结构的金矿**：正则 `ptq[\\/]([a-z]+)[\\/]([\w./-]+)` 一次提取全部模块名。
- 混淆文件名与未混淆文件名**并存于同一模块**（如 `presets_ordering.cc` 未混淆、`psterts.cc` 混淆）⟹ 混淆是逐文件/按敏感度标记，非全量自动化。
- `%{...}` / `${...}` 占位符扫描可还原 i18n 变量集合与路径结构。

### 仍未还原
- `.ptq` XML 的具体 schema（元素名、属性、嵌套结构）
- XML 解析器主函数与 `FUN_1404ab4a0` 的调用关系
- 混淆文件名完整映射（`usnp`/`pvnino`/`vpoino`/`qaram`/`maram`/`marap_oo`/`pio_restio`/`midiretlir`/`woosh`）；混淆算法本身
- WebDAV 使用场景；`osc_server.hh` 的 OSC 端点；`web_server.hh` 的 HTTP 路由
- `HELLLLLLO`(`0x140050e70`) 用途；安全模式触发条件与跳过的初始化项
- `nks_metadata_ptq.hh` 的 NKS 参数映射；`teq_juce_plugin_*` 的 TEQ EQ 参数

---

## 第三十一轮（2026-04）

**主题**：三棵源码树（306 文件）+ `com\gmm\` 矩阵库 + GUI 主题系统

### 核心发现
1. **三棵源码树**：`ptq\` **155** 文件（`eng` 87 / `plug` 56 / `sta` 12）+ `com\` **151** 文件 = **306 源文件**。`com\` 是 Modartt 跨产品通用库（TEQ EQ 插件也用）。
2. **`com\` 12 个子模块**：`bas` 29 / `plug` 36 / `eng` 31 / `dsp` 23 / **`gmm` 10** / `sta` 6 / `lm` 5 / `rev` 4 / `ptor` 2 / `juce-misc` 2 / `postpro` 1 / `prot` 1。
3. **`com\gmm\` = 自研稠密矩阵库**（命名 `gmmatr`+算法）：`gmmatrdensqr.h`=QR / `gmmatrdnsehouseholder.h`=Householder / `gmmatrdnselu.h`=LU / `gmmatrtrislve.h`=三角求解 / `gmmatrsyvmtrix.h`=对称矩阵 / `gmmatrsubvctor.h`=向量减 / `gmm_vector.h` / `gmm_opt.h`。**解释了 §3.x 的 NR 求逆与频域内核矩阵运算**。`gmm` 推测 = Generic Matrix Math。
4. **`com\eng\`（31）**：`ipdata_pole_adata.cc/.hh`（§3.x 极点/留数）、`mtconvolver.cc`（多线程卷积）、`oversampler.cc`、`param_interpolators.cc`、`midifileio.cc`、`programs_manager.cc`、`user_folder_manager.cc`、**实时↔UI 线程交换三件套**（`rtblackboard.hh` / `rtevents_stack.hh` / `rtupdatable.hh`）、`undo_manager.cc`、`waveform_history.cc`、`archive.hh`、`lfo.hh`、`metronome_tictoc.hh`。
5. **`com\dsp\`（23）**：`simd_vector.cc`、`pqresample.cc`、`parametric_equalizer.hh`、`mcmixer.cc`、`smoother.hh`、`spatap.cc/.hh`（空间化）、`wavio.cc`、`anti_click.cc`、`multichannel_delay.cc`、`silence_detect.hh`、`ffcvpftffpcont.hh`/`ffcvtnov.cc`（`ffcv`≈FFT）。
6. **`com\bas\`（29）**：`cpu_fpu.hh`（§3.x 的 `0x1415a455c`）、`crypto`（目录）、`fmt/format-inl.h`（fmt 库）、`i18n.cc`（§3.13）、**`mregex.cc/.hh`（自研正则）**、**`msgpack_mini.hh`（MessagePack）**、`threadpool.cc`、`sigslot.cc`、`utftools.cc`、**`win32_registry.hh` + `win32_wmi.hh`（机器指纹双路径）**、`ustream.cc`、`env.cc`。
7. **`com\plug\`（36）**：`jsonrpc_handler.hh`（JSON-RPC）、`pico_html_component.cc`、`vst3_extensions.hh`、`nks_handler_base.hh`、`xui.cc/.hh`（XUI 框架）、`colour_schemes.hh`、`look_and_feel.cc`、`curve_editor.hh`、`parametric_equalizer_editor.hh`、`spectrogram_aux.hh`、`favorite_psterts.cc`、`param_tree_selection_pmgrets_gernaer.hh`。
8. **`com\rev\`（4）混响**：`reverb_impulse_manager.cc`、**`reverb_impulse_synth.cc`（脉冲响应合成）**、`reverb_marap_oo.hh`、`room_foorvb.cc`（房间模型）。
9. **GUI 主题 CSS 效果 DSL**（正则 @ `0x140088c9d`–`0x140088f28`）：`^glow(...)` / `^rotate-hue(...)` / `^with-hue(...)` / `pha(...)`=alpha / `ter(...)`=filter / `lay(...)`=overlay / 矩形 4 参数与 6 参数。关键字：`eight-rail` / `relative-to` / `ref_anchor:` / `stretch(-1:100000,` / `scheme-color` / `overlay(colour:` / `to-fit`。错误消息含 `recursive_search=%d`。图像缓存开关 `MDRT_IMG_CACHE_ENABLED`（`0x140088c30`）。
10. **崩溃处理链**：`SEH exception caught, code=` → `getBacktrace`/`RawBacktrace` → `[{:012x} +{:6d}] {:70s} ` → minidump `%04d%02d%02dT%02d%02d%02d-%ld-%ld.dmp` → `CRASH (ctrl-C to copy)`。依赖 `DBGHELP.DLL`。
11. **MIDI 解析断言**（`com\eng\midifileio.cc`）：`number of tracks (>1) for a file format = 0!` / `Missing sysex end marker (0xf7)` / `({:02x} {:02x} {:02x}) = {} != {}` / `lastw=%g td=%g tn=%d sz=%d -- please report to support`。
12. **微调选项**：11 平均律 / `12 out of 19-tone mapping` / 31 平均律 / `17-tone scale on two octaves` / 白键音阶 / 按 Hz / 形式八度。
13. **GUI 功能**：`AB_button`/`btn_ab_copy`/`btn_ab_switch`（A/B 对比）、`btn_freeze`+`Freeze filter is currently empty.`（冻结滤镜）、`changes_list`+`- Metadata (preset comment etc)`。

### 关键修正
- §3.30 推断的「`FUN_140043929` = 预设保存器」→ **GUI 主模块**（265 KB，引用 `ptq\plug\big_toolbar.cc`/`logo_section.hh`/`morphing_and_layers_buttons.hh`/`preset_midi_demo_seq.cc`/`com\plug\xui.hh`/`com\eng\runtime_context.cc` + 按钮 ID + 主题正则）
- §3.30.2 推断的「plist 用于 `.ptq`」→ **plist 写入器 `FUN_140534175`（`0x6DC`）服务于 GUI 设置持久化**；`.ptq` 是否为 plist 仍未确定（**已确证是 XML**）
- §3.30.4–3.30.6 的「源码树只有 `ptq\`」→ **三棵树 306 文件**

### 方法教训
- 源文件名提取正则须同时匹配 `ptq\` 与 `com\`（`(com|ptq)[\\/]([a-z-]+)[\\/]([\w./-]+)`）；`com\gmm\` 的子模块名含连字符（`juce-misc`）。
- 混淆文件名的命名规律：`gmmatr`+算法 ⟹ `gmm_atr_`；`psterts`⟹`presets`；`pmgrets_gernaer`⟹`presets_manager`；`ffcv`⟹`fft`；`foorvb`⟹`reverb`；`marap_oo`/`maram`/`qaram`⟹`param`。
- `FUN_140043929` 这类巨型函数（265 KB）跨越多个编译单元的字符串池，**不能仅凭几条字符串判定职责** —— 须看引用的源文件名集合。

### 仍未还原
- `.ptq` 是否为 Apple plist；`.ptq` XML 的具体 schema
- `com\gmm\` 的 API 与 `frrbmmdpno`/`ipdata_pole_adata` 的调用关系；`gmmartas.h`/`gmmatrxbix.h` 的算法
- `com\lm\`(5)/`com\prot\`/`com\ptor\` 的真实名与职责；`com\bas\crypto` 的算法
- `msgpack_mini.hh` 使用场景；`jsonrpc_handler.hh` 端点；`pico_html_component.cc` 渲染机制；`xui.hh` 资源格式
- `com\eng\smgrles_genrmer.cc` 真实名；`com\eng\archive.hh` 归档格式；环境变量全集

---

## 第三十二轮（2026-04）

**主题**：`com\gmm\` 矩阵库实现 —— 矩阵类布局 + 列主序 + 秩揭示 QR 分解

### 核心发现
1. **矩阵类布局**：`{data, end, cap, rows, cols}` @ `+0x00/+0x08/+0x10/+0x18/+0x20`。溢出检查 `movabs rax, 0x3fffffffffffffff` / `ja 0x14022bfb0`（`std::bad_alloc`）。
2. **列主序索引**（`FUN_140409b40`，`gmmatrxbix.h`）：`addr(i,j) = data + (cols*j + i)*8` —— **BLAS/LAPACK 约定**。边界 `i < cols` 且 `j < rows`。
3. **行主序**（`FUN_140408df6`，`gmmartas.h`）：逐行 `memcpy`，偏移 `i*cols*8`；维度必须相等；自赋值检查。
4. **三种元素实例**：`float`（4 B，`lea rdi,[rdx*4]`）/ `double`（8 B）/ **复数 double**（16 B，`shl r8,4` + `addsd` 标量运算 ⟹ `{re,im}`）。**同一库内列主序与行主序并存**。
5. **对角线清零**（`FUN_140408cd0`）：`data[(cols+1)*i] = 0`，`i < min(rows,cols)`；条件 `ucomisd 0.0, scan` / `jp`（NaN 继续）/ `je`（==0 跳过）⟹ 幂等优化。
6. **`FUN_1405fba86`（1,114 B）= 秩揭示 QR**：构造 T(`FUN_1405fe500`) → memcpy 拷贝 A→T（16 B/元素）→ 预处理(`FUN_1405f45c0`) → **选主元**(`FUN_1405fd600`, 输出 rank+pivot) → **Householder**(`FUN_1405f4e70`) → **`eps' = 2·eps`**(`addsd xmm3,xmm6`) → 重新选主元 → rank 变化⟹重置计数/否则递增 → **上限 `cols×100`**(`imul rax,r13,0x64`) ⟹ 抛异常 → 后处理(`FUN_1405fa320`) → **三角求解**(`FUN_1405fb2e0`)。特殊阈值 `r12 == 10` / `r12 == 20` ⟹ `r9b=1`。
7. **矩阵视图结构**：比矩阵多 5 字段（12 个 qword），含两个父矩阵指针 `[rbp-0x30]`/`[rbp-0x28]` ⟹ **原地子矩阵操作（无拷贝）**。
8. **断言行号表**：`gmmatrxbix.h` = 361 / `gmmartas.h` = 947 / `gmmatrdensqr.h` = 365·389·947。断言处理 `FUN_140409d80`，参数 `(rcx=函数名, rdx=行号, r8=文件名, r9=条件)`。**`gmmartas.h` 与 `gmmatrdensqr.h` 共用行号 947** ⟹ 维度不匹配断言。
9. **21 个 gmm 实现函数定位完毕**（见附录 E.6.72）。最大 `FUN_1400320b9`（`0x6FF0` = 28,656 B）= LU + 三角求解。
10. **数学含义**：RRQR 的迭代策略 = **自适应阶数选择**，用于 `ipdata_pole_adata` 的极点拟合（模型阶数未知）。**LU + 三角求解是 §3.17 的 Newton-Raphson 雅可比求逆的实现**。
11. **栈金丝雀确证**：`mov rax,[rip+0xfa8a42]` → `0x1415a4500`（§3.x 已记录）✓

### 设计意图（反推）
- **自研而非 Eigen**：实时线程禁动态分配 / 数值确定性（迭代上限显式）/ 子矩阵视图无拷贝 / 多精度模板 / 体积 / 许可（MPL2）
- **列主序**：Householder 按列消元 ⟹ 一列连续内存 ⟹ 缓存友好 + SIMD
- **迭代 RRQR**：容差过严⟹秩偏低（漏极点）、过松⟹秩偏高（伪极点）⟹ 迭代到秩稳定取平衡
- **上限 `cols×100`**：防病态矩阵无限迭代（实时音频线程不能阻塞）
- **复数元素**：极点/留数是频域传递函数参数 ⟹ 系数矩阵与右端项皆复数

### 方法教训
- 头文件名的引用点可定位实现函数；但**同一头文件被多个函数引用**（`gmmatrxbix.h` 36 处）⟹ 须按「引用集合 + 函数大小」交叉判定。
- 矩阵类的布局可从**构造器**（`+0x00/+0x10/+0x08` 赋值顺序）与**元素访问器**（`[rcx+0x18]`/`[rcx+0x20]` 比较）双向推导。
- 索引顺序判据：列主序 ⟹ `imul cols, j` / `add i`；行主序 ⟹ `imul i, cols` / 逐行 `memcpy`。
- 元素大小判据：`lea rdi,[rdx*4]`（4 B）/ `lea r8,[rax*8]`（8 B）/ `shl r8,4`（16 B）。
- 断言行号（`mov edx, 0x169` 等）是**头文件行号** ⟹ 可用于关联同名头文件的不同实例。

### 仍未还原
- `FUN_1405fd600`（选主元）的具体策略（列范数 / 旋转）
- `FUN_1405f4e70`/`FUN_1405f4e62`（Householder）的 `v` 向量构造与 `β` 计算
- `FUN_1405fa320`（后处理）是否累积 Q
- `FUN_1405fb2e0`/`FUN_14040980a`（三角求解）前代/回代、是否多右端项
- `FUN_1400320b9`（LU，28,656 B）完整算法（选主元？Crout vs Doolittle）
- 复数矩阵的乘法/共轭转置（Hermitian）
- `gmmartas.h`/`gmmatrxbix.h` 真实名；`gmmatrsubvctor.h` 向量减法语义
- `FUN_140408ec0`（对角线扫描）确切判据
- gmm 与 `ipdata_pole_adata`/`frrbmmdpno` 的调用关系
- 迭代中 `r12 == 10`/`r12 == 20` 触发的特殊处理内容

---

## 第三十三轮（2026-04）

**主题**：复数 Givens 旋转 + 秩裁剪 —— QR 内核的数学细节

### 核心发现
1. **复数元素代码级确证**：`{double re; double im;}` 16 B —— `movsd [rsi+r14*8]` = re、`movsd [rsi+r14*8+8]` = im。
2. **行主序**（修正 §3.32.5）：`addr(i,j) = data + (i*cols + j)*16`。**列主序属 `gmmatrxbix.h`**（`addr = data + (cols*j+i)*8`）。
3. **复数模长**：`re²+im²` → `ucomisd 0,x` / `ja` 慢路径 `FUN_14144b190` → `sqrtpd`。模式出现 3 次（`FUN_1405fd600`）+ 6 次（`FUN_1405f4e70`）。
4. **阈值秩裁剪**：`|A| < (|B|+|C|)·eps` **或** `|A| < threshold` ⟹ `A := 0`（re 与 im 双双置零）。`threshold = [rip+0xf7808f] × [rip-0x5de90d]`。
5. **对角线扫描定秩**（从后往前）：`re == 0.0 && im == 0.0` ⟹ 秩++；NaN（`jp`）或非零 ⟹ 停止。早退：`cols <= 2` ⟹ `rank = cols, rem = 0`。
6. **`FUN_1405fd600`（900 B）修正定位** = **复数 Givens 旋转 + 阈值秩裁剪 + 对角线扫描定秩**（非列主元选择）。
7. **`FUN_1405f4e70`（4,448 B）= 复数 Givens 旋转参数求解器**（非 Householder 应用）：两复数差 `Δa = a-x`、`Δb = b-x` → **普通复数乘法 `Δb·Δa`**（`Re = Δb_re·Δa_re - Δb_im·Δa_im`；`Im = Δb_re·Δa_im + Δb_im·Δa_re`）→ 减修正项（另一复数乘法）→ `FUN_1406081e0`。
8. **L1 归一化**：`norm = |Δ₁|+|Δ₂|+|Δ₃|+|Δ₄|`（4×`sqrtpd` + 3×`addsd`），6 个分量（3 复数）全部 `divsd .., xmm6`。**非 L2**。
9. **矩阵视图布局（48 B / 12 qword）**：`+0x00`/`+0x08` 范围上下界、`+0x10` 偏移 A、`+0x18` 偏移、`+0x20` cols、`+0x28` 行步长、`+0x40` 偏移 B。元素地址 `base + ((offsetA+offsetB+range-2)*stride + start)*16`。
10. **向量构造 `FUN_1405fe830(vec*, n, len*)`**：`mov edx,3` ⟹ 3 元素；第二次用 `min(r15,rsi)`（`cmp/cmovb`）⟹ 两视图公共部分。
11. **两条计算路径**（`movzx ebx,r9b` / `test bl,bl / je`）：A（`bl!=0`）内联索引 4 元素；B（`bl==0`）经 `FUN_140607b90` 访问器取 2 元素。计算相同的量 ⟹ 快速路径 vs 通用路径。

### 设计意图（反推）
- **Givens 而非 Householder**：逐元素消去 ⟹ **保持带状/稀疏结构**（极点拟合的 Vandermonde 类系数矩阵）；无 `β` 计算；旋转保范
- **L1 而非 L2 归一化**：L1 ≥ L2 ⟹ 分量更小 ⟹ 旋转更温和 ⟹ 数值更稳定；避免 L2 近零时除零
- **`sqrt` 慢路径**：`x < 0` 只可能是 NaN 传播 ⟹ IEEE 754 `errno=EDOM` 或 NaN 规范化（防御性编程）
- **秩从后往前扫描**：QR 后 `R` 上三角，秩 = 对角非零元数 ⟹ 与 LAPACK `xLAQR` 一致
- **NaN 视为非零**：保守策略，防 NaN 污染秩判定

### 方法教训
- 复数判定：`movsd [X]` + `movsd [X+8]` 成对出现 ⟹ `{re, im}`；元素大小 = `8 × 2 = 16`。
- 索引顺序判定：`imul i, cols` + `add j` ⟹ 行主序；`imul cols, j` + `add i` ⟹ 列主序。
- 复数乘法 vs 共轭乘法：实部 `ac - bd` ⟹ 普通乘法；实部 `ac + bd` ⟹ 共轭乘法。本例是**普通乘法**。
- 归一化方式：连续 `sqrtpd` + `addsd` 累加 ⟹ L1；`sqrtpd` 后再 `sqrtpd` ⟹ L2。
- `FUN_1405fd600` 这类「看似选主元」的函数须看**是否修改矩阵元素**（`mov [rsi+r14*8], r15` ⟹ 置零 ⟹ 是消元而非仅选择）。

### 仍未还原
- `FUN_1406081e0`（复数运算）的具体运算；`FUN_140607b90`（访问器）参数顺序
- `FUN_1405fe830`（向量构造）的元素初始化
- 阈值常量的具体数值；Givens 旋转的**应用**步骤（`FUN_1405f4e70` 截断部分）
- `FUN_1405fa320` 是否累积 Q；`FUN_1405fb2e0` 对复数的前代/回代
- `xmm4`/`xmm5` 修正项的来源元素；`r12 == 10`/`r12 == 20` 的特殊处理
- `FUN_14144b190`（`sqrt` 慢路径）实现

---

## 第三十四轮（2026-04）

**主题**：复数 Givens 旋转的应用 —— IEEE 754 精确复数平方根

### 核心发现
1. **`FUN_1405fb2e0`（1,428 B）= 复数 Givens 旋转的应用 + IEEE 754 精确复数平方根**（修正 §3.32.7 的「三角求解」标注）。输出到 `rdx`（`mov rax,[r13]`）。
2. **精确复数平方根**（`0x1405fb571`–`0x1405fb657`）：
   - `r = sqrt(a²+b²)` → `t = sqrt(2·(r+|a|))` → `Re = t·0.5`；`Im = (a<0) ? b/t : ±|b|/t`
   - `a == 0` 特例：`sqrt(|b|·0.5)`，符号由 `xorps` 决定（避免 `b→0` 时 `0/0`）
   - 数学原理：`x²=(r+a)/2, y²=(r−a)/2`；`a<0` 时 `x = sqrt((r−|a|)/2) = |b|/(2·sqrt((r+|a|)/2))` ⟹ **除法形式避免相消误差**（LAPACK `zsqrt` / Kahan 标准做法）
3. **SIMD 位掩码技巧**：`andps xmm1, xmm14`（`0x7FFFFFFFFFFFFFFF` @ `0x140016da0`）= `fabs`；`xorps xmm1, [0x14001efb2]`（`0x8000000000000000`）= `-x`
4. **阈值 2 倍关系**：旋转**应用**用 `2·eps`（入口 `addsd xmm13,xmm13`），旋转**构造**用 `eps`（§3.33.4）⟹ 两级筛选（先便宜排除，再精确计算）
5. **2×2 子块**：对角线索引 `addr(i,i) = data + (cols+1)·i·16` ⟹ 行主序；判据 `|A(i,i+1)| < (|A(i,i)|+|A(i+1,i+1)|)·2eps ⟹ 跳过`
6. **`FUN_1405fa320`（1,959 B）= Q 累积 / 秩裁剪后处理**：
   - `operator new(0x20)` 构造 2 元素复数向量并清零
   - `rsi = min(A.cols, out.cols)`（`cmp/cmovb`）；溢出检查 `movabs rax, 0xfffffffffffffff`
   - **`movabs rcx, 0x3ff0000000000000`** ⟹ 单位复数 `1.0+0i`（Q = I 初始值）
   - 零模长特例 `movups [rbp+0x30], xmm15` = **`{-1.0, 0.0}`**（`c=-1, s=0` ⟹ 保持 det=+1 的最小退化）
   - `addsd xmm1, xmm13`（`+1.0`）⟹ 正则化防除零
   - 栈金丝雀 `0x1415a4500`（`mov rax,[rip+0xfaa177]`）
7. **辅助函数**：`FUN_1406081e0(out,a,b)` 复数除法/归一化；`FUN_1405fdf00(out,in)` **返回指针**；`FUN_140607b90(view,i,j)` 访问器；`FUN_1405fe830(vec,n,len*)` 向量构造；`FUN_14144b190(double)` `sqrt` 慢路径（两函数共 8 次）；`FUN_140225f50`/`FUN_1414203c8` `operator new`
8. **常量数值**：`0.5` @ `0x14001ecd8`、`4.0` @ `0x140028760`、`1.0` @ `0x14001ed00`、`{-1.0,0.0}` @ `0x14006abd0`、`{2.0,0.0}` @ `0x14006abc0`、`2.0` @ `0x14001ed28`、`0.75` @ `0x14006ab10`、`-0.4375` @ `0x14006ab88`

### 方法教训（★ 重要）
- **rip 相对常量计算须按 REX 前缀修正指令长度**：`xmm0`–`xmm7` → 8 B；`xmm8`–`xmm15` → **9 B**（`movdqa xmm14,[rip+d]` = `66 44 0F 6F 35 d32`）。用 8 B 算得非对齐 `0x140016d9f`（`movdqa` 会 #GP），9 B 才得对齐的 `0x140016da0`。
- **对齐校验可作正确性判据**：SIMD 常量必 16 B 对齐；算出的地址不对齐 ⟹ 指令长度假设有误。
- **复数平方根识别特征**：出现 `sqrt(a²+b²)` 后跟 `+ |a|`、再 `×2`、再 `sqrt` ⟹ 稳定形式；`a==0` 分支单独处理 ⟹ 防 `0/0`。

### 设计意图（反推）
- **稳定形式平方根**：`r+|a|` 恒正无相消；误差从 `O(ε·|a|/|b|)` 降到 `O(ε)`
- **`a==0` 单独处理**：纯虚数 `sqrt(bi) = sqrt(|b|/2)·(1+i·sign(b))`；用 `sqrt(|b|·0.5)` 而非 `t·0.5` ⟹ 少一次舍入
- **旋转与平方根内联**：归一化需 `sqrt` ⟹ 耦合 ⟹ 内联减调用
- **零模长用 `{-1.0,0.0}`**：`c=-1,s=0` ⟹ 旋转矩阵 `−I` ⟹ det=+1 的最小退化，避免 NaN 传播
- **Q 初始 `1+0i`**：`Q = Q·G₁·G₂·…`，初始 `Q = I`
- **阈值两级筛选**：构造用 `eps`（是否值得旋转），应用用 `2eps`（旋转后是否真改变）

### 仍未还原
- `FUN_1406081e0` / `FUN_1405fdf00` 的具体运算
- `FUN_1405fd600` 阈值因子 1（读地址 `0x13f68559a` 异常，需复查该处指令长度）
- `FUN_1405fa320` 中 `xmm0` @ `0x14006abc1` 的 16 B 常量读数异常（疑 `{2.0,0.0}` 错位读）
- 旋转矩阵应用到 `A` 的哪些行/列；`FUN_1405fa320` 是否原地修改
- **真正的三角求解（前代/回代）函数定位** —— 不在 `FUN_1405fb2e0`
- `FUN_14144b190`（`sqrt` 慢路径）实现；`com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 的调用关系

---

## 第三十五轮（2026-04）

**主题**：复数除法（Smith 算法）与复数平方根的独立实现

### 核心发现
1. **`FUN_1406081e0`（394 B）= 复数除法（Smith 算法）**，签名 `cplx* cdiv(cplx* inout /*rcx*/, cplx* denom /*rdx*/)`，`rcx` 原地既是分子又是输出，返回 `rax = rcx`。
   - 溢出判据：`|x| ≥ 0x7FF0000000000000`（±Inf 或 NaN），用整数 `movq rax,xmm` / `and rax,0x7fffffffffffffff` / `cmp rax,0x7ff0000000000000` 实现（无 FP 异常、不阻塞流水线）
   - 分支 A（`|b.re|>|b.im|`）：`r=bi/br`，`d=br+r·bi`，`out.re=(ar+ai·r)/d`，`out.im=(ai−ar·r)/d`
   - 分支 B（`|b.re|≤|b.im|` 且 `bi≠0`）：`r=br/bi`，`d=bi+r·br`，`out.re=(ar·r+ai)/d`，`out.im=(ai·r−ar)/d`
   - 分支 C（`bi==0`）：`movups xmm0,[rcx]` / **`divpd xmm0, xmm3`** / `movups [rcx],xmm0` ⟹ SIMD 双 double 除法快速路径（`xmm3 = unpcklpd br,br` = `{br,br}`）
   - NaN 返回：写入 `0x7ff8000000000000`（**qNaN** @ `0x14006ab80`），触发条件 `d` 溢出或 `d==0`
2. **`FUN_1405fdf00`（313 B）= 复数平方根（稳定形式）**，签名 `cplx* csqrt(cplx* out /*rcx→rbx*/, cplx* in /*rdx*/)`，返回 `rax = rbx`。
   - **与 §3.34.5 `FUN_1405fb2e0` 内联版逐条同构（12 步全一致）** ⟹ §7.34 算法还原**独立确证**
   - 差异仅：`sqrtpd`（内联）vs `sqrtsd`（独立）；独立版用 `unpckhpd xmm0,xmm0` SIMD 技巧算 `b²`
3. **常量地址汇总**（11 个，全部验证）：
   - `0x140016da0` = `ffffffffffffff7f`×2 = **绝对值掩码**（`FUN_1406081e0`×2 / `FUN_1405fdf00`×3 / `FUN_1405fb2e0`×1）
   - `0x14001ecd8` = **`0.5`**；`0x14001efb2` = `0000000000800000`×2 = **符号掩码**
   - `0x14001ed00` = `1.0`；`0x14001ed28` = `2.0`；`0x140028760` = `4.0`
   - `0x14006ab10` = `0.75`；`0x14006ab88` = `-0.4375`；`0x14006ab80` = **qNaN**
   - `0x14006abc0` = `{2.0, 0.0}`；`0x14006abd0` = `{-1.0, 0.0}`
4. **调用关系**：`FUN_1405fa320` → `FUN_1406081e0`×3 + `FUN_1405fdf00`×1 + `FUN_14144b190`×4；`FUN_1405fb2e0` → `FUN_14144b190`×4；`FUN_1405f4e70` → `FUN_1406081e0`×1 + `FUN_140607b90`×2 + `FUN_1405fe830`×2 + `FUN_14144b190`×6；`FUN_1405fd600` → `FUN_14144b190`×3。**`FUN_14144b190` 共 17 次调用**（通用 `sqrt` 慢路径）

### 方法教训（★ 重要）
- **对齐性可作常量读取的正确性判据**：`0x140016da0 % 16 == 0` ✓（`movdqa` 要求）；`0x14001efb2 % 16 == 2` ✗ ⟹ 该处必用 `xorps xmm,[rip+d]` 内存操作数（非对齐 OK）—— 与反汇编一致 ⟹ 推断正确。
- **`andps`/`xorps` 指令长度不固定**：含 `66` 前缀时 9 B（如 `andps xmm2,[rip+d]` → `0x140016da0` 而非 `...da1`）。
- **SIMD 寄存器拆解 `re²+im²`**：`movups xmm0,[X]` → `mulsd xmm1,xmm0`（低槽 a²）→ `unpckhpd xmm0,xmm0`（复制高槽 b）→ `mulsd xmm0,xmm0`（b²）→ `addsd`。识别此模式 = 识别复数模长平方。
- **`divpd` 识别**：出现在复数除法中 ⟹ 纯实数除数的 SIMD 快速路径。
- **整数域溢出检查**：`movq rax,xmm` + `and rax,mask` + `cmp rax,inf_bits` ⟹ 无 FP 异常的 `isfinite` 实现。

### 设计意图（反推）
- **Smith 算法**：标准 `(ac+bd)/(c²+d²)` 在 `|c|~1e200` 时分母溢出为 Inf；Smith 令 `r=d/c`（`|r|≤1`），`d' = c+r·d ≤ 2max(|c|,|d|)` ⟹ **只需输入可表示**。音频 DSP 极点频率跨 1e-10~1e10 ⟹ 必需而非可选（LAPACK `zladiv` / C99 Annex G）
- **`bi==0` 单独 `divpd`**：实数除法是常见退化（对角矩阵、实系数）；`divpd` 吞吐翻倍。三路分支说明作者**显式写了快速路径**，非自动优化
- **整数域溢出检查**：`andps`+`comisd` 会设 FP 异常标志且慢；整数 `and`/`cmp` 无异常、可乱序并行
- **返回 `rax=out`**：C++ 运算符重载习惯（`a/=b` 返回 `a&`），支持链式调用
- **同一算法两种实例化**：`FUN_1405fb2e0` 内联（热循环，省调用开销）+ `FUN_1405fdf00` 独立（外层调用一次，减少代码膨胀）⟹ 典型 MSVC `__forceinline` / `noinline` 性能调优痕迹
- **`sqrtpd` vs `sqrtsd`**：结果相同；内联用 packed 为向量化循环预留，独立用 scalar 语义更明确

### 仍未还原
- **真正的三角求解（前代/回代）函数** —— `FUN_1405fb2e0` 是 Givens 旋转应用；需扫描 `FUN_1405fba86` 尾部 `call` 目标
- `FUN_140607b90`（元素访问器）参数顺序；`FUN_1405fe830`（向量构造）初始化；`FUN_14144b190`（sqrt 慢路径）实现
- `FUN_1405fd600` 阈值因子 1（读地址 `0x13f68559a` 异常）；`FUN_1405fa320` 中 `xmm0` @ `0x14006abc1` 读数异常
- 旋转矩阵应用到哪些行列；`com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系
- `0.75`/`-0.4375` 的数学含义（疑 Givens `cos`/`sin` 修正系数）

---

## 第三十六轮（2026-04）

**主题**：QR 主函数收尾、单位矩阵初始化器与 MSVC 容器析构模式

### 核心发现
1. **★ 函数边界判定修正**：`FUN_1405fba86` 前 10 B 是 `int3` 填充，**真实入口 `0x1405fba90`**，大小 `0x460` = **1,120 B**（§3.32 记 1,114 B）。**规则缺陷**：MSVC 在函数**之前**也插 `int3` 对齐填充 ⟹ 须向后跳过 `int3` 取第一个非 `int3` 字节。**此规则影响此前所有函数地址，需系统性复查。**
2. **`FUN_1405fe500`（169 B）= 复数矩阵构造器** `cmatrix* cmatrix_ctor(this /*rcx*/, cols /*rdx*/, rows /*r8*/)`：`n = cols*rows`、`operator new(n*16)`、逐元素清零、溢出检查 `n > 0x0FFFFFFFFFFFFFFF`、返回 `this`。**矩阵布局最终确证**：`+0x00` data / `+0x08` end / `+0x10` cap / **`+0x18` rows / `+0x20` cols**（行步长 `i*cols`）。
3. **`FUN_1405f45c0`（2,210 B）= 复数单位矩阵初始化器** `void cmatrix_eye(out /*rcx*/, m /*rdx*/, bool do_init /*r8b*/)`：清零全部元素 + 对角填 **`0x3ff0000000000000`（1.0）**，`min(rows,cols)` 限制。调用点仅 `0x1405fbba0`（QR 主函数内）⟹ **`Q := I`**。bool 参数允许跳过 `O(n²)` 清零（热路径优化）。
4. **`FUN_1405fb2e0` 尾部双路径完整还原**：
   - 路径 A（旋转）：`out[i+1] = (A(i+1,i+1) − s)·0.5`（半差形式），写 `[rax+rdi*8+0x10/0x18]`
   - 路径 B（不旋转）：直接复制 `out[i] = A(i,i)`，索引 `(cols+1)*i*2`
   - 循环 `inc rdi / cmp rdi,[rsp+0x38] / jae exit / jmp 0x1405fb390` ⟹ 路径 A 实际前进 2（**带状对角化**）
   - `out` 是**复数向量**（非矩阵）
5. **QR 主函数收尾序列**：① `test r15b,r15b / je` ⟹ **条件**调用 `FUN_1405fa320`（Q 累积）；② 清零 arg4/arg5；③ **无条件**调用 `FUN_1405fb2e0`（旋转应用）；④ 析构 R；⑤ 栈金丝雀 `0x1415a4500` + `FUN_141420760`（`__security_check_cookie`）。**无三角求解调用** ⟹ QR 只做分解 `A = Q·R`，求解由调用者完成。
6. **MSVC `std::vector<cplx>` 析构模式**（4 常量识别特征）：`and rdx, 0xfffffffffffffff0`（16 B 对齐 **⟹ 元素大小 16 B，可批量判定 vector 元素类型**）/ `cmp rdx, 0x1000`（大块阈值）/ `mov rcx,[rcx-8]`（分配块头）/ `add rdx, 0x27`(39) + `cmp rax, 0x1f`(31)（堆头开销与校验）/ `FUN_141430264`（`__fastfail`）/ `FUN_141420404`（`operator delete`）。
7. **断言行号表**：`0x16d`=365、`0x3b3`=947、`0x185`=389、`0x242`=578。断言处理 `FUN_140409d80`×3。
8. **异常抛出链**（8 函数）：`FUN_141430264`(__fastfail) → `FUN_140230630`(exception 构造) → `FUN_14022ee00`(string 拼接 ×4) → `FUN_1402689a0`(追加行号) → `FUN_140240960`(组装) → `FUN_14022c4f0`(what()) → `FUN_14110e9b0`(throw)。消息格式与 §3.27 的 `consistency check %d '%s' failed` **同源**。
9. **全 .text 调用者反查**：`FUN_1405fba90` **0 次**（无直接调用者、无 `.data` 函数指针、无 `lea` 引用）；`FUN_1405fb2e0`×1、`FUN_1405fa320`×1、`FUN_1405fd600`×2、`FUN_1405f4e70`×1、`FUN_1405f45c0`×1、`FUN_1405fe500`×2（`0x1405fbafe` + `0x140613fc9`）、`FUN_1405fdf00`×1、**`FUN_1406081e0`×13**（跨 gmm 区与 `0x1410f8...`/`0x1410fc...` ⟹ 复数除法跨模块通用）、`FUN_1405fe830`×5、`FUN_140607b90`×2。

### 方法教训（★ 重要）
- **`int3` 边界规则不完整**：MSVC 函数**前**也有 `int3` 对齐填充。正确规则：`func_start = 从候选起点向后跳过所有 int3，取第一个非 int3 字节`。**须复查此前所有函数地址。**
- **`and rdx, ~0xF` 可反推元素大小**：vector 析构中 `and ~0xF` ⟹ 元素 16 B（因指针差是 16 的倍数 ⟹ `×16 == |0xF`）。可批量判定 vector 元素类型。
- **`[data-8]` + `cmp 0x1f` + `add 0x27` = MSVC 大块分配头校验** ⟹ 识别 `operator delete` 调用点。
- **调用者反查用全 `.text` 的 `E8 rel32` 扫描**，比依赖 `funcs.tsv` 覆盖更可靠（后者只覆盖 `0x140225e70..0x1415f23d2`）。

### 设计意图（反推）
- **QR 不含求解**：秩揭示 QR 用于 IRLS / Levenberg–Marquardt，每次迭代重新分解但可复用 `Q`；分离求解 ⟹ 支持「只分解」（秩/条件数估计）、「分解+求解」、「分解+多右端求解」三种用法
- **`cmatrix_eye` 的 bool 参数**：`Q` 工作区可复用 ⟹ 跳过 `O(n²)` 清零（音频实时约束）
- **`min(rows,cols)`**：单位矩阵只对方阵有定义；支持 `m>n` 超定最小二乘（`Q` 为 `m×n` 列正交）
- **`FUN_1405fba90` 无调用者**：`com\gmm\` 是完整库，Pianoteq 只用子集；或 COMDAT 折叠（`/OPT:ICF`）；或虚表调用 —— 三者待判

### 仍未还原
- **三角求解（前代/回代）函数定位** —— 需扫 `0x140613...`（`FUN_1405fe500` 第二调用者）与 `0x1410f8...`（cdiv 其他调用者）
- `FUN_1405fba90` 调用者（0 个；COMDAT 折叠 vs 虚表）
- `FUN_140607b90` / `FUN_1405fe830` / `FUN_14144b190` 实现
- `FUN_1405fd600` 阈值因子 1（读地址 `0x13f68559a` 异常）
- `FUN_1405f45c0` 完整对角填充循环（`0x1405f4660` 之后）
- `0.75` / `-0.4375` 数学含义；断言字符串内容
- **函数边界规则系统性复查**（§3.36.2 新规则）

---

## 第三十七轮（2026-04）

**主题**：函数边界普查、间接调用混淆破解与极坐标分解

### 核心发现
1. **★ 函数边界新规则确立**：`func_start = 从 int3 块起点向后跳过全部 int3，取第一个非 int3 字节`。**普查 28,428 个边界全部需前移（100%）**。前移分布：15 B 9,652（33.9%）、4 B 5,564、13 B 3,136、10 B 1,468、8 B 1,327、7 B 1,301、11 B 1,088、12 B 1,032。
   - **地址修正 3 个**：`FUN_1405fba86`→`0x1405fba90`（+10）、`FUN_140043929`→**`0x14004392e`**（+5，§3.31 GUI 主模块）、`FUN_1400320b9`→**`0x1400320be`**（+5，LU）
   - **大小修正 13 个**：`FUN_1405fba90` 1,120；`FUN_1405fa320` 1,968；`FUN_1405fb2e0` 1,440；`FUN_1405fd600` 912；`FUN_1405f4e70` 4,464；`FUN_1405f45c0` 2,224；`FUN_1405fe500` 176；`FUN_1405fdf00` 320；`FUN_1406081e0` 400；`FUN_1405fe830` 1,824；`FUN_140607b90` 2,016；`FUN_14004392e` 265,536；`FUN_1400320be` 28,656
   - 大小差异原因：旧 `fsize()` 用 `bisect_right(old_bounds,a)`，尾部填充被算入上一函数
2. **★ 间接调用混淆公式【破解】**：**`target = P − 2·G`**（`P` = `.text` 内全局 uint64 函数指针，`G` = `.text` 内全局 int32）。
   - 化简：`a = b = &stack_P & 0xF` ⟹ 两次 `and eax,0xF` 一加一减净零
   - **验证**：`P = 0x140685b30` @ `0x1406234c8`、`G = 0x38e40` @ `0x1406234bc` ⟹ `0x140685b30 − 0x71C80 = 0x140613eb0` ⟹ **恰为已知函数入口** ✓
   - **普查**：`and eax,0xF`（`83 E0 0F`）**1,719 次**，其中 **961 处** 220 B 内含间接 `call`（`FF Dx`）；首个实例 `0x140269b2d`
   - **障眼法**：`&stack_P & 0xF` 依赖运行时栈布局 ⟹ 静态常量传播失败；运行时 `rbp−0x50` 必 16 B 对齐 ⟹ 值 ∈ {0,8} ⟹ 确定性抵消。「计算上不可解、运行上恒等」，成本 3 条指令
   - **解混淆自动化**：`83 E0 0F` 实例 → 向前搜 `8B 0D d32`（G，6 B）与 `48 8B 05 d32`（P，7 B）→ `target = P − 2G` → 验证函数入口
3. **`FUN_140613eb0`（1,488 B）= 零模长元素剔除**：判据 `re²+im² == 0.0`（**严格等于**，非 `<eps`）；NaN 保留（`jp`）；原地 `memmove`（`FUN_14146e050`）+ `end −= 16`；O(n²) 最坏。与 `FUN_1405fd600`（阈值置零）构成「阈值置零 → 物理删除」两级流水。
4. **`FUN_14060d870`（2,672 B）= 复数向量 → 双 `double[]` 极坐标分解**，8 参数（`rcx`=n、`rdx`=输入、`xmm2`/`xmm3`/`[rbp+0x70]` 三个 double、`[rbp+0x80]`/`[rbp+0x88]`/`[rbp+0x90]` 三个指针）：
   - `outA[i] = |2·eps·π + in[i].re| / 2π = |eps + re/(2π)|`（归一化相位/圈数，非负）；`outB[i] = in[i].im`
   - **4 路展开**（`add rcx,4` / `add rdx,0x40`），标量余数 `cmp rcx,r13 / jae`
   - **常量**：**π @ `0x140016fe8`**（`400921fb54442d18`）、**2π @ `0x140035608`**（`401921fb54442d18`）、绝对值掩码 @ `0x140016da0`（**第 5 个使用者**）
   - 溢出检查 `movabs rax, 0x1fffffffffffffff`；`FUN_14146e6f0` = `memset`
5. **`com\gmm\` 区域函数表（172 个）**：16–48 B 28 个（两组 32 B 访问器族：`FUN_1405f29f0`–`FUN_1405f2af0` 共 8 个、`FUN_140612e60`–`FUN_140613080` 共 20 个）；64–512 B 96 个；512–2048 B 39 个；2048–8192 B 8 个；>8192 B 1 个（**`FUN_1406007a0` 10,128 B**）。其他大型：`FUN_140608980` 7,936；`FUN_14060e630` 6,976；`FUN_1406113a0` 6,608；`FUN_140618840` 10,432；**`FUN_14061bc20` 14,752**。
6. **辅助函数**：`FUN_14146e050` = **`memmove`**；`FUN_14146e6f0` = **`memset`**；`FUN_140283850` 未知（`FUN_14060d870` 调 2 次）；**`FUN_1406130f0`（3,520 B）含 `FUN_1405fe500` @ `0x140613fc9` 与 `FUN_1406081e0` @ `0x14061403a`** ⟹ 三角求解强候选。

### 方法教训（★ 重要）
- **`int3` 边界必须向后跳过**：MSVC 函数前也有对齐填充。新规则：`func_start = 跳过全部 int3 后的第一个非 int3 字节`。旧规则导致 100% 边界错误。
- **`fsize()` 须用前移后的 starts**：否则尾部填充被算入上一函数（13 个函数大小偏小 6–16 B）。
- **混淆间接调用识别特征**：`and eax, 0xF`（`83 E0 0F`）+ 220 B 内 `FF Dx`。1,719 / 961 处。
- **混淆公式的验证方法**：算出的 `target` 若恰为已知函数入口 ⟹ 公式正确（本轮 `0x140613eb0` ✓）。
- **π / 2π 常量识别**：`400921fb54442d18` = π、`401921fb54442d18` = 2π。可用于批量定位相位/频率相关代码。
- **零模长判据**：`mulsd`×2 + `addsd` + `ucomisd 0` + `jp/jne` ⟹ `re²+im² == 0` 严格判据。

### 设计意图（反推）
- **混淆成本极低但对符号执行致命**：3 条指令（两次 `and` + 一次 `sub`）制造数据依赖链，掩盖 `P − 2G` 的简洁关系
- **严格 `== 0` 而非 `< eps`**：两级流水分工 —— `FUN_1405fd600` 阈值置零（数值噪声）、`FUN_140613eb0` 严格删除（确定无意义）。若用 `< eps` 会误删低频极点的虚部
- **原地 `memmove`（O(n²)）**：零元素稀少 ⟹ 平均接近 O(n)；避免额外分配 ⟹ **音频实时线程不允许大块分配**
- **`|ε + re/(2π)|`**：`re/(2π)` 是归一化相位（圈数），`ε` 是相位偏移保护；取绝对值保证非负；`2·eps·π` 的 `π` 因子把 `eps` 从圈数换算到弧度。**与 §3.20 `frrbmmdpno` 极点频率归一化一致**
- **4 路展开**：循环体仅 2×`addsd` + 1×`divsd` + 1×`andps` + 2×`movsd`，分支开销占比高；`add rdx,0x40` ⟹ 4×16 B 连续内存 ⟹ 硬件预取友好

### 仍未还原
- **三角求解函数定位** —— 强候选 `FUN_1406130f0`（3,520 B）；备选 `FUN_1406007a0`（10,128）、`FUN_14061bc20`（14,752）
- `FUN_14060d870` 截断部分（`0x14060de0b` 之后）；`FUN_140283850` 语义
- **961 处混淆间接调用的完整目标映射表**（可自动化提取）
- `FUN_140607b90`（2,016 B）/ `FUN_1405fe830`（1,824 B）/ `FUN_14144b190`（sqrt 慢路径）
- `FUN_1405fd600` 阈值因子 1；`0.75`/`-0.4375` 数学含义
- 32 B 访问器族（8 + 20 个）的字段映射；`com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系

---

## 第三十八轮（2026-04）

**主题**：复数向量归一化（相位对齐）、均值归一化与 QR 调用链闭合

### 核心发现
1. **★ `FUN_1405fba90`（QR 主函数）调用者定位【推翻 §3.36.9】**：全 `.text` 扫描 `E8 rel32` ⟹ **唯一调用者 `0x1406140dc`**，在 `FUN_140613eb0` 内。§3.36.9 错误原因：扫描范围 `0x1405f0000..0x140610000` 上界过小。**教训**：`com\gmm\` 延伸至 `0x140620000` 以上。
2. **`FUN_140613eb0`（1,488 B）= 复数 QR 分解管线**（17 个 call）：去零(`memmove` @ `0x140613f1e`) → 向量构造(`FUN_1405fe830` @ `0x140613fa7`) → 矩阵构造(`FUN_1405fe500` @ `0x140613fc9`) → 复数除法(`FUN_1406081e0` @ `0x14061403a`) → **QR 分解(`FUN_1405fba90` @ `0x1406140dc`)** → 释放 ×2(`FUN_141420404`) + `__fastfail`×2 + 断言 + `sqrt` 慢路径。**`ipdata_pole_adata` 极点拟合求解阶段的强候选**。
3. **`FUN_1405fb880`（528 B）= 复数向量归一化 + 相位对齐（gauge fixing）**：
   - 阶段 1：`‖v‖ = sqrt(Σ|vᵢ|²)`；阶段 2：`|v[0]|`
   - 阶段 3 分支：`‖v‖==0 ⟹ 跳末尾`；`|v[0]|==0 ⟹ c2 = 1.0/‖v‖`（`1.0` @ `0x14001ed00`）、`c1 = 0`
   - 阶段 4（防溢出缩放 + 复数除法）：`mx = max(|re|,|im|)`（`maxsd`）⟹ `v[0]/mx`、`(|v[0]|/mx, 0)` ⟹ `FUN_1406081e0`（Smith）⟹ `c1 = r.im/(|v[0]|+‖v‖)`、`c2 = r.re/(...)`
   - 阶段 5：原地复数乘法 `z' = z·(c2 + c1·i)` ⟹ `re' = re·c2 − im·c1`、`im' = re·c1 + im·c2`（**先写 im' 后写 re'**）
   - 阶段 6：`x·0.0 == 0.0` NaN 检测（`mulsd`/`ucomisd`）⟹ `memset` 清零；末尾 **`movabs rcx, 0x3ff0000000000000`** ⟹ `v[0] := 1.0 + 0i`
   - 数学：`w = v[0]/(|v[0]|·(|v[0]|+‖v‖))`，`v' = v·w`，`v'[0] = 1+0i` ⟹ **消除全局相位自由度**
4. **`FUN_1406130f0`（3,520 B）= 均值归一化 + 最小二乘**（**非三角求解**，推翻 §3.37.7）：
   - `mean = Σv[i]/n`（`cvtsi2sd` 转 double）
   - `A[i] = v[i]/mean − 1.0`；`B[i] = (1−A[i])·0.5/mean = (2 − v[i]/mean)·0.5/mean = (1 − v[i]/(2·mean))/mean`
   - **常量确证**：`C1 = 1.0` @ `0x14001ed00`、`C2 = 0.5` @ `0x14001ecd8`
   - `lea r15, [rsi+1]` ⟹ 分配 `n+1` 个 double ⟹ 多项式拟合系数
5. **常量地址复用总表（13 个）**：`0x140016da0` 绝对值掩码（**5 函数 9 次**）；`0x14001ecd8` = `0.5`；`0x14001ed00` = `1.0`；`0x14001ed28` = `2.0`；`0x140028760` = `4.0`；`0x14001efb2` 符号掩码；**`0x140016fe8` = π**；**`0x140035608` = 2π**；`0x14006ab10` = `0.75`；`0x14006ab88` = `-0.4375`；`0x14006ab80` = **qNaN**；`0x14006abc0` = `{2.0,0.0}`；`0x14006abd0` = `{-1.0,0.0}`
6. **gmm 区域数值密度普查**（cdiv/divsd/mulsd/subsd/dec）：`FUN_1405fa2b0`(2,080) 2/1/19/7/0；`FUN_14060d870`(2,672) 2/11/4/1/8；`FUN_1405f4e70`(4,464) 1/7/44/15/12；`FUN_140613eb0`(1,488) 1/2/15/4/1；`FUN_1405fb880`(528) 1/7/9/1/0；`FUN_1406130f0`(3,520) 0/3/45/12/5；`FUN_1405fb2e0`(1,440) 0/4/32/9/1；`FUN_140607b90`(2,016) 0/10/23/3/1；`FUN_140608980`(7,936) 0/5/23/5/4；`FUN_14060af90`(2,464) 0/4/7/2/1；**`FUN_14060e630`(6,976) 0/7/6/0/7** ⟵ 回代强候选

### 方法教训（★ 重要）
- **调用者反查必须覆盖全 `.text`**：§3.36.9 用 `0x1405f0000..0x140610000` 漏掉 `0x140613eb0`（在 `0x140613eb0`）⟹ 误判「无调用者」。正确范围至少 `0x1405f0000..0x140620000`。
- **数值密度普查可快速筛选候选**：`dec` 递减 + `divsd` 除对角 + `subsd` 累加 ⟹ 回代特征；`FUN_14060e630`（dec 7 / divsd 7 / subsd 0）最强。
- **`maxsd` + `andps` 组合 = 防溢出缩放**：`mx = max(|re|,|im|)` 后除以 `mx` ⟹ 缩放到 `[-1,1]`，再交给 Smith 复数除法。
- **`x·0.0 == 0.0` = `isfinite` 的单指令实现**：NaN/±Inf 失败。代价是触发 `FE_INVALID`。
- **复数乘法识别**：`mulsd`×4 + `addsd` + `subsd` + 写回两个 double ⟹ `z' = z·w`（`re' = re·c2 − im·c1`、`im' = re·c1 + im·c2`）。

### 设计意图（反推）
- **相位对齐（gauge fixing）**：极点拟合的系数向量有全局相位自由度（`v` 与 `v·e^{iθ}` 拟合相同）；不固定 ⟹ Jacobian 秩亏 ⟹ 秩揭示 QR 报「秩 < n」。固定 `v[0] = 1+0i` ⟹ 参数唯一可辨识 ⟹ 秩恢复满
- **`|v[0]|·(|v[0]|+‖v‖)` 而非 `|v[0]|²`**：`1/z = conj(z)/|z|²` 的分母在 `|z|~1e-160` 下溢；`|z|+‖v‖ ≥ |z|` ⟹ 乘积不小于 `|z|` ⟹ 避免下溢
- **双重防溢出（纵深防御）**：调用者 `max(|re|,|im|)` 缩放 + Smith 内部 `r = d/c`（`|r|≤1`）⟹ 每层独立保证不溢出 ⟹ 音频实时 DSP 要求
- **`x·0.0` NaN 检测**：一条 `mulsd` + 一条 `ucomisd` 完成 `isfinite`；代价是触发 `FE_INVALID` ⟹ 说明未启用严格 FP 异常模式
- **`FUN_1406130f0` 的 `B[i] = (1 − r/2)/mean`**（`r = v[i]/mean`）：`r=2` 时 `B=0`，`r=0` 时 `B=1/mean` ⟹ 可能是加权最小二乘权重或多形式基函数

### 仍未还原
- **三角求解（前代/回代）定位** —— 候选 `FUN_14060e630`（6,976，dec 7/divsd 7/subsd 0）、`FUN_1405fa2b0`（2,080，cdiv 2）、`FUN_140608980`（7,936）
- `FUN_140613eb0` 完整流程；`FUN_140231320`/`FUN_1402834d0`/`FUN_14144ac20`/`FUN_14143b110` 语义
- `FUN_1406130f0` 的 `n+1` 系数分配与后续求解；`FUN_1405fb880` 的调用者
- `FUN_140607b90`/`FUN_1405fe830`/`FUN_14144b190`；`FUN_1405fd600` 阈值因子 1
- `0.75`/`-0.4375` 数学含义；961 处混淆调用目标映射表
- `com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系

---

## 第三十九轮（2026-04）

**主题**：音高/谐波合成 DSP 主函数、内部 powf 与音乐常量普查

### 核心发现
1. **`FUN_14060e630`（6,976 B）= 音高/谐波合成 DSP 主函数**（**排除回代候选**）：
   - 依据：全单精度（`movss`/`divss`/`mulss`/`addss`/`cvtsi2ss`/`cvtps2pd`/`cvtss2sd`）；大结构体偏移（`+0x108`/`+0x6f0`/`+0x6f8`/`+0x78`/`+0x148`/`+0x1a0`/`+0x1f8`/`+0x220`/`+0x248`/`+0x270`）；无 `FUN_1406081e0` 调用
   - **`sar r14, 2`** ⟹ **元素 4 B = `float`**（对比 gmm 的 `sar 4` = 16 B 复数）
   - 阶段 1：`powf(x / 440.0, y)`（**A4 标准音高** @ `0x140016ff4`）
   - 阶段 3：`out[i] = base × scale × i / 100.0`（**`100.0`** @ `0x14001ee24`）⟹ 线性谐波序列（泛音列 / 不谐和度一阶近似）
2. **★ `uint64 → float` 精确转换技巧**（MSVC 生成的标准模式）：`(u>>1) | (u&1)` ⟹ `cvtsi2ss` ⟹ `addss`（×2 补偿）。原理：`cvtsi2ss` 只接受 int64；值域减半到 `[0,2⁶³)`，保留最低位避免 `>>1` 精度损失，×2 还原使舍入误差最小。**证明源码用 `size_t` 循环变量**。对比 §3.38.5 的 `cvtsi2sd xmm0, rax`（int 计数，直接转换）。
3. **`FUN_14143c0a0`（3,776 B）= 内部 `powf`**（fdlibm / MSVC CRT 风格；**导入表无 `powf`/`pow`/`expf`/`logf`**）：
   - `cmp dword ptr [rip+0x1c6d79],0 / jne` ⟹ **运行时 CPU 特性分派**（SSE vs AVX 路径）
   - `punpckldq xmm1,xmm0` ⟹ `{x,y}` 打包；`btr eax/ecx,0x1f` ⟹ 清符号位
   - `cmp r9d, 0x3f880000`（**17/16 = 1.0625**）⟹ `f` 分段阈值
   - `shr rcx, 0x2c`（**44 位**）⟹ 指数+尾数高位；`or ecx, 0x3fe00 / shl rcx,0x2c` ⟹ 构造 `2^(m−1)`（指数域 1022）
   - `psrlq xmm3, 0x34`（**52 位**）⟹ 纯指数
   - **两次 `[rcx+rax*8]` 查表**（`T[j]` 与 `L[j]`）⟹ 32 项表
   - `cvtpd2dq`/`cvtdq2pd` ⟹ `2^k` 分解
   - 结构：`pow(x,y) = 2^(y·log2(x))`；`x = 2^m·(1+f)`，`log2(1+f) ≈ L[j] − P(f)`
4. **★ 音乐常量普查（`.text` 段内）**：`440.0f` **9 次** + `440.0d` **3 次**（A4 标准音高，共 12 处）；`12.0f` **73 次** + `12.0d` 1 次（十二平均律，共 74 处）；`100.0f` **40 次**；`2.0f` 6,643 次。
   - `powf(f/440, 1/12) = 2^(n/12)` ⟹ 半音比；`powf(f/440, 12) = 2^n` ⟹ 八度位置
5. **音频引擎状态结构体偏移表**：`rdx`：`+0x108` int n、`+0x120` 源指针、`+0x6f0`/`+0x6f8` float 数组（`sar 2` ⟹ 4 B）；`r15`（=rdx）：`+0x28` float 阈值、`+0x40` float 数组、`+0x78` float 音高基准、`+0x148` float 缩放；`rsi`（=rcx）：`+0x1a0` float powf 指数、`+0x1f8`/`+0x220`/`+0x248` 源指针、`+0x270` float 状态标志。**`rdx` 对象至少 0x700 字节**。
6. **辅助函数**：`FUN_14024af50`×5 数组复制；`FUN_14024e9a0`×2 元素访问；`FUN_1405422e0`×5 缓冲区分配（`rcx=out`/`rdx=n`/`r8=len`）；`FUN_1405fe4e0`×4 缓冲区构造；`FUN_140326290` 数组填充；`FUN_1405fbf60` 返回 `xmm0`；`FUN_1406068e0` gmm 区内 64 B；`FUN_140229a90` 释放。

### 方法教训（★ 重要）
- **单精度 vs 双精度可判定模块归属**：全 `movss`/`mulss`/`divss` ⟹ 实时音频 DSP；全 `movsd`/`mulsd` + 复数 ⟹ `com\gmm\` 数学库。
- **`sar N` 反推元素大小**：`sar 2` ⟹ 4 B float；`sar 3` ⟹ 8 B double；`sar 4` ⟹ 16 B 复数。
- **`440.0` / `12.0` / `100.0` 可作音乐语义探针**：批量搜索这些常量的引用位置可定位音高/调律代码。
- **内部 `powf` 识别特征**：`cmp r9d, 0x3f880000`（17/16）+ `shr rcx,0x2c`（44）+ `or ecx,0x3fe00` + `psrlq xmm3,0x34`（52）+ 两次 `[rcx+rax*8]` 查表 + `cvtpd2dq`。
- **区域划分须按语义而非地址**：`FUN_14060e630` 在 gmm 地址区间但属 DSP 模块。

### 设计意图（反推）
- **精度分层**：拟合阶段（离线/初始化）用 double 保证 QR 数值稳定；合成阶段（实时）用 float 保证 SIMD 吞吐（`mulps` 8 vs `mulpd` 4 通道）与内存带宽
- **440 Hz 基准**：国际标准音高 A4。以它为基准 ⟹ `powf(f/440, 1/12) = 2^(n/12)` 半音比；调律偏移只需改 `440.0` 常量
- **`base × scale × i / 100` 线性谐波**：钢琴不谐和度 `f_n = n·f_0·sqrt(1+B·n²)` 的一阶近似；`i/100` 归一化谐波序号（百分比刻度），`scale` 是不谐和度斜率；精确模型可能用 `powf` 在后续阶段
- **内部 `powf`**：MSVC 旧版 CRT 的 `powf` 是 `pow` 的 float 包装；Pianoteq 静态链接了 AVX 优化的自定义实现（`cmp [rip+..],0 / jne` 运行时特性分派）
- **`uint64→float` 特殊处理**：编译器生成代码，证明源码用 `size_t` 循环变量

### 仍未还原
- **三角求解（前代/回代）定位** —— 剩余候选 `FUN_1405fa2b0`（2,080，cdiv 2）、`FUN_140608980`（7,936）；也可能分散在 `com\eng\`（31 文件）/ `com\dsp\`（23 文件）
- `FUN_14060e630` 截断部分（`0x14060e8db` 之后）与调用者；`FUN_14143c0a0` 的查表内容
- `FUN_1405422e0`/`FUN_1405fe4e0`/`FUN_140326290`/`FUN_1405fbf60` 语义
- `FUN_140607b90`/`FUN_1405fe830`/`FUN_14144b190`；`FUN_1405fd600` 阈值因子 1
- `0.75`/`-0.4375` 数学含义；961 处混淆调用目标映射表
- `com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系；**音乐常量完整引用图**

---

## 第四十轮（2026-04）

**主题**：十二平均律频率系统 —— MIDI 扩展范围与 1/48 微调分辨率

### 核心发现
1. **★ `440.0` 是用户可调参数**（非硬编码）：`FUN_1405db680`（58,288 B）两次调用 `register_param(obj+0x750/+0x3770, type_id=6, float=440.0, name=r9, flags=0x3F)`（`FUN_1402f44c0`）⟹ 支持 415 Hz（巴洛克）/ 440 / 442 Hz（乐团）/ 432 Hz 调律。
2. **★ MIDI 范围 −12 .. 128（141 半音）**：`FUN_14029cd30`（3,664 B）：
   - `f_low = exp2f(−6.75) × 440.0 = 4.0879 Hz` ⟹ **MIDI −12.0**（`−6.75 = −81/12 = (−12−69)/12`）
   - `f_high = exp2f(59/12) × 440.0 − 1.0 = 13288.75 Hz` ⟹ **MIDI 128.0**（`59/12 = (128−69)/12`）
   - **超出标准 MIDI 0..127 上下各 12 个半音**；`−1.0` 是开区间上界保护
   - 前置：键盘状态标记 `key_list[i] → state[idx] = 1`（`int[]`）
   - 常量：`0x1400250d8` = `−6.75`（`0xc0d80000`）、`0x1400250c8` = `4.916666507720947 = 59/12`（`0x409d5555`）
3. **★ 十二平均律公式确证**：`f(n) = 440.0 × 2^((n − 69)/12.0)`。`FUN_14060c3c0`（784 B）常量组（指令长 9 B 修正）：`xmm7`=`1.0`@`0x140016fdc`、`xmm9`=**`440.0`**@`0x140016ff4`、`xmm10`=**`12.0`**@`0x14001edc4`、`xmm11`=**`0.020833373`(1/48)**@`0x14006aae8`、`xmm12`=`0.5`@`0x140016fc4`、`xmm13`=`12.0`(double)@`0x14001ed48`。
   - 验证：MIDI 0→8.176 Hz；21(A0)→27.500；69(A4)→440.000；108(C8)→4186.009；127→12543.854
4. **★ `1/48` 微调分辨率**（`0.020833373` @ `0x14006aae8`）= **2.083 音分**；`48 = 4×12` 便于整数运算；推测为音高量化步长（避免浮点累积误差）或弯音分辨率。
5. **★ `FUN_141449f90` = `exp2f`（`2^x`）**：识别特征 `shr eax,0x14`（20 位）/ `and eax,0x7ff`（11 位）/ `cmp eax,0x430`（1072 ⟹ 2^49 溢出阈值）/ `cvtss2sd`；全局数学加速分派 `and eax,3 / cmp al,3 / je`。与 §3.39.4 的 `powf`（`FUN_14143c0a0`）分工：`powf` 通用幂（`powf(f/440,y)`），`exp2f` 音高换算。
6. **音乐常量引用普查**：`440.0f` **12 处 / 10 个函数**（`FUN_14024e9d0` 32,400；`FUN_14029cd30` 3,664 ×2；`FUN_1402a1d70` 928；`FUN_1403e63c0` 864；`FUN_1404d5e00` 2,384；**`FUN_1405db680` 58,288 ×2**；`FUN_14060c3c0` 784；`FUN_14060e630` 6,976；`FUN_1407ea020` 3,312）；`100.0f` **73 处 / 60+ 函数**。
7. **巨型函数清单（`100.0f` 引用者）**：`FUN_1411de3b8` **130,356 B**；`FUN_1412b61fc` **99,480 B**（3 处）；`FUN_141349d38` **91,028 B**；**`FUN_1405db680` 58,288 B**（7 处）；`FUN_141341a68` 33,488 B；`FUN_14024e9d0` 32,400 B；`FUN_140695c50` 23,936 B；`FUN_1412afa90` 23,164 B（5 处）；`FUN_14061bc20` 14,752 B（2 处）⟹ 音频引擎主循环。
8. **完整音高系统架构**：参数层（`FUN_1405db680` A4 注册）→ 音域层（`FUN_14029cd30` MIDI −12..128）→ 频率层（`FUN_14060c3c0` 十二平均律 + 1/48 微调）→ 合成层（`FUN_14060e630` `powf` + 谐波序列）。

### 方法教训（★ 重要）
- **常量引用普查可重建模块调用图**：扫描 `movss/mulss/divss/addss/subss xmm,[rip+d]` 的目标地址，按常量归类 → 定位语义模块。`440.0` 12 处、`100.0` 73 处。
- **八度偏移反推 MIDI 范围**：`2^((n−69)/12)` ⟹ 由常量 `−6.75` / `59/12` 反解 `n = −12` / `n = 128`。
- **指令长度决定常量读数**：`movss xmm9,[rip+d]`（xmm8–xmm15）= 9 B；用 8 B 算得错位 1 字节（`0xdc000041` vs `0x43dc0000`）。**对齐/已知值可作校验**。
- **`exp2f` 识别**：`shr eax,0x14` / `and eax,0x7ff` / `cmp eax,0x430` / `cvtss2sd`。与 `powf`（`cmp r9d,0x3f880000` / `shr rcx,0x2c` / `or ecx,0x3fe00` / `psrlq 0x34`）区分。
- **参数注册识别**：`mov byte [rsp+0x20], flags` / `movss xmm2, default` / `mov edx, type_id` / `mov r9, name` / `lea rcx, [obj+off]` / `call register` / `mov [rax+0x18], flag`。

### 设计意图（反推）
- **MIDI 扩展 ±12 半音**：下界 −12（4.09 Hz）支持次低音合成与音高下弯；上界 128（13.29 kHz）支持超音域泛音与上弯；**合成器内部是浮点音高，MIDI 只是输入映射** ⟹ 允许 MIDI 范围外连续滑音（物理建模的连续激励）
- **`1/48` 半音**：48 = 4×12 便于整数运算；`2^(1/48) = 1.014545`（1.45% 频率）；推测为内部音高量化步长（避免浮点累积误差，音高可精确比较/排序）或弯音分辨率（`pitch_bend/8192 × 48/12` = 4 八度）
- **A4 可调**：专业音频软件须支持 415 Hz（巴洛克）/ 440（1939 国际标准）/ 442（现代乐团）/ 432；硬编码会失去专业用户 ⟹ 注册为参数（`type_id=6`、`flags=0x3F`）暴露在 GUI
- **上界 `−1.0`**：`f_high` 作数组边界/循环上限，`for (i=0; f[i] < f_high; i++)` 开区间 ⟹ 避免浮点比较边界误差
- **`exp2f` 而非 `powf(2,x)`**：`powf(2,x)` 需先算 `log2(2)=1` 多余运算；`exp2f` 直接查表；十二平均律核心是 `2^(k/12)` ⟹ `exp2f` 自然选择

### 仍未还原
- `FUN_1402f44c0`（参数注册）完整签名与 `type_id=6` 含义；`FUN_1408405d0`/`140840490`/`140840510`
- `FUN_14060c3c0` 完整算法；`FUN_14029cd30` 截断部分（`0x14029d017` 之后）；`FUN_141449f90` 完整实现
- 音高系统调用图（`FUN_1405db680` / `FUN_14029cd30` 的调用者）
- **三角求解（前代/回代）定位** —— 剩余 `FUN_1405fa2b0`（2,080）、`FUN_140608980`（7,936）
- `100.0f` 73 处引用的语义分类；961 处混淆调用目标映射表
- `com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系

---

## 第四十一轮（2026-04）

**主题**：标量属性注册系统 —— type_id 枚举与单位语义

### 核心发现
1. **`FUN_1402f44c0`（112 B）= 参数描述结构体初始化器**：
   - 签名 `param_desc* init_param_desc(this /*rcx*/, int type_id /*edx*/, float default_v /*xmm2*/, void* name /*r9*/, uint8_t flags /*[rsp+0x50]*/)`
   - **参数描述结构体 40 B**：`+0x00` int32 type_id、`+0x08` void* name、`+0x10` void* name2（同 +0x08）、`+0x18` int32 = 2、`+0x1c` float default_value、`+0x20` uint8 flag
2. **★ `flags` 是字符**：
   - `0x00` ⟹ **断言失败**（行号 55）
   - `0x2B` `'**+**'` ⟹ flag = 0（**加法型**：dB/偏移，2 次）
   - `0x2A` `'**\***'` ⟹ flag = 1（**乘法型**：比率/增益，1 次）
   - `0x3F` `'**?**'` ⟹ flag = `(type_id == 0)`（**无量纲**，123 次，97.6%）
3. **★ 断言源文件确证**：`0x14002bec0` = **`ptq\eng\scalar_properties.cc`**，行号 **55** ⟹ 与 §3.31 源码树（`ptq\eng\` 87 文件）吻合 ⟹ **标量属性模块**。`FUN_14110ca30` = 断言处理。
4. **★ 164 处调用，`type_id` 18 类**（126 处解析成功，38 处其他传参形式）：**`9` 42 次**（33%）、**`16` 28 次**（22%）、**`6` 12 次**（9.5%）、`12` 7、`4` 7、`7` 5、`3` 5、`18` 4、`8` 3、`15` 2、`1` 2、`14` 2、`5` 2、`17`/`10`/`30`/`11`/`13` 各 1。**全部在 `FUN_1405db680`（58,288 B）内** ⟹ 标量属性注册主函数。
5. **★ `type_id = 6` = 频率/时间（Hz 或 s）【确证】**：全部 12 处默认值 —— `44100.0`×2（**采样率**，`0x1405e6f99`/`0x1405e6fc5`）；`440.0`×2（**A4**，`0x1405e72d4`/`0x1405e97ae`）；`22050.0`（**奈奎斯特** 44100/2，`0x1405e8cad`）；`16000.0`（低采样率，`0x1405e8ce0`）；`250.0`；`2.5`；`2.0`；`0.009999999776482582`×2（10 ms）；`5.0`。
6. **`type_id = 9`（42 次）默认值**：−12.0（−12 dB）、−15.0、80.0（80%）、3.0、100.0、25.0、12.0、24.0、**0.1785714328289032 = 1/5.6** ⟹ 多为负数/整数 ⟹ dB / 百分比 / 计数。
7. **`type_id = 16`（28 次）默认值**：0.10000000149011612、0.20000000298023224、8.0、2.5 ⟹ 多为 0–1 小数 ⟹ 比率 / 归一化系数。
8. **参数系统 ↔ 音高系统连接**：`440.0` 通过 `type_id = 6`（频率）注册 ⟹ `FUN_14060c3c0` 十二平均律读取该参数作 A4 基准 ⟹ 用户调整 415/440/442 Hz 后公式自动适配。

### 方法教训（★ 重要）
- **断言消息可反推源文件名**：`lea rcx,[rip+d]` 指向的字符串就是 `__FILE__`（如 `0x14002bec0` = `ptq\eng\scalar_properties.cc`），`mov edx, 行号` 是 `__LINE__`。**这是定位源文件的直接手段**。
- **参数注册模式识别**：`mov byte [rsp+0x20], flags` / `movss xmm2, default` / `mov edx, type_id` / `mov r9, name` / `lea rcx,[obj+off]` / `call init` / `mov [rax+0x18], flag`。
- **调用点向前扫描提取立即数**：`mov edx, imm32`（`BA`）/ `movss xmm2,[rip+d]`（`F3 0F 10 05 d32` 或 `F3 44 0F 10 05 d32`）⟹ 批量统计 `type_id` 与默认值分布。
- **`flags` 用字符而非枚举** ⟹ 需按 ASCII 解释（`0x2B`='+'、`0x2A`='*'、`0x3F`='?'）。

### 设计意图（反推）
- **`type_id` 而非字符串**：`int` 比较快数个数量级；编译期类型安全；一处定义 → GUI 全局显示格式（`%.1f Hz`/`%.2f dB`/`%d %%`）
- **`flags` 字符语义**：`'+'` ⟹ 加法型（`v = base + x`，dB/偏移）；`'*'` ⟹ 乘法型（`v = base × x`，比率/增益）；`'?'` ⟹ 无量纲直接使用 ⟹ **「相对 vs 绝对」标记** ⟹ GUI 据此选滑块行为（对数/线性）
- **`flags == 0` 触发断言**：`flags` 是必需参数，遗漏即编程错误；编译期无法捕获的契约用断言强制
- **`type_id = 9` 最多（42 次）**：通用标量（dB/百分比/计数）是音频引擎最常见的参数类型
- **`22050.0` 独立参数**：奈奎斯特频率注册为独立参数而非运行时计算 ⟹ 允许用户覆盖（降上限省 CPU）+ 避免每次除法；但会与采样率不一致 ⟹ GUI 需联动

### 仍未还原
- **`type_id` 完整枚举表**（18 类仅 `6` 确证；`1/3/4/5/7/8/10/11/12/13/14/15/17/18/30` 待定）
- 38 处未解析 `type_id`（其他传参形式）；`FUN_1408405d0`/`140840490`/`140840510`
- 参数描述结构体的**读取方**；`flags` 与 GUI 滑块行为对应；两次 `44100.0` 注册的对象差异；`1/5.6` 物理含义
- **三角求解（前代/回代）定位** —— 剩余 `FUN_1405fa2b0`（2,080）、`FUN_140608980`（7,936）
- 961 处混淆调用目标映射表；`com\gmm\` 与 `ipdata_pole_adata`/`frrbmmdpno` 调用关系

---

## 第四十二轮（2026-04）

**主题**：断言 `__FILE__` 普查 —— 133 个源文件的完整映射

### 方法（★ 可复用，推广 §3.41）
全 `.text` 扫描 `lea rcx,[rip+d32]`（`48 8D 0D d32`），目标在 `.text` 内且指向 ASCII 路径字符串（`*.cc/*.cpp/*.c/*.h/*.hpp/*.mm`）⟹ 断言的 `__FILE__`。断言模式：`mov edx,<行号>` / `lea rcx,[rip+d]`（`__FILE__`）/ `lea r8,[rip+d]` / `lea r9,[rip+d]` / `call <handler>`。**局限**：只覆盖含断言的文件（纯数据结构/数学库不出现）。

### 核心成果
1. **133 个唯一源文件 / 1,501 次断言引用**（相对 §3.31 的 306 文件覆盖 **43%**）
2. **目录统计（14 个）**：`ptq\eng` **34 文件/684 断言（45.6%）**；`com\plug` 15/192；`com\eng` 16/183；`com\dsp` 13/128；`ptq\plug` 22/114；`com\bas` 14/103；`ptq\sta` 5/43；`com\rev` 3/29；`com\lm` 3/12；`com\sta` 3/6；`com` 2/3；`com\prot` 1/2；`com\bas\crypto` 1/1；**`com\3p\nks` 1/1（★ 新目录 ⟹ NKS 支持）**
3. **★ `com\gmm` 零断言** ⟹ 数学库**不做运行时检查**，只靠数值防护（`FUN_14144b190` sqrt 慢路径、Smith 除法、qNaN）⟹ **断言会破坏实时性**（音频线程不能 abort）
4. **★ 断言最多的文件**：`ptq\eng\ngeo_torgentor.cc`(110，引擎生成器)；`com\plug\xui.cc`(89)；`ptq\eng\manager.cc`(71)；**`com\eng\ipdata_pole_adata.cc`(59，★ 极点拟合 ⟹ §3.20，与 `com\gmm\` QR 直接关联)**；**`ptq\eng\frrbmmdpno.cc`(57，★ 频域内核)**；`ptq\eng\qaram.cc`(54)；`sbimpulse.cc`(49)；`param_ref.cc`(46)；`basic_allocator.cc`(45)；`morph_instr.cc`(45)
5. **★ DSP 13 文件全部确证**：`ffcvtnov.cc`(26 FFT 卷积)；`simd_vector.cc`(21 SIMD)；`retlir.cc`(20 滤波器)；`schnkle_nucnk.cc`(19)；`delay_buffer.cc`(14)；`mcmixer.cc`(13)；`pqresample.cc`(6 重采样)；`interleaved_sample_data.cc`(2)；`varying_scalar.cc`(2 参数平滑)；`wavio.cc`(2)；`anti_click.cc`(1 防爆音)；`multichannel_delay.cc`(1)；`spatap.cc`(1)
6. **★ 混响**：`room_foorvb.cc`(13)；`reverb_impulse_synth.cc`(11 脉冲合成)；`reverb_impulse_manager.cc`(5)；`piano_foorvb.cc`(9)
7. **★ 调律/微调（§3.40 延伸，四个源码模块补齐）**：`microtuning_layout.cc`(4)；`tuning_psterts.cc`(4)；`microtuning_component.cc`(5)；`fine_tune_param_info.cc`(3)
8. **★ 授权/加密**：`adolic_iclenting.cc`(6 音频授权)；`mgmtela_ploader.cc`(4)；`gwatg.cc`(2)；**`com\bas\crypto\rpmdrp128.cc`(1)**；`tpolpuss_thrmlpe.cc`(2)；`probufc_stattion.cc`(1)；`app_store_purchases.cc`(1)
9. **★ 参数系统跨 13 个文件**：`qaram.cc`(54)；`param_ref.cc`(46)；`scalar_properties.cc`(6)；`public_parameters.cc`(6)；`all_user_params.cc`(5)；`param_group.cc`(5)；`eng_param_controller.cc`(1)；`param_interpolators.cc`(21)；`param_tree_selection.cc`(8)；`varying_scalar.cc`(2)；`param_edit_popup.cc`(2)；`fine_tune_param_info.cc`(3)；`custom_slider.cc`(8)
10. **★ 34 个混淆文件名映射**：`qaram`→`param`；`psterts`/`pstlots`→`presets`；`pvnino`→`piano`；`retlir`→`filter`；`ngeo_torgentor`→`engine_generator`；`sygeg_bottlegor`→`synth_engine_governor`；`pmgrets_gernaer`→`param_generator`；`pcab_polynet`→`piano_cabinet_polynet`；`ffcvtnov`→`fft_convolution`；`midiretlir`→`midi_filter`；`qupl_jplg_fmtin`→`plugin_format`；`pstlots_ordder`→`presets_order`；`fsnn_nsoise_strse`→`fast_noise_source`；`adolic_iclenting`→`audio_licensing`；`sftolos`→`soft_limiter`?；`pcfgsisten_fontig`→`config_system_font`?；`probufc_stattion`→`product_activation`?；`sbimpulse`→`sub_impulse`?；`smgrles_genrmer`→`samples_generator`?。**13 个未知**：`schnkle_nucnk`/`usnp`/`woosh`/`mgmtela_ploader`/`tpolpuss_thrmlpe`/`bxscs_ctox`/`atcdlg_loader_log`/`acburl_motiorl`/`prcopod_betimpent`/`lqe_jcce_gui`/`gwatg`/`spatap`/`uipchli_cnetli_lchanger`
11. **★ 混淆边界 = 产品边界**：`com\` 基础库未混淆（`nks_support` `threadpool` `mutex` `i18n` `mregex` `env` `utftools` `string_utils` `chrono` `sigslot` `image_resampler` `delay_buffer` `mcmixer` `oversampler` `basic_allocator` `wavio` `transport`）⟹ 跨项目复用库不混淆；`ptq\` 专有代码混淆保护商业机密

### 设计意图（反推）
- **断言集中在 `ptq\eng`（45.6%）**：钢琴物理建模的核心是大量数值与状态不变量（复音管理、参数范围、乐器模型一致性、频域/极点拟合）⟹ **契约式编程**；复杂状态机必须防御性检查
- **`com\gmm` 零断言**：数学库输入已经过上层校验；库内用**数值防护替代断言** ⟹ 断言会破坏实时性（音频线程不能 abort）⟹ 选择「静默降级」而非「崩溃」
- **`com\` 基础库未混淆**：跨项目复用库混淆会破坏可维护性；`ptq\` 专有代码需保护商业机密
- **`com\3p\nks` 未混淆且在 `3p` 目录**：`3p` = 3rd-party ⟹ NKS 是 Native Instruments 公开标准 ⟹ 可能是公开 SDK 封装

### 仍未还原
- **`com\eng\ipdata_pole_adata.cc` 函数定位**（59 次断言）⟹ 与 `com\gmm\` QR 的连接点（下一轮目标）
- **`ptq\eng\frrbmmdpno.cc` 函数定位**（57 次断言）
- `ptq\eng\ngeo_torgentor.cc`(110) 内部结构；13 个未知混淆名
- 306 文件中无断言的 173 个；`com\bas\crypto\rpmdrp128.cc` 加密算法
- **`type_id` 完整枚举表**（§3.41 遗留，18 类仅 `6` 确证）
- **三角求解定位** —— 剩余 `FUN_1405fa2b0`(2,080)、`FUN_140608980`(7,936)
- 961 处混淆调用目标映射表；断言行号 → 源文件行号映射表

---

## 第四十三轮（2026-04）

**主题**：ipdata_pole_adata 极点拟合模块定位 —— 与 com\gmm 的连接点

### 方法（★ 可复用完整链路）
① 搜源文件名字符串 → VA；② 全 `.text` 扫 `lea reg,[rip+d32]` 指向该 VA ⟹ 断言位置；③ `int3` 边界图求所属函数；④ 全 `.text` 扫 `E8 call` 对比地址区间 ⟹ 跨区域调用边。**可对 §3.42 的 133 个源文件逐个重复 ⟹ 产出完整模块划分**。

### 核心成果
1. **极点拟合模块定位**：`com\eng\ipdata_pole_adata.cc` @ **`0x140064fe0`**（偏移 `0x643e0`），59 处引用；**代码区 `0x14059e810..0x1405a3830`（约 20 KB），24 个函数**。主函数 `FUN_14059ea10`（1,440 B，**10 次断言**）；`FUN_14059f500`(2,704 B)；`FUN_1405a2f60`(2,080 B)；6 个 48–80 B 访问器（各 1 断言）；模块前辅助 `FUN_14059e040`
2. **★ `FUN_14059ff60` = 状态门控尾调用包装器**：`cmp dword ptr [rcx+0x48], 1` ⟹ `mov r9d,r8d`/`xor r8d,r8d`（参数右移，插入默认 0）⟹ **`jmp 0x1405a0330`（尾调用，零栈帧）**；断言行号 **194**。⟹ **尾调用 + 前置校验 = 实时系统典型模式**
3. **★ 极点数据对象布局**：`+0x48` int32 state（1 = 就绪）、`+0x4d` uint8 flag（`FUN_1405a0770` 检查）
4. **★ 3 条 `gmm → ipdata` 单向跨区域调用边**：`FUN_140607220`(832)→`0x1405a0770`；**`FUN_140607b90`(2,016)→`FUN_14059ff60`**；**`FUN_140608980`(7,936)→`FUN_14059ff60`** ⟹ 数据流：**极点拟合（float）→ 状态门控 → QR/极坐标分解（double 复数）** ⟹ 符合「频响 → 极点 → 传递函数 → 滤波器系数」链条
5. **★ 精度层级分离【重要】**：`FUN_1402834d0`(25 次) = `std::vector<float>` 截断（`sar rsi,2` / `lea rax,[rax+rdx*4]` / `mov [rcx+8],rax` ⟹ 元素 **4 B = float**）；`FUN_14024a170`(10 次) = `vector<float>` 区间操作。对比 `com\gmm` **16 B = `{double re; double im;}`** ⟹ **两级精度架构**（近似拟合用 float，线性代数用 double）
6. **`com\gmm` 区域 `0x1405f4000..0x140609000`：128 函数 / 91,568 B**；**最大 `FUN_1406007a0`（10,128 B，§3.39 漏记）**；`FUN_140608980`(7,936)；`FUN_1405f4e70`(4,464)；`FUN_140603530`(3,456)；`FUN_1406042b0`(3,264)。高频小工具 `FUN_1405f69f0`(560,10 次)、`FUN_140606b30`(544,10 次)、`FUN_1405fe690`(416,7 次)
7. **ipdata 外部依赖**：`0x14110ca30`×57（断言）；`0x14146e050`×33（**memmove**）；`0x141420404`×27（**delete**）；`0x1402834d0`×25；`0x141430264`×19（__fastfail）；`0x140225f50`×18（**new**）；`0x14024a170`×10；`0x14146e6f0`×7（**memset**）⟹ **动态内存压力大的迭代拟合**
8. **★ `FUN_14144b250` = `is_finite(double)`**：`movabs rcx,0x7fffffffffffffff` / `and`（|x|）/ `movabs rcx,0x7ff0000000000000` / `sub` / `shr rax,0x3f`（借位符号位）/ `ret` ⟹ **无分支实现** ⟹ 与 `0x140016da0` 绝对值掩码同属数值防护
9. **★ 纠正 §3.40**：`FUN_14029cd30` 的真实身份是**比较器**（旧结论「MIDI 边界函数」作废）：`movss xmm0,[rdx+0x28]` / `comiss xmm0,[rcx+0x28]` / `seta al` ⟹ `a->f > b->f` float 降序 ⟹ `std::sort`/`lower_bound` 比较器。**§3.40 的「MIDI 范围 −12..128」基于地址邻近推断，证据不足，需另找证据**。`0x14029cd20` 是前函数尾片段（`lea r8,[rsp+0x18]` / `jmp 0x14029b670`），非独立函数

### 方法教训（★ 重要）
- **地址邻近 ≠ 语义关联**；必须反汇编确证。§3.40 的 `FUN_14029cd30` 误判即此。
- **E8 扫描的局限**：调用目标可能是函数中部的代码块（编译器拆分的冷路径）⟹ `0x14029cd20` 属此。
- **元素大小判据**：`sar rsi, 2` ⟹ 4 B 元素（float）；`sar rsi, 4` ⟹ 16 B 元素（double 复数）；`and rdx, ~0xF` ⟹ 16 B。

### 设计意图（反推）
- **状态门控尾调用包装器**：尾调用零栈帧开销（音频线程每样本都可能调用）；门控前置避免污染内部数据；参数右移 = 接口与实现分离（外部 3 参数，内部 4 参数）
- **极点拟合用 float / QR 用 double**：拟合是近似过程，模型误差远大于 float 精度；QR/极坐标分解对舍入敏感（Smith 除法、秩裁剪、Givens 旋转）必须 double；float 省一半内存 + 一倍 SIMD 吞吐
- **链接顺序反映依赖顺序**：ipdata(`0x14059e810`) 在 gmm(`0x1405f4000`) 之前，单向调用 ⟹ 物理建模链条
- **`FUN_14059ea10` 10 次断言 / 1,440 B**：平均 144 B 一次断言 ⟹ 极点数组构建/校验，每个极点有幅值/频率/Q 值约束
- **`is_finite` 用借位而非比较**：分支预测失败破坏实时性 ⟹ DSP 代码追求无分支

### 仍未还原
- **`FUN_1406007a0`(10,128 B)** 语义（gmm 最大函数）；**`FUN_140608980`(7,936 B)** 内部结构（三角求解候选 + 调极点拟合）
- **`FUN_14059ea10`(1,440 B，10 断言)** 完整反汇编（极点拟合主算法：Prony / Levy / 最小二乘?）
- `FUN_1405a2f60`(2,080) 与 `FUN_1405a21c0`(736,5 断言)；极点数据对象完整布局；6 个访问器字段
- `0x14022bfb0`(8)/`14024ad30`(8)/`14024af50`(6)/`14022bd40`(5)/`14022bff0`(4)/`14144aa50`(2) 语义
- 59 个断言行号映射；**`ptq\eng\frrbmmdpno.cc`(57 断言) 函数定位**；`ptq\eng\ngeo_torgentor.cc`(110) 内部结构
- **§3.40 MIDI 范围 −12..128 的替代证据**；`type_id` 完整枚举表；961 处混淆调用目标映射表

---

## 第四十四轮（2026-04）

**主题**：四大 DSP 模块函数定位 —— frrbmmdpno.cc 与 com\gmm 的边界纠正

### 核心成果
1. **四个模块定位（用 §3.43 方法链路）**：
   | 源文件 | 断言 VA | 断言 | 函数 | 代码区 | 规模 |
   |---|---|---|---|---|---|
   | **`ptq\eng\frrbmmdpno.cc`** | `0x14006a7a8` | 57 | **21** | `0x140607220..0x140620be0` | **104,896 B** |
   | **`ptq\eng\ngeo_torgentor.cc`** | `0x14008ac40` | **110** | **35** | `0x14081a810..0x14082ff30` | **87,840 B** |
   | `com\eng\mtconvolver.cc` | `0x140064fa0` | 25 | 11 | `0x14059a0d0..0x14059d270` | 12,704 B |
   | `com\dsp\ffcvtnov.cc` | `0x14008d438` | 26 | 9 | `0x141104ee0..0x141108510` | 13,872 B |

2. **★★ 重大边界纠正**：§3.39/§3.43 归入 `com\gmm` 的 **6 个函数实属 `ptq\eng\frrbmmdpno.cc`**：
   - `FUN_140607220`(832，1 断言)、**`FUN_140607b90`(2,016，3)**、**`FUN_140608980`(7,936，1，三角求解候选)**、**`FUN_14060d870`(2,672，1，极坐标分解)**、**`FUN_1406130f0`(3,520，2，均值归一化)**、**`FUN_14060e630`(6,976，8，§3.40 音高/谐波合成)**
   - **`com\gmm\` 修正为 `0x1405f4000 .. 0x140607220`**（旧记 `0x140609000`）
   - **§3.43 的「3 条 `gmm → ipdata` 边」实为 `frrbmmdpno → ipdata_pole_adata`** ⟹ **`com\gmm` 与 ipdata 无直接调用**
   - **修正后数据流**：`ipdata_pole_adata`(float 极点拟合) → 状态门控 `FUN_14059ff60`(`this+0x48==1`) → `frrbmmdpno`(double 频域内核 102 KB) → 内部调 `com\gmm`(QR/Givens/csqrt)
   - **★ 谐波合成（`FUN_14060e630`）是频域内核一部分**；**三角求解（`FUN_140608980`）是频域内核子步骤**（极点 → 滤波器系数的线性方程组）

3. **`frrbmmdpno.cc` 21 函数**：`FUN_14061bc20`(**14,752 B，10 断言**，最大)；`FUN_14060e630`(6,976，8)；`FUN_140618840`(10,432，6)；`FUN_14061f5c0`(5,664，4)；`FUN_1406162f0`(4,320，2)；`FUN_1406130f0`(3,520，2)；`FUN_14061b100`(2,848，1)；`FUN_14060b930`(2,704，1)；`FUN_14060d870`(2,672，1)；`FUN_14060af90`(2,464，4)；`FUN_140617fb0`(2,192，2)；`FUN_140607b90`(2,016，3)；`FUN_1406075d0`(1,360，1)；`FUN_1406175e0`(1,200，4)；`FUN_140610f40`(1,120，1)；`FUN_140610740`(992，2)；`FUN_14060c6d0`(864，1)；`FUN_140607220`(832，1)；`FUN_1406173d0`(528，1)；`FUN_140610180`(400，1)；`FUN_140608980`(7,936，1)。⟹ **引擎最大单一源文件**

4. **`ngeo_torgentor.cc` 35 函数（110 断言，全场最多）**：`FUN_14082d440`(**9,392 B，15 断言**)；`FUN_1408212f0`(6,864，13)；`FUN_1408252d0`(5,328，12)；**`FUN_14082c010`(768，7，110 B/断言 = 密度最高 ⟹ 结构体初始化/校验)**；`FUN_14081bb70`(2,544，5)；`FUN_140824b50`(1,920，5)；`FUN_14081d970`(3,744，4)；`FUN_14081d310`(944，4)；`FUN_140822dc0`(1,760，4)；`FUN_14082f8f0`(1,600，4)；`FUN_1408267a0`(3,312，3)；`FUN_1408234a0`(880，3)；+ 20 个 1–2 断言函数。**三大函数合计 21,584 B（24.6%）**。混淆名 ⟹ `engine_generator` 音节重排

5. **`mtconvolver.cc` 11 函数（25 断言，12,704 B）**：`FUN_14059ab40`(**3,008 B，10 断言**，主)；`FUN_14059c620`(2,560，3)；`FUN_14059a530`(1,552，2)；`FUN_14059b9f0`(928，2)；`FUN_14059d0e0`(400，2)；`FUN_14059a0d0`(208，1，入口)；`FUN_14059a340`(352，1)；`FUN_14059a4a0`(**48 B**，1，访问器)；`FUN_14059bd90`(480，1)；`FUN_14059c080`(432，1)；`FUN_14059c230`(432，1)。**★ 紧邻 ipdata_pole_adata（间隔仅 `0x15A0` B）**

6. **`ffcvtnov.cc` 9 函数（26 断言，13,872 B）**：`FUN_1411056e0`(**2,000 B，6 断言**)；`FUN_141105eb0`(720，**5**，144 B/断言)；`FUN_141106b30`(2,704，4)；`FUN_1411075c0`(1,504，4)；`FUN_141107ba0`(2,416，2)；`FUN_141104ee0`(1,680，2，入口)；3 访问器 `FUN_141105570`(160)、`FUN_141105610`(192)、`FUN_141106890`(176)。**★ 地址 `0x141104ee0` 远高于其他 DSP 模块（差 11 MB）⟹ 独立链接单元**

7. **链接顺序推断**：`mtconvolver`(`0x14059a0d0`) → `ipdata_pole_adata`(`0x14059e810`) → `com\gmm`(`0x1405f4000`) → `frrbmmdpno`(`0x140607220`) → `ngeo_torgentor`(`0x14081a810`) → `ffcvtnov`(`0x141104ee0`)。**★ `com\` 与 `ptq\` 代码交错分布** ⟹ 链接顺序 ≠ 目录层级（按编译单元依赖或符号顺序，非「先 com 后 ptq」）

### 方法教训（★ 重要）
- **★ 地址区间划分模块是危险的**：§3.39/§3.43 按 `0x1405f4000..0x140609000` 划分 `com\gmm`，结果把 `frrbmmdpno.cc` 的 6 个函数误归 gmm。**必须用断言字符串归属确证边界**。
- **★ 断言字符串 → 函数集合 → 代码区 → 跨区域调用边** 的完整链路可复用，已对 5 个模块验证（ipdata_pole_adata / frrbmmdpno / ngeo_torgentor / mtconvolver / ffcvtnov）。
- **断言密度 = 契约密度**：`FUN_14082c010`（768 B / 7 断言 = 110 B/断言）⟹ 逐字段 `assert` 的 `init()`；`FUN_14082d440`（9,392 B / 15 断言 = 626 B/断言）⟹ 复杂算法。

### 设计意图（反推）
- **`frrbmmdpno` 102 KB 单文件**：「物理模型参数 → 可执行滤波器系数」全逻辑集中一个编译单元 ⟹ 便于跨函数优化（内联/常量传播），代价是文件过大
- **`frrbmmdpno` 紧邻 `com\gmm`**：链接器聚簇热路径（减少 i-cache/TLB 压力）；`frrbmmdpno` 大量调 `gmm` 的 QR/Givens/csqrt
- **`ngeo_torgentor` 110 断言**：复音分配回收 + 音符状态机 + 乐器模型切换 ⟹ 状态组合爆炸 ⟹ **110 条契约**
- **`ffcvtnov` 地址偏高 11 MB**：可能是后加入的编译单元（移植自 FFTW 或自研库），或链接脚本排到末尾 ⟹ 需检查其常量表地址是否也在高区

### 仍未还原
- **`FUN_14061bc20`(14,752 B，10 断言)** 语义；`FUN_140618840`(10,432 B)；**`FUN_140608980`(7,936 B) 三角求解具体算法**；`FUN_14060e630`(6,976 B) 完整反汇编（谐波序列生成）
- `FUN_14059ff60` 门控状态机完整状态表；`ngeo_torgentor.cc` 35 函数语义
- `frrbmmdpno`/`ngeo_torgentor` 混淆名原名；`com\gmm` 精确边界（`0x140607220` 之前是否还有 frrbmmdpno 函数）
- `ffcvtnov.cc` 地址异常原因；**133 源文件中剩余 129 个的函数定位**
- `type_id` 完整枚举表；961 处混淆调用目标映射表；§3.40 MIDI 范围的替代证据

---

## 第四十五轮（2026-04）

**主题**：全源文件代码区批量定位 —— 128 模块图谱与边界图失效

### 批量方法（★ 可复用）
① 正则扫全部 `__FILE__` 字符串 `[\w\\\-\./]+\.(cc|cpp|c|h|hpp|mm)\x00`，过滤 VA ∈ `.text`；② 全 `.text` 扫 `lea reg,[rip+d32]` 指向这些 VA ⟹ 断言位置；③ `int3` 边界图求所属函数；④ 代码区 = [min(函数起), max(函数止))；⑤ 相邻区间求交做重叠检测。

### 核心成果
1. **★ 152 个 `__FILE__` 字符串中 128 个成功定位**（24 个未定位）；**799 个含断言函数，合计 10,309,355 B（10.3 MB）**；**零代码区重叠**（断言归属互不干扰 ⟹ 模块边界清晰）
2. **★ 大模块排名（函数和）**：`ptq\eng\param_ref.cc`(**95,376 B**，28 函数，46 断言)；`frrbmmdpno.cc`(**75,792**，21，57)；`morph_instr.cc`(**66,336**，18，45)；`manager.cc`(**65,184**，32，71)；`com\plug\xui.cc`(**63,536**，**46 函数**，89)；`ngeo_torgentor.cc`(**62,640**，35，**110**)；`sbimpulse.cc`(34,720，15，49)；`pstlots_ordder.cc`(27,968，8，20)；**`param_group.cc`(**26,832**，仅 2 函数，5 断言 ⟹ 5,366 B/断言)**；`standalone_app.cc`(26,512，5，11)；`qaram.cc`(25,088，**37**，54)；`qupl_jplg_fmtin.cc`(23,328，13，17)；`com\dsp\retlir.cc`(21,632，11，20)；`pmgrets_gernaer.cc`(20,128，17，29)；`sygeg_bottlegor.cc`(20,080，13，29)；`piano_keyboard_component.cc`(19,952，10，11)；`pvnino.cc`(14,720，15，24)；`room_foorvb.cc`(14,304，10，13)；`usnp.cc`(14,112，13，18)；`ipdata_pole_adata.cc`(14,080，24，59)；`pcab_polynet.cc`(12,640，7，23)；`tuning_psterts.cc`(8,576，2，4)；`scalar_properties.cc`(**8,432**，2，6)；`basic_allocator.cc`(5,104，13，**45**)；`rpmdrp128.cc`(736，1，1)；`nks_support.cc`(512，1，1)；**`probufc_stattion.cc`(**64 B**，最小)**
3. **★★ 纠正 §3.41**：`FUN_1405db680`(58,288 B) **属 `ptq\eng\param_ref.cc`**（`0x1405db680..0x1405f4450`）；`FUN_1402f44c0`(112 B) 才属 `scalar_properties.cc`（`0x1402f2550..0x1402f4640`）。⟹ **类型定义与实例声明分离**：`scalar_properties.cc` = `type_id` 枚举/`flags` 字符语义/40 B 结构体布局；`param_ref.cc` = 164 个参数的注册表
4. **★★ `int3` 边界图失效案例**：`com\dsp\simd_vector.cc` 假跨度 **9,107,920 B** ⟹ 原因：`0x140841e10..0x1410efd80` 之间**无 ≥4 字节 `int3` 填充块**（连续代码区）。`0x140841e10` 实际头部 `44 a4 0e 00 00 00 be 00 e2 6c ...` ⟹ **数据/跳转表，非函数入口**。真实 15 函数在 `0x1410efd80..0x1410f17e0`，合计 **3,632 B**。**边界图规则需补充**：① 大小上限（> 64 KB 视为失效）；② 函数头部模式校验；③ **`.pdata`（RUNTIME_FUNCTION）表交叉验证**
5. **★ DSP 层统一 `float`【四重确证】**——`FUN_1410f16c0`（`0x1410f17e0`）：`shl r8,2`(count×4) / `lea rcx,[rax+rdx*4]` / `movss xmm0,[rcx]` / `add rcx,4` + `ucomiss xmm0,xmm1` / `jp found`（**NaN 也算非零**）⟹ 「`float` 数组中查找第一个非零元素」。
   **精度层级完整图景**：DSP(`com\dsp\`)=**float** 4 B；极点拟合(`ipdata_pole_adata`)=**float** 4 B；数学库(`com\gmm\`)=**double 复数** 16 B；参数系统(`param_ref.cc`)=**float** 4 B
6. **★ 模块地址聚集区**：
   - **`com\dsp\` 全部集中 `0x1410f1940..0x14110a8f0`（约 100 KB）**：`schnkle_nucnk`(19) → `varying_scalar`(2) → `delay_buffer`(14) → `retlir`(20) → `anti_click`(1) → `pqresample`(6) → `interleaved_sample_data`(2) → `mcmixer`(13) → `ffcvtnov`(26) → `wavio`(2) ⟹ **DSP 是独立链接单元**
   - **`com\bas\` 全部集中 `0x141110ee0..0x14112e760`（约 120 KB）**：`string_utils`(1) → `sftolos`(8) → `ustream`(2) → `sigslot`(1) → `mregex`(7) → `env`(7) → `i18n`(9) → `mutex`(6) → `chrono`(1) → `threads`(3) → `debug_utils_malloc`(1) → `basic_allocator`(45) → `rpmdrp128`(1) → `utftools`(3) → `threadpool`(9)
   - **`com\3p\nks\nks_support.cc` @ `0x1411354c0`** ⟹ 紧随 `com\bas\` ⟹ 第三方库在 `.text` 末尾
7. **★ 稀疏模块（跨度 ≫ 函数和）**：`com\lm\mgmtela_ploader.cc`(**176×**，200,352/1,136，4 函数)；`standalone_gui.cc`(18×，187,968/10,224，8)；`ui_manager_windows_ptq.cc`(9.2×，122,992/13,419，3)；`prcopod_betimpent.cc`(7.6×，93,984/12,432，7)；`microtuning_component.cc`(5.7×，52,352/9,248，4)；`standalone_app.cc`(4.8×，127,872/26,512，5)；`qupl_jplg_fmtin.cc`(3.5×，81,040/23,328，13)；`sbimpulse.cc`(2.7×，92,032/34,720，15)
   **★ 密集模块（1.00× = 完全连续）**：`scalar_properties.cc`、`tuning_psterts.cc`、`presets_ordering.cc`、`fsnn_nsoise_strse.cc`、`com\dsp\wavio.cc`、`custom_audio_device_selector.cc`、`big_toolbar.cc`、`bxscs_ctox.cc`、`reverb_impulse_manager.cc`；接近连续 `pcab_polynet.cc`(1.02×)、`param_ref.cc`(1.07×)

### 方法教训（★ 重要）
- **`int3` 边界图不是万能的**：连续代码区（无 `int3` 填充）会被误判为单函数 ⟹ **必须加大小上限 + 头部模式校验 + `.pdata` 交叉验证**
- **稀疏度 = 内联/复用指标**：高稀疏 = 模板实例化/虚函数表/`inline`/COMDAT 折叠
- **断言密度 = 状态复杂度**（非代码量）：`param_group.cc` 5,366 B/断言（树遍历简单）vs `ngeo_torgentor.cc` 626 B/断言（状态机复杂）vs `FUN_14082c010` 110 B/断言（逐字段 `init()`）
- **元素大小判据汇总**：`shl r8,2`/`sar rsi,2`/`add rcx,4` ⟹ 4 B float；`and rdx,~0xF`/`sar rsi,4` ⟹ 16 B double 复数

### 设计意图（反推）
- **`param_ref.cc` 最大真实模块（95 KB）**：参数系统是「控制面」，164 个参数各需名称（多语言）/默认值/范围/单位/GUI 映射/自动化 ID ⟹ 代码量超过任何 DSP 模块
- **DSP 用 `float` / 数学库用 `double`**：DSP 实时吞吐优先（SIMD 吞吐 ×2、内存减半）；数学库 QR/Givens/复数除法对舍入极敏感 ⟹ **精度按「误差预算」与「实时性预算」双重分配**
- **`com\3p\` 排在 `.text` 末尾**：第三方库以独立静态库最后链接 ⟹ 与 §3.42「NKS 未混淆」一致

### 仍未还原
- 24 个未定位源文件（需补扫 `mov reg,imm64` 形式）
- **`0x140841e10..0x1410efd80` 的 9.1 MB 边界图失效区**（需用 `.pdata` 重新划分）
- `param_ref.cc` 28 函数语义（尤其 `FUN_1405db680` 58,288 B）；`param_group.cc` 2 个大函数(26,832 B)
- `morph_instr.cc`(66,336 B，18，45 断言) morph 机制；`manager.cc`(65,184 B，32，71 断言)
- `mgmtela_ploader.cc` 176× 稀疏的内联结构；`FUN_14061bc20`(14,752 B)；`FUN_140608980`(7,936 B) 三角求解
- `type_id` 完整枚举表；961 处混淆调用目标映射表；§3.40 MIDI 范围的替代证据

---

## 第四十六轮（2026-04）

**主题**：.pdata RUNTIME_FUNCTION 权威函数表 —— .text 三段结构与 8.68 MB 数据区

### 核心成果
1. **★ `.pdata` 权威函数表**：VA=`0x1604000`、VS=`0x5ac30`、RawOff=`0x15d7200`、RawSize=`0x5ae00`；条目 12 B（`BeginAddress`/`EndAddress`/`UnwindInfoAddress`）。**31,018 条目，有效 30,980**（38 全零占位）；范围 `0x140225e70..0x1414b8f22`；**零重叠**。
2. **函数大小分布**：min 1 B / **median 115 B** / p90 674 B / p99 3,316 B / **max 43,743 B**；合计 **9,524,715 B（9.08 MB）**。分桶：0–16 B 1,245(4.0%)；16–64 B 9,262(29.9%)；**64–256 B 12,141(39.2%)**；256–1024 B 6,541(21.1%)；1024–4096 B 1,606(5.2%)；4096–16384 B 176(0.6%)；**16384–65536 B 9 个**；**> 65536 B 0 个**
3. **★★ 纠正 §3.41**：`FUN_1405db680` 精确 **`0x1405db680..0x1405e615f` = 43,743 B**（int3 图记 58,288 B，高估 **14,545 B / 33%**）。差异区间含独立函数 **`FUN_1405e6c20`（11,742 B）** 与 `FUN_1405e9a30`（572 B）⟹ 与 `FUN_1405db680` 之间**无 int3 填充**。**⟹ 164 处 `FUN_1402f44c0` 调用点分布在 `FUN_1405db680`（主表）与 `FUN_1405e6c20`（附加表）两函数内，同属 `param_ref.cc`**
4. **★★ `.text` 三段结构【本轮核心】**——`.pdata` 未覆盖 3 大区 + 21,373 小间隙，合计 **12,964,785 B（12.36 MB）**：
   | 区间 | 大小 | 性质 | 引用 |
   |---|---|---|---|
   | **`0x140001000..0x140225e70`** | **2.14 MB** | **★ vtable/函数指针表** | **30,460 次 `lea [rip+d]`** |
   | **`0x140841e01..0x1410ef920`** | **8.68 MB** | **★ 数据区** | **0 次 `lea` / 0 次 `mov imm64`** |
   | `0x1414b8f22..0x14157399c` | 0.75 MB | 尾区（无 unwind，含代码） | — |
   **⟹ `.text` 22.5 MB 中 `.pdata` 只覆盖 9.08 MB（40%）**
5. **★ 头区 2.14 MB = vtable**：`0x140001000` 非零值 `0x140421178`/`0x14013db0c`/`0x14013dc0c` ⟹ `.text` 内地址；`0x140010000` = `0x1407252e0`/`0x140725300`/`0x140725320`/`0x140725340` ⟹ **每 0x20 递增 ⟹ 结构体数组 vtable 指针（每对象 32 B）**；熵 4.77–5.25、零字节 37.9–44.4%；引用样例 `0x140229206→0x140015698` 等。**无 unwind 因 vtable 不是函数**
6. **★ 中段 8.68 MB 数据区**：引用极稀疏——`lea reg,[rip+d32]` **0 次**；`mov reg,imm64` **0 次**；`.text` 中 8 字节值 **28 个不同值/35 次**（`0x14085c600`×5、`0x140bb8348`×3、`0x14087c716`×2）；`.data` **3 次**（→`0x14106c470`/`0x14084d940`/`0x1409827f0`）；**`.ctors` 1 次（`0x141666000→0x1410ef910` ⟹ C++ 全局构造函数，在数据区最后 0x10 B）**；`.pdata`/`.idata`/`.fptable`/`.rsrc` 0 次
   **熵**：`0x140841e01` 5.650/31.3%；`0x140900000` 6.489/23.5%；`0x140a00000` 6.681/18.5%；`0x140c00000` 6.883/16.0%；`0x140e00000` 5.746/35.9%；**`0x141000000` 0.728/93.9% 零**；`0x1410e0000` 6.391/13.5%；对照代码 `0x140607220` 6.448/10.2%。**线性解码 `0x140841e10` 只得 1 条 `movsb` ⟹ 非代码**
   **★ 性质四假设**：① `.text` 节空洞（链接脚本保留）；② 旧版本残留乐器模型/采样数据；③ §3.30 的 22 个加密表（0 次 lea ⟹ 需运行时解密到堆）；④ `.rsrc`（**35.3 MB**）未压缩副本
7. **★ 尾区 0.75 MB**：`0x1414b8f22` = `cc cc 48 8d 0d 25 8c 14 00 e9 60 25 f6 ff` ⟹ `lea rcx,[rip+0x148c25]`（目标 `0x141601b4b` **超 .text**）+ `jmp -0x9d9a0`（目标 `0x14141f68b` 在 .text 内）⟹ **含代码**；熵 6.484/14.7% ⟹ **手写汇编 / leaf 函数 / CRT**
8. **★ 最大函数 Top 20**：**`0x1405db680`(43,743，`param_ref.cc`)**；`0x1402d40f0`(37,300)；`0x1403f90e0`(34,525)；`0x14024e9d0`(32,390)；`0x1406d84a0`(28,757)；`0x14076dae0`(28,708)；`0x140714260`(25,835)；`0x140695ef0`(23,255)；`0x1402955b0`(18,629)；**`0x14061bc20`(14,747，`frrbmmdpno.cc`)**；`0x140424120`(14,664)；`0x14132e664`(14,249)；**`0x1402347a0`(14,028，`acburl_motiorl.cc`)**；`0x1405d7dc0`(13,830)；`0x140432d40`(13,374)；`0x1403f0150`(12,815)；`0x1404b09d0`(11,950)；**`0x1405e6c20`(11,742，`param_ref.cc`)**；`0x14069c830`(11,262)；`0x140725e50`(11,180)

### 方法教训（★ 重要）
- **★ 边界图规则第三版**：① **优先 `.pdata`**（权威、零重叠）；② `int3` 图仅用于 `.pdata` 未覆盖区；③ **大小上限 > 64 KB 视为失效**；④ 函数头部模式校验；⑤ **数据区识别 = 线性解码失败 + 0 次 `lea` 引用 + 中高熵**
- **`int3` vs `.pdata` 误差表**：`FUN_1405db680` +14,545 B(+33%，后继无填充)；`FUN_14061bc20` +5 B(对齐)；`FUN_140841e10` 9,101,088 B(**假函数，该地址是数据**)
- **Ghidra 33,781 函数 vs `.pdata` 权威 30,980** ⟹ Ghidra 多数了头区/尾区的伪函数
- **§3.37 `funcs.tsv` 覆盖 `0x140225e70` 起的解释** = `.pdata` 起点，之前 2.14 MB 是 vtable

### 设计意图（反推）
- **vtable 与代码同节**：MSVC 默认链接（未用 `/SECTION` 分离）；30,460 次 `lea` 引用 ⟹ **C++ 多态是主流设计**
- **`FUN_1405db680` 43,743 B**：164 处调用 × ~40 B = 6,560 B ⟹ 剩余 ~37 KB 是**参数名称字符串构造、默认值表、范围表、自动化 ID、描述文本、GUI 元数据** ⟹ 每个参数的完整描述远超 40 B 结构体
- **`.pdata` 40% 覆盖率**：符合「代码 + vtable + 数据 + 汇编混合」的复杂二进制特征

### 仍未还原
- `FUN_1405db680`(43,743) 与 `FUN_1405e6c20`(11,742) 的 **164 处调用点归属重统计**
- **中段 8.68 MB 数据区性质**（4 假设待验证）；**§3.34 的 961 处混淆调用目标是否落入中段区**
- 头区 2.14 MB vtable 完整结构（哪些类、多少个）；尾区 0.75 MB 代码性质
- 8 个未定位大函数（`0x1402d40f0` 37,300 等）；`.rsrc` 35.3 MB 内容结构
- `param_ref.cc` 28 函数语义；`type_id` 完整枚举表；961 处混淆调用目标映射表；§3.40 MIDI 范围的替代证据

---

## 第四十七轮（2026-04）

**主题**：§3.34 混淆公式作废、Control Flow Guard 实证、头区字符串常量区、IAT 劫持清单

### 核心成果
1. **★★ §3.34 混淆公式 `target = P − 2·G` 作废**：验证点 `0x1406234bc` **不在任何 `.pdata` 函数内** ⟹ 是**数据表**（函数指针 `0x1415cf680`/`0x14043e858`/**`0x140685b30`**/`0x140402a89` 与高熵数据交错）。`0x140685b30 − 2×0x38e40 = 0x140613eb0` 是**数值巧合**（`G` 从数据字节解读，无指令语义）。线性反汇编得垃圾（`add byte ptr [rax],al`×8 / `lodsd` / `outsd`）。**§3.34 仍有效**：`and eax,0xF` 1,719 次
2. **★★ Control Flow Guard 实证**——Load Config（`RVA=0x1a9b70`，size 320）：`SecurityCookie=0x1415a4500`；**`GuardCFCheckFunctionPointer=0x141660a58`**（在 `.idata` 内，内容 `0x140229960`×2 ⟹ `__guard_check_icall` @ `0x140229960`）；**`GuardCFDispatchFunctionPointer=0x141660a68`**（内容 `0x14146dd40`/`0x14146dd60` ⟹ `__guard_dispatch_icall`，**尾区无 unwind 手写汇编桩**）；**`GuardCFFunctionTable=0x0`、`GuardCFFunctionCount=0x0`** ⟹ **★ 表被剥离**；**`GuardFlags=0x100`**（`IMAGE_GUARD_CF_INSTRUMENTED`）
   **⟹ CFG 编译时启用，但合法目标表被剥离 ⟹ 校验退化为空操作 ⟹ 破解版指纹**
   **重新扫描间接调用**：`call rcx` **25 处全部 → `0x1415e62b0`**；`call rdx` 2（`0x1400394c8`/`0x1400394a8` 头区）；`call rax` 2（`0x140015860`）；`jmp rcx` 2（`0x140000000`/`0x1400b99c8`）；`jmp rax` 1（`0x140000000`）
   **`0x1415e62b0` = 异常处理表**：RVA 对交错指向尾区/代码区（`0x014dc9f0`/`0x003cee08`、`0x003cee16`/`0x014dc9fc`、`0x003cee16`/`0x003ceff9`、`0x014dca18`/`0x003ceff9`…）⟹ `.xdata` 被合并进 `.text` 末尾；**25 处 `call rcx` 是误匹配**
3. **★★ 164 处 `FUN_1402f44c0` 调用点全部在 `FUN_1405e6c20`（11,742 B）**；`FUN_1405db680`（43,743 B）**0 处** ⟹ **纠正 §3.41 双重错误**（函数错 + 大小错）。164 × ~40 B = 6,560 B ⟹ 占 56%；剩余 5,182 B 是参数表组织代码
4. **★ 头区 2.14 MB = 字符串常量区**（抽样 4 MB）：**14,744 串 / 254,851 B（6.1%）**
   - **MSVC STL/CRT 异常**：`'Unknown exception'` `'bad array new length'` `'string too long'` `'invalid vector subscript'` `'vector too long'` `'invalid string position'` `'map/set too long'` `'bad cast'` `'bad locale name'` `'ios_base::badbit set'` `'iostream'`
   - **★ Base32 字母表**：`'0123456789ABCDEFGHJKLMNPQRSTUVWXYZ'`（§3.24）；`'0123456789ABCDEF'`
   - **★ 产品与授权**：`'http://www.modartt.com'` `'Pianoteq'` `'%{PRODUCT_NAME}'` `'/user_area'` `'/registration'` `'instructions_for_instrument_pack_serial'` `'PROPERTIES'` **`'@MULE$'`** `'-=%builtin-sequence%=-'`
   - **★ 文件格式**：`'#EXTM3U'`（M3U）；**MIDI 文件名正则** `'\\d+-\\d+-\\d+ \\d+ \\(\\w+\\) \\d+ notes, \\d+ seconds.mid'`；`'com\\sta/playlist_manager.hh'`（**混合 `\` 与 `/`**）
   - **★ 加密字符串**（§3.28）：`'s7aJ0;&Wd;h'` `'wg&Rax+I'` `'+&6{,#5!-&'`
   ⟹ 头区是 **`.rdata` 风格常量区被合并进 `.text`**
5. **★ 完整节表**：`.text` VA=0x1000 VS=0x157299c；`.data` 0x1574000 VS=0x8f46c；`.pdata` 0x1604000 VS=0x5ac30；`.idata` 0x165f000 VS=0x6c5e；`.ctors` 0x1666000 **VS=0x8**；`.fptable` 0x1667000 VS=0x100；`.rsrc` 0x1668000 **VS=0x234bd78（35.26 MB）**。**★ 无 `.rdata` / `.xdata` / `.reloc` 节** ⟹ 前两者**合并进 `.text`**；无 `.reloc` ⟹ 可能禁用 ASLR
6. **★ 完整 IAT 劫持清单（24 描述符）**：**`ptq902p.dll` ×4（102 + 7 + 12 + 211 = 332 符号，含 `DispatchMessageW` / `DeviceIoControl`）**；**★ `ptq902w.dll` 不在导入表中**（§3.1 需修正）；`OPENGL32.dll` **342**（OpenGL 渲染）；`WINMM.dll` **22**（音频 I/O）；`WS2_32.dll` 27 + `WININET.dll` 13（网络/注册激活）；`dbghelp.dll` 11（崩溃报告）；`d2d1`/`dxgi`/`d3d11`/`dcomp` 各 1（Direct2D/D3D11）；`GDI32.dll` 26；`ole32.dll` 13；`IMM32.dll` 7；`COMCTL32.dll` 4；`OLEAUT32.dll` 6；`COMDLG32.dll` 2；`POWRPROF`/`IPHLPAPI`/`SHLWAPI`/`WTSAPI32`/`dwmapi` 各 1

### 方法教训（★ 重要）
- **★ 反汇编验证点必须先确认该地址在 `.pdata` 函数内** —— §3.34 在数据字节上做算术，得出「巧合公式」
- **★ 间接调用 ≠ 混淆** —— 真实机制是 CFG（`GuardFlags=0x100`）；CFG 桩调用形式为 `lea rcx,[rip+d]` + `call __guard_check_icall` + `call rcx`
- **★ 节表缺失 `.rdata`/`.xdata` 是重要线索** ⟹ 常量与异常表被合并进 `.text` ⟹ 反 dump / 重打包特征
- **★ `GuardCFFunctionTable=0x0` 是破解版指纹**

### 设计意图（反推）
- **破解版剥离 CFG 表**：简化 patch（无需维护表一致性）/ 或原版未生成完整表 ⟹ `__guard_check_icall` 空操作
- **`.rdata`/`.xdata` 合并进 `.text`**：刻意行为（`/MERGE` 或重打包）⟹ 反 dump（PE 解析器把常量当代码）+ 减小节数 ⟹ 与 §3.1「Authenticode HashMismatch」一致
- **`ptq902p.dll` 代理 DLL 破解**：劫持 `DispatchMessageW`（消息循环）+ `DeviceIoControl`（设备控制）⟹ 转发原始调用并插入补丁逻辑
- **`FUN_1405e6c20`（声明）与 `FUN_1405db680`（组织）分离**：43,743 B 组织逻辑 ⟹ 参数有复杂层级（组 → 子组 → 参数 → 自动化 ID → GUI 映射）

### 仍未还原
- `FUN_1405db680`(43,743 B) 语义；`FUN_1405e6c20`(11,742 B) 完整结构
- 中段 8.68 MB 性质（可能是 `.rdata` 主体）；`0x1415e62b0` 异常处理表完整结构
- 961 处间接 `call` 的重新分类；`ptq902p.dll` 332 符号完整清单
- **`ptq902w.dll` 的下落**（不在导入表 ⟹ 延迟加载? TLS? 已移除?）
- 头区 vtable 与字符串分布比例；`.fptable` 32 条目内容；`type_id` 完整枚举表；§3.40 MIDI 范围的替代证据

---

## 第四十八轮（2026-04）

**主题**：FUN_1405db680 完整解析 —— 677 个参数名与 Pianoteq 完整参数系统

### 核心成果
1. **★ `FUN_1405db680`（`0x1405db680..0x1405e615f`，43,743 B，全 `.text` 最大）= 参数组/参数名/缩写注册函数**
   - 栈帧 `sub rsp,0x820`(2,080 B) + `lea rbp,[rax-0x738]`；保存 `rbx/rsi/rbp/rdi/r14/xmm6/xmm7/xmm8`；`/GS` cookie；初始化 `mov edx,0x145`(325) → `call 0x1405f2dc0`
   - **call 12 目标 / 2,319 次**：`0x14022bf10`×**791**（`std::string` 析构）；`0x140229390`×**790**（`std::string` 构造）；`0x1405db450`×**342**（参数树节点创建）；**`0x1405efe00`×271（★ 参数注册）**；`0x1405efd90`×53（变体注册）；`0x1405db650`×29；`0x14022bc90`×27；`0x14022c010`×10；`0x140225f50`×2（new）；`0x14110ca30`×2（断言）；`0x1405f2dc0`×1；`0x141420760`×1（security_check_cookie）
   - **字符串引用 807 个 / 677 个唯一**；立即数 `0x0`×343、`0x1`×232、`0xf`×49、`0x4`×48、`0x3`×32；ASCII **`0x2b`('+')×3**、**`0x3f`('?')×3**（⟹ 与 §3.41 `flags` 字符语义吻合）
   - 注册模式：`lea rdx,[rip-d]`（字符串，头区）/ `lea rcx,[rbp-0x60]` / `call 0x140229390` / `mov r9d,0xd`（13 ⟹ `type_id=13` 线索）/ `lea r8`/`lea rdx`/`mov rcx,rdi` / **`call 0x1405efe00`** / `call 0x14022bf10`×2

2. **★ 参数命名体系**：**长名（GUI，可 i18n）** + **缩写（内部 ID / 自动化 / `.ptq` 字段，必须稳定）** + **乐器适用性（分号分隔）** + **分组名**。Fine 变体 `<名> Fine` / `<缩写>F`。
   - **乐器适用性 11 个**：`vibra;xylo;celeste`；`harp;guitar;harpsichord;sawtooth`；`harp;guitar;harpsichord`；`eguitar`；`electric`；`clavinet`；`tines`；`harp`；`guitar`；`bluethner`；`sawtooth`
   - **分组名**：`Effect`/`Eff` · `Tremolo`/`Trem` · `Wah` · `Chorus`/`Chor` · `Flanger`/`Flan` · `Phaser`/`Pha` · `Noise`/`Nois` · `Amp` · `Fuzz` · `Delay`/`Del` · `Compressor`/`Comp` · `Compressor2`/`Cmp2` · `EQ3`/`Equ3` · `EQ5`/`Equ5`

3. **★ 38 类参数完整清单**（详见附录 E §E.6.88）：
   音频（`SRate`/`Volume`/`Stereo Width`）· 调音（`Diapason`=A4/`Detune`/`Octave Stretching`/`Unison *`）· 击弦（`Direct Sound *`/`Condition`/`Virtuosity`）· **★ 琴槌硬度三级 + 全局**（Piano/Mezzo/Forte + 全局，`HardMin`/`HardMed`/`HardMax`/`HardBst`）· 频谱/噪声 · 击弦点 · 音色（`Character`/`Blooming *`）· 拾音器（`PickS`/`PickD`/Clavinet 7 项/Guitar）· 阻抗/滤波（`Imped`/`Cutoff`/`Slope`/`QFact`/`Decay`/`Length`/`Harmonicity`）· 共鸣（`Sympa`/`Duplex`/`Aliquot Strings`/`InMix`/`Quad`）· 动态（`Dyn`/`SndC`/`Lid`）· 动作噪声 · 羽管键琴 · 演奏噪声 · 键盘模式 · **混响 10 项** · **弹跳 8 项** · 颤音 · 哇音 · 合唱 · 镶边 · 相位 · 噪声效果 · 放大器 · 延时 · **双压缩器 13 项** · **5 段 EQ 25 项**（`PEQ1F..PEQ5B`）· 限幅器 · **NFX 13 项**（`nfx` 前缀）· 单音/滑音 · 节拍器 · **麦克风阵列**（`X/Y/Z position`/`Azim`/`Elev`/`DelayL/R`/`RevPolL/R`/`HeadDiam`/`ProxC`/`WallDist`）· **力度 12 项**（`Vel`/`VelO`/`OffVel`/`SusVel`/`AftVel`/`GVel*`/`DmpVT`）· **Morphing 4 项**（`MorpW`/`LayrW`/`Morph`/`Smooth`）· **踏板/演奏**（`SustP`/`SoftP`/`SostP`/`HarmP`/`Celes`/`PinchH`/`Gliss`/`Mozart`/`Thunder`/`RevSus`/`PBend`/`AfTouch`/`Bow`/`Fret`）

4. **★ 计数关系**：**164 个参数描述结构体**（`FUN_1402f44c0`，在 `FUN_1405e6c20` 内）vs **271 次名称注册**（`FUN_1405efe00`）+ **53 次变体注册**（`FUN_1405efd90`）= 324；**677 唯一字符串 / 807 引用** ⟹ 平均每参数 **2.5 个字符串**。**⟹ 271 > 164 ⟹ 部分参数有多名称（长名+缩写+Fine+乐器变体）或历史兼容别名**

5. **★ 拼写错误/不一致**：`Action Swicth`（Switch）· `stenuto`（sostenuto）· `Hard. Piano`/`Hard. Mezzo`/`Hard. Forte`/`Hard.`（缩写带句点）· `Guitar easy fingering` · `Monophonic mode` · `Octave Stretch.` vs `Octave Stretching` · `Limiter Thresh.` vs `Limiter Threshold` ⟹ **命名人工维护，缩写相对稳定，长名可 i18n**

6. **★ 断言文件确证**：`'ptq\\eng\\param_ref.cc'`×2 ⟹ §3.42 的 `param_ref.cc` 46 断言

### 修正
- §3.41「`FUN_1405db680` = 标量属性注册主函数」⟹ **它是名称注册**（271 次）；**参数描述构造在 `FUN_1405e6c20`**（164 处调用）
- 新增语义：`FUN_140229390` = `std::string` 构造（790）；`FUN_14022bf10` = 析构（791）；`FUN_1405efe00` = 参数注册（271）；`FUN_1405db450` = 参数树节点创建（342）；`FUN_1405efd90` = 变体注册（53）；`type_id = 13` 线索

### 设计意图（反推）
- **长名（显示层）与缩写（标识层）分离**：长名需 i18n 可替换；缩写是自动化 ID / `.ptq` 字段 / 脚本命令必须稳定 ⟹ 标准可本地化设计 ⟹ 解释 §3.31 `.ptq` 字段名表（71 条）用缩写
- **同一参数按乐器改名**（Hammer→Mallet→Plucking）：物理机制不同（击弦/敲击/拨弦）⟹ 用户看到的名称反映当前乐器工作原理；乐器适用性列表在注册时传入 ⟹ GUI 按乐器过滤
- **790 构造 + 791 析构**：注册时复制字符串（接管所有权，`std::move`）⟹ 便于 i18n 动态替换，代价 271×2 次堆分配（启动耗时）
- **效果链约 100+ 参数**（EQ 25 + 压缩器 13 + NFX 13 + 混响 10 …）⟹ 占 271 的 **37%** ⟹ 效果链是参数系统最大组成部分，印证 §3.42 `com\plug\xui.cc` 89 断言

### 仍未还原
- `FUN_1405efe00` 签名（`r9d=0xd` 含义）；`FUN_1405db450`(342) / `FUN_1405efd90`(53) 语义
- 164 描述与 271 名称的对应关系；`type_id` 完整枚举表（仅 `6` 确证 + `13` 线索）
- §3.31 `.ptq` 71 字段与 271 名称的对应（哪些参数可持久化）
- `FUN_1405e6c20`(11,742 B) 完整结构；38 类参数的默认值与范围
- `PolyC`/`MCRen`/`y Cpu`/`phony`/`INVALID` 语义；`FUN_1405f2dc0` 初始化（`edx=0x145`=325 ⟹ 容量?）
- 961 处间接 `call` 重新分类；§3.40 MIDI 范围的替代证据

---

## 第四十九轮（2026-04）

**主题**：参数描述结构体实为 88 B —— 164 个参数的完整偏移表与调用约定

### 核心成果
1. **★★ 重大结构纠正：参数描述结构体 = 88 B（0x58）**，非 §3.41 记录的 40 B
   - 证据：164 个 `[rsi+偏移]` 的**相邻差值统计** —— **88 B × 159 次**；176 B（=2×88）× 4 次
   - 偏移范围 **`0x70 .. 0x39d8`**（跨度 14,808 B）⟹ 164 × 88 = 14,432 B ⟹ 吻合
   - **布局**：`+0x00` int32 type_id / `+0x08` void* name / `+0x10` void* name2（同上）/ **`+0x18` int32 field_18（初值 2，调用后覆写）** / `+0x1c` float default / `+0x20` uint8 flag / **`+0x28..+0x57` 其余 48 B（由其他代码填充）**
   - 对象布局：`+0x00..+0x6F` 头部（112 B）；`+0x70..+0x39D8` 164 个参数描述（每 88 B）

2. **★ 调用约定**：`rcx = [rsi+off]` / `edx = type_id` / `xmm2 = default` / **`r9 = 名称构造器返回值（堆对象）`** / `[rsp+0x20] = flags`
   ```asm
   movss xmm2,[rip-d] / movss xmm1,[rip-d] / movss xmm0,[rip-d]
   call  0x1408408e0            ; 名称构造器（3 float 参数）
   mov   r9, rax                ; ★ r9 = 返回的对象指针
   lea   rcx, [rsi+0x13b0] / mov byte ptr [rsp+0x20], 0x3f / movaps xmm2, xmm8 / mov edx, 0xe
   call  0x1402f44c0
   mov   dword ptr [rax+0x18], r14d  ; ★ 覆写 field_18
   ```

3. **★ 7 个名称构造器**：`FUN_140840490`(~75，**主**，2 float)；`FUN_1408408e0`(~55，**3 float ⟹ 范围/步进**)；`FUN_1408405d0`(~12)；`FUN_140840510`(~10)；`FUN_1408407b0`(~6)；`FUN_140840760`(~5)；`FUN_140840970`(1)。⟹ **返回对象指针而非字符串** ⟹ name 是「参数名描述符」（名称 + 范围 + 单位 + 显示格式）

4. **★ `type_id` 完整分布【修正 §3.41 全部错误】**：`0`×**60** / `16`×**23** / `12`×6 / `18`×3 / `15`×2 / `17`/`20`/`14`/`32`/`10`/`11`/`13` 各 1 / 63 处寄存器传递。**★ 新发现 `20`、`32`** ⟹ 枚举 > 18 类。**★ §3.41 的分布（`9`×42 / `16`×28 / `6`×12）来自 `FUN_1405db680` 区（该函数不调用 `FUN_1402f44c0`）⟹ 全部错误**。**★ 「`type_id = 6` = 频率（44100/22050/440/16000）」需重新验证** ⟹ `FUN_1405e6c20` 中无 `type_id = 6`

5. **★ `flags` 分布【修正】**：`0x3f`('?')×**155** / `0x2b`('+')×**8** / `0x2a`('*')×**1**（§3.41 记 123/2/1）
6. **★ `+0x18` 覆写值**：`r14d`(~25 处，运行时变量 ⟹ 组 ID/循环计数) / `1`(~15) / `2`(~4) / `3`(~6) / `4`(~3) ⟹ **可变字段**
7. **★ 关键参数条目**：#20（`0x1405e72d4`，off `0x750`）**default = 440.0** ⟹ **A4**（§3.40）；#11（off `0x438`）default **48.0**；#17（off `0x648`）**`type_id = 20`**；`0x1405e7b17`（off `0x13b0`）`type_id = 14` / default **500.0**；`0x1405e8063`（off `0x19e0`）**`type_id = 32`**；`0x1405e7a0f`（off `0x11f8`）`type_id = 12` / **`flags = '*'`**（唯一乘法型）
8. **★ 注册顺序 ≠ 内存布局顺序**：乱序样例 `0x1e58 → 0x3350 → 0x33a8 → 0x1eb0`；`0x2a08 → 0x2b10 → 0x2b68 → 0x2a60`；`0x2d78 → 0x2cc8 → 0x2dd0`；`0x3248 → 0x32f8 → 0x32a0 → 0x3400`；`0x35b8 → 0x3668 → 0x3610` ⟹ 内存是连续数组（`0x70 + i×0x58`），注册代码按源码分组/条件编译分散

### 方法教训（★ 重要）
- **★ 结构体大小必须用「相邻偏移差值众数」验证** —— §3.41 只看初始化函数写的前 40 B，漏掉后 48 B
- **★ 参数归属必须用 `.pdata` 验证** —— §3.41 的 `type_id` 统计来自错误的函数区
- **★ `mov dword ptr [rax+off], N` 紧随 `call` ⟹ 覆写模式** ⟹ 初始化函数的「固定值」可能是初值而非终值

### 设计意图（反推）
- **88 B 结构体 vs 40 B 初始化**：「核心字段」（type_id/name/default/flag）与「扩展字段」（范围/步进/显示格式/自动化 ID/组 ID/乐器位图）分离 ⟹ 同一初始化函数处理不同类别参数
- **name 是对象而非字符串**：「参数名描述符」= 名称 + 范围 + 单位 + 显示格式；`FUN_1408408e0` 的 3 个 float ⟹ 构造时传入范围（min/max/step?）
- **`+0x18` = 参数类别 ID**：GUI 分组 / 自动化过滤 / `.ptq` 序列化；`r14d` 是循环中的「当前组 ID」
- **`type_id = 0` 最多（60 次，37%）**：默认类别；`type_id` 只在需特殊处理时非零
- **`flags` 97% 是 `'?'`**：大部分参数是绝对值；仅 8 个加法型（dB/偏移）+ 1 个乘法型（比率）

### 仍未还原
- 63 处寄存器传递的 `type_id`；**88 B 结构体 `+0x28..+0x57`（48 B）字段语义**（需反汇编读取方）
- `+0x18` 的 `r14d` 含义；7 个名称构造器完整签名
- 164 参数与 §3.48 的 271 名称的对应关系
- `type_id` 完整枚举表（已知 `0/10/11/12/13/14/15/16/17/18/20/32`，语义全未知）
- **§3.41「`type_id = 6` = 频率」需重新验证**；164 参数默认值完整表
- §3.40 MIDI 范围的替代证据；961 处间接 `call` 重新分类

---

## 第五十轮（2026-04）

**主题**：参数表单例生命周期与 252 槽位树结构 —— 三阶段初始化完整还原

### 核心成果
1. **★ 单例初始化 `FUN_1405f1a90`（176 B）** = `FUN_1405e6c20` 的唯一调用者
   - `call 0x1411280d0`（获取上下文）/ `call 0x141128150`（加锁）
   - `mov rax,[rip+0xfef661]` + `test rax,rax` + `jne`（锁内双重检查）
   - **`mov ecx, 0x3ac8`（对象 15,048 B）** / `call 0x1414203c8`（operator new）/ `call 0x14146e6f0`（memset 清零）/ **`call 0x1405d5c40`（基类构造，vtable）**
   - `mov [rip+0xfef61f], rdi` / **`mov dword ptr [rdi+0x3a88], 0`（引用计数）**
   - 三阶段 / `inc dword ptr [rax+0x3a88]` / `call 0x1411284c0`（解锁）

2. **★ 三阶段初始化**：① `FUN_1405db680`（名称 271+53=324 条目 / 677 唯一串）② `FUN_1405e6c20`（描述 164 处）③ **`FUN_1405e6160`（树 85 次）**

3. **★ 252 个逻辑槽位**：**0..163** 参数描述（164）/ **164..166 保留（3）** / **167..251 树节点（85）**

4. **★ 对象布局（15,048 B）**：头部 112 B（`+0x00..+0x6F`）+ 164×88=14,432 B（`+0x70..+0x39D8`）+ 尾部 488 B（`+0x39E0..+0x3AC7`，引用计数 `+0x3a88`）；差 16 B 对齐

5. **★ `FUN_1405e6160`（2,752 B，`0x1405e6160..0x1405e6c20`）= 参数树构建**：唯一调用目标 `FUN_1405f26d0` × 85；零字符串引用；零偏移访问
   - **`FUN_1405f26d0` 签名推断**：`void add_tree_node(param_table* this /*rcx*/, int slot /*edx 167..251*/, int group /*r8d 10..14*/, int seq /*r9d 0,10..25*/, int prev /*[rsp+0x20] 0,10..24,-1*/)`
   - 树索引：`0xa7`(167)..`0xfb`(251) ⟹ 85 个连续值

6. **★ 分组统计**：`r8=10` **25 项**（`0xe3`..`0xfb`）；`r8=11` 7 项（`0xbc,0xbb,0xc0,0xc1,0xbe,0xbd,0xbf`）；`r8=12` **4 项**（`0xc2..0xc5`）；`r8=13` 2 项（`0xc6,0xc7`）；`r8=14` 6 项（`0xdd,0xde,0xe0,0xe1,0xdf,0xe2`）；**`r8` 未解析 41 项**（167..186 共 20 + 200..220 共 21）
7. **★ 组 10 链式结构**：9 个组头（无 `r9`）+ 16 个链式节点；**`r9 = [rsp+0x20] + 1`**（`0xef`:r9=10/前驱None；`0xee`:11/10；`0xf0`:12/11；`0xf2`:13/12；`0xf4`:14/13；`0xf3`:15/14；`0xf5`:16/15；`0xf7`:17/16；`0xf9`:18/17；`0xf8`:19/18；`0xfa`:20/19；`0xe7`:21/20；`0xec`:22/21；`0xf1`:23/22；`0xf6`:24/23；`0xfb`:25/24）
8. **★ 特殊值 `-1`（`0xFFFFFFFF`）**：槽位 `0xd9`(217) @ `0x1405e681c` ⟹ 链头标记
9. **★★★ 关键结论：88 B 结构体的 `+0x28..+0x57`（48 B）= 树节点信息区** ⟹ 由阶段 ③ 填充（164×48=7,872 B 可容纳 85 节点）⟹ **参数描述 = 核心字段（40 B）+ 树节点字段（48 B）**
10. **★ 组 12 的 4 节点与 §3.48 的 Morphing 4 项完全匹配**（`MorpW`/`LayrW`/`Morph`/`Smooth`）⟹ 强证据

### 设计意图（反推）
- **三阶段分离**：名称（`std::string` 堆分配，最慢）/ 描述（结构体填充）/ 树（索引操作，最快）⟹ 支持部分初始化与延迟建树
- **序号链而非指针**：紧凑（4 B vs 8 B）、可序列化（`.ptq`）、可校验；参数表静态故无需动态修改
- **锁 + 手动引用计数**：避免 `shared_ptr` 原子开销，配合外层锁保证安全
- **vtable（`FUN_1405d5c40`）**：多态（多产品 / `IParamTable` 接口抽象），与 `param_ref.cc` + `param_interpolators.cc` 分层一致
- **memset 全清零**：「零值即默认」约定，简化校验，保证 48 B 扩展区在阶段 ③ 前安全
- **3 个保留槽位**：对齐填充 / ABI 稳定性 / 特殊用途（待证）

### 仍未还原
- `FUN_1405f26d0` 完整实现（88 B 的 `+0x28..+0x57` 48 B 字段布局）
- 41 个 `r8` 未解析节点（索引 167..186、200..220）
- 5 个顶层组与 38 类参数的精确映射
- 3 个保留槽位（164..166）用途；尾部 488 B 完整布局
- `FUN_1405d5c40` vtable 结构；锁实现（`com\bas\mutex.cc`）
- 63 处寄存器传递的 `type_id`；`type_id` 枚举语义
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十一轮（2026-04）

**主题**：`FUN_1405f26d0` 完整解析 —— 树节点存于对象尾部独立容器，88 B 描述的 48 B 区仍未知

### 核心成果
1. **★★ 重大纠正 §3.50**：「88 B 描述的 `+0x28..+0x57`（48 B）= 树节点信息区，由阶段 ③ 填充」⟹ **错误**。`FUN_1405f26d0` **完全不触碰 88 B 参数描述**，只写对象尾部三容器
2. **★ `FUN_1405f26d0`（257 B，5 个链式 RUNTIME_FUNCTION：58+120+46+15+18）**，源文件 **`ptq\eng\param_ref.cc` 行 2235**（`mov edx,0x8bb` / `lea rcx,[rip-0x58a0d3]` / `call 0x14110ca30` / `int3`）
   - `cmp esi, 0x3e8 / jge` ⟹ **断言 `prev < 1000`**
   - `lea rdi,[rcx+0x3a90]` ⟵ **容器 A**；`sar rbx,4` ⟵ **元素 16 B**；`imul eax,ebp,0x3e8` + `add eax,esi` ⟵ **key = group*1000+prev**
   - `add rcx,0x3aa8` + `call 0x1404cafb0` + `mov [rax],ebx` ⟵ **B[slot] = A.size()**
   - `lea rcx,[r15+0x3ab8]` + `call 0x1404cafb0` + `mov [rax],ebx` ⟵ **C[key] = A.size()**
   - `mov [rdx+0x00],eax / +0x04 esi / +0x08 ebp / +0x0c r14d` / `add qword ptr [rdi+8],0x10` ⟵ 直接写 16 B 元素
   - 扩容路径 `lea r8,[rsp+0x30]` / `call 0x14025a770`；栈保护 `call 0x141420760`
3. **★★ 对象尾部布局精确到字节（`0x3AC8` 完全闭合）**：
   ```
   +0x3A88 int32 refcount / +0x3A8C pad
   +0x3A90 A.begin / +0x3A98 A.end / +0x3AA0 A.cap     ← std::vector<tree_node>
   +0x3AA8 B._Myhead / +0x3AB0 B._Mysize                ← 树（key = slot）
   +0x3AB8 C._Myhead / +0x3AC0 C._Mysize                ← 树（key = group*1000+prev）
   +0x3AC8 ← 对象结束 = 15,048 B ✓
   ```
   完整对象：头部 112 B + 164×88=14,432 B + 未还原 424 B（`+0x39E0..+0x3A87`）+ 8 B 引用计数 + 24 B vector A + 16 B 树 B + 16 B 树 C
4. **★ 树节点元素（16 B）**：`{int32 slot /*+0x00*/; int32 prev /*+0x04*/; int32 group /*+0x08*/; int32 seq /*+0x0C*/;}`；双索引 `by_slot[slot]` / `by_group[group*1000+prev]`，值均为插入前 `A.size()`（0-based 下标）
5. **★ `FUN_1404cafb0`（243 B）= 红黑树 `operator[]`**（MSVC `std::_Tree`）：`cmp byte [rax+0x19],bpl`（**_Isnil**）/ `cmp dword [rax+0x1c],r9d`（**键 @ +0x1C**）/ `add rax,0x10`（**_Left**）/ `mov rax,[rax]`（**_Parent**）/ `movabs rax,0x666666666666666`（max_size）/ `mov ecx,0x28`（**节点 40 B**）。节点布局：`+0x00 _Left` / `+0x08 _Parent` / `+0x10 _Right` / `+0x18 _Color` / `+0x19 _Isnil` / `+0x1C int32 key` / `+0x20 int32 value` = 40 B ⟹ `std::map<int32,int32>`
6. **★ `FUN_14025a770`（366 B）= `std::vector<T>::_Grow_by`（16 B 元素）**：`sar rdi,4`（元素 16 B）/ `movabs r8,0xfffffffffffffff`（max_size）/ `shr rdx,1`+`sub rax,rdx`（**1.5 倍增长**）/ `movups xmm0,[r12]` / `call 0x14146e050`×2（memmove）/ `call 0x141420404`（delete）/ `call 0x141430264`（__fastfail）

### 方法教训（★ 重要）
- **★ `.pdata` 单条目 ≠ 完整函数** —— `FUN_1405f26d0` 的首个 RUNTIME_FUNCTION 仅 58 B，实际 257 B（5 个链式块）。**必须按 `end == next.begin` 链式展开**
- **★ 数值自洽性验证** —— 「若树节点占 88 B 槽位，对象需 ≥ 252×88 = 22,176 B」⟹ 与 `0x3AC8`（15,048 B）矛盾 ⟹ 直接否证 §3.50 的推断
- **★ 栈参数位置** —— `sub rsp,0x58` + 4 次 push 后，第 5 参数在 `[rsp+0xa0]` 而非 `[rsp+0x20]`（§3.50 记录有误）

### 设计意图（反推）
- **分离存储**：88 B 描述 = 参数属性（每参数一个）；16 B 树节点 = 层级关系（85 节点 < 164 参数 ⟹ 节点是「参数组/分类」而非参数）
- **双索引**：`by_slot`（自底向上：槽位 → 父组）+ `by_group`（自顶向下：组+前驱 → 兄弟）⟹ 两种 GUI 遍历方向均 O(log n)，避免遍历 vector
- **键编码 `group*1000+prev`**：单一 int32 键，依赖 `prev<1000` 断言；十进制可读（`12`+`3` ⟹ `12003`，调试友好），代价是一次 `cmp`+`jge`
- **栈保护**：`sub rsp,0x58` + `[rsp+0x20..0x3F]` 局部缓冲 ⟹ MSVC `/GS` ⟹ 副作用是参数被搬栈

### 仍未还原
- **88 B 描述 `+0x28..+0x57`（48 B）写入方**（§3.50 推断被否证）
- 树节点消费者（谁读 `+0x3A90`/`+0x3AA8`/`+0x3AB8`）
- 对象 `+0x39E0..+0x3A87`（424 B）；头部 `+0x00..+0x6F`（112 B，`FUN_1405d5c40` vtable）
- 41 个 `r8` 未解析节点；5 组与 38 类参数映射；3 个保留槽位（164..166）
- `slot`(167..251) 语义（树节点编号 vs 参数编号）
- 锁实现；63 处寄存器 `type_id`；`type_id` 枚举语义
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十二轮（2026-04）

**主题**：参数值读取全链与 160 B 元素表 —— 树查找 API、三型分派、引用解析、钳位告警

### 核心成果
1. **★★ 描述数组实为 169 个槽位【纠正 §3.49/§3.51】**：`FUN_1405d7dc0` 访问偏移递减 0x58（`0x3a38, 0x39e0, 0x3988, 0x3930, 0x38d8, ...`）。算术：`0x70 + 167×0x58 = 0x39D8`（**= §3.49 最后偏移**）；`+8 = 0x39E0`（#167 的 `+0x08`）；`0x70 + 168×0x58 = 0x3A30`，`+8 = 0x3A38`（#168 的 `+0x08`）；**数组结束 `0x70 + 169×0x58 = 0x3A88` ⟹ 恰为引用计数偏移**。⟹ 164 次初始化分布在 169 槽位 ⟹ **5 个空槽**（§3.50「3 个保留槽位」修正为 5 个；`0xa6`(166) = 「空/默认」标识）
   - **终版对象布局（15,048 B）**：`+0x00..+0x6F` 头部 112 B / **`+0x70..+0x3A87` 169×88=14,872 B** / `+0x3A88` 引用计数 8 B / `+0x3A90` vector A 24 B / `+0x3AA8` 树 B 16 B / `+0x3AB8` 树 C 16 B
2. **★ 树查找 API**：`FUN_1405e9c70`(133 B, `find_node_by_group(group, prev)`) / `FUN_1405e9d00`(493 B, `find_node_by_slot(slot)`)；结构完全对称（模板实例化）；`add rcx,rcx` + `lea rax,[rdx+rcx*8]` ⟹ 元素 16 B；越界 `cmp rax,rcx / jbe 0x14022bff0`（**抛异常**），查找失败返回 `nullptr`
3. **★★★ 参数值读取主函数 `FUN_1405e9d80`（366 B）**：
   - `call 0x1405eb790`（resolve）⟹ 12 B 标识；**6 个 `uint16` 逐一比较** ⟹ 不匹配 ⟹ **`call 0x1405e9d80` 递归自身**（**树形递归继承** ⟹ 参数值沿树继承）
   - `call 0x1405f4310` ⟹ 类型；**三型分派**：type 1=float（`FUN_1405ea970`）/ type 2=int（`FUN_1405ed5d0` + `cvtsi2ss`）/ type 3=bool（`FUN_1405ea1c0` + 常量@`0x140016bdc`，无钳位）/ 其他⟹0.0f+false
   - `call 0x1405ebb90` ⟹ 对象；`mov rcx,[rax+0x10]`；`call 0x140841650`（钳位）
4. **★★★ 160 B 元素表【重大发现】**：`FUN_1405f4310`(315 B) = `get_param_type()`
   - `mov rcx,[rip+0xfecdfa]` ⟵ **第二个全局单例**
   - **元素 160 B 双重确证**：① `lea rax,[r9+r9*4]`（×5）+ `shl rax,5`（×32）= 160；② 魔数 `0x6666666666666667` + `sar rdx,6` ⟹ `M/2^70 = 1/160`
   - `cmp dword ptr [rax], r9d` ⟵ **`+0x00` == 索引（自校验）**；`mov eax, dword ptr [rax+0x98]` ⟵ **★ `+0x98` = type_id**
   - **映射**：正常路径（索引<0x1000）直返 `type_id`；特殊路径 **6→1(float) / 7→2(int) / 其他→13**
5. **★★ 两套 `type_id` 语义**：88 B 描述 `+0x00` = **参数类别**（0/10..20/32 ⟹ GUI/序列化）；160 B 元素 `+0x98` = **值类型**（1/2/3/6/7/13 ⟹ 读取分派）。**两个全局单例**：`[rip+0xff557a]`（88 B 表）/ `[rip+0xfecdfa]`（160 B 表）
6. **★ `FUN_1405ebb90`（46 B）= `get_param_table()` 包装**：`mov rcx,[rip+0xff557a]` / `test rcx,rcx` / `je assert`（`param_ref.cc:3434`）/ `jmp 0x1405ebb10`（尾调用）
7. **★ `FUN_1405eb790`（781 B）= `resolve_param_ref`**，源 `ptq\eng\param_ref.cc`（行 3434/257）+ **`ptq\eng\aup_user_ustems.hh`**（行 143）
   - **12 B 标识**：`+0x00 uint16 id_type`（**6**=标准）/ `+0x02 uint16 ref_kind`（**0x1000..0x1003**）/ `+0x04 uint16 slot` / `+0x06 uint16 group` / `+0x08`/`+0x0A` 未知
   - **`mov word ptr [rbp+rax*2-0x30], 0xa6`** ⟹ **`0xa6`(166) = 「空/默认」标识**；`mov eax,0x1000 / add r8w,ax` ⟹ 层级编码；「找首个 0」⟹ 变长标识
8. **★ `FUN_140841650`（740 B）= 钳位 + 越界警告**，源 **`com\eng\param_interpolators.cc:121`**
   - **虚函数接口**：`[rax+0x20]`⟹**当前值** / `[rax+8]`⟹**min** / `[rax]`⟹**max** / `[rax+0x10]`⟹对象字段
   - 越界消息：`'_controlfp: '` / `'ouch V2U ! '` / `' v='` / `' u='` / `' cl='` / `'fpu flags: '`；**常量 1.0f @ `0x140016fdc`**
   - **★ 推论：参数值域归一化到 [0,1]** ⟹ 解释 `flags` 的 `'+'`(dB)/`'*'`(比率)/`'?'`(绝对值) 是归一化值→实际值的不同映射
9. **★ `FUN_1405d7dc0`（13,830 B）= 析构**：`FUN_14022bdd0`×143 / `FUN_140229a90`×143 / `FUN_140451d40`×27 / `FUN_141420404`×4；`rax+0x10`×286；遍历 169 槽位释放 `+0x08` name + 清理树 B/C
10. **★ `FUN_1405d5c40`（8,293 B）= 基类构造**：vector A = 空（3 次 `mov [rbx+0x3a90/98/a0], rdi`）+ 树 B/C 初始化 + 头部字段 `rcx+0x10..+0xb8`（步长 8 B，18 个）；`FUN_1404512b0`×80
11. **★ `FUN_14024e9d0`（32,390 B）= 麦克风型号数据库**（`+0x3a90` 为巧合）：`'omni'`/`'cardio'`/`'fig8'`/`'U87-fig8'`/`'DPA4007'`/`'DPA4011'`/`'C414-omni'`/`'C414-cardio'`/`'C414-fig8'`/`'DPA4006'`/`'DPA4041'`/`'CMC6MK2'`

### 方法教训（★ 重要）
- **★ 数组边界用「访问序列的等差规律 + 算术闭合」验证** —— `FUN_1405d7dc0` 的 0x58 递减序列 + `0x70+169×0x58 = 0x3A88` 恰好等于引用计数偏移 ⟹ 双重闭合
- **★ 元素大小用「寻址算术」与「除法魔数」双重验证** —— 160 B：`×5×32` 与 `M/2^70 = 1/160`
- **★ 扫描「访问特定偏移的函数」是定位消费者的有效手段** —— 全 `.text` 扫 `+0x3A90..+0x3AC0` 得 8 个候选函数

### 设计意图（反推）
- **12 B（6×`uint16`）标识**：6 层嵌套（乐器→效果链→效果→段→参数→子参数），`uint16` 省空间（169×12=2 KB），`0x1000` 层级编码（高 4 位引用类型/低 12 位索引，4096 槽位上限），「首个 0 终止」变长
- **两套 `type_id`**：分离「静态分类」（GUI/文件）与「运行时值类型」（DSP）
- **值域归一化 [0,1]**：插值简单、调制/自动化统一、跨参数类型（dB/Hz/比率）统一处理；`flags` 决定映射函数；越界 `'ouch V2U !'` 来自调制叠加
- **递归实现继承**：深度有界（≤6，由 12 B 标识限制）无栈溢出风险；每层重新解析引用支持动态继承
- **查找失败 `nullptr` / 索引损坏抛异常**：区分正常与致命

### 仍未还原
- 88 B 描述 `+0x28..+0x57`（48 B）写入方（推断含 min/max）
- 160 B 表完整布局（仅 `+0x00`/`+0x98` 确证）；两表映射关系；`FUN_1405ebb10`
- 5 个空槽具体索引；`FUN_1405ea970`/`FUN_1405ed5d0`/`FUN_1405ea1c0`
- `FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405efed0`
- 参数对象 vtable 完整结构；12 B 标识的 `[+0x08]`/`[+0x0A]`；常量 @ `0x140016bdc`
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- `FUN_1405d5c40` 的 80 次字段初始化；88 B `type_id` 完整表（63 处寄存器传递）
- `type_id` 枚举语义；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十三轮（2026-04）

**主题**：参数值存储的三层架构 —— 16 B 值描述符、6 层迭代解析链、`id_type` 双层跳转表

### 核心成果
1. **★ 常量 `0x140016bdc` = `int32 1`** ⟹ `FUN_1405e9d80` bool 分支 `movss xmm6,[rip-0x5d2e56]` ⟹ **bool → float = 1.0f**（false ⟹ 0.0f）。相邻 `f32@+4 = 2.4173`、`f32@+12 = 10.2706`
2. **★ `FUN_1405ebb10`（118 B）= `get_param_object()`**：`call 0x1405f4310`×3 ⟹ 校验 type ∈ {3,2,1} ⟹ `call 0x1405ebbc0`（真正取对象）⟹ `test rax,rax / je assert`。断言 `param_ref.cc:1868`（类型 ∉{1,2,3}）/ `param_ref.cc:1872`（null）。**三次调用未合并** ⟹ `get_param_type` 非内联跨模块
3. **★★★ 值描述符 = 16 B【重大发现】**：
   ```c
   struct value_ref { void* obj; /*+0x00*/ int32_t type_flag; /*+0x08*/ int32_t level_idx; /*+0x0C*/ };
   ```
   **16 B 确证**：`movaps xmm0,[rsp+0x30]` / `movups xmm0,[rax]` / `movdqa [rsp+0x30],xmm0`
   - **迭代解析链**：`cmp word ptr [rbx+rax*2],0 / je done`（该层标识为 0 ⟹ 终止）/ `call 0x1405edb00`（逐层解析，返回 16 B）/ `cmp edi,6 / jge done`（**最多 6 层**）
   - **★ 与 12 B 标识严格对应**：12 B = 6×`uint16` ⟹ 6 层路径 ⟹ **参数引用是「6 维嵌套路径」**（乐器→效果链→效果→段→参数→子参数）
4. **★ `type_flag` 语义确证**（断言 **`ptq\eng\param_ref.hh:579`**）：float 读取器 `cmp [rsp+0x38],1` ⟹ **==1**；int `cmp [rsp+0x28],2` ⟹ **==2**；bool `cmp eax,2/1/3` ⟹ **三者皆可**
   - **bool 跨类型转换**：`setne al`（int≠0）/ `ucomiss xmm1,0`（float==0.0⟹false）/ `movzx eax,byte ptr [rcx]`（byte 直读）
   - **⟹ 解释 `FUN_1405e9d80` bool 分支为何不钳位**（布尔无连续值域）
5. **★ `id_type` 分派表**：
   | `id_type` | 条件 | 语义 |
   |---|---|---|
   | **6** | — | **标准参数引用** ⟹ `resolve_param_ref` |
   | **0x96 (150)** | `[+4]==166 && [+8]==0` | **★ 全局/默认参数** |
   | **7..23** | `id_type-7 ≤ 0x10` | **★ 双层跳转表分派**（17 类） |
   | **0x49 (73)** | `[+2]=[+4]=[+6]=[+8]=0` | **★ 无参布尔，默认 1**（`mov dl,1`） |
   | **0x4a (74)** | 同上 | **★ 无参布尔，默认 0**（`xor edx,edx`） |
6. **★ 双层跳转表**：`lea r15,[rip-0x5eaa21]` ⟹ **`r15 = 0x140000000`（ImageBase）**；表在 `.text` 尾部
   - 4 表/读取器：偏移表1（17×4=68 B）+ 索引表1（17 B）+ 偏移表2（68 B）+ 索引表2（17 B）
   - float `0x5eab90/98/ac/b4`；int `0x5ed740/48/5c/64`；bool `0x5ea3f8/400/414/41c` ⟹ **模板/宏生成**
   - **标志校验**：`mov eax,[rax+8] / and eax,esi / cmp eax,esi` ⟹ **`(root->flags) & mask == mask`**，**`mask ∈ {4,5}`** ⟹ 断言 `param_ref.cc:2465`
7. **★ ★ 关键不对称**：**只有 float 读取器有 `resolve_param_ref` + 递归**（`call FUN_1405e9d80`）；int/bool 直接跳转表 ⟹ 浮点参数支持「引用+继承」，离散参数直接定位 ⟹ 与 §3.49 `flags` 分布吻合
8. **★ 新增函数**：`FUN_1405ebbc0`（真正取对象）/ `FUN_1405edb00`（**逐层解析器**，16 B）/ `FUN_1402f66e0`（**值根对象**，`[rax+0]`=obj / `[rax+8]`=flags）/ `FUN_1402f5130`+`FUN_1402f52a0`（引擎上下文）/ `FUN_1405eae30`（**无参布尔读取**，`dl`=默认值）

### 方法教训（★ 重要）
- **★ `lea rXX, [rip-0xNNNN]` 后接 `add rXX, rXX` + 表寻址 ⟹ `rXX = ImageBase`** ⟹ 跳转表位于 `.text` 尾部数据区
- **★ 断言行号是源文件归属的最强证据** —— `param_ref.hh:579` 证明 `type_flag` 定义在头文件（内联可见）
- **★ 三型读取器的差异表是设计意图的直接证据** —— 「只有 float 递归」不是偶然

### 设计意图（反推）
- **6 层嵌套路径而非扁平索引**：层级化参数天然唯一，增删只影响局部；169 参数只需 2 KB 标识表；`0xa6`(166) 作通配/默认层
- **只有 float 支持继承**：浮点（dB/频率/比率/力度）需连续调制，未设置则继承上层；int/bool 离散选择，继承语义模糊
- **bool 接受三种底层类型**：历史兼容 + 统一接口，转换成本极低，「宽进严出」
- **双层跳转表**：`byte` 索引表压缩分支（多 `id_type` 共享目标）+ `dword` 相对偏移表（放 `.text` 尾部无需重定位）；表共 170 B/读取器
- **`(root->flags) & mask`**：不同 `id_type` 需不同上下文能力（效果链存在/乐器已加载），不满足 ⟹ 开发期硬失败

### 仍未还原
- `FUN_1405ebbc0` / `FUN_1405edb00` / `FUN_1402f66e0` / `FUN_1405eae30` / `FUN_1402f5130` / `FUN_1402f52a0`
- 12 个跳转表的实际内容（17 类 `id_type` 语义）；`root->flags` 位语义；`value_ref.level_idx` 语义
- 88 B 描述 `+0x28..+0x57`（48 B）写入方；160 B 表完整布局与两表映射
- 5 个空槽具体索引；41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- 88 B `type_id` 完整表（63 处寄存器传递）；`type_id` 枚举语义
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十四轮（2026-04）

**主题**：参数描述地址映射与 160 B 元素表三重确证 —— `FUN_1405ebbc0` 巨型跳转表、值描述符复制、逐层解析器

### 核心成果
1. **★★★★★★★ `FUN_1405ebbc0`（512 B）= `get_param_object()` —— 88 B 描述地址映射【决定性突破】**
   - `lea r11,[rip-0x5ebbcb]` ⟹ **`r11 = 0x140000000`（ImageBase）**；`id_type ∈ [1, 322]`
   - 索引表 `0x1405eca6c`（**322 B**）+ 偏移表 `0x1405ec830`（N×4 B）
   - **跳转目标 = `lea rax,[rcx+0x70+k×0x58]`** ⟹ 偏移序列：`0x388`=#9 / `0x3e0`=#10 / `0x438`=#11 / `0x490`=#12 / `0x4e8`=#13 / `0x540`=#14 / `0x598`=#15 / `0x5f0`=#16 / **`0x648`=#17** / `0x6a0`=#18 / `0x6f8`=#19 / **`0x750`=#20** / `0x7a8`=#21 / **`0x800`=#22** / `0x858`=#23 / **`0x8b0`=#24** / **`0x908`=#25** / `0x960`=#26 / `0x9b8`=#27 / `0xa10`=#28 / `0xa68`=#29 / `0xac0`=#30 / `0xb18`=#32 / `0xb70`=#33
   - **★ 与 §3.49 逐项吻合**：`0x438`=#11（48.0）✓ / `0x648`=#17（type_id=20）✓ / `0x750`=#20（**440.0=A4**）✓ / `0x800`=#22（3.0）✓ / `0x8b0`=#24（20.0）✓ / `0x908`=#25（flags='+'）✓ ⟹ **描述 #k = `0x70 + k×0x58` 第三次独立确证**
   - **★ `id_type` 二次分派**：`cmp cx, 0x11d / je 0x1405ec616`（**285** ⟹ 乐器 A）/ `cmp cx, 0x11e`（**286** ⟹ 描述 #17）⟹ **乐器特定参数**
2. **★★ 88 B 描述的 `+0x10` = 「参数对象」【纠正 §3.49】**：`FUN_1405e9d80` 的 `mov rcx,[rax+0x10]` → `FUN_140841650` 的 `call [rax+0x20]`（**当前值**）/ `call [rax+8]`（**min**）/ `call [rax]`（**max**）。**⟹ `+0x08` = 名称描述符；`+0x10` = 参数对象（vtable）** ⟹ §3.49「同一指针」错误；**min/max 不在 88 B 描述内** ⟹ §3.53「48 B 含 min/max」需修正
3. **★ `FUN_1402f66e0` 区（512 B）含 4 个独立函数**：
   - `0x1402f66e0`（16 B）描述符复制+标志合并：`or [rdx+8], eax`（`type_flag` |= 源 `flags`）
   - `0x1402f66f0`（20 B）同上 + `or [rdx+0xc], eax`（`level_idx` 也合并）
   - `0x1402f6710`（128 B）`build_vector4`：**`add rdi, 0xa0`（★ 源步长 160 B）** ⟹ 4 个 160 B 元素 `+0x00` 构造 `vector<int32>`
   - `0x1402f6790`（50 B）`sum_by_mask`：`test edx,r8d / je skip`（位掩码）/ `add eax,[r9]` / `add r9,0xa0`
   - `0x1402f67d0`（256+ B）线程安全引用计数：`and ebp,0x1f40` / `bt r12d,ebx`（位测试 4 槽位）/ **`lea r14,[rbx+rbx*4]`+`shl r14,5`（★ rbx×160 B）** / `comisd xmm6,[r14+r15+0x78]`（**★ +0x78 double**）/ `mov [r14+r15+0x88],rax`（**★ +0x88 void\***）/ **`lock xadd dword ptr [rdi+8],ebp`（★ 原子引用计数）** / `and ebp,7` / `mov [rdi+rbp*4+0x10],r13d`（8 槽位环形缓冲）/ `call 0x141128150`（加锁）/ `0x141128420`（try-lock）/ `0x141129850`（线程 ID）/ `0x141129060`（时间）
4. **★ 160 B 元素字段表（第四组确证）**：`+0x00` index / **`+0x08` 原子引用计数** / **`+0x10..+0x2F` 8 槽位环形缓冲** / `+0x30`/`+0x38` void* / **`+0x68` 当前线程 ID** / **`+0x78` double 时间戳** / **`+0x88` void\* 关联对象** / `+0x90` 锁对象 / **`+0x98` type_id**
5. **★ `FUN_1405edb00` = 逐层解析器**：数百分支 `mov rax,[rdi] / add rax,OFF / mov [rbx+8],N / mov [rbx],rax / jmp 0x1405ef61f` ⟹ 返回 `{obj, type_flag}`
   - **`type_flag` 分布**：`1`(~110, **float**) / `4`(~40) / `2`(~20, **int**) / `3`(~6, **bool**) / `6`(~4) / `7`(~3) / `5`(~1) / `8`(~1) / **`0xc`(12, 乐器特定)** / **`0xd`(13, 未知/失败)**；字段偏移 `0x5d0..0x1c80` ⟹ **根对象 ≥ 7,296 B**
   - **特殊分支 @ `0x1405ee938`**：`call 0x1405f2320` / `cmp r14d,6 / jge fail` / `cmp ax,0x1000 / jb fail` / `lea ecx,[r13+2] / mov [r15],ecx`（level_idx）/ **0x96 路径**：`cmp edx,3 / jge fail` / `lea rcx,[rax+rax*4]` / `mov [rbx+8],0xc` / `lea rcx,[rcx-0x4cd3]` / `lea rcx,[rax+rcx*8]`；**L2 路径**：**`lea rax,[r10+0x1968]`（★ 40 B 元素数组，3 元素，步长 0x28）** / `cmp [rax],r9d / jne next` / `test edx,edx / je found` / `dec edx` / `inc r8d / inc rcx / add rax,0x28 / cmp rcx,3 / jl loop`；`fail`: `mov [rbx],0 / mov [rbx+8],0xd`；`found`: `movsxd rax,r8d / mov [rbx+8],0xc / lea rax,[rax+rax*4] / lea rax,[rax+0x32d] / lea rax,[r10+rax*8]`（**★ r8×40 + 0x1968 ✓ 与 `0x32d×8=0x1968` 一致**）
   - **错误消息 `'bad id %d'`** @ `0x1405ef034`；`'3GR5'` @ `0x1405ef03b`；断言 `param_ref.cc` @ `0x1405ef669`
   - **调用**：`FUN_1405efed0`×2 / `FUN_1405f2320` / `FUN_14110eb00` / `FUN_1405a13b0` / `FUN_14059efb0` / `FUN_14059f030` / **`FUN_1405e9d00`**（by_slot）/ **`FUN_1405e9c70`**（by_group）⟹ **树与逐层解析集成**

### 方法教训（★ 重要）
- **★ 「返回地址序列的等差规律」是结构体数组的最强证据** —— `FUN_1405ebbc0` 的 24 个 `lea rax,[rcx+0x70+k×0x58]` 与 §3.49 独立吻合 ⟹ 三重确证
- **★ 同一 512 B 区间可能含多个函数**（`int3` 分隔）⟹ `FUN_1402f66e0` 实际是 4 个函数
- **★ `lock xadd` / `bt` / `and ebp,7` 是并发结构的直接标志**

### 设计意图（反推）
- **322 项两级跳转表**：稀疏 `id_type`，MSVC `switch` 自动两级表，O(1)、无运行时初始化
- **`+0x10` 参数对象用 vtable**：min/max 计算因类型而异（线性常量/对数变换/枚举离散/乐器特定）；**88 B 描述保持 POD**（可 memset、可序列化）⟹ 「静态描述 + 动态行为」解耦
- **160 B 需原子引用计数 + 8 槽位环形缓冲**：音频线程与 GUI 线程并发；环形缓冲记录最近 8 个访问线程 ID（死锁诊断）；`+0x78` double 时间戳 ⟹ 超时检测防泄漏 ⟹ 160 B 是「运行时参数状态」
- **逐层解析器数百硬编码分支**：每分支 = 一个参数在引擎状态对象的固定偏移，零查表开销（音频线程友好）；**说明参数表不是完全数据驱动**
- **`type_flag` 10 种 vs 读取器 3 种**：`FUN_1405e9d80` 只处理连续量；`4`~`8` 可能是指针/数组/结构/字符串/复数

### 仍未还原
- 88 B 描述 `+0x28..+0x57`（48 B）
- 索引表 `0x1405eca6c`（322 B）与偏移表 `0x1405ec830` 完整内容（322 个 `id_type` → 描述地址映射）
- 322 个 `id_type` 语义；`FUN_1405edb00` 数百字段偏移（引擎状态对象完整布局）
- `type_flag` `4`~`8` 语义；160 B 元素 `+0x30`/`+0x38`/`+0x90`
- 40 B 元素数组 @ `根+0x1968`（3 元素）
- `FUN_1405f2320` / `FUN_1405efed0` / `FUN_14110eb00` / `FUN_1405a13b0` / `FUN_14059efb0` / `FUN_14059f030`
- `FUN_1402f66e0` 区 4 函数调用者；参数对象 vtable 完整结构
- `FUN_141129850` / `FUN_141129060` / `FUN_141128420`
- 5 个空槽索引；41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- 88 B `type_id` 完整表与枚举语义；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十五轮（2026-04）

**主题**：`id_type` → 参数描述完整映射表 —— 103 个分支零例外 88 B 对齐、三段 `id_type` 区间、66 个未引用槽位

### 核心成果
1. **★★ 103 个 `lea rax,[reg+off]` / `ret` 分支，103 个偏移全部满足 `(off-0x70) mod 0x58 == 0` ⟹ 零例外** ⟹ **描述数组 = `参数表+0x70+k×0x58`，169 槽位（`0x70..0x3A87`）第四次独立确证**
   - **case 区**：`0x1405ebbf8..0x1405ec5c0`（**2,504 B**）；主体 `FUN_1405ebbc0` 仅 512 B ⟹ 编译器把 `switch` case 生成为独立 `lea`/`ret` 小块
   - 寄存器 `rcx`/`r8` 混用（`mov r8, rcx` @ `0x1405ebbce` ⟹ 同一对象）
   - **表结构**：偏移表 `0x1405ec830`（**143×4 = 572 B**，结束于 `0x1405eca6c`）+ 索引表 `0x1405eca6c`（**322 B**）⟹ **两表相邻**
2. **★ 322 个 `id_type` → 描述映射（105 个已解析，217 个未解析）**：
   - **★ 多对一**：描述 **#12 ← 11 个**（`7,8,9,10,11,12,13,14,15,17,18`）；#1←257,265 / #4←319,320 / #6←259,268 / #46←71,72 / #65←114,116
   - **★ 三段 `id_type` 区间**：`1..149`（描述 #9..#87，70 个）/ `253..278`（#1,#6,#139..#151，15 个）/ `302..320`（#4,#158,#159,#164,#167，6 个）
   - **★ 关键映射**：`id_type 28` ⟹ **描述 #20（`0x750`，default = 440.0 = A4）**；`id_type 3` ⟹ #11（48.0）；`id_type 24` ⟹ #17（type_id=20）；`id_type 35` ⟹ #25（flags='+'）；`id_type 98` ⟹ #56（type_id=14 / 500.0）；`id_type 133` ⟹ #74（type_id=32）；`id_type 302` ⟹ #158（type_id=13）；`id_type 303` ⟹ #159（type_id=15）；`id_type 318` ⟹ #164（type_id=18）
   - **★ 描述 #76..#82 ↔ `id_type` 135..141 连续 7 个** ⟹ 一组参数
3. **★ 二次分派三种形态**：
   - ① **`[+4]` 数值**（`0x1405ec436`）：`sub ecx, 0x12b / je`（**299 ⟹ #155**）/ `cmp ecx,1`（**300 ⟹ #157**）
   - ② **`[+2]` 数值**（`0x1405ec45c`）：`mov eax,0x11d / sub ecx,eax / je`（**285 ⟹ #152**）/ `sub ecx,1`（**286 ⟹ #153**）
   - ③ **`id_type` + 全零标识**（`0x1405ec55a`）：`cmp r10d,6 / je` / `cmp r10d,0x33 / jne` / `cmp word [r9+4],0` / `[r9+6],0` / `[r9+8],0` ⟹ `lea rax,[r8+0xc78]`（**#35**）
   - 常量：`[+2]`/`[+4]` ∈ {`0x11d`(285), `0x11e`(286), `0x12b`(299), `0x12c`(300)}；`id_type` ∈ {`6`, `0x33`(51)}；失败路径 `jne 0x1405ec1c9`
4. **★ 66 个未被 `FUN_1405ebbc0` 引用的槽位**：`[0,2,3,5,7,8, 36,61,67,68, 88..138(51 连续), 148,149, 165,166, 168]`
   - **`88..138` 连续 51 个** ⟹ 可能是另一套数据结构或预留
   - **`165,166` 保留槽位** ⟹ `0xa6`(166) = 空标识（§3.52）；`168` 最后槽位（`0x3A30`）可能是数组哨兵
   - **⟹ 164 次 `FUN_1402f44c0` vs 103 个被引用槽位 ⟹ 61 个槽位被初始化但不可通过 `id_type` 访问（内部参数）**

### 方法教训（★ 重要）
- **★ 「零例外」是结构确证的最高标准** —— 103 个分支全部 88 B 对齐 ⟹ 无需再怀疑数组结构
- **★ `.pdata` 范围 ≠ 函数实际范围** —— 编译器把 `switch` 的 case 生成为独立小块放在函数之后（`0x1405ebdc0` 之后），需扫描更大范围
- **★ `id_type` 到描述是多对一** ⟹ 不能假设 1:1 映射

### 设计意图（反推）
- **`id_type` 稳定 ID**：三段编号体现「只增不改」策略，新参数用高位编号不破坏旧 `.ptq` 预设；内存位置与逻辑 ID 解耦
- **描述 #12 的 11 个 `id_type`**：`type_id=0`/default 0.0/flags='?' 的最中性描述 ⟹ 「已废弃但保留 ID」的参数（兼容性）或零值占位；缺 `16`/`19`（已重新绑定）
- **66 个未引用槽位**：169 槽位是统一内存块，不代表全部是参数；`88..138` 需验证是否被 `FUN_1402f44c0` 初始化
- **二次分派 = 参数多态**：`id_type` × `[+2]`/`[+4]` 二维寻址（逻辑参数 × 上下文），笛卡尔积
- **保留槽 165/166**：`0xa6`(166) 填充未设置的标识层；168 可能是数组哨兵（越界检测）

### 仍未还原
- 217 个未解析 `id_type`（需逐个追踪 `0x1405ec1c9`）；66 个未引用槽位语义（尤其 `88..138`）
- 描述 #12 的 11 个 `id_type` 语义；`0x11d`/`0x11e`/`0x12b`/`0x12c` 语义；失败路径 `0x1405ec1c9`
- `FUN_1405edb00` 完整字段偏移表（8,244 B，本轮提取器仅得 1 条）
- `type_flag` `4`~`8`；160 B 元素完整布局；88 B 描述 `+0x28..+0x57`（48 B）
- 参数对象 vtable 完整结构；41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- 88 B `type_id` 完整表与枚举语义；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十六轮（2026-04）

**主题**：164 个参数完整元数据表与四象限槽位分类 —— 内部参数段的物理语义

### 核心成果
1. **★★ 四象限槽位分类（169 槽位，交叉 `FUN_1402f44c0` 初始化 vs `FUN_1405ebbc0` 引用）**：
   - **102** 初始化∧引用（公开参数）
   - **62** 初始化∧未引用（**内部参数**）：`[0,2,3,7,8,36,67,68, 88..137(50 连续), 148,149, 165,166]`
   - **1** 未初始化∧引用（**异常**）：**`[72]`**（`0x1930`，`id_type 127`）
   - **4** 未初始化∧未引用（**真·空槽**）：**`[5, 61, 138, 168]`**
   - **★ 修正 §3.52「5 个空槽」** → 4 空槽 + 1 异常；#138 紧邻内部段末尾（#137=`0x2F88`）⟹ 段边界；#168 最后槽位 ⟹ 数组哨兵
2. **★★ 164 个参数完整元数据**（`tid` = 88 B `+0x00` / default = `+0x1C` / flag = `+0x20` / ctor）
   - **`type_id` 分布**：`0`×60 / **`0x10`(16)×23** / **`0xC`(12)×6** / `0x12`(18)×3 / `0xF`(15)×2 / `0x11`/`0x14`/`0xE`/`0x20`/`0xA`/`0xB`/`0xD` 各 1 / 寄存器×29
   - **`flags` 分布**：`0x3F`('?')×155 / `0x2B`('+')×8 / `0x2A`('*')×1（#51，唯一乘法型）
   - **内部参数 `flags` 62 个全部 = `0x3F`('?')** ⟹ 全部绝对值型
   - **内部参数 ctor**：`140840490`×44 / `1408408e0`×12 / `140840510`×3 / `1408407b0`×2 / **`140840970`×1（#36，唯一）**
3. **★★★ 内部参数段 `88..137`（50 个，`0x1EB0`..`0x2F88`）的物理量纲聚类**：
   - **dB（负值）**：**#92 = -24.0** / **#107 = -60.0** / **#108 = -60.0**（★ 噪声门/释放门限，音频工业标准）
   - **Hz**：**#124 = 200.0**（低频）/ **#130 = 300.0**（中频）/ **#131 = 2400.0**（高频）
   - **归一化系数**：**#97 = 0.1**（阻尼）/ **#110, #113, #116, #127 = 1.0**（基准增益）
   - **时间/数量**：**#89 = 2.5** / **#93, #96, #101, #117, #128 = 10, 20** / **#123, #126 = 5.0**
   - **⟹ ★ 这 50 个是「乐器物理模型参数」**（琴槌硬度/弦张力/共鸣频率/阻抗/阻尼/噪声门）⟹ DSP 核心，不暴露给 `id_type` ⟹ 通过 `FUN_1405edb00` 逐层解析直接访问引擎状态对象（§3.54 的数百个 `lea rax,[rdi+OFF]`）；与 §3.48「41 个 `r8` 未解析树节点」呼应
4. **★ 公开参数的物理语义**：`#11`(48.0)=复音数/MIDI 通道 / **`#20`(440.0, ctor `5d0`, `id_type 28`)= A4 标准音高** / **`#160`(440.0, ctor `510`)= 第二个 440.0**（`id_type` 走二次分派）/ **`#59`(12.0)= 十二平均律半音数** / **`#60`(24.0)= 两个八度** / **`#62`(0.178571 = 5/28)= 归一化比率** / **`#56`(500.0, `tid 0xE`)= 混响时间(ms)/频谱宽度** / **`#154`(0.7, `tid 0xC`)= 混响湿度/阻尼** / `#140`(−6.0)/`#141`(−2.0) = dB
5. **★ `type_id 0xC`(12) 的 6 个**（#51, #76, #150, #152, #153, #154）⟹ 可能是「效果器参数」（#152/#153/#154 连续 3 个 ⟹ 一组）；**`type_id 0x10`(16) 的 23 个**跨越公开（#82..#87 连续 5 个）与内部（18 个）⟹ 「连续物理量」通用类型
6. **★ 保留槽位 165/166**：**#165**（`0x3928`）`tid 0x12`；**#166**（`0x3980`）`tid 0` + default `0.0` ⟹ **★ 「空标识」`0xa6` 的「零值占位」设计**（读取器走 `default` 分支返回 `0.0f + false`）

### 设计意图（反推）
- **「用户参数」与「乐器数据」分离**：102 公开参数面向 GUI/自动化/`.ptq` 预设；62 内部参数（乐器物理模型）由乐器包提供，引擎直接读写 ⟹ 解释 `FUN_1405edb00` 的数百个硬编码分支（零查表开销）
- **内部参数全部 `flags='?'`** ⟹ 物理量（频率/阻尼/时间）线性绝对值，无需对数/dB 映射；**8 个 `'+'` 与 1 个 `'*'` 全部在公开参数中** ⟹ dB/比率是用户概念
- **两个 440.0**：#20（`id_type 28`，ctor `5d0`）vs #160（ctor `510`，二次分派）⟹ 「A4 参考」vs「调音基准」，或同一参数在不同乐器/效果链实例
- **`type_id 0x10` 跨公开/内部** ⟹ `type_id` 是「数据类型」而非「可见性」；可见性由 `id_type` 映射决定
- **#166 零值占位** ⟹ 无需特殊分支处理「未设置」

### 仍未还原
- 描述 #72（`0x1930`）初始化路径（`id_type 127` 引用但 `FUN_1402f44c0` 未初始化，需搜写 `this+0x1930` 的代码）
- 描述 #160（`0x3770`）的 `id_type`；内部参数段 `88..137` 的名称（需反汇编 `FUN_140840490`/`8e0` 参数）
- 29 处寄存器传递的 `type_id`；88 B 描述 `+0x28..+0x57`（48 B）
- `FUN_1405edb00` 完整字段偏移表（8,244 B）与内部参数段的映射
- `type_id` 枚举语义；7 个名称构造器签名；参数对象 vtable 完整结构
- 160 B 元素表完整布局；41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十七轮（2026-04）

**主题**：三层跳转表完全解码 —— `id_type` × 上下文 ID 二维寻址、内部参数段的乐器索引结构

### 核心成果
1. **★★ L1 跳转表寻址公式【确证】**：
   - `lea r11, [rip - 0x5ebbcb]` ⟹ **`r11 = 0x140000000`（image base）**
   - `cmp eax, 0x141` ⟹ **`id_type ∈ [1, 322]`**
   - **`target = 0x140000000 + int32(偏移表[索引表[id_type-1] × 4])`**
   - **★ 偏移表存相对 image base 的 int32 偏移，非相对表自身**（MSVC `switch` 编译模式，`r11` 作基址复用）
   - 索引表 `0x1405eca6c`（**322 B**，值域 `0..142`，**143 个不同值**）↔ 偏移表 `0x1405ec830`（**143×int32 = 572 B**）⟹ **两表互相 100% 覆盖**
   - **索引值分布**：**142×127**（L3 入口 `0x1405ec55a`）/ **4×27**（`+0x18`）/ **5×11**（#12）/ **137×7**（#164）/ **6×6**（#0）/ 3×2（#2）/ 55×2（#46）/ 86×2（#65）/ 115×2（#1）/ 117×2（#6）/ 141×2（#4）
2. **★★ 27 个 `id_type` 返回 `参数表+0x18`**（§3.55 完全遗漏）：`[5,16,73..78,100,101,128,129,132,142,144,252,260,269,270,272,273,276,281,282,305,314,322]` ⟹ **头部字段，非 88 B 描述** ⟹ 「无参数」
   - **6 个返回描述 #0**：`[19,32,92,93,108,131]`；**2 个返回描述 #2**：`[4,321]`
   - **新增直接映射**：**#148 ← 145** / **#149 ← 256** / **#2 ← 4,321** / **#0 ← 19,32,92,93,108,131**
   - **★ 16/16 交叉验证通过** ⟹ §3.55 的 105 个映射全部正确
   - 直接解析 **142 个 `id_type` → 95 个描述**；条件分支 **180 个**（48 个 target）
3. **★★ `id_type` 成对机制：直接型 vs 条件型** —— 每个描述有两个 `id_type`（如 `24/25→#17`、`33/34→#24`、`318/308,311..313,315..317→#164`）
   - **条件型统一模板**：`movzx ecx,[r9+4]`（★ 标识`[+4]` = 上下文 ID）/ `[+4]==285` ⟹ **`je 0x1405ec616`（描述 #7）** / `[+4]==286` ⟹ 该 `id_type` 专属描述 / 其他 ⟹ **`jne 0x1405ec1c9`（L2）**
4. **★★★ L2 二维跳转表【新发现】**（入口 `0x1405ec1c9`）：
   - `cmp r10w, 0xc` ⟹ **`id_type ∈ [150,162]`（13 个）** × `cmp eax, 0x58` ⟹ **`[+4] ∈ [163,251]`（89 个）** ⟹ **13 × 89 = 1,157 组合**
   - **偏移表 2 `0x1405ecbb0`（55×int32 = 220 B）** + **索引表 2 `0x1405ecc8c`（89 B**，值域 `0..54`，55 个不同值）⟹ **两表互相 100% 覆盖**
   - **★ `[+4]` → 描述映射**：
     - **段 A `[+4]=163..199`**：`166(0xA6)→#0` ★★★ / **`167..186→#88..#104`（连续 20 个）** / `165→#148` / `170→#149` / `171→#3` / `187→#91` / `188→#100` / `189,197→#0` / `190→#105` / `191→#106` / `192→#93` / `193→#105` / `194→#107` / `195→#108` / `196→#109` / `198,199→#2`
     - **段 B `[+4]=200..226`**：`200→#110`(1.0) / `201→#111` / `202,203,204→#112` / `205→#113`(1.0) / `206→#115` / `207→#114` / `208→#116`(1.0) / `210→#117`(10.0) / `211→#118` / `212→#119` / `214..226→#120..#132`（含 `#124`=200.0 Hz / `#130`=300.0 Hz / `#131`=2400.0 Hz）
     - **段 C `[+4]=227..251`（★ 5 槽位循环 ×5）**：`227,232,237,242,247→#133` / `228,233,238,243,248→#137` / `229,234,239,244,249→#135` / `230,235,240,245,250→#138` / `231,236,241,246,251→+0x18`
   - **L2 涉及 54 个描述**：`[0,2,3,88..133,135,137,138,148,149]`
5. **★★★ 内部参数段的「乐器 ID 索引」结构 —— §3.56 推断完全确证**：
   - 内部参数段 `88..137`（50 个）**经由 L2 二维表寻址**（§3.56「无 `id_type`」的判断在此推翻）
   - **`[+4]=167..186` ⟹ #88..#104**；`[+4]=190..226` ⟹ #105..#132；`[+4]=227..251` ⟹ #133/#135/#137/#138
   - 物理量纲：`[+4]=174→#92`(**-24.0 dB**) / `179→#97`(**0.1 阻尼**) / `194,195→#107,#108`(**-60.0 dB 噪声门限**) / `200,205,208,221→#110,#113,#116,#127`(**1.0 归一化基准**) / `218→#124`(**200.0 Hz**) / `224→#130`(**300.0 Hz**) / `225→#131`(**2400.0 Hz**)
   - **⟹ 每个上下文（乐器 ID）有自己的物理参数组** ⟹ 89 个上下文 × 一组物理参数 ⟹ **乐器库** ⟹ `.ptq` 乐器包提供
6. **★ 三重兜底角色**：
   | 返回 | 地址 | 触发 | 数量 | 语义 |
   |---|---|---|---|---|
   | **`+0x18`** | `0x1405ec825` | 27 个 `id_type` + 10 个 `[+4]` | 37 | **「无参数」**（头部字段） |
   | **描述 #0**（`0x70`） | `0x1405ec82a` | 6 个 `id_type` + `[+4]∈{166,189,197}` | 9 | **「默认参数」** |
   | **描述 #7**（`0x2D8`） | `0x1405ec616` | **`[+4]==285`** | **167** | **「主上下文的通用参数」** |
   | **描述 #65**（`0x16C8`） | `0x1405ec225` | `[+4]==286` 且 `id_type==117` | 1 | 特殊共享出口 |
   | **NULL** | `0x1405ec67a` | `xor eax,eax; ret` | — | **失败** |
   - **★ ★ `0xA6`(166) = 空上下文 ⟹ 描述 #0** ⟹ **§3.52「空标识」语义完全确证**（`FUN_1405eb790` 写 `0xa6` 作为默认 `[+4]`）
7. **★ 描述 #160 的 `id_type`（§3.56 遗留问题解决）**：`id_type 304/306/307` ⟹ `[+4]=285` ⟹ **#160**（`0x3770`，**440.0**）；`[+4]=286` ⟹ **#161**（`0x37C8`）/ **#162**（`0x3820`）/ **#163**（`0x3878`）
   - **⟹ #160 是「基准」，三个 `id_type` 在主上下文共用；#161/#162/#163 是上下文 286 的三个变体**
   - **与 #20（`0x750`，440.0，`id_type 28`）区别**：#20 = 直接型 ⟹ 全局 A4 标准音高（用户可调）；#160 = 条件型 ⟹ 上下文相关基准频率
8. **★ 其他条件型**：`301`⟹#152/#153/#154（`type_id 0xC`）/ `280`⟹#155(`[+4]=299`)/#157(`[+4]=300`) / `308,311,312,313,315,316,317`⟹#164 / `310`⟹#167 / `279`⟹仅 NULL

### 方法教训（★ 重要）
- **★ MSVC `switch` 偏移表可能相对 image base 而非表自身** —— 必须从序言的 `lea r11,[rip+X]` 确定基址寄存器
- **★ 跳转表可能多层嵌套** —— L1 未命中的分支可能进入 L2（`0x1405ec1c9`），需沿 `jmp` 追踪
- **★ `cmp r10w, 0xc` / `add eax, 0xffffff5d; cmp eax, 0x58` 是二维表的标准模式** —— 两个独立范围检查 = 二维索引
- **★ 条件型 case 的 fallback target（`0x1405ec616`）被大量共享** —— 统计可达集合可识别「通用描述」

### 设计意图（反推）
- **三层跳转表 + 二维寻址的权衡**：L1（322 项）快速路径 / L2（13×89=1,157）乐器特定参数矩阵 / L3（硬编码）少数特例；**`id_type` 空间保持紧凑（322）** ⟹ 笛卡尔积用二维表压缩 ⟹ **「参数 ID」与「上下文 ID」解耦** ⟹ 新增乐器无需新增 `id_type`
- **直接型 vs 条件型**：同一参数两种访问语义 —— 直接型跳过上下文检查（性能优化，内部代码）；条件型按上下文解析（GUI/自动化/多乐器）；条件型在 `[+4]=285` 返回 #7 ⟹ 「主上下文的通用参数」⟹ 减少描述数量
- **`[+4]=166` 映射到 #0 而非 NULL**：「空上下文」需要「默认参数」而非「无参数」，避免调用方处理 NULL；三级兜底 `+0x18`（无）/#0（默认）/#7（主上下文通用）
- **段 C 的 5 槽位循环**：周期性结构，可能是 5 个声部/通道/效果实例，第 5 槽是预留空槽；描述 #134/#136 未被映射（历史废弃？）
- **`[+4]` 范围 `[163,251]`**：285/286 主上下文 + 89 个乐器上下文（`0xA6`=166 保留为空）；167..251 ⟹ 85 个真实上下文 ⟹ 乐器库容量

### 仍未还原
- 描述 #134/#136 的访问路径（L2 中缺）；描述 #5/#61/#168 无任何路径（**真·空槽确认**）
- 描述 #152..#157/#160..#163/#165/#166 的 L2 路径（仅走 L1/L3）
- 头部字段 `+0x18` 的语义；描述 #72（`0x1930`）初始化路径（`id_type 127` 引用但 `FUN_1402f44c0` 未初始化）
- `[+2]`（标识第二字段）语义；89 个上下文 ID 与乐器库的对应
- `FUN_1405edb00` 完整字段偏移表（8,244 B）；88 B 描述 `+0x28..+0x57`（48 B）
- `type_id` 枚举语义；7 个名称构造器签名；160 B 元素表完整布局；参数对象 vtable 完整结构
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十八轮（2026-04）

**主题**：88 B 描述完整字段布局与描述 #72 的「标量属性」初始化路径 —— 48 B 参数对象的 min/max 动态推导

### 核心成果
1. **★★ 88 B 描述完整字段布局【双重确证】**（`FUN_1405d5c40` 复位 991 条写入 + `FUN_1402f43b0` 写入）：
   | 偏移 | 大小 | 复位 | 写入 | 语义 |
   |---|---|---|---|---|
   | **`+0x00`** | int32 | 0 | `ebp` | **★ type_id** |
   | **`+0x08`** | void* | 0 | `rax` | **★ 名称描述符** |
   | **`+0x10`** | void* | 0 | `rax` | **★ 参数对象** |
   | **`+0x18`** | int32 | 0 | **`2`** | **★ 固定值 2** |
   | **`+0x1C`** | **float** | — | `vecA[0]` | **★ default = `vecA[0]`** |
   | **`+0x20`** | uint8 | 0 | `sete al` | **★ flag = `(type_id == 0)`** |
   | **`+0x28`/`+0x30`** | void*×2 | 0/**2** | `FUN_14024d410` | **★ `vector<float>`**（`sar rcx,2`） |
   | **`+0x38`** | void* | **`1`** | — | **★ 计数/标志** |
   | **`+0x40`/`+0x48`/`+0x50`** | void*×3 | 0 | `FUN_1402262e0` | **★ `vector<32 B>`**（`sar r8,5`） |
   - **★ 修正 §3.49/§3.53/§3.56**：`+0x18`=2 ✓ / `+0x1C`=default ✓ / `+0x20`=flag ✓（**flag = `(type_id==0)`** ⟹ §3.53 推断正确）/ **`+0x28..+0x57`（48 B）部分解决**
2. **★★★ 描述 #72（`0x1930`）初始化路径 —— §3.56「未初始化」结论推翻**：
   - `FUN_1405e6c20` @ `0x1405e7f80..0x1405e7fce`：`operator new(12)` / **`lea rdx,[rbp+0x60]`（★ 源 12 B 标识）** / `memmove` / **`lea rcx,[rsi+0x1930]`** / `xor edx,edx`（type_id=0）/ **`call 0x1402f43b0`**
   - **`FUN_1402f43b0`（375 B）签名**：`(desc_t* rbx, int type_id ebp, vec_12B_t* r15/r8, void* ctx rdi/r9)`
   - 语义：`vecA.assign(r15)` / `vecB.assign_from(rdi)` / **断言 `vecA.size() >= 1`**（**`__FILE__` = `ptq\eng\scalar_properties.cc`**，行 0x44）/ `rax = FUN_1408403a0(r15)` / `default = vecA[0]` / **`+0x08 == +0x10`（同一指针）** / `p18 = 2` / `flag = (type_id == 0)`
   - **★ 6 项特殊性**：唯一由 `FUN_1402f43b0` 初始化 / 源文件 `scalar_properties.cc` / 携带 12 B 标识 / default 来自 vector / `+0x08==+0x10` / `id_type 127`（直接型）
   - **★ 教训**：**不能假设单一初始化函数** ⟹ §3.56 提取器要求「`lea rcx,[rsi+off]` 紧跟 `call 0x1402f44c0`」⟹ 漏掉 #72
3. **★★★ 48 B 参数对象真实布局 —— §3.54 结论推翻**：
   - `FUN_1408403a0`（231 B）：`operator new(48)` / `mov byte [rax+8],0` / **`lea rax,[rip-0x7b3ad7]; mov [rbx],rax`**（**★ `+0x00` = vtable @ `0x14008D0F8`**）/ `+0x10..+0x20` vector 拷贝 / **min/max 循环**
   - | 偏移 | 语义 |
     |---|---|
     | **`+0x00`** | **★ vtable 指针 @ `0x14008D0F8`** |
     | **`+0x08`** | flag（初始 0） |
     | **`+0x10`/`+0x18`/`+0x20`** | **`std::vector`**（拷贝自 12 B 标识） |
     | **`+0x28`** | **★ min**（`minss` 遍历） |
     | **`+0x2C`** | **★ max**（`maxss` 遍历） |
   - **★ 推翻 §3.54**：「`+0x00` max / `+0x08` min / `+0x10` 字段 / `+0x20` value」⟹ **错**（把 vtable 指针误判为 max）
   - **★ min/max 动态推导**：非硬编码 ⟹ 从 vector 单趟遍历（`minss`/`maxss`）⟹ **参数范围由「标识携带的值域」决定**
4. **★ 名称构造器共 8 个**（§3.56 记 7 个）：`140840490`/`8e0`/`5d0`/`510`/`7b0`/`760`/`970` + **`1408403a0`（#72 专用，48 B 参数对象构造器）**
5. **★ `FUN_1405d5c40`（描述数组复位，8,293 B）**：覆盖描述索引 **1..90**（89 个）；`+0x30` 写 **`2`**、`+0x38` 写 **`1`**（非零），其余 9 字段写 0
   - **★ 矛盾**：`+0x30` 是 `vector<float>` end ⟹ 复位为 `2` 不合理 ⟹ **推断 `rcx` 基址不是描述数组**（可能是副本或另一张同 88 B 步长的表）

### 方法教训（★ 重要）
- **★ 不能假设单一初始化函数** —— 提取「`lea rcx,[rsi+off]` + `call FUN_X`」会漏掉用其他构造函数的槽位；应扫描所有 `lea rcx,[rsi+off]` + 任意 `call`
- **★ `.pdata` 链式展开是必需的** —— `FUN_1405d5c40` 实际 8,293 B（`.pdata` 首条目更小）
- **★ `sar rcx, N` 是元素大小的直接证据** —— `sar rcx,2` ⟹ 4 B 元素；`sar r8,5` ⟹ 32 B 元素
- **★ vtable 地址从 `lea rax,[rip+X]` 计算** —— 需用「下一条指令地址」而非当前地址
- **★ `sete al` + `test ebp,ebp` 是布尔标志写入的标准模式** —— `flag = (type_id == 0)`

### 设计意图（反推）
- **描述 #72 独立初始化函数与源文件**：`ptq\eng\scalar_properties.cc`（「标量属性」）与 `param_ref.cc`（参数引用）职责分离；#72 携带 12 B 标识 vector（6×`uint16`：`[+0]` id_type / `[+2]` / `[+4]` 上下文 / `[+6]` / `[+8]`）⟹ 「由标识推导的属性」⟹ 无需独立参数定义
- **min/max 从 vector 动态推导**：同一参数在不同上下文可有不同范围（自适应），避免硬编码 169 组 min/max；`minss`/`maxss` 单趟 O(n) 同时求 min 与 max
- **`+0x08` 与 `+0x10` 合一（#72）**：48 B 对象同时承担「名称描述符」与「参数对象」，持有 vtable + vector + min/max
- **`flag = (type_id == 0)`**：`type_id==0` = 默认/未分类 ⟹ flag=1 ⟹ 读取器走 `default` 分支返回 `0.0f + false` ⟹ 「零值占位」，与描述 #166（`0xa6` 空标识）呼应

### 仍未还原
- 描述 91..168 的复位函数；`FUN_1405d5c40` 基址语义（`+0x30` 写 2 与 `vector<float>` end 矛盾）
- 头部字段 `+0x18` 语义；描述 #134/#136 访问路径；`[+2]` 语义
- 89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）
- 8 个名称构造器完整签名；**vtable `0x14008D0F8` 的虚函数表内容**
- `+0x38` 语义（复位值 1）；`+0x40..+0x50` 的 32 B 元素结构
- `type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点
- 5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第五十九轮（2026-04）

**主题**：48 B 参数对象 vtable 完全解析 —— 6 个虚函数、最近邻编码与线性量化、`+0x18` 五值枚举

### 核心成果
1. **★ vtable 地址修正**：`lea rax,[rip-0x7b3ad7]` @ `0x1408403c8`（字节 `48 8d 05 29 c5 84 ff`，7 B）⟹ next = `0x1408403cf` ⟹ **target = `0x14008C8F8`**（§3.58 误算为 `0x14008D0F8`，差 `0x800`；该处实为浮点常量表 `-2.0`/`2.0`/`4.0`/`127.0`/`0.7071`）
2. **★★ 6 个虚函数完全解析**（vtable @ `0x14008C8F8`，48 B）：
   | 索引 | 偏移 | 地址 | 大小 | 语义 |
   |---|---|---|---|---|
   | **[0]** | `+0x00` | `0x140840A20` | **6 B** | `movss xmm0,[rcx+0x2c]; ret` ⟹ **★ max()** |
   | **[1]** | `+0x08` | `0x140840A70` | **6 B** | `movss xmm0,[rcx+0x28]; ret` ⟹ **★ min()** |
   | **[2]** | `+0x10` | `FUN_140840240` | 66 B | **★ 析构**（析构 vector + 重置 vtable + `delete(48)`）⟹ 基类 vtable `0x14008C6EF` |
   | **[3]** | `+0x18` | `FUN_140840ED0` | 125 B | **★ 往返校验** `decode(encode(v)) == v` |
   | **[4]** | `+0x20` | `0x140841940` | ~100 B | **★ 编码：值 → 索引（最近邻）** |
   | **[5]** | `+0x28` | `FUN_140841440` | 153 B | **★ 量化：归一化 → 索引** |
   - **相邻访问器**：`0x140840A30` = `movss xmm0,[rcx+0x14]; ret` / `0x140840A80` = `movss xmm0,[rcx+0x10]; ret` ⟹ 同代码块内多类访问器
3. **★★ 编码算法 = `argmin_i |vec[i] - v|`**（`0x140841940`）：`movdqa xmm2,[rip-0x829397]`（**绝对值掩码**）/ `movss xmm1,[r11+r9*4]` / `movss xmm0,[r11+r10*4]` / `subss xmm1,xmm3` / `subss xmm0,xmm3` / **`andps xmm1,xmm2`** / **`andps xmm0,xmm2`** ⟹ O(n) 单趟双指针比较 ⟹ **保证写入值落在候选集内（值域闭合）**
4. **★★ 量化公式 = `idx = (n-1) × clamp(x, 0, 1)`**（`FUN_140841440`）：`comiss xmm2,xmm1; ja`（x<0 跳过）/ `movss xmm2,[rip-0x82a47e]`（1.0）/ **`minss xmm2,xmm1`**（clamp）/ `sub rbx,rdi; sar rbx,2`（n）/ **`lea rcx,[rbx-1]`** / `cvtsi2ss xmm0,rcx` / **`mulss xmm0,xmm2`** / `cvtps2pd`
5. **★★ 48 B 参数对象 = 「枚举/离散选择器」**：`+0x00` vtable / `+0x08` flag / **`+0x10..+0x20` 候选值 vector** / **`+0x28` min** / **`+0x2C` max**
   - **语义闭环**：vector = 候选值列表（离散值域）/ min·max = 候选值极值 / 描述 `+0x1C` default = `vecA[0]` / **写入路径** `value → argmin|vec[i]-v|`（精确）/ **GUI 路径** `normalized → (n-1)×clamp`（滑块）/ **校验** `decode(encode(v)) == v`
6. **★★ 描述 `+0x18` 的五值枚举 —— §3.49「初值 2，被覆写」确证**（`FUN_1405e6c20`，60 个已提取；`r14d = 0` @ `0x1405e6d41 xor r14d,r14d`）：
   | `+0x18` | 数量 | 描述 |
   |---|---|---|
   | **0** | **26** | `[6,9,10,11,13,16,21,23,29,55,56,60,63,67,68,69,70,117,133,134,140,141,144,146,147,160]` |
   | **1** | **21** | `[7,17,18,20,35,36,75,78,81,121,124,125,128,130,131,135,136,155,159,161,162]` |
   | **2** | **5** | `[8,157,164,165,167]` |
   | **3** | **6** | `[66,77,152,153,154,158]` |
   | **4** | **2** | `[65,156]` |
   - **★ 与 `type_id` 联合分布**：**`0x12`⟹2**（#8,#164,#165，唯一）/ **`0xC`⟹3**（#152,#153,#154）/ **`0xD`⟹3**（#158）/ **`0xA`⟹1**（#81）/ **`0xE`⟹0**（#56）/ **`0xF`⟹{0,1}** / **`0`⟹{0,1,2,4}**（不唯一）/ 寄存器×39
   - **⟹ `+0x18` 与 `type_id` 部分相关但不一一对应** ⟹ 两个独立维度；推断 `+0x18` = 值类型（0=? / 1=float? / 2=int? / 3=bool? / 4=?）
7. **★★ 自我纠正 §3.58**：
   - §3.54 的「`+0x00` max / `+0x08` min」**✓ 完全正确**（vtable[0] 读 `+0x2C` = max；vtable[1] 读 `+0x28` = min）
   - **§3.58 的「★ 推翻 §3.54：把 vtable 指针误判为 max」是错的**
   - **真正需修正的只有**：`+0x10`（析构，非「字段」）与 `+0x20`（编码，非「value」）
   - **★ 教训**：推翻旧结论前必须先核验旧结论的证据链

### 方法教训（★ 重要）
- **★ `lea rax,[rip+X]` 的目标 = 下一条指令地址 ± X** —— 指令长度必须从原始字节确认（`48 8d 05 ...` = 7 B），否则地址算错
- **★ 6 B 极简访问器（`movss xmm0,[rcx+off]; ret`）不在 `.pdata` 中** —— 需直接线性反汇编
- **★ `andps xmm, [绝对值掩码]` 是取绝对值的标准模式** —— 配合 `subss` ⟹ 距离计算
- **★ `minss`/`maxss` + `cvtsi2ss` + `mulss` 是量化的标准模式** —— `idx = (n-1) × clamp(x,0,1)`
- **★ 推翻旧结论前必须核验旧结论的证据链** —— §3.58 误判 §3.54

### 设计意图（反推）
- **最近邻 vs 线性量化**：候选值可能非均匀分布，线性量化会选中错误候选；最近邻保证写入值落在候选集内（值域闭合）；**两条路径分离** ⟹ `vtable[4]`（内部写入，精确）vs `vtable[5]`（GUI 滑块，连续）⟹ GUI 连续性与内部值离散性解耦
- **往返校验**：`decode(encode(v)) == v` 断言量化可逆，保证「写入后读回」不丢精度；遍历整个 vector 一次验证所有候选值；**★ 推断 `FUN_140841440` 的 `(n-1)×clamp` 并非 `vtable[4]` 的逆** ⟹ 需追踪后半段
- **min/max 用 6 B 极简访问器**：热路径（GUI 每帧读取）⟹ 无栈帧、零开销；编译器为同代码块内多个类生成连续访问器 ⟹ 多 vtable 共享代码块；虚调用开销 = 间接跳转 + 2 条指令
- **`+0x18` 五值枚举**：§3.49「初值 2，被覆写」⟹ 2 只是默认值；五值 {0..4} = 参数子类型，与 `type_id`（参数类别）正交；**`type_id` = 类别 / `+0x18` = 值类型 / `flag` = `(type_id==0)` 三个独立维度**

### 仍未还原
- 描述 `+0x18` 枚举完整语义（0..4）；104 个描述的 `+0x18`（本轮仅 60 个）
- `FUN_140841440` 后半段（`(n-1)×clamp` 后如何得 `vec[idx]`）；`0x140841940` 完整算法（双指针终止条件与返回值）
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- 描述 91..168 复位函数；`FUN_1405d5c40` 基址语义；头部字段 `+0x18` 语义
- 描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应
- `FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名
- `type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点
- 5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十轮（2026-04）

**主题**：`FUN_1402f44c0` 描述构造器完全解析 —— `flag` 三值语义、`+0x18` 默认值 2、编码/解码精确互逆

### 核心成果
1. **★★★ `FUN_1402f44c0`（`0x1402f44c0..0x1402f4527`，103 B）= 88 B 描述构造器**
   - 签名：`(desc_t* rcx, int type_id edx, float default xmm2, void* obj r9, char flags [rsp+0x50])`
   - 写入 6 字段：`+0x00`=type_id / `+0x08`=r9 / **`+0x10`=r9（同一指针）** / **`+0x18`=2（硬编码默认）** / `+0x1C`=default / `+0x20`=flag
2. **★★ `flag`（`+0x20`）三值语义 —— §3.53 确证、§3.58 修正**：
   | `flags` | 编码 | `+0x20` | 语义 | 数量 |
   |---|---|---|---|---|
   | **`'+'`** | `0x2B` | **0** | **dB 加法映射** | **8** |
   | **`'*'`** | `0x2A` | **1** | **比率乘法映射** | **1**（#51） |
   | **`'?'`** | `0x3F` | **`(type_id == 0)`** | **绝对值 / 默认** | **155** |
   | `0` | — | — | **断言失败**（行 0x37=55） | 0 |
   - **★ 修正 §3.58**：「`flag = (type_id == 0)`」**只对 `'?'`（155 个）成立** ⟹ `'+'`⟹0 / `'*'`⟹1
   - **与 §3.53「读取器按 `flag` 三型分派」完全对应** ✓
3. **★★ 修正 §3.58「`+0x08 == +0x10` 仅 #72」**：`FUN_1402f44c0` 对**所有 164 个描述**都写 `mov [rcx+8],r9` 与 `mov [rcx+0x10],r9` ⟹ **同一指针恒成立** ⟹ §3.58 的「#72 特殊性」第 5 项错误
4. **★★ `+0x18` 默认值 = 2 确证**（`mov dword ptr [rcx+0x18], 2`）⟹ §3.49「初值 2，被覆写」✓
   - **完整分布（164 个）**：**0×26** / **1×21** / **2×109**（5 覆写 `[8,157,164,165,167]` + 104 默认）/ **3×6**（`[66,77,152,153,154,158]`）/ **4×2**（`[65,156]`）
   - **⟹ 109 个（66.5%）= 2** ⟹ 「未指定子类型」默认；只有 60 个（36.5%）显式覆写
   - **`type_id` 关联**：`0x12`⟹2 / `0xC`⟹3 / `0xD`⟹3 / `0xA`⟹1 / `0xE`⟹0 / `0xF`⟹{0,1} / `0`⟹{0,1,2,4}
5. **★★★ `vtable[4]` / `vtable[5]` 完整算法 —— 精确互逆**：
   - **`vtable[4] = 0x140841940`（176 B）编码**：`encode(v) = argmin_i |vec[i] - v| / (n - 1)`
     - 第一步：**无分支 `cmovbe` 链最近邻**（`movdqa xmm2,[rip-0x829397]` 掩码 `0x7FFFFFFF`×4 → `subss` + `andps` → `comiss` + `cmovbe rax,r10`）
     - 第二步：**归一化** `cvtdq2ps(best_idx) / cvtsi2ss(n-1)`；n≤1 ⟹ 返回 0.0
   - **`vtable[5] = FUN_140841440`（153 B）解码**：`decode(x) = vec[floor((n-1) × clamp(x, 0, 1) + 0.5)]`
     - clamp：`comiss xmm2,xmm1; ja`（x<0⟹0）/ `movss xmm2,[rip-0x82a47e]`（**`1.0f`**）/ `minss xmm2,xmm1`
     - 量化：`mulss xmm0,xmm2`（(n-1)×clamp）/ `cvtps2pd` / **`addsd xmm0,[rip-0x8227cc]`（`0.5`）**/ **`call 0x14143bbf0`**（floor）/ `cvttsd2si`
     - 边界：`test eax,eax; js` / `cmp eax,ebx; jge` ⟹ 断言失败（行 0x16A=362）
   - **★ 精确互逆**：`decode(encode(v))` = `vec[floor(best_idx + 0.5)]` = `vec[best_idx]` = 最近邻候选值 ⟹ **`decode(encode(v)) == v` 当且仅当 `v` 是候选值** ⟹ `vtable[3]` 校验遍历 vector（每个都是候选值）⟹ **必然通过** ✓
   - **★ §3.59 的「`(n-1)×clamp` 并非 `vtable[4]` 的逆」推断错误** ⟹ 实际精确互逆
6. **★ 常量确证**（地址 = `next_ip - disp`，`movss`/`addsd`/`movdqa` 均 8 B）：
   | 常量 | 地址 | 值 |
   |---|---|---|
   | **clamp 上界** | `0x140016FDC` | **`1.0f`**（`00 00 80 3f`） |
   | **舍入偏移** | `0x14001ECD8` | **`0.5`**（double） |
   | **绝对值掩码** | `0x1400185D0` | **`0x7FFFFFFF` ×4** |
7. **★ 模块归属**：`FUN_140841440` ⟹ **`com\eng\param_interpolators.cc`**（行 362）⟹ **与 `FUN_140841650`（§3.53，行 121）同属参数插值器模块** ⟹ vtable[5] 是插值器核心
8. **★ `FUN_14143bbf0`（512 B）= MSVC `floor` 运行时**：`cmp dword ptr [rip+0x168961],2`（SSE 版本）/ `jge 0x141460c30`（快速路径）/ `movabs rcx,0x7fffffffffffffff`

### 方法教训（★ 重要）
- **★ 常量地址 = `next_ip - disp`，指令长度从原始字节确认** —— `movss`/`addsd`/`movdqa [rip+d]` 均为 8 B
- **★ `cmovbe` 链是无分支最近邻搜索的标准模式** —— `subss` + `andps`（绝对值）+ `comiss` + `cmovbe`
- **★ `floor(x + 0.5)` 是无分支四舍五入** —— `addsd 0.5` + `call floor`
- **★ `flag` 三值需从构造器的分支链完整提取** —— 不能只看 `sete al` 路径

### 设计意图（反推）
- **`flag` 三值**：dB 加法（`'+'`⟹0，`value=10^(x/20)`）/ 比率乘法（`'*'`⟹1，`value=x×base`）/ 绝对值（`'?'`⟹`(type_id==0)`）；`flag` 编码「归一化值 → 实际值」的映射类型 ⟹ §3.53 三型分派；`flag=(type_id==0)` 作为绝对值默认值 ⟹ 未分类参数走绝对值
- **`+0x08 == +0x10`**：`r9` 是 48 B 参数对象（vtable + 候选值 vector + min/max），**同一对象同时充当名称描述符** ⟹ 名称从对象推导（自描述）⟹ 内存优化
- **`+0x18` 默认 2**：109 个（66.5%）保持默认 ⟹ 「未指定子类型」⟹ 只需 60 处覆写 ⟹ 减少初始化代码
- **编码「最近邻 + 归一化」两步**：第一步保证值落在候选集内（值域闭合），第二步 `/ (n-1)` 归一化到 `[0,1]` ⟹ **参数系统内部存储归一化值** ⟹ GUI/自动化/预设统一格式 ⟹ 解释 §3.53 的归一化与 §3.54 的 160 B 元素表
- **`floor(x+0.5)` 而非 `round`**：无分支四舍五入，避免银行家舍入；2 条指令；边界断言 `0<=idx<n` 防越界

### 仍未还原
- `+0x18` 枚举 0..4 确切语义；描述 91..168 复位函数；`FUN_1405d5c40` 基址语义
- 头部字段 `+0x18` 语义；描述 #134/#136 访问路径；`[+2]` 语义
- 89 个上下文 ID 与乐器库对应；`FUN_1405edb00` 完整字段偏移表（8,244 B）
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点
- 5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十一轮（2026-04）

**主题**：`FUN_1405d5c40` 清零语义与 88 B 描述布局修正 —— 空 vector 哨兵、头部与描述同构、`FUN_1405f1a90` 单例创建序列

### 核心成果
1. **★★ `FUN_1405d5c40` 的 `+0x30 = 2` / `+0x38 = 1` 是「空 vector 哨兵」—— §3.58 的矛盾完全解决**
   - `begin = +0x28 = 0` / `end = +0x30 = 2` ⟹ **`count = (2 - 0) >> 2 = 0`** ⟹ **空 vector**
   - 同理 `+0x38 = 1` ⟹ `(1-0)>>2 = 0`
   - **⟹ 两个哨兵值 2 与 1 都使 `>> 2` 后为 0** ⟹ 避免 `end < begin` 的未定义行为
   - **★ 修正 §3.58「`+0x30`/`+0x38` 复位值 2/1 是计数或版本」** ⟹ 实为空 vector 哨兵
2. **★★ 88 B 描述布局重大修正**（`FUN_1405d5c40` 对描述 #0 @ `+0x70` 的写入）
   | 偏移 | 大小 | 复位值 | 语义 | §3.58 记述 | 修正 |
   |---|---|---|---|---|---|
   | `+0x00` | **4** | 0 | **type_id** | int32 | ✓ 4 B |
   | `+0x08` / `+0x10` | 8 | 0 | 名称 / 参数对象（同一指针） | void* | ✓ |
   | **`+0x18`** | **8** | **2** | 低 4 B 被写 dword | int32 = 2 | **★ 8 B** |
   | `+0x1C` | 4 | — | default（float） | float | ✓ |
   | **`+0x20`** | **1** | **1** | flag | uint8 | **✓ 复位值 1（非 0）** |
   | `+0x28`/`+0x30`/`+0x38` | 8 | 0 | **`vector<float>`** begin/end/cap | begin/end/计数 | **★ cap** |
   | `+0x40`/`+0x48`/`+0x50` | 8 | 0 | **`vector<32 B>`** begin/end/cap | ✓ | ✓ |
   | **合计** | **88** | | **4+4+8+8+8+4+1+7+48 = 88** ✓ | | |
   - **★ 关键修正**：① `+0x18` 是 **8 B（qword）**（`FUN_1402f44c0` 与 `FUN_1405e6c20` 都只写低 4 B ⟹ 高 4 B 未用 ⟹ int32 + 4 B 填充）；② `+0x20` **复位值 = 1**（§3.58 记 0 错）；③ `+0x38` 是 **`vector<float>` cap**（§3.58 记「计数/标志」错）；④ **描述的 vector 全部清零** ⟹ **头部的 `+0x30`/`+0x38` 才用哨兵 2/1**
3. **★★ 头部 112 B 与描述 88 B 字段模式完全相同** ⟹ **头部 = 「第 -1 个描述」**
   - 差异：`+0x00` 头部 8 B / 描述 4 B；`+0x18` 头部 4 B = 0 / 描述 8 B = 2；`+0x20` 头部 8 B = 0 / 描述 1 B = 1；`+0x30` 头部 8 B = **2（哨兵）** / 描述 0；`+0x38` 头部 1 B = **1（哨兵）** / 描述 0；头部另有 `+0x58`/`+0x60`/`+0x68`（24 B）尾部扩展
   - **⟹ 头部 = 描述（88 B）+ 24 B 扩展** ⟹ 头部也含两个 vector ⟹ 统一代码路径
4. **★ 头部 `+0x18` 的语义 —— §3.57 遗留**：`FUN_1405d5c40` 写 `mov dword ptr [rcx+0x18], edi` = **0** ⟹ **4 B，初始化为 0**；**27 个 `id_type` + 10 个 `[+4]` 返回 `lea rax,[r8+0x18]`** ⟹ 返回头部 `+0x18` 的**地址**（与 `0x1405ec82a` 的「描述 #0 @ `+0x70`」是不同兜底）。推断：4 B 整数字段 ⟹ 读取 `*(int*)(table+0x18)` ⟹ 「全局参数计数」或「状态码」⟹ **需追踪读取者**
5. **★★ `FUN_1405f1a90` 单例创建序列完全解析（`0x1405f1a90..0x1405f1b3c`，172 B）**
   - `call 0x1411280d0` → `call 0x141128150` → 读全局 `[rip+0xfef661]` → 已存在则跳过
   - `operator new(0x3AC8)`（**15,048 B**）→ `memset(0, 0x3AC8)`（`0x14146e6f0`）→ **`call 0x1405d5c40`** → 存 `[rip+0xfef61f]` → **`mov dword ptr [rdi+0x3a88], 0`（引用计数 = 0）** → `FUN_1405db680` → **`FUN_1405e6c20`（164 个描述）** → `FUN_1405e6160`
   - **★ `FUN_1405d5c40` 在 `FUN_1405e6c20` 之前** ⟹ 设置的是「未初始化状态」
6. **★ `FUN_1405d5c40` 的覆盖范围**：991 条写入 ⟹ **头部 + 描述 #0..#90**（91 个）；**描述 #91..#168 不在此函数** ⟹ 保持 `memset` 全零 ⟹ `(0-0)>>2 = 0` ⟹ 空 vector ✓ ⟹ **§3.58 的「描述 91..168 的复位函数」不存在**

### 方法教训（★ 重要）
- **★ 「看似荒谬的常量」往往是哨兵** —— `end = 2` / `cap = 1` 使 `(end-begin)>>2 == 0` ⟹ 空 vector ⟹ 而非错误值
- **★ 头部与描述字段模式相同 ⇒ 头部是「第 -1 个描述」** —— 统一代码路径的常见手法
- **★ 写入序列的偏移必须按 `0x58` 步长归组** —— `rcx+0x70` = 描述 #0 的 `+0x00`，`rcx+0x88` = `+0x18`，`rcx+0x90` = `+0x20`
- **★ 先 `memset` 再稀疏写哨兵** —— 「批量清零 + 稀疏设置」是初始化效率优化

### 设计意图（反推）
- **哨兵值 2/1 表示空 vector**：全零（`begin=end=cap=0` ⟹ `(0-0)>>2=0`）与哨兵（`begin=0, end=2, cap=1` ⟹ `(2-0)>>2=0`）两种表示等价 ⟹ 哨兵的作用是**区分「未初始化」与「已初始化为空」** ⟹ 头部用哨兵（未初始化标记）/ 描述用全零（`memset` 后）；`end=2` 而非 1 ⟹ 可能是版本号或最小非零容量；另一解释是 MSVC 调试模式的越界检测哨兵
- **头部与描述字段模式相同**：头部 = 「第 -1 个描述」⟹ 统一代码路径 ⟹ `FUN_1405d5c40` 用同一套偏移逻辑；头部含两个 vector（全局参数列表）；`+0x58`/`+0x60`/`+0x68`（24 B）是描述没有的扩展字段（全局状态）
- **先 `memset` 再 `FUN_1405d5c40`**：`memset(0, 0x3AC8)` 快速清零 15,048 B（O(n) 一次）；`FUN_1405d5c40` 只设非零哨兵（`+0x30=2` / `+0x38=1` / `+0x18=2` / `+0x20=1`）⟹ **只需 991 条写入** ⟹ 「批量清零 + 稀疏设置哨兵」

### 仍未还原
- 头部 `+0x18` 确切语义（4 B=0，27 个 `id_type` 返回其地址，需追踪读取者）
- 头部 `+0x58`/`+0x60`/`+0x68`（24 B）语义；头部两个 vector 的内容
- 哨兵值 2/1 确切语义；`+0x18` 枚举 0..4 确切语义
- 描述 #134/#136 访问路径；`[+2]` 语义；89 个上下文 ID 与乐器库对应
- `FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；160 B 元素表完整布局；41 个 `r8` 未解析树节点
- 5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十二轮（2026-04）

**主题**：头部 `+0x18` 语义完全解决 —— 空描述哨兵、`std::vector<160 B>`、三层跳转表精确索引与冷代码分离

### 核心成果
1. **★★★ 头部 `+0x18` = 「空描述」起始地址 —— §3.57 遗留完全解决**
   - `FUN_1405efd30`：`add rcx, 0x18` / `cmp rax, rcx` / `sete al` ⟹ `desc == table + 0x18`
   - **`0x18 + 0x58 == 0x70`** ⟹ 描述 #0 起于 `+0x70` ⟹ **`+0x18..+0x6F` 恰好是一个 88 B 描述** ✓
   - 空描述：`type_id` = 0 / `+0x18`（绝对 `+0x30`）= **2**（与 `FUN_1402f44c0` 默认一致）/ `+0x20`（绝对 `+0x38`）= **1**（与 flag 复位值一致）
   - **★ ★ ★ 修正 §3.61**：「头部 `+0x30`=2 / `+0x38`=1 是空 vector 哨兵」**错** ⟹ 实为**空描述的 `+0x18`/`+0x20`**；「头部 `+0x18` 是 4 B 字段」**错** ⟹ 实为**空描述的 `+0x00`（type_id）**；「头部 `+0x58`/`+0x60`/`+0x68`（24 B）未还原」**解决** ⟹ 是空描述的 `+0x40`/`+0x48`/`+0x50`（`vector<32 B>`）
   - **修正后对象布局（`0x3AC8` = 15,048 B）**：`+0x00..+0x17` 24 B 前置（`vector<160 B>`）/ `+0x18..+0x6F` 88 B 空描述 / `+0x70..+0x3A87` 169×88 B / `+0x3A88` 8 B 引用计数 / `+0x3A90` 24 B `vector<tree_node>` / `+0x3AA8` 16 B 树 B / `+0x3AB8` 16 B 树 C
   - **对齐验证**：`0x18+0x58=0x70` ✓ / `0x70+169×0x58=0x3A88` ✓ / `0x3A88+8=0x3A90` ✓ / `0x3A90+24=0x3AA8` ✓ / `0x3AA8+16=0x3AB8` ✓ / `0x3AB8+16=0x3AC8` ✓
2. **★★ 头部 `+0x00/+0x08/+0x10` = `std::vector<160 B>`**（`FUN_1405f4310` 的 `0x1405f4355..0x1405f43a5`）
   - `mov r10,[rcx]`（begin）/ `mov rcx,[rcx+8]`（end）/ **`movabs rax, 0x6666666666666667`**（除以 160 的逆元）/ `imul rcx; sar rdx,6`
   - **`lea rax,[r9+r9*4]; shl rax,5` = `r9 × 160`** ✓
   - **`cmp dword ptr [rax], r9d`** ⟹ **元素 `[0]` = `id_type` 自校验**（不等 ⟹ 断言行 1843）
   - **`mov eax, dword ptr [rax+0x98]`** ⟹ **元素 `+0x98` = 类型码**
3. **★★ `FUN_1405f4310` 类型码提取器（315 B）**
   - 第一段：扫 `id[1..5]` 找第一个零 word
   - **路径 A**（`id[zero_pos] < 0x1000`）：`elem = vec[id[zero_pos]]` ⟹ 校验 ⟹ **返回 `elem[0x98]` 原值**
   - **路径 B**（`>= 0x1000`）：`idx = id[zero_pos-1]` ⟹ **特殊映射**：**6 ⟹ 1** / **7 ⟹ 2** / 其他 ⟹ **13**
   - 断言行：`0x1AE`=**430**（越界）/ `0x733`=**1843**（自校验失败）/ `0xD6A`=**3434**（表 NULL）
4. **★★ `FUN_1405ebb10` 描述查找器（118 B）**：`call 0x1405f4310` ×3 ⟹ **类型码 ∈ {1,2,3} ⟹ `call 0x1405ebbc0`**；类型码 ∉ {1,2,3} ⟹ 断言（行 **1868**）；NULL ⟹ 断言（行 **1872**）。**⟹ 永不返回 NULL** ⟹ **「未定义参数」返回空描述 `table+0x18`**
5. **★★ 空描述检测函数**：`FUN_1405efd30` = `type_code==3 ? true : (desc == table+0x18)` ⟹ **「参数是否为空/不存在」**；`FUN_1405f18a0` 额外加 `type_code==2` ⟹ **「参数是否为无操作」**
6. **★ 断言字符串 = `'semitone'`**（`0x1400586F1`）⟹ `FUN_1405f4310`/`FUN_1405ebb10`/`FUN_1405ebb90`/`FUN_1405efd30`/`FUN_1405efed0`/`FUN_1405f1a50`/`FUN_1405f42d0` 全部指向它 ⟹ **不是文件路径，是自定义断言的上下文标签** ⟹ 处理**半音/音高**参数 ⟹ 与 #20 = 440.0 A4 呼应
7. **★★★ `id` 结构完全确证 = 6 × word（12 B）**：`id[0]`=`id_type` / `id[2]`=`[+4]`（上下文/乐器 ID）/ `id[3]`=`[+6]` / `id[4]`=`[+8]` / `id[5]`=`[+10]`。**L3 判据**：`id_type==K` 且 `id[2]==id[3]==id[4]==0`
8. **★★★ 三层跳转表的精确索引**
   - **L1**：`lea eax,[r10-1]; cmp eax,0x141; ja` ⟹ **`id_type ∈ [1, 322]`**（322 入口）；索引表 `0x1405eca6c`（322 B）+ 偏移表 `0x1405ec830`（143×int32）
   - **L2**：`sub r10w,150; cmp r10w,0xc; ja` ⟹ **`id_type ∈ [150,162]`（13 值，范围守卫）**；`add eax,0xffffff5d; cmp eax,0x58; ja` ⟹ **`id[2]-163 ∈ [0,88]`（89 值，唯一索引）**；索引表 `0x1405ecc8c`（89 B）+ 偏移表 `0x1405ecbb0`（55×int32）
   - **★ ★ ★ 重大修正 §3.57**：「L2 二维表（`id_type × [+4]`）」表述**不准确** ⟹ **索引表是一维的** ⟹ `id_type ∈ [150,162]` 只是范围守卫 ⟹ `id[2]-163` 是唯一索引
   - **L3**：`id_type ∈ {6, 51, 52, 118, 119, 120, 121}` 且 `id[2..4]==0`
   - **未找到**：`0x1405ec67a` ⟹ `xor eax,eax; ret` ⟹ NULL
   - **`[+4]==0x11d`（285）** ⟹ `lea rax,[r8+0x2d8]` ⟹ **描述 #7** ⟹ **与 §3.57「描述 #7 = 主上下文通用描述」完全吻合** ✓
   - **`[+4]==0x11e`（286）** ⟹ 各 case 内的第二条件分支
9. **★★ 冷代码分离 —— 2,384 B 无 `.pdata` 覆盖**：`FUN_1405ebbc0..0x1405ebdc0`（512 B 热路径）→ **缺口 `0x1405ebdc0..0x1405ecd30`（2,384 B）** → `FUN_1405ecd30..0x1405ed5d0`（2,208 B）。冷代码区含 L2 入口 / L1+L2 case 体 / L3 兜底 / `0x11d` 路径 / L2 尾部 case / 四个跳转表。**全部在 `.text`** ⟹ MSVC 冷代码分离（PGO）
10. **★★ 描述索引公式 `idx = (offset - 0x70) / 0x58`**
    - **L1 直接返回**：`+0x388`⟹#9 / `+0x3e0`⟹#10 / `+0x438`⟹**#11（48.0）** / `+0x490`⟹#12 / `+0x4e8`⟹#13 / `+0x540`⟹#14 / `+0x598`⟹#15 / `+0x5f0`⟹#16 / `+0x648`⟹#17 / `+0x6a0`⟹#18 / `+0x6f8`⟹#19 / **`+0x750`⟹#20（440.0 A4）✓** / `+0x7a8`⟹#21 / `+0x800`⟹#22 / `+0x858`⟹#23 / `+0x8b0`⟹#24 / `+0x908`⟹#25 / `+0x960`⟹#26 / `+0x9b8`⟹#27 / `+0xa10`⟹#28 / `+0xa68`⟹#29 / `+0xac0`⟹#30 / `+0xb18`⟹#31 / `+0xb70`⟹#32 ⟹ **#9..#32 连续**
    - **L2 直接返回**：`+0x1618`⟹#63 / `+0x16c8`⟹#65 / `+0x1828`⟹#69 / `+0x1880`⟹#70 / `+0x18d8`⟹#71 / **`+0x1930`⟹#72 ✓** / `+0x1988`⟹#73 / `+0x19e0`⟹#74 / `+0x1a38`⟹#75 / `+0x1a90`⟹#76 / `+0x1ae8`⟹#77 / `+0x1b40`⟹#78 / `+0x1b98`⟹#79 / `+0x1bf0`⟹#80 / `+0x1c48`⟹#81 / `+0x1ca0`⟹#82
    - **冷代码尾部**：`+0x178`⟹#3 / `+0x1eb0`⟹#88 / `+0x1f08`⟹#89 / `+0x1f60`⟹#90 / `+0x1fb8`⟹#91 / `+0x2010`⟹#92 / `+0x2068`⟹#93 / `+0x20c0`⟹#94 / `+0x2118`⟹#95 / `+0x2170`⟹#96 / `+0x21c8`⟹#97 / `+0x2220`⟹#98 / `+0x2278`⟹#99 / `+0x22d0`⟹#100 / `+0x2328`⟹#101 / `+0x2380`⟹#102 / `+0x23d8`⟹#103 / `+0x2430`⟹#104 / `+0x2488`⟹#105 / `+0x24e0`⟹#106 / `+0x2538`⟹#107 / `+0x3350`⟹#148 / `+0x33a8`⟹#149 ⟹ **#88..#107 连续** ⟹ **修正 §3.56 的「`[+4]=167..186` ⟹ #88..#104」扩展到 #107**
    - **L3 兜底**：`+0xC78`⟹#35

### 方法教训（★ 重要）
- **★ 「看似是字段地址的返回值」可能是对象指针** —— `lea rax,[r8+0x18]` 返回的是**空描述指针**（`0x18+0x58 == 0x70` ⟹ 与描述 #0 相邻）⟹ 需用 `cmp rax, rcx` 的比较上下文判定
- **★ 除法逆元 `0x6666666666666667` + `sar rdx,6` ⟹ 除以 160** ⟹ `lea rax,[r9+r9*4]; shl rax,5` = `×160` 双重确证元素大小
- **★ 「二维跳转表」需检查索引表实际维度** —— 索引表 89 B 只被 `id[2]-163` 索引 ⟹ `id_type ∈ [150,162]` 是守卫
- **★ `.pdata` 覆盖缺口 = 冷代码分离** —— 2,384 B 缺口含全部 case 体与跳转表 ⟹ MSVC PGO
- **★ 断言字符串可能是「上下文标签」而非文件路径** —— `'semitone'` ⟹ 需结合函数语义判断

### 设计意图（反推）
- **空描述哨兵而非 NULL**：NULL 需分支检查（`test rax,rax; je`）；空描述哨兵允许直接解引用（`desc->type_id == 0` ⟹ 自动落默认分支）⟹ **消除 NULL 检查分支** ⟹ 热路径无分支；代价是空描述占 88 B ⟹ 放头部 `+0x18` ⟹ 与描述数组连续 ⟹ 缓存友好
- **L2「守卫 + 一维索引」**：`id_type ∈ [150,162]`（13 值）是范围过滤，`id[2]-163 ∈ [0,88]`（89 值）是唯一索引 ⟹ 实际是「一维 switch + 前置范围检查」；索引表 89 B → 55 个 case ⟹ 多个 `id[2]` 共享同一 case ⟹ **表压缩**
- **冷代码分离**：`FUN_1405ebbc0` 的 512 B 热路径只含 L1 索引计算 + `jmp rdx`；2,384 B 冷代码区含全部 case 体 ⟹ 不占 I-cache（内联则函数达 2,896 B）；MSVC PGO 把未执行分支移到冷区；无 `.pdata` 覆盖 ⟹ 冷代码不参与异常栈展开 ⟹ 减少 `.pdata` 体积
- **断言标签 `'semitone'`**：参数名/上下文标签 ⟹ 自定义断言 ⟹ 处理半音/音高参数 ⟹ 类型码 1/2/3 对应不同音高参数类别（A4 基准 / 音分偏移 / 八度）⟹ 与 #20 = 440.0 A4 和 #11 = 48.0 呼应

### 仍未还原
- 160 B 元素表完整布局（已确认 `+0x00`=id_type / `+0x98`=类型码；其余 152 B）
- 类型码 1/2/3/6/7/13 确切语义
- `FUN_1405ebbc0` 的 143 个 L1 case / 55 个 L2 case 完整映射（本轮解码 55 个直接返回）
- L3 兜底的 `0x1405ec82a`/`0x1405ec825`/`0x1405ec600` 目标
- `[+4]` 特殊值 `0x11d`(285)/`0x11e`(286) 语义；`id[1]`/`id[3]`/`id[4]`/`id[5]` 语义
- 头部 24 B 前置的 `vector<160 B>` 元素数量与内容
- `FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十三轮（2026-04）

**主题**：160 B 元素表布局还原 —— 8 B 通配键结构、`std::string` 名称、`vector<32 B>` 列表与未对齐 double

### 核心成果
1. **★★★ 160 B 元素表布局基本还原**（此前仅确认 `+0x00` 与 `+0x98`；本轮经逐字段拷贝模式发现 30 个偏移）
   | 偏移 | 大小 | C 类型 | 语义 |
   |---|---|---|---|
   | **`+0x00`** | **8** | **键结构** | **`{ uint8 key[4]; int32 key4; }`** |
   | `+0x00` | 1 | `uint8` | **key[0]**（**精确匹配**，无通配） |
   | `+0x01` | 1 | `uint8` | **key[1]**（**`0xFF` = 通配符**） |
   | `+0x02` | 1 | `uint8` | **key[2]**（**`0xFF` = 通配符**） |
   | `+0x03` | 1 | `uint8` | key[3]（未比较） |
   | `+0x04` | 4 | `int32` | **key4**（**`-1` = 通配符**） |
   | **`+0x08`** | **4** | `int32` | 字段 B |
   | **`+0x0C`** | **8** | **`double`** | **数值 C（★ 未对齐）** |
   | **`+0x14`** | **4** | `int32` | **字段 D（★ 低字节也参与键比较）** |
   | **`+0x18`** | **32** | **`std::string`** | **名称（MSVC SSO）**：`_Buf` 16 B / **`_Mysize`@`+0x28`** / **`_Myres`@`+0x30`** |
   | **`+0x38`** | **4** | `int32` | 字段 E |
   | **`+0x3C`** | **8** | **`double`** | **数值 F（★ 未对齐）** |
   | **`+0x44`/`+0x48`/`+0x4C`** | **4×3** | `int32` | 字段 G/H/I |
   | **`+0x50`** | **48** | **`std::vector<32 B>`** | **列表 J**（begin `+0x50`/end `+0x58`/cap `+0x60`） |
   | **`+0x80`** | **1** | `uint8` | 标志 K |
   | **`+0x90`** | **8** | — | 字段 L（推导值） |
   | **`+0x98`** | **1** | **`uint8`** | **★ 类型码**（+ 3 B 填充） |
   | **`+0x9C`** | **4** | `int32` | 字段 M |
   | **`+0xA0`** | — | — | **元素结束 = 160 B** ✓ |
   - **大小验证**：`0x50+48=0x80` ✓ / `0x98+4=0x9C` ✓ / `0x9C+4=0xA0` ✓ = **160** ✓
   - **逐字段拷贝证据**（`FUN_140732d00`）：`movsd [rbx]` / `mov eax,[rbx+8]` / `movsd [rbx+0xc]` / `mov eax,[rbx+0x14]` / `lea rdx,[rbx+0x18]` + `call 0x1402f4fc0` / `movzx eax, byte ptr [rbx+0x98]` / `add qword ptr [rsi+8], 0xa0`
   - **后半段证据**（`FUN_14072ee70`）：`mov eax,[rbx+0x38]` / `movsd [rbx+0x3c]` / `mov eax,[rbx+0x44]` / `[rbx+0x48]` / `[rbx+0x4c]` / `lea rdx,[rbx+0x50]` + `call 0x14022a060`
   - **发现的 30 个偏移**：`+0x00`(9 函数) / `+0x01`(2) / `+0x02`(1) / `+0x04`(1) / `+0x08`(6) / `+0x0C`(5) / `+0x10`(1) / `+0x14`(5) / `+0x18`(10) / `+0x20`(1) / `+0x28`(2) / `+0x30`(2) / `+0x38`(3) / `+0x3C`(1) / `+0x40`(1) / `+0x44`(1) / `+0x48`(1) / `+0x4C`(1) / `+0x50`(4) / `+0x58`(1) / `+0x70`(1) / `+0x80`(1) / `+0x90`(1) / `+0x98`(8) / `+0x9C`(1) / `+0xA0`(6)
2. **★★★ 8 B 通配键结构与比较顺序**
   | 顺序 | 偏移 | 大小 | 通配符 | 语义 |
   |---|---|---|---|---|
   | **1** | **`+0x98`** | 1 | **无** | **类型码**（最先，硬过滤） |
   | **2** | **`+0x00`** | 1 | **无（精确）** | **key[0]** |
   | **3** | **`+0x02`** | 1 | **`0xFF`** | **key[2]** |
   | **4** | **`+0x01`** | 1 | **`0xFF`** | **key[1]** |
   | **5** | **`+0x04`** | 4 | **`-1`** | **key4** |
   | **6** | **`+0x14`** | 1 | 无 | **字段 D 的低字节** |
   - **比较证据**（`FUN_140732d00` 的 `0x140732d8b..0x140732dbb`）：`cmp al, 0xff; jne`（**0xFF 通配**）×2 / `cmp eax, -1; je`（**-1 通配**）
   - **完整证据**（`FUN_140734590` 的 `0x140734c58..0x140734ca8`）：`+0x98` 最先 / `+0x00` 精确 / `+0x02` `0xFF` / `+0x01` `0xFF` / `+0x04` `-1` / `+0x14` 低字节
   - **与 §3.62 的关系**：`FUN_1405f4310` 的 `cmp dword ptr [rax], r9d` ⟹ **把 `key[0..3]` 当 int32 与索引比较** ⟹ 自校验 ⟹ **`key[0..3]` 组合构成「`id_type` 索引」** ✓
3. **★★ `std::string` @ `+0x18`（32 B，MSVC SSO）**：`_Buf`/`_Ptr` @ `+0x18` / **`_Mysize` @ `+0x28`** / **`_Myres` @ `+0x30`**
   - 证据：`cmp qword ptr [rdx+0x18], 0xf`（`rdx`=元素`+0x18` ⟹ `[rdx+0x18]`=元素`+0x30` ⟹ **`_Myres` 与 SSO 阈值 `0xF` 比较** ✓）/ `mov r8, qword ptr [rdi+rbx+0x28]`（**`+0x28` = `_Mysize`** ✓）/ `cmp rdx,0x1000; jb` / `add rdx,0x27` / `mov r8,[r8-8]`（`_Tidy` 堆释放）
   - **★ SSO 阈值 `0xF`（15）** ⟹ 标准 MSVC `std::string<char>` ⟹ **名称最长内联 15 字符**
4. **★★ `std::vector<32 B>` @ `+0x50`（48 B）**：begin `+0x50`/end `+0x58`/cap `+0x60` ⟹ **元素 32 B** ⟹ 与 §3.58 的「描述 `+0x40` = `vector<32 B>`」呼应 ⟹ **32 B 元素是「子项」结构**
   - **★ `FUN_14072f550`**：`mov r9,[r14+0x38]` / `mov rcx,[r14+0x40]` / `sub rcx,r9` / `imul` / `sar rdx,6` ⟹ **除以 64** ⟹ 另一个 `vector<64 B>` @ `+0x38`（该对象非 160 B 元素表）
5. **★★ 未对齐 double**：`+0x0C`（`movsd xmm0,[rbx+0xc]` ⟹ 到 `+0x14`）与 `+0x3C`（⟹ 到 `+0x44`）⟹ **未按 8 B 对齐** ⟹ `#pragma pack(4)` 或手工布局
   - **★ `{int32, double}` 12 B 模式重复两次**：`+0x08..+0x13` 与 `+0x38..+0x43`
   - **★ 160 B 来源**：`8`（键）+`12`（B+C）+`4`（D）+`32`（string）+`12`（E+F）+`12`（G+H+I）+`48`（vector）+`1`（K）+`15`（pad）+`8`（L）+`1`（类型码）+`3`（pad）+`4`（M）= **160** ✓ ⟹ **`+0x90` = 8 B**（推导值）
6. **★ `FUN_14072ee70` = 元素排序函数**：`lea rcx,[rcx+rcx*4]; shl rcx,5` / `lea rdx,[rcx-0xa0]` / **`call 0x14072fe70`**（**元素比较器**）/ `xor r15,1; inc r15` ⟹ **`std::sort` 风格插入排序** ⟹ **160 B 元素表是有序表**
   - **`FUN_14072fe42`（`FUN_14072fe10` 内）**：`lea rax,[r8+r8*4]; shl rax,5; add rax,r9; ret` ⟹ 纯索引计算辅助函数
   - **`FUN_14072f0e0` 逆序遍历**：`sub rsi,0xa0`（逆序步进）/ `movsd [rsi-0x18]`（+0x00）/ `mov eax,[rsi-0x10]`（+0x08）/ `movsd [rsi-0xc]`（+0x0C）/ `mov eax,[rsi-4]`（+0x14）/ `call 0x1403a08a0`（+0x18）/ **`movzx eax, byte ptr [rsi+0x80]`**（**+0x80 uint8**）⟹ **确证 `+0x80` 是 uint8**

### 方法教训（★ 重要）
- **★ 逐字段拷贝函数是结构体布局的最佳证据** —— `FUN_140732d00` / `FUN_14072ee70` / `FUN_140734590` 的 `movsd`/`mov`/`movzx` 序列直接给出每个字段的大小与类型
- **★ 「键比较函数」揭示通配符语义** —— `cmp al, 0xff; jne` / `cmp eax, -1; je` ⟹ 通配符模式
- **★ 同一内存两种视图** —— 拷贝用 8 B `movsd`，比较用 1 B `movzx` ⟹ 标签联合体
- **★ 未对齐访问（`movsd [rbx+0xc]`）指示 `pack(4)` 或手工布局**
- **★ 结构体大小可反推未知字段** —— 已知字段总和 + 填充 = 160 ⟹ `+0x90` = 8 B

### 设计意图（反推）
- **通配符而非多表**：`0xFF` / `-1` 使单条记录匹配多个键 ⟹ 表体积压缩；例「参数 X 适用于所有乐器」⟹ `key[1]=0xFF` / `key[2]=0xFF` / `key4=-1` ⟹ 单条覆盖全部；若无通配需为每个乐器生成记录 ⟹ 表体积 ×89（89 个上下文 ID）；**比较顺序** `+0x98`（类型码）最先 ⟹ 最快排除不同类型 ⟹ 后续才用通配
- **`+0x00..+0x07` 既是键又是 double**：拷贝用宽访问（8 B `movsd`），比较用窄访问（1 B `movzx` / 4 B `mov`）⟹ 同一内存两种视图 ⟹ **标签联合体** `union { double as_double; struct { uint8 k[4]; int32 k4; } as_key; }`
- **未对齐 double**：`{int32, double}` 12 B 模式出现两次 ⟹ `#pragma pack(4)` 或手工布局；**160 B 是「刚好装下」的设计**（`+0x90` = 8 B 补足）⟹ 无多余填充；代价是跨缓存行访问的性能损失 ⟹ 设计者接受以换取紧凑
- **`+0x98` 1 B vs 读 4 B**：类型码值域 ≤ 255；`FUN_1405f4310` 的 `mov eax, dword ptr [rax+0x98]` 含 3 B 填充（恒为 0）；拷贝用 `movzx eax, byte ptr [rbx+0x98]` ⟹ 只拷 1 B ⟹ 省指令

### 仍未还原
- `+0x90` 字段（8 B 推导值）语义；`+0x10`/`+0x20`/`+0x40`/`+0x58`/`+0x70` 语义
- `vector<32 B>` 的 32 B 元素布局；`{int32, double}` 12 B 模式两实例确切语义
- 类型码 1/2/3/6/7/13 确切语义；`key[0]`/`key[1]`/`key[2]`/`key[3]`/`key4`/`+0x14` 低字节语义
- 通配符 `0xFF`/`-1` 使用规则；160 B 元素表元素数量；`FUN_14072fe70` 比较器排序准则
- `FUN_1405edb00` 完整字段偏移表（8,244 B）；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十四轮（2026-04）

**主题**：`FUN_1405edb00` 完全解析 —— 第四个跳转表、197 个 case、11 种类型码与游标迭代器

### 核心成果
1. **★★★ `FUN_1405edb00`（`0x1405edb00..0x1405efb34`，8,244 B，1,557 条指令）= 第四个跳转表**
   - 索引表 **`0x1405ef9b0`**（322 B）+ 偏移表 **`0x1405ef688`**（143×int32）⟹ **与 `FUN_1405ebbc0` 平行**（后者用 `0x1405eca6c` / `0x1405ec830`）
   - 范围：`dec eax; cmp eax, 0x141; ja` ⟹ **`v ∈ [1, 322]`**
2. **★★★ 签名与游标迭代器**
   ```c
   struct out_t { void* ptr; int type_code; int pad; };   // 16 B
   struct ctx_t { void* base; int mode; int pad; };       // 16 B
   out_t* FUN_1405edb00(uint16* id, out_t* out, int* cursor, ctx_t* ctx);
   ```
   - `movsxd rcx, dword ptr [r8]`（`*cursor`）/ `cmp ecx, 6; je 0x1405ef64e`（**游标 == 6 ⟹ 结束**）/ `movzx eax, word ptr [r12+rcx*2]`（`v = id[*cursor]`）/ `test ax,ax; je 0x1405ef64e`（**v == 0 ⟹ 结束**）/ `lea r14d,[rcx+1]; mov [r8], r14d`（**游标前进**）
   - **⟹ 每次调用消费一个 word** ⟹ 调用方循环调用直到结束 ⟹ 同一 `id` 的多个 word 依次返回不同 `(ptr, type_code)`
   - **★ 与 `FUN_1405ebbc0` 的区别**：后者用 `id[0]` 一次性查找；`FUN_1405edb00` 逐 word 迭代
3. **★★★ 输出结构与类型码值域（11 种，197 个 case）**
   | type_code | 数量 | 占比 | 推断语义 |
   |---|---|---|---|
   | **1** | **108** | 54.8% | **单值**（单个字段或 vector 元素） |
   | **4** | **50** | 25.4% | **向量/列表** |
   | **2** | **24** | 12.2% | **三选一字段**（`rdi+4`/`+8`/`+0xC`） |
   | **3** | **5** | 2.5% | — |
   | **6** | **4** | 2.0% | — |
   | **7** | **2** | 1.0% | — |
   | **5** | **1** | 0.5% | — |
   | **8** | **1** | 0.5% | — |
   | **11 (0xB)** | **1** | 0.5% | **`rdx - 0x8000 + r8×8`** ⟹ 另一基址 |
   | **12 (0xC)** | **1** | 0.5% | **`base+0x1968` 三项表命中** |
   | **13 (0xD)** | **1** | 0.5% | **未找到**（`ptr = NULL`） |
   - **与 §3.62 的关系**：`FUN_1405f4310` 路径 B 映射 **6⟹1 / 7⟹2 / 其他⟹13**；`FUN_1405ebb10` 只接受 {1,2,3}
4. **★★ 197 个 case 的偏移分布**：唯一偏移 197 个，范围 **`0x8 .. 0x1DA4`**（跨度 **7,564 B**）⟹ `ctx->base` 至少 7,572 B
   - **连续 4 B 簇**：`0x1D60..0x1DA4`（18 个，全 1）/ `0x1260..0x1280`（9 个，全 1）/ `0x1840..0x1858`（8 个，1/3/4）/ `0x16E8..0x1704`（8 个，1/2）/ `0x1900..0x1964`（7 个，1/3/4）/ `0x1A30..0x1A5C`（7 个，1/2/6）/ `0xC28..0xC58`（6 个，1/4/6）
   - **★ 偏移不成 88/160 B 网格** ⟹ `ctx->base` 是独立对象
   - **★ 特殊偏移**：`0x195C`/`0x195D`（相邻 1 B，`type_code=3`）/ `0x265`（奇数 ⟹ 1 B）/ `0x8`
5. **★★ 公共出口 `0x1405ef61f`（230 次引用）与三种特殊返回**
   - **(a) `vector<int32>` 元素（type_code=1）**：`movsxd rdx,[rcx+0xc]` / `mov rcx,[rdi+0x10]`（begin）/ `mov rax,[rdi+0x18]`（end）/ `sub rax,rcx; sar rax,2`（**count=(end-begin)/4**）/ `lea rcx,[rcx+rdx*4]` / `mov [rbx],rcx` / `mov dword ptr [rbx+8],1`
   - **(b) 三选一字段（type_code=2）**：`lea rax,[rdi+0xc]` / `lea rax,[rdi+8]`（`0x1405ef642`）/ `lea rax,[rdi+4]`（`0x1405ef648`）⟹ **三个相邻 4 B 字段**
   - **(c) 结束（`out = *ctx`）**：`movups xmm0, xmmword ptr [r9]`（**16 B**）/ `movups xmmword ptr [rdx], xmm0` / `ret`
6. **★★ 汇合点 `0x1405ee9bd`（44 次引用）—— 三项查找表**：`lea rax,[r10+0x1968]` / `cmp dword ptr [rax], r9d`（**元素[0] == 目标值**）/ `test edx,edx; je 0x1405ee9d0`（edx==0 ⟹ 命中）/ `dec edx` / **`add rax, 0x28`**（**步长 40 B**）/ **`cmp rcx, 3; jl`**（**3 个元素**）/ 未命中 ⟹ `{NULL, 13}` / 命中 ⟹ `mov dword ptr [rbx+8], 0xc`（**type_code=12**）/ `lea rax,[rax+rax*4]` / `lea rax,[rax+0x32d]` / `lea rax,[r10+rax*8]`
   - **★ 验证**：`(idx×5+0x32D)×8 = idx×40 + 0x32D×8 = idx×40 + 0x1968` ✓
   - **⟹ `base+0x1968` 有 3 个 40 B 元素**（`+0x1968`/`+0x1990`/`+0x19B8`）⟹ 元素 `[0]` = 匹配键
7. **★★ 5 种 `mode` 分派**（`ctx+8` 值域 `{0, 4, 5, 6, 8}`）
   | `mode` | 地址 | 行为 |
   |---|---|---|
   | **0** | `0x1405edb5b` | **主跳转表**（197 case）⟹ `v ∈ [1, 322]` |
   | **4** | `0x1405ef05a` | `v >= 0x1000` ⟹ `call 0x1405a13b0(base, v-0x1000)` ⟹ `-1` ⟹ 结束；否则查 `id[*cursor] ∈ {0x11d, 0x11e}` |
   | **5** | `0x1405ef107` | `v >= 0x1000` ⟹ **`vector<88 B>` 索引 `v-0x1000`**（`0x1405ef139`） |
   | **6** | `0x1405ef1bc` | 另一路径 |
   | **8** | `0x1405ef2e8` | `v >= 0x1000` ⟹ **`vector<88 B>` 索引 `v-0x1000`**（`0x1405ef305`） |
8. **★★ 除数 88 确证**：`movabs rax, 0x2e8ba2e8ba2e8ba3` + `imul rcx` + **`sar rdx, 4`** ⟹ **验证** `2^68 / 0x2e8ba2e8ba2e8ba3 = 295147905179352825856 / 3353953467947191203 = 88.0` ✓ ⟹ **`ctx->base` 内含 `std::vector<88 B>`** ⟹ **描述数组** ⟹ `v-0x1000` 是描述索引
9. **★★ `0x1000` 阈值** ⟹ `v - 0x1000` 作索引 ⟹ 高 12 位是「类型标记」⟹ **与 §3.62 的路径 B（`id[zero_pos] >= 0x1000`）完全一致** ✓
10. **★★ `[+4] ∈ {0x11d, 0x11e}` 的处理**：`0x11d`（285）⟹ **`call 0x14059efb0`** + 游标再前进 + `type_code=1`；`0x11e`（286）⟹ **`cmp dword ptr [rdi+0x48], 1; jne 0x1405ef676`**（**断言 base+0x48 == 1**）+ `call 0x14059f030` ⟹ **与 §3.62 完全吻合** ✓
11. **★ 断言与错误报告**：`0x1405ef664` ⟹ 行 **3022** / `0x1405ef676` ⟹ 行 **2970** ⟹ 字符串均 `0x1400586F1` = **`'semitone'`**；`0x1405ef031` ⟹ `call 0x14110eb00`（**错误报告，非断言**）+ `{NULL, 13}`
12. **★ 内部调用**：`0x1405efed0`×2（参数表单例）/ `0x14110ca30`×2（断言）/ `0x1405f2320`×1 / `0x14110eb00`×1（错误报告）/ `0x1405a13b0`×1（`mode==4`，`-1` ⟹ 未找到）/ `0x14059efb0`×1（`0x11d`）/ `0x14059f030`×1（`0x11e`）/ `0x1405e9d00`×1 / `0x1405e9c70`×1

### 方法教训（★ 重要）
- **★ 乘法逆元 + `sar` 位数联合判定除数** —— `0x2e8ba2e8ba2e8ba3` + `sar rdx,4` ⟹ `2^68/逆元 = 88.0` ⟹ 除以 88（**不是 11**）
- **★ capstone 的 `op_str` 不含助记符** ⟹ 正则需先判 `i.mnemonic` 再匹配 `i.op_str`
- **★ 「游标 + 结束条件」模式识别迭代器** —— `*cursor` 递增 + `id[*cursor]==0` ⟹ 结束 ⟹ 逐 word 消费
- **★ 结束路径的 `movups` 16 B 整体拷贝** ⟹ `out = *ctx` ⟹ 「默认返回值 = 上下文本身」
- **★ 汇合点的循环结构揭示隐藏查找表** —— `add rax, 0x28` + `cmp rcx, 3` ⟹ 3 个 40 B 元素
- **★ 偏移表紧跟断言之后** ⟹ 可确认数据区边界

### 设计意图（反推）
- **游标迭代器而非一次性查找**：`id` 有 6 个 word ⟹ 一个参数可能由多个 word 描述（类型 + 上下文 + 变体）；`FUN_1405ebbc0` 只用 `id[0]` 一次性返回描述；`FUN_1405edb00` 逐 word 迭代 ⟹ **每个 word 返回一个 `(ptr, type_code)`** ⟹ 「一个参数可能对应多个存储位置」（参数值 + 参数范围 + 参数默认值）⟹ 调用方循环调用直到 `id[*cursor] == 0` ⟹ 收集全部；**这解释了 §3.62 的「`FUN_1405ebb10` 只接受 {1,2,3}」** ⟹ 11 种类型码中只有 1/2/3 可直接作描述查找
- **类型码 11 种是「存储位置类别」**：1（54.8%）单值；4（25.4%）向量/列表；2（12.2%）三选一字段；12 三项查找表命中；13 未找到；11 另一基址 ⟹ 调用方按类型码决定如何读写
- **`mode` 5 种区分「静态表」与「动态表」**：`mode==0` 静态表（197 个 case 硬编码，最常见路径）；`mode==4` 动态查找 + `[+4]` 分派；`mode==5`/`8` `vector<88 B>` 索引 ⟹ **动态表支持运行时扩展**（插件/扩展可注册新参数）⟹ 静态表是编译期常量
- **`0x1000` 阈值**：`v - 0x1000` 作索引 ⟹ 高 12 位是「类型标记」；`0x1000` 以上是「动态 ID」需查表，以下是「静态 ID」硬编码 case

### 仍未还原
- 11 种类型码确切语义；`ctx->base` 完整布局（至少 7,572 B）
- `mode == 6` 路径（`0x1405ef1bc`）；`0x1405a13b0`/`0x14059efb0`/`0x14059f030`/`0x1405f2320`/`0x1405e9c70` 语义
- `FUN_1405edb00` 的调用者；197 个偏移对应的参数语义
- `vector<88 B>` 在 `ctx->base` 内的位置；错误报告函数 `0x14110eb00` 的两个字符串
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十五轮（2026-04）

**主题**：`FUN_1405edb00` 的链式游标遍历 —— 指针追逐状态机、`mode` 位掩码与 10 个同构调用点

### 核心成果
1. **★★★ 10 处调用全部同构 = 「链式游标遍历」** ⟹ **`out` 成为下一轮的 `ctx`**
   - 调用点：`FUN_1405e9ef0` / `FUN_1405ea1c0` / `FUN_1405ea970` / `FUN_1405ecd30` / `FUN_1405ed5d0` / `FUN_1405eda00` / `FUN_1405f3040` / `FUN_1405f3310` / `FUN_1405f3570` / `FUN_1405f38d0`
   - 关键指令：`movups xmm0, xmmword ptr [rax]`（读回 out 16 B）→ **`movaps xmmword ptr [rsp+0x20], xmm0`（out → 下一轮 ctx）** → `movq rcx, xmm0`（提取 out.ptr）
   - **伪代码**：`out_t state = {ctx->base, 0}; int cursor = 0; while (id[cursor] != 0 && cursor < 6) { if (state.ptr == NULL) goto error; state = FUN_1405edb00(id, &tmp, &cursor, &state); } return state;`
2. **★★★ `FUN_1405edb00` 是「指针追逐」状态机** ⟹ 每个 `id` word 决定下一步的 `{base, mode}` ⟹ 最终到达参数存储位置
3. **★★ `mode` 是位掩码而非枚举 —— 修正 §3.64**
   - 判据：`mov edi,5` / `mov eax,[rax+8]` / `and eax,edi` / `cmp eax,edi` / `jne` ⟹ **`(mode & 5) == 5`** ⟹ **bit0（1）+ bit2（4）必须同时置位**
   - **§3.64 的「值域 `{0,4,5,6,8}`」不准确** ⟹ 实际是位掩码；观察值：`0`=0b000✗ / `4`=0b100✗ / **`5`=0b101✓** / `6`=0b110✗ / `8`=0b1000✗
   - **`FUN_1405edb00` 内部 `cmp ecx, 4/5/6/8` 是精确值分派** ⟹ **混合语义**（外层位掩码检查 + 内层精确值分派）
   - **`mode == 13`（0b1101）** ⟹ 「未找到」⟹ 模式 B 初始 ctx
   - **最终 `mode == 2` 检查**（`FUN_1405ea2dd`）⟹ 语义未还原
4. **★★ 两种遍历模式**：
   | 项 | 模式 A（9 处） | 模式 B（`FUN_1405eda00`） |
   |---|---|---|
   | **初始 ctx** | `{ctx->base, 0}` | **`{NULL, 13}`** |
   | **累积位置** | 栈 `[rsp+0x20]` | **`rbx`** |
   | **循环条件** | `id[cursor] != 0 && cursor < 6` | 额外加 `rbx->ptr != NULL` |
   | **结束输出** | `rcx = state.ptr` | **写回 `rbx` 与 `rsi`** |
5. **★ 结束/错误条件**：结束 `id[cursor] == 0` 或 `cursor >= 6`；错误 `(mode & 5) != 5` 或 `base == NULL`
6. **★ `FUN_1405f3570` 的两个 16 B 槽位**：`[rbp-0x49]` = ctx（传给 `r9`）/ **`[rbp-0x39]` = 累积 out**（`movdqa` 写回）⟹ 布局扩展到 24 B（`+0x10` 第三字段 8 B / `+0x18` 第四字段 = 13）
7. **★★ `FUN_1405edb32` = `FUN_1405edb00` 的姊妹函数**（调用完全相同的辅助函数集：`0x1405efed0`×2 / `0x1405a13b0` / `0x14059efb0` / `0x14059f030` / `0x1405f2320` / `0x1405e9c70` / `0x1405e9d00`）⟹ 推断为 `.pdata` 拆分的「续体」
8. **★ `0x14059efb0`（57 处）/ `0x14059f030`（44 处）= 广泛使用的上下文/乐器查找器**
   - `0x14059efb0`：`FUN_1403af440`×4 / `FUN_1403af49e`×4 / `FUN_1403af4ae`×4 / `FUN_1403bcfc0`×4 / `FUN_14083fe20`×5 / `FUN_140424120`×2 / `FUN_140432d40`×2 / `FUN_14069c830`×2 等
   - `0x14059f030`：`FUN_1403af440`×2 / `FUN_1403bcfc0`×3 / `FUN_14083fe20`×3 / `FUN_140587860` / `FUN_140587889` / `FUN_1405878f0` / `FUN_140587960` / `FUN_140587989` / `FUN_1405879cd` 等
   - **⟹ 与 §3.64 的 `[+4] ∈ {0x11d, 0x11e}` 处理对应**

### 方法教训（★ 重要）
- **★ 「调用点同构」是识别设计模式的钥匙** —— 10 处调用全部同构 ⟹ 链式游标遍历 ⟹ 状态机
- **★ `out` 与 `ctx` 布局相同 ⇒ 零转换状态传递** —— `movaps` 16 B 整体拷贝
- **★ `and` + `cmp` 相同掩码 ⟹ 位标志检查** —— `(mode & 5) == 5` ⟹ 非枚举
- **★ 「位掩码 + 精确值分派」混合语义** —— 外层快速过滤 + 内层精确分派
- **★ 调用同一批辅助函数的两个函数可能是 `.pdata` 拆分的续体**

### 设计意图（反推）
- **链式游标遍历而非一次性解析**：`id` 有 6 个 word ⟹ 每个 word 决定下一步 `{base, mode}` ⟹ 逐级深入；例 `id[0]`→参数组 / `id[1]`→子参数 / `id[2]`→变体 ⟹ **树形/层级结构**；**优势**：无需预知层级深度 ⟹ 动态深度 ⟹ 支持任意嵌套；**代价**：函数调用开销 ⟹ 但 `id` 通常只有 1-2 个有效 word
- **`out` 直接成为下一轮 `ctx`**：`out_t` 与 `ctx_t` 布局相同（16 B `{ptr, mode}`）⟹ **零转换**；`movaps` 1 条指令；⟹ **「状态即输出」** ⟹ **函数式状态机** `state' = f(state, id[cursor])`；**设计模式**：单子（monad）/ 状态传递 ⟹ **无全局状态** ⟹ **可重入**
- **`mode` 既是位掩码又是精确值**：外层 `(mode & 5) == 5` 快速排除（一次 `and`+`cmp`）；内层 `cmp ecx, 4/5/6/8` 精确分派；bit0 = 有效 / bit2 = 可遍历 / 高位 = 具体模式
- **模式 B 初始 `{NULL, 13}`**：`NULL` ⟹ 无基址；`mode = 13` ⟹ **「未找到但可继续」**（不是 0）；累积到 `rbx` ⟹ 允许调用方观察中间状态

### 仍未还原
- `FUN_1405edb32` 与 `FUN_1405edb00` 确切关系；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义
- `ctx->base` 完整布局（至少 7,572 B）；`0x14059efb0`/`0x14059f030` 完整语义
- `FUN_1405eda00` 的 `rsi` 第二输出语义；`FUN_1405f3570` 的 24 B 布局
- 10 个调用者函数完整语义；11 种类型码确切语义；197 个偏移对应参数语义
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十六轮（2026-04）

**主题**：`ipdata_pole_adata` 参数值容器 —— `A`/`B`/`K` 三向量、升序插入与 `0x11d`/`0x11e` 语义

### 核心成果
1. **★★★ 模块归属确证** ⟹ **`com\eng\ipdata_pole_adata.cc`** @ `0x140064FE0`
   - `FUN_14059efb0`：`0x14059efd8+7-0x539fff` = `0x140064FE0` ⟹ 断言行 **326**
   - `FUN_14059f030`：`0x14059f065+7-0x53a08c` = `0x140064FE0` ⟹ 断言行 **335**
   - `FUN_1405a13e0`：`0x1405a16ba+7-0x53c6e1` = `0x140064FE0` ⟹ 断言行 **125**
   - 模块名解析：`ipdata` = IP（Instrument Parameter）data ⟹ 乐器参数数据 / `pole` = 极（极值表）/ `adata` = A-data ⟹ **与 `A` 向量（参数值）对应**
2. **★★★ `FUN_14059efb0(obj, idx)` = `&A[idx]`**（53 B）⟹ `A` = `obj+0x18` `vector<float>` ⟹ **返回 `float*`**
3. **★★★ `FUN_14059f030(obj, i, j)` = `&B[dim×i + j]`**（66 B）⟹ `B` = `obj+0x30` `vector<int32>` ⟹ **`obj+0x48` = dim（列数）** ⟹ **返回 `int32*`**
4. **★★★ `FUN_1405a13b0(obj, key)` = K 线性查找**（46 B）⟹ 返回索引或 **`-1`**（`mov rax, 0xffffffffffffffff`）⟹ 与 §3.64「`mode == 4` ⟹ `-1` ⟹ 结束」吻合 ✓
5. **★★★ `FUN_1405a13e0` = 构造/插入**（743 B）⟹ 签名 `int (obj* rcx, int32* keys r8, int32 dim r9, float value xmm1, bool flag [rsp+0xa0])` ⟹ **返回插入位置 `rbp`**
6. **★★★ 容器布局**（`ipdata_pole_adata`，合计 `0x4C`）：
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
7. **★★ 插入算法**：
   - **A 为空**：`A.resize(1); A[0]=value` / `B.resize(1); B[0]=keys[0]` / **`K[i] = i + 1`**（1-based）/ `dim = r9`
   - **A 非空**：断言 **`A.count × dim == B.count`** 且 **`dim == r9`**（行 125）⟹ 线性查找第一个 `A[i] > value` ⟹ **相等且 `flag != 0` ⟹ 替换**；否则 `memmove`（`FUN_14146e050`）后移插入
   - **收尾**：`FUN_1405a0e30(obj, ...)` / `FUN_1403d50b0(obj, ...)` ⟹ 更新 K
8. **★ `K` 填充**：`lea eax,[rbx+1]` / `mov dword ptr [rcx+rbx*4], eax` ⟹ **`K[i] = i + 1`**（1-based 位置 ID）
9. **★★★ `0x11d` / `0x11e` 语义 —— §3.64 遗留解决**：
   ```
   mode == 4:
     key = v - 0x1000
     idx = FUN_1405a13b0(ctx->base, key)          // K 线性查找 → 索引或 -1
     if (idx == -1) goto not_found
     if (id[*cursor] == 0x11d)  out.ptr = &A[idx]           // ★ 参数值（float）
     if (id[*cursor] == 0x11e)  out.ptr = &B[dim×idx + 0]   // ★ 元数据（int32）
   ```
   | 值 | 十进制 | 访问器 | 返回 | 语义 |
   |---|---|---|---|---|
   | **`0x11d`** | **285** | `FUN_14059efb0` | **`float*`** | **取参数值** `&A[idx]` |
   | **`0x11e`** | **286** | `FUN_14059f030` | **`int32*`** | **取元数据** `&B[dim×idx+0]` |
   - **`0x11e` 路径断言 `dim == 1`**（`cmp dword ptr [rdi+0x48], 1; jne 0x1405ef676`）⟹ 退化为 `&B[idx]`
   - 与 §3.62「`[+4] == 0x11d` ⟹ 描述 #7」互补 ⟹ **`0x11d` 在两个上下文**（描述 #7 / `&A[idx]`）
10. **★ `B` 元素按 float 写入但按 `int32*` 返回** ⟹ `movss xmm6, [r12]` ⟹ **同一 4 B 两种视图** ⟹ 与 §3.63 标签联合体模式一致

### 方法教训（★ 重要）
- **★ `lea rcx,[rip - disp]` 的 `next_ip` = 指令地址 + 7** ⟹ 之前误算为 `+0` ⟹ 得到乱码地址 `0x140065FD9`；正确 `0x140064FE0` = `'com\eng\ipdata_pole_adata.cc'`
- **★ 断言字符串是模块归属的权威来源** ⟹ 三个函数共用 `0x140064FE0` ⟹ 同模块
- **★ 「断言行号」+「字符串」成对出现** ⟹ `edx = 行号` / `lea rcx, [rip - disp]`
- **★ 元素类型从 `sar` 位数 + 后续解引用指令推断** ⟹ `sar rax, 2` ⟹ 4 B；`movss` ⟹ float；`mov` ⟹ int32
- **★ 「线性查找 vs 二分」的差异揭示角色差异** ⟹ `A` 有序（值域索引）/ `K` 无序（ID 索引）
- **★ `imul` + `add` 的索引模式 ⟹ 二维数组** ⟹ `dim × i + j` ⟹ `dim` 在 `obj+0x48`
- **★ 相等分支的 `test al, al` ⟹ flag 参数** ⟹ 「是否允许覆盖已有值」

### 设计意图（反推）
- **`A` 有序而 `K` 无序**：`A`（参数值，升序）⟹ 支持二分查找/范围查询（例「找出所有值在 [x, y] 的参数」）；`K`（键列表，无序）⟹ 只需点查询 ⟹ 线性查找 ⟹ **K 很小（≤ dim）**；`K[i] = i + 1` ⟹ **1-based 位置 ID**；⟹ **`A` 是「值域索引」，`K` 是「ID 索引」** ⟹ 两种查询需求
- **`B` 扁平二维而非 `vector<vector>`**：连续内存 ⟹ 缓存友好 ⟹ 无指针间接；`dim` 单值 ⟹ 所有行同宽 ⟹ 简化索引；**断言 `A.count × dim == B.count`** ⟹ 强不变式 ⟹ 防止维度错配；**`dim == 1` 特例** ⟹ 退化为「每值一个元数据」⟹ 最常见
- **替换需要 `flag != 0`**：`flag == 0` ⟹ 即使值相等也插入新条目 ⟹ **允许重复值**；`flag != 0` ⟹ 相等则替换 ⟹ **去重**；⟹ 两种语义按调用方需求选择
- **`B` 元素两种视图**：构造时 `movss` 按 float 读 `keys[j]`；访问时 `FUN_14059f030` 返回 `int32*` ⟹ **同一 4 B 内存两种视图** ⟹ 与 §3.63 标签联合体模式一致

### 仍未还原
- `ipdata_pole_adata` 的 `+0x4C` 之后字段
- `FUN_1405a0e30` / `FUN_1403d50b0` 语义（收尾更新 K）
- `K` 完整语义；`A` 的元素数量与实际参数值；`B` 的 `dim` 个元数据列语义
- `FUN_14059efb0`（57 处）/ `FUN_14059f030`（44 处）的调用者语义（遍布 `FUN_1403a*` / `FUN_1403b*` / `FUN_140587*` / `FUN_14083fe20`）
- **`ctx->base` 是否即 `ipdata_pole_adata`**（`mode == 4` 路径直接用 `rdi = ctx->base` ⟹ **高度可能**）
- `FUN_1405edb32` 与 `FUN_1405edb00` 确切关系；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义
- 11 种类型码确切语义；197 个偏移对应参数语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类

---

## 第六十七轮（2026-04）

**主题**：`K` 的 ID 分配语义、`ctx->base` 确证与「同址调用」判定法

### 核心成果
1. **★★★ `FUN_1405a0e30(obj, out)` = 「分配第一个空闲 ID」**（458 B）⟹ 断言行 **91 / 97 / 99**（三个断言串全部 = `com\eng\ipdata_pole_adata.cc` @ `0x140064FE0`）
   ```c
   int* FUN_1405a0e30(ipdata_pole_adata* obj, int* out) {
       int n = (obj->K.end - obj->K.begin) / 4;        // K.count
       std::vector<int> cnt(n + 1, 0);                 // memset(0)
       for (int i = 0; i < n; i++) {
           int id = obj->K[i];
           assert(id != 0);                            // 行 91 ⟹ ID 从 1 开始
           if ((size_t)(id - 1) < cnt.size()) cnt[id - 1]++;
       }
       assert(cnt.size() != 0);                        // 行 99
       int i = 0;
       while (i < cnt.size()) { if (cnt[i] == 0) break; assert(cnt[i] < 2); i++; }  // 行 97 ⟹ ID 唯一
       *out = i + 1;                                    // ★★ 1-based 空闲 ID
       return out;
   }
   ```
   - 断言 91 `K[i] != 0` ⟹ **ID 从 1 开始** / 断言 97 `cnt[i] < 2` ⟹ **ID 唯一** / 断言 99 `cnt` 非空
   - **★ 最小空闲 ID + 唯一性校验双重功能** ⟹ O(n) 空间与时间
2. **★★★ `FUN_1403d50b0` = `std::vector<int32>::insert(pos, value)`**（157 B）⟹ 签名 `int32** (vec* rcx, int32** out rdx, int32* pos r8, int32* value r9)`
   - 三条路径：**快速**（`pos == end` ⟹ 无拷贝）/ **一般**（`memmove` 后移）/ **满**（`FUN_14024a170` realloc）
3. **★★★ `K` 的完整语义 = 「按 `A` 索引排序的 ID 列表」** ⟹ `K[i]` = `A[i]` 对应的 ID ⟹ **K 与 A 平行**
   - 收尾流程：`new_id = FUN_1405a0e30(obj,&tmp)` ⟹ `pos = K.begin + rbp*4` ⟹ `FUN_1403d50b0(&K,&out,pos,&new_id)` ⟹ 返回 `rbp`
   - **三向量关系**：`K[i] ⟷ A[i] ⟷ B[dim*i+0..dim*i+dim-1]` ⟹ 平行索引 `i`
   - **三种查询**：按 ID 查值（`FUN_1405a13b0`+`FUN_14059efb0`）/ 按 ID 查元数据（+`FUN_14059f030`）/ 按值范围查（**未发现调用点**）
4. **★★★ `ctx->base` 确证 = `ipdata_pole_adata`**（`mode == 4` 路径）
   - `FUN_1405edb00` 内 `rdi`（= `ctx->base`）访问偏移：`+0x04`(1) / `+0x08`(1) / `+0x0C`(1) / `+0x10`(1) / **`+0x18`(1)=A.begin** / **`+0x48`(1)=dim**
   - **6 个偏移全部落在 `+0x00..+0x48`** ⟹ 完全吻合 ✓✓✓
   - **`ctx->base` 是多态基址** ⟹ `mode` 决定实际类型
   - 排除项：`[rbx + 0x8]` ×229 ⟹ `rbx` = `out` 指针 ⟹ `out_t.mode`
5. **★★★ 「同址调用」= `.pdata` 拆分条目的铁证** ⟹ **§3.65 遗留解决**
   - **判定法**：若两个 `.pdata` 条目共享 `call` 指令地址 ⟹ 同一函数的拆分条目
   - **理论依据**：条目描述 `[begin,end)` ⟹ 可重叠 ⟹ 拆分原因：PGO 热冷分离 / `__try` SEH / 超长函数分段
   - **12 组同函数拆分**，含 **`FUN_1405edb00` / `FUN_1405edb32` 共享 `0x1405ef0b8` / `0x1405ef0f3`** ⟹ **确证同函数** ✓✓✓
   - 其余 11 组：`FUN_1403af440/49e/4ae`、`FUN_1403af8e0/fa4d`、`FUN_1403af6ac/701`、`FUN_1403acaa0/cbcc`、`FUN_1403b3650/367b`、`FUN_1403be9b0/ea0a/ea41`、`FUN_1403beb40/eb9f`、`FUN_1403bd3ad/bcfc0`、`FUN_140596dc0/dc7/ddf/f44`、`FUN_140587860/889/8f0`、`FUN_140587960/989/9cd`
6. **★ 调用者真实数量（去重后）**：
   - `FUN_14059efb0`：57 处 / **35 个 `.pdata` 条目** ⟹ 实际约 **12-15 个函数**
   - `FUN_14059f030`：44 处 / **32 个条目** ⟹ 实际约 **10-14 个函数**
   - **三大 ID 消费者**：`FUN_14083fe20`（**8 处**，参数编解码器）/ `FUN_1403bcfc0`（**7 处**）/ `FUN_1403af440`（**6 处**）

### 方法教训（★ 重要）
- **★ 「同址调用」是 `.pdata` 拆分的可靠信号** ⟹ 调用指令不会在拆分边界重复 ⟹ 共享调用地址 ⟹ 同一函数
- **★ 统计「调用数」时必须按真实函数去重** ⟹ 35 个条目 ≠ 35 个函数 ⟹ 实际约 12-15 个
- **★ 计数数组 + `assert(cnt[i] < 2)` ⟹ 唯一性校验** ⟹ 比 bitmap 多一层保证
- **★ `lea r8d, [rax - 1]` ⟹ 1-based → 0-based 转换** ⟹ 与 `*out = i + 1` 配对
- **★ 「局部 vector + memset + delete」的临时缓冲区模式** ⟹ 用于 O(n) 辅助计算
- **★ `ctx->base` 的字段访问偏移集合是类型判定的强证据** ⟹ 6 个偏移全部吻合 `ipdata_pole_adata`

### 设计意图（反推）
- **为什么用计数数组而非 bitmap / free-list？** —— 计数数组 ⟹ O(n) 空间 ⟹ 精确统计使用次数；**断言 `cnt[i] < 2`** ⟹ 强不变式 ID 唯一；**找第一个 `cnt[i] == 0`** ⟹ **最小空闲 ID** ⟹ ID 紧凑分配；**bitmap** 更省空间但无法检测重复 ID；**free-list** O(1) 但不保证最小 ID ⟹ ID 稀疏；⟹ 计数数组 = **「最小空闲 ID + 唯一性校验」双重功能**；n 很小（几十）⟹ O(n) 可接受
- **为什么 K 与 A 平行而非独立索引？** —— 同索引 ⟹ 零间接；插入位置相同 ⟹ 一次 memmove 保持平行性；**K 是「ID → 索引」映射，A 是「索引 → 值」映射** ⟹ 两跳查询；**不用 `std::map`** ⟹ 节点分散缓存不友好；平行数组 ⟹ 连续内存；且 **A 需保持升序**（支持范围查询）⟹ map 无法提供
- **为什么 `ctx->base` 是多态基址？** —— `mode` 是「容器类型标签」；`FUN_1405edb00` 按 `mode` 分派 ⟹ 同一套游标遍历支持多种容器；**设计模式**：多态访问器 + 标签分派 ⟹ 统一「指针追逐」接口；**代价**：类型安全靠运行时 `mode` 检查与断言
- **为什么 `.pdata` 拆分？** —— PGO 热冷分离 / `__try` SEH / 超长函数分段；`FUN_1405edb00`（8,244 B，197 个 case）⟹ 超长函数；`FUN_1403af440/49e/4ae` 间隔仅 0x5E/0x10 ⟹ 极小条目 ⟹ SEH 或对齐填充

### 仍未还原
- `ipdata_pole_adata` 的 `+0x4C` 之后字段；`A` 的元素数量与实际参数值；`B` 的 `dim` 个元数据列语义
- `ctx->base` 在其他 `mode` 下的类型；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义
- `FUN_1405edb32` 的精确 `.pdata` 范围；11 种类型码确切语义；197 个偏移对应参数语义
- `FUN_14083fe20` / `FUN_1403bcfc0` / `FUN_1403af440` 完整语义（三大 ID 消费者）
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80` 相邻访问器
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- **「按值范围查」路径**（升序 A 支持二分 ⟹ 但未发现调用点）

---

## 第六十八轮（2026-04）

**主题**：`FUN_14083fe20` 参数插值器 —— 双向查找表、归一化断言与 `Container` 布局

### 核心成果
1. **★★★ 模块归属确证** ⟹ `FUN_14083fe20`（746 B）的 **5 个断言字符串全部 = `com\eng\param_interpolators.cc`**（`0x14008C760`）⟹ 与 §3.60 的 `FUN_140841440`（行 362）**同模块** ✓
2. **★★★ `FUN_14083fe20` = 「逆映射表构建器」** ⟹ 源表 `A`=关键帧位置 / `B[0]`=关键帧值（`dim=3`）⟹ 目标表 `A`=关键帧值 / `B[0]`=关键帧位置（`dim=1`）⟹ **双向查找表**
3. **★★★ 5 个断言（行 300/301/302/308/309）**：`A.count != 0` / **`A[0] == 0.0f`** / **`A[last] == 1.0f`** / **`A[i] > A[i-1]`** / **`ΔB×Δp > 0.0f`**
4. **★★★ 归一化常量确证** ⟹ `1.0f` @ **`0x140016FDC`** ⟹ **与 §3.60 的 clamp 常量同一地址** ✓✓✓ ⟹ 源 `A` 是 **0..1 归一化关键帧位置** ⟹ 0..1 归一化是全模块约定
5. **★★★ `ipdata_pole_adata` 大小修正 = `0x50` B（80 B）** ⟹ `+0x4C`/`+0x4D` 两个 `uint8` 标志 + `+0x4E`/`+0x4F` 填充 ⟹ **修正 §3.66 的「合计 0x4C」**
   - 证据：`target` 占 `+0x10..+0x5F`，`work` 占 `+0x60..+0xAF` ⟹ 各 0x50 B；`movzx eax, byte ptr [r15+0x4c]` / `[r15+0x4d]` 拷贝
6. **★★★ `Container` 布局完全确定**（`r14`）：
   | 偏移 | 大小 | 语义 |
   |---|---|---|
   | `+0x00` | 8 | **vtable `0x14008C8C0`** |
   | `+0x08` | 1 | **flag = 0** |
   | **`+0x10`** | **0x50** | **目标 `ipdata_pole_adata`**（dim=1，由 `FUN_14059e430` 初始化） |
   | **`+0x60`** | **0x50** | **工作 `ipdata_pole_adata`**（源副本，dim=3） |
   | **`+0x78`** | 8 | **`work.A.begin`**（`0x60+0x18` ✓） |
   | **`+0x80`** | 8 | **`work.A.end`**（`0x60+0x20` ✓） |
   | **`+0xB0`** | 4 | **`v0 = interp(0.0f)`** |
   | **`+0xB4`** | 4 | **`v1 = interp(1.0f)`** |
7. **★★ `FUN_14059ff60(obj, x, dim=3)` = 「线性插值查询」** ⟹ `v0 = interp(0.0f)` / `v1 = interp(1.0f)` ⟹ `Δp = v1 - v0` = 总跨度
8. **★★ 单调性断言** ⟹ `ΔB × (v1 - v0) > 0.0f` ⟹ **保证逆映射单调** ⟹ 值域与位置域同向 ⟹ 逆映射存在且唯一
9. **★ 深拷贝三向量** ⟹ `K` 用 `memmove`（`FUN_14146e050` 内联）/ `A`、`B` 用 `FUN_14024af50`（vector copy）/ `dim`、`+0x4C`、`+0x4D` 逐字段
10. **★ 目标表 `dim = 1` 且 `flag = 0`** ⟹ 与 §3.66 的「`0x11e` 路径断言 `dim == 1`」一致 ✓ ⟹ **不允许覆盖已有值** ⟹ 允许重复值
11. **★ 源/目标角色互换表**：
    | 项 | 源表（`work`，dim=3） | 目标表（`target`，dim=1） |
    |---|---|---|
    | `A` | 关键帧**位置**（0..1，升序） | 关键帧**值**（升序） |
    | `B[dim×i+0]` | 关键帧**值**（第 0 列） | 关键帧**位置**（唯一列） |
    | 语义 | **位置 → 值**（encode） | **值 → 位置**（decode） |
    - **双向查找表**：`encode: x ∈ [0,1] ⟹ B[dim×find(A,x)+0]`；`decode: y ⟹ B[1×find(A,y)+0]`
    - **与 §3.58 的 `FUN_140841440` `decode(x) = vec[floor((n-1)×clamp(x,0,1)+0.5)]` 是同一思想的两种实现** ⟹ §3.58 均匀网格 vs §3.68 非均匀关键帧

### 方法教训（★ 重要）
- **★ 「最大消费者」是理解数据流的关键** ⟹ `FUN_14083fe20`（8 处调用）揭示了 `A`/`B` 的真实语义
- **★ 断言常量地址跨模块复用** ⟹ `1.0f` @ `0x140016FDC` 在 §3.60 与 §3.68 都出现 ⟹ 0..1 归一化是全模块约定
- **★ 「两个 `ipdata_pole_adata` 相邻」⟹ `Container` 复合对象** ⟹ `+0x78 == +0x60+0x18` 是布局验证的强证据
- **★ 断言行号递增顺序 ⟹ 源码顺序** ⟹ 300 → 301 → 302 → 308 → 309
- **★ `dim` 差异（3 vs 1）揭示「只取第 0 列」** ⟹ 源表 3 列元数据 ⟹ 目标表只保留主值
- **★ `flag = 0` ⟹ 允许重复值** ⟹ 逆映射是一对多

### 设计意图（反推）
- **源表 `dim = 3` 而目标表 `dim = 1`**：源表 3 列元数据（**可能是「值/斜率/曲率」或「左值/中值/右值」**）⟹ 目标表只取第 0 列（`xor r8d, r8d` ⟹ `j = 0`）⟹ **只保留主值**；`dim = 1` ⟹ 退化为「每值一个位置」；**推测**：源表 3 列 = **三次样条或分段插值的三个系数**
- **断言 `A[0] == 0.0f` 且 `A[last] == 1.0f`**：归一化约定 ⟹ 关键帧位置固定 `[0, 1]`；**零点基准** ⟹ 保证 `interp(0.0f)` 有定义；**上界基准** ⟹ 保证 `interp(1.0f)` 有定义；端点值 `v0`/`v1` = 「完整跨度」插值结果 ⟹ `Δp = v1 - v0` = 总跨度；**单调性断言 `ΔB × Δp > 0`** ⟹ 保证逆映射单调 ⟹ 逆映射存在且唯一
- **`flag = 0`（不允许覆盖）**：即使目标 `A` 已有相同值也插入新条目 ⟹ **允许重复值** ⟹ 多个关键帧位置可能映射到同一值；**逆映射是一对多**；插入算法用 `A[i] > value` 找位置 ⟹ 相同值被插到其后；**保持稳定性** ⟹ 不覆盖已有条目 ⟹ 保留所有关键帧
- **`K` 用 `memmove` 而 `A`/`B` 用 `vector copy`**：`K` ⟹ trivially copyable ⟹ 编译器内联为 `operator new` + `memmove`；`A`/`B` 用通用 `FUN_14024af50`；**内联决策由编译器启发式决定**
- **先深拷贝源表再构建逆映射**：源表 `src` 可能共享 ⟹ 深拷贝到 `work` ⟹ 避免修改源数据；**`work` 是「私有工作副本」** ⟹ 「copy-on-write」的简化版 ⟹ 构造时一次性拷贝；目标表 `target` 全新构建 ⟹ 不继承源表内容

### 仍未还原
- `FUN_14059ff60(obj, x, dim)` 完整语义（**核心插值算法**）；`FUN_14059e430` 语义（目标表初始化）
- `ipdata_pole_adata` 的 `+0x4C`/`+0x4D` 两个 `uint8` 标志语义；源表 `B` 的 3 列各自语义
- `Container` 的 `+0xB8` 之后字段；vtable `0x14008C8C0` 的虚函数表内容；`FUN_14083fe20` 的调用者
- `ctx->base` 在其他 `mode` 下的类型；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义
- 11 种类型码确切语义；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义（另两大 ID 消费者）
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- 「按值范围查」路径（升序 A 支持二分 ⟹ 但未发现调用点）

---

## 第六十九轮（2026-04）

**主题**：`ipdata_pole_adata` 插值内核 —— 三种插值模式、`logf`/`powf` 确证与数学原理

### 核心成果
1. **★★★ 核心插值公式确证** ⟹ `result = (1-t)×B[dim×i+j] + t×B[dim×(i+1)+j]` ⟹ **标准 lerp**
2. **★★★ 三种插值模式**（由 `+0x4C` / `+0x4D` 选择）：
   | `b4c` | `b4d` | `t`/`s` 公式 | 结果公式 | 类型 | 应用 |
   |---|---|---|---|---|---|
   | **0** | **0** | `t = (x-A[i])/(A[i+1]-A[i])` | `(1-t)×B[i] + t×B[i+1]` | **线性 lerp** | 一般参数 |
   | **≠0** | **0** | `t = logf(x'/A[i]')/logf(A[i+1]'/A[i]')` | `(1-t)×B[i] + t×B[i+1]` | **对数域 lerp** | 位置域对数刻度 |
   | — | **≠0** | `s = (x-A[i])/(A[i+1]-A[i])` | `v0 × powf(v1/v0, s)` | **几何插值** | **音高/频率** |
3. **★★★ `FUN_14144aa50` 确证 = `logf`**（460 B，内联）⟹ 证据：`0.693115234375` ≈ ln2（12 位精度）/ `0.0625` 阈值 / atanh 变换 `(x-1)/(x+1)` / 指数分解 `shr ecx,0x17; sub ecx,0x7f` / `1/3`+`1/12` 级数系数 / **无外部 call**
4. **★★★ `FUN_14143c0a0` 确证 = `powf`**（3,766 B，双精度）⟹ 证据：`0x1401971AC` = **`0.6931471805599453`**（ln2）/ `0x1401971A4` = `1/3` / `0x1401971CC` = `1/6` / `0x140197210` = `1/12` / `0x1401971B4` = `88.72`（上溢）/ `0x1401971BC` = `-103.28`（下溢）/ `0x140197230` = `92.33`（2^128 的 log2）/ `cvtps2pd` 提升 / `call 0x141461250`×23
5. **★★★ 常量表**：`1e-30`（double epsilon @ `0x140063F10`）/ `1e10`（clamp 上界 @ `0x140028790`）/ `1e-10`（clamp 下界 @ `0x1400286EC`，实际 `1.000000013351432e-10f`）/ `1.0f`（@ `0x140016FDC`）
6. **★★★ `+0x4C` / `+0x4D` 语义还原** ⟹ **`b4c` = 位置域对数刻度标志** / **`b4d` = 值域几何插值标志**
7. **★★ 区间查找 = 线性扫描 O(n)**（非二分）⟹ `while (x >= A[i+1]) i++` ⟹ 关键帧数量少（< 16）⟹ 常数更小且分支预测友好
8. **★★ `FUN_1405a0330` / `FUN_1405a0510` 是互补对** ⟹ 入口断言 `b4d == 0` / `b4d != 0` ⟹ 断言行 **162/163/165/166** 与 **511/512/514/515**
9. **★ `FUN_1405a1290(obj, out, j)` = 提取 `B` 的第 `j` 列** ⟹ `out[i] = B[dim×i+j]` ⟹ 断言行 **354** ⟹ `max(A.count, 1)`
10. **★ `FUN_14059e430` = 默认构造** ⟹ 全部清零 + **`dim = -1`（未初始化标记）** + `+0x4C`/`+0x4D` 用 `mov word` 一次清零 ⟹ **容器 0x50 B 确证**
11. **★ `FUN_14059e470` = `operator==`** ⟹ **A/B 都逐元素 `ucomiss` float** / **K 用 `memcmp`** / `+0x4C`/`+0x4D` 逐字节 / **不比较 `dim`**（由长度隐含）/ 长度比较技巧 `xor r8,rax; test r8,-4`
12. **★ `mode` 语义**：`0` = 线性插值（越界 ⟹ `0.0f`）/ `3` = 返回端点值 / `4` = 断言失败 / 其他 = 线性插值
13. **★ 算法族（10 个函数）**：
    | 函数 | 大小 | 入口条件 | 作用 |
    |---|---|---|---|
    | `FUN_14059ff60` | 43 B | 断言 `dim == 1`（行 194） | 包装 ⟹ `FUN_1405a0330(obj,x,j=0,mode)` |
    | `FUN_1405a0330` | 473 B | `b4d == 0` | 查找区间 + lerp |
    | `FUN_1405a0510` | 543 B | `b4d != 0`（行 511） | 查找区间 + 几何插值 |
    | `FUN_1405a1000` | 253 B | `b4d == 0`（行 207） | `t` 计算（线性/对数） |
    | `FUN_1405a1210` | 343 B | `b4d != 0`（行 493） | 几何插值 `v0×powf(v1/v0,s)` |
    | `FUN_1405a1290` | 216 B | `j < dim`（行 354） | 提取 `B` 第 `j` 列 |
    | `FUN_14144aa50` | 460 B | — | **`logf`** |
    | `FUN_14143c0a0` | 3,766 B | — | **`powf`** |
    | `FUN_14059e430` | 50 B | — | 默认构造（`dim=-1`） |
    | `FUN_14059e470` | 268 B | — | `operator==` |

### 方法教训（★ 重要）
- **★ 运行时数学函数的识别靠「特征常量 + 算法结构」** ⟹ `logf`：`ln2` 近似 + atanh 变换 + 指数分解；`powf`：`ln2` 精确值 + 上/下溢阈值 + `cvtps2pd`
- **★ 「同一个值在多处出现」是常量池复用的证据** ⟹ `1.0f` @ `0x140016FDC` 在 §3.60（clamp）/ §3.68（归一化）/ §3.69（退化返回）三处复用
- **★ `b4c`/`b4d` 两个 `uint8` 标志控制算法分支** ⟹ 「位置域对数」与「值域几何」是两种不同的指数刻度需求
- **★ 线性扫描而非二分** ⟹ 关键帧数量少 ⟹ 常数更小 ⟹ **不要假设「有序 ⟹ 二分」**
- **★ `xor` + `test -4` 的长度比较技巧** ⟹ 低 2 位无关 ⟹ 一次判断长度相等
- **★ 退化保护返回 `1.0f`（右端点）** ⟹ 保证连续性

### 数学原理（★ 核心）
- **模式 1（线性）**：参数与位置线性关系（音量、滤波截止线性刻度）；最简单、最快、数值稳定；**局限**：对指数刻度参数（频率、音高）产生非均匀听感
- **模式 2（对数域 lerp）**：`t = log(x'/A[i]')/log(A[i+1]'/A[i]')` ⟺ `x' = A[i]' × (A[i+1]'/A[i]')^t`；**位置域本身是对数刻度**（`A` 存频率 ⟹ 关键帧位置按音程均匀）；**保持比例** `x'(t1)/x'(t2) = r^(t1-t2)` ⟹ 相对变化率恒定
- **模式 3（几何插值）**：`result = v0 × (v1/v0)^s`；**值域是指数刻度**（`B` 存频率/音高）；`log(result) = log(v0) + s×(log(v1)-log(v0))` ⟹ **对数域线性**；**★ 音高应用**：
  ```
  f(s) = f0 × (f1/f0)^s
  半音数 n(s) = 12 × log2(f(s)/f0) = s × 12 × log2(f1/f0) = s × n_total
  ```
  **⟹ 半音数线性插值** ⟹ **听感均匀** ✓✓✓ **与 §3.62 的断言字符串 `'semitone'`（`0x1400586F1`）呼应**
- **★ 模式 2 与模式 3 的对偶性**：模式 2 = **位置域**取对数（`x' = A[i]' × r^t`）；模式 3 = **值域**取对数（`v = v0 × r^s`）⟹ 组合覆盖所有指数刻度需求
- **★ `1e-30` epsilon**：span 退化保护；**极小阈值** ⟹ 只有真正退化才触发 ⟹ 正常浮点误差（~1e-7）不会误触发；退化返回 `t = 1.0f` ⟹ 取右端点 ⟹ **保证连续性**
- **★ `[1e-10, 1e10]` clamp**：`logf(0) = -∞` ⟹ 下界保护；`logf(1e38)` 接近 float 上限 ⟹ 上界避免溢出与精度损失

### 仍未还原
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源（由 `FUN_1405a0510` 传入 `B[dim×i+j]`/`B[dim×(i+1)+j]`）
- `FUN_141461250`（`powf` 的 23 处辅助函数）语义；`+0x4C`/`+0x4D` 在其他上下文的语义
- `mode` 完整值域；`FUN_1405a0330` 的其他调用者；`FUN_14059e580`（`operator==` 变体）与 `FUN_14059e610` 语义
- `ctx->base` 在其他 `mode` 下的类型；`mode` 各 bit 确切语义；`mode == 2` 最终状态语义
- 11 种类型码确切语义；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义（另两大 ID 消费者）
- 8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`
- `type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射
- §3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- 「按值范围查」路径（升序 A 支持二分 ⟹ 但实际用线性扫描）

---

## 第七十轮（2026-04）

**主题**：`ctx->mode` 语义完全还原 —— 枚举 0..13、「可遍历」过滤集 `{5,7,13}` 与 `out->mode` 分布

### 核心成果
1. **★★★ `ctx->mode` 是枚举 `0..13`，不是位掩码** ⟹ **修正 §3.65**
2. **★★★ `ctx->mode` 在 `FUN_1405edb00`（8,244 B）中只有一个读取点** ⟹ `0x1405edb45 mov ecx, dword ptr [r9+8]`
   - 入口 `0x1405edb18 cmp ecx, 6 / je 0x1405ef64e` ⟹ mode 6 快速路径
   - **整个函数不再重读** ⟹ **`mode` 在函数内不变** ⟹ 是「输入参数」而非「状态变量」⟹ **下一轮 `mode` 来自 `out->mode`** ⟹ 状态传递 ✓
3. **★★★ 10 个 `cmp ecx, N` 分派链**（`0x1405ef05a..0x1405ef57d`）：`4/5/6/7/8/9/10/11/12` + 入口 `6`
   - **线性链而非跳转表** ⟹ 值域小（0..13）⟹ **对比 L1/L2/L3 跳转表（§3.62：322/89/197）**
   - **★ 推论**：**值域 ≤ 16 ⟹ 线性链；值域 > 16 ⟹ 跳转表** ⟹ 编译器启发式
4. **★★★ `(mode & 5) == 5` 的允许集合 = `{5, 7, 13}`**
   - `5`=0b0101✓ / `7`=0b0111✓ / `13`=0b1101✓；其余 11 个值均 ✗
   - **★ `13` 是「未找到」标记**（§3.64 的 `type_code = 13`）⟹ 但**满足** `(mode&5)==5` ⟹ **「未找到」状态仍可继续遍历** ⟹ 与 §3.65 的「模式 B 初始 `{NULL, 13}`」完全吻合 ✓✓✓
   - **★ 设计技巧**：**用位掩码做快速过滤，用精确 `cmp` 做分派** ⟹ 枚举值编码时保证了「可遍历」集合的二进制特征
5. **★★★ `out->mode` 写入分布**（合计 236 次）：
   | mode | 次数 | 占比 | 语义 |
   |---|---|---|---|
   | **1** | **126** | 53.4% | **叶子/终值**（最常见） |
   | **4** | **51** | 21.6% | **中间节点** ⟹ `ipdata_pole_adata` |
   | **2** | **32** | 13.6% | 中间节点 |
   | 3 / 6 / 7 / 12 / 13 | 5 / 4 / 2 / 2 / 2 | — | `13` = 「未找到」 |
   | 5 / 8 / 9 / 10 / 11 | 各 1 | — | — |
   - **★ `out->mode` 从不写 `0`** ⟹ **0 只作为调用方的初始值** ⟹ `mode != 0` ⟹ 遍历已启动
6. **★★ 各 mode 路径的输出**：
   | mode | 路径 | 额外检查 | 输出 |
   |---|---|---|---|
   | **4** | `0x1405ef05a` | `v >= 0x1000` / `0x11d` / `0x11e` | **`1`** |
   | **5** | `0x1405ef107` | — | **`1`** 或 **`4`** |
   | **6** | `0x1405ef1bc` | 4 子分支 | **`1`** ×4 |
   | **7** | `0x1405ef2a1` | — | **`2`** |
   | **8** | `0x1405ef2e8` | — | **`9`** |
   | **9** | `0x1405ef349` | `cmp ebp, 7; ja` | `1`×5 / `2`×2 / `10`×1 |
   | **10** | `0x1405ef467` | `cmp ebp, 7; ja` | `1`×3 / `2`×4 |
   | **11** | `0x1405ef51d` | `cmp ebp, 1; jne` | **无输出** ⟹ 结束 |
   | **12** | `0x1405ef551` | 嵌套 `cmp ecx, 1` | **`1`** |
7. **★★ `mode == 11` 是终止条件** ⟹ `0x1405ef52d cmp ebp, 1 / jne 0x1405ee9bd` ⟹ **`ebp != 1` ⟹ 直接结束** ⟹ **无 `out->mode` 写入** ⟹ 保持原状
   - **`ebp` 语义**：mode 9/10 的 `cmp ebp, 7; ja` ⟹ **范围 0..7** ⟹ **`id` 的某个 3 位字段**
   - `mode == 11` 且 `ebp == 1` ⟹ 落入 `mode == 12` 检查 ⟹ **mode 11 ⟹ 12 的转换**
8. **★ `mode == 12` 的嵌套检查** ⟹ `0x1405ef57d cmp ecx, 1 / je` ⟹ **`ecx` 在此路径内被修改** ⟹ 嵌套分派
9. **★ `mode == 6` 有两条路径** ⟹ 入口快速路径（`0x1405edb18` → `0x1405ef64e`）+ 主分派路径（`0x1405ef1bc`，4 子分支全输出 `1`）⟹ **mode 6 是「叶子」的一种**
10. **★ `mode == 5` 的双输出** ⟹ `0x1405ef171` 输出 `1` / `0x1405ef19c` 输出 `4` ⟹ **「可能是叶子也可能是容器」的中间态**
11. **★ 游标 `r14d >= 6` 检查 8 处** ⟹ 与 §3.65 一致；**L1 索引上界 `0x141`（321）** ⟹ 与 §3.62 的 `id_type ∈ [1,322]` 一致

### 方法教训（★ 重要）
- **★ 「只有一个读取点」是判断参数 vs 状态变量的钥匙** ⟹ `ctx->mode` 只读一次 ⟹ 参数；`out->mode` 写多次 ⟹ 状态输出
- **★ 「位掩码过滤 + 精确 cmp 分派」是常见混合模式** ⟹ 不要因为看到 `and` 就断定是位掩码语义
- **★ 枚举值编码可以「刻意」满足掩码** ⟹ `{5,7,13}` 的二进制特征 = bit0+bit2 ⟹ 快速过滤
- **★ 「无 `out->mode` 写入」的路径是终止条件** ⟹ `mode == 11` + `ebp != 1` ⟹ 静默终止
- **★ 线性 `cmp` 链 vs 跳转表的选择反映值域大小** ⟹ 0..13 ⟹ 线性；322/89/197 ⟹ 跳转表
- **★ 修正旧结论要给出「旧结论的证据链」** ⟹ §3.65 的 `(mode&5)==5` 观察正确，但「位掩码」推断错误

### 设计意图（反推）
- **为什么 `mode` 用枚举而非位掩码？** —— `mode` 描述「`base` 指向的对象类型」⟹ 类型标签天然是枚举；14 个值覆盖 14 种对象类型/状态；编译器选择线性 `cmp` 链 ⟹ 值域小 ⟹ 分支预测友好；**对比 L1/L2/L3 跳转表** ⟹ 值域大 ⟹ 必须跳转表
- **为什么调用方用 `(mode & 5) == 5` 而非 `mode ∈ {5,7,13}`？** —— 单条 `and` + `cmp` ⟹ 2 条指令 ⟹ 比 3 次 `cmp` 更快；代价是语义不精确 ⟹ 但恰好筛出 `{5,7,13}` ⟹ **这三个值是「设计上可遍历」的** ⟹ 编码时特意满足该掩码；**★ `13 = 0b1101`** ⟹ 「未找到」但**仍可遍历** ⟹ **支持「先标记未找到，再继续深入」**
- **为什么 `out->mode` 从不写 `0`？** —— `mode = 0` 只作为调用方初始值 ⟹ 「尚未开始遍历」；第一次调用后必为 `1..13` ⟹ **`mode != 0` ⟹ 遍历已启动**；`mode = 1` 占 53.4% ⟹ 多数路径一次到位
- **为什么 `mode == 11` 无输出？** —— `ebp != 1` ⟹ 直接结束循环 ⟹ 不修改 `out` ⟹ 保持原状；**`mode == 11` 是「需要特定条件才能继续」的状态** ⟹ 条件不满足 ⟹ 静默终止 ⟹ 与「`id[cursor] == 0` ⟹ 结束」并列

### 仍未还原
- `mode` 各枚举值（0..13）的确切对象类型（仅 `4` = `ipdata_pole_adata` / `1` = 叶子 / `13` = 未找到 / `11` = 终止条件已确证）
- `ebp` 的语义（mode 9/10 的 `cmp ebp, 7` / mode 11 的 `cmp ebp, 1`）⟹ 可能是 `id` 的 3 位字段
- `mode == 6` 的入口快速路径（`0x1405ef64e`）语义；`mode == 12` 嵌套检查中 `ecx` 的来源
- `mode == 9` 输出 `10` 的条件（`0x1405ef458`）；`mode == 10` 的 4 个 `mode = 2` 分支
- `0x1405ee9bd`（循环结束 / 「未找到」标签）完整语义；`0x1405ef61f`（统一出口）与 `0x1405ef64e` 关系
- 游标 `r14d` 的初值与递增规则（已知上界 6）；`ctx->base` 在 mode 5/6/7/8/9/10/12 下的类型
- `FUN_1405edb32` 的精确 `.pdata` 范围；11 种类型码确切语义；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十一轮（2026-04）

**主题**：`ctx->base` 类型全表 —— 9 种 mode 的对象类型、3 个跳转表与 `id` 特殊值完整表

### 核心成果
1. **★★★ `ctx->base` 类型全表（9 种 mode）**：
   | mode | `ctx->base` 类型 | 元素 | 输出 mode | 特殊 id |
   |---|---|---|---|---|
   | **4** | **`ipdata_pole_adata`** | 0x50 | `1` | `0x11d`/`0x11e` |
   | **5** | **`std::vector<88 B>`（描述数组）** | 0x58 | `1`/`4` | `0x143`/`0x144` |
   | **6** | **`std::vector<int32>`** | 4 | `1` | `0x11d`/`0x11e`/`0x11f` |
   | **7** | **`std::vector<int32>`** | 4 | `2` | — |
   | **8** | **`std::vector<88 B>`（描述数组）** | 0x58 | `9` | — |
   | **9** | **12 B 元素数组 + 8 字段 + 跳转表** | 12 | `2`/`1`/`10` | `0x11B..0x122`（8） |
   | **10** | **32 B 元素 + 7 字段 + 跳转表** | 32 | `1`/`2` | `0x123..0x129`（7） |
   | **11** | **单值结构** | — | `1` | `0x12B`/`0x12C` |
   | **12** | **带索引表的复合结构** | — | `1`/`2` | `0xA3..0xA6`（4） |
2. **★★★ 3 个新跳转表**：mode 9（`0x1405efaf4`，8 case）/ mode 10（`0x1405efb14`，7 case）/ mode 12（4 个 `sub ecx, 1` 链式比较）
3. **★★★ `id` 特殊值完整表（17 个）**：`0x11d`/`0x11e`/`0x11f` / `0x11B..0x122`（8）/ `0x123..0x129`（7）/ `0x12B`/`0x12C` / `0x143`/`0x144` / `0xA3..0xA6`（4）
   - **★ 关键**：**`0x11d`/`0x11e` 在 mode 4、6、9 中都有，语义完全不同** ⟹ **`id` 特殊值不是全局枚举** ⟹ **是「相对当前 base 类型的字段选择器」**
4. **★★★ 修正 §3.70** ⟹ **`mode == 11` 实际输出 `mode = 1`**（并非无输出）⟹ `0x12B` ⟹ `base` / `0x12C` ⟹ `base + 4`；仅当 `ebp ∉ {0x12B, 0x12C}` 时终止
5. **★★★ 修正 §3.66** ⟹ 「`0x11d` ⟹ 取参数值 / `0x11e` ⟹ 取元数据」是 **mode 4 专属** ⟹ **mode 6 中 `0x11d`/`0x11e`/`0x11f` = 固定索引 0/1/2**
6. **★★ mode 5 ⟹ `vector<88 B>` 描述数组** ⟹ `1/88` 逆元 `0x2e8ba2e8ba2e8ba3` + `sar rdx, 4` ⟹ 与 §3.62 的「描述索引 `(off-0x70)/0x58`」完全吻合 ✓✓✓
   - `0x143`（323）⟹ `&desc[idx]`，`mode = 1`
   - `0x144`（324）⟹ `&desc[idx] + 8`，`mode = 4` ⟹ **描述的 `+0x08` 指向 `ipdata_pole_adata`** ⟹ 与 §3.62 的「`+0x08 == +0x10 == r9`」呼应 ✓
7. **★★ mode 9 ⟹ 「12 B 元素数组 + 8 字段」** ⟹ 断言 `(base+0x10) - (base+0x08) == 12` ⟹ **恰好一个 12 B 元素**；case 7 ⟹ `base+0x30` 的 `vector<32 B>` ⟹ `mode = 10`
8. **★★ mode 10 ⟹ 「32 B 元素 + 7 字段」** ⟹ `+0x04`/`+0x08`/`+0x0C` ⟹ `mode = 1`（叶子）；`+0x10`..`+0x1C` ⟹ `mode = 2`（中间节点）⟹ **与 §3.63 的「160 B 元素」同类**
9. **★★ mode 12 ⟹ 「带索引表的复合结构」** ⟹ `base[0]`（int32 类型 ID）/ `base+0x0C`（字段）/ `base+0x10`/`+0x18`（`vector<int32>`）⟹ **校验 `result+8 == base[0]`** ⟹ 取 `&vec[result+0x0C]`
   - 三个查找函数：`FUN_1405efed0`（§3.64 记 ×2）/ `FUN_1405e9c70`（`edx=base[0]`, `r8d=idx`）/ `FUN_1405e9d00`（`edx=ebp`）
10. **★ mode 5 vs mode 8 对比**：
    | 项 | mode 5 | mode 8 |
    |---|---|---|
    | base 类型 | `vector<88 B>` | `vector<88 B>` |
    | 额外检查 | `id[cursor+1] ∈ {0x143, 0x144}` | **无** |
    | 输出 | `mode = 1` / `mode = 4` | **`mode = 9`** |
    | 游标 | `+1` | 不变 |
    - **⟹ 同一数组，两种「解释深度」** ⟹ `mode` 携带「语义上下文」而非仅「类型」

### 方法教训（★ 重要）
- **★ 「同一 `id` 值在不同 mode 下语义不同」是相对选择器的特征** ⟹ 不要把 `id` 特殊值当全局枚举
- **★ 「无 `out->mode` 写入」的判断要检查所有子路径** ⟹ §3.70 漏看了 `0x12B`/`0x12C` 两条写入路径
- **★ 跳转表 vs 线性 `cmp` 的选择反映值域稠密度** ⟹ mode 9/10 稠密（`0x11B..0x122`）⟹ 跳转表；mode 12 稀疏（`0xA3..0xA6`）⟹ 减法链
- **★ 乘法逆元 + `sar` 是元素大小判定的可靠方法** ⟹ `0x2e8ba2e8ba2e8ba3` + `sar rdx, 4` ⟹ 88 B
- **★ `shl rdx, 5` ⟹ 32 B 元素** ⟹ 与 `sar rax, 5` 配对
- **★ `result+8 == base[0]` 校验 ⟹ 跨上下文类型安全** ⟹ 与 `(mode & 5) == 5` 同类

### 设计意图（反推）
- **为什么 `mode` 与 `id` 特殊值是两个正交维度？** —— `mode` ⟹ 「`base` 的类型」⟹ **决定如何解释 `id`**；`id` 特殊值 ⟹ 「取哪个字段」⟹ **语义依赖 `mode`**；**★ `0x11d` 在 mode 4 是 `&A[idx]`，mode 6 是 `&vec[0]`，mode 9 是 `base+0x08`** ⟹ **「相对字段选择器」**；**优势**：`id` 编码紧凑；**代价**：必须先确定 `mode` 才能解释 `id` ⟹ 强依赖状态机
- **为什么 mode 5 与 mode 8 都是 `vector<88 B>` 但输出不同？** —— mode 5 ⟹ 「描述的字段选择」；mode 8 ⟹ 「描述需要进一步解释」⟹ `mode = 9`；⟹ **`mode` 携带「语义上下文」而非仅「类型」**
- **为什么 mode 9/10 用跳转表？** —— case 是「字段偏移」的**稠密枚举**（连续 `0x11B..0x122` / `0x123..0x129`）⟹ **编译器识别出稠密值域 ⟹ 生成跳转表**；mode 12（稀疏小值域）⟹ 链式 `sub ecx, 1`
- **为什么 mode 12 需要 `result+8 == base[0]` 校验？** —— **确认查找结果属于同一上下文** ⟹ **防止跨上下文误用** ⟹ **运行时类型安全**；与 §3.65 的「`(mode & 5) == 5` 快速过滤」同类

### 仍未还原
- `mode` 0/1/2/3/13 的 `base` 类型（1/2/3/13 是输出值 ⟹ 作为输入的路径未出现 ⟹ 可能是终止态）
- mode 9 的 `base+0x00`/`+0x18`/`+0x28`/`+0x48` 字段语义；mode 10 的 `base+0x00` 与 `+0x04`..`+0x1C` 八个字段的确切类型
- mode 12 的路径 A（`0x1405ef648`）/ 路径 B（`0x1405ef642`）语义
- `FUN_1405efed0` / `FUN_1405e9c70` / `FUN_1405e9d00` 的完整语义（查找器）
- `ebp` 的来源（`id[cursor]` 的某个 16 位值 ⟹ 在 mode 9/10/11/12 中作为字段选择器）
- `0x1405ee9bd`（循环结束 / 「未找到」标签）与 `0x1405ef664`（mode 9 断言失败）语义
- `0x1405ef61f` / `0x1405ef61c`（两个统一出口）差异；`FUN_1405edb32` 精确 `.pdata` 范围
- 11 种类型码确切语义；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十二轮（2026-04）

**主题**：三个查找器 —— MSVC `_Tree` 节点布局精确还原、复合键 `×1000`、参数值提取器与 mode 12 终版布局

### 核心成果
1. **★★★ `FUN_1405efed0`（39 B）= 全局单例访问器**：`mov rax, [rip+0xff123d]` ⟶ `0x1415e1118`；NULL ⟹ 断言行 **3434**，字符串 `0x1400686f8` = **`'ptq\eng\param_ref.cc'`** ⟹ **与 §3.60 的 `FUN_1402f44c0`（行 55）同模块** ✓
2. **★★★ MSVC `std::_Tree` 节点布局精确确认（7 字段全部由代码确证）**：
   | 偏移 | 大小 | MSVC 字段 | 语义 |
   |---|---|---|---|
   | `+0x00` | 8 | `_Left` | 左子树 |
   | `+0x08` | 8 | `_Parent` | 父节点 |
   | `+0x10` | 8 | `_Right` | 右子树 |
   | `+0x18` | 1 | `_Color` | 红/黑 |
   | **`+0x19`** | 1 | **`_Isnil`** | **哨兵标志** |
   | **`+0x1C`** | 4 | **`_Myval.first`** | **键（int32）** |
   | **`+0x20`** | 4 | **`_Myval.second`** | **索引（int32）** |
   - **树头（16 B）**：`+0x00` = `_Myhead`；**`+0x08` = `head->_Parent` = 根节点**（`mov rax,[r8+8]`）
   - **★ 编译器优化指纹**：`add rax, 0x10` 后统一 `mov rax, [rax]` ⟹ **合并 `_Left`/`_Right` 读取** ⟹ 判定「`+0x00`=左 / `+0x10`=右」的可靠指纹
   - **`lower_bound` 语义**：候选 `_Isnil` ⟹ 0；`searchkey < 候选->key` ⟹ 0；`候选 == 树头` ⟹ 0；否则 `&vec16[候选->_Myval.second]`
3. **★★★ `FUN_1405e9c70`（133 B）= 树 B 查找，复合键 `key1 × 1000 + key2`**：
   - `imul r9d, edx, 0x3e8` + `add r9d, r8d` ⟹ **`searchkey = key1×1000 + key2`**
   - 树根 **`[obj+0x3AB8]`**；`key1` = 类型/上下文 ID，`key2` = 索引 ⟹ **约束 `key2 < 1000`**
   - 返回 `&vec16[idx]`，`vec16 = [obj+0x3A90]`，**16 B 元素**（`sar rax, 4`）
   - 越界 ⟹ `FUN_14022bff0`；未找到 ⟹ 返回 0
4. **★★★ `FUN_1405e9d00`（128 B）= 树 C 查找，单键**：树根 **`[obj+0x3AA8]`**；键 = `edx`；**与 `FUN_1405e9c70` 共用同一个 `vector<16 B>`** ⟹ 同一数据池，两种索引方式；**★ `nop dword ptr [rax+rax]`** ⟹ 循环对齐填充 ⟹ 两函数由编译器独立生成
5. **★★★ `FUN_1405e9d80`（365 B）= 参数值提取器**：`(obj /*rcx*/, id /*rdx*/, out /*r8*/) → (bool ok, float value)`
   - **类型码语义确定**：
     | 类型码 | getter | 值类型 | 转换 | 输出 |
     |---|---|---|---|---|
     | **1** | `FUN_1405ea970` | **float** | `movss xmm1` | 插值后 float |
     | **2** | `FUN_1405ed5d0` | **int32** | `cvtsi2ss` | 插值后 float |
     | **3** | `FUN_1405ea1c0` | **bool** | `flag != 0 ⟹ 1.0f` | **`1.0f`/`0.0f`（无插值）** |
     | 其他 | — | — | — | `0.0f`，`ok = false` |
   - **★ 类型码 3 不经插值器** ⟹ bool 参数无插值语义
   - **插值器调用链**：`FUN_1405ebb90(obj)` ⟹ 容器* → `FUN_140841650(容器+0x10, xmm1, r8b=1)`
   - **★ `1.0f`@`0x140016FDC`** ⟹ **与 §3.68 完全一致** ✓✓✓
   - **★ `r8b = 1` 恒为 1** ⟹ 可能是「需要 clamp」或「输入已归一化」
6. **★★★ 6×uint16 ID 逐 word 比较循环**：`r9 = obj - &buf`（**字节偏移**）⟹ `rax + r9 = obj + 2k` ⟹ **编译器把「两个数组并行遍历」优化成「单基址 + 偏移」**；`cmp r8d, 6; jb` ⟹ **独立确认 §3.62 的「id 是 6 个 word」** ✓✓✓
7. **★★ 递归 fallback = 「ID 规范化/逐级降级解析」**：`FUN_1405eb790(obj, &buf, id)` 生成规范化 ID；比较 `buf[0..5]` vs `obj[0..5]`；不匹配 ⟹ `FUN_1405e9d80(&buf /*新 obj*/, id, out)` ⟹ **以规范化 ID 重新查找** ⟹ 逐级收敛；**未做显式深度限制** ⟹ 依赖 `FUN_1405eb790` 单调性（推断）；**与 §3.63 的「8 B 通配键」呼应**
8. **★★★ mode 12 路径 A/B/C 全部 `mode = 2`**：
   | `ebp` | 十进制 | 路径 | 输出 `out->ptr` | 输出 mode |
   |---|---|---|---|---|
   | `0xA3` | 163 | **A** | `base + 0x04` | **`2`** |
   | `0xA4` | 164 | **B** | `base + 0x08` | **`2`** |
   | `0xA5` | 165 | **C** | `base + 0x0C` | **`2`** |
   | `0xA6` | 166 | **D** | `&vec[result+0x0C]` | `1` |
   | 其他 | — | 通用 | `&vec[result+0x0C]` | `1` |
   - **mode 12 的 `base` 终版布局**：`+0x00` int32 类型 ID / `+0x04`/`+0x08`/`+0x0C` 三个 `mode=2` 子引用 / `+0x10`/`+0x18` `vector<int32>`
   - **★ `0xA6` ⟹ 树 B 复合键 `base[0]×1000+(id[cursor]-0x1000)`；其他 ⟹ 树 C 单键 `ebp`** ⟹ **`ebp` 在通用路径充当 `type_id`**
9. **★★ 16 B 元素布局**：`+0x08` int32 = **冗余 type_id**（校验 `== base[0]`）/ `+0x0C` int32 = **索引** / `+0x00` 8 B 未知 ⟹ **「(type_id, index) 映射表」** ⟹ 冗余 `type_id` 提供**跨树/跨上下文二次校验**
10. **★★ mode 6 快速路径 = 「原样传递」**：`0x1405ef64e movups xmm0,[r9]; movups [rdx],xmm0` ⟹ **16 B 整体复制** ⟹ 不解析、不索引、不校验；`movups` 而非 `movdqa` ⟹ 未对齐；触发条件在函数入口 `cmp ecx, 6` 之前
11. **★ 三个新断言全部 `ptq\eng\param_ref.cc`**：`0x1405efee5` 行 **3434**（单例 NULL）/ `0x1405ef664` 行 **3022**（mode 9 尺寸）/ `0x1405ef676` 行 **2970** ⟹ **行号跨度 55→2970→3022→3434** ⟹ `param_ref.cc` 至少 3434 行

### 方法教训（★ 重要）
- **★ ★ 修正 §3.67 的 `.pdata` 判定法**：
  | 判据 | 结论 |
  |---|---|
  | **共享 `call` 指令地址** | **⟹ 同一函数的拆分条目**（强证据） |
  | **仅 `end == next.begin`** | **⟹ 不足以判定** ⟹ 可能是相邻独立函数 |
  - **本轮实例**：`FUN_1405e9d00`（128 B 树查找）与 `FUN_1405e9d80`（365 B 值提取）`end == next.begin` ⟹ 链式展开为 493 B ⟹ **但语义完全独立** ⟹ `ret` 在 `0x1405e9d79`，入口在 `0x1405e9d80` ⟹ **无控制流连通**
- **★ `add rax, 0x10` + `mov rax, [rax]`** ⟹ MSVC `_Tree` 的 `_Left`/`_Right` 合并读取指纹
- **★ `head->_Parent` = 根节点** ⟹ MSVC `_Tree_header` 的标准布局
- **★ 复合键 `imul` 而非 `shl`** ⟹ 乘数非 2 的幂
- **★ `add rcx,rcx; lea rax,[rdx+rcx*8]`** ⟹ `idx×16` ⟹ 编译器用 `add` 代替 `shl`
- **★ `r9 = obj - &buf` 字节偏移 + `rax + r9`** ⟹ 两个数组并行遍历的单基址优化
- **★ `movups` vs `movdqa`** ⟹ 对齐性判据
- **★ `nop dword ptr [rax+rax]`** ⟹ 循环入口对齐填充 ⟹ 独立生成（非内联复制）的指纹

### 设计意图（反推）
- **为什么用「复合键 `×1000`」而非嵌套 `map<pair<int,int>,int>`？** —— 嵌套 map ⟹ 键 8 B ⟹ 节点 40 B ⟹ 两次 `cmp`；**复合键 ⟹ 键 4 B ⟹ 节点 36 B ⟹ 单次 `cmp`**；**节点小 10%，比较次数减半**；**代价**：`key2 < 1000` 硬约束 + `imul` 3 周期；**结论**：**索引空间 < 1000 时复合键优于嵌套 map** ⟹ Pianoteq 参数索引确实 < 1000
- **为什么树 B（复合键）与树 C（单键）并存？** —— 树 C ⟹ `type_id ⟹ vec16 行号`（一级）；树 B ⟹ `(type_id, index) ⟹ vec16 行号`（二级）；**共用 `vector<16 B>`** ⟹ 同一数据池，两种索引 ⟹ 空间换时间
- **为什么 16 B 元素要冗余存储 `type_id`？** —— `lower_bound` 校验虽充分（`searchkey < 候选->key ⟹ 0`），但**树 C 与树 B 共用 `vector<16 B>`** ⟹ 不同树的行号可能指向同一行 ⟹ 行内 `+0x08` 提供**二次校验** ⟹ 防止「树 A 查到树 B 的行」⟹ **跨树/跨上下文误用保护** ⟹ 与 §3.65 的「`(mode & 5) == 5` 快速过滤」同类的多层运行时类型安全
- **为什么 `FUN_1405e9d80` 需要递归 fallback？** —— `FUN_1405eb790` 生成规范化 ID；比较 `buf` vs `obj` 的 6 个 word；不匹配 ⟹ 以 `buf` 为新 obj 重试 ⟹ **「ID 继承/通配解析」**（§3.63 的「8 B 通配键」）；每轮 ID 推向「更具体」⟹ 有限步收敛 ⟹ **未做显式深度限制** ⟹ 依赖 `FUN_1405eb790` 单调性
- **为什么类型码 3（bool）不经插值器？** —— bool 只有 0/1 两态 ⟹ 插值无意义；`FUN_1405ea1c0` 返回 bool + `flag` ⟹ **双重校验**（`al` = 读取成功，`flag` = 实际值）；**`mov byte ptr [rsp+0x20], bl` 先清零** ⟹ 防止失败时 `flag` 残留

### 仍未还原
- `ebp` 的确切来源（通用路径中充当**树 C 的键** ⟹ 可能是 `id` 的某个 word）
- `FUN_1405eb790` 完整语义（ID 规范化器，生成 6×uint16）
- `FUN_1405ebb90` 完整语义（返回容器对象，`+0x10` 传给插值器）
- `FUN_1405ea1c0` / `FUN_1405ed5d0` / `FUN_1405ea970` 三个 getter 的完整签名与内部实现
- `FUN_140841650` 完整语义（插值器入口，第三参数 `r8b=1` 含义）
- `0x1405ef676`（断言行 2970）触发条件；mode 6 快速路径（`0x1405ef64e`）触发条件
- `16 B` 元素的 `+0x00` 8 B 字段语义；树 B / 树 C 的插入与删除代码
- `FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种语义
- `mode` 0/1/2/3/13 的 `base` 类型；mode 9 的 `base+0x00`/`+0x18`/`+0x28`/`+0x48` 语义
- mode 10 的 `base+0x00` 与 `+0x04`..`+0x1C` 八个字段确切类型
- `FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十三轮（2026-04）

**主题**：完整参数读取链 —— `V2U` 归一化器、`0xA6` 通配占位符、`mode` 1/2/3 类型语义与 `FUN_1405edb00` 真实签名

### 核心成果
1. **★★★ `FUN_140841650`（740 B）= `V2U`（Value → Unit）归一化器**：`(obj /*rcx*/, v /*xmm1*/, clamp /*r8b*/) → u /*xmm0*/`
   - **诊断字符串**：`'_controlfp: '` / **`'ouch V2U ! '`**（★ 函数名标识）/ `', v='` / `' u='` / `' cl='` / `'fpu flags: '`
   - **完整数学语义**：
     ```c
     float V2U(Container* c, float v, bool clamp) {
         float u  = c->vtable[4](c, v);       // u = normalize(v)
         float lo = c->vtable[1](c);          // min()
         float hi = c->vtable[0](c);          // max()
         if (v < lo) goto out;  if (hi < v) goto out;
         if (!(0.0f <= u && u <= 1.0f)) {
             report("_controlfp: "); report("ouch V2U ! "); report(lo); report(hi);
             report(", v="); report(v); report(" u="); report(u); report(" cl="); report(clamp);
             report("fpu flags: ");
             if (-8.14e20 > (double)fabsf(u))        u = 0.0f;   // ★ 恒假 ⟹ 死代码
             if (-8.14e20 > (double)fabsf(1.0f - u)) u = 1.0f;   // ★ 恒假 ⟹ 死代码
             assert(0.0f <= u && u <= 1.0f);         // ★ 断言行 121 @ param_interpolators.cc
         }
     out:
         if (v == c->vtable[1](c)) u = 0.0f;        // ★ 端点吸附
         if (v == c->vtable[0](c)) u = 1.0f;
         if (clamp) { if (0.0f > u) u = 0.0f; else u = min(1.0f, u); }
         return u;
     }
     ```
   - **★ 死代码**：`comisd xmm3(-8.14e20), xmm1((double)|u|); jbe` ⟹ 恒真 ⟹ `xorps xmm6,xmm6` / `movaps xmm6,xmm7` 永不执行 ⟹ 原代码可能是 `fabs(u) < EPS`
2. **★★★ vtable 布局独立确认（与 §3.60 完全吻合 ✓✓✓）**：
   | 索引 | 偏移 | 语义 | §3.60 |
   |---|---|---|---|
   | 0 | `+0x00` | **max()** | `0x140840A20` ✓ |
   | 1 | `+0x08` | **min()** | `0x140840A70` ✓ |
   | 2 | `+0x10` | 析构 | `FUN_140840240` ✓ |
   | 3 | `+0x18` | 往返校验 | `FUN_140840ED0` ✓ |
   | **4** | **`+0x20`** | **V2U（归一化）** | **`0x140841940` `encode`** ✓ |
   | 5 | `+0x28` | U2V（反归一化） | `FUN_140841440` `decode` ✓ |
3. **★★★ `FUN_1405ebb90`（46 B）= 单例 + 尾调用**：`jmp FUN_1405ebb10(singleton, obj)` ⟹ **尾调用** ⟹ 「在全局单例中查找 obj 对应的容器」；断言行 3434 ⟹ 与 `FUN_1405efed0` 同一单例 ✓
4. **★★★ `FUN_1405eb790`（781 B）= ID 规范化器**：`(obj, out /*12 B*/, id) → out`；三个分支：
   - **A**：`id[0] == 6` 且 `id[1]-0x1000 ∈ [0,3]`（断言 679）⟹ `obj+0x17B0` 的 `vector<int32>[id[1]-0x1000]` ⟹ `FUN_1405f28a0` ⟹ 12 B ID
   - **B**：`id[0] ∉ {6, 0x96}` ⟹ **恒等变换**（原样复制 12 B）
   - **C**：`id[0] == 0x96` 且 `id[1]-0x1000 ∈ [0,2]` ⟹ 树 C 查 `id[2]` ⟹ `FUN_1405f27e0` ⟹ **两轮占位符填充**
   - **D**：`tmp2 == {0x96, 0xA6, 0}` ⟹ 树 B 查 `(obj[id[1]*40 - 0x26698], tmp2[5]-0x1000)` ⟹ `FUN_1405f3dc0`
   - **★ `0xA6`（166）= 通配占位符**：第一轮写入 ID 首个 0 位置 ⟹ 第二轮替换为 `vec16[+0x04] + 0x1000`
   - **★ 40 B 元素数组**：`obj + id[1]*40 - 0x26698` ⟹ **新的元素大小**
5. **★★★ `mode` 1/2/3 的真实语义（重大修正 §3.71）**：
   | mode | **指针类型** | bool 转换 | int32 getter | float getter |
   |---|---|---|---|---|
   | **1** | **`float*`** | `val != 0.0f`（NaN ⟹ true） | 断言 579 | **✓** |
   | **2** | **`int32*`** | `val != 0`（`setne`） | **✓** | 断言 579 |
   | **3** | **`uint8*`** | 直接复制 | 断言 579 | 断言 579 |
   - **★ 修正 §3.71**：「mode 10 的 `+0x10`..`+0x1C` ⟹ `mode = 2`（中间节点）」**✗** ⟹ **是 `int32*` 叶子**；「mode 6 ⟹ `mode = 1`」**✗** ⟹ 应为 `mode = 2`
   - **`mode` 是「动态类型标签」而非「树深度」**
6. **★★★ `FUN_1405edb00` 真实签名**：
   ```c
   Ctx* FUN_1405edb00(uint16_t id[6] /*rcx*/, Ctx* out /*rdx*/, int* cursor /*r8*/, Ctx cur /*r9*/);
   ```
   - **`rcx` = ID 数组（6×uint16）** ⟹ **不是「对象」**
   - **`r8` = `&out->mode`** ⟹ **`out+0x08` 字段复用为「游标」** ⟹ **遍历中 = 游标；遍历后 = mode**（★★★ 修正 §3.70/§3.71）
   - **`r9` = cur（16 B）** ⟹ 上一轮的 `out`；**返回 `rax` = out 指针**
   - **循环条件**：`id[cursor] == 0` 或 `cursor >= 6` ⟹ **最多 6 轮**
   - **初始 `cur = {ptr = ctx->base, mode = 0}`** ⟹ **`mode` 0 = 初始态**，`base` = `ctx->obj`
   - **`(ctx+0x08 & 5) == 5` 校验** ⟹ §3.65 允许集 `{5, 7, 13}` 的第二处实例
7. **★★ `id[0] == 0x49`（73）⟹ 默认 `true`；`0x4a`（74）⟹ 默认 `false`** ⟹ 条件 `id[1..4] == 0` ⟹ **「裸类型 ID」触发默认值** ⟹ **仅 bool getter 有此机制**
8. **★★ 16 B 元素（`vec16`）四字段全部确定**：
   | 偏移 | 语义 | 用途 |
   |---|---|---|
   | **`+0x00`** | **值 / 种子** | `FUN_1405f3dc0` 输入 |
   | **`+0x04`** | **索引基准** | `+ 0x1000` ⟹ 替换 `0xA6` |
   | **`+0x08`** | **类型 ID** | 二次校验（§3.72） |
   | **`+0x0C`** | **索引** | `&vec[idx]`（§3.71） |
9. **★★ 六个新断言 / 四个模块**：
   | 地址 | 行 | 模块 | 条件 |
   |---|---|---|---|
   | `0x1405eba79` | **679** | `param_ref.cc` | `id[0]==6` 但 `id[1]-0x1000 > 3` |
   | `0x1405eba4f` | **257** | `param_ref.cc` | 6 个 word 全非 0 |
   | `0x1405eba67`/`8b` | **143** | **`aup_user_ustems`** | `(ctx+0x0C) == (ctx+0x08)` |
   | `0x1405ea3d2`/`ed71c`/`eab7b` | **579** | **`param_ref.hh`** | `cur.mode` 类型不匹配 |
   | `0x1405ea3e4`/`ed72e`/`eab69` | **2465** | `param_ref.cc` | `(ctx+0x08 & 5) != 5` |
   | `0x140841909` | **121** | **`param_interpolators.cc`** | `!(0 <= u <= 1)` |
   - **★ 新模块 `ptq\eng\aup_user_ustems`**（`0x1400192a8`）；**★ `ptq\eng\param_ref.hh`**（`0x1400686b8`，行 579）⟹ 断言在头文件 ⟹ 模板/内联
10. **★★ 上下文三元组**：`FUN_1402f5130(ctx, id, 1, 0)` 构造 / `FUN_1402f66e0(ctx, out)` 取 obj / `FUN_1402f52a0(ctx)` 析构 ⟹ **`ctx` 12 B = `{obj* /*+0x00*/, mode /*+0x08*/, mode /*+0x0C*/}`**（推断）

### 方法教训（★ ★ 重要）
- **★ ★ ★ 判定法修正 —— 断言行号 vs 数据常量**：
  ```
  mov edx/eax/ecx, N  ⟹  N 是断言行号  ⟺  紧随其后出现：
      lea rcx, [rip + disp]   ⟶ __FILE__ 字符串地址
      call FUN_14110ca30      ⟵ ASSERT
  否则 ⟹ N 是数据常量
  ```
  - **辅助判据**：断言行号 ⟹ 序列是 `mov edx,N` → `lea rcx,[rip+..]` → `call ASSERT` → `int3`，**且是死代码**；数据常量 ⟹ **后续指令立即使用该寄存器**
  - **本轮四处误判**：`0x1405eb8b1` / `0x1405eb8fc` / `0x1405ea9b3` 的 `0xa6`（通配占位符）；`0x1405eb937` 的 `0x1000`（索引基址偏移）
  - **之前脚本的启发式「`mov edx, 0xN` ⟹ 断言行」过于宽松** ⟹ **必须增加「后续是否 `call ASSERT`」检查**
- **★ `out->mode` 字段复用为游标** ⟹ 遍历中 = 下一个 id 下标；遍历后 = mode ⟹ **「游标耗尽」与「mode 确定」是同一时刻**
- **★ 死代码识别**：`comisd xmm3, xmm1; jbe` ⟹ 若 `xmm3` 是负的大数且 `xmm1 >= 0` ⟹ 恒真 ⟹ 后续是死代码
- **★ 40 B 元素数组**：`lea rdx,[r15+r15*4]` ⟹ `id[1]*5` ⟹ `rcx + rdx*8 - off` ⟹ `id[1]*40`

### 设计意图（反推）
- **为什么需要 `V2U`/`U2V` 双向转换？** —— 音频参数自然域是物理量（Hz/dB/秒/音分）⟹ 非线性；UI 与自动化需线性域 `[0,1]`；**`V2U`（`encode`）** ⟹ §3.60 的 `argmin|vec[i]-v|/(n-1)` ⟹ 离散候选值归一化；**`U2V`（`decode`）** ⟹ §3.60 的 `vec[floor((n-1)×clamp(x,0,1)+0.5)]` ⟹ 四舍五入到最近候选；**往返一致性** ⟹ vtable[3] `FUN_140840ED0` = 往返校验；**`clamp` 参数** ⟹ 自动化可能超出 `[0,1]` ⟹ 强制截断 ⟹ UI 路径不需要；**`v == min ⟹ u = 0` / `v == max ⟹ u = 1` 显式吸附** ⟹ 消除浮点误差 ⟹ 保证端点精确 ⟹ 避免 `u = 0.9999999` 导致 `decode` 选错候选
- **为什么诊断输出如此详尽（约 100 条指令）？** —— `'ouch V2U ! '` ⟹ 开发期自嘲式断言 ⟹ **预期永不触发**；输出 `FPU 控制字`/`min`/`max`/`v`/`u`/`clamp`/`FPU 状态标志` ⟹ 覆盖「数值异常」全部可能原因；**死代码残留** ⟹ 编译器未能证明不可达 ⟹ **源码中确有这两行**；**结论**：「防御性数值断言 + 详尽诊断」的工程实践
- **为什么 `0xA6` 用作通配占位符？** —— mode 12 路径 D / `FUN_1405eb790` 占位符 / `FUN_1405ea970` 规范化触发 ⟹ **三处一致** ⟹ **全局「通配」标记**；**与 §3.63 的「8 B 通配键」呼应** ⟹ 参数 ID 支持「部分字段通配」⟹ `0xA6` 标记「此字段由运行时解析」；**解析链**：`obj` ⟹ 树 C 查 `id[2]` ⟹ `vec16[+0x04] + 0x1000` ⟹ 填入槽位 ⟹ **「上下文相关的参数别名」**；**典型场景**：「跟随主音色」的参数 ⟹ 逻辑参数 `0x96, ?, 0xA6, 0` ⟹ 运行时解析为具体音色树节点 ⟹ **实现「参数继承/链接」**
- **为什么三个 getter 的 `mode` 断言在头文件？** —— `.hh` ⟹ 模板/内联 ⟹ 编译期展开；**bool 接受 `{1,2,3}`** / **int32 只接受 `2`** / **float 只接受 `1`** ⟹ **「读取函数的返回类型由 `mode` 决定」** ⟹ 类型安全由 C++ 模板 + 运行时断言双重保证 ⟹ **`mode` 是「动态类型标签」** ⟹ **getter 是「类型化读取器」**；**权衡**：统一遍历产出 `mode` ⟹ 类型化 getter 消费 ⟹ **遍历与类型解耦** ⟹ 新增类型只需新增 getter
- **为什么只有 bool getter 有默认值？** —— bool 是**开关型** ⟹ 「未设置」有明确默认值（`0x49`=默认开 / `0x4a`=默认关）；**int32/float 无默认值** ⟹ 数值「未设置」= 无意义 ⟹ `ok = false` ⟹ 调用方必须处理 ⟹ 避免静默使用 0 值；**结论**：**默认值机制按「类型语义」差异化**
- **为什么 `out->mode` 复用为游标？** —— `out` 16 B = `{ptr, mode, ?}` ⟹ `+0x08` 在遍历中是「下一个 id 下标」⟹ 遍历结束后成为「mode」；**减少结构体大小** ⟹ 16 B 对齐 ⟹ 同时承载「遍历状态」与「结果类型」；**巧妙之处**：**「游标耗尽」与「mode 确定」是同一时刻** ⟹ 零额外空间实现「遍历 + 类型标注」

### 仍未还原
- `FUN_1405ebb10`（尾调用目标）：`(singleton, obj) → 容器*`
- `FUN_1405f27e0` / `FUN_1405f28a0` / `FUN_1405f3dc0` 三个 ID 生成器
- `FUN_1402f5130` / `FUN_1402f66e0` / `FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 确切语义
- `FUN_1405eae30`（带默认值的查找）；`FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种
- **三个 getter 的两张跳转表**：`0x1405ea400`(17 B)+`0x1405ea3f8`(17×int32) / `0x1405ea41c`+`0x1405ea414` ⟹ **`id[0] - 7 ∈ [0,16]` ⟹ 17 个 case** ⟹ **`id[0] ∈ [7,23]`**
- `obj + 0x17B0` 的 `vector<int32>` 语义；`obj + id[1]*40 - 0x26698` 的 40 B 元素数组基址
- `out` 的 `+0x0C` 4 B 字段语义；**mode 6 的 `mode = 1` 需重新核对**（应为 2）
- `aup_user_ustems` 模块完整职责；`param_ref.hh` 的其他内联断言
- `FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十四轮（2026-04）

**主题**：六张跳转表全等 —— `id[0] ∈ [7,23]` 的 17 case 分组、mode 掩码 4/5 与 mode 6 类型修正

### 核心成果
1. **★★★ 六张跳转表索引字节完全相同** ⟹ `00 00 00 00 00 00 00 00 00 00 00 01 01 00 00 00 00`
   - bool `FUN_1405ea1c0`：表1 `0x1405ea400`+`0x1405ea3f8` / 表2 `0x1405ea41c`+`0x1405ea414`
   - int32 `FUN_1405ed5d0`：表1 `0x1405ed748`+`0x1405ed740` / 表2 `0x1405ed764`+`0x1405ed75c`
   - float `FUN_1405ea970`：表1 `0x1405eab98`+`0x1405eab90` / 表2 `0x1405eabb4`+`0x1405eabac`
   - **★ 17 个 case（`id[0] - 7 ∈ [0,16]` ⟹ `id[0] ∈ [7,23]`）只有 2 个分组** ⟹ **只有 `id[0] == 0x12`（18）与 `0x13`（19）特殊**
2. **★★★ `FUN_1402f5130` 的第三参数 = mode 掩码**：
   ```c
   mask = (id[0] == 0x12 || id[0] == 0x13) ? 5 : 4;
   FUN_1402f5130(ctx, id, mask, 0);
   obj = FUN_1402f66e0(ctx, out);
   assert((obj->mode & mask) == mask);          // ★ 断言 2465 @ param_ref.cc
   ```
   - **★ 修正 §3.73**：`FUN_1402f5130(ctx, id, 1, 0)` ⟹ 参数 3 = `1` **是错的** ⟹ 实际是 `4` 或 `5`；「参数 3/4 = 是否递归/深度」**✗**
3. **★★★ 修正 §3.65 的「`(mode & 5) == 5`」**：
   | 条件 | 掩码 | 校验式 | 允许集 |
   |---|---|---|---|
   | **`id[0] ∈ {0x12, 0x13}`** | **5** | `(mode & 5) == 5` | **`{5, 7, 13}`** ✓（§3.65 正确） |
   | **其他 15 个 `id[0]`** | **4** | **`(mode & 4) == 4`** | **`{4, 5, 6, 7, 12, 13}`** ⟵ **§3.65 遗漏** |
   - **★ mode 4 / 6 / 12 也被允许** ⟹ 解释了 §3.71 中 mode 4/5/6/12 路径的存在
4. **★★★ 修正 §3.71 —— mode 6 的 base 是 `vector<float>`**（非 `vector<int32>`）：
   | mode | base | 元素 | 输出 mode | 输出类型 |
   |---|---|---|---|---|
   | **6** | **`std::vector<float>`** | 4 B | **`1`** | **`float*`** |
   | **7** | **`std::vector<int32>`** | 4 B | **`2`** | **`int32*`** |
   - **依据**：mode 6 四条路径全部 `mov dword ptr [rbx+8], 1` ⟹ §3.73「mode 1 = float*」
   - **★ 这是「mode 是类型标签」的决定性证据** ⟹ 同一 4 B 元素大小，不同 mode 标签 ⟹ 不同类型解释
5. **★★ 表 1 与表 2 = 同一个 mask 的两次设置**：
   - 表 1 在 `FUN_1402f5130` **之前** ⟹ 传参（`mov r8d, edi/5`）
   - 表 2 在 `FUN_1402f66e0` **之后** ⟹ 校验（`mov edi/esi, 5`）
   - **★ 中间隔两个 `call`** ⟹ `edi`/`esi` 是 **callee-saved**（Windows x64 ABI）⟹ **编译器依赖 ABI 保证** ⟹ 表 2 的 group 0 不重设 `edi`
6. **★★ 编译器代码布局技巧 —— group 1 入口前置**：group 1 目标 = group 0 目标 **- 5 字节**（三个 getter 全部如此：bool `0x1405ea256`/`0x1405ea25b`；int32 `0x1405ed666`/`0x1405ed66b`；float `0x1405eaa90`/`0x1405eaa95`）⟹ group 1 跳到 `-5` 处执行 `mov edi,5` 后 **fallthrough** ⟹ **零跳转共享后续指令**
7. **★★ `id[0]` 值域全表 —— 5 个命名空间**：
   | 命名空间 | 值域 | 解析策略 |
   |---|---|---|
   | **A** | `6` | 直接容器索引 ⟹ `obj+0x17B0` |
   | **B** | `7..23`（17 个） | mode 掩码校验 ⟹ mask 4（15）/ mask 5（18,19） |
   | **C** | `73..74` | 裸 bool 默认值 |
   | **D** | `150` | 树查找 + `0xA6` 占位符 |
   | **E** | `166` | 通配占位符 |
   - **★ 位域推断（推测）**：bit 7（`0x80`）= 「需要运行时解析」（`0x96`/`0xA6`）；bit 6（`0x40`）= 「裸 bool 默认值」（`0x49`/`0x4a`）；bit 0..4 = 族内序号
8. **★ 断言 2465 被三个 getter 内联复制** ⟹ 全部 `param_ref.cc` ⟹ **与断言 579（`param_ref.hh`）是不同机制**：
   - **2465** ⟹ 入口 ⟹ `(ctx+0x08 & mask) != mask` ⟹ **参数族校验**
   - **579** ⟹ 出口 ⟹ `cur.mode` 类型不匹配 ⟹ **值类型校验**

### 方法教训（★ ★ 重要）
- **★ ★ 「相同索引字节」是判定「多张跳转表等价」的快速方法** ⟹ 六张表字节全等 ⟹ 立即可知只有 2 个分组
- **★ ★ 「group 1 目标 = group 0 目标 - 5 字节」是「fallthrough 共享」的指纹** ⟹ `mov edi, 5`（5 字节）后直接落入 group 0
- **★ ★ 「同一元素大小 + 不同 mode 标签」⟹ 运行时类型标签** ⟹ `vector<float>` vs `vector<int32>` 内存布局相同 ⟹ 必须靠 mode 区分
- **★ 「表 1 与表 2 计算同一值」⟹ 中间隔 `call` ⟹ callee-saved 寄存器依赖 ABI** ⟹ group 0 的表 2 不重设 `edi`
- **★ 「17 个 case 只分 2 组」⟹ 编译器做了值域合并** ⟹ 索引表 17 B + 偏移表 68 B 只存 2 个不同值 ⟹ **未做偏移表压缩**

### 设计意图（反推）
- **为什么 `id[0] == 0x12`/`0x13` 需要额外 bit 0？** —— mask 4 ⟹ bit 2；mask 5 ⟹ bit 0 + bit 2；**bit 2 = 「需要遍历」**（族 B 共有）；**bit 0 = 「额外上下文依赖」**（仅 18/19）；**推断**：`0x12`/`0x13` 是「上下文相关」参数 ⟹ 如「当前音色的某属性」；**与 §3.73 的 `0xA6` 呼应** ⟹ `0xA6` = 字段级通配 / `id[0]∈{0x12,0x13}` = 类型级上下文依赖
- **为什么编译器生成两张表？** —— 中间隔两个 `call`；`edi`/`esi` callee-saved；**表 1 需 mask 入 `r8d`（参数寄存器），表 2 需入 `edi`/`esi`（`and`/`cmp` 操作数）** ⟹ 两个不同寄存器 ⟹ 未复用；**未优化说明源码中 mask 是两次独立求值** ⟹ 如 `make_ctx(&ctx,id,mask_of(id[0]),0); assert((o->mode & mask_of(id[0])) == mask_of(id[0]));`
- **为什么 mode 6/7 用同一元素大小但不同 mode？** —— `vector<float>` 与 `vector<int32>` 内存布局完全相同 ⟹ 编译器无法静态区分 ⟹ **必须由 `mode` 携带类型信息**；**权衡**：优势 = 统一遍历逻辑（`FUN_1405edb00`）；代价 = mode 错误则内存误解释 ⟹ **断言 579 兜底**
- **为什么 17 个 case 只分 2 组？** —— **17 个值在「mode 掩码」层面等价** ⟹ 差异在别处（可能在 `FUN_1405edb00` 的 197 个 case 中）或对应 17 个「参数组」但解析策略相同；**编译器识别出 15 个 case 代码相同 ⟹ 合并为 1 个目标**
- **为什么 `id[0]` 值域分散？** —— **不是单一枚举** ⟹ **多个命名空间拼接**；`6` / `7..23` 连续 ⟹ 可能同一枚举扩展；`73..74` / `150` / `166` 稀疏 ⟹ 后期追加特例或不同枚举来源

### 仍未还原
- `id[0] ∈ [7,23]` 的 17 个值各自确切语义；mask 4/5 的 bit 0 与 bit 2 确切含义
- `id[0]` 位域结构（bit 7 = 运行时解析 / bit 6 = 裸 bool）⟹ **推测，需验证**
- `FUN_1402f5130` 的第四参数（恒为 0）语义
- `FUN_1405edb00` 的 197 个 case 与 `id[0]` 的关系；mode 0 路径（`base` = `ctx->obj`）
- `FUN_1405ebb10` / `FUN_1405f27e0` / `FUN_1405f28a0` / `FUN_1405f3dc0` / `FUN_1405eae30` 完整实现
- `FUN_1402f5130` / `FUN_1402f66e0` / `FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义
- `obj + 0x17B0` 的 `vector<int32>` 语义；`obj + id[1]*40 - 0x26698` 的 40 B 数组基址
- `FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种；`out` 的 `+0x0C` 4 B 字段
- `aup_user_ustems` 模块职责；`param_ref.hh` 其他内联断言
- `FUN_1405edb32` 精确 `.pdata` 范围；197 个偏移对应参数语义
- `FUN_1403bcfc0` / `FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十五轮（2026-04）

**主题**：`FUN_1405edb00` mode 0 完整字段表 —— 322 个 id 值的对象字段映射、50 个 `ipdata_pole_adata` 实例与 `mode = 13` 错误态

### 核心成果
1. **★★★ `.pdata` 拆分确认**：`0x1405edb00..0x1405edb32`（**50 B** 前导）+ `0x1405edb32..0x1405ef642`（**6928 B** 主体）⟹ **链式 6998 B 单个逻辑函数** ⟹ **与 §3.67 的「`FUN_1405edb32` 与 `FUN_1405edb00` 同函数，12 组」完全吻合** ✓✓✓
2. **★★★ 重大修正 —— `0x1405ef64e` 不是「mode 6 快速路径」，是遍历终止的默认出口**：
   - 触发条件：**`cursor >= 6`**（游标耗尽）或 **`id[cursor] == 0`**（ID 终止标记）
   - **终止时 `out` = 输入的 `ctx`（恒等传递）** ⟹ `out->mode` 保留输入的 `mode` ⟹ **调用方需自行判断**
   - **修正 §3.72/§3.73 的「mode 6 快速路径」理解** ⟹ **`0x1405ef64e` 与 mode 6 无关**
3. **★★★ mode 0 跳转表**：索引表 `0x1405ef9b0`（**322 B**，唯一索引 202 个）+ 偏移表 `0x1405ef688`（322×int32）⟹ **`id[cursor] ∈ [1, 322]`** ⟹ **199 个唯一目标** ⟹ **mode 0 = 「对象字段选择器」**
   - 索引分布：`201` ×108（错误）/ `147` ×13（复合）/ `71` ×2（裸 bool）/ 其余 199 个各 1 次
4. **★★★ mode 0 完整字段表（322 个 id 全覆盖）**：
   | 输出 mode | 数量 | 类型 | 代表 id |
   |---|---|---|---|
   | **1** | **108** | **`float*`** | 1, 4, 7..23, ... |
   | **4** | **50** | **`ipdata_pole_adata*`** | 24, 28, 30, 33, 35, 38, 43, 45, 47, 49, 53, 55, 57, 59, 61, 63, 65, 67, 69, 80, 82, 84, 86, 88, 90, 94, 96, 102, 104, 106, 109, 112, 114, 116, 123, 125, 261, 263, 266, 302, 304, 306..309, 311, 312, 314, 315, 316 |
   | **2** | **24** | **`int32*`** | 1, 2, 4, 40, 72, 75, 76, 77, 99, 100, 126, 127, 128, 130, 131, 141, 142, 144, 272, 274, 279, 281, 305, 310 |
   | **3** | **6** | **`uint8*`** | **259, 268, 269, 271, 321, 322** |
   | **6** | **4** | **`vector<float>*`** | **50, 118, 119, 282** |
   | **7** | **2** | **`vector<int32>*`** | **117, 120** |
   | **5** | **1** | **`vector<88 B>*`** | **51** |
   | **8** | **1** | **`vector<88 B>*`（→9）** | **278** |
   | **12** | **13** | **40 B 元素数组** | **150..162** |
   | **13** | **108** | **错误态** | 6, 163..258, 260, 262, 264, 265, 267, 270, 273, 275, 276, 277, 283..301, 303, 313, 317, 318 |
   | **其他** | **3** | **树 B 查找** | **280, 319, 320** |
   - **字段代码模板**：`mov rax,[rdi]`（**base[0] 子对象指针**）→ `add rax, OFFSET` → `mov [rbx+8], MODE` → `mov [rbx], rax`
   - **偏移范围 `0x265`..`0x1DA4`**（跨度 6975 B）⟹ **子对象至少 7588 B**；**最小偏移 `0x265`=613** ⟹ `base[0]` 之前还有 613 B
   - **`0x1D60`..`0x1DA4`** ⟹ **17 个连续 4 B float**（id 7..23 密集参数区）；**`0x1D7C`(id 13)/`0x1D78`(id 14) 顺序颠倒** ⟹ id 顺序 ≠ 内存顺序
   - **`0x195C`/`0x195D` 相差 1 字节** ⟹ 相邻 uint8；**`0x265`(id 321,322) / `0xFB0`(id 302,304)** ⟹ **同一偏移两个 id（别名）**
5. **★★★ `mode = 13` = 错误态**（修正 §3.70/§3.71）：`0x1405ef031` ⟹ `FUN_14110eb00(r8d=id, rdx=0x1400683f8, rcx=0x1400683fd)` ⟹ `out->ptr = NULL` + `out->mode = 13`；**`mode = 13` 是值域最大值** ⟹ 预留哨兵；**两个错误出口**：`0x1405ef031`（带报告）/ `0x1405ee9bd`（静默）
6. **★★★ `0x4CD3 × 8 = 0x26698`** ⟹ **§3.73 的 `obj + id[1]*40 - 0x26698` 与本轮 id 150 路径的 `base[0] + (v×5 - 0x4CD3)×8` 完全等价** ✓✓✓ ⟹ **数组 A 在 `base[0]` 之前 157,336 B** ⟹ **负偏移访问** ⟹ **`base[0]` 指向大对象中部**；**`0x32D × 8 = 0x1968`** ⟹ 路径 B 数组基址
7. **★★★ 两个 40 B 数组**：
   | 路径 | id | 数组基址 | 索引来源 | 查找方式 |
   |---|---|---|---|---|
   | **A** | **150** | `base[0] - 0x26698` | `id[cursor+1]` | **直接索引**（`idx < 3`） |
   | **B** | **151..162** | `base[0] + 0x1968` | 元素下标 0..2 | **线性查找 `elem[+0x00] == FUN_1405f2320(id)`** ⟹ `idx` 递减跳过 |
   - **mode 12 的 base = 40 B 元素数组指针** ⟹ **40 B = `{int32 type_id, 3×int32 字段, vector<int32>}`**（16+24=40）✓
8. **★★★ 修正 §3.66 —— mode 4 的 `0x11e` 输出 `mode = 1`（float*）**：
   - `0x11d` ⟹ `FUN_14059efb0`（`&A[idx]`）⟹ `mode = 1` ✓
   - `0x11e` ⟹ `FUN_14059f030`（`&B[dim×i+j]`）⟹ **`mode = 1`（float*，非 int32*）** ⟹ **前置校验 `base->dim == 1`**（断言 2970）
   - **`id[cursor]` 两次使用**：第一次 ⟹ `idx = id[cursor] - 0x1000` ⟹ K 查找；第二次 ⟹ `0x11d`/`0x11e` 字段选择器
   - **`xor r8d, r8d`** ⟹ `j = 0` ⟹ mode 4 固定 `j = 0`
9. **★★ 索引表的「fallthrough 链」**：199 个目标承载 322 个 case ⟹ 部分目标含 2-3 个 case 串联（如 id 259 ⟹ `0x184C`/mode 1 + `0x1850`/mode 3；id 278 ⟹ `0x1A5C`/mode 1 + `0x1A00`/mode 8）⟹ **与 §3.74 的「group 1 入口前置」同类技巧**
10. **★ 3 个树 B 查找 case**（id 280, 319, 320）：`mov r8d, eax`（`id[cursor+1]`）+ `lea r9d, [rax-0x1000]`（idx）⟹ **匹配 §3.72 的 `FUN_1405e9c70(obj, key1, key2)` 签名**

### 方法教训（★ ★ 重要）
- **★ ★ 「199 个目标 vs 322 个 case」⟹ fallthrough 链** ⟹ 提取脚本须按目标而非 case 统计 ⟹ 且**同一目标可能含多个 (偏移, mode) 对**
- **★ ★ 「终止出口」与「mode 分派」的区分** ⟹ `0x1405ef64e` 在函数**入口**被 `cmp ecx,6; je` / `test ax,ax; je` 跳转 ⟹ **是终止而非 mode 6**
- **★ ★ 「`0x4CD3 × 8 = 0x26698`」是跨轮次验证的典范** ⟹ §3.73 的 `obj + id[1]*40 - 0x26698` 与本轮 `base[0] + (v*5 - 0x4CD3)*8` 等价 ⟹ **确认同一数组**
- **★ ★ 「`mode = 13` 是值域最大值」⟹ 哨兵** ⟹ `out->ptr = NULL` + `mode = 13` ⟹ 与「终止」（`out == ctx`）区分
- **★ 「同一偏移两个 id」⟹ 别名** ⟹ `0x265`(321,322) / `0xFB0`(302,304)
- **★ 「顺序颠倒」⟹ id 顺序 ≠ 内存顺序** ⟹ `0x1D7C`(id 13) 在 `0x1D78`(id 14) 之后

### 设计意图（反推）
- **为什么 mode 0 用 322 case 跳转表而非循环/哈希？** —— 322 个 case ⟹ 每个 `id` 对应**固定字段偏移与类型** ⟹ 编译期已知；**跳转表** ⟹ O(1) 分派 ⟹ 无循环/哈希/内存间接；**索引表 322 B + 偏移表 1288 B = 1610 B** 换 O(1)；**替代方案** `unordered_map` ⟹ 更慢且需初始化；**结论**：**参数 ID 到字段的映射是静态的** ⟹ **参数系统是「代码生成」而非「数据驱动」**
- **为什么 `base[0]` 是子对象指针（间接一层）？** —— **多态** ⟹ 不同参数族可能有不同子对象布局；**延迟绑定** ⟹ `ctx->obj` 由 `FUN_1402f66e0` 运行时确定；**与 §3.73 一致**；**子对象 7588 B** ⟹ 可能是「乐器/音色」对象 ⟹ 含 50 个 adata + 108 float + 24 int32
- **为什么 50 个 `ipdata_pole_adata`？** —— Pianoteq 物理模型有 50 个「极点」参数块；**偏移 `0x630`..`0x1C10` 散布整个对象** ⟹ 非连续；**配对模式**：多数 adata 前有一个 float（差值 4/8 B）⟹ **「标量参数 + 自适应数据」配对** ⟹ 如「琴弦张力 + 其自适应曲线」；**与 §3.66 的 `K`/`A`/`B`/`dim` 呼应** ⟹ 50 块 × 多极点 = 数百物理参数
- **为什么错误态用 `mode = 13` 而非返回 false？** —— **显式错误标记** ⟹ 与「遍历终止」（`out = ctx` 恒等）区分 ⟹ 三种状态：**成功**（`mode ∈ {1..12}` 且 `ptr != NULL`）/ **终止**（`out == ctx`）/ **错误**（`mode == 13` 且 `ptr == NULL`）；**`mode = 13` 是值域最大值** ⟹ 预留哨兵；**两个错误出口** ⟹ 「非法 id」报告 vs「未找到」静默 ⟹ 不同严重度
- **为什么两个 40 B 数组用不同索引方式？** —— **路径 A** ⟹ 「已知位置」⟹ `id` 直接编码下标 ⟹ O(1)；**路径 B** ⟹ 「类型匹配」⟹ 需查找同类型元素 ⟹ O(3) ⟹ **支持多实例**（每类型最多 3 个）；**负偏移 `0x26698`** ⟹ 数组 A 在 `base[0]` 之前 ⟹ **`base[0]` 是「大对象的中间指针」** ⟹ 对象总大小 > 157,336 B ⟹ **可能是「全局参数表」**

### 仍未还原
- `FUN_1405f2320`（类型码生成器）；`FUN_14110eb00`（错误报告）三参数语义
- `0x1400683f8` / `0x1400683fd` 两个数据指针内容（非 ASCII）
- id 280/319/320 树 B 查找后续代码
- `0x1405ee9f1`/`0x1405eea09`/`0x1405eea21` 三个 case（偏移 `0x19E4`/`0x19E8`/`0x19F0`）的 id 值
- 199 个字段的语义名称；子对象（`base[0]`）完整布局（7588 B）；`base[0]` 之前 613 B 内容
- `base[0] - 0x26698` 数组 A 完整结构；`mode` 0 的 `base` 与 `ctx->obj` 确切关系
- `FUN_1405ebb10`/`FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现
- `FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义
- `FUN_1405f4310` 的 11 种类型码中除 1/2/3 外的 8 种；`out` 的 `+0x0C` 4 B 字段
- `aup_user_ustems` 模块职责；`param_ref.hh` 其他内联断言
- **`FUN_1405edb32` 精确 `.pdata` 范围（本轮已确认 `0x1405edb32..0x1405ef642`）**
- **197 个偏移对应参数语义（§3.64 的「197 个 case」即本轮 199 个目标）**
- `FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十六轮（2026-04）

**主题**：`FUN_1405f2320` 12 项类型码表、`FUN_1405ebb10` 容器查找、`FUN_1405f4310` 双路径类型码、`FUN_1405ebbc0` 第二张 322-case 表与 169×88 B 描述数组

### 核心成果
1. **★★★ `FUN_1405f2320` = 12 项线性查找表**（256 B）：
   - 表 @ **`0x141575640`**，步长 **8 B**（`lea rdx,[rax*4]` + `add rax,2` + `cmp rax,0x18` ⟹ 12 项），项 = **`{int32 key, int32 value}`**
   - **key = id ∈ {151..162}**（连续）⟹ **与 §3.75 的 id 151..162 复合路径 B 完全对应** ✓✓✓
   - **value = {1, 2, 3, 4, 11, 12, 8, 6, 7, 9, 14, 10}** ⟹ **12 个互不相同的类型码**；缺失 **5 / 13**（13 = 错误态）
   - **未命中返回 0** ⟹ `0` = 「无类型/非法」⟹ 与 `FUN_1405eb0f0` 的 `value == 0` 判断吻合
   - 第二段 `0x1405f2360` ⟹ 构造 **3 个 `std::string`**（cap = `0xf` = MSVC SSO 上限）⟹ `FUN_1405eb0f0(arg1, &str1, 1, &str3)`；栈 cookie `0x1415a4500`；`0x140015700` = `0.0f`；**`0x1000` 阈值 + `[rcx-8]` 块头 + `cmp rax,0x1f`** ⟹ **MSVC `_CrtMemBlockHeader` 校验**
2. **★★★ `FUN_1405ebb10` = 类型码门控的容器查找**（118 B）：
   - 签名 `(singleton /*rcx*/, obj /*rdx*/)` ⟹ **三次重复调用 `FUN_1405f4310(obj)`** ⟹ 类型码 ∈ **{3, 2, 1}** ⟹ `FUN_1405ebbc0`
   - 类型码 ∉ {1,2,3} ⟹ **断言 1868**（`0x74c`，`param_ref.cc`）；`FUN_1405ebbc0` 返回 NULL ⟹ **断言 1872**（`0x750`）
   - **三次重复调用** ⟹ 编译器未做 CSE ⟹ `FUN_1405f4310` **未标记 `const`** ⟹ 原始源码是 `if (tc==3 || tc==2 || tc==1)`
   - **类型码 1/2/3 = float/int32/bool**（§3.72）⟹ **只有标量类型走描述查找**
3. **★★★ `FUN_1405f4310` = 双路径类型码**（315 B）：
   - 单例 `0x1415e1118`；**找 `id[1..5]` 中第一个 0 word** ⟹ `idx` ⟹ 读 `id[idx]`
   - **路径 A（`id[idx] < 0x1000`）** ⟹ **160 B 元素表**（`singleton[+0x00]`/`[+0x08]`；`2^70/0x6666666666666667` = **160.0000** ✓；`lea rax,[r9+r9*4]; shl rax,5` = `idx×160` ✓）⟹ `elem[+0x00] == idx` ⟹ **返回 `elem[+0x98]`**
   - **路径 B（`id[idx] >= 0x1000`）** ⟹ 用 **`id[idx-1]`** 查表 ⟹ **`+0x98 == 6 ⟹ 1`** / **`== 7 ⟹ 2`** / 其他 ⟹ **13**
   - **边界问题** ⟹ `idx == 0` ⟹ 读 `id[-1]` ⟹ **越界 2 字节** ⟹ **【推测】`id[0]` 永不为 0**
   - **断言** 1843（键不匹配）/ 3434（单例 NULL）/ 430（索引越界）⟹ 全部 `param_ref.cc`
   - **【推导】** ⟹ 6 = 「float 的变体」⟹ 归一化为 1；7 = 「int32 的变体」⟹ 归一化为 2
4. **★★★ `FUN_1405ebbc0` = 第二张 322-case 表**：
   - 索引表 `0x1405eca6c`（322 B，**唯一索引 143 个**）+ 偏移表 `0x1405ec830`（322×int32）；Top：`(142,127)` / `(4,27)` / `(5,11)` / `(137,7)` / `(6,6)`
   - **`id[0] ∈ [1, 322]`** ⟹ **返回 `singleton + OFFSET`** ⟹ **OFFSET 步长 88 B** ⟹ 覆盖 `+0x388`..`+0x39D8`
   - **★ ★ ★ 88 B 数组精确确认**：**`索引 = (OFFSET − 0x70) / 88`**；**`0x70 + 169 × 88 = 0x3A88`** ✓✓✓ ⟹ `+0x3A88` 引用计数 / `+0x3A90` vector / `+0x3AA8` 树 C / `+0x3AB8` 树 B / **`+0x3AC8` = 15,048 B**
   - **`+0x18`** ⟹ **88 B 空描述**（27 个 id）；**`+0x70`** ⟹ 第 0 个描述（6 个 id：19/32/92/93/108/131）
   - id 319/320 ⟹ `+0x1D0` = **第 4 个**；id 280 ⟹ `+0x3668` = **第 157 个**
5. **★★★ 「成对 id」模式（约 40 组）**：
   - **偶数（低）id** ⟹ `lea rax,[r8+OFF]; ret` **直接返回**
   - **奇数（高）id** ⟹ 检查 **`id[2] == 0x11d` / `0x11e`** ⟹ `0x11d` ⟹ `0x1405ec616`（**固定第 7 个描述 `+0x2D8`，与 id 无关**）/ `0x11e` ⟹ 同一 OFF / 否则 ⟹ `0x1405ec1c9`
   - 成对表（节选）：`0x648`[20](24/25) `0x8B0`[30](33/34) `0x908`[31](35/36) `0x9B8`[32](38/39) `0xB18`[35](43/44) `0xB70`[36](45/46) `0xBC8`[37](47/48) `0xC20`[38](49/50) `0xD28`[41](53/54) `0xD80`[42](57/58) `0xDD8`[43](55/56) `0xE30`[44](59/60) `0xE88`[45](61/62) `0xEE0`[46](63/64) `0xF38`[47](65/66) `0xF90`[48](67/68) `0xFE8`[49](69/70) `0x10F0`[54](80/81) `0x1148`[55](82/83) `0x11A0`[56](84/85) `0x11F8`[57](86/87) `0x1250`[58](88/89) `0x12A8`[59](90/91) `0x1300`[60](94/95) `0x1358`[61](96/97) `0x1460`[63](102/103) `0x14B8`[64](104/105) `0x1510`[65](106/107) `0x15C0`[69](109/110) `0x1670`[72](112/113) `0x16C8`[73](114,116/117) `0x1880`[76](123/124) `0x18D8`[77](125/126) `0x3198`[139](261/262) `0x31F0`[140](263/264) `0x3248`[141](266/267) `0x39D8`[167](309/310)
6. **★★★ `0x11d`/`0x11e`/`0x11f` = 285/286/287 连续三元组**（id 301）：
   - `id[1] == 0x11d` ⟹ `+0x34B0` = **第 152 个**；`0x11e` ⟹ `+0x3508` = **第 153 个**；`0x11f` ⟹ `+0x3560` = **第 154 个**
   - **与 §3.75 的 mode 4 同一组常量** ⟹ `0x11d` = 「参数值」/ `0x11e` = 「元数据」/ `0x11f` = 「第三字段」
7. **★★★ 第四张跳转表 `0x1405ec1c9`**：
   - **`id[0] ∈ [150, 162]`**（13 个）**×** **`id[1] ∈ [163, 251]`**（89 个，`0xA3`=163 起点）⟹ **13 × 89 = 1157 种组合**
   - 索引表 `0x1405ecc8c`（89 B）+ 偏移表 `0x1405ecbb0`（89×int32）
   - **外层 `id[0] ∈ [150,162]`** ⟹ **与 §3.75 的 id 150..162 复合路径完全一致** ✓✓✓
   - **`0x1405ec67a` ⟹ `xor eax,eax; ret`** ⟹ **返回 NULL** ⟹ **断言 1872 的触发点** ✓
8. **★★★ id 279 = 三级 ID**：`id[0]=279` × `id[1] ∈ [283, 290]`（8，偏移表 `0x1405ecce8`）× `id[2] ∈ [291, 298]`（8，`0x1405ecd08`）⟹ **8×8 = 64 种组合**；样例 `+0x3610` = **第 156 个**
9. **★★★ `0x1405ec55a` = 127 个 id 的特殊分派**：
   | `id[0]` | 条件 | 返回 | 索引 |
   |---|---|---|---|
   | **6** | `id[1..3]` 全 0 | `+0x70` | **0** |
   | **51** | `id[1..3]` 全 0 | `+0xC78` | **35** |
   | **52** | `id[1]==0x144` 且 `id[3]==0x11d` | `+0x2D8` | **7** |
   | **52** | `id[1]==0x144` 且 `id[3]==0x11e` | `+0xCD0` | **36** |
   | **118** | 全 0 | `+0x18` | **空描述** |
   | **119** | 全 0 | `+0x1778` | **67** |
   | **120** | 全 0 | `+0x17D0` | **68** |
   | **121** | 全 0 | `+0x18` | **空描述** |
   | 其他 | — | `0x1405ec67a` ⟹ **NULL** | — |
   - **id 52 的 `id[1] == 0x144`（324）** ⟹ **超出 mode 0 表值域 [1,322]** ⟹ **不同 id 空间**
   - **与 §3.75 的「108 个 mode 13」对照** ⟹ 108 ≠ 127 ⟹ **§3.75 表 = 对象字段选择器；本轮表 = 88 B 描述数组选择器** ⟹ **同一 `id[0]` 值域，两套完全不同的映射**
10. **★★★ 重大修正 —— id 280/319/320 的数组起点（不是「负偏移访问」）**：
    - **游标是 `+2`（非 `+1`）** ⟹ `lea eax,[r14+1]`（`r14` = 入口已设 `cursor+1`）⟹ **`*cursor = cursor + 2`**
    - **`r8d = id[cursor+1]`（未减 `0x1000`）** + **`r9d = id[cursor+1] − 0x1000`（仅边界检查）**
    - 实际偏移 = `(0x1000 + idx) × ELEM − OFFSET` = **`idx × ELEM + (0x1000 × ELEM − OFFSET)`**
    | id | vector | 元素 | 减常量 | `0x1000×ELEM` | **差值 = 数组起点** | mode | 描述 |
    |---|---|---|---|---|---|---|---|
    | **280** | `base[0]+0x1A18`/`+0x1A20` | **8 B** | 0x8000 = 32,768 | 32,768 | **0** ⟹ `base[0]` 本身 | **11** | 第 157 个 |
    | **319** | `base[0]+0x228`/`+0x230` | **208 B**（`2^70/0x4ec4ec4ec4ec4ec5` = **208.0000** ✓） | 0xCFF3C = 851,772 | 851,968 | **196** ⟹ `base[0]−196` | **1** | 第 4 个 |
    | **320** | `base[0]+0x298`/`+0x2A0` | **112 B**（`2^69/0x4924924924924925` = **112.0000** ✓） | 0x6FFA0 = 458,656 | 458,752 | **96** ⟹ `base[0]−96` | **1** | 第 4 个 |
    - **★ 三个数组紧密相邻排在 `base[0]` 附近** ⟹ **修正 §3.75 的「负偏移访问 / 数组在 `base[0]` 之前 157,336 B」**（该结论仅适用 id 150 路径）
    - **id 319/320 共用第 4 个描述** ⟹ **同一 88 B 描述 ⟹ 两个不同运行时数组** ⟹ **88 B 描述 = 「参数声明」，运行时指向实际数据**
11. **★★ id 252/253/254 归属**：252 ⟹ `base[0]+0x19E4`（mode 2）/ 253 ⟹ `+0x19E8`（mode 1，`FUN_1405ebbc0` 第 136 个）/ 254 ⟹ `+0x19F0`（mode 1，第 137 个）；255 ⟹ 第 138 个；258 ⟹ 第 139 个
12. **★★ `FUN_1405eb0f0` = ID 名称格式化器（诊断）**：
    - 签名 `(id /*rcx*/, &std::string /*rdx*/, flag /*r8b*/, &std::string /*r9*/)`；查**同一张 `0x141575640` 表**的 `id[0]`
    - 「有类型」条件 ⟹ `value != 0` **且** `id[1] >= 0x1000` **且** `flag != 0`
    - **`id[2] ∈ {163, 164, 165}`**（`0xA3 + {0,1,2}`）⟹ **复合参数标记**
    - 「无类型」⟹ 格式串 **`" %d"`**（`0x140068710`）⟹ **名称 = 空格 + 十进制 id**
    - **★ `elem[+0x9C]` int32 = 「基础索引」** ⟹ `+ (id[rsi] − 0x1000)` = **相对索引**

### 方法教训（★ ★ 重要）
- **★ ★ 「`0x1000 × ELEM − OFFSET` 精确抵消」是本轮最重要的方法** ⟹ **id 280/319/320 的「负偏移」实为「`id` 编码绝对下标 `0x1000 + idx`」** ⟹ 三个数组起点 = `base[0]` / `base[0]−196` / `base[0]−96` ⟹ **必须用 `0x1000 × ELEM` 减去常量来还原数组基址**
- **★ ★ 「88 B 步长」识别法** ⟹ 连续偏移差值 = `0x58` = 88 ⟹ **索引 = (OFFSET − 0x70)/88** ⟹ `0x70 + 169×88 = 0x3A88` ⟹ **与对象终版布局交叉验证**
- **★ ★ 「成对 id」识别法** ⟹ 同一偏移出现在两个入口 ⟹ **偶数 id 直接返回 / 奇数 id 检查 `0x11d`/`0x11e`** ⟹ **「同一描述的两种取法」**
- **★ ★ 「三级 ID」识别法** ⟹ `add eax, 0xfffffeXX; cmp eax, 7` ⟹ **值域 = [XX, XX+7]** ⟹ **偏移表 8×int32**
- **★ 「`0xA3` = 163 跨函数同一常量」** ⟹ `FUN_1405eb0f0` 的 `id[2] ∈ {163,164,165}` 与 `0x1405ec1c9` 的 `id[1] ∈ [163,251]` ⟹ **163 是「复合参数」值域起点**
- **★ 「`value == 0` 只能来自未命中」** ⟹ 表中 12 项 value 全非 0 ⟹ `FUN_1405eb0f0` 的「无类型」= `id[0] ∉ {151..162}`
- **★ 「两次调用同一纯函数」⟹ 未标记 `const`** ⟹ 编译器未做 CSE ⟹ 反推原始源码结构
- **★ 「三次重复调用」的性能代价** ⟹ 每次含 160 B 元素表查找 ⟹ **【推测】不在热循环**

### 设计意图（反推）
- **为什么有四张 322-case 跳转表？** —— 同一 `id[0]` 值域 `[1,322]` ⟹ **参数 ID 空间固定**；四张表 = 四个消费方：**`FUN_1405edb00`**（对象字段选择器）/ **`FUN_1405ebbc0`**（88 B 描述数组选择器）/ **`0x1405ec1c9`**（复合参数第二级 13×89）/ **id 279 两级**（三维矩阵 8×8）。**设计模式** ⟹ **「编译期生成的静态分派表」** ⟹ **无运行时查找开销**；**代价** ⟹ 约 5-6 KB 只读数据；**结论** ⟹ **参数系统是「代码生成」的** ⟹ ID 空间、字段映射、描述映射全部编译期确定
- **为什么 88 B 描述与 160 B 元素是两套结构？** —— **88 B = 「这个参数是什么」（声明/元数据）**（`+0x00` type_id / `+0x08`+`+0x10` 同一指针 / `+0x18` 8 B 默认 2 / `+0x1C` float default / `+0x20` 1 B flag / `+0x28`+`+0x30`+`+0x38` `vector<float>` / `+0x40`+`+0x48`+`+0x50` `vector<32 B>`）；**160 B = 「这个参数现在的值」（实例/数据）**（`+0x00` 8 B 键 / `+0x08` int32 / `+0x0C` double / `+0x14` int32 / `+0x18` `std::string`(32 B) / `+0x38` int32 / `+0x3C` double / `+0x44`+`+0x48`+`+0x4C` int32 / `+0x50` `vector<32 B>`(48 B) / `+0x80` uint8 / `+0x90` 8 B / **`+0x98` 类型码** / **`+0x9C` 基础索引**）；**`FUN_1405ebb10` 门控** ⟹ 只对 float/int32/bool 取描述 ⟹ **复合类型（vector/数组/adata）不走描述查找，直接走 `FUN_1405edb00` 的对象字段路径**；**`+0x9C` 基础索引** ⟹ `elem[+0x9C] + (id − 0x1000)` ⟹ **「基址 + 相对偏移」** ⟹ 支持「一组同类参数」
- **为什么 `0x11d`/`0x11e`/`0x11f` 是连续三元组？** —— **285/286/287 连续**；id 301 ⟹ **第 152/153/154 个描述**（连续三个）；§3.75 mode 4 ⟹ `0x11d` ⟹ `&A[idx]`（参数值）/ `0x11e` ⟹ `&B[dim×i+j]`（元数据）；**【推导】** ⟹ **相邻三个描述分别存「值」「元数据」「第三字段」** ⟹ **「同一参数的三个面」**；**成对 id 中** ⟹ `0x11d` ⟹ 固定第 7 个描述，`0x11e` ⟹ 同一 OFF ⟹ **「成对 id」= 「同一描述的两种取法」**
- **为什么 `FUN_1405ebb10` 三次调用 `FUN_1405f4310`？** —— 编译器未做 CSE ⟹ `FUN_1405f4310` **未标记 `const`** ⟹ 原始源码是 `if (tc==3 || tc==2 || tc==1)` 或 `switch` ⟹ MSVC 未内联；**代价** ⟹ 每次含 160 B 元素表查找 ⟹ 三次 ≈ 数十周期；**【推测】不在热循环**（参数查找是初始化/UI 路径）⟹ 未优化
- **为什么 id 280/319/320 用「未减 `0x1000` 的原值」？** —— **`id` 编码了绝对下标 `0x1000 + idx`** ⟹ 减去 `0x1000 × ELEM` 再加回 `OFFSET` ⟹ `0x1000 × ELEM − OFFSET` = **数组在 `base[0]` 之前的固定偏移** ⟹ id 280 ⟹ **0**、id 319 ⟹ **196**、id 320 ⟹ **96** ⟹ **三个数组紧密相邻排在 `base[0]` 附近** ⟹ **不是「负偏移访问」**

### 仍未还原
- `FUN_1405f2320` 的 12 个类型码语义（1/2/3 = float/int32/bool 已知；4/6/7/8/9/10/11/12/14 未定）
- `FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则
- `FUN_1405ebbc0` 的 143 个唯一目标完整表（本轮已提取 90+ 个）
- `0x1405ec505` 的 `lea rax,[rcx+0x38D0]` 的 `rcx` 来源（疑为 `&id[1]`，则偏移 14544 无意义）
- `0x1405ecbb0`/`0x1405ecc8c` 第四张表的 89 项；`0x1405ecce8`/`0x1405ecd08` 的 8+8 项
- id 279 的 64 种组合对应的描述偏移；169 个 88 B 描述的语义名称；127 个 NULL id 的语义
- `FUN_1405eb0f0` 完整名称构造逻辑（`0x1405eb292`/`0x1405eb59d`/`0x1405eb5b1`/`0x1405eb719`）
- `FUN_1405f2360` 的调用方；`_CrtMemBlockHeader` 校验完整路径 `0x1405f26b6`
- `FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容
- `FUN_1405ebb90`（单例+尾调用）与 `FUN_1405ebb10` 的关系
- `elem[+0x9C]`（160 B 元素基础索引）与 `FUN_1405eb0f0` 的完整交互
- `FUN_1405eb790`（ID 规范化器，`0xA6` 通配占位符）与本轮四张表的关系
- mode 0 表（§3.75）与 `FUN_1405ebbc0` 表的 id 集合差异（108 vs 127 个「无效」id）
- `FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现
- `FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义
- `out` 的 `+0x0C` 4 B 字段；`aup_user_ustems` 模块职责
- `FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十七轮（2026-04）

**主题**：四张表的完整条目 —— `FUN_1405ebbc0` 322 项分类、第四张表 89 项映射与 `mod 5` 轮转、id 279 的 15 种组合、描述索引覆盖 158/169

### 核心成果
1. **★★★ `FUN_1405ebbc0` 全部 322 项分类**：
   | 类别 | 数量 | 目标 |
   |---|---|---|
   | **88 B 描述索引** | **102 个索引**（160 个 id） | `lea rax,[r8/rcx+OFF]; ret` |
   | **空描述** | **27 个 id** | `0x1405ec825` ⟹ `+0x18` |
   | **特殊路径** | **127 个 id** | `0x1405ec55a` |
   | **复合** | **2 个 id** | `0x1405ec1ac`(115) / `0x1405ec3ea`(279) |
   | **`0x1405ec505`** | **8 个 id** | idx 164/165/166 三路 |
   - **27 个空描述 id**：`5, 16, 73, 74, 75, 76, 77, 78, 100, 101, 128, 129, 132, 142, 144, 252, 260, 269, 270, 272, 273, 276, 281, 282, 305, 314, 322` ⟹ **【推导】「有数据无元数据」**（mode 0 表有字段但描述数组无对应）
   - **idx 12 ⟹ id 7..18（11 个，缺 16）** ⟹ **同一参数的别名/变体**；**idx 65 ⟹ 114/116/117（3 个）** ⟹ 唯一三 id 组；**idx 0 ⟹ 6 个 id**（19/32/92/93/108/131）⟹ 根描述
2. **★★★ 127 个 id 的精确分解 = 7 + 13 + 89 + 18**：
   | 组 | id 范围 | 数量 | 行为 |
   |---|---|---|---|
   | **特殊 id** | 6, 51, 52, 118, 119, 120, 121 | **7** | 各自返回特定描述 |
   | **第四张表外层** | `[150, 162]` | **13** | 需 `id[1] ∈ [163,251]` |
   | **超出外层** | `[163, 251]` | **89** | **全部返回 NULL** |
   | **子级 id** | `[283, 300]` | **18** | **全部返回 NULL** |
   - **★ `id[0] ∈ [163,251]` 与 `[283,300]` 全部 NULL** ⟹ **只能作为 `id[1]`/`id[2]` 出现**
   - **283..290** = id 279 的 `id[1]`；**291..298** = `id[2]`；**299/300** = 保留
   - **【推导】`FUN_1405ebbc0` 是「`id[0]` 的类型分派器」** ⟹ `id[0]` 决定哪张表，`id[1]`/`id[2]` 是表内索引
3. **★★★ 第四张表 89 项完整映射**（55 个唯一目标 ⟹ 覆盖 54 个描述索引）：
   - **新增覆盖：3, 88..133, 135, 137, 138** ⟹ **正是 §3.76 标记「未覆盖 88..138」的那一段** ✓✓✓
   - **空描述 10 个**：`163, 164, 169, 209, 213, 231, 236, 241, 246, 251`
   - **回填模式**：`idx 91`⟹173,187 / `idx 93`⟹175,192 / `idx 100`⟹182,188 / `idx 105`⟹190,193 / `idx 112`⟹**202,203,204（3 个）**
   - **顺序颠倒**：`206→115` / `207→114`
   - **跳出模式**：`170→149` / `171→3` / `189→0`,`197→0` / `198→2`,`199→2` ⟹ **【推导】特殊语义参数**（全局/主参数/高位保留）
4. **★★★ `mod 5` 轮转规律**（`id[1] ∈ [227,251]`，25 个）：
   | `mod 5` | 索引 | 偏移 | `id[1]` |
   |---|---|---|---|
   | **2** | **133** | `+0x2E28` | 227, 232, 237, 242, 247 |
   | **3** | **137** | `+0x2F88` | 228, 233, 238, 243, 248 |
   | **4** | **135** | `+0x2ED8` | 229, 234, 239, 244, 249 |
   | **0** | **138** | `+0x2FE0` | 230, 235, 240, 245, 250 |
   | **1** | **空描述** | `+0x18` | 231, 236, 241, 246, 251 |
   - **★ 索引间隔 2** ⟹ 133/135/137/138 ⟹ **idx 134/136 是「配套槽位」** ⟹ **与「未覆盖 134,136」完全吻合** ✓✓✓
   - **5 轮 × 5 类 = 25** ⟹ 每类 5 个 id ⟹ **【推导】「5 个同类参数 × 5 种变体」**（5 根弦 × 5 种属性？）
   - **`mod 5 = 1 ⟹ 空描述`** ⟹ 第 2 个变体无描述 ⟹ **【推导】内部/派生参数**
5. **★★★ 重大修正 —— id 279 是 15 种组合（非 8×8 = 64）**：
   - **只有 `id[1] == 290` 进入第三级** ⟹ **7（第二级直接）+ 8（第三级）= 15**
   - 第二级 `id[1] ∈ [283,290]`：283/284 ⟹ 空；**285⟹152** / **286⟹153** / **287⟹154** / 288,289 ⟹ 159 / **290 ⟹ 第三级**
   - 第三级 `id[2] ∈ [291,298]`：291⟹155 / 292⟹157 / 293,294 ⟹ 空 / **295,296⟹156** / 297,298 ⟹ 空
   - **★ 描述索引 152..159 连续 8 个** ⟹ **id 279 = 「8 元素参数组」**
   - **【推测】8 个面 = 「值 / 元数据 / 最小 / 最大 / 默认 / 单位 / 步长 / 显示名」**
6. **★★★ `0x11d`/`0x11e`/`0x11f` = 285/286/287 的双重角色**：
   - **角色 A** ⟹ 「子字段选择器常量」⟹ id 301 的 `id[1]` ⟹ idx 152/153/154
   - **角色 B** ⟹ 「id 279 的 `id[1]` 值」⟹ **同样 idx 152/153/154**
   - **★ 两角色目标完全相同** ⟹ **【推导】id 301 = 扁平寻址（性能）vs id 279 = 层级寻址（结构化）** ⟹ **同一组参数支持两种寻址**
7. **★★★ 描述索引总覆盖 158 / 169**：
   | 表 | 覆盖 | 新增 |
   |---|---|---|
   | 第一张表（322 case） | **102** | — |
   | 第四张表（89 项） | **54** | 3, 88..133, 135, 137, 138 |
   | id 279（15 组合） | **7** | 152, 153, 155, 156 |
   | `0x1405ec505`（8 id） | **3** | 165, 166 |
   | **并集** | **158** | — |
   - **未覆盖 11 个**：`5, 7, 8, 36, 61, 67, 68, 134, 136, 160, 168`
   - **★ 修正** ⟹ idx **7/36/67/68** 实际已通过特殊路径覆盖（7 = `0x11d` 回退 / 36 = id 52 的 `0x11e` / 67 = id 119 / 68 = id 120）⟹ **真实未覆盖 = 7 个**：`5, 8, 61, 134, 136, 160, 168`
   - **【推导】169 个描述 = 5 个参数族**：idx 0..8 根/默认族 / idx 9..87 主参数族（79）/ idx 88..138 复合参数族（51）/ idx 139..167 高位参数族（29，含 id 279 的 152..159）/ idx 168 末尾哨兵
8. **★★★ `FUN_1405ebb90` = `FUN_1405ebb10` 的单例包装器**（48 B）：
   - 签名 `FUN_1405ebb90(obj /*rcx*/)` ⟹ 取单例 `0x1415e1118` ⟹ **尾调用** `jmp 0x1405ebb10`
   - **★ 断言 3434（`0xd6a`）** ⟹ **与 `FUN_1405f4310` 的单例 NULL 断言同一行** ✓✓✓ ⟹ **【推导】通用断言宏/内联函数**
9. **★★★ `FUN_1405eb0f0` 完整结构**：
   - **`id[rsi] < 0x1000` 分支** ⟹ **160 B 元素表查找**（同 `FUN_1405f4310` 路径 A）⟹ `lea r15,[r9+r9*4]; shl r15,5` = `id[rsi]×160`
   - **断言** 346（越界）/ **1843**（`elem[+0x00] != idx`，**与 `FUN_1405f4310` 共用**）✓
   - **★ ★ 字符串 `"."`** ⟹ `mov word ptr [rbp-0x69], 0x2e`（**`0x2E` = `.`**）+ size=1 + cap=15 ⟹ **SSO 单字符**
   - **★ 两次 append** ⟹ `FUN_140234010(r13, &".", 1)` 与 `FUN_140234010(r13+0x20, &".", 1)` ⟹ **`r13` 结构含两个 `std::string`（`+0x00` / `+0x20`）** ⟹ **【推导】0x40 B 结构**
   - **★ `elem[+0x08]`** ⟹ `lea rdx,[r15+8]` ⟹ **160 B 元素的 `+0x08` int32 = 「名称/标签索引」**
   - **★ `cmova`** ⟹ `cmp [rbp-0x51],0xf; cmova rdx,[rbp-0x69]` ⟹ **SSO 判定**
   - **★ 循环** ⟹ `inc esi; cmp esi, 6; jae` ⟹ **遍历 `id[0..5]` 全部 6 个 word**
   - **【推导】名称 = 「层级路径」格式**（如 `"engine.voice.0.pitch"`）⟹ `.` 分隔各层级 ⟹ **与 `id` 多级结构对应**
10. **★★ 断言行号全表（`param_ref.cc`）**：
    | 行 | 地址 | 函数 | 条件 |
    |---|---|---|---|
    | **341**（`0x155`） | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL` |
    | **346**（`0x15a`） | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 |
    | **430**（`0x1ae`） | `0x1405f4439` | `FUN_1405f4310` | 索引越界 |
    | **1843**（`0x733`） | `0x1405f4415` **+** `0x1405eb76f` | 两函数 | **elem[+0x00] != idx**（**共用**） |
    | **1868**（`0x74c`） | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} |
    | **1872**（`0x750`） | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL |
    | **3434**（`0xd6a`） | `0x1405f4427` **+** `0x1405ebbac` | 两函数 | **单例 NULL**（**共用**） |
    - **★ 两组跨函数共用（1843 / 3434）** ⟹ **【推导】同一断言宏/内联函数**
    - **★ 行号分布**：341/346/430（低位）/ 1843/1868/1872（中部）/ 3434（高位，文件末尾）
11. **★ `FUN_141430264` = 致命错误报告**：`mov qword [rsp+0x20], 0; xor r9d,r8d,edx,ecx; call FUN_141430264; int3` ⟹ **5 参数全 0** ⟹ **【推测】`_CrtDbgReportW` / `_invalid_parameter_noinfo`**；触发点 = `_CrtMemBlockHeader` 校验失败（`cmp rax,0x1f; ja`）⟹ **堆损坏**；出现 2 次
12. **★ 修正 §3.76 的 `0x1405ec505`** ⟹ **8 个 id**（308, 311, 312, 313, 315, 316, 317, 318），非 7 个；**且 `rcx` = singleton**（入口 `mov r8, rcx` 后 rcx 未被修改）⟹ `lea rax,[rcx+0x38D0]` = **第 164 个** ✓

### 方法教训（★ ★ 重要）
- **★ ★ 「capstone `op_str` 不含助记符」再次踩坑** ⟹ 正则必须先判 `i.mnemonic == 'lea'` 再匹配 `op_str` ⟹ 否则全部匹配失败返回 None
- **★ ★ 「127 = 7 + 13 + 89 + 18」精确分解法** ⟹ 把「特殊路径」按 id 值域切分 ⟹ 每个值域对应一张表/一类语义 ⟹ **验证总数相等**
- **★ ★ 「`mod 5` 轮转」识别法** ⟹ 同一偏移的 id 列表呈等差（间隔 5）⟹ 分类依据 = `id mod 5` ⟹ **索引间隔 2 ⟹ 配套槽位**
- **★ ★ 「双重角色常量」识别法** ⟹ 同一常量（285/286/287）既作子字段选择器又作 id 值 ⟹ **且目标完全相同** ⟹ **⟹ 同一参数的两种寻址方式**
- **★ ★ 「断言行号跨函数共用」识别法** ⟹ 两个不同函数出现同一断言行号 ⟹ **⟹ 同一断言宏/内联函数** ⟹ 可反推代码复用结构
- **★ ★ 「索引间隔 2 ⟹ 配套槽」** ⟹ 133/135/137 间隔 2 ⟹ 134/136 未被引用 ⟹ **主/配描述交替布局**
- **★ 「`0x2E` = `.` 字符」** ⟹ `mov word ptr [rbp-0x69], 0x2e` + size=1 + cap=15 ⟹ **SSO 单字符字符串** ⟹ **名称层级分隔符**
- **★ 「`r13 + 0x20`」** ⟹ 第二个 `std::string` ⟹ **0x40 B 结构含两个 32 B 字符串**
- **★ 「覆盖统计须扣除特殊路径」** ⟹ idx 7/36/67/68 表面未覆盖 ⟹ 实际通过 `0x11d` 回退 / id 52 / id 119 / id 120 访问 ⟹ **真实未覆盖 7 个而非 11 个**

### 设计意图（反推）
- **为什么描述数组有 169 个元素而只有 158 个被 id 引用？** —— `169 = 13²` ⟹ **【推测】** 13×13 二维布局（但索引映射未见二维规律）；158 被引用 + 11 未引用，真实「未使用」= 7 个（5, 8, 61, 134, 136, 160, 168）；**【推导】169 个描述 = 5 个参数族**：idx 0..8 根/默认族（0 = 根, 1/2/4/6 跨表复用, 7 = `0x11d` 回退, 5/8 保留）/ idx 9..87 主参数族（79 个）/ idx 88..138 **复合参数族**（51 个，第四张表引用；133..138 = `mod 5` 轮转族）/ idx 139..167 **高位参数族**（29 个；152..159 = id 279 的 8 元素组）/ idx 168 末尾哨兵；**每族有独立的 id 寻址方式**（第一张表 / 第四张表 / id 279 三级 / `0x1405ec505`）
- **为什么 `mod 5` 轮转用间隔 2 的索引（133/135/137/138）？** —— 133/135/137 间隔 2 ⟹ **134/136 是配套槽**；138 打破间隔 ⟹ `mod 5 = 0` 的回绕槽；**【推导】每个「主描述」配一个「配套描述」**（如「值 + 单位」「当前 + 目标」「左 + 右」）；**5 类 × 5 轮** ⟹ 每类 5 个 id ⟹ **【推测】「5 根弦 × 5 种属性」**（Pianoteq 物理模型）或「5 个音区 × 5 种参数」；**`mod 5 = 1 ⟹ 空描述`** ⟹ 第 2 个变体无描述 ⟹ **【推导】内部/派生参数**
- **为什么 `0x11d`/`0x11e`/`0x11f` 既是常量又是 id 值？** —— 285/286/287 在 id 301 路径作「`id[1]` 子字段选择器」⟹ idx 152/153/154；在 id 279 路径作「`id[1]` 值」⟹ **同样 idx 152/153/154**；**两角色目标完全相同** ⟹ **【推导】285/286/287 是「参数面的三个维度」的 id 编码** ⟹ **id 301 = 扁平寻址（性能）vs id 279 = 层级寻址（结构化）** ⟹ **同一组参数支持两种寻址**；**152/153/154 = 值/元数据/第三字段** ⟹ id 279 的 152..159 = 8 个面 ⟹ **【推测】8 个面 = 「值 / 元数据 / 最小 / 最大 / 默认 / 单位 / 步长 / 显示名」**
- **为什么 `FUN_1405eb0f0` 用 `"."` 作分隔符？** —— `mov word ptr [rbp-0x69], 0x2e` ⟹ `0x2E` = `.` ⟹ 单字符 SSO 字符串；两次 append 到 `r13` 与 `r13+0x20` ⟹ 两个 `std::string`；**【推导】参数名称 = 「层级路径」格式**（如 `"engine.voice.0.pitch"`）⟹ `.` 分隔各层级 ⟹ **与 `id` 的多级结构（`id[0]`/`id[1]`/`id[2]`）对应**；**`elem[+0x08]` = 「名称/标签索引」** ⟹ 指向名称表；**「无类型」分支用 `" %d"`** ⟹ 空格 + 十进制 id ⟹ 无名称参数的回退命名
- **为什么 27 个 id 有字段但无描述？** —— mode 0 表（§3.75）中有字段映射，但描述数组中无对应描述 ⟹ **「有数据无元数据」** ⟹ **【推导】内部/派生参数**（不暴露给 UI）

### 仍未还原
- `FUN_140234010`（字符串 append）签名与语义；`r13` 指向的 0x40 B 结构完整布局
- `elem[+0x08]`（160 B 元素名称/标签索引）指向的名称表
- idx 5/8/61/160/168 五个完全未使用描述的语义；idx 134/136 两个配套槽的语义
- idx 12 的 11 个 id（7..18，缺 16）为何共用一个描述
- `FUN_141430264` 的确切身份；`FUN_1405eb0f0` 的 `0x1405eb3e5`/`0x1405eb6b4`/`0x1405eb6ee` 分支
- `r13+0x20` 第二个字符串语义；`FUN_1405f2360` 的调用方
- `FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）
- `FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则
- `FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容
- `FUN_1405eb790`（ID 规范化器，`0xA6` 通配占位符）与四张表的关系
- 169 个描述的语义名称；27 个空描述 id 的语义
- mode 0 表（§3.75）与 `FUN_1405ebbc0` 表的 id 集合差异（108 vs 127）
- `FUN_1405f27e0`/`FUN_1405f28a0`/`FUN_1405f3dc0`/`FUN_1405eae30` 完整实现
- `FUN_1402f5130`/`FUN_1402f66e0`/`FUN_1402f52a0` 上下文三元组；`ctx+0x08`/`+0x0C` 语义
- `out` 的 `+0x0C` 4 B 字段；`aup_user_ustems` 模块职责
- `FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十八轮（2026-04）

**主题**：`FUN_1405eb790` ID 规范化器、`0xA6` 通配占位符机制、`FUN_1405f27e0`/`28a0`/`3dc0` id 构造器三元组、ctx RAII 守卫与 `std::string::append`

### 核心成果
1. **★★★ `FUN_1405eb790` = ID 规范化器**（781 B）：
   - 签名 `(id /*rcx*/, out /*rdx*/, arg3 /*r8*/)` ⟹ **返回 `out`（12 B = `{double value /*+0x00*/, int32 flag /*+0x08*/}`）**
   - **★ 修正 §3.76 的「`out` 的 `+0x0C` 4 B 字段」** ⟹ 此 `out` = 12 B，与 `FUN_1405edb00` 的 16 B `out`（`{ptr, mode}`）不同
   - **【推导】`FUN_1405eb790` 的 `out` = 「已求值的参数值」，`FUN_1405edb00` 的 `out` = 「参数引用」**
   - **两条主路径**：`id[0] == 6`（4 B 元素 vector 间接寻址）/ `id[0] == 150`（树 C + 数组 A + 树 B 三级）
2. **★★★ `0xA6` = 166 通配占位符的三步机制**：
   - **① 写入** ⟹ `mov edx, 0xa6; mov word ptr [rbp + rax*2 - 0x30], dx` ⟹ **在 tmp 的第一个 0 word 位置写入 `0xA6`** ⟹ 标记「此位置待填充」
   - **② 检测** ⟹ `cmp word ptr [rbp - 0x3c], ax` ⟹ **`tmp2[1] == 0xA6`** ⟹ 确认这是「复合 id 模板」
   - **③ 填充** ⟹ `tmp2[first_zero] = node[+0x04] + 0x1000` ⟹ 用树 C 节点的基础 id 替换通配符
   - **【推导】通配符 = 「此 word 由运行时查找决定」** ⟹ **id 是「部分求值」的模板** ⟹ `FUN_1405eb790` 把模板 id 规范化为「完全指定」的 id
3. **★★★ 树 C 节点 `+0x04` = 「基础 id」** ⟹ `mov r8d, dword ptr [rbx + 4]` ⟹ `add r8w, 0x1000` ⟹ 写入 tmp2 的第一个 0 word 位置
4. **★★★ 数组 A 的精确公式（第二次独立确认）** ⟹ `lea rdx,[r15+r15*4]`（`id[1] × 5`）⟹ `mov ebx, dword ptr [rcx + rdx*8 - 0x26698]` ⟹ **`base[0] + id[1] × 40 − 0x26698`** ⟹ **与 §3.75 的 id 150 路径（`base[0] + (v×5 − 0x4CD3)×8`，`0x4CD3×8 = 0x26698`）完全一致** ✓✓✓ ⟹ **且用 `id[1]` 原值（未减 `0x1000`）**
5. **★★★ 树 B 查找的 key 来源** ⟹ `FUN_1405e9c70(singleton, key1 = 数组A[id[1]], key2 = tmp2[5] − 0x1000)` ⟹ **`tmp2[5]` = 第 6 个 word** ⟹ **【推导】key1 = 「参数族 id」，key2 = 「族内索引」** ⟹ 与 §3.72 的复合键 `key1×1000+key2` 一致
6. **★★★ `FUN_1405f27e0` = id 模板构造器**（128 B）：
   | `idx` | `out`（6×uint16） |
   |---|---|
   | **0** | `{150, 0x1000, 0, 0, 0, 0}` |
   | **1** | `{150, 0x1001, 0, 0, 0, 0}` |
   | **2** | `{150, 0x1002, 0, 0, 0, 0}` |
   | **>= 3** | **12 B 全零** |
   - **★ `out[0] = 150`（`0x96`）+ `out[1] = 0x1000 + idx`** ⟹ **第四张表的入口 id 模板** ⟹ `idx ∈ {0,1,2}` ⟹ **`id[1] ∈ {0x1000, 0x1001, 0x1002}`** ⟹ **与 `FUN_1405eb790` 分支 2 完全一致** ✓✓✓
7. **★★★ `FUN_1405f28a0` = `id[0]` 常量表**（256 B）：
   - 跳转表 `0x1405f29b4`（**12×int32**）⟹ **`key ∈ [1, 12]`** ⟹ **12 个 case** ⟹ 全部是 `mov word [rcx], K; mov qword [rcx+2], 0; mov word [rcx+0xa], 0`
   - **★ 完整映射**：1→**7** / 2→**8** / **3→11** / 4→**9** / 5→**10** / 6→**12** / 7→**13** / 8→**14** / 9→**15** / 10→**16** / 11→**17** / 12→**18**
   - **★ `out[0] ∈ [7, 18]`** ⟹ **恰好是 §3.77 的 idx 12 ⟹ id 7..18**
   - **★ 顺序异常 `key 3 → 11`**（而非 9）⟹ **【推导】key 3 是「特殊变体」**
   - **★ ★ 解决 §3.77 的「idx 12 缺 16」疑问** ⟹ **key 10 ⟹ `out[0] = 16`** ⟹ **但 id 16 在 `FUN_1405ebbc0` 中映射到空描述**（27 个空描述 id 含 16）⟹ **【推导】key 10 指向「有数据无元数据」的参数**
   - `0x1405f29a6` ⟹ `key ∉ [1,12]` ⟹ 另一路径（需补齐）
8. **★★★ `FUN_1405f3dc0` = id 追加器**（73 B）：`dst = src`（12 B）⟹ **`dst[first_zero] = word`** ⟹ 「追加一个 word 到 id 尾部」
   - **三者关系**：`FUN_1405f27e0` 构造模板 / `FUN_1405f28a0` 查表 / `FUN_1405f3dc0` 复制+追加
9. **★★★ 断言 257（`0x101`）= 「6 word 全非 0」** ⟹ **3 处共用** ⟹ `FUN_1405f27e0`（`0x1405f284e`）/ `FUN_1405f3dc0`（`0x1405f3df7`）/ `FUN_1405eb790`（`0x1405eba4f`）⟹ **【推导】同一内联函数「找第一个 0 word」**
10. **★★★ ctx RAII 守卫**（`FUN_1402f5130` 68 B / `FUN_1402f52a0` 40 B）：
    **ctx 布局（24 B）**：
    | 偏移 | 大小 | 语义 |
    |---|---|---|
    | `+0x00` | 8 B | **对象指针**（`base[0]`）⟹ NULL ⟹ 构造时 `+0x14 = 1` |
    | `+0x08` | 4 B | **排除掩码**（`~` 后与标志位相与） |
    | `+0x0C` | 4 B | **int32**（arg2 的 `+0x0C`）⟹ 与 `+0x08` 比较 |
    | `+0x10` | 4 B | **标志位**（= arg3） |
    | `+0x14` | 1 B | **bool**（acquire 是否成功） |
    - **构造** ⟹ `ctx[+0x00] != NULL` ⟹ `ctx[+0x14] = FUN_1402f67d0(ctx[+0x00], ~ctx[+0x08] & arg3, arg4)`
    - **析构** ⟹ `ctx[+0x00] != NULL && ctx[+0x14] != 0` ⟹ `FUN_1402f69d0(ctx[+0x00], ~ctx[+0x08] & ctx[+0x10])`
    - **★ `~mask & flags`** ⟹ **「排除已持有的位」** ⟹ **【推导】位掩码形式的资源集守卫** ⟹ `FUN_1402f67d0` = acquire（bool）/ `FUN_1402f69d0` = release
11. **★★★ 重大修正 —— `ctx[+0x08]` / `ctx[+0x0C]` 是 ctx 自身字段**（非 `ctx.ptr->`）：
    - **断言 143（`aup_user_ustems`）条件 = `ctx[+0x08] == ctx[+0x0C]`** ⟹ **【推导】「掩码 == 计数」是异常状态**
    - **★ `mov rcx, [rax]` ⟹ `ctx[+0x00]` = 对象指针** ⟹ **修正 §3.77 的「`*ctx.ptr` 的 `+0x17B0`」** ⟹ **实际是 `ctx[+0x00] + 0x17B0` / `+0x17B8` = 4 B 元素 vector**
12. **★★ `FUN_140234010` = `std::string::append(const char*, size_t)`**（373 B）：
    - 签名 `(this /*rcx*/, src /*rdx*/, len /*r8*/)` ⟹ **返回 `this`**
    - **布局**：`+0x00` 16 B **union `{char buf[16]; char* ptr;}`**（SSO 判定 `cmp cap, 0xf; jbe`）/ `+0x10` 8 B **size** / `+0x18` 8 B **capacity**
    - **扩容**：`new_cap = (size + len) | 0xF`（**16 对齐**）；上限 `0x7fffffffffffffff`；**`1.5× 旧容量`** 取较大者；`FUN_140225f50(cap + 1)`（**+1 为 NUL**）
    - **旧缓冲释放** ⟹ `cap+1 <= 0x1000` 直接 delete；否则 `_CrtMemBlockHeader` 校验（`[rbx-8]`，`sub 8`，`cmp 0x1f`）⟹ 失败 ⟹ `FUN_141430264`
    - **错误路径** ⟹ 长度溢出 ⟹ `FUN_14022bf90`；堆损坏 ⟹ `FUN_141430264`（5 参数全 0 + `int3`）
    - **★ 确认 `r13` 指向两个相邻的 32 B `std::string`（`+0x00` / `+0x20`）**，非「0x40 B 结构」
13. **★ 断言行号全表（10 个）**：
    | 行 | 地址 | 函数 | 条件 | 共用 |
    |---|---|---|---|---|
    | **143**（`0x8f`） | `0x1405eba67`+`0x1405eba8b` | `FUN_1405eb790` | `ctx[+0x08]==ctx[+0x0C]` | **2**（`aup_user_ustems`） |
    | **257**（`0x101`） | `0x1405f284e`/`0x1405f3df7`/`0x1405eba4f` | 三函数 | **6 word 全非 0** | **3** |
    | **341**（`0x155`） | `0x1405eb719` | `FUN_1405eb0f0` | `r15 == NULL` | 1 |
    | **346**（`0x15a`） | `0x1405eb744` | `FUN_1405eb0f0` | 索引越界 | 1 |
    | **430**（`0x1ae`） | `0x1405f4439` | `FUN_1405f4310` | 索引越界 | 1 |
    | **679**（`0x2a7`） | `0x1405eba79` | `FUN_1405eb790` | `id[1] ∉ [0x1000,0x1003]` | 1 |
    | **1843**（`0x733`） | `0x1405f4415`+`0x1405eb76f` | 两函数 | **elem[+0x00] != idx** | **2** |
    | **1868**（`0x74c`） | `0x1405ebb62` | `FUN_1405ebb10` | 类型码 ∉ {1,2,3} | 1 |
    | **1872**（`0x750`） | `0x1405ebb74` | `FUN_1405ebb10` | `FUN_1405ebbc0` 返回 NULL | 1 |
    | **3434**（`0xd6a`） | `0x1405f4427`/`0x1405ebbac`/`0x1405eba3d` | 三函数 | **单例 NULL** | **3** |
    - **★ 三组跨函数共用**：**143**（同一 ctx 校验宏）/ **257**（「找第一个 0 word」内联函数）/ **3434**（「单例必须非空」断言宏）
    - **★ 断言文件** ⟹ 9 个在 `param_ref.cc`（`0x1400686f8`），**1 个在 `aup_user_ustems`**（`0x1400192a8`）

### 方法教训（★ ★ 重要）
- **★ ★ 「通配占位符」识别法** ⟹ 同一常量（`0xA6`）既被**写入**又被**检测** ⟹ 写入位置 = 第一个 0 word ⟹ **⟹ 「此 word 由运行时查找决定」**
- **★ ★ 「数组 A 公式第二次独立确认」** ⟹ `base[0] + id[1]×40 − 0x26698` 在 §3.75 与本轮各出现一次 ⟹ **交叉验证成功** ⟹ **`0x4CD3×8 = 0x26698` 关系确认**
- **★ ★ 「断言行号三处共用」识别法** ⟹ 257 出现在 3 个不同函数 ⟹ **⟹ 同一内联辅助函数** ⟹ 可反推代码复用结构
- **★ ★ 「`~mask & flags`」识别法** ⟹ `not edx; and edx, r8d` ⟹ **「排除已持有的位」** ⟹ **位掩码资源守卫**
- **★ 「`out` 大小不一致」是重要信号** ⟹ `FUN_1405eb790` 的 12 B vs `FUN_1405edb00` 的 16 B ⟹ **⟹ 两种不同语义（值 vs 引用）**
- **★ 「`key 3 → 11` 顺序异常」** ⟹ 正常 key 与 out[0] 差 6 ⟹ key 3 差 8 ⟹ **⟹ 特殊变体**
- **★ 「key 10 ⟹ 16 ⟹ 空描述」跨轮次验证** ⟹ 解决 §3.77 的「idx 12 缺 16」疑问 ⟹ **id 16 是「有数据无元数据」参数**
- **★ 「`or rcx, 0xf`」= 16 字节对齐扩容** ⟹ `std::string` 的容量对齐策略
- **★ 「`cap+1 <= 0x1000` 阈值」** ⟹ 小块直接 delete / 大块校验 `_CrtMemBlockHeader` ⟹ **MSVC Debug CRT 行为**

### 设计意图（反推）
- **为什么 id 是「6 word 可变模板」而非固定结构？** —— `id` = 6×uint16 ⟹ **最多 6 级寻址**（`id[0]` 参数族 / `id[1]` 子族 / `id[2]` 实例 / ...）；**`0xA6` 通配占位符** ⟹ **「此 word 由运行时查找决定」** ⟹ **id 是「部分求值」的模板**；**`FUN_1405eb790` 的作用** ⟹ 把模板 id 规范化为「完全指定」的 id：**树 C 查找**（取节点 `+0x04` 基础 id）→ **数组 A 查找**（`base[0] + id[1]×40 − 0x26698` 取 int32）→ **树 B 查找**（`key1, key2` 取节点 `+0x00`）；**【推导】「两阶段 id 解析」** ⟹ **编译期 id（静态）vs 运行期 id（动态）** ⟹ **`FUN_1405eb790` 是「动态 id 求值器」** ⟹ **支持「参数引用参数」**；**6 word 的上限** ⟹ **断言 257** ⟹ **「至少留一个 0 word」** ⟹ **保留一个 word 用于运行时填充** ⟹ **这解释了为何 `FUN_1405f27e0` 只填 2 个 word**
- **为什么 `FUN_1405f28a0` 的 key 3 → `out[0] = 11`（顺序异常）？** —— 正常顺序 key 与 out[0] 差 6；**异常 key 3 → 11**（应为 9）⟹ **【推导】key 3 是「特殊变体」**（可能对应「复合/派生参数」）；**key 10 → 16** ⟹ **id 16 在 `FUN_1405ebbc0` 中映射到空描述** ⟹ **「有数据无元数据」的参数** ⟹ **key 10 是「内部参数」**
- **为什么 ctx 用位掩码而非布尔标志？** —— `~ctx[+0x08] & flags` ⟹ **「排除已持有的位」** ⟹ **位掩码形式的资源集**；构造 `FUN_1402f67d0` ⟹ acquire（bool）；析构 `FUN_1402f69d0` ⟹ release；**【推导】「位掩码资源守卫」** ⟹ **支持「部分持有」**（如「持有第 3、5、7 号资源」）⟹ **比布尔标志更灵活**；`ctx[+0x14]` ⟹ acquire 是否成功 ⟹ 析构时仅在成功时 release ⟹ **RAII 语义**
- **为什么 `std::string::append` 用 16 字节对齐扩容？** —— `new_cap = (size + len) | 0xF` ⟹ **16 字节对齐** ⟹ **【推导】与 SSE/AVX 加载对齐或 MSVC `_string_max_size` 实现一致**；**`1.5× 旧容量`** ⟹ 几何增长 ⟹ 摊销 O(1)；**`max_size = 2^63 − 1`** ⟹ MSVC `std::string::max_size()` 典型值；**`+1 为 NUL`** ⟹ C 风格兼容；**`_CrtMemBlockHeader` 校验仅当 `cap+1 > 0x1000`** ⟹ **【推导】小块（<= 4 KB）走简单 delete，大块需校验块头** ⟹ **MSVC Debug CRT 行为**

### 仍未还原
- `FUN_1405f28a0` 的 `0x1405f29a6` 分支（`key ∉ [1,12]`）；`0x1405f29b4` 跳转表的 12 项目标地址
- `FUN_1405f27e0` 的其他调用方
- `FUN_1402f67d0`（acquire）/ `FUN_1402f69d0`（release）完整实现与资源集语义
- ctx 的 `arg2`（16 B）来源；`ctx[+0x08]`/`ctx[+0x0C]` 的确切含义（掩码 vs 计数）
- `ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）
- 树 C 节点 `+0x04`（基础 id）语义；树 B 节点 `+0x00` 语义；`tmp2[5]`（第 6 个 word）作为 key2 的来源
- 数组 A 的 40 B 元素完整布局；`FUN_1405e9d00`/`FUN_1405e9c70` 节点布局
- `FUN_140234010` 的调用方；`r13` 两个 `std::string` 的语义；`FUN_14022bf90` 实现
- `FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）
- `FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则
- `FUN_14110eb00` 三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容
- 169 个描述的语义名称；27 个空描述 id 的语义
- `FUN_1405eae30` 完整实现；`FUN_1402f66e0`（ctx.obj）
- `FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第七十九轮（2026-04）

**主题**：`FUN_1405f28a0` 尾部闭合、`FUN_1402f67d0`/`69d0` acquire/release 槽机制、`FUN_1402f66e0` 变体 A/B、树 B/C 完整实现、`FUN_1405e9d80` 值提取器与三个取值器

### 核心成果
1. **★★★ `FUN_1405f28a0` 尾部完全闭合**：
   - `0x1405f29a6` ⟹ `xor eax,eax; mov [rcx],rax; mov [rcx+8],eax; ret` ⟹ **`key ∉ [1,12]` ⟹ `out` = 12 B 全零**
   - **★ ★ ★ 方法学警示** ⟹ **函数实际范围 `0x1405f28a0..0x1405f29b1`（273 B）** ⟹ **但 `.pdata` 记录 256 B** ⟹ **短 17 B** ⟹ **反汇编必须越过 `.pdata` 边界继续**
   - **跳转表 `0x1405f29b4`（12×int32）目标全部确认**：key 1..12 ⟹ `0x1405f28c2`/`28d5`/`28e8`/`28fb`/`290e`/`2921`/`2934`/`2947`/`295a`/`296d`/`2980`/`2993`
2. **★★★ `FUN_1402f67d0` = acquire（332 B）**：
   - **槽 160 B × 4**（`lea r14,[rbx+rbx*4]; shl r14,5` = `idx×5×32`）⟹ 循环 `ebx` 0..3
   - **★ 掩码分解** ⟹ `ebp = flags & 0x1F40`（bit 6,8,9,10,11,12）= **快慢路径选择** ⟹ `r12d = flags & 0xE0BF`（= `~0x1F40`）= **槽位掩码** ⟹ `cmove r12d, edx` ⟹ `ebp == 0` ⟹ 不掩码
   - **原子计数** ⟹ `lock xadd slot[+0x08], 1`（计数 A）⟹ `lock inc slot[+0x0C]`（计数 B）
   - **★ `and ebp, 7`** ⟹ `1 & 7 = 1` ⟹ **恒写 `slot[+0x14]`** ⟹ **【推导】`+0x10..+0x1C` 是 4 个 int32 计数器**
   - **失败回滚** ⟹ `0x1402f68d2` ⟹ `rol esi, 1` ⟹ **逆序释放已获取的槽** ⟹ `slot[+0x88] = 0` ⟹ `lock inc slot[+0x0C]` ⟹ `0x1411284c0`
3. **★★★ 浮点常量重大修正** ⟹ **`0x140016d90` 的 f64 = `1e10`（100 亿秒 ≈ 317 年）** ⟹ **超时阈值** ⟹ `comisd xmm6(1e10), slot[+0x78]` ⟹ **若 `1e10 > slot[+0x78]` ⟹ `0x141129060`（重新取时间）** ⟹ **★ 修正 §3.78 推测的「2^-63」** ⟹ 2^-63 是该地址的 **f32** 值 ⟹ **`movsd` 读 8 B ⟹ `1e10`**
4. **★★★ `FUN_1402f69d0` = release（187 B）**：
   - **逆序遍历槽 3→0** ⟹ 与 acquire 正序相反 ⟹ **【推导】LIFO 栈式资源管理**
   - **★ `slot[+0x08] == slot[+0x0C]` ⟹ `slot[+0x68] = 0`** ⟹ **【推导】计数 A = 「已获取」，计数 B = 「已释放」** ⟹ A == B ⟹ 全部释放
   - **★ `slot[+0x80] = slot[+0x88]`；`slot[+0x88] = 0`** ⟹ **【推导】`+0x88` = 「待处理数据」，`+0x80` = 「已处理数据」**
5. **★★★ 槽结构（160 B = `0xA0`）完整布局**（11 字段）：
   | 偏移 | 语义 |
   |---|---|
   | `+0x00` | int32 标识/计数（`FUN_1402f6710`/`6790` 读） |
   | **`+0x08`** | **原子计数 A**（`lock xadd`） |
   | **`+0x0C`** | **原子计数 B**（`lock inc`） |
   | `+0x10..+0x1C` | 4×int32 ⟹ `slot[+0x14]` 写时间戳 |
   | `+0x30` / `+0x38` / `+0x40` | 8 B 时间相关 |
   | **`+0x68`** | int32 时间戳/标记 ⟹ **A == B ⟹ 清零** |
   | **`+0x78`** | **double 时间戳** ⟹ `< 1e10` ⟹ 重新取时间 |
   | **`+0x80`** | 已处理数据（release 接收 `+0x88`） |
   | **`+0x88`** | 待处理数据（acquire 接收 arg3；release 清零） |
   | **`+0x90`** | **子对象** ⟹ `0x141128150`/`8420`/`84c0` |
6. **★★★ `FUN_1402f66e0` = ctx.obj 变体 A/B** ⟹ **解释断言 143**：
   - **变体 A（`0x1402f66e0`，16 B）** ⟹ `out[+0x08] |= ctx[+0x10]`
   - **变体 B（`0x1402f66f0`，19 B）** ⟹ `out[+0x08] |= flags` **且** `out[+0x0C] |= flags`
   - **★ ★ 【推导】** ⟹ **断言 143（`aup_user_ustems`）是「变体 B 的不变式」** ⟹ **`+0x08` = 「已持有位」，`+0x0C` = 「请求位」**
7. **★★★ `FUN_1402f6710` / `FUN_1402f6790`（未命名）—— 槽 1..4 提取**：
   - `FUN_1402f6710(obj, out)` ⟹ `out` = `std::vector<int32>`（24 B）⟹ begin = `new(16)` ⟹ end = cap = begin + 16 ⟹ **读 `obj+0xA0`, `obj+0x140`, `obj+0x1E0`, `obj+0x280` 的 `+0x00`**
   - `FUN_1402f6790(obj, mask)` ⟹ **按位掩码（`rol r8d,1` ⟹ bit 0..3）累加同一批字段** ⟹ 返回 int32
   - **★ ★ 【推导】obj 有 5 个槽（0..4）** ⟹ acquire/release 只处理 0..3 ⟹ **槽 4 是「保留槽」或「全局槽」** ⟹ **【推导】`+0x00` 是「槽权重/计数」**
8. **★★★ `FUN_1405e9d00` = 树 C 查找（384 B）**：
   - **树根 @ `singleton+0x3AA8`** ⟹ **MSVC `_Tree` 节点布局（32 B）**：`+0x00` 左 / `+0x08` 父 / `+0x10` 右 / `+0x18` Color / **`+0x19` Isnil** / **`+0x1C` 键** / **`+0x20` 索引**
   - **`lower_bound` 遍历** ⟹ 命中 ⟹ **返回 `&vec16[idx]`**（`singleton+0x3A90` 的 16 B 元素）⟹ 越界 ⟹ `FUN_14022bff0`
   - **`singleton` 布局**：`+0x3A88` 引用计数 / **`+0x3A90` vec16.begin** / **`+0x3A98` vec16.end** / **`+0x3AA8` 树 C 根** / **`+0x3AB8` 树 B 根**
9. **★★★ `FUN_1405e9c70` = 树 B 查找（133 B）** ⟹ **`imul r9d, edx, 0x3e8; add r9d, r8d`** ⟹ **★ 复合键 = `key1 × 1000 + key2`** ✓（与 §3.72 一致）⟹ **树根 @ `singleton+0x3AB8`** ⟹ **【推导】`key2 ∈ [0, 999]`**
10. **★★★ `FUN_1405e9d80` = 值提取器（365 B）**：
    - 签名 `(singleton /*rcx*/, ctx /*rdx*/, out /*r8*/)`
    - **第 1 步** ⟹ `FUN_1405eb790(&tmp, ctx, ctx)` ⟹ **★ arg3 = ctx 本身**
    - **第 2 步** ⟹ 6×uint16 逐 word 比较 ⟹ **不等 ⟹ `0x1405e9ec8` ⟹ 递归 `FUN_1405e9d80(&tmp, ctx, out)`**
    - **第 3 步** ⟹ `FUN_1405f4310(singleton)` ⟹ 类型码 ⟹ **3 ⟹ bool / 2 ⟹ int32（`cvtsi2ss`）/ 1 ⟹ float / 其他 ⟹ 0.0f**
    - **★ int32/float 路径** ⟹ `FUN_1405ebb90` 取描述 ⟹ **`FUN_140841650(desc[+0x10], v, 1)` ⟹ V2U**
    - **返回值** ⟹ `*out = xmm6`（float）`+ movzx eax, bl`（bool）
11. **★★★ 三个取值器**（`FUN_1405ea1c0` bool / `FUN_1405ed5d0` int32 / `FUN_1405ea970` float）：
    - **★ 双层跳转表** ⟹ **字节表（17 项）+ int32 表（17 项）** ⟹ **`id[0] ∈ [7, 23]`** ⟹ **MSVC 稀疏 switch** ⟹ **【推导】字节表把 17 个 case 映射到少量目标组 ⟹ 代码去重**
      | 函数 | 类型 | 前置规范化 | 字节表 | int32 表 |
      |---|---|---|---|---|
      | `FUN_1405ea1c0` | bool | **无** | `0x1405ea400`/`0x1405ea41c` | `0x1405ea3f8`/`0x1405ea414` |
      | `FUN_1405ed5d0` | int32 | **无** | `0x1405ed748`/`0x1405ed764` | `0x1405ed740`/`0x1405ed75c` |
      | `FUN_1405ea970` | float | **有** | `0x1405eab98`/`0x1405eabb4` | `0x1405eab90`/`0x1405eabac` |
    - **★ 掩码校验** ⟹ `(obj[+0x08] & edi) == edi` ⟹ 失败 ⟹ 断言（`edi ∈ {4, 5}`）
    - **★ ★ 迭代求值循环** ⟹ `cur = {obj[+0x00], 0}; depth = 0; while (id[depth] != 0 && depth < 6) cur = *FUN_1405edb00(id, &tmp, &depth, &cur)` ⟹ **【推导】`FUN_1405edb00` = 「单步求值器」** ⟹ 返回 `{obj /*+0x00*/, mode /*+0x08*/}`（16 B）
    - **★ mode → 值转换**：**mode 2 ⟹ `*(int32*)obj` / mode 1 ⟹ `*(float*)obj`（NaN ⟹ true，`jp`）/ mode 3 ⟹ `*(uint8*)obj`**
    - **★ `cur.obj == NULL` 特殊路径** ⟹ `id[0] == 73`（`0x49`）/ `id[0] == 74`（`0x4A`）⟹ **【推导】id 73/74 是「无对象的特殊参数」**
    - **★ `FUN_1405ea970` 规范化触发条件** ⟹ **`id[0] == 6`**（无条件）**或** **`id[0] == 150 && id[2] == 0xA6 && id[4] == 0`** ⟹ **★ ★ 确认 `0xA6` 通配符位于索引 2** ⟹ 与 `FUN_1405eb790` 的 `tmp = {150, 0x1000+idx, 0, ...}` 的「第一个 0 word 位置 = 索引 2」一致 ✓✓✓
12. **★★★ `FUN_140841650` = V2U** ⟹ **字符串 `'ouch V2U ! '`（`0x14008c790`）确认函数名**：
    - 签名 `V2U(desc /*rcx*/, value /*xmm1*/, dir /*r8b*/)` ⟹ 返回 float
    - **★ vtable 三次虚调用** ⟹ **`+0x00` 下界 / `+0x08` 上界 / `+0x20` 归一化值**
    - **范围检查** ⟹ `min <= value <= max` ⟹ 失败 ⟹ 错误报告 `'_controlfp: ' + ... + 'ouch V2U ! ' + max + ', v=' + value + ' u=' + min`
    - **边界钳位** ⟹ `0 <= xmm6 <= 1.0` 正常返回；否则 `|x| < 1e-8 ⟹ 0.0` / `|1−x| < 1e-8 ⟹ 1.0`
    - **符号掩码 `0x1400185d0`** ⟹ `andps` 取绝对值 ⟹ **epsilon `0x14001ec30` f64 = `1e-08`**
    - **★ `dir`（`r8b`）** ⟹ **【推导】`1` = 「值 → 归一化」（V2U），`0` = 「归一化 → 值」（U2V）**
13. **★ ★ 浮点常量表（修正版）**：
    | 地址 | f32 | f64 | 用途 |
    |---|---|---|---|
    | **`0x140016d90`** | 1.0842021724855044e-19（2^-63） | **`1e10`** | **超时阈值**（`movsd` 读 8 B） |
    | **`0x140016fdc`** | **`1.0f`** | 1.999159278904387e+37 | bool→float / V2U 的 1.0 |
    | `0x140015700` | 0.0f | 0.0 | 零 |
    | **`0x14001ec30`** | -8.1418283642171e+20 | **`1e-08`** | **V2U 的 epsilon** |
    | **`0x1400185d0`** | nan | nan | **V2U 的符号掩码** |
14. **★ 字符串常量表（新增）**：`0x14008c780` = `'_controlfp: '` / **`0x14008c790` = `'ouch V2U ! '`**（V2U 函数名）/ `0x14008c748` = `', v='` / `0x14008c744` = `' u='` / `0x141601670` = 全局 ostringstream
15. **★ 断言全表增至 12 个**（新增 2 个）：
    | 行 | 地址 | 函数 | 条件 | 共用 |
    |---|---|---|---|---|
    | **579**（`0x243`） | **`0x1405ed71c`** | `FUN_1405ed5d0` | `cur.mode != 2` | 1（**`param_ref.hh`**） |
    | **2465**（`0x9a1`） | **`0x1405ed72e`** | `FUN_1405ed5d0` | 掩码校验失败 | 1 |
    - **★ 三组跨函数共用**：**143**（2）/ **257**（3）/ **3434**（3）
    - **★ 断言文件** ⟹ **10 个在 `param_ref.cc`**，**1 个在 `aup_user_ustems`**，**1 个在 `param_ref.hh`**
    - **★ 【推导】** ⟹ **断言 579 在 `param_ref.hh`** ⟹ `FUN_1405ed5d0` 的类型转换逻辑是头文件内联函数

### 方法教训（★ ★ 重要）
- **★ ★ ★ `.pdata` 边界可短于函数体** ⟹ `FUN_1405f28a0` 实际 273 B，`.pdata` 记 256 B ⟹ **反汇编必须越过 `.pdata` 边界继续** ⟹ **「`end == next.begin` 链式展开」之外还需「检查 `ja`/`jmp` 的目标是否落在 `.pdata` 之外」**
- **★ ★ ★ `movsd` vs `movss` 决定常量解释** ⟹ `0x140016d90` 的 f32 = 2^-63，f64 = `1e10` ⟹ **`movsd xmm6, [...]` 读 8 B ⟹ `1e10`（超时阈值）** ⟹ **同一地址的两种解释差异巨大**
- **★ ★ 「`and X, 0x1f40` + `and Y, 0xffffe0bf`」识别法** ⟹ 互补掩码 ⟹ **「快慢路径选择位」+「实际槽位掩码」**
- **★ ★ 「`lock xadd` vs `lock inc` 分离」识别法** ⟹ 两个原子计数 ⟹ **【推导】acquire 计数 / release 计数** ⟹ `A == B` ⟹ 平衡条件
- **★ ★ 「`rol esi, 1`」识别法** ⟹ 位掩码左旋 ⟹ **逆序遍历** ⟹ **LIFO 栈式资源管理**
- **★ ★ 「`or [rdx+8], eax` + `or [rdx+0xc], eax`」识别法** ⟹ **两个字段同时或** ⟹ **解释 `A == B` 类断言**
- **★ ★ 「字节表 + int32 表」双层跳转表识别法** ⟹ `movzx eax, byte [rax + TBL1]; mov r8d, dword [rbp + rax*4 + TBL2]` ⟹ **MSVC 稀疏 switch** ⟹ **代码去重**
- **★ ★ 「`while (id[depth] != 0 && depth < 6)`」迭代求值模式** ⟹ `cur = *FUN_1405edb00(id, &tmp, &depth, &cur)` ⟹ **单步求值器 + 深度上限 6** ⟹ **与 id 的 6 word 结构呼应**
- **★ 「`jp` 在 `ucomiss` 之后」识别法** ⟹ **NaN ⟹ true** ⟹ IEEE 754 传播
- **★ 「`comisd X, Y; jbe` + `call`」识别法** ⟹ **超时判定** ⟹ `1e10` 是「合理时间戳上限」
- **★ 「`andps` + `nan` 常量」识别法** ⟹ **取绝对值**（符号掩码）
- **★ 字符串 `'ouch V2U ! '` 是函数名的直接证据** ⟹ **错误报告字符串常含函数名**

### 设计意图（反推）
- **为什么槽有 5 个而 acquire/release 只处理 4 个？** —— `FUN_1402f6710`/`6790` 读 `obj+0xA0..obj+0x280` ⟹ 槽 1..4 ⟹ 5 个槽存在；acquire/release 循环 `cmp ebx, 4` ⟹ 只处理槽 0..3；**【推导】槽 0 是「主槽」（持有 ctx 的对象）** ⟹ **槽 1..4 是「辅助槽」** ⟹ `FUN_1402f6710` 收集槽 1..4 的 `+0x00`（权重/计数）为 `vector<int32>` ⟹ `FUN_1402f6790` 按掩码求和 ⟹ **【推导】用于「按槽加权求值」**；**掩码 `0x1F40`（bit 6,8,9,10,11,12）不在 bit 0..3 范围** ⟹ **【推导】这些位是「获取方式」标志而非槽选择** ⟹ `ebp != 0` ⟹ 带校验的获取（`0x141128420` 返回 bool）⟹ **【推导】校验「资源是否仍有效」**
- **为什么 release 用逆序（3→0）？** —— acquire 正序（0→3）⟹ release 逆序（3→0）⟹ **LIFO 栈式资源管理**；**【推导】依赖关系**：槽 3 可能依赖槽 2 ⟹ 槽 2 依赖槽 1 ⟹ ... ⟹ **逆序释放避免「释放依赖资源」** ⟹ 与 C++ 析构顺序一致；**失败回滚也用逆序** ⟹ `rol esi, 1` ⟹ **【推导】回滚时同样遵循 LIFO**
- **为什么用两个原子计数（`+0x08`/`+0x0C`）而非一个引用计数？** —— `+0x08`（计数 A）⟹ `lock xadd` ⟹ acquire 时递增；`+0x0C`（计数 B）⟹ `lock inc` ⟹ release/回滚时递增；**`A == B` ⟹ `slot[+0x68] = 0`** ⟹ 「全部释放」判定；**【推导】双计数避免「读写竞争」** ⟹ acquire 与 release 可并发 ⟹ **`A − B` = 「当前持有数」** ⟹ 比单个引用计数更能检测「泄漏」⟹ **【推导】`A == B` 是「平衡」条件** ⟹ `+0x68` 记录「最近一次获取时间戳」⟹ 平衡时清除；**内存序** ⟹ `lock xadd`/`lock inc` ⟹ **全屏障** ⟹ **【推导】跨线程同步**
- **为什么 `FUN_1402f66e0` 有两个变体（A 只或 `+0x08`，B 两个都或）？** —— 变体 A ⟹ 「只标记已持有」；变体 B ⟹ 「同时标记已持有与请求」；**【推导】`+0x08` = 「已持有位」，`+0x0C` = 「请求位」** ⟹ 变体 A 用于「已持有即请求」的场景 ⟹ 变体 B 用于「显式区分」的场景；**断言 143（`aup_user_ustems`）** ⟹ `ctx[+0x08] == ctx[+0x0C]` ⟹ **变体 B 的不变式** ⟹ 在用户音轨上下文中要求「已持有 == 请求」⟹ **【推导】防止「请求未持有的资源」**
- **为什么 `FUN_1405ea970`（float）需要前置规范化而 bool/int32 不需要？** —— float 是「主参数类型」⟹ 需要完整的 ID 规范化；bool/int32 是「派生类型」⟹ **【推导】其 id 已在构造时规范化** ⟹ 不需再次处理；**幂等性** ⟹ 规范化后的 id 再次规范化 ⟹ 不变 ⟹ 6 word 比较相等 ⟹ 不递归 ✓；**`FUN_1405e9d80`（统一入口）对所有类型都规范化** ⟹ **【推导】双重规范化是幂等的** ⟹ `FUN_1405ea970` 的前置规范化是「防御性」或「直接调用场景」的需要
- **为什么取值器用双层跳转表（字节表 + int32 表）？** —— 17 个 case（`id[0] ∈ [7, 23]`）⟹ **字节表把 17 个 case 映射到少量目标组** ⟹ int32 表给出实际跳转地址 ⟹ **MSVC 稀疏 switch 的标准实现**；**【推导】代码去重** ⟹ 多个 `id[0]` 值共享同一处理逻辑 ⟹ **【推导】`id[0]` 分组语义**；**两张表** ⟹ **【推导】第一张用于「ctx 构造参数」，第二张用于「掩码校验参数」** ⟹ 两次独立分派
- **为什么 V2U 需要边界钳位到 [0, 1]？** —— `xmm6 = vtable[+0x20]()` ⟹ 归一化值 ⟹ 理论上在 [0, 1]；**浮点误差** ⟹ 计算可能超出 [0, 1] 一点点 ⟹ **钳位避免越界**；**epsilon `1e-8`** ⟹ `|x| < 1e-8 ⟹ 0.0`；`|1−x| < 1e-8 ⟹ 1.0` ⟹ **【推导】精确端点吸附** ⟹ 保证 `u == 0.0` 与 `u == 1.0` 的精确性 ⟹ 避免「0.99999999」这类值进入下游计算；**符号掩码 `0x1400185d0`** ⟹ `andps` ⟹ 取绝对值 ⟹ **【推导】负值也钳位到 0**

### 仍未还原
- `FUN_1405ea1c0` 的 `0x1405ea3e4`/`0x1405ea3d2`/`0x1405ea36e`/`0x1405ea3ad` 路径（掩码失败 / 其他 mode / id 73 / id 74）
- `FUN_1405ea970` 的 `0x1405eab32`（递归）/ `0x1405eab69`（掩码失败）路径
- 17 项双层跳转表的具体内容（字节表与 int32 表的 17 项值）
- `FUN_1405edb00` 的 4 参数语义（`id`, `&tmp`, `&depth`, `&cur`）与 mode 0..13 完整映射（§3.75 记录 322 case）
- `FUN_140841650` 的 `0x140841898`（正常返回）与 `0x1408418bf`（错误）路径；`dir`（`r8b`）的完整语义
- `0x141128150`/`0x141128420`/`0x1411284c0`/`0x141128940`/`0x141129060`/`0x141129850` 的语义（子对象操作 / 时间源）
- 槽 `+0x90` 子对象的布局
- ctx 的 `arg2`（16 B）来源；`ctx[+0x08]`/`ctx[+0x0C]` 的确切含义
- `ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）
- 树 C 节点 `+0x04`（基础 id）语义；树 B 节点 `+0x00` 语义；`vec16` 16 B 元素布局
- 数组 A 的 40 B 元素完整布局
- `FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）
- `FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则
- `FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容
- 169 个描述的语义名称；27 个空描述 id 的语义；id 73 / 74 的语义
- `FUN_1405eae30` 完整实现；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

---

## 第八十轮（2026-04）

**主题**：17 项双层跳转表完整解码、掩码→槽位映射（4⟹槽2 / 5⟹槽0+2）、`com\bas\chrono.cc` 时间模块、魔数 `0x74F8E4A7`、槽 `+0x90` 子对象布局与慢锁监控

### 核心成果
1. **★★★ 六张 17 项字节表全部相同** ⟹ **只有 2 个组**：
   ```
   字节表索引:  0  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16
   id[0]:       7  8  9  10 11 12 13 14 15 16 17 18 19 20 21 22 23
   组:          0  0  0  0  0  0  0  0  0  0  0  1  1  0  0  0  0
   ```
   | `id[0]` | 组 | `r8d` | `edi` | 获取的槽 |
   |---|---|---|---|---|
   | **7–17**（11 个） | 0 | **4** | **4** | **槽 2** |
   | **18, 19** | **1** | **5** | **5** | **槽 0 + 槽 2** |
   | **20–23**（4 个） | 0 | **4** | **4** | **槽 2** |
   | **越界** | **1** | **5** | **5** | **槽 0 + 槽 2** |
   - **目标地址**：`FUN_1405ea1c0` ⟹ `0x1405ea209`/`0x1405ea20e`（表1）/ `0x1405ea25b`/`0x1405ea256`（表2）；`FUN_1405ed5d0` ⟹ `0x1405ed619`/`0x1405ed61e` / `0x1405ed66b`/`0x1405ed666`；`FUN_1405ea970` ⟹ `0x1405eaa3e`/`0x1405eaa43` / `0x1405eaa95`/`0x1405eaa90`
   - **★ ★ 修正 §3.79 的「17 个 case」表述** ⟹ **实际是 2 个 case 组 + 15 个 default** ⟹ **【推导】源码形如 `switch (id[0]) { case 18: case 19: flags = 5; break; default: flags = 4; }`**
2. **★★★ 掩码 → 槽位映射（★ 关键机制）**：
   - **`flags = 4`** ⟹ `flags & 0xE0BF = 4` ⟹ `bt 4, ebx` ⟹ **只在 `ebx == 2` 为真** ⟹ **★ 只获取槽 2**
   - **`flags = 5`** ⟹ `flags & 0xE0BF = 5` ⟹ `bt 5, ebx` ⟹ **`ebx == 0` 或 `ebx == 2`** ⟹ **★ 获取槽 0 + 槽 2**
   - **★ 【推导】槽 2 = 「主数据槽」** ⟹ **槽 0 = 「额外资源槽」** ⟹ **id 18/19 是「需要额外资源/权限的参数」**
   - **★ 越界 `id[0]` ⟹ 掩码 5** ⟹ **【推导】保守策略** ⟹ 未知 id 获取更多资源
   - **★ 表 1 与表 2 分组相同** ⟹ **同一 switch 的两次展开** ⟹ **【推导】源码中 `switch (id[0])` 出现两次**
3. **★★★ `FUN_141129060` = `__rdtsc()`**（9 B）⟹ `rdtsc; shl rdx,0x20; or rax,rdx; ret` ⟹ **返回 64 位 TSC** ⟹ **acquire/release 的「重新取时间」= 读 TSC**
4. **★★★ `FUN_141128940` / `FUN_141128950` = 返回 `1e-12`（double）** ⟹ **TSC × `1e-12` = 秒** ⟹ **★ 【推导】TSC 频率假设 1 GHz** ⟹ `1e-12` = 1 ps/tick
5. **★★★ `FUN_1411290a0` = 相对时间计算** ⟹ `this[+0x1E] == 0` ⟹ `0.0`；否则 ⟹ **`(now − this[+0x00]) × 1e-12`** ⟹ **★ 负值用「无符号 64 位 → double」精确转换**（`and ecx,1; shr rax,1; or rax,rcx; cvtsi2sd; addsd xmm0,xmm0`）⟹ **【推导】处理 TSC 回绕**
6. **★★★ `FUN_141129110` = 带断言的 byte 写入** ⟹ `cmp edx, 0x100; jae` ⟹ **断言 `value < 256`** ⟹ `this[+0x1C] = value` ⟹ `this[+0x1D] = 0` ⟹
   **★ ★ 断言 251（`0xfb`）的文件 = `'com\\bas\\chrono.cc'`（`0x14008f240`）** ⟹ **★ 新模块归属** ⟹ 11 个 chrono 函数
7. **★★★ `FUN_141128150` = 带超时监控的 mutex lock（288 B）**：
   - **`this[+0x00]` = mutex 对象** ⟹ `0x141128290`（阻塞 lock）/ `0x141128430`（try_lock）
   - **`this[+0x08]` = 监控配置** ⟹ NULL ⟹ 直接阻塞 lock ⟹ `[+0x20]` = **超时阈值（double 秒）** ⟹ `[+0x00]`+`[+0x10]`+`[+0x18]` = **`std::string` 名称**（SSO 判定 `cmp [rdx+0x18], 0xf`）
   - **超时 == 0** ⟹ 直接阻塞 lock；**超时 != 0** ⟹ 先 `try_lock` ⟹ 失败则阻塞 lock ⟹ 计时 ⟹ **`(t1 − t0) × 1e-12`**
   - **警告格式** ⟹ **`'Mutex ' + 名称 + ' slow lock: ' + 等待时间 + ' > ' + 阈值`**
   - **字符串**：`0x14008df20` = `'Mutex '` / `0x14008df10` = `' slow lock: '` / `0x14008df0c` = `' > '`
   - **★ 【推导】慢锁监控** ⟹ **【推导】仅在 Debug/诊断构建启用**
8. **★★★ 魔数 `0x74F8E4A7`** ⟹ `this[+0x14]` ⟹ **try_lock / unlock 均校验** ⟹ 失败 ⟹ **`FUN_14110e9b0`（★ 新错误函数，3 参数）** ⟹
   `rcx` = 行号字符串（`0x140016cc0` = `'1322'`）⟹ `rdx` = 数据（`0x140016ca8`）⟹ `r8d` = 期望值 ⟹ **★ 【推导】`FUN_14110e9b0(行号, 数据, 期望值)` = 「带行号的断言/错误报告」**
9. **★★★ 槽 `+0x90` 子对象布局（完整）**：
   | 偏移 | 语义 |
   |---|---|
   | **`+0x00`** | **mutex 对象** ⟹ `0x141128290` / `0x141128430` |
   | **`+0x08`** | **监控配置 / 原子计数器** ⟹ `[+0x20]` 超时 / `[+0x00]`+`[+0x10]`+`[+0x18]` `std::string` 名称 / **`[+0x4C]` 原子计数（饱和到 `0x7FFFFFFE`）** |
   | **`+0x10`** | **锁计数** ⟹ try_lock `inc` / unlock `dec` |
   | **`+0x14`** | **魔数 `0x74F8E4A7`** ⟹ 对象类型标记 |
   | `+0x1C` / `+0x1D` | uint8 ⟹ `FUN_141129110` 写（断言 < 256）/ 写 0 |
   | `+0x1E` | **bool 标志** ⟹ `FUN_1411290a0` 读 |
10. **★★ `FUN_141128420` = try_lock 包装（16 B）** ⟹ `mov rcx,[rcx]; jmp 0x141128430` ⟹ **`FUN_141128430` = try_lock 实现（160 B）**：
    - 魔数校验 ⟹ `FUN_14141e720`（内层 try_lock，返回 int，0 = 成功）⟹ `sete al`
    - **`this[+0x00] == NULL` 分支** ⟹ 用 `this[+0x08]` ⟹ **`[+0x4C]` 饱和到 `0x7FFFFFFE`**（`cmp [rdi+0x4c], 0x7fffffff; jne 0x141128493; mov [rdi+0x4c], 0x7ffffffe`）⟹
      **★ 【推导】仅当计数已达 INT_MAX 时才饱和并失败**（`0x141128493` ⟹ `mov al, 1` ⟹ 否则直接成功）⟹ **【推导】引用计数上限保护**
    - **成功 ⟹ `inc dword ptr [rbx + 0x10]`**
11. **★★ `FUN_1411284c0` = unlock 包装（82 B）** ⟹ 魔数校验 ⟹ **`dec dword ptr [rcx + 0x10]`** ⟹ `jmp 0x14141e744`（内层 unlock）
12. **★★ `FUN_141129850` = IAT 跳板（7 B）** ⟹ `jmp qword ptr [rip + 0x535e39]` ⟹ `0x14165f690` ⟹ acquire 中 `r13d = eax` ⟹ **32 位时间值**
13. **★★ 浮点常量（chrono）** ⟹ `0x14159cb40` = `0x14159cb48` = `0x14159cb50` = **`1e-12`（double）**
14. **★★ IAT 间接调用** ⟹ `0x14165f510`（`FUN_141129070`）/ `0x14165f690`（`FUN_141129850`）/ `0x14165f708`（`FUN_1411290a0`）
15. **★★ 断言全表增至 13 个，六组共用**：
    | 行 | 地址 | 函数 | 条件 | 共用 |
    |---|---|---|---|---|
    | **143** | `0x1405eba67`+`0x1405eba8b` | `FUN_1405eb790` | `ctx[+0x08]==ctx[+0x0C]` | **2**（`aup_user_ustems`） |
    | **251** | **`0x141129128`** | **`FUN_141129110`** | **`value >= 256`** | **1**（**`com\bas\chrono.cc`**） |
    | **257** | `0x1405f284e`/`0x1405f3df7`/`0x1405eba4f` | 三函数 | **6 word 全非 0** | **3** |
    | **341** / **346** / **430** / **679** / **1868** / **1872** | — | — | — | 各 1 |
    | **579** | **`0x1405ea3d2` + `0x1405ed71c`** | **`FUN_1405ea1c0` + `FUN_1405ed5d0`** | **`cur.mode` 不匹配** | **2**（**`param_ref.hh`**） |
    | **1843** | `0x1405f4415`+`0x1405eb76f` | 两函数 | `elem[+0x00] != idx` | **2** |
    | **2465** | **`0x1405ea3e4` + `0x1405ed72e`** | **`FUN_1405ea1c0` + `FUN_1405ed5d0`** | **掩码校验失败** | **2**（`param_ref.cc`） |
    | **3434** | `0x1405f4427`/`0x1405ebbac`/`0x1405eba3d` | 三函数 | **单例 NULL** | **3** |
    - **★ 六组跨函数共用**：143（2）/ 257（3）/ 579（2）/ 1843（2）/ 2465（2）/ 3434（3）
    - **★ 断言文件** ⟹ 10 个 `param_ref.cc` / 1 个 `aup_user_ustems` / 1 个 `param_ref.hh` / 1 个 `com\bas\chrono.cc`
    - **★ 【推导】** ⟹ 断言 579 在 `param_ref.hh` ⟹ **取值器的类型转换逻辑是头文件内联函数** ⟹ `FUN_1405ea1c0` 与 `FUN_1405ed5d0` 共享同一内联辅助函数（参数化 mode）

### 方法教训（★ ★ 重要）
- **★ ★ ★ 「字节表只有 2 个组」识别法** ⟹ 17 项字节表值域仅 {0, 1} ⟹ **⟹ 源码中只有 2 个 case 分支** ⟹ **⟹ 修正「17 个 case」的表述**
- **★ ★ ★ 「掩码 → 槽位映射」推导法** ⟹ `flags & 0xE0BF` 后 `bt flags, idx` ⟹ **bit i ⟹ 槽 i** ⟹ **⟹ 掩码 4 ⟹ 槽 2；掩码 5 ⟹ 槽 0 + 槽 2** ⟹ **这是「掩码即槽集合」的通用规律**
- **★ ★ ★ 「`rdtsc` + `shl rdx, 0x20; or rax, rdx`」= `__rdtsc()`** ⟹ 识别 64 位 TSC 读取
- **★ ★ 「`and ecx,1; shr rax,1; or rax,rcx; cvtsi2sd; addsd`」= 无符号 64 位 → double 精确转换** ⟹ 处理 `2^63` 以上的值 ⟹ **⟹ 指示「无符号计数器」**
- **★ ★ 「`cmp dword [rdi+0x4c], 0x7fffffff; jne; mov [rdi+0x4c], 0x7ffffffe`」= 饱和减法保护** ⟹ **⟹ 引用计数上限 INT_MAX**
- **★ ★ 「魔数 + `FUN_14110e9b0(行号, 数据, 期望值)`」识别法** ⟹ **对象类型标记** ⟹ **⟹ 防止对未初始化对象调用方法**
- **★ ★ 「`0x140016cc0 = '1322'` 是行号而非文件名」** ⟹ `FUN_14110e9b0` 的 `rcx` 参数是**行号字符串** ⟹ **⟹ 与 `FUN_14110ca30`（`rcx` = `__FILE__`）区分**
- **★ ★ 「断言文件 = 模块归属」再次验证** ⟹ 断言 251 ⟹ `'com\\bas\\chrono.cc'` ⟹ **11 个 chrono 函数**
- **★ 「`cmp qword [rdx+0x18], 0xf` + `mov r8, [rdx+0x10]`」= `std::string` SSO 判定** ⟹ 复用 §3.78 的布局知识
- **★ 「`comisd xmm7, xmm8; jbe` + 字符串拼接」= 超时警告** ⟹ 诊断用途

### 设计意图（反推）
- **为什么 17 项跳转表只有 2 个组？** —— 字节表把 17 个 `id[0]` 值映射到 2 个目标组 ⟹ **编译器生成的「两路归并」** ⟹ **★ 源码形如 `switch (id[0]) { case 18: case 19: flags = 5; break; default: flags = 4; }`** ⟹ **【推导】id 18 / 19 是唯一的「特殊参数族」** ⟹ 需要额外资源（槽 0）；**★ 越界 `id[0]` 归入 grp1** ⟹ **【推导】保守策略** ⟹ 未知 id 获取更多资源 ⟹ 避免「资源不足导致的静默失败」；**★ 表 1 与表 2 分组相同** ⟹ **【推导】源码中 `switch (id[0])` 出现两次** ⟹ 第一次用于 ctx 构造参数，第二次用于掩码校验
- **为什么掩码 4 ⟹ 只获取槽 2？** —— `flags = 4` ⟹ `bt 4, ebx` ⟹ 只在 `ebx == 2` 为真；`flags = 5` ⟹ `ebx == 0` 或 `ebx == 2`；**【推导】槽 2 = 「主数据槽」** ⟹ **槽 0 = 「额外资源槽」**；**【推导】槽 1 / 3 / 4 在 `FUN_1405ea1c0` 路径中不获取** ⟹ 由其他路径获取 ⟹ **【推导】`FUN_1402f6710`/`6790` 读槽 1..4 的 `+0x00`（权重）** ⟹ **槽 1..4 是「辅助槽」，其 `+0x00` 字段是权重/计数** ⟹ **槽 0 与槽 2 是「主槽」**
- **为什么 `FUN_141129060` 用 `rdtsc` 而非 `QueryPerformanceCounter`？** —— `rdtsc` ⟹ **单条指令** ⟹ 开销最小（约 20-30 周期）⟹ 适合高频计时；**`1e-12` 换算系数** ⟹ **【推导】TSC 频率假设 1 GHz** ⟹ **【推导】实际运行时 TSC 频率可能不同** ⟹ **这是「近似计时」** ⟹ 仅用于「慢锁警告」等诊断用途；**★ `FUN_1411290a0` 的无符号转换** ⟹ **这是「无符号 64 位 → double」的精确转换** ⟹ **【推导】处理 TSC 回绕** ⟹ `2^63` 以上的值需要两段转换 ⟹ 避免精度损失；**★ `FUN_141129070` 用 `mov eax, eax`（零扩展）** ⟹ **【推导】API 返回 uint32** ⟹ **【推导】`1e-12` 对 `GetTickCount`（毫秒）应换算为 `1e-3`** ⟹ **⟹ `FUN_141129070` 可能是 `QueryPerformanceCounter` 的低 32 位**
- **为什么槽 `+0x90` 子对象需要魔数 `0x74F8E4A7`？** —— **【推导】防止对未初始化/已销毁对象调用 lock/unlock** ⟹ `0x74F8E4A7` 是随机选取的魔数 ⟹ **【推导】编译期常量** ⟹ 与 `0x7FFFFFFF`（INT_MAX）无关联；**★ 失败 ⟹ `FUN_14110e9b0(行号, 数据, 期望值)`** ⟹ **【推导】立即终止** ⟹ `int3`；**★ `this[+0x10]` 锁计数** ⟹ try_lock `inc` / unlock `dec` ⟹ **【推导】检测「未配对的 unlock」**
- **为什么 `[+0x4C]` 需要饱和到 `0x7FFFFFFE`？** —— **【推导】`[+0x4C]` 是原子计数器** ⟹ `0x7FFFFFFF` = INT_MAX ⟹ **饱和减法保护** ⟹ **【推导】若已达 INT_MAX ⟹ 置为 `INT_MAX − 1` 并返回失败** ⟹ 避免整数溢出 ⟹ **【推导】引用计数上限保护**
- **为什么 `FUN_141128150` 要测量并警告「慢锁」？** —— **诊断用途** ⟹ **检测「锁竞争导致的性能问题」** ⟹ **仅在配置了监控（`this[+0x08] != NULL` 且 `[+0x20] != 0`）时启用** ⟹ **【推导】生产环境可能关闭** ⟹ 或仅在 Debug 构建启用；**★ `try_lock` 先试** ⟹ 成功则跳过阻塞 lock ⟹ **【推导】避免不必要的上下文切换**；**★ 计时仅在 `try_lock` 失败时进行** ⟹ **【推导】减少开销**

### 仍未还原
- `FUN_1405ea970` 的 `0x1405eab32`（递归）/ `0x1405eab69`（掩码失败）路径
- `FUN_1405ea1c0` 的 `0x1405ea36e`（id 73）/ `0x1405ea3ad`（id 74）路径
- `FUN_1405edb00` 的 4 参数语义与 mode 0..13 完整映射（§3.75 记录 322 case）
- `FUN_140841650` 的 `0x140841898` / `0x1408418bf` 路径；`dir`（`r8b`）的完整语义
- `0x141128290`（阻塞 lock）/ `0x141128430`（try_lock）/ `0x141129040`（取时间）的完整实现
- `FUN_14141e720`（内层 try_lock）/ `FUN_14141e744`（内层 unlock）的实现
- `FUN_14110e9b0`（新错误函数）的完整语义；`0x140016ca8` 数据内容
- 槽 `+0x90` 子对象的 `+0x08` 监控配置完整布局
- 槽 1 / 3 / 4 的用途；`FUN_1402f6710`/`6790` 读取的 `+0x00` 权重语义
- id 18 / 19 的语义（需要槽 0 + 槽 2 的参数族）
- ctx 的 `arg2`（16 B）来源；`ctx[+0x08]`/`ctx[+0x0C]` 的确切含义
- `ctx[+0x00] + 0x17B0`/`+0x17B8` 的 4 B 元素 vector 内容（key 表）
- 树 C 节点 `+0x04`（基础 id）语义；树 B 节点 `+0x00` 语义；`vec16` 16 B 元素布局
- 数组 A 的 40 B 元素完整布局
- `FUN_1405f2320` 的 12 个类型码语义（4/6/7/8/9/10/11/12/14 未定）
- `FUN_1405f4310` 路径 B 的 `6⟹1`/`7⟹2` 归一化规则
- `FUN_14110eb00`（错误报告）三参数语义；`0x1400683f8`/`0x1400683fd` 数据指针内容
- 169 个描述的语义名称；27 个空描述 id 的语义；id 73 / 74 的语义
- `FUN_1405eae30` 完整实现；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名
- 基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义
- 41 个 `r8` 未解析树节点；5 组与 38 类参数映射；§3.40 MIDI 范围替代证据；961 处间接 `call` 重新分类
- `FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义



## 第八十一轮（2026-04）

- **★★★ id 73 / 74 重大修正** ⟹ **不是常量，是三态逻辑比较器**（证伪 §3.80 推断）⟹ `FUN_1405ea1c0` 的 `cur.obj == NULL` 路径 ⟹ 校验 `id[1..4]` 全为 0 ⟹ `FUN_1402f66e0`（ctx.objA）⟹ **`FUN_1405eae30(obj, dl, 0, out)`** ⟹ `id[0]==73` ⟹ **`dl=1`**；`id[0]==74` ⟹ **`dl=0`** ⟹ 失败 ⟹ `bl=0`
- **★★★ `FUN_1405eae30` = 三态逻辑比较器（512 B）** ⟹ 签名 `(obj /*rcx*/, mode /*dl*/, arg3 /*r8b*/, out /*r9*/)` ⟹
  - 第 1 步 ⟹ `id = {0x48 /*=72*/, 0,0,0,0,0}` ⟹ `FUN_1405ea970(obj, &id, &floatA)` ⟹ **id 72 = 三态输入 A**
  - 第 2 步 ⟹ `id = {0x47 /*=71*/, 0,0,0,0,0}` ⟹ `FUN_1405ea970(obj, &id, &floatB)` ⟹ **id 71 = 三态输入 B**
  - 第 3 步 ⟹ **三态量化** ⟹ `x < -0.5 ⟹ -1.0f`（`0x140016ffc`）/ `-0.5 <= x <= 0.5 ⟹ 0.0f` / `x > 0.5 ⟹ +1.0f`（`0x140016fdc`）⟹ 阈值 `0x1400320b4 = -0.5f` / `0x140016fc4 = 0.5f` ⟹ floatB 用立即数 `0xBF800000` / `0x3F800000`
  - 第 4 步 ⟹ **`al = (quantA > quantB)`（严格大于）** ⟹ **`r9b = (quantA == +1 && quantB == +1)`**
  - 第 5 步 ⟹ `test r14b,r14b; jne 0x1405eb030`（arg3 另一路径）⟹ `mode != 0 ⟹ *out = al` ⟹ `mode == 0 ⟹ *out = r9b`（`cmove ecx, eax`）
  - **真值表 9 项** ⟹ `al` = `A > B` ⟹ `r9b` 仅当 `A==+1 && B==+1`
  - **★ id 71/72 在 17 项跳转表之外**（表覆盖 `id[0] ∈ [7,23]`）⟹ 走「越界」分支 ⟹ 掩码 5 ⟹ 槽 0 + 槽 2
- **★★★ 递归互斥锁对象布局**：`+0x00` 4 B **标志位**（`btr r8d,8` ⟹ **bit 8 = 允许递归**；`(flags & ~0x100) == 1` ⟹ 递归模式）/ `+0x10` **底层锁**（【推导】SRWLOCK）/ **`+0x48` 4 B 持有者线程 ID**（`0xFFFFFFFF` = 无持有者）/ **`+0x4C` 4 B 递归计数**（上限 `0x7FFFFFFF`）
- **`FUN_14141e744` = unlock（34 B）** ⟹ `sub [rcx+0x4c],1; jne → ret` ⟹ 归零 ⟹ `mov [rcx+0x48], 0xffffffff` ⟹ `add rcx,0x10; call [IAT 0x14165f308]` ⟹ 返回 0
- **`FUN_14141e720` = try_lock 包装（70 B）** ⟹ 构造 12 B 临时结构（全 0 = 无超时）⟹ `FUN_14141e768(obj, &tmp12)` ⟹ 返回 int
- **`FUN_14141e768` = `tryLockImpl`（288 B）** ⟹ 签名 `(obj /*rcx*/, timeout_cfg /*rdx*/)` ⟹
  - `call [IAT 0x14165f690]` ⟹ **获取当前线程 ID** ⟹ `ebp`
  - 路径 A（`flags == 1`）⟹ `cmp [rbx+0x48], eax; je` ⟹ 已持有 ⟹ `inc [rbx+0x4c]`；否则 `call [IAT 0x14165f300]`（阻塞 lock）⟹ `mov [rbx+0x48], ebp` ⟹ `inc [rbx+0x4c]`
  - 路径 B（`arg2 == NULL`）⟹ 同上
  - 路径 C（带超时）⟹ `cmp qword [rdi],0; jl` / `cmp dword [rdi+8],0; jle` ⟹ 「无超时」⟹ 否则 `FUN_14141ea6c`（取时间，12 B）⟹ `cmp now, [rdi]; jl` / `cmp [rsp+0x28], [rdi+8]; jge` ⟹ 超时 ⟹ `call [IAT 0x14165f2f8]`（try_lock）⟹ 失败重试
  - 成功 ⟹ `mov ecx,[rbx+0x4c]; lea eax,[rcx+1]; mov [rbx+0x4c],eax; cmp eax,1; jle 0x14141e873`（首次 ⟹ 记录持有者）⟹ `test dword [rbx],0x100; jne 0x14141e875`（bit 8 ⟹ 允许递归）⟹ 否则 `mov [rbx+0x4c],ecx`（回滚）⟹ 失败
  - **返回码** ⟹ **0 = 成功** / **2 = 超时** / **3 = 失败** ⟹ `neg eax; sbb eax,eax; add eax,3` ⟹ `timeout_cfg[+0x08] == 0 ⟹ 3`；`!= 0 ⟹ 2`
  - **`timeout_cfg` 布局** ⟹ `+0x00` 8 B 截止时间（int64）/ `+0x08` 4 B 标志 ⟹ `< 0` 或 `<= 0` ⟹ 「无超时」
- **`FUN_141128290` = 阻塞 lock（143 B）** ⟹ 魔数校验 ⟹ `FUN_14141e718`（内层阻塞 lock）⟹ `cmp [rdi+0x4c], 0x7fffffff; je` ⟹ **饱和 ⟹ `mov ecx,6; mov [rdi+0x4c],0x7ffffffe; call FUN_14141e9dc; int3`** ⟹ **lock 失败 ⟹ `mov ecx,5; call FUN_14141e9dc; int3`** ⟹ 成功 ⟹ `inc [rbx+0x10]`
- **`FUN_14141e9dc` = `fatalCode`（71 B）** ⟹ `movsxd rbx,ecx` ⟹ `lea rdi,[ImageBase]` ⟹ `call FUN_14116ce70` ⟹ **`r9 = [rdi + rbx*8 + 0x194B60]`（错误消息表，8 B 元素）** ⟹ **`edx = [rdi + rbx*4 + 0x194B98]`（错误码表，4 B 元素）** ⟹ `FUN_14141e89c(err_obj, code2, r8, msg)` ⟹ `FUN_141421b14(err_obj, 0x141573548)` ⟹ `int3` ⟹ **表大小 `0x194B98−0x194B60 = 0x38 = 56` ⟹ 8 B × 7 项 ⟹ 错误码 0..6**
- **错误码语义** ⟹ **5 = 阻塞 lock 失败**（`0x1411282fa`）/ **6 = 递归计数饱和**（`0x1411282e8`）⟹ 0..4 待提取
- **软失败 vs 硬失败** ⟹ try_lock 饱和 ⟹ 返回 false；阻塞 lock 饱和 ⟹ 致命错误（错误码 6）
- **`FUN_141129040` = `void rdtsc(uint64_t* out)`（13 B）** ⟹ `rdtsc; shl rdx,0x20; or rax,rdx; mov [rcx],rax; ret` ⟹ **`FUN_141129060` = `uint64_t rdtsc()`（9 B）** ⟹ `0x141129050` ⟹ `jmp [IAT 0x14165f708]`
- **`FUN_14110e9b0` = `{fmt}` 风格致命错误报告（235 B）** ⟹ 4 参数 ⟹ `arg1` = 行号字符串（`'1322'`）⟹ `arg2` = 数据（`0x140016ca8`）⟹ `arg3` = 期望值（`0x74F8E4A7`）⟹ **栈帧 `0x2940` = 10560 B** ⟹ `FUN_1414208e0`（`__chkstk`）⟹ `FUN_14112eb50`（va_list）⟹ `FUN_140269240` ⟹ `FUN_1403d40c0`（`0x1000` = 4096 B 缓冲）⟹ `FUN_14110c510`/`c100`/`c460`/`c560` ⟹ **格式串 `0x14008d69c = '{} {}'`** ⟹ **【推导】Pianoteq 使用 `{fmt}` 库** ⟹ `int3` 不返回
- **IAT 锁原语表** ⟹ **`0x14165f2f8` try_lock** / **`0x14165f300` 阻塞 lock** / **`0x14165f308` unlock** / **`0x14165f690` 线程 ID** ⟹ 三者相邻（差 8）⟹ **【推导】SRW Lock 或 CriticalSection 系列**；另 `0x14165f510`（qpc）/ `0x14165f708`（qpc 跳板）
- **`FUN_141129110`** ⟹ `void setByte(this, uint8 v)` ⟹ `v < 0x100` ⟹ `[rcx+0x1c] = v; [rcx+0x1d] = 0` ⟹ 否则断言 **251**（`com\bas\chrono.cc`）
- **浮点常量扩充** ⟹ `0x1400320b4` = `-0.5f` / `0x140016ffc` = `-1.0f` / `0x140016fc4` = `0.5f` / `0x140016fdc` = `1.0f`
- **已确认的辅助函数**：`FUN_14146e050`=memmove / `FUN_14146e6f0`=memset / `FUN_14146df50`=memcmp / `FUN_1414203c8`=new / `FUN_141420404`=delete / `FUN_14110ca30`=断言 / `FUN_14110eb00`=错误报告 / **`FUN_14110e9b0`=带行号的致命错误** / `FUN_14143bbf0`=floor / `FUN_14022bff0`=越界抛出 / `FUN_14022bfb0`/`FUN_14022bf90`=长度溢出 / `FUN_140225f50`=new(12) / `FUN_14024d410`=vector assign / `FUN_14024af50`=vector copy / `FUN_1402834d0`=vector resize / `FUN_14024a170`=push_back / `FUN_1402f4fc0`=string assign / `FUN_14022c010`=string copy / `FUN_141420760`=栈保护校验 / **`FUN_1414208e0`=`__chkstk`** / `FUN_14144aa50`=`logf` / `FUN_14143c0a0`=`powf` / `FUN_141461250`=powf 辅助 / `FUN_141430264`=致命错误报告 / `FUN_140234010`=`std::string::append` / `FUN_1402f5130`=ctx.ctor / `FUN_1402f52a0`=ctx.dtor / `FUN_1402f67d0`=acquire / `FUN_1402f69d0`=release / `FUN_1402f66e0`=ctx.objA / `FUN_1402f66f0`=ctx.objB / `FUN_1402f6710`=slotVec / `FUN_1402f6790`=slotSum / `FUN_1405e9c70`=树B / `FUN_1405e9d00`=树C / `FUN_1405e9d80`=值提取器 / `FUN_1405f2320`=类型码查找表 / `FUN_1405f4310`=类型码 / `FUN_1405ebb10`=容器查找 / `FUN_1405ebbc0`=容器查找实现 / `FUN_1405ebb90`=容器查找包装 / `FUN_1405eb0f0`=名称格式化 / `FUN_1405eb790`=ID 规范化器 / `FUN_1405f27e0`=id 模板构造 / `FUN_1405f28a0`=id[0] 常量表 / `FUN_1405f3dc0`=id 追加器 / `FUN_1405f2360`=名称构造 / `FUN_1405ea1c0`=get.bool / `FUN_1405ed5d0`=get.i32 / `FUN_1405ea970`=get.f32 / **`FUN_1405eae30`=三态比较器** / `FUN_1405edb00`=单步求值器 / `FUN_140841650`=`V2U` / `FUN_141128150`=带监控 lock / `FUN_141128290`=阻塞 lock / `FUN_141128420`+`FUN_141128430`=try_lock / `FUN_1411284c0`=unlock 包装 / `FUN_141128940`/`950`=返回 `1e-12` / `FUN_141129040`=`void rdtsc(uint64_t*)` / `FUN_141129060`=`uint64_t rdtsc()` / `FUN_141129070`=qpc 秒 / `FUN_1411290a0`=相对时间 / **`FUN_141129110`=带断言 byte 写入** / `FUN_141129850`=IAT 跳板 / **`FUN_14141e718`=内层阻塞 lock** / **`FUN_14141e720`=内层 try_lock 包装** / **`FUN_14141e744`=递归 unlock** / **`FUN_14141e768`=tryLockImpl** / **`FUN_14141e9dc`=fatalCode** / **`FUN_14141ea6c`=取当前时间** / **`FUN_14141e89c`=错误对象构造** / **`FUN_141421b14`=抛出**
- **对象终版布局（15,048 B = `0x3AC8`）**：`+0x00..+0x17` 24 B / `+0x18..+0x6F` 88 B 空描述 / `+0x70..+0x3A87` 169×88 B / `+0x3A88` 8 B 引用计数 / **`+0x3A90` 24 B `vector<16 B>`** / **`+0x3AA8` 16 B 树 C 根** / **`+0x3AB8` 16 B 树 B 根**
- **88 B 描述**：`+0x00` 4 B type_id / `+0x08`+`+0x10` 同一指针 / `+0x18` 8 B（默认 2）/ `+0x1C` float default / `+0x20` 1 B flag / `+0x28`+`+0x30`+`+0x38` `vector<float>` / `+0x40`+`+0x48`+`+0x50` `vector<32 B>`
- **160 B 元素**：`+0x00` 8 B 键 / `+0x08` int32 / `+0x0C` double / `+0x14` int32 / `+0x18` `std::string`(32 B) / `+0x38` int32 / `+0x3C` double / `+0x44`+`+0x48`+`+0x4C` int32 / `+0x50` `vector<32 B>`(48 B) / `+0x80` uint8 / `+0x90` 8 B / **`+0x98` uint8 类型码** / **`+0x9C` int32 基础索引** / 结束 `+0xA0`
- **16 B 元素（`vec16` @ `singleton+0x3A90`）**：`+0x00` 4 B 值/种子 / `+0x04` 4 B 索引基准 / `+0x08` 4 B 类型 ID / `+0x0C` 4 B 索引
- **MSVC `_Tree` 节点布局（32 B）**：`+0x00`=左 / `+0x08`=父 / `+0x10`=右 / `+0x18`=Color / **`+0x19`=Isnil** / **`+0x1C`=键** / **`+0x20`=索引**
- **ctx 结构（24 B）**：`+0x00` 8 B 对象指针 / `+0x08` 4 B 排除掩码 / `+0x0C` 4 B / `+0x10` 4 B 标志位 / `+0x14` 1 B bool
- **槽结构（160 B = `0xA0`，对象内 5 个）**：`+0x00` int32 权重 / **`+0x08` int32 原子计数 A** / **`+0x0C` int32 原子计数 B** / `+0x10..+0x1C` 4×int32 / `+0x30`+`+0x38`+`+0x40` 8 B 时间相关 / **`+0x68` int32 时间戳**（A==B ⟹ 清零）/ **`+0x78` double 时间戳**（`< 1e10` ⟹ 重新取时间）/ **`+0x80` 已处理数据** / **`+0x88` 待处理数据** / **`+0x90` 带监控递归锁子对象**
- **槽 `+0x90` 子对象**：`+0x00` mutex A / `+0x08` mutex B（`+0x00 == NULL` 时使用）/ **`+0x10` 锁计数**（try_lock `inc` / unlock `dec`）/ **`+0x14` 魔数 `0x74F8E4A7`** / `+0x1C`+`+0x1D` uint8（FUN_141129110）/ `+0x1E` bool / 内层 `+0x10` 底层锁 / 内层 `+0x48` 持有者 / 内层 `+0x4C` 递归计数
- **断言全表（13 个，六组共用）**：143（`0x8f`，`aup_user_ustems`，2 处）/ **251**（`0xfb`，`com\bas\chrono.cc`，1 处）/ 257（`0x101`，3 处）/ 341 / 346 / 430 / **579**（`0x243`，`param_ref.hh`，2 处）/ 679 / 1843（2 处）/ 1868 / 1872 / **2465**（`0x9a1`，2 处）/ 3434（`0xd6a`，3 处）
- **模块归属**：`param_ref.cc`（`0x1400686f8`）/ `param_ref.hh`（`0x1400686b8`，行 579）/ `aup_user_ustems`（`0x1400192a8`，行 143）/ **`com\bas\chrono.cc`（`0x14008f240`，行 251）** / `param_interpolators.cc`（`0x14008C760`）/ `scalar_properties.cc`（`FUN_1402f43b0` 行 68）/ `ipdata_pole_adata.cc`（`0x140064FE0`）
- **浮点常量**：`0x140016d90` f64=`1e10`（超时）/ `0x140016fdc` f32=`1.0f` / `0x140016ffc` f32=`-1.0f` / `0x140016fc4` f32=`0.5f` / `0x1400320b4` f32=`-0.5f` / `0x140015700`=`0.0f` / `0x14001ec30` f64=`1e-08`（V2U epsilon）/ `0x1400185d0`=nan（符号掩码）/ `0x14159cb40`=`0x14159cb48`=`0x14159cb50` f64=`1e-12`（TSC→秒）



## 第八十二轮（2026-04）

- **★ 地址修正** ⟹ `FUN_14141e9dc` 中 `lea rdi, [rip - 0x141e9f0]` ⟹ **`rdi = ImageBase = 0x140000000`** ⟹ 错误消息表实际 VA = **`0x140194B60`**（在 `.text` 内，非 `.data`）；错误码表 = **`0x140194B98`**
- **★★★ 错误消息表 `0x140194B60`（8 B × 7）= POSIX `errno` 消息** ⟹
  - `[0]` `0x140191df0` = **`device or resource busy`**
  - `[1]` `0x140191f08` = **`invalid argument`**
  - `[2]` `0x1401920a0` = **`no such process`**
  - `[3]` `0x1401920e0` = **`not enough memory`**
  - `[4]` `0x140192138` = **`operation not permitted`**
  - `[5]` `0x1401921e8` = **`resource deadlock would occur`**
  - `[6]` `0x140192208` = **`resource unavailable try again`**
- **★★★ 错误码表 `0x140194B98`（4 B × 7）= POSIX `errno` 值** ⟹
  **0 = EBUSY(16)** / **1 = EINVAL(22)** / **2 = ESRCH(3)** / **3 = ENOMEM(12)** / **4 = EPERM(1)** / **5 = EDEADLK(36)** / **6 = EAGAIN(11)**
  - **错误码语义修正** ⟹ **5 = EDEADLK**（`0x1411282fa` ⟹ 阻塞 lock 失败 ⟹ 【推导】检测到死锁）/ **6 = EAGAIN**（`0x1411282e8` ⟹ 递归计数饱和 ⟹ 【推导】资源暂时不可用）
  - **【推导】Pianoteq 锁实现基于 POSIX `errno` + `std::system_error`** ⟹ 跨平台（Linux/Windows）
  - **表尾** ⟹ `0x140194BB4` = 0（结束标记）/ `0x140194BB8` = `0x140205340` / `0x140194BC0` = `0x14141efb8` / `0x140194BC8` = `0x14022ed20` / `0x140194BD0` = `'bad exce...'`（【推导】`std::bad_exception`）
- **★★★ `FUN_14110e9b0` 格式串** ⟹ **`0x140016ca8` = `'corrupted %08x:%08x!!\n'`** ⟹ **`0x140016cc0` = `'1322'`**（行号）
  - **参数语义修正** ⟹ `arg1` = 行号字符串 / **`arg2` = 格式串**（非数据指针）/ `arg3` = 期望值（`0x74F8E4A7`）/ `arg4` = 【推导】实际值
  - **【推导】消息形如** ⟹ `1322 corrupted 74f8e4a7:1234abcd!!`
  - **栈帧布局** ⟹ `[rsp+0x28]` 行号 / `[rsp+0x8f0]` `'{} {}'` / `[rsp+0x1940]` 4096 B 缓冲 / `[rsp+0x2958]`/`[rsp+0x2960]` `FUN_1403d40c0` 参数
- **★★★ `FUN_14141e718` = 阻塞 lock（8 B）** ⟹ `xor edx, edx; jmp 0x14141e768` ⟹ **无超时 `tryLockImpl`** ⟹ **【推导】源码 `int lock() { return tryLockImpl(this, nullptr); }`** ⟹ 尾调用 ⟹ 无栈帧
- **★★★ 时间链路完整还原**：
  - **`FUN_1414202c4(out8)`** ⟹ **【推导】`GetSystemTimeAsFileTime`** ⟹ 8 B FILETIME
  - **`FUN_14141eaa8()`（47 B）** ⟹ `FILETIME − 0x19DB1DED53E8000` ⟹ **Unix epoch 100 ns ticks** ⟹ **★ `0x19DB1DED53E8000` = `116,444,736,000,000,000`** ⟹ **`11,644,473,600` 秒 × `10^7`** ✓✓✓
  - **`FUN_14141ea6c(out12)`（59 B）** ⟹ `mul 0xd6bf94d5e57a42bd; shr rdx, 0x17` ⟹ `out[+0x00] = ticks / 10^7` / `out[+0x08] = (ticks % 10^7) × 100` ⟹ **`{秒, 纳秒}`**
  - **★ `0x989680` = `10,000,000`** ⟹ ticks 单位 = 100 ns；**逆元 `0xd6bf94d5e57a42bd` = `15474250491067261`** ⟹ 精确值 `15474250491067253` ⟹ **差 8** ⟹ MSVC 除法优化近似
  - **时间结构（12 B）** ⟹ `+0x00` int64 **秒**（Unix epoch）/ `+0x08` int32 **纳秒**（`0..999,999,900`）⟹ **【推导】避免 `double` 精度损失**（53 位尾数 ⟹ Unix epoch 纳秒 ~1.7e18 超出）
  - **`timeout_cfg`（12 B）同构** ⟹ 「无超时」判定 ⟹ 秒 < 0 或 纳秒 <= 0 ⟹ **`FUN_14141e720` 构造 `{0,0}`** ⟹ **「零时刻」= 「无超时」哨兵**
  - **超时比较** ⟹ 字典序 ⟹ `cmp now.秒, 截止.秒; jl` 未超时 / `jne` 超时 / `cmp now.纳秒, 截止.纳秒; jge` 超时
- **★★★ `FUN_14141e89c` = `std::system_error` 构造（318 B）** ⟹ 参数 `(out /*rcx*/, errno /*edx*/, category /*r8*/, msg /*r9*/)` ⟹
  - 32 B `std::string`（MSVC 布局 `+0x00` 缓冲指针 / `+0x10` 长度 / `+0x18` 容量，**SSO 容量 15**）⟹ `cmp rdx, 0xf; jbe`
  - 16 B `{errno, category}` 对 ⟹ `[rbp-0x40]` errno 4 B + `[rbp-0x38]` category 8 B
  - `FUN_14146eb30`（strlen）⟹ `FUN_1402266b0`（string assign）⟹ `FUN_140230850`（`system_error` 构造）⟹ **`mov [r14], 0x140015798`**（vtable）
  - **堆块校验** ⟹ `cmp rdx, 0x1000; add rdx, 0x27; mov rcx, [rcx-8]; sub rax, rcx; sub rax, 8; cmp rax, 0x1f; ja` ⟹ 失败 ⟹ `FUN_141430264(0,0,0,0)` 致命
- **★★★ `FUN_141421b14` = MSVC `throw`（167 B）** ⟹
  - **`mov ecx, 0xe06d7363`** ⟹ **★ MSVC 异常代码 `'msc'`（小端）** ✓✓✓
  - `call [IAT 0x14165f720]` ⟹ **`_CxxThrowException`**
  - 异常头魔数 `0x19930520` / `0x1994000`；`test byte ptr [rdx], 0x10` ⟹ **【推导】`type_info` flags bit 4 = `_TIF_` 析构标志**
  - `add rcx, -8` ⟹ **异常对象 − 8** ⟹ 【推导】MSVC 异常布局；`mov rbx, [rax+0x30]` / `mov rax, [rax+0x40]` ⟹ 析构函数 + 上下文
  - 参数布局 ⟹ `[rsp+0x28]` 魔数 / `[rsp+0x30]` 异常对象 / `[rsp+0x38]` type_info / `[rsp+0x40]` 析构函数
- **★★★ `FUN_1405eae30` 的 `arg3 != 0` 路径 = 三态写入器** ⟹
  - 读 `*out` ⟹ `r8 = (cl != 0) + 2 × (eax != 0)` ⟹ **查表写回 id 72 / 71**
  - **`r8 == 0` ⟹ (A, B) = (0.0f, 1.0f)** / **`r8 == 1` ⟹ (1.0f, 0.0f)** / **`r8 == 2` ⟹ (1.0f, 1.0f)** / **`r8 == 3` ⟹ 断言 3116**（`param_ref.cc`，不可达）
  - **`FUN_1405f3570(id /*rcx*/, obj /*rdx*/, value /*xmm2*/)`** ⟹ **★ 新函数 = float 参数写入器** ⟹ 与 `FUN_1405ea970`（get.f32）对称 ⟹ **【推导】`set.f32`** ⟹ 【推导】写入需掩码 5（槽 0 + 槽 2）
  - **【推导】id 71/72 是「输出参数」** ⟹ 由 id 73/74 比较结果驱动 ⟹ **闭环** ⟹ `id 71/72 ⟹ 量化 ⟹ id 73/74 比较 ⟹ 写回 id 71/72` ⟹ 三个参数构成「状态机」
- **★★ `FUN_1405ea970` 尾部路径** ⟹ **`0x1405eab32`** ⟹ `FUN_1405e9d80(tmp, obj, out)` ⟹ 值提取器 ⟹ 正常返回 ⟹ **【推导】「递归」= 「沿树向上查找直至默认值」** ⟹ **`0x1405eab69`** ⟹ 断言 2465（【推导】掩码校验失败）⟹ **`0x1405eab7b`** ⟹ 断言 579（【推导】类型转换失败）
- **★★ `FUN_14141ead8` = 无条件 unlock（4 参数）** ⟹ `dec [rdi+0x4c]` / `mov [rdi+0x48], 0xffffffff`（无条件）⟹ **【推导】与 `FUN_14141e744`（条件 unlock）的区别** ⟹ 强制 unlock / 析构清理 ⟹ **★ 新 IAT `0x14165f2e8`** ⟹ 【推导】锁原语组第 4 成员（`2e8` ? / `2f8` try_lock / `300` lock / `308` unlock）
- **★★ `0x141573548` = `std::error_category` 派生类 vtable**（`.text` 末尾嵌入）⟹ `+0x30` = 4 / **`+0x34` = `0x141573058`** / **`+0x38` = `0x141573080`** / **`+0x3C` = `0x141573030`** ⟹ **【推导】`message()` / `default_error_condition()` / `name()`** ⟹ 印证 `std::system_error`
- **★★ `0x141601550` = vtable + RTTI 混合**（`.data`）⟹ `0x14153a3c8` / `0x14153a1c0` ⟹ 【推导】RTTI `TypeDescriptor` / `0x1414bc158` ⟹ 【推导】`CompleteObjectLocator` / `0x819210`/`0x819222`/`0x819248` ⟹ vtable 负索引 ⟹ **【推导】`FUN_140269240` 的格式化器对象**
- **IAT 表扩充** ⟹ **`0x14165f720` = `_CxxThrowException`** / `0x14165f2d0` 析构间接调用 / `0x141660a68` RTTI 析构辅助 / **`0x14165f2e8`** 锁原语组第 4 成员 / `0x1401a9b68` 全局标志（【推导】堆调试 / UCRT）
- **新函数** ⟹ `FUN_14146eb30`=strlen / `FUN_1402266b0`=`std::string::assign(dst, src, len)` / `FUN_140230850`=`std::system_error` 构造 / `FUN_140229960`=释放堆缓冲 / **`FUN_1414202c4`=【推导】`GetSystemTimeAsFileTime`** / **`FUN_1405f3570`=float 参数写入器**
- **★ `0x14025da70` 确认为代码而非字符串** ⟹ `40 53 48 83 ec 20 48 8b d9 e8 32 ac fd ff ...` = `push rbx; sub rsp,0x20; mov rbx,rcx; call ...; mov rax,rbx; add rsp,0x20; pop rbx; ret`



## 第八十三轮（2026-04）

- **★★★ `FUN_14141e9dc` 有 99 个调用点**（精确字节搜索 `e8` + rel32）⟹ **错误码分布**：
  - **5（EDEADLK）** ⟹ **~40 点** ⟹ 阻塞 lock 失败（`FUN_14141e718` 返回非 0）
  - **6（EAGAIN）** ⟹ **~50 点** ⟹ 递归计数饱和（`mov dword ptr [reg + 0x4C..0xAC], 0x7ffffffe`）
  - **1（EINVAL）** ⟹ **1 点** ⟹ `0x1412ea5e1`
  - **2（ESRCH）** ⟹ **1 点** ⟹ `0x1412ea5d6`
  - **3（ENOMEM）** ⟹ **4 点**（经 `FUN_1412a7ca4(3)`）⟹ `0x1412a78e0` / `0x1412a7993` / `0x14131dbc4` / `0x14131dcf0`
  - **0（EBUSY）/ 4（EPERM）** ⟹ **未在直接调用点发现** ⟹ **【推导】由间接路径触发**
  - **错误码 1/2 上下文** ⟹ `call 0x14141e4cc; test eax, eax; jne 0x1412ea5d6` ⟹ **【推导】`FUN_14141e4cc` = 线程/句柄校验** ⟹ 返回非 0 ⟹ ESRCH
- **★★★ 递归计数偏移 6 个变体**（递归计数 = 锁对象基址 + 0x4C）⟹ **`+0x4C`**（宿主 0x00）/ **`+0x54`**（0x08）/ **`+0x5C`**（0x10）/ **`+0x7C`**（0x30）/ **`+0x94`**（0x48）/ **`+0xAC`**（0x60）⟹ **【推导】锁对象嵌入在 6 种不同宿主结构中**
- **★★★ 全局递归锁 @ `0x1415A43C0`** ⟹ 四个调用点（`0x14141f861`/`f967`/`fa14`/`faa6`）全部指向 `[rip+X] = 0x1415A440C` ⟹ 递归计数 `0x1415A440C` / 持有者 `0x1415A4408` / 底层锁 `0x1415A43D0` / 标志位 `0x1415A43C0` ⟹ **【推导】与栈保护 cookie `0x1415a4500` 相邻** ⟹ `.data` 全局同步对象区
- **★★★ `FUN_14116ce70` = `generic_category()`（7 B）** ⟹ `lea rax, [rip + 0x42fcb9]; ret` ⟹ **返回 `0x14159cb30`** ⟹ **【推导】`std::generic_category()` 静态对象** ⟹ **`FUN_14141e89c` 的 `arg3` = `0x14159cb30`** ✓
- **★★★ `FUN_14116ce80` = 压缩错误消息解码器** ⟹ 签名 `(out16 /*rcx*/, code /*edx*/)` ⟹
  - 范围 ⟹ `code + 292 <= 633` ⟹ **`code ∈ [-292, 341]`**
  - **`div 27`** ⟹ 逆元 `0x4bda12f7` + `sar edx, 3` ⟹ **`2^35 / 0x4bda12f7` = 26.95 ≈ 27** ✓
  - **主表 `ImageBase + 0x8E670` = `0x14008E670`**（16 B/项）⟹ 索引 `q = code / 27`
  - **副表 `ImageBase + 0x8E7F0` = `0x14008E7F0`**（8 B/项）⟹ 索引 `r9d = (code % 27) + 292`
  - 常量 ⟹ `0x124` = 292 / `0x1B` = 27 / `0x3AD` = 941 / `0x9A2` = 2466 / `0x3E` = 62 / `0x1A934F`（逆元）
  - 快速路径 ⟹ `code % 27 == 0` ⟹ 直接返回主表 16 B；二级路径 ⟹ **128 位 `mul` 两次** ⟹ `mov r8d, 0x40`（64）⟹ **【推导】算术解码 / 定点数解码**
  - **【推导】错误消息以压缩形式存储** ⟹ 主表为**高熵随机字节** ⟹ **【推测】减少二进制体积**；证据 ⟹ `0x14008e720` `hi=0xc350000000000000`（0xC350 = 50000）/ `0x14008e730` `lo=0xf020000000000000`（0xF020 = 61472）⟹ **【推导】表头 / 边界标记**
- **★★★ `FUN_1414202c4` = 高精度时间源选择（39 B）** ⟹
  - `mov rax, [0x141601bb0]; test rax, rax` ⟹ **函数指针判空** ⟹ **【推导】`GetProcAddress` 结果缓存**
  - **非空 ⟹ `call [IAT 0x141660a68]`** ⟹ **【推导】`GetSystemTimePreciseAsFileTime`**（Win8+，100 ns 高精度）
  - **空 ⟹ `jmp [IAT 0x14165f650]`** ⟹ **【推导】`GetSystemTimeAsFileTime`**（普通，~15 ms）
  - **【推导】音频软件需亚毫秒精度（慢锁监控 / 音频线程调度）** ⟹ 但需兼容 Win7 ⟹ 运行时检测 + 回退
- **★★★ `FUN_14141ead8` = 条件变量等待（151 B）** ⟹ **修正上一轮的「无条件 unlock」** ⟹
  - 签名 ⟹ `(cond_ctx /*rcx*/, lock_obj /*rdx*/, timeout_ms /*r8d*/, retry /*r9b*/)` ⟹ **返回 0 = 成功 / 2 = 超时**
  - `dec [rdi+0x4c]`（释放锁）⟹ `mov [rdi+0x48], 0xffffffff` ⟹ `call [IAT 0x14165f2f0]`（**条件等待**）⟹ `r9 = 0`（flags）/ `r8 = 超时` / `rdx = 底层锁` / `rcx = cond_ctx + 8`
  - 失败 ⟹ `test bpl, bpl`（retry）⟹ 若非 0 ⟹ `call [IAT 0x14165f2e8]`（取时间）⟹ `sub rax, rsi; cmp rax, r14; jb` ⟹ 重试 ⟹ 否则返回 2
  - 成功 / 重试 ⟹ `call [IAT 0x14165f690]`（取线程 ID）⟹ `inc [rdi+0x4c]`（re-lock）⟹ `mov [rdi+0x48], eax`
  - **★ 同步原语 IAT 组 = 5 个（相邻差 8）** ⟹ **`0x14165f2e8` 取时间** / **`0x14165f2f0` 条件等待** / `0x14165f2f8` try_lock / `0x14165f300` lock / `0x14165f308` unlock ⟹ **【推导】SRW Lock + Condition Variable** ⟹ **`SleepConditionVariableSRW(cond, lock, timeout_ms, flags)` 4 参数完全匹配** ✓✓✓
- **★★★ `FUN_1405f3570` = float 参数写入器** ⟹ 与 `FUN_1405ea970`（get.f32）**结构对称** ⟹
  - **ctx 构造** ⟹ `FUN_1402f5180`（写）vs `FUN_1402f5130`（读）
  - **对象访问器** ⟹ **`FUN_1402f66f0`（`ctx.objB`，可写）** vs `FUN_1402f66e0`（`ctx.objA`，只读）⟹ **【推导】读写分离 / COW**
  - **★ `mov dword ptr [rbp - 0x31], 0xd`** ⟹ **mode 13 = 「写入/赋值」** ⟹ **★ 呼应 `ctx->mode` 枚举 0..13**（13 是最后一个）
  - **17 项跳转表** ⟹ 字节表 `[0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0]` @ `0x1405F37A0` / `0x1405F37BC` ⟹ **id 18 / 19 ⟹ 组 1** ⟹ dword 表 1 `[0x1405f363e, 0x1405f3643]`（掩码 4 / 5）⟹ dword 表 2 `[0x1405f3692, 0x1405f368d]`（执行 / 跳过排除掩码校验）
  - **★ id 18 / 19 ⟹ 掩码 5 + 跳过排除掩码校验** ⟹ **【推导】不与其他参数冲突** ⟹ **【推测】由 MIDI 控制器 / 踏板驱动**
  - **★ 越界（`id[0] < 7` 或 `> 23`）与 id 18/19 共享组 1** ⟹ **【推导】编译器归并 `default` 与 `case 18/19`**
  - **特殊 id** ⟹ **`id[0] == 6`** ⟹ 直接规范化 ⟹ **`{150, 0xA6, 0}`** ⟹ 直接规范化 ⟹ **6 元素循环校验 `norm[i] == id[i]`** ⟹ 否则 `0x1405f3737`
  - **排除掩码校验** ⟹ `(ctx.objB[+0x08] & mask) == mask` ⟹ 失败 ⟹ `0x1405f3774` ⟹ **【推导】`ctx[+0x08]` = 「被排除的槽集合」** ⟹ **【推导】死锁避免 / 资源冲突检测**
  - **写入参数结构（24 B）** ⟹ `+0x00` 4 B = 0 / `+0x10` 8 B = `ctx.objB[+0x00]` / `+0x18` 4 B = 0 / `+0x20` 8 B = 0 / **`+0x28` 4 B = 13（mode）** ⟹ **【推导】`FUN_1405edb00` 的 `arg4`，`+0x28` = mode**
- **新函数** ⟹ `FUN_14141e4cc`（错误码 1/2 前置校验）/ `FUN_1412a7ca4`（错误码 3 报告，【推导】可能抛 `std::bad_alloc`）/ `FUN_1402f5180`（写 ctx 构造）/ `FUN_14116ce80`（压缩消息解码）
## 第八十四轮（2026-04）

- **★★★ 语义改判：`FUN_14116ce80` = `10^k` 的 128 位定点数计算**（`0x14116ce80`..`0x14116d014`，404 B）⟹ §E.6.123 的「压缩错误消息解码器」判定**作废** ⟹
  - **模块归属（断言 `__FILE__`）** ⟹ `com\bas\fmt/forma...` @ `0x14008e350` / `com\bas\fmt\forma...` @ `0x14008df68` ⟹ **★ Pianoteq 内嵌 `{fmt}` 库** ⟹ 断言函数 `FUN_14116b5e0(file, line, msg)` ⟹ **【推导】`fmt::assert`**
  - 签名 ⟹ `(out128 /*rcx*/, k /*edx*/)` ⟹ 范围 `lea ecx,[rdx+0x124]; cmp ecx,0x279` ⟹ **`k ∈ [-292, 341]`** ⟹ `'k is out of range'`（行 **355**，`0x14008e650`）
  - **`div 27`** ⟹ 逆元 `0x4bda12f7` + `sar edx,3` ⟹ `2^35 / 0x4bda12f7` = **26.95 ≈ 27** ✓ ⟹ `q = k/27` / `r = k%27`
  - **主表 `ImageBase + 0x8E670` = `0x14008E670`** ⟹ 16 B/项 ⟹ 索引 `2q`（`add rax,rax` + `rax*8`）⟹ **【推导】`10^(27q)` 的 128 位尾数 `{m0, m1}`** ⟹ 24 项 = `0x180` B
  - **副表 `ImageBase + 0x8E7F0` = `0x14008E7F0`** ⟹ 8 B/项 ⟹ 索引 `(k%27)+292` ⟹ **【推导】`10^((k%27)+292)` 的 64 位尾数 `s`** ⟹ 索引范围 [292, 318] ⟹ **★ 主表末尾 `0x8E670 + 0x180 = 0x8E7F0` ✓ 副表紧随其后**
  - **★ `imul r10d, r8d, 0x1a934f; sar r10d, 0x13`** ⟹ **`0x1A934F / 2^19` = `1741647 / 524288` = `3.32193` = `log2(10)`** ✓✓✓ ⟹ 移位量 `r10 = floor(k·log2(10)) − floor(k·log2(10)) − ((k%27)+292)`
  - **移位量断言** ⟹ `lea eax,[r10-1]; cmp eax,0x3e; ja` ⟹ `r10 ∈ [1,62]` ⟹ `'shifting error detected'`（行 **1048**，`0x14008e8c8`）
  - **溢出断言** ⟹ `lea eax,[rcx+0x3ad]; cmp eax,0x9a2; ja` ⟹ `'too large exponent'`（行 **1488**，`0x14008e2b0`）⟹ 阈值 941 / 2466
  - **快速路径** ⟹ `k % 27 == 0` ⟹ `movups xmm1,[rdx+rax*8+0x8e670]; movups [r11],xmm1` ⟹ 直接返回主表项
  - **128 位乘法** ⟹ `s × m1` ⟹ `{rbx:r9}` / `s × m0` ⟹ `{rdx:rax}` ⟹ `add r9,rdx; adc rbx,0` ⟹ `{rbx:rdx}` ⟹ **128 × 64 → 192 位** ⟹ 取高 128 位
  - **跨字移位** ⟹ `shl rbx,(64−r10)` / `shr rdx,r10` / `or rbx,rdx` / `shl r9,(64−r10)` / `shr rax,r10` / `or r9,rax` ⟹ **无分支 128 位移位**（避开 `shld`/`shrd`）
  - **舍入** ⟹ `add r9,1; je` ⟹ 溢出检查 ⟹ 断言行 **1063**（`0x140015860`）⟹ 输出 `out = {r9, rbx}`
  - **【推导】** ⟹ 用于 `{fmt}` 的 `format_float` 精确十进制转换（Grisu / Ryu / Dragonbox 风格的「10 的幂表」）⟹ **表大小 `24×16 + 27×8 = 600 B`** vs 直接存 `634×16 = 10,144 B` ⟹ **小 17 倍**
- **★★★ `FUN_1402f5180` = 写入 ctx 构造**（`0x1402f5180`..`0x1402f51cf`，79 B）⟹ **ctx 布局修正** ⟹
  - `+0x00` 8 B **对象/值指针** ⟹ **★ `FUN_1405f3570` 尾部证实是「指向 4 B 存储位置的指针」**
  - `+0x08` 4 B **【推导】「已占用槽」记录 A** ⟹ 由 `FUN_1402f66f0` OR 槽掩码
  - **`+0x0C` 4 B 排除掩码** ⟹ **★ 修正 §E.6.123 的「`+0x08`」** ⟹ `mov edx,[rbx+0xc]; not edx; and edx,r8d`
  - **`+0x10` 4 B 槽掩码** ⟹ `mov [rcx+0x10], r8d`
  - **`+0x14` 1 B 已初始化标志** ⟹ `acquire` 失败 ⟹ 置 0
  - **`+0x15` 1 B acquire 结果** ⟹ `obj == NULL` ⟹ 直接 1（快速返回）
  - **★ `acquire(obj, (~ctx[+0x0C]) & mask, arg4)`** ⟹ **【推导】「获取排除掩码之外的请求槽」** ⟹ **【推导】递归参数引用链上的资源冲突检测 / 死锁避免**
- **★★★ `FUN_1402f66f0` = `ctx.objB`**（`0x1402f66f0`..`0x1402f6702`，18 B）⟹
  - `out[+0x00..+0x0F] = ctx[+0x00..+0x0F]` ⟹ **`out[+0x08] |= ctx[+0x10]`** ⟹ **`out[+0x0C] |= ctx[+0x10]`** ⟹ 返回 `out`
  - **【推导】`objB` = 「带槽占用标记的对象视图」** ⟹ `+0x08` = 自身记录 / `+0x0C` = 传给下游的排除掩码 ⟹ **沿引用链累积**
  - **与 `objA`（`FUN_1402f66e0`）的差异** ⟹ `objA` = 纯复制（只读视图）/ `objB` = 复制 + OR 槽掩码（可写视图）
- **★★★ 槽布局修正**（`FUN_1402f6710` / `FUN_1402f6790`）⟹
  - **槽 0 @ `obj + 0x00`**（`+0x00..+0x9F`）⟹ **【推导】与对象头（24 B）重叠** ⟹ 无权重 ⟹ **不参与求和**
  - **槽 1 @ `obj + 0xA0`** / **槽 2 @ `obj + 0x140`** / **槽 3 @ `obj + 0x1E0`** / **槽 4 @ `obj + 0x280`** ⟹ `+0x00` int32 权重
  - **★ ★ 修正 §E.6.120 / §E.6.123** ⟹ 「bit i ⟹ 槽 i」**作废** ⟹ **实际 `bit i ⟹ 槽 (i+1)`**（`mov r8d,1` / `rol r8d,1` / `add r9,0xa0` / `sub r10,1` 4 次）⟹ **掩码 4 ⟹ 槽 3**（原判「槽 2」作废）⟹ **掩码 5 ⟹ 槽 1 + 槽 3**（原判「槽 0 + 槽 2」作废）
  - **槽区 = 5 × 160 B = 800 B = `0x320`**
  - **`FUN_1402f6710` = slotVec**（31 B）⟹ `new(0x10)` ⟹ 4 元素 `vector<int32>` ⟹ 从 `obj+0xA0` 起、步长 `0xA0` 读 4 个 `+0x00` ⟹ **【推导】收集槽 1..4 的权重**
  - **`FUN_1402f6790` = slotSum**（33 B）⟹ `(obj, mask)` ⟹ **返回 int** ⟹ 按掩码求和槽 1..4 的 `+0x00` ⟹ **【推测】参数开销估算 / 负载均衡**
- **★★★ `FUN_14141e4cc` = 子进程/线程等待链**（`0x14141e4cc`..`0x14141e531`，101 B）⟹
  - `call [IAT 0x14165f320]` ⟹ `(handle, 0xFFFFFFFF /*INFINITE*/, 0)` ⟹ **★ `WaitForSingleObject`** ⟹ `cmp eax,-1` ⟹ `WAIT_FAILED` ⟹ 返回 4
  - `call [IAT 0x14165f310]` ⟹ `(handle, &exitcode)` ⟹ **【推导】`GetExitCodeProcess`** ⟹ `*out = exitcode`
  - `call [IAT 0x14165f738]` ⟹ `(handle)` ⟹ **【推导】`CloseHandle`** ⟹ `neg eax; sbb eax,eax; not eax; and eax,4` ⟹ **成功 ⟹ 0 / 失败 ⟹ 4**
  - 调用方 `0x1412ea5c0` ⟹ `test eax,eax; jne 0x1412ea5d6` ⟹ **错误码 2（ESRCH）** ⟹ `0x1412ea5e1` ⟹ **错误码 1（EINVAL）** ⟹ **【推导】Pianoteq 启动子进程/线程并同步等待**（【推测】插件扫描 / 音色加载 / 授权验证）
- **★★★ `FUN_1412a7ca4` = `throw std::bad_alloc()`**（`0x1412a7ca4`..`0x1412a7cc6`，34 B）⟹
  - `FUN_14129130c(out, code)` ⟹ 构造异常对象 ⟹ **`0x1415736b8` = vtable** ⟹ **【推导】`std::bad_alloc` 的 vtable**（与 `0x141573548` `std::error_category` 相邻）⟹ `FUN_141421b14` ⟹ throw ⟹ `int3`
  - **★ 错误码 3（ENOMEM）⟹ `throw std::bad_alloc()`** ⟹ **两套错误机制** ⟹ `FUN_14141e9dc` → `std::system_error`（锁/系统）/ `FUN_1412a7ca4` → `std::bad_alloc`（内存）
- **★★★ `FUN_1405f3570` 尾部 —— 直接 float 写入**（`0x1405f36f0`..`0x1405f3770`）⟹
  - `cmp ebx,6; jge` ⟹ **6 个 id 元素遍历完成**
  - `mov rcx,[rbp-0x49]` ⟹ **写入参数 `[+0x10]` = 8 B 值指针** ⟹ **★ 证实 `ctx.objB[+0x00]` 是「指向 4 B 存储位置的指针」**（修正「对象指针」理解）
  - `cmp dword ptr [rbp-0x41], 1; jne 0x1405f3786` ⟹ **写入参数 `[+0x18] == 1`** ⟹ **【推导】「可写」标志**
  - **`movss dword ptr [rcx], xmm6`** ⟹ **★★★ 直接写入 float：`*ptr = value`**
  - `cmp dword ptr [rbp-0x31], 4; jne 0x1405f3726` ⟹ **写入参数 `[+0x28] == 4`** ⟹ **【推导】mode 4** ⟹ `FUN_14059f0d0(写入参数[+0x20])` ⟹ **【推导】参数变更通知** ⟹ **mode 4 = 「写入后需通知」**（mode 13 = 赋值）
  - `xor bl,1` ⟹ **返回 `值指针 != NULL`** ⟹ **成功 ⟹ 1 / 失败 ⟹ 0**
  - `FUN_1402f52d0` ⟹ 写入 ctx 析构 ⟹ `FUN_1405f2ea0(id_norm, obj, value, 0)` ⟹ **恒等校验失败的回退写入**
  - **★ `FUN_1405edb00` 返回的 16 B 结构 = 「值位置描述符」** ⟹ `+0x10` 8 B 值指针 / `+0x18` 4 B 可写标志 / `+0x20` 8 B 通知目标 / `+0x28` 4 B mode
- **新函数** ⟹ `FUN_14116b5e0`（`{fmt}` 断言）/ `FUN_14129130c`（`bad_alloc` 构造）/ `FUN_1402f5180`（写 ctx 构造）/ `FUN_1402f52d0`（写 ctx 析构）/ `FUN_1402f66f0`（`ctx.objB`）/ `FUN_1402f6710`（slotVec）/ `FUN_1402f6790`（slotSum）/ `FUN_14059f0d0`（参数变更通知）/ `FUN_1405f2ea0`（回退写入）
- **新常量** ⟹ `0x1A934F` = **`log2(10)` 定点数**（`1741647 / 2^19 = 3.32193` ✓）/ `0x4bda12f7` = ÷27 逆元 / `0x14008E670` 主表 / `0x14008E7F0` 副表 / `0x14008e650` `'k is out of range'` / `0x14008e2b0` `'too large exponent'` / `0x14008e8c8` `'shifting error detected'` / `0x1415736b8` `std::bad_alloc` vtable / `0x14165f320` `WaitForSingleObject` / `0x14165f310` `GetExitCodeProcess` / `0x14165f738` `CloseHandle` / `0x124`=292 / `0x1B`=27 / `0x279`=633 / `0x3AD`=941 / `0x9A2`=2466 / `0x3E`=62 / `0x40`=64
- **★ 对旧结论的纠正** ⟹ ① `FUN_14116ce80` 语义改判为 `10^k` 定点数（模块 `com\bas\fmt\format*`）② 掩码 bit i ⟹ 槽 i+1（掩码 4 ⟹ 槽 3 / 掩码 5 ⟹ 槽 1+3）③ ctx 排除掩码在 `+0x0C`（`+0x08` = 「已占用槽」记录 A）④ `ctx.objB[+0x00]` = 4 B 值指针 ⑤ `FUN_1412a7ca4` 确证抛 `std::bad_alloc` ⑥ `FUN_14141e4cc` = `WaitForSingleObject(INFINITE)` + `GetExitCodeProcess` + `CloseHandle` ⑦ mode 4 = 写入后通知 / mode 13 = 赋值
- **仍未还原** ⟹ 主表 `0x14008E670`（24 项）/ 副表 `0x14008E7F0`（索引 292..318）实际数值 ⟹ 需验证 `10^k` 假设；`FUN_14116b5e0` / `FUN_14129130c` / `0x1415736b8` vtable 结构；槽 0 与对象头关系及 `+0x18..+0x9F` 字段；槽 1..4 权重语义与 slotSum 用途；`FUN_1402f67d0`（acquire）槽索引验证；`FUN_1402f52d0`/`52a0`/`5130` 实现差异；`FUN_14059f0d0`/`FUN_1405f2ea0` 实现；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射；16 B「值位置描述符」完整布局；`FUN_14141e4cc` 调用方；错误码 0/4 触发路径；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 与 `dir` 语义；槽 `+0x90` 子对象 `+0x08` 监控配置；id 71/72 数据来源、id 73/74 调用方、id 18/19 语义；ctx `arg2` 来源；`ctx[+0x00]+0x17B0`/`+0x17B8` vector 内容；树 C `+0x04` / 树 B `+0x00` / `vec16` 布局；数组 A 40 B 元素；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；`FUN_14110eb00` 三参数；169 个描述语义名称；27 个空描述 id 语义
## 第八十五轮（2026-04）

- **★★★ `FUN_14116ce80` 数值验证 —— 语义改判为「`10^k` 的 128 位归一化定点数上界」**（§第八十四轮的「主表 `10^(27q)` / 副表 `10^((k%27)+292)`」**作废**）⟹
  - **`norm128(v)` 定义** ⟹ `floor(v × 2^(127 − floor(log2 v)))` ⟹ 归一化到 `[2^127, 2^128)`
  - **主表 `0x14008E670`（24 项 × 16 B）** ⟹ **`ceil(norm128(10^(27q − 292)))`** ⟹ **24 项全部数值验证** ⟹ 22 项 = `norm128 + 1`，**2 项精确**（`q=11 ⟹ 10^5` / `q=12 ⟹ 10^32` ⟹ 归一化后无小数部分）⟹ **★ 上界表**
    - `q=0 ⟹ 10^-292` / `q=10 ⟹ 10^-22` / `q=11 ⟹ 10^5` / `q=12 ⟹ 10^32` / `q=23 ⟹ 10^329`
    - 逐项 ⟹ `q=0: ff77b1fcbebcdc4f25e8e89c13bb0f7b` / `q=11: c3500000000000000000000000000000` / `q=12: 9dc5ada82b70b59df020000000000000`
  - **副表 `0x14008E7F0`（27 项 × 8 B）** ⟹ **`5^s` 精确** ⟹ `s ∈ [0,26]` ⟹ **27 项全部验证** ⟹ `s=26 ⟹ 0x14adf4b7320334b9` = `1490116119384765625` ✓
  - **索引** ⟹ `q = (k+292)/27`（逆元 **`0x4bda12f7 = 1272582903 = ceil(2^35/27)` 精确** ⟹ 修正第八十四轮误记的 `1274932087`）/ `s = (k+292) mod 27`（`sub r9d,ecx; add r9d,0x124` ⟹ `r9d = k − 27q + 292 = s`）
  - **移位量** ⟹ `r10 = E(k) − E(a) − s` ⟹ `a = 27q − 292 = k − s` ⟹ `E(x) = (x·0x1A934F) >> 19` ⟹ **实际 `r10 ∈ [2, 61]`**
  - **`0x1A934F / 2^19` = `3.321928024291992`** ⟹ `log2(10)` = `3.321928094887362` ⟹ **误差 `7.06e-8`** ⟹ **★ 19 位定点数近似**
  - **输出** ⟹ `out = norm128(10^k) + ε`，**`ε ∈ {0,1,2,3}`** ⟹ 634 个 `k ∈ [-292,341]` 全部验证 ⟹ 分布 `ε=0`: 2 / `ε=1`: 388 / `ε=2`: 225 / `ε=3`: 19 ⟹ **★ 误差 ≤ 3 ULP**
  - **输出布局** ⟹ `mov [r11+8], rbx; mov [r11], r9` ⟹ **`out[0..7]` = 低 64 位 / `out[8..15]` = 高 64 位** ⟹ 128 位小端
  - **`k=0` 手算** ⟹ `q=10, s=22, a=−22` ⟹ `E(0)=0, E(−22)=−74` ⟹ `r10=52` ⟹ `V = 5^22 × main[10] = 2^179.0000` ⟹ `V>>52 = 2^127` ⟹ **`out = norm128(1)` 精确** ✓
  - **边界交叉验证** ⟹ **`0x14008E670 + 24×16 = 0x14008E7F0`**（主表末 = 副表首）✓ ⟹ **`0x14008E7F0 + 27×8 = 0x14008E8C8`** ⟹ **该地址 = `'shifting error detected'`** ⟹ **★ 独立验证副表 27 项** ✓✓✓
  - **断言可达性** ⟹ 355 `'k is out of range'` **可达** / 1488 `'too large exponent'` **不可达**（`27×23+941 = 1562 < 2466`）/ 1048 `'shifting error detected'` **不可达**（实际 `[2,61]` ⊂ `[1,62]`）⟹ **★ 两者是防御性断言**
- **★★★ `div 27` 的数学根源** ⟹ `10^s = 2^s × 5^s` ⟹ **副表只存奇数部分 `5^s`** ⟹
  - **`5^26 = 1.49e18 < 2^64`** ✓ / **`5^27 = 7.45e18 < 2^64`** ✓ / **`5^28 = 3.73e19 > 2^64`** ✗
  - **★ `5^s` 装进 64 位的最大 `s` = 27** ⟹ **★ 分组大小 27 由此确定** ⟹ 副表 27 项（`s=0..26`）
  - **★ `2^s` 的移位被吸收进 `r10` 的 `−s` 项** ⟹ 验证 ⟹ `5^s × main[q] = 10^k × 2^(127 − E(k−s) − s)` ⟹ `>> r10` ⟹ `10^k × 2^(127 − E(k))` = **`norm128(10^k)`** ✓ 公式自洽
  - **表大小** ⟹ `24×16 + 27×8` = **600 B** ⟹ 覆盖 634 个 `k` ⟹ vs `634×16` = 10,144 B ⟹ **小 16.9 倍** ⟹ **乘法只需 1 次 128×64**
- **★★★ `FUN_1402f67d0` = acquire**（`0x1402f67d0`..`0x1402f691c`，332 B）⟹ **槽映射确证** ⟹
  - **`lea r14, [rbx + rbx*4]; shl r14, 5`** ⟹ **★ `r14 = 160 × ebx`** ⟹ **掩码 bit i ⟹ 槽 i @ `obj + 160·i`**（i=0..3，`cmp ebx, 4`）⟹ **★ 槽 0 = 对象头**
  - **`and ebp, 0x1f40`** ⟹ **★ `0x1F40` = bits {6, 8, 9, 10, 11, 12}** ⟹ **【推导】try_lock 标志** ⟹ 非 0 ⟹ `FUN_141128420`（try_lock，可失败 ⟹ 回滚 ⟹ 返回 0）/ 0 ⟹ `FUN_141128150`（阻塞 lock）
  - **`and r12d, 0xffffe0bf`** ⟹ 槽掩码 ⟹ **`cmove r12d, edx`** ⟹ `(mask & 0x1F40)==0` ⟹ `r12d = mask` ⟹ **【推导】对 bits 0..3 无影响，仅决定 lock 方式**
  - **`call 0x141129850`** ⟹ **【推导】`GetCurrentThreadId()`** ⟹ `r13d` ⟹ 写入 `槽[+0x68]` 与 `槽[+0x10 + 4·1] = 槽[+0x14]`
  - **`comisd xmm6(1e10), [槽+0x78]; jbe`** ⟹ **★ `1e10 > 值` ⟹ 重新取时间** ⟹ **【推导】无效时间戳检测**（`1e10` 秒 ≈ 317 年）⟹ **修正 §第八十三轮表述**
  - **`mov [r14+r15+0x88], rax`** ⟹ **★ 槽 `[+0x88]` = arg4** ⟹ **【推导】待处理数据（写端）**
  - **`lock xadd dword ptr [rdi+8], ebp`** ⟹ **★ 槽 `[+0x08]` += 1** ⟹ **【推导】请求计数**
  - **`and ebp, 7`** ⟹ `ebp = 1` ⟹ **`mov [rdi + rbp*4 + 0x10], r13d`** ⟹ **★ 槽 `[+0x10..+0x2F]` = 8 个线程 ID 槽**
  - **时间戳** ⟹ `槽[+0x30]`（A）/ `槽[+0x38]`（B）⟹ `call FUN_141129060`（取时间）
  - **回滚** ⟹ `lock inc [槽+0x0C]` ⟹ **【推导】放弃计数** ⟹ `call FUN_1411284c0`（unlock）⟹ 遍历 `rdi = 0..ebx−1` 正序
  - **返回值** ⟹ `movzx eax, sil` ⟹ **`esi` 恒为 1** ⟹ **成功 ⟹ 1 / 失败 ⟹ 0**
- **★★★ `FUN_1402f69d0` = release**（`0x1402f69d0`..`0x1402f6a8b`，187 B）⟹
  - **`mov esi, 3`** ⟹ **★ 倒序遍历槽 3→0** ⟹ 与 acquire 正序相反 ⟹ **【推导】LIFO 释放 / 锁序**
  - **`lock inc [槽+0x0C]`** ⟹ **完成计数 +1** ⟹ **`cmp [槽+0x08], [槽+0x0C]`** ⟹ 相等 ⟹ **`mov [槽+0x68], 0`** ⟹ **【推导】请求数 = 完成数 ⟹ 清线程 ID**
  - **`mov [槽+0x80], [槽+0x88]; mov [槽+0x88], 0`** ⟹ **★ 待处理 → 已处理** ⟹ **【推导】SPSC 双缓冲** ⟹ 生产者（acquire）写 `+0x88` / 消费者（release）读 `+0x80` ⟹ **★ 音频线程无锁参数传递**
  - `call FUN_141128940` ⟹ **【推导】** ⟹ 与 `FUN_141128950`（`1e-12`）相邻
  - `mov [槽+0x40], rax` ⟹ 时间戳 C
- **★★★ 槽映射的两套语义** ⟹
  - **`acquire`/`release`** ⟹ bit i ⟹ **槽 i @ `obj + 160·i`**（槽 0..3，槽 0 = 对象头）⟹ 操作同步字段（`+0x08`/`+0x0C`/`+0x10`/`+0x30`/`+0x38`/`+0x40`/`+0x68`/`+0x78`/`+0x80`/`+0x88`/`+0x90`）
  - **`wctx.dtor`/`slotVec`/`slotSum`** ⟹ bit i ⟹ **`obj + 0xA0 + 160·i`**（槽 1..4）⟹ 操作 `+0x00` 计数器
  - **★ 两者独立** ⟹ `FUN_1402f52d0` 先 `lock inc` 4 个计数器 ⟹ 再 `call release`
- **★★★ 槽结构终版（160 B = `0xA0`）** ⟹
  - **`+0x00`** 4 B **原子计数器 A**（`lock inc`）⟹ **【推导】参数引用计数** ⟹ **修正第八十四轮「权重」**
  - **`+0x08`** 4 B **原子计数器 B**（`lock xadd +1`）⟹ **【推导】请求计数**
  - **`+0x0C`** 4 B **原子计数器 C**（`lock inc`）⟹ **【推导】完成/放弃计数**
  - **`+0x10..+0x2F`** 8×4 B **8 个线程 ID 槽**（`and ebp, 7`）⟹ **【推导】等待线程列表**
  - `+0x30` / `+0x38` / `+0x40` 8 B **时间戳 A / B / C**
  - `+0x48` 4 B **【推导】递归计数**（§第八十三轮 6 个偏移变体）
  - `+0x68` 4 B **线程 ID**（请求数 = 完成数 ⟹ 清零）
  - **`+0x78`** 8 B **double 时间戳** ⟹ **`1e10 > 值` ⟹ 重新取时间** ⟹ 无效时间戳检测
  - **`+0x80`** 8 B **已处理数据（读端）** / **`+0x88`** 8 B **待处理数据（写端）** ⟹ **★ SPSC 双缓冲**
  - **`+0x90`** **锁子对象** ⟹ `FUN_141128150` / `141128420` / `1411284c0`
  - **槽区** ⟹ 槽 0 @ `obj+0x00`（24 B 对象头）/ 槽 1 @ `+0xA0` / 槽 2 @ `+0x140` / 槽 3 @ `+0x1E0` / 槽 4 @ `+0x280` ⟹ **5 × 160 B = 800 B = `0x320`**
- **★★★ 读写 ctx 结构对比** ⟹
  - **读取 ctx（20 B）** `FUN_1402f5130` / `FUN_1402f52a0` ⟹ `+0x00` 对象指针 / **`+0x08` 排除掩码** / `+0x10` 槽掩码 / **`+0x14` acquire 结果** ⟹ 析构 ⟹ `release(obj, (~ctx[+0x08]) & ctx[+0x10])`
  - **写入 ctx（22 B）** `FUN_1402f5180` / `FUN_1402f52d0` ⟹ `+0x00` 对象指针 / **`+0x0C` 排除掩码** / `+0x10` 槽掩码 / **`+0x14` 已初始化** / **`+0x15` acquire 结果** ⟹ 析构 ⟹ `lock inc` 4 计数器 + `release(obj, (~ctx[+0x0C]) & ctx[+0x10])`
  - **★ 【推导】** ⟹ 写入 ctx 需区分「已构造」（`+0x14`）与「acquire 成功」（`+0x15`）⟹ 析构时 `+0x14` 控制是否 `lock inc` / `+0x15` 控制是否 `release` ⟹ **两个独立条件**
- **★★★ 模块归属** ⟹ **断言 194**（`0xc2`）⟹ `__FILE__` = **`'ptq\eng\all_user_params.cc'`** @ **`0x14002bee0`** ⟹ **★ 参数系统核心模块** ⟹
  包含 `FUN_1402f5130` / `5180` / `52a0` / `52d0` / `66e0` / `66f0` / `6710` / `6790` / `67d0` / `69d0` ⟹ 条件 ⟹ `ctx[+0x15] == 0` ⟹ **【推导】写入 ctx 析构时 acquire 必须已成功**
- **新函数** ⟹ `FUN_141129850`（【推导】`GetCurrentThreadId`）/ `FUN_141129060`（取时间）/ `FUN_141128150`（阻塞 lock）/ `FUN_141128420`（try_lock）/ `FUN_1411284c0`（unlock）/ `FUN_141128940` / `FUN_141128430`
- **新常量** ⟹ **`0x1F40`**（try_lock 标志 ⟹ bits {6, 8, 9, 10, 11, 12}）/ `0xffffe0bf`（`~0x1F40`）/ **`0x14002bee0`**（`'ptq\eng\all_user_params.cc'`）/ `0x140016d90` f64 = `1e10`
- **★ 写入参数布局修正** ⟹ 第八十四轮的 `+0x10`/`+0x18`/`+0x20`/`+0x28` **偏移错位 8 B** ⟹ **实际** ⟹ `+0x00` 8 B 对象指针 / `+0x08` 4 B 可写标志（`cmp [rbp-0x41], 1`）/ `+0x10` 8 B 通知目标（`mov rcx, [rbp-0x39]`）/ `+0x18` 4 B mode（`cmp [rbp-0x31], 4`）
- **★ `ctx[+0x00]` 语义修正** ⟹ 第八十四轮「指向 4 B 存储位置的指针」**修正** ⟹ **实际 = 参数对象指针** ⟹ `movss dword ptr [rcx], xmm6` ⟹ **写对象头 `+0x00`（4 B float 值）** ⟹ **【推导】需持有槽 0 锁**
- **★ 断言表（累计 14 个）** ⟹ 143（`aup_user_ustems`，2 处）/ **194（`ptq\eng\all_user_params.cc`）** / 251（`com\bas\chrono.cc`）/ 257（3 处）/ 341 / 346 / **355（`{fmt}`）** / 430 / 579（`param_ref.hh`，2 处）/ 679 / **1048（`{fmt}`）/ 1063（`{fmt}`）/ 1488（`{fmt}`）** / 1843（2 处）/ 1868 / 1872 / 2465（2 处）/ 3434（3 处）
- **★ 对旧结论的纠正（20 项）** ⟹ ① 主表 `10^(27q)` → `ceil(norm128(10^(27q−292)))` ② 副表索引 `(k%27)+292` → `s=(k+292) mod 27` ③ 副表 `10^((k%27)+292)` → `5^s` ④ 移位量 → `r10 = E(k) − E(k−s) − s` ⑤ 新增输出语义 `norm128(10^k)+ε` ⑥ 槽 `+0x00` 权重 → 原子计数器 ⑦ ctx 排除掩码统一 `+0x0C` → 读 `+0x08` / 写 `+0x0C` ⑧ 槽映射精确化为两套 ⑨ `0x4bda12f7` = `1272582903`（非 `1274932087`）⑩ 写入参数偏移错位 8 B ⑪ `ctx[+0x00]` = 对象指针 ⑫ `1e10 > 槽[+0x78]` ⟹ 重新取时间 ⑬ 断言 1488/1048 不可达 ⑭ `div 27` 根源 `5^27 < 2^64 ≤ 5^28` ⑮ 模块 `ptq\eng\all_user_params.cc` ⑯ 槽 `+0x80`/`+0x88` 双缓冲 ⑰ `mask & 0x1F40` try_lock 标志 ⑱ acquire 正序 / release 倒序 ⑲ 槽 `+0x10..+0x2F` 8 个线程 ID 槽 ⑳ 边界交叉验证（副表末 = `'shifting error detected'`）
- **仍未还原** ⟹ `FUN_141129850` / `FUN_141129060` / `FUN_141128940` / `FUN_141128150` / `FUN_141128420` / `FUN_1411284c0` / `FUN_141128430` 实现；`mask & 0x1F40` 的 6 个位确切语义；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 ⟹ 为何总索引 1）；槽 `+0x48` 递归计数与 §第八十三轮 6 个偏移变体的关系；`FUN_1402f66e0`（`ctx.objA`）实现；读写 ctx `arg2`（16 B）来源与排除掩码偏移差 4 B 原因；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射；16 B「值位置描述符」完整布局；`FUN_14059f0d0`/`FUN_1405f2ea0` 实现；`FUN_14116b5e0`/`FUN_14129130c` 实现；`0x1415736b8` vtable 结构；`FUN_14141e4cc` 调用方；错误码 0/4 触发路径；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 与 `dir` 语义；id 71/72 数据来源、id 73/74 调用方、id 18/19 语义；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；§第八十轮 MIDI 范围替代证据；961 处间接 `call` 重新分类；41 个 `r8` 未解析树节点；5 组与 38 类参数映射；树 C `+0x04` / 树 B `+0x00` / `vec16` 布局；数组 A 40 B 元素；`FUN_14110eb00` 三参数；`0x1400683f8`/`0x1400683fd` 数据指针内容；`FUN_1403bcfc0`/`FUN_1403af440` 完整语义；8 个名称构造器签名；基类 vtable `0x14008C6EF`；`FUN_140840A30`/`A80`；`type_id` 枚举语义；`+0x18` 枚举 0..4 确切语义；`FUN_1405a0510` 完整伪代码；`FUN_1405a1210` 的 `v0`/`v1` 来源；`FUN_141461250` 语义

## 第八十六轮（2026-04）

### 本轮核心进展

把「错误机制」从字符串层面推进到 **MSVC C++ 异常 ABI 层面**。此前两轮把 `0x1415736b8` 记为 `std::bad_alloc` vtable、把 `0x141573548` 记为 `std::error_category` vtable，本轮按 MSVC ABI 逐字段解析后**全部作废**——两者都是 **`_ThrowInfo`**，其 `pCatchableTypeArray` 指向 `_CatchableTypeArray`，每项经 `_CatchableType.pType` 指向 `TypeDescriptor`，`TypeDescriptor+0x10` 处即 MSVC 修饰类名。由此得到**两条互相独立的错误通路**。

### ★★★ 异常 ABI 地址表

**`_ThrowInfo` 布局（MSVC x64）**：`+0x00` `attributes`(4) / `+0x04` `pmfnUnwind`(RVA) / `+0x08` `pForwardCompat` / `+0x0C` `pCatchableTypeArray`(RVA) / `+0x10` `pThrowSignature`(RVA) / `+0x14` `pNext`(RVA)

| `_ThrowInfo` | `attributes` | `pmfnUnwind` | `pCatchableTypeArray` | 服务异常类型 |
|---|---|---|---|---|
| **`0x1415736b8`** | `0x0` | RVA `0x0022a040` ⟹ **`0x14022A040`** | RVA `0x015736d8` ⟹ **`0x1415736D8`** | **`std::future_error`** |
| **`0x141573548`** | `0x0` | RVA `0x0022a040` ⟹ **`0x14022A040`**（**共享**）| RVA `0x01573568` ⟹ **`0x141573568`** | **`std::system_error`** |

**`_CatchableTypeArray` 展开**：

- **`0x1415736D8`**（count=3）⟹ `[0]` `0x1415736F8` → `0x1415AD7B8` = `.?AVfuture_error@std@@` / `[1]` `0x141573720` → `0x1415AD4D0` = `.?AVlogic_error@std@@` / `[2]` `0x141572F78` → `0x1415A5190` = `.?AVexception@std@@`
- **`0x141573568`**（count=4）⟹ `[0]` `0x141573058` → `0x1415A5278` = `.?AVsystem_error@std@@` / `[1]` `0x141573080` → `0x1415A52A0` = `.?AV_System_error@std@@` / `[2]` `0x141573030` → `0x1415A5250` = `.?AVruntime_error@std@@` / `[3]` `0x141572F78` → `0x1415A5190` = `.?AVexception@std@@`

**RTTI COL 确证**（`*(vtable − 8)` = COL 指针）：

| vtable | COL | `signature`/`offset`/`cdOffset` | `TypeDescriptor` 名 | 基类数 | 基类链 |
|---|---|---|---|---|---|
| **`0x1400a5ad0`** | `0x1401f0130` | `0x1` / `0x0` / `0x0` | **`.?AVfuture_error@std@@`** | 3 | `future_error` → `logic_error` → `exception` |
| **`0x1400a5978`** | `0x1401efd98` | `0x1` / `0x0` / `0x0` | **`.?AVinvalid_operation@Concurrency@@`** | 2 | `invalid_operation` → `exception` |

### ★★★ 两条独立错误通路

| 项 | 通路 A | 通路 B |
|---|---|---|
| 抛出函数 | `FUN_14141e9dc` | `FUN_1412a7ca4` |
| 异常类型 | `std::system_error` | `std::future_error` |
| `_ThrowInfo` | `0x141573548` | `0x1415736b8` |
| `catchable` 链 | `system_error` → `_System_error` → `runtime_error` → `exception` | `future_error` → `logic_error` → `exception` |
| 构造器 | `FUN_14141e89c` | `FUN_14129130c` |
| vtable | `0x140015798` | `0x1400a5ad0` |
| 参数语义 | POSIX `errno`（0..6，7 项表）| `std::future_errc`（仅 **3** / **4**）|
| 错误码表 | 消息表 `0x140194B60`（8 B×7）+ errno 表 `0x140194B98`（4 B×7）| 无表，硬编码 |
| 语义域 | 同步/系统错误 | 异步/并发错误 |

**通路 A（`fatalCode`）完整链路**：`movsxd rbx,ecx` → `lea rdi,[rip-0x141e9f0]`（= ImageBase `0x140000000`）→ `call 0x14116ce70`（`generic_category()`）→ `r9 = [rdi + rbx*8 + 0x194B60]`（消息表）→ `edx = [rdi + rbx*4 + 0x194B98]`（errno 表）→ `call 0x14141e89c`（`system_error` 构造）→ `rdx = 0x141573548`（`_ThrowInfo`）→ `call 0x141421b14`（throw）

**通路 B（`FUN_1412a7ca4`）** ⟹ **14 个调用点**（旧文档仅记 4 个）⟹ `ecx=3` 共 **9 处** / `ecx=4` 共 **5 处** ⟹ MSVC `std::future_errc`：1=`future_already_retrieved` / 2=`promise_already_satisfied` / **3=`no_state`** / **4=`broken_promise`** ⟹ **`FUN_1412a7ca4(code)` = `throw std::future_error(std::future_errc(code))`**

调用点表：`0x1412a78e5`(3) / `0x1412a7998`(3) / `0x14131dbc9`(3) / `0x14131dcf5`(3) / `0x14131dc5d`(3) / `0x14131dadd`(3) / `0x1413050eb`(4) / `0x14131c3b7`(4) / `0x14131e587`(4) / `0x14131edd8`(4) / `0x14131f9a5`(4) / `0x1412a6f0e`（填充区，不执行）。多处在 `call 0x14141f600` 或 `call 0x14141e744`（递归 unlock）之后 ⟹ **【推导】带锁保护的 future 存取**

**★ 架构含义** ⟹ Pianoteq 大量使用 `std::future` / `std::promise` 做跨线程协作，与 §7.85 的「槽 `+0x80`/`+0x88` 双缓冲（**【推导】** SPSC 无锁参数传递）」互补：无锁双缓冲负责**音频线程**高频参数交换，`std::future` 负责**后台线程**一次性异步任务结果。

### ★★★ `FUN_141421a6c` = MSVC `std::exception::_Copy_str`

签名 `FUN_141421a6c(src /*rcx*/, dst /*rdx*/)`，126 B。**16 B 字段结构**：`+0x00` `const char* _What` / `+0x08` `bool _DoFree`

- `src._DoFree == 0` ⟹ **浅拷贝**，共享 `_What`，`dst._DoFree = 0`
- `src._DoFree == 1` ⟹ **深拷贝**：`strlen`(`0x14146eb30`) → `malloc(len+1)`(`0x14143aec0`) → `memcpy`(`0x1414594d0`) → `dst._DoFree = 1` → `free`(`0x141431e00`)

**★ 纠正** ⟹ 本轮初判的「COW 引用计数字符串」作废 ⟹ 实际是 MSVC 区分「静态字符串字面量」（零开销）与「堆缓冲」（必须深拷贝否则 double-free）的标准实现。

**★ `0x140015860`** ⟹ 按字符串读取为 `''`（首字节 `0x00`）⟹ `std::future_error` 默认 `_What` 为**空字符串**，`_DoFree = 0`。该地址此前在浮点常量普查中记为 `0.0f`（首 4 B 全零），两者在同一地址上恰好兼容。

### ★★★ 异常描述符 24 B（`{void* dtor; void* what; const char* msg}`）

| 地址 | `+0x00` dtor | `+0x08` what | `+0x10` msg |
|---|---|---|---|
| `0x140015490` | `0x14022a600` | `0x14022ed20` | **`'Unknown exception'`** |
| `0x1400a5978` | `0x14022a600` | `0x14022ed20` | **`'Fail to schedule the chore!'`** |

- **`pmfnUnwind` = `0x14022A040`**：`lea rax,[rip-0x214bb7]`→`0x140015490`；`mov [rcx],rax`；`add rcx,8`；`jmp 0x141421aec`（16 B 字符串析构）⟹ **两个 `_ThrowInfo` 共享** ⟹ 印证「异常对象布局同构」
- **`0x1400a5978` 双重身份** ⟹ 既是 `Concurrency::invalid_operation` 的 vtable，又是带消息的描述符 ⟹ MSVC 对 `std::exception` 派生类常把 `what()` 返回的静态字符串放在 vtable 之后紧邻内存，`what()` 实现（`0x14022ed20`）只需返回 `this + 0x10`
- **★ ★ `'Fail to schedule the chore!'`** ⟹ 暴露 Pianoteq 内部存在 **chore（杂务/后台任务）调度器** ⟹ **【推测】** 负责把非实时工作（预设加载、音色构建、缓存刷新）从音频线程卸到后台线程

### ★★★ `FUN_141421b14` = MSVC throw 完整封装

签名 `FUN_141421b14(obj /*rcx*/, throwinfo /*rdx*/)`：

1. `edi = 0x19930520`（默认异常头魔数）
2. 若 `throwinfo != NULL` 且 `(attributes & 0x10) != 0`（**【推导】** 合成异常标志）⟹ `obj[+0x00]` = vtable → `vtable − 8` → RTTI COL → `rbx = COL[+0x30]` / `rax = COL[+0x40]` → `call [IAT 0x141660a68]`
3. `call [IAT 0x14165f2d0](rbx, &desc)` 取异常描述符
4. 若 `rbx[+0x00] & 8` 置位，或描述符为 NULL ⟹ 魔数改用 `0x1994000`
5. 参数数组 `[rsp+0x28]`=魔数 / `[rsp+0x30]`=obj / `[rsp+0x38]`=throwinfo / `[rsp+0x40]`=desc ⟹ `RaiseException(0xE06D7363, 1, 4, args)` via `call [IAT 0x14165f720]`（`_CxxThrowException`，`r8d = lea [rdx+3]` = 4）

**★ 纠正 §E.6.83** ⟹ `0x14165f2d0` 旧记「析构间接调用」⟹ 实际**取异常描述符**；`0x141660a68` 旧记「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」⟹ 实际**异常 RTTI 查询回调**（与时间无关）
**★ 注** ⟹ MSVC x64 的 COL 只有 `0x18` B，`+0x30`/`+0x40` 已越界 ⟹ **【推导】** 编译期合成的扩展结构，**【推测】** 与 `TI_SYNTHETIC` 相关

### ★★★ `FUN_141128290` = 阻塞 lock 核心 —— 错误码 5 / 6 确切触发路径

| 条件 | 动作 | 错误码 |
|---|---|---|
| `lockwrap[+0x14] != 0x74F8E4A7` | `ERR9b0('1322', 'corrupted %08x:%08x!!\n', 0x74F8E4A7, actual)` | 致命 |
| `lockInner(主锁)` 返回非 0 | `fatalCode(5)` | **5 = `EDEADLK`(36)** |
| 主锁递归计数 `+0x4C == 0x7FFFFFFF` | 置 `+0x4C = 0x7FFFFFFE` + `fatalCode(6)` | **6 = `EAGAIN`(11)** |
| 主锁成功 | `lockwrap[+0x10] += 1` | — |
| 主锁为 NULL | 改用 `lockwrap[+0x08]`（备用锁）| — |

**★ 补完 §E.6.122 的缺口** ⟹ **5 `EDEADLK` ⟹ `lockInner`（`FUN_14141e718`）返回非零**；**6 `EAGAIN` ⟹ 递归计数 `+0x4C` 达 `0x7FFFFFFF`**。**【推导】设计意图** ⟹ 回退到 `0x7FFFFFFE` 而非停在 `INT_MAX`，使饱和检测在异常被捕获后仍能工作——若停在 `INT_MAX`，下一次 `inc` 会回绕成负数，破坏计数语义。

**★ 【推导】** ⟹ `lockwrap[+0x10]` = 锁计数、`+0x14` = 魔数 `0x74F8E4A7`，与 §E.6.120 记录的槽 `+0x90` 子对象布局（`+0x00` mutex A / `+0x08` mutex B / `+0x10` 锁计数 / `+0x14` 魔数）完全吻合。

**慢锁消息模板**（`FUN_141128150`）⟹ `"Mutex " + <name> + " slow lock: " + <Δ秒> + " > " + <阈值> + "\n"`（换行符 `0x140015bdc`）

### ★★★ 时间源精确语义

| 函数 | 语义 | 实现 |
|---|---|---|
| `FUN_141129040(uint64_t* out)` | `*out = rdtsc()` | `rdtsc; shl rdx,0x20; or rax,rdx; mov [rcx],rax` |
| `FUN_141129050` | `jmp QueryPerformanceCounter` | `jmp [IAT 0x14165f708]` |
| `FUN_141129060()` | `return rdtsc()` | `rdtsc; shl rdx,0x20; or rax,rdx; ret` |
| `FUN_141129070()` | **`qpc_count32 × 1e-12`** | `call [IAT 0x14165f510]; mov eax,eax; cvtsi2sd; mulsd [0x14159cb50]` |
| `FUN_141128940` / `FUN_141128950` | 返回 `1e-12` | `0x14159cb40` / `0x14159cb48` |

**★ 纠正 §E.6.83** ⟹ `FUN_141129070` 旧记「qpc 秒」⟹ 精确表述 **`qpc_count32 × 1e-12`**：`mov eax, eax` 把 64 位 QPC 计数截断为 32 位（10 MHz 下约 429 秒回绕）；`mulsd 1e-12` 假设 QPC 频率 1 THz，比实际的 10 MHz 低估 5 个数量级。**【推导】** ⟹ 这是刻意保守的缩放常数，让阈值比较在任意硬件上都倾向不误报——慢锁监控只在极端卡顿时有意义，宁可漏报不可误报。

`1e-12` 常量池：`0x14159cb40` / `0x14159cb48` / `0x14159cb50` 连续三个 8 B 槽；`0x14159cb58` = `2.6527844944e-314`（填充）

### ★★★ 输出流表 `0x1415A45A0`（88 B 元素）

`FUN_141430400(index)`：`imul rax, rax, 0x58` + `lea rcx, [rip + 0x174197]` ⟹ `streamAt(index) = &表[index]`

| 索引 | 元素地址 | `+0x10` | `+0x18`（自身索引）|
|---|---|---|---|
| 0 | `0x1415A45A0` | `0x0002001000000000` | `0` |
| 1 | `0x1415A45F8` | `0x0002002000000000` | `1` |
| **2** | **`0x1415A4650`** | `0x0002002000000000` | **`2`** |
| 3 | `0x1415A46A8` | `0x1416023cc` | `0x1416023cc` |

**★ 【推导】** ⟹ `+0x18` 存自身索引，构成自描述结构。`FUN_14116b5e0`（`{fmt}` 断言）取通道 2 = `0x1415A4650`（`+0x18 = 2` 自洽），格式串 `"%s:%d: assertion failed: %s"`。**【推测】** ⟹ 通道 2 是 stderr 或专用错误日志流。

- **`FUN_141140720(stream, fmt, a1, a2, a3)`** ⟹ `call 0x140248b60`（取缓冲区）→ `call 0x141439414(buf, stream, fmt, 0, varargs)`（`{fmt}` vprint）
- **`FUN_141451ac0`** = abort ⟹ `call 0x1414599b4` 取全局对象 → `rax=[rax+0x18]`，非 NULL 则 `call 0x14146df30`（**【推导】** 注册的中止回调）→ `call 0x14144b9a8`（abort / `std::terminate`）⟹ **【推导】** 崩溃收集机制钩子点，音频宿主可在中止前写诊断信息

### ★★★ `FUN_14059f0d0` = 参数变更通知（三数组同步重排）

448 B（`0x14059f0d0..0x14059f290`）。`n = (obj[+0x20] − obj[+0x18]) >> 2`；`n == 0` ⟹ 返回；`cmp n, 0x3FFFFFFFFFFFFFFF` ⟹ `ja 0x14059f3b5`（`2^62 − 1`，`n×4` 不溢出 `size_t` 上限 ⟹ **【推导】** 抛 `std::length_error`）；`call 0x140225f50`（分配 `n×4`）+ `memset`；iota 填充 `buf[i] = i`；`call 0x14059d930`（排序）；三次 `vec.copy`（`0x14024af50`）拷贝 `obj+0x00` / `obj+0x18` / `obj+0x30`

| 数组 | 元素尺寸 | 语义 | 重排式 |
|---|---|---|---|
| `obj[+0x00]` | 4 B | 参数值 | `obj0[i] = snap0[sorted[i]]` |
| `obj[+0x18]` | 4 B | 参数索引/ID | `obj18[i] = snap18[sorted[i]]` |
| `obj[+0x30]` | 4 B × `W` | 分组数据 | `obj30[W·i + j] = snap30[W·sorted[i] + j]`，`j ∈ [0, W)` |

`W = obj[+0x48]`（int32 组宽，`== 0` 时跳过内层循环）。**★ 【推导】设计意图** ⟹ 稳定排序 + 并行数组同步重排，保证「值 ↔ ID ↔ 分组数据」对应关系不被破坏。排序让参数在内存中按 ID 有序，后续 `FUN_1405ebb10` / `FUN_1405ebbc0`（容器查找）即可用二分查找——「排序换查找效率」：变更通知时 O(n log n)，换来后续每次参数访问 O(log n)。

### ★★★ `FUN_1405f2ea0` = 回退写入（typecode 1 / 2 / 3 分派）

406 B（`0x1405f2ea0..0x1405f3036`），签名 `FUN_1405f2ea0(id /*rcx*/, arg /*rdx*/, value /*xmm2*/, xmm3)`

**ID 归一化与相等性** ⟹ `call 0x1405eb790`（`id.norm(arg)` → `[rsp+0x30]`）⟹ 逐 2 B 比较，**共 6 个 word = 12 B ID**（`cmp r8d, 6`）。**【推测】** ⟹ 布局形如 `{组 ID, 类型 ID, 索引, 变体, ...}`。不等 ⟹ `0x1405f3010`：只做一次 `treeExtract`（**【推测】** 存在性探测），返回 0。

| typecode | 类型 | 变换链 | 写入函数 | 特殊处理 |
|---|---|---|---|---|
| **1** | 浮点 | `containerWrap(id)[+0x10]` → `FUN_140841120(·, arg, value, 1, xmm3)` | `FUN_1405f3570`（set.f32）| **值相等则跳过**；NaN 强制写入 |
| **2** | 整型 | `container(singleton, id)[+0x10]` → `FUN_140841110(·, arg, value, 1)` → `cvttss2si` | `FUN_1405f38d0`（set.i32）| 断言单例非 NULL（行 3434）|
| **3** | 布尔 | `comiss value, 0.5f` → `setae` | `FUN_1405f3310`（set.bool）| **阈值 `0.5f`**（`0x140016fc4`）|
| 其他 | — | — | 无 | 返回 0 |

- **typecode 3** ⟹ `comiss xmm0, [0x140016fc4]`（`0.5f`）+ `setae r8b` ⟹ **布尔参数以 float 存储，前端连续值在此二值化** ⟹ **【推导】** 中点偏置让 MIDI 控制器中位即生效；**【推测】** 也可能与 `std::round` 行为对齐
- **typecode 2** ⟹ 全局单例 `0x1415e1118` 为 NULL ⟹ 断言行 **3434**，`0x1400686f8` = `'ptq\eng\param_ref.cc'`；`cvttss2si` 是**向零截断**（非取整）⟹ **【推测】** 与「范围已由 `FUN_140841110` 钳位」前提有关
- **typecode 1** ⟹ `ucomiss cur, value` 后：`jp`（NaN）⟹ **继续写入**；`je`（相等）⟹ **返回 0，跳过写入**。**★ 【推导】设计意图** ⟹ dirty-check 避免：① 无谓的槽锁获取与双缓冲写入 ② 触发变更通知的重排与下游扩散 ③ 干扰音频线程平滑性。NaN 必须穿透——否则 NaN 状态会永久卡住只能靠重启清除。**【推导】** ⟹ 浮点参数占绝大多数且变更频率最高，值得单独做 dirty-check；整型/布尔变更频率低，检测收益不足抵消分支开销。
- **第四参数 `xmm3`** ⟹ 经 `xmm6` 保存，typecode 1 路径中 `movaps xmm2, xmm6` 传给 `FUN_140841120`，返回值再覆盖 `xmm2` 传给 `FUN_1405f3570` ⟹ **【推导】** 「时间/斜率」类参数（**【推测】** 参数平滑过渡速率），仅浮点型使用

### 新增函数语义（30 个）

`FUN_14129130c`=`std::future_error` 构造（32 B）/ `FUN_141291370`·`FUN_1412913ac`=`Concurrency::invalid_operation` 构造 / `FUN_1412a7ca4`=`throw std::future_error(future_errc)` / `FUN_141421a6c`=`std::exception::_Copy_str` / `FUN_141421b14`=MSVC throw 封装 / `FUN_14022A040`=异常析构辅助（`pmfnUnwind`）/ `FUN_141430400`=`streamAt(index)` / `FUN_141140720`=`{fmt}` 打印 / `FUN_141451ac0`=abort / `FUN_141128290`=阻塞 lock 核心 / `FUN_141129040`=`void rdtsc(uint64_t*)` / `FUN_141129050`=`jmp QueryPerformanceCounter` / `FUN_141129060`=`uint64_t rdtsc()` / `FUN_141129070`=`qpc_count32 × 1e-12` / `FUN_14059f0d0`=参数变更通知 / `FUN_14059d930`=索引排序 / `FUN_1405f2ea0`=回退写入 / `FUN_1405f3310`=set.bool / `FUN_1405f38d0`=set.i32 / `FUN_140841110`=整型量化 / `FUN_140841120`=浮点变换 / `FUN_141439414`=`{fmt}` vprint / `FUN_14143aec0`=malloc / `FUN_1414594d0`=memcpy / `FUN_141431e00`=free / `FUN_14144b9a8`=abort / `FUN_14146df30`=中止回调 / `FUN_140225f50`=分配 / `FUN_140248b60`=取打印缓冲区 / `FUN_1414599b4`=取全局对象

### 新增常量与数据地址

`0x140015860`=`''`（空字符串，`future_error` 默认 `_What`）/ `0x140015490`=`'Unknown exception'` 描述符 / `0x1400a5978`=`'Fail to schedule the chore!'` / `0x140015bdc`=`'\n'` / `0x1401f0130`=COL `future_error` / `0x1401efd98`=COL `invalid_operation` / `0x1415736D8`·`0x141573568`=`_CatchableTypeArray` / `0x1415AD7B8`·`0x1415AD4D0`·`0x1415A5278`·`0x1415A52A0`·`0x1415A5250`·`0x1415A5190`=TypeDescriptor / `0x1415A45A0`=输出流表基址 / `0x14159cf20`=次级基类 vtable 表（5 RVA：`0x400a5ae8` / `0x400b48d0` / `0x400b48e0` / `0x400b48f0` / `0x415ec1b8`，低 4 B 恒为 `1`）/ `0x3FFFFFFFFFFFFFFF`=`2^62 − 1`

### ★ 对旧结论的纠正（24 项）

① `0x1415736b8` = `std::bad_alloc` vtable → **MSVC `_ThrowInfo`，服务 `std::future_error`** ② `0x141573548` = `std::error_category` vtable → **MSVC `_ThrowInfo`，服务 `std::system_error`** ③ `0x141573548` 的 `+0x34`/`+0x38`/`+0x3C` 是 vtable 槽 → **`_CatchableTypeArray` 前三元素指针** ④ `FUN_1412a7ca4` = `throw std::bad_alloc()` → **`throw std::future_error(future_errc(code))`** ⑤ 错误码 3 = `ENOMEM(12)` → **`future_errc::no_state`** ⑥ `FUN_1412a7ca4` 4 个调用点 → **14 个**（9 处 `ecx=3` / 5 处 `ecx=4`）⑦ `FUN_141421a6c` = COW 引用计数字符串 → **MSVC `std::exception::_Copy_str`** ⑧ `0x140015860` = `0.0f` → **同时是空字符串** ⑨ `FUN_141129070` = qpc 秒 → **`qpc_count32 × 1e-12`** ⑩ `0x14165f2d0` = 析构间接调用 → **取异常描述符** ⑪ `0x141660a68` = RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime` → **异常 RTTI 查询回调** ⑫ 错误码 5/6 无触发路径 → **5 ⟹ `lockInner` 失败 / 6 ⟹ 递归计数饱和（先回退到 `0x7FFFFFFE`）** ⑬ `FUN_14129130c` 构造 `std::bad_alloc` → **构造 `std::future_error`** ⑭ **新增** `Concurrency::invalid_operation` ⟹ chore 调度器 ⑮ **新增** 异常描述符 24 B `{dtor, what, msg}` ⑯ **新增** `pmfnUnwind` = `0x14022A040`（两个 `_ThrowInfo` 共享）⑰ **新增** 输出流表 `0x1415A45A0`（88 B，`+0x18` 存自身索引）⑱ **新增** 布尔参数量化阈值 `0.5f` ⑲ **新增** 浮点参数 dirty-check（相等跳过 / NaN 强制写入）⑳ **新增** 整型参数 `cvttss2si` 向零截断 ㉑ **新增** 参数 ID = 12 B（6 × `uint16`）㉒ **新增** 参数变更通知的三数组同步重排 ㉓ **新增** `n × 4` 溢出上限 `2^62 − 1` ㉔ **新增** 三条 `1e-12` 常量相邻

### 反推设计意图【推导】

1. **两套错误通路分层** ⟹ `system_error` 走 `runtime_error` 分支、`future_error` 走 `logic_error` 分支，调用方按「故障性质」而非「故障来源」决策：前者必须中止（内存耗尽、死锁），后者可重试或跳过。实时线程尤其需要——一次 `no_state` 不应导致音频中断。
2. **递归计数回退到 `0x7FFFFFFE`** ⟹ 「故障后可继续运行」的设计，与「故障即中止」相对。
3. **慢锁监控用 `1e-12` 保守缩放** ⟹ 信噪比设计：宁可漏报不可误报。
4. **浮点 dirty-check + NaN 强制写入** ⟹ 参数写入代价链很长（acquire 槽锁 → 写双缓冲 → 触发变更通知 → 重排索引 → 下游 DSP 重算），脏检查收益显著；但 NaN 必须穿透，体现「优化不能改变语义」的克制。
5. **布尔阈值取 `0.5f`** ⟹ 中点偏置符合硬件控制器直觉，避免「推了一半没反应」。
6. **参数数组排序换查找效率** ⟹ 169 个描述、5 组 38 类映射规模下，变更频率远低于查找频率，取舍划算。
7. **chore 调度器归类为 `invalid_operation`** ⟹ 失败原因通常是逻辑状态（调度器已关闭、任务队列已满）而非资源耗尽。

### 仍未还原

`FUN_1405f3310`（set.bool）/ `FUN_1405f38d0`（set.i32）实现；`FUN_140841110` / `FUN_140841120` 变换语义；`FUN_14059d930` 排序比较器；`FUN_14059f0d0` 在 `0x14059f287` 之后的收尾与异常路径 `0x14059f3b5`；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径；`FUN_1405edb00` 4 参数语义与 mode 0..13 完整映射；16 B「值位置描述符」完整布局；`FUN_14141f600`；`FUN_14141e718`（`lockInner`）返回非零的确切条件；`_ThrowInfo.attributes` 的 `0x10` / `0x8` 位正式名称；`COL[+0x30]`/`COL[+0x40]` 语义；`0x14159cf20` 次级基类身份；`FUN_14141e4cc` 调用方；`FUN_140841650` 的 `0x140841898`/`0x1408418bf` 与 `dir` 语义；id 71/72 数据来源、id 73/74 调用方、id 18/19 语义；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 的原因）；`mask & 0x1F40` 的 6 个位确切语义；961 处间接 `call` 重新分类；41 个 `r8` 未解析树节点

## 第八十七轮（2026-04）

### 本轮核心进展

把参数系统的求值链路从「类型码分派」推进到**字段级寻址**：`FUN_1405edb00`（evalStep）的 4 参数签名、322 项跳跃表、16 B 值位置描述符的终版布局全部还原，确认参数 ID 是「类型码 + 字段索引 + 4 级路径」的 6 级链。同时在量化器 `FUN_140841120` 中发现量化公式 `q = floor(v/s + 0.5) − 0.5`，其半步偏移网格恰解释了第八十六轮的布尔阈值 `0.5f`——两个独立观察在数学上完全自洽。此外纠正了 `0x1400185d0` 的常量判定（绝对值掩码，非 NaN）与 `0x141660a68` 的 IAT 判定（CFG 检查函数，非 RTTI 回调）。

### ★★★ `FUN_1405edb00`（evalStep）—— 4 参数签名与 322 case

```cpp
desc16 evalStep(id /*rcx*/, desc16 out /*rdx*/, int32_t* step /*r8*/, desc16 in /*r9*/);
```

| 项 | 值 |
|---|---|
| **终止条件** | `step == 6`（`cmp ecx, 6; je 0x1405ef64e`）**或** `id[step] == 0`（`test ax, ax; je 0x1405ef64e`）|
| **步进** | `*step = step + 1`（`lea r14d, [rcx+1]; mov [r8], r14d`）|
| **case 数** | **322**（`dec eax; cmp eax, 0x141; ja 0x1405ef031`）⟹ 与 §E.6.115 记录的「322 case」一致 |
| **索引表** | `0x1405EF9B0`（1 B × 322）|
| **偏移表** | `0x1405EF688`（4 B × 202，**202 个不同目标**）|
| **分支条件** | `in[+0x08] == 0` ⟹ 基础对象字段寻址；`!= 0` ⟹ `0x1405ef05a`（树/子对象路径）|

### ★★★ 16 B 值位置描述符终版布局（§E.6.115 遗留项已解决）

| 偏移 | 语义 | 证据 |
|---|---|---|
| **`+0x00`** | **目标字段地址** = `对象基址 + 常量偏移` | `add rax, <OFF>; mov [rbx], rax` |
| **`+0x08`** | **存储类型码**（1..8）| `mov dword ptr [rbx + 8], <TYPE>` |
| `+0x0C` | 未使用（初始 0）| `mov dword ptr [rbp-0x48], eax`（`eax=0`）|

**★ 双重语义** ⟹ `desc[+0x08] == 0` ⟹ `+0x00` 是下一级对象基址；`!= 0` ⟹ `+0x00` 是最终字段地址 ⟹ **【推导】** ⟹ 把控制流编码进数据结构，零分支开销的遍历设计。

### ★★★ 8 种存储类型码统计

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

**★ 【推导】** ⟹ float 占 108/322 ≈ 33.5% ⟹ 印证「浮点参数占绝大多数」⟹ 与「typecode 1 单独做 dirty-check」的取舍一致。

### ★★★ 参数 ID 链语义（6 级，12 B）

| 级 | 语义 | 取值范围 | 证据 |
|---|---|---|---|
| **`id[0]`** | **类型码** | **7..23**（17 种）| 跳跃表 `add eax, -7; cmp eax, 0x10` |
| **`id[1]`** | **字段索引** | **1..322** | `dec eax; cmp eax, 0x141` |
| `id[2..5]` | 第 3..6 级路径 | — | `step` 循环 |
| `0` | **链结束标记** | — | `test ax, ax; je` |

**★ 【推测】** ⟹ 深层路径用于「乐器 → 声部 → 参数组 → 具体参数」的多级定位。
**基础字段 `id[1]=1..4`** ⟹ `+0x1AF0` float / `+0x1AE0` int32 / `+0x1AE4` int32 / `+0x1AE8` float ⟹ **【推测】** ⟹ `{type_id, flags, default, value}` 之类的全局参数块头。
**80 B 结构体数组** ⟹ 偏移呈 `0x50` 步长（`+0x688`/`+0x6D8`/`+0x6F0`/`+0x710`/`+0x760`/`+0x7B0`/`+0x800`/`+0x808`/`+0x818`/`+0x868`/`+0x8B8`）⟹ **【推测】** ⟹ 与 §E.6.82 的 88 B 描述相关（80 B 主体 + 8 B 头）。

### ★★★ 类型码 `id[0]` 跳跃表（4 张表，内容完全一致）

| 用途 | 索引表 | 偏移表 | 默认分支 |
|---|---|---|---|
| set.bool mode（`r8d`）| `0x1405F3534` | `0x1405F352C` | `0x1405f335c` ⟹ `r8d = 5` |
| set.bool 权限掩码（`edi`）| `0x1405F3550` | `0x1405F3548` | `0x1405f33a4` ⟹ `edi = 5` |
| set.i32 mode（`r8d`）| `0x1405F3A48` | `0x1405F3A40` | `0x1405f391e` ⟹ `r8d = 5` |
| set.i32 权限掩码（`edi`）| `0x1405F3A64` | `0x1405F3A5C` | `0x1405f3966` ⟹ `edi = 5` |

| `id[0]` | 索引值 | mode / 掩码 |
|---|---|---|
| 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 23 | **0** | **4** |
| **18, 19** | **1** | **5** |
| 越界（< 7 或 > 23）| — | **5** |

**权限掩码检查** ⟹ `objB[+0x08] & mask == mask` ⟹ **bit 2（`0x04`）= 可写**（全部 `id[0]`）/ **bit 0（`0x01`）= 额外条件**（仅 `id[0] ∈ {18,19}`）⟹ **【推测】** ⟹ `bit 0` = 「已挂载到宿主」/「已绑定到 UI」；`id[0] ∈ {18,19}` = 系统级/宿主级参数。

**最终写入分派**（set.bool）⟹ `desc[+0x08]==2` ⟹ 4 B int32 / `==1` ⟹ 4 B float（`cvtdq2ps` ⟹ 0.0f/1.0f）/ `==3` ⟹ 1 B uint8 / 其他 ⟹ `0x1405f3507`。**set.i32** ⟹ 仅接受 `==2`，其他触发**断言 579**（`0x1400686b8` = `'ptq\eng\param_ref.hh'`）。

### ★★★ 量化公式与布尔阈值 `0.5f` 的数学自洽

**激活条件** ⟹ `|slope| >= 1e-6`（`0x140016fb0`）**且** `0.0 <= value <= 1.0`

```
q      = floor(value / slope + 0.5) − 0.5     ; 0x14001ecd8 = 0.5
result = q × slope
```

**★ ★ ★ 半步偏移网格** ⟹ 量化点落在 `slope × (n − 0.5)`，`n = 1, 2, 3, ...` ⟹ **`slope = 1`（布尔参数）时量化点 = `−0.5, 0.5, 1.5, ...`** ⟹ **首个正量化点恰为 `0.5`** ⟹ **★ 与第八十六轮的布尔阈值 `0.5f`（`0x140016fc4`）完美自洽** ✓✓✓
**★ 【推导】设计意图** ⟹ 半步偏移让量化值落在步长区间中点而非端点 ⟹ 量化误差均匀分布（最大 `±slope/2`）⟹ 边界值 `0` 与 `1` 不成为量化点 ⟹ **【推测】** ⟹ 避免边界值引发参数跳变。

**钳位与上界保护** ⟹ `result > 1e-6`（`0x140016f98`）⟹ `clampMax`（vtable[+0x28]）否则 `clampMin`（vtable[+0x08]）⟹ `result + slope >= 0.9999990000000025`（`0x14008c928`）⟹ `clampMax` ⟹ **量化不会越过参数上界 1.0** ⟹ 与 `1e-6` 激活阈值同源 ⟹ **两个 epsilon 构成一对**。
**幂等性检查** ⟹ `call [rax]`（vtable[+0x00] = `map`）两次 + `ucomiss` ⟹ 相同 ⟹ `flag = 1` / 不同 ⟹ `flag = 0` ⟹ 确认 `map(map(x)) == map(x)` ⟹ **【推测】** ⟹ 检测映射器配置病态。

**mapper vtable** ⟹ `+0x00` `map` / `+0x08` `clampMin` / `+0x28` `clampMax`。
**`FUN_140841110`（整型量化）** ⟹ 跳 `0x140841120` 并 `xorps xmm2, xmm2` ⟹ **斜率 = 0** ⟹ 走简化路径。

### ★★★ `0x1400185d0` = 绝对值掩码（纠正 nan 判定）

**★ ★ ★ 重大纠正** ⟹ 常量普查此前记 `0x1400185d0` = `nan`（因 f32 = `0x7FFFFFFF`）。**按 16 B 读取** ⟹ `ff ff ff 7f  ff ff ff 7f  ff ff ff 7f  ff ff ff 7f` = **`0x7FFFFFFF` × 4** ⟹ `andps` 的**绝对值掩码**（清除符号位）⟹ 用法 `andps xmm0, [0x1400185d0]` ⟹ `|slope|` ⟹ **★ 非 NaN**。
**★ 【推导】** ⟹ MSVC 常量池把同一掩码复制 4 份以对齐 16 B 的 `XMMWORD`。

### ★★★ `FUN_14059d930` = `std::sort` introsort —— 排序键确证

| 条件 | 算法 | 地址 |
|---|---|---|
| `size > 32` 元素（`> 0x80` B）且 `depth > 0` | **快速排序** | `0x14059d987` ⟹ `call 0x14059d640`（partition）|
| `depth <= 0` | **堆排序** | `0x14059da56` 起（heapify + sift-down）|
| `size <= 32` 元素 | **插入排序** | `0x14059d9f6` 起 |

**★ ★ ★ 排序键（确证）** ⟹ `movss xmm1, [rcx + rbp*4]` / `movss xmm0, [rcx + rax*4]` / `comiss` ⟹ `keys[idx[i]]`（float）⟹ 签名 `FUN_14059d930(begin /*rcx*/, end /*rdx*/, depth /*r8*/, &keys /*r9*/)` ⟹
**⟹ `FUN_14059f0d0` 中 `rbx = &origBegin`（`[rsp+0xc0]` 存 `obj[+0x18]`）⟹ `keys = obj[+0x18]`（参数 ID 数组）** ⟹
**⟹ 第八十六轮记为「【推测】按 `snap18` 即参数 ID 排序」⟹ 本轮升级为【确证】** ✓
**堆排序 sift-down** ⟹ `setbe r8b` ⟹ 选较小子节点 ⟹ **最小堆** ⟹ 升序 ✓

### ★★★ `FUN_14141e768`（tryLockImpl）—— 忙等自旋与返回码

**标志解析** ⟹ `btr r8d, 8` 清除 bit 8 ⟹ `cmp r8d, 1` ⟹ **`(flags & 0xFF) == 1` ⟹ 快速递归路径**；`test dword ptr [rbx], 0x100` ⟹ **bit 8 = 递归允许** ⟹ **两个位各有用途**。
**快速递归路径** ⟹ `cmp [rbx+0x48], eax`（持有者 == 当前线程）⟹ `je` ⟹ **只 `inc [rbx+0x4c]`，不触碰 SRWLOCK** ⟹ **★ 重入开销是一次原子递增** ⟹ **解释了为何参数依赖链的层层重入不会成为性能瓶颈** ✓

| 模式 | 条件 | 原语 | 行为 |
|---|---|---|---|
| **A 阻塞** | `timeout16 == NULL` | `AcquireSRWLockExclusive`（`IAT 0x14165f300`）| 内核阻塞 |
| **B 超时自旋** | `timeout16 != NULL` 且超时 > 0 | `TryAcquireSRWLockExclusive`（`IAT 0x14165f2f8`）+ `FUN_14141ea6c` 时间戳 | **忙等轮询，无 sleep** |
| **C 立即尝试** | 超时秒 < 0 或（秒 == 0 且纳秒 <= 0）| `TryAcquireSRWLockExclusive` 一次 | 失败即返回 |

**★ ★ ★ 【推导】忙等自旋** ⟹ 模式 B **不含任何 sleep / yield** ⟹ 纯忙等 ⟹ **【推导】** ⟹ 音频实时线程不能用 `WaitForSingleObject`（引入内核调度延迟导致欠载）⟹ 用时间戳轮询 + 自旋 ⟹ 代价是超时期间 CPU 满载 ⟹ **【推测】** ⟹ 超时值通常极小（微秒级）⟹ **★ 典型的实时音频系统设计** ✓
**递归计数与回滚** ⟹ `rec = old + 1`；若 `rec > 1` 且 `!(lock[+0x00] & 0x100)` ⟹ **回滚**（`mov [rbx+0x4c], ecx`）⟹ 保证 `unlock` 时不会误释放 ⟹ **★ 防御性设计** ✓

| 返回值 | 语义 | 地址 |
|---|---|---|
| **0** | **成功** | `0x14141e875` ⟹ `xor eax, eax` |
| **2** | **超时**（超时纳秒部分非零）| `0x14141e853`–`0x14141e860` ⟹ `neg/sbb/add 3` |
| **3** | **超时**（超时纳秒部分为零）| `0x14141e86c` ⟹ `mov eax, 3` |

**包装函数** ⟹ `FUN_14141e718` `lockInner(lock)` = `tryLockImpl(lock, NULL)`（阻塞，`xor edx, edx; jmp 0x14141e768`）/ `FUN_14141e720` `tryLockInner(lock)` = `tryLockImpl(lock, {0,0})`（立即尝试）。
**★ 【推导】** ⟹ 第八十六轮记录「`lockInner` 返回非 0 ⟹ `fatalCode(5)` = EDEADLK」⟹ **修正** ⟹ `lockInner` 返回 2 或 3 ⟹ **实际是「获取失败」而非「死锁」** ⟹ `EDEADLK` 是约定映射，非严格 POSIX 语义。

**递归互斥锁布局终版** ⟹ `+0x00` 标志（`(flags & 0xFF) == 1` ⟹ 快速递归路径；`flags & 0x100` ⟹ 允许递归）/ `+0x10` SRWLOCK / `+0x48` 持有者线程 ID（`0xFFFFFFFF` = 无）/ `+0x4C` 递归计数（上限 `0x7FFFFFFF`）。
**`FUN_14141e744`（unlockInner）** ⟹ `sub [rcx+0x4c], 1`；`jne` ⟹ 只减计数不释放；`== 0` ⟹ `mov [rcx+0x48], 0xffffffff` + `ReleaseSRWLockExclusive(rcx+0x10)`（`IAT 0x14165f308`）；恒返回 0 ⟹ **【推导】** ⟹ RAII 析构不能抛异常，故 unlock 无失败路径。

### ★★★ `FUN_14141ea6c` 时间转换

```asm
14141ea75  call      0x14141eaa8                  ; unixTicks → rax（100ns 单位）
14141ea7d  movabs    rax, 0xd6bf94d5e57a42bd       ; = ceil(2^87 / 10^7)
14141ea87  mul       r8
14141ea8a  shr       rdx, 0x17                   ; >> 23 ⟹ ticks / 10^7 = 秒
14141ea8e  mov       qword ptr [rbx], rdx        ; out[+0x00] = 秒（int64）
14141ea91  imul      edx, edx, 0x989680           ; 秒 × 10^7
14141ea97  sub       r8d, edx                    ; 余数 ticks
14141ea9a  imul      eax, r8d, 0x64              ; × 100 ⟹ 纳秒
14141ea9e  mov       dword ptr [rbx + 8], eax    ; out[+0x08] = 纳秒（int32）
```

**★ 逆元验证** ⟹ `0xD6BF94D5E57A42BD = 15474250491067253437` ⟹ `2^87 / 10^7 = 15474250491067253437.4...` ⟹ **★ 吻合 `ceil(2^87 / 10^7)`** ⟹ `shr rdx, 23` ⟹ `2^87 / 2^23 = 2^64` ⟹ **精确除法** ✓
**输出结构**（与 §E.6.122 记录完全一致）⟹ `+0x00` int64 Unix 秒 / `+0x08` int32 纳秒，范围 **`0..999,999,900`** ⟹ 余数最大 `10^7 − 1` ⟹ `× 100` ⟹ `999,999,900` ✓

### ★★★ `0x141660a68` = `__guard_check_icall_fptr`（CFG 控制流保护）

**★ ★ ★ 重大纠正** ⟹ 第八十六轮记 `0x141660a68` 为「异常 RTTI 查询回调」，§E.6.83 记为「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」。**全部作废**。
**证据** ⟹ `.text` 中 `FF 15 <rel32>` 目标为 `0x141660a68` ⟹ **76 处**。典型模式：`mov rax, [rdi]` → `call [IAT 0x141660a68]` → `call [rax+0x28]`。
**★ ★ ★ 结论** ⟹ `0x141660a68` = **`__guard_check_icall_fptr`**（MSVC `/guard:cf`）⟹ **二进制启用了 Control Flow Guard** ⟹ 加载时由内核填充为 `ntdll!LdrpValidateUserCallTarget` ⟹ **【推测】** ⟹ 篡改版若未正确设置 CFG 位图，间接调用会被内核拦截 ⟹ **★ 与「被篡改的破解版」背景相关**。
**三处印证** ⟹ `FUN_141421b14`（`mov rax, [rax+0x40]` 后）/ `FUN_140841120`（`mov rax, [rdi]` 后 ⟹ `call [rax+0x28]`/`[rax+8]`/`[rax]`）/ `FUN_14141ef18`（`mov rax, [rax]` / `mov rax, [rax+8]` 后 ⟹ **CFG 检查目标是 vtable 槽位**）⟹ **★ 完全符合 CFG 语义** ✓

### ★★★ `0x141573878` = `std::bad_exception` 的 `_ThrowInfo`（第三个）

`FUN_14141f608` 在 `obj[+0x00] == NULL` 时：`call 0x14141ec3c`（构造）→ `lea rdx, [rip+0x154232]` ⟹ `0x141573878`（`_ThrowInfo`）→ `call 0x141421b14`（throw）；随后 `mov edx, 0x80` ⟹ **断言行 128**。

| 偏移 | 字段 | 值 |
|---|---|---|
| `+0x00` | `attributes` | `0x00000000` |
| `+0x04` | `pmfnUnwind` | RVA `0x0141ed1c` ⟹ **`0x14141ED1C`**（**与前两个的 `0x14022A040` 不同**）|
| `+0x0C` | `pCatchableTypeArray` | RVA `0x01573898` ⟹ `0x141573898` |

**`_CatchableTypeArray @ 0x141573898`**，count = 2 ⟹ `[0]` `0x1415738B0` → `0x1415AD550` = **`.?AVbad_exception@std@@`** / `[1]` `0x141572F78` → `0x1415A5190` = `.?AVexception@std@@`。
**★ ★ 【推导】** ⟹ `std::bad_exception` 是 **C++98 动态异常规范**的遗留类型 ⟹ **C++17 已移除** ⟹ 二进制同时含 `std::future_error`（C++11）、`std::system_error`（C++11）、`Concurrency::invalid_operation`（MSVC CRT）、`std::bad_exception`（C++98）⟹ **MSVC 标准库把多版本头文件代码链接进同一二进制** ⟹ **【推测】** ⟹ 构建工具链较旧或某第三方库使用了动态异常规范。
**★ 【推导】** ⟹ `pmfnUnwind` 不同 ⟹ `bad_exception` 对象布局不同（无消息字符串字段，16 B）⟹ 需要不同析构器。

**三个 `_ThrowInfo` 对照** ⟹ `0x141573548` `std::system_error`（`0x14022A040`，`FUN_14141e9dc`）/ `0x1415736b8` `std::future_error`（`0x14022A040`，`FUN_1412a7ca4`）/ **`0x141573878` `std::bad_exception`（`0x14141ED1C`，`FUN_14141f608`）**。

### ★★★ `FUN_14141ef18` —— 双重引用计数释放

| 步骤 | 地址 | 动作 |
|---|---|---|
| 1 | `0x14141ef27` | `rbx = obj[+0x08]`（子对象，可为 NULL）|
| 2 | `0x14141ef38` | `lock xadd [rbx+0x08], -1` ⟹ 旧值 == 1 ⟹ 调用 `sub.vtable[+0x00]` |
| 3 | `0x14141ef54` | `lock xadd [rbx+0x0C], -1` ⟹ 旧值 == 1 ⟹ 调用 `sub.vtable[+0x08]` |
| 4 | `0x14141ef6e` | `flag & 1` ⟹ `delete(obj, 0x10)` |

**★ ★ 【推导】双重引用计数** ⟹ `+0x08` 与 `+0x0C` 两个独立原子计数器 ⟹ **【推测】** ⟹ 强引用 / 弱引用 ⟹ 类似 `std::shared_ptr` 控制块 ⟹ 两个 vtable 槽对应两阶段释放：`vtable[+0x00]` = 释放资源 / `vtable[+0x08]` = 释放对象本身。
**`FUN_14141f600(x)` = `FUN_14141ef18(x, 0)`** ⟹ `xor edx, edx; jmp 0x14141ef18` ⟹ **不 delete 的引用释放** ⟹ 第八十六轮记录「3 处 `future_errc::no_state` 之前被调用 `FUN_14141f600`」⟹ **★ 语义自洽** ⟹ 引用释放到零 → 共享状态消失 → 后续访问抛 `no_state` ✓
**`FUN_14141ef94`** ⟹ `mov edx, 0xb0`（**断言行 176**）+ `call 0x141420404` ⟹ `delete(obj, 0xB0)` ⟹ **176 B 对象**。

### ★★★ `FUN_140840b90` —— 区间线性映射器（奇对称递归）

| 条件 | 动作 |
|---|---|
| `a × b < 0`（异号）| 直接返回（`0x140840e0a`）|
| `a == 0 && flag1` / `b == 0 && flag2` | 直接返回 |
| `a > b` | **交换** ⟹ `min = b`, `max = a` |
| `a <= c` | `cmovbe` **交换两个 flag** ⟹ 镜像对称 |
| `0 > min` 且 `0 <= max`（区间跨零）| **递归 `quant.post(−max, −min, c, r8, r9)`** ⟹ 结果取负（`xorps` `−0.0` @ `0x14001efb0`）|
| 否则 | 正常路径（`0x140840c49`）|

**★ ★ 【推导】奇对称递归** ⟹ `(min, max) → (−max, −min)` ⟹ 保证 `f(−x) = −f(x)` ⟹ **【推测】** ⟹ 用于声像（pan）、音高偏移等以 0 为中心的参数 ⟹ **★ 符合音频参数的对称性需求** ✓
**正常路径常量** ⟹ `0x14008c930` `1e+18`（溢出保护）/ `0x14001ed10` `1.5`（端点外扩）/ `0x14008c940` `−1.5`（镜像外扩）/ `0x14001ed00` `1.0`（归一化除数）。

### ★★★ `FUN_14059f0d0` 尾部 —— 对齐分配释放

| 条件 | 行为 |
|---|---|
| `size < 4096`（`0x1000`）| 直接 `free(用户指针)` |
| `size >= 4096` | 读 `[用户指针 − 8]` ⟹ 真实块基址 ⟹ 校验 `(用户指针 − 真实基址 − 8) <= 31` ⟹ `free(真实基址)` |

**★ 【推导】** ⟹ `cmp rax, 0x1f` ⟹ 偏移 <= 31 B ⟹ **32 B 对齐（AVX / cache line）** ⟹ **【推测】** ⟹ 参数变更通知的三次 `vec.copy` 快照用对齐分配 ⟹ float 数组需 SIMD 对齐以支持向量化重排。

### 新增函数语义（19 个）

`FUN_1405edb00`=`evalStep`（322 case）/ `FUN_140841120`=浮点量化器 / `FUN_140841110`=整型量化器（斜率清零 ⟹ 简化路径）/ `FUN_140840b90`=区间映射器 / `FUN_14059d930`=`std::sort` introsort / `FUN_14059d640`=partition / `FUN_14141e768`=`tryLockImpl`（返回 0/2/3）/ `FUN_14141e718`=`lockInner`（阻塞）/ `FUN_14141e720`=`tryLockInner`（立即尝试）/ `FUN_14141e744`=`unlockInner` / `FUN_14141ea6c`=`{秒,纳秒}` 转换 / `FUN_14141eaa8`=`unixTicks` / `FUN_14141ef18`=双重引用计数释放 / `FUN_14141ef94`=`delete(obj, 0xB0)` / `FUN_14141f600`=`FUN_14141ef18(x,0)` / `FUN_14141f608`=抛 `std::bad_exception` / `FUN_14141ec3c`=异常构造 / `FUN_1405f3310`=set.bool / `FUN_1405f38d0`=set.i32

### 新增常量与数据地址

`0x1400185d0`=`0x7FFFFFFF`×4（**绝对值掩码，纠正 nan 判定**）/ `0x140016f98` f32=`9.999999974752427e-07` / `0x140016fb0` f64=`1e-06` / `0x14001ecd8` f64=`0.5` / `0x14008c928` f64=`0.9999990000000025` / `0x14001efb0` f64=`−0.0` / `0x14001ed10` f64=`1.5` / `0x14008c940` f64=`−1.5` / `0x14008c930` f64=`1e+18` / `0x14001ed00` f64=`1.0` / `0x1405EF9B0`（1 B×322 索引表）/ `0x1405EF688`（4 B×202 偏移表）/ `0x1405F3534`·`0x1405F352C`（set.bool mode）/ `0x1405F3550`·`0x1405F3548`（set.bool 掩码）/ `0x1405F3A48`·`0x1405F3A40`（set.i32 mode）/ `0x1405F3A64`·`0x1405F3A5C`（set.i32 掩码）/ `0x141573878`（`_ThrowInfo` `bad_exception`）/ `0x141573898`（`_CatchableTypeArray` count 2）/ `0x1415AD550`（`.?AVbad_exception@std@@`）/ `0x14141ED1C`（`pmfnUnwind`）/ `0xD6BF94D5E57A42BD`=`15474250491067253437`=`ceil(2^87/10^7)` / `0x989680`=`10^7` / `0x64`=`100` / `0x1000`=`4096` / `0x1F`=`31` / `0x100`=递归允许标志（bit 8）

### 新增断言行号

**128**（`FUN_14141f608` @ `0x14141f657`）、**176**（`FUN_14141ef94` @ `0x14141efa2`）⟹ 累计 19 个：128、143、176、194、251、257、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、3434

### 新增 IAT 用法

**`0x141660a68`** = **`__guard_check_icall_fptr`（CFG），76 处调用**（**★ 纠正旧记「RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime`」与「异常 RTTI 查询回调」**）/ `0x14165f690` = `GetCurrentThreadId` / `0x14165f300` = `AcquireSRWLockExclusive` / `0x14165f2f8` = `TryAcquireSRWLockExclusive` / `0x14165f308` = `ReleaseSRWLockExclusive`

### ★ 对旧结论的纠正（25 项）

① `0x1400185d0` = `nan` → **绝对值掩码 `0x7FFFFFFF`×4** ② `0x141660a68` = RTTI 析构辅助 + `GetSystemTimePreciseAsFileTime` → **`__guard_check_icall_fptr`（CFG）** ③ `0x141660a68` = 异常 RTTI 查询回调 → 同上 ④ `FUN_1405edb00` 4 参数语义未还原 → **`evalStep(id, out16, &step, in16) → desc16`** ⑤ 16 B「值位置描述符」布局未还原 → **`+0x00` 目标地址 / `+0x08` 类型码(1..8) / `+0x0C` 未用** ⑥ `FUN_14059d930` 排序键「【推测】`obj[+0x18]`」→ **【确证】`keys[idx[i]]`，`keys = obj[+0x18]`** ⑦ `FUN_14141e718` 返回非零条件未还原 → **`tryLockImpl(lock, NULL)` ⟹ 返回 2/3（超时）** ⑧ `lockInner` 失败 ⟹ `EDEADLK`（严格死锁）→ **实为「获取失败」，`EDEADLK` 是约定映射** ⑨ 参数 ID 12 B 语义未明 → **`id[0]` 类型码(7..23) / `id[1]` 字段索引(1..322) / `id[2..5]` 路径** ⑩ 布尔阈值 `0.5f`「【推导】中点偏置」→ **数学解释：量化网格 `slope×(n−0.5)`，`slope=1` 时首个正量化点 = `0.5`** ⑪ `FUN_14141f600` 语义未明 → **`FUN_14141ef18(x, 0)`** ⑫ **新增** 第三个 `_ThrowInfo` @ `0x141573878` = `std::bad_exception` ⑬ **新增** 8 种存储类型码 ⑭ **新增** 类型码 18/19 特殊（mode 5 + 掩码 5）⑮ **新增** `tryLockImpl` 忙等自旋 ⑯ **新增** 返回码 0/2/3 ⑰ **新增** 递归锁快速路径（同线程重入只 `inc`）⑱ **新增** 非递归锁重入回滚计数 ⑲ **新增** `FUN_14141ea6c` 时间转换（`mul 0xD6BF94D5E57A42BD` + `shr rdx,23`）⑳ **新增** `FUN_14141ef18` 双重引用计数 ㉑ **新增** `FUN_14059d930` = `std::sort` introsort ㉒ **新增** `FUN_140840b90` 奇对称递归 ㉓ **新增** 对齐分配释放（`>= 4096` ⟹ `[ptr−8]`，偏移 ≤ 31）㉔ **新增** 断言行号 128 / 176 ㉕ **新增** 量化幂等性检查

### 反推设计意图【推导】

1. **6 级 ID 链与「描述符即地址」的双重语义** ⟹ `desc16[+0x00]` 在 `desc[+0x08] == 0` 时是下一级对象基址，`!= 0` 时是最终字段地址 ⟹ 求值循环无需分支判断「是否到达叶子」——类型码本身编码了状态 ⟹ **把控制流编码进数据结构，零分支开销的遍历设计**。
2. **浮点占 33.5%（108/322）** ⟹ 音频参数的物理本质是连续量 ⟹ 解释了为何只有 typecode 1 做 dirty-check：收益与占比成正比。
3. **递归锁快速路径只做一次原子递增** ⟹ 参数依赖链的层层重入（6 级求值反复获取同一把锁）若每次走 SRWLOCK 会成为瓶颈 ⟹ 递归锁把重入开销压到一次 `inc` ⟹ 「依赖链求值」场景的必然选择。
4. **忙等自旋而非阻塞等待** ⟹ 实时线程不能容忍内核调度延迟 ⟹ 「确定性延迟优先于 CPU 效率」的取舍。
5. **量化半步偏移与布尔阈值 `0.5f` 的统一** ⟹ 用一个公式覆盖「连续量化」与「二值化」两种语义 ⟹ **★ 统一的数学模型**。
6. **幂等性检查（`map(map(x)) == map(x)`）** ⟹ 运行时健康检查：映射不幂等说明配置病态。
7. **奇对称递归处理跨零区间** ⟹ 声像、音高偏移等以 0 为中心的参数需要 `f(−x) = −f(x)` ⟹ **★ 符合音频参数的对称性需求**。
8. **CFG 控制流保护** ⟹ 76 处 `__guard_check_icall_fptr` ⟹ **【推测】** ⟹ 篡改版若未正确更新 CFG 位图，间接调用会被内核拦截 ⟹ **可能是篡改者遇到的障碍之一**。
9. **`std::bad_exception` 的存在** ⟹ C++17 已移除 ⟹ 构建工具链保留 C++98 兼容路径。
10. **对齐分配 + 32 B 边界** ⟹ AVX 向量化重排所需的内存对齐。

### 仍未还原

`FUN_1405edb00` 的 `0x1405ef05a`（`in[+0x08] != 0` 树/子对象路径）/ `0x1405ef031`（越界）/ `0x1405ef61f`（统一出口）/ `0x1405ef64e`（终止）完整实现；322 case 中 126 个未解析项（`id[1] = 150..300`）；类型码 4（50 个）确切语义（**【推导】** double，待验证）；类型码 5/6/7/8 确切语义；`id[1] = 73/74` 归属（**【推导】** 在 `0x1405ef05a` 树路径）；`FUN_140841110` 完整实现；`FUN_140840b90` 的 `0x140840e0a` / `0x140840c49` 分支；mapper vtable `+0x00`/`+0x08`/`+0x28` 槽实现；`FUN_14141ec3c`；`FUN_14141eaa8` 完整实现；`FUN_1405f3570` 的 `0x1405f3774`/`0x1405f3786` 路径（`0x1405f3760` 处为对齐填充，非代码）；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则（`and ebp, 7` 恒为 1 的原因）；`mask & 0x1F40` 的 6 个位确切语义；`FUN_14141e4cc` 调用方；169 个描述语义名称；27 个空描述 id 语义；`FUN_1405f2320` 12 类型码语义；`FUN_1405f4310` 路径 B 归一化；961 处间接 `call` 重新分类（**★ 本轮发现 CFG 后需扣除 76 处 CFG 检查调用**）；41 个 `r8` 未解析树节点

## 第八十八轮（2026-04）

### 本轮核心进展

把 `FUN_1405edb00`（evalStep）从「322 case 跳跃表」推进到**完整语义**：四条未解析分支全部还原，322 个 case 逐项解析（第八十七轮记为「126 个未解析」的项**全部有归属**），并发现 `desc[+0x08]` 是**单一统一枚举**（0..14）。由此纠正第八十七轮「type 4 = double」（实为映射表容器）与「16 B 描述符 `+0x0C` 未使用」（实为索引）。此外首次解析出 `ipdata_pole_adata.cc`（极点自适应数据）模块的两个值访问器、MSVC 红黑树双重索引（树 B / 树 C）、`typecode × 1000 + index` 复合键，以及 160 项参数名/描述字符串池。

### ★★★ 四条未解析分支（第八十七轮遗留项全部解决）

| 地址 | 语义 |
|---|---|
| **`0x1405ef64e`** | **终止出口（原样透传）** ⟹ `movups xmm0,[r9]; movups [rdx],xmm0; ret` ⟹ `step==6` 或 `id[step]==0` 时 `out16 = in16` |
| **`0x1405ef61f`** | **统一出口** ⟹ `mov rax, rbx; add rsp,0x28; pop r15/r13/r12/rbx; ret`（`0x1405ef61c` 为其 3 B 前置入口）|
| **`0x1405ef031`** | **带日志的失败** ⟹ `lea rdx,[rip-0x584c43]`⟶`0x14006A3F8`=`"bad id %d"` / `lea rcx,[rip-0x584c3e]`⟶`0x14006A404`=`"3GR5"` / `call 0x14110eb00` ⟹ `{NULL, 13}` |
| **`0x1405ee9bd`** | **静默失败** ⟹ `mov [rbx],0; mov dword ptr [rbx+8],0xd` ⟹ `{NULL, 13}`，所有边界检查失败的汇合点 |

**★ 【推导】** ⟹ 两种失败路径的区分 ⟹ 带日志 = 「id 本身未定义」（编程错误，需诊断）；静默 = 「id 合法但运行期条件不满足」（数组越界/容器为空/类型不匹配）⟹ **避免日志噪声**。

### ★★★ `FUN_14110ca30` = `assertFail(file, line)` / `FUN_14110eb00` = `logMsg(tag, fmt, ...)`

| 调用点 | 行号 | `__FILE__` | 文件 |
|---|---|---|---|
| `0x14059efd3`（`FUN_14059efb0`）| **326** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `0x14059f060`（`FUN_14059f030`）| **335** | `0x140064FE0` | `ipdata_pole_adata.cc` |
| `0x1405efee5`（`FUN_1405efed0`）| **3434** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| `0x1405ef676`（tag 4 sub 0x11E）| **2970** | `0x1400686F8` | `ptq\eng\param_ref.cc` |
| `0x1405ef664`（tag 9）| **3022** | `0x1400686F8` | `ptq\eng\param_ref.cc` |

### ★★★ 322 case 全表解析（未解析项归零）

| 项 | 值 |
|---|---|
| **索引表** | `0x1405EF9B0`（1 B × 322），取值 `0..201`，**202 个不同值** |
| **偏移表** | `0x1405EF688`（4 B × 202），**202 个不同值** |
| **id → target** | 322 个 id ⟹ **202 个不同 target** |
| **共享 target** | `0x1405EE938`（13 个 id：150..162）/ `0x1405EE9BD`（2 个 id：73,74）/ `0x1405EF031`（108 个 id）|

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

### ★★★ 纠正：type 4 = 映射表容器（非 double）

**★ ★ ★ 重大纠正** ⟹ 第八十七轮记「type 4 = 【推导】double（8 B），50 个 case」。**作废** ⟹ `0x1405ef05a` 分支首条指令即 `cmp ecx, 4` ⟹ **type 4 是容器标签**。
**★ 50 个 type-4 case 与相邻 type-1 字段相差 8 B**（`+0xe00`/`+0xe08`、`+0xea8`/`+0xeb0`、`+0xb20`/`+0xb28`、`+0xa58`/`+0xa60`、`+0xb78`/`+0xb80`、`+0xbd0`/`+0xbd8`）⟹ **【推导】** ⟹ 一个「参数组」≈80 B，含若干 float + 一个 type-4 映射表 ⟹ **每个参数组有自己的子参数 ID 映射表**。

### ★★★ ID 空间划分（tag 0 上下文）

| 区间 | id 数 | 状态 | 说明 |
|---|---|---|---|
| **1..5** | 5 | **有效** | `+0x1AF0` f / `+0x1AE0` i / `+0x1AE4` i / `+0x1AE8` f / `+0x1C60` i |
| **6** | 1 | 无效（带日志）| — |
| **7..72** | 66 | **有效** | 字段索引 |
| **73, 74** | 2 | **无效（静默）** | **第八十七轮遗留项已解决** |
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

**★ ★ ★ 【推导】** ⟹ 每个容器标签的子 ID 占据互不重叠的专属区间，且在 tag 0 下故意路由到失败出口 ⟹ **静态命名空间隔离** ⟹ **285/286/287 在 tag 6 与 tag 9 下含义不同** ⟹ ID 语义是**标签相关**的。

### ★★★ 统一类型码枚举 0..14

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
| **14** | **未解析** | — | 仅类型选择器表 id 161；`0x1405ef551` 起 `tag ≥ 13 ⟹ 失败` |

### ★★★ tag 4 —— `PoleAdata` 映射表容器

```
tag 4 容器 = PoleAdata 对象
  key = id[step] − 0x1000
  idx = linearFind(keys, key)            // FUN_1405a13b0，未找到 −1
  id[step+1] 决定取哪一组：
    0x11D (285) ⟹ &values1D[idx]            // FUN_14059efb0(obj, idx) ⟹ tag 1
    0x11E (286) ⟹ &values2D[idx * cols + 0] // FUN_14059f030(obj, idx, 0) ⟹ tag 1（需 cols == 1，否则断言行 2970）
    其他        ⟹ 失败
  *step += 2
```

**`PoleAdata` 布局**：

| 偏移 | 类型 | 语义 | 访问者 |
|---|---|---|---|
| `+0x00` / `+0x08` | `vector<int32>` | **键数组**（线性查找）| `FUN_1405a13b0` |
| `+0x18` / `+0x20` | `vector<float>` | **一维值数组** | `FUN_14059efb0` |
| `+0x30` / `+0x38` | `vector<float>` | **二维值数组**（行主序）| `FUN_14059f030` |
| `+0x48` | int32 | **二维数组列数 `cols`** | `FUN_14059f030` |

**★ ★ ★ 模块归属** ⟹ 两个值访问器的 `__FILE__` 均为 **`ipdata_pole_adata.cc` @ `0x140064FE0`** ⟹ **pole adaptive data（极点自适应数据）** ⟹ **【推导】** ⟹ 键数组 = 极点/滤波器索引；一维值数组 = 基础极点参数；二维值数组 = **极点随某参数（力度、键位）变化的自适应表** ⟹ **物理模型合成器的核心数据结构** ⟹ **【推测】** ⟹ 钢琴共振体/弦的谐振频率与 Q 值随音高与力度变化 ⟹ 用二维表做插值 ⟹ **与第八十七轮的量化/插值内核形成完整链路** ✓

**`FUN_1405a13b0`（0x2E B）** ⟹ `int64_t linearFind(std::vector<int32>* v, int32_t key)` ⟹ **O(n) 线性搜索，返回下标，未找到 −1** ⟹ **【推导】** ⟹ 键数组规模极小 ⟹ 无需二分。

### ★★★ tag 5 / 6 / 7 / 8 —— 数组容器

- **tag 5 = `vector<88 B>`** ⟹ `movabs rax, 0x2e8ba2e8ba2e8ba3`（÷88 逆元）+ `sar rdx, 4`；sub `0x143` ⟹ **tag 1**（`FUN_14059efb0(obj, elem)`）；sub `0x144` ⟹ **`elem + 0x08` ⟹ tag 4** ⟹ **与「88 B 描述 `+0x08`/`+0x10` 同一指针」完全吻合** ✓✓✓
- **tag 6 = `vector<float>`** ⟹ sub `≥0x1000` ⟹ `&v[idx]`；`0x11D` ⟹ 元素 0（需 `size != 0`）；`0x11E` ⟹ 元素 1（需 `size > 1`）；`0x11F` ⟹ 元素 2（需 `size > 2`）⟹ **【推测】** ⟹ `{min, default, max}` 三元组
- **tag 7 = `vector<int32>`** ⟹ `lea rax, [rdx + r8*4]` ⟹ **tag 2**
- **tag 8 = `vector<88 B>`** ⟹ `imul rax, r9, 0x58` ⟹ **tag 9**

### ★★★ tag 9 —— 12 B 三元结构（sub 283..290）

**前置校验** ⟹ `begin @ +0x08` / `end @ +0x10` / `(end−begin) & ~3 == 0x0C`（**必须恰为 12 B**）⟹ 否则 **断言行 3022**（`param_ref.cc`）。

**跳跃表 `0x1405EFAF4`（4 B × 8）**：

| 索引 | id | target | 地址表达式 | tag |
|---|---|---|---|---|
| 0 | **283** | `0x1405EF393` | `+0x00` | **2** |
| 1 | **284** | `0x1405EF3A2` | `+0x48` | **2** |
| 2 | **285** | `0x1405EF3B5` | 元素 0（`begin`）| **1** |
| 3 | **286** | `0x1405EF3C4` | 元素 1（`begin+4`）| **1** |
| 4 | **287** | `0x1405EF3D7` | 元素 2（`begin+8`）| **1** |
| 5 | **288** | `0x1405EF3EA` | `+0x20` | **1** |
| 6 | **289** | `0x1405EF3FD` | `+0x24` | **1** |
| 7 | **290** | `0x1405EF410` | `vector<32 B>` @ `obj+0x30`（`sar rax,5`）| **10** |

**★ ★ ★ tag 9 → tag 10 转移确证** ⟹ case[7] 消耗 `id[step+1] >= 0x1000` 作索引，`*step = step+1`，返回 tag 10。

### ★★★ tag 10 —— 32 B = 4 float + 4 int32（sub 291..298）

**跳跃表 `0x1405EFB14`（4 B × 8）** ⟹ 顺序非单调（`291..298` ⟹ `0,1,4,5,2,3,6,7`）：

| id | target | 偏移 | tag | | id | target | 偏移 | tag |
|---|---|---|---|---|---|---|---|---|
| **291** | `0x1405EF605` | `+0x00` | 1 | | **293** | `0x1405EF4D1` | `+0x10` | 2 |
| **292** | `0x1405EF498` | `+0x04` | 1 | | **294** | `0x1405EF4E4` | `+0x14` | 2 |
| **295** | `0x1405EF4AB` | `+0x08` | 1 | | **297** | `0x1405EF4F7` | `+0x18` | 2 |
| **296** | `0x1405EF4BE` | `+0x0C` | 1 | | **298** | `0x1405EF50A` | `+0x1C` | 2 |

**★ ★ ★ 【推导】** ⟹ **32 B = 4 float + 4 int32** ⟹ **正是 88 B 描述中 `+0x40`/`+0x48`/`+0x50` 三个 `vector<32 B>` 的元素类型** ✓✓✓

### ★★★ tag 11 / tag 12

**tag 11（sub 299 / 300）** ⟹ `{float a @ +0x00 (id 299); float b @ +0x04 (id 300)}` = **8 B**（`mov dword ptr [rdx+8], ebp` ⟹ ebp==1 ⟹ tag 1）。

**tag 12（sub 163..166 + 回退）**：

| id | target | 偏移 | tag |
|---|---|---|---|
| **163** | `0x1405ef648` | `+0x04` | 2 |
| **164** | `0x1405ef642` | `+0x08` | 2 |
| **165** | `0x1405ef611` | `+0x0C` | 2 |
| **166** | `0x1405ef593` | 容器路径（`FUN_1405efed0` + `FUN_1405e9c70`）| — |
| 其他 | `0x1405ef582` | `FUN_1405efed0` + `FUN_1405e9d00(obj, id)` | — |

**公共尾部（`0x1405ef5cf`）** ⟹ `desc16[+0x08]` 必须 == 记录[+0x00]（期望类型码）；`desc16[+0x0C]` = 索引 ⟹ `&[rdi+0x10][idx]` ⟹ **tag 1**。

**★ ★ ★ 重大纠正** ⟹ 第八十七轮记「16 B 描述符 `+0x0C` 未使用」。**作废** ⟹ **`+0x0C` = 索引**。

**40 B 记录布局** ⟹ `+0x00` int32 类型码（扫描键 / 期望类型码）/ `+0x04` i（163）/ `+0x08` i（164）/ `+0x0C` i（165）/ `+0x10`·`+0x18` `vector<float>` begin·end / `+0x20..+0x27` 未解析。**尺寸核对** ⟹ `4×4 + 2×8 + 8 = 40 B` ✓

### ★★★ `FUN_1405f2320` —— 12 项类型选择器表（遗留项已解决）

```asm
1405f2322  lea       r8, [rip + 0xf83317]          ; ⟶ 0x141575640（.data 节 RVA 0x1575640）
1405f2338  cmp       ecx, dword ptr [rdx + r8]      ; 表[k].id == id ?
1405f233e  add       rax, 2                          ; k += 2（每项 8 B）
1405f2342  cmp       rax, 0x18                       ; 24 ⟹ 12 项
1405f234b  mov       eax, dword ptr [rdx + r8 + 4]   ; 表[k].typecode
```

**表 @ `0x141575640`，12 项 × 8 B `{int32 id; int32 typecode}`**：

| 索引 | id | typecode | 索引 | id | typecode |
|---|---|---|---|---|---|
| 0 | **151** | **1** | 6 | **157** | **8** |
| 1 | **152** | **2** | 7 | **158** | **6** |
| 2 | **153** | **3** | 8 | **159** | **7** |
| 3 | **154** | **4** | 9 | **160** | **9** |
| 4 | **155** | **11** | 10 | **161** | **14** |
| 5 | **156** | **12** | 11 | **162** | **10** |

**★ 【推导】** ⟹ 缺失的类型码 5 与 13 ⟹ 5 是 `vector<88 B>`（无独立记录类型）/ 13 是错误哨兵 ⟹ **自洽**。未找到返回 0。

### ★★★ tag 12 扫描语义 —— 3 条 40 B 记录 @ `obj+0x1968`

```asm
1405ee93a  call      0x1405f2320                    ; r9d = 类型码
1405ee948  movzx     eax, word ptr [r12 + r13*2 + 2] ; id[step+1]
1405ee958  lea       ecx, [r13+2] / mov [r15], ecx  ; ★ *step = step + 2
1405ee965  cmp       ebp, 0x96 / jne 0x1405ee993    ; id == 150 特殊路径
; id 150：绝对索引（n < 3）⟹ obj + 0x1968 + 40·n
; ids 151..162：类型筛选
1405ee99b  lea       rax, [r10 + 0x1968]            ; p = obj + 0x1968
.loop:
1405ee9a2  cmp       dword ptr [rax], r9d           ; p->typecode == 期望类型码 ?
1405ee9a7  test      edx, edx / je 0x1405ee9d0       ; 剩余 n == 0 ⟹ 命中
1405ee9ab  dec       edx
1405ee9b3  add       rax, 0x28                      ; p += 40 B
1405ee9b7  cmp       rcx, 3 / jl .loop               ; 最多 3 条记录
```

**★ ★ ★ 两种寻址模式** ⟹ **id 150 绝对索引**（`record[n]`，n ∈ {0,1,2}）vs **ids 151..162 类型筛选**（第 n 个 `typecode == FUN_1405f2320(id)` 的记录）⟹ **【推导】** ⟹ 类型筛选比全局索引更稳定：新增/删除某类型记录不影响其他类型寻址 ⟹ **参数系统的向后兼容设计**。
**★ 布局连贯性** ⟹ `0x1968 + 3×0x28 = 0x19E0` ⟹ 记录数组止于 `0x19E0` ⟹ 下一字段 `+0x19E4`（id 252，int32）✓

### ★★★ `FUN_1405efed0` = 全局单例访问器

```asm
1405efed4  mov       rax, qword ptr [rip + 0xff123d] ; ⟶ 0x1415E1118（全局单例）
1405efedb  test      rax, rax / je 0x1405efee5
1405efee5  mov       edx, 0xd6a                      ; 断言行 3434
1405efeea  lea       rcx, [rip - 0x5877f9]           ; ⟶ 0x1400686F8 = ptq\eng\param_ref.cc
```

### ★★★ 红黑树双重索引（树 C / 树 B）

**MSVC `_Tree_node` 布局确证**：

| 偏移 | 字段 | 证据 |
|---|---|---|
| `+0x00` | `_Left` | `mov rax, [rax]` |
| `+0x08` | `_Parent` | `mov rax, [r9 + 8]` |
| `+0x10` | `_Right` | `add rax, 0x10` |
| `+0x18` | `_Color`（int32）| — |
| **`+0x19`** | **`_Isnil`（bool）** | `cmp byte ptr [rax + 0x19], 0` |
| **`+0x1C`** | **`_Key`（int32）** | `cmp dword ptr [rax + 0x1c], edx` |
| **`+0x20`** | **`_Val`（int32 下标）** | `movsxd rcx, dword ptr [r8 + 0x20]` |

**★ 查找算法** ⟹ `lower_bound` 语义：`node->_Key >= key` 时记录候选并走左子树，否则走右子树 ⟹ 最后校验 `key >= 候选._Key` 且候选非根 ⟹ **精确匹配**。

| 树 | 根地址 | 查找函数 | 键 | 用途 |
|---|---|---|---|---|
| **树 C** | `obj+0x3AA8` | `FUN_1405e9d00(obj, key)` | **单键**（id 直接）| 按参数 ID 查描述符 |
| **树 B** | `obj+0x3AB8` | `FUN_1405e9c70(obj, typecode, index)` | **`typecode × 1000 + index`** | 按（类型, 槽位）查描述符 |

**★ ★ ★ 复合键 = `typecode × 1000 + index`**（`imul r9d, edx, 0x3e8` + `add r9d, r8d`）⟹ `typecode ∈ [0, 2^31/1000]`，`index ∈ [0, 999]` ⟹ **每种类型最多 1000 个实例**。
**★ ★ ★ 【推导】** ⟹ 两棵树都返回 `obj+0x3A90` 处 `vector<16 B>` 的元素地址 ⟹ **即第八十七轮的「16 B 值位置描述符」** ⟹ **解耦「参数标识」与「参数存储位置」** ⟹ **【推测】** ⟹ 树 C 供 GUI/宿主自动化，树 B 供引擎内部。

### ★★★ 160 项参数名 / 描述字符串池（`0x140068780`–`0x140069080`）

**引擎 / 全局** ⟹ `Sample Rate`/`SRate`、`Internal Sample Rate`/`ISRate`、`Max Polyphony`/`Polyphon`、`Polyphony Cpu`/`PolyC`、`Multicore Rendering`/`MCRen`

**踏板** ⟹ `Pdl`、`SustP`、`SoftP`、`SostP`、`SSosP`（**【推测】** Second Sostenuto）、`HarmP`、`Lute Stop Pedal`/`LutStp`、`Thunder Pedal`/`Thunder`

**★ ★ ★ 击弦锤硬度三力度层** ⟹ `Hammer Hardness Piano`/`HardMin`、`Hammer Hardness Piano Fine`/`HarMinF`、`Hammer Hardness Mezzo`/`HardMed`、`Hammer Hardness Mezzo Fine`/`HarMedF`、`Hammer Hardness Forte`/`HardMax`、`Hammer Hardness Forte Fine`/`HarMaxF`、`Hammer Hardness`/`Hard.`、`HardBst`、`Hammer Hardness Fine`/`HarBstF`
**★ 【推导】** ⟹ **Piano / Mezzo / Forte 三层力度曲线** ⟹ 锤硬度随力度分层插值 ⟹ `Fine` 参数提供层内微调。

**★ ★ ★ 乐器族适用性标注** ⟹ `Mallet Hardness Piano` ⟹ `vibra;xylo;celeste`；`Plucking Brightness Piano` ⟹ `harp;guitar;harpsichord;sawtooth`；`Plucking Point` ⟹ `harp;guitar;harpsichord`
**★ 【推导】** ⟹ **三种激励模型**：锤击（hammer）/ 敲击（mallet）/ 拨弦（plucking）⟹ 同一 UI 抽象在不同乐器族下映射到不同物理量 ⟹ **统一界面 + 差异化物理实现**。

**弦 / 共鸣 / 拉伸** ⟹ `Stretch`、`Stretch Points`/`StchPt`、`Stretch tuning roughness`/`InhRou`（**Inharmonicity Roughness**）、`Length`/`Strings Length Fine`/`LengthF`、`SympaRes`/`Sympathetic Resonance Fine`/`SympaF`、`Duplex Scale`/`DuplexF`、`Aliquot Strings`
**★ 【推导】** ⟹ `Duplex Scale` / `Aliquot Strings` 是真实三角钢琴的弦列结构（高音区 trichord 中不击弦的共鸣弦）⟹ **物理模型的精细度追求**；`InhRou` ⟹ 弦刚度导致泛音偏离整数倍 ⟹ 拉伸调音（stretch tuning）⟹ **钢琴调律的核心物理**。

**同度 / 直接声 / 传导** ⟹ `Unison`/`Unis`、`Unison Fine`/`UnisF`、`UnisB`、`Unison Balance Fine`/`UnisBF`、`Direct Sound`/`DirSnd`、`Direct Sound Fine`/`DirSF`、`Cond`/`CondS`（传导）、`Virt`（虚拟）

**音色演化（Blooming）** ⟹ `Charact`/`Character Fine`/`CharacF`、`BloomE`/`Blooming Energy Fine`/`BloomEF`、`BloomI`/`Blooming Inertia Fine`/`BloomIF`
**★ 【推导】** ⟹ **Blooming = 泛音随时间「绽放」** ⟹ 用 **Energy + Inertia** 两参数描述 ⟹ **【推测】** ⟹ 一阶低通滤波器的两个系数 ⟹ **时变泛音包络**。

**噪声 / 击弦点** ⟹ `Hammer`/`Hammer Noise Fine`/`HammerF`、`Mallet Noise`、`Plucking Noise`、`HamT`/`Hammer Noise Tone`/`Hammer Tone Fine`/`HamTF`、`Mallet Tone`、`Plucking Noise Tone`、`StrikeP`/`Strike Point Fine`、`Plucking Point`、`Pinch Harmonic Point Fine`/`PinchHPF`

**拾音器 / Clavinet** ⟹ `PickS`/`Pickup Symmetry Fine`/`PickSF`、`PickD`/`Pickup Distance Fine`/`PickDF`、`ClvMicL`/`Guitar Low Pickup`、`Guitar High Pickup`、`Clavinet AB`/`ClavAB`、`Clavinet CD`/`ClavCD`、`Clavinet Brilliant`/`ClavBril`、`Clavinet Treble`/`ClavTreb`、`Clavinet Medium`/`ClavMed`、`Clavinet Soft`/`ClavSoft`、`SoftLv`
**★ 【推导】** ⟹ Clavinet 的 AB / CD 拾音器组合是真实 Hohner Clavinet 的两套配置。

**阻抗 / 衰减 / 其他** ⟹ `Imped`/`Impedance Fine`/`ImpedF`、`Impedance Cutoff`/`Impedance Cutoff Fine`/`CutF`、`Impedance Slope`/`Slope`、`QFact`/`Q Factor Fine`/`QFactF`、`Decay Cutoff`、`Decay Slope`、`Spectrum Profile`/`Profil`/`Prof`/`Profil Fine`/`ProfF`、`Volume`/`Volum`、`Volume Fine`/`VolumF`、`EffGain`、`StWidth`、`Diap`（Diapason）、`Rattle`、`BuffStp`（**【推测】** Buffer Step）、`Celes`、`Gliss`、`Mozart`、`RevSus`、`PBend`、`AfTouch`、`Bow`、`External Audio Mix`/`InMix`、`External Audio Tone`/`InTone`、`Quad`
**★ 【推导】** ⟹ `QFact`/`QFactF` = Q 因子 ⟹ 谐振器品质因数 ⟹ **与 `PoleAdata` 极点自适应数据直接对应** ⟹ **谐振器参数 = 极点（频率 + Q）** ✓

### 新增函数语义（10 个）

`FUN_1405a13b0`=`linearFind`（O(n) 线性查找）/ `FUN_14059efb0`=`values1D`（断言行 326）/ `FUN_14059f030`=`values2D`（断言行 335）/ `FUN_1405f2320`=`typecodeOf`（12 项表）/ `FUN_1405efed0`=`globalSingleton`（断言行 3434）/ `FUN_1405e9d00`=`treeLookupC`（树 C）/ `FUN_1405e9c70`=`treeLookupB`（树 B，复合键）/ `FUN_14110eb00`=`logMsg(tag, fmt, ...)` / `FUN_14110ca30`=`assertFail(file, line)` / `FUN_14022bff0`=越界 noreturn

### 新增常量与数据地址

`0x141575640`（12 × 8 B 类型选择器表）/ `0x1405EFAF4`（tag 9 跳跃表 4 B × 8）/ `0x1405EFB14`（tag 10 跳跃表 4 B × 8）/ `0x1968`（3 × 40 B 记录数组基址）/ `0x28`（40 B 记录步长）/ `0x3E8`（1000，复合键基数）/ `0x58`（88）/ `0xD0`（208，id 319）/ `0x70`（112，id 320）/ `0x1000`（**数组索引编码偏移**）/ `0x11B`·`0x123`·`0x12B`·`0xA3`（sub-id 基址 283/291/299/163）/ `0x11D`·`0x11E`·`0x11F`（tag 6 元素 0/1/2 选择器）/ `0x143`·`0x144`（tag 5 子字段）/ `0x2e8ba2e8ba2e8ba3`（÷88 逆元）/ `0x0D`（**错误哨兵 13**）/ `0x0E`（未解析 14）/ `0x14006A3F8`=`"bad id %d"` / `0x14006A404`=`"3GR5"` / `0x140064FE0`=`"ipdata_pole_adata.cc"`（**新模块**）

### 新增断言行号

**326**、**335**（`ipdata_pole_adata.cc`）、**2970**、**3022**（`param_ref.cc`）⟹ 累计 24 个：128、143、176、194、251、257、**326**、**335**、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、**2970**、**3022**、3434

### ★ 对旧结论的纠正（25 项）

① type 4 = double(50) → **映射表容器** ② 16 B 描述符 `+0x0C` 未使用 → **`+0x0C` = 索引** ③ 126 个未解析 case → **归零**（110 个 type 13 + 13 个 type 12 + 3 个 type 8/11/6）④ `id[1]=73/74` 归属未还原 → **tag 0 下的静默无效 id** ⑤ 「8 种存储类型码」+「导航标签」两套语义 → **单一枚举 0..14** ⑥ float 108 → **110** ⑦ `FUN_1405f2320`「12 类型码」→ **12 项 `{id,typecode}` 查找表 @ `0x141575640`** ⑧ `FUN_1405edb00` 四条分支未还原 → **全部解决** ⑨ 80 B 数组步长 `0x50` → **步长不固定，「参数组」≈80 B 含 float + type-4 映射表** ⑩ **新增** 类型码 13 = 错误哨兵（110 个 id）⑪ **新增** 类型码 9/10/11/12/14 语义 ⑫ **新增** tag 9 = 12 B 三元结构（断言行 3022）⑬ **新增** tag 10 = 32 B = 4 float + 4 int32 ⑭ **新增** tag 11 = 8 B = 2 float ⑮ **新增** tag 12 = 40 B 记录（3 条 @ `obj+0x1968`）⑯ **新增** 两种寻址模式（id 150 绝对索引 / ids 151..162 类型筛选）⑰ **新增** MSVC `_Tree_node` 红黑树布局确证 ⑱ **新增** 树 C（单键）/ 树 B（复合键 `typecode×1000+index`）双重索引 ⑲ **新增** `FUN_1405efed0` = 全局单例 `0x1415E1118` ⑳ **新增** `FUN_14110eb00` = `logMsg`（`"bad id %d"` / `"3GR5"`）㉑ **新增** `FUN_14110ca30` = `assertFail` ㉒ **新增** `ipdata_pole_adata.cc` 模块与 `PoleAdata` 布局 ㉓ **新增** sub-id ≥ 0x1000 = 数组索引编码 ㉔ **新增** 160 项参数名/描述字符串池 ㉕ **新增** 断言行号 326/335/2970/3022

### 反推设计意图【推导】

1. **ID 空间的静态命名空间隔离** ⟹ 每个容器标签的子 ID 占据互不重叠的专属区间，且在 tag 0 下故意路由到失败出口 ⟹ 编译期可静态检测跨上下文误用；运行期立即暴露 ⟹ 「用单一 `uint16` 承载多级语义」的低成本方案。
2. **`desc[+0x08]` 的单一枚举 vs 双重语义** ⟹ 同一数值在「作为输出」时是叶子存储类型或容器标签，在「作为输入」时决定下一级分派 ⟹ 枚举值本身编码了「角色」，无需额外字段 ⟹ 16 B 描述符的紧凑性达到极致。
3. **两种寻址模式并存** ⟹ 绝对索引用于「固定槽位」，类型筛选用于「可扩展槽位」⟹ 新增同类型槽位不破坏既有寻址 ⟹ **参数系统的向后兼容设计**。
4. **`typecode × 1000 + index` 复合键** ⟹ 把二元组压进单个 `int32` ⟹ 1000 的基数给了每种类型 1000 个槽位上限，同时保持键的单调可比性（红黑树要求全序）。
5. **两棵树并存** ⟹ 外部寻址（用户可见参数 ID）与内部寻址（类型 + 槽位）分离 ⟹ 解耦「参数标识」与「参数存储位置」⟹ 参数重编号不影响引擎内部。
6. **极点自适应数据的二维表** ⟹ 一维表存基础极点，二维表存「极点随某参数变化」的自适应表 ⟹ **【推测】** ⟹ 谐振频率与 Q 值随音高、力度变化 ⟹ 用二维表做线性插值 ⟹ **物理模型的核心数据结构**。
7. **线性查找而非二分** ⟹ 键数组规模极小（几十项）⟹ 线性扫描的分支预测与缓存局部性优于二分。
8. **三力度层锤硬度** ⟹ 锤硬度是力度的函数，分三层锚定 + 插值 ⟹ `Fine` 参数提供层内微调 ⟹ **在「参数数量」与「表达力」之间的折中**。
9. **乐器族适用性元数据** ⟹ 同一 UI 抽象在不同乐器族下映射到不同物理量 ⟹ **统一界面 + 差异化物理实现**。
10. **Blooming 的 Energy + Inertia 双参数** ⟹ 泛音随时间「绽放」用一阶动力学系统描述 ⟹ 两个参数恰好对应一阶低通滤波器的时间常数与增益 ⟹ **用最少参数刻画时变音色**。
11. **`Duplex Scale` / `Aliquot Strings`** ⟹ 高音区 trichord 中不击弦的共鸣弦 ⟹ **物理模型的精细度追求**。
12. **两种失败路径** ⟹ 「id 未定义」是编程错误（需诊断），「运行期条件不满足」是正常状态 ⟹ 区分二者避免日志噪声。
13. **40 B 记录的 `+0x00` 类型码既是扫描键又是期望类型码** ⟹ 同一字段承担两个角色 ⟹ 类型的「寻址」与「校验」双重保障。

### 仍未还原

`obj+0x1968` 处 3 条 40 B 记录的 `+0x20..+0x27` 8 B 语义；tag 5 sub 0x143 的 `FUN_14059efb0(obj, elemAddr)` 中 `elemAddr` 作下标的语义；类型码 14 的确切语义；`FUN_14022bff0` 的确切身份（**【推测】** ⟹ `std::_Xout_of_range`）；`FUN_1405e9c70` 的完整尾部；id 319 / 320 的基址 `r10` 与常量 `0xCFF3C` / `0x6FFA0` 来源；id 305 的 `rsi` 来源；`SSosP` / `BuffStp` 短标识展开；160 项之外是否还有更多参数名；`FUN_140841110` 完整实现；`FUN_140840b90` 的 `0x140840e0a` / `0x140840c49` 分支；mapper vtable 三个槽实现；`FUN_14141ec3c`；`FUN_14141eaa8`（`unixTicks`）；`FUN_1405f3570` 的 `0x1405f3774` / `0x1405f3786` 路径；槽 `+0x10..+0x2F` 8 个线程 ID 槽索引规则；`mask & 0x1F40` 的 6 个位语义；`FUN_14141e4cc` 调用方；169 个描述与 212 个有效 id 的对应关系；961 处间接 `call` 重新分类（须扣除 76 处 CFG 检查调用）；41 个 `r8` 未解析树节点

### 本轮工具产出

`E:/Pianoteq 9 analysis/ptqdis.py`（静态反汇编辅助：`python ptqdis.py <va> --count N` / `--table <va> <n> <size>` / `--dump <va> <nbytes>`，**只读，不执行目标二进制**）、`cases87.py`（322 case 批量提取）、`cases88.py`（分组/共享 target/子 ID 表）

## 第八十九轮（2026-04）

### 本轮核心进展

**`FUN_140840b90` 语义彻底修正**：第八十七轮定性为「区间线性映射器」，本轮定性为**音频参数抖动量化器（parameter dithering）**。

### ★★★ `FUN_140840b90` = 参数抖动量化器

签名 `FUN_140840b90(a /*xmm0*/, b /*xmm1*/, c /*xmm2 步长*/, flag1 /*r9b*/, flag2 /*[rsp+0xa0]*/)`（`0x140840B90`–`0x140840E56`，`0x140840B90`–`0x140840C77` + `0x140840C77`–`0x140840CD0` + `0x140840CD0`–`0x140840E56` 三段 `.pdata`）。

流程：
1. 三重保护（`a×b<0` / `a==0&&flag1` / `b==0&&flag2`）⟹ 返回 0.0（`0x140840E0A`）。
2. min/max 归一化（`0x140840BEB`）；`a <= c` ⟹ flag 镜像交换（`0x140840C02` `cmovbe`）。
3. 区间跨零 ⟹ **奇对称递归**（`0x140840C32` + `xorps xmm6(−0.0)`）。
4. 溢出保护 `max > c×1e18`（`0x140840C4C`）与过窄保护 `c > max−min`（`0x140840C69`）⟹ `0x140840DF0`。
5. `k = 1/c`；`lo_i = toInt64(max(b, k×min + (flag1 ? −1.5 : 1.5)))`；`hi_i = toInt64(max(1.0, k×max + (flag2 ? 1.5 : −1.5)))`。
6. **十进制幂次试探**（`0x140840D20`–`0x140840D66`）：`10^8` / `×10^4` / `×10^2` / `×10` 循环求最小 `p = 10^k >= hi_i`；`p > hi_i×10` ⟹ 异常 `0x140840E1C`。
7. `half = p>>1`；`cand` 反复减 `half` 至 `< half + lo_i`。
8. `idx = FUN_140840E60(cand, lo_i, hi_i, half, 5)`；返回 `(double)idx × c`。

### ★★★ `FUN_140840E60` = 拒绝采样 + 确定性折叠

`FUN_140840E60(cand /*r8*/, lo /*rcx→r10*/, hi /*rdx→rbx*/, half /*r9*/, iter /*[rsp+0x28]*/)`（`0x140840E60`–`0x140840ECB`）：`lo<=cand<=hi` ⟹ 接受；否则 `half /= iter`，`cand` 折叠进 `[lo, lo+half)`；`iter` 从 5 起，`iter==2` 时重置为 5；`half==0` ⟹ 退化接受。

### ★★★ `toInt64` 与 K5 = 2^63

`0x140840CC2` `movsd xmm0, [rip-0x81bcb2]` ⟶ **`0x140025018` = `0x43E0000000000000` = 2^63** ⟹ `double → uint64` 的 `[2^63, 2^64)` 无符号扩展 ⟹ **纯截断，无取整**（round-half-even 猜测作废）。尾部负数分支 `0x140840DC8` = `uint64 → double`（`((u>>1)|(u&1)) × 2.0`）。

### ★★★ ids 305 / 319 / 320 / 321 完全解析（二级指针结构）

| id | 计算 | tag |
|---|---|---|
| 305 | `obj->ptr + 0x1000`（`mov esi, 0x1000` + `add rax, rsi`）| 2 |
| 319 | `begin = [obj->ptr+0x228]`；`addr = begin + 0xC4 + 208·idx` | 1 |
| 320 | `begin = [obj->ptr+0x298]`；`addr = begin + 0x60 + 112·idx` | 1 |
| 321 | `obj->ptr + 0x268` | 1 |

三个乘法逆元全部验证：`0x4EC4EC4EC4EC4EC5`+`sar 6`=÷208；`0x4924924924924925`+`sar 5`=÷112；`0x2E8BA2E8BA2E8BA3`+`sar 4`=÷88。

### 本轮工具产出

`tools/ripfix.py`（**新增**：精确解析 RIP-relative 目标 + 所在节 + 字节回读）、`tools/xref_lea.py`（**新增**：全 `.text` 扫描 `lea r64,[rip+disp32]` 反查引用点）。

---

## 第九十轮（2026-04）

### 本轮核心进展

顺着 `FUN_140840b90` 的**调用方**反查，把 `com\eng\param_interpolators.cc`（`__FILE__` @ `0x14008C760`）整个插值器子系统挖穿。**五个 RTTI 类名确证**。

### ★★★ 五个插值器类名（RTTI COL ⟶ TypeDescriptor）

| COL | 类名 |
|---|---|
| `0x1401EB878` | `mdrt::UParamPowInterpolator` |
| `0x1401EB8F8` | `mdrt::UParamSignedPowInterpolator` |
| `0x1401EB978` | `mdrt::ParamLogInterpolator` |
| `0x1401EB9F8` | `mdrt::UParamPiecewiseLinearInterpolator` |
| `0x1401EBA78` | `mdrt::UParamDiscreteInterpolator` |

### ★★★ 虚表槽语义（五个虚表全部 6 槽）

`[+0x00]` = **clampMax**（getter）｜`[+0x08]` = **clampMin**（getter）｜`[+0x10]` = scalar deleting destructor｜`[+0x18]` = **自检**｜`[+0x20]` = 未还原｜`[+0x28]` = **map(float u) → float**

虚表地址：`0x14008C7B8`（Pow）/ `0x14008C850`（SignedPow）/ `0x14008C888`（Log）/ `0x14008C8C0`（PiecewiseLinear）/ `0x14008C8F8`（Discrete）。

**★ 对第八十九轮的纠正**：第八十九轮猜 `+0x00` = map、`+0x28` = clampMax ⟹ **作废**。

### ★★★ 五个 `map` 公式

| 类 | 地址 | 公式 |
|---|---|---|
| `UParamPowInterpolator` | `FUN_140841550` | `a==1` ⟹ `(hi−lo)·u+lo`；`u<0` ⟹ `lo+e·u`；`u≥0` ⟹ `powf(u, e·u)·(hi−lo−e) + lo + e·u` |
| `UParamSignedPowInterpolator` | `FUN_140841600` | `t=(u−0.5)·2`；`t<0` ⟹ `−sub.map(−t)`；`t≥0` ⟹ `sub.map(t)`（尾调用）|
| `ParamLogInterpolator` | `FUN_1408414E0` | `powf(hi/lo, min(logf(K)·f18, max(0,u)))·lo`（**几何/对数域插值**）|
| `UParamPiecewiseLinearInterpolator` | `FUN_140841540` | `FUN_14059FF60(this+0x60, u, 2)` ⟹ 断言 `sub[+0x48]==1`（行 194）⟹ `FUN_1405A0330` |
| `UParamDiscreteInterpolator` | `FUN_140841440` | `idx = (int)floor((n−1)·clamp(u,0,1) + 0.5)`；`vector<float>` @ `+0x10/+0x18` |

字段偏移：Pow `lo=+0x10 / mid=+0x14 / hi=+0x18 / a=+0x1C / e=+0x20 / flag=+0x08(1B)`；Log `lo=+0x10 / hi=+0x14 / scale=+0x18`；PiecewiseLinear `lo=+0xB0 / hi=+0xB4 / 数据子对象=+0x60`；Discrete `lo=+0x28 / hi=+0x2C / vector=+0x10,+0x18`；SignedPow `子对象=+0x10`。

### ★★★ `FUN_140840F50` = 三点自检 + 只报告一次

`map(0.0)` vs `f10`、`map(0.5)` vs `f14`、`map(1.0)` vs `f18`；归一化误差 `|e_i|/(f18−f10)` 阈值 **1e-7f / 1e-2f / 1e-6f**（`0x1400286F0` / `0x1400286F8` / `0x140016F98`）。失败 ⟹ 全局计数器 **`0x1415E67C0`**（`>= 1` ⟹ 静默跳过）⟹ `FUN_14110EB00("jfee", "Internal error, please report to support: \ne=%g a=%g (%g %g %g) (%g %g %g)", …)`。尾部断言（**行 169**）：`a < 1.0f ⟹ e == 0.0f`。

### ★★★ `FUN_140841120` = 量化 + 钳位 + 抖动 + 校验

`q = (floor(u/step + 0.5) − 0.5)·step`（**确证 §3.87.4.2 的半步偏移网格**）；`degenerate`（`|step|<1e-6` / `u<0` / `u>1`）⟹ `map(u)`；`lo1 = (q>1e-6f) ? map(q) : clampMin()`；`q2=q+step`；`hi1 = (0.999999>q2) ? map(q2) : clampMax()`；`same = (hi1 == clampMax())`；`d = FUN_140840B90((double)hi1, (double)lo1, 1e-6, 1, same)`；越界（容差 `1e-6`）⟹ 先 dump `"ouch U2V ! <lo> <hi>, v=<d> u=<u> cl=<flag>\n"` 到 `0x141601670` ⟹ 复核 ⟹ 仍越界 ⟹ **断言（行 74）**。

### ★★★ `flag1` / `flag2` = 端点饱和标志

`flag1` 恒为 1（`0x14084123B` `mov r9b, 1`）；`flag2 = (hi1 == clampMax())`。语义：端点已钳位到边界 ⟹ `±1.5` 偏移取外扩方向；`a==0 && flag1 ⟹ 返回 0`（避免零点附近抖动引入直流偏置）。**对第八十九轮的纠正**：`a = hi1`、`b = lo1`（量化网格上下点经 mapper 映射），非 `prev` / `result`。

### ★★★ 位模式 varargs 调用约定（两个独立调用点确证）

`FUN_140840B90` ⟶ `FUN_14110E9B0`（`0x140840E32` / `0x140840E4B`）与 `FUN_140840F50` ⟶ `FUN_14110EB00`（`0x14084109D` / `0x1408410A2`）都用 `movq r8/r9, xmm` ⟹ **浮点实参以 64 位位模式走整数寄存器**，栈上直接存 double ⟹ **违反 C 变参 ABI ⟹ 可排除 `va_list`** ⟹ 定长 `uint64_t` 形参 + 栈上 `double`。

### ★★★ 常量地址系统性纠正（`0x8000` 偏差）

| 第八十九轮记法 | **正确地址** | 值 |
|---|---|---|
| `0x14000C930` | **`0x14008C930`** | 1e18 |
| `0x14000C940` | **`0x14008C940`** | −1.5 |
| `0x14000C718` | **`0x14008C718`** | ASCII `"rvir_error: %g %g %g %d %d"`（非浮点常量池）|
| `0x14000C734` | **`0x14008C734`** | ASCII `"ncyb"`（非浮点常量池）|
| `0x14001E9B0` | **`0x14001EFB0`** | `−0.0`（符号掩码）|

**★ 教训** ⟹ 凡 RIP-relative 目标必须由 `tools/ripfix.py` 按 `next_ip + disp32` 计算并回读字节确证，**不得心算**。

### ★★ 本二进制无 `.rdata`（与首轮普查结论一致）

节表只有 `.text` / `.data` / `.pdata` / `.idata` / `.ctors` / `.fptable` / `.rsrc`。全部只读数据（浮点常量池 / ASCII 字符串 / 虚表 / RTTI）合并进 `.text`（VA `0x1000`–`0x157399C`）。**静态分析不得凭节名假设数据/代码归属。**

### 新增函数语义

`FUN_140841110` = thunk（`step=0.0f` ⟹ `degenerate` ⟹ `map(u)`，**纠正「整型量化」**）｜`FUN_140841100` = adjustor thunk（`this+=0x10` 后跳子对象槽 3）｜`FUN_140840AC0` = 带 10 步环绕的钳位器（`this[+0x08]` 标志控制环绕）｜`FUN_14143BBF0` = **软件 `floor(double)`**（`0x1415A4558 >= 2` ⟹ AVX2 路径 `0x141460C30`）｜`FUN_14144AA50` = 软件 `logf`（底数未确证）｜`FUN_14143C0A0` = 软件 `powf`｜`FUN_140229960` = **`ret 0`**（公共基类空默认虚函数，~2000 处虚表引用）｜`FUN_14022EE00` 字符串拼接｜`FUN_140268DE0` 追加 double｜`FUN_140244290` 追加整数。

### 新增常量

`0x14001ECD8`=0.5(double)｜`0x140016FB0`=1e-6(double)｜`0x14008C928`=0.999999(double)｜`0x14008C938`=`0x7149F2CA`≈1e30f｜`0x140016F98`=1e-6f｜`0x140016FC4`=0.5f｜`0x140016FDC`=1.0f｜`0x1400286F0`=1e-7f｜`0x1400286F8`=0.01f｜`0x1400185D0`=`0x7FFFFFFF×4`｜`0x1400185E0`=`0x80000000×2`｜`0x140025020`=−1.0(double)｜`0x1415A4558`=CPU 特性级别｜`0x141602E30`=数学快速路径开关｜**`0x1415E67C0`=自检只报告一次计数器**｜`0x141601670`=诊断串累加器｜`0x141601550` / `0x14025DA70` = `FUN_14110E9B0` 格式化目标 / 模板。

### 新增断言行号（累计 26 个）

**74**（`0x140841423`）、**169**（`0x1408410EC`），均 @ `com\eng\param_interpolators.cc`（`0x14008C760`）。
累计：74、128、143、169、176、194、251、257、326、335、341、346、355、430、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

### 新增字符串

`0x14008C718`=`"rvir_error: %g %g %g %d %d"`｜`0x14008C734`=`"ncyb"`｜`0x14008C73C`=`" cl="`｜`0x14008C744`=`" u="`｜`0x14008C748`=`", v="`｜`0x14008C750`=`"ouch U2V ! "`｜`0x14008C780`=`"_controlfp: "`｜`0x14008C790`=`"ouch V2U ! "`｜`0x14008C7A0`=`"fpu flags: "`｜`0x14008C7F0`=`"Internal error, please report to support: \ne=%g a=%g (%g %g %g) (%g %g %g)"`｜`0x14008C83C`=`"jfee"`｜`0x140015BDC`=`"\n"`｜`0x140015BE4`=`" "`｜`0x14008D69C`=`"{} {}"`。

### 对旧结论的纠正（12 项）

常量地址 ×3（`0x14000C930`/`0x14000C940`/`0x14000C718`+`0x14000C734`）｜`FUN_140841110` 定性｜虚表 `+0x00`/`+0x28` 槽语义 ×2｜`FUN_140840B90` 的 `a`/`b` 角色｜`flag1`/`flag2` 语义明确｜位模式传参升级为确证｜断言行号 24→26｜`FUN_14143BBF0` = floor 确证。

### 反推设计意图【推导】

1. 五种曲线（线性 / 幂 / 双极幂 / 对数几何 / 分段线性 / 离散档位）统一「UI 归一化参数 → 物理量」抽象 ⟹ **UI 与 DSP 解耦**。
2. `ParamLogInterpolator` 用 `lo·(hi/lo)^t` ⟹ 频率 / 增益 / Q 值等乘性量必须几何插值。
3. `UParamSignedPowInterpolator` 用组合 + 奇对称包装复用单极实现 ⟹ 避免虚表膨胀；`clampMin = −clampMax` 随之自然成立。
4. 全代码库统一用「软件 `floor` + `+0.5`」实现四舍五入 ⟹ 目标平台基线 SSE2（无 SSE4.1 `roundsd`）。
5. 自检三档阈值（`1e-7` / `1e-2` / `1e-6`）按「语义重要性」而非「数值精度」设定：端点严、中点松。
6. 「只报告一次」计数器 ⟹ 自检在实时音频线程运行 ⟹ 避免日志 I/O 造成 xrun。
7. 「先 dump 再断言」⟹ 诊断信息最大化 + 复核避免 `clampMin`/`clampMax` 瞬时旧值造成的误报。
8. 抖动端点饱和标志 ⟹ 保证边界值可被采样；`a==0 && flag1 ⟹ 0` 避免零点抖动引入直流偏置。
9. `UParamPiecewiseLinearInterpolator` 委托 `PoleAdata` ⟹ 极点自适应表与参数曲线共用分段线性求值代码。

### 仍未还原

`FUN_140841650`（V2U，740 B，含 `_controlfp` / `fpu flags` 诊断）｜`FUN_14144AA50` 对数底数｜`0x14008C938`（≈1e30f）量纲｜`FUN_1408414B0` 起（Discrete 索引取值）｜虚表槽 4（`+0x20`）五个实现｜虚表 E 槽 3 = `FUN_140840ED0`｜五个 `ClassHierarchyDescriptor`（`0x1401EB8A0` / `0x1401EB920` / `0x1401EB9A0` / `0x1401EBA20` / `0x1401EBAA0`）的基类与继承链｜`UParamPowInterpolator` 的 `+0x24` / `+0x28`｜`FUN_1405A0330`｜`FUN_140840AC0` / `FUN_140841120` / `FUN_140841110` 的调用方｜`"ncyb"` / `"jfee"` 含义｜`0x14025DA70` 字节内容｜以及第八十八 / 八十九轮全部遗留项（`obj+0x1968` 三条 40 B 记录的 `+0x20..+0x27`；tag 5 sub 0x143；类型码 14；`FUN_14022BFF0`；`FUN_1405E9C70` 尾部；`SSosP` / `BuffStp`；`FUN_14141EC3C`；`FUN_14141EAA8`；`FUN_1405F3570` 的 `0x1405F3774` / `0x1405F3786`；槽 `+0x10..+0x2F` 线程 ID 槽规则；`mask & 0x1F40`；`FUN_14141E4CC` 调用方；169 描述与 212 ID 对应；961 处间接调用重分类；41 个未解析 `r8` 树节点）。

### 本轮工具产出

`tools/ripfix.py`（精确 RIP-relative 解析 + 节归属 + 字节/ASCII 回读）、`tools/xref_lea.py`（全 `.text` `lea r64,[rip+disp32]` 反查）、`tools/sync_g.py`（主文档 §7.89/§7.90 ⟶ 附录 G §3.89/§3.90 幂等镜像同步）。**全部只读目标二进制，不执行。**

## 第九十一轮（2026-04）

### 本轮核心进展

解析五个派生类的 `ClassHierarchyDescriptor` ⟶ `_BaseClassDescriptor`，**拿到公共抽象基类 `mdrt::UParam01Interpolator`**；并由各派生类 scalar deleting destructor 的 `mov edx, <size>` + `call operator delete` **精确拿到六个类的对象大小**，还原完整字段布局。

### ★★★ 继承层次（RTTI 确证）

```
mdrt::UParam01Interpolator                    (抽象基类，16 B，5 纯虚 + 虚析构，COL 0x1401EB800，虚表 0x14008C6E8)
├── mdrt::UParamPowInterpolator               (40 B，COL 0x1401EB878，虚表 0x14008C7B8)
├── mdrt::UParamSignedPowInterpolator         (56 B，COL 0x1401EB8F8，虚表 0x14008C850)  ★ 组合 UParamPowInterpolator @ +0x10
├── mdrt::ParamLogInterpolator                (32 B，COL 0x1401EB978，虚表 0x14008C888)
├── mdrt::UParamPiecewiseLinearInterpolator   (184 B，COL 0x1401EB9F8，虚表 0x14008C8C0)
└── mdrt::UParamDiscreteInterpolator          (48 B，COL 0x1401EBA78，虚表 0x14008C8F8)
```

**基类虚表 6 槽**：`[+0x00]` `[+0x08]` `[+0x18]` `[+0x20]` `[+0x28]` = `FUN_1414218EC`（**`__purecall`**）｜`[+0x10]` = `FUN_140840210`（scalar deleting destructor）。
**基类 `_BaseClassDescriptor`** `0x1401EB850`：`numContainedBases = 0`，`pmd = (0, 0xFFFFFFFF, 0)`，`attributes = 0x40`。
**★ `UParam01` 命名** ⟹ **U**nsigned **Param**eter **[0,1]** ⟹ 确证输入域 `u ∈ [0,1]`。

### ★★★ 六个类的对象大小与字段布局

| 类 | 析构 | `mov edx` | 大小 |
|---|---|---|---|
| `UParam01Interpolator` | `FUN_140840210` | `0x10` | **16 B** |
| `UParamPowInterpolator` | `FUN_140840340` | `0x28` | **40 B** |
| `UParamSignedPowInterpolator` | `FUN_140840370` | `0x38` | **56 B** |
| `ParamLogInterpolator` | `FUN_140840290` | `0x20` | **32 B** |
| `UParamPiecewiseLinearInterpolator` | `FUN_1408402C0` | `0xB8` | **184 B** |
| `UParamDiscreteInterpolator` | `FUN_140840240` | `0x30` | **48 B** |

- **基类 16 B** = `{vptr(8), uint8 环绕标志(+0x08), 7 B 填充}` ⟹ **环绕标志属于基类** ⟹ 全部六个类共有。
- **Pow 40 B** = 基类 16 + `+0x10 lo / +0x14 mid / +0x18 hi / +0x1C a / +0x20 e`（5 float = 20 B）⟹ 36 → 40 ✓
- **SignedPow 56 B** = 基类 16 + 成员 `UParamPowInterpolator`（40 B）@ `+0x10` ⟹ 56 ✓
- **Log 32 B** = 基类 16 + `+0x10 lo / +0x14 hi / +0x18 scale`（12 B）⟹ 28 → 32 ✓
- **Discrete 48 B** = 基类 16 + `vector<float>` @ `+0x10/+0x18/+0x20`（24 B）+ `+0x28 clampMin / +0x2C clampMax`（8 B）✓
- **PiecewiseLinear 184 B** = 基类 16 + 成员 m0 `+0x10`(24) + m1 `+0x28`(24) + m2 `+0x40`(32) + **`CurveData` `+0x60`(80)** + `+0xB0 clampMin` + `+0xB4 clampMax` ⟹ `0xB8` ✓

### ★★★ `CurveData` 子结构（`UParamPiecewiseLinearInterpolator` @ `+0x60`，80 B）

```
+0x60  vector<float> v0      (24 B)
+0x78  vector<float> v1      (24 B)
+0x90  vector<float> v2      (24 B)
+0xA8  int32 mode            (4 B)  ★ 断言 == 1（行 194 @ ipdata_pole_adata.cc）
+0xAC  (填充 4 B)
```

求值链：`FUN_140841540`（`add rcx,0x60; mov r8d,2; jmp`）⟶ `FUN_14059FF60`（断言 `c[+0x48]==1`，否则 `assertFail(…, 194)`）⟶ `FUN_1405A0330(c, u, 0, 2)`（未完整还原）。
`FUN_1408402C0` 析构顺序 `+0x90 → +0x78 → +0x60 → +0x40 → +0x28 → +0x10`（逆序 ⟹ 声明顺序正序）。

### ★★★ `FUN_14144AA50` = 自然对数 `logf`（底数确证）

`0x140198E90` = **`0x3F317000` = 0.69314575f ≈ ln 2** ⟹ **自然对数**。多项式系数：`1/3`（`0x140198EC0`）、`1/12`（`0x140198E70`）、`1/80`（`0x140198E80`）、`0.5`（`0x140198ED0`）、`1.8759692`（`0x14019DA60`）；精度常数 `2^-15`（`0x140198EA0`）、`2^-7`（`0x1401A0450`）；`0x141602E30` 快速路径开关。
⟹ `K = 0x14008C938` = `0x7149F2CA` ≈ **1.0e30f** ⟹ `logf(K) ≈ 69.0776` ⟹ `tMax = 69.0776 × scale`；`scale >= 0.014477` ⟹ 钳位不生效 ⟹ `map(u) = lo·(hi/lo)^u`（标准几何插值）。

### ★★ `UParamDiscreteInterpolator::map` 尾部（完整）

`idx = (int32)floor((double)((n−1)·clamp(u,0,1)) + 0.5)`；`assert(0 <= idx && idx < n)`（**行 362**，`0x1408414C7`）后 `return begin[idx]`（`0x1408414BC`）。

### 新增函数语义

`FUN_140840210` / `340` / `370` / `290` / `2C0` / `240` = 六个类的 scalar deleting destructor｜`FUN_140229A90` = **`std::vector<float>` 析构**（元素 4 B；`>= 4096 B` ⟹ `_free` 慢路径）｜`FUN_1414218EC` = **`__purecall`**（`call [0x141660A68]` CFG 分派 + `FUN_14144B9A8` + `int3`）｜`FUN_141420404` = `operator delete(void*, size_t)`。

### 新增断言行号（累计 27 个）

**362**（`0x1408414C7` @ `com\eng\param_interpolators.cc`）。
累计：74、128、143、169、176、194、251、257、326、335、341、346、355、362、430、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

### 统计

**全镜像 `CompleteObjectLocator` 总数 = 3,500**（扫描 `.text` + `.data`，判据 `signature == 1 && pSelf == 自身 RVA && 0 < pTypeDescriptor < 0x2000000`）。插值器相关 6 个。

### 对旧结论的纠正（9 项）

1. **★ ★ 虚表 B 不含「第二基类虚表」** ⟹ `0x14008C880` 是**相邻虚表 C 的 COL**；`UParamSignedPowInterpolator` 单继承；`+0x10` 是成员（组合）；虚表 B 只有 6 槽（`0x14008C850`–`0x14008C878`）。
2. 「组合而非继承」⟹ 精确化为「单继承 `UParam01Interpolator`（16 B）**且**组合 `UParamPowInterpolator`（40 B）」。
3. `this[+0x08]` ⟹ 属于基类，非 `UParamPowInterpolator` 专有。
4. `FUN_14144AA50` 底数 ⟹ **自然对数**（ln 2）。
5. `0x14008C938` 量纲 ⟹ `logf(1e30f) ≈ 69.0776`；`scale >= 0.014477` ⟹ 钳位不生效。
6. `UParamDiscreteInterpolator::map` 索引取值 ⟹ 已解决（断言行 362 + `begin[idx]`）。
7. 基类名 / 继承链 ⟹ 已解决（`mdrt::UParam01Interpolator`）。
8. 断言行号 26 ⟹ 27。
9. 新增 ⟹ 六个类对象大小 + 完整字段布局 + `CurveData` + `FUN_140229A90` + `FUN_1414218EC` + 3,500 COL 统计。

### 反推设计意图【推导】

1. 抽象基类 5 个纯虚槽 ⟹ 编译期强制派生类提供完整实现。
2. `UParam01` 命名即文档（输入域 `[0,1]`）。
3. 环绕标志放基类 ⟹ 与曲线形状正交 ⟹ 任何曲线都可被 `FUN_140840AC0` 环绕钳位。
4. 组合优于继承（SignedPow）⟹ 复用全部幂曲线逻辑（含自检）而不引入虚表膨胀；`clampMin = −clampMax` 自然成立。
5. `CurveData` 的 `mode == 1` 断言 ⟹ 同一结构预留多种曲线模式。
6. `CurveData` 与 `PoleAdata` 同模块 ⟹ 极点自适应表与参数曲线共用求值代码。
7. `assert(0 <= idx < n)` 在 `map` 内部 ⟹ 离散档位插值器在音频线程高频调用 ⟹ 换取「档位表被意外修改」的即时发现。
8. **方法论** ⟹ MSVC sized deallocation（`operator delete(this, size)`）暴露对象尺寸 ⟹ 可精确还原内存布局。
9. `K = 1e30f` 哨兵 + `scale` 归一化 ⟹ 避免硬编码 `1.0` ⟹ 便于 `scale` 动态调整（调制 / 自动化）。
10. `logf` / `powf` / `floor` 全部软件实现 + `0x1415A4558` 运行时 CPU 分派 ⟹ 目标平台基线 SSE2。

### 仍未还原

`FUN_1405A0330`（分段线性求值核心）｜`UParamPiecewiseLinearInterpolator` 的 `+0x10` / `+0x28` / `+0x40` 成员语义（`+0x40` 末 8 B）｜`CurveData` 的 `+0x4C` 及之后｜`ParamLogInterpolator::scale` 默认值与来源｜虚表槽 4（`+0x20`）五个实现｜虚表 E 槽 3 = `FUN_140840ED0`｜`FUN_140229960`（`ret 0`）与基类纯虚的关系｜`FUN_140840AC0` / `FUN_140841120` / `FUN_140841110` 的调用方｜`FUN_140841650`（V2U，740 B）｜`"ncyb"` / `"jfee"` 含义｜`0x14025DA70` 字节内容｜`FUN_140229A90` 的 `>= 4096 B` 慢路径细节｜以及第八十八 / 八十九 / 九十轮全部遗留项。

### 本轮工具产出

复用 `tools/ripfix.py`、`tools/xref_lea.py`、`tools/sync_g.py`（已扩展支持 §7.91 ⟶ §3.91）。新增 RTTI 解析方法：`_BaseClassDescriptor`（28 B）⟶ `TypeDescriptor`；`ClassHierarchyDescriptor`（16 B）⟶ `pBaseClassArray`；全镜像 COL 扫描（`signature == 1 && pSelf == 自身 RVA`）。**全部只读目标二进制，不执行。**

## 第九十二轮（2026-04）

### 本轮核心进展

**★ ★ ★ 破译虚表槽 4（`+0x20`）= `inverseMap`（V2U，值域 → 归一化参数 `u ∈ [0,1]`）**，五个实现全部还原；其中 `UParamPowInterpolator::inverseMap` 是一个 **858 B 的牛顿-拉夫逊迭代器**。同时**纠正第九十一轮的一处布局错误**（`UParamPiecewiseLinearInterpolator` 内含**两个** `CurveData`，非「3 个 vector + 1 个 CurveData」）、**纠正 `.pdata` 方法论错误**（`RUNTIME_FUNCTION` ≠ 函数边界）。

### ★★★ 虚表槽 4 = `inverseMap`（V2U）

**槽位唯一性**（`tools/vtscan.py`）：五个实现各被**唯一一个**槽引用 ⟹ `FUN_140841A40` @ `0x14008C7D8`（虚表 A `+0x20`）｜`FUN_140841DA0` @ `0x14008C870`（虚表 B `+0x20`）｜`FUN_1408419F0` @ `0x14008C8A8`（虚表 C `+0x20`）｜`FUN_140841A30` @ `0x14008C8E0`（虚表 D `+0x20`）｜`FUN_140841940` @ `0x14008C918`（虚表 E `+0x20`）。

**三条独立证据**：
1. `FUN_140840ED0`（槽 3 自检）循环体 `u = call[vptr+0x20]` ⟶ `y = call[vptr+0x28]` ⟶ `assert(y == *p)`。
2. `FUN_140841650`（V2U 诊断）首行 `call [rax+0x20]` 取 `u`，失败打印 `"ouch V2U ! "`。
3. `FUN_14084125F`（U2V 诊断）首行 `call [rax+0x28]` 取 `v`，失败打印 `"ouch U2V ! "`。

**虚表槽语义最终版**：`+0x00` clampMax ｜ `+0x08` clampMin ｜ `+0x10` 析构 ｜ `+0x18` selfCheck ｜ **`+0x20` inverseMap（V2U）** ｜ `+0x28` map（U2V）。

### ★★★ `UParamPowInterpolator` 的 map / inverseMap

**`map`（`FUN_140841550`，161 B）** ⟹
```
a == 1.0f        ⟹ lo + (hi - lo)·u
u < 0.0f         ⟹ lo + e·u                      （不调 powf）
否则             ⟹ ((hi - lo) - e)·u^a + lo + e·u
```

**`inverseMap`（`FUN_140841A40`，858 B）六条路径** ⟹
| # | 条件 | 结果 |
|---|---|---|
| ① | `a == 1.0f` | `(v - lo)/range`（闭式）|
| ② | `v < lo` | `0.0f` |
| ③ | `v > hi` | `1.0f` |
| ④ | `e == 0.0f` | `powf((v-lo)/range, 1/a)`（闭式）|
| ⑤ | 一般 | **牛顿-拉夫逊迭代**（≤100 次）|
| ⑥ | 迭代后 | **往返校验** `\|map(u) - v\| ≤ hi·1e-6` |

**牛顿迭代细节** ⟹ `F(u) = lo + ((hi-lo)-e)·u^a + e·u`；`F'(u) = ((hi-lo)-e)·a·u^(a-1) + e`；
- 前提断言：`a > 1.0f`（行 197）、`!(hi < v)`（行 198）、`e > 0.0f`（行 199）⟹ **【推导】** 保证 `F` 严格单调且 `F' ≥ e > 0`。
- 初始猜测 `x₀ = powf((v-lo)/range, 1/a) + e`。
- 每次迭代后 `x = clamp(x + Δ, 0, 1)` ⟹ 定义域保护。
- **双阈值收敛** ⟹ `|Δ| < 1e-8` 立即退出；或**连续 4 次** `|Δ| < 1e-7` 退出；或 100 次上限。
- 迭代中检查 `_finite(x)`（行 207）与 `F'(x) > 0`（行 208）。
- 往返校验用**相对容差 `hi·1e-6`**（非 `range`）⟹ **【推导】** `lo ≈ hi` 时 `range` 趋零导致相对容差失效。
- 新断言行号：**186 / 197 / 198 / 199 / 207 / 208 / 218**。

**其余四个实现**：
- **SignedPow**（`FUN_140841DA0`，97 B）⟹ `v<0 ⟹ 0.5·(1 - m.inverseMap(-v))`；否则 `0.5·(m.inverseMap(v)+1)` ⟹ 与 `map`（`t=2u-1` 奇对称）**严格互逆**。
- **Log**（`FUN_1408419F0`，59 B）⟹ `logf(v/lo)·scale`；两个防呆特判：`v==0 ⟹ v=lo`（防 `logf(0)`）、`v==lo ⟹ return 0.0f`（防 `logf(1.0) = -0.0f`）。
- **PiecewiseLinear**（`FUN_140841A30`，15 B）⟹ `add rcx, 0x10; mov r8d, 2; jmp FUN_14059FF60` ⟹ **委托第二个 `CurveData`**。
- **Discrete**（`FUN_140841940`，170 B）⟹ **O(n) 线性最近邻扫描**（`cmovbe` 无分支）+ `return best/(n-1)` ⟹ **【推导】档位表不要求单调/有序**。

**★ ★ map / inverseMap 不严格互逆是设计使然** ⟹ Discrete 的 `map` 按**索引**均匀量化，`inverseMap` 按**值**最近邻 ⟹ 仅当档位均匀时互逆 ⟹ 自检只验「值往返」。

### ★★★ 对第九十一轮布局的纠正：两个 `CurveData`

`UParamPiecewiseLinearInterpolator`（184 B = `0xB8`）：
```
+0x00  vptr（虚表 D 0x14008C8C0）   +0x08  uint8 环绕标志（基类）
+0x10  CurveData inverse  (80 B)  ← FUN_140841A30（槽 4，V2U）
        +0x10 v0 | +0x28 v1（断点 x）| +0x40 v2（y 值表）
        +0x58 int32 mode（通道数）| +0x5C logX | +0x5D logY
+0x60  CurveData forward  (80 B)  ← FUN_140841540（槽 5，U2V）
        +0x60 v0 | +0x78 v1 | +0x90 v2 | +0xA8 mode | +0xAC logX | +0xAD logY
+0xB0  float clampMin      +0xB4  float clampMax
```
**校验** ⟹ `+0x10+0x50=+0x60` ✓ / `+0x60+0x50=+0xB0` ✓ / 总长 `0xB8` ✓
**析构顺序**（`FUN_1408402C0`）⟹ `+0x90 → +0x78 → +0x60 → +0x40 → +0x28 → +0x10` ⟹ **两个 `CurveData` 各自逆序**（forward 的 v2/v1/v0，再 inverse 的 v2/v1/v0）⟹ 正好 6 个 `vector<float>` ⟹ **这正是第九十一轮误判为「6 个独立成员」的原因**。

### ★★★ `CurveData` 结构（80 B）与求值算法

```
+0x00 vector<float> v0   (24 B)  ★ 求值路径完全未使用
+0x18 vector<float> v1   (24 B)  = 断点 x 坐标（n1 个，升序）
+0x30 vector<float> v2   (24 B)  = y 值表，按 v2[seg·mode + col] 展平（n1 × mode 个）
+0x48 int32  mode               = 通道数（列数）★ 由 FUN_1405A1100 锁定
+0x4C uint8  logX               = 横轴取对数
+0x4D uint8  logY               = 纵轴取对数（触发完全不同的求值路径）
```
**不变式** ⟹ `v1.size() == n1`；`v2.size() == n1·mode`；`v1` 为空时 `v2.size() == mode`。

**求值链** ⟹ `FUN_140841540`（`add rcx,0x60; mov r8d,2`）⟶ `FUN_14059FF60`（断言 `mode==1`，行 194；固定 `col=0`）⟶ `FUN_1405A0330`（473 B）。

**`FUN_1405A0330` 核心** ⟹ 断言 `mode4 != 4`（行 162）、`mode != -1`（行 163）、`col < mode`（行 165）、`v2.size()==mode`（行 166）⟶ 区间定位（线性扫描）⟶ 线性插值 `return (1-t)·y[seg·m+col] + t·y[(seg+1)·m+col]`，其中 `t = FUN_1405A1000(c, u, x[seg], x[seg+1])`。

**`mode4`（`r9`）四种越界策略** ⟹ `0` 零填充 ｜ **`2` 端点段外推（插值器默认）** ｜ `3` 端点钳位 ｜ `4` 未实现（断言）。

**`FUN_1405A1000`（253 B，段内参数 t）** ⟹ 断言 `logY == 0`（行 207）；
- 线性横轴 ⟹ `t = (u - x0)/(x1 - x0)`；`dx ≤ 1e-30` ⟹ `t = 1.0f`（退化保护）。
- **对数横轴** ⟹ `t = log(clamp(u)/clamp(x0)) / log(clamp(x1)/clamp(x0))`，钳位区间 **`[1e-10f, 1e10f]`**（跨 20 个数量级）⟹ **几何插值** `u = x0·(x1/x0)^t`。

**`FUN_1405A1210`（128 B）** ⟹ logY 段插值 ⟹ **几何插值（纵轴）** `y = y0·(y1/y0)^t` ⟹ **【推导】`CurveData` 支持四种组合：线性 / 半对数-x / 半对数-y / 双对数** ⟹ 即「对数坐标曲线编辑器」的标准模型。

**`FUN_1405A1100`（263 B，11 个调用点）** ⟹ 检查 `v2` 的**每一列在所有断点上取值是否恒定** ⟹ **【推导】这是「常数通道」优化判定**（可跳过插值）⟹ 同时**锁定 `mode` = 通道数**。

**批量求值族** ⟹ `FUN_1405A0730`（59 B，7 调用点）⟶ `FUN_1405A0770`（549 B，**41 调用点**，内部调 `FUN_1402834D0` = `vector::resize`）⟶ `FUN_1405A09A0`（761 B，logY 路径）。

**★ `FUN_14059FF60` 有 271 个调用点** ⟹ **分段线性曲线求值是引擎级基础设施**（`ipdata_pole_adata` 极点自适应 / `aup_user_ustems` 用户分轨 / 参数自动化）。

### ★★★ 自检与工厂

**`FUN_140840ED0`（125 B）= `UParamDiscreteInterpolator::selfCheck`** ⟹ 遍历整个档位表，验 `map(inverseMap(v)) == v`，失败断言 **行 378**。
- **★ 用精确相等（`ucomiss` + `jp`/`jne`）而非容差** ⟹ **【推导】** `inverseMap` 返回 `best/(n-1)`，`map` 的 `floor((n-1)·t + 0.5)` 必然还原 `best` ⟹ 数学上精确 ⟹ 用容差反而掩盖 bug。
- O(n²) 复杂度 ⟹ **【推导】** 只在构造时调用一次。

**`FUN_1408403A0`（231 B）= 离散插值器工厂** ⟹
1. `operator new(0x30)` ⟹ **独立确证对象大小 48 B**（与析构 `mov edx, 0x30` 一致）。
2. `flag08 = 0` ⟹ **离散插值器不可环绕**。
3. `vector<float>` 拷贝构造（`FUN_14024AF50`）@ `+0x10`。
4. **★ `clampMin` / `clampMax` = 整个档位表的 `min` / `max`** ⟹ **确证第九十一轮的推测**。
5. **★ 去虚拟化（devirtualization）** ⟹ `cmp rdx, FUN_140840ED0` / `jne` ⟹ MSVC `/O2` 优化。

**`FUN_140840F50`（430 B）= Pow 三点自检** ⟹ `0x1415E67C0` 只报告一次计数器；断言标签 **`"jfee"`**；格式串 `"Internal error, please report to support: \ne=%g a=%g (%g %g %g) (%g %g %g)"` ⟹ `e`、`a` + 两组三点采样。

### ★★★ 诊断函数族

| 函数 | 大小 | 日志格式 |
|---|---|---|
| `FUN_140841650`（V2U）| 740 B | `"_controlfp: %u\nouch V2U ! %g %g, v=%g u=%g cl=%d\nfpu flags: %s\n"` |
| `FUN_14084125F`（U2V）| 470 B | `"ouch U2V ! ..."` |
| `FUN_140840CD0`（rvir）| 390 B | `"rvir_error: %g %g %g %d %d"`（标签 `"ncyb"`）|

**★ `FUN_140841650` 逻辑** ⟹ `u = inverseMap(v)`；`v < clampMin` 或 `v > clampMax` 或 `u ∉ [0,1]` ⟹ 失败 ⟹ 吸附 `|u|<1e-8 ⟹ 0`、`|1-u|<1e-8 ⟹ 1` ⟹ 打印 `_controlfp` / `ouch V2U` / `fpu flags`。

**★ `FUN_140840CD0` 前半段 = 自定义 double → 十进制分解** ⟹ 用 `1e8`（`0x5F5E100`）/ `1e4`（`0x2710`）/ `1e2` 三级分档 + `×10` 循环 ⟹ **不依赖 CRT**。

### ★★★ 断言标签体系 —— `"ncyb"` / `"jfee"` 语义确证

| 函数 | 大小 | 签名 |
|---|---|---|
| `FUN_14110CA30` | 285 B | `assertFail(const char* file, int line)` ⟹ `std::string(file)` + `":%d"` |
| `FUN_14110E9B0` | 235 B | `assertReport(const char* tag, const char* fmt, ...)` ⟹ 栈帧 `0x2940`；模板 **`"{} {}"`** |
| `FUN_14110EB00` | 188 B | `assertReportDialog(const char* tag, const char* fmt, ...)` ⟹ 栈帧 `0x1058` + cookie |

**★ ★ `"ncyb"`（`0x14008C734`）与 `"jfee"`（`0x14008C83C`）是断言标签** ⟹ 它们是 `FUN_14110E9B0` / `FUN_14110EB00` 的**第一个参数**（各仅一处引用）⟹ 消息模板 `"{} {}"`（`0x14008D69C`）⟹ **【推导】使用 fmtlib** ⟹ 消息形如 `"ncyb rvir_error: 1.5 2.0 0.0 1 0"`。
**★ 两代格式化风格共存** ⟹ 旧代码 printf（`"%g %g %g %d %d"`）｜新代码 fmt（`"{} {}"`）⟹ **【推导】`param_interpolators.cc` 属较旧代码层，错误报告基础设施已迁移到 fmtlib**。

**★ 4 字符小写标签普查**（~170 个不同串）⟹ 分类：断言标签（~40，如 `ncyb`/`jfee`/`dknd`/`dssi`/`igvd`/`kjff`/`ueXX`）｜**`ueXX` 错误码族**（16 个，全部相邻于 `0x1414AC80C`–`0x1414ACCE4`，疑为 switch 分支表）｜乐器/音色 ID（`harp`×7、`xylo`×5、`tone`、`knee`）｜模块名（`rail`×7、`glss`、`gtks`×4、`boun`）｜C 关键字巧合（`char`/`bool`/`void`/`name`×32 等）。

**★ `0x14025DA70` 遗留项解决** ⟹ 是 **23 B 函数**（`push rbx; sub rsp,0x20; mov rbx,rcx; call 0x1402386B0; mov rax,rbx; add rsp,0x20; pop rbx; ret`）⟹ 作为**函数指针**注册到全局对象 `0x141601550` ⟹ 锁守卫 / 回调。

### ★★★ 方法论纠正：`.pdata` 的 `RUNTIME_FUNCTION` ≠ 函数边界

**★ 合并规则** ⟹ 相邻且首尾相接（`tbl[i].end == tbl[i+1].start`）的条目属同一逻辑函数 ⟹ **不能仅依赖 `flags & 4`（`UNW_FLAG_CHAININFO`）**。
**★ 原因** ⟹ 热/冷路径分离（hot/cold splitting）+ shrink-wrapping + `UNW_FLAG_CHAININFO`。
**★ 典型** ⟹ `FUN_1405A0330` = **9 个** `RUNTIME_FUNCTION`（86+79+83+128+25+36+18+18）；`FUN_140841A40` = **5 个**（73+178+517+18+72）。

**★ 修正 7 个函数大小** ⟹ `FUN_140840AC0` 31→**439 B**｜`FUN_140840ED0` 31→**125 B**｜`FUN_140841120` 130→**319 B**｜`FUN_140841550` 53→**161 B**｜`FUN_140841940` **170 B**｜`FUN_140841A40` **858 B**｜`FUN_1405A0330` **473 B**。
**★ 影响** ⟹ 第四十一轮「961 处间接调用重分类」「41 个未解析 `r8` 树节点」若依赖 `.pdata` 边界，**需重新核对**。

### ★★★ ICF 统计

| 地址 | 内容 | 被引用槽数 |
|---|---|---|
| **`0x140229960`** | `C2 00 00` = `ret 0` | **11,902**（全镜像最大 ICF 合并点，无 `.pdata` 条目）|
| `FUN_1414218EC` | `__purecall` | **449**（全镜像纯虚槽总数）|

**★ ★ 纠正第九十轮** ⟹ 引用数是 **11,902**（不是约 2000）；它属于 **ICF（`/OPT:ICF`）折叠产物**（多个签名不同但函数体相同的空虚函数合并到同一地址），与「某个基类的实现」无关；**无 `.pdata` 条目**（不修改栈、不调用函数 ⟹ 无需 unwind 信息 ⟹ 这正是 ICF 能合并它的原因）。
**★ 【推导】** ⟹ 11,902 个槽 ⟹ 数千个类有 1–3 个空虚函数 ⟹ 典型「大型 C++ 框架」特征；449 个纯虚槽 ⟹ 约 150–250 个抽象类。

### 新增函数语义

`FUN_1402834D0` = `vector<float>::resize`（上限 `0x3FFFFFFFFFFFFFFF`）｜`FUN_14024AF50` = `vector<float>` 拷贝构造｜`FUN_1414203C8` = `operator new`｜`FUN_1414208E0` = `__chkstk`｜**`FUN_14144B250` = `_finite(double)`**（`(|x| − 0x7FF0…) >> 63`）｜**`FUN_14144B290` = `signbit(float)`**｜**`FUN_14144C310` = `pow(double,double)`**（`0x141602E30 & 3 == 3` ⟹ 快速路径）｜**`FUN_14143C0A0` = `powf`**（3766 B）｜`FUN_14022EE00` / `FUN_140268DE0` / `FUN_140606B30` / `FUN_140244290` / `FUN_14022F5A0` = 日志流 `operator<<` 族｜`FUN_14144E8F0` = `_controlfp(0,0)`｜`FUN_141127260` / `FUN_141127A80` = FPU 状态 → 字符串｜`FUN_1403D40C0` / `FUN_141439820` = `vsnprintf`｜`FUN_1402386B0` = 全局对象操作（疑似加锁）｜`FUN_140269240` = 注册函数指针。

### 新增常量

`0x140028790` = **1.0e10f**（log-x 钳位上界）｜`0x1400286EC` = **1.000000013351432e-10f**（下界）｜`0x140063F10` = **1e-30**（f64）｜`0x140039640` = **1e-10**（f64）｜`0x14001EC30` = **1e-08**（f64）｜`0x14002CD38` = **1e-07**（f64）｜`0x140016DA0` = `0x7FFF…F ×2`（`fabs(double)` 掩码）｜`0x14008D69C` = **`"{} {}"`**（fmtlib）｜`0x14008D6A4` = `":%d"`｜`0x1415E67C0` = 只报告一次计数器｜`0x141601670` = 全局日志流对象｜`0x141601550` = 全局错误处理对象。

### 新增断言行号（17 条，累计 44 条）

`param_interpolators.cc` ⟹ **186 / 197 / 198 / 199 / 207 / 208 / 218 / 378**
`ipdata_pole_adata.cc` ⟹ **162 / 163 / 165 / 166 / 207 / 511 / 512 / 514 / 515**
累计 44：74、128、143、162、163、165、166、169、176、186、194、197、198、199、207(×2)、208、218、251、257、326、335、341、346、355、362、378、430、511、512、514、515、579、679、1048、1063、1488、1843、1868、1872、2465、2970、3022、3434。

### 对旧结论的纠正（18 项）

1. **★ ★ `UParamPiecewiseLinearInterpolator` 布局** ⟹ 两个 `CurveData`（非「3 vector + 1 CurveData」）。
2. `CurveData` 的 `+0x4C`/`+0x4D` ⟹ `logX` / `logY`。
3. 三个 `vector<float>` 语义 ⟹ `v1` 断点 x、`v2` y 值表、`v0` 未使用。
4. **★ ★ `mode` 语义** ⟹ 通道数（列数），非「曲线模式」。
5. `FUN_1405A0330` ⟹ 已完整还原（473 B）。
6. 槽 4 五个实现 ⟹ 已全部还原（= `inverseMap`）。
7. 虚表 E 槽 3 ⟹ 已还原（往返自检，行 378）。
8. **★ ★ `FUN_140229960`** ⟹ ICF 折叠产物（11,902 槽），非基类实现。
9. `FUN_140841650` ⟹ 已还原（V2U 诊断）。
10. `"ncyb"` / `"jfee"` ⟹ 断言标签。
11. `0x14025DA70` ⟹ 23 B 函数（锁守卫 / 回调）。
12. **★ ★ `clampMin`/`clampMax`** ⟹ 整个档位表的 min/max，非 `front()`/`back()`。
13. **★ ★ ★ `.pdata` 方法论** ⟹ `RUNTIME_FUNCTION` ≠ 函数边界。
14–16. `FUN_140841120` 130→319 B｜`FUN_140841550` 53→161 B｜`FUN_140840AC0` 31→439 B。
17. 「`FUN_14059FF60` 读 `[this+0xA8]` 超出成员」⟹ 消解（第二个 `CurveData` 的 `mode`）。
18. 断言行号 27 ⟹ 44。

### 反推设计意图【推导】

1. **双向插值是参数系统的核心需求** ⟹ 音频线程用 U2V（`map`），GUI / 自动化 / 预设加载用 V2U（`inverseMap`）。
2. **牛顿迭代的三重保险** ⟹ 数学前提断言（`a>1` / `e>0`）+ 定义域钳位 + 双阈值收敛 + 100 次上限 + 往返校验 ⟹ **教科书式的「生产环境跑数值迭代」防御设计**。
3. **两条闭式特解**（`a==1` / `e==0`）覆盖最常见配置 ⟹ 一般情形（幂 + 线性混合）无闭式逆 ⟹ 必须数值求逆。
4. **两个独立 `CurveData`** ⟹ 允许正向 / 反向使用**不同断点分辨率**（GUI 粗曲线 vs DSP 细曲线）。
5. **`logX` / `logY` 独立开关** ⟹ 四种组合 = 对数坐标曲线编辑器标准模型（频率响应 / 衰减 / 共鸣峰）。
6. **常数列校验（`FUN_1405A1100`）** ⟹ 优化判定（常数通道跳过插值）。
7. **`mode4` 四种越界策略** ⟹ 同一份曲线数据服务音频（钳位）/ GUI（零填充）/ 自动化（外推）三种消费者。
8. **离散插值器用精确相等自检** ⟹ 数学上必然精确 ⟹ 用容差反而掩盖 bug。
9. **断言标签 + fmtlib 模板 `"{} {}"`** ⟹ 「短标签 + 详细消息」⟹ 标签便于用户工单引用，消息便于开发者诊断。
10. **ICF 折叠出 11,902 个 `ret 0` 槽** ⟹ 大量「接口占位」虚函数 ⟹ 大型 C++ 框架特征。
11. **`.pdata` 多条目** ⟹ 编译器启用热/冷路径分离 + shrink-wrapping ⟹ 断言路径不占热路径指令缓存 ⟹ **【推测】`/O2 /GL /LTCG`**。
12. **诊断函数保留在发布版** ⟹ 触发即视为内部错误 ⟹ 保留完整 FPU 状态以便用户报告 ⟹ 与 `"Internal error, please report to support"` 一致。

### 仍未还原

虚表槽 4 的全镜像调用点枚举｜`FUN_140840AC0`（439 B）完整算法｜`FUN_140840C77`（89 B）｜`CurveData::v0`（24 B）语义｜`FUN_1405A0CA0` / `FUN_1405A0E30` / `FUN_1405A1290`｜`FUN_14059FF90` 的第二套曲线结构（`+0x20`/`+0x28`/`+0x30`/`+0x38`）｜**`ueXX` 错误码族**（16 个，`0x1414AC80C`–`0x1414ACCE4`）｜~40 个 4 字符小写标签逐一核验｜`FUN_140841120`（319 B）与 `FUN_14084125F`（470 B）参数传递链｜`ParamLogInterpolator::scale` 默认值｜`FUN_1405A1000` 第 5 个参数来源｜以及第八十八–九十一轮全部遗留项（含需按本轮方法论重做的「961 处间接调用重分类」）。

### 本轮工具产出

新增 `tools/fnsize.py`（`.pdata` 单条目定位）、`tools/modof.py`（合并 CHAIN + 提取 `__FILE__`）、`tools/vtscan.py`（虚表槽扫描）、`tools/xref_call.py`（call/jmp 交叉引用）；`tools/sync_g.py` 扩展支持 §7.92 ⟶ §3.92。**全部只读目标二进制，不执行。**

## 第九十三轮（2026-04）

### 本轮核心进展

**★ ★ ★ 发现目标镜像存在系统性篡改**：`.pdata` 节被裁剪（30,980 条），EXCEPTION 数据目录（34,442 条）才是权威；两者之间被插入 **3,462 个伪造 `RUNTIME_FUNCTION`**，覆盖 **6.05 MB 诱饵区**。同时完成断言体系完整普查（298 `__FILE__` / 96 标签 / 3,610 调用点）与 RTTI 架构地图（3,500 COL）。

### ★★★ 方法论再纠正：EXCEPTION 目录才是权威

| 指标 | EXCEPTION 目录 | `.pdata` 节 |
|---|---|---|
| 地址 | `0x140E4FE00`（RVA `0x00E4FE00`） | `0x141604000` |
| 条目数 | **34,442** | **30,980** |
| 覆盖字节 | 10,716,625 | 9,524,715 |
| begin 集合交集 | 30,980（= `.pdata` 全部） | — |
| 仅 EXCEPTION 有 | **3,462** | — |
| 仅 `.pdata` 有 | **0** | — |
| 逐条相同前缀 | **14,477 条**（条目 0…14476） | — |
| 分叉点 | 条目 **14477** | — |
| 最小 begin / 最大 end | `0x140225E70` / `0x1414B8F22` | 同左 |

**★ 镜像无 `.rdata`、无 `.xdata` 节** ⟹ unwind 数据与函数表都链接进 `.text`。
**★ `tools/fnsize.py` / `tools/modof.py` 已改用 EXCEPTION 数据目录。**

### ★★★ 3,462 个伪造 `RUNTIME_FUNCTION`

- begin 范围 `0x140841E10`–`0x140E4FC50`（跨度 **6,348,352 B = 6.05 MB**），覆盖 1,191,910 B
- 大小 min 45 / p25 49 / **median 49** / p75 49 / p95 49 / max 1,023,166
- **2,723 个恰为 49 B（78.7%）** ⟹ 不可能是真实函数
- **仅 34 个不同 unwind RVA**（`0x14152B598` ×875、`0x14152B37C` ×598、`0x141538070` ×400、`0x14152C728` ×203 …），全部 `ver=1`，多为 `flags=3`（EH+UH）⟹ **借用真实 unwind 记录填充**
- **相邻隐藏条目重叠 84 处**（间距 min = **−38**）⟹ 结构非法
- 与 `.pdata` 条目重叠 0 处

**★ 1 MB 巨型条目**（条目 14477）= `0x140841E10`–`0x14093BACE`（1,023,166 B），unwind `0x140E4FDE0`（ver 1，flags 1 = EHANDLER，SizeOfProlog 44，CountOfCodes 2）⟹ **ExceptionHandler RVA `0x8E3D46` ⟶ VA `0x1408E3D46`，落在巨型区间内部（自包含）**。该区间全 0 字节 31.5%，249 个 4 KB 页，平均熵 5.276，>7.2 的页 0。

### ★★★ 6.05 MB 诱饵区确证（`0x140841E10`–`0x140E4FC50`）

| 指标 | 诱饵区（6.05 MB） | 真实区间 `0x140225E70`–`0x140841E10`（6.41 MB） | 比值 |
|---|---|---|---|
| `int3` (0xCC) | **0.17%** | **3.75%** | **0.045** |
| `0x00` | 19.50% | 10.18% | 1.92 |
| `REX.W` (0x48) | **2.62%** | **8.76%** | **0.30** |
| `ret` (0xC3) | 18,885 | 26,525 | 0.71 |
| `call` (0xE8) | 16,294 | 146,100 | **0.11** |

- 平均熵 **6.460**（1,549 页；>7.2 的页 **50**；<3.0 的页 **21**）
- **ASCII 字符串引用 0 处**（决定性）
- 8 字节槽指向诱饵区仅 10 个
- 诱饵区 `call/jmp` 目标落在 `.pdata` 覆盖范围内：**0 个**

**跨区调用**：

| 方向 | 引用 | 不同目标 | 平均/目标 |
|---|---|---|---|
| 诱饵 → 诱饵 | 12,250 | 8,624 | 1.42 |
| **诱饵 → 真实** | **26,316** | **26,315** | **1.00004** |
| **真实 → 诱饵** | **317** | **317** | **1.00000** |
| 真实 → 真实 | 277,633 | — | — |

**★ Top 15 高频目标尾数模式可疑**：`0x1408CBDDF`×604、`0x140923ACE`×394、`0x14091FACE`×325、`0x14090FACE`×318、`0x140925ACE`×261、`0x14090DACE`×246、`0x140917ACE`×242、`0x140939ACE`×241、`0x140921ACE`×190、`0x1408C5DDF`×163、`0x140903825`×148、`0x140909ACE`×133、`0x14092BACE`×133、`0x140927ACE`×108、`0x1408CFDDF`×70 ⟹ **11 个以 `ACE` 结尾、3 个以 `DDF` 结尾** ⟹ 刻意构造。

**★ 诱饵区起点 `0x140841E10` 恰是 `param_interpolators.cc` 全部代码的结束位置**（`FUN_140841DA0` 止于 `0x140841E01`，下一 16 字节对齐边界）。

**【推导】** ⟹ 构造方式：6.05 MB 伪随机字节 + 零填充；注入 26,315 个一对一假 `call/jmp` 目标（污染调用图）；`.pdata` 中删除该区间全部条目（该区间 `.pdata` 条目数 = 0）；EXCEPTION 目录中插入 3,462 个伪造条目（复用 34 个真实 unwind，故意重叠 84 处）；真实代码中插入 317 个指向诱饵区的死引用。**对运行时无害**（PE 加载器只用 EXCEPTION 目录，条目格式合法；诱饵内容从不被执行）。

**【约束】** ⟹ 仅作 PE 结构取证，不对被注入代码做功能性分析，不生成补丁。

### ★★★ 断言体系完整普查

| 函数 | 签名 | 调用点 | 诱饵区内 |
|---|---|---|---|
| `FUN_14110CA30` | `assertFail(file, line)` | **3,045** | **0** |
| `FUN_14110E9B0` | `assertReport(tag, fmt, ...)` | **546** | **0** |
| `FUN_14110EB00` | `assertDialog(tag, fmt, ...)` | **19** | **0** |
| 合计 | | **3,610** | **0** |

- **298 个不同 `__FILE__`**（`ptq` 1,832 调用点 / `com` 1,213）
- **96 个断言标签**
- Top：`ptq\eng\aup_user_ustems.hh`×407、`ptq\eng\ngeo_torgentor.cc`×110、`com\plug\xui.cc`×89、`ptq\eng\manager.cc`×71、`com\bas\fsvector.hh`×70、`ptq\eng\maram.hh`×61、`com\eng\ipdata_pole_adata.cc`×59、`ptq\eng\frrbmmdpno.cc`×57、`ptq\eng\qaram.cc`×54、`ptq\eng\sbimpulse.cc`×49、`ptq\eng\param_ref.cc`×46、`ptq\eng\morph_instr.cc`×45、`com\bas\basic_allocator.cc`×45、`com\plug\ui_legend.hh`×40、`com\plug\curve_grid.hh`×40、`com\bas/msgpack_mini.hh`×36、**`com\eng\param_interpolators.cc`×21** …（完整清单见 `work/r93_asserttags.txt`）
- **★ 23 个混淆文件名**：`ngeo_torgentor.cc` `frrbmmdpno.cc` `qaram.cc` `sbimpulse.cc` `pmgrets_gernaer.cc` `sygeg_bottlegor.cc` `pstlots_ordder.cc` `schnkle_nucnk.cc` `qupl_jplg_fmtin.cc` `ffcvtnov.cc` `retlir.cc` `pcab_polynet.cc` `pvnino.cc` `usnp.cc` `pcfgsisten_fontig.cc` `prcopod_betimpent.cc` `mgmtela_fdlourg_sra.cc` `uipchli_cnetli_lchanger.cc` `smgrles_genrmer.cc` `marap_oo.hh` `sive_trover.hh` `adolic_iclenting.cc` `bxscs_ctox.hh` ⟹ **引擎核心（`ptq\eng\*`）被混淆，基础设施（`com\bas\*` / `com\dsp\*`）保持原样**
- **★ `.hh` 文件的 `__FILE__` 带约 30 个前导空格，`.cc` 文件无**（成因未解释）
- **★ 标签字符集**：多数「混合大小写+数字 4 字符」（`poDP` `rer8` `ORdV` `izeE` `28D3` `ksiE` `keSE` `92JD` `JZZE` `3JDO` `84YT` `jf84` `Uhd8` `ldMM` `IDKF` `IDKf` `umh8` `3GR5` `8yrT` `HOus` `k57i` `ueT4` `fue7` `OER8` `HFY3` `sBDC` `oz9e` `93dh` `SLFI` `SLFO` `ILFI` `2SDA` `SL8I` `03PW` `lf8d` `0deK` `l2JK` `MPS2` `ldI2` `763D` `dkiI` `m8d3` `28D4` `lIe0` `GScn`），少数全小写 4 字母（`ncyb` `jfee` `dknd` `dsuw` `dttk` `igvd` `igve` `igvn` `igvt` `iuje` `juhd` `kejf` `kjff` `kjhg` `kjld` `kuen` `lkdf` `nbdg` `nrvl` `uunf` `ukrh` `uneh` `gmmt` `mmgt` `mdmp` `badl` `yurc` `eftm` `ustr` `oups` `uene` …），3 个 5 字符（`uetid` `uebex` `iu90`），1 个纯数字（`1322`）
- **★ `1322` × 441 确证**：`0x140016CC0` = `"1322"`、`0x140016CA8` = `"corrupted %08x:%08x!!\n"`、`0x140016BF8` = `"com\plug\pcfgsisten_fontig.cc"`；首例 `0x140243A05`，第 3 参数常量 `0x27442ACD`，紧随 `assertFail` 行号 `0x123` = 291 ⟹ **宏展开的逐项数据校验**

### ★★★ `ueXX` 族 = 17 个 C++ `catch` 处理器

**★ 第九十二轮的「16 个 `switch` 分支标签表」结论被推翻。**

每个标签对应**一个独立 `RUNTIME_FUNCTION`，73 B**（`uexx` 33 B），地址严格等距 `0x50`，**无任何 call/jmp 引用**（只能经 SEH `CATCH` 记录到达）。

`FUN_1414AC7D0`（`ueia`，73 B）：`obj = *(void**)((char*)excInfo + 0x30)` → `type = FUN_141423070(obj)`（RTTI/typeid）→ `name = FUN_141153A60(type)`（`type_info::name()`）→ `what = obj->vptr[1]()`（**`std::exception::what()`，虚表槽 1**）→ `assertReport("ueia", "%s %s unhandled exception", name, what)` → `int3`。

`FUN_1414ACCD0`（`uexx`，33 B）：`assertReport("uexx", "unhandled exception")` → `int3`。

**字符串**：`0x14008F590` = `"%s %s unhandled exception"`、`0x14008F630` = `"unhandled exception"`；标签在只读数据区**等距 `0x58`** 排列。

**标签与地址**：`ueia` `0x1414AC813`｜`uele` `0x1414AC863`｜`uedo` `0x1414AC8B3`｜`ueor` `0x1414AC903`｜`uelg` `0x1414AC953`｜`uerg` `0x1414AC9A3`｜`ueov` `0x1414AC9F3`｜`uesy` `0x1414ACA43`｜`uert` `0x1414ACA93`｜`uetid` `0x1414ACAE3`｜`uebc` `0x1414ACB36`｜`uewk` `0x1414ACB86`｜`uefc` `0x1414ACBD6`｜`ueal` `0x1414ACC26`｜`uebex` `0x1414ACC76`｜`ueex` `0x1414ACCC6`｜`uexx` `0x1414ACCEB`。

**【确证】** ⟹ `ue` = **"unhandled exception"**（格式串直接支持）。**【推测】** ⟹ 后缀为异常类型缩写（`ov`=overflow、`tid`=thread id、`al`=alloc、`ex`=exception、`lg`=logic、`rg`=range、`rt`=runtime、`bc`=bad_cast…）⟹ **需逐个核验**。

### ★★ 逻辑函数边界再修正（3 处）

**★ 合并规则纠正** ⟹ **无条件按首尾相接合并**（`tbl[i].end == tbl[i+1].start`），不再检查 `flags & 4`。

| 函数 | 第九十二轮 | **本轮修正** | 构成 |
|---|---|---|---|
| `FUN_140840AC0` | 439 B | **918 B**（`0x140840AC0`–`0x140840E56`） | 439 + `FUN_140840C77` 89 + `FUN_140840CD0` 390 |
| `FUN_140841120` | 319 B | **789 B**（`0x140841120`–`0x140841435`） | 319 + `FUN_14084125F` 470 |
| `FUN_1405A1210` | 128 B | **343 B**（`0x1405A1210`–`0x1405A1367`） | 128 + `FUN_1405A1290` 215 |

**★ `FUN_140840C77` / `FUN_140840CD0` / `FUN_14084125F` / `FUN_1405A1290` 是同一逻辑函数的冷路径段，非独立函数。**

其余全部一致：`FUN_140840ED0` 125 B ✓｜`FUN_140840F50` 430 B ✓｜`FUN_140841440` 153 B ✓｜`FUN_1408414E0` 93 B ✓｜`FUN_140841550` 161 B ✓｜`FUN_140841600` 73 B ✓｜`FUN_140841650` 740 B ✓｜`FUN_140841940` 不在表内 ✓｜`FUN_1408419F0` 59 B ✓｜`FUN_140841A40` 858 B ✓｜`FUN_140841DA0` 97 B ✓｜`FUN_1408403A0` 231 B ✓｜`FUN_140840E60` 107 B ✓｜`FUN_1405A0330` 473 B ✓｜`FUN_1405A0510` 543 B ✓｜`FUN_1405A1000` 253 B ✓｜`FUN_1405A1100` 263 B ✓｜`FUN_1405A0770` 549 B ✓｜`FUN_1405A09A0` 761 B ✓｜`FUN_1405A0730` 59 B ✓｜`FUN_1405A0CA0` 398 B ✓｜`FUN_1405A0E30` 458 B ✓｜`FUN_14059FF60` 43 B ✓。

**全镜像逻辑函数统计（排除诱饵区）**：真实 `RUNTIME_FUNCTION` **30,980** 条 ⟹ 逻辑函数 **21,372** 个｜大小 min 1 / p25 77 / **median 181** / p75 451 / p95 1,571 / max **43,743**｜覆盖 9,524,715 B（9.08 MB）｜平均 1.45 条目/函数｜真实代码 **66 段连续区间**（最大 `0x14113D370`–`0x1414919BF` = 3.33 MB）。**诱饵区在 66 段中完全不出现。**

### ★★ 全镜像统计复核（诱饵区污染 = 0）

| 统计项 | 全镜像 | 诱饵区内 | 真实值 |
|---|---|---|---|
| `ret 0` 槽（ICF `0x140229960`） | 11,902 | **0** | **11,902** ✓ |
| `__purecall` 槽（`0x1414218EC`） | 449 | **0** | **449** ✓ |
| `assertFail` / `assertReport` / `assertDialog` | 3,045 / 546 / 19 | **0** | 同左 ✓ |
| **RTTI `CompleteObjectLocator`** | **3,500** | **0** | **3,500** ✓ |

**★ 故第一至九十二轮的全部全镜像统计未受诱饵区污染。**

**★ 扫描判据纠正** ⟹ RTTI COL 的 `pSelf` 是 **RVA**（非节内偏移）；正确判据 `signature == 1 && pSelf == (节 RVA + 条目偏移) && 0 < pTypeDescriptor < 0x2000000 && 0 < pClassDescriptor < 0x2000000` ⟹ 重扫得 **3,500**（与第九十一轮记录一致）。

### ★★ RTTI 架构地图（3,500 个 COL）

- 类型：`.?AV`（类）2,835（81.0%）｜`.?AU`（结构体）665（19.0%）｜`.?AW4`（枚举）0｜模板类 39（1.1%）
- 命名空间：**`mdrt` 1,690** ｜ `juce` 392 ｜ 全局 58 ｜ `std` 23 ｜ `MdrtLookAndFeel@mdrt` 29 ｜ `ShaderPrograms@OpenGLRendering@juce` 16 ｜ `detail@juce` 13 ｜ `TextEditor@juce` 12 ｜ `MidiPanel@mdrt` 12 ｜ `TreeView@juce` 11 ｜ `BigPianoKeyboardComponent@mdrt` 10 ｜ `MorphingComponent@mdrt` 8 ｜ `AgingSection@mdrt` 8 ｜ `ImpedanceComponent@mdrt` 8 ｜ `XUIParamEqualizer@mdrt` 8 ｜ `detail@nlohmann` 6 …
- **第三方依赖**：JUCE（392 类）｜nlohmann JSON｜sigslot（`HasSlots@sigslot` / `ConnectionBase@sigslot`）｜MSVC STL
- **音频后端**：WASAPI（`WasapiClasses@juce`）｜Win32 MIDI（`Win32MidiService@juce`）
- **引擎/DSP/参数类**：`FactoryParam`、`LayeredMultiParam`、`LayeredMultiRParam`、`AudioProcessorParameterWithID`、**`MTConvolver`**、`RoomReverb`、`HarpReverb`、`CelesteFilter`、`FreezeFilter`、`ClavinetEqualizer`、`EqualizerGraph`、`DelayEffect`、**`StupidDelayLine_Rt`**、**`AbstractVoice`**、**`SqueakVoice`**、**`TicTocVoice`**、`NoteGenerator`、`NotesProfiles`、**`HammerBounce`**、`HarpAndPedals`、`PedalThumpNoise`、`SustainPedalStuff`、`DamperWooshSynth`、`SampleFBSynth`、`SampleLoaderBase` / `SampleLoaderFromFile` / `SampleLoaderMorphed`、**`PlugEngine`**、**`?$RtUpdatableArray`**、`CurveEditor`、`CouplingViewCurve`
- **★ `?A0x%08x` 哈希命名（13 个）** ⟹ **纠正**：是 **MSVC 对匿名命名空间 / 函数局部类的标准 mangling**（`_ExceptionPtr_normal@?A0x6e02efe5` 佐证），**不是反逆向混淆**；`PopupMenuQuickSearch` 同时出现在 `?A0x4589a43f` 与 `?A0x7c2d3117` 下 ⟹ 两个编译单元的匿名命名空间

### 对旧结论的纠正（13 项）

1. **★ ★ ★ `.pdata` 节是函数边界权威来源** ⟹ **纠正**：`.pdata` 被裁剪（30,980），**EXCEPTION 目录（34,442）才是权威**。
2. **★ ★ 逻辑函数边界 = 按 `flags & 4` 合并** ⟹ **纠正**：**无条件按首尾相接合并**。
3. `FUN_140840AC0` 439 B ⟹ **918 B**。
4. `FUN_140841120` 319 B ⟹ **789 B**。
5. `FUN_1405A1210` 128 B ⟹ **343 B**。
6. **★ ★ `FUN_140840C77` / `FUN_140840CD0` / `FUN_14084125F` / `FUN_1405A1290` 是独立函数** ⟹ **纠正**：冷路径段。
7. **★ ★ ★ `ueXX` = 16 个 `switch` 分支标签表** ⟹ **纠正**：**17 个独立 C++ `catch` 处理器**。
8. `FUN_140840AC0` 9 个调用点 ⟹ **待复核**（`FUN_140840C77` / `FUN_140840CD0` 已并入）。
9. RTTI COL 判据 `pSelf == 节内偏移` ⟹ **纠正**：`pSelf` 是 RVA。
10. **★ ★ `?A0x%08x` 疑似反逆向混淆** ⟹ **纠正**：MSVC 标准 mangling。
11. 961 处间接调用重分类 ⟹ **方法更新**：须排除诱饵区 3,462 个伪造条目 + 识别 317 个死引用。
12. 全镜像统计可直接采信 ⟹ **澄清**：已逐项复核，污染均为 0。
13. 第九十一 / 九十二轮功能结论 ⟹ **✓ 全部有效**（涉及地址不落入诱饵区）。

### 反推设计意图【推导】

**关于篡改**：
1. 诱饵区占 `.text` 的 **28.4%** ⟹ 构造者愿付 6 MB 体积代价 ⟹ **首要目标是阻断自动化静态分析**。
2. `.pdata` 裁剪 + EXCEPTION 填充的双轨设计 ⟹ 需精确理解「PE 加载器只用 EXCEPTION 目录」⟹ 构造者具备 PE 格式与 Windows 异常分发机制的深入知识。
3. 伪造条目复用 34 个真实 `UNWIND_INFO`、大小集中 49 B、`ver`/flags 合法 ⟹ 目的是**通过反编译器的格式校验**，让假条目被当作真函数处理。
4. **故意制造 84 处重叠** ⟹ 说明这些条目**不需要功能性正确**，只需在批量扫描时被计入统计。
5. 26,315 个一对一 `call/jmp` 目标（入度全为 1）⟹ 对「入度 = 0 ⟹ 死代码」「高入度 ⟹ 重要函数」的启发式是**定向污染**。
6. 高频目标尾数统一 `ACE` / `DDF` ⟹ **违背随机性预期**，可能是生成器种子/低位字节泄漏。
7. 诱饵区紧接 `param_interpolators.cc` 之后 ⟹ 位置经过选择（让代码区总长显得更大 / 边界更难察觉）。
8. 317 个真实→诱饵死引用 ⟹ 制造「诱饵区被引擎调用」的假象（否则是孤立的 6 MB 岛屿）。

**关于断言体系**：
9. 3,610 个断言调用点保留在发布版（约 150 KB 机器码 / 22 MB `.text`）⟹ **内部质量优先于体积**。
10. 三级断言（`assertFail` 3,045 / `assertReport` 546 / `assertDialog` 19）⟹ 开发期断言 / 运行期错误报告 / 需用户交互的致命错误。
11. 546 个调用点用 96 个标签（平均 5.7 次/标签）⟹ **一个标签 = 一类可上报的问题** ⟹ 工单只需标签即可定位。
12. `1322` × 441 ⟹ **同一逻辑单元的批量宏展开**（字体表逐项校验）。
13. 298 `__FILE__` / 3,045 `assertFail` ⟹ 平均每文件 10.2 个断言 ⟹ **高断言密度代码库**；`aup_user_ustems.hh` 达 407 处（推测为用户分轨核心结构，含大量 `inline` 访问器）。
14. **混淆的选择性**（引擎核心混淆、基础设施原样）⟹ 保护对象是**引擎实现** ⟹ **【推测】**这是**分发方**而非原作者所为。
15. `.hh` 的 `__FILE__` 前导空格 ⟹ 断言宏对头文件路径做定宽填充（未验证）。

**关于未处理异常**：
16. 17 个独立 `catch` 处理器 ⟹ 分场景兜底报告 ⟹ 「即使崩溃也要留下可诊断指纹」。
17. `"%s %s unhandled exception"` 同时输出 **RTTI 类型名** + **`what()` 消息** ⟹ `std::exception` 体系下信息量最大的报告形式。
18. `uexx`（33 B）作为无类型信息兜底 ⟹ 异常非 `std::exception` 派生时的**防御性设计**。

**关于函数表**：
19. 逻辑函数 median 181 B / p95 1,571 B / 21,372 个 / 9.08 MB ⟹ 代码库规模基线。
20. 30,980 条目 / 21,372 函数 = 1.45 ⟹ 约 45% 的函数被拆分（热/冷分离 + shrink-wrapping）。
21. 最大逻辑函数 43,743 B（42.7 KB）⟹ 超大函数，疑为状态机 / 解释器 / 自动生成代码（未定位）。

### 仍未还原

诱饵区生成算法与运行时行为（**依项目约定不做功能性分析**）｜317 个「真实→诱饵」引用的具体上下文｜`?A0x%08x` 哈希生成规则｜17 个 `ueXX` 后缀的确切含义与所属 `try` 块（需解析 `.xdata` 的 `CATCH` 记录 / `_C_specific_handler` 表）｜`.hh` 文件 `__FILE__` 前导空格成因｜`1322` 族 441 个调用点的完整参数分布（第 3 参数是否处处为 `0x27442ACD`）｜23 个混淆文件名与真实模块职责的对应｜最大逻辑函数（43,743 B）定位｜`.ctors`（8 B）/ `.fptable`（`0x100` B）节内容｜虚表槽 4（`inverseMap`）全镜像调用点枚举（**需排除诱饵区**）｜`FUN_140840AC0`（918 B）完整算法｜`CurveData::v0`（24 B）语义｜`FUN_1405A0CA0` / `FUN_1405A0E30`｜`FUN_14059FF90` 第二套曲线结构（`+0x20`/`+0x28`/`+0x30`/`+0x38`，22 调用点）｜`ParamLogInterpolator::scale` 默认值｜`FUN_1405A1000` 第 5 个参数来源｜以及第八十八–九十一轮全部遗留项（`obj+0x1968` 三条 40 B 记录的 `+0x20..+0x27`；tag 5 sub `0x143`；类型码 14；`FUN_14022BFF0`；`FUN_1405E9C70` 尾部；`SSosP` / `BuffStp`；`FUN_14141EC3C`；`FUN_14141EAA8`；`FUN_1405F3570` 的 `0x1405F3774` / `0x1405F3786`；槽 `+0x10..+0x2F` 线程 ID 槽规则；`mask & 0x1F40`；`FUN_14141E4CC` 调用方；169 描述与 212 ID 对应；961 处间接调用重分类**需按本轮方法论重做**；41 个未解析 `r8` 树节点）。

### 本轮工具产出

新增 `tools/asserttags.py`（枚举 3 个断言函数全部调用点 + 回溯 `lea rcx, [rip+disp32]` 提取 `__FILE__` / 标签）、`tools/hidden.py`（枚举 `.pdata` 中被删除、仅存于 EXCEPTION 目录的 `RUNTIME_FUNCTION`）；**修正** `tools/fnsize.py` / `tools/modof.py` 改用 EXCEPTION 数据目录；`tools/sync_g.py` 扩展支持 §7.93 ⟶ §3.93。**全部只读目标二进制，不执行。**

## 第九十四轮（2026-04）

### 本轮核心进展

**★ ★ ★ 方法论根本纠正** ⟹ `RUNTIME_FUNCTION` 第三字段是 **unwind info 的 RVA**（DWORD 对齐，低 2 位恒 0），**不含 flags**。第九十二轮的「`flags & 4`」与第九十三轮的「无条件首尾相接」**均被推翻**。正确规则：按 `UNWIND_INFO` 首字节高 5 位的 **`UNW_FLAG_CHAININFO`（`0x4`）** 沿 `CHAININFO` 链回溯。

在此基础上完整还原了参数系统的三个量化函数，**参数管线由此闭环**。

### ★★★ `RUNTIME_FUNCTION` / `UNWIND_INFO` 结构

```c
typedef struct _RUNTIME_FUNCTION {
    DWORD BeginAddress; DWORD EndAddress;
    DWORD UnwindInfoAddress;   // ★ 纯 RVA，无 flags（低 2 位恒 0）
} RUNTIME_FUNCTION;

typedef struct _UNWIND_INFO {
    union { struct { UBYTE Version : 3; UBYTE Flags : 5; }; UBYTE VersionAndFlags; };
    UBYTE SizeOfProlog; UBYTE CountOfCodes; UBYTE FrameRegisterAndOffset;
    UNWIND_CODE UnwindCode[];
    // 4 字节对齐后：flags&3 ⟹ handler RVA；flags&4 ⟹ CHAININFO{ Begin, End, UnwindInfo }
} UNWIND_INFO;
```

**Flags**：`NHANDLER=0x0`｜`EHANDLER=0x1`｜`UHANDLER=0x2`｜**`CHAININFO=0x4`**

**EXCEPTION 目录（34,442 条）flags 分布**：`0x0` 16,666｜`0x1` 20｜`0x2` 4,937｜`0x3` 6,611｜**`0x4` CHAININFO 6,208**

**★ `UNWIND_INFO` 解析失败 0 条；`CHAININFO` 映射成功 6,208 / 6,208（100%）** ⟹ 每个 `CHAININFO` 都精确指向一个 `begin`/`end` 完全匹配的已有条目 ⟹ **规则自洽性的强自检**。

### ★★★ 权威逻辑函数统计

| 区域 | 逻辑函数数 | 覆盖 | min / p25 / median / p75 / p95 / max |
|---|---|---|---|
| **真实区间** | **24,772** | 9,524,715 B（9.08 MB） | 1 / 66 / **159** / 380 / 1,332 / **43,743** |
| 诱饵区 | 3,462 | 1,191,910 B（1.14 MB） | 45 / 49 / **49** / 49 / 49 / 1,023,166 |

**真实区间成员条目数**：1 条 ×22,836（**92.2%**）｜2 条 ×9｜3 条 ×1,056｜4 条 ×170｜5 条 ×351｜6 条 ×124｜7 条 ×111｜8 条 ×77｜9 条 ×20｜10 条 ×10｜11 条 ×2｜12 条 ×2｜**15 条 ×4**

**★ 诱饵区 3,462 个「逻辑函数」全部只有 1 个条目**；真实区间 **7.8%**（1,936 / 24,772）是多条目 ⟹ 诱饵条目**完全没有链式结构**（伪造的独立证据）。

### ★★★ 三轮边界结论的最终裁定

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

**★ ★ ★ 裁定**：`FUN_140841120`=789 B ✓（第九十三轮结论正确，依据改为 CHAININFO）；`FUN_1405A1210`=128 B ✓（第九十二轮正确）；`FUN_140840AC0`=**208 B**（两轮均错）；`FUN_140840B90`=**710 B**（第八十九轮 231 B 错）。

**★ 第九十三轮「无条件首尾相接」的反例** ⟹ `FUN_140840AC0` 止于 `0x140840B90`，`FUN_140840B90` 始于 `0x140840B90` ⟹ **首尾相接但是独立函数**。

### ★★★ `FUN_140840AC0` = `wrapClamp`（208 B，5 条目）

```cpp
double UParamInterpolator::wrapClamp(double v) {
    if (this->flag08) {                          // [this+0x08] ⟹ 环绕模式
        const float hi = this->vptr[0]();        // clampMax()
        const float lo = this->vptr[1]();        // clampMin()
        const double range = (double)(hi - lo);
        for (int n = 0; (double)hi < v && n < 10; ++n) v -= range;   // 向下环绕，上限 10
        for (int m = 0; (double)lo > v && m < 10; ++m) v += range;   // 向上环绕，上限 10
    }
    const double hi = this->vptr[0]();
    const double lo = this->vptr[1]();
    return std::min(hi, std::max(lo, v));        // ★ 环绕后仍钳位
}
```

**★ 关键细节**：`flag08` = 环绕标志｜两循环各上限 **10** 次（防御 `range≈0` 死循环）｜**环绕后仍钳位**（双重保险）｜`range` 用 **float** 计算（`subss`）、**double** 累加（`cvtss2sd`）⟹ 减少误差累积｜入口 `xmm1` 是 **double**｜循环内每次重新虚调用 `vptr[0]()`/`vptr[1]()`。

**调用点 9 处**：`FUN_1403C2DB0`×2｜`FUN_1403E7850`×1｜**`FUN_140682F00`×5**｜`FUN_140702860`×1

### ★★★ `FUN_140840B90` = `ditherQuantize`（710 B，3 条目）

```cpp
double ditherQuantize(double x, double y, double z, bool allowZeroX, bool allowZeroY) {
    assert(x * y >= 0.0);                        // 同号
    assert(x != 0.0 || allowZeroX);
    assert(y != 0.0 || allowZeroY);

    double lo = x, hi = y; bool fLo = allowZeroX, fHi = allowZeroY;
    if (hi < lo) { std::swap(lo, hi); std::swap(fLo, fHi); }      // ★ 标志跟随数值

    if (lo > 0.0 && hi >= 0.0)                   // ★ 符号翻转递归（深度恒为 1）
        return -ditherQuantize(-hi, -lo, z, fHi, fLo);

    assert(hi <= z * 1e18);
    assert(z <= hi - lo);                        // ★ 步长 ≤ 区间宽度

    const double biasLo = fLo ? -1.5 : 1.5;      // ★ 抖动偏移 ±1.5
    const double biasHi = fHi ? -1.5 : 1.5;
    const double invZ = 1.0 / z;
    const int64_t nLo = (int64_t)std::max(0.0, invZ*lo + biasLo) + sat;   // ★ 下限 0
    const int64_t nHi = (int64_t)std::max(1.0, invZ*hi + biasHi) + sat;   // ★ 下限 1

    int64_t base = (nHi <= 100000000) ? 100000000 : 1;   // ★ 两档
    int64_t step = base * 10000; if (nHi >= step) step = base;
    int64_t d = step * 100;       if (nHi >= d)    d = step;
    while (d < nHi) d *= 10;                          // ★ 十进制升档
    assert(d <= nHi * 10);

    if (d < nLo || d > nHi) {
        const int64_t half = d >> 1;
        if (half != 0) while (d >= half + nLo) d -= half;   // ★ 二分折叠
    }
    const int64_t r = foldIntoRange(nLo, nHi, d, 5);
    return (double)r * z;                          // ★ 格点索引 × 步长
}
```

**★ 关键设计**：
- **`qLo = max(0.0, ·)` vs `qHi = max(1.0, ·)`** ⟹ 不对称下限 ⟹ 保证 `[nLo, nHi]` 至少含一个格点
- **十进制档位 `d`** ⟹ 「不小于 `nHi` 的最小十进制幂」，两档起始（细档 `1e8` / 粗档 `1`）⟹ **动态范围自适应**
- **`2^63` 饱和 + `0x8000000000000000` 补偿** ⟹ MSVC 对 `cvttsd2si` 溢出的补偿惯用法
- **负数返回的 `((r>>1)|(r&1))×2`** ⟹ 数学恒等式 ⟹ 绕开「`cvttsi2sd` 无 64 位无符号版本」
- **符号翻转递归** ⟹ 统一到「非正区间」处理 ⟹ 避免负数上 `floor`/取整/取模的语义差异

**调用点 9 处**：`FUN_1403D3630`×2｜`FUN_140680B70`×2｜`FUN_140682A70`×3｜**自身递归 ×1**｜**`FUN_140841120`×1（U2V 诊断）**

### ★★★ `FUN_140840E60` = `foldIntoRange`（107 B，1 条目）

```cpp
int64_t foldIntoRange(int64_t lo, int64_t hi, int64_t cur, int64_t div) {
    for (;;) {
        if (lo <= cur && cur <= hi) return cur;
        const int64_t step = cur / div;
        cur = step;
        if (step == 0) return cur;                 // 防御：除尽
        const int64_t target = step + lo;
        while (cur >= target) cur -= step;
        div = (div == 2) ? 5 : 2;                  // ★ 2 ↔ 5 交替
    }
}
```

**★ 纠正** ⟹ 第八十九轮记为「拒绝采样 + 确定性折叠」⟹ **无随机性** ⟹ **纯确定性折叠** ⟹ 无拒绝采样。

**★ `2 × 5 = 10`** ⟹ 一轮等价于「除以 10」⟹ 交替而非连续 ⟹ **打破十进制降档的周期性** ⟹ 让结果在 `[lo, hi]` 上分布更均匀 ⟹ **抖动的本质：用确定性的伪随机序列打散量化误差**。

**★ 完全确定性** ⟹ 同一输入永远得到同一输出 ⟹ **可重现性**（预设 / 自动化 / 版本迁移的硬性要求）。

### ★★ 调用方与模块定位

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

**★ `com\plug\curve_grid.hh` ⟹ GUI 网格吸附**：`FUN_1403D3630` 引用 `0x14003D918`，调用 `ditherQuantize` ×2 ⟹ **量化器把鼠标位置吸附到十进制档位** ⟹ **这解释了「十进制档位 `d`」的设计意图：GUI 网格是十进制的**。

**★ `ptq\eng\aup_user_ustems.hh` ⟹ 用户分轨环绕**：`FUN_1403E7850` 引用 `0x1400192A8`，调用 `wrapClamp` ×1 ⟹ **用户分轨参数需要环绕（循环）语义** ⟹ 解释了 `flag08` 的存在。

**★ `FUN_140682F00` 的「5 × 5」模式**：`FUN_1405EA970`×5｜`FUN_1405EBB90`×5｜**`wrapClamp`×5**｜`FUN_1405F3570`×5｜`FUN_1404F0B90`×5 ⟹ **5 个函数各调 5 次** ⟹ **参数引用（`param_ref`）系统的 5 参数槽批量更新** ⟹ **【推测】** ⟹ 可能是 morph 的 5 个分量或 5 个 layers（与 RTTI 类名 `LayeredMultiParam` / `LayeredMultiRParam` 呼应）。

**★ `FUN_1405F3570`** ⟹ 第八十八轮遗留项 ⟹ **本轮确证属 `param_ref` 批量更新链**。

**★ 批处理模块 `0x140680B70`–`0x140683327`（2,918 B）**：`FUN_140680B70`（`powf`×2 + `ditherQuantize`×2）｜`FUN_140682A70`（`ditherQuantize`×3 + `curve_grid` 区域函数）｜`FUN_140682F00`（`wrapClamp`×5）⟹ **参数自动化 / 预设批量转换**。

**★ GUI 与引擎共用量化器** ⟹ 「所见即所得」⟹ GUI 显示的格点与引擎实际使用的格点完全一致。

### ★★ 参数管线闭环

```
归一化 u ∈ [0,1]
   ├─ map(u) = U2V            [§7.92]  5 个实现
   ├─ inverseMap(v) = V2U     [§7.92]  5 个实现
   └─ wrapClamp(v)            [本轮]   208 B / 9 调用点 / flag08 环绕 / 上限 10
        │
        ▼
物理值 v（float / double）
        │
        ▼
ditherQuantize(x, y, z, fX, fY)   [本轮]  710 B / 9 调用点 / 1 次自递归
   3 断言 → 排序+flag交换 → 符号翻转递归 → 溢出检查
   → 抖动偏移 ±1.5 → 端点量化（2^63 饱和）
   → 十进制档位 d（两档 / ×10 升档 / assert d≤nHi·10）
   → 二分折叠 → foldIntoRange(nLo,nHi,d,5)
        │
        ▼
(double)r × z  ⟹  量化后的物理值
```

| 函数 | 大小 | 职责 | 调用点 |
|---|---|---|---|
| `wrapClamp` | 208 B | **环绕 / 钳位** ⟹ 保证值在 `[clampMin, clampMax]` 内 | 9 |
| `ditherQuantize` | 710 B | **抖动量化** ⟹ 连续区间映射到十进制档位格点 | 9 |
| `foldIntoRange` | 107 B | **确定性折叠** ⟹ 档位折到 `[nLo, nHi]` 内 | 1 |

### 本轮确证常量

`0x14001EFB0` = `0x8000000000000000`（−0.0 符号掩码）｜`0x140025018` = `2^63`（饱和阈值）｜`0x14008C930` = `1e18`（溢出检查）｜`0x14001ED10` = `1.5`（抖动偏移）｜`0x14008C940` = `−1.5`｜`0x14001ED00` = `1.0`｜`0x5F5E100` = 1e8（档位细档）｜`0x2710` = 1e4（粗档步长）｜`0x64` = 100｜`0xA` = 10（环绕上限 / 升档因子）｜`2`/`5`（交替除数）｜`0x8000000000000000`（饱和补偿）

### 对旧结论的纠正（15 项）

1. **★ ★ ★ `RUNTIME_FUNCTION` 第三字段低 4 位是 `flags`** ⟹ **根本纠正**：是 unwind info **RVA**；`flags` 在 `UNWIND_INFO` 首字节高 5 位。
2. **★ ★ ★ 按 `flags & 4` 合并** ⟹ **推翻**：判据本身错误。
3. **★ ★ ★ 无条件按首尾相接合并** ⟹ **推翻**：反例 `FUN_140840AC0` / `FUN_140840B90`。
4. `FUN_140840AC0` 439 B ⟹ **208 B**。
5. `FUN_140840AC0` 918 B ⟹ **208 B**。
6. `FUN_140840B90` 231 B「抖动量化器」 ⟹ **710 B**。
7. `FUN_140840C77` 独立函数 ⟹ `FUN_140840B90` 续段。
8. `FUN_140840CD0` 独立函数 / 「十进制分解 + `rvir_error`」 ⟹ `FUN_140840B90` 续段（**主量化路径**，非冷路径）。
9. `FUN_1405A1210` 343 B ⟹ **128 B**；`FUN_1405A1290`（215 B）独立。
10. `FUN_140841120` 789 B ⟹ **✓ 正确**（依据改为 CHAININFO）。
11. `FUN_140840E60`「拒绝采样 + 确定性折叠」 ⟹ **纯确定性折叠，无随机性**。
12. 逻辑函数 21,372 个 ⟹ **24,772 个**。
13. median 181 B / p95 1,571 B ⟹ **median 159 B / p95 1,332 B**。
14. 平均 1.45 条目/函数 ⟹ **1.25**；92.2% 只有 1 个条目。
15. `FUN_140840AC0` 9 个调用点 ⟹ **✓ 数量正确**，归属重新定位。

### 反推设计意图【推导】

**量化设计**：
1. **十进制档位是「GUI 可读性」的产物** ⟹ 量化值总是 `0.001`/`0.0001` 等的整数倍 ⟹ 用户看到整齐数值 ⟹ 与 `curve_grid.hh` 调用量化器一致。
2. **两档起始（`1e8`/`1`）是「动态范围自适应」** ⟹ 小范围用高分辨率，大范围用低分辨率 ⟹ 避免无意义的超高精度。
3. **`bias = ±1.5` 而非 `±0.5`** ⟹ 结合 `max(0.0,·)` / `max(1.0,·)` 的不对称下限 ⟹ **端点对齐** ⟹ 保证区间不被量化收窄。
4. **`z ≤ hi − lo`** ⟹ 步长不得超过区间宽度 ⟹ 「量化步长有效性」的显式检查。
5. **`foldIntoRange` 的 `2 ↔ 5` 交替** ⟹ 打破十进制降档的周期性 ⟹ 结果分布更均匀 ⟹ **抖动的本质**。
6. **完全确定性（无随机数）** ⟹ 可重现性 ⟹ 预设 / 自动化 / 版本迁移的硬性要求。
7. **符号翻转递归** ⟹ 统一到非正区间 ⟹ 避免负数语义差异 ⟹ 深度恒为 1。
8. **`2^63` 饱和 + `0x8000000000000000`** ⟹ MSVC `cvttsd2si` 溢出补偿惯用法。
9. **负数返回的 `((r>>1)|(r&1))×2`** ⟹ 数学恒等式 ⟹ 绕开无 64 位无符号 `cvttsi2sd`。

**环绕钳位**：
10. **两段循环各上限 10 次** ⟹ 防御 `range≈0` 死循环 ⟹ 次数耗尽后由钳位兜底。
11. **环绕后仍钳位** ⟹ 双重保险 ⟹ 「永不越界」的强保证。
12. **`range` float 计算 / double 累加** ⟹ 周期与参数存储精度一致 ⟹ 减少误差累积。
13. **循环内重新虚调用** ⟹ 未内联 ⟹ 10 次上限限制最坏情况的虚调用次数。
14. **`flag08` 单一标志** ⟹ 每个参数独立选择环绕或钳位 ⟹ 与用户分轨的环绕需求一致。

**调用方组织**：
15. **`FUN_140682F00` 的「5 × 5」模式** ⟹ 5 个参数槽的批量更新 ⟹ **【推测】** ⟹ morph 的 5 个分量或 5 个 layers。
16. **三函数批处理模块** ⟹ 幂插值+量化 / 量化×3 / 环绕钳位×5 ⟹ 参数自动化 / 预设批量转换。
17. **GUI 与引擎共用量化器** ⟹ 「所见即所得」⟹ 避免 GUI 显示值与实际生效值不同。

**方法论**：
18. **三轮边界结论的曲折** ⟹ `flags & 4` → 无条件首尾相接 → `CHAININFO` ⟹ **教训**：**采用任何启发式规则之前必须先核验数据结构的真实定义**。
19. **`CHAININFO` 的 100% 映射成功率是强自检** ⟹ 若规则错误，映射成功率不会达到 100%。

### 仍未还原

`FUN_140840B90` 的冷路径（`0x140840DF0`–`0x140840E56`，102 B，含 `rvir_error` 报告）｜`FUN_1403C2DB0` / `FUN_140702860` 的模块归属（无 `__FILE__`）｜`FUN_140682F00` 的「5 个参数槽」确切语义｜`FUN_140680B70` / `FUN_140682A70` / `FUN_140682F00` 的模块名｜`FUN_1403B8E10` / `FUN_1403B8E70` / `FUN_140682E60` / `FUN_140682E12` 语义｜`FUN_140841110`（`FUN_140682A70` 调用 2 次，位于 `FUN_140841120` 前 16 字节）｜最大链长 15 条目的 4 个函数｜`foldIntoRange` 的 `div` 交替序列的数学依据｜诱饵区生成算法（**依项目约定不做功能性分析**）｜317 个「真实→诱饵」引用上下文｜`?A0x%08x` 哈希生成规则｜17 个 `ueXX` 后缀含义与所属 `try` 块（需解析 `.xdata` 的 `CATCH` 记录）｜`.hh` 文件 `__FILE__` 前导空格成因｜`1322` 族 441 个调用点参数分布｜23 个混淆文件名对应｜最大逻辑函数（43,743 B）定位｜`.ctors`（8 B）/ `.fptable`（`0x100` B）节内容｜虚表槽 4（`inverseMap`）全镜像调用点枚举（**需排除诱饵区**）｜`CurveData::v0`（24 B）语义｜`FUN_1405A0CA0` / `FUN_1405A0E30`｜`FUN_14059FF90` 第二套曲线结构（`+0x20`/`+0x28`/`+0x30`/`+0x38`，22 调用点）｜`ParamLogInterpolator::scale` 默认值｜`FUN_1405A1000` 第 5 个参数来源｜以及第八十八–九十一轮全部遗留项（961 处间接调用重分类**需排除诱饵区 3,462 个伪造条目 + 识别 317 个死引用**）。

### 本轮工具产出

新增 **`tools/unwindchain.py`**（按 `UNW_FLAG_CHAININFO` 正确合并 `RUNTIME_FUNCTION`，得到逻辑函数边界；支持按地址查询逻辑函数及其全部成员条目）。**★ 弃用 `tools/modof.py` 的合并规则**（应改用 `unwindchain.py`）。`tools/sync_g.py` 扩展支持 §7.94 ⟶ §3.94。**全部只读目标二进制，不执行。**

---

---

## 第九十五轮（2026-04）

### 本轮核心进展

本轮解决两处长期遗留：① `ditherQuantize` 的三个冷路径分支与 `"ncyb"` 标签语义；② `FUN_14059FF90` 的「第二套曲线结构」。并由此识别出一个贯穿引擎的**双实现设计模式**。

---

### ★★★ `ditherQuantize`（`FUN_140840B90`，710 B）冷路径

函数尾部 `0x140840DF0`–`0x140840E56`（**102 B**）三个分支：

| 地址范围 | 触发条件 | 行为 |
|---|---|---|
| `0x140840DF0`–`0x140840E09` | 溢出（`hi > z·1e18` 或 `z > hi−lo`） | **`return fLo ? hi : lo`** |
| `0x140840E0A`–`0x140840E1B` | 前置断言失败 | `return 0.0f` |
| `0x140840E1C`–`0x140840E55` | `d > nHi × 10` | `assertReport("ncyb", …)` |

**★ 溢出退化策略** ⟹ `test r8b,r8b` / `jne` / `movaps xmm5,xmm4` ⟹ `fLo`（下端点非零标志）决定返回 `hi` 还是 `lo`。`fLo == 1` ⟹ 返回 `hi`（避免返回 0）。

**★ ★ `"ncyb"` 标签语义确证** ⟹ 第九十二轮只知它是断言标签，本轮绑定到具体断言：

> `assert(d ≤ nHi × 10)` ⟹ `assertReport("ncyb", "rvir_error: %g %g %g %d %d", lo, hi, z, fLo, fHi)`

参数映射：`rcx` = `"ncyb"`（`0x14008C734`）｜`rdx` = `"rvir_error: %g %g %g %d %d"`（`0x14008C718`）｜`r8` = `lo`｜`r9` = `hi`｜`[rsp+0x20]` = `z`｜`[rsp+0x28]` = `fLo`｜`[rsp+0x30]` = `fHi`。

**★ 推论** ⟹ 返回路径**穷尽且无未定义行为** ⟹ 符合实时音频代码规范（任何输入都不应让 `NaN`/`Inf` 进入 DSP 链）。

---

### ★★★ `Curve2` = `FUN_14059FF90`（307 B）—— 实时音频线程专用曲线

#### 边界与性质

| 项 | 值 |
|---|---|
| 起始 | `0x14059FF90` |
| 结束 | `0x1405A00C2`（`ret`） |
| 大小 | **`0x133` = 307 B** |
| `RUNTIME_FUNCTION` | **不在任何条目内**（无 unwind） |
| `int3` 填充 | `0x1405A00C3`–`0x1405A00CF`（13 B），对齐到 `0x1405A00D0` |
| 前函数 | `FUN_14059FF60`（43 B，根 #8930，`0x14059FF60..0x14059FF8B`）+ 4 B `int3` |
| 后函数 | `FUN_1405A00D0`（350 B，根 #8931，`0x1405A00D0..0x1405A022E`） |
| `call` 指令 | **0 个** |
| 栈帧 | **无**（无 `push` / `sub rsp`） |

**★ 【确证】** ⟹ 纯叶函数 ⟹ 编译器无需 unwind ⟹ **任何依赖 `.pdata` / EXCEPTION 目录枚举函数的方法都会漏掉它**（第九十二轮靠 22 个调用点发现）。

#### 结构

```c
struct Curve2 {            // 至少 0x44 B
    /*+0x00..+0x1F*/ ?;    // ★ 全函数从未访问
    /*+0x20*/ float*  x;   // 断点 X 数组（升序）
    /*+0x28*/ float*  y;   // 值 Y 数组
    /*+0x30*/ size_t  n;   // 元素个数
    /*+0x38*/ size_t  hint;   // ★ 缓存段索引（读 + 写）
    /*+0x40*/ float   invdx;  // ★ 缓存 1/(x[i+1]-x[i])（读 + 写）
};
```

`+0x20` / `+0x28` 是**指针**（`lea rdx,[rcx+0x20]` 后 `mov rax,[rdx]` 二次间接确证）。

#### 算法

- `n == 0` ⟹ `return y[0]`（**未判空指针** ⟹ 调用方保证 `y` 有效）
- `n <= 1` 或 `x <= x[0]` ⟹ `L_single`
- `x > x[n-1]` ⟹ `L_search`：从 `hint` 开始线性前进（`if (h < n && x >= x[h]) i = h`，然后 `while (x >= *p) { i++; p++; }`）
- `mode == 3` ⟹ `return y[n-1]`（端点钳位）
- `mode == 0` ⟹ `x < x[0]` 时 `return 0.0f`（零填充）
- `L_interp`（`0x1405A0045`）：

```c
float t = 1.0f;                                   // 0x140016FDC
if (i != this->hint) {                            // ★ 仅段变化时重算
    float dx = x[i+1] - x[i];
    t = ((double)dx > 1e-30) ? 1.0f/dx : 0.0f;    // 0x140063F10 退化保护
    this->invdx = t;                              // [r9+0x40]
    this->hint  = i;                              // [r9+0x38]
}
float u = (x - x[i]) * this->invdx;
return u*y[i+1] + (1.0f - u)*y[i];                // ★ 加权 lerp
```

**★ `1e-30` 退化保护** ⟹ `dx ≈ 0` ⟹ `invdx = 0` ⟹ `u = 0` ⟹ 返回 `y[i]` ⟹ **无 `Inf`/`NaN`**。

**★ 插值公式** ⟹ 加权形式 `u·y[i+1] + (1−u)·y[i]`（非 `y[i] + u·(y[i+1]−y[i])`）⟹ `u ∈ [0,1]` 时两项同号相加，无相消误差。

#### 22 个调用点（全部 `call`，无 `jmp`）

| 调用点 | 数量 | 模块 |
|---|---|---|
| `0x14030105D` `0x1403029F6` | 2 | 未映射 |
| `0x140402991` `0x1404037DB` `0x140404379` | 3 | `synth_generator_governor.hh` / `sygeg_bottlegor.cc` |
| `0x1405885BA` | 1 | `qaram.cc` |
| `0x140614747` | 1 | `frrbmmdpno.cc` |
| `0x14063ED70` `0x14063F0E1` `0x14063F3A1` `0x14063F451` `0x14063F610` | **5** | 未映射（聚集） |
| `0x140640D73` `0x140640DD5` | 2 | 未映射 |
| `0x1406F4463` | 1 | 未映射 |
| `0x1407B43F7` `0x1407B4415` | 2 | `manager.cc` |
| `0x14081BFF5` `0x14081C15C` `0x14081C27D` `0x14081CC0A` | **4** | `ngeo_torgentor.cc` |
| `0x14082FD0B` | 1 | `pcab_polynet.cc` |

**★ 【推导】** ⟹ 跨 **10+ 引擎模块** ⟹ 引擎级基础设施。`ngeo_torgentor`（几何/音板）与 `pcab_polynet`（多项式网络）属物理建模核心，使用最密集。

---

### ★★★ `CurveData` vs `Curve2` —— 双实现设计模式

| 特性 | `CurveData` | `Curve2` |
|---|---|---|
| 求值入口 | `FUN_14059FF60`（43 B）→ `FUN_1405A0330`（473 B） | `FUN_14059FF90`（**307 B**） |
| 调用点 | **271** | **22** |
| 对象大小 | 80 B（`0x50`） | ≥ `0x44` B |
| 容器 | `std::vector<float>` ×3 | **裸指针 `float*` ×2** |
| 查找 | **二分** | **线性 + 索引缓存**（均摊 O(1)） |
| 插值 | 分段线性 + **`logX` / `logY`**（四种组合） | **纯线性** |
| 缓存 | 无 | **`hint` + `invdx`** |
| 越界 | `mode4` 四种（0 / 2 / 3 / 4） | 两种（`mode==0` 零填充 / `mode==3` 端点） |
| unwind | 有（8 条目） | **无** |
| 栈帧 | 有 | **无**（纯叶） |
| 函数内 `call` | 有 | **无** |
| 模块 | `com\eng\ipdata_pole_adata.cc` | 未定位 |
| 推断用途 | 通用 / GUI / 离线 | **实时音频线程** |

#### ★★★ 「实时视图」假说

```c
// 【推测】构造代码（未定位）
Curve2* makeRealtimeView(const CurveData* c) {
    Curve2* v = new Curve2();     // +0x00..+0x1F = 基类 / 引用计数 / 归属指针
    v->x     = c->v1.begin;       // 裸指针，免除 std::vector 重分配风险
    v->y     = c->v2.begin;
    v->n     = c->v1.size();
    v->hint  = 0;
    v->invdx = 0.0f;
    return v;
}
```

六条支持证据：① 裸指针（实时线程禁用 `std::vector`）② 索引缓存 ③ 斜率倒数缓存 ④ 纯叶 + 无栈帧 + 无 unwind ⑤ `+0x00..+0x1F` 从不访问（视图对象无需基类语义）⑥ 只实现两种越界策略。

#### ★★ 关键洞察

**`Curve2` 的线性扫描在实时语境下快于二分** ⟹ 音频线程的参数单调连续变化，线性扫描 + 索引缓存在 99% 的样本上只执行 1 次比较；二分查找的每一步都是**不可预测的数据依赖分支**（约 50% 预测失败率）。

```
      CurveData（80 B，std::vector ×3，271 调用点，二分 + logX/logY + 四种越界）
              │ GUI / 离线 / 参数加载
              ▼
      Curve2（裸指针视图 + hint + invdx，22 调用点，线性 + 缓存 + 纯叶函数）
              ▼
        音频线程（synth_generator_governor / ngeo_torgentor / pcab_polynet / …）
```

#### ★★★ 偏移巧合辨析（防止后续轮次误判）

| 偏移 | `CurveData` | `Curve2` | 类型 |
|---|---|---|---|
| `+0x20` | `v1.end`（`float*`） | `float* x` | ✓ 一致 |
| `+0x28` | `v1.cap`（`float*`） | `float* y` | ✓ 一致 |
| `+0x30` | `v2.begin`（`float*`） | `size_t n` | ✗ |
| `+0x38` | `v2.end`（`float*`） | `size_t hint` | ✗ |
| `+0x40` | `v2.cap`（`float*`） | `float invdx` | ✗ |

**★ 【确证】** ⟹ **不是同一结构** ⟹ 三条依据：
1. 语义冲突 ⟹ `CurveData+0x28` = `v1.cap`，`Curve2+0x28` = `y` 数据基址。
2. **写冲突** ⟹ `FUN_14059FF90` 写 `[r9+0x40]`（`invdx`）⟹ 若 `this` 是 `CurveData`，会**破坏 `v2.cap`** ⟹ 必然崩溃。
3. 偏移平移不成立 ⟹ 尝试 `this = CurveData + k`（`k ∈ {0x00,0x08,0x10,0x18,0x20,0x28}`）均无法使五个字段同时类型吻合。

**★ 结论** ⟹ `+0x20`/`+0x28` 的 `float*` 一致是「两个连续指针」的常见布局巧合。

---

### ★★★ `FUN_1405A0CA0`（398 B）= `CurveData::batchEval`

**模块归属确证** ⟹ 断言分支 `0x1405A0E1C`：`mov edx, 0x10A`（**行号 266**）/ `lea rcx,[0x140064FE0]` = `"com\eng\ipdata_pole_adata.cc"` / `call 0x14110CA30` / `int3`。

**断言内容** ⟹ `0x1405A0CC4 mov rax,[rcx+0x38]`（`v2.end`）/ `0x1405A0CC8 cmp [rcx+0x30],rax`（`v2.begin`）/ `je` ⟹ **「`v2` 不得为空」**。

**算法**：

```c
void CurveData::batchEval(const std::vector<float>* xs, float* out, int mode) {
    assert(this->v2.begin != this->v2.end);              // 行 266
    FUN_1402834D0(out, (xs->end - xs->begin)/4 * this->mode);  // 预分配
    std::vector<float> tmp; tmp.resize(this->mode);      // operator new + memset
    for (size_t i = 0; i < nx; ++i) {
        FUN_1405A0770(this, xs->begin[i], &tmp, mode);   // 单点批量求值
        for (size_t c = 0; c < this->mode; ++c)
            out[this->mode * i + c] = tmp[c];            // ★ 行主序
    }
    // tmp 析构（MSVC operator delete 堆守卫）
}
```

**★ ★ 行主序确证** ⟹ `1405a0d74 imul rdx,rbx`（`ch × i`）/ `1405a0d78 add rdx,r8`（`+ c`）/ `1405a0d84 mov [r9+rdx*4],ecx` ⟹ 布局 `[x0c0, x0c1, x0c2, x1c0, …]` ⟹ **【推测】** 对「按采样点遍历所有通道」的多通道 DSP 缓存友好。

**★ `this+0x48` = 通道数独立确证** ⟹ `1405a0cdd mov eax,[rcx+0x48]` / `1405a0ce0 imul rdx,rax`。

**调用点 3 处** ⟹ `0x1402B0AB1`、`0x1405497C3`、`0x1405497DE`（后两者相距 `0x1B` ⟹ 同一函数内连续两次）。

**★ 尾部 `0x1405A0DAB`–`0x1405A0E02`** ⟹ MSVC `operator delete` 的 `_CrtIsValidHeapPointer` 风格守卫（`cmp rdx,0x1000` / `add rdx,0x27` / `mov rcx,[rcx-8]` / `sub rax,8` / `cmp rax,0x1F`）。

---

### ★★★ `FUN_1405A0E30`（458 B）= 直方图 / 频次统计

```c
void FUN_1405A0E30(std::vector<uint32_t>* this, /* rdx→r15，未见读取 */) {
    size_t n = (this->end - this->begin) / 4;
    std::vector<uint32_t> acc;
    if (n + 1 == 0) goto skip;                            // SIZE_MAX
    if (n + 1 > 0x3FFFFFFFFFFFFFFF) throw std::length_error;  // ★ MSVC max_size 守卫
    acc.resize(n + 1); memset(acc.begin, 0, (n+1)*4);
    for (size_t i = 0; i < m; ++i) {
        uint32_t v = this->begin[i];
        if (v == 0) goto L_assert;                        // ★ 0x1405A0FD6
        size_t idx = v - 1;                               // ★ 1-based → 0-based
        if (idx < acc.size()) acc[idx]++;
    }
    // 第二遍 0x1405A0F19..：遍历 acc（accn == 0 ⟹ 0x1405A0FBE）
}
```

**★ `0x3FFFFFFFFFFFFFFF`** ⟹ `2^62 − 1` ⟹ MSVC `std::vector<T>` 对 4 B 元素的 `max_size()` 上界 ⟹ **【推论】** `FUN_1405A0E30` 用 `std::vector<uint32_t>`。

**★ `v == 0` ⟹ 断言** ⟹ 输入为 **1-based 枚举**（0 被禁止）⟹ **【推测】** 可能是参数编号 / 通道编号 / 预设索引。

**★ 用途推测** ⟹ 统计 1-based 枚举在数据集中的出现频次 ⟹ **【推测】** 参数使用频率分析或通道活跃度统计。

**调用点 2 处** ⟹ `0x1405A1664`、`0x1405A1A90`（均在 `0x1405A1xxx` ⟹ 私有辅助）。

---

### ★★★ `FUN_1405A0770`（549 B）= 单点批量求值 —— 41 个调用点

**★ 【确证】** ⟹ 41 处调用，跨 10+ 模块 ⟹ **引擎级基础设施**。其中 **4 处为 `jmp`（尾调用）**：`0x14058E50C`、`0x14058E6E3`、`0x14058E723`、`0x1405935C5`。

密集消费区 ⟹ `0x14058xxxx`（16 处）、`0x140593xxx`（5 处）、`0x140590xxx`（3 处）、`0x14061xxxx`（3 处）。

---

### 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `FUN_140840B90` 的 `0x140840E50` 标签未知 | §7.92.7 | **★ 已解决** ⟹ `"ncyb"` = `assert(d ≤ nHi × 10)` |
| 2 | `ditherQuantize` 溢出返回值未还原 | §7.94 | **★ 已解决** ⟹ `return fLo ? hi : lo` |
| 3 | `FUN_14059FF90` 第二套曲线结构未还原 | §7.92.9 | **★ ★ 完整还原** ⟹ `Curve2`（307 B 纯叶函数） |
| 4 | `FUN_1405A0CA0` 的 `+0x30`/`+0x38` 是 `n`/`hint` | 本轮初判 | **★ ★ 作废** ⟹ `v2.begin` / `v2.end` |
| 5 | `FUN_1405A0CA0` 的 `je 0x1405A0E1C` 是 `n == hint` | 本轮初判 | **★ ★ 作废** ⟹ `v2` 为空 ⟹ 断言（行 266） |
| 6 | `Curve2` 与 `CurveData` 可能共用 `+0x30`/`+0x38` 语义 | 本轮初判 | **★ ★ 作废** ⟹ 偏移巧合 |

**★ `CurveData` 布局核验（无纠正）** ⟹ 由 `FUN_1405A0330`（`1405a036b mov rdx,[rcx+0x18]` / `1405a0372 mov rcx,[rcx+0x20]` / `1405a035f mov eax,[rcx+0x48]` / `1405a033a cmp byte ptr [rcx+0x4d],0`）与 `FUN_1405A0CA0`（`1405a0cc4`/`1405a0cc8`/`1405a0cdd`）交叉验证 ⟹ **与第八十八–九十二轮结论完全一致**。

---

### 本轮新增遗留项

1. `FUN_1405A0E30` 的 `0x1405A0FD6`（`v == 0` 断言）与 `0x1405A0FBE` 的具体内容。
2. `FUN_1405A0E30` 的第二个参数（`rdx→r15`）语义 —— 全函数未见读取，**疑似未使用参数**。
3. `FUN_1405A0E30` 第二遍循环（`0x1405A0F19`–`0x1405A0F33`）之后的处理（归一化 / 排序 / 阈值筛选）。
4. **`Curve2` 的 `+0x00`–`+0x1F`（32 B）语义** —— 虚表指针 / 引用计数 / `CurveData*` 归属指针；**决定「实时视图」假说能否确证**。
5. `Curve2` 的 `+0x44` 之后字段（若存在）。
6. **`Curve2` 的构造 / 析构 / 拷贝函数** —— 定位即可确证「实时视图」假说（检查是否从 `CurveData::v1.begin` / `v2.begin` 复制）。
7. `Curve2` 所属模块（无断言、无 unwind，`__FILE__` 未定位）。
8. `FUN_1402834D0` 的完整语义（按 `nx × mode` 预分配）。
9. `FUN_1405A0770`（549 B）完整算法（是否对每个通道各做一次二分）。
10. `CurveData::v0`（`+0x00`，24 B）语义（第八十八轮起遗留）。
11. `CurveData::mode4 = 4`（保留）在 `Curve2` 中无对应 —— 是否由别处实现。

---

### 本轮结论摘要

**★ ★ ★ 三个核心结论**：

1. **`ditherQuantize` 返回路径穷尽且无未定义行为** ⟹ 正常 `(double)r × z`；溢出 `fLo ? hi : lo`；断言 `0.0`。`"ncyb"` 绑定到 `assert(d ≤ nHi × 10)`。

2. **`Curve2` = 实时音频线程专用曲线结构** ⟹ 307 B 纯叶函数（无 `call`、无栈帧、无 unwind），裸指针 + 段索引缓存 + 斜率倒数缓存，线性扫描（均摊 O(1)），22 个调用点跨 10+ 引擎模块。

3. **引擎采用「通用路径 / 实时路径」双实现设计模式** ⟹ `CurveData`（271 调用点，二分 + logX/logY + 四种越界 + `std::vector` + 有 unwind）服务 GUI / 离线；`Curve2`（22 调用点，线性 + 缓存 + 两种越界 + 裸指针 + 无 unwind）服务音频线程。**线性扫描在此语境下快于二分**，因为避免了数据依赖分支的预测失败。

**★ 附带成果** ⟹ `FUN_1405A0CA0` = `CurveData::batchEval`（行主序输出，断言行 266 @ `ipdata_pole_adata.cc`）；`FUN_1405A0E30` = 直方图统计（1-based 索引，MSVC `max_size` 守卫 `0x3FFFFFFFFFFFFFFF`）；`FUN_1405A0770`（41 个调用点）确认为引擎级单点批量求值基础设施。

---

## 第九十六轮（2026-04）

### 本轮核心进展

第九十五轮提出「`Curve2` 是 `CurveData` 的实时视图」假说（**推测**）。本轮定位并完整还原了 `Curve2` 的构造函数 `FUN_1405A1C80`，**假说由推测升级为确证**。同时还原了两个被全二进制复用的 `std::vector<float>` 基础设施函数，并纠正了第九十五轮对 `FUN_1405A0CA0` 签名的一处误判。

---

### ★★★ `FUN_1405A1C80` = `Curve2::Curve2(const CurveData*)`（120 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8983** |
| 范围 | `0x1405A1C80..0x1405A1CF8`（**120 B**） |
| 成员条目 | 1 条（`+0x78`） |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 **763**） |
| 调用点 | **15 处** |

```c
Curve2::Curve2(const CurveData* src /*rdx→rdi*/) {
    this->field_18 = 0;                                 // 1405a1c96
    vectorResize(&this->scratch, 0);                    // 1405a1c9c → FUN_1402834D0
    const size_t n = (src->v1.end - src->v1.begin) / 4; // 1405a1ca1..ca9
    this->n = (uint32_t)n;                              // 1405a1cad..caf  ★ 32 位截断
    this->x = (n != 0) ? src->v1.begin : nullptr;       // 1405a1cb3..cbc
    this->y = src->v2.begin;                            // 1405a1cc0..cc4
    assert(src->mode == 1);                             // 1405a1cc8..ccc
    this->hint = (size_t)-1;                            // 1405a1cd3  ★ 惰性初始化哨兵
}
```

**★ ★ ★ 假说逐条对照**：

| §7.95.3.2 推测 | 实际 | 裁定 |
|---|---|---|
| `v->x = c->v1.begin;` | `mov rsi,[rdi+0x18]` / `mov [rbx+0x20],rsi` | **★ 确证** |
| `v->y = c->v2.begin;` | `mov rax,[rdi+0x30]` / `mov [rbx+0x28],rax` | **★ 确证** |
| `v->n = c->v1.size();` | `sub rax,[rdi+0x18]` / `sar rax,2` / `mov [rbx+0x30],rax` | **★ 确证** |
| `v->hint = 0;` | `mov qword ptr [rbx+0x38], -1` | **★ 纠正** ⟹ `-1` |
| `v->invdx = 0.0f;` | **未初始化** | **★ 纠正** |
| `+0x00..+0x1F` = 基类/引用计数 | `std::vector<float> scratch` + `int32 field_18` | **★ 纠正** |

---

### ★★★ `hint = -1` 的设计自洽性

| 位置 | 逻辑 | `hint = -1` 时 |
|---|---|---|
| `FUN_14059FF90` `L_interp`（`0x1405A0055`） | `if (i != this->hint)` | `i >= 0` 恒成立 ⟹ **首次必重算 `invdx`** |
| `FUN_14059FF90` `L_search`（`0x14059FFEF`） | `if (h < n && x >= x[h]) i = h;` | `h = SIZE_MAX` ⟹ `h < n` 假 ⟹ **`i = 0`** |

**★ 【推导】** ⟹ **惰性初始化** ⟹ 构造 O(1)（只复制 4 个值 + 1 次 `resize(0)`）⟹ **实时线程可随时构造** ⟹ `invdx` 有效性由 `hint` 哨兵保证。

**★ 【推论】** ⟹ 若初值取 `0`，则 `i == 0` 的首次求值会**误命中**（使用未初始化的 `invdx`）⟹ **`-1` 是唯一正确的哨兵值** ⟹ **精确的设计**。

**★ 【确证】** ⟹ 断言 `src->mode == 1`（行 763）⟹ `Curve2` 只支持**单通道**曲线 ⟹ 与 §7.92.4.2 记录的 `FUN_14059FF60`（「固定 `col = 0` 且断言 `mode == 1`」）**完全一致** ⟹ **【推论】** 二者是同一约束的两条路径。

---

### ★★★ `Curve2` 完整内存布局（`0x50` B）

```c
struct Curve2 {                              // 0x50 B
    /*+0x00*/ std::vector<float> scratch;    // 24 B：begin / end / cap
    /*+0x18*/ int32_t           field_18;    // 4 B（+0x1C 填充）构造置 0
    /*+0x20*/ const float*      x;           // 8 B ⟵ CurveData::v1.begin
    /*+0x28*/ const float*      y;           // 8 B ⟵ CurveData::v2.begin
    /*+0x30*/ size_t            n;           // 8 B ⟵ CurveData::v1.size()
    /*+0x38*/ size_t            hint;        // 8 B ⟵ -1
    /*+0x40*/ float             invdx;      // 4 B（构造时不初始化）
    /*+0x44*/ uint8_t           unknown[12]; // 12 B ★ 未还原
};
```

**★ ★ 【确证】`+0x00` = `std::vector<float>`** ⟹ `0x14063ED82 lea rcx,[rsp+0x70]` / `0x14063ED87 call 0x140229A90` ⟹ **直接传 `Curve2` 起始地址**给 `std::vector<float>` 析构 ⟹ 且 `Curve2` **无虚表**（否则走 vtable）。

**★ 【确证】对象大小 = `0x50`** ⟹ `ngeo_torgentor` 中两实例栈偏移 `[rsp+0x80]` 与 `[rsp+0xD0]` 相距 `0x50` ⟹ **大于** §7.95.2.3 推出的 `0x44` ⟹ `+0x44..+0x4F` 有 12 B 未还原。

**★ 【推导】`scratch` 的用途** ⟹ `FUN_14059FF90`（实时求值）**从不访问 `+0x00..+0x17`** ⟹ 实时路径不使用 `scratch` ⟹ **可选的工作缓冲区**：

| 场景 | `scratch` | 代价 |
|---|---|---|
| 实时单点求值 | **空** | 构造 / 析构均 O(1)，**零分配** |
| 批量处理（推测） | `resize(n)` | 一次 `operator new` |

**★ 【推论】** ⟹ `Curve2` 是**完整的 RAII 工具类**（非纯 POD 视图）⟹ 「视图」（`+0x20..+0x40` 借用指针）+「可选暂存区」（`+0x00..+0x17`）的组合体。

**★ 【未还原】** ⟹ `field_18`（`+0x18`）语义 ⟹ 构造置 0，全镜像无其他访问。

---

### ★★★ `FUN_140229A90` = `std::vector<float>` 析构（108 B，**3,257 个调用点**）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#62** |
| 范围 | `0x140229A90..0x140229AFC`（**108 B**） |
| 成员条目 | 1 条（`+0x6C`） |

```c
void vectorFree(std::vector<float>* v) {
    float* p = v->begin;
    if (p == nullptr) return;
    size_t bytes = (v->cap - p) & ~3u;
    if (bytes >= 0x1000) {                        // ★ 4096 B 阈值
        void* hdr = *(void**)(p - 8);             // 读堆块头
        bytes += 0x27;
        size_t off = (size_t)((char*)p - (char*)hdr) - 8;
        if (off > 0x1f) goto L_aligned;           // ★ _CrtIsValidHeapPointer 风格守卫
        p = hdr;
    }
    operator_delete(p);                           // 0x141420404
    v->begin = v->end = v->cap = nullptr;         // ★ 三字段清零
}
```

**★ 【确证】** ⟹ `and rdx, ~3` ⟹ 元素 4 B ⟹ `std::vector<float>`；**3,257 个调用点** ⟹ 全二进制复用的通用析构（未内联）⟹ **【推论】** 引擎中 `std::vector<float>` 使用极其普遍。

---

### ★★★ `FUN_1402834D0` = `std::vector<float>::resize`（298 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#1276** |
| 范围 | `0x1402834D0..0x1402835FA`（**298 B**） |
| 成员条目 | **4 条**：`+0x4B`、`0x14028351B+0xBD`、`0x1402835D8+0x16`、`0x1402835EE+0xC` |

四条路径：① 收缩（`v->end = b + newSize×4`）② 不变 ③ 扩容不重分配 ④ 扩容并重分配（含 `0x3FFFFFFFFFFFFFFF` max_size 守卫）。

**★ 【确证】** ⟹ `0x3FFFFFFFFFFFFFFF` 与 §7.95.5.2 在 `FUN_1405A0E30` 中观察到的**同一常量** ⟹ MSVC `std::vector<T>` 对 4 B 元素的 `max_size()`。

**★ ★ 【纠正】** ⟹ §7.95.4.3 推测 `FUN_1402834D0` 是「按 `nx × mode` 预分配」⟹ **本轮纠正** ⟹ 是 `std::vector<float>::resize`。

**★ 【推论】** ⟹ `FUN_1405A1C80` 调用 `resize(0)` 的必要性 ⟹ `Curve2` 常在栈上未初始化内存中构造 ⟹ `resize(0)` 会清空残留的 `begin`/`end`/`cap` ⟹ 否则析构会释放野指针。

---

### ★★ 对第九十五轮 `FUN_1405A0CA0` 签名的纠正

| 地址 | 指令 | 语义 |
|---|---|---|
| `0x1405A0CE4` | `mov rcx, r8` | `this = r8` |
| `0x1405A0CE7` | `call 0x1402834D0` | **`out->resize(nx × mode)`** |
| `0x1405A0D6F` | `mov r9, [r15]` | **`out->begin`** |
| `0x1405A0D84` | `mov [r9+rdx*4], ecx` | `out->begin[ch·i + c] = tmp[c]` |

**★ ★ ★ 【纠正】** ⟹ 第三个参数是 **`std::vector<float>* out`**（不是 §7.95.4.3 的 `float* out`）：

```c
void CurveData::batchEval(const std::vector<float>* xs /*rdx*/,
                          std::vector<float>*       out /*r8*/,
                          int                       mode /*r9d*/);
```

**★ 【推论】** ⟹ 输出经 `std::vector` + `resize` 返回 ⟹ **离线 / 非实时 API** ⟹ 与 `Curve2` 实时路径（栈上 RAII、零分配）形成明确对照。

**★ 【不变】** ⟹ 行主序输出、断言行 266、模块归属结论**全部保持不变**。

---

### ★★★ 15 个构造 ↔ 22 次求值

| # | 构造调用点 | 求值调用点 | 次数 |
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
| — | **（无对应构造）** | `0x14030105D`、`0x1403029F6`、`0x14063F0E1`、`0x1407B43F7`、`0x1407B4415` | **5** |

**★ 【统计】** ⟹ 15 个构造覆盖 **17 次求值**；另有 **5 次求值无对应 `FUN_1405A1C80` 调用**。

**★ ★ 【重要发现】** ⟹ 5 个无构造的求值点 ⟹ **【推导】** 三种可能：① `Curve2` 是更大结构的成员（构造函数被内联，`0x14030xxxx` / `manager.cc` 区域）② 存在第二个构造函数（本轮未定位）③ 跨函数传递。

**★ 【推论】** ⟹ `FUN_1405A1C80` **不是 `Curve2` 的唯一构造路径**。

---

### ★★★ 四种调用点模式

| 模式 | 代表调用点 | `mode` | `x` 来源 | 结果处理 |
|---|---|---|---|---|
| **A. 原地重映射** | `0x14063ED70` | `2`（外推） | `data[i]` | `data[i] = r` |
| **B. 累加求和** | `0x14081BFF5` | `3`（钳位） | `arr[i]` | `sum += r` |
| **C. 整数索引映射** | `0x1405885BA` | `0`（零填充） | `u64 → float` | `out[i] = r` |
| **D. 二维表遍历** | `0x14081C15C`、`0x14082FD0B` | `3`（钳位） | `table[i×j]` | 栈数组 / 合法性检查 |

**★ ★ 【确证】模式 C 的 MSVC `uint64_t → float` 转换序列**（`0x14058858B`–`0x1405885AF`）：

```c
float u64ToFloat(uint64_t v) {
    if ((int64_t)v >= 0) return (float)(int64_t)v;
    return (float)((v >> 1) | (v & 1)) * 2.0f;   // ★ 用 | 而非 +（保守近似，误差 < 2^-53）
}
```

**★ 【确证】模式 D 的合法性检查**（`0x14082FD0B`）⟹ `cvtss2sd xmm0,xmm0` / `call 0x14144B250` / `test eax,eax` ⟹ **【推测】** `FUN_14144B250` = `std::isfinite` / `isnan` / `fpclassify` ⟹ **曲线求值结果的数值合法性检查** ⟹ 与「实时路径必须防止 `NaN`」一致。

**★ 【推论】** ⟹ 22 个调用点只使用 `mode ∈ {0, 2, 3}` ⟹ **确无 `mode = 4`**（部分回答 §7.95.7 遗留项 11）。

---

### 对旧结论的纠正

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
| 9 | `CurveData::mode4 = 4` 在 `Curve2` 中无对应 | §7.95.7 | **★ 部分回答** ⟹ 只用 `{0, 2, 3}` |

---

### 本轮新增遗留项

1. **`Curve2` 的 `+0x44..+0x4F`（12 B）语义** ⟹ 由 `0x50` 对象大小推出；可能是第二组缓存 / 第二个 `CurveData*` 指针。
2. **`Curve2::field_18`（`+0x18`，`int32`）语义** ⟹ 构造置 0，全镜像无其他访问。
3. **`Curve2::scratch` 是否有非零 `resize` 的调用点** ⟹ 本轮未定位到 ⟹ 需全镜像扫描 `FUN_1402834D0` 调用点并筛选 `rcx` 落在 `Curve2` 对象内的情形。
4. **`FUN_14144B250` 的语义** ⟹ `double → int`，曲线结果合法性检查；**推测 `isfinite` / `isnan` / `fpclassify`**。
5. **★ 5 个无对应构造调用的求值点**（`0x14030105D`、`0x1403029F6`、`0x14063F0E1`、`0x1407B43F7`、`0x1407B4415`）⟹ `Curve2` 对象来源：成员变量（构造内联）/ 第二构造函数 / 跨函数传递。
6. **`FUN_1405A1C80` 的两个「两次求值」实例（`0x140403701`、`0x14081BCD7`）的确切语义** ⟹ 正向 + 反向？还是同一曲线两种 `mode`？
7. **`Curve2` 是否有拷贝构造 / 移动构造**。
8. **`FUN_1402834D0` 的 4 条 CHAININFO 成员的确切分段边界**。
9. **`FUN_140229A90` 的 3,257 个调用点分布** ⟹ 引擎中 `std::vector<float>` 的使用密度统计。
10. **`0x140402991` 调用点上下文** ⟹ `tools/ripfix.py` 对 `0x140402961` 无输出（工具边界问题），需重试。

---

### 本轮结论摘要

**★ ★ ★ 三个核心结论**：

1. **`Curve2` = `CurveData` 的实时视图 —— 假说确证** ⟹ 构造函数 `FUN_1405A1C80`（120 B，根 #8983）逐字段复制 `v1.begin`（`x`）/ `v2.begin`（`y`）/ `v1.size()`（`n`），断言 `src->mode == 1`（行 763 @ `com\eng\ipdata_pole_adata.cc`），`hint` 初值 `-1`。**O(1) 构造 + 惰性 `invdx` 初始化 + 零分配** ⟹ 实时线程可随时构造。

2. **`Curve2` 完整内存布局（`0x50` B）** ⟹ `+0x00` `std::vector<float> scratch`（24 B，构造 `resize(0)`，析构复用全局 `FUN_140229A90`）｜`+0x18` `int32 field_18`（置 0）｜`+0x20` `const float* x`｜`+0x28` `const float* y`｜`+0x30` `size_t n`｜`+0x38` `size_t hint`（`-1`）｜`+0x40` `float invdx`｜`+0x44..+0x4F` 12 B 未还原。

3. **「通用路径 / 实时路径」双实现模式进一步确证** ⟹ `CurveData::batchEval`（`FUN_1405A0CA0`）用 `std::vector<float>` + `resize` ⟹ **离线 API**；`Curve2::eval`（`FUN_14059FF90`）用栈上 RAII + 裸指针 + 缓存 ⟹ **实时 API**。**15 个构造调用点覆盖 17 次求值，另有 5 次求值无对应构造**；四种调用点模式覆盖 `mode ∈ {0, 2, 3}` 全部三个有效值。

**★ 附带成果** ⟹ `FUN_1402834D0` = `std::vector<float>::resize`（298 B，4 条 CHAININFO 成员，含 `0x3FFFFFFFFFFFFFFF` max_size 守卫）；`FUN_140229A90` = `std::vector<float>` 析构（108 B，**3,257 个调用点**）；`0x1405885AB` 的 MSVC `uint64_t → float` 转换序列；`FUN_14144B250` 曲线结果合法性检查（推测 `isfinite` / `isnan`）。

---

## 第九十七轮（2026-04）

### 本轮核心进展

第九十六轮留下三处不确定：① 5 个求值点无对应构造调用；② `Curve2` 的 `+0x44..+0x4F`（12 B）未还原；③ `FUN_14144B250` 语义未知。**本轮全部解决**，其中 ② 导致**对第九十六轮对象大小的修正**（`0x50` → `0x48`）。

---

### ★★★ `FUN_14144B250` = `std::isfinite(double)` 确证

| 项 | 值 |
|---|---|
| 范围 | `0x14144B250..0x14144B27A`（**43 B**） |
| `RUNTIME_FUNCTION` | **不在任何条目内**（无 unwind） |
| `int3` 填充 | `0x14144B27B`–`0x14144B27F`（5 B） |
| `call` / 栈帧 | **0 个 / 无**（纯叶函数） |
| 调用点 | **54 处** |
| 签名 | `int (double x /*xmm0*/)` |

```c
int isfinite(double x) {
    const uint64_t mag = (*(uint64_t*)&x) & 0x7FFFFFFFFFFFFFFFull;   // 清除符号位
    const uint64_t INF = 0x7FF0000000000000ull;
    return (int)((mag - INF) >> 63);
}
```

| `mag` 范围 | `mag − INF` | `>> 63` | 返回 | 语义 |
|---|---|---|---|---|
| `mag < 0x7FF0000000000000` | 负数 | `1` | **1** | 有限数 |
| `mag == 0x7FF0000000000000` | `0` | `0` | **0** | `±Inf` |
| `mag > 0x7FF0000000000000` | 正数 | `0` | **0** | `NaN` |

**★ 【确证】** ⟹ 54 个调用点 ⟹ **【推论】** ⟹ 引擎在数值关键路径上广泛防御 `NaN`/`Inf` ⟹ 印证 §7.95.1.4（「`ditherQuantize` 返回路径穷尽且无未定义行为，符合实时音频代码规范」）。

**★ ★ 【确证】`pcab_polynet` 的使用** ⟹ `0x14082FD0B`：`call FUN_14059FF90` → `movss [r12],xmm0` → `cvtss2sd` → **`call FUN_14144B250`** → `je 0x14082FF08` ⟹ **每次 `Curve2::eval` 后立即检查结果有限性**，非有限则跳错误处理。

---

### ★★★ `Curve2` 对象大小修正：`0x50` → **`0x48`（72 B）**

**★ ★ ★ 【确证】** ⟹ `manager.cc` 中**同一外层对象内嵌两个 `Curve2` 成员**：

```
1407b43e7  lea  rcx, [rbx + 0xc0]      ; ★★ Curve2 成员 #2
1407b43f7  call 0x14059ff90
1407b43ff  mulss xmm6, [rbx + 0x28]    ; × scale
1407b4408  lea  rcx, [rbx + 0x78]      ; ★★ Curve2 成员 #1
1407b4415  call 0x14059ff90
```

**★ 【推导】** ⟹ 两成员间距 `0xC0 − 0x78` = **`0x48`（72 B）** = `sizeof(Curve2)` ⟹ **数组元素间距是 `sizeof` 的精确度量**（第九十六轮的栈偏移差 `0x50` 只是上界）。

**★ ★ 【纠正】** ⟹ §7.96.2.2 的 `0x50` 与「`+0x44..+0x4F` 12 B 未还原」**作废** ⟹ 仅 4 B 对齐填充 ⟹ **无未还原字段**（除 `field_18`）。

```c
struct Curve2 {                              // ★ 0x48 B —— 本轮最终裁定
    /*+0x00*/ std::vector<float> scratch;    // 24 B：begin / end / cap
    /*+0x18*/ int32_t           field_18;    // 4 B（+0x1C 填充）★ 唯一未还原
    /*+0x20*/ const float*      x;           // 8 B ⟵ CurveData::v1.begin
    /*+0x28*/ const float*      y;           // 8 B ⟵ CurveData::v2.begin
    /*+0x30*/ size_t            n;           // 8 B ⟵ CurveData::v1.size()
    /*+0x38*/ size_t            hint;        // 8 B ⟵ 初值 -1
    /*+0x40*/ float             invdx;      // 4 B
    /*+0x44*/ uint8_t           pad[4];     // 4 B 对齐填充
};
```

---

### ★★★ 5 个「无构造」求值点最终归类

| 求值点 | 机制 | 证据 |
|---|---|---|
| `0x14063F0E1` | **同函数二次求值** | `lea rcx,[rsp+0x70]`（与 `0x14063ED44` 构造同栈偏移） |
| `0x1407B43F7` | **内嵌成员** | `lea rcx,[rbx+0xC0]` |
| `0x1407B4415` | **内嵌成员** | `lea rcx,[rbx+0x78]` |
| `0x14030105D` | **跨函数传递** | `mov rcx, rdx`（`rdx = r8`） |
| `0x1403029F6` | **跨函数传递** | `mov rcx, r9` |

**★ 【修正统计】** ⟹ 15 个构造调用点覆盖 **18 次求值**（3 个实例各 2 次：`0x140403701`、`0x14063ED44`、`0x14081BCD7`）；剩余 **4 次**分属内嵌成员（2）与跨函数传递（2）。

**★ ★ 【确证】`manager.cc` 外层对象布局片段**：

| 偏移 | 类型 | 字段 | 证据 |
|---|---|---|---|
| `+0x28` | `float` | `scale` | `1407b43ff mulss xmm6,[rbx+0x28]` |
| `+0x50` | 指针 | 外层对象本身 | `1407b43e3 mov rbx,[rsi+0x50]` |
| `+0x60` | 指针 | `rdi`（用途未还原） | `1407b43df mov rdi,[rsi+0x60]` |
| `+0x78` | **`Curve2`** | **曲线成员 #1** | `1407b4408 lea rcx,[rbx+0x78]` |
| `+0xC0` | **`Curve2`** | **曲线成员 #2** | `1407b43e7 lea rcx,[rbx+0xc0]` |
| `+0xC8` | `float` | 输入值（`xmm7`） | `1407b43ce movss xmm7,[rsi+0xc8]` |

**★ 【确证】输入钳位** ⟹ `1407b43ce movss xmm7,[rsi+0xc8]` / `1407b43d6 minss xmm7,xmm0` ⟹ `xmm7 = min(prev, cur)` ⟹ 参数平滑 / 限幅 ⟹ 结合 `mode = 3`（端点钳位）⟹ **双重钳位保护**。

**★ 【推导】** ⟹ 同一 `x` 先后送入两条曲线 ⟹ **【推测】** 对应「正向 / 反向」两条曲线（与 §7.92.3 的 `UParamPiecewiseLinearInterpolator` 双 `CurveData` 一致）。

---

### ★★★ `CachedCurveEntry`（128 B）缓存模式

```c
struct CachedCurveEntry {        // ★ 128 B（shl rdi, 7）
    /*+0x00..+0x1F*/  ...       // 32 B：未还原
    /*+0x20*/ float lastX;      // 上次输入
    /*+0x24*/ float lastY;      // 上次结果
    /*+0x28*/ uint8_t valid;    // 缓存有效标志（与外部 r15b 比较）
    /*+0x29..+0x7F*/  ...       // 87 B：未还原
};
```

```
1403029cb  shl      rdi, 7                      ; ★ 条目 128 B
1403029d4  ucomiss  xmm1, [rdi+rsi+0x20]        ; x vs e->lastX
1403029dd  jp       0x1403029e7                 ; ★ NaN ⟹ 重算
1403029df  jne      0x1403029e7                 ; 不等 ⟹ 重算
1403029e1  cmp      r15b, [r14+0x28]            ; e->valid == flag ?
1403029e5  je       0x140302a65                 ; 命中 ⟹ 跳过
1403029ed  movss    [rdi+rsi+0x20], xmm1        ; e->lastX = x
1403029f3  mov      rcx, r9                     ; ★ this = r9（跨函数）
1403029f6  call     0x14059ff90
1403029fb  movss    [rdi+rsi+0x24], xmm0        ; e->lastY = result
```

**★ ★ ★ 三层优化栈**：

```
第 1 层：Curve2::hint + invdx    ⟹ 段查找与斜率的摊销 O(1)
第 2 层：CachedCurveEntry        ⟹ 相同输入直接返回（跳过整个求值）
第 3 层：FUN_14059FF90           ⟹ 纯叶函数、无栈帧、无 unwind
```

**★ 【确证】NaN 感知比较** ⟹ `ucomiss` + `jp`（unordered）+ `jne` ⟹ `x` 为 `NaN` 时**必然重算** ⟹ **【推论】** 若 `x` 恒为 `NaN` 则每次重算 ⟹ 「不做无效缓存」的保守设计。

**★ 【确证】** ⟹ `e->valid` 与外部标志 `r15b` 比较 ⟹ **【推测】** 「曲线版本号 / 模式标识」⟹ 曲线或模式变更时缓存自动失效。

---

### 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `Curve2` 对象大小 = `0x50`（80 B） | §7.96.2.2 | **★ ★ 纠正** ⟹ `0x48`（72 B） |
| 2 | `Curve2` 的 `+0x44..+0x4F` 有 12 B 未还原 | §7.96.2.2 / §7.96.9 | **★ ★ 作废** ⟹ 仅 4 B 对齐填充 |
| 3 | `0x14063F0E1` 是「无构造」求值点 | §7.96.6 | **★ ★ 纠正** ⟹ 同函数二次求值 |
| 4 | 15 构造覆盖 17 次求值，5 次无构造 | §7.96.6 | **★ 修正** ⟹ 覆盖 **18** 次，**4** 次无构造 |
| 5 | `FUN_14144B250` 语义未知 | §7.96.7.4 | **★ ★ ★ 确证** ⟹ `std::isfinite(double)` |

---

### 本轮新增遗留项

1. **`Curve2::field_18`（`+0x18`，`int32`）语义** ⟹ 构造置 0，全镜像无其他访问 ⟹ **`Curve2` 唯一未还原字段**。
2. **`CachedCurveEntry`（128 B）的其余 100 B 字段**。
3. **`CachedCurveEntry::valid`（`+0x28`）与外部标志 `r15b` 的比较语义** ⟹ 推测为「曲线版本号 / 模式标识」。
4. **`0x14030105D` 处 `[this+0x1B0]` 指向的对象** ⟹ `+0x180`（float，存 `x`）/ `+0x184`（float，与结果比较）⟹ 推测为结果缓存 / 阈值对象。
5. **`manager.cc` 外层对象的完整布局** ⟹ `+0xC0` 处 `int32`（`1407b43c8`）语义未还原。
6. **`FUN_14059EEA0`（`0x14063F0AF` 的调用目标）语义** ⟹ 在 `Curve2` 求值循环之前调用。
7. **`FUN_14144B250`（`std::isfinite`）的 54 个调用点分布** ⟹ 数值防御的密度统计。
8. **`0x1403029F6` 所在函数的完整签名** ⟹ 已推导 `void f(Obj*, int idx, float x, Curve2*, uint8_t flag)`，需完整反汇编确认。

---

### 本轮结论摘要

**★ ★ ★ 三个核心结论**：

1. **`FUN_14144B250` = `std::isfinite(double)`** ⟹ 43 B 纯叶函数（无 `call`、无栈帧、无 unwind），54 个调用点 ⟹ `(bits & 0x7FFF…F) − 0x7FF0000000000000) >> 63`。`pcab_polynet` 在每次 `Curve2::eval` 后立即检查结果有限性 ⟹ **引擎在数值关键路径上主动防御 `NaN`/`Inf`**。

2. **`Curve2` 对象大小 = `0x48`（72 B），字段全部还原** ⟹ `manager.cc` 两个内嵌成员间距 `0xC0 − 0x78 = 0x48` ⟹ **第九十六轮的 `0x50` 与「12 B 未还原」被否定** ⟹ `+0x44..+0x47` 仅为 4 B 对齐填充 ⟹ 唯一未还原字段是 `field_18`（`+0x18`）。

3. **5 个「无构造」求值点全部归类** ⟹ `0x14063F0E1` = 同函数二次求值（配对表修正，15 构造覆盖 **18** 次求值）；`0x1407B43F7` / `0x1407B4415` = `manager.cc` 外层对象的**两个内嵌 `Curve2` 成员**（`+0xC0` / `+0x78`）；`0x14030105D` / `0x1403029F6` = **`Curve2*` 跨函数传递**（`rcx = r8` / `rcx = r9`）。

**★ 附带成果** ⟹ 「带缓存的曲线求值」模式（`CachedCurveEntry` 128 B：`+0x20 lastX` / `+0x24 lastY` / `+0x28 valid`，NaN 感知比较）⟹ **三层优化栈**（`hint`/`invdx` → 入口缓存 → 纯叶函数）；`manager.cc` 外层对象布局片段；`minss` 输入钳位 + `mode = 3` 的双重保护。

---

## 第九十八轮（2026-04）

### 本轮核心进展

曲线系统的最后一个主要缺口是 `FUN_1405A0770`（41 个调用点，引擎级单点批量求值）。本轮**完整还原其算法**，并顺带确证 `v2` 的索引公式、logY 变体的结构、两个 `std::vector<float>` 辅助函数。本轮同时**对第九十五轮的一处表格结论作出限定性纠正**。

---

### ★★★ `FUN_1405A0770` = `CurveData::evalAll`（549 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8949** |
| 范围 | `0x1405A0770..0x1405A0995`（**549 B**） |
| 成员条目 | **4 条**：`+0x40`、`0x1405A07B0+0xF0`、`0x1405A08A0+0xE3`、`0x1405A0983+0x12` |
| 调用点 | **41 处**（4 处 `jmp`：`0x14058E50C`、`0x14058E6E3`、`0x14058E723`、`0x1405935C5`） |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 **231** / **234**） |
| 签名 | `void (const CurveData* c /*rcx→rbx*/, float u /*xmm1→xmm6*/, std::vector<float>* out /*r8→r15*/, int mode4 /*r9d→r14d*/)` |

```c
void CurveData::evalAll(float u, std::vector<float>* out, int mode4) const {
    // ---- logY 分派 ----
    if (this->logY != 0) return curveEvalAllLogY(this, u, out, mode4);  // jmp 0x1405A09A0

    // ---- mode 检查 ----
    const int32_t ch = this->mode;
    if (ch == -1) goto L_assert_mode;                     // 行 231

    // ---- 输出准备 ----
    const size_t n1 = (this->v1.end - this->v1.begin) / 4;
    vectorResize(out, ch);                                // resize(通道数)

    // ---- n1 == 0 ----
    if (n1 == 0) {
        if ((this->v2.end - this->v2.begin)/4 != ch) goto L_assert_v2;   // 行 234
        if (mode4 == 0) { std::fill(out->begin, out->end, 0.0f); return; }
        ...
    }

    // ---- n1 >= 1 ----
    if (n1 <= 1) goto L_const;
    if (this->v1.begin[0] >= u) goto L_const;
    if (this->v1.begin[n1-1] < u) goto L_search;          // 越界 ⟹ 线性扫描

    // ---- u ∈ (x[0], x[n1-1]] ----
    size_t i = n1 - 2;
    if (mode4 == 3) {                                     // ★ 端点钳位
        vectorAssignRange(out, v2 + ch*(n1-1)*4, v2 + ch*n1*4);   // 最后一段
        return;
    }
    goto L_interp;

L_search:  // ★ 线性扫描（无索引缓存）
    { const float* p = &v1[n1-1] + 1; size_t i = 0;
      if (u >= *p) do { ++i; p += 4; } while (u >= *p); }

L_const:  // ★ 复制第一段
    vectorAssignRange(out, v2.begin, v2.begin + ch*4);    // 0x1405A0961

L_interp: {
    const float x0 = v1[i], x1 = v1[i+1];
    const float t = FUN_1405A1000(this, u, x0, x1);       // segmentT
    vectorResize(out, ch);
    if (ch == 0) return;
    const float oneMinusT = 1.0f - t;
    for (size_t col = 0; col < ch; ++col) {
        // ★ out[col] = (1-t)·v2[i·ch + col] + t·v2[(i+1)·ch + col]
        dst[col] = oneMinusT * v2[ch*i + col] + t * v2[ch*(i+1) + col];
    }
}
}
```

---

### ★★★ `v2` 索引公式独立确证

```
1405a0926  imul  rax, rdi              ; ch * i
1405a0931  add   rax, rbp              ; idx0 = ch*i + col
1405a0934  mulss xmm1, [r8 + rax*4]    ; (1-t) * v2[idx0]
1405a092a  imul  rcx, r9               ; ch * (i+1)
1405a093a  add   rcx, rbp              ; idx1 = ch*(i+1) + col
1405a0940  mulss xmm0, [r8 + rcx*4]    ; t * v2[idx1]
1405a0946  addss xmm1, xmm0
1405a094a  movss [rdx], xmm1           ; out[col]
```

**★ ★ ★ 【确证】** ⟹ **`v2` 索引 = `seg · mode + col`**（行主序）⟹ 与 §7.92.4.1 的 `FUN_1405A1100` 索引**完全一致** ⟹ **本轮独立确证**。

**★ 【确证】插值公式** ⟹ `out[col] = (1−t)·v2[i·ch + col] + t·v2[(i+1)·ch + col]` ⟹ **加权 lerp** ⟹ 与 `Curve2::eval`（§7.95.2.2）形式一致 ✓

---

### ★★★ `mode4` 三种取值

| `mode4` | 触发条件 | 实现 | 地址 |
|---|---|---|---|
| **0**（零填充） | `u < x[0]` | `std::fill(out, 0.0f)` | `0x1405A0816`–`0x1405A081C` |
| **3**（端点钳位） | `u ∈ (x[0], x[n1−1]]` 或 `n1 == 0` | `assign(v2[(n1−1)·ch .. n1·ch))` ⟹ **最后一段** | `0x1405A085A`–`0x1405A087D` |
| **其他**（含 2 外推） | 任意 | 线性插值（越界时线性扫描定位段） | `0x1405A08D2`–`0x1405A095C` |

**★ ★ 【确证】`mode4 == 3` 区间计算** ⟹ `first = v2 + (n1−1)·ch·4` / `last = v2 + n1·ch·4` ⟹ **恰好是最后一段的 `ch` 个值** ⟹ 端点钳位 = 所有通道取最后一个断点的值 ✓

**★ ★ 【确证】常量路径（`0x1405A0961`）** ⟹ `assign(v2.begin, v2.begin + ch·4)` ⟹ **复制第一段** ⟹ 用于「单断点」与「`u ≤ x[0]`」⟹ 与 `Curve2::eval` 的 `L_mode3`（`return y[0]`）语义一致 ✓

---

### ★★★ `FUN_1405A09A0` = logY 变体（761 B）

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8953** |
| 范围 | `0x1405A09A0..0x1405A0C99`（**761 B**） |
| 成员条目 | **5 条**：`+0x31`、`0x1405A09D1+0x16A`、`0x1405A0B3B+0x128`、`0x1405A0C63+0x24`、`0x1405A0C87+0x12` |
| 模块 | `com\eng\ipdata_pole_adata.cc`（断言行 **546** / **547** / **550**） |

**★ ★ 【确证】结构平行** ⟹ 前 30 条指令与 `FUN_1405A0770` **几乎逐条相同**（`logY` 检查 / `mode` 读取 / `mode == -1` / `n1` 计算 / `out->resize(ch)` / `n1 == 0` 断言）。

**★ ★ ★ 【确证】断言行号对比**：

| 断言语义 | `FUN_1405A0770` | `FUN_1405A09A0` | 行号差 |
|---|---|---|---|
| `mode != -1` | 行 **231**（`0xE7`） | 行 **547**（`0x223`） | **316** |
| `v2.size() == mode` | 行 **234**（`0xEA`） | 行 **550**（`0x226`） | **316** |
| `logY != 0` | — | 行 **546**（`0x222`） | — |

**★ ★ ★ 【推导】** ⟹ 两组断言**语义完全对应**，行号差**恒为 316** ⟹ **【推论】** ⟹ 源码中同一组断言被复制了两份 ⟹ **【推测】** ⟹ `template<bool LogY>` 的两次实例化 ⟹ **【结论】** ⟹ **`logY` 分支是模板实例化或代码复制的产物**，恒定行号差正是证据。

**★ ★ 【确证】单向分派** ⟹ `0x1405A0C75`（行 546）= `assert(logY != 0)` ⟹ `FUN_1405A09A0` **不尾跳回** `FUN_1405A0770`。

---

### ★★★ 两个辅助函数

#### `FUN_14024AD30` = `assign(first, last)` 转发桩（12 B）

```
14024ad30  sub  r8, rdx          ; last − first
14024ad33  sar  r8, 2            ; / 4 ⟹ 元素个数
14024ad37  jmp  0x140248da0      ; ★ 尾跳到实现
14024ad3c  int3 ×4               ; 填充
```

**★ 【确证】** ⟹ 不在任何 `RUNTIME_FUNCTION` 内 ⟹ **14 个调用点** ⟹ 签名 `(out, first, last)` ⟹ **【结论】** ⟹ = `std::vector<float>::assign(const float* first, const float* last)` 的编译器转发桩。

#### `FUN_1402A05D0` = `std::fill`（54 B，根 #1683）

```
1402a05e1  sub  rcx, rdi              ; end − begin
1402a05e4  add  rcx, 3
1402a05e8  shr  rcx, 2                ; ★ (end − begin + 3)/4 ⟹ 元素个数
1402a05ef  cmova rcx, rdx             ; begin > end ⟹ n = 0
```

**★ ★ 【结论】** ⟹ = `std::fill(v->begin, v->end, value)` ⟹ **不改变 size** ⟹ **4 个调用点**。

**★ ★ 【纠正】** ⟹ §7.97.3 推测零填充是 `assign(n, 0.0f)` ⟹ **本轮修正** ⟹ 是 `std::fill` ⟹ **【推导】** ⟹ 因已执行 `out->resize(ch)` ⟹ 编译器选择 `resize` + `fill` 组合（`out` 复用，避免重复分配）。

---

### ★★ 对 §7.95.3.1 的限定性纠正

| 求值入口 | 通道 | 查找算法 |
|---|---|---|
| `FUN_1405A0330`（473 B） | **单通道** | **二分查找** |
| `FUN_1405A0770`（549 B） | **多通道批量** | **线性扫描**（无缓存） |
| `FUN_14059FF90`（`Curve2`，307 B） | 单通道 | 线性扫描 + **索引缓存** |

**★ ★ 【纠正】** ⟹ §7.95.3.1 表格「`CurveData` 查找 = 二分」**需限定** ⟹ 仅单通道路径用二分 ⟹ 多通道批量路径用线性扫描。

**★ 【推论】** ⟹ `FUN_1405A0770` 的线性扫描**无索引缓存** ⟹ `CurveData` 路径不假设「参数单调连续变化」⟹ 与「`CurveData` 服务 GUI / 离线、`Curve2` 服务实时线程」的分工一致 ✓

---

### 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `CurveData` 查找 = 二分（无条件） | §7.95.3.1 | **★ ★ 限定** ⟹ 单通道二分 / 多通道线性扫描 |
| 2 | 零填充 = `assign(n, 0.0f)` | §7.97.3 | **★ ★ 纠正** ⟹ `std::fill` |
| 3 | `FUN_1405A0770` 内部算法未还原 | §7.95.4.5 | **★ ★ ★ 完整还原** |
| 4 | `v2` 索引公式 `seg·mode + col` | §7.92.4.1 | **★ ★ 独立确证** |
| 5 | `FUN_1405A09A0` 与 `FUN_1405A0770` 互为对偶 | 本轮初判 | **★ ★ 作废** ⟹ 单向分派 |
| 6 | `FUN_1405A1000` 的「第 5 个参数」 | §7.92.4.4 | **★ 作废** ⟹ 本轮确证调用点只传 4 个参数 |

---

### 本轮新增遗留项

1. **`FUN_1405A09A0`（logY 变体）的插值核心** ⟹ 本轮只还原前 30 条指令与三个断言；`logY` 的几何插值公式（`y0·(y1/y0)^t`）需展开 `0x1405A0A47`–`0x1405A0C63`。
2. **`FUN_1405A09A0` 的行 550 断言（`0x1405A0C87`）确切内容**。
3. **`FUN_140248DA0` 的完整语义** ⟹ `FUN_14024AD30` 的尾跳目标 ⟹ `std::vector<float>::assign(n, const float*)`。
4. **`FUN_1402A05D0`（`std::fill`）的 4 个调用点分布**。
5. **`FUN_1405A0770` 的 4 处 `jmp` 尾调用上下文** ⟹ `0x14058E50C`、`0x14058E6E3`、`0x14058E723`、`0x1405935C5`。
6. **`CurveData::v0`（`+0x00`，24 B）语义** ⟹ `FUN_1405A0770` 亦未访问（第八十八轮起遗留）。
7. **`mode4 = 4`（保留）在 `FUN_1405A0770` 中的实现** ⟹ 本轮只确认 0 / 3 / 其他三条路径；`mode4 == 4` 落入「其他」⟹ **【推论】** ⟹ 与外推共享同一代码路径 ⟹ 待验证。

---

### 本轮结论摘要

**★ ★ ★ 三个核心结论**：

1. **`FUN_1405A0770` = `CurveData::evalAll`（549 B，41 个调用点）完整还原** ⟹ `logY != 0` ⟹ 尾跳 `FUN_1405A09A0`；`mode == -1` ⟹ 断言（行 231）；`out->resize(mode)`；`n1 == 0` ⟹ 断言 `v2.size() == mode`（行 234）；`mode4 == 0` ⟹ `std::fill(out, 0.0f)`；`mode4 == 3` ⟹ `assign(v2[(n1−1)·ch .. n1·ch))`（最后一段）；常量路径 ⟹ `assign(v2[0 .. ch))`（第一段）；越界 ⟹ 线性扫描；插值 ⟹ `t = segmentT(c, u, x[i], x[i+1])` ⟹ `out[col] = (1−t)·v2[i·ch+col] + t·v2[(i+1)·ch+col]`。

2. **`v2` 索引公式 `seg · mode + col` 独立确证** ⟹ 由插值循环的 `imul rax, rdi` / `add rax, rbp` 直接得出 ⟹ 与 §7.92.4.1 的 `FUN_1405A1100` 索引**完全一致** ⟹ 插值公式与 `Curve2::eval` 同为加权 lerp。

3. **`logY` 分支是模板实例化 / 代码复制的产物** ⟹ `FUN_1405A09A0`（761 B，根 #8953，5 条 CHAININFO）与 `FUN_1405A0770` 前 30 条指令几乎逐条相同；两组断言语义对应且**行号差恒为 316**（231→547，234→550）⟹ **单向分派**（`FUN_1405A09A0` 内部断言 `logY != 0`，行 546）。

**★ 附带成果** ⟹ `FUN_14024AD30` = `std::vector<float>::assign(first, last)` 转发桩（3 指令 + 尾跳 `FUN_140248DA0`，14 调用点）；`FUN_1402A05D0` = `std::fill`（54 B，根 #1683，4 调用点）；**对 §7.95.3.1 的限定性纠正**；**§7.92.4.4 的「第 5 个参数」疑问作废**（本轮确证 `FUN_1405A1000` 调用点只传 4 个参数）。

---

## 第九十九轮（2026-04）

### 本轮核心进展

第九十八轮还原了线性路径 `FUN_1405A0770`，但 logY 变体 `FUN_1405A09A0` 的插值核心与 `FUN_1405A0E30` 的断言仍未展开。本轮全部完成，**曲线系统由此闭环**；并从性能角度解释了「`Curve2` 不实现 logY」这一设计决策。

---

### ★★★ `FUN_1405A1210` = `segmentLogY`（128 B）完整还原

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#8964** |
| 范围 | `0x1405A1210..0x1405A1290`（**128 B**） |
| 成员条目 | **3 条**：`+0x14`、`0x1405A1224+0x48`、`0x1405A126C+0x24` |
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

```c
float segmentLogY(const CurveData* c, float t, float x0, float x1, float y0, float y1) {
    if (c->logY == 0) goto L_assert_logY;              // 行 493
    if (x0 == x1) goto L_assert_x;                     // 行 505（NaN ⟹ 继续）
    if (y0 == 0.0f) return 0.0f;                       // NaN ⟹ 继续
    if (y1 == 0.0f) return 0.0f;
    const float ratio = y1 / y0;
    const float u     = (t - x0) / (x1 - x0);
    return powf(ratio, u) * y0;                        // call 0x14143C0A0
}
```

**★ ★ ★ 几何插值公式**：

$$y = y_0 \cdot \left(\frac{y_1}{y_0}\right)^{u}, \qquad u = \frac{t - x_0}{x_1 - x_0}$$

**★ ★ 【纠正】** ⟹ §7.92.4.6 记录「`y = y0·(y1/y0)^t`」⟹ **本轮纠正** ⟹ 指数是 **`u = (t − x0)/(x1 − x0)`**，非 `t` 本身 ⟹ 依据：`1405a1246 subss xmm1,xmm4` / `1405a124a subss xmm3,xmm4` / `1405a1252 divss xmm1,xmm3`。

**★ 【推导】** ⟹ 对数坐标下 $\log y = \log y_0 + u\cdot\log(y_1/y_0)$ ⟹ $y = y_0\cdot(y_1/y_0)^u$ ✓

**★ 【推导】** ⟹ `u` 用 `x0`/`x1` 线性计算 ⟹ `segmentLogY` **只处理 logY** ⟹ logX 由 `FUN_1405A1000`（`segmentT`）先行处理 ⟹ **logX 与 logY 正交组合** ⟹ 支持「四种组合」（线性 / 半对数-x / 半对数-y / 双对数）✓

**★ ★ 退化处理**：

| 条件 | 行为 | 地址 |
|---|---|---|
| `y0 == 0` | **返回 `0.0f`** | `0x1405A1237` |
| `y1 == 0` | **返回 `0.0f`** | `0x1405A1244` |
| `y0` / `y1` 为 `NaN` | **继续走 `powf`**（不降级） | `jp` @ `0x1405A1235` / `0x1405A1242` |

**★ ★ 【推导】** ⟹ 几何插值要求 `y0`/`y1` 同号且非零 ⟹ **隐式约束「logY 要求 y 值严格为正」** ⟹ 违反时**静默降级为 0** ⟹ **【推测】** 曲线编辑器在 logY 模式下应禁止 `y ≤ 0`。

**★ 【推论】** ⟹ `NaN` 输入产生 `NaN` 输出（不静默降级）⟹ 与 `FUN_14144B250`（`isfinite`）的主动检查形成互补（§7.97.1）。

---

### ★★★ `FUN_14143C0A0` = `powf` 确证

| 项 | 值 |
|---|---|
| 逻辑函数根 | **#31109** |
| 范围 | `0x14143C0A0..0x14143CF56`（**3,766 B**） |
| 成员条目 | 1 条（`+0xEB6`） |
| 调用点 | **69 处** |

```
14143c0b0  cmp     dword ptr [0x141602E30], 0    ; ★★ 数学快速路径开关
14143c0b7  jne     0x14143c856                  ; 快速路径
14143c0bd  punpckldq xmm1, xmm0                 ; ★ 打包两个 float 参数
```

**★ ★ ★ 【确证】** ⟹ = **`powf(float, float)`** ⟹ 四条依据：① `0x141602E30` 数学快速路径开关；② `punpckldq` 打包双参数；③ 3,766 B 完整实现；④ 69 个调用点。

**★ ★ 【推论】** ⟹ `0x141602E30` 是**全局数学精度配置** ⟹ **【推测】** 离线精确 / 实时快速 ⟹ 与「通用路径 / 实时路径」双实现模式一致。

---

### ★★★ `FUN_1405A09A0` logY 插值核心

**★ ★ ★ 【确证】逐通道调用 `segmentLogY`**：

```
1405a0a9c  imul  rax, rbp              ; ch · (i+1)
1405a0aad  imul  rdx, rsi              ; ch · i
1405a0ab1  add   rax, rdi              ; idx1 = ch·(i+1) + col
1405a0ab4  add   rdx, rdi              ; idx0 = ch·i + col
1405a0ab7  movss xmm0, [rcx+rax*4]     ; y1
1405a0abc  movss [rsp+0x28], xmm0      ; 第 6 参数
1405a0ac2  movss xmm1, [rcx+rdx*4]     ; y0
1405a0aca  movss [rsp+0x20], xmm1      ; 第 5 参数
1405a0ad3  call  0x1405a1210           ; ★ segmentLogY
1405a0adb  movss [rax+rdi*4], xmm0     ; out[col]
```

**★ ★ 【确证】** ⟹ `v2` 索引 = `seg·mode + col` ⟹ **与线性路径（§7.98.3.5）完全一致** ✓

**★ ★ 【确证】控制流与线性路径逐条对应**：

| 分支 | `FUN_1405A0770`（线性） | `FUN_1405A09A0`（logY） |
|---|---|---|
| 常量 / 端点入口 | `0x1405A07F4` | `0x1405A0A15` |
| 零填充（`std::fill`） | `0x1405A0816` | `0x1405A0A37` |
| 越界线性扫描 | `0x1405A08A0` | `0x1405A0BB4` |
| `mode4 == 3` 分派 | `0x1405A08BE` | `0x1405A0BD5` |
| **插值核心** | `0x1405A08D2`（**内联**） | `0x1405A0A90`（**`call segmentLogY`**） |

---

### ★★★ 性能对比 —— 解释 `Curve2` 为何不实现 logY

| 路径 | 每通道操作 | `call` 次数 | 相对成本 |
|---|---|---|---|
| **线性**（`FUN_1405A0770`） | 2 `mulss` + 1 `addss` | **0** | **1×** |
| **logY**（`FUN_1405A09A0`） | 2 `divss` + **`powf`**（3,766 B） | **2** | **~50–100×** |

**★ ★ ★ 【推论】** ⟹ logY 慢 1–2 个数量级 ⟹ **完整解释了「实时线程的 `Curve2` 不实现 logY」**（§7.95.3.1）✓✓✓

**★ ★ 设计闭环**：

| 维度 | `CurveData`（通用） | `Curve2`（实时） |
|---|---|---|
| 查找 | 二分 / 线性扫描 | 线性 + 索引缓存 |
| 插值 | 线性 **或 logY**（`powf`） | **仅线性** |
| 缓存 | 无 | `hint` + `invdx` |
| 容器 | `std::vector` | 裸指针 |
| unwind | 有 | 无（纯叶函数） |
| 成本 | 高（logY 时 ~50–100×） | 低（1×） |
| 用途 | GUI / 离线 / 参数加载 | **实时音频线程** |

---

### ★★★ `FUN_1405A0E30` 的四个断言

| 地址 | 行号 | 触发条件 | 语义 |
|---|---|---|---|
| `0x1405A0FBE` | **99**（`0x63`） | `accn == 0` | 第二遍循环，累加器为空 |
| `0x1405A0FD0` | — | `call 0x14022BFB0` | **抛 `std::length_error`** |
| `0x1405A0FD6` | **91**（`0x5B`） | **`v == 0`** | **★ 1-based 索引约束** |
| `0x1405A0FE8` | **97**（`0x61`） | 未展开 | 推测为 `acc` 索引越界 |

**★ 【确证】** ⟹ 全部四个断言的 `__FILE__` = `0x140064FE0` = `"com\eng\ipdata_pole_adata.cc"` ✓

**★ 【确证】** ⟹ `0x14022BFB0` = MSVC `std::_Xlength_error()` ⟹ §7.95.5.2 的 `0x3FFFFFFFFFFFFFFF` 守卫确实抛 `std::length_error` ✓

---

### ★★★ 曲线系统七个入口汇总

| 入口 | 大小 | 调用点 | 通道 | 查找 | 插值 | 实时 |
|---|---|---|---|---|---|---|
| `FUN_14059FF60` | 43 B | **271** | 单 | 委托 | 委托 | — |
| `FUN_1405A0330` | 473 B | 9 | 单 | **二分** | 线性 / logY | — |
| `FUN_1405A0770` | 549 B | **41** | 多 | 线性扫描 | **内联线性** | — |
| `FUN_1405A09A0` | 761 B | — | 多 | 线性扫描 | **`powf` 几何** | — |
| `FUN_1405A0CA0` | 398 B | 3 | 多 | 委托 | 批量 | — |
| `FUN_1405A1C80` | 120 B | 15 | — | — | 构造 | ✓ |
| `FUN_14059FF90` | 307 B | **22** | 单 | 线性 + 缓存 | **内联线性** | ✓ |

**★ 断言行号汇总**（全部 @ `com\eng\ipdata_pole_adata.cc`）：91 / 97 / 99 / 231 / 234 / 266 / 493 / 505 / 546 / 547 / 550 / 763。

---

### 对旧结论的纠正

| # | 旧结论 | 出处 | 本轮裁定 |
|---|---|---|---|
| 1 | `FUN_1405A1210` 参数顺序推测 | §7.92.4.6 | **★ ★ ★ 逐槽位确证** |
| 2 | `y = y0·(y1/y0)^t` | §7.92.4.6 | **★ ★ 纠正** ⟹ 指数是 `u = (t−x0)/(x1−x0)` |
| 3 | `FUN_14143C0A0` 语义未知 | — | **★ ★ ★ 确证** ⟹ `powf` |
| 4 | `FUN_1405A0E30` 的 `0x1405A0FD6` / `0x1405A0FBE` 未展开 | §7.95.5.4 | **★ ★ 已解决** ⟹ 行 91 / 99 |
| 5 | `FUN_1405A09A0` 插值核心未还原 | §7.98.9 | **★ ★ 已解决** ⟹ 逐通道 `call segmentLogY` |

---

### 本轮新增遗留项

1. **`FUN_1405A0E30` 的行 97 断言（`0x1405A0FE8`）确切内容** ⟹ 推测为 `acc` 索引越界。
2. **`FUN_1405A0E30` 的第二个参数（`rdx→r15`）语义** ⟹ 全函数未见读取，**疑似未使用参数**。
3. **`FUN_1405A0E30` 第二遍循环（`0x1405A0F19`–`0x1405A0F33`）之后的处理**。
4. **`0x141602E30`（数学快速路径开关）的全部读取点** ⟹ 哪些数学函数受其控制；开关的设置者。
5. **`FUN_14143C0A0`（`powf`）的 69 个调用点分布**。
6. **`FUN_1405A0510`（`FUN_1405A0330` 的 logY 分支目标）完整语义** ⟹ 与 `FUN_1405A09A0` 的关系。
7. **`FUN_1405A1100`（`curveDataIsConstantPerColumn`，263 B）的完整实现**。
8. **`CurveData::v0`（`+0x00`，24 B）语义** ⟹ 七个入口均未访问（第八十八轮起遗留）。
9. **`logX` 的实现位置** ⟹ 本轮确证 `segmentLogY` 只处理 logY；logX 由 `FUN_1405A1000`（`segmentT`）处理 ⟹ **需展开 `FUN_1405A1000` 确认 logX 分支**。
10. **`Curve2` 是否支持 logX** ⟹ `FUN_14059FF90` 用 `subss`/`mulss` 纯线性 ⟹ **【推论】** ⟹ 不支持 ⟹ 待验证。

---

### 本轮结论摘要

**★ ★ ★ 三个核心结论**：

1. **`FUN_1405A1210` = `segmentLogY` 完整还原** ⟹ 几何插值 $y = y_0 \cdot (y_1/y_0)^u$，$u = (t-x_0)/(x_1-x_0)$ ⟹ 两条断言（行 493 `logY != 0` / 行 505 `x0 != x1`）⟹ `y0 == 0` 或 `y1 == 0` ⟹ **静默返回 0**（NaN 感知比较，`NaN` 不降级）⟹ 6 个参数的栈槽换算逐位确证。

2. **`FUN_14143C0A0` = `powf` 确证** ⟹ 3,766 B，69 个调用点 ⟹ 入口读 `0x141602E30`（**数学快速路径开关**）⟹ **【推论】** 引擎有全局数学精度配置（推测离线精确 / 实时快速）。

3. **性能对比完整解释了 `Curve2` 为何不实现 logY** ⟹ 线性路径每通道 2 `mulss` + 1 `addss`（**0 次 `call`**）；logY 路径每通道 2 `divss` + **`powf`**（**2 次 `call`**）⟹ **慢 1–2 个数量级** ⟹ 实时线程的 `Curve2` 只实现线性插值 ⟹ **「通用路径 / 实时路径」双实现模式的设计闭环**。

**★ 附带成果** ⟹ `FUN_1405A0E30` 的四个断言（行 91 / 97 / 99 + `length_error`）⟹ **曲线系统七个入口全部还原**（271 / 9 / 41 / — / 3 / 15 / 22 个调用点）⟹ **§7.92.4.6 的指数参数纠正**（`u` 而非 `t`）。

---
