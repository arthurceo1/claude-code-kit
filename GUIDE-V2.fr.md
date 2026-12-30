# Guide V2 : d'un Claude qui répond à un Claude qui travaille

La V1 expliquait comment écrire les règles, la mémoire, les skills et les hooks. La V2 ajoute la suite : une équipe
d'agents, ce qui les réveille, ce qu'ils décident seuls, et comment le système apprend de ses erreurs. Tout ce qui est
décrit ici est fourni dans ce kit. (English version: [GUIDE-V2.md](GUIDE-V2.md).)

**L'idée en une phrase** : un agent n'est pas une session qui reste ouverte. C'est une fiche, un déclencheur, une limite
et une preuve. La session, elle, est jetable.

## 1. La structure

```mermaid
flowchart TD
  H[Toi] -->|objectif, décisions| D[Une session par domaine]
  E[Horaire] -->|réveille| D
  X[Événement : ticket, alerte] -->|lecteur sans droits, avis| H
  D -->|tâche précise| S[Sous-agents jetables]
  S -->|résumé| D
  D -->|avant un choix dur| A[Conseillers en lecture seule]
  D -->|avant une mise en ligne| R[Deux relecteurs neufs]
  D <-->|besoins, zones| B[Tableau partagé]
  D -->|erreurs, choix| J[Journaux]
  J -->|règle, test, autonomie| D
```

| Rôle | Ce qu'il fait | Ce qu'il ne fait jamais |
|---|---|---|
| **Session de domaine** (acquisition, support, finance...) | lit sa fiche, travaille, écrit dans sa zone | écrire dans la zone d'une autre |
| **Sous-agent** | une tâche : chercher, coder, relire. Rend un résumé | parler à toi, durer plus d'une heure ou deux |
| **Relecteurs** (`logic-reviewer`, `security-reviewer`) | relisent sans connaître l'histoire du code | corriger eux-mêmes |
| **Conseillers** (`advisor`, `contradictor`) | tranchent ou cassent un plan | agir |
| **Script sans IA** | surveille, compte, réveille, applique une règle fixe | juger |

Qui donne le travail à qui : toi ou un événement vers une session de domaine, elle vers ses sous-agents. Pas de « chef
des agents » permanent : il sature, et il devient le point où tout s'arrête. Les sessions se passent le travail par un
tableau partagé (`board.py`), pas par toi.

**Un domaine = une page** : copie `agent-system/templates/domain-agent.md`. La ligne la plus importante est « Decides
alone », ce que l'agent tranche seul. Si tu ne sais pas la remplir, tu n'as pas encore un agent, tu as un assistant.

## 2. Où ça tourne et ce qui réveille un agent

Sur un ordinateur qui ne dort pas (un vieux poste suffit), dans l'application ou le terminal. Trois déclencheurs :

1. **Un horaire** : une tâche planifiée avec un prompt écrit dans un fichier. Pour un rapport, un contrôle, un ménage.
2. **Un événement** : un petit script sans IA regarde une source toutes les quelques minutes et ne lance Claude que s'il
   y a du neuf. Un passage calme ne coûte rien. Exemple complet : `wake.py` surveille les tickets GitHub, fait lire chaque
   nouveau ticket par un Claude sans droits, range l'avis dans `~/.claude/agent-system/inbox/` et t'envoie une
   notification. Pour le lancer toutes les 5 minutes : `templates/wake.plist` sur Mac, `cron` sur Linux.
3. **Un autre agent** : une ligne dans `board.py`, lue par l'autre session au début de son travail.

Une session réveillée à heure fixe n'est pas un échec : c'est la bonne forme. Ce qui en fait un employé, c'est la suite :
une décision qu'elle a le droit de prendre, une preuve qu'elle doit rendre, une limite.

## 3. L'autonomie

Écris **une seule** liste de ce qui passe par toi, dans ton `CLAUDE.md` global : argent, accès, secrets, personnes,
messages, suppressions, code sensible, décisions déjà prises (`templates/autonomy-grid.md`). Tout le reste se fait, se
fait relire, se prouve, et t'est raconté après.

L'autonomie se **gagne** ensuite, par type de question (`decisions.py`) :

- toi seul écris la liste des types de questions concernés, dans
  `~/.claude/agent-system/allowed-kinds.txt`, un par ligne (`mise-en-page`, `nom-de-fichier`...) : tout autre est refusé ;
- l'agent pose un QCM avec sa recommandation en premier, et note ta réponse ;
- après 20 réponses d'affilée identiques à sa recommandation, ce type de question ne t'est plus posé ; un seul
  désaccord remet le compteur à zéro ;
- ses choix faits seul sont jugés plus tard ; plus de 2 faux sur les 20 derniers, et il redemande, compteur à zéro ;
- 20 choix en attente de jugement, et il s'arrête aussi : sans contrôle, pas d'autonomie ;
- argent, accès, secrets, personnes, suppressions, messages, juridique : jamais, même après 1 000 bonnes réponses.

Sa limite : c'est l'agent qui note tes réponses. Rien n'empêche techniquement une note fausse, donc relis
`decisions.py report` chaque semaine et donne les verdicts toi-même.

**Le piège** : un agent qui lit un texte écrit par un inconnu (ticket, page web, message de client) peut recevoir des
ordres cachés dedans. Cet agent-là n'a que le droit de lire. Il écrit son avis ; une personne ou un script fixe agit.

## 4. Garder la mémoire sans saturer

Une tour de contrôle sature parce que sa mémoire est sa conversation. À chaque message, tout est relu. La règle :
**l'état vit dans des fichiers, la session est jetable.**

| Ce qui dure | Où |
|---|---|
| Règles permanentes | `CLAUDE.md` |
| Mission, sources et limites du domaine | sa fiche d'une page |
| Leçons datées | une note par leçon, avec un index court |
| Travail en cours et en attente | `board.py` |
| Ce qui a été fait | le journal, une ligne par session |
| Résultats longs | un fichier ; la session ne garde que le résumé |

En pratique : une session = un sujet. Vers 60 % de contexte, elle finit, écrit sa ligne de journal, et la suivante
repart de la fiche. Test simple : imagine que la session disparaît. Ce que tu perdrais devait
être écrit dans un fichier.

Chaque fait noté porte sa source, sa date et ce qui le rendrait faux. Un chiffre de plus de 7 jours se relit à la source.

## 5. L'amélioration : une boucle, pas une magie

Claude ne se réentraîne pas chez toi. Ce qui s'améliore, c'est ce qu'il lit et ce qui le bloque. La boucle :

1. **Noter** : un défaut trouvé en relecture, un test rouge, une correction de ta part. `errors.py add`, avec la cause et
   une « famille » (le type d'erreur).
2. **Encoder** la règle au plus dur possible : test ou hook qui échoue tout seul, sinon skill, sinon `CLAUDE.md`.
3. **Prouver** : `errors.py prove` lance le contrôle et n'enregistre la règle que s'il passe. Avant, casse le code exprès
   pour voir le contrôle échouer : un contrôle jamais vu rouge ne prouve rien.
4. **Rejouer** chaque semaine : `errors.py replay` relance tous les contrôles, `errors.py report` montre les règles sans
   preuve, périmées, et les familles qui reviennent.

**Comment savoir si ça s'améliore vraiment** : pas au nombre de règles, qui monte toujours. Regarde ces trois chiffres :

- les familles d'erreurs qui reviennent (doit baisser) : une récidive dit que la règle n'a pas tenu, on change la
  conception, on n'ajoute pas une phrase ;
- les questions qu'on te pose par semaine (doit baisser) **avec** les choix faux trouvés après coup (doit rester bas) ;
- les règles prouvées par une commande, sur le total (doit monter).

Et enlève : une règle que le modèle suivrait sans elle coûte à chaque message. Relecture à 30 jours, elle sert ou elle part.

## 6. Par où commencer

**Semaine 1, un seul agent.** Prends ton contrôle automatique le plus utile et donne-lui **une** action sans risque et
réversible à faire seul, une preuve à rendre, une limite par jour. Écris sa fiche. Colle la grille d'autonomie, sans son dernier
paragraphe.
**Semaine 2, la boucle.** Installe `errors.py` et `decisions.py`, crée `allowed-kinds.txt` avec deux ou trois types
sans risque, et ajoute le dernier paragraphe de la grille. Reprends tes dix dernières notes d'erreur : combien ont
un contrôle qui échoue tout seul ? Commence par celles qui sont revenues.
**Semaine 3, l'événement.** Remplace une tâche planifiée qui dit souvent « rien de neuf » par un `wake.py`. Ajoute
`watchdog.py`, une fois par jour : un robot en panne est silencieux, exactement comme un robot qui va bien. Son registre
est un fichier `jobs.json` (exemple en tête du script). Pour le planifier, demande à Claude d'adapter `wake.plist`.
**Semaine 4, le deuxième domaine.** Et là seulement `board.py`, qui ne sert à rien avec une seule session.

À arrêter : les tours de contrôle permanentes, l'agent sans décision à prendre, la même règle écrite à deux endroits, le
deuxième agent avant que le premier ait tenu deux semaines.

## 7. Installer

Dans Claude Code, ouvert dans le dossier du kit :

```
Lis GUIDE-V2.fr.md et agent-system/. Compare avec ma configuration actuelle, puis propose-moi point par point ce qui vaut
le coup, sans rien écraser. Après mon accord : copie agent-system/tools dans ~/.claude/agent-system/tools, les deux
nouveaux agents dans ~/.claude/agents, ajoute autonomy-grid.md et CLAUDE-agent-system.md à mon CLAUDE.md global, en
français, et autonomous-job-rules.md au CLAUDE.md du dossier de mes tâches planifiées. Lance les tests des outils. Ensuite, pose-moi en QCM les questions pour écrire la fiche de mon premier domaine.
```

| Fichier | Rôle |
|---|---|
| `agents/advisor.md`, `agents/contradictor.md` | conseiller et avocat du diable, lecture seule |
| `agent-system/templates/` | grille d'autonomie, fiche de domaine, règles des tâches sans humain, travail entre sessions |
| `agent-system/tools/decisions.py` | l'autonomie gagnée par type de question |
| `agent-system/tools/errors.py` | erreurs, règles, preuves |
| `agent-system/tools/board.py` | besoins entre sessions, un seul écrivain par zone |
| `agent-system/tools/wake.py`, `watchdog.py` | réveil sur événement, alerte sur silence |

Les outils demandent Python 3.9 et macOS ou Linux (sous Windows : WSL). `wake.py` demande aussi `gh` et `claude`
connectés ; une tâche planifiée ne voit pas toujours les mêmes programmes que ton terminal, donc lis son journal après le
premier passage. Il ne signale que les nouveaux tickets, pas les nouvelles réponses. Pour `--project`, donne un dossier
sans clés ni fichier `.env` : l'agent peut lire tout ce qu'il contient. Les seuils (20, 2, 30 jours) sont des
points de départ, en tête de chaque script.
