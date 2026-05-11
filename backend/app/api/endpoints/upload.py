from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import pandas as pd
import shutil
from datetime import datetime

router = APIRouter()

UPLOAD_DIR = Path("../data/uploads")  # ← Ajoute ../
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Le fichier doit être un CSV")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = UPLOAD_DIR / filename
    
    try:
        with filepath.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        df = pd.read_csv(filepath)
        
        return {
            "message": "Fichier uploadé avec succès !",
            "filename": filename,
            "rows": len(df),
            "columns": list(df.columns)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/uploads/list")
async def list_uploads():
    files = list(UPLOAD_DIR.glob("*.csv"))
    return {
        "count": len(files),
        "files": [f.name for f in files]
    }