Languages: [Русский](README.md) · [English](README.en.md) · [Français](README.fr.md) · [Español](README.es.md) · [中文](README.zh.md) · **العربية**


<div dir="rtl" align="right">

OpenMW
======

OpenMW هو محرك ألعاب أدوار مفتوح المصدر بعالم مفتوح، يتيح لعب Morrowind من تطوير Bethesda Softworks. يجب أن تمتلك اللعبة لتتمكن من لعب Morrowind عبر OpenMW.

يأتي OpenMW أيضًا مع OpenMW-CS، وهو بديل لأداة Construction Set من Bethesda.

* الإصدار: 0.53.0
* الترخيص: GPLv3 (انظر [LICENSE](https://gitlab.com/OpenMW/openmw/-/raw/master/LICENSE) لمزيد من المعلومات)
* الموقع: https://www.openmw.org
* IRC: [#openmw على irc.libera.chat](https://web.libera.chat/#openmw)
* Discord: [الخادم الرسمي](https://discord.com/servers/openmw-260439894298460160)
* Matrix: #openmw-space:openmw.org
* _ملاحظة_: قنوات IRC وDiscord وMatrix مرتبطة ببعضها.

تراخيص الخطوط:
* DejaVuLGCSansMono.ttf: ترخيص مخصص (انظر [files/data/fonts/DejaVuFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DejaVuFontLicense.txt) لمزيد من المعلومات)
* DemonicLetters.ttf: SIL Open Font License (انظر [files/data/fonts/DemonicLettersFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DemonicLettersFontLicense.txt) لمزيد من المعلومات)
* MysticCards.ttf: SIL Open Font License (انظر [files/data/fonts/MysticCardsFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/MysticCardsFontLicense.txt) لمزيد من المعلومات)

حول هذا الفرع
-------------

هذا فرع (fork) من مشروع [OpenMW](https://gitlab.com/OpenMW/openmw). بدأ المشروع الأصلي Nicolay Korslund عام 2008، ويطوّره فريق OpenMW. المؤلفون مدرجون في [AUTHORS.md](AUTHORS.md). الترخيص نفسه: GPLv3.

توجد تعديلات هذا الفرع في الفرع `feature/global-illumination` ولم تُدمج بعد في `master`:
* GI-lite: إضاءة محيطية نصف كروية وتظليل الضوء المحيط (لم تُجمَّع أو تُختبر بعد)؛
* README بست لغات رسمية للأمم المتحدة، وتعليمات البناء في [BUILD.md](BUILD.md)؛
* ملفات لوكلاء الذكاء الاصطناعي: [AGENTS.md](AGENTS.md) و `docs/agents/`.

مستودع الفرع: https://github.com/AINOnoko/openmw-AINOnoko-fork

الحالة الحالية
--------------

يمكن إكمال جميع المهام الرئيسية في Morrowind وTribunal وBloodmoon. ومن المتوقع وجود بعض المشكلات في المهام الجانبية (لكنها نادرة). راجع [متتبع الأخطاء](https://gitlab.com/OpenMW/openmw/-/issues/?milestone_title=openmw-1.0) للاطلاع على قائمة المشكلات التي نعمل على حلها قبل إصدار "1.0". ومع ذلك، حتى قبل إصدار "1.0"، يتميز OpenMW بعدد من [الميزات](https://wiki.openmw.org/index.php?title=Features) الجديدة، مثل تحسين الرسوميات وواجهات المستخدم.

قد تكون التعديلات (Mods) التي أُنشئت للمحرك الأصلي لـ Morrowind غير مستقرة أحيانًا. يُجري مترجم السكربتات في OpenMW فحصًا أدق للأخطاء من Morrowind، لذلك قد لا يعمل تعديل صُمم للعبة Morrowind في OpenMW بالضرورة. كما أن بعض التعديلات تعتمد على سلوكيات غريبة أو أخطاء في المحرك لكي تعمل. ونحن ننظر في مشكلات التوافق هذه حالةً بحالة: ففي بعض الحالات قد يكون من الممكن إضافة حل بديل إلى OpenMW، وفي حالات أخرى يكون إصلاح التعديل نفسه هو الخيار الوحيد. إذا كنت تعرف تعديلات تعمل أو لا تعمل، فلا تتردد في إضافتها إلى صفحة [Mod status](https://wiki.openmw.org/index.php?title=Mod_status) على الويكي.

المنصات المدعومة
----------------

المنصات المدعومة رسميًا في الوقت الحالي هي:

- Windows 10 أو أحدث
- macOS 14.8 أو أحدث
- Linux

لا ندعم المنصات ذات 32 بت.

نرحب بالجهود الرامية إلى إضافة منصات مدعومة أخرى!

البدء
-----

* [تعليمات التثبيت](https://openmw.readthedocs.io/en/latest/manuals/installation/index.html)
* [البناء من المصدر](https://wiki.openmw.org/index.php?title=Development_Environment_Setup)
* [الإبلاغ عن خطأ](https://gitlab.com/OpenMW/openmw/issues) — اقرأ [الإرشادات](https://wiki.openmw.org/index.php?title=Bug_Reporting_Guidelines) قبل إرسال أول خطأ لك!
* [المشكلات المعروفة](https://gitlab.com/OpenMW/openmw/issues?label_name%5B%5D=Bug)

البناء من المصدر
----------------

المتطلبات: CMake 3.28 أو أحدث، ومترجم يدعم C++20 (GCC أو Clang)، وGit.

بدء سريع على لينكس:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
./setup.sh             # تثبيت المتطلبات والبناء في build/
./setup.sh --install   # والتثبيت في /usr/local أيضًا (يطلب sudo)
```

يكتشف السكربت توزيعتك (Debian وUbuntu وFedora وArch والتوزيعات المشتقة منها) ويثبّت الحزم اللازمة. خيارات مفيدة: `--dry-run` (عرض الأوامر دون تنفيذها)، و`--install --prefix ~/.local` (التثبيت دون root)، و`--skip-deps` (عدم تثبيت الحزم). التفاصيل في الملف [BUILD.md](BUILD.md).

ثبّت الاعتماديات (أسماء الحزم لـ Debian/Ubuntu، وقد تختلف في توزيعات أخرى):

```
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

البناء:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

يستخدم البناء الإعداد `RelWithDebInfo`. لاختيار الأجزاء التي تُبنى، مرّر الخيارات في خطوة الإعداد:

```
cmake -S . -B build -DBUILD_OPENCS=OFF -DBUILD_LAUNCHER=OFF   # only the game
cmake -S . -B build -DOPENMW_UNITY_BUILD=ON                       # faster compilation
```

من الخيارات المفيدة الأخرى: `BUILD_OPENMW_TESTS` (اختبارات الوحدات)، و`BUILD_DOCS` (التوثيق، وهو معطّل افتراضيًا)، و`OPENMW_LTO_BUILD` (تحسين وقت الربط، ويحتاج نحو 2 غيغابايت من الذاكرة). لنظامي Windows وmacOS، راجع دليل [إعداد بيئة التطوير](https://wiki.openmw.org/index.php?title=Development_Environment_Setup).

تعليمات البناء التفصيلية لنظامَي Windows وmacOS ولينكس (Debian/Ubuntu وFedora وArch) موجودة في الملف [BUILD.md](BUILD.md).

المساهمة
--------

لا تعرف ماذا تفعل بوقت فراغك؟ يرحب OpenMW دائمًا بالمساهمات الجديدة. [اطلع هنا على طريقة المساهمة.](./CONTRIBUTING.md)

مسار البيانات
-------------

يخبر مسار البيانات OpenMW بمكان ملفات Morrowind الخاصة بك. إذا شغّلت المُشغِّل (Launcher)، فينبغي أن يتمكن OpenMW من العثور على مكان هذه الملفات تلقائيًا، إذا كان Morrowind وOpenMW مثبتين بشكل صحيح (يُعد تثبيت Morrowind عبر WINE تثبيتًا صحيحًا).

خيارات سطر الأوامر
------------------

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

</div>
