from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
import pandas as pd
import io
from ..services.llm_service import analyze_dataset_with_llm
from ..services.profiler import profile_dataset
from ..services.duplicate_detector_parallel import find_duplicates_parallel
import logging
import os


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

uploaded_dataframes = []
uploaded_filenames = []

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global uploaded_dataframes, uploaded_filenames

    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Yalnızca .csv uzantılı dosyaları ekleyebilirsiniz")

        # Dosyayı bellekte oku
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))

        if df.empty:
            raise HTTPException(status_code=400, detail="yüklenen dosya boş")

 
        uploaded_dataframes.append(df)
        uploaded_filenames.append(file.filename)

        logger.info(f"Memory'e eklendi: {file.filename} ({len(df)} rows)")

  
        return {
            "success": True, 
            "message": f"{file.filename} başarıyla hafızaya eklendi.",
            "current_memory_count": len(uploaded_filenames), 
            "files_in_memory": uploaded_filenames
        }
    
    except Exception as e:
        logger.error(f"Hata: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Dosya yükleme hatası: {str(e)}")


@router.post("/process-all")
def process_all_files():
    global uploaded_dataframes, uploaded_filenames
    
    if not uploaded_dataframes:
        raise HTTPException(status_code=400, detail="Hafızada işlenecek dosya yok. Önce upload yapın.")

    try:
       
        master_df = pd.concat(uploaded_dataframes, ignore_index=True)
        logger.info(f"Total merged rows: {len(master_df)}")

        profile_result = profile_dataset(master_df)
        profile_result = profile_dataset(master_df)

        # --->  AI Analizi <---
        logger.info("AI Analizi Başlatılıyor (Llama 3)...")
        ai_analysis = analyze_dataset_with_llm(profile_result)
        logger.info("AI Analizi Tamamlandı.")
        
        first_column = master_df.columns[0]
        duplicates = []
        if master_df[first_column].dtype == 'object':
            duplicates = find_duplicates_parallel(
                master_df[first_column].astype(str).tolist(),
                threshold=85
            )

       
        normalized_df = master_df.astype(str).apply(lambda x: x.str.strip().str.lower())
        cleaned_df = master_df[~normalized_df.duplicated(keep='first')]

        cleaned_df.to_csv("cleaned_data.csv", index=False)

        processed_files_list = list(uploaded_filenames)
        uploaded_dataframes.clear()
        uploaded_filenames.clear()

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Tüm dosyalar başarıyla birleştirildi ve temizlendi.",
                "processed_files": processed_files_list,
                "file_info": {
                    "total_merged_rows": len(master_df),
                    "cleaned_rows": len(cleaned_df),
                    "removed_duplicates": len(master_df) - len(cleaned_df),
                    "columns": list(master_df.columns),
                },
               "profile": profile_result,
                "ai_analysis": ai_analysis, 
                "fuzzy_duplicates_found": len(duplicates)
            }
        )

    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
        
@router.get("/download-cleaned")
async def download_cleaned():
    if not os.path.exists("cleaned_data.csv"):
        raise HTTPException(status_code=404, detail="Temizlenmiş dosya bulunamadı. Önce process-all çalıştırın.")
    return FileResponse(
        path="cleaned_data.csv",
        filename="new_profil_data.csv",
        media_type="text/csv"
    )

@router.delete("/reset")
def reset_memory():
    global uploaded_dataframes, uploaded_filenames
    uploaded_dataframes.clear()
    uploaded_filenames.clear()
    return {"message": "Hafıza sıfırlandı."}