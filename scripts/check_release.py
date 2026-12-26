"""Cross-check HTTP assets against a trusted Twiggy build manifest."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import httpx

REVISION = "759e74333eea"
MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "artifacts/ascension/qualifiers/serving.sha256"
)


def verify(client: httpx.Client, manifest: Path, revision: str) -> dict:
    def check_revision():
        ready = client.get("/ready").raise_for_status().json()
        if ready.get("release") != revision or ready.get("ready") is not True:
            raise ValueError("Release mismatch or service unavailable")

    check_revision()
    matches = []
    food = 0
    for row in manifest.read_text().splitlines():
        digest, path = row.split(maxsplit=1)
        if not path.startswith("frontend/dist/"):
            continue
        name = path.removeprefix("frontend/dist/")
        if not name or any(p in {"", ".", ".."} for p in name.split("/")):
            raise ValueError("Invalid manifest path")
        result = client.get("/" if name == "index.html" else "/" + name)
        result.raise_for_status()
        if hashlib.sha256(result.content).hexdigest() != digest:
            raise ValueError(f"Content mismatch for {name}")
        if name.startswith("food/"):
            if result.headers.get("content-type") != "image/webp":
                raise ValueError(f"Unexpected media type for {name}")
            food += 1
        matches.append(name)
    if "index.html" not in matches or len(set(matches)) != len(matches) or food != 92:
        raise ValueError("Incomplete or duplicate frontend manifest")
    check_revision()
    return {
        "checked_utc": datetime.now(UTC).isoformat(),
        "release": revision,
        "matched_files": len(matches),
        "food_assets": food,
        "paths": matches,
    }


if __name__ == "__main__":
    with httpx.Client(base_url="https://13.239.133.4", timeout=10) as public:
        print(
            json.dumps(
                verify(
                    public,
                    MANIFEST,
                    REVISION,
                ),
                indent=2,
            )
        )
