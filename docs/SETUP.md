# Preparing a machine

The studio is used by a model such as Claude, which needs these tools on the machine it works on. A person only needs this page to
prepare that machine or to check that it works.

## What you need

- Windows 10 or 11, a Mac with an Apple chip (M1 or newer), or Linux on an Intel or AMD processor
- 16 GB of memory and about 20 GB of free disk
- An internet connection the first time, and to load the 2D animation library at the finishing step

A graphics card is not needed. The studio renders on the processor.

## 1. Install the basics (once)

**Windows.** Open PowerShell as administrator, run this, then restart the computer. Do everything after that inside the
**Ubuntu** app it installs.

```powershell
wsl --install -d Ubuntu
```

**Ubuntu (including inside Windows).**

```bash
sudo apt update && sudo apt install -y git curl ffmpeg unzip software-properties-common libegl1 libgl1 libxi6 libxrender1 libxkbcommon0 libsm6
```

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa && sudo apt install -y python3.13 python3.13-venv
```

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs
```

**Mac.** Install [Homebrew](https://brew.sh) first, then:

```bash
brew install git ffmpeg python@3.13 node@22 && brew link --overwrite --force node@22
```

## 2. Get the studio (once)

```bash
git clone https://github.com/Anas-Altaf/momot-content-studio.git && cd momot-content-studio
```

```bash
tools/setup.sh
```

It downloads about 7 GB, mostly the voice model, and ends with "Studio stack ready". Run it again at any time; it only fetches what is missing.

## 3. Check that it works

One still picture first. It takes seconds and proves everything works:

```bash
.studio/py/bin/python engine/stage.py episodes/lift-a-rock landscape --check 2
```

```bash
.studio/py/bin/python engine/stage.py episodes/why-coffee-goes-cold landscape --check 2
```

The pictures are `check-landscape-00.png` in `episodes/lift-a-rock` and `episodes/why-coffee-goes-cold`. The first Everyday picture downloads
its character, fabrics and photographs, so it takes longer.

Then a **draft video** of each: small and a little rough, but with voice, music and subtitles.

```bash
tools/make.sh episodes/lift-a-rock landscape draft
```

```bash
tools/make.sh episodes/why-coffee-goes-cold landscape draft
```

The videos are saved as `lift-a-rock-landscape-draft.mp4` and `why-coffee-goes-cold-landscape-draft.mp4` in the same folders.

On Windows, this opens the folder in File Explorer:

```bash
explorer.exe episodes
```

## If something goes wrong

| Message | Do |
|---|---|
| "Python 3.13 is needed" | Install it as in step 1, then run `tools/setup.sh` again |
| A file ending in `.so` cannot be opened | On Ubuntu, run the first `apt install` line again |
| Very slow | Use `draft`, close other programs, plug in the laptop |
| Anything else | Copy the last ten lines of the message to Claude |

Tested on Linux. The Windows (WSL) and Mac steps have not been tried on a real machine yet.
