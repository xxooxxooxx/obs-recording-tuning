# Diagnosis

Read when the recording looks wrong. Work top-down: each block rules out a whole
cause class before the next one is considered. Resolve upstream causes first —
they dominate and they make encoder tuning pointless.

## 0. Establish the baseline before changing anything

Take a full-resolution screenshot of the content (`Win + Shift + S`).
Extract one recording frame at the same moment. Open both at 400%.

| Comparison | Conclusion |
| --- | --- |
| Screenshot sharp, frame soft | Encoder-side loss |
| Both soft | Upstream capture or rendering |
| Playback-soft but frame-extract sharp | Player-side scaling |

Play the recording fullscreen at 1:1 pixel mapping before judging sharpness. A
1080p file viewed in a window on a 1080p display is being resampled, and the
softness belongs to the player.

## 1. Text or UI looks soft

**Screen content first.** For code, terminals, documents, and menus the upstream
causes are not the gameplay ones. Check these before anything else:

1. **Font size.** Below roughly 18 px at 1080p a glyph occupies too few pixels to
   survive any quantization. Raising the editor or terminal font is the highest
   yield fix available and needs no OBS change at all.
2. **Subpixel antialiasing.** ClearType and subpixel AA draw colored fringes on
   glyph edges. Chroma subsampling destroys exactly those fringes and leaves
   colored smears. Switch the editor or terminal to grayscale antialiasing.
3. **Theme contrast.** Colored text on a light background loses chroma detail
   first. Higher text-to-background contrast survives compression better.
4. **Editor zoom.** A zoomed-out editor scales glyphs down before OBS sees them;
   no encoder setting recovers that.

Then continue with the capture-side list below.

Check in order. Stop at the first cause that applies.

1. **Render resolution.** Game render scale below 100%, or DLSS/FSR/XeSS on
   performance or balanced, or dynamic resolution. At 1080p output, DLSS balanced
   renders roughly 626p. Nothing downstream can recover this.
2. **TAA.** Temporal anti-aliasing accumulates frames and smears static detail.
   At 1080p, small text occupies 8–12 pixels and does not survive it.
3. **Canvas ≠ output ≠ native.** Any two of these differing means resampling.
   Set all three equal. Confirm the downscale filter is Lanczos if scaling is
   genuinely required.
4. **Windows display scaling.** 125% or 150% on a borderless-windowed game makes
   the game render at a scaled logical resolution. Use exclusive fullscreen or
   verify the in-game resolution.
5. **Color format.** Colored text and icons are chroma-limited at 4:2:0. If the
   softness affects only colored elements while white text stays crisp, this is
   the cause, and only I444 on x264 resolves it.
6. **Rate control.** Lower the quality number. If the value is already near the
   top of the equivalence table, further reduction will not help and the cause is
   above.

Symptom-to-cause shortcut: white or gray text soft → 1–4. Only colored elements
soft → 5. Everything slightly soft including gradients → 6.

## 2. Recording files are too large

Do not lower quality first.

1. **Check the encoder before the number.** Confirm the quality value is on the
   right row of the equivalence table. Carrying an H.264 value into AV1, or the
   reverse, is the usual root cause. AV1 CQP 18 is a mastering setting and is
   roughly 3× larger than the perceptual sweet spot at 26.
2. **Confirm the value actually applied.** Some encoders silently clamp. Check
   the produced file with `verify.md`.
3. **Drop multipass.** Negligible under CQP.
4. **Raise the keyframe interval** if the footage will not be edited. 2s → 8s
   saves roughly 10–15%.
5. **Reduce frame rate** if 60 is not required.
6. **Only now lower quality**, and stop once the equivalence table's bottom row is
   reached.

Sanity check on whether the target is even meaningful: a platform that re-encodes
uploads discards most of the quality a very low QP bought.

## 3. Encoding overload, dropped frames, or stutter

1. **Distinguish the two failures.** Encoding overload (OBS reports it, file frame
   rate is accurate) means the encoder cannot keep up. Game stutter with accurate
   recording means the recorder is stealing resources.
2. **Encoding overload** → lower the preset, not the quality. Then close other
   encoders: do not run a high-bitrate recording and a high-bitrate stream at once
   on a consumer card.
3. **Game stutter with x264** → the wrong route. Switch to NVENC. x264 competes
   for the P-cores the game's main thread needs.
4. **Game stutter with NVENC** → check process priority and try toggling Windows
   hardware-accelerated GPU scheduling off and on; the interaction is
   driver-version dependent.
5. **Overload despite spare CPU** on a P/E hybrid Intel CPU → pin OBS to P-cores.
6. **Screen recording where the demonstrated app stutters** → lower the preset.
   The demonstration must stay smooth; the file size is invisible by comparison.

## 4. Colors look washed out, too dark, or crushed

This is almost always a range mismatch, not a color-space mismatch.

- Set color space `Rec.709` and color range `Partial` for all SDR content. Rec.2100
  is HDR only and produces a flat, low-contrast image when misapplied.
- If the image is flat and grey, a full-range source is being tagged and decoded
  as limited. If blacks crush and highlights clip, the reverse.
- Change the player or its range handling before changing OBS: the tag is usually
  correct and the decoder is not.
- Check HDR first when the desktop itself looks wrong: with system HDR enabled and
  an SDR recording path, tone mapping produces a soft, washed result.

## 5. Playback stutters or fails

- Encoding is fine, decoding is not. Confirm the file plays in mpv or VLC before
  treating it as a recording defect.
- AV1 needs a recent decoder. Older televisions, phones, and editors fail.
- 10-bit HEVC and AV1 are less widely supported than 8-bit. Windows' built-in
  player may show black video.
- I444 will be rejected or transcoded by upload platforms and some editors. Keep
  it as a master and export 4:2:0 for delivery.

## 6. Audio problems

- Silence or a missing track → confirm track assignment in `Edit → Advanced Audio
  Properties`
  and that the track is enabled in the recording output, not only in the mixer.
- Microphone and desktop audio should be on separate tracks; a combined track
  cannot be fixed in editing.
- Low volume is a gain-staging issue at the source, not a bitrate issue.

## 7. Escalation

If steps 1–6 do not explain the symptom, capture OBS's log
(`Help → Log Files → View Current Log`) which prints the encoder parameters
actually
negotiated, and compare against the intended block in `parameters.md`. A silent
fallback between the UI and the log is a real failure mode.
