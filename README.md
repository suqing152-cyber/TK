# TK

把一篇 X 长文，拆成一条能发抖音 / TikTok 的竖版短视频。

这个仓库存的是 2026-12-19 对 CASH 卡师这条帖子的一次实测：先解析，再按它的方法做一条 20 秒左右的样片。

- 原帖：https://x.com/cashinmyhouse/status/2133934951032836500
- 解析：[docs/analysis.md](docs/analysis.md)
- 口播稿与分镜：[docs/script.md](docs/script.md)
- 渲染脚本：[render_tk.py](render_tk.py)

## 样片

本地仓库里有完整成片和分轨：

- `output/tk-article-to-video-9x16.mp4`：720×1280，30fps，20.4 秒，带配音、配乐和转场音效
- `output/tk-article-to-video-9x16-silent.mp4`：同画面无声版
- `output/voice.mp3`：配音
- `output/music.wav`：原创合成配乐
- `output/sfx.wav`：转场音效
- `output/contact-sheet.jpg`：六个场景的抽帧总览

GitHub 上的这份是文字和代码部分。视频、音频是二进制文件，没有跟这次的文字快照一起推上来，成片在本地 `~/workspace/TK/output/`。

## 怎么重跑

需要 Python 3、Pillow、NumPy、FFmpeg，以及 Noto Sans CJK 字体。配音文件已经在 `output/voice.mp3`，直接跑：

```bash
python3 render_tk.py
```

改口播或分镜时，先改 [docs/script.md](docs/script.md)，再同步改 `render_tk.py` 里的 `SCENES`，重新配音后渲染。

## 说明

样片是我们按帖子的方法自己写的渲染代码，没有复制或运行帖子作者仓库里的代码。原项目是 Cash-Article-2-Video，MIT 许可，链接见解析文档。
