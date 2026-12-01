# pi-skill-obs-recording-tuning

A [Pi](https://pi.dev) package that ships one skill: **obs-recording-tuning**.

Tune OBS Studio recording settings for screen and gameplay capture on Windows —
choose the encoder by the resource that actually binds (NVENC for real-time
content, x264 for screen/teaching), pick rate control, color format and preset,
and diagnose soft UI text, oversized files or dropped frames before changing a
single encoder parameter.

## Install

Install straight from git — no npm publish, no reserved package name:

```bash
pi install git:github.com/xxooxxooxx/obs-recording-tuning

# pin a tag or commit so updates stay deliberate
pi install git:github.com/xxooxxooxx/obs-recording-tuning@v1.0.0

# try it for one session without touching settings
pi -e git:github.com/xxooxxooxx/obs-recording-tuning
```

Personal installs are written to `~/.pi/agent/settings.json`; add `--local` to
write `.pi/settings.json` for a single project instead. Remove with
`pi remove git:github.com/xxooxxooxx/obs-recording-tuning`, refresh with
`pi update --extensions` (a bare source tracks the default branch; a pinned ref
stays put).

Pi identifies a git package by repository URL, not by the `name` field, so
renaming the repo would require reinstalling.

Other ways to load the same skill locally are in `INSTALL.md`.

## Use

The skill is advertised to the model at startup and loads when a request matches
its description. To force it:

```
/skill:obs-recording-tuning 用 NVENC AV1 录代码演示，文字糊，怎么设置
```

Arguments after the command are appended to the skill instructions as the user
request.

## What is inside

```
skills/obs-recording-tuning/
├── SKILL.md                     encoder routing, quality levers, output contract
├── references/
│   ├── parameters.md            parameter blocks, capability matrix, zh-CN label table
│   ├── diagnosis.md             symptom-driven troubleshooting
│   ├── verify.md                confirm the produced file's real parameters
│   └── profile-generation.md    opt-in profile file generation, gated
└── scripts/
    └── check.py                 structural self-check (python, stdlib only)
```

## Scope and safety

- Windows, OBS Studio 29+, NVIDIA NVENC or x264. AMD AMF and Intel QSV expose
  different parameter names; the routing logic holds, exact values do not.
- Recording only. Streaming, editing/export and audio mixing are out of scope.
- Advice by default. Writing an OBS profile file is opt-in, refuses to run while
  OBS is open, refuses to overwrite, and never touches `global.ini`, `user.ini`
  or the scene collection.

## Verify the skill's structure

```bash
python skills/obs-recording-tuning/scripts/check.py
```

Exit code 0 means the structural and cross-file checks pass. It is not proof of
advice quality; `references/verify.md` covers the behavioural check.

## License

MIT
