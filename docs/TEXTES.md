# Textes écrits sur les objets

Maison kabyle, **novembre 1989**. À cette date, les produits algériens portent l'arabe d'abord, souvent le français dessous ; le courrier de France et les médicaments restent en français. Chaque objet suit cette règle.

- **Toutes les lettres sont dessinées ici**, sans police de caractères : arabe (`pipeline/arabe.py`), capitales latines (`lettres.py`), écriture à la main (`ecriture.py`).
- **Tout est « imprimé »** par `pipeline/imprimerie.py` : encres décalées, trames, encre qui manque, puis usure, plis et taches. `python pipeline/imprimes.py [nom]` refait une planche.
- **Les marques sont inventées.** Elles reprennent la façon de nommer de l'époque (animaux, montagnes, étoile, lieux), sans copier une vraie marque ni un vrai logo.

**À faire relire par une personne qui lit l'arabe** avant de figer les textures : l'orthographe, les tournures, et la forme des lettres. La session qui les a faits ne peut pas garantir qu'un lecteur les trouve naturels.

La colonne « Traduction » sert aux sous-titres, quand le joueur prend l'objet en main.

## Ce qui raconte l'histoire

| Objet | Texte | Traduction |
|---|---|---|
| Journal, page de l'événement (`journal_1989`) | صوت القمم · جريدة مسائية · الأربعاء 15 نوفمبر 1989 - 16 ربيع الثاني 1410 · سقوط جدار برلين | *La Voix des cimes*, journal du soir, mercredi 15 novembre 1989 (16 rabia ath-thani 1410), 1,50 DA, n° 4127. **Chute du mur de Berlin**, des milliers de gens passent depuis la nuit de jeudi |
| Journal, avis de décès | تنعى العائلة ببالغ الحزن والأسى والدتها وجدتها نا تسعديت . تقام السهرة في بيت الفقيدة . يرجى ألا تترك في البيت مرآة مكشوفة . | La famille annonce avec une grande tristesse la mort de sa mère et grand-mère, Nna Tassadit. La veillée a lieu chez la défunte. **Prière de ne laisser aucun miroir découvert dans la maison.** |
| Journal, condoléances | نساء القرية وقد تأثرن بهذا المصاب يقدمن للعائلة أخلص التعازي ويعدنها بالصمت . | Les femmes du village, touchées par ce malheur, présentent leurs condoléances à la famille **et lui promettent le silence.** |
| Journal, objets perdus | كلب حراسة بطوق من حديد . من وجده فليرجع الطوق على الأقل . | Perdu : chien de garde, collier de fer. **Qui le trouve rende au moins le collier.** |
| Journal, autres titres | انطلاق موسم جني الزيتون · ثلوج مرتقبة على المرتفعات التي تفوق 1200 متر | Début de la récolte des olives. Neige attendue au-dessus de 1 200 mètres |
| Avis de la commune (`papiers_facade`) | بلدية إغيل · إعلان · يقطع الماء يومين من كل ثلاثة أيام · احتفظوا بالماء في بيوتكم · لا تخرجوا الماشية ليلا | Commune d'Ighil, avis à la population. Eau coupée deux jours sur trois. Faites des réserves. **Ne sortez pas le bétail la nuit.** Le maire, novembre 1989 |
| Facture (`papiers_facade`) | كهروغاز · آخر إنذار · يقطع التيار يوم 30 نوفمبر 1989 إذا لم يتم التسديد | Électricité et gaz, **dernier rappel** : le courant sera coupé le 30 novembre 1989 si la facture n'est pas payée |
| Boîte aux lettres | نا تسعديت | Nna Tassadit |
| Ordonnance (`papiers_chambre`) | مستوصف القرية · وصفة طبية | Dispensaire du village, ordonnance. À la main, en français : « Ne plus dormir seule. Ne plus veiller la nuit. » |
| Carte postale de Marseille | — | « Ici tout va bien. Le travail est dur mais je pense à la maison. Ferme bien la porte le soir et ne réponds à personne. Je rentre pour les olives. » |
| Calendrier du moulin (`calendrier_1989`) | معصرة القرية · نوفمبر · ربيع الثاني - جمادى الأولى 1410 · 1 نوفمبر - عيد الثورة · نعصر زيتونكم ليلا ونهارا | Moulin du village, novembre 1989. 1er novembre, fête de la Révolution. « Nous pressons vos olives jour et nuit » |

Trois points inventés ici, à valider avec le scénario :

- les deux phrases de l'ordonnance, l'avis sur le bétail et les petites annonces du journal ;
- le texte de la carte postale ;
- les lettres de France **ne sont pas signées** : `docs/LIEUX.md` demande encore qui les a écrites. L'adresse au dos (13 rue des Dominicaines, Marseille) est une vraie rue, choisie au hasard.

## Cuisine

| Objet | Arabe | Français imprimé | Traduction de l'arabe |
|---|---|---|---|
| Boîte de café | قهوة تيكجدة · بن مطحون - 250 غ | TIKJDA, café moulu, 250 g | Café Tikjda, café moulu, 250 g |
| Sucre | سكر النجمة · سكر مكعبات - الوزن الصافي 1 كلغ | EN-NEDJMA, sucre en morceaux | Sucre l'Étoile, en morceaux, poids net 1 kg |
| Thé | شاي أخضر · الغزال · نخب أول - 200 غ | EL GHAZAL, thé vert de Chine, 3505 | Thé vert, la Gazelle, premier choix, 200 g |
| Huile | زيت الزيتون · معصرة القرية · العصرة الأولى على البارد · 5 لترات | Huile d'olive, moulin du village, 5 L | Huile d'olive, moulin du village, première pression à froid, 5 litres |
| Sel | ملح الطعام · الشط · مكرر - 1 كلغ | ECH-CHOTT, sel de table | Sel de table, le Chott, raffiné, 1 kg |
| Allumettes | الشعلة · كبريت أمان - 45 عودا | ECH-CHOULA, allumettes de sûreté | La Flamme, allumettes de sûreté, 45 allumettes |
| Levure | خميرة كيميائية · 11 غ | Levure chimique, 11 g | Levure chimique, 11 g |
| Semoule (paquet) | سميد ممتاز · السنبلة · 25 كلغ · يحفظ في مكان جاف | ES-SOUNBOULA, semoule supérieure de blé dur | Semoule supérieure, l'Épi, 25 kg, garder au sec |
| Sac de semoule | سميد ممتاز · 25 كلغ | Semoule supérieure de blé dur, ES-SOUNBOULA | Semoule supérieure, 25 kg |
| Bouteille de gaz | بوتان | BUTANE, 13 KG | Butane |
| Réfrigérateur | جرجرة | DJURDJURA | Djurdjura |
| Radio | نغم · الجزائر | NAGHAM, PO, GO, FM | Mélodie ; Alger (repère du cadran) |
| Moulin à café | الأصيلة | EL ACILA | L'Authentique |
| Tableau électrique | المطبخ · المضخة · الغرف | CUISINE, POMPE, CHAMBRES, 220 V | Cuisine, pompe, chambres |

## Salle d'eau

| Objet | Arabe | Français imprimé | Traduction de l'arabe |
|---|---|---|---|
| Lessive | ثلج · جديد · مسحوق الغسيل · يغسل أكثر بياضا · 500 غ | THELDJ, poudre à laver, nouveau | Neige, nouveau, poudre à laver, lave plus blanc, 500 g |
| Lessive, côté | طريقة الاستعمال · للغسل باليد يذاب نصف كوب … | Mode d'emploi, fabriqué en Algérie | Lavage à la main : un demi-verre dans dix litres d'eau chaude, laisser tremper une heure, rincer deux fois à l'eau froide. Loin des enfants |
| Eau de Javel | ناصع · ماء جافيل · خطر - لا يشرب | NASSAA, 12°, danger, ne pas boire | Éclatant, eau de Javel, danger, ne se boit pas |
| Dentifrice | لؤلؤة · معجون الأسنان · بالفلور · 75 مل | LOULOUA, pâte dentifrice au fluor | Perle, dentifrice au fluor, 75 ml |
| Poudre | وردة · بودرة الوجه | OUARDA, poudre de riz | Rose, poudre pour le visage |
| Ghassoul | غسول · طين طبيعي للشعر والبشرة · 250 غ | GHASSOUL, argile pour les cheveux | Ghassoul, argile naturelle pour les cheveux et la peau, 250 g |
| Savon | صابون · زيت الزيتون | 72 | Savon, huile d'olive |
| Chauffe-bain | البركان | EL BORKANE | Le Volcan |
| Chasse d'eau | الشلال | ECH-CHELLAL, 9 L | La Cascade |

## Chambre

| Objet | Arabe | Français imprimé | Traduction de l'arabe |
|---|---|---|---|
| Réveil | الفجر | EL FEDJR, 2 rubis | L'Aube |
| Sérénol | سيرينول · أقراص مهدئة · 30 قرصا | Calmant, 30 comprimés sécables, tableau A | Sérénol, comprimés calmants, 30 comprimés |
| Coraline | كورالين · نقط للقلب | Gouttes pour le cœur, flacon de 20 ml | Coraline, gouttes pour le cœur |
| Parfum | ياسمين الليل | Jasmin de nuit | Jasmin de nuit |
| Fleur d'oranger | ماء الزهر · مقطر في البيت | Eau de fleur d'oranger, distillée à la maison | Eau de fleur d'oranger, distillée à la maison |
| Henné | حناء · أوراق مسحوقة · 100 غ | Henné, 100 g | Henné, feuilles en poudre, 100 g |
| Cahier | كراس · الاسم · القسم · المادة · 96 صفحة · جدول الضرب · صنع في الجزائر - ورق الصنوبر | Cahier d'écolier, 96 pages, table de multiplication | Cahier ; nom, classe, matière ; 96 pages ; table de multiplication ; fabriqué en Algérie, papier de pin |
| Courrier | بالطائرة | Par avion | Par avion |

## Forêt

| Objet | Arabe | Français | Traduction de l'arabe |
|---|---|---|---|
| Panneau (`panneau_foret`) | غابة أكفادو · ممنوع إشعال النار · مصلحة الغابات | FORÊT DE L'AKFADOU · FEU INTERDIT | Forêt de l'Akfadou, interdiction d'allumer du feu, service des forêts |
| Carnet du garde, couverture | مصلحة الغابات · سجل الدوريات · القطاع · السنة | CARNET DE TOURNÉES | Service des forêts, registre des rondes, secteur, année |

Pages ouvertes du carnet, à la main, en français, novembre 1989 :

> Lundi 6 nov. Ronde du haut. Brouillard. Rien à signaler.
> Mardi 7. Cinq chaises pliantes dans la clairière, sous la falaise. Des chaises de veillée. Personne autour.
> Mercredi 8. J'ai ramené les chaises au poste.
> Jeudi 9. Les chaises sont revenues. Il y a aussi trois portes, là où il n'y avait que du rocher.
> Vendredi 10. Ma mère m'a appelé derrière la porte du milieu. Elle est morte en 71.
> Samedi 11. J'ai écouté aux trois portes. Trois voix. Deux ne font que parler. Derrière la troisième, quand elle parle, on entend tinter.
> Une voix n'a pas de bras. Elle, si.
> Je n'ouvrirai pas.

**Inventé**, à valider avec le scénario.

## École

| Objet | Arabe | Français | Traduction de l'arabe |
|---|---|---|---|
| Façade (`ecole_facade`) | مدرسة إغيل الابتدائية | ÉCOLE PRIMAIRE D'IGHIL | École primaire d'Ighil |
| Tableau, à droite | الاثنين 21 نوفمبر 1988 · درس القراءة · طرقت البنت **الباب** · قالت : افتح يا **أبي** · قال الأب : حركي **أساورك** · يا ابنتي **غريبة** | | Lundi 21 novembre 1988. Leçon de lecture. La fille a frappé à **la porte**. Elle a dit : ouvre, **mon père**. Le père a dit : remue **tes bracelets**, ma fille **Ghriba** |
| Tableau, à gauche | | Lundi 21 novembre 1988. Lecture. La petite fille frappe à la **porte**. Elle dit : ouvre, **père**. Le père dit : fais sonner tes **bracelets**, ma fille **Ghriba**. | |
| Registre (`registre_appel`) | سجل الحضور · مدرسة إغيل الابتدائية | REGISTRE D'APPEL, 1988 / 1989 | Registre de présence |
| Registre, pages | نوفمبر 1988, dix-huit lignes, ligne 12 : غريبة ; en rouge, le 21 : غ | | Novembre 1988. Les dix-sept autres ont un nom et un prénom ; la ligne 12 n'a que « Ghriba ». غ : absente (غائبة) |
| Plan de la classe (`plan_classe`) | مخطط القسم · السبورة · الباب · النوافذ | | Plan de la classe, tableau, porte, fenêtres. Un prénom par place ; une place est barrée |
| Alphabet mural | les 28 lettres, un mot et un dessin par lettre | | |
| Emploi du temps (`horaire_mural`) | التوقيت الأسبوعي · السبت … الأربعاء | | Horaire de la semaine, du samedi au mercredi. Lundi, deuxième heure : lecture |
| Carte murale | خريطة الجزائر | | Carte de l'Algérie, treize villes. Un village effacé à force d'un doigt posé dessus |
| Cahiers | دفتر · جدول الضرب | CAHIER | Cahier, table de multiplication |
| Ardoises | الباب · أبي · أساورك · غريبة | | la porte · mon père · tes bracelets · Ghriba |
| Ardoises, autres | 18 - 1 = 17 ; أمي mal effacé | | « ma mère » |
| Marelle de la cour | الباب dans la case du ciel | | La porte |
| Toise du préau | dix-sept prénoms, et غريبة à **2,31 m** | | |

**Inventé**, à valider : les prénoms de la classe, la date (un an jour pour jour avant le mardi 21 novembre 1989 entouré sur le calendrier de la cuisine), la mesure de 2,31 m. Les phrases du tableau reprennent la formule du conte.

## Couloir, salon, cour

| Objet | Arabe | Français imprimé | Traduction de l'arabe |
|---|---|---|---|
| Téléphone | البريد والمواصلات | P.T.T., 024 17 | Postes et télécommunications |
| Compteur | كهروغاز · عداد كهربائي | KAHROGAZ, 220 V 15 A 50 HZ | Électricité et gaz, compteur électrique |
| Télévision | تافات · الصوت · الإضاءة · تشغيل | TAFAT 56, SON, LUM, MARCHE | Tafat (« lumière » en kabyle), son, luminosité, marche |
| Horloge | الجزائر | ALGER | Alger |
| Sac de ciment | إسمنت · الجبل · 50 كلغ | EL DJEBEL, ciment CPA 325 | Ciment, la Montagne, 50 kg |

La lettre de la grand-mère reste celle de la maquette (`game/scripts/textes.gd`).
