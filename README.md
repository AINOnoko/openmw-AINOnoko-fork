Languages: **Русский** · [English](README.en.md) · [Français](README.fr.md) · [Español](README.es.md) · [中文](README.zh.md) · [العربية](README.ar.md)


OpenMW
======

OpenMW — это open-source игровой движок для RPG с открытым миром, который позволяет играть в Morrowind от Bethesda Softworks. Чтобы играть в Morrowind через OpenMW, нужно владеть самой игрой.

В комплекте с OpenMW поставляется OpenMW-CS — замена Construction Set от Bethesda.

* Версия: 0.53.0
* Лицензия: GPLv3 (подробнее см. [LICENSE](https://gitlab.com/OpenMW/openmw/-/raw/master/LICENSE))
* Сайт: https://www.openmw.org
* IRC: [#openmw на irc.libera.chat](https://web.libera.chat/#openmw)
* Discord: [официальный сервер](https://discord.com/servers/openmw-260439894298460160)
* Matrix: #openmw-space:openmw.org
* _Примечание_: IRC, Discord и Matrix связаны мостами друг с другом.

Лицензии шрифтов:
* DejaVuLGCSansMono.ttf: собственная лицензия (подробнее см. [files/data/fonts/DejaVuFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DejaVuFontLicense.txt))
* DemonicLetters.ttf: SIL Open Font License (подробнее см. [files/data/fonts/DemonicLettersFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DemonicLettersFontLicense.txt))
* MysticCards.ttf: SIL Open Font License (подробнее см. [files/data/fonts/MysticCardsFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/MysticCardsFontLicense.txt))

Форк
----

Это форк проекта [OpenMW](https://gitlab.com/OpenMW/openmw). Оригинальный проект основал Nicolay Korslund в 2008 году; его развивает команда OpenMW. Авторы перечислены в [AUTHORS.md](AUTHORS.md). Лицензия та же — GPLv3.

Изменения форка находятся в ветке `feature/global-illumination` и пока не слиты в `master`:
* GI-lite — гемисферное фоновое освещение и затенение фонового света (ещё не проверено сборкой);
* README на шести языках ООН и инструкции сборки в [BUILD.md](BUILD.md);
* файлы для ИИ-агентов: [AGENTS.md](AGENTS.md) и `docs/agents/`.

Репозиторий форка: https://github.com/AINOnoko/openmw-AINOnoko-fork

Текущее состояние
-----------------

Основные квесты Morrowind, Tribunal и Bloodmoon можно пройти полностью. Побочные квесты иногда работают с ошибками, но такие случаи редки. Список проблем, которые нужно решить до релиза «1.0», есть в [трекере ошибок](https://gitlab.com/OpenMW/openmw/-/issues/?milestone_title=openmw-1.0). Даже до релиза «1.0» в OpenMW уже есть новые [возможности](https://wiki.openmw.org/index.php?title=Features), например улучшенная графика и интерфейс.

Модификации, созданные для оригинального движка Morrowind, работают по-разному. Компилятор скриптов OpenMW проверяет ошибки тщательнее, чем Morrowind, поэтому мод для Morrowind может не запуститься в OpenMW. Некоторые моды также полагаются на особенности поведения или ошибки движка. Такие проблемы совместимости мы рассматриваем отдельно: иногда возможно добавить обходное решение в OpenMW, иногда единственный вариант — исправить сам мод. Если вы знаете, какие моды работают или не работают, добавьте их на вики-страницу [Mod status](https://wiki.openmw.org/index.php?title=Mod_status).

Поддерживаемые платформы
------------------------

На данный момент официально поддерживаются платформы:

- Windows 10 и новее
- macOS 14.8 и новее
- Linux

32-битные платформы не поддерживаются.

Мы приветствуем усилия по добавлению новых платформ!

Начало работы
-------------

* [Инструкция по установке](https://openmw.readthedocs.io/en/latest/manuals/installation/index.html)
* [Сборка из исходного кода](https://wiki.openmw.org/index.php?title=Development_Environment_Setup)
* [Сообщить об ошибке](https://gitlab.com/OpenMW/openmw/issues) — перед первым сообщением прочитайте [правила](https://wiki.openmw.org/index.php?title=Bug_Reporting_Guidelines)!
* [Известные проблемы](https://gitlab.com/OpenMW/openmw/issues?label_name%5B%5D=Bug)

Сборка из исходного кода
------------------------

Требования: CMake 3.28 или новее, компилятор с поддержкой C++20 (GCC или Clang) и Git.

Быстрый старт на Linux:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
./setup.sh            # зависимости и сборка в build/
./setup.sh --install  # то же и установка в /usr/local (спросит sudo)
```

Скрипт определяет дистрибутив (Debian, Ubuntu, Fedora, Arch и производные) и ставит нужные пакеты. Полезные флаги: `--dry-run` (показать команды без выполнения), `--install --prefix ~/.local` (установка без root), `--skip-deps` (не ставить пакеты). Подробности — в [BUILD.md](BUILD.md).

Установите зависимости (имена пакетов для Debian/Ubuntu; в других дистрибутивах они могут отличаться):

```
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

Сборка:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

Сборка использует конфигурацию `RelWithDebInfo`. Чтобы выбрать, какие части собирать, передайте опции на этапе конфигурации:

```
cmake -S . -B build -DBUILD_OPENCS=OFF -DBUILD_LAUNCHER=OFF   # only the game
cmake -S . -B build -DOPENMW_UNITY_BUILD=ON                       # faster compilation
```

Другие полезные опции: `BUILD_OPENMW_TESTS` (модульные тесты), `BUILD_DOCS` (документация, по умолчанию выключена) и `OPENMW_LTO_BUILD` (оптимизация на этапе компоновки, нужно около 2 ГБ оперативной памяти). Инструкции для Windows и macOS см. в руководстве по [настройке среды разработки](https://wiki.openmw.org/index.php?title=Development_Environment_Setup).

Подробные инструкции по сборке для Windows, macOS и Linux (Debian/Ubuntu, Fedora, Arch) находятся в файле [BUILD.md](BUILD.md).

Участие в разработке
--------------------

Не знаете, чем заняться в свободное время? OpenMW всегда ждёт новых вкладов. [Как внести вклад.](./CONTRIBUTING.md)

Путь к данным
-------------

Путь к данным указывает OpenMW, где находятся файлы Morrowind. Если вы запустите лаунчер, OpenMW сможет найти эти файлы самостоятельно, если и Morrowind, и OpenMW установлены правильно (установка Morrowind через WINE считается правильной).

Параметры командной строки
--------------------------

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
