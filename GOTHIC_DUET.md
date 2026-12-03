# Gothic Duet · 双人教堂绘画参考

一套给绘画构图用的 Blender 场景：暗色哥特教堂、双人人体、提灯、彩窗、墙面十字架，以及一键随机构图。

人物可以摆姿势，机位和灯光可以改。可以直接拿来临摹，也可以在这套场景上继续做自己的画面。这里的教堂按画面需要搭建，不是对某座现实建筑的复原。

![纯教堂场景](previews/church_only.png)

![随机双人构图示例，种子 20](previews/duet_random_seed20.png)

上面的双人图是随机探索姿势示例。下载的主工程是后续调整过的扶柱版本：前面的人提灯，后面的人伸手触碰右侧柱子，墙上有十字架。示例图和主工程不是同一个姿势。

## 直接使用

第一次用 Blender，可以先看 [中文新手教程](BLENDER_BEGINNER_ZH.md)，从打开工程、调整机位到导出图片逐步操作。

需要 Blender 4.4.1 或更新版本。本项目实际使用 4.4.1 制作。

| 文件 | 内容 |
| --- | --- |
| [Gothic_Duet.blend](Gothic_Duet.blend) | 双人扶柱构图，可编辑骨骼、机位、灯光和建筑 |
| [Church_Only.blend](Church_Only.blend) | 相同机位的纯场景，人物和提灯已隐藏，未删除 |
| [inspiration_controls.py](inspiration_controls.py) | 随机构图脚本及 Duet 侧栏按钮 |
| [assets/human-base-rigged.glb](assets/human-base-rigged.glb) | 原始 CC0 带骨骼人体，作为来源资产保留 |

打开 `.blend` 就能查看场景。人体已经放进工程，不需要安装 MakeHuman。

- 鼠标放在 3D 视图，按**小键盘 0**：切换摄像机视角。
- **Z → 材质预览**：查看模型与材质。
- **Z → 渲染**：实时渲染预览，移动视角后会重新采样，起初可能很粗糙。
- **F12**：正式渲染；**F11**：查看渲染结果。
- 渲染窗口中选择**图像 → 另存为**，保存 PNG，再导入 Procreate。

场景最初按暗色光影制作，材质预览的环境光可能让它看起来更亮。需要接近成图时，打开材质预览的场景灯光与场景世界，或使用渲染模式。

## 随机双人构图

1. 打开 Scripting 工作区，在文本编辑器选择工程内的 `inspiration_controls.py`，点击运行脚本。也可以从本项目根目录打开同名脚本再运行。
2. 回到 Layout，鼠标放在 3D 视图，按 **N**，选择 **Duet** 标签。
3. 点击**随机双人构图 / New Inspiration**。

随机功能会保留两名人物和教堂模型，调整广角焦距、机位、前后站位、朝向、手臂姿势和侧逆光。它按腰部以上与手部边界检查取景，提灯也算在取景范围内。

随机会覆盖手动扶柱姿势，建议先另存一个工程。手动拖动人物或摄像机后，需要自行检查取景。程序不做人和建筑之间的碰撞求解，接触姿势仍可能需要手工微调。

## 手动摆姿势

在场景大纲中选择 `A_ROOT / B_ROOT`，用 G 移动、R Z 旋转整体。

选择 `A_HumanRig / B_HumanRig` 并切换到姿态模式，用 R 旋转骨骼。`head` 是头，`upperarm_* / lowerarm_*` 是手臂，`hand_*` 是手掌，其他指骨可调整手指。每人有独立的 53 根骨骼，但两人来自同一个基础人体，不是两种不同体型。

纯场景版中，重新显示 `Actor_A`、`Actor_B` 和 `Lantern_Runtime` 集合，就能恢复人物和提灯。显示器和相机图标分别控制视图与渲染可见性。

## 从脚本重建

```sh
blender --background --factory-startup --python scripts/build_all.py
```

结果写入 `build/`。这个命令会在运行它的电脑上启动 Blender，使用本机 CPU 和内存；默认不渲染。

需要额外渲染两张新图时，明确添加 `--render`：

```sh
blender --background --factory-startup --python scripts/build_all.py -- --render
```

重建脚本由制作时的脚本整理而来，使用相对路径。发布准备期间没有重新运行重建流程，也没有额外渲染；随项目提供的 `.blend` 和预览来自实际制作。原始随机算法已有 100 个种子的检查记录，见 [validation/README.md](validation/README.md)。

## 来源与许可

- 本项目代码：**MIT**，见 [LICENSE](LICENSE)。
- 本项目贡献的教堂、提灯、布局和预览：**CC BY 4.0**，见 [LICENSE-ASSETS.md](LICENSE-ASSETS.md)。使用时注明 `MRSHDER / Gothic Duet` 和项目链接。
- 第三方人体网格与骨架：**CC0 1.0**，来源是 MakeHuman/MPFB，由 Innerscene 重新整理发布。它们保持原许可，见 [THIRD_PARTY.md](THIRD_PARTY.md)。

场景搭建和脚本编写使用了 AI 辅助。人体是下载的第三方模型，并非本项目从零制作。人物为无服装和头发的中性人体参考造型。
