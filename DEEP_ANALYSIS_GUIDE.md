# TruthLens AI - Deep LLM Analysis Feature Guide

## 🎯 New Feature: AI vs Real vs Fake Analysis

This update adds comprehensive LLM-based analysis that displays three key metrics:

### Key Metrics
1. **AI Detection %** (Orange) - Percentage of AI-generated/synthetic content detected
2. **Real/Authentic %** (Green) - Percentage of genuine/authentic content
3. **Fake/Deepfake %** (Red) - Percentage of manipulated/deepfake content

These are displayed as:
- **Stacked Bar Chart** - Visual comparison across all three metrics
- **Percentage Cards** - Individual metric breakdown
- **Detailed Analysis** - LLM-powered reasoning

---

## 🚀 Installation & Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

Key packages added:
- `transformers` - Pretrained LLM models
- `torch` - Deep learning framework
- `sentencepiece` - Tokenization support

### 2. Start the Backend
```bash
python main.py
```

Expected output:
```
🚀 TruthLens AI starting up...
✅ Database connected
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. Start the Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## 📊 How It Works

### Analysis Pipeline

```
User Upload
    ↓
[Detection Endpoint] → Initial Result (Real/Fake + Confidence)
    ↓
[Deep Analysis Endpoint] (/analyze/deep)
    ├→ Zero-shot Classification (BART-MNLI)
    ├→ Sentiment Analysis (DistilBERT)
    └→ Pattern Analysis
    ↓
LLM Analysis Results
    ├→ AI Percentage (0-100%)
    ├→ Real Percentage (0-100%)
    ├→ Fake Percentage (0-100%)
    └→ Detailed Reasoning Text
    ↓
Results Page Display
    ├→ Bar Chart (Visual)
    ├→ Percentage Cards
    └→ Analysis Text
```

---

## 🔌 API Endpoints

### New: POST /analyze/deep

Performs comprehensive LLM-based analysis

**Request:**
```json
{
  "content": "Text to analyze or filename",
  "content_type": "text|image|audio|video",
  "initial_result": "Real|Fake",
  "initial_confidence": 85.5,
  "filename": "document.txt",
  "source": "manual"
}
```

**Response:**
```json
{
  "id": "60f7a8c1f4a9e2d8b3c5e1a0",
  "type": "text",
  "result": "Real",
  "confidence": 85.5,
  "reason": "Analysis indicates authentic human-written content",
  "ai_percentage": 15.5,
  "real_percentage": 85.5,
  "fake_percentage": 15.5,
  "analysis": "Strong authentic content detected (85% confidence). High likelihood of genuine human-created material.",
  "details": {
    "ai_markers": 15.5,
    "authenticity_score": 85.5,
    "deepfake_indicators": 15.5,
    "analysis_type": "llm_comprehensive"
  },
  "timestamp": 1699564800.123
}
```

---

## 📱 Frontend Features

### Result Page Improvements

#### 1. Deep Analysis Breakdown Card
Shows a stacked bar chart with all three metrics:
- AI Content percentage
- Real/Authentic percentage  
- Fake/Synthetic percentage

#### 2. Percentage Breakdown Cards
Three individual cards showing exact percentages:
```
┌─────────────┬─────────────┬─────────────┐
│    15.5%    │    85.5%    │    15.5%    │
│ AI Content  │    Real     │    Fake     │
├─────────────┴─────────────┴─────────────┤
│  AI Detection │ Authenticity │ Deepfake   │
└─────────────┬─────────────┬─────────────┘
```

#### 3. Analysis Text
Detailed LLM-powered explanation of the results:
- Identifies specific content markers
- Explains confidence levels
- Provides actionable insights

---

## 🧠 LLM Models Used

### 1. Facebook BART-Large-MNLI
- **Purpose**: Zero-shot classification
- **Use**: Classify content as AI-generated, human-written, or synthetic
- **Size**: ~400MB

### 2. DistilBERT Sentiment
- **Purpose**: Sentiment & authenticity analysis
- **Use**: Detect emotional consistency patterns
- **Size**: ~250MB

### 3. DistilGPT2 (Optional)
- **Purpose**: Analysis text generation
- **Use**: Generate detailed explanations
- **Size**: ~350MB

---

## ⚙️ Configuration

### Environment Variables
Create `.env` in backend folder:

```bash
# MongoDB (optional)
MONGODB_URL=mongodb://localhost:27017

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Model settings
USE_GPU=true  # Set to false if CUDA not available
```

### Model Settings
Edit `backend/models/llm_analyzer.py`:

```python
# Line 15: Change device
self.device = "cuda" if torch.cuda.is_available() else "cpu"

# Models can be swapped for lighter versions:
# facebook/distilbart-mnli-12-3 (faster, lower accuracy)
# microsoft/phi-2 (smaller alternative)
```

---

## 🧪 Testing

### Test with Text Analysis
```bash
curl -X POST http://localhost:8000/analyze/deep \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a sample text to analyze.",
    "content_type": "text",
    "initial_result": "Real",
    "initial_confidence": 75.0,
    "filename": "test.txt",
    "source": "api"
  }'
```

### Test via Frontend UI
1. Go to http://localhost:5173
2. Select "Text" tab
3. Paste sample text
4. Click "Analyze Text"
5. View results with AI%, Real%, Fake% breakdown

---

## ⚡ Performance Tips

### 1. GPU Acceleration (Recommended)
- NVIDIA GPU with CUDA support
- Reduces inference time from 5-10s to 1-2s
- Check: `python -c "import torch; print(torch.cuda.is_available())"`

### 2. Model Optimization
Replace large models with distilled versions:
```python
# Faster inference, acceptable accuracy
model="facebook/distilbart-mnli-12-3"
model="distilbert-base-uncased"
```

### 3. Caching
Results are cached automatically in database:
```python
# Get from database instead of re-analyzing
GET /history?title=analyzed_content
```

---

## 🔍 Understanding Results

### AI% Score Interpretation
```
0-25%:   Authentic content, minimal AI characteristics
25-50%:  Mixed content, some AI elements detected
50-75%:  Likely AI-generated with some authenticity
75-100%: Strong AI generation patterns
```

### Real% vs Fake%
```
Real% High + Fake% Low = Authentic content ✓
Real% Low + Fake% High = Deepfake/Synthetic content ✗
AI% High = Content has significant AI-generation markers
```

---

## 📌 Files Modified

### Backend
- `backend/main.py` - Added analysis router
- `backend/models/llm_analyzer.py` - NEW LLM module
- `backend/routers/analysis_router.py` - NEW analysis endpoint
- `backend/utils/schemas.py` - Extended response schema
- `backend/requirements.txt` - Added dependencies

### Frontend
- `frontend/src/pages/Result.jsx` - Added bar charts & analysis cards
- `frontend/src/pages/Upload.jsx` - Integrated deep analysis flow

---

## 🐛 Troubleshooting

### Issue: "CUDA out of memory"
**Solution**: 
```bash
# Use CPU instead
export CUDA_VISIBLE_DEVICES=""
python main.py
```

### Issue: "Model download timeout"
**Solution**: Pre-download models
```python
from transformers import AutoModel
AutoModel.from_pretrained("facebook/bart-large-mnli")
```

### Issue: "No bar charts showing"
**Solution**: Check browser console
1. Open DevTools (F12)
2. Check Network tab for `/analyze/deep` responses
3. Verify response includes `ai_percentage`, `real_percentage`, `fake_percentage`

---

## 📈 Next Steps

Potential enhancements:
1. Real-time percentage updates
2. Confidence intervals for each metric
3. Historical trend analysis
4. Custom model fine-tuning
5. Explainability heatmaps
6. Multi-language support

---

## 📞 Support

For issues or questions:
1. Check `/memories/repo/deep_analysis_feature.md` for technical details
2. Review backend logs: `backend/logs/`
3. Test API endpoints with curl/Postman

---

**Made with ❤️ for TruthLens AI**
