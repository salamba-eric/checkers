# 🏁 Checkers with Minimax AI

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg?logo=python)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.x-black.svg?logo=flask)](https://flask.palletsprojects.com/)
[![Frontend](https://img.shields.io/badge/Frontend-HTML%2C%20CSS%2C%20JS-orange.svg)](#-features)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Play checkers in your browser against an **AI powered by Minimax with Alpha–Beta pruning...Does not require internet connection**.  
This project demonstrates **frontend + backend integration**, **game AI**, and **API design**.  

---

## ✨ Features
- 🎮 Play as **Red** vs. the AI (**Black**).
- 🔄 Undo last move.
- 🧠 Adjustable AI depth (increase difficulty).
- 🟢 Visual indicators for valid moves.
- 🌐 Full stack integration: **HTML/CSS/JS frontend** + **Flask backend**.
- ⚡ Efficient **bitboard game engine** in Python.

---

## 🛠️ Tech Stack
| Layer       | Tools / Languages |
|-------------|-------------------|
| **Frontend** | HTML, CSS, JavaScript (Fetch API, DOM manipulation) |
| **Backend**  | Python, Flask |
| **AI**       | Minimax with Alpha–Beta pruning |
| **Game Logic** | Custom Checkers engine using Bitboards |

---

## 🧠 AI Details
- Board represented with **bitboards** (efficient 64-bit representation).  
- **Minimax algorithm** with **alpha–beta pruning** explores possible moves.  
- **Evaluation Function** (see below) guides decision-making.  

---

## 📊 Evaluation Function (Heuristic)
The AI uses a weighted heuristic to score positions:
score = (whitePieces + kingValue * whiteKings + 0.1 * whiteMobility) - 
  (blackPieces + kingValue * blackKings + 0.1 * blackMobility)

- **Piece count** → each piece adds to the score.  
- **Kings** → worth more (default: 3× a normal piece).  
- **Mobility** → number of legal moves available, weighted lightly (0.1×).  

👉 The AI tries to maximize this score when playing as White (the maximizing player) and minimize it when playing as Black.  
This balance lets the AI not only capture but also **position for future mobility**.  

---

## 📸 Demo
![Game Screenshot](preview.png)  


## 📦 Installation & Requirements

### Requirements
- 🐍 **Python 3.8+**
- 🌐 Modern browser (Chrome, Firefox, Edge, etc.)

### Setup
```bash
# Clone the repository
git clone https://github.com/salamba-eric/checkers-ai.git
cd checkers-ai

# Install dependencies
pip install flask

# Run the Flask backend
python app.py
