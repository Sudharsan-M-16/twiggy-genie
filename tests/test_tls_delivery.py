"""No production writes. Exercise the same post-renewal check as the host."""

import ssl
from unittest.mock import MagicMock, patch

import pytest

from deploy.ops import tls_delivery as check

NOW = ssl.cert_time_to_seconds("Dec 27 10:00:00 2026 GMT")
LEAF = b"active certificate"


@pytest.mark.parametrize(
    ("hours", "expected"),
    [(73, "ok"), (48, "warning"), (37, "warning"), (36, "critical"), (-1, "critical")],
)
def test_delivered_expiry_thresholds(hours, expected):
    result = check.assess(LEAF, LEAF, NOW + hours * 3600, NOW)
    assert result["status"] == expected
    assert result["remaining_seconds"] == hours * 3600
    assert result["disk_matches"] is True


def test_graceful_reload_must_converge(monkeypatch, capsys):
    monkeypatch.setattr(check.time, "time", lambda: NOW)
    monkeypatch.setattr(check.time, "sleep", lambda _: None)
    old = (b"stale", NOW + 100 * 3600)
    fresh = (LEAF, NOW + 150 * 3600)
    with (
        patch.object(check, "disk_leaf", return_value=LEAF),
        patch.object(check, "presented", side_effect=[old, fresh]) as tls,
    ):
        assert check.main() == 0
        assert tls.call_count == 2
    assert '"disk_matches": true' in capsys.readouterr().out
    with (
        patch.object(check, "disk_leaf", return_value=LEAF),
        patch.object(check, "presented", return_value=old),
    ):
        assert check.main() != 0
    assert '"disk_matches": false' in capsys.readouterr().out


def test_loopback_handshake_checks_public_ip_and_chain():
    ctx = MagicMock()
    tls = ctx.wrap_socket.return_value.__enter__.return_value
    tls.getpeercert.side_effect = [LEAF, {"notAfter": "Dec 27 10:00:00 2026 GMT"}]
    with (
        patch.object(ssl, "create_default_context", return_value=ctx),
        patch.object(check.socket, "create_connection") as connect,
    ):
        assert check.presented() == (LEAF, NOW)
        assert connect.call_args.args[0] == ("127.0.0.1", 443)
        assert ctx.wrap_socket.call_args.kwargs["server_hostname"] == "13.239.133.4"


@pytest.mark.parametrize(
    "error", [FileNotFoundError, ssl.SSLCertVerificationError, ValueError]
)
def test_error_does_not_disclose_local_diagnostics(monkeypatch, capsys, error):
    monkeypatch.setattr(check.time, "sleep", lambda _: None)
    with (
        patch.object(check, "disk_leaf", return_value=LEAF),
        patch.object(check, "presented", side_effect=error("private details")),
    ):
        assert check.main() != 0
    out = capsys.readouterr().out
    assert "critical" in out and "private details" not in out
