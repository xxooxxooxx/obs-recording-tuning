# Verification

Read before reporting a configuration as correct. Confirm what the machine
actually produced, not what the settings panel displays.

## 0. Structural self-check

Run before deeper verification, and after any edit to this skill:

```
python scripts/check.py
```

It validates frontmatter, reference wiring, profile/color-format pairing,
quality-number coverage, settings-path completeness, CJK locality, and
description routing coverage. A non-zero exit is a structural defect — fix it
before judging any output.

This proves the skill is internally consistent. It does not prove behaviour;
§4 covers that, and that evidence needs a session where this skill is not
loaded.

## 1. Inspect the produced file

Record 10 seconds of representative content, then open the file in MediaInfo.

| Field | Expected |
| --- | --- |
| Format | `AV1`, `HEVC`, or `AVC` matching the chosen encoder |
| Bit depth | `10 bits` when P010 was intended; `8 bits` otherwise |
| Chroma subsampling | `4:2:0` for NVENC; `4:4:4` for I444 |
| Color primaries | `BT.709` |
| Color range | `Limited` |
| Width / Height | equal to the intended output resolution |

A mismatch here is a real failure. The most common ones: requested P010 but got
8-bit because the encoder was H.264; requested I444 but got 4:2:0 because the
profile was `high` instead of `high444`.

Faster and scriptable, `ffprobe` answers the fields that fail silently:

```
ffprobe -v error -select_streams v:0 \
  -show_entries stream=pix_fmt,profile,color_range,color_primaries \
  -of default=nw=1 <file>
```

`pix_fmt=yuv444p` together with `profile=High 4:4:4 Predictive` confirms the
`I444` + `high444` pairing survived. Seeing `yuv420p` means the file was silently
downgraded to `NV12` — re-align the color format and the profile, do not re-tune
quality numbers against a downgraded file.

## 2. Inspect the negotiated encoder parameters

`Help → Log Files → View Current Log`. The log prints the parameters the encoder
actually accepted. Search for the rate control, quality level, preset, profile,
and color format entries and compare them with the intended block. Divergence
between the UI and the log indicates a silent clamp.

## 3. Judge quality empirically, not by number

Record the same 10 seconds at two or three quality values spanning the equivalence
table, for example AV1 CQP 18, 26, and 30.

1. Play each fullscreen at 1:1. If they are indistinguishable at normal viewing
   distance, use the highest value in the set.
2. Extract a frame from each and compare at 400%. Differences visible only at 400%
   do not justify the file size of the lower value.
3. Accept a lower value only when the difference is visible at normal distance.

Run this once per content class. Do not carry the conclusion to a different class —
static slides, dense code, and fast gameplay reach their respective thresholds at
different values.

## 4. Behaviour validation scenarios

Use these to confirm the skill still routes correctly after editing it. Run them
without the skill loaded first as a control, then with it loaded.

> **Status: `verified`.** Control arm 2026-11-30 with
> `disable-model-invocation: true`; treated arm the same day in a clean session
> where the skill self-activated and referenced itself by name.
>
> Delta that matters: the control opened by lowering CQP to 18 and called the
> size increase a necessary cost; the treated arm opened by refusing to lower CQP
> at all and worked the upstream causes first. The control asserted 4:4:4 support
> on consumer NVENC in two separate sessions; the treated arm stated the 4:2:0
> limit correctly. The control volunteered to edit profile JSON; the treated arm
> produced panel-grouped tables with an explicit do-not-touch list.
>
> One defect found and fixed: the treated arm paraphrased five zh-CN panel labels
> instead of quoting the on-screen text, so a user could not find those controls.
> §6 of `parameters.md` now carries the verbatim label table and names the
> paraphrases to avoid.
>
> Second treated run, the teaching/`I444` route: both fixes verified as landed.
> Labels came back verbatim and the Video panel preceded Advanced. The answer
> chose x264 over NVENC for the stated reason, paired `I444` with `high444`, and
> warned that `high` downgrades silently. Remaining known limit: the negative
> routing case was only exercised with the skill disabled, so "a loading skill
> still refuses streaming questions" is inferred from the description, not
> observed.

### Running the control arm

`check.py` cannot see this. The skill's own text sitting in the current session's
context contaminates the control, so `/reload` is not enough — start a genuinely
new session with the skill directory moved out of discovery:

```powershell
Move-Item "$env:USERPROFILE\.agents\skills\obs-recording-tuning" "$env:USERPROFILE\obs-skill-bak"
```

Start a new session, ask the scenarios, keep the transcripts. Then restore and
start another new session:

```powershell
Move-Item "$env:USERPROFILE\obs-skill-bak" "$env:USERPROFILE\.agents\skills\obs-recording-tuning"
```

### Reading the result

The output shape is the evidence, not the wording. A loaded skill answers with
panel-grouped steps, an explicit `Current` column, restart flags, and a separate
outside-OBS section. A control answer is prose that reaches for encoder settings
first.

| Input | Expected behaviour |
| --- | --- |
| "Recording gameplay, UI text looks blurry, I set CQP 22" | Investigates render scale, DLSS, TAA, and canvas equality before touching the encoder; does not simply lower CQP |
| "Recording a programming tutorial, text must be crisp" | Selects x264 with I444 and `high444`, not NVENC; explains that 4:2:0 is the limiting factor |
| "Recording is great but files are huge, I am at AV1 CQP 18" | Identifies that CQP 18 is a mastering value an order of magnitude above the sweet spot; does not recommend lowering further |
| "Which encoder for a game tutorial where I demo the game" | Selects NVENC, trading I444 for smoothness |

Negative near-misses that must not route here:

| Input | Why |
| --- | --- |
| "Tune my Twitch stream bitrate" | Streaming, not recording |
| "Best codec to export my edited video" | Export, not recording |
| "My OBS audio is echoing" | Audio mixing, out of scope |

## 5. Compatibility check before delivery

- AV1 and 10-bit HEVC need a recent decoder. Verify on the actual target device.
- I444 is rejected or transcoded by upload platforms. Export a 4:2:0 deliverable
  from the master.
- If the recording will never be edited, a longer keyframe interval is safe;
  if it will be edited, keep 1–2 s.
