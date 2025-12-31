"""Initialize the SQLite database with seed data for the AI pharmacist agent.

Creates medications, users, and optional interactions tables, then populates them
with deterministic sample records. Run directly to regenerate data locally:

    python scripts/init_db.py
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "pharmacy.db"

MEDICATIONS = [
    {
        "id": "med_01",
        "name": "Acamol",
        "active_ingredient": "Paracetamol 500mg",
        "dosage_instructions": "Take 1 tablet every 6 hours as needed. Do not exceed 4 tablets in 24 hours.",
        "requires_prescription": False,
        "stock_quantity": 120,
    },
    {
        "id": "med_02",
        "name": "Advil",
        "active_ingredient": "Ibuprofen 200mg",
        "dosage_instructions": "Take 1 tablet every 6-8 hours with food. Do not exceed 6 tablets in 24 hours.",
        "requires_prescription": False,
        "stock_quantity": 90,
    },
    {
        "id": "med_03",
        "name": "Moxypen",
        "active_ingredient": "Amoxicillin 500mg",
        "dosage_instructions": "Use as prescribed. Typical adult dose: 1 capsule every 8 hours for 7-10 days.",
        "requires_prescription": True,
        "stock_quantity": 45,
    },
    {
        "id": "med_04",
        "name": "Loratadine",
        "active_ingredient": "Loratadine 10mg",
        "dosage_instructions": "Take 1 tablet once daily. Do not exceed 1 tablet in 24 hours.",
        "requires_prescription": False,
        "stock_quantity": 75,
    },
    {
        "id": "med_05",
        "name": "Lipitor",
        "active_ingredient": "Atorvastatin 20mg",
        "dosage_instructions": "Take 1 tablet once daily at the same time each day, with or without food.",
        "requires_prescription": True,
        "stock_quantity": 60,
    },
]

USERS = [
    {"id": "user_01", "name": "Dana Cohen", "active_prescriptions": ["med_03"]},
    {"id": "user_02", "name": "Avi Levi", "active_prescriptions": ["med_03", "med_05"]},
    {"id": "user_03", "name": "Noa Bar", "active_prescriptions": []},
    {"id": "user_04", "name": "Lior Katz", "active_prescriptions": ["med_05"]},
    {"id": "user_05", "name": "Maya Shalev", "active_prescriptions": ["med_03"]},
    {"id": "user_06", "name": "Eitan Rosen", "active_prescriptions": []},
    {"id": "user_07", "name": "Tamar Azulay", "active_prescriptions": ["med_05"]},
    {"id": "user_08", "name": "Yossi Peretz", "active_prescriptions": []},
    {"id": "user_09", "name": "Ruth Cohen", "active_prescriptions": ["med_03", "med_05"]},
    {"id": "user_10", "name": "Galit Nave", "active_prescriptions": []},
]

INTERACTIONS = [
    {
        "med_1_id": "med_02",
        "med_2_id": "med_05",
        "severity": "Moderate",
        "description": "Concomitant use may increase risk of muscle-related side effects; monitor patient and consult physician.",
    },
    {
        "med_1_id": "med_03",
        "med_2_id": "med_05",
        "severity": "High",
        "description": "Potential to elevate plasma concentrations; combination should be supervised by a physician.",
    },
    {
        "med_1_id": "med_01",
        "med_2_id": "med_02",
        "severity": "Moderate",
        "description": "Taking multiple analgesics simultaneously can increase risk of side effects; avoid duplicate therapy unless advised by a clinician.",
    },
]


def create_tables(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS medications (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            active_ingredient TEXT NOT NULL,
            dosage_instructions TEXT NOT NULL,
            requires_prescription BOOLEAN NOT NULL,
            stock_quantity INTEGER NOT NULL
        );
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            active_prescriptions TEXT NOT NULL
        );
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS interactions (
            med_1_id TEXT NOT NULL,
            med_2_id TEXT NOT NULL,
            severity TEXT NOT NULL,
            description TEXT NOT NULL,
            UNIQUE(med_1_id, med_2_id)
        );
        """
    )


def clear_tables(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM medications;")
    conn.execute("DELETE FROM users;")
    conn.execute("DELETE FROM interactions;")


def insert_medications(conn: sqlite3.Connection, rows: Iterable[dict]) -> None:
    conn.executemany(
        """
        INSERT INTO medications (
            id, name, active_ingredient, dosage_instructions, requires_prescription, stock_quantity
        ) VALUES (:id, :name, :active_ingredient, :dosage_instructions, :requires_prescription, :stock_quantity);
        """,
        rows,
    )


def insert_users(conn: sqlite3.Connection, rows: Iterable[dict]) -> None:
    prepared = [
        {
            "id": row["id"],
            "name": row["name"],
            "active_prescriptions": json.dumps(row["active_prescriptions"]),
        }
        for row in rows
    ]
    conn.executemany(
        """
        INSERT INTO users (id, name, active_prescriptions)
        VALUES (:id, :name, :active_prescriptions);
        """,
        prepared,
    )


def insert_interactions(conn: sqlite3.Connection, rows: Iterable[dict]) -> None:
    conn.executemany(
        """
        INSERT OR IGNORE INTO interactions (med_1_id, med_2_id, severity, description)
        VALUES (:med_1_id, :med_2_id, :severity, :description);
        """,
        rows,
    )


def init_db(db_path: Path = DB_PATH) -> Path:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        create_tables(conn)
        clear_tables(conn)
        insert_medications(conn, MEDICATIONS)
        insert_users(conn, USERS)
        insert_interactions(conn, INTERACTIONS)
        conn.commit()
    return db_path


def main() -> None:
    path = init_db()
    print(f"Database initialized at {path}")


if __name__ == "__main__":
    main()
