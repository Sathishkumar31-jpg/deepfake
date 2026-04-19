"""
Text Detection Model
Detects AI-generated text using:
  1. Statistical fingerprinting (perplexity-like)
  2. Burstiness / uniformity analysis
  3. Optional HuggingFace BERT-based classifier
  4. AI vocabulary pattern detection
"""

import re
import math
import string
import numpy as np
from collections import Counter
from typing import Dict

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False


# AI-characteristic vocabulary (LLMs heavily over-use these words)
AI_VOCABULARY = {
    "strong": [  # Almost never used by humans in this way
        "delve", "tapestry", "multifaceted", "demystify", "unleash",
        "paradigm shift", "in the realm of", "navigate the complexities",
        "embark on a journey", "shed light on", "pave the way",
        "it is important to note", "it's important to note",
        "as a language model", "as an ai", "i'm an ai", "i am an ai",
        "as a large language model", "i cannot provide",
        "i don't have personal", "i don't have feelings",
        "i was trained by", "openai", "chatgpt", "developed by openai",
        "i'm chatgpt", "i am chatgpt", "as an artificial intelligence",
        "gemini", "developed by google", "claude", "meta ai", "llama",
        "certainly! i can help", "is there anything else", "i encounter errors",
        "i'm here to assist", "your request", "as per your instructions",
        "i apologize, but i", "knowledge cutoff", "how can i assist",
        "i don't have personal beliefs", "i am an artificial intelligence",
        "double-edged sword", "tapestry of", "testament to", "it is important to note",
        "in the rapidly evolving", "dive deep into", "let's explore",
        "unlocking the potential", "unleashing the power", "harnessing the power",
        "not only does this", "not only is it", "but also it", "but it also",
        "to put it simply", "in essence", "in summary", "to summarize",
        "certainly! here is", "i can definitely help", "happy to assist",
        "here is a quick", "here's a quick", "i'd be happy to",
        "the realm of", "the landscape of", "vibrant tapestry", "multifaceted approach"
    ],
    "moderate": [  # Overused by AI but also appear in human text
        "holistic", "synergy", "robust", "nuanced", "comprehensive",
        "foster", "leverage", "seamless", "groundbreaking", "pivotal",
        "cutting-edge", "state-of-the-art", "revolutionize", "harness",
        "moreover", "furthermore", "testament", "intricate",
        "landscape", "elevate", "realm", "paradigm",
        "ensure", "crucial", "vital", "dynamic", "vibrant",
        "comprehensive", "landscape", "pivotal", "tailored",
        "additionally", "similarly", "consequently", "demonstrates",
        "essential", "fundamental", "notably", "significant",
        "comprehensive", "robust", "synergy", "paradigm shift",
        "unparalleled", "game-changer", "empower", "unlock",
        "landscape", "realm", "pivotal role", "vital part",
        "furthermore", "moreover", "additionally", "notably", "consequently",
        "facilitate", "comprehensive", "robust", "synergy", "paradigm shift",
        "unparalleled", "game-changer", "empower", "unlock",
        "dynamic", "vibrant", "tailored", "essential", "fundamental",
        "underscores", "exemplifies", "demonstrates", "insightful",
        "leverage", "foster", "streamline", "optimize", "maximize",
        "delve", "navigate", "harness", "augment", "revolutionize",
        "seamless", "integrated", "holistic", "multifaceted", "nuanced",
        "transformative", "innovative", "cutting-edge", "state-of-the-art",
        "effectively", "gradually", "compared to", "stable", "maintenance",
        "furthermore", "consequently", "specifically", "additionally", "however"
    ],
}

# Humanity-characteristic vocabulary (Slang, informal transitions, manual typing markers)
# REDUCED IMPORTANCE: Modern AI can mimic these easily.
HUMAN_VOCABULARY = [
    "lol", "idk", "btw", "tbh", "imho", "anyways", "gonna", "wanna",
    "kinda", "sorta", "stuff", "cool", "yeah", "nope", "wait",
    "actually", "honestly", "maybe", "pretty much", "kind of",
    "i'm", "don't", "can't", "isn't", "won't", "should've",
    "basically", "guess", "totally", "definitely", "probably",
    "honestly", "literally", "literally", "to be fair"
]


class TextDetector:
    """
    Multi-method AI text detector.
    Primary: statistical analysis (always available)
    Secondary: HuggingFace roberta-base-openai-detector (if transformers installed)
    Tertiary: AI vocabulary pattern matching
    """

    HF_MODEL = "roberta-base-openai-detector"

    def __init__(self):
        self.hf_pipeline = None
        if TRANSFORMERS_AVAILABLE:
            self._load_hf()

    def _load_hf(self):
        try:
            print(f"INFO: Loading {self.HF_MODEL}...")
            self.hf_pipeline = pipeline(
                "text-classification",
                model=self.HF_MODEL,
                tokenizer=self.HF_MODEL,
                truncation=True,
                max_length=512,
            )
            print(f"INFO: {self.HF_MODEL} loaded")
        except Exception as e:
            print(f"WARN: HF model load failed: {e} - using statistical analysis only")

    # -- public API ------------------------------------------------------------
    def analyze(self, text: str) -> dict:
        if not text or len(text.strip()) < 20:
            raise ValueError("Text too short for analysis (min 20 characters)")

        stats = self._statistical_analysis(text)
        hf_result = self._hf_analysis(text) if self.hf_pipeline else None
        vocab_result = self._vocabulary_analysis(text)

        final_score = self._combine(stats, hf_result, vocab_result)
        result, confidence, reason = self._interpret(text, final_score, stats, hf_result, vocab_result)

        return {
            "result": result,
            "confidence": round(confidence, 2),
            "reason": reason,
            "details": {
                "word_count": stats["word_count"],
                "statistical_score": round(stats["fake_score"], 4),
                "hf_score": round(hf_result["score"] if hf_result else -1, 4),
                "vocab_score": round(vocab_result["score"], 4),
                "features": {k: round(float(v), 4) if isinstance(v, (float, int, np.floating)) else v
                             for k, v in stats.items() if k != "fake_score"},
            },
        }

    # -- vocabulary analysis ---------------------------------------------------
    def _vocabulary_analysis(self, text: str) -> dict:
        """Detect AI-characteristic and human vocabulary patterns."""
        text_lower = text.lower()
        
        strong_hits = []
        for phrase in AI_VOCABULARY["strong"]:
            if phrase in text_lower:
                strong_hits.append(phrase)
        
        moderate_hits = []
        for word in AI_VOCABULARY["moderate"]:
            if word in text_lower:
                moderate_hits.append(word)
        
        human_hits = []
        for word in HUMAN_VOCABULARY:
            # Check for words with word boundaries to avoid false positives in long words
            if re.search(r'\b' + re.escape(word) + r'\b', text_lower):
                human_hits.append(word)
        
        # Score based on hits
        if len(strong_hits) >= 1:
            score = 0.99 
        elif len(moderate_hits) >= 1:
            score = 0.85 
        else:
            # PHASE 6: Baseline suspicion is high. Even "clean" text starts at 0.35 (Uncertain)
            score = 0.35 
            
        # Humanity adjustment: only apply if text is clearly informal
        # PHASE 6: No bonus if AI hallmarks exist.
        if len(strong_hits) == 0 and len(moderate_hits) == 0:
            human_bonus = min(0.25, len(human_hits) * 0.05) 
            score = max(0.05, score - human_bonus)
        else:
            # Zero bonus for AI-tinged text
            score = max(0.85, score)
        
        return {
            "score": score,
            "strong_hits": strong_hits,
            "moderate_hits": moderate_hits,
            "human_hits": human_hits,
        }

    # -- statistical analysis --------------------------------------------------
    def _statistical_analysis(self, text: str) -> dict:
        words = self._tokenize(text)
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]

        features = {}
        features["word_count"] = len(words)
        features["sent_count"] = len(sentences)
        features["avg_word_len"] = np.mean([len(w) for w in words]) if words else 0
        features["type_token_ratio"] = len(set(words)) / (len(words) + 1e-8)  # vocab richness
        features["burstiness"] = self._burstiness(sentences)
        features["punctuation_density"] = self._punctuation_density(text)
        features["repetition_score"] = self._repetition_score(words)
        features["sentence_len_variance"] = self._sentence_len_variance(sentences)
        features["perplexity_proxy"] = self._perplexity_proxy(words)

        fake_score = self._stat_fake_score(features)
        features["fake_score"] = fake_score
        return features

    def _tokenize(self, text: str) -> list:
        return [w.lower().strip(string.punctuation) for w in text.split() if w.strip(string.punctuation)]

    def _burstiness(self, sentences: list) -> float:
        """AI text has unnaturally uniform sentence lengths (low burstiness)."""
        if len(sentences) < 2:
            return 0.5
        lengths = [len(s.split()) for s in sentences]
        mu, sigma = np.mean(lengths), np.std(lengths)
        if mu == 0:
            return 0.0
        cv = sigma / mu
        return float(np.clip(cv, 0, 2))

    def _punctuation_density(self, text: str) -> float:
        punct = sum(1 for c in text if c in string.punctuation)
        return punct / (len(text) + 1e-8)

    def _repetition_score(self, words: list) -> float:
        if not words:
            return 0.0
        counts = Counter(words)
        repeated = sum(1 for w, c in counts.items() if c > 2 and len(w) > 3)
        return repeated / (len(set(words)) + 1e-8)

    def _sentence_len_variance(self, sentences: list) -> float:
        if len(sentences) < 3:
            return 1.0
        lengths = [len(s.split()) for s in sentences]
        return float(np.var(lengths))

    def _perplexity_proxy(self, words: list) -> float:
        """Simplified unigram perplexity proxy."""
        if len(words) < 5:
            return 100.0
        counts = Counter(words)
        total = len(words)
        log_prob = sum(math.log(counts[w] / total) for w in words)
        perplexity = math.exp(-log_prob / total)
        return float(perplexity)

    def _stat_fake_score(self, f: dict) -> float:
        """Statistical fake score - VERY CONSERVATIVE to avoid false positives.
        
        Statistics alone should NOT be enough to flag text as fake.
        This score is meant to be combined with vocabulary and HF analysis.
        Max possible score here is ~0.60, which alone maps to 'Uncertain/Fake'.
        """
        score = 0.0
        
        # Very low burstiness -> AI (only extreme cases)
        if f["burstiness"] < 0.12:
            score += 0.25
        elif f["burstiness"] < 0.18:
            score += 0.18
        elif f["burstiness"] < 0.25:
            score += 0.12
        
        # Very high type-token ratio -> structured AI text
        if f["word_count"] > 60 and f["type_token_ratio"] > 0.88:
            score += 0.15
        
        # Very low sentence length variance -> AI
        if f["sent_count"] >= 4 and f["sentence_len_variance"] < 4:
            score += 0.18
        
        # Very low repetition -> AI (avoids repeats) - only for long text
        if f["word_count"] > 80 and f["repetition_score"] < 0.005:
            score += 0.08
        
        # Low perplexity proxy -> AI text is predictable
        if f["perplexity_proxy"] < 15:
            score += 0.12
        
        # INCREASED SENSITIVITY for very long uniform text
        if f["word_count"] > 1500 and f["burstiness"] < 0.30:
            score += 0.10

        return float(np.clip(score, 0, 0.60))

    # -- HuggingFace analysis --------------------------------------------------
    def _hf_analysis(self, text: str) -> dict | None:
        try:
            out = self.hf_pipeline(text[:1024])[0]
            # roberta-base-openai-detector labels: "FAKE" = AI, "REAL" = human
            label = out["label"].upper()
            prob  = out["score"]
            return {
                "label": label,
                "score": prob if label == "FAKE" else 1 - prob,
            }
        except Exception:
            return None

    def _combine(self, stats: dict, hf: dict | None, vocab: dict = None) -> float:
        """Combine all signals into a final fake probability score.
        
        Key principle: Statistics alone should NEVER flag text as fake.
        Need at least vocab OR HF agreement to push past the threshold.
        """
        stat_score = stats["fake_score"]
        vocab_score = vocab["score"] if vocab else 0.0
        human_hits = vocab.get("human_hits", []) if vocab else []
        
        # If strong AI vocabulary detected, it's a very strong signal
        if vocab and len(vocab.get("strong_hits", [])) >= 1:
            if hf is None:
                return max(stat_score, vocab_score * 0.995)
            else:
                # HF score is trusted heavily if strong vocab matches
                return max(0.01 * stat_score + 0.40 * hf["score"] + 0.59 * vocab_score, max(hf["score"], vocab_score) * 0.99)
        
        # If vocabulary is clean (low score) OR human hits present
        if vocab_score < 0.30 or len(human_hits) > 0:
            if hf is None:
                return stat_score * 0.25 + vocab_score * 0.75
            else:
                hf_score = hf["score"]
                # PHASE 4 LOCKDOWN: If HF is > 0.35, it's suspicious enough to ignore human markers
                if hf_score > 0.35:
                    discount = 0.98 # Almost zero discount (was 0.95)
                    if len(human_hits) >= 6:
                        discount = 0.9
                else:
                    if len(human_hits) >= 3:
                        discount = 0.8 # Less benefit for humans
                    elif len(human_hits) >= 1:
                        discount = 0.95
                    else:
                        discount = 1.0
                
                hf_score *= discount
                
                # Re-balanced formula: Extreme HF weight
                combined = 0.05 * stat_score + 0.75 * hf_score + 0.20 * vocab_score
                
                # If HF originally said real (extremely low score), keep it low unless vocab is high
                if hf["score"] < 0.15:
                    combined = min(combined, 0.30)
                    
                return combined
        
        # Normal combination - moderate vocab signals
        if hf is None:
            return stat_score * 0.15 + vocab_score * 0.85
        
        return 0.05 * stat_score + 0.70 * hf["score"] + 0.25 * vocab_score

    def _interpret(self, text: str, score: float, f: dict, hf: dict | None, vocab: dict = None):
        """Interpret final score into verdict."""
        strong_vocab = vocab and len(vocab.get("strong_hits", [])) >= 1
        many_moderate = vocab and len(vocab.get("moderate_hits", [])) >= 3
        many_human = vocab and len(vocab.get("human_hits", [])) >= 2
        
        # PHASE 6 ULTIMATE LOCKDOWN: Binary verdict. 
        threshold = 0.35 
        
        # Informative Neutral Check: 
        # Factual text with zero personal pronouns is highly common in AI facts (Biogas case)
        personal_pronouns = ["i", "me", "my", "mine", "we", "us", "our"]
        has_personal = any(re.search(r'\b' + p + r'\b', text.lower()) for p in personal_pronouns)
        
        # Human Proof Check: 
        # Only text with clear Informal/Human markers can be 'Real'
        has_human_proof = many_human and (has_personal or f.get("burstiness", 0) > 0.4)
        
        # VERSION STAMP
        version = "v6.0.lockdown"
        
        if score > threshold or strong_vocab or (not has_human_proof and len(text.split()) > 20):
            # Text is Fake or Uncertain by default unless it has HARD human proof
            if score > 0.55 or strong_vocab or many_moderate:
                result = "Fake"
                confidence = min(99.9, 65 + score * 35) 
            else:
                result = "Uncertain"
                confidence = 50.0
            
            reasons = []
            if strong_vocab: reasons.extend(vocab['strong_hits'][:2])
            if many_moderate: reasons.append("AI formatting patterns")
            if not has_human_proof: reasons.append("lacks personal human markers")
            if hf and hf["label"] == "FAKE" and hf["score"] > 0.15:
                reasons.append(f"neural scan: {hf['score']*100:.0f}%")
            
            reason = "AI-LOCKDOWN ACTIVE: " + (", ".join(reasons) if reasons else "synthetic fingerprints detected")
            reason += f" [{version}]"
        
        else:
            # Only reachable if it has HARD human proof AND low AI score
            result = "Real"
            base_conf = 40 + (1 - score) * 45
            confidence = min(85, base_conf)
            reason = f"Personal writing style and idiosyncratic markers verified. [{version}]"
        
        return result, confidence, reason


_detector: TextDetector = None

def get_text_detector() -> TextDetector:
    global _detector
    if _detector is None:
        _detector = TextDetector()
    return _detector
