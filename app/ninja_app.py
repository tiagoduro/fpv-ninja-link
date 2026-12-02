#!/usr/bin/env python3
"""FPV Ninja Link - janela da app (webview) no estilo da FPV Ninja.

Dois modos no mesmo binario:
  - normal: abre a janela (webview) com os botoes.
  - "--worker <modo>": corre o motor (Mac -> oculos) e escreve no stdout; a janela
    lanca-o como subprocesso e le o stdout.

Parte do FPV Ninja Link (AGPL-3.0-or-later).
"""
import os
import sys
import json
import time
import shutil
import threading
import subprocess
import webbrowser
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = getattr(sys, "frozen", False)
RES = getattr(sys, "_MEIPASS", HERE) if FROZEN else HERE
REPO = os.path.dirname(HERE)
for _p in (os.path.join(REPO, "mac"), os.path.join(REPO, "orchestrator"),
           os.path.join(REPO, "eyepiece-pc"), RES):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

WEB = os.path.join(RES, "web", "index.html")
WORKER = os.path.join(HERE, "goggleslink.py")
PYBIN = sys.executable
COFFEE = "https://buymeacoffee.com/the.drone.ninja"
SOURCE = "https://github.com/AndriiShramko/shramko-goggles-link"
APP_VERSION = "1.2"
RELEASE_API = "https://api.github.com/repos/tiagoduro/fpv-ninja-link/releases/latest"
DOWNLOAD_PAGE = "https://ripados.net/stream"

# Modos que capturam o ecra do Mac (precisam da permissao de Gravacao de Ecra).
CAPTURE_MODES = {"ver", "jogo", "apple"}


def _find_adb():
    cands = [os.path.join(RES, "adb"),
             os.path.expanduser("~/Library/Android/sdk/platform-tools/adb"),
             "/opt/homebrew/bin/adb", "/usr/local/bin/adb"]
    for c in cands:
        if os.path.exists(c) and os.access(c, os.X_OK):
            return c
    return shutil.which("adb")


def run_worker(mode):
    import goggleslink
    return goggleslink.run_worker(mode)


class Api:
    def __init__(self):
        self.proc = None
        self.win = None

    def _log(self, line):
        if self.win:
            try:
                self.win.evaluate_js("window.addLog(%s)" % json.dumps(line))
            except Exception:
                pass

    def _worker_cmd(self, mode):
        if FROZEN:
            return [sys.executable, "--worker", mode]
        return [PYBIN, WORKER, "--worker", mode]

    # -- permissao de Gravacao de Ecra -------------------------------------
    def _ensure_screen_permission(self):
        """Garante a permissao de Gravacao de Ecra. Devolve True se pode seguir.

        Pedir aqui (no processo principal da app, que tem a identidade assinada)
        faz com que o macOS atribua a permissao a 'FPV Ninja Link'; o ffmpeg que
        corre por baixo herda-a. Evita ficar preso em 'Choosing how to grab...'.
        """
        try:
            import Quartz
        except Exception:
            return True  # sem a API: nao bloqueia
        try:
            if Quartz.CGPreflightScreenCaptureAccess():
                return True
            try:
                Quartz.CGRequestScreenCaptureAccess()  # regista a app + mostra o pedido
            except Exception:
                pass
            if Quartz.CGPreflightScreenCaptureAccess():
                return True
        except Exception:
            return True
        # ainda sem permissao: abre as Definicoes na pagina certa e explica
        self._log("Falta autorizar a Gravacao de Ecra para a FPV Ninja Link.")
        self._log("Abri Definicoes > Privacidade e Seguranca > Gravacao de Ecra:")
        self._log("liga o interruptor da FPV Ninja Link e volta a abrir a app.")
        try:
            subprocess.run(["open",
                "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture"])
        except Exception:
            pass
        return False

    # -- paragem limpa / libertar os oculos --------------------------------
    def _cleanup_session(self):
        """Para a sessao Mac->oculos como deve de ser e liberta o USB.

        O terminate() do worker nao chega: o ffmpeg pode ficar vivo e o adb fica
        a segurar a ligacao USB aos oculos, o que faz o Live View dizer que os
        oculos estao ocupados. Aqui matamos o ffmpeg de captura e paramos o adb.
        """
        # Teardown rapido e sem bloquear: mata a captura/worker e larga o adb.
        # (Nao reiniciamos os oculos por software -- neste firmware eles saem do
        # USB mal o stream para, e esperar por eles penduraria o botao Parar.)
        for pat in ("Link --worker", "avfoundation"):
            try:
                subprocess.run(["pkill", "-f", pat], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
        adb = _find_adb()
        if adb:
            try:
                subprocess.run([adb, "kill-server"], check=False,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
    def start(self, mode):
        if self.proc and self.proc.poll() is None and mode != "live":
            return
        if mode == "live":
            # trocar para o Live View: parar a sessao Mac->oculos e libertar o USB
            if self.proc and self.proc.poll() is None:
                try:
                    self.proc.terminate()
                    self.proc.wait(timeout=3)
                except Exception:
                    pass
            self._cleanup_session()
            self._open_live()
            return
        if mode in CAPTURE_MODES and not self._ensure_screen_permission():
            return
        # Garante que o GogglesView nao esta a segurar os oculos (senao da "USB ocupado").
        for cmd in (["pkill", "-x", "GogglesView"], ["pkill", "-f", "GogglesView.app/Contents/MacOS"]):
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
        env = dict(os.environ)
        env["PYTHONUNBUFFERED"] = "1"
        env["ADB_MDNS"] = "0"
        env["PATH"] = RES + ":/opt/homebrew/bin:/usr/local/bin:" + env.get("PATH", "")
        env["DYLD_FALLBACK_LIBRARY_PATH"] = (RES + ":/opt/homebrew/lib:/usr/local/lib:"
                                             + env.get("DYLD_FALLBACK_LIBRARY_PATH", ""))
        try:
            self.proc = subprocess.Popen(self._worker_cmd(mode), stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, bufsize=0, env=env)
        except Exception as e:  # noqa: BLE001
            self._log("Erro ao arrancar: %s" % e)
            return
        threading.Thread(target=self._reader, daemon=True).start()

    def _reader(self):
        for raw in iter(self.proc.stdout.readline, b""):
            self._log(raw.decode("utf-8", "replace").rstrip())
        try:
            self.proc.stdout.close()
        except Exception:
            pass
        if self.win:
            try:
                self.win.evaluate_js("window.ended()")
            except Exception:
                pass

    def stop(self):
        self._log("A parar e a libertar os oculos...")
        def _do():
            if self.proc and self.proc.poll() is None:
                try:
                    self.proc.terminate()
                    self.proc.wait(timeout=3)
                except Exception:
                    pass
            self._cleanup_session()
            if self.win:
                try:
                    self.win.evaluate_js("window.stopped()")
                except Exception:
                    pass
        threading.Thread(target=_do, daemon=True).start()

    def _open_live(self):
        for pth in ("/Applications/GogglesView.app",
                    os.path.expanduser("~/Applications/GogglesView.app")):
            if os.path.exists(pth):
                subprocess.run(["open", pth])
                self._log("A abrir o GogglesView (o teu drone no Mac)...")
                return
        try:
            r = subprocess.run(["open", "-a", "GogglesView"], capture_output=True)
            if r.returncode == 0:
                self._log("A abrir o GogglesView (o teu drone no Mac)...")
                return
        except Exception:
            pass
        self._log("O GogglesView ainda nao esta instalado neste Mac.")
        self._log("A abrir a pagina de download (gratis)...")
        webbrowser.open("https://github.com/Kristian-Buriasco/gogglecast/releases/latest")

    def app_version(self):
        return APP_VERSION

    def check_update(self):
        """Compara a versao da app com o ultimo Release no GitHub."""
        try:
            req = urllib.request.Request(
                RELEASE_API,
                headers={"Accept": "application/vnd.github+json",
                         "User-Agent": "FPVNinjaLink"})
            with urllib.request.urlopen(req, timeout=5) as r:
                data = json.loads(r.read().decode("utf-8"))
            tag = (data.get("tag_name") or "").lstrip("vV")

            def parse(v):
                out = []
                for part in v.split("."):
                    num = ""
                    for ch in part:
                        if ch.isdigit():
                            num += ch
                        else:
                            break
                    out.append(int(num) if num else 0)
                return out

            has = bool(tag) and parse(tag) > parse(APP_VERSION)
            return {"current": APP_VERSION, "latest": tag or APP_VERSION,
                    "hasUpdate": bool(has)}
        except Exception:
            return {"current": APP_VERSION, "latest": None,
                    "hasUpdate": False, "error": True}

    def update(self):
        webbrowser.open(DOWNLOAD_PAGE)

    def coffee(self):
        webbrowser.open(COFFEE)

    def insta(self):
        webbrowser.open("https://instagram.com/the.drone.ninja")

    def loja(self):
        webbrowser.open("https://ripados.net")

    def about(self):
        webbrowser.open(SOURCE)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--worker":
        sys.exit(run_worker(sys.argv[2]) or 0)
    import webview
    api = Api()
    win = webview.create_window("FPV Ninja Link", WEB, js_api=api,
                                width=620, height=660, background_color="#0C0C0E")
    api.win = win
    # Atalho global para Parar (Cmd+Shift+P), mesmo com o jogo em primeiro plano.
    # Best-effort: se faltar permissao ou pynput, a app funciona na mesma pela janela.
    try:
        from pynput import keyboard
        def _stop_hotkey():
            try:
                api.stop()
            except Exception:
                pass
        hk = keyboard.GlobalHotKeys({"<cmd>+<shift>+p": _stop_hotkey})
        hk.daemon = True
        hk.start()
        api._hk = hk
    except Exception:
        pass
    webview.start()


if __name__ == "__main__":
    main()
