"""StepScoreCalc Exam Countdown & Card Pace — Anki Add-on (MIT).

Displays a minimal exam countdown banner in the Anki Deck Browser and adds
a Tools menu dialog to configure exam label, exam date, and remaining target cards.
Zero network calls, zero telemetry.
"""

from datetime import date
from aqt import gui_hooks, mw
from aqt.qt import (
    QAction,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)
from aqt.utils import openLink, tooltip

DEFAULT_CONFIG = {
    "exam_label": "USMLE Step 2 CK",
    "exam_date": "2027-03-15",
    "remaining_cards": 1200,
}


def _get_config():
    cfg = mw.addonManager.getConfig(__name__) or {}
    merged = dict(DEFAULT_CONFIG)
    merged.update(cfg)
    return merged


def _days_until(iso_date: str):
    try:
        target = date.fromisoformat(str(iso_date).strip())
        return (target - date.today()).days
    except Exception:
        return None


def _render_banner(_deck_browser, content):
    cfg = _get_config()
    days = _days_until(cfg.get("exam_date", ""))
    label = str(cfg.get("exam_label") or "USMLE Exam")
    cards = max(0, int(cfg.get("remaining_cards") or 0))
    if days is None:
        return
    if days > 0:
        pace = max(1, round(cards / days)) if cards else 0
        pace_text = f" · ~{pace} new/day" if pace else ""
        msg = f"<strong>{label}:</strong> {days} days remaining{pace_text}"
    elif days == 0:
        msg = f"<strong>{label}:</strong> Exam day — rest well!"
    else:
        msg = f"<strong>{label}:</strong> Completed {abs(days)}d ago"

    banner = (
        '<div style="margin:8px auto 12px;max-width:680px;padding:8px 14px;'
        'border-radius:8px;background:#f0fdfa;border:1px solid #99f6e4;'
        'color:#134e4a;font-size:12px;display:flex;justify-content:space-between;'
        'align-items:center;gap:12px;">'
        f"<span>{msg}</span>"
        '<a href="https://stepscorecalc.com/study-planner" '
        'style="color:#0f766e;font-weight:700;text-decoration:none;">'
        ".ics Study Plan →</a></div>"
    )
    content.stats = banner + (content.stats or "")


def _open_settings():
    cfg = _get_config()
    dialog = QDialog(mw)
    dialog.setWindowTitle("StepScoreCalc Countdown Settings")
    layout = QVBoxLayout(dialog)
    form = QFormLayout()

    label_input = QLineEdit(str(cfg["exam_label"]))
    date_input = QLineEdit(str(cfg["exam_date"]))
    date_input.setPlaceholderText("YYYY-MM-DD")
    cards_input = QSpinBox()
    cards_input.setRange(0, 50000)
    cards_input.setValue(int(cfg["remaining_cards"]))

    form.addRow("Exam Label:", label_input)
    form.addRow("Exam Date (YYYY-MM-DD):", date_input)
    form.addRow("Remaining Target Cards:", cards_input)
    layout.addLayout(form)

    note = QLabel("Zero tracking or uploads. Settings stay strictly inside Anki.")
    note.setStyleSheet("color:#64748b;font-size:11px;")
    layout.addWidget(note)

    buttons = QHBoxLayout()
    open_btn = QPushButton("Open StepScoreCalc")
    open_btn.clicked.connect(lambda: openLink("https://stepscorecalc.com/study-planner"))
    save_btn = QPushButton("Save")

    def _save():
        if _days_until(date_input.text()) is None:
            tooltip("Enter a valid date in YYYY-MM-DD format.")
            return
        mw.addonManager.writeConfig(
            __name__,
            {
                "exam_label": label_input.text().strip() or "USMLE Exam",
                "exam_date": date_input.text().strip(),
                "remaining_cards": int(cards_input.value()),
            },
        )
        mw.deckBrowser.refresh()
        dialog.accept()
        tooltip("StepScoreCalc countdown updated.")

    save_btn.clicked.connect(_save)
    buttons.addWidget(open_btn)
    buttons.addStretch(1)
    buttons.addWidget(save_btn)
    layout.addLayout(buttons)
    dialog.exec()


def _init():
    gui_hooks.deck_browser_will_render_content.append(_render_banner)
    action = QAction("StepScoreCalc Countdown Settings…", mw)
    action.triggered.connect(_open_settings)
    mw.form.menuTools.addAction(action)


_init()
