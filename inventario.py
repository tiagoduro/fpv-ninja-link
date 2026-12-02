#!/usr/bin/env python3
"""Inventario SO LEITURA dos DJI Goggles 3.

Liga o modo servico (root temporario) e corre comandos de LEITURA (getprop, ps, ls, /proc, logs).
NAO injeta nada, NAO mexe no SELinux, NAO escreve nada nos oculos. Um reboot dos oculos apaga o acesso.
Parte do Shramko Goggles Link (AGPL-3.0-or-later).
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ('orchestrator', 'mac', 'eyepiece-pc'):
    _pp = os.path.join(HERE, _p)
    if _pp not in sys.path:
        sys.path.insert(0, _pp)

import deploy_goggles3 as dep
from shramko_mac import enable_service_mode

CMDS = [
    ("IDENTIDADE / FIRMWARE", "getprop"),
    ("MODELO", "getprop ro.product.device"),
    ("KERNEL", "uname -a; cat /proc/version"),
    ("CPU", "cat /proc/cpuinfo"),
    ("MEMORIA", "cat /proc/meminfo"),
    ("PROCESSOS", "ps -A 2>/dev/null || ps"),
    ("SELINUX (estado)", "getenforce"),
    ("MONTAGENS", "mount"),
    ("RAIZ", "ls -la /"),
    ("/system", "ls -la /system"),
    ("/vendor", "ls -la /vendor"),
    ("/data/local/tmp", "ls -la /data/local/tmp"),
    ("DISPOSITIVOS /dev", "ls -la /dev"),
    ("GRAPHICS / FRAMEBUFFER", "ls -la /dev/graphics 2>/dev/null; ls -la /dev/fb* 2>/dev/null"),
    ("VIDEO / DECODER", "ls -la /dev/video* 2>/dev/null; ls -la /dev 2>/dev/null | grep -iE 'vc8000|vpu|dec|venc|vdec|hantro'"),
    ("REDE / INTERFACES", "ip addr 2>/dev/null || busybox ifconfig -a 2>/dev/null"),
    ("BATERIA / SENSORES", "dumpsys battery 2>/dev/null; cat /sys/class/power_supply/*/capacity 2>/dev/null"),
    ("DMESG (fim)", "dmesg 2>/dev/null | tail -n 200"),
    ("LOGCAT (ultimo)", "logcat -d -t 400 2>/dev/null"),
]


def main():
    print("== Inventario SO LEITURA dos Goggles 3 ==")
    adb = dep.Adb(dep.find_adb())
    if not adb.online():
        print("Vou ligar o modo servico (root temporario). Liga o cabo e depois os oculos...")
        enable_service_mode()
        t0 = time.time()
        while time.time() - t0 < 60 and not adb.online():
            time.sleep(1)
        if not adb.online():
            print("Nao vejo os oculos em modo servico. Confirma: OTG + cabo de dados + oculos ligados.")
            return 2
    out_path = os.path.join(HERE, time.strftime("info-oculos-%Y%m%d-%H%M%S.txt"))
    with open(out_path, 'w', encoding='utf-8') as f:
        for titulo, cmd in CMDS:
            f.write("\n" + "=" * 60 + "\n### " + titulo + "\n" + "=" * 60 + "\n")
            try:
                r = adb.shell(cmd)
            except Exception as e:  # noqa: BLE001
                r = "(erro: %s)" % e
            f.write((r or "(vazio)").rstrip() + "\n")
            print("  ok:", titulo)
    print("\nGuardado em:", out_path)
    print("Abre esse ficheiro, ou manda-mo, e lemos juntos.")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nParado.")
        sys.exit(0)
