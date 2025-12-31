from __future__ import annotations

import os
from importlib import reload
from pathlib import Path

import pytest


def setup_db(tmp_path: Path):
    db_path = tmp_path / "pharmacy.db"
    os.environ["DB_PATH"] = str(db_path)

    from scripts import init_db

    init_db.init_db(db_path)

    # Reload modules to pick up the DB_PATH override
    import backend.config as config
    reload(config)
    import backend.app as app
    reload(app)
    return app


def test_get_medication_details(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.get_medication_details("Acamol")
    assert isinstance(result, dict)
    assert result["id"] == "med_01"
    assert "Paracetamol" in result["active_ingredient"]


def test_check_inventory(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.check_inventory("med_02")
    assert result["med_id"] == "med_02"
    assert result["stock_quantity"] == 90


def test_get_user_prescriptions(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.get_user_prescriptions("user_02")
    assert "med_03" in result["active_prescriptions"]
    assert "med_05" in result["active_prescriptions"]


def test_verify_drug_interaction(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.verify_drug_interaction(["med_02", "med_05"])
    interactions = result.get("interactions")
    assert interactions != "No known interactions"
    assert any(r["severity"] == "Moderate" for r in interactions)


def test_verify_drug_interaction_no_match(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.verify_drug_interaction(["med_01", "med_04"])
    assert result["interactions"] == "No known interactions"


def test_unknown_medication_returns_error(tmp_path: Path):
    app = setup_db(tmp_path)
    result = app.get_medication_details("Unknown")
    assert result == "Medication not found."
