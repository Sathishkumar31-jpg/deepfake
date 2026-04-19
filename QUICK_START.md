# 🎯 TruthLens AI - Deep Analysis Feature Quick Start

## What You Got

Your TruthLens AI now has **LLM-powered deep analysis** showing:

### 📊 Three Key Metrics
```
┌────────────────────────────────────────┐
│  AI Detection %    │  Real %   │ Fake %│
│  (Orange)          │  (Green)  │(Red)  │
│  ─────────────────────────────────────  │
│  ▓▓▓▓▓░░░░░░░░░░░░│▓▓▓▓▓▓▓░░░│▓░░░░  │
│  15.5%             │  85.5%    │15.5%  │
└────────────────────────────────────────┘
```

---

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Start Services

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Step 3: Open Browser
```
http://localhost:5173
```

---

## 📝 How to Use

1. **Select Type**: Text / Image / Audio / Video
2. **Upload/Paste**: Drop file or paste text
3. **Click Analyze**: Wait for results (10-30 seconds)
4. **View Metrics**: See:
   - Bar chart with AI% vs Real% vs Fake%
   - Individual percentage cards
   - Detailed LLM analysis text

---

## 📊 Results Display

```
═══════════════════════════════════════════════════════════

           VERDICT CARD              CONFIDENCE GAUGE
         ┌──────────────────┐       ┌─────────────────┐
         │   ✓ AUTHENTIC   │       │  85%   ↗️        │
         │  Real Detected   │       │  ━━━━━━━━━━━━   │
         │ text.txt · TEXT  │       │  model conf.    │
         └──────────────────┘       └─────────────────┘

═══════════════════════════════════════════════════════════

        DEEP ANALYSIS BREAKDOWN

  ┌─────────────────────────────────────────┐
  │  [Bar Chart: AI(■) Real(■) Fake(■)]    │
  │                                         │
  │  15.5%        |        85.5%  |  15.5% │
  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    │
  └─────────────────────────────────────────┘
  
  ┌─────────────────────────────────────────┐
  │ AI Percentage  Real/Authentic   Fake    │
  │   15.5%           85.5%        15.5%    │
  │                                         │
  │  AI Content | Authenticity | Deepfake  │
  └─────────────────────────────────────────┘

═══════════════════════════════════════════════════════════

     ANALYSIS & REASONING

  Strong authentic content detected (85% confidence).
  High likelihood of genuine human-created material.
  
  [Progress Bar: ████████░░]
  0%           85% confidence        100%

═══════════════════════════════════════════════════════════
```

---

## 🧠 What It Analyzes

### Text
- Linguistic patterns
- Perplexity analysis  
- Sentiment consistency
- Burstiness metrics

### Image  
- Compression artifacts
- EXIF metadata
- Pixel patterns
- Deepfake indicators

### Audio
- Mel-frequency cepstral coefficients (MFCC)
- Pitch consistency
- Spectral entropy
- Speech synthesis markers

### Video
- Facial anomalies
- Frame consistency
- Temporal artifacts
- Optical flow patterns

---

## 🔌 API Endpoint

**POST /analyze/deep**

```bash
curl -X POST http://localhost:8000/analyze/deep \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Text to analyze",
    "content_type": "text",
    "initial_result": "Real",
    "initial_confidence": 75.0,
    "filename": "analysis.txt",
    "source": "manual"
  }'
```

**Response:**
```json
{
  "type": "text",
  "result": "Real",
  "confidence": 85.5,
  "ai_percentage": 15.5,
  "real_percentage": 85.5,
  "fake_percentage": 15.5,
  "analysis": "Strong authentic content detected..."
}
```

---

## 📈 Interpreting Results

### AI% Score
```
0-25%    ✅ Authentic         Minimal AI markers
25-50%   ⚠️  Mixed               Some AI elements  
50-75%   ⚠️  Suspicious        Likely AI-generated
75-100%  ❌ AI-Generated       Strong AI patterns
```

### Real% vs Fake%
```
High Real + Low Fake    ✅ Authentic
Low Real + High Fake    ❌ Deepfake/Synthetic
High AI%                ⚠️  AI content detected
```

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| `DEEP_ANALYSIS_GUIDE.md` | Complete technical guide |
| `IMPLEMENTATION_SUMMARY.md` | Features & architecture |
| `README.md` | Project overview |
| `test_llm_analyzer.py` | Test suite |

---

## ⚡ Performance

| Device | Time | Quality |
|--------|------|---------|
| GPU (NVIDIA) | 1-2s | High |
| CPU (i7+) | 5-10s | High |
| CPU (older) | 10-30s | High |

**💡 Tip**: GPU is recommended for production use

---

## 🆘 Common Issues

| Issue | Fix |
|-------|-----|
| "Model download timeout" | Models auto-download on first run |
| "CUDA out of memory" | Add `CUDA_VISIBLE_DEVICES=""` |
| "No bar charts" | Check browser console (F12) |
| "Backend not responding" | Ensure Python 3.9+ and check port 8000 |

---

## 🎯 Next Steps

1. **Test the feature**: Upload content and verify results
2. **Explore the code**: Check `/backend/models/llm_analyzer.py`
3. **Customize**: Adjust models in `llm_analyzer.py` for your needs
4. **Fine-tune** (optional): Train models on your dataset
5. **Add features**: Batch analysis, exports, reports

---

## 📞 You're All Set! 

Now you can:
- ✅ Detect AI-generated content
- ✅ Show real vs fake metrics
- ✅ Provide detailed analysis
- ✅ Display beautiful bar charts
- ✅ Save results to database

**Questions?** Check the documentation files or the DEEP_ANALYSIS_GUIDE.md

**Made with ❤️ for TruthLens AI**
