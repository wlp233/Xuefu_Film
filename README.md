# 风过一峰 · 学府校区

**[打开三维校园](https://wlp233.github.io/Xuefu_Film/)　·　[直接走进教室](https://wlp233.github.io/Xuefu_Film/#room)**

> **想下载或编辑 Blender 源文件？[看下载说明](BLENDER-SOURCES.md)。** 13 个 `.blend` 场景在 [v1.0 发布页](https://github.com/wlp233/Xuefu_Film/releases/tag/v1.0) 的 `Xuefu-Scenes.zip` 与 `Xuefu-Assets.zip` 附件中。**页面上的 Code → Download ZIP 不含 `.blend`。**

用电脑或手机浏览。拖动旋转，滚轮或双指缩放，点击地点标记飞往校门、图书馆、一峰楼或操场。进入教室后可在后排、讲台、窗边手记和走廊之间切换，也可以拖动环视。电脑支持 W A S D 或方向键移动。

网页版从影片的校园与教室 Blender 工程导出，采用独立加载的三维网格。教室是创作还原，教学楼上的入口仅用于导览。树冠使用原场景的多视角渲染贴图，周边建筑保留简化体块。请使用支持 WebGL 2 和 DecompressionStream 的现代浏览器。

网页资源存放在 [docs](docs/) 中，由 GitHub Pages 直接发布。可在仓库根目录执行 `python -m http.server 8000 --directory docs`，再打开 `http://localhost:8000/` 预览。网页使用 [Three.js 0.180.0](docs/vendor/three.LICENSE.txt)，运行库和模型均随站点提供。

![校园鸟瞰、一峰楼与天文台星轨](docs/cover.jpg)

一架纸飞机从教室窗边出发，掠过泉州一中学府校区的跑道。镜头升到古城上空，日光渐暗，最后停在天文台的星轨下。

**56 秒 · 4K · 30 fps · 立体声**　　[下载 1080p · 94 MB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-1080p.mp4)　·　[下载 4K · 536 MB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-4K.mp4)　·　[竖版海报](docs/poster.jpg)

前 48 秒由 13 个 Blender 场景组成，最后 8 秒用月夜和星轨两张校园实拍做分层动画。建筑和地形依据照片与地图重建，室内与周边街区有艺术化处理。这是个人创作，场景不具备测绘精度。

## 下载影片、Blender 源文件与制作工程

**要下载或编辑 13 个 Blender 场景，请先看[《下载 Blender 源文件》](BLENDER-SOURCES.md)。** 源工程放在 [v1.0 发布页](https://github.com/wlp233/Xuefu_Film/releases/tag/v1.0) 的附件里，不在绿色 Code → Download ZIP 中。

| 想做的事 | 从 [v1.0](https://github.com/wlp233/Xuefu_Film/releases/tag/v1.0) 下载 | 操作 |
| --- | --- | --- |
| 浏览或修改校园 | [场景包 · 1.06 GB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Scenes.zip) 和 [素材包 · 1.13 GB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Assets.zip) | 两包解压至**同一目录**，让 `blender/` 与 `assets/` 并列。打开 `blender/drone.blend` 看全校鸟瞰。 |
| 改剪片子、调音量 | [剪辑包 · 582 MB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Edit.zip) | 完整解压，打开 `风过一峰/风过一峰_剪辑工程.blend`。包内有 15 个有画无声的分镜和 3 条音轨。见[剪辑说明](剪辑说明.md)。 |
| 研究配乐 | [音乐包 · 172 MB](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Music.zip) | 下载本仓库源码，把音乐包解压到仓库根目录，与 `audio/music/` 合并。 |

上述包有相同的制作说明，合并时保留任意一份即可。[SHA-256 校验值](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/SHA256SUMS.txt) 可用于确认下载完整。GitHub 页面上绿色 **Code → Download ZIP** 下载的是源码和文档，**不包含 `.blend` 源工程**，请从 Release 附件下载。

## 制作笔记

![按时间顺序排列的十五个分镜](docs/storyboard.jpg)

| 时间 | 画面 |
| --- | --- |
| 00:00–00:14 | 古城上空沿学府街下降，穿过三拱校门，到一峰书院景石。 |
| 00:14–00:20 | 成功图书馆的绿色玻璃幕墙、一峰楼和庭院。 |
| 00:20–00:32 | 走廊、手记与纸飞机。 |
| 00:32–00:48 | 操场弯道、篮球入网、足球场升空与日落。 |
| 00:48–00:56 | 月夜图书馆与星轨。 |

### 场景和代码

- 推荐 Blender 5.2 LTS。打开场景后按数字键盘 0 查看摄影机，空格播放。场景使用 Windows 的微软雅黑粗体、华文楷体、华文行楷及 Arial Bold。其他系统若缺少字体，请自行替换为有授权的字体。
- `src/render.py` 生成单个三维镜头，`src/cine.py` 设置摄影机与光照，`src/master.py` 组装视频，`src/soundtrack.py` 制作环境声。场景生成脚本采用 Windows 字体和 NVIDIA OptiX。直接打开场景时可在 Blender 内切换渲染设备。
- 脚本以 Python 3.12 和 Blender 5.2 为制作环境。使用独立 Python 环境时可运行 `python -m pip install -r requirements.txt`。安装音乐依赖另见 `audio/music/requirements.txt`。
- 原始照片、参考图、逐帧渲染缓存及本机运行环境未公开。`src/night.py` 和 `src/cover.py` 需要另备有权使用的摄影素材。直接改剪可使用剪辑包中的成片镜头。

## 版权与鸣谢

[制作说明与参考来源](output/制作说明.md) · [音源授权清单](audio/music/LICENSES/ATTRIBUTION.md) · [Poly Haven 材质与模型（CC0）](https://polyhaven.com/license)

Piano samples from [Salamander Grand Piano V3](https://github.com/sfzinstruments/SalamanderGrandPiano) by Alexander Holm, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Trimmed, transposed, resampled, processed and mixed. Additional samples from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

第三方素材沿用各自的授权条款。公开展示本项目不等于对原创影片、摄影、模型或代码授予额外许可。
