# 📰 News Aggregator — Executive Macro Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](https://python.org)
[![FastAPI: 0.111+](https://img.shields.io/badge/FastAPI-0.111+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React: 18.3+](https://img.shields.io/badge/React-18.3+-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![Vite: 6.0+](https://img.shields.io/badge/Vite-6.0+-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev)
[![Redis: Active](https://img.shields.io/badge/Redis-Active-red.svg?logo=redis&logoColor=white)](https://redis.io)

**News Aggregator** is a production-ready, full-stack executive news aggregator and intelligence digest designed specifically for institutional analysts and macroeconomic researchers. It continuously monitors, ingests, and analyzes high-fidelity global reporting across **Geopolitics**, **Geoeconomics**, and **Markets**.

---

## 🏛 Architecture & Tech Stack

```
 ┌─────────────────────────────────────────────────────────┐
 │                VITE + REACT + TYPESCRIPT                │
 │       Minimalist Navy & White Executive Interface       │
 └─────────────┬─────────────────────────────▲─────────────┘
               │ HTTP REST                   │ WebSockets (Real-time updates)
 ┌─────────────▼─────────────────────────────┴─────────────┐
 │                     FASTAPI BACKEND                     │
 │   Asynchronous Uvicorn Server & RESTful Intelligence    │
 └─────────────┬──────────────┬──────────────▲─────────────┘
               │ async db     │ pub/sub      │ RSS & NLP
 ┌─────────────▼─────────────┐┌▼─────────────┐┌────────────┴─────────────┐
 │    SQLITE (aiosqlite)     ││    REDIS     ││   INGESTION & NLP ENGINE  │
 │   SQLAlchemy 2.0 Models   ││   PUB/SUB    ││  TextBlob NLP & Entities  │
 └───────────────────────────┘└──────────────┘└───────────────────────────┘
```

### 🔹 Backend Core (`/backend`)
* **Framework**: Python 3.12 + FastAPI + Uvicorn (Asynchronous ASGI).
* **Database Engine**: Asynchronous SQLite (`aiosqlite`) coupled with modern SQLAlchemy 2.0 ORM models.
* **Real-time Pipeline**: Integrated Redis Pub/Sub message broker to broadcast live news updates instantaneously to active clients.
* **WebSocket Server**: Full-duplex WebSocket connections for streaming real-time news alerts and live-calculated global risk levels.
* **Global RSS Ingestion**: Live automated scrapers pulling real-time structured XML feeds from top-tier publications (**New York Times**, **Wall Street Journal**, **Bloomberg**, **The Economist**, **TechCrunch**, **BBC World**, and **Al Jazeera**).
* **NLP Intelligence Layer**: Automated `TextBlob` sentiment polarity scoring (-1.0 to +1.0), dynamic strategic impact classification (*High*, *Medium*, *Low*), and entity extraction (#FederalReserve, #Semiconductors, #SupplyChain, #Gold, #Oil).
* **"Why It Matters" Intelligence Briefs**: Generates structured macroeconomic risk commentary under every breaking story to evaluate immediate asset exposure.

### 🔹 Frontend UI (`/frontend`)
* **Framework**: Vite + React 18 + TypeScript + Vanilla CSS.
* **Real-time Stream**: Persistent WebSocket client subscribing to live broadcast channels with automatic exponential-backoff reconnection and visual flash notifications for breaking news.
* **Executive Aesthetics**: Elegant, distraction-free Monochromatic White (`#ffffff`) and Deep Navy (`#0f172a`) editorial layout inspired by premium newsletters like Axios and Morning Brew.
* **Dual View Mode**: Instantly toggle between the sequential **Executive Newsletter Digest** and the fully interactive **Intelligence Card Grid**.
* **Live Macro Gauges**: Real-time progress bars calculating current Geopolitical Risk percentages and Global Market Mood scores.
* **Advanced Filter Console**: Filter intelligence items by editorial pillar, keyword search, NLP sentiment, impact rating, or bookmark status.

---

## 🚀 Quickstart Guide

Follow these steps to get the full-stack intelligence platform running on your local machine in under 3 minutes.

### 📋 Prerequisites
Make sure you have Redis installed and running on your local machine:
```bash
# On macOS (via Homebrew)
brew install redis
brew services start redis

# On Linux (Ubuntu/Debian)
sudo apt-get install redis-server
sudo systemctl start redis-server
```

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-org/news-aggregator.git
cd news-aggregator
```

### 2️⃣ Start the FastAPI Backend
The project comes with a pre-configured Python virtual environment. You can activate it and launch the backend server:

```bash
# Activate virtual environment
source .venv/bin/activate

# Start the asynchronous Uvicorn server on port 8000
python backend/app/main.py
```
> **Note**: On startup, the backend will automatically verify your database schema and execute a live RSS feed sweep to ingest current breaking news. The interactive API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 3️⃣ Start the Vite Frontend Server
Open a new terminal session, navigate to the frontend directory, install any missing Node packages, and spin up the development client:

```bash
cd frontend
npm install
npm run dev
```
> **Note**: The client application will instantly compile and launch at [http://localhost:5173](http://localhost:5173).

---

## 📡 REST & WebSocket API Reference

The FastAPI backend exposes clean, documented endpoints for headless integrations:

### REST Endpoints
| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/api/news` | `GET` | Fetch intelligence items with query filters (`category`, `search`, `sentiment`, `impact_level`). |
| `/api/news/{id}` | `GET` | Retrieve detailed article analysis and increment unique view count. |
| `/api/news/{id}/bookmark` | `POST` | Toggle bookmarked status for personal curation. |
| `/api/news/refresh` | `POST` | Force an immediate live RSS feed scrape across all configured publications. |
| `/api/analytics/stats` | `GET` | Return real-time aggregated metrics (Risk Index, Market Mood, category counts). |

### WebSocket Endpoint
| Endpoint | Description |
| :--- | :--- |
| `/ws` | Establishes a persistent, full-duplex connection to stream real-time updates when new articles are crawled and analyzed. |

---

## 🛠 Project Structure

```
news-aggregator/
├── backend/
│   ├── app/
│   │   ├── config.py         # Application settings & environment vars
│   │   ├── database.py       # Asynchronous SQLite engine & session pools
│   │   ├── models.py         # SQLAlchemy 2.0 ORM tables (Article)
│   │   ├── schemas.py        # Pydantic validation schemas
│   │   ├── main.py           # FastAPI application, lifespan event handlers & WS router
│   │   ├── routers/          # Modular API endpoint routers (news, analytics)
│   │   └── services/
│   │       └── scraper.py    # Live RSS feed scrapers, Redis publisher & NLP sentiment engine
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/       # Modular React TSX UI components
│   │   ├── types.ts          # Shared TypeScript interfaces
│   │   ├── App.tsx           # Main application dashboard, WS streaming & state controller
│   │   ├── index.css         # Monochromatic design system & CSS tokens
│   │   └── App.css           # Minimalist editorial layout styles
│   ├── package.json          # Node dependencies & Vite build scripts
│   └── tsconfig.json         # TypeScript configuration
├── .gitignore                # Open-source environment exclusion rules
├── LICENSE                   # MIT License
└── README.md                 # Project documentation
```

---

## 🤝 Contributing

We welcome contributions from macroeconomic researchers, NLP engineers, and full-stack developers! 

1. Fork the project repository.
2. Create your feature branch (`git checkout -b feature/StrategicIndicator`).
3. Commit your changes (`git commit -m 'Add new sovereign debt risk metric'`).
4. Push to the branch (`git push origin feature/StrategicIndicator`).
5. Open a Pull Request.

---

## 📄 License

This project is licensed under the terms of the **MIT License**. See the [LICENSE](LICENSE) file for complete details.
