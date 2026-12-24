# Quoridor -- Classical Artificial Intelligence Project

A two-player implementation of **Quoridor** with a graphical interface
and AI opponents of different difficulty levels. The project was
developed for the **CSE472s -- Classical Artificial Intelligence**
course at Ain Shams University, Fall 2026.

## Team Members

  Name                                 ID
  ----------------------------- ---------
  Hassan Kamel Hassan Mohamed     2200786
  Mohamed Gamal Ameen Abdo        2200505
  Ahmad MHD Bassem                2101856
  Kiroloes Reda Wassef            2200270
  Aly Tamer Adel                  2200579

## Project Overview

Quoridor is a strategy board game played on a 9×9 grid. Each player
controls a pawn and tries to reach the opposite side of the board.
Players can move their pawns or place walls to make the opponent's route
longer.

The project combines:

-   Quoridor board and game-state management.
-   Legal pawn movement and wall-placement validation.
-   Path checking to ensure that both players retain a route to their
    goal.
-   A graphical game interface.
-   Human-versus-Human and Human-versus-Computer play.
-   AI agents with Easy, Medium, and Hard difficulty levels.
-   Experiments for evaluating agent strength and search performance.

## Game Rules

-   The board contains 9 rows and 9 columns.
-   Two players start on opposite sides of the board.
-   A player wins by reaching the opponent's starting row.
-   A pawn normally moves one square in an orthogonal direction.
-   When the opponent is adjacent, a player may jump over them when the
    square beyond is available. If a straight jump is blocked, a legal
    diagonal move around the opponent may be possible.
-   Players may place walls to block routes, subject to the game's
    placement rules.
-   Walls may not overlap or cross.
-   A wall placement is rejected if it blocks every route to the goal
    for either player.

## AI Difficulty Levels

The game provides three AI difficulty levels:

-   **Easy:** A basic opponent using a simple legal-move strategy, such
    as random or greedy selection.
-   **Medium:** A search-based opponent intended to use Minimax,
    alpha-beta pruning, and iterative deepening under a time limit.
-   **Hard:** A stronger Minimax-based opponent using a heuristic
    evaluation function.

The exact implementation of each level is defined by the project source
code.

## Requirements

-   Python 3.10 or later is recommended.
-   Pygame-compatible package.
-   Matplotlib (required for experiment charts).

The project was tested in the following environment:

-   Python 3.14
-   `pygame-ce` 2.5.9
-   Matplotlib 3.7 or later

## Installation

### 1. Clone or download the repository

``` bash
git clone <GITHUB_REPOSITORY_URL>
cd quoridor
```

If you already downloaded the project ZIP, extract it and open a
terminal in the extracted project directory.

### 2. Create a virtual environment (recommended)

``` bash
python -m venv .venv
```

Activate it on Windows PowerShell:

``` powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

For Python versions where a compatible Pygame wheel is available,
install the project requirements:

``` bash
pip install -r requirements.txt
```

If the standard `pygame` package cannot be installed in your Python
environment, the project was also tested with `pygame-ce`. Install it
using:

``` bash
pip install pygame-ce matplotlib
```

The source code can continue to use:

``` python
import pygame
```

## Run the Game

From the project root directory, run:

``` bash
python main.py
```

Use the graphical interface to select a game mode and play.

## Running Experiments

The experiment runner supports the following experiment groups:

  -----------------------------------------------------------------------
  Experiment                          Purpose
  ----------------------------------- -----------------------------------
  `winrates`                          Compares Easy vs Medium, Easy vs
                                      Hard, and Medium vs Hard.

  `strength`                          Tests Hard against Random and
                                      Greedy opponents.

  `pruning`                           Compares Minimax and alpha-beta
                                      search node counts.

  `depth`                             Measures the search depth reached
                                      under a time limit.

  `weights`                           Demonstrates how changing
                                      evaluation weights can affect the
                                      selected action.

  `all`                               Runs all experiment groups.
  -----------------------------------------------------------------------

### Example commands

Run 50 games for each pairwise matchup:

``` bash
python experiments.py winrates --games 50 --workers 4
```

Test Hard against Random and Greedy:

``` bash
python experiments.py strength --games 50 --workers 4
```

Compare search nodes over 20 positions at depth 3:

``` bash
python experiments.py pruning --positions 20 --depth 3
```

Measure search depth with a 2-second time limit:

``` bash
python experiments.py depth --positions 20 --time 2
```

Compare evaluation-function weights:

``` bash
python experiments.py weights --depth 3
```

Display available options:

``` bash
python experiments.py --help
```

**Note:** Experiments may take time, especially when running many games
with search-based agents. Charts are saved as PNG files when Matplotlib
is installed. Keep the terminal open until the experiment finishes.

## Experimental Results

The following results were recorded during the project experiments.

### Pairwise Win Rates

  Match              Agent A Wins   Agent B Wins   Draws
  ---------------- -------------- -------------- -------
  Easy vs Medium                0             50       0
  Easy vs Hard                  0             50       0
  Medium vs Hard               20             28       2

### Hard Agent Strength

  Match              Hard Wins   Opponent Wins   Draws   Hard Win Rate
  ---------------- ----------- --------------- ------- ---------------
  Hard vs Random            50               0       0            100%
  Hard vs Greedy            50               0       0            100%

### Alpha-Beta Pruning

Measured over 20 positions at depth 3:

  Search Method     Average Nodes per Move   Average Seconds
  --------------- ------------------------ -----------------
  Minimax                            3,209              2.26
  Alpha-beta                           341              0.36

The experiment reported **89.4% fewer nodes** with alpha-beta pruning.

### Search Depth

With a 2-second per-move time limit over 20 positions:

-   Average depth: **3.40**
-   Minimum depth: **3**
-   Maximum depth: **4**
-   Average nodes: **1,417**

### Evaluation Weights

The captured weight experiment used the default weights:

-   Path: `10`
-   Walls: `2`
-   Mobility: `0.5`

Changing the walls weight from `2` to `0` changed the selected action in
two of the three tested positions.

These values describe the recorded experiment runs and are not
guarantees of performance on every position or machine.

## Project Structure

The main project entry points and responsibilities are:

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `main.py`                           Starts the game application.

  `experiments.py`                    Runs AI evaluation experiments and
                                      generates charts.

  `requirements.txt`                  Lists Python dependencies.
  -----------------------------------------------------------------------

Other source files contain the game logic, graphical interface, AI
implementation, and tests. Refer to the source code for the exact module
and class structure.

## Generated Experiment Charts

Depending on the experiment, the program may generate chart files such
as:

-   `winrates.png`
-   `strength.png`
-   `pruning.png`

Other experiment output may be printed in the terminal. Keep the
generated charts with the report when preparing the project submission.

## Demo Video

**Demo video:** \[INSERT DEMO VIDEO LINK\]

The demonstration should show:

1.  The game interface and board.
2.  Human vs Human gameplay.
3.  Human vs Computer gameplay with Easy.
4.  Human vs Computer gameplay with Medium.
5.  Human vs Computer gameplay with Hard.
6.  A brief explanation of the AI and experimental evaluation.

## Repository

**GitHub repository:** \[INSERT GITHUB REPOSITORY URL\]

## Course Information

-   **University:** Ain Shams University
-   **Course:** CSE472s -- Classical Artificial Intelligence
-   **Term:** Fall 2026
-   **Project:** Quoridor AI Game

## Notes

-   Replace the repository and demo-video placeholders before
    submission.
-   Confirm the dependency versions in `requirements.txt` against the
    environment used for the final demonstration.
-   Include the generated experiment charts and the final project report
    in the submission materials if required by the course instructions.
