import json
import os
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from twiggy.contracts import TOOLS, Result

from scripts import smoke

RELEASE = "fabf1850ced1"
ORIGIN = "https://demo.invalid"
PRIVATE = "private-test-marker"


def test_help_does_not_require_a_target(tmp_path):
    proc = subprocess.run(
        [sys.executable, str(Path(smoke.__file__).resolve()), "--help"],
        cwd=tmp_path,
        env=dict(os.environ, PUBLIC_ORIGIN="unconfigured"),
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0 and not proc.stderr
    assert "--release" in proc.stdout and RELEASE in proc.stdout
    assert "simulated" in proc.stdout


def test_invalid_targets_rejected_before_network_or_secret_echo(monkeypatch, capsys):
    monkeypatch.setattr(smoke.httpx, "AsyncClient", lambda **_: pytest.fail("network"))
    for argv in [
        [],
        ["demo.invalid"],
        ["http://demo.invalid"],
        ["http://localhost:65536"],
        [f"https://{PRIVATE}@demo.invalid"],
        [f"{ORIGIN}/mcp"],
        [f"{ORIGIN}?token={PRIVATE}"],
        [f"{ORIGIN}#{PRIVATE}"],
        [ORIGIN, "--release", PRIVATE],
        [ORIGIN, "--release", PRIVATE, "--release", RELEASE],
    ]:
        with pytest.raises(SystemExit) as error:
            smoke.main(argv)
        assert error.value.code == 2
        capture = capsys.readouterr()
        assert (
            not capture.out and "usage:" in capture.err and PRIVATE not in capture.err
        )


def test_working_snapshot_matches_the_server():
    schema = json.loads(Path("artifacts/tools.json").read_bytes())
    assert schema["inputs"] == {
        name: model.model_json_schema() for name, (model, _) in TOOLS.items()
    }
    assert schema["shared_output"] == Result.model_json_schema()


def transport(monkeypatch, release, tools=None):
    requests = []

    def respond(request):
        requests.append(request.url.path)
        if request.url.path == "/ready":
            return httpx.Response(
                200,
                json=dict(
                    ready=True,
                    simulated=True,
                    model="available",
                    release=next(release) if not isinstance(release, str) else release,
                    token=PRIVATE,
                    host=PRIVATE,
                ),
            )
        if request.url.path == "/api/eval/token":
            return httpx.Response(200, json={"token": PRIVATE})
        assert request.url.path == "/mcp"
        if "authorization" not in request.headers:
            return httpx.Response(403 if "origin" in request.headers else 401)
        assert request.headers["authorization"] == f"Bearer {PRIVATE}"
        body = json.loads(request.content)
        method = body["method"]
        if method == "notifications/initialized":
            return httpx.Response(202)
        if method == "initialize":
            result = dict(
                protocolVersion="2025-11-25",
                serverInfo={"name": "demo", "version": "1"},
                capabilities={"tools": {}},
            )
        else:
            assert method == "tools/list"
            result = {"tools": tools}
        return httpx.Response(
            200, json={"jsonrpc": "2.0", "id": body["id"], "result": result}
        )

    client = httpx.AsyncClient
    monkeypatch.setattr(
        smoke.httpx,
        "AsyncClient",
        lambda **kw: client(transport=httpx.MockTransport(respond), **kw),
    )
    return requests


@pytest.mark.parametrize(
    "commit",
    [
        "fabf1850ced18295134e91f5882819c4d385987c",
        "dcf65778471188095e37f7bef613ce459df0c9d8",
    ],
)
def test_pinned_release_checked_before_any_post(monkeypatch, capsys, commit):
    pin = commit[:12]
    if os.getenv("CHECK_PREVIOUS_RELEASE") != "1":
        # CI checkouts can be shallow. Use a local fixture for the pinned Git read.
        fixture = Path("artifacts/tools.json").read_bytes()

        def git(args, **kwargs):
            assert f"{commit}:artifacts/tools.json" in args
            assert kwargs["timeout"] > 0
            return fixture

        monkeypatch.setattr(subprocess, "check_output", git)
        monkeypatch.setattr(smoke, "RELEASE_DIGEST", sha256(fixture).hexdigest())
    requests = transport(monkeypatch, "ab130c93cb00")
    assert smoke.main([ORIGIN, "--release", pin]) == 1
    assert requests == ["/ready"]
    capture = capsys.readouterr()
    assert not capture.out and PRIVATE not in capture.err
    evidence = json.loads(capture.err)
    assert evidence["release"] == "ab130c93cb00"
    assert evidence["expected_release"] == pin
    assert evidence["schema_source"].startswith(pin)
    assert "release" in evidence["error"]


@pytest.mark.parametrize("after", ["local", RELEASE])
def test_gate_rechecks_the_serving_version_after_transactions(
    monkeypatch, capsys, after
):
    requests = transport(monkeypatch, iter(["local", after]))

    async def simulated_checks(base, snapshot, receipt):
        assert base == "http://127.0.0.1:8000"
        assert "request_id" in snapshot["inputs"]["add_to_cart"]["properties"]
        receipt["checks"].append("test only")

    monkeypatch.setattr(smoke, "transactions", simulated_checks)
    assert smoke.main(["http://127.0.0.1:8000/"]) == int(after != "local")
    assert requests == ["/ready", "/mcp", "/mcp", "/ready"]
    capture = capsys.readouterr()
    assert PRIVATE not in capture.out + capture.err
    if after == "local":
        evidence = json.loads(capture.out)
        assert not capture.err and evidence["checks"][-1] == "test only"
        assert evidence["target"] == "http://127.0.0.1:8000"
    else:
        assert not capture.out and "release mismatch" in capture.err


def test_corrupt_pin_cannot_fall_back_to_working_copy(monkeypatch, capsys):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: b"{}")
    requests = transport(monkeypatch, RELEASE)
    assert smoke.main([ORIGIN, "--release", RELEASE]) == 1
    assert not requests
    assert "digest" in capsys.readouterr().err


def test_sdk_reports_schema_fields_without_disclosing_payloads(monkeypatch, capsys):
    raw = Path("artifacts/tools.json").read_bytes()
    schema = json.loads(raw)
    inputs = schema["inputs"]
    del inputs["add_to_cart"]["properties"]["request_id"]
    inputs["view_cart"]["additionalProperties"] = 0  # False == 0 in Python
    inputs["clear_cart"]["properties"][PRIVATE] = {}
    tools = [
        dict(name=name, inputSchema=value, outputSchema=schema["shared_output"])
        for name, value in inputs.items()
    ]
    tools[0]["outputSchema"] = schema["shared_output"] | {"title": PRIVATE}
    transport(monkeypatch, RELEASE, tools)
    assert smoke.main([ORIGIN + "/"]) == 1
    capture = capsys.readouterr()
    assert not capture.out and PRIVATE not in capture.err
    evidence = json.loads(capture.err)
    assert evidence["host"] == "demo.invalid" and evidence["release"] == RELEASE
    assert evidence["schema_source"] == "artifacts/tools.json"
    assert evidence["schema_sha256"] == sha256(raw).hexdigest()
    assert evidence["dependencies"]["mcp"] == version("mcp")
    assert "add_to_cart.properties.request_id" in evidence["error"]
    assert "view_cart.additionalProperties" in evidence["error"]
    assert "clear_cart.properties" in evidence["error"]
    assert "search_restaurants.title" in evidence["error"]


def test_duplicate_tool_names_fail_even_if_schemas_match():
    schema = json.loads(Path("artifacts/tools.json").read_bytes())
    tools = [
        SimpleNamespace(name=k, inputSchema=v, outputSchema=schema["shared_output"])
        for k, v in schema["inputs"].items()
    ]
    smoke.check_tools(tools, schema)
    with pytest.raises(ValueError, match="duplicate"):
        smoke.check_tools([*tools, tools[0]], schema)


def test_candidate_schema_changes_are_limited_to_reviewed_extensions():
    """Compare against the canonical JSON digest of dcf657784711:artifacts/tools.json."""
    snapshot = json.loads((smoke.ROOT / smoke.SCHEMA).read_bytes())
    for tool in ("add_to_cart", "replace_cart_item", "remove_from_cart", "clear_cart"):
        field = "request_id" if tool == "add_to_cart" else "expected_revision"
        schema = snapshot["inputs"][tool]
        assert field not in schema.get("required", [])
        assert schema["properties"].pop(field)["default"] is None
    clear = snapshot["inputs"]["clear_cart"]
    assert clear["title"] == "RevisionCheck"
    clear["title"] = "Input"
    canonical = json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode()
    assert (
        sha256(canonical).hexdigest()
        == "06785b88f9fe11bf7e69c1e17dadfc7b7455ead9510d5c645f2a4e77a49ebf56"
    )
