"""Notify once when the login starts failing and once when it works again.

The bot retries the login every cycle. Without this, a rejected login
cookie only shows up in the log while the health check stays healthy.
The state lives in the process, so after a container restart the first
failed login is reported again.
"""

import logging

logger = logging.getLogger(__name__)

LOGIN_FAILED = "login_failed"
LOGIN_RECOVERED = "login_recovered"


class LoginAlert:
    """Tracks whether the login is failing and sends one alert per change."""

    def __init__(self):
        self.failing = False

    def report_failure(self, notifier, error: str) -> None:
        if self.failing:
            logger.info("Login still failing, alert was already sent")
            return
        self.failing = True
        notifier.send_alert(
            LOGIN_FAILED,
            "Kicktipp-Bot: Login fehlgeschlagen",
            "Der Bot kann sich nicht bei Kicktipp anmelden und gibt keine Tipps ab. "
            "Wahrscheinlich ist der Login-Cookie abgelaufen: im Browser bei "
            "kicktipp.de anmelden, den Cookie 'login' kopieren und als "
            "KICKTIPP_LOGIN_COOKIE neu eintragen.\n\n"
            f"Fehler: {error}")

    def report_success(self, notifier) -> None:
        if not self.failing:
            return
        self.failing = False
        notifier.send_alert(
            LOGIN_RECOVERED,
            "Kicktipp-Bot: Login klappt wieder",
            "Der Bot ist wieder bei Kicktipp angemeldet und tippt weiter.")


login_alert = LoginAlert()
