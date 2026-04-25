# PACMAN-GAME
A fully dynamic and intelligent Pac-Man-style game built using **Python** and **Pygame**, featuring **random maze generation**, **AI-powered ghosts**, and **power-based gameplay mechanics**.

This project combines **game development + pathfinding algorithms (A*, BFS) + AI behavior design** into a single interactive experience.

---

## 🚀 Features

### 🧩 Random Maze Generation

* Every run creates a **new unique maze**
* Generated using a **Depth-First Search (DFS) algorithm**
* Ensures:

  * Playable paths
  * Balanced complexity
  * Strategic placement of items

---

### 👾 Intelligent Ghost AI

Each ghost uses a **different algorithm and behavior**:

| Ghost Type | Algorithm     | Behavior                    |
| ---------- | ------------- | --------------------------- |
| 🔴 Red     | A*            | Aggressive chaser           |
| 🔵 Cyan    | BFS           | Shortest path follower      |
| 💗 Pink    | Predictive AI | Predicts Pac-Man’s movement |

Additional behaviors:

* **Scatter Mode** → Ghosts temporarily retreat to corners
* **Power Mode Reaction** → Ghosts run away when Pac-Man is powered up
* **Dynamic Path Recalculation**

---

### ⚡ Power Pellet System

* Eating a power pellet:

  * Activates **Power Mode**
  * Pac-Man can **eat ghosts**
  * Ghosts **reverse direction immediately**
* Duration-based system (~7 seconds)

---

### 🧠 Advanced Game Mechanics

* Real-time **collision detection**
* **Score system**
* **Lives system**
* **Win condition** (clear all dots)
* **Game over handling**
* Temporary **invincibility after hit**

---

### 🎨 Visual Elements

* Smooth rendering using Pygame
* Animated:

  * Pac-Man mouth
  * Power pellets (pulsing effect)
* Clean color-coded UI:

  * Maze walls
  * Ghosts
  * Collectibles

---

## 🕹️ Controls

| Key          | Action                           |
| ------------ | -------------------------------- |
| ⬆️⬇️⬅️➡️     | Move Pac-Man                     |
| R            | Restart game with new maze       |
| N            | Start next level (after winning) |
| Close Window | Exit game                        |

---

## 🏗️ Tech Stack

* **Language:** Python
* **Library:** Pygame
* **Algorithms Used:**

  * Depth-First Search (Maze Generation)
  * A* Pathfinding
  * Breadth-First Search (BFS)
  * Heuristic (Manhattan Distance)

---

## 📂 Project Structure

```
📁 random-pacman
 ├── ai_pacman_project.py        # Complete game logic
 ├── README.md      # Project documentation
```

---

## 🧪 How to Run

### 1️⃣ Install Dependencies

```bash
pip install pygame
```

### 2️⃣ Run the Game

```bash
python ai_pacman_project.py
```

---

## 🎯 Gameplay Objective

* Eat all **dots** to win
* Use **power pellets** strategically
* Avoid ghosts unless in **power mode**
* Survive with limited lives

---

## 💡 Key Concepts Demonstrated

This project is not just a game — it's a **strong technical showcase** of:

* AI behavior modeling
* Real-time decision making
* Graph traversal algorithms
* Game loop design
* State management
* Procedural content generation

---

## 🔥 Future Enhancements

* Multiple difficulty levels
* Sound effects & background music
* Better ghost personalities (like original Pac-Man)
* Leaderboard / high score system
* Multiplayer mode
* Web version using Pyodide or WebAssembly

---

## 🧑‍💻 Author

**Simran Kaur**

---

## ⭐ Why This Project Stands Out

Unlike basic Pac-Man clones, this project includes:

* Fully **randomized levels**
* **Multiple AI strategies working simultaneously**
* **Adaptive gameplay mechanics**
* Clean and extensible architecture

Perfect for:

* Portfolio projects
* AI/ML + Game Dev demonstration
* Hackathons

---

## 📜 License

This project is open-source and free to use for learning and development purposes.

---

## 🙌 Acknowledgment

Inspired by the classic Pac-Man game, enhanced with modern AI and procedural generation techniques.

---

Enjoy the game and feel free to extend it 🚀
