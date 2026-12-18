# Solveur intelligent de jeux de logique — Intelligent Puzzle Solver

## 1. Présentation du projet

**Intelligent Puzzle Solver** est une application interactive développée avec Python et Streamlit. Elle permet de résoudre quatre types de jeux de logique à l'aide d'algorithmes d'intelligence artificielle et de recherche.

Le projet a pour objectif de comparer différentes stratégies de résolution en étudiant leur efficacité, leur temps d'exécution et leur consommation énergétique.

L'application propose quatre jeux :
- **Taquin 8 (8 Puzzle)** : résolution d'un puzzle numérique sur une grille 3×3.
- **Taquin 15 (15 Puzzle)** : résolution d'un puzzle numérique sur une grille 4×4.
- **Sudoku 9×9** : résolution automatique de grilles de Sudoku.
- **Labyrinthe dynamique** : recherche d'un chemin et gestion des obstacles dynamiques.

Le projet intègre également une analyse de la performance et de la consommation énergétique dans une perspective de **Green AI**.

---

## 2. Objectifs du projet

Les principaux objectifs sont :

- Implémenter des algorithmes de recherche pour résoudre des problèmes d'espace d'états.
- Comparer la recherche non informée et la recherche informée.
- Étudier l'influence des heuristiques sur les performances de A*.
- Mesurer le temps d'exécution et les ressources utilisées.
- Estimer la consommation énergétique et les émissions de CO₂.
- Analyser le compromis entre performance et impact environnemental.

---

## 3. Algorithmes utilisés

### 3.1. Recherche non informée

**BFS (Breadth-First Search)**

BFS explore les états niveau par niveau à l'aide d'une file FIFO.

Il garantit une solution optimale lorsque toutes les actions ont le même coût, mais peut nécessiter beaucoup de mémoire.

### 3.2. Recherche informée

**A* (A-Star)**

A* utilise une fonction d'évaluation :

\[
f(n)=g(n)+h(n)
\]

- \(g(n)\) : coût du chemin depuis l'état initial.
- \(h(n)\) : estimation du coût restant jusqu'à l'objectif.

Deux heuristiques sont utilisées :

- **Distance de Manhattan** : calcule la somme des distances horizontales et verticales.
- **Distance Euclidienne** : calcule la distance géométrique entre une position et sa destination.

Ces deux heuristiques permettent de comparer leur influence sur le comportement de A*.

### 3.3. Résolution du Sudoku

**Backtracking**

Le Backtracking construit progressivement une solution en essayant les valeurs possibles.

Lorsqu'une valeur entraîne une contradiction, l'algorithme revient en arrière et essaie une autre possibilité.

---

## 4. Jeux implémentés

| Jeu | Algorithmes utilisés |
|---|---|
| Taquin 8 | BFS et A* |
| Taquin 15 | BFS et A* |
| Sudoku 9×9 | Backtracking |
| Labyrinthe dynamique | BFS et A* |

Pour les jeux utilisant A*, l'utilisateur peut sélectionner l'heuristique de Manhattan ou Euclidienne.

Le labyrinthe comprend également la génération automatique, la recherche de chemins et la gestion des obstacles dynamiques.

---

## 5. Évaluation des performances

Le projet intègre un module de comparaison des algorithmes.

Les indicateurs étudiés sont :

| Indicateur | Description |
|---|---|
| Temps d'exécution | Durée nécessaire pour résoudre le problème |
| Nœuds explorés | Nombre d'états examinés |
| Nœuds générés | Nombre d'états produits |
| Mémoire utilisée | Mémoire maximale utilisée pendant le calcul |
| Utilisation du CPU | Activité du processeur pendant l'exécution |
| Consommation énergétique | Énergie estimée en mWh |
| Émissions de CO₂ | Émissions estimées en mg |

Les expériences utilisent des configurations initiales reproductibles afin de faciliter la comparaison des algorithmes.

---

## 6. Analyse énergétique et Green AI

Le projet utilise **CodeCarbon** pour estimer la consommation énergétique des calculs et les émissions de CO₂ associées.

La configuration utilise le code pays **MAR (Maroc)** pour prendre en compte les données du réseau électrique marocain dans l'estimation des émissions.

L'objectif est d'étudier la relation entre :

- Le temps de calcul.
- Le nombre de nœuds explorés.
- Les ressources informatiques utilisées.
- La consommation énergétique estimée.
- Les émissions de CO₂ estimées.

**Remarque :** les valeurs fournies par CodeCarbon sont des estimations logicielles basées sur des modèles matériels et des données énergétiques régionales. Elles ne représentent pas une mesure électrique directe avec un wattmètre.

Les résultats peuvent varier selon le matériel, la charge du système et les conditions d'exécution.

---

## 7. Architecture du projet

```text
Intelligent_Puzzle_Solver/
│
├── app.py
├── requirements.txt
├── README.md
│
├── algorithms/
│   ├── __init__.py
│   ├── base.py
│   ├── bfs.py
│   ├── astar.py
│   └── heuristics.py
│
├── games/
│   ├── __init__.py
│   ├── puzzle.py
│   ├── sudoku.py
│   └── maze.py
│
├── evaluation/
│   ├── __init__.py
│   ├── metrics.py
│   ├── energy.py
│   └── benchmark.py
│
├── ui/
│   ├── __init__.py
│   ├── styles.py
│   └── components.py
│
├── utils/
│   ├── __init__.py
│   ├── validation.py
│   └── helpers.py
│
└── tests/
    ├── __init__.py
    ├── test_algorithms.py
    ├── test_puzzle.py
    ├── test_sudoku.py
    ├── test_maze.py
    └── test_evaluation.py
```

### Rôle des principaux modules

- **algorithms/** : contient les algorithmes BFS, A* et les heuristiques.
- **games/** : contient les règles et les mécanismes de résolution des quatre jeux.
- **evaluation/** : contient les outils de mesure des performances et de la consommation énergétique.
- **ui/** : contient les composants visuels et les styles de l'application.
- **utils/** : contient les fonctions de validation et de traitement des entrées.
- **tests/** : contient les tests automatisés du projet.
- **app.py** : constitue le point d'entrée de l'application Streamlit.

---

## 8. Installation et exécution

### Prérequis

- Python 3
- pip
- Git

### 8.1. Récupération du projet

```bash
git clone https://github.com/hibat24/Intelligent_Puzzle_Solver.git
```

Accéder au dossier :

```bash
cd Intelligent_Puzzle_Solver
```

### 8.2. Création de l'environnement virtuel

```powershell
python -m venv .venv
```

Activer l'environnement sous Windows :

```powershell
.\.venv\Scripts\Activate.ps1
```

### 8.3. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 8.4. Exécution des tests

```bash
python -m pytest -v
```

### 8.5. Lancement de l'application

```bash
python -m streamlit run app.py
```

L'application sera accessible depuis le navigateur à l'adresse :

```text
http://localhost:8501
```

---

## 9. Tests et validation

Le projet dispose d'une suite de tests automatisés avec **Pytest**.

Les tests couvrent :

- Le fonctionnement de BFS et A*.
- Les heuristiques de Manhattan et Euclidienne.
- La validation et la résolution des Taquins 8 et 15.
- La validation et la résolution du Sudoku.
- La génération et la résolution des labyrinthes.
- La gestion des obstacles dynamiques.
- Les mesures énergétiques et les fonctionnalités de Streamlit.

Pour exécuter tous les tests :

```bash
python -m pytest -v
```

---

## 10. Conclusion

Intelligent Puzzle Solver est un projet d'intelligence artificielle qui met en pratique les algorithmes de recherche et de résolution de problèmes à travers quatre jeux de logique.

Au-delà de la résolution des problèmes, il permet d'étudier les performances des algorithmes et leur impact énergétique.

Cette approche associe l'intelligence artificielle à une réflexion sur l'efficacité des calculs et la durabilité numérique, dans le cadre du **Green AI**.