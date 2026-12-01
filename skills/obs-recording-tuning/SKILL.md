---
name: obs-recording-tuning
description: Tune OBS Studio recording settings for screen and gameplay capture on Windows using NVENC (AV1/HEVC/H.264) or x264 — choose the encoder, rate control, color format and presets, and diagnose soft UI text, oversized files, or dropped frames. Use when configuring OBS recording quality, choosing between NVENC and x264, fixing blurry code or menu text in recordings, shrinking recording size without visible quality loss, or explicitly asking for a new OBS profile file to be generated. Not for live-stream bitrate tuning, editing or export codec choice, or OBS audio mixing.
---

# OBS Recording Tuning

Record at the highest quality the machine can sustain. The two dominant mistakes
are choosing the encoder by the wrong resource, and lowering quality settings to
fix a problem that lives upstream of the encoder.

## Scope

- Windows OBS Studio 29+ with NVIDIA NVENC, or x264 on CPU.
- Recording only. Streaming, editing/export, and audio mixing are out of scope.
- Advice by default. The user applies changes in the UI, and a `--profile` launch
  flag that selects an existing profile is the only unasked automation.
- Writing profile files is opt-in and gated. Do it only when the user explicitly
  asks for a profile to be generated, OBS is closed, and the target name is new.
  Follow `references/profile-generation.md`; its four preconditions are refusal
  gates, not suggestions. Never modify an existing profile, `global.ini`,
  `user.ini`, or the scene collection.
- AMD AMF and Intel QSV expose different parameter names. The decision logic
  below still holds; the exact values do not.

## Step 1 — Classify the content

Pick exactly one route. They are not interchangeable.

| Content | Route |
| --- | --- |
| Gameplay, VR, anything real-time bound | NVENC |
| Software demo, IDE, terminal, slides, browser, documents | x264 |
| A game being demonstrated as the subject | NVENC |
| Playing and streaming simultaneously | NVENC |

**The split is a resource question, not a performance question.** x264 takes
8–12 CPU threads. Most games are bound by one or two P-cores on the main thread,
so x264 steals exactly the cores that set the frame rate, producing stutter and
input latency. NVENC runs on a dedicated GPU block; its cost is roughly 1–5% of
frame rate with no observable input latency. Do not choose x264 because "the CPU
is strong enough" — that is the wrong axis.

## Step 2 — Find the real quality lever

**Color format decides more than rate control.** Consumer NVENC is limited to
4:2:0; chroma is quartered and colored edges bleed no matter how low the
quantization goes. x264 supports I444, which keeps chroma at full resolution.

For code, syntax highlighting, colored buttons, or any small colored text, I444
is the only lever that visibly fixes softness. Rate control cannot.

## Step 3 — Apply the parameter block

Read `references/parameters.md` for complete blocks, the encoder capability
matrix, preset scaling by resolution, and size estimates.

Starting points:

| Route | Encoder | Rate control | Quality | Color |
| --- | --- | --- | --- | --- |
| Gameplay | NV AV1 (Ada+) | CQP | 24 text-heavy / 26 general / 28 fast motion | P010 |
| Gameplay | NV HEVC (Ampere) | CQP | 20–22 | P010 |
| Screen / teaching | x264 | CRF | 16 | I444 + `high444` |

## Step 4 — Verify

Read `references/verify.md`. Confirm the produced file's actual parameters before
reporting success — drivers and OBS silently fall back when a format or profile
pair is unsupported. After editing this skill, run `scripts/check.py`.

## Non-obvious rules

- **Never carry a quality number across encoders.** AV1 QP 18 ≈ H.264 QP 11;
  AV1 QP 26 ≈ H.264 QP 19. Porting a QP value between encoders is the most
  common cause of both oversized files and needless quality loss.
- **Solve softness upstream first.** Game render scale below 100%, DLSS/FSR, TAA,
  canvas ≠ output resolution, and player-side scaling all soften text more than
  any encoder setting. Compare a native-resolution screenshot against an
  extracted recording frame before touching encoder parameters.
- **Lower the preset before lowering quality.** Preset trades CPU for file size
  only; rate control trades quality for file size. On encoding overload, drop the
  preset.
- **Record at 1:1 pixel mapping.** Canvas and output must equal the native
  capture resolution. Downscaling destroys small text permanently.
- **P010 requires HEVC or AV1.** NVENC H.264 is 8-bit only and rejects it.
- **Keep recording rate control on CQP/CRF.** CBR is for streaming.
- **Preset is bounded by real-time throughput, not by the CPU's benchmark
  score.** Leave headroom for whatever the recording is demonstrating.

## Do not

- Do not use `zerolatency` or low-latency tuning for recording; it disables
  B-frames and look-ahead for no benefit.
- Do not use `stillimage` tuning unless frames are genuinely static (slide decks);
  it weakens deblocking and worsens motion.
- Do not set long keyframe intervals on footage that will be edited.
- Do not raise quality settings to fix chroma bleed — that is 4:2:0, not rate.
- Do not apply the gameplay block to screen recording or vice versa.

## Output contract

A tuning answer is a **walkthrough**, not a diff table. The user must be able to
apply it by clicking through OBS once, in order, without searching for anything.

Structure, in this order:

1. **Panel groups.** Group every change under the OBS panel it lives in, using
the path and the on-screen label from `references/parameters.md` §6. One group
per panel, ordered in click order. Never split one panel across groups, and never
list a setting without its panel — a setting name alone is not actionable.
2. **Rows inside a group.** `Label | Current | Set to | Why`, where `Label` is
the on-screen text the user will actually see, not an internal token.
3. **Restart flags.** Mark any group that only takes effect after restarting OBS
or restarting the output.
4. **Unchanged list.** One line naming what was deliberately left alone, so the
user does not "helpfully" change it too.
5. **Checks outside OBS.** Game render scale, TAA, display scaling, player
scaling — kept separate from the panel groups, because they are not OBS settings.

Rules:

- `Current` comes only from what the user stated. Write `unknown` otherwise and
promote that row into a read-this-first step. Never invent it.
- Use the exact on-screen label from the label table in `references/parameters.md`
§6. Never translate or paraphrase it — a wrong label sends the user hunting for
  a control that does not exist.
- Never instruct a value the user's build does not offer. When the UI shows fewer
options than a block in `references/parameters.md`, name the nearest lower-cost
substitute, say that the preferred value is absent, and use it in the table.
- Order groups by click order, not by importance. Click order follows the
  Settings sidebar: General, Stream, Output, Audio, Video, Hotkeys, Accessibility,
  Advanced. A Video group always precedes an Advanced group; Advanced is last.
- When a symptom is reported, diagnose before prescribing. If the cause is
upstream, the panel groups collapse to the upstream checks and no encoder rows
appear.

## Diagnosis

Symptom-driven troubleshooting — soft text, oversized files, encoding overload,
washed-out color, playback stutter — lives in `references/diagnosis.md`.
