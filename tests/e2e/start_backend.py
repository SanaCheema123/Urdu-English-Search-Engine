import os
import sys
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from backend.app.main import create_app


database_path = os.environ["SEARCH_E2E_DB_PATH"]
app = create_app(db_path=database_path)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("SEARCH_E2E_API_PORT", "8765")), log_level="warning")
