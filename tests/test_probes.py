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
