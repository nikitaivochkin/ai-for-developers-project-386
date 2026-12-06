import os
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn

with TemporaryDirectory() as directory:
    os.environ["CALENDAR_DB"] = str(Path(directory) / "calendar.sqlite3")
    uvicorn.run("main:app", app_dir=os.getcwd(), host="127.0.0.1", port=18000)
