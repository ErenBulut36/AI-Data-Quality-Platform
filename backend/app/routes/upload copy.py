from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import io
from ..services.profiler import profile_dataset
from ..services.duplicate_detector_parallel import find_duplicates_parallel
import logging

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    CSV dosyası yükle, veri kalitesini analiz et,
    duplicate'leri paralel olarak tespit et.
    """
    
    try:
        # Dosya formatını kontrol et
        if not file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=400,
                detail="Only CSV files are supported"
            )
        
        # Dosyayı bellekte oku
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
        
        # Boş DataFrame kontrolü
        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )
        
        logger.info(f"Processing file: {file.filename} ({len(df)} rows)")
        
        # Veri profiling
        profile_result = profile_dataset(df)
        
        # Duplicate detection (ilk sütunu kontrol et - genellikle ID/Name'dir)
        first_column = df.columns[0]
        duplicates = []
        
        if df[first_column].dtype == 'object':  # String veriler için
            duplicates = find_duplicates_parallel(
                df[first_column].astype(str).tolist(),
                threshold=85
            )
        
        logger.info(f"Found {len(duplicates)} duplicate pairs")

        seen = set()
        unique_rows = []

        for _, row in df.iterrows():

            row_tuple = tuple(str(value).strip().lower() for value in row)

            if row_tuple not in seen:
                seen.add(row_tuple)
                unique_rows.append(row)

            cleaned_df = pd.DataFrame(unique_rows)

            cleaned_df.to_csv("cleaned_data.csv", index=False)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "filename": file.filename,
                "file_info": {
                    "rows": len(df),
                    "columns": list(df.columns),
                },
                "profile": profile_result,
                "duplicates": {
                    "count": len(duplicates),
                    "pairs": duplicates[:10],  # İlk 10'u döndür
                    "total_found": len(duplicates)
                },
                "message": f"File processed successfully. Found {len(duplicates)} duplicate pairs."
            }
        )
        
    except pd.errors.ParserError:
        logger.error("CSV parsing error")
        raise HTTPException(
            status_code=400,
            detail="Invalid CSV format"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Processing error: {str(e)}"
        )

