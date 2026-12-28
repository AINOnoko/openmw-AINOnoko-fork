Languages: [Русский](README.md) · [English](README.en.md) · [Français](README.fr.md) · **Español** · [中文](README.zh.md) · [العربية](README.ar.md)


OpenMW
======

OpenMW es un motor de juego de rol de mundo abierto y código abierto que permite jugar a Morrowind de Bethesda Softworks. Necesitas tener el juego para poder jugar a Morrowind con OpenMW.

OpenMW también incluye OpenMW-CS, un reemplazo del Construction Set de Bethesda.

* Versión: 0.53.0
* Licencia: GPLv3 (consulta [LICENSE](https://gitlab.com/OpenMW/openmw/-/raw/master/LICENSE) para más información)
* Sitio web: https://www.openmw.org
* IRC: [#openmw en irc.libera.chat](https://web.libera.chat/#openmw)
* Discord: [servidor oficial](https://discord.com/servers/openmw-260439894298460160)
* Matrix: #openmw-space:openmw.org
* _Nota_: IRC, Discord y Matrix están conectados entre sí.

Licencias de las fuentes:
* DejaVuLGCSansMono.ttf: licencia propia (consulta [files/data/fonts/DejaVuFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DejaVuFontLicense.txt) para más información)
* DemonicLetters.ttf: SIL Open Font License (consulta [files/data/fonts/DemonicLettersFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DemonicLettersFontLicense.txt) para más información)
* MysticCards.ttf: SIL Open Font License (consulta [files/data/fonts/MysticCardsFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/MysticCardsFontLicense.txt) para más información)

Fork
----

Esta es una bifurcación (fork) del proyecto [OpenMW](https://gitlab.com/OpenMW/openmw). El proyecto original fue iniciado por Nicolay Korslund en 2008 y lo desarrolla el equipo de OpenMW. Los autores aparecen en [AUTHORS.md](AUTHORS.md). La licencia es la misma: GPLv3.

Los cambios de esta bifurcación están en la rama `feature/global-illumination` y todavía no se han fusionado en `master`:
* GI-lite: iluminación ambiental hemisférica y sombreado de la luz ambiental (aún no compilado ni probado);
* README en los seis idiomas oficiales de la ONU, e instrucciones de compilación en [BUILD.md](BUILD.md);
* archivos para agentes de IA: [AGENTS.md](AGENTS.md) y `docs/agents/`.

Repositorio de la bifurcación: https://github.com/AINOnoko/openmw-AINOnoko-fork

Estado actual
-------------

Todas las misiones principales de Morrowind, Tribunal y Bloodmoon se pueden completar. Es de esperar algunos problemas con las misiones secundarias (pero son poco frecuentes). Consulta el [registro de errores](https://gitlab.com/OpenMW/openmw/-/issues/?milestone_title=openmw-1.0) para ver la lista de problemas que debemos resolver antes de la versión «1.0». Aun antes de la versión «1.0», OpenMW ofrece nuevas [funciones](https://wiki.openmw.org/index.php?title=Features), como mejores gráficos e interfaces de usuario.

Las modificaciones creadas para el motor original de Morrowind pueden funcionar de forma irregular. El compilador de scripts de OpenMW realiza una comprobación de errores más exhaustiva que Morrowind, por lo que un mod creado para Morrowind podría no funcionar en OpenMW. Algunos mods también dependen de comportamientos peculiares o de errores del motor. Estudiamos estos problemas de compatibilidad caso por caso: en algunos casos se puede añadir una solución alternativa a OpenMW y en otros la única opción es corregir el mod. Si conoces mods que funcionan o no, no dudes en añadirlos a la página de la wiki [Mod status](https://wiki.openmw.org/index.php?title=Mod_status).

Plataformas compatibles
-----------------------

Las plataformas oficialmente compatibles en este momento son:

- Windows 10 o posterior
- macOS 14.8 o posterior
- Linux

No damos soporte a plataformas de 32 bits.

¡Agradecemos los esfuerzos para añadir más plataformas compatibles!

Primeros pasos
--------------

* [Instrucciones de instalación](https://openmw.readthedocs.io/en/latest/manuals/installation/index.html)
* [Compilar desde el código fuente](https://wiki.openmw.org/index.php?title=Development_Environment_Setup)
* [Informar de un error](https://gitlab.com/OpenMW/openmw/issues) — ¡lee las [normas](https://wiki.openmw.org/index.php?title=Bug_Reporting_Guidelines) antes de enviar tu primer error!
* [Problemas conocidos](https://gitlab.com/OpenMW/openmw/issues?label_name%5B%5D=Bug)

Compilación desde el código fuente
----------------------------------

Requisitos: CMake 3.28 o posterior, un compilador compatible con C++20 (GCC o Clang) y Git.

Inicio rápido en Linux:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
./setup.sh             # dependencias y compilación en build/
./setup.sh --install   # además instala en /usr/local (pide sudo)
```

El script detecta su distribución (Debian, Ubuntu, Fedora, Arch y derivadas) e instala los paquetes necesarios. Opciones útiles: `--dry-run` (mostrar los comandos sin ejecutarlos), `--install --prefix ~/.local` (instalar sin root), `--skip-deps` (no instalar paquetes). Detalles en [BUILD.md](BUILD.md).

Instala las dependencias (nombres de paquetes para Debian/Ubuntu; pueden variar en otras distribuciones):

```
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

Compilación:

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

La compilación usa la configuración `RelWithDebInfo`. Para elegir qué partes se compilan, pasa opciones en el paso de configuración:

```
cmake -S . -B build -DBUILD_OPENCS=OFF -DBUILD_LAUNCHER=OFF   # only the game
cmake -S . -B build -DOPENMW_UNITY_BUILD=ON                       # faster compilation
```

Otras opciones útiles: `BUILD_OPENMW_TESTS` (pruebas unitarias), `BUILD_DOCS` (documentación, desactivada por defecto) y `OPENMW_LTO_BUILD` (optimización en el enlazado, necesita unos 2 GB de RAM). Para Windows y macOS, consulta la guía de [configuración del entorno de desarrollo](https://wiki.openmw.org/index.php?title=Development_Environment_Setup).

Las instrucciones detalladas de compilación para Windows, macOS y Linux (Debian/Ubuntu, Fedora, Arch) están en [BUILD.md](BUILD.md).

Contribuir
----------

¿No sabes qué hacer con todo tu tiempo libre? OpenMW siempre busca nuevas contribuciones. [Aquí tienes cómo contribuir.](./CONTRIBUTING.md)

La ruta de datos
----------------

La ruta de datos indica a OpenMW dónde encontrar tus archivos de Morrowind. Si ejecutas el lanzador, OpenMW debería encontrar la ubicación de estos archivos por sí mismo, siempre que Morrowind y OpenMW estén instalados correctamente (instalar Morrowind con WINE se considera una instalación correcta).

Opciones de línea de comandos
-----------------------------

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
