# Run it on your computer

## What you need

- Windows 10 or 11, a Mac with an Apple chip (M1 or newer), or Linux on an Intel or AMD processor
- 16 GB of memory and about 15 GB of free disk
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

It ends with "Studio stack ready". Run it again at any time; it only fetches what is missing.

## 3. Test each theme

One still picture first. It takes seconds and proves everything works:

```bash
.studio/py/bin/python engine/stage.py episodes/meet-kai landscape --check 2
```

```bash
.studio/py/bin/python engine/stage.py episodes/meet-ivy landscape --check 2
```

The pictures are `check-landscape-00.png` in `episodes/meet-kai` and `episodes/meet-ivy`. The first Everyday picture downloads
its character, fabrics and photographs, so it takes longer.

Then a **draft video** of each: small and a little rough, but with voice, music and subtitles.

```bash
tools/make.sh episodes/meet-kai landscape draft
```

```bash
tools/make.sh episodes/meet-ivy landscape draft
```

The videos are saved as `meet-kai-landscape-draft.mp4` and `meet-ivy-landscape-draft.mp4` in the same folders.

On Windows, this opens the folder in File Explorer:

```bash
explorer.exe episodes
```

## 4. Make your own test

```bash
cp -r episodes/meet-kai episodes/my-test && rm -f episodes/my-test/speech.json
```

Open `episodes/my-test/episode.json` in a text editor and change it. Every word used as a moment (`"at": "know"`) must still be
in `text`. Then:

```bash
tools/make.sh episodes/my-test landscape draft
```

After changing `text` again, delete `speech.json` and the `frames-landscape-draft` folder before the next draft.

## 5. Full quality

```bash
tools/make.sh episodes/my-test landscape
```

This can take hours. It is safe to stop with Ctrl+C: this command carries on from where it stopped:

```bash
tools/make.sh episodes/my-test landscape render && tools/make.sh episodes/my-test landscape finish
```

## If something goes wrong

| Message | Do |
|---|---|
| "Python 3.13 is needed" | Install it as in step 1, then run `tools/setup.sh` again |
| A file ending in `.so` cannot be opened | On Ubuntu, run the first `apt install` line again |
| "is not in the script" | A moment in `episode.json` names a word that is not in `text` |
| Very slow | Use `draft`, close other programs, plug in the laptop |
| Anything else | Copy the last ten lines of the message to Claude |

Tested on Linux. The Windows (WSL) and Mac steps have not been tried on a real machine yet.
