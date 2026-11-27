from fastapi import APIRouter, HTTPException,  Request
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
import requests
import logging
import re
from datetime import datetime, timedelta
import hashlib

router = APIRouter()
logger = logging.getLogger(__name__)

# --- Ayarlar ---
OLLAMA_URL = "http://localhost:11434/api/generate"
MAX_CONTEXT_LENGTH = 15000
MAX_QUESTION_LENGTH = 2000
TIMEOUT_SECONDS = 120
RATE_LIMIT = 100  # Saat başına istek limiti

# --- Hassas veriler için genel düzenli deyiemler (Regular Expressions) (Regex) ---
SENSITIVE_PATTERNS = {
    'tc': r'\b\d{11}\b',
    'phone': r'\+?[\d\s\-\(\)]{10,}',
    'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
    'iban': r'[A-Z]{2}\d{2}[A-Z0-9]{1,30}',
}

# --- İstek Modeli ---
class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=MAX_QUESTION_LENGTH)
    context: Dict[str, Any] = Field(default_factory=dict)
    dataset_summary: Optional[str] = Field(None, description="Veri seti hakkında bilgi")
    analysis_type: str = Field(default="genel", description="Analiz türü:genel, gizlilik, kalite, öneriler")

    @validator('question')  
    def question_not_empty(cls, v):  
        if not v.strip():  
            raise ValueError('Soru boş olamaz')  
        return v.strip()  

    @validator('context')  
    def context_size_limit(cls, v):  
        context_str = str(v)  
        if len(context_str) > MAX_CONTEXT_LENGTH:  
            raise ValueError(f'Bağlam çok büyük (max {MAX_CONTEXT_LENGTH} karakter)')  
        return v  

class DataSensitivityAnalysis:
    
    @staticmethod  
    def find_sensitive_data(data: str) -> Dict[str, List[str]]:  
        """Hassas verileri tespit et"""  
        found = {}  
        for pattern_name, pattern in SENSITIVE_PATTERNS.items():  
            matches = re.findall(pattern, data)  
            if matches:  
                found[pattern_name] = matches[:5]  
        return found  

    @staticmethod  
    def mask_sensitive_data(data: str) -> str:  
        """Hassas verileri maskele"""  
        masked = data  
        for pattern_name, pattern in SENSITIVE_PATTERNS.items():  
            masked = re.sub(pattern, f'[{pattern_name.upper()}_MASKED]', masked)  
        return masked  

    @staticmethod  
    def generate_privacy_report(data: str) -> Dict[str, Any]:  
        """Gizlilik raporu oluştur"""  
        sensitive_data = DataSensitivityAnalysis.find_sensitive_data(data)  
        return {  
            "sensitive_data_found": len(sensitive_data) > 0,  
            "detected_types": list(sensitive_data.keys()),  
            "recommendation": "GDPR ve veri koruma yasalarına uyum için maskeleme önerilir."
        }



request_counts = {}
def check_rate_limit(client_ip: str):
    now = datetime.now()
    if client_ip not in request_counts:
        request_counts[client_ip] = {"count": 1, "reset_time": now + timedelta(hours=1)}
    else:
        if now > request_counts[client_ip]["reset_time"]:
            request_counts[client_ip] = {"count": 1, "reset_time": now + timedelta(hours=1)}
        elif request_counts[client_ip]["count"] >= RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Saatlik istek limitini (Rate Limit) aştınız.")
        else:
            request_counts[client_ip]["count"] += 1


@router.post("/chat")
def chat_with_data(req: ChatRequest, request: Request):
    
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)

    # LLM'e göndermeden önce tüm KVKK/GDPR verilerini maskeliyoruz!
    raw_context_str = str(req.context)
    privacy_report = DataSensitivityAnalysis.generate_privacy_report(raw_context_str)
    masked_context_str = DataSensitivityAnalysis.mask_sensitive_data(raw_context_str)

    system_prompt = "Sen uzman bir Kurumsal Veri Analistisin. Soruları net, kısa ve SADECE TÜRKÇE olarak yanıtla."
    
    if req.analysis_type == "gizlilik":
        system_prompt += " Odak noktan KVKK/GDPR uyumluluğu, veri gizliliği ve güvenlik riskleridir."
    elif req.analysis_type == "kalite":
        system_prompt += " Odak noktan veri kalitesi, eksik/null değerler ve anormalliklerdir."
    elif req.analysis_type == "öneriler":
        system_prompt += " Odak noktan veriyi iyileştirmek için teknik ve iş odaklı öneriler sunmaktır."

    prompt = f"""
    {system_prompt}

    VERİ SETİ BAĞLAMI (Maskelenmiş Güvenli Veri):
    {masked_context_str}

    KULLANICI SORUSU:
    {req.question}
    """

    #  Ollama (Llama 3) İsteği
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2 # Mantıksal ve tutarlı cevaplar için düşük sıcaklık
                }
            },
            timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
        ai_response = response.json().get("response", "Şu anda cevap bulunamadı . Lütfen sonra tekrar deneyiniz")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Ollama API Hatası: {str(e)}")
        raise HTTPException(status_code=503, detail="Yapay Zeka servisi şu an meşgul veya kapalı.")

    return {
        "success": True,
        "answer": ai_response,
        "security_metrics": {
            "was_data_masked": privacy_report["sensitive_data_found"],
            "privacy_report": privacy_report
        }
    }