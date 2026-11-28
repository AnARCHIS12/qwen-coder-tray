# qwen-coder-tray

Applet de barre système (StatusNotifierItem) pour démarrer, arrêter et surveiller le service utilisateur systemd `qwen-coder.service` (`llama-server` local) afin de libérer ou mobiliser la VRAM du GPU en un clic.

## Fonctionnalités

- Icône dynamique dans la zone de notification (rouge/vert lorsque le service est actif, grise lorsqu'il est arrêté).
- Affichage de l'état en direct et de la VRAM utilisée (via `/sys/class/drm/card*/device/mem_info_vram_used`).
- Actions rapides : démarrer, arrêter, redémarrer `qwen-coder.service` et ouvrir `http://127.0.0.1:8080`.
- Lancement automatique à l'ouverture de session (`~/.config/autostart/qwen-coder-tray.desktop`).

## Prérequis

- Linux avec `systemd --user` et un environnement supportant `StatusNotifierItem` (COSMIC, KDE Plasma, GNOME avec AppIndicator, etc.).
- Python 3 et `PySide6` (`PySide6.QtWidgets`, `PySide6.QtSvg`).

## Installation

```bash
chmod +x install.sh
./install.sh
```

Puis lancez l'applet :

```bash
qwen-coder-tray &
```

## Licence

GNU General Public License v3.0 (GPL-3.0).
