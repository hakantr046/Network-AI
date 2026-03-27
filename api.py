from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import sqlite3
import pandas as pd
import re
from typing import List, Optional

app = FastAPI(title="Network AI Pro API")
DB_FILE = "network_ai.db"

# İstek Modelleri
class LogAnalysisRequest(BaseModel):
    user_id: int
    log_text: str

class AnalysisResponse(BaseModel):
    risk_score: int
    stats: list

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/analyze", response_model=AnalysisResponse)
def analyze_logs(req: LogAnalysisRequest):
    """
    Ham log metnini alır, hata sayılarını ve risk skorunu hesaplar döndürür.
    (Mobil uygulama veya dış sistemler için kullanılabilir.)
    """
    text = req.log_text
    
    # İstatistikler
    patterns = {"Down/Up": r"UPDOWN", "OSPF": r"OSPF", "Security": r"auth|failed", "Memory": r"MALLOC"}
    stats = [{"Hata Türü": k, "Adet": len(re.findall(p, text, re.IGNORECASE))} for k, p in patterns.items()]
    
    # Risk Skoru
    crit = len(re.findall(r"MALLOC|SYS-2", text, re.IGNORECASE))
    sec = len(re.findall(r"failed|denied", text, re.IGNORECASE))
    risk = min((crit * 25) + (sec * 15), 100)
    
    return {"risk_score": risk, "stats": stats}

@app.get("/history/{user_id}")
def user_history(user_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Kullanıcının geçmiş analizlerinin özetini döndürür."""
    cursor = db.cursor()
    cursor.execute("SELECT id, name, risk, created_at FROM analyses WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    analyses = cursor.fetchall()
    
    if not analyses:
        raise HTTPException(status_code=404, detail="Analiz bulunamadı")
        
    return [dict(a) for a in analyses]
