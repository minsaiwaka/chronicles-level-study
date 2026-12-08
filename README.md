# Chronicles 仿刺客信条编年史关卡设计

A 2.5D museum stealth game inspired by Assassin's Creed Chronicles.

<img width="1920" height="1080" alt="前后景连桥" src="https://github.com/user-attachments/assets/bc1e973c-1863-40fd-9b1a-29ebf2e1ef92" />

<img width="1920" height="1080" alt="底层展厅" src="https://github.com/user-attachments/assets/4d511101-caa1-458e-97de-565001dea713" />

<img width="1920" height="1080" alt="手机干扰与楼梯" src="https://github.com/user-attachments/assets/d8012792-e37b-4879-acbd-a4b9b7638073" />


一个可以在 Windows 上独立运行的 2.5D 横版潜行小游戏。观众在博物馆里被一幅画卷吸入画中，必须穿过序厅、长卷厅和转运廊，找回两件文物才能离开。关卡借鉴《刺客信条编年史》的侧视构图和前后景通路，把潜行放在玻璃幕墙、展柜与下沉展厅之间。

本项目为独立制作的非官方作品。

## 试玩内容

- **序厅**从高台进入主廊，可以跳回出生平台，也可以在连桥处转入后廊，借柜台躲开巡馆员。爬上检修梯，开启第一个文物箱，取得见日之光镜。
- **长卷厅**沿高架步道前进，越过护栏，寻找蔡侯青铜簠。途中可以走下楼梯，在下沉展厅查看展品，再沿原路返回。
- **转运廊**从主廊绕到闸门背面，启动限时开关，穿过闸门后回到前景出口。两件任务文物随角色一同归馆。


## 从源码运行

在 Windows 10 或 11 上准备以下工具。

| 工具 | 用途 |
| --- | --- |
| Python 3.13、NumPy、SciPy、Pillow | 生成动作、贴图、界面和音频 |
| Blender 5.3 | 以后台模式生成展厅和展品模型 |
| Visual Studio 2022 或其 Build Tools | 安装“使用 C++ 的桌面开发”、MSVC x86/x64 和 Windows SDK，编译 32 位窗口程序与 DLL |
| Windows 中文字体 | 默认读取宋体和微软雅黑绘制中文，西文使用 Arial 和 Georgia |

在仓库根目录打开 PowerShell。若 Blender 已加入 PATH，执行下列命令。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --verify
.\build\bin\Gallery.exe
```

若 Blender 未加入 PATH，在运行构建前把环境变量 `BLENDER_EXE` 设为本机 `blender.exe` 的完整路径，也可以向 `build.py` 传入 `--blender`。若系统缺少默认字体，可将 `GALLERY_FONT` 设为一份本机可用、支持中文的字体文件。

首次构建会在 `build/authoring/` 生成可编辑的 Blender 场景和实际图像贴图，在 `build/bin/Art/` 写入运行资源。程序从同目录加载 DLL 和资源；移动试玩版时请保留整个 `build/bin/` 目录。仅修改 C++ 或 HLSL 后可运行 `python build.py --code-only --verify`，复用上一次生成的资源。

`--verify` 会短暂打开游戏窗口，检查图形呈现、警戒与重试、两件道具、柜台遮挡、闸门和三段关卡的通关路径，通过后自动退出。日常试玩直接运行 `Gallery.exe`，内部渲染分辨率为 1920 × 1080。

## 操作

详见运行后游戏提示

## 源码导览

| 路径 | 内容 |
| --- | --- |
| `src/Desktop.cpp`、`src/MoScene.cpp` | Windows 入口、角色移动、巡逻逻辑、关卡状态和通关检查 |
| `src/StairRoute.inc`、`src/Gallery3D.inc` | 分层路线与逐级足底接触、场景绘制、摄像机和角色动画 |
| `src/Gallery.hlsl`、`src/Cabinet.hlsl` | 展厅、水墨远景、动态标题与展品鉴赏的着色器 |
| `tools/art/` | 关卡布局、场景和角色建模、动作、材质贴图、展签与声音的制作源码 |
| `ports/udk/` | 可选的 UnrealScript 宿主适配层、配置片段与 C# 启动器 |
| `build.py`、`tools/compile.cmd` | 按依赖顺序生成资源，调用 MSVC 编译窗口程序 |

项目从源码生成展示模型、贴图、角色动作与音频。展品依据公开馆藏介绍制作，器名、年代和参考出处可在目录数据中查看；模型是用于游戏展示的重建。
