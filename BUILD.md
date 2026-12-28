# Сборка OpenMW

Подробная инструкция по сборке OpenMW из исходного кода для Windows, macOS и Linux (Debian/Ubuntu, Fedora, Arch).

Команды взяты из скриптов CI в каталоге `CI/` и из `CMakeLists.txt` этого репозитория, поэтому они соответствуют тому, как проект собирается автоматически.

Для запуска игры вам понадобятся файлы Morrowind. Сборка их не требует.

## Минимальные версии

| Компонент | Версия |
|---|---|
| CMake | 3.28 |
| Компилятор | С поддержкой C++20 (GCC, Clang или MSVC) |
| Boost | 1.70 |
| Bullet | 2.87 |
| OpenSceneGraph | 3.6.5 |
| MyGUI | 3.4.3 |
| FFmpeg | 4.0 |
| SDL2 | 2.26 |
| Qt | 6 |

Если системная версия библиотеки старее, можно собрать её из исходников (см. раздел Linux).

---

## Windows

### Требования

- Windows 10 или новее, 64-битная система.
- **Visual Studio 2022** с компонентом «Разработка классических приложений на C++» (Desktop development with C++). Скрипт также поддерживает Visual Studio 2026 (`-v 2026`). Visual Studio 2019 и старше не поддерживаются.
- **Git for Windows**. Он включает Git Bash, в котором выполняются команды ниже.
- **CMake** 3.28 или новее, добавленный в `PATH`.
- **7-Zip**, добавленный в `PATH` (нужна команда `7z`).

### Сборка

Откройте **Git Bash** и выполните:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
sh CI/before_script.msvc.sh -c RelWithDebInfo -p Win64 -v 2022 -V
cmake --build MSVC2022_64 --config RelWithDebInfo
```

Скрипт `before_script.msvc.sh`:
- скачивает готовые зависимости (пакеты vcpkg и Qt 6.6.3) из репозитория `openmw-deps`, поэтому нужен интернет;
- создаёт каталог сборки `MSVC2022_64` и выполняет конфигурацию CMake.

Имя каталога сборки зависит от режима:
- Visual Studio (по умолчанию): `MSVC2022_64`. Команда из примера выше подходит.
- `-N` (Ninja с поддержкой multi-config в CMake): `MSVC2022_64_Ninja`.
- Ninja без multi-config или `-n` (NMake): к имени добавляется конфигурация, например `MSVC2022_64_Ninja_RelWithDebInfo`. Тогда в `cmake --build` укажите этот каталог и уберите `--config`.

Чтобы увидеть точное имя, выполните `dir /b` в корне репозитория и найдите каталог, начинающийся с `MSVC`.

### Полезные опции

| Опция | Значение |
|---|---|
| `-c Release` / `-c Debug` / `-c RelWithDebInfo` | Конфигурация сборки |
| `-N` | Генератор Ninja вместо решения Visual Studio |
| `-t` | Собрать модульные тесты |
| `-b` | Собрать бенчмарки |
| `-C` | Использовать ccache |
| `-E` | Предупреждения как ошибки (`/WX`) |
| `-h` | Показать все опции |

### Готовые файлы

Исполняемые файлы находятся в `MSVC2022_64/RelWithDebInfo/`.

---

## macOS

### Требования

- macOS 14.8 или новее.
- **Xcode Command Line Tools**: `xcode-select --install`.
- **Homebrew** ([brew.sh](https://brew.sh)).
- **Python 3** с `pip` (нужен для установки `aqtinstall`, который скачивает Qt).
- Архитектура: по умолчанию Apple Silicon (arm64). Для сборки под Intel (x86_64) задайте переменную `MACOS_AMD64=1`, как это сделано в CI.

### Сборка

```bash
xcode-select --install
git clone https://github.com/OpenMW/openmw.git
cd openmw
CI/before_install.macos.sh
CI/before_script.macos.sh -C
CI/macos/build.sh
```

Что делает каждый шаг:

1. `CI/before_install.macos.sh`: устанавливает пакеты через Homebrew (`curl`, `p7zip`, `cmake`), скачивает Qt 6.11.2 через `aqtinstall` и готовые зависимости `openmw-deps` в `/tmp`.
2. `CI/before_script.macos.sh -C`: выполняет конфигурацию CMake в каталоге `build/`. Флаг `-C` включает ccache, он требует `brew install ccache`. Без него уберите `-C`.
3. `CI/macos/build.sh`: собирает проект и создаёт пакет (`make package`) в `build/`.

Если на шаге 1 `pip install aqtinstall` отказывается работать из-за защиты системного Python (сообщение `externally-managed-environment`), установите `aqtinstall` в виртуальное окружение и повторите шаг.

---

## Linux

Во всех дистрибутивах нужны `git`, компилятор C++ и CMake 3.28 или новее. Сборка выполняется так:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

Исполняемые файлы появятся в каталоге `build/`. Если не уверены, где они, найдите их командой `find build -name openmw -type f`.

### Быстрый способ: setup.sh

Скрипт `setup.sh` в корне репозитория определяет дистрибутив по `/etc/os-release`, устанавливает пакеты из разделов ниже и собирает OpenMW в каталоге `build/`:

```bash
./setup.sh                                # зависимости и сборка
./setup.sh --install                      # то же и установка в /usr/local (спросит sudo)
./setup.sh --install --prefix ~/.local    # установка без root
./setup.sh --dry-run                      # только показать команды, ничего не менять
```

Поддерживаются Debian, Ubuntu и производные (apt), Fedora (dnf), Arch Linux и производные (pacman). На Fedora Bullet, OpenSceneGraph, MyGUI и recastnavigation собираются из исходников, как в CI.

Другие полезные флаги: `--from-source` (собрать зависимости из исходников на любом дистрибутиве), `--skip-deps` (не ставить пакеты), `--jobs N`, `--yes` (отвечать «да» на вопросы менеджера пакетов), `--help`.

Путь установки задаётся до сборки: пути к данным вшиваются в бинарник. Поэтому, если вы меняете `--prefix`, пересоберите проект: скрипт в этом случае сам перенастроит сборку.

Для игры нужны файлы Morrowind; скрипт их не добавляет. Для других систем установите зависимости вручную по разделам ниже и запустите `./setup.sh --skip-deps`.

### Debian / Ubuntu

Установите зависимости. Список взят из `CI/install_debian_deps.sh`:

```bash
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

Имена пакетов зависят от версии дистрибутива. Если версия Bullet или OpenSceneGraph в вашем дистрибутиве ниже минимальной, см. раздел «Сборка зависимостей из исходников» ниже.

Затем выполните общие команды сборки из раздела Linux выше.

### Fedora

Команды проверены на Fedora 45, которую использует CI. В других версиях имена пакетов могут отличаться.

```bash
sudo dnf install -y --setopt=install_weak_deps=False \
  binutils gcc gcc-c++ ninja-build cmake ccache unzip git pkgconf-pkg-config ca-certificates \
  boost-devel freetype-devel SDL2-devel openal-soft-devel \
  libavcodec-free-devel libavformat-free-devel libavutil-free-devel \
  libswscale-free-devel libswresample-free-devel \
  qt6-qtbase-devel qt6-qttools-devel qt6-qtsvg qt6-qtsvg-devel \
  unshield-devel tinyxml-devel lz4-devel \
  libpng-devel libjpeg-turbo-devel luajit-devel \
  sqlite-devel libicu-devel yaml-cpp-devel \
  collada-dom-devel libGL-devel libX11-devel \
  libXcursor-devel libXft-devel libXext-devel libXrandr-devel libxkbcommon-devel libXinerama-devel \
  glm-devel
```

Затем соберите проект так же, как это делает CI Fedora. Недостающие библиотеки (Bullet, OpenSceneGraph, MyGUI, recastnavigation) собираются из исходников, которые входят в репозиторий:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
CI/before_script.linux.sh -C -G Ninja --build-bullet --build-osg --build-mygui --build-recastnavigation --system-glm
cd build
cmake --build . -- -j $(nproc)
```

### Arch Linux

Имена пакетов `mygui`, `openscenegraph`, `collada-dom`, `unshield`, `tinyxml`, `bullet` и `recastnavigation` проверены по официальной базе пакетов Arch (репозиторий Extra). Остальные имена являются стандартными, но проверить их можно командой `pacman -Si <имя>`.

```bash
sudo pacman -S --needed base-devel git cmake ninja ccache pkgconf \
  boost ffmpeg sdl2 openal qt6-base qt6-tools qt6-svg \
  unshield tinyxml bullet recastnavigation luajit yaml-cpp lz4 \
  libpng libjpeg-turbo freetype2 icu sqlite glm mygui openscenegraph collada-dom
```

Затем:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

### Сборка зависимостей из исходников (Linux)

Если системные версии Bullet или OpenSceneGraph старее минимальных, или пакетов нет в дистрибутиве, скрипт `CI/before_script.linux.sh` скачает их и соберёт из исходников:

```bash
CI/before_script.linux.sh -G Ninja --build-bullet --build-osg --build-mygui --build-recastnavigation --system-glm
cd build
cmake --build . -- -j $(nproc)
```

Такая сборка занимает заметно больше времени.

---

## Частые проблемы

- **`7z` или `cmake` не найдены (Windows).** Установите 7-Zip и CMake и добавьте их в `PATH`, затем откройте Git Bash заново.
- **`System bullet version too old` (Linux).** Системная Bullet старее 2.87. Соберите её из исходников, добавив `--build-bullet` в `CI/before_script.linux.sh`.
- **Ошибки загрузки зависимостей (Windows, macOS).** Скрипты скачивают файлы с GitLab и с сайтов Qt. Проверьте интернет или прокси и запустите скрипт заново.
- **Ошибка `externally-managed-environment` (macOS).** См. примечание в разделе macOS о `aqtinstall`.
