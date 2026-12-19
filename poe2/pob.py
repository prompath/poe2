"""Run Path of Building headless and return its numbers."""
import base64
import json
import subprocess
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POB = ROOT / "vendor/PathOfBuilding-PoE2"
LUAJIT = ROOT / "vendor/luajit/src/luajit"
MAX_XML = 20_000_000


class PobError(Exception):
    pass


def decode(code: str) -> str:
    """PoB code or raw XML -> XML."""
    code = code.strip()
    if code.startswith("<"):
        return code
    try:
        raw = base64.urlsafe_b64decode(code + "=" * (-len(code) % 4))
        inflater = zlib.decompressobj()
        xml = inflater.decompress(raw, MAX_XML)  # builds come from strangers: cap the size
        if inflater.unconsumed_tail:
            raise PobError("build is too large")
        xml = xml.decode()
    except (ValueError, zlib.error) as e:
        raise PobError(f"not a Path of Building code: {e}") from e
    if "<PathOfBuilding" not in xml:
        raise PobError("not a Path of Building code")
    return xml


def run(build: str | Path, timeout: int = 120, **job) -> dict:
    """Load a build file and run one job. See pob.lua for the job fields."""
    if not LUAJIT.exists() or not (POB / "src").exists():
        raise PobError("Path of Building is not set up: run ./setup.sh")
    job["xml"] = decode(Path(build).read_text())
    with tempfile.TemporaryDirectory() as tmp:
        job_file, out_file = Path(tmp, "job.json"), Path(tmp, "out.json")
        job_file.write_text(json.dumps(job))
        try:
            proc = subprocess.run(
                [LUAJIT, ROOT / "poe2/pob.lua", job_file, out_file], cwd=POB / "src",
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            raise PobError(f"Path of Building took longer than {timeout}s") from e
        if not out_file.exists():
            raise PobError(f"Path of Building failed:\n{(proc.stderr or proc.stdout)[-2000:]}")
        return json.loads(out_file.read_text())
