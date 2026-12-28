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
