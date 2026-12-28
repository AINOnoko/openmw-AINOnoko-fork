Languages: [Русский](README.md) · [English](README.en.md) · **Français** · [Español](README.es.md) · [中文](README.zh.md) · [العربية](README.ar.md)


OpenMW
======

OpenMW est un moteur de jeu de rôle en monde ouvert et open source permettant de jouer à Morrowind de Bethesda Softworks. Vous devez posséder le jeu pour jouer à Morrowind avec OpenMW.

OpenMW est accompagné d'OpenMW-CS, un remplaçant du Construction Set de Bethesda.

* Version : 0.53.0
* Licence : GPLv3 (voir [LICENSE](https://gitlab.com/OpenMW/openmw/-/raw/master/LICENSE) pour plus d'informations)
* Site web : https://www.openmw.org
* IRC : [#openmw sur irc.libera.chat](https://web.libera.chat/#openmw)
* Discord : [serveur officiel](https://discord.com/servers/openmw-260439894298460160)
* Matrix : #openmw-space:openmw.org
* _Note_ : IRC, Discord et Matrix sont reliés entre eux par des ponts.

Licences des polices :
* DejaVuLGCSansMono.ttf : licence personnalisée (voir [files/data/fonts/DejaVuFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DejaVuFontLicense.txt) pour plus d'informations)
* DemonicLetters.ttf : SIL Open Font License (voir [files/data/fonts/DemonicLettersFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/DemonicLettersFontLicense.txt) pour plus d'informations)
* MysticCards.ttf : SIL Open Font License (voir [files/data/fonts/MysticCardsFontLicense.txt](https://gitlab.com/OpenMW/openmw/-/raw/master/files/data/fonts/MysticCardsFontLicense.txt) pour plus d'informations)

Fork
----

Ceci est un fork du projet [OpenMW](https://gitlab.com/OpenMW/openmw). Le projet original a été fondé par Nicolay Korslund en 2008 et est développé par l'équipe OpenMW. Les auteurs sont listés dans [AUTHORS.md](AUTHORS.md). La licence est la même : GPLv3.

Les modifications de ce fork se trouvent dans la branche `feature/global-illumination` et ne sont pas encore fusionnées dans `master` :
* GI-lite : éclairage ambiant hémisphérique et ombrage de la lumière ambiante (pas encore compilé ni testé) ;
* README en six langues officielles de l'ONU, et instructions de compilation dans [BUILD.md](BUILD.md) ;
* fichiers pour les agents IA : [AGENTS.md](AGENTS.md) et `docs/agents/`.

Dépôt du fork : https://github.com/AINOnoko/openmw-AINOnoko-fork

État actuel
-----------

Les quêtes principales de Morrowind, Tribunal et Bloodmoon peuvent toutes être terminées. Quelques problèmes avec les quêtes secondaires sont à prévoir (mais rares). Consultez le [gestionnaire de bugs](https://gitlab.com/OpenMW/openmw/-/issues/?milestone_title=openmw-1.0) pour la liste des problèmes à résoudre avant la version « 1.0 ». Même avant la version « 1.0 », OpenMW propose de nouvelles [fonctionnalités](https://wiki.openmw.org/index.php?title=Features), comme une meilleure graphique et de meilleures interfaces.

Les modifications créées pour le moteur original de Morrowind peuvent être inégales. Le compilateur de scripts d'OpenMW effectue des vérifications d'erreurs plus poussées que Morrowind, ce qui signifie qu'un mod créé pour Morrowind ne fonctionnera pas forcément dans OpenMW. Certains mods reposent aussi sur des comportements particuliers ou des bugs du moteur. Nous étudions ces problèmes de compatibilité au cas par cas : parfois une solution de contournement peut être ajoutée à OpenMW, parfois seul le correctif du mod est possible. Si vous connaissez des mods qui fonctionnent ou non, n'hésitez pas à les ajouter à la page wiki [Mod status](https://wiki.openmw.org/index.php?title=Mod_status).

Plateformes prises en charge
----------------------------

Les plateformes officiellement prises en charge sont actuellement :

- Windows 10 ou ultérieur
- macOS 14.8 ou ultérieur
- Linux

Nous ne prenons pas en charge les plateformes 32 bits.

Nous accueillons avec plaisir les efforts visant à ajouter de nouvelles plateformes !

Pour commencer
--------------

* [Instructions d'installation](https://openmw.readthedocs.io/en/latest/manuals/installation/index.html)
* [Compilation depuis les sources](https://wiki.openmw.org/index.php?title=Development_Environment_Setup)
* [Signaler un bug](https://gitlab.com/OpenMW/openmw/issues) — lisez les [consignes](https://wiki.openmw.org/index.php?title=Bug_Reporting_Guidelines) avant de signaler votre premier bug !
* [Problèmes connus](https://gitlab.com/OpenMW/openmw/issues?label_name%5B%5D=Bug)

Compilation depuis les sources
------------------------------

Prérequis : CMake 3.28 ou plus récent, un compilateur compatible C++20 (GCC ou Clang) et Git.

Démarrage rapide sous Linux :

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
./setup.sh             # dépendances et compilation dans build/
./setup.sh --install   # installation en plus dans /usr/local (demande sudo)
```

Le script détecte votre distribution (Debian, Ubuntu, Fedora, Arch et dérivées) et installe les paquets nécessaires. Options utiles : `--dry-run` (afficher les commandes sans les exécuter), `--install --prefix ~/.local` (installation sans root), `--skip-deps` (ne pas installer de paquets). Détails dans [BUILD.md](BUILD.md).

Installez les dépendances (noms de paquets pour Debian/Ubuntu ; ils peuvent différer sur d'autres distributions) :

```
sudo apt-get install build-essential cmake git pkg-config \
  libboost-program-options-dev libboost-system-dev libboost-iostreams-dev \
  libavcodec-dev libavformat-dev libavutil-dev libswscale-dev libswresample-dev \
  libsdl2-dev libqt6opengl6-dev qt6-tools-dev qt6-tools-dev-tools libopenal-dev \
  libunshield-dev libtinyxml-dev libbullet-dev liblz4-dev libpng-dev libjpeg-dev \
  libluajit-5.1-dev librecast-dev libsqlite3-dev libicu-dev libyaml-cpp-dev \
  libqt6svg6 libqt6svg6-dev libmygui-dev libopenscenegraph-dev libcollada-dom-dev
```

Compilation :

```
git clone https://github.com/OpenMW/openmw.git
cd openmw
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build build --parallel
```

La compilation utilise la configuration `RelWithDebInfo`. Pour choisir les parties à compiler, passez des options lors de l'étape de configuration :

```
cmake -S . -B build -DBUILD_OPENCS=OFF -DBUILD_LAUNCHER=OFF   # only the game
cmake -S . -B build -DOPENMW_UNITY_BUILD=ON                       # faster compilation
```

Autres options utiles : `BUILD_OPENMW_TESTS` (tests unitaires), `BUILD_DOCS` (documentation, désactivée par défaut) et `OPENMW_LTO_BUILD` (optimisation à l'édition des liens, environ 2 Go de RAM nécessaires). Pour Windows et macOS, consultez le guide de [configuration de l'environnement de développement](https://wiki.openmw.org/index.php?title=Development_Environment_Setup).

Des instructions de compilation détaillées pour Windows, macOS et Linux (Debian/Ubuntu, Fedora, Arch) sont disponibles dans [BUILD.md](BUILD.md).

Contribuer
----------

Vous ne savez pas quoi faire de votre temps libre ? OpenMW recherche toujours de nouvelles contributions. [Découvrez comment contribuer.](./CONTRIBUTING.md)

Le chemin des données
---------------------

Le chemin des données indique à OpenMW où trouver vos fichiers Morrowind. Si vous lancez le lanceur, OpenMW devrait pouvoir détecter seul l'emplacement de ces fichiers, si Morrowind et OpenMW sont correctement installés (une installation de Morrowind sous WINE est considérée comme correcte).

Options de la ligne de commande
-------------------------------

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
