# Opt-in profile generation

The default posture is advice only. This file covers the single exception: the
user explicitly asks for a profile file to be generated.

## Preconditions

All four must hold. When any fails, stop, name the failed precondition, and answer
with the normal panel walkthrough from `SKILL.md`. A failed gate is refused, not
negotiated.

1. **Explicit request.** "Tune my recording" is not a request to write files. A
   qualifying ask names the artifact: generate the profile, write the config,
   create a profile file.
2. **OBS is closed.**

   ```
   tasklist /FI "IMAGENAME eq obs64.exe"
   ```

   The pass condition is `INFO: No tasks are running`. OBS holds the whole profile
   in memory and rewrites `basic.ini` on exit, so a file written underneath a
   running OBS is either overwritten or left disagreeing with the running state.
3. **The name is new.** Abort when `basic/profiles/<new>/` already exists. There is
   no merge path and no overwrite path.
4. **The name is not the active profile.** Read `[Basic] ProfileDir` from
   `user.ini` and refuse a match.

## Copy, never author

A profile carries roughly ninety keys. A hand-authored `basic.ini` silently drops
`[Panels]`, `[Hotkeys]`, `[Audio]`, and `[SimpleOutput]`, and OBS then fills them
with defaults that do not match the user's machine.

```powershell
$root = "$env:APPDATA\obs-studio\basic\profiles"
$src  = Join-Path $root "<template>"
$dst  = Join-Path $root "<new>"
if (Test-Path $dst) { throw "target profile exists" }
Copy-Item $src $dst -Recurse
Get-ChildItem $dst -Filter "*.bak*" | Remove-Item
```

`<template>` is an existing profile the user names. Never the active one, and never
one they have not confirmed as a starting point.

## The only keys a generator may change

| File | Key | Why |
| --- | --- | --- |
| `basic.ini` | `[General] Name` | must equal the directory name |
| `basic.ini` | `[Video] BaseCX BaseCY` | canvas size |
| `basic.ini` | `[Video] OutputCX OutputCY` | output scale |
| `basic.ini` | `[Video] FPSType FPSCommon FPSInt FPSNum FPSDen` | frame rate |
| `basic.ini` | `[Video] ScaleType` | which downscale filter |
| `basic.ini` | `[Video] ColorFormat ColorSpace ColorRange` | see the value tables |
| `basic.ini` | `[AdvOut] RecEncoder RecFormat2 RecTracks` | encoder id, container, tracks |
| `basic.ini` | `[AdvOut] RecFilePath` | only when the user asks; otherwise leave the copied path |
| `recordEncoder.json` | whole file | holds encoder parameters only, and is per profile |

Everything else stays exactly as copied.

## Value tables

`[AdvOut] RecEncoder`:

| Route | Value |
| --- | --- |
| NVENC AV1 | `obs_nvenc_av1_tex` |
| NVENC HEVC | `obs_nvenc_hevc_tex` |
| NVENC H.264 | `obs_nvenc_h264_tex` |
| x264 | `obs_x264` |

`[Video]`:

| Key | Values |
| --- | --- |
| `ColorFormat` | `NV12` 8-bit 4:2:0, `P010` 10-bit 4:2:0, `I444` 8-bit 4:4:4 (x264 only) |
| `ColorSpace` | `709`, or `2100` for HDR only |
| `ColorRange` | `Partial`, `Full` |
| `FPSType` | `0` common, `1` integer, `2` fractional |
| `ScaleType` | `lanczos`, `bicubic`, `bilinear`, `area`, `nearest` |

## recordEncoder.json

Write only keys observed in a working profile. Known good: `rate_control`, `crf`,
`cqp`, `preset`, `profile`, `bf`, `keyint_sec`. Do not invent keys for tuning,
multipass, or look-ahead — set those in the UI instead. An invented key is skipped
silently, and the user believes it applied.

| Route | Body |
| --- | --- |
| NVENC AV1 gameplay | `{"rate_control":"CQP","preset":"p7","cqp":26,"bf":4,"keyint_sec":2}` |
| NVENC HEVC gameplay | `{"rate_control":"CQP","preset":"p7","cqp":22,"bf":4,"keyint_sec":2}` |
| NVENC H.264 gameplay | `{"rate_control":"CQP","preset":"p7","cqp":17,"bf":4,"keyint_sec":2}` |
| x264 screen or teaching | `{"rate_control":"CRF","crf":16,"preset":"slow","profile":"high444","keyint_sec":1}` |

## Pairing invariant

A written profile is rejected or silently downgraded when these three disagree.
Keep them consistent or the file will not mean what it says.

| `ColorFormat` | `profile` | `RecEncoder` |
| --- | --- | --- |
| `NV12` | `high` | any |
| `I444` | `high444` | `obs_x264` only |
| `P010` | `high` | `obs_nvenc_hevc_tex` or `obs_nvenc_av1_tex` only |

`P010` with `obs_nvenc_h264_tex` falls back to 8-bit.

## Post-checks

Report these as required steps, not optional ones.

1. Start OBS and confirm the name appears in the Profile menu.
2. Record ten seconds of representative content.
3. Probe the file as described in `verify.md` §1. The `pix_fmt` and `profile`
   fields must match the pairing table; `yuv420p` on an `I444` route means the
   pairing broke.
4. If the probe disagrees, report the mismatch and stop. Do not tune quality
   numbers against a profile that already failed its invariant.

## Never written

`global.ini`, `user.ini`, `basic/scenes/`, `plugin_config/`, `streamEncoder.json`,
and any existing profile directory. Process priority lives in `global.ini` and is
global, so no profile can carry it.
