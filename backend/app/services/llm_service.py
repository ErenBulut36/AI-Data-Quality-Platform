import requests
import json
import logging

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"

def analyze_dataset_with_llm(profile_data):
    prompt = f"""
    Sen üst düzey bir Kurumsal Veri Kalitesi Uzmanısın. 
    Aşağıdaki veri seti profilini incele ve KESİNLİKLE SADECE TÜRKÇE dilinde bir rapor hazırla. Başka bir dil kullanma.
    
    KURALLAR:
    1. Asla uzun ve sıkıcı paragraflar yazma .
    2. Her şeyi açıklayıcı , net, kısa ve vurucu şekilde madde madde (bullet points) halinde yaz.
    3. Emojileri kullanarak raporun okunabilirliğini artır.

    Lütfen SADECE şu başlıkları kullanarak raporu oluştur:

    🎯**Genel Durum:** (Verinin genel sağlık durumu hakkında tek cümlelik özet)
    
    🚨 **Kritik Sorunlar:** - (Boş veri oranları, duplicate durumları vb. maddeler)
    
    ⚠️ **İş Riskleri:** - (Bu veri temizlenmeden kullanılırsa şirketin yaşayacağı sorunlar)
    
    💡 **Aksiyon ve Çözüm Önerileri:** - (Kaliteyi %100'e çıkarmak için yapılması gerekenler)

    İşte Veri Seti Profili:
    {json.dumps(profile_data, indent=2)}
    """

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3 # Daha ciddi ve net cevaplar vermesi için yaratıcılığı kıstık
                }
            },
            timeout=120 
        )
        response.raise_for_status()
        result = response.json()
        return result.get("response", "AI Analizi alınamadı.")
    
    except Exception as e:
        logger.error(f"LLM Bağlantı Hatası: {str(e)}")
        return "Yapay Zeka servisi şu an kullanılamıyor (Ollama kapalı olabilir)."