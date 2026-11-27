from rapidfuzz import fuzz
from multiprocessing import Pool, cpu_count
from itertools import combinations
from typing import List
import logging

logger = logging.getLogger(__name__)

def get_optimum_core_number():
   
    total_cores = cpu_count()
    optimal = max(1, total_cores - 2) # sisteme 2 çekirdek bırak
    optimal = min(optimal, 8)

    logger.info(f"Total cores: {total_cores}, Using cores: {optimal}")
    return optimal


def calculate_similarity(pair):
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
    if not names or len(names) < 2:
        return []

    # Tüm kombinasyonları al
    pairs = [
        (i, j, names[i], names[j])
        for i, j in combinations(range(len(names)), 2)
    ]

    pair_count = len(pairs)

    # 100 den sonrası için parallel yaptım
    if pair_count < 100:
        logger.info("Using sequential processing for small dataset")
        results = [calculate_similarity(pair) for pair in pairs]

    # sınır boyut için optimum çekirdek
    elif pair_count < 50000:
        workers = get_optimum_core_number()
        logger.info(f"Using {workers} workers for {pair_count} pairs")

        with Pool(processes=workers) as pool:
            results = pool.map(calculate_similarity, pairs)

    #  Büyük veri setinde bellek yönetimi
    else:
        workers = get_optimum_core_number()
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

    return sorted(
        duplicates,
        key=lambda x: x["similarity_score"],
        reverse=True
    )

def find_duplicates(names: List[str], threshold: int = 85):
    return find_duplicates_parallel(names, threshold)