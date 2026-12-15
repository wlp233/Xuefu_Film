# 下载 Blender 源文件

《风过一峰》的 13 个可编辑三维场景保存在 [v1.0 发布页](https://github.com/wlp233/Xuefu_Film/releases/tag/v1.0) 的附件中。它们没有放在仓库文件列表里，仓库首页绿色 **Code → Download ZIP** 只含脚本、网页和文档，不含 `.blend` 工程。

## 直接下载

要打开或修改 Blender 工程，下面两个压缩包**都要下载**。

| 压缩包 | 大小 | 解压后得到 |
| --- | --- | --- |
| [Xuefu-Scenes.zip](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Scenes.zip) | 1.06 GB | `blender/`，内含 13 个 `.blend` 场景 |
| [Xuefu-Assets.zip](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/Xuefu-Assets.zip) | 1.13 GB | `assets/`，内含工程引用的贴图、材质和素材 |

也可以打开 [v1.0 发布页](https://github.com/wlp233/Xuefu_Film/releases/tag/v1.0)，在页面下方的 **Assets** 列表里下载同名附件。

## 解压和打开

1. 新建一个文件夹，例如 `风过一峰-三维场景`。
2. 把两个 ZIP 都解压到这个文件夹。解压后的目录应当像这样，`blender/` 与 `assets/` 并列：

```text
风过一峰-三维场景/
├─ blender/
│  ├─ drone.blend
│  ├─ room.blend
│  └─ …（共 13 个）
└─ assets/
   ├─ decal/
   ├─ surfaces/
   └─ …
```

3. 用 **Blender 5.2 LTS** 打开 `blender/drone.blend` 看全校鸟瞰，`blender/room.blend` 看教室，其他场景同理。

只下载场景包会缺少贴图。请把两个包解压到一起，不要单独搬走 `.blend` 文件。若材质丢失或显示为粉色，先确认同级的 `assets/` 文件夹完整存在。

场景中的中文题字使用 Windows 的微软雅黑粗体、华文楷体、华文行楷等字体。缺少这些字体时可自行替换为有授权的字体。建议使用 Blender 5.2 LTS 打开，数字键盘 0 查看摄影机，空格播放。

## 13 个场景

| 文件 | 对应影片时间 | 场景 |
| --- | --- | --- |
| `drone.blend` | 00:00–00:05.5 | 古城与校园航拍开场 |
| `gate.blend` | 00:05.5–00:08 | 学府街入口 |
| `arch.blend` | 00:08–00:11.5 | 三拱旧校门 |
| `swoop.blend` | 00:11.5–00:14 | 一峰书院石坊 |
| `library.blend` | 00:14–00:16.5 | 成功图书馆 |
| `courtyard.blend` | 00:16.5–00:20 | 一峰楼与庭院 |
| `hall.blend` | 00:20–00:24 | 走廊 |
| `desk.blend` | 00:24–00:28 | 窗边课桌与手记 |
| `room.blend` | 00:28–00:32 | 教室与纸飞机 |
| `track.blend` | 00:32–00:36 | 操场跑道 |
| `hoop.blend` | 00:36–00:39 | 篮球入网 |
| `rise.blend` | 00:39–00:44 | 足球场升空 |
| `coda.blend` | 00:44–00:48 | 日落收尾 |

## 校验下载

完整性和文件大小可对照 [SHA256SUMS.txt](https://github.com/wlp233/Xuefu_Film/releases/download/v1.0/SHA256SUMS.txt)。场景包与素材包解压后会得到相同的制作说明，合并时保留任意一份即可。

想修改渲染脚本，请继续阅读[项目主页](https://github.com/wlp233/Xuefu_Film#readme)的“下载影片、Blender 源文件与制作工程”和“制作笔记”。