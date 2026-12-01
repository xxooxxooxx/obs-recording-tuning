# 安装方式

主渠道是 git，无需 npm 发布、不占包名。

## 1. 从 GitHub 安装（推荐）

```bash
pi install git:github.com/xxooxxooxx/obs-recording-tuning
```

- 安装位置由 Pi 管理，声明写进 `~/.pi/agent/settings.json`
- 默认跟默认分支（`main`），`pi update --extensions` 拉到最新
- 想固定版本：`pi install git:github.com/xxooxxooxx/obs-recording-tuning@v1.0.0`
  （tag 或 commit 都行，固定后 update 不会移动）
- 卸载：`pi remove git:github.com/xxooxxooxx/obs-recording-tuning`

仓库若是私有的，Pi 调用的 `git clone` 需要已有凭据（`gh auth login` 或
credential helper），否则会卡在认证上。

## 2. 本机目录，不经过 git

```bash
pi install E:/work/pi/obs-recording-tuning     # 注册成本地包，读原目录
pi -e E:/work/pi/obs-recording-tuning          # 单次试用，不写配置
pi --skill E:/work/pi/obs-recording-tuning/skills/obs-recording-tuning
```

本地包是原地读取，改文件立即生效，不用重装。

## 3. 纯复制到 skill 目录

```bash
cp -r skills/obs-recording-tuning ~/.agents/skills/
```

Pi 自动扫描 `~/.agents/skills/`；项目内共享用 `<repo>/.agents/skills/`。
这条没有任何版本概念，更新靠手动覆盖。

## 发布这个仓库

```bash
cd E:/work/pi/obs-recording-tuning
git remote add origin https://github.com/xxooxxooxx/obs-recording-tuning.git
git push -u origin main
git push origin v1.0.0        # 只在想固定版本时打 tag
```

## 修改后自检

```bash
python skills/obs-recording-tuning/scripts/check.py   # 必须 exit 0
```

只校验结构与跨文件一致性；行为验证见 skill 内 `references/verify.md`。
