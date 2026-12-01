# Parameter Reference

Read when applying or adapting a parameter block. Volumes are approximations;
content mix moves them by 2–3× in either direction.

## 1. Encoder capability matrix

| Encoder | Color format | Bit depth | Choma | Notes |
| --- | --- | --- | --- | --- |
| NV H.264 | NV12 only | 8-bit | 4:2:0 | Rejects P010. Widest playback compatibility |
| NV HEVC | NV12 / P010 | 8 / 10-bit | 4:2:0 | Ampere and newer |
| NV AV1 | NV12 / P010 | 8 / 10-bit | 4:2:0 | Ada (RTX 40) and newer; OBS 29+ |
| x264 | NV12 / P010 / I444 | 8 / 10-bit | 4:2:0 or 4:4:4 | Costs CPU. Only route to I444 |

No consumer NVENC variant supports 4:4:4. I444 on NVENC falls back or errors.

## 2. Quality number equivalence

Nominal QP ranges differ (H.264 and HEVC 0–51, AV1 0–63) and efficiency differs.
The table maps roughly equal perceived quality. Use it to translate, never to
copy.

| AV1 (CQP) | HEVC (CQP) | H.264 (CQP) | CRF | Position |
| --- | --- | --- | --- | --- |
| 18 | 14 | 11 | 14 | Master / archive |
| 22 | 18 | 15 | 16 | High quality |
| 24 | 20 | 17 | 17 | Text-heavy gameplay, UI-dense content |
| 26 | 22 | 19 | 18 | Perceptually lossless — sweet spot |
| 28 | 24 | 21 | 20 | Fine for gameplay |
| 32 | 28 | 25 | 23 | Tight storage |

Below the first row, file size scales faster than any visible gain. Stop there.

## 3. Gameplay route — NVENC

```
Encoder     NV AV1 (Ada+)       |  NV HEVC (Ampere)
Rate ctrl   CQP                 |  CQP
CQ level    24 / 26 / 28        |  20–22
Preset      P6 or P7            |  P6
Tuning      High Quality        |  High Quality
Look-ahead  On                  |  On
B-frames    3–4                 |  3–4
Color fmt   P010                |  P010
Color space Rec.709             |  Rec.709
Color range Partial             |  Partial
Multipass   1/4 res             |  1/4 res
Keyframe    2s (if editing)     |  2s
Container   MKV → remux to MP4  |  MKV → remux to MP4
```

Quality selection by content:

| Content | CQP |
| --- | --- |
| UI-heavy, strategy, simulation, visible text | 24 |
| Mixed, general | 26 |
| Fast motion where detail is masked (shooters, racing) | 28 |

Expected size, 1080p60: ~13–22 GB/h at CQP 18, ~6–9 GB/h at 24, ~4.5–7 GB/h at
26, ~3–5 GB/h at 28.

Notes:

- Multipass helps VBR/CBR rate allocation. Under CQP the gain is negligible, so
  it is not worth changing either way. Some OBS builds expose no `Disabled`
  option for AV1 and offer only the two 2-pass modes — there, leave
  `1/4 resolution` selected. The cost is a few percent of encoder time, not
  frame rate.
- Option sets differ by encoder and OBS version. When a value in a block does not
  exist in the user's UI, take the nearest lower-cost substitute and say so.
  Never instruct a value the build does not offer.
- Look-ahead is a small win under CQP. Some OBS builds do not expose it for AV1;
  its absence is not a defect.
- Process priority is a global setting (see §6). For gameplay, leave it at
  normal or below normal.

## 4. Screen / teaching route — x264

```
Encoder     x264
Rate ctrl   CRF
CRF         16
Preset      slow    (slower for static slide decks)
Tuning      None    (stillimage only for static slides)
Profile     high444
Color fmt   I444
Color space Rec.709
Color range Partial
Keyframe    1s
Container   MKV → remux to MP4
```

Deliverable variant, when the recording must be uploaded directly:

```
Profile     high
Color fmt   NV12
CRF         18
Keyframe    2s
```

Prefer recording an I444 master and exporting a 4:2:0 deliverable, rather than
recording only the deliverable.

Notes:

- `high444` is the only valid profile for `I444`. `high` for NV12, `high10` for
  P010, `high422` for I422. A mismatched pair is rejected or silently downgraded.
- Audio: 48 kHz stereo, 320 kbps AAC, microphone and desktop audio on separate
  tracks via `Edit → Advanced Audio Properties`.
- Frame rate 30 halves size versus 60. Use 60 only when cursor smoothness or
  animation is part of the demonstration.

Expected size, 1080p30: ~3–7 GB/h.

## 5. Preset scaling

Preset is limited by real-time encode throughput. Verify by watching for the
encoding-overload indicator while recording the heaviest scene.

| Capture | x264 preset | NVENC preset |
| --- | --- | --- |
| 1080p30, slides only | slower | P7 |
| 1080p30, software demo | slow | P7 |
| 1080p60 | slow | P6 |
| 1440p30 | slow | P6 |
| 1440p60 | medium | P6 |
| 4K30 | medium / fast | P6 |
| 4K60 | fast / veryfast | P5 |

For screen recording, drop the preset when the demonstrated application itself
stutters. A slightly larger file is invisible; a stuttering demo is not.

On P/E hybrid Intel CPUs, pinning OBS to P-cores can remove frame-time jitter
when overload appears despite spare CPU.

## 6. OBS settings paths

| Setting | Path (default UI) | Path (zh-CN UI) | Scope |
| --- | --- | --- | --- |
| Encoder, rate control, presets, profile | Settings → Output → Output Mode: Advanced → Recording | 设置 → 输出 → 输出模式「高级」→ 录像 | per profile |
| Canvas / output resolution, FPS, downscale filter | Settings → Video | 设置 → 视频 | per profile |
| Color format, color space, color range | Settings → Advanced → Video | 设置 → 高级 → 视频 | global |
| Process priority | Settings → Advanced → Process Priority | 设置 → 高级 → 进程优先级 | global |
| Sample rate, channels, devices | Settings → Audio | 设置 → 音频 | per profile |
| Audio bitrate, track count | Settings → Output → Audio | 设置 → 输出 → 音频 | per profile |
| Per-source track assignment | Edit → Advanced Audio Properties | 编辑 → 高级音频属性 | scene collection |
| Remux MKV to MP4 | File → Remux Recordings | 文件 → 重新封装录像 | — |

The zh-CN column is the only localization in this reference; everything else
uses the default UI labels so the skill stays portable.

### Exact on-screen labels (zh-CN)

Quote these verbatim. A paraphrased label sends the user hunting for a control
that does not exist — `颜色格式` is not in the panel, `色彩格式` is.

| Block label | zh-CN on-screen label |
| --- | --- |
| Encoder | 编码器 |
| Rate ctrl | 速率控制 |
| CQ level | CQ 级别 |
| Preset | 预设 |
| Tuning | 调优 |
| Look-ahead | 前瞻 |
| B-frames | 最大 B 帧 |
| Profile | 配置文件 |
| Color fmt | 色彩格式 |
| Color space | 色彩空间 |
| Color range | 色彩范围 |
| Multipass | 多次编码模式 |
| Keyframe | 关键帧间隔 |
| Container | 录像格式 |
| Base canvas | 基础(画布)分辨率 |
| Output scale | 输出(缩放)分辨率 |
| FPS | 常用 FPS |
| Downscale filter | 缩放过滤器 |

Common paraphrases that do not exist in the panel: `颜色格式`, `颜色空间`,
`颜色范围`, `调谐`, `多重采样`.

Profiles store Output, Audio, and Video. General, Stream, Advanced, and Hotkeys
are global and shared across profiles — this is why process priority cannot be
kept per mode.

To auto-select a mode, launch with `--profile "<name>"` in a shortcut or script.

## 7. Downscale filter

Only applies when canvas ≠ output resolution. Set `Lanczos` — the default
bicubic is visibly softer on text. If canvas equals output, the filter has no
effect and is not worth tuning.
