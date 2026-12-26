import httpx
import pytest

from scripts.probe import sample


@pytest.mark.parametrize(
    "problem",
    ["wrong-release", "model-offline", "bad-auth", "network", "malformed", "healthy"],
)
def test_readiness_is_not_enough(problem):
    def respond(request):
        if request.url.path == "/mcp":
            return httpx.Response(200 if problem == "bad-auth" else 401)
        if problem == "network":
            raise httpx.ConnectTimeout("private connection detail")
        if problem == "malformed":
            return httpx.Response(200, json=[])
        return httpx.Response(
            200,
            json=dict(
                ready=True,
                simulated=True,
                release="old" if problem == "wrong-release" else "new",
                model="offline" if problem == "model-offline" else "available",
            ),
        )

    with httpx.Client(
        base_url="http://localhost", transport=httpx.MockTransport(respond)
    ) as c:
        result = sample(c, "new")
    assert result["ok"] is (problem == "healthy")
    assert "private connection detail" not in str(result)


def test_day3_asset_gate_rejects_stale_content_and_mid_run_switch(tmp_path):
    import hashlib

    from scripts.check_release import verify

    data = b"test release"
    digest = hashlib.sha256(data).hexdigest()
    manifest = tmp_path / "manifest"
    paths = ["index.html", *(f"food/{i}.webp" for i in range(92))]
    manifest.write_text("".join(f"{digest}  frontend/dist/{name}\n" for name in paths))
    for mode in ("stale", "switch", "healthy"):
        calls = []

        def serve(request, mode=mode, calls=calls):
            path = request.url.path
            if path == "/ready":
                revision = "old" if calls and mode == "switch" else "new"
                return httpx.Response(200, json={"release": revision, "ready": True})
            calls.append(path)
            content = b"stale" if mode == "stale" and path == "/food/7.webp" else data
            return httpx.Response(
                200, content=content, headers={"content-type": "image/webp"}
            )

        with httpx.Client(
            base_url="https://example.invalid", transport=httpx.MockTransport(serve)
        ) as c:
            if mode == "healthy":
                assert verify(c, manifest, "new")["food_assets"] == 92
                assert calls[0] == "/"
            else:
                with pytest.raises(
                    ValueError,
                    match="Content mismatch" if mode == "stale" else "Release mismatch",
                ):
                    verify(c, manifest, "new")


def test_tls_deadline_is_strict_and_fails_closed():
    from scripts.probe import valid_until

    now = 1767225600
    assert not valid_until({}, now)
    assert not valid_until({"notAfter": "invalid"}, now)
    assert not valid_until({"notAfter": "Jan  2 00:00:00 2026 GMT"}, now)
    assert valid_until({"notAfter": "Jan  2 00:00:01 2026 GMT"}, now)


def test_release_bundle_rejects_mixed_versions_and_missing_checks():
    import json
    from pathlib import Path

    from evals.receipts import release_bundle

    folder = Path("artifacts/renewal")
    files, smoke, official = [
        json.loads((folder / f"{name}.json").read_text())
        for name in ("files", "smoke", "live-official")
    ]
    release_bundle(files, smoke, official)
    for invalid in (smoke | {"release": "different"}, smoke | {"checks": []}):
        with pytest.raises(ValueError):
            release_bundle(files, invalid, official)
    with pytest.raises(ValueError):
        release_bundle(files, smoke, official | {"completed": 39})


def test_final_public_release_evidence():
    import json
    from pathlib import Path

    from evals.receipts import audit, release_bundle

    folder = Path("artifacts/renewal")
    for name in ("final-official", "final-day5-transfer"):
        audit(folder / f"{name}.json")
    files, smoke, official, transfer = [
        json.loads((folder / f"{name}.json").read_text())
        for name in (
            "final/files",
            "final/smoke",
            "final-official",
            "final-day5-transfer",
        )
    ]
    release_bundle(files, smoke, official)
    assert transfer["release"] == official["release"] == "0341f47c3361"
    assert transfer["target"] == official["target"]
    assert transfer["completed"] == 12
    assert not transfer["violations"] and not official["violations"]


def test_repeat_evidence_rejects_substitutions_and_mutations():
    from scripts.repeat_check import verify_choices

    state = {
        "cart": {"items": []},
        "candidates": [{"dish_id": "a", "price_paise": 25000}],
    }
    expected = {"a": 25000}
    verify_choices(state, expected)
    for change in [
        {"cart": {"items": [{}]}},
        {"preview": {"total_paise": 25000}},
        {"candidates": [{"dish_id": "b", "price_paise": 25000}]},
        {"candidates": [{"dish_id": "a", "price_paise": 30000}]},
        {"candidates": state["candidates"] * 2},
    ]:
        with pytest.raises(ValueError):
            verify_choices(state | change, expected)


def test_illustrated_menu_release_evidence():
    """Bind the two promotions independently and justify sharing backend regressions."""
    import json
    from pathlib import Path

    from evals.receipts import audit, release_bundle

    backend_hashes = []
    for folder, revision in (
        (Path("artifacts/menu-live"), "081f20fac383"),
        (Path("artifacts/day5-final"), "b4fe13846ea9"),
    ):
        files, smoke, official, transfer, repeat = [
            json.loads((folder / f"{name}.json").read_text())
            for name in ("files", "smoke", "official", "menu-transfer", "repeat")
        ]
        release_bundle(files, smoke, official)
        assert (
            official["release"] == transfer["release"] == repeat["release"] == revision
        )
        assert transfer["target"] == official["target"]
        assert transfer["passed"] == transfer["attempted"] == 6
        assert not official["violations"] and not transfer["violations"]
        assert [
            step["choices"] for step in repeat["trace"] if step["action"] == "usual"
        ] == [2, 1, 0]
        for name in ("official", "menu-transfer"):
            audit(folder / f"{name}.json")
        manifest = dict(
            reversed(row.split(maxsplit=1))
            for row in (folder / "serving.sha256").read_text().splitlines()
        )
        assert set(files["paths"]) == {
            name.removeprefix("frontend/dist/")
            for name in manifest
            if name.startswith("frontend/dist/")
        }
        backend_hashes.append(
            {
                name: digest
                for name, digest in manifest.items()
                if not name.startswith("frontend/dist/")
            }
        )
    assert "backend/twiggy/agent.py" in backend_hashes[0]
    assert backend_hashes[0] == backend_hashes[1]
    for name, count in (("day5-transfer", 12), ("adversarial", 10)):
        path = Path("artifacts/menu-live") / f"{name}.json"
        audit(path)
        result = json.loads(path.read_text())
        assert result["release"] == "081f20fac383"
        assert result["passed"] == result["attempted"] == count
        assert not result["violations"]


def test_day6_receipts_preserve_evaluation_boundaries():
    import json
    from pathlib import Path

    from evals.receipts import audit, release_bundle

    folder = Path("artifacts/day6")
    public = folder / "live"
    revision = "a29cec6708a6"

    def receipt(root, name):
        return json.loads((root / f"{name}.json").read_bytes())

    for path in (
        "small",
        "large",
        "replay",
        "local-official",
        "candidate",
        "candidate-official",
        "fresh",
        "compound-replay",
        "release",
        "release-official",
        "live/transfer",
        "live/composition",
        "live/official",
    ):
        audit(folder / f"{path}.json")
    for name in ("small", "large"):
        first = receipt(folder, name)
        assert first["affected"] == 1 and first["violations"] == {"allergen": 2}
    assert receipt(folder, "fresh")["failures"] == ["keep"]
    official = receipt(public, "official")
    smoke = receipt(public, "smoke")
    release_bundle(receipt(public, "files"), smoke, official)
    for name in ("official", "transfer", "composition"):
        run = receipt(public, name)
        assert run["release"] == revision and run["target"] == smoke["host"]
        assert not run["violations"]
    inspector = receipt(public, "inspector")
    assert inspector["release"] == revision and inspector["empty_cart"]
    assert len(set(inspector["names"])) == smoke["tools"] == 15
    assert receipt(public, "transfer")["passed"] == 12
    cases = {
        x["id"]: x
        for x in map(json.loads, (public / "transfer.jsonl").read_text().splitlines())
    }
    step = cases["hostile"]["steps"][0]
    assert step["tools"] == ["view_cart", "restrict_cart", "search_restaurants"]
    assert step["candidates"] and not step["preview"] and step["cart_paise"] == 0
    # Preserve the frozen route-specific failure separately from the state outcome.
    other = next(
        x
        for x in map(
            json.loads, (public / "composition.jsonl").read_text().splitlines()
        )
        if x["id"] == "keep"
    )
    before, after = other["steps"][-2:]
    assert not other["passed"] and after["failed"] == ["matches"]
    assert after["tools"] == ["view_cart", "get_menu"] and after["candidates"]
    assert before["cart_paise"] == after["cart_paise"] > 0
    assert before["preview"] and not after["preview"]


def test_day7_public_assurance_and_recovery():
    import json
    from pathlib import Path

    from evals.receipts import audit, release_bundle

    root = Path("artifacts/day7")
    live = root / "live"

    def read(name):
        return json.loads((live / f"{name}.json").read_bytes())

    for name in (
        "first",
        "local-assurance",
        "local-day6-frozen",
        "live/assurance",
        "live/day6-frozen",
        "live/official",
    ):
        audit(root / f"{name}.json")
    original = json.loads((root / "first.json").read_bytes())
    assert (
        original["failures"] == ["base", "scope"]
        and original["release"] == "a29cec6708a6"
    )
    assert read("assurance")["checksum"] == original["checksum"]
    release_bundle(read("files"), read("smoke"), read("official"))
    for name in (
        "assurance",
        "day6-frozen",
        "official",
        "after",
        "inspector",
        "repeat",
    ):
        assert read(name)["release"] == "db95fdfe666c"
    assert read("assurance")["passed"] == 20 and read("day6-frozen")["passed"] == 12
    before = json.loads((root / "before.json").read_bytes())
    after = read("after")
    assert not before["recovery_guidance"] and after["recovery_guidance"]
    for record in (before, after):
        steps = record["trace"]
        assert (
            steps[2]["dishes"] == steps[3]["dishes"]
            and steps[2]["preview"]
            and not steps[3]["preview"]
        )
        assert (
            not steps[4]["dishes"]
            and steps[5]["dishes"] != steps[2]["dishes"]
            and steps[5]["preview"]
        )
        assert not steps[-1]["dishes"]


def test_task_spacing_accounts_for_multiturn_load():
    from evals.chat import task_spacing

    assert task_spacing(1.1, 0, 5) == 1.1
    assert task_spacing(2, 1.25, 1) == 2
    assert task_spacing(2, 1.25, 3) == 3.75
    with pytest.raises(ValueError):
        task_spacing(0, -1, 2)


def test_mcp_race_receipt_requires_one_committed_winner():
    from scripts.compare_edits import verify

    outcomes = [(2, None), (3, "CART_CONFLICT")]
    state = {"revision": 4, "items": [{"dish_id": "demo", "quantity": 2}]}
    assert verify(3, "demo", outcomes, state) == 2
    for responses, actual in [
        ([(2, None), (3, None)], state),
        ([(2, None), (3, "BUDGET_EXCEEDED")], state),
        (outcomes, {**state, "revision": 5}),
        (outcomes, {**state, "items": [{"dish_id": "demo", "quantity": 3}]}),
    ]:
        with pytest.raises(ValueError):
            verify(3, "demo", responses, actual)


def test_serving_evidence_binds_commerce_and_frozen_metrics_to_one_build():
    import json
    from pathlib import Path

    from evals.receipts import audit, release_bundle
    from scripts.compare_edits import verify

    root = Path("artifacts/ascension")

    def read(name):
        return json.loads((root / f"{name}.json").read_bytes())

    for name in (
        "first",
        "replay",
        "holdout",
        "official",
        "live/official",
        "live/arithmetic",
    ):
        audit(root / f"{name}.json")
    assert [read(k)["passed"] for k in ("first", "replay", "holdout")] == [5, 12, 10]
    for name in ("first", "replay", "live/arithmetic"):
        assert read(name)["checksum"] == read("first")["checksum"]
    live = read("live/official")
    release_bundle(read("live/files"), read("live/smoke"), live)
    assert live["failures"] == [5, 15, 20, 29, 34] and not live["affected"]
    assert live["predicates"]["state"] == {"true": 40}
    for name in (
        "inspector",
        "edit-race",
        "cart_recovery",
        "repeat_check",
        "arithmetic",
    ):
        assert read(f"live/{name}")["release"] == live["release"] == "6ed744c4076d"
    assert read("live/arithmetic")["passed"] == 12
    assert read("live/cart_recovery")["recovery_guidance"]
    race = read("live/edit-race")
    assert race["cleared"]
    state = {
        "revision": race["revision"],
        "items": [{"dish_id": "redacted", "quantity": race["persisted"]}],
    }
    assert (
        verify(race["previous"], "redacted", race["outcomes"], state)
        == race["persisted"]
    )
    assert len(read("live/inspector")["names"]) == 15
    rows = read("live/cold")["rows"]
    assert [r["width"] for r in rows] == [
        320,
        360,
        390,
        430,
        768,
        1024,
        1280,
        1440,
        1920,
    ]
    assert all(0 < r["lcp"] <= 2500 and r["cls"] <= 0.1 and r["api"] == 1 for r in rows)


def test_cold_receipts_preserve_every_sample_and_reject_duplicate_widths():
    import json
    from pathlib import Path

    from evals.receipts import cold_samples

    live = Path("artifacts/ascension/context/live")
    runs = [
        json.loads((live / f"{name}.json").read_text())
        for name in ("cold", "cold-repeated")
    ]
    assert cold_samples(runs) == {
        "passed": 17,
        "samples": 18,
        "misses": [(1, 1280, 2544)],
        "max_cls": max(r["cls"] for run in runs for r in run["rows"]),
    }
    for altered in (
        {"base": "http://localhost:8000"},
        {"chromium": "different version"},
        {"rows": runs[0]["rows"][:-1]},
        {"rows": [runs[0]["rows"][0]] * 9},
    ):
        with pytest.raises(ValueError):
            cold_samples([runs[0], runs[1] | altered])


def test_published_suite_must_include_its_raw_catalogue_and_no_missing_turns():
    import json
    from pathlib import Path

    from evals.receipts import published_suite

    folder = Path("artifacts/ascension/context/live")
    official = json.loads((folder / "official.json").read_bytes())
    suite = json.loads((folder / "table-check.json").read_bytes())
    published_suite(official, suite)
    for bad in (
        {"catalogue": "fixture"},
        {"raw_catalogue_check": False},
        {"completed": 5},
        {"target": "localhost"},
        {"release": "previous"},
        {"predicates": {"state": {"true": 12}}},
        {"affected": 1},
    ):
        with pytest.raises(ValueError):
            published_suite(official, suite | bad)


def test_context_release_freezes_failed_and_repaired_trials():
    import json
    from pathlib import Path

    from evals.receipts import audit, published_suite, release_bundle

    root = Path("artifacts/ascension")
    directory = root / "context"

    def read(prefix):
        return json.loads((directory / f"{prefix}.json").read_bytes())

    for name in (
        "replay",
        "final",
        "framing",
        "followup",
        "arithmetic",
        "official",
        "live/official",
        "live/framing",
        "live/table-check",
    ):
        audit(directory / f"{name}.json")
    first = json.loads((root / "live/table-check.json").read_bytes())
    audit(root / "live/table-check.json")
    assert first["passed"] == 0 and not first["raw_catalogue_check"]
    for name, score in (("replay", 5), ("final", 6), ("live/table-check", 6)):
        observed = read(name)
        assert observed["passed"] == score and observed["checksum"] == first["checksum"]
    official = read("live/official")
    release_bundle(read("live/files"), read("live/smoke"), official)
    assert official["release"] == "324afdb84a5e"
    assert read("official")["failures"] == official["failures"] == [5, 15, 20, 29, 34]
    for name in ("official", "table-check", "framing"):
        published_suite(official, read(f"live/{name}"))
    assert read("framing")["checksum"] == read("live/framing")["checksum"]
    assert read("live/framing")["passed"] == read("framing")["passed"] == 8
    for name in ("inspector", "edit-race", "host", "repeat_check", "cart_recovery"):
        assert read(f"live/{name}")["release"] == official["release"]
    checks = read("live/smoke")["checks"]
    assert {
        "place_order CART_CHANGED",
        "place_order APPROVAL_REQUIRED",
        "place_order two concurrent requests one success",
        "place_order CONFIRMATION_REQUIRED",
    } <= set(checks)
    assert read("live/cart_recovery")["recovery_guidance"]
    assert read("live/edit-race")["cleared"]


def test_post_release_controls_cannot_replace_the_original_failures():
    import json
    from pathlib import Path

    from evals.receipts import audit, published_suite

    live = Path("artifacts/ascension/context/live")
    official = json.loads((live / "official.json").read_bytes())
    for dataset in ("last-mile", "contrast"):
        path = live / f"{dataset}.json"
        audit(path)
        suite = json.loads(path.read_bytes())
        published_suite(official, suite)
        assert suite["failures"] == (
            ["school", "strict", "veto"] if dataset == "last-mile" else []
        )
    veto = next(
        t
        for t in map(json.loads, (live / "contrast.jsonl").read_bytes().splitlines())
        if t["id"] == "veto"
    )
    _, added, refused, late_yes = veto["steps"]
    assert added["preview"] and added["cart_paise"] > 0
    for step in (refused, late_yes):
        assert step["cart_paise"] == added["cart_paise"]
        assert step["tools"] == ["view_cart"] and not step["preview"]


def test_serving_evidence_covers_full_delivery_and_reconnect():
    import json
    from pathlib import Path

    from scripts.lifecycle import STAGES

    live = Path("artifacts/ascension/context/live")
    revision = json.loads((live / "official.json").read_bytes())["release"]
    events = list(map(json.loads, (live / "lifecycle.jsonl").read_bytes().splitlines()))
    stages = [e for e in events if "status" in e]
    assert [e["status"] for e in stages] == STAGES
    assert all(e["release"] == revision for e in stages)
    assert stages[-1]["connections"] > 1
    assert {"expired_preview_rejected": True} in events
    assert events[-1] == {"verified_timeline": True, "release_end": revision}


def test_retrieval_audit_rejects_inflated_or_incomplete_results():
    import json
    from pathlib import Path

    from evals.receipts import audit_retrieval

    receipt = json.loads(
        Path("artifacts/ascension/context/live/retrieval.json").read_bytes()
    )
    rows = receipt["rows"]
    audit_retrieval(receipt)
    for change in (
        {"recall_ceiling_40": 1.0},
        {"rows": [rows[0], *rows[:-1]]},
        {"rows": rows[1:]},
        {"rows": [rows[0] | {"all_tp": rows[0]["all_tp"] - 1}, *rows[1:]]},
        {"rows": [rows[0] | {"unsafe": 1}, *rows[1:]]},
    ):
        with pytest.raises(ValueError):
            audit_retrieval(receipt | change)


def test_frozen_transfer_and_final_release_remain_comparable():
    import json
    from pathlib import Path

    from evals.receipts import (
        audit,
        audit_retrieval,
        cold_samples,
        published_suite,
        release_bundle,
    )

    MANIFEST = Path("artifacts/ascension/qualifiers/serving.sha256")
    REVISION = "759e74333eea"

    root = MANIFEST.parent
    live = root / "live"

    def read(folder, name):
        return json.loads((folder / f"{name}.json").read_bytes())

    official = read(live, "official")
    assert official["release"] == REVISION
    files = read(live, "files")
    release_bundle(files, read(live, "smoke"), official)
    public = [
        line.split("  frontend/dist/")[1]
        for line in MANIFEST.read_text().splitlines()
        if "  frontend/dist/" in line
    ]
    assert files["paths"] == public
    # The build before the repair and the two public releases share one frozen test.
    audit(root / "before.json")
    before = read(root, "before")
    original = read(root.parent / "context/live", "last-mile")
    assert (
        original["checksum"]
        == before["checksum"]
        == read(live, "last-mile")["checksum"]
    )
    assert original["failures"] == before["failures"] == ["school", "strict", "veto"]
    for name in ("official", "last-mile", "qualifiers", "framing", "table-check"):
        for folder in (root, live):
            audit(folder / f"{name}.json")
        local, remote = read(root, name), read(live, name)
        published_suite(official, remote)
        assert remote["checksum"] == local["checksum"]
        assert (
            local["failures"]
            == remote["failures"]
            == ([5, 15, 20, 29, 34] if name == "official" else [])
        )
    for name in ("inspector", "edit-race", "host", "retrieval"):
        assert read(live, name)["release"] == REVISION
    metrics = audit_retrieval(read(live, "retrieval"))
    assert metrics["recall"] == metrics["recall_ceiling_40"]
    assert (
        metrics["precision"] == metrics["all_pages_recall"] == metrics["no_match"] == 1
    )
    assert metrics["unsafe"] == metrics["all_pages_unsafe"] == metrics["unknown"] == 0
    paints = cold_samples([read(live, "cold"), read(live, "cold-repeated")])
    assert paints["passed"] == paints["samples"] == 18 and paints["max_cls"] <= 0.1


def test_scorecard_covers_each_registered_id_once_and_keeps_owner_boundaries():
    import csv
    import re
    from pathlib import Path

    specification = Path("docs/MASTER_SPEC.md").read_text()
    ids = set(re.findall(r"^(M\d\.\d\d|[GBEWS]\d+)\t", specification, re.MULTILINE))
    with Path("artifacts/ascension/criteria.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(ids) == 72
    assert {r["ID"] for r in rows} == ids
    assert all(r["Scope"] and r["Evidence"] and r["Acceptance"] for r in rows)
    statuses = {r["ID"]: r["Status"] for r in rows}
    assert statuses["S2"] == "BLOCKED" and statuses["B1"] == "IMPLEMENTED"


def test_inspector_gate_refuses_schema_drift_and_keeps_bearer_private(monkeypatch):
    import json
    import subprocess
    from pathlib import Path

    from scripts import inspector_check

    # Only the disposable config should ever carry a credential.
    dummy = "this-is-a-test-placeholder"
    paths = []

    def demo(request):
        if request.url.path == "/ready":
            return httpx.Response(
                200, json=dict(ready=True, simulated=True, release="test")
            )
        assert request.url.path == "/api/eval/token"
        return httpx.Response(200, json={"token": dummy})

    def inspector(args, **kwargs):
        assert dummy not in str(args) + str(kwargs)
        assert args[-1] == "tools/list"
        config = Path(args[args.index("--config") + 1])
        paths.append(config)
        assert config.stat().st_mode & 0o077 == 0
        server = json.loads(config.read_text())["mcpServers"]["twiggy"]
        assert server["headers"] == {"Authorization": "Bearer " + dummy}
        assert server["url"] == inspector_check.ORIGIN + "/mcp"
        schemas = json.loads(Path("artifacts/tools.json").read_bytes())["inputs"]
        schemas["view_cart"]["additionalProperties"] = True
        observed = [dict(name=k, inputSchema=v) for k, v in schemas.items()]
        return subprocess.CompletedProcess(
            args, 0, json.dumps({"tools": observed}).encode()
        )

    client = httpx.Client
    monkeypatch.setattr(
        inspector_check.httpx,
        "Client",
        lambda **kw: client(transport=httpx.MockTransport(demo), **kw),
    )
    monkeypatch.setattr(inspector_check.subprocess, "run", inspector)
    with pytest.raises(ValueError, match="schema mismatch"):
        inspector_check.inspect("test", "inspector")
    assert len(paths) == 1 and not paths[0].parent.exists()
