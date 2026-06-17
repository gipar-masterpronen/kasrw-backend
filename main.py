from fastapi import FastAPI, HTTPException 
from fastapi.middleware.cors import CORSMiddleware 
from pydantic import BaseModel 
from typing import Optional 
from datetime import date 
import mysql.connector 
import os 
from dotenv import load_dotenv 
 
load_dotenv()

app = FastAPI(title="Kas RW API") 
 
app.add_middleware( 
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_methods=["*"], 
    allow_headers=["*"], 
) 
 
def get_db(): 
    return mysql.connector.connect( 
        host=os.getenv("DB_HOST"), 
        port=int(os.getenv("DB_PORT", 3306)), 
        database=os.getenv("DB_NAME"), 
        user=os.getenv("DB_USER"), 
        password=os.getenv("DB_PASSWORD"), 
    ) 
 
class TransaksiBase(BaseModel): 
    tanggal: date 
    keterangan: str 
    jenis: str      # 'pemasukan' atau 'pengeluaran' 
    jumlah: float 
 
class TransaksiUpdate(BaseModel): 
    tanggal: Optional[date] = None 
    keterangan: Optional[str] = None 
    jenis: Optional[str] = None 
    jumlah: Optional[float] = None 
 
@app.get("/") 
def root(): 
    return {"message": "Kas RW API berjalan"} 
 
@app.get("/transaksi") 
def get_all(): 
    db = get_db() 
    cursor = db.cursor(dictionary=True) 
    cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC") 
    rows = cursor.fetchall() 
    db.close() 
    return rows 
 
@app.get("/transaksi/{id}") 
def get_one(id: int): 
    db = get_db() 
    cursor = db.cursor(dictionary=True) 
    cursor.execute("SELECT * FROM transaksi WHERE id = %s", (id,)) 
    row = cursor.fetchone() 
    db.close() 
    if not row: 
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan") 
    return row 
 
@app.post("/transaksi", status_code=201) 
def create(data: TransaksiBase): 
    db = get_db() 
    cursor = db.cursor()