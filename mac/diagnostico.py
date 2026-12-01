#!/usr/bin/env python3
"""Diagnostico USB dos DJI Goggles 3 no Mac: lista interfaces/endpoints e tenta o
handshake DUML em cada interface vendor, mostrando o que volta. Nao muda nada nos oculos."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, 'orchestrator'))
import duml  # noqa: E402
import usb.core  # noqa: E402
import usb.util  # noqa: E402


def main():
    devs = list(usb.core.find(find_all=True, idVendor=duml.VID) or [])
    if not devs:
        print('Nenhum dispositivo DJI (VID 0x2CA3) no USB. Os oculos estao ligados e o cabo e de dados?')
        return
    plan = duml.enable_plan()
    for dev in devs:
        print('=== Dispositivo VID %04x PID %04x ===' % (dev.idVendor, dev.idProduct))
        try:
            cfg = dev.get_active_configuration()
        except Exception as e:  # noqa: BLE001
            print('  sem configuracao ativa:', e)
            continue
        vendor = []
        for intf in cfg:
            eps = [(ep.bEndpointAddress, usb.util.endpoint_type(ep.bmAttributes)) for ep in intf]
            trip = (intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol)
            desc = ' '.join('0x%02x(%s)' % (a, {2: 'bulk', 3: 'int', 1: 'iso'}.get(t, t)) for a, t in eps)
            print('  iface %d  %02x/%02x/%02x  eps: %s' % (intf.bInterfaceNumber, trip[0], trip[1], trip[2], desc or '-'))
            if trip == (0xFF, 0x43, 0x01):
                outs = [a for a, t in eps if a < 0x80 and t == 2]
                ins = [a for a, t in eps if a >= 0x80 and t == 2]
                if outs and ins:
                    vendor.append((intf.bInterfaceNumber, outs[0], ins[0]))
        if not vendor:
            print('  (nenhuma interface de controlo ff/43/01 com endpoints bulk)')
        for num, epo, epi in vendor:
            print('  -> handshake na iface %d  ep_out 0x%02x  ep_in 0x%02x' % (num, epo, epi))
            try:
                usb.util.claim_interface(dev, num)
            except Exception as e:  # noqa: BLE001
                print('     nao consegui reservar a interface:', str(e)[:120])
                continue
            blob = bytearray()
            try:
                for pkt in plan['handshake'][:8]:
                    try:
                        dev.write(epo, pkt, timeout=500)
                    except Exception as e:  # noqa: BLE001
                        print('     erro a escrever:', str(e)[:100])
                        break
                    time.sleep(0.05)
                    try:
                        r = bytes(dev.read(epi, 65536, timeout=400))
                    except Exception:  # noqa: BLE001
                        r = b''
                    if r:
                        blob += r
                    if b'</dji>' in blob:
                        break
            finally:
                try:
                    usb.util.release_interface(dev, num)
                except Exception:  # noqa: BLE001
                    pass
            got = bytes(blob)
            print('     recebido %d bytes   </dji> presente: %s' % (len(got), b'</dji>' in got))
            if got:
                print('     inicio (hex):', got[:64].hex())
            dev_id, fw = duml.parse_version(got)
            if dev_id or fw:
                print('     >>> MODELO: %s   FIRMWARE: %s' % (dev_id, fw))
    print('fim do diagnostico.')


if __name__ == '__main__':
    main()
