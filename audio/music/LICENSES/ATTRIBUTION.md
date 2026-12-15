# 外部音源与授权说明 / External Audio Sources & Licences

乐曲 **《刺桐晨光 · 学府》** 的作曲、编曲、演奏编排、合成器音色、混音与母带均为本项目原创；
除下列两套外部采样外，没有使用其他第三方音频、MIDI、Loop 或乐谱。

- 原作标题 / Track: **刺桐晨光 · 学府** (English working title: *Zayton Morning Light at Xuefu*)
- 用途 / Usage: 泉州一中学府校区沉浸式航拍校园动画配乐（48.000 s，120 BPM，24 小节，D 大调 → E 大调）
- 成品 / Deliverable: `music.wav`（48 kHz / 24-bit PCM / 立体声）

---

## 1. Salamander Grand Piano V3（三角钢琴）

| 项目 | 内容 |
|---|---|
| 音源名称 | Salamander Grand Piano V3（Yamaha C5 近场录音） |
| 作者 / Author | Alexander Holm |
| 仓库 / Source | https://github.com/sfzinstruments/SalamanderGrandPiano |
| 原始发布 / Original | https://archive.org/details/SalamanderGrandPianoV3 |
| 仓库说明 | README 注明 Remapped by kinwie；retuned version by Markus Fiedler。本项目仅使用 `Samples/` 下的原始音频，不使用 SFZ 播放器。 |
| 授权 / Licence | **Creative Commons Attribution 3.0 Unported (CC BY 3.0)** — https://creativecommons.org/licenses/by/3.0/ |
| 授权全文 | `SalamanderGrandPianoV3_CC-BY-3.0.txt`（本目录）；`_sources/salamander/LICENSE` 为同一文本 |
| 使用文件 | `_sources/salamander/*.flac`：17 个根音（C2, D#2, F#2, A2, C3, D#3, F#3, A3, C4, D#4, F#4, A4, C5, D#5, F#5, A5, C6）上实际用到的 **43 个 FLAC**（v5/v9/v13/v16 的必要组合）；上游完整集为 68 个。逐文件清单见 `_sources/USED_FILES.txt` |
| 修改说明 | 裁去起音前静音；按 RMS 归一化；以带限重采样做半音内/八度移调（最近根音，主要 ±1 半音，高音八度叠加处最多 +6 半音）；施加音符包络/制音、EQ、并行混响与总线压缩，并与其他声部混音、做响度与真峰值母带处理。 |

**建议署名 / Suggested credit line（可直接放入片尾字幕或发布说明）**：

> Piano samples: *Salamander Grand Piano V3* by Alexander Holm, licensed under CC BY 3.0
> (https://creativecommons.org/licenses/by/3.0/), via https://github.com/sfzinstruments/SalamanderGrandPiano.
> Trimmed, pitch-shifted, level-normalised, processed and mixed for this score.

---

## 2. VSCO 2 Community Edition (VSCO 2 CE)（弦乐组 / 长笛 / 钟琴 / 吊镲）

| 项目 | 内容 |
|---|---|
| 音源名称 | VSCO 2 Community Edition（Versilian Community Sample Library） |
| 制作 / Publisher | Versilian Studios LLC（Sam Gossner 等） |
| 仓库 / Source | https://github.com/sgossner/VSCO-2-CE |
| 授权 / Licence | **CC0 1.0 Universal (Public Domain Dedication)** — https://creativecommons.org/publicdomain/zero/1.0/ |
| 授权全文 | `VSCO2CE_CC0-1.0.txt`（本目录）；`_sources/vsco/LICENSE.txt` 为同一文本 |
| 使用文件 | `_sources/vsco/*.wav`，共 **40 个** 44.1 kHz WAV（见下方清单与 `_sources/USED_FILES.txt`） |
| 修改说明 | 裁切起止、44.1 kHz→48 kHz 重采样、RMS 归一化、带限移调、起音/释放与渐强包络、高通/低通/均衡、混响发送与混音。钟琴采样按实际发声高八度校准后再移调（详见 README 优化记录）。 |

VSCO 2 CE 以 CC0 发布，法律上不要求署名；本项目仍在此致谢并记录来源。

### 使用的 VSCO 2 CE 文件清单

`_sources/vsco/` 中为扁平化文件名（原路径 `/` 替换为 `__`）。本曲实际加载的 **40 个文件**为：

- **Violin Section / susVib**（9）：
  `Strings__Violin Section__susVib__VlnEns_susVib_{C4,E4,G4,B4}_v{1,2}.wav`
  `Strings__Violin Section__susVib__VlnEns_susVib_D5_v2.wav`
- **Viola Section / susvib**（7）：
  `Strings__Viola Section__susvib__ViolaEns_susvib_{D3,F3,C4}_v{1,2}_1.wav`
  `Strings__Viola Section__susvib__ViolaEns_susvib_E4_v2_1.wav`
- **Cello Section / susvib**（12）：
  `Strings__Cello Section__susvib__susvib_{G1,B1,D2,F2,A2,C3}_v{1,3}_1.wav`
- **Woodwinds / Flute / susNV**（8）：
  `Woodwinds__Flute__susNV__LDFlute_susNV_{C4,E4,A4}_v{1,3}_1.wav`
  `Woodwinds__Flute__susNV__LDFlute_susNV_C5_v{1,2}_1.wav`
- **Percussion / Glock**（2）：`Percussion__Glock__glock_medium_G5.wav`, `Percussion__Glock__glock_medium_C6.wav`
- **Percussion / Cymbal**（2）：`Percussion__cymbal-crash1_ff_rr1.wav`, `Percussion__cymbal-crash1_mp_rr1.wav`

（`_sources/vsco/` 目录内还保留上游 `LICENSE.txt` 与 `Readme.txt`，文件名未改动。为减小交付体积，`_sources/` 仅保留本曲当前版本实际加载的采样；若修改乐谱使某个音符需要其他根音/力度层，请按相同路径从上游仓库补下对应文件。）

---

## 3. 原创合成音源（无外部素材）

以下音色完全由程序（NumPy/SciPy）合成，不含外部采样：

- 箫 / 洞箫主奏（`music_engine.make_xiao`，在 `render_music.render_xiao` 中编排；亦叠加少量 VSCO 长笛采样增加木质感）
- 南音风格琵琶（`make_pipa`：加法模态拨弦 + 拨片噪声 + 腔体共振 + 轮指/扫弦）
- 电子/流行鼓组（`make_kick`, `make_snare`, `make_clap`, `make_hat`, `make_shaker`, `make_tambourine_hit`, `make_tom`, `make_rim`）
- 合成贝斯与铺底 Pad（`make_bass`, `make_pad_note`）
- 混响脉冲响应（`make_reverb_ir`，程序合成）、乒乓延迟（`pingpong_delay`）

## 4. 权利边界

- 本曲的乐谱、编曲、程序代码、混音与母带：本项目原创，随片使用无额外第三方版税。
- 外部采样仅受上述 CC BY 3.0（钢琴）与 CC0 1.0（VSCO 2 CE）约束；发布成片时请保留本说明或片尾中的 Salamander Grand Piano 署名。
- 除 `_sources/` 中列出的文件外，没有下载或使用任何其他音频素材、商业音源、受版权保护的旋律或 Loop。
