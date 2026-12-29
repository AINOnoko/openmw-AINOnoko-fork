# Building OpenMW

A detailed guide to building OpenMW from source for Windows, macOS and Linux (Debian/Ubuntu, Fedora, Arch).

The commands come from the CI scripts in the `CI/` directory and from `CMakeLists.txt` of this repository, so they match how the project is built automatically.

You need the Morrowind data files to run the game. Building does not need them.

## Minimum versions

| Component | Version |
|---|---|
| CMake | 3.28 |
| Compiler | With C++20 support (GCC, Clang or MSVC) |
| Boost | 1.70 |
| Bullet | 2.87 |
| OpenSceneGraph | 3.6.5 |
| MyGUI | 3.4.3 |
| FFmpeg | 4.0 |
| SDL2 | 2.26 |
| Qt | 6 |

If a system library is older than this, you can build it from source (see the Linux section).

---

## Windows

### Requirements

- Windows 10 or newer, 64-bit.
- **Visual Studio 2022** with the "Desktop development with C++" workload. The script also supports Visual Studio 2026 (`-v 2026`). Visual Studio 2019 and older are not supported.
- **Git for Windows**. It includes Git Bash, which runs the commands below.
- **CMake** 3.28 or newer, added to `PATH`.
- **7-Zip**, added to `PATH` (the `7z` command is needed).

### Build

Open **Git Bash** and run:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
sh CI/before_script.msvc.sh -c RelWithDebInfo -p Win64 -v 2022 -V
cmake --build MSVC2022_64 --config RelWithDebInfo
```

The script `before_script.msvc.sh`:
- downloads prebuilt dependencies (vcpkg packages and Qt 6.6.3) from the `openmw-deps` repository, so an internet connection is needed;
- creates the build directory `MSVC2022_64` and runs the CMake configuration.

The name of the build directory depends on the mode:
- Visual Studio (default): `MSVC2022_64`. The command in the example above works.
- `-N` (Ninja with CMake multi-config): `MSVC2022_64_Ninja`.
- Ninja without multi-config, or `-n` (NMake): the configuration is added to the name, for example `MSVC2022_64_Ninja_RelWithDebInfo`. In that case, use this directory in `cmake --build` and remove `--config`.

To see the exact name, run `dir /b` in the repository root and look for a directory that starts with `MSVC`.

### Useful options

| Option | Meaning |
|---|---|
| `-c Release` / `-c Debug` / `-c RelWithDebInfo` | Build configuration |
| `-N` | Ninja generator instead of the Visual Studio solution |
| `-t` | Build the unit tests |
| `-b` | Build the benchmarks |
| `-C` | Use ccache |
| `-E` | Treat warnings as errors (`/WX`) |
| `-h` | Show all options |

### Output

The executables are in `MSVC2022_64/RelWithDebInfo/`.

---

## macOS

### Requirements

- macOS 14.8 or newer.
- **Xcode Command Line Tools**: `xcode-select --install`.
- **Homebrew** ([brew.sh](https://brew.sh)).
- **Python 3** with `pip` (needed to install `aqtinstall`, which downloads Qt).
- Architecture: Apple Silicon (arm64) by default. To build for Intel (x86_64), set the variable `MACOS_AMD64=1`, as CI does.

### Build

```bash
xcode-select --install
git clone https://github.com/OpenMW/openmw.git
cd openmw
CI/before_install.macos.sh
CI/before_script.macos.sh -C
CI/macos/build.sh
```

What each step does:

1. `CI/before_install.macos.sh`: installs packages through Homebrew (`curl`, `p7zip`, `cmake`), downloads Qt 6.11.2 through `aqtinstall`, and downloads the prebuilt `openmw-deps` into `/tmp`.
2. `CI/before_script.macos.sh -C`: runs the CMake configuration in the `build/` directory. The `-C` flag enables ccache, which needs `brew install ccache`. Without it, remove `-C`.
3. `CI/macos/build.sh`: builds the project and creates the package (`make package`) in `build/`.

If step 1 fails because `pip install aqtinstall` is blocked by the system Python protection (the message `externally-managed-environment`), install `aqtinstall` in a virtual environment and repeat the step.

---

## Linux

On every distribution you need `git`, a C++ compiler and CMake 3.28 or newer. Build with:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

The executables appear in `build/`. If you are not sure where they are, find them with `find build -name openmw -type f`.

### Quick way: setup.sh

The script `setup.sh` in the repository root detects the distribution from `/etc/os-release`, installs the packages listed in the sections below, and builds OpenMW in `build/`:

```bash
./setup.sh                                # dependencies and build
./setup.sh --install                      # same, and install to /usr/local (asks for sudo)
./setup.sh --install --prefix ~/.local    # install without root
./setup.sh --dry-run                      # only print the commands, change nothing
```

Debian, Ubuntu and derivatives (apt), Fedora (dnf), and Arch Linux and derivatives (pacman) are supported. On Fedora, Bullet, OpenSceneGraph, MyGUI and recastnavigation are built from source, as in CI.

Other useful flags: `--from-source` (build the dependencies from source on any distribution), `--skip-deps` (do not install packages), `--jobs N`, `--yes` (answer "yes" to package manager questions), `--help`.

The install path is set before the build: data paths are compiled into the binary. So if you change `--prefix`, rebuild the project. In that case the script reconfigures the build by itself.

The game needs the Morrowind data files; the script does not add them. For other systems, install the dependencies by hand using the sections below, then run `./setup.sh --skip-deps`.

### Debian / Ubuntu

Install the dependencies. The list comes from `CI/install_debian_deps.sh`:

```bash
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

Package names depend on the distribution version. If the Bullet or OpenSceneGraph version in your distribution is below the minimum, see "Building dependencies from source" below.

Then run the general build commands from the Linux section above.

### Fedora

The commands are tested on Fedora 45, which CI uses. Package names may differ in other versions.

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

Then build the project the same way CI does on Fedora. The missing libraries (Bullet, OpenSceneGraph, MyGUI, recastnavigation) are built from the sources included in the repository:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
CI/before_script.linux.sh -C -G Ninja --build-bullet --build-osg --build-mygui --build-recastnavigation --system-glm
cd build
cmake --build . -- -j $(nproc)
```

### Arch Linux

The package names `mygui`, `openscenegraph`, `collada-dom`, `unshield`, `tinyxml`, `bullet` and `recastnavigation` were checked against the official Arch package database (the Extra repository). The other names are standard, but you can check them with `pacman -Si <name>`.

```bash
sudo pacman -S --needed base-devel git cmake ninja ccache pkgconf \
  boost ffmpeg sdl2 openal qt6-base qt6-tools qt6-svg \
  unshield tinyxml bullet recastnavigation luajit yaml-cpp lz4 \
  libpng libjpeg-turbo freetype2 icu sqlite glm mygui openscenegraph collada-dom
```

Then:

```bash
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

### Building dependencies from source (Linux)

If the system versions of Bullet or OpenSceneGraph are older than the minimum, or the packages are not in your distribution, the script `CI/before_script.linux.sh` downloads them and builds them from source:

```bash
CI/before_script.linux.sh -G Ninja --build-bullet --build-osg --build-mygui --build-recastnavigation --system-glm
cd build
cmake --build . -- -j $(nproc)
```

This build takes considerably longer.

---

## Common problems

- **`7z` or `cmake` not found (Windows).** Install 7-Zip and CMake, add them to `PATH`, then reopen Git Bash.
- **`System bullet version too old` (Linux).** The system Bullet is older than 2.87. Build it from source by adding `--build-bullet` to `CI/before_script.linux.sh`.
- **Dependency download errors (Windows, macOS).** The scripts download files from GitLab and from the Qt websites. Check your internet connection or proxy, and run the script again.
- **`externally-managed-environment` error (macOS).** See the note about `aqtinstall` in the macOS section.
