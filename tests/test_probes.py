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
