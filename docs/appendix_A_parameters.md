# 附录 A：参数注册表（312 个槽位）

来源：`FUN_1405db680`（VA `0x1405db680`，43,743 B）中 324 个注册调用点，
由 `work/param_extract.py` **符号执行**提取（字符串字面量、内联 SSO 构造、RIP 相对常数均已还原）。

字段含义：
- `类型`：描述符 `+0x98` 的枚举（1=常规、**4=Fine**、其余见 §6.2.1）
- `组缩写` / `组显示名`：描述符 `+0x48` / `+0x68`（**参数组/父参数**；带族别名时被别名表覆盖）
- `乐器族别名`：`FUN_1405db650` 登记的 `族列表 => 别名显示名`

| 槽位 | 缩写 | 显示名 | 类型 | 组缩写 | 组显示名 | 乐器族别名 |
|---|---|---|---|---|---|---|
| 0 (0x0) | `INVALID` | INVALID | 13 |  |  |  |
| 14 (0xe) | `Celes` | Celeste Pedal | 1 |  |  |  |
| 15 (0xf) | `PinchH` | Pinch Harmonic Pedal | 1 |  |  |  |
| 16 (0x10) | `Gliss` | Glissando Pedal | 1 |  |  |  |
| 17 (0x11) | `Mozart` | Mozart Rail | 1 |  |  |  |
| 18 (0x12) | `Thunder` | Thunder Pedal | 1 |  |  |  |
| 19 (0x13) | `RevSus` | Reversed Sustain | 1 |  |  |  |
| 20 (0x14) | `PBend` | Pitch Bend | 1 |  |  |  |
| 21 (0x15) | `AfTouch` | Aftertouch | 1 |  |  |  |
| 22 (0x16) | `Bow` | Bow | 1 |  |  |  |
| 23 (0x17) | `Fret` | Fret | 1 |  |  |  |
| 24 (0x18) | `Volum` | Volume | 1 |  |  |  |
| 25 (0x19) | `VolumF` | Volume Fine | 4 | Volum | Volume |  |
| 26 (0x1a) | `EffGain` | Post Effect Gain | 1 |  |  |  |
| 27 (0x1b) | `StWidth` | Stereo Width | 1 |  |  |  |
| 28 (0x1c) | `Diap` | Diapason | 1 |  |  |  |
| 29 (0x1d) | `Detune` | Detune | 4 |  |  |  |
| 30 (0x1e) | `Stretch` | Octave Stretching | 1 | Octave Stretch. | Octave Stretching |  |
| 31 (0x1f) | `StchPt` | Stretch Points | 4 |  |  |  |
| 32 (0x20) | `InhRou` | Stretch tuning roughness | 1 |  |  |  |
| 33 (0x21) | `Unis` | Unison | 1 | Unis | Unison Width |  |
| 34 (0x22) | `UnisF` | Unison Fine | 4 | Unis | Unison Width |  |
| 35 (0x23) | `UnisB` | Unison Balance | 1 |  |  |  |
| 36 (0x24) | `UnisBF` | Unison Balance Fine | 4 | UnisB | Unison Balance |  |
| 37 (0x25) | `Smear` | Smear | 1 |  |  |  |
| 38 (0x26) | `DirSnd` | Direct Sound | 1 | Direct Sound Duration | Direct Sound Duration |  |
| 39 (0x27) | `DirSF` | Direct Sound Fine | 4 | Direct Sound Duration | Direct Sound Duration |  |
| 40 (0x28) | `Cond` | Condition | 1 |  |  |  |
| 41 (0x29) | `CondS` | Condition Seed | 2 |  |  |  |
| 42 (0x2a) | `Virt` | Virtuosity | 1 |  |  |  |
| 43 (0x2b) | `HardMin` | Hammer Hardness Piano | 1 | Hard. Piano | Hammer Hardness Piano | vibra;xylo;celeste=>Mallet Hardness Piano; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Piano |
| 44 (0x2c) | `HarMinF` | Hammer Hardness Piano Fine | 4 | Hard. Piano | Hammer Hardness Piano |  |
| 45 (0x2d) | `HardMed` | Hammer Hardness Mezzo | 1 | Hard. Mezzo | Hammer Hardness Mezzo | vibra;xylo;celeste=>Mallet Hardness Mezzo; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Mezzo |
| 46 (0x2e) | `HarMedF` | Hammer Hardness Mezzo Fine | 4 | Hard. Mezzo | Hammer Hardness Mezzo |  |
| 47 (0x2f) | `HardMax` | Hammer Hardness Forte | 1 | Hard. Forte | Hammer Hardness Forte | vibra;xylo;celeste=>Mallet Hardness Forte; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Forte |
| 48 (0x30) | `HarMaxF` | Hammer Hardness Forte Fine | 4 | Hard. Forte | Hammer Hardness Forte |  |
| 49 (0x31) | `HardBst` | Hammer Hardness | 1 | Hard. | Hammer Hardness | vibra;xylo;celeste=>Mallet Hardness; harp;guitar;harpsichord;sawtooth=>Plucking Brightness |
| 50 (0x32) | `HarBstF` | Hammer Hardness Fine | 4 | Hard. | Hammer Hardness |  |
| 51 (0x33) | `Prof` | Profil | 6 | Profile | Spectrum Profile |  |
| 52 (0x34) | `ProfF` | Profil Fine | 5 | Profile | Spectrum Profile |  |
| 53 (0x35) | `Hammer` | Hammer Noise | 1 |  |  | vibra;xylo;celeste=>Mallet Noise; harp;guitar;harpsichord;sawtooth=>Plucking Noise |
| 54 (0x36) | `HammerF` | Hammer Noise Fine | 4 | Hammer | Hammer Noise |  |
| 55 (0x37) | `StrikeP` | Strike Point | 1 |  |  | harp;guitar;harpsichord=>Plucking Point |
| 56 (0x38) | `StrikeP` | Strike Point Fine | 4 | StrikeP | Strike Point |  |
| 57 (0x39) | `HamT` | Hammer Tone | 1 |  |  | vibra;xylo;celeste=>Mallet Tone; harp;guitar;harpsichord;sawtooth=>Plucking Noise Tone |
| 58 (0x3a) | `HamTF` | Hammer Tone Fine | 4 | Hammer Tone | Hammer Noise Tone |  |
| 59 (0x3b) | `PinchHP` | Pinch Harmonic Point | 1 |  |  |  |
| 60 (0x3c) | `PinchHPF` | Pinch Harmonic Point Fine | 4 |  |  |  |
| 61 (0x3d) | `Charact` | Character | 1 |  |  |  |
| 62 (0x3e) | `CharacF` | Character Fine | 4 | Charact | Character |  |
| 63 (0x3f) | `BloomE` | Blooming Energy | 1 |  |  |  |
| 64 (0x40) | `BloomEF` | Blooming Energy Fine | 4 |  |  |  |
| 65 (0x41) | `BloomI` | Blooming Inertia | 1 |  |  |  |
| 66 (0x42) | `BloomIF` | Blooming Inertia Fine | 4 |  |  |  |
| 67 (0x43) | `PickS` | Pickup Symmetry | 1 |  |  |  |
| 68 (0x44) | `PickSF` | Pickup Symmetry Fine | 4 | PickS | Pickup Symmetry |  |
| 69 (0x45) | `PickD` | Pickup Distance | 1 |  |  |  |
| 70 (0x46) | `PickDF` | Pickup Distance Fine | 4 | PickD | Pickup Distance |  |
| 71 (0x47) | `ClvMicL` | Clavinet Low Mic | 1 |  |  | eguitar=>Guitar Low Pickup |
| 72 (0x48) | `ClvMicH` | Clavinet High Mic | 1 |  |  | eguitar=>Guitar High Pickup |
| 73 (0x49) | `ClavAB` | Clavinet AB | 3 |  |  |  |
| 74 (0x4a) | `ClavCD` | Clavinet CD | 3 |  |  |  |
| 75 (0x4b) | `ClavBril` | Clavinet Brilliant | 3 |  |  |  |
| 76 (0x4c) | `ClavTreb` | Clavinet Treble | 3 |  |  |  |
| 77 (0x4d) | `ClavMed` | Clavinet Medium | 3 |  |  |  |
| 78 (0x4e) | `ClavSoft` | Clavinet Soft | 3 |  |  |  |
| 79 (0x4f) | `SoftLv` | Soft Level | 1 |  |  |  |
| 80 (0x50) | `Imped` | Impedance | 1 |  |  | sawtooth=>Decay |
| 81 (0x51) | `ImpedF` | Impedance Fine | 4 | Imped | Impedance |  |
| 82 (0x52) | `Cutoff` | Impedance Cutoff | 1 | Cutoff | Impedance Cutoff | sawtooth=>Decay Cutoff |
| 83 (0x53) | `CutF` | Impedance Cutoff Fine | 4 | Cutoff | Impedance Cutoff |  |
| 84 (0x54) | `QFact` | Q Factor | 1 | Slope | Impedance Slope | sawtooth=>Decay Slope |
| 85 (0x55) | `QFactF` | Q Factor Fine | 4 | Slope | Impedance Slope |  |
| 86 (0x56) | `Length` | String Length | 1 |  |  | sawtooth=>Harmonicity |
| 87 (0x57) | `LengthF` | Strings Length Fine | 4 | Length | String Length |  |
| 88 (0x58) | `Sympa` | Sympathetic Resonance | 1 |  |  |  |
| 89 (0x59) | `SympaF` | Sympathetic Resonance Fine | 4 | SympaRes | Sympathetic Resonance |  |
| 90 (0x5a) | `Duplex` | Duplex Scale Resonance | 1 |  |  | bluethner=>Aliquot Strings |
| 91 (0x5b) | `DuplexF` | Duplex Scale | 4 |  |  | bluethner=>Aliquot Strings |
| 92 (0x5c) | `InMix` | External Audio Mix | 1 |  |  |  |
| 93 (0x5d) | `InTone` | External Audio Tone | 1 |  |  |  |
| 94 (0x5e) | `Quad` | Quadratic Effect | 1 |  |  |  |
| 95 (0x5f) | `QuadF` | Quadratic Effect Fine | 4 | Quad | Quadratic Effect |  |
| 96 (0x60) | `Dyn` | Dynamics | 1 |  |  |  |
| 97 (0x61) | `DynF` | Dynamics Fine | 4 | Dyn | Dynamics |  |
| 98 (0x62) | `SndC` | Sound Speed | 1 |  |  |  |
| 99 (0x63) | `Lid` | Lid Position | 1 |  |  |  |
| 100 (0x64) | `LidSw` | Lid | 3 |  |  |  |
| 101 (0x65) | `ActionOn` | Action Noises Switch | 3 | Action Swicth | Action Noises Switch |  |
| 102 (0x66) | `HTinNois` | Hammer Tine Noise | 1 |  |  | electric=>Hammer Reed Noise |
| 103 (0x67) | `HTinNoisF` | Hammer Tine Noise Fine | 4 | HTinNois | Hammer Tine Noise |  |
| 104 (0x68) | `AftSens` | Aftertouch Sensitivity | 1 |  |  |  |
| 105 (0x69) | `AftSensF` | Aftertouch Sensitivity Fine | 4 | AftSens | Aftertouch Sensitivity |  |
| 106 (0x6a) | `DampNois` | Damper Noise | 1 |  |  | clavinet=>Hammer Stickiness; tines=>Damper Tine Noise; harp=>Damping Noise; guitar=>Damping Noise; eguitar=>Damping Noise |
| 107 (0x6b) | `DampNoisF` | Damper Noise Fine | 4 | DampNois | Damper Noise |  |
| 108 (0x6c) | `FeltThck` | Felt Thickness | 1 |  |  |  |
| 109 (0x6d) | `DampPos` | Damper Position | 1 |  |  |  |
| 110 (0x6e) | `DampPosF` | Damper Position Fine | 4 | DampPos | Damper Position |  |
| 111 (0x6f) | `DampLast` | Last Damper | 1 |  |  |  |
| 112 (0x70) | `Mute` | Mute | 1 |  |  |  |
| 113 (0x71) | `MuteF` | Mute Fine | 4 |  |  |  |
| 114 (0x72) | `AttkE` | Attack Envelope | 1 |  |  |  |
| 115 (0x73) | `AttkF` | Attack Fine | 4 |  |  |  |
| 116 (0x74) | `AttkEB` | Bounce Envelope | 1 |  |  |  |
| 117 (0x75) | `AttkFB` | Bounce Envelope Fine | 4 |  |  |  |
| 118 (0x76) | `Regis` | Harpsichord Register | 7 |  |  |  |
| 119 (0x77) | `RegisL` | Harpsichord Register Level | 6 |  |  |  |
| 120 (0x78) | `RegisD` | Harpsichord Register Detune | 6 |  |  |  |
| 121 (0x79) | `RegisB` | Harpsichord Register Buff | 7 |  |  |  |
| 122 (0x7a) | `PSnd` | Pedal Noise | 1 |  |  | guitar=>Misc. Finger Noises; eguitar=>Misc. Finger Noises |
| 123 (0x7b) | `KSnd` | Key Release Noise | 1 | Key Rel. Noise | Key Release Noise |  |
| 124 (0x7c) | `KSndF` | Key Release Noise Fine | 4 | Key Rel. Noise | Key Release Noise |  |
| 125 (0x7d) | `RDur` | Damping Duration | 1 |  |  |  |
| 126 (0x7e) | `RDurF` | Damping Duration Fine | 4 | RDur | Damping Duration |  |
| 127 (0x7f) | `Diato` | Diatonic Mode Switch | 2 |  |  |  |
| 128 (0x80) | `KbRng` | Keyboard Range Switch | 3 |  |  |  |
| 129 (0x81) | `GFing` | Guitar easy fingering | 3 |  |  |  |
| 130 (0x82) | `Legato` | Guitar Legato | 2 |  |  |  |
| 131 (0x83) | `GBody` | Guitar Body | 1 |  |  |  |
| 132 (0x84) | `RevrbOn` | Reverb Switch | 3 |  |  |  |
| 133 (0x85) | `RevDur` | Reverb Duration | 1 |  |  |  |
| 134 (0x86) | `RevM` | Reverb Mix | 1 |  |  |  |
| 135 (0x87) | `RevDim` | Room Dimensions | 1 |  |  |  |
| 136 (0x88) | `RevDel` | Reverb Pre-delay | 1 |  |  |  |
| 137 (0x89) | `RevEarl` | Reverb Early Reflections | 1 |  |  |  |
| 138 (0x8a) | `RevTon` | Reverb Tone | 1 |  |  |  |
| 139 (0x8b) | `RevCut` | Reverb Highpass Cutoff | 1 |  |  |  |
| 140 (0x8c) | `RevEnv` | Reverb Envelope | 1 |  |  |  |
| 141 (0x8d) | `RevRes` | Reverb Resampling | 1 |  |  |  |
| 142 (0x8e) | `MBOn` | Bounce Switch | 3 |  |  |  |
| 143 (0x8f) | `MBDel` | Bounce Delay | 1 |  |  |  |
| 144 (0x90) | `MBSync` | Bounce Sync | 3 |  |  |  |
| 145 (0x91) | `MBSyncS` | Bounce Sync Speed | 2 |  |  |  |
| 146 (0x92) | `MBVelS` | Bounce Velocity Sensitivity | 1 |  |  |  |
| 147 (0x93) | `MBAccel` | Bounce Delay Loss | 1 |  |  |  |
| 148 (0x94) | `MBVelL` | Bounce Velocity Loss | 1 |  |  |  |
| 149 (0x95) | `MBHuma` | Bounce Humanization | 1 |  |  |  |
| 150 (0x96) | `Eff` | Effect | 12 |  |  |  |
| 151 (0x97) | `Trem` | Tremolo | 12 |  |  |  |
| 152 (0x98) | `Wah` | Wah | 12 |  |  |  |
| 153 (0x99) | `Chor` | Chorus | 12 |  |  |  |
| 154 (0x9a) | `Flan` | Flanger | 12 |  |  |  |
| 155 (0x9b) | `Pha` | Phaser | 12 |  |  |  |
| 156 (0x9c) | `Nois` | Noise | 12 |  |  |  |
| 157 (0x9d) | `Amp` | Amp | 12 |  |  |  |
| 158 (0x9e) | `Fuzz` | Fuzz | 12 |  |  |  |
| 159 (0x9f) | `Del` | Delay | 12 |  |  |  |
| 160 (0xa0) | `Comp` | Compressor | 12 |  |  |  |
| 161 (0xa1) | `Cmp2` | Compressor2 | 12 |  |  |  |
| 162 (0xa2) | `Equ3` | EQ3 | 12 |  |  |  |
| 163 (0xa3) | `Switch` | Switch | 3 |  |  |  |
| 164 (0xa4) | `Sync` | Sync Switch | 3 |  |  |  |
| 165 (0xa5) | `SS` | Sync Speed | 2 |  |  |  |
| 166 (0xa6) | `Param` | Param | 6 |  |  |  |
| 167 (0xa7) | `TremDept` | Tremolo Depth | 1 |  |  |  |
| 168 (0xa8) | `TremRate` | Tremolo Rate | 1 |  |  |  |
| 169 (0xa9) | `TremMono` | Tremolo Mono Switch | 3 | TremMono | Tremolo Mono Switch |  |
| 170 (0xaa) | `TremLfoSh` | Tremolo Lfo Shape | 1 |  |  |  |
| 171 (0xab) | `TremLfoSk` | Tremolo Lfo Skew | 1 |  |  |  |
| 172 (0xac) | `WahMix` | Wah Mix | 1 |  |  |  |
| 173 (0xad) | `WahPedal` | Wah Pedal | 1 |  |  |  |
| 174 (0xae) | `WahThr` | Wah Threshold | 1 |  |  |  |
| 175 (0xaf) | `WahRate` | Wah Rate | 1 |  |  |  |
| 176 (0xb0) | `WahDep` | Wah Depth | 1 |  |  |  |
| 177 (0xb1) | `ChorMix` | Chorus Mix | 1 |  |  |  |
| 178 (0xb2) | `ChorRate` | Chorus Rate | 1 |  |  |  |
| 179 (0xb3) | `ChorDept` | Chorus Depth | 1 |  |  |  |
| 180 (0xb4) | `ChorSpac` | Chorus Stereo | 1 |  |  |  |
| 181 (0xb5) | `FlanDel` | Flanger Delay | 1 |  |  |  |
| 182 (0xb6) | `FlanMix` | Flanger Mix | 1 |  |  |  |
| 183 (0xb7) | `FlanRate` | Flanger Rate | 1 |  |  |  |
| 184 (0xb8) | `FlanDept` | Flanger Depth | 1 |  |  |  |
| 185 (0xb9) | `FlanSpac` | Flanger Stereo | 1 |  |  |  |
| 186 (0xba) | `FlanFb` | Flanger Feedback | 1 |  |  |  |
| 187 (0xbb) | `PhaPedal` | Phaser Pedal | 1 |  |  |  |
| 188 (0xbc) | `PhaMix` | Phaser Mix | 1 |  |  |  |
| 189 (0xbd) | `PhaSpr` | Phaser Spread | 1 |  |  |  |
| 190 (0xbe) | `PhaFb` | Phaser Feedback | 1 |  |  |  |
| 191 (0xbf) | `PhaStg` | Phaser Nb Stage | 1 |  |  |  |
| 192 (0xc0) | `PhaRate` | Phaser Rate | 1 |  |  |  |
| 193 (0xc1) | `PhaInt` | Phaser Intensity | 1 |  |  |  |
| 194 (0xc2) | `NsdB` | Noise dB | 1 |  |  |  |
| 195 (0xc3) | `NsCdB` | Noise Crackle dB | 1 |  |  |  |
| 196 (0xc4) | `NsCDe` | Noise Crackle Density | 1 |  |  |  |
| 197 (0xc5) | `NsDu` | Noise Dust | 1 |  |  |  |
| 198 (0xc6) | `AirL` | Air Lows | 1 |  |  |  |
| 199 (0xc7) | `AirH` | Air High | 1 |  |  |  |
| 200 (0xc8) | `CbMix` | Combo Mix | 1 |  |  |  |
| 201 (0xc9) | `CbDrv` | Combo Drive | 1 |  |  |  |
| 202 (0xca) | `CbTLow` | Combo Tone Bass | 1 |  |  |  |
| 203 (0xcb) | `CbTMed` | Combo Tone Midrange | 1 |  |  |  |
| 204 (0xcc) | `CbTTrb` | Combo Tone Treble | 1 |  |  |  |
| 205 (0xcd) | `FzMix` | Fuzz Mix | 1 |  |  |  |
| 206 (0xce) | `FzLvl` | Fuzz Level | 1 |  |  |  |
| 207 (0xcf) | `FzDst` | Fuzz Disto | 1 |  |  |  |
| 208 (0xd0) | `DelMix` | Delay Mix | 1 |  |  |  |
| 209 (0xd1) | `DelPol` | Delay Polarity | 3 |  |  |  |
| 210 (0xd2) | `DelTime` | Delay Time | 1 |  |  |  |
| 211 (0xd3) | `DelFb` | Delay Feedback | 1 |  |  |  |
| 212 (0xd4) | `DelTone` | Delay Tone | 1 |  |  |  |
| 213 (0xd5) | `DelPing` | Delay Ping-Pong | 1 |  |  |  |
| 214 (0xd6) | `CompMix` | Compressor Mix | 1 |  |  |  |
| 215 (0xd7) | `CompR` | Compressor Ratio | 1 |  |  |  |
| 216 (0xd8) | `CompThr` | Compressor Threshold | 1 |  |  |  |
| 217 (0xd9) | `CompKn` | Compressor Knee | 1 |  |  |  |
| 218 (0xda) | `CompAtt` | Compressor Attack | 1 |  |  |  |
| 219 (0xdb) | `CompRel` | Compressor Release | 1 |  |  |  |
| 220 (0xdc) | `CompGain` | Compressor Makeup Gain | 1 |  |  |  |
| 221 (0xdd) | `Cmp2Mix` | Compressor2 Mix | 1 |  |  |  |
| 222 (0xde) | `Cmp2R` | Compressor2 Ratio | 1 |  |  |  |
| 223 (0xdf) | `Cmp2Thr` | Compressor2 Threshold | 1 |  |  |  |
| 224 (0xe0) | `Cmp2Att` | Compressor2 Attack | 1 |  |  |  |
| 225 (0xe1) | `Cmp2Rel` | Compressor2 Release | 1 |  |  |  |
| 226 (0xe2) | `Cmp2Gain` | Compressor2 Makeup Gain | 1 |  |  |  |
| 227 (0xe3) | `PEQ1F` | EQ Freq 1 | 1 |  |  |  |
| 228 (0xe4) | `PEQ1Q` | EQ Q 1 | 1 |  |  |  |
| 229 (0xe5) | `PEQ1G` | EQ Gain 1 | 1 |  |  |  |
| 230 (0xe6) | `PEQ1T` | EQ Type 1 | 1 |  |  |  |
| 231 (0xe7) | `PEQ1B` | EQ Switch 1 | 1 |  |  |  |
| 232 (0xe8) | `PEQ2F` | EQ Freq 2 | 1 |  |  |  |
| 233 (0xe9) | `PEQ2Q` | EQ Q 2 | 1 |  |  |  |
| 234 (0xea) | `PEQ2G` | EQ Gain 2 | 1 |  |  |  |
| 235 (0xeb) | `PEQ2T` | EQ Type 2 | 1 |  |  |  |
| 236 (0xec) | `PEQ2B` | EQ Switch 2 | 1 |  |  |  |
| 237 (0xed) | `PEQ3F` | EQ Freq 3 | 1 |  |  |  |
| 238 (0xee) | `PEQ3Q` | EQ Q 3 | 1 |  |  |  |
| 239 (0xef) | `PEQ3G` | EQ Gain 3 | 1 |  |  |  |
| 240 (0xf0) | `PEQ3T` | EQ Type 3 | 1 |  |  |  |
| 241 (0xf1) | `PEQ3B` | EQ Switch 3 | 1 |  |  |  |
| 242 (0xf2) | `PEQ4F` | EQ Freq 4 | 1 |  |  |  |
| 243 (0xf3) | `PEQ4Q` | EQ Q 4 | 1 |  |  |  |
| 244 (0xf4) | `PEQ4G` | EQ Gain 4 | 1 |  |  |  |
| 245 (0xf5) | `PEQ4T` | EQ Type 4 | 1 |  |  |  |
| 246 (0xf6) | `PEQ4B` | EQ Switch 4 | 1 |  |  |  |
| 247 (0xf7) | `PEQ5F` | EQ Freq 5 | 1 |  |  |  |
| 248 (0xf8) | `PEQ5Q` | EQ Q 5 | 1 |  |  |  |
| 249 (0xf9) | `PEQ5G` | EQ Gain 5 | 1 |  |  |  |
| 250 (0xfa) | `PEQ5T` | EQ Type 5 | 1 |  |  |  |
| 251 (0xfb) | `PEQ5B` | EQ Switch 5 | 1 |  |  |  |
| 252 (0xfc) | `LimOn` | Limiter Switch | 3 |  |  |  |
| 253 (0xfd) | `LimSharp` | Limiter Sharpness | 1 | Limiter Sharp. | Limiter Sharpness |  |
| 254 (0xfe) | `LimThr` | Limiter Threshold | 1 | Limiter Thresh. | Limiter Threshold |  |
| 255 (0xff) | `LimGain` | Limiter Gain | 1 |  |  |  |
| 256 (0x100) | `nfxLfoSh` | NFX Lfo Shape | 1 |  |  |  |
| 257 (0x101) | `nfxLfoSk` | NFX Lfo Skew | 1 |  |  |  |
| 258 (0x102) | `nfxLfoRt` | NFX Lfo Rate | 1 |  |  |  |
| 259 (0x103) | `nfxLfoP` | NFX Lfo Phase | 1 |  |  |  |
| 260 (0x104) | `nfxLfoPL` | NFX Lfo Phase Locked | 3 |  |  |  |
| 261 (0x105) | `nfxOnset` | NFX Onset Duration | 1 |  |  |  |
| 262 (0x106) | `nfxOnsetF` | NFX Onset Duration Fine | 1 |  |  |  |
| 263 (0x107) | `nfxVibC` | NFX Vibrato | 1 |  |  |  |
| 264 (0x108) | `nfxVibCF` | NFX Vibrato Fine | 1 |  |  |  |
| 265 (0x109) | `nfxVibB` | NFX Vibrato Offset | 1 |  |  |  |
| 266 (0x10a) | `nfxTrmD` | NFX Tremolo Depth | 1 |  |  |  |
| 267 (0x10b) | `nfxTrmDF` | NFX Tremolo Depth Fine | 1 |  |  |  |
| 268 (0x10c) | `nfxTrmP` | NFX Tremolo Phase | 1 |  |  |  |
| 269 (0x10d) | `nfxMono` | NFX Monophonic | 3 | Monophonic | Monophonic mode |  |
| 270 (0x10e) | `nfxLega` | NFX Monophonic Legato | 3 | Legato | Legato |  |
| 271 (0x10f) | `nfxPorta` | NFX Monophonic Portamento | 1 | Porta | Portamento |  |
| 272 (0x110) | `nfxPrtCR` | NFX Monophonic Portamento Constant Rate | 3 | PortaCR | Portamento Constant Rate |  |
| 273 (0x111) | `MetrSw` | Metronome Switch | 3 |  |  |  |
| 274 (0x112) | `MetrBpm` | Metronome BPM | 1 |  |  |  |
| 275 (0x113) | `MetrVol` | Metronome Volume | 1 |  |  |  |
| 276 (0x114) | `RecP` | Pedal recall | 3 |  |  |  |
| 277 (0x115) | `WallDist` | Wall distance | 1 |  |  |  |
| 278 (0x116) | `WallRefl` | Wall reflection | 1 |  |  |  |
| 279 (0x117) | `Mic` | Mic | 8 |  |  |  |
| 280 (0x118) | `Bus` | Bus | 11 |  |  |  |
| 281 (0x119) | `MicGC` | Mic Level Compensation | 3 | Mic Level Comp. | Mic Level Compensation |  |
| 282 (0x11a) | `MicDC` | Mic Delay Compensation | 3 | Mic Delay Comp. | Mic Delay Compensation |  |
| 283 (0x11b) | `MicOn` | Mic Switch | 3 |  |  |  |
| 284 (0x11c) | `ProxC` | Mic Proximity Effect Compensation | 3 |  |  |  |
| 285 (0x11d) | `X` | X | 1 | X | X position |  |
| 286 (0x11e) | `Y` | Y | 1 | Y | Y position |  |
| 287 (0x11f) | `Z` | Z | 1 | Z | Z position |  |
| 288 (0x120) | `Azim` | Azimuth | 1 |  |  |  |
| 289 (0x121) | `Elev` | Elevation | 1 |  |  |  |
| 290 (0x122) | `Bus` | Bus | 10 |  |  |  |
| 291 (0x123) | `Volume` | Volume | 1 |  |  |  |
| 292 (0x124) | `Pan` | Pan | 1 |  |  |  |
| 293 (0x125) | `RevPolL` | Reverse Left Polarity | 2 |  |  |  |
| 294 (0x126) | `RevPolR` | Reverse Right Polarity | 2 |  |  |  |
| 295 (0x127) | `DelayL` | Delay Left | 1 |  |  |  |
| 296 (0x128) | `DelayR` | Delay Right | 1 |  |  |  |
| 297 (0x129) | `Solo` | Solo | 2 |  |  |  |
| 298 (0x12a) | `Mute` | Mute | 2 |  |  |  |
| 299 (0x12b) | `Volume` | Volume | 1 |  |  |  |
| 300 (0x12c) | `Pan` | Pan | 1 |  |  |  |
| 301 (0x12d) | `Head` | Head | 6 |  |  |  |
| 302 (0x12e) | `HeadDiam` | Head Diameter | 1 |  |  |  |
| 303 (0x12f) | `HeadAngl` | Head Angle | 1 |  |  |  |
| 304 (0x130) | `Equ` | Equalizer | 4 |  |  |  |
| 305 (0x131) | `EquOn` | Equalizer Switch | 3 |  |  |  |
| 306 (0x132) | `ResEqu` | Resonance Equalizer | 4 |  |  |  |
| 307 (0x133) | `ResDur` | Resonance Duration | 4 |  |  |  |
| 308 (0x134) | `Vel` | Velocity | 4 |  |  |  |
| 309 (0x135) | `VelO` | Velocity Offset | 1 |  |  |  |
| 310 (0x136) | `VelOF` | Velocity Offset Fine | 4 | VelO | Velocity Offset |  |
| 311 (0x137) | `OffVel` | Note-Off Velocity | 4 |  |  |  |
| 312 (0x138) | `SusVel` | Sustain Velocity | 4 |  |  |  |
| 313 (0x139) | `AftVel` | Aftertouch Velocity | 4 |  |  |  |
| 314 (0x13a) | `GVelSw` | Global Velocity Switch | 3 |  |  |  |
| 315 (0x13b) | `GVel` | Global Velocity | 4 |  |  |  |
| 316 (0x13c) | `GOffVel` | Global Note-Off Velocity | 4 |  |  |  |
| 317 (0x13d) | `GSusVel` | Global Sustain Velocity | 4 |  |  |  |
| 318 (0x13e) | `DmpVT` | Damper Velocity Threshold | 1 |  |  |  |
| 319 (0x13f) | `MorpW` | Ingredient Weight | 6 |  |  |  |
| 320 (0x140) | `LayrW` | Layer Weight | 6 |  |  |  |
| 321 (0x141) | `Morph` | Morphing | 1 |  |  |  |
| 322 (0x142) | `Smooth` | Smooth Morphing | 3 |  |  |  |
| 323 (0x143) | `mid` | mid | 1 |  |  |  |
| 324 (0x144) | `Ctrl` | Ctrl | 4 |  |  |  |

共 312 个槽位。

## A.9 `ParamDesc` 的 `kind` 与 `id` 完整映射

本节由 `FUN_1405db680`（43,744 B / 9,817 条指令 / 324 个注册调用点）的完整反汇编核验得出。

### A.9.1 `ParamDesc` 布局（0xA0 = 160 B）

由 `FUN_1405efe00`（208 B）与 `FUN_1405db450`（16 B）联合确定：

```c
// FUN_1405db450(Registry *r /*rcx*/, size_t i /*rdx*/) -> ParamDesc*
//   lea rax, [rdx + rdx*4]    ->  5*i
//   shl rax, 5                ->  160*i
//   add rax, qword ptr [rcx]  ->  base + 160*i
// ==> sizeof(ParamDesc) = 0xA0 = 160 B

struct ParamDesc {            // 0xA0
    int32_t     flag;         // +0x00   init() 置 0
    std::string abbrev_copy;  // +0x08   init() 内自赋值副本
    std::string display_copy; // +0x28   init() 内自赋值副本
    std::string abbrev;       // +0x48   缩写（init5 时被跨乐器改名缩写覆盖）
    std::string display;      // +0x68   显示名（init5 时被跨乐器改名显示名覆盖）
    std::string s3;           // +0x88
    std::string s4;           // +0xA8   slot 0 用作内部参数显示名
    std::string s5;           // +0xC8
    std::string s6;           // +0xE8   slot 0 用作内部参数缩写
    std::string s7;           // +0x108
    int64_t     n;            // +0x138  slot 0 置 1
    int32_t     kind;         // +0x98   <<< 参数类型枚举
    int32_t     id;           // +0x9C   <<< 多维标志
};
```

`std::string` 为 0x20 B SSO 布局（`+0x00` buf / `+0x10` size / `+0x18` capacity，堆分配阈值 15）。

### A.9.2 两条注册路径与四个辅助函数

| 函数 | 大小 | 调用次数 | x64 签名 |
|---|---|---|---|
| `FUN_1405efe00` | 208 B | **271** | `init(d, abbrev, display, kind /*r9d*/, id /*[rsp+0x28]*/)` |
| `FUN_1405efd90` | 112 B | **53** | `init5(d, abbrev, display, ren /*r9*/, s4 /*[rsp+0x28]*/, kind /*[rsp+0x30]*/, id /*[rsp+0x38]*/)` |
| `FUN_1405db450` | 16 B | **342** | `slot_ptr(reg, i)` → `base + i*160` |
| `FUN_1405db650` | 16 B | **29** | `add rcx,0x48; jmp FUN_1405db460` → 登记「乐器名 => 参数显示名」 |
| `FUN_140229390` | 80 B | 790 | `std::string::string(const char*)` |
| `FUN_14022bf10` | 128 B | 791 | `std::string::~string()` |
| `FUN_14022c010` | 288 B | 10 | `std::string::assign()` |
| `FUN_140225f50` | 112 B | 2 | `operator new` |
| `FUN_1405f2dc0` | 208 B | 1 | 预分配 326 个槽 |

`FUN_1405efd90` 内部 `call FUN_1405efe00`，随后把 `r9` 指向的字符串写入 `d+0x48`、
把第 5 参数写入 `d+0x68`，即**覆盖** `init` 刚写入的 abbrev / display —— 
这就是 appendix A 主体的「跨乐器改名」列的来源。

**注册调用点合计 271 + 53 = 324**，与 appendix A 开头的「324 注册调用点」吻合。

### A.9.3 `kind` 枚举（12 个取值）

| kind | 数量 | 语义 | 代表槽位 |
|---|---|---|---|
| **1** | 197 | 主连续标量（0..1 归一化） | 24 `Volum`、43 `HardMin`、20 `PBend` |
| **2** | 9 | 布尔开关 | 41 `CondS`、297 `Solo`、293 `RevPolL` |
| **3** | 31 | 离散枚举（少量选项） | 73 `ClavAB`、100 `LidSw`、101 `ActionOn` |
| **4** | **48** | **Fine 精调**（父为 kind=1） | 25 `VolumF`、44 `HarMinF`、34 `UnisF` |
| **5** | 1 | **Fine 精调**（父为 kind=6） | 52 `ProfF`（父 51 `Prof`） |
| **6** | 7 | 曲线 / 多维数组 | 51 `Prof`、119 `RegisL`、319 `MorpW`、320 `LayrW` |
| **7** | 2 | 寄存器离散多选 | 118 `Regis`、121 `RegisB` |
| **8** | 1 | 麦克风选择 | 279 `Mic` |
| **10** | 1 | 总线（通道组） | 290 `Bus` |
| **11** | 1 | 总线（通道组） | 280 `Bus` |
| **12** | 14 | 效果器复合类型 | 150 `Eff`、151 `Trem` … 162 `Equ5` |
| **13** | 1 | INVALID 哨兵 | 325 `INVALID` |

**Fine 参数的类型跟随父参数**：kind=4 的 48 个槽位全部带 `F` 后缀，其「父缩写」列指向一个 kind=1 槽位；
唯一的 kind=5 是 52 `ProfF`，其父 51 `Prof` 是 kind=6 而非 kind=1。
由此得到编码规则：

```
父 kind = 1  ->  Fine kind = 4
父 kind = 6  ->  Fine kind = 5
```

### A.9.4 `id` 语义（此前未还原，本轮确证）

`id`（`+0x9C`）是**二值维度标志**，不构成 19 种标量属性枚举：

| id | 数量 | 语义 |
|---|---|---|
| **0** | 287 | 单值标量参数（`ParamDesc` 只携带一个 float 通道） |
| **1** | 33 | 多维 / 复合数组参数（携带 float 数组或子结构） |

按 kind 交叉统计：

| kind | id=0 | id=1 |
|---|---|---|
| 1 | 197 | 0 |
| 2 | 9 | 0 |
| 3 | 31 | 0 |
| 4 | 48 | 0 |
| 5 | 1 | 0 |
| 6 | 1 | 6 |
| 7 | 0 | 2 |
| 8 | 0 | 1 |
| 10 | 0 | 1 |
| 11 | 0 | 1 |
| 12 | 0 | 14 |

**规律**：`kind >= 6` 的参数全部 `id=1`，唯一例外是 **slot 301 `Head`**（kind=6, id=0）——
它按曲线类型注册但只携带单值。`kind <= 5` 的参数全部 `id=0`。

`id=1` 的 33 个槽位完整清单：

| 槽位 | kind | 缩写 | 显示名 |
|---|---|---|---|
| 51 (0x33) | 6 | `Prof` | Profil |
| 118 (0x76) | 7 | `Regis` | Harpsichord Register |
| 119 (0x77) | 6 | `RegisL` | Harpsichord Register Level |
| 120 (0x78) | 6 | `RegisD` | Harpsichord Register Detune |
| 121 (0x79) | 7 | `RegisB` | Harpsichord Register Buff |
| 150 (0x96) | 12 | `Eff` | Effect |
| 151 (0x97) | 12 | `Trem` | Tremolo |
| 152 (0x98) | 12 | `Wah` | Wah |
| 153 (0x99) | 12 | `Chor` | Chorus |
| 154 (0x9a) | 12 | `Flan` | Flanger |
| 155 (0x9b) | 12 | `Pha` | Phaser |
| 156 (0x9c) | 12 | `Nois` | Noise |
| 157 (0x9d) | 12 | `Amp` | Amp |
| 158 (0x9e) | 12 | `Fuzz` | Fuzz |
| 159 (0x9f) | 12 | `Del` | Delay |
| 160 (0xa0) | 12 | `Comp` | Compressor |
| 161 (0xa1) | 12 | `Cmp2` | Compressor2 |
| 162 (0xa2) | 12 | `Equ3` | EQ3 |
| 166 (0xa6) | 6 | `Param` | Param |
| 279 (0x117) | 8 | `Mic` | Mic |
| 280 (0x118) | 11 | `Bus` | Bus |
| 290 (0x122) | 10 | `Bus` | Bus |
| 319 (0x13f) | 6 | `MorpW` | Ingredient Weight |
| 320 (0x140) | 6 | `LayrW` | Layer Weight |

### A.9.5 槽位编号范围的纠正

| 项 | 旧结论 | 本轮反汇编核验 |
|---|---|---|
| `INVALID` 槽位 | slot **0** | slot **325**（0x145） |
| slot 0 | 未区分 | **保留表头**，从未被 `ParamDesc::init` 调用 |
| 预分配槽数 | 325 | `mov edx, 0x145` ⟹ **326**（索引 0..325） |
| 用户参数槽位 | 312 行 | 311 行（slot 0 剔除，slot 325 补入） |

**证据链**：

1. `FUN_1405db680` 开头 `mov edx, 0x145` / `call FUN_1405f2dc0` 预分配 326 个槽。
2. `0x1405db6cd` 的 `xor edx, edx` / `call FUN_1405db450` 取 slot 0，`rdi` 保存。
3. 紧随其后**没有** `call FUN_1405efe00`，而是直接写 `r14+0xA0`（=0）、`r14+0xA8`、
   `r14+0xC8`、`r14+0xE8`、`r14+0x108`（内部参数字符串）与 `r14+0x138`（=1）。
   其中 `r14 = *(registry) = slot_ptr(reg, 0)`。
4. 第一次真正的 `call FUN_1405efe00` 在 `0x1405db70e`，其 `slot_ptr` 参数为 `edx = 0x145`，
   参数为 `INVALID`/`INVALID`/`kind=0xd`，即 **slot 325**。

结论：slot 0 是**保留表头**（承载 14 个内部参数的字符串与标志），
slot 325 是 `INVALID` 哨兵。appendix A 主体把二者混为一谈，本节予以纠正。

### A.9.6 内部参数（14 个，不占用户槽位）

| # | 注册点 VA | kind | id | 缩写 | 显示名 |
|---|---|---|---|---|---|
| 1 | `0x1405db793` | — | — | `SRate` | Sample Rate |
| 2 | `0x1405db8e6` | — | — | `ISRate` | Internal Sample Rate |
| 3 | `0x1405dba8a` | 2 | — | `(无)` | Max Polyphony |
| 4 | `0x1405dbb9c` | 1 | — | `PolyC` | Polyphony Cpu |
| 5 | `0x1405dbcad` | 3 | — | `MCRen` | Multicore Rendering |
| 6 | `0x1405dbda1` | 6 | 1 | `Pdl` | Pedal |
| 7 | `0x1405dbea3` | 1 | — | `SustP` | Sustain Pedal |
| 8 | `0x1405dbf9a` | 1 | — | `SoftP` | Soft Pedal |
| 9 | `0x1405dc0ac` | 1 | — | `SostP` | Sostenuto Pedal |
| 10 | `0x1405dc1be` | 1 | — | `SSosP` | Super Sostenuto |
| 11 | `0x1405dc2c1` | 1 | — | `HarmP` | Harmonic Pedal |
| 12 | `0x1405dc3bf` | 1 | — | `Rattle` | Rattle Pedal |
| 13 | `0x1405dc555` | 1 | — | `BuffStp` | Buff Stop Pedal |
| 14 | `0x1405dc555` | 1 | — | `LutStp` | Lute Stop Pedal |

**三点值得注意**：

1. **`Max Polyphony` 是 kind=2（布尔开关）**，不携带复音数数值 —— 复音数上限由引擎侧另行管理，
   该参数只控制是否启用限制。
2. **`Multicore Rendering` 是 kind=3（离散枚举）**，多核渲染有多个模式选项。
3. **`Pedal` 是 kind=6（曲线）+ id=1（多维）** —— 踏板行程映射是一条曲线，与用户可见的
   `Prof` / `MorpW` / `LayrW` 同类。
4. `BuffStp` 与 `LutStp` **共用注册点 `0x1405dc555`** —— 二者是同一内部参数的两种乐器变体，
   差异通过 `FUN_1405db650`（29 次）登记的「乐器名 => 参数显示名」映射表达。

`Sample Rate` / `Internal Sample Rate` 两项没有 `call FUN_1405efe00`，
其字符串直接写入 slot 0 表头的 `+0xA8` / `+0xE8` / `+0x108` —— 它们甚至不占用独立的 `ParamDesc`。

### A.9.7 完整 `(slot, kind, id)` 表

| 槽位 | 缩写 | 显示名 | kind | **id** | 父缩写 | 父显示名 | 跨乐器改名 |
|---|---|---|---|---|---|---|---|
| 0 (0x0) | `INVALID` | INVALID | 13 | **—** |  |  |  |
| 14 (0xe) | `Celes` | Celeste Pedal | 1 | **0** |  |  |  |
| 15 (0xf) | `PinchH` | Pinch Harmonic Pedal | 1 | **0** |  |  |  |
| 16 (0x10) | `Gliss` | Glissando Pedal | 1 | **0** |  |  |  |
| 17 (0x11) | `Mozart` | Mozart Rail | 1 | **0** |  |  |  |
| 18 (0x12) | `Thunder` | Thunder Pedal | 1 | **0** |  |  |  |
| 19 (0x13) | `RevSus` | Reversed Sustain | 1 | **0** |  |  |  |
| 20 (0x14) | `PBend` | Pitch Bend | 1 | **0** |  |  |  |
| 21 (0x15) | `AfTouch` | Aftertouch | 1 | **0** |  |  |  |
| 22 (0x16) | `Bow` | Bow | 1 | **0** |  |  |  |
| 23 (0x17) | `Fret` | Fret | 1 | **0** |  |  |  |
| 24 (0x18) | `Volum` | Volume | 1 | **0** |  |  |  |
| 25 (0x19) | `VolumF` | Volume Fine | 4 | **0** | Volum | Volume |  |
| 26 (0x1a) | `EffGain` | Post Effect Gain | 1 | **0** |  |  |  |
| 27 (0x1b) | `StWidth` | Stereo Width | 1 | **0** |  |  |  |
| 28 (0x1c) | `Diap` | Diapason | 1 | **0** |  |  |  |
| 29 (0x1d) | `Detune` | Detune | 4 | **0** |  |  |  |
| 30 (0x1e) | `Stretch` | Octave Stretching | 1 | **0** | Octave Stretch. | Octave Stretching |  |
| 31 (0x1f) | `StchPt` | Stretch Points | 4 | **0** |  |  |  |
| 32 (0x20) | `InhRou` | Stretch tuning roughness | 1 | **0** |  |  |  |
| 33 (0x21) | `Unis` | Unison | 1 | **0** | Unis | Unison Width |  |
| 34 (0x22) | `UnisF` | Unison Fine | 4 | **0** | Unis | Unison Width |  |
| 35 (0x23) | `UnisB` | Unison Balance | 1 | **0** |  |  |  |
| 36 (0x24) | `UnisBF` | Unison Balance Fine | 4 | **0** | UnisB | Unison Balance |  |
| 37 (0x25) | `Smear` | Smear | 1 | **0** |  |  |  |
| 38 (0x26) | `DirSnd` | Direct Sound | 1 | **0** | Direct Sound Duration | Direct Sound Duration |  |
| 39 (0x27) | `DirSF` | Direct Sound Fine | 4 | **0** | Direct Sound Duration | Direct Sound Duration |  |
| 40 (0x28) | `Cond` | Condition | 1 | **0** |  |  |  |
| 41 (0x29) | `CondS` | Condition Seed | 2 | **0** |  |  |  |
| 42 (0x2a) | `Virt` | Virtuosity | 1 | **0** |  |  |  |
| 43 (0x2b) | `HardMin` | Hammer Hardness Piano | 1 | **0** | Hard. Piano | Hammer Hardness Piano | vibra;xylo;celeste=>Mallet Hardness Piano; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Piano |
| 44 (0x2c) | `HarMinF` | Hammer Hardness Piano Fine | 4 | **0** | Hard. Piano | Hammer Hardness Piano |  |
| 45 (0x2d) | `HardMed` | Hammer Hardness Mezzo | 1 | **0** | Hard. Mezzo | Hammer Hardness Mezzo | vibra;xylo;celeste=>Mallet Hardness Mezzo; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Mezzo |
| 46 (0x2e) | `HarMedF` | Hammer Hardness Mezzo Fine | 4 | **0** | Hard. Mezzo | Hammer Hardness Mezzo |  |
| 47 (0x2f) | `HardMax` | Hammer Hardness Forte | 1 | **0** | Hard. Forte | Hammer Hardness Forte | vibra;xylo;celeste=>Mallet Hardness Forte; harp;guitar;harpsichord;sawtooth=>Plucking Brightness Forte |
| 48 (0x30) | `HarMaxF` | Hammer Hardness Forte Fine | 4 | **0** | Hard. Forte | Hammer Hardness Forte |  |
| 49 (0x31) | `HardBst` | Hammer Hardness | 1 | **0** | Hard. | Hammer Hardness | vibra;xylo;celeste=>Mallet Hardness; harp;guitar;harpsichord;sawtooth=>Plucking Brightness |
| 50 (0x32) | `HarBstF` | Hammer Hardness Fine | 4 | **0** | Hard. | Hammer Hardness |  |
| 51 (0x33) | `Prof` | Profil | 6 | **1** | Profile | Spectrum Profile |  |
| 52 (0x34) | `ProfF` | Profil Fine | 5 | **0** | Profile | Spectrum Profile |  |
| 53 (0x35) | `Hammer` | Hammer Noise | 1 | **0** |  |  | vibra;xylo;celeste=>Mallet Noise; harp;guitar;harpsichord;sawtooth=>Plucking Noise |
| 54 (0x36) | `HammerF` | Hammer Noise Fine | 4 | **0** | Hammer | Hammer Noise |  |
| 55 (0x37) | `StrikeP` | Strike Point | 1 | **0** |  |  | harp;guitar;harpsichord=>Plucking Point |
| 56 (0x38) | `StrikeP` | Strike Point Fine | 4 | **0** | StrikeP | Strike Point |  |
| 57 (0x39) | `HamT` | Hammer Tone | 1 | **0** |  |  | vibra;xylo;celeste=>Mallet Tone; harp;guitar;harpsichord;sawtooth=>Plucking Noise Tone |
| 58 (0x3a) | `HamTF` | Hammer Tone Fine | 4 | **0** | Hammer Tone | Hammer Noise Tone |  |
| 59 (0x3b) | `PinchHP` | Pinch Harmonic Point | 1 | **0** |  |  |  |
| 60 (0x3c) | `PinchHPF` | Pinch Harmonic Point Fine | 4 | **0** |  |  |  |
| 61 (0x3d) | `Charact` | Character | 1 | **0** |  |  |  |
| 62 (0x3e) | `CharacF` | Character Fine | 4 | **0** | Charact | Character |  |
| 63 (0x3f) | `BloomE` | Blooming Energy | 1 | **0** |  |  |  |
| 64 (0x40) | `BloomEF` | Blooming Energy Fine | 4 | **0** |  |  |  |
| 65 (0x41) | `BloomI` | Blooming Inertia | 1 | **0** |  |  |  |
| 66 (0x42) | `BloomIF` | Blooming Inertia Fine | 4 | **0** |  |  |  |
| 67 (0x43) | `PickS` | Pickup Symmetry | 1 | **0** |  |  |  |
| 68 (0x44) | `PickSF` | Pickup Symmetry Fine | 4 | **0** | PickS | Pickup Symmetry |  |
| 69 (0x45) | `PickD` | Pickup Distance | 1 | **0** |  |  |  |
| 70 (0x46) | `PickDF` | Pickup Distance Fine | 4 | **0** | PickD | Pickup Distance |  |
| 71 (0x47) | `ClvMicL` | Clavinet Low Mic | 1 | **0** |  |  | eguitar=>Guitar Low Pickup |
| 72 (0x48) | `ClvMicH` | Clavinet High Mic | 1 | **0** |  |  | eguitar=>Guitar High Pickup |
| 73 (0x49) | `ClavAB` | Clavinet AB | 3 | **0** |  |  |  |
| 74 (0x4a) | `ClavCD` | Clavinet CD | 3 | **0** |  |  |  |
| 75 (0x4b) | `ClavBril` | Clavinet Brilliant | 3 | **0** |  |  |  |
| 76 (0x4c) | `ClavTreb` | Clavinet Treble | 3 | **0** |  |  |  |
| 77 (0x4d) | `ClavMed` | Clavinet Medium | 3 | **0** |  |  |  |
| 78 (0x4e) | `ClavSoft` | Clavinet Soft | 3 | **0** |  |  |  |
| 79 (0x4f) | `SoftLv` | Soft Level | 1 | **0** |  |  |  |
| 80 (0x50) | `Imped` | Impedance | 1 | **0** |  |  | sawtooth=>Decay |
| 81 (0x51) | `ImpedF` | Impedance Fine | 4 | **0** | Imped | Impedance |  |
| 82 (0x52) | `Cutoff` | Impedance Cutoff | 1 | **0** | Cutoff | Impedance Cutoff | sawtooth=>Decay Cutoff |
| 83 (0x53) | `CutF` | Impedance Cutoff Fine | 4 | **0** | Cutoff | Impedance Cutoff |  |
| 84 (0x54) | `QFact` | Q Factor | 1 | **0** | Slope | Impedance Slope | sawtooth=>Decay Slope |
| 85 (0x55) | `QFactF` | Q Factor Fine | 4 | **0** | Slope | Impedance Slope |  |
| 86 (0x56) | `Length` | String Length | 1 | **0** |  |  | sawtooth=>Harmonicity |
| 87 (0x57) | `LengthF` | Strings Length Fine | 4 | **0** | Length | String Length |  |
| 88 (0x58) | `Sympa` | Sympathetic Resonance | 1 | **0** |  |  |  |
| 89 (0x59) | `SympaF` | Sympathetic Resonance Fine | 4 | **0** | SympaRes | Sympathetic Resonance |  |
| 90 (0x5a) | `Duplex` | Duplex Scale Resonance | 1 | **0** |  |  | bluethner=>Aliquot Strings |
| 91 (0x5b) | `DuplexF` | Duplex Scale | 4 | **0** |  |  | bluethner=>Aliquot Strings |
| 92 (0x5c) | `InMix` | External Audio Mix | 1 | **0** |  |  |  |
| 93 (0x5d) | `InTone` | External Audio Tone | 1 | **0** |  |  |  |
| 94 (0x5e) | `Quad` | Quadratic Effect | 1 | **0** |  |  |  |
| 95 (0x5f) | `QuadF` | Quadratic Effect Fine | 4 | **0** | Quad | Quadratic Effect |  |
| 96 (0x60) | `Dyn` | Dynamics | 1 | **0** |  |  |  |
| 97 (0x61) | `DynF` | Dynamics Fine | 4 | **0** | Dyn | Dynamics |  |
| 98 (0x62) | `SndC` | Sound Speed | 1 | **0** |  |  |  |
| 99 (0x63) | `Lid` | Lid Position | 1 | **0** |  |  |  |
| 100 (0x64) | `LidSw` | Lid | 3 | **0** |  |  |  |
| 101 (0x65) | `ActionOn` | Action Noises Switch | 3 | **0** | Action Swicth | Action Noises Switch |  |
| 102 (0x66) | `HTinNois` | Hammer Tine Noise | 1 | **0** |  |  | electric=>Hammer Reed Noise |
| 103 (0x67) | `HTinNoisF` | Hammer Tine Noise Fine | 4 | **0** | HTinNois | Hammer Tine Noise |  |
| 104 (0x68) | `AftSens` | Aftertouch Sensitivity | 1 | **0** |  |  |  |
| 105 (0x69) | `AftSensF` | Aftertouch Sensitivity Fine | 4 | **0** | AftSens | Aftertouch Sensitivity |  |
| 106 (0x6a) | `DampNois` | Damper Noise | 1 | **0** |  |  | clavinet=>Hammer Stickiness; tines=>Damper Tine Noise; harp=>Damping Noise; guitar=>Damping Noise; eguitar=>Damping Noise |
| 107 (0x6b) | `DampNoisF` | Damper Noise Fine | 4 | **0** | DampNois | Damper Noise |  |
| 108 (0x6c) | `FeltThck` | Felt Thickness | 1 | **0** |  |  |  |
| 109 (0x6d) | `DampPos` | Damper Position | 1 | **0** |  |  |  |
| 110 (0x6e) | `DampPosF` | Damper Position Fine | 4 | **0** | DampPos | Damper Position |  |
| 111 (0x6f) | `DampLast` | Last Damper | 1 | **0** |  |  |  |
| 112 (0x70) | `Mute` | Mute | 1 | **0** |  |  |  |
| 113 (0x71) | `MuteF` | Mute Fine | 4 | **0** |  |  |  |
| 114 (0x72) | `AttkE` | Attack Envelope | 1 | **0** |  |  |  |
| 115 (0x73) | `AttkF` | Attack Fine | 4 | **0** |  |  |  |
| 116 (0x74) | `AttkEB` | Bounce Envelope | 1 | **0** |  |  |  |
| 117 (0x75) | `AttkFB` | Bounce Envelope Fine | 4 | **0** |  |  |  |
| 118 (0x76) | `Regis` | Harpsichord Register | 7 | **1** |  |  |  |
| 119 (0x77) | `RegisL` | Harpsichord Register Level | 6 | **1** |  |  |  |
| 120 (0x78) | `RegisD` | Harpsichord Register Detune | 6 | **1** |  |  |  |
| 121 (0x79) | `RegisB` | Harpsichord Register Buff | 7 | **1** |  |  |  |
| 122 (0x7a) | `PSnd` | Pedal Noise | 1 | **0** |  |  | guitar=>Misc. Finger Noises; eguitar=>Misc. Finger Noises |
| 123 (0x7b) | `KSnd` | Key Release Noise | 1 | **0** | Key Rel. Noise | Key Release Noise |  |
| 124 (0x7c) | `KSndF` | Key Release Noise Fine | 4 | **0** | Key Rel. Noise | Key Release Noise |  |
| 125 (0x7d) | `RDur` | Damping Duration | 1 | **0** |  |  |  |
| 126 (0x7e) | `RDurF` | Damping Duration Fine | 4 | **0** | RDur | Damping Duration |  |
| 127 (0x7f) | `Diato` | Diatonic Mode Switch | 2 | **0** |  |  |  |
| 128 (0x80) | `KbRng` | Keyboard Range Switch | 3 | **0** |  |  |  |
| 129 (0x81) | `GFing` | Guitar easy fingering | 3 | **0** |  |  |  |
| 130 (0x82) | `Legato` | Guitar Legato | 2 | **0** |  |  |  |
| 131 (0x83) | `GBody` | Guitar Body | 1 | **0** |  |  |  |
| 132 (0x84) | `RevrbOn` | Reverb Switch | 3 | **0** |  |  |  |
| 133 (0x85) | `RevDur` | Reverb Duration | 1 | **0** |  |  |  |
| 134 (0x86) | `RevM` | Reverb Mix | 1 | **0** |  |  |  |
| 135 (0x87) | `RevDim` | Room Dimensions | 1 | **0** |  |  |  |
| 136 (0x88) | `RevDel` | Reverb Pre-delay | 1 | **0** |  |  |  |
| 137 (0x89) | `RevEarl` | Reverb Early Reflections | 1 | **0** |  |  |  |
| 138 (0x8a) | `RevTon` | Reverb Tone | 1 | **0** |  |  |  |
| 139 (0x8b) | `RevCut` | Reverb Highpass Cutoff | 1 | **0** |  |  |  |
| 140 (0x8c) | `RevEnv` | Reverb Envelope | 1 | **0** |  |  |  |
| 141 (0x8d) | `RevRes` | Reverb Resampling | 1 | **0** |  |  |  |
| 142 (0x8e) | `MBOn` | Bounce Switch | 3 | **0** |  |  |  |
| 143 (0x8f) | `MBDel` | Bounce Delay | 1 | **0** |  |  |  |
| 144 (0x90) | `MBSync` | Bounce Sync | 3 | **0** |  |  |  |
| 145 (0x91) | `MBSyncS` | Bounce Sync Speed | 2 | **0** |  |  |  |
| 146 (0x92) | `MBVelS` | Bounce Velocity Sensitivity | 1 | **0** |  |  |  |
| 147 (0x93) | `MBAccel` | Bounce Delay Loss | 1 | **0** |  |  |  |
| 148 (0x94) | `MBVelL` | Bounce Velocity Loss | 1 | **0** |  |  |  |
| 149 (0x95) | `MBHuma` | Bounce Humanization | 1 | **0** |  |  |  |
| 150 (0x96) | `Eff` | Effect | 12 | **1** |  |  |  |
| 151 (0x97) | `Trem` | Tremolo | 12 | **1** |  |  |  |
| 152 (0x98) | `Wah` | Wah | 12 | **1** |  |  |  |
| 153 (0x99) | `Chor` | Chorus | 12 | **1** |  |  |  |
| 154 (0x9a) | `Flan` | Flanger | 12 | **1** |  |  |  |
| 155 (0x9b) | `Pha` | Phaser | 12 | **1** |  |  |  |
| 156 (0x9c) | `Nois` | Noise | 12 | **1** |  |  |  |
| 157 (0x9d) | `Amp` | Amp | 12 | **1** |  |  |  |
| 158 (0x9e) | `Fuzz` | Fuzz | 12 | **1** |  |  |  |
| 159 (0x9f) | `Del` | Delay | 12 | **1** |  |  |  |
| 160 (0xa0) | `Comp` | Compressor | 12 | **1** |  |  |  |
| 161 (0xa1) | `Cmp2` | Compressor2 | 12 | **1** |  |  |  |
| 162 (0xa2) | `Equ3` | EQ3 | 12 | **1** |  |  |  |
| 163 (0xa3) | `Switch` | Switch | 3 | **0** |  |  |  |
| 164 (0xa4) | `Sync` | Sync Switch | 3 | **0** |  |  |  |
| 165 (0xa5) | `SS` | Sync Speed | 2 | **0** |  |  |  |
| 166 (0xa6) | `Param` | Param | 6 | **1** |  |  |  |
| 167 (0xa7) | `TremDept` | Tremolo Depth | 1 | **0** |  |  |  |
| 168 (0xa8) | `TremRate` | Tremolo Rate | 1 | **0** |  |  |  |
| 169 (0xa9) | `TremMono` | Tremolo Mono Switch | 3 | **0** | TremMono | Tremolo Mono Switch |  |
| 170 (0xaa) | `TremLfoSh` | Tremolo Lfo Shape | 1 | **0** |  |  |  |
| 171 (0xab) | `TremLfoSk` | Tremolo Lfo Skew | 1 | **0** |  |  |  |
| 172 (0xac) | `WahMix` | Wah Mix | 1 | **0** |  |  |  |
| 173 (0xad) | `WahPedal` | Wah Pedal | 1 | **0** |  |  |  |
| 174 (0xae) | `WahThr` | Wah Threshold | 1 | **0** |  |  |  |
| 175 (0xaf) | `WahRate` | Wah Rate | 1 | **0** |  |  |  |
| 176 (0xb0) | `WahDep` | Wah Depth | 1 | **0** |  |  |  |
| 177 (0xb1) | `ChorMix` | Chorus Mix | 1 | **0** |  |  |  |
| 178 (0xb2) | `ChorRate` | Chorus Rate | 1 | **0** |  |  |  |
| 179 (0xb3) | `ChorDept` | Chorus Depth | 1 | **0** |  |  |  |
| 180 (0xb4) | `ChorSpac` | Chorus Stereo | 1 | **0** |  |  |  |
| 181 (0xb5) | `FlanDel` | Flanger Delay | 1 | **0** |  |  |  |
| 182 (0xb6) | `FlanMix` | Flanger Mix | 1 | **0** |  |  |  |
| 183 (0xb7) | `FlanRate` | Flanger Rate | 1 | **0** |  |  |  |
| 184 (0xb8) | `FlanDept` | Flanger Depth | 1 | **0** |  |  |  |
| 185 (0xb9) | `FlanSpac` | Flanger Stereo | 1 | **0** |  |  |  |
| 186 (0xba) | `FlanFb` | Flanger Feedback | 1 | **0** |  |  |  |
| 187 (0xbb) | `PhaPedal` | Phaser Pedal | 1 | **0** |  |  |  |
| 188 (0xbc) | `PhaMix` | Phaser Mix | 1 | **0** |  |  |  |
| 189 (0xbd) | `PhaSpr` | Phaser Spread | 1 | **0** |  |  |  |
| 190 (0xbe) | `PhaFb` | Phaser Feedback | 1 | **0** |  |  |  |
| 191 (0xbf) | `PhaStg` | Phaser Nb Stage | 1 | **0** |  |  |  |
| 192 (0xc0) | `PhaRate` | Phaser Rate | 1 | **0** |  |  |  |
| 193 (0xc1) | `PhaInt` | Phaser Intensity | 1 | **0** |  |  |  |
| 194 (0xc2) | `NsdB` | Noise dB | 1 | **0** |  |  |  |
| 195 (0xc3) | `NsCdB` | Noise Crackle dB | 1 | **0** |  |  |  |
| 196 (0xc4) | `NsCDe` | Noise Crackle Density | 1 | **0** |  |  |  |
| 197 (0xc5) | `NsDu` | Noise Dust | 1 | **0** |  |  |  |
| 198 (0xc6) | `AirL` | Air Lows | 1 | **0** |  |  |  |
| 199 (0xc7) | `AirH` | Air High | 1 | **0** |  |  |  |
| 200 (0xc8) | `CbMix` | Combo Mix | 1 | **0** |  |  |  |
| 201 (0xc9) | `CbDrv` | Combo Drive | 1 | **0** |  |  |  |
| 202 (0xca) | `CbTLow` | Combo Tone Bass | 1 | **0** |  |  |  |
| 203 (0xcb) | `CbTMed` | Combo Tone Midrange | 1 | **0** |  |  |  |
| 204 (0xcc) | `CbTTrb` | Combo Tone Treble | 1 | **0** |  |  |  |
| 205 (0xcd) | `FzMix` | Fuzz Mix | 1 | **0** |  |  |  |
| 206 (0xce) | `FzLvl` | Fuzz Level | 1 | **0** |  |  |  |
| 207 (0xcf) | `FzDst` | Fuzz Disto | 1 | **0** |  |  |  |
| 208 (0xd0) | `DelMix` | Delay Mix | 1 | **0** |  |  |  |
| 209 (0xd1) | `DelPol` | Delay Polarity | 3 | **0** |  |  |  |
| 210 (0xd2) | `DelTime` | Delay Time | 1 | **0** |  |  |  |
| 211 (0xd3) | `DelFb` | Delay Feedback | 1 | **0** |  |  |  |
| 212 (0xd4) | `DelTone` | Delay Tone | 1 | **0** |  |  |  |
| 213 (0xd5) | `DelPing` | Delay Ping-Pong | 1 | **0** |  |  |  |
| 214 (0xd6) | `CompMix` | Compressor Mix | 1 | **0** |  |  |  |
| 215 (0xd7) | `CompR` | Compressor Ratio | 1 | **0** |  |  |  |
| 216 (0xd8) | `CompThr` | Compressor Threshold | 1 | **0** |  |  |  |
| 217 (0xd9) | `CompKn` | Compressor Knee | 1 | **0** |  |  |  |
| 218 (0xda) | `CompAtt` | Compressor Attack | 1 | **0** |  |  |  |
| 219 (0xdb) | `CompRel` | Compressor Release | 1 | **0** |  |  |  |
| 220 (0xdc) | `CompGain` | Compressor Makeup Gain | 1 | **0** |  |  |  |
| 221 (0xdd) | `Cmp2Mix` | Compressor2 Mix | 1 | **0** |  |  |  |
| 222 (0xde) | `Cmp2R` | Compressor2 Ratio | 1 | **0** |  |  |  |
| 223 (0xdf) | `Cmp2Thr` | Compressor2 Threshold | 1 | **0** |  |  |  |
| 224 (0xe0) | `Cmp2Att` | Compressor2 Attack | 1 | **0** |  |  |  |
| 225 (0xe1) | `Cmp2Rel` | Compressor2 Release | 1 | **0** |  |  |  |
| 226 (0xe2) | `Cmp2Gain` | Compressor2 Makeup Gain | 1 | **0** |  |  |  |
| 227 (0xe3) | `PEQ1F` | EQ Freq 1 | 1 | **0** |  |  |  |
| 228 (0xe4) | `PEQ1Q` | EQ Q 1 | 1 | **0** |  |  |  |
| 229 (0xe5) | `PEQ1G` | EQ Gain 1 | 1 | **0** |  |  |  |
| 230 (0xe6) | `PEQ1T` | EQ Type 1 | 1 | **0** |  |  |  |
| 231 (0xe7) | `PEQ1B` | EQ Switch 1 | 1 | **0** |  |  |  |
| 232 (0xe8) | `PEQ2F` | EQ Freq 2 | 1 | **0** |  |  |  |
| 233 (0xe9) | `PEQ2Q` | EQ Q 2 | 1 | **0** |  |  |  |
| 234 (0xea) | `PEQ2G` | EQ Gain 2 | 1 | **0** |  |  |  |
| 235 (0xeb) | `PEQ2T` | EQ Type 2 | 1 | **0** |  |  |  |
| 236 (0xec) | `PEQ2B` | EQ Switch 2 | 1 | **0** |  |  |  |
| 237 (0xed) | `PEQ3F` | EQ Freq 3 | 1 | **0** |  |  |  |
| 238 (0xee) | `PEQ3Q` | EQ Q 3 | 1 | **0** |  |  |  |
| 239 (0xef) | `PEQ3G` | EQ Gain 3 | 1 | **0** |  |  |  |
| 240 (0xf0) | `PEQ3T` | EQ Type 3 | 1 | **0** |  |  |  |
| 241 (0xf1) | `PEQ3B` | EQ Switch 3 | 1 | **0** |  |  |  |
| 242 (0xf2) | `PEQ4F` | EQ Freq 4 | 1 | **0** |  |  |  |
| 243 (0xf3) | `PEQ4Q` | EQ Q 4 | 1 | **0** |  |  |  |
| 244 (0xf4) | `PEQ4G` | EQ Gain 4 | 1 | **0** |  |  |  |
| 245 (0xf5) | `PEQ4T` | EQ Type 4 | 1 | **0** |  |  |  |
| 246 (0xf6) | `PEQ4B` | EQ Switch 4 | 1 | **0** |  |  |  |
| 247 (0xf7) | `PEQ5F` | EQ Freq 5 | 1 | **0** |  |  |  |
| 248 (0xf8) | `PEQ5Q` | EQ Q 5 | 1 | **0** |  |  |  |
| 249 (0xf9) | `PEQ5G` | EQ Gain 5 | 1 | **0** |  |  |  |
| 250 (0xfa) | `PEQ5T` | EQ Type 5 | 1 | **0** |  |  |  |
| 251 (0xfb) | `PEQ5B` | EQ Switch 5 | 1 | **0** |  |  |  |
| 252 (0xfc) | `LimOn` | Limiter Switch | 3 | **0** |  |  |  |
| 253 (0xfd) | `LimSharp` | Limiter Sharpness | 1 | **0** | Limiter Sharp. | Limiter Sharpness |  |
| 254 (0xfe) | `LimThr` | Limiter Threshold | 1 | **0** | Limiter Thresh. | Limiter Threshold |  |
| 255 (0xff) | `LimGain` | Limiter Gain | 1 | **0** |  |  |  |
| 256 (0x100) | `nfxLfoSh` | NFX Lfo Shape | 1 | **0** |  |  |  |
| 257 (0x101) | `nfxLfoSk` | NFX Lfo Skew | 1 | **0** |  |  |  |
| 258 (0x102) | `nfxLfoRt` | NFX Lfo Rate | 1 | **0** |  |  |  |
| 259 (0x103) | `nfxLfoP` | NFX Lfo Phase | 1 | **0** |  |  |  |
| 260 (0x104) | `nfxLfoPL` | NFX Lfo Phase Locked | 3 | **0** |  |  |  |
| 261 (0x105) | `nfxOnset` | NFX Onset Duration | 1 | **0** |  |  |  |
| 262 (0x106) | `nfxOnsetF` | NFX Onset Duration Fine | 1 | **0** |  |  |  |
| 263 (0x107) | `nfxVibC` | NFX Vibrato | 1 | **0** |  |  |  |
| 264 (0x108) | `nfxVibCF` | NFX Vibrato Fine | 1 | **0** |  |  |  |
| 265 (0x109) | `nfxVibB` | NFX Vibrato Offset | 1 | **0** |  |  |  |
| 266 (0x10a) | `nfxTrmD` | NFX Tremolo Depth | 1 | **0** |  |  |  |
| 267 (0x10b) | `nfxTrmDF` | NFX Tremolo Depth Fine | 1 | **0** |  |  |  |
| 268 (0x10c) | `nfxTrmP` | NFX Tremolo Phase | 1 | **0** |  |  |  |
| 269 (0x10d) | `nfxMono` | NFX Monophonic | 3 | **0** | Monophonic | Monophonic mode |  |
| 270 (0x10e) | `nfxLega` | NFX Monophonic Legato | 3 | **0** | Legato | Legato |  |
| 271 (0x10f) | `nfxPorta` | NFX Monophonic Portamento | 1 | **0** | Porta | Portamento |  |
| 272 (0x110) | `nfxPrtCR` | NFX Monophonic Portamento Constant Rate | 3 | **0** | PortaCR | Portamento Constant Rate |  |
| 273 (0x111) | `MetrSw` | Metronome Switch | 3 | **0** |  |  |  |
| 274 (0x112) | `MetrBpm` | Metronome BPM | 1 | **0** |  |  |  |
| 275 (0x113) | `MetrVol` | Metronome Volume | 1 | **0** |  |  |  |
| 276 (0x114) | `RecP` | Pedal recall | 3 | **0** |  |  |  |
| 277 (0x115) | `WallDist` | Wall distance | 1 | **0** |  |  |  |
| 278 (0x116) | `WallRefl` | Wall reflection | 1 | **0** |  |  |  |
| 279 (0x117) | `Mic` | Mic | 8 | **1** |  |  |  |
| 280 (0x118) | `Bus` | Bus | 11 | **1** |  |  |  |
| 281 (0x119) | `MicGC` | Mic Level Compensation | 3 | **0** | Mic Level Comp. | Mic Level Compensation |  |
| 282 (0x11a) | `MicDC` | Mic Delay Compensation | 3 | **0** | Mic Delay Comp. | Mic Delay Compensation |  |
| 283 (0x11b) | `MicOn` | Mic Switch | 3 | **0** |  |  |  |
| 284 (0x11c) | `ProxC` | Mic Proximity Effect Compensation | 3 | **0** |  |  |  |
| 285 (0x11d) | `X` | X | 1 | **0** | X | X position |  |
| 286 (0x11e) | `Y` | Y | 1 | **0** | Y | Y position |  |
| 287 (0x11f) | `Z` | Z | 1 | **0** | Z | Z position |  |
| 288 (0x120) | `Azim` | Azimuth | 1 | **0** |  |  |  |
| 289 (0x121) | `Elev` | Elevation | 1 | **0** |  |  |  |
| 290 (0x122) | `Bus` | Bus | 10 | **1** |  |  |  |
| 291 (0x123) | `Volume` | Volume | 1 | **0** |  |  |  |
| 292 (0x124) | `Pan` | Pan | 1 | **0** |  |  |  |
| 293 (0x125) | `RevPolL` | Reverse Left Polarity | 2 | **0** |  |  |  |
| 294 (0x126) | `RevPolR` | Reverse Right Polarity | 2 | **0** |  |  |  |
| 295 (0x127) | `DelayL` | Delay Left | 1 | **0** |  |  |  |
| 296 (0x128) | `DelayR` | Delay Right | 1 | **0** |  |  |  |
| 297 (0x129) | `Solo` | Solo | 2 | **0** |  |  |  |
| 298 (0x12a) | `Mute` | Mute | 2 | **0** |  |  |  |
| 299 (0x12b) | `Volume` | Volume | 1 | **0** |  |  |  |
| 300 (0x12c) | `Pan` | Pan | 1 | **0** |  |  |  |
| 301 (0x12d) | `Head` | Head | 6 | **0** |  |  |  |
| 302 (0x12e) | `HeadDiam` | Head Diameter | 1 | **0** |  |  |  |
| 303 (0x12f) | `HeadAngl` | Head Angle | 1 | **0** |  |  |  |
| 304 (0x130) | `Equ` | Equalizer | 4 | **0** |  |  |  |
| 305 (0x131) | `EquOn` | Equalizer Switch | 3 | **0** |  |  |  |
| 306 (0x132) | `ResEqu` | Resonance Equalizer | 4 | **0** |  |  |  |
| 307 (0x133) | `ResDur` | Resonance Duration | 4 | **0** |  |  |  |
| 308 (0x134) | `Vel` | Velocity | 4 | **0** |  |  |  |
| 309 (0x135) | `VelO` | Velocity Offset | 1 | **0** |  |  |  |
| 310 (0x136) | `VelOF` | Velocity Offset Fine | 4 | **0** | VelO | Velocity Offset |  |
| 311 (0x137) | `OffVel` | Note-Off Velocity | 4 | **0** |  |  |  |
| 312 (0x138) | `SusVel` | Sustain Velocity | 4 | **0** |  |  |  |
| 313 (0x139) | `AftVel` | Aftertouch Velocity | 4 | **0** |  |  |  |
| 314 (0x13a) | `GVelSw` | Global Velocity Switch | 3 | **0** |  |  |  |
| 315 (0x13b) | `GVel` | Global Velocity | 4 | **0** |  |  |  |
| 316 (0x13c) | `GOffVel` | Global Note-Off Velocity | 4 | **0** |  |  |  |
| 317 (0x13d) | `GSusVel` | Global Sustain Velocity | 4 | **0** |  |  |  |
| 318 (0x13e) | `DmpVT` | Damper Velocity Threshold | 1 | **0** |  |  |  |
| 319 (0x13f) | `MorpW` | Ingredient Weight | 6 | **1** |  |  |  |
| 320 (0x140) | `LayrW` | Layer Weight | 6 | **1** |  |  |  |
| 321 (0x141) | `Morph` | Morphing | 1 | **0** |  |  |  |
| 322 (0x142) | `Smooth` | Smooth Morphing | 3 | **0** |  |  |  |
| 323 (0x143) | `mid` | mid | 1 | **0** |  |  |  |
| 324 (0x144) | `Ctrl` | Ctrl | 4 | **0** |  |  |  |

**核验**：本表 311 行的 `kind` 列由反汇编独立提取，与 appendix A 主体的「类型」列
**311/311 完全一致，0 处冲突**；`id` 列为本轮新增。

