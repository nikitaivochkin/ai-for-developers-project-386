"""Generate the frontend SDK and backend models and routes from the same contract."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api"


def generate(target: str, output: Path, *options: str) -> None:
    subprocess.run(
        [
            "uvx",
            "--python",
            sys.executable,
            "--from",
            "openapi-generator-cli[jdk4py]==7.17.0",
            "openapi-generator-cli",
            "generate",
            "-g",
            target,
            "-i",
            str(API / "openapi.json"),
            "-o",
            str(output),
            *options,
        ],
        check=True,
    )


def main() -> None:
    subprocess.run(["npm", "exec", "--", "tsp", "compile", "."], cwd=API, check=True)
    with tempfile.TemporaryDirectory() as temp:
        ts, py = Path(temp) / "ts", Path(temp) / "py"
        generate(
            "typescript-axios",
            ts,
            "--additional-properties=useSingleRequestParameter=true,importFileExtension=.js",
        )
        generate(
            "python-fastapi",
            py,
            "--additional-properties=packageName=generated",
            "-t",
            str(API / "templates/python-fastapi"),
        )

        sdk = ROOT / "frontend/generated"
        backend = ROOT / "backend/generated"
        # The CLI wrapper can exit successfully even when Java failed to start.
        for source in (ts / "api.ts", py / "src/generated/apis/default_api.py"):
            if not source.is_file():
                raise RuntimeError(f"Generator did not produce {source.name}")
        for destination in (sdk, backend):
            if destination.exists():
                shutil.rmtree(destination)
        sdk.mkdir(parents=True)
        for source in ts.glob("*.ts"):
            shutil.copy(source, sdk)
        for folder in ("models", "apis"):
            shutil.copytree(py / "src/generated" / folder, backend / folder)


if __name__ == "__main__":
    main()
