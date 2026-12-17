import os
import sys
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from kicktipp_bot.core.login_alert import (  # noqa: E402
    LOGIN_FAILED, LOGIN_RECOVERED, LoginAlert)
from kicktipp_bot.core.notifications import NotificationManager  # noqa: E402


def _events(notifier):
    return [c.args[0] for c in notifier.send_alert.call_args_list]


def test_failure_is_reported_once_per_outage():
    alert, notifier = LoginAlert(), MagicMock()
    for _ in range(5):
        alert.report_failure(notifier, "cookie rejected")
    assert _events(notifier) == [LOGIN_FAILED]


def test_recovery_is_reported_once_and_rearms():
    alert, notifier = LoginAlert(), MagicMock()
    alert.report_failure(notifier, "x")
    alert.report_success(notifier)
    alert.report_success(notifier)
    alert.report_failure(notifier, "y")
    assert _events(notifier) == [LOGIN_FAILED, LOGIN_RECOVERED, LOGIN_FAILED]


def test_success_without_failure_sends_nothing():
    alert, notifier = LoginAlert(), MagicMock()
    alert.report_success(notifier)
    notifier.send_alert.assert_not_called()


def test_send_alert_posts_event_to_webhook():
    with patch("kicktipp_bot.core.notifications.Config") as cfg, \
            patch("kicktipp_bot.core.notifications.requests.post") as post:
        cfg.ZAPIER_URL = None
        cfg.NTFY_URL = None
        cfg.WEBHOOK_URL = "http://ha.local/api/webhook/x"
        cfg.GROUP_NOTIFICATIONS = False
        NotificationManager().send_alert(LOGIN_FAILED, "t", "m")
    post.assert_called_once()
    payload = post.call_args.kwargs["json"]
    assert payload["event"] == LOGIN_FAILED
    assert payload["title"] == "t" and payload["message"] == "m"


def test_send_alert_survives_webhook_error():
    with patch("kicktipp_bot.core.notifications.Config") as cfg, \
            patch("kicktipp_bot.core.notifications.requests.post",
                  side_effect=RuntimeError("down")):
        cfg.ZAPIER_URL = None
        cfg.NTFY_URL = None
        cfg.WEBHOOK_URL = "http://ha.local/api/webhook/x"
        cfg.GROUP_NOTIFICATIONS = False
        NotificationManager().send_alert(LOGIN_FAILED, "t", "m")
