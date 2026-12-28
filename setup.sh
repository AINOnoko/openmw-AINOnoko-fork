#!/usr/bin/env bash
#
# setup.sh: install the build dependencies for OpenMW, build it, and optionally
# install it system-wide.
#
# The script reads /etc/os-release, picks the package manager of the distribution
# (apt, dnf or pacman), installs the packages listed in BUILD.md, and builds the
# project in ./build. Fedora builds Bullet, OpenSceneGraph, MyGUI and
# recastnavigation from source, as CI does (see BUILD.md).
#
# The build always targets an install prefix (default /usr/local). Data and config
# paths are written into the binaries at build time, so the prefix must be known
# before the build. --install copies the result into that prefix.
#
# Usage: ./setup.sh --help

set -euo pipefail

SCRIPT_NAME="setup.sh"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_NAME REPO_ROOT
readonly BUILD_DIR="$REPO_ROOT/build"
readonly MIN_CMAKE_VERSION="3.28"

PREFIX="/usr/local"
JOBS="$(nproc 2>/dev/null || echo 1)"
DO_INSTALL=0
SKIP_DEPS=0
FROM_SOURCE=0
ASSUME_YES=0
DRY_RUN=0

# Package lists. They must match the lists in BUILD.md. Keep them in sync when either changes.
readonly -a APT_PACKAGES=(
    build-essential cmake git pkg-config
    libboost-program-options-dev libboost-system-dev libboost-iostreams-dev
    libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev
    libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev
    libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev
    libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev
    libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
)

readonly -a DNF_PACKAGES=(
    binutils gcc gcc-c++ ninja-build cmake ccache unzip git pkgconf-pkg-config ca-certificates
    boost-devel freetype-devel SDL2-devel openal-soft-devel
    libavcodec-free-devel libavformat-free-devel libavutil-free-devel
    libswscale-free-devel libswresample-free-devel
    qt6-qtbase-devel qt6-qttools-devel qt6-qtsvg qt6-qtsvg-devel
    unshield-devel tinyxml-devel lz4-devel
    libpng-devel libjpeg-turbo-devel luajit-devel
    sqlite-devel libicu-devel yaml-cpp-devel
    collada-dom-devel libGL-devel libX11-devel
    libXcursor-devel libXft-devel libXext-devel libXrandr-devel libxkbcommon-devel libXinerama-devel
    glm-devel
)

readonly -a PACMAN_PACKAGES=(
    base-devel git cmake ninja ccache pkgconf
    boost ffmpeg sdl2 openal qt6-base qt6-tools qt6-svg
    unshield tinyxml bullet recastnavigation luajit yaml-cpp lz4
    libpng libjpeg-turbo freetype2 icu sqlite glm mygui openscenegraph collada-dom
)

usage() {
    cat <<EOF
Usage: ./$SCRIPT_NAME [options]

Installs the build dependencies for OpenMW, builds OpenMW in $BUILD_DIR,
and optionally installs it system-wide.

Options:
  --install          Install the built game into the prefix after the build.
  --prefix DIR       Install prefix. Default: /usr/local. Must be an absolute
                     path, or start with ~. Use ~/.local to install without root.
  --from-source      Build Bullet, OpenSceneGraph, MyGUI and recastnavigation from
                     source with CI/before_script.linux.sh. Fedora does this by default.
  --skip-deps        Do not install packages. Only configure and build.
  --jobs N           Number of parallel build jobs. Default: number of CPUs.
  --yes, -y          Answer yes to package manager prompts.
  --dry-run          Print the commands without running them.
  -h, --help         Show this help.

Supported distributions:
  Debian, Ubuntu and derivatives (apt); Fedora (dnf); Arch Linux and
  derivatives (pacman). For other systems, follow BUILD.md and use --skip-deps.

Examples:
  ./$SCRIPT_NAME                        Install dependencies and build.
  ./$SCRIPT_NAME --install              Build and install to /usr/local (asks for sudo).
  ./$SCRIPT_NAME --install --prefix ~/.local   Build and install without root.
EOF
}

die() {
    printf '%s: error: %s\n' "$SCRIPT_NAME" "$*" >&2
    exit 1
}

log() {
    printf '==> %s\n' "$*"
}

# Runs a command, or prints it in --dry-run mode.
run() {
    if (( DRY_RUN )); then
        printf '+'
        printf ' %q' "$@"
        printf '\n'
    else
        "$@"
    fi
}

# Runs a command as root: directly if we are root, otherwise through sudo.
run_root() {
    if (( EUID == 0 )); then
        run "$@"
    else
        run sudo "$@"
    fi
}

ensure_sudo() {
    if (( DRY_RUN || EUID == 0 )); then
        return 0
    fi
    command -v sudo >/dev/null 2>&1 \
        || die "this step needs root privileges, and sudo is not installed. Run the script as root or install sudo."
}

parse_args() {
    while (( $# > 0 )); do
        case "$1" in
            --install) DO_INSTALL=1 ;;
            --prefix)
                (( $# >= 2 )) || die "--prefix needs a directory"
                PREFIX="$2"
                shift
                ;;
            --prefix=*) PREFIX="${1#--prefix=}" ;;
            --from-source) FROM_SOURCE=1 ;;
            --skip-deps) SKIP_DEPS=1 ;;
            --jobs)
                (( $# >= 2 )) || die "--jobs needs a number"
                JOBS="$2"
                shift
                ;;
            --yes|-y) ASSUME_YES=1 ;;
            --dry-run) DRY_RUN=1 ;;
            -h|--help)
                usage
                exit 0
                ;;
            *) die "unknown option: $1 (see --help)" ;;
        esac
        shift
    done

    [[ "$JOBS" =~ ^[1-9][0-9]*$ ]] || die "--jobs must be a positive number (got: $JOBS)"
    PREFIX="${PREFIX/#\~/$HOME}"
    [[ "$PREFIX" == /* ]] || die "--prefix must be an absolute path (got: $PREFIX)"
}

# Sets DISTRO_ID, DISTRO_LIKE and DISTRO_NAME from os-release.
# OS_RELEASE_FILE can point to another file; the tests use this.
read_distro() {
    local file="${OS_RELEASE_FILE:-/etc/os-release}"
    [[ -r "$file" ]] || die "cannot read $file"
    DISTRO_ID="$(. "$file"; printf '%s' "${ID:-}")"
    DISTRO_LIKE="$(. "$file"; printf '%s' "${ID_LIKE:-}")"
    DISTRO_NAME="$(. "$file"; printf '%s' "${PRETTY_NAME:-$DISTRO_ID}")"
}

# Prints the package family: apt, dnf, pacman, or unknown.
package_family() {
    case "$DISTRO_ID" in
        debian|ubuntu|linuxmint|pop) echo apt; return ;;
        fedora) echo dnf; return ;;
        arch|manjaro|endeavouros) echo pacman; return ;;
    esac
    case " $DISTRO_LIKE " in
        *" debian "*|*" ubuntu "*) echo apt; return ;;
        *" arch "*) echo pacman; return ;;
    esac
    echo unknown
}

install_packages() {
    local family="$1"
    local -a yes=()
    (( ASSUME_YES )) && yes=(-y)

    case "$family" in
        apt)
            ensure_sudo
            log "Installing packages with apt"
            run_root apt-get update
            run_root apt-get install ${yes[@]+"${yes[@]}"} "${APT_PACKAGES[@]}"
            ;;
        dnf)
            ensure_sudo
            log "Installing packages with dnf"
            run_root dnf install ${yes[@]+"${yes[@]}"} --setopt=install_weak_deps=False "${DNF_PACKAGES[@]}"
            ;;
        pacman)
            ensure_sudo
            log "Installing packages with pacman"
            local -a noconfirm=()
            (( ASSUME_YES )) && noconfirm=(--noconfirm)
            run_root pacman -S --needed ${noconfirm[@]+"${noconfirm[@]}"} "${PACMAN_PACKAGES[@]}"
            ;;
        *)
            die "unsupported distribution: $DISTRO_NAME. Install the dependencies by hand (see BUILD.md), then run with --skip-deps."
            ;;
    esac
}

check_cmake() {
    (( DRY_RUN )) && return 0
    command -v cmake >/dev/null 2>&1 || die "cmake is not installed"
    local version
    version="$(cmake --version | sed -n '1s/^cmake version //p')"
    if [[ "$(printf '%s\n' "$MIN_CMAKE_VERSION" "$version" | sort -V | head -n 1)" != "$MIN_CMAKE_VERSION" ]]; then
        die "CMake $MIN_CMAKE_VERSION or newer is required (found $version)"
    fi
}

# Builds Bullet, OpenSceneGraph, MyGUI and recastnavigation from source, as in CI.
# before_script.linux.sh configures the build with a relative prefix (install). The
# configure step below replaces that prefix, so the order matters.
build_dependencies_from_source() {
    local -a args=()
    command -v ninja >/dev/null 2>&1 && args+=(-G Ninja)
    args+=(--build-bullet --build-osg --build-mygui --build-recastnavigation --system-glm)
    log "Building dependencies from source (this takes a long time)"
    run bash "$REPO_ROOT/CI/before_script.linux.sh" ${args[@]+"${args[@]}"}
}

configure_build() {
    local -a generator=()
    if [[ ! -f "$BUILD_DIR/CMakeCache.txt" ]] && command -v ninja >/dev/null 2>&1; then
        generator=(-G Ninja)
    fi

    log "Configuring for install prefix $PREFIX"
    # The three path variables are CACHE entries. Remove them first, so that CMake
    # recomputes them from the prefix even if an earlier configure set other values.
    run cmake -S "$REPO_ROOT" -B "$BUILD_DIR" \
        ${generator[@]+"${generator[@]}"} \
        -U GLOBAL_DATA_PATH -U GLOBAL_CONFIG_PATH -U OPENMW_RESOURCE_FILES \
        -DCMAKE_BUILD_TYPE=RelWithDebInfo \
        -DCMAKE_INSTALL_PREFIX="$PREFIX"
}

# After configuring, the baked-in data path must be inside the prefix.
check_cache() {
    (( DRY_RUN )) && return 0
    local cache="$BUILD_DIR/CMakeCache.txt" value
    value="$(sed -n 's/^GLOBAL_DATA_PATH:PATH=//p' "$cache" | head -n 1)"
    if [[ -n "$value" && "$value" != "$PREFIX"* ]]; then
        die "the build directory was configured for another prefix ($value). Delete $BUILD_DIR and run the script again."
    fi
}

build_project() {
    log "Building with $JOBS jobs"
    run cmake --build "$BUILD_DIR" --parallel "$JOBS"
}

install_project() {
    local probe="$PREFIX"
    while [[ ! -e "$probe" ]]; do
        probe="$(dirname "$probe")"
    done

    log "Installing to $PREFIX"
    if [[ -w "$probe" ]] || (( EUID == 0 )); then
        run cmake --install "$BUILD_DIR"
    else
        ensure_sudo
        run_root cmake --install "$BUILD_DIR"
    fi

    if (( ! DRY_RUN )) && [[ ! -x "$PREFIX/bin/openmw" ]]; then
        die "the install finished, but $PREFIX/bin/openmw is missing"
    fi
}

report_build() {
    local binary=""
    if (( ! DRY_RUN )); then
        binary="$(find "$BUILD_DIR" -type f -name openmw -perm -u+x -print -quit)"
    fi
    log "Build finished${binary:+: $binary}"
    if (( ! DO_INSTALL )); then
        log "To install system-wide, run: ./$SCRIPT_NAME --install"
    fi
}

report_install() {
    if (( DRY_RUN )); then
        log "Dry run: nothing was installed"
        return 0
    fi
    log "OpenMW is installed in $PREFIX"
    log "Start it with: $PREFIX/bin/openmw"
    log "The Morrowind data files are not included. Set them up with the launcher or the wizard."
}

main() {
    parse_args "$@"
    cd "$REPO_ROOT"
    [[ -f CMakeLists.txt && -f CI/before_script.linux.sh ]] \
        || die "run this script from the OpenMW repository"

    read_distro
    local family
    family="$(package_family)"
    log "Distribution: $DISTRO_NAME (package family: $family)"

    if (( ! SKIP_DEPS )); then
        install_packages "$family"
    fi

    check_cmake

    # Fedora needs the from-source route (BUILD.md): its packages do not include
    # Bullet, OpenSceneGraph, MyGUI and recastnavigation.
    if (( FROM_SOURCE )) || [[ "$family" == dnf ]]; then
        build_dependencies_from_source
    fi

    configure_build
    check_cache
    build_project

    if (( DO_INSTALL )); then
        install_project
        report_install
    else
        report_build
    fi
}

main "$@"
