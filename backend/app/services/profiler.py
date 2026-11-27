import pandas as pd


def profile_dataset(df: pd.DataFrame):
    

    total_rows = len(df)
    total_columns = len(df.columns)
    total_cells = total_rows * total_columns

    null_counts = df.isnull().sum().to_dict()
    total_nulls = df.isnull().sum().sum()
    null_percentage = round((total_nulls / total_cells) * 100, 2) if total_cells > 0 else 0

    
    duplicate_count = df.duplicated().sum()
    duplicate_percentage = round((duplicate_count / total_rows) * 100, 2) if total_rows > 0 else 0


    unique_counts = df.nunique().to_dict()
    cardinality = {col: round((df[col].nunique() / total_rows) * 100, 2) for col in df.columns}

    # Veri tipi dağılımı
    data_types = df.dtypes.astype(str).to_dict()


    quality_score = 100.0


    quality_score -= null_percentage * 0.5

 
    quality_score -= duplicate_percentage * 1.5

   
    quality_score = max(0, round(quality_score, 2))

    # Kalite seviyesi sınıflandırması
    if quality_score >= 90:
        quality_level = "Excellent"
    elif quality_score >= 75:
        quality_level = "Good"
    elif quality_score >= 50:
        quality_level = "Fair"
    else:
        quality_level = "Poor"

    sample_rows = df.head(5).fillna("").to_dict(orient="records")   
    return {
        "summary": {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "data_types": data_types,
            "quality_score": quality_score,
            "sample_rows": sample_rows
        },
        "quality_metrics": {
            "null_counts": null_counts,
            "null_percentage": null_percentage,
            "duplicate_count": int(duplicate_count),
            "duplicate_percentage": duplicate_percentage,
            "unique_counts": unique_counts,
            "cardinality": cardinality,
        },
        "quality_score": {
            "score": quality_score,
            "level": quality_level,
            "max": 100
        },
        "data_health": {
            "missing_data": "Critical" if null_percentage > 30 else "Normal",
            "duplicate_data": "Critical" if duplicate_percentage > 20 else "Normal",
        }
    }
