import json
from pathlib import Path

from fastapi import APIRouter

router = APIRouter(prefix="/api/menu", tags=["menu"])

MENU_PATH = Path(__file__).resolve().parents[2] / "data" / "menu_tree.json"


@router.get("")
def get_menu():
    return json.loads(MENU_PATH.read_text(encoding="utf-8"))
