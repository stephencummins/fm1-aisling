/* SPDX-License-Identifier: GPL-3.0-only
 * USB host: what is read from an attached sound card's configuration descriptor, with no register access (usb_host.c
 * uses it; tests/host/usb_host_test.c includes it alone).
 * uh_parse_uac is from MURMUR (substatica, GPL-3.0-only; patches/bsp/0001-usb-host-audio-interface-input.patch), after
 * JIANT FM V10.53 / V10.57 (Juan Ignacio Antonucci, GPL-3.0-only). */
#pragma once
#include <stdint.h>

/* A USB audio class 1.0 capture interface: the first AudioStreaming alternate setting with an isochronous IN endpoint
 * whose format is PCM type I, 16-bit, mono or stereo, at 44,100 Hz or, without that, 48,000. A stereo one is preferred:
 * a mono one found first is kept only until a stereo one turns up. setf: more than one rate (or a range), so the rate
 * is asked for (SET_CUR to the endpoint). mps: the endpoint's packet size, 88..200 bytes. */
typedef struct {
    uint8_t found, cfg, iface, alt;
    uint8_t ep;                  /* endpoint number (without the direction bit) */
    uint8_t ch, setf, r48;
    uint16_t mps;
} uh_aud_t;

/* d / len: the configuration descriptor as read (possibly cut short: a descriptor that does not fit is ignored) */
static int uh_parse_uac(const uint8_t *d, uint32_t len, uh_aud_t *a)
{
    uint32_t i = 0;
    uint8_t cfg = 0, as = 0, fmt_ok = 0, ch = 0, setf = 0, iface = 0, alt = 0, r48 = 0;
    *a = (uh_aud_t){0};
    while (i + 2u <= len) {
        uint32_t l = d[i];
        if (l < 2u || i + l > len)
            break;
        if (d[i + 1] == 2u && l >= 9u) {
            cfg = d[i + 5];
        } else if (d[i + 1] == 4u && l >= 9u) {         /* an interface: AudioStreaming, an alternate setting with data */
            as = d[i + 5] == 1u && d[i + 6] == 2u && d[i + 3] != 0u;
            iface = d[i + 2];
            alt = d[i + 3];
            fmt_ok = 0;
        } else if (d[i + 1] == 0x24u && l >= 8u && as && d[i + 2] == 2u) {   /* class-specific: FORMAT_TYPE */
            uint32_t ft = d[i + 7], k, has = 0, h48 = 0;
            if (d[i + 3] == 1u && (d[i + 4] == 1u || d[i + 4] == 2u) && d[i + 5] == 2u && d[i + 6] == 16u) {
                if (!ft && l >= 14u) {                  /* a continuous range */
                    uint32_t lo = d[i + 8] | d[i + 9] << 8 | (uint32_t)d[i + 10] << 16;
                    uint32_t hi = d[i + 11] | d[i + 12] << 8 | (uint32_t)d[i + 13] << 16;
                    has = lo <= 44100u && hi >= 44100u;
                    h48 = lo <= 48000u && hi >= 48000u;
                }
                for (k = 0; ft && k < ft && 8u + 3u * k + 3u <= l; k++) {
                    uint32_t f = d[i + 8 + 3 * k] | d[i + 9 + 3 * k] << 8 | (uint32_t)d[i + 10 + 3 * k] << 16;
                    has |= f == 44100u;
                    h48 |= f == 48000u;
                }
            }
            fmt_ok = (uint8_t)(has || h48);
            r48 = (uint8_t)(!has && h48);
            ch = d[i + 4];
            setf = ft != 1u;
        } else if (d[i + 1] == 5u && l >= 7u && as && fmt_ok && (!a->found || (a->ch == 1u && ch == 2u))) {
            uint8_t ea = d[i + 2];
            uint16_t mps = (uint16_t)(d[i + 4] | d[i + 5] << 8);
            if ((ea & 0x80u) && (ea & 15u) && (d[i + 3] & 3u) == 1u && mps >= 88u && mps <= 200u) {
                a->found = 1;
                a->cfg = cfg;
                a->iface = iface;
                a->alt = alt;
                a->ep = ea & 15u;
                a->ch = ch;
                a->setf = setf;
                a->r48 = r48;
                a->mps = mps;
                if (ch == 2u)
                    break;
            }
        }
        i += l;
    }
    return a->found;
}
