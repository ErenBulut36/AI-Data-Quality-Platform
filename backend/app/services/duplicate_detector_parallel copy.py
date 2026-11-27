from rapidfuzz import fuzz  
from multiprocessing import Pool, cpu_count  
from itertools import combinations  
from typing import List, Dict  
import logging  

logger = logging.getLogger(__name__)  

# Sistem kaynaklarını yönetmek için optimal çekirdek sayısı  
def get_optimal_workers():  
    """  
    Optimal worker sayısını akıllıca belirle.  
    
    Logic:  
    - 2 çekirdek: 1 worker (sistem işlemleri için 1'i sakla)  
    - 4 çekirdek: 2 worker  
    - 8 çekirdek: 6 worker (2 çekirdek sistem için saklanır)  
    - 16 çekirdek: 12 worker  
    """  
    total_cores = cpu_count()  
    
    # Sistem işlemleri için en az 2 çekirdek sakla  
    optimal = max(1, total_cores - 2)  
    
    # Maximum 8 worker'a sınırla (daha fazla overhead)  
    optimal = min(optimal, 8)  
    
    logger.info(f"Total cores: {total_cores}, Using workers: {optimal}")  
    return optimal  


def calculate_similarity(pair):  
    """İki kayıt arasında similarity score hesapla."""  
    i, j, record1, record2 = pair  
    
    similarity = fuzz.ratio(record1, record2)  
    
    return {  
        "index1": i,  
        "index2": j,  
        "record1": record1,  
        "record2": record2,  
        "similarity_score": similarity  
    }  


def find_duplicates_parallel(names: List[str], threshold: int = 85):  
    """  
    Benzer kayıtları fuzzy matching ile paralel olarak bulur.  
    
    Çekirdek stratejisi:  
    - <100 kayıt: Sequential (overhead daha pahalı)  
    - 100-5000 kayıt: Optimal workers kullan  
    - >5000 kayıt: Batch processing ile bellek optimize et  
    """  
    
    if not names or len(names) < 2:  
        return []  
    
    # Tüm kombinasyonları oluştur  
    pairs = [  
        (i, j, names[i], names[j])  
        for i, j in combinations(range(len(names)), 2)  
    ]  
    
    pair_count = len(pairs)  
    
    # STRATEJI 1: Küçük datasette sequential (daha hızlı)  
    if pair_count < 100:  
        logger.info("Using sequential processing for small dataset")  
        results = [calculate_similarity(pair) for pair in pairs]  
    
    # STRATEJI 2: Orta datasette optimal workers  
    elif pair_count < 50000:  
        workers = get_optimal_workers()  
        logger.info(f"Using {workers} workers for {pair_count} pairs")  
        
        with Pool(processes=workers) as pool:  
            results = pool.map(calculate_similarity, pairs)  
    
    # STRATEJI 3: Büyük datasette batch processing (bellek yönetimi)  
    else:  
        workers = get_optimal_workers()  
        batch_size = 10000  
        results = []  
        
        logger.info(f"Using batch processing: {workers} workers, {batch_size} batch size")  
        
        with Pool(processes=workers) as pool:  
            for i in range(0, len(pairs), batch_size):  
                batch = pairs[i:i + batch_size]  
                batch_results = pool.map(calculate_similarity, batch)  
                results.extend(batch_results)  
    
    # Threshold'ü geçenleri filtrele  
    duplicates = [  
        result for result in results   
        if result["similarity_score"] > threshold  
    ]  
    
    # Similarity score
    return sorted(
        duplicates,
        key=lambda x: x["similarity_score"],
        reverse=True
    )


def find_duplicates(names: List[str], threshold: int = 85):
    """
    Backward compatibility için wrapper fonksiyon.
    Eski koda uyumlu kalır.
    """
    return find_duplicates_parallel(names, threshold)