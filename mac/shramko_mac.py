#!/usr/bin/env python3
"""Shramko Goggles Link - launcher para macOS.

Fala direto com a interface de controlo (DUML, MI_04, ep 0x04/0x85) dos DJI Goggles 3,
liga o modo servico (root temporario) e depois instala o recetor por adb e transmite o ecra.

Ao contrario do codigo original, aceita a resposta DUML binaria dos firmwares mais recentes
(ex. 01.00.1500), que ja nao enviam o bloco de texto </dji>.

Parte do Shramko Goggles Link (AGPL-3.0-or-later). Porta para macOS.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for _p in (os.path.join(REPO, 'orchestrator'), os.path.join(REPO, 'eyepiece-pc')):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def log(m):
    print(m, flush=True)


def _find_device():
    import usb.core
    import duml
    return usb.core.find(idVendor=duml.VID, idProduct=duml.PID)


def _is_adb_mode(dev):
    """True se os oculos ja mostram a interface Android (ff/42/01) -> root ja ligado."""
    try:
        cfg = dev.get_active_configuration()
    except Exception:  # noqa: BLE001
        return False
    for intf in cfg:
        if (intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol) == (0xFF, 0x42, 0x01):
            return True
    return False


def _duml_interface(dev):
    """Numero e endpoints da interface de controlo DUML (ff/43/01 com 0x04 OUT / 0x85 IN)."""
    cfg = dev.get_active_configuration()
    best = None
    for intf in cfg:
        if (intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol) != (0xFF, 0x43, 0x01):
            continue
        addrs = {ep.bEndpointAddress for ep in intf}
        if 0x04 in addrs and 0x85 in addrs:
            return intf.bInterfaceNumber, 0x04, 0x85
        if best is None:
            outs = [a for a in addrs if a < 0x80]
            ins = [a for a in addrs if a >= 0x80]
            if outs and ins:
                best = (intf.bInterfaceNumber, min(outs), min(ins))
    return best if best else (None, None, None)


def _gone(e):
    """Uma USBError que significa que os oculos sairam do USB (= enable funcionou)."""
    s = str(e).lower()
    return ('no such device' in s or 'no device' in s or 'disconnected' in s
            or 'not found' in s or getattr(e, 'errno', None) in (19, 5))


def _wait_drop(dev, epo, epi, pkt, wait_ms, log):
    """Envia pkt e espera que os oculos saiam do USB dentro de wait_ms. True = sairam (sucesso)."""
    import usb.core
    try:
        dev.write(epo, pkt, timeout=500)
    except usb.core.USBError as e:
        if _gone(e):
            return True
    deadline = time.time() + wait_ms / 1000.0
    while time.time() < deadline:
        try:
            dev.read(epi, 1024, timeout=150)
        except usb.core.USBError as e:
            if _gone(e):
                return True
            # timeout de leitura normal: continua a esperar
        time.sleep(0.1)
    return False


def enable_service_mode():
    """Liga o root temporario pela interface DUML. Devolve 'adb'|'enabled'|erro."""
    import usb.core
    import usb.util
    import duml
    plan = duml.enable_plan()

    t0 = time.time()
    dev = _find_device()
    while dev is None:
        if time.time() - t0 > 60:
            return 'notfound'
        log('A espera dos oculos no USB... (OTG ligado; cabo primeiro, depois liga os oculos)')
        time.sleep(2)
        dev = _find_device()

    if _is_adb_mode(dev):
        log('Modo servico ja estava ligado.')
        return 'adb'

    num, epo, epi = _duml_interface(dev)
    if num is None:
        return 'nodumliface'

    try:
        usb.util.claim_interface(dev, num)
    except usb.core.USBError as e:
        return 'busy:%s' % str(e)[:100]

    try:
        # handshake: confirma que esta e a interface viva e le modelo/firmware
        blob = bytearray()
        for pkt in plan['handshake']:
            try:
                dev.write(epo, pkt, timeout=500)
            except usb.core.USBError:
                break
            time.sleep(0.05)
            try:
                r = bytes(dev.read(epi, 65536, timeout=300))
            except usb.core.USBError:
                r = b''
            if r:
                blob += r
            if plan['expect'] in blob:
                break
        dev_id, fw = duml.parse_version(bytes(blob))
        log('Oculos: %s  firmware %s' % (duml.model_name(dev_id) or dev_id or '?', fw or '?'))
        if not (dev_id or fw or len(blob) >= 32):
            return 'nohandshake'

        # drena o que sobrou
        for _ in range(10):
            try:
                if not bytes(dev.read(epi, 65536, timeout=150)):
                    break
            except usb.core.USBError:
                break

        log('A ligar o modo servico (root temporario, cmd 0x64)...')
        if _wait_drop(dev, epo, epi, plan['enable'], 5000, log):
            return 'enabled'

        log('cmd 0x64 nao mudou - a varrer 0x60-0x6F...')
        for pkt in plan['candidates']:
            cid = pkt[10]
            try:
                dev.write(epo, pkt, timeout=500)
            except usb.core.USBError as e:
                if _gone(e):
                    log('modo servico ligado por cmd 0x%02x' % cid)
                    return 'enabled'
            for _ in range(8):
                try:
                    r = bytes(dev.read(epi, 1024, timeout=150))
                except usb.core.USBError as e:
                    if _gone(e):
                        log('modo servico ligado por cmd 0x%02x' % cid)
                        return 'enabled'
                    r = b''
                if r and len(r) >= 11 and r[8] == 0xC0 and r[10] == cid:
                    break
                if not r:
                    break
            time.sleep(0.2)
        return 'notenabled'
    finally:
        try:
            usb.util.release_interface(dev, num)
        except Exception:  # noqa: BLE001
            pass


def main():
    log('== Shramko Goggles Link (Mac) ==')
    import deploy_goggles3 as dep
    import eyepiece_pc

    adb = dep.Adb(dep.find_adb())

    if not adb.online():
        st = enable_service_mode()
        if st == 'notfound':
            log('Nao vejo os oculos no USB. Confirma: OTG ligado, cabo de dados, oculos ligados.')
            return 2
        if st == 'nodumliface':
            log('Os oculos aparecem mas sem a interface de controlo. Reinicia os oculos com o cabo ligado.')
            return 2
        if st == 'nohandshake':
            log('A interface de controlo nao respondeu. Reinicia os oculos com o cabo ligado e tenta de novo.')
            return 2
        if st.startswith('busy'):
            log('A interface de controlo esta ocupada por outro programa (fecha DJI Assistant / CosmoViewer): %s' % st)
            return 2
        if st == 'notenabled':
            log('Nao consegui ligar o modo servico neste firmware. Manda-me o texto todo.')
            return 2
        # st == 'enabled' ou 'adb'
        log('A espera que o adb veja os oculos (podem reiniciar)...')
        t0 = time.time()
        while time.time() - t0 < 60:
            if adb.online():
                break
            time.sleep(1)
        else:
            log('O adb ainda nao ve os oculos. Espera uns segundos e corre outra vez.')
            return 2

    log('adb ligado. A instalar o recetor nos oculos...')
    dep.deploy(adb, log=log)
    log('')
    log('>>> A transmitir o ecra do Mac para os oculos. Ctrl+C para parar. <<<')
    log('')
    eyepiece_pc.main(['--source', 'desktop'] + sys.argv[1:])
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('\nParado.')
        sys.exit(0)
