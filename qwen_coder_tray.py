#!/usr/bin/env python3
"""Applet de barre systeme (PySide6 / StatusNotifierItem) pour qwen-coder.service."""

import glob
import signal
import subprocess
import sys
import threading
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

SERVICE = "qwen-coder.service"
ICON_DIR = Path.home() / ".local" / "share" / "icons" / "hicolor" / "scalable" / "apps"
ICON_ACTIVE = ICON_DIR / "qwen-coder-active.svg"
ICON_INACTIVE = ICON_DIR / "qwen-coder-inactive.svg"
SERVER_URL = "http://127.0.0.1:8080"


def load_svg_icon(svg_path: Path, size: int = 64) -> QIcon:
    """Rastérise un SVG en QPixmap ARGB32 pour un affichage fiable dans StatusNotifier."""
    renderer = QSvgRenderer(str(svg_path))
    if not renderer.isValid():
        return QIcon(str(svg_path))
    pixmap = QPixmap(size, size)
    pixmap.fill(0)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


def is_service_active() -> bool:
    """Retourne True si qwen-coder.service est actif."""
    res = subprocess.run(
        ["systemctl", "--user", "is-active", "--quiet", SERVICE],
        check=False,
    )
    return res.returncode == 0


def read_vram_gib() -> str | None:
    """Lit la VRAM utilisee (en GiB) sur le premier GPU DRM."""
    for path in sorted(glob.glob("/sys/class/drm/card*/device/mem_info_vram_used")):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                used = int(handle.read().strip())
            return f"{used / (1024 ** 3):.1f} GiB"
        except (OSError, ValueError):
            continue
    return None


class TrayController(QObject):
    """Controleur Qt pour l'icone de barre systeme."""

    action_finished = Signal()

    def __init__(self, app: QApplication) -> None:
        super().__init__()
        self.app = app
        self._busy = False

        self.icon_active = load_svg_icon(ICON_ACTIVE)
        self.icon_inactive = load_svg_icon(ICON_INACTIVE)

        self.tray = QSystemTrayIcon(self.icon_inactive, parent=self)
        self.tray.setToolTip("Qwen Coder Service")

        self.menu = QMenu()
        self.action_status = QAction("État : vérification...", self.menu)
        self.action_status.setEnabled(False)
        self.menu.addAction(self.action_status)

        self.menu.addSeparator()

        self.action_toggle = QAction("Démarrer qwen-coder", self.menu)
        self.action_toggle.triggered.connect(self.on_toggle)
        self.menu.addAction(self.action_toggle)

        self.action_restart = QAction("Redémarrer qwen-coder", self.menu)
        self.action_restart.triggered.connect(self.on_restart)
        self.menu.addAction(self.action_restart)

        self.action_web = QAction("Ouvrir l'interface web (8080)", self.menu)
        self.action_web.triggered.connect(self.on_open_web)
        self.menu.addAction(self.action_web)

        self.menu.addSeparator()

        action_quit = QAction("Quitter l'applet", self.menu)
        action_quit.triggered.connect(self.app.quit)
        self.menu.addAction(action_quit)

        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.on_activated)
        self.action_finished.connect(self._finish_action)

        self.tray.show()
        self.refresh_status()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_status)
        self.timer.start(3000)

    def refresh_status(self) -> None:
        if self._busy:
            return
        active = is_service_active()
        vram = read_vram_gib()
        vram_txt = f" · VRAM {vram}" if vram else ""
        if active:
            self.tray.setIcon(self.icon_active)
            self.tray.setToolTip(f"Qwen Coder : Actif (8080{vram_txt})")
            self.action_status.setText(f"✓ Actif (port 8080{vram_txt})")
            self.action_toggle.setText("Arrêter qwen-coder")
            self.action_restart.setEnabled(True)
            self.action_web.setEnabled(True)
        else:
            self.tray.setIcon(self.icon_inactive)
            self.tray.setToolTip(f"Qwen Coder : Arrêté{vram_txt}")
            self.action_status.setText(f"✕ Arrêté{vram_txt}")
            self.action_toggle.setText("Démarrer qwen-coder")
            self.action_restart.setEnabled(False)
            self.action_web.setEnabled(False)

    def _run_systemctl(self, action: str, pending_label: str) -> None:
        self._busy = True
        self.action_status.setText(pending_label)
        self.action_toggle.setEnabled(False)
        self.action_restart.setEnabled(False)

        def worker() -> None:
            subprocess.run(["systemctl", "--user", action, SERVICE], check=False)
            self.action_finished.emit()

        threading.Thread(target=worker, daemon=True).start()

    def _finish_action(self) -> None:
        self._busy = False
        self.action_toggle.setEnabled(True)
        self.refresh_status()

    def on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.on_toggle()

    def on_toggle(self) -> None:
        if is_service_active():
            self._run_systemctl("stop", "Arrêt en cours...")
        else:
            self._run_systemctl("start", "Démarrage en cours...")

    def on_restart(self, ) -> None:
        self._run_systemctl("restart", "Redémarrage en cours...")

    def on_open_web(self) -> None:
        QDesktopServices.openUrl(QUrl(SERVER_URL))


def main() -> None:
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("qwen-coder-tray")
    _controller = TrayController(app)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
