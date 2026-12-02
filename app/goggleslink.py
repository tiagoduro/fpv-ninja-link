#!/usr/bin/env python3
"""Shramko Goggles Link - aplicacao macOS com janela.

Dois modos de execucao no mesmo binario:
  - normal: abre a janela (Tkinter) com os botoes.
  - "--worker <modo>": corre o fluxo (ligar root, instalar recetor, transmitir) e
    escreve o progresso no stdout. A janela lanca este modo como subprocesso e le o stdout,
    para poder mostrar o estado e parar quando o utilizador quer.

Parte do Shramko Goggles Link (AGPL-3.0-or-later). Porta/empacotamento para macOS.
"""
import os
import sys
import threading
import subprocess
import queue

HERE = os.path.dirname(os.path.abspath(__file__))
# Na arvore de dev: .../app/ ao lado de mac/, orchestrator/, eyepiece-pc/.
# Congelado (PyInstaller): estes modulos sao empacotados na raiz; os caminhos abaixo nao estorvam.
REPO = os.path.dirname(HERE)
for _p in (os.path.join(REPO, 'mac'), os.path.join(REPO, 'orchestrator'), os.path.join(REPO, 'eyepiece-pc')):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

MODES = {
    'ver':   ['--encoder', 'libx264', '--fps', '60'],                 # ver o ecra (YouTube, etc.)
    'jogo':  ['--capture', 'native', '--fps', '60', '--mbit', '20'],  # jogo: 60fps liberta o M1 (jogo + captura + encode)
    'apple': ['--encoder', 'h264_videotoolbox', '--fps', '60', '--mbit', '20'],  # jogo, chip Apple
    'estrela': ['--encoder', 'libx264', '--fps', '30', '--source', 'star'],       # estrela a rodar
}
MODE_LABELS = {
    'ver': 'Ver o ecra (60 fps)',
    'jogo': 'Jogo - motor nativo (fluido)',
    'apple': 'Jogo - chip Apple (experimental)',
    'estrela': 'Estrela nos oculos',
}


# ---------------------------------------------------------------------------
# Modo worker: corre o fluxo e escreve no stdout (lido pela janela).
# ---------------------------------------------------------------------------
def run_worker(mode):
    import shramko_mac
    sys.argv = ['shramko_mac'] + MODES.get(mode, MODES['ver'])
    return shramko_mac.main()


# ---------------------------------------------------------------------------
# Janela
# ---------------------------------------------------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import scrolledtext, ttk, messagebox

    root = tk.Tk()
    root.title('FPV Ninja Link')
    root.geometry('620x460')

    state = {'proc': None, 'reader': None, 'q': queue.Queue()}

    header = tk.Label(root, text='FPV Ninja Link', font=('Helvetica', 16, 'bold'))
    header.pack(anchor='w', padx=12, pady=(10, 0))
    top = tk.Frame(root)
    top.pack(fill='x', padx=12, pady=(8, 6))
    tk.Label(top, text='Modo:').pack(side='left')
    mode_var = tk.StringVar(value='jogo')
    combo = ttk.Combobox(top, textvariable=mode_var, state='readonly', width=34,
                         values=[MODE_LABELS[k] for k in ('ver', 'jogo', 'apple', 'estrela')])
    combo.current(1)
    combo.pack(side='left', padx=8)

    status = tk.Label(root, text='Pronto. Liga o cabo e os oculos, depois carrega em Ligar.',
                      anchor='w', fg='#161616', font=('Helvetica', 12))
    status.pack(fill='x', padx=12, pady=(0, 4))

    log = scrolledtext.ScrolledText(root, height=16, font=('Menlo', 11))
    log.pack(fill='both', expand=True, padx=12, pady=8)
    log.configure(bg='#f4f4f4', fg='#161616')
    log.insert('end', 'Escolhe um modo em cima e carrega em Ligar aos oculos.\n'
                      '(liga o cabo ao Mac e aos oculos, depois liga os oculos)\n\n')

    btns = tk.Frame(root)
    btns.pack(fill='x', padx=12, pady=(0, 12))
    start_btn = tk.Button(btns, text='Ligar aos oculos', height=2)
    start_btn.pack(side='left', expand=True, fill='x', padx=(0, 6))
    stop_btn = tk.Button(btns, text='Parar', height=2, state='disabled')
    stop_btn.pack(side='left', expand=True, fill='x', padx=(6, 0))
    about_btn = tk.Button(btns, text='Acerca', height=2, width=8)
    about_btn.pack(side='left', padx=(6, 0))

    ABOUT = (
        'FPV Ninja Link\n'
        'Porta para macOS por Tiago Duro.\n\n'
        'Baseado em Shramko Goggles Link, de Andrii Shramko (zmei116@gmail.com),\n'
        'licenca AGPL-3.0-or-later.\n'
        'Codigo original: github.com/AndriiShramko/shramko-goggles-link\n\n'
        'Constroi sobre projetos de codigo aberto:\n'
        '  - toolya (grom-labs) - AGPL-3.0\n'
        '  - goggles-bridge (Ammaar-Alam) - GPL-3.0\n'
        '  - natartos PR #5 - AGPL-3.0\n\n'
        'Software livre sob a AGPL-3.0: o codigo-fonte correspondente\n'
        'esta disponivel a quem usar esta app.'
    )

    def show_about():
        messagebox.showinfo('Acerca - FPV Ninja Link', ABOUT)
    about_btn.config(command=show_about)

    def label_to_mode(label):
        for k, v in MODE_LABELS.items():
            if v == label:
                return k
        return 'jogo'

    def append(line):
        log.insert('end', line + '\n')
        log.see('end')
        low = line.lower()
        if '>>> a transmitir' in low:
            status.config(text='A transmitir para os oculos. Abre o simulador em ecra inteiro.', fg='#0a0')
        elif line.startswith('send ') and 'decode' in line:
            try:
                fps = line.split('fps', 1)[0].split('send', 1)[1].strip()
                dec = line.split('decode', 1)[1].strip()
                status.config(text='A transmitir  |  %s fps  |  descodificacao nos oculos %s' % (fps, dec), fg='#0a0')
            except Exception:  # noqa: BLE001
                pass
        elif 'oculos:' in low:
            status.config(text=line.strip(), fg='#333')
        elif 'nao vejo os oculos' in low or 'nao consegui' in low or 'nao respond' in low:
            status.config(text=line.strip(), fg='#c00')

    def pump():
        try:
            while True:
                line = state['q'].get_nowait()
                if line is None:
                    on_stopped()
                    return
                append(line)
        except queue.Empty:
            pass
        root.after(80, pump)

    def reader_thread(proc, q):
        for raw in iter(proc.stdout.readline, b''):
            q.put(raw.decode('utf-8', 'replace').rstrip())
        proc.stdout.close()
        q.put(None)

    def worker_cmd(mode):
        if getattr(sys, 'frozen', False):
            return [sys.executable, '--worker', mode]
        return [sys.executable, os.path.abspath(__file__), '--worker', mode]

    def on_start():
        mode = label_to_mode(mode_var.get())
        log.delete('1.0', 'end')
        status.config(text='A ligar aos oculos...', fg='#333')
        env = dict(os.environ)
        env['PYTHONUNBUFFERED'] = '1'
        env['ADB_MDNS'] = '0'
        # garante que o libusb/ffmpeg empacotados ou do homebrew sao encontrados
        env['DYLD_FALLBACK_LIBRARY_PATH'] = (HERE + ':/opt/homebrew/lib:/usr/local/lib:'
                                             + env.get('DYLD_FALLBACK_LIBRARY_PATH', ''))
        env['PATH'] = HERE + ':/opt/homebrew/bin:/usr/local/bin:' + env.get('PATH', '')
        try:
            proc = subprocess.Popen(worker_cmd(mode), stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, bufsize=0, env=env)
        except Exception as e:  # noqa: BLE001
            append('Erro ao arrancar: %s' % e)
            return
        state['proc'] = proc
        t = threading.Thread(target=reader_thread, args=(proc, state['q']), daemon=True)
        t.start()
        state['reader'] = t
        start_btn.config(state='disabled')
        combo.config(state='disabled')
        stop_btn.config(state='normal')

    def on_stop():
        proc = state['proc']
        if proc and proc.poll() is None:
            proc.terminate()
            status.config(text='A parar...', fg='#333')

    def on_stopped():
        state['proc'] = None
        start_btn.config(state='normal')
        combo.config(state='readonly')
        stop_btn.config(state='disabled')
        if 'transmitir' not in status.cget('text').lower():
            pass
        status.config(text='Parado. Carrega em Ligar para recomecar.', fg='#333')

    start_btn.config(command=on_start)
    stop_btn.config(command=on_stop)

    def on_close():
        on_stop()
        root.after(200, root.destroy)
    root.protocol('WM_DELETE_WINDOW', on_close)

    root.after(80, pump)
    root.mainloop()


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == '--worker':
        return run_worker(sys.argv[2])
    run_gui()
    return 0


if __name__ == '__main__':
    sys.exit(main())
