# GHRIBA (titre de travail)

Jeu d'horreur à la première personne sur PC, inspiré des contes kabyles et des croyances du Maghreb. Ce dépôt contient une **maquette jouable d'environ cinq minutes** : une maison de village, une vieille porte, et quelqu'un derrière qui a pris la voix de ta grand-mère.

![Teryel à contre-jour dans le couloir](media/apparition.png)

| | |
|---|---|
| ![Couloir](media/couloir.png) | ![Axxam](media/axxam.png) |
| ![Salon](media/tele.png) | ![Teryel derrière le métier à tisser](media/metier.png) |

![Teryel de près](media/visage.png)

Toutes ces images sortent du moteur du jeu, sans retouche.

## Télécharger le jeu (Windows)

**[Ghriba v0.1](https://github.com/mehdi182003/ghriba/releases/latest)** : télécharger le `.zip`, tout décompresser, lancer `Ghriba.exe`. Sur un vieil ordinateur, lancer plutôt `Ghriba (ancien PC).cmd`. Les touches sont dans `LISEZMOI.txt`.

## Le jeu passe sur Unreal Engine

La maquette ci-dessous (Godot) sert de référence. Le jeu lui-même se construit dans `unreal/`, avec des lieux, des objets, un monstre et des sons refaits en détail : la maison, sa cour, la caverne dessous, le moulin à huile, la source, la forêt de l'Akfadou, l'école abandonnée. L'histoire se passe en novembre 1989.

| | |
|---|---|
| ![Teryel passe la porte de la chambre](media/teryel/porte_3.png) | ![La source la nuit](media/lieux/source_parvis.png) |
| ![Le moulin à huile](media/lieux/moulin_aire.png) | ![La cuisine](media/lieux/cuisine.png) |
| ![Les trois portes de l'Akfadou](media/lieux/foret_clairiere.png) | ![Bou Berrak au fond de la classe](media/lieux/ecole_berrak_1.png) |

Images calculées dans Blender, pas dans le jeu. Le reste est dans `media/lieux/`, `media/objets/` et `media/teryel/`.

## Jouer à la maquette

1. Installer [Godot 4.6](https://godotengine.org/download) (version standard).
2. Ouvrir `game/project.godot`. Le premier import compresse les textures et prend quelques minutes.
3. F5.

| Touche | Action |
|---|---|
| ZQSD / flèches | marcher |
| Maj | courir |
| Souris | regarder |
| E | agir (maintenir pour souffler sur les braises) |
| F | lampe |
| Échap | libérer la souris, puis quitter |

La manette est aussi prise en charge.

Pour fabriquer le `.exe` : *Projet > Exporter > Windows* (modèles d'exportation 4.6 à installer depuis le menu Éditeur).

## Tout est fabriqué ici

Tout est généré par les scripts de `pipeline/`, rien n'est photographié ni acheté. **Une seule matière première vient d'ailleurs** : l'anatomie de base de Teryel (tête, mains, corps, dents), tirée du pack [Human Base Meshes](https://download.blender.org/demo/asset-bundles/human-base-meshes/) de Blender, sous licence CC0. Elle est ensuite déformée, sculptée et peinte par script.

| Étape | Script | Outil |
|---|---|---|
| Textures PBR (couleur, relief, rugosité) | `make_textures.py` | numpy |
| Portraits de famille | `photos.py` | Blender (Cycles) |
| Les trois pièces et les objets | `level.py`, `bl.py` | Blender |
| Teryel : visage et mains (sculpture, peau 4K) | `visage.py`, `mains.py`, `champ.py` | numpy + numba |
| Teryel : corps voûté, robe | `corps.py`, `robe.py` | simulation de tissu Blender |
| Teryel : cheveux, brin par brin | `cheveux.py`, `game/outils/cheveux.gd` | Python + Godot |
| Teryel : assemblage, squelette, animations | `teryel.py` | Blender |
| Lumière indirecte précalculée | `bake.py`, `lightmaps.py` | Cycles + OIDN |
| Export vers le jeu | `export.py`, `import_settings.py` | glTF |
| Sons | `make_audio.py` | synthèse numpy |

```sh
python3.13 -m venv .venv && .venv/bin/pip install -r pipeline/requirements.txt   # Blender 5.3 s'installe comme module Python
PATH=.venv/bin:$PATH pipeline/tout.sh      # 20 à 30 min sur 4 cœurs, surtout la lumière
```

## Vérifier

```sh
cd game && godot --headless --audio-driver Dummy -- --test    # un pilote automatique joue toute l'histoire
godot --fixed-fps 60 -- --photo=couloir,axxam --sortie=/tmp   # captures (liste des vues dans scripts/demo.gd)
```

## Documents

- [docs/CONCEPT.md](docs/CONCEPT.md) : histoire, règles, ce qui vient de la tradition et ce qui est inventé
- [docs/LIEUX.md](docs/LIEUX.md) : plan des lieux, énigmes, raccords
- [docs/OBJETS.md](docs/OBJETS.md), [docs/TERYEL.md](docs/TERYEL.md), [docs/SONS.md](docs/SONS.md), [docs/TEXTES.md](docs/TEXTES.md) : tout ce qui est livré, avec le mode d'emploi
- [docs/TECHNIQUE.md](docs/TECHNIQUE.md) : choix du moteur, éclairage, limites connues, suite
