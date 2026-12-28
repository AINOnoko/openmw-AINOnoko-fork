Languages: [Русский](README.md) · [English](README.en.md) · [Français](README.fr.md) · [Español](README.es.md) · **中文** · [العربية](README.ar.md)


OpenMW
======

OpenMW 是一款开源的开放世界角色扮演游戏引擎，支持运行 Bethesda Softworks 开发的《上古卷轴3：晨风》（Morrowind）。要通过 OpenMW 游玩《晨风》，您需要拥有该游戏。

OpenMW 还附带 OpenMW-CS，它是 Bethesda 的 Construction Set（构建器）的替代品。

* 版本：0.53.0
* 许可证：GPLv3（详见 [LICENSE](https://gitlab.com/OpenMW/openmw/-/raw/master/LICENSE)）
* 网站：https://www.openmw.org
* IRC：[irc.libera.chat 上的 #openmw](https://web.libera.chat/#openmw)
* Discord：[官方服务器](https://discord.com/servers/openmw-260439894298460160)
* Matrix：#openmw-space:openmw.org
* _注意_：IRC、Discord 和 Matrix 之间相互桥接。

字体许可证：
* DejaVuLGCSansMono.ttf：自定义许可证（详见 [files/data/fonts/DejaVuFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DejaVuFontLicense.txt)）
* DemonicLetters.ttf：SIL Open Font License（详见 [files/data/fonts/DemonicLettersFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DemonicLettersFontLicense.txt)）
* MysticCards.ttf：SIL Open Font License（详见 [files/data/fonts/MysticCardsFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/MysticCardsFontLicense.txt)）

关于本分支
--------

本项目是 [OpenMW](https://gitlab.com/OpenMW/openmw) 的一个分支（fork）。原项目由 Nicolay Korslund 于 2008 年发起，目前由 OpenMW 团队开发。作者名单见 [AUTHORS.md](AUTHORS.md)。许可证相同，为 GPLv3。

本分支的改动位于 `feature/global-illumination` 分支，尚未合并到 `master`：
* GI-lite：半球环境光照，以及对环境光的阴影处理（尚未编译和测试）；
* 六种联合国官方语言的 README，以及 [BUILD.md](BUILD.md) 中的编译说明；
* 面向 AI 智能体的文件：[AGENTS.md](AGENTS.md) 和 `docs/agents/`。

分支仓库：https://github.com/AINOnoko/openmw-AINOnoko-fork

当前状态
----

《晨风》、《总督府》和《血月》的主线任务均可完成。支线任务可能会出现一些问题（但较为少见）。请查看 [错误跟踪器](https://gitlab.com/OpenMW/openmw/-/issues/?milestone_title=openmw-1.0)，了解在“1.0”版本发布前需要解决的问题列表。即使在“1.0”版本发布之前，OpenMW 也已经提供了一些新[功能](https://wiki.openmw.org/index.php?title=Features)，例如改进的图形和用户界面。

为原版《晨风》引擎制作的既有模组，兼容性参差不齐。OpenMW 的脚本编译器比《晨风》进行更严格的错误检查，因此为《晨风》制作的模组不一定能在 OpenMW 中运行。有些模组还依赖于引擎的怪异行为或漏洞才能正常工作。我们会逐个评估此类兼容性问题：有些情况下可以在 OpenMW 中加入变通方案，有些情况下只能修复模组本身。如果您知道哪些模组能用或不能用，欢迎将其添加到 [Mod status](https://wiki.openmw.org/index.php?title=Mod_status) 维基页面。

平台支持
----

目前官方支持的平台如下：

- Windows 10 或更高版本
- macOS 14.8 或更高版本
- Linux

我们不支持 32 位平台。

我们欢迎支持更多平台的努力！

入门指南
----

* [安装说明](https://openmw.readthedocs.io/en/latest/manuals/installation/index.html)
* [从源代码构建](https://wiki.openmw.org/index.php?title=Development_Environment_Setup)
* [报告错误](https://gitlab.com/OpenMW/openmw/issues) —— 提交第一个错误报告前请阅读[指南](https://wiki.openmw.org/index.php?title=Bug_Reporting_Guidelines)！
* [已知问题](https://gitlab.com/OpenMW/openmw/issues?label_name%5B%5D=Bug)

从源代码构建
------

要求：CMake 3.28 或更高版本、支持 C++20 的编译器（GCC 或 Clang）以及 Git。

Linux 快速开始：

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
./setup.sh             # 安装依赖并在 build/ 中编译
./setup.sh --install   # 另外安装到 /usr/local（需要 sudo）
```

脚本会检测发行版（Debian、Ubuntu、Fedora、Arch 及其衍生版）并安装所需软件包。常用选项：`--dry-run`（只显示命令，不执行）、`--install --prefix ~/.local`（无需 root 即可安装）、`--skip-deps`（不安装软件包）。详情见 [BUILD.md](BUILD.md)。

安装依赖项（以下为 Debian/Ubuntu 的软件包名称，其他发行版可能不同）：

```
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

构建：

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

构建使用 `RelWithDebInfo` 配置。若要选择构建的组件，请在配置步骤中传入选项：

```
cmake -S . -B build -DBUILD_OPENCS=OFF -DBUILD_LAUNCHER=OFF   # only the game
cmake -S . -B build -DOPENMW_UNITY_BUILD=ON                       # faster compilation
```

其他常用选项：`BUILD_OPENMW_TESTS`（单元测试）、`BUILD_DOCS`（文档，默认关闭）和 `OPENMW_LTO_BUILD`（链接时优化，约需 2 GB 内存）。Windows 和 macOS 的说明请参阅 [开发环境设置](https://wiki.openmw.org/index.php?title=Development_Environment_Setup) 维基页面。

适用于 Windows、macOS 和 Linux（Debian/Ubuntu、Fedora、Arch）的详细构建说明见 [BUILD.md](BUILD.md)。

参与贡献
----

不知道如何利用空闲时间？OpenMW 一直欢迎新的贡献。[点击此处了解如何参与贡献。](./CONTRIBUTING.md)

数据路径
----

数据路径告诉 OpenMW 在哪里可以找到您的《晨风》文件。如果您运行启动器，并且《晨风》和 OpenMW 都已正确安装（在 WINE 下安装《晨风》也被视为正确安装），OpenMW 应该能够自动找到这些文件的位置。

命令行选项
-----

```

    Syntax: openmw <options>
    Allowed options:
      --config arg                          additional config directories
      --replace arg                         settings where the values from the
                                            current source should replace those
                                            from lower-priority sources instead of
                                            being appended
      --user-data arg                       set user data directory (used for
                                            saves, screenshots, etc)
      --resources arg (=resources)          set resources directory
      --help                                print help message
      --version                             print version information and quit
      --data arg (=data)                    set data directories (later directories
                                            have higher priority)
      --data-local arg                      set local data directory (highest
                                            priority)
      --fallback-archive arg (=fallback-archive)
                                            set fallback BSA archives (later
                                            archives have higher priority)
      --start arg                           set initial cell
      --content arg                         content file(s): esm/esp, or
                                            omwgame/omwaddon/omwscripts
      --groundcover arg                     groundcover content file(s): esm/esp,
                                            or omwgame/omwaddon
      --no-sound [=arg(=1)] (=0)            disable all sounds
      --script-all [=arg(=1)] (=0)          compile all scripts (excluding dialogue
                                            scripts) at startup
      --script-all-dialogue [=arg(=1)] (=0) compile all dialogue scripts at startup
      --script-console [=arg(=1)] (=0)      enable console-only script
                                            functionality
      --script-run arg                      select a file containing a list of
                                            console commands that is executed on
                                            startup
      --script-warn [=arg(=1)] (=1)         handling of warnings when compiling
                                            scripts
                                            0 - ignore warnings
                                            1 - show warnings but consider script as
                                            correctly compiled anyway
                                            2 - treat warnings as errors
      --load-savegame arg                   load a save game file on game startup
                                            (specify an absolute filename or a
                                            filename relative to the current
                                            working directory)
      --skip-menu [=arg(=1)] (=0)           skip main menu on game startup
      --new-game [=arg(=1)] (=0)            run new game sequence (ignored if
                                            skip-menu=0)
      --encoding arg (=win1252)             Character encoding used in OpenMW game
                                            messages:

                                            win1250 - Central and Eastern European
                                            such as Polish, Czech, Slovak,
                                            Hungarian, Slovene, Bosnian, Croatian,
                                            Serbian (Latin script), Romanian and
                                            Albanian languages

                                            win1251 - Cyrillic alphabet such as
                                            Russian, Bulgarian, Serbian Cyrillic
                                            and other languages

                                            win1252 - Western European (Latin)
                                            alphabet, used by default
      --fallback arg                        fallback values
      --no-grab [=arg(=1)] (=0)             Don't grab mouse cursor
      --export-fonts [=arg(=1)] (=0)        Export Morrowind .fnt fonts to PNG
                                            image and XML file in current directory
      --activate-dist arg (=-1)             activation distance override
      --random-seed arg (=<impl defined>)   seed value for random number generator
```
