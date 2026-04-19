# TruthLens AI 🛡️

> **Unified Deepfake & Synthetic Content Detection Platform**  
> Hackathon-winning AI system that detects fake content across Images, Video, Audio, and Text — with full Explainable AI output.

---

## � New Feature: Deep LLM Analysis

**AI vs Real vs Fake Detection with Detailed Breakdown!**

Now with advanced LLM-based analysis showing:
- 📊 **AI Detection %** - How much AI-generated content is detected  
- ✅ **Real/Authentic %** - Percentage of genuine content
- ❌ **Fake/Deepfake %** - Percentage of synthetic/manipulated content
- 📈 **Visual Bar Charts** - Easy-to-understand metrics breakdown
- 💭 **Deep Analysis Text** - LLM-powered detailed reasoning

**See:** [DEEP_ANALYSIS_GUIDE.md](./DEEP_ANALYSIS_GUIDE.md) for complete feature documentation.

---

## �🏗️ Project Structure

```
truthlens-ai/
├── backend/                    # FastAPI Python backend
│   ├── main.py                 # App entry point + CORS + routing
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Environment config
│   ├── models/
│   │   ├── image_model.py      # EfficientNet-B0 deepfake detector
│   │   ├── video_model.py      # Frame extraction + temporal analysis
│   │   ├── audio_model.py      # Librosa mel-spectrogram + MFCC
│   │   ├── text_model.py       # Statistical + RoBERTa classifier
│   │   └── llm_analyzer.py     # 🆕 LLM deep analysis with percentages
│   ├── routers/
│   │   ├── image_router.py     # POST /detect/image
│   │   ├── video_router.py     # POST /detect/video
│   │   ├── audio_router.py     # POST /detect/audio
│   │   ├── text_router.py      # POST /detect/text
│   │   ├── 🆕 analysis_router.py    # POST /analyze/deep
│   │   └── history_router.py   # GET /history
│   └── utils/
│       ├── database.py         # MongoDB / in-memory store
│       └── schemas.py          # Pydantic response models
│
├── frontend/                   # React + Vite frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Home.jsx        # Landing page
│   │   │   ├── Upload.jsx      # Drag & drop upload (updated)
│   │   │   ├── Result.jsx      # 🆕 AI% Real% Fake% bar charts
│   │   │   └── Dashboard.jsx   # History + charts
│   │   ├── components/
│   │   │   └── Navbar.jsx
│   │   └── index.css           # Global design system
│   └── .env                    # VITE_API_URL
│
├── chrome-extension/           # Chrome Extension (MV3)
│   ├── manifest.json
│   ├── popup.html / popup.js   # Extension UI + logic
│   ├── background.js           # Service worker + context menus
│   ├── content.js              # Page content extractor
│   └── icons/                  # Extension icons
│
├── 🆕 DEEP_ANALYSIS_GUIDE.md   # Full feature documentation
└── test_llm_analyzer.py        # 🆕 Test script for LLM analyzer
```

---

## ⚡ Quick Start

### 1️⃣ Backend (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

# Install core dependencies
pip install fastapi uvicorn[standard] python-multipart pillow numpy python-dotenv motor aiofiles

# Install AI/ML packages
pip install librosa opencv-python-headless scikit-learn

# Optional: Heavy AI models (large downloads)
pip install torch torchvision transformers

# Start server
python -m uvicorn main:app --reload --port 8000
```

Or just double-click **`start_backend.bat`** on Windows.

✅ Backend runs at: **http://localhost:8000**  
📖 Swagger docs at: **http://localhost:8000/docs**

---

### 2️⃣ Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Or double-click **`start_frontend.bat`**

✅ Frontend runs at: **http://localhost:5173**

---

### 3️⃣ Chrome Extension

1. Open Chrome → `chrome://extensions/`
2. Enable **Developer Mode** (top-right toggle)
3. Click **"Load unpacked"**
4. Select the `chrome-extension/` folder
5. Pin the 🛡️ TruthLens icon to toolbar

---

## 🧠 AI Model Pipeline

| Content | Model | Method |
|---------|-------|--------|
| **Image** | EfficientNet-B0 | Noise analysis, edge coherence, GAN artifact detection |
| **Video** | Frame sampling + Image model | Temporal consistency across 20 sampled frames |
| **Audio** | Librosa CNN | Mel-spectrogram, MFCC, pitch regularity, zero-crossing rate |
| **Text**  | Statistical + RoBERTa | Burstiness, perplexity proxy, HuggingFace classifier |

### Response Format

```json
{
  "id": "abc123",
  "type": "image",
  "result": "Fake",
  "confidence": 92.4,
  "reason": "Deepfake indicators: irregular noise patterns, facial edge inconsistencies",
  "details": {
    "resolution": "1024x768",
    "scores": {
      "noise": 0.72,
      "edge_coherence": 0.68,
      "color_distribution": 0.45
    }
  },
  "timestamp": 1712912400.0
}
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/detect/image` | Analyze image for deepfake |
| `POST` | `/detect/video` | Analyze video frame-by-frame |
| `POST` | `/detect/audio` | Detect synthetic voice |
| `POST` | `/detect/text`  | Detect AI-generated text |
| `GET`  | `/history`       | Fetch detection history |
| `GET`  | `/health`        | Health check |

---

## 🎨 Frontend Pages

| Page | Route | Description |
|------|-------|-------------|
| Home | `/` | Platform intro, stats, features |
| Upload | `/upload` | Drag & drop for all media types |
| Result | `/result` | Verdict, confidence gauge, XAI reason |
| Dashboard | `/dashboard` | History table, charts, fake rate stats |

---

## 🗄️ Database

**MongoDB** (with in-memory fallback):
- Auto-detects MongoDB at `localhost:27017`
- Falls back to in-memory store if MongoDB is not running
- All detections stored with: `filename`, `type`, `result`, `confidence`, `reason`, `timestamp`

Install MongoDB: https://www.mongodb.com/try/download/community  
Or use MongoDB Atlas (free cloud): https://www.mongodb.com/cloud/atlas

---

## 🔧 Environment Variables

### Backend `.env`
```env
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=truthlens
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
MAX_FILE_SIZE_MB=100
MODEL_DEVICE=cpu
```

### Frontend `.env`
```env
VITE_API_URL=http://localhost:8000
```

---

## 🚀 Deployment

### Backend → Render / Railway

1. Push to GitHub
2. Connect to [Render](https://render.com) or [Railway](https://railway.app)
3. Set runtime: **Python 3.10**
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables in dashboard

### Frontend → Vercel / Netlify

```bash
# Build production bundle
npm run build

# Deploy to Vercel
npx vercel --prod

# Or Netlify
npx netlify deploy --prod --dir=dist
```

Set `VITE_API_URL` to your deployed backend URL in the platform env settings.

---

## 🏆 Hackathon Highlights

- ✅ **4 AI models** in one unified platform
- ✅ **Explainable AI** — every result has a plain-English reason
- ✅ **Chrome Extension** with right-click context menu
- ✅ **Real-time scanning** of social media pages
- ✅ **Temporal video analysis** across 20 sampled frames
- ✅ **Graceful degradation** — works without heavy GPU models
- ✅ **In-memory DB fallback** — runs without MongoDB installed
- ✅ **Dark cybersecurity UI** — hackathon-winning aesthetics
- ✅ **Interactive dashboard** with Recharts visualizations
- ✅ **Production-ready** FastAPI with proper error handling & schemas

---

## 📦 Optional Heavy Packages

These are optional but improve accuracy significantly:

```bash
# PyTorch (EfficientNet CNN)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# HuggingFace Transformers (RoBERTa text classifier)
pip install transformers
```

> ⚠️ These packages are large (1–2 GB). The system runs in **heuristic mode** without them.

---

## 🧑‍💻 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10, FastAPI, Uvicorn |
| AI/ML | EfficientNet, Librosa, OpenCV, Transformers |
| Frontend | React 18, Vite, Recharts, Framer Motion |
| Database | MongoDB (Motor async) |
| Extension | Chrome MV3, vanilla JS |
| Deployment | Render + Vercel |

---

## 🧪 Testing the API

```bash
# Test image endpoint
curl -X POST http://localhost:8000/detect/image \
  -F "file=@your_image.jpg"

# Test text endpoint
curl -X POST http://localhost:8000/detect/text \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a sample text to analyze for AI generation patterns."}'

# Get history
curl http://localhost:8000/history
```

---

*Built with ❤️ for hackathon excellence — TruthLens AI*
