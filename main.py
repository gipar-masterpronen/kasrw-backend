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
    jenis: str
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

    cursor.execute(
        "SELECT * FROM transaksi ORDER BY tanggal DESC"
    )

    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return rows

@app.get("/transaksi/{id}")
def get_one(id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM transaksi WHERE id = %s",
        (id,)
    )

    row = cursor.fetchone()

    cursor.close()
    db.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Transaksi tidak ditemukan"
        )

    return row

@app.post("/transaksi", status_code=201)
def create(data: TransaksiBase):
    db = get_db()
    cursor = db.cursor()

    try:
        sql = """
        INSERT INTO transaksi
        (tanggal, keterangan, jenis, jumlah)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            data.tanggal,
            data.keterangan,
            data.jenis,
            data.jumlah
        )

        cursor.execute(sql, values)
        db.commit()

        return {
            "id": cursor.lastrowid,
            "message": "Transaksi berhasil ditambahkan"
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        cursor.close()
        db.close()

@app.put("/transaksi/{id}")
def update(id: int, data: TransaksiUpdate):
    db = get_db()
    cursor = db.cursor()

    fields = []
    values = []

    if data.tanggal is not None:
        fields.append("tanggal=%s")
        values.append(data.tanggal)

    if data.keterangan is not None:
        fields.append("keterangan=%s")
        values.append(data.keterangan)

    if data.jenis is not None:
        fields.append("jenis=%s")
        values.append(data.jenis)

    if data.jumlah is not None:
        fields.append("jumlah=%s")
        values.append(data.jumlah)

    if not fields:
        raise HTTPException(
            status_code=400,
            detail="Tidak ada data yang diubah"
        )

    values.append(id)

    sql = f"""
    UPDATE transaksi
    SET {', '.join(fields)}
    WHERE id=%s
    """

    cursor.execute(sql, tuple(values))
    db.commit()

    cursor.close()
    db.close()

    return {
        "message": "Transaksi berhasil diperbarui"
    }

@app.delete("/transaksi/{id}")
def delete(id: int):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM transaksi WHERE id=%s",
        (id,)
    )

    db.commit()

    cursor.close()
    db.close()

    return {
        "message": "Transaksi berhasil dihapus"
    }