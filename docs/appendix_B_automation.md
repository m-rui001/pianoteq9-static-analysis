# 附录 B：自动化接口全集（JSON-RPC / RT 黑板 / OSC / HTTP）

> 本附录由 `work/out/strings_inventory.md` 第 3 章导出，地址为 **RVA**（exe ImageBase = `0x140000000`）。
> 「实时线程」列标记为「是」的方法在音频线程内执行（签名以 `RT:` 前缀标注）。


> **重要补充（第 37 个方法）**：`abCopy()` **不在**下方 36 条签名表（`0x4fe40`–`0x508ac`）中。
> 它以**内联、无 NUL 结尾的字面量**存放于 **RVA `0x4be710`**（9 字节 `abCopy()`，其后紧跟代码
> `48 89 45 b0` = `mov [rbp-0x50], rax`），因此 NUL 结尾字符串扫描会漏掉它。
> 官方示例脚本 `doc_jsonrpc_example.py`（资源包内嵌）中有 `rpc("abCopy")` 调用，证实其为真实 RPC 方法。
>
> 同时 `ABCopy` 也作为**引擎内部 RT 黑板动作**存在（`com\eng\rtblackboard.hh`，RVA `0x37068`）——
> 即同一操作在 RPC 层与引擎层各有一个入口。

### 3.1 方法签名（Pianoteq 9.exe，共 36 条）

| RVA | 文件偏移 | 节 | LEA引用 | 字符串 |
|---|---|---|---|---|
| `0x4fe88` | `0x4f288` | .text | 0 | `getInfo()` |
| `0x4fec0` | `0x4f2c0` | .text | 0 | `getPerfInfo()` |
| `0x4fef4` | `0x4f2f4` | .text | 0 | `quit()` |
| `0x4ff58` | `0x4f358` | .text | 0 | `randomizeParameters(amount=1.0)` |
| `0x4ffd0` | `0x4f3d0` | .text | 0 | `getListOfPresets(preset_type="full")` |
| `0x4fff8` | `0x4f3f8` | .text | 1 | `activate(serial,device_name)` |
| `0x500b0` | `0x4f4b0` | .text | 0 | `loadPreset(name, bank="", preset_type="full")` |
| `0x50100` | `0x4f500` | .text | 0 | `savePreset(name, bank, preset_type="full")` |
| `0x50168` | `0x4f568` | .text | 0 | `deletePreset(name, bank, preset_type="full")` |
| `0x501c0` | `0x4f5c0` | .text | 0 | `resetPreset()` |
| `0x501d0` | `0x4f5d0` | .text | 0 | `nextPreset()` |
| `0x501e0` | `0x4f5e0` | .text | 0 | `prevPreset()` |
| `0x501f0` | `0x4f5f0` | .text | 0 | `nextInstrument()` |
| `0x50208` | `0x4f608` | .text | 0 | `prevInstrument()` |
| `0x50238` | `0x4f638` | .text | 0 | `abSwitch()` |
| `0x50294` | `0x4f694` | .text | 0 | `undo()` |
| `0x502b4` | `0x4f6b4` | .text | 0 | `redo()` |
| `0x50300` | `0x4f700` | .text | 0 | `RT:getParameters()` |
| `0x50448` | `0x4f848` | .text | 0 | `RT:setParameters(list=[])` |
| `0x504f0` | `0x4f8f0` | .text | 0 | `loadMidiFile(path)` |
| `0x50530` | `0x4f930` | .text | 0 | `saveMidiFile(path)` |
| `0x50570` | `0x4f970` | .text | 1 | `RT:midiSend(bytes=[])` |
| `0x505a8` | `0x4f9a8` | .text | 1 | `getMetronome()` |
| `0x505e0` | `0x4f9e0` | .text | 1 | `setMetronome(enabled=null, bpm=null, volume_db=null, timesig=null, accentuate=null)` |
| `0x50670` | `0x4fa70` | .text | 1 | `loadFile(path)` |
| `0x506a8` | `0x4faa8` | .text | 1 | `getSequencerInfo()` |
| `0x506d8` | `0x4fad8` | .text | 1 | `midiPlay()` |
| `0x50700` | `0x4fb00` | .text | 1 | `midiStop()` |
| `0x50728` | `0x4fb28` | .text | 1 | `midiPause()` |
| `0x50750` | `0x4fb50` | .text | 1 | `midiRewind()` |
| `0x50778` | `0x4fb78` | .text | 1 | `midiRecord()` |
| `0x507b0` | `0x4fbb0` | .text | 1 | `midiSeek(seconds)` |
| `0x507e0` | `0x4fbe0` | .text | 1 | `panic()` |
| `0x50828` | `0x4fc28` | .text | 1 | `getAudioDeviceInfo()` |
| `0x50870` | `0x4fc70` | .text | 0 | `getListOfAudioDevices()` |
| `0x508ac` | `0x4fcac` | .text | 0 | `list()` |

### 3.2 方法名清单（去参数）

| # | 方法名 | 实时线程 | 签名 RVA |
|---|---|---|---|
| 1 | `getInfo` |  | `0x4fe88` |
| 2 | `getPerfInfo` |  | `0x4fec0` |
| 3 | `quit` |  | `0x4fef4` |
| 4 | `randomizeParameters` |  | `0x4ff58` |
| 5 | `getListOfPresets` |  | `0x4ffd0` |
| 6 | `activate` |  | `0x4fff8` |
| 7 | `loadPreset` |  | `0x500b0` |
| 8 | `savePreset` |  | `0x50100` |
| 9 | `deletePreset` |  | `0x50168` |
| 10 | `resetPreset` |  | `0x501c0` |
| 11 | `nextPreset` |  | `0x501d0` |
| 12 | `prevPreset` |  | `0x501e0` |
| 13 | `nextInstrument` |  | `0x501f0` |
| 14 | `prevInstrument` |  | `0x50208` |
| 15 | `abSwitch` |  | `0x50238` |
| 16 | `undo` |  | `0x50294` |
| 17 | `redo` |  | `0x502b4` |
| 18 | `getParameters` | 是 | `0x50300` |
| 19 | `setParameters` | 是 | `0x50448` |
| 20 | `loadMidiFile` |  | `0x504f0` |
| 21 | `saveMidiFile` |  | `0x50530` |
| 22 | `midiSend` | 是 | `0x50570` |
| 23 | `getMetronome` |  | `0x505a8` |
| 24 | `setMetronome` |  | `0x505e0` |
| 25 | `loadFile` |  | `0x50670` |
| 26 | `getSequencerInfo` |  | `0x506a8` |
| 27 | `midiPlay` |  | `0x506d8` |
| 28 | `midiStop` |  | `0x50700` |
| 29 | `midiPause` |  | `0x50728` |
| 30 | `midiRewind` |  | `0x50750` |
| 31 | `midiRecord` |  | `0x50778` |
| 32 | `midiSeek` |  | `0x507b0` |
| 33 | `panic` |  | `0x507e0` |
| 34 | `getAudioDeviceInfo` |  | `0x50828` |
| 35 | `getListOfAudioDevices` |  | `0x50870` |
| 36 | `list` |  | `0x508ac` |

**与任务给定清单的对照**：

- 已确认存在：`getAudioDeviceInfo`, `getInfo`, `getListOfPresets`, `getParameters`, `list`, `loadMidiFile`, `loadPreset`, `midiSend`, `setMetronome`, `setParameters`
- **未在 JSON-RPC 签名表中找到**：`abCopy`。
  替代发现：JSON-RPC 中只有 `abSwitch()`；而 `ABCopy` 出现在另一命名空间——**RT 黑板动作名**（`com\eng\rtblackboard.hh`，exe RVA `0x37068`，被引用 3 次）。

### 3.3 RT 黑板动作名（非 JSON-RPC，引擎内部命令）

`com\eng\rtblackboard.hh` / `com\eng\midimsg.hh` 附近：

| RVA | 引用 | 动作名 |
|---|---|---|
| `0x36fc8` | 3 | `LoadPreset` |
| `0x36fd8` | 3 | `ResetPreset` |
| `0x36fe8` | 3 | `NextPreset` |
| `0x36ff8` | 3 | `PrevPreset` |
| `0x37008` | 3 | `NextInstrument` |
| `0x37018` | 3 | `PrevInstrument` |
| `0x37028` | 5 | `Undo` |
| `0x37030` | 5 | `Redo` |
| `0x37038` | 5 | `Randomize` |
| `0x37048` | 3 | `SelectTuningRootNote` |
| `0x37060` | 3 | `Compare` |
| `0x37068` | 3 | `ABCopy` |
| `0x37070` | 4 | `TransposeNextOctave` |
| `0x37088` | 4 | `TransposePrevOctave` |
| `0x370a0` | 4 | `TransposeNextSemitone` |
| `0x370b8` | 4 | `TransposePrevSemitone` |
| `0x370d0` | 4 | `TransposeReset` |
| `0x570a0` | 2 | `SetParameterSoft` |
| `0x570b8` | 2 | `IncParameter` |
| `0x570c8` | 2 | `DecParameter` |
| `0x570d8` | 3 | `MidiRewind` |
| `0x570e8` | 3 | `MidiPlaylistPrev` |
| `0x57100` | 3 | `MidiPlaylistNext` |
| `0x57118` | 3 | `MidiRecord` |
| `0x57128` | 3 | `MidiStop` |
| `0x57138` | 3 | `MidiPause` |
| `0x57148` | 3 | `MidiPlay` |
| `0x57158` | 2 | `MidiRepeat` |
| `0x57168` | 2 | `MidiStepNext` |
| `0x57178` | 2 | `MidiStepPrev` |
| `0x57188` | 3 | `MidiRecallLast` |

### 3.4 本地 HTTP / OSC 端点

除 `/jsonrpc` 外，二进制内还有两套端点命名空间：

**Pianoteq 9.exe**

| RVA | 文件偏移 | 节 | LEA引用 | 字符串 |
|---|---|---|---|---|
| `0x15bb8` | `0x14fb8` | .text | 0 | `/user_area` |
| `0x15bc8` | `0x14fc8` | .text | 0 | `/registration` |
| `0x2fc10` | `0x2f010` | .text | 0 | `/pianoteq_news` |
| `0x37908` | `0x36d08` | .text | 2 | `/pianoteq` |
| `0x37918` | `0x36d18` | .text | 1 | `/bug_report` |
| `0x3a1c0` | `0x395c0` | .text | 1 | `/tutorials?product=pianoteq` |
| `0x3a1e0` | `0x395e0` | .text | 0 | `/instrument_list` |
| `0x3a1f8` | `0x395f8` | .text | 1 | `/free_stuff` |
| `0x4f388` | `0x4e788` | .text | 0 | `/preset/load` |
| `0x4f398` | `0x4e798` | .text | 0 | `/pianoteq/preset/load` |
| `0x4f3b0` | `0x4e7b0` | .text | 0 | `/pianoteq/quit` |
| `0x4fd78` | `0x4f178` | .text | 0 | `/info` |
| `0x4fd80` | `0x4f180` | .text | 0 | `/hello` |
| `0x56270` | `0x55670` | .text | 1 | `/support` |
| `0x58308` | `0x57708` | .text | 2 | `/Off` |
| `0x593b8` | `0x587b8` | .text | 1 | `/purchase` |
| `0x613c8` | `0x607c8` | .text | 0 | `/pianoteq/internal_ping` |
| `0x613f8` | `0x607f8` | .text | 0 | `/event/noteon` |
| `0x61408` | `0x60808` | .text | 0 | `/event/noteoff` |
| `0x61418` | `0x60818` | .text | 0 | `/event/all_sound_off` |
| `0x61430` | `0x60830` | .text | 0 | `/internal_ping` |
| `0x61474` | `0x60874` | .text | 0 | `/print` |
| `0x61490` | `0x60890` | .text | 0 | `/status` |
| `0x61498` | `0x60898` | .text | 0 | `/quit` |
| `0x614a0` | `0x608a0` | .text | 1 | `/preset/current` |
| `0x614b0` | `0x608b0` | .text | 1 | `/preset/list` |
| `0x614d4` | `0x608d4` | .text | 1 | `/set` |
| `0x614e0` | `0x608e0` | .text | 2 | `/param/` |
| `0x65838` | `0x64c38` | .text | 0 | `/activation_help?product=pianoteq` |
| `0x77338` | `0x76738` | .text | 1 | `/user_manual` |
| `0x77348` | `0x76748` | .text | 0 | `/faq?product=pianoteq` |
| `0x77380` | `0x76780` | .text | 1 | `/upgrade` |
| `0x77390` | `0x76790` | .text | 1 | `/check_version` |

**Pianoteq 9.vst3plugin**

| RVA | 文件偏移 | 节 | LEA引用 | 字符串 |
|---|---|---|---|---|
| `0x15810` | `0x14c10` | .text | 0 | `/pianoteq_news` |
| `0x259f8` | `0x24df8` | .text | 2 | `/pianoteq` |
| `0x25a08` | `0x24e08` | .text | 1 | `/bug_report` |
| `0x28340` | `0x27740` | .text | 0 | `/user_area` |
| `0x2c9b0` | `0x2bdb0` | .text | 0 | `/registration` |
| `0x2faa0` | `0x2eea0` | .text | 1 | `/support` |
| `0x404d8` | `0x3f8d8` | .text | 1 | `/purchase` |
| `0x44e60` | `0x44260` | .text | 1 | `/free_stuff` |
| `0x47f48` | `0x47348` | .text | 0 | `/activation_help?product=pianoteq` |
| `0x4b33c` | `0x4a73c` | .text | 2 | `/Off` |
| `0x53ae0` | `0x52ee0` | .text | 1 | `/tutorials?product=pianoteq` |
| `0x53b00` | `0x52f00` | .text | 0 | `/instrument_list` |
| `0x64dd0` | `0x641d0` | .text | 0 | `/pianoteq/internal_ping` |
| `0x64e00` | `0x64200` | .text | 0 | `/event/noteon` |
| `0x64e10` | `0x64210` | .text | 0 | `/event/noteoff` |
| `0x64e20` | `0x64220` | .text | 0 | `/event/all_sound_off` |
| `0x64e38` | `0x64238` | .text | 0 | `/internal_ping` |
| `0x64e7c` | `0x6427c` | .text | 0 | `/print` |
| `0x64e98` | `0x64298` | .text | 0 | `/status` |
| `0x64ea0` | `0x642a0` | .text | 0 | `/quit` |
| `0x64ea8` | `0x642a8` | .text | 0 | `/preset/load` |
| `0x64eb8` | `0x642b8` | .text | 1 | `/preset/current` |
| `0x64ec8` | `0x642c8` | .text | 1 | `/preset/list` |
| `0x64eec` | `0x642ec` | .text | 1 | `/set` |
| `0x64ef8` | `0x642f8` | .text | 2 | `/param/` |
| `0x740c0` | `0x734c0` | .text | 1 | `/user_manual` |
| `0x740d0` | `0x734d0` | .text | 0 | `/faq?product=pianoteq` |
| `0x74108` | `0x73508` | .text | 1 | `/upgrade` |
| `0x74118` | `0x73518` | .text | 1 | `/check_version` |

分组解读：

- **内嵌 Web 服务（本地 UI）**：`/info`、`/hello`、`/jsonrpc`、`/status`、`/print`、`/quit`
- **OSC**：`/preset/load`、`/pianoteq/preset/load`、`/pianoteq/quit`、`/preset/current`、`/preset/list`、`/set`、`/param/`、`/param/*/*`、`/event/noteon`、`/event/noteoff`、`/event/all_sound_off`、`/internal_ping`、`/pianoteq/internal_ping`
- **官网跳转（相对路径，拼接到 `http://www.modartt.com`）**：`/user_area`、`/registration`、`/purchase`、`/upgrade`、`/check_version`、`/support`、`/faq?product=pianoteq`、`/user_manual`、`/tutorials?product=pianoteq`、`/free_stuff`、`/instrument_list`、`/pianoteq_news`、`/bug_report`、`/activation_help?product=pianoteq`

