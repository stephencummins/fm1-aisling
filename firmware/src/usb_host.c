/* SPDX-License-Identifier: GPL-3.0-only
 * Copyright (C) 2026 Leo Kuroshita (@kurogedelic), Hügelton Instruments
 * Copyright (C) 2026 Kerem Kilic (Ellic Studio)
 * Copyright (C) 2026 Adrien Tibi (Recursive Field Instruments)
 * Copyright (C) 2026 Stephen Cummins (AISLING FX-1's changes)
 * The host is felucca-bsp's chip/usb_host.c (hugelton/felucca-bsp 7a9d4da, MPL-2.0; ported from Melodee), used here in
 * a GPL-3.0 work; the audio input is MURMUR's (substatica, GPL-3.0-only), after JIANT FM V10.53 .. V10.6c (Juan Ignacio
 * Antonucci, GPL-3.0-only). */
/* USB host on USB0 (AISLING FX-1, FELUCCA_HOST): a class-compliant USB sound card's input, into the ring the computer's
 * sound uses (usb.c sp_ring, spk_take), so a microphone or an instrument plays through the effects with no computer.
 * Left out of the original: MIDI devices, output to the device.
 *   main loop   usb_host_switch asks; usb_host_task changes the mode, finds the card and starts it. It blocks while it
 *               does (control transfers, waits: seconds with a device that does not answer), feeding the watchdog
 *   TIMER5      uh_poll (from usb_poll) and usb_host_audio_poll (nested in the render): once uh.run, the packets
 * The port is always a device at power-on. The FM-1 does not put 5 V on the socket: the card needs power from outside
 * (a charging splitter, or a powered hub). One hub level; no low-speed devices. */
#include "usb_host_desc.h"
enum { S_DEVCTL = 15, S_TXTYPE = 24, S_TXINTERVAL = 25, S_RXTYPE = 26, S_RXINTERVAL = 27 };   /* host registers */
enum { UH_OFF, UH_LOOKING, UH_NOTCARD, UH_LOW, UH_CARD };   /* uh.st, for the screen */
#define UH_FIRST_ADDR 1u
#define UH_ROOT_TRIES 5u                                /* resets of a device that does not answer at all (uh_connect) */
/* a configuration as it is read, cut short if longer: in the sound ring, which nothing reads or writes until the
 * stream starts (spk_take with no stream only moves sp_r) */
#define uh_cfg ((uint8_t *)sp_ring)
#define UH_CFG_MAX 1024u
#define UH_NAME_MAX 23u

static struct {
    volatile uint8_t want;                              /* requested mode (main loop) */
    volatile uint8_t on;                                /* the port is a host */
    volatile uint8_t run;                               /* TIMER5 owns the SIE: the card streams */
    volatile uint8_t fault;                             /* TIMER5 -> main loop: reset the bus and look again */
    uint8_t seen, next_addr, dev, tried;
    uint8_t hub_addr, hub_mps, hub_ports, hub_poll_port;
    uint8_t line_idle, answered, st;
    uint8_t in_ep, ch;                                  /* the card's endpoint; its channels (1, 2) */
    uint32_t t_ms, retry_ms, hub_poll_ms;
    uint32_t rx_seen, rx_ms;                            /* spk.frames when it last moved, and when */
    char name[UH_NAME_MAX + 1u];                        /* the card's product string, ASCII */
} uh;

static void usb_host_switch(uint32_t on) { if (!usb.detached) uh.want = on != 0; }   /* main loop: a request */

/* ------------------------------------------------ main loop: control --- */
static void uh_wait(uint32_t ms)                        /* main loop only */
{
    uint32_t t = fm1_ms;
    while (fm1_ms - t < ms)
        fm1_wdt_feed();
}

/* CSR0 (host) until want_set bits are all set and want_clr are all clear: >= 0 the CSR0, < 0 a stall / error / timeout */
static int uh_csr0(uint32_t want_set, uint32_t want_clr)
{
    uint32_t t = fm1_ms, v;
    for (;;) {
        v = sie_rd(S_CSR0);
        if (v & 0x04u) {                                /* RxStall */
            sie_wr(S_CSR0, 0);
            return -2;
        }
        if (v & 0x10u) {                                /* Error: no answer */
            sie_wr(S_CSR0, 0);
            return -1;
        }
        if ((v & want_set) == want_set && !(v & want_clr))
            return (int)v;
        if (fm1_ms - t > 500u)
            return -3;
        fm1_wdt_feed();
    }
}

/* One control transfer to `addr`: SETUP, the IN data stage if any, the status stage. Bytes read, or < 0.
 * Only requests without an OUT data stage (uh_ctl_out has one). */
static int uh_ctl(uint8_t addr, uint8_t rt, uint8_t rq, uint16_t val, uint16_t idx, uint16_t len, uint8_t *out,
                  uint8_t mps)
{
    uint32_t got = 0, n, i;
    int r;
    sie_wr(S_FADDR, addr);
    sie_wr(S_INDEX, 0);
    ep0buf[0] = rt;
    ep0buf[1] = rq;
    ep0buf[2] = (uint8_t)val;
    ep0buf[3] = (uint8_t)(val >> 8);
    ep0buf[4] = (uint8_t)idx;
    ep0buf[5] = (uint8_t)(idx >> 8);
    ep0buf[6] = (uint8_t)len;
    ep0buf[7] = (uint8_t)(len >> 8);
    fm1_usb_ep0_send(ep0buf, 8);
    sie_wr(S_CSR0, 0x0Au);                              /* SetupPkt | TxPktRdy */
    r = uh_csr0(0, 0x02u);
    if (r < 0)
        return r;
    if (len && (rt & 0x80u)) {
        while (got < len) {
            sie_wr(S_CSR0, 0x20u);                      /* ReqPkt */
            r = uh_csr0(0x01u, 0);
            if (r < 0)
                return r;
            n = sie_rd(S_COUNT0);
            if (n > 64u)
                n = 64u;
            fm1_usb_rx_sync();
            for (i = 0; i < n && got + i < len; i++)
                out[got + i] = ep0buf[i];
            sie_wr(S_CSR0, 0);                          /* RxPktRdy done */
            got += n;
            if (n < mps)
                break;
        }
        if (got > len)
            got = len;
        sie_wr(S_CSR0, 0x42u);                          /* status: StatusPkt | TxPktRdy (zero-length OUT) */
        r = uh_csr0(0, 0x02u);
    } else {
        sie_wr(S_CSR0, 0x60u);                          /* status: StatusPkt | ReqPkt (zero-length IN) */
        r = uh_csr0(0x01u, 0);
        if (r >= 0)
            sie_wr(S_CSR0, 0);
    }
    return r < 0 ? r : (int)got;
}

/* A control transfer with a short OUT data stage (SET_CUR: an audio interface's sample rate): SETUP, the
 * data, the status (a zero-length IN). 0 done, < 0 a stall / error / timeout. After JIANT FM V10.53's uh_ctl_out */
static int uh_ctl_out(uint8_t addr, uint8_t rt, uint8_t rq, uint16_t val, uint16_t idx, const uint8_t *data,
                      uint32_t len)
{
    uint32_t i;
    int r;
    sie_wr(S_FADDR, addr);
    sie_wr(S_INDEX, 0);
    ep0buf[0] = rt;
    ep0buf[1] = rq;
    ep0buf[2] = (uint8_t)val;
    ep0buf[3] = (uint8_t)(val >> 8);
    ep0buf[4] = (uint8_t)idx;
    ep0buf[5] = (uint8_t)(idx >> 8);
    ep0buf[6] = (uint8_t)len;
    ep0buf[7] = 0;
    fm1_usb_ep0_send(ep0buf, 8);
    sie_wr(S_CSR0, 0x0Au);                              /* SetupPkt | TxPktRdy */
    if ((r = uh_csr0(0, 0x02u)) < 0)
        return r;
    for (i = 0; i < len; i++)
        ep0buf[i] = data[i];
    fm1_usb_ep0_send(ep0buf, len);
    sie_wr(S_CSR0, 0x02u);                              /* TxPktRdy: the data */
    if ((r = uh_csr0(0, 0x02u)) < 0)
        return r;
    sie_wr(S_CSR0, 0x60u);                              /* status: StatusPkt | ReqPkt (zero-length IN) */
    r = uh_csr0(0x01u, 0);
    if (r >= 0)
        sie_wr(S_CSR0, 0);
    return r < 0 ? r : 0;
}

static void uh_name_read(uint8_t addr, uint8_t mps)     /* main loop, after SET_CONFIGURATION */
{
    uint8_t b[2u + 2u * UH_NAME_MAX], dd[18];
    uint16_t lang = 0x0409u;
    uint32_t i, n = 0;
    int r;
    uh.name[0] = 0;
    if (uh_ctl(addr, 0x80, 6, 0x0100, 0, 18, dd, mps) < 16 || !dd[15])   /* the device descriptor: iProduct */
        return;
    if (uh_ctl(addr, 0x80, 6, 0x0300, 0, 4, b, mps) >= 4 && b[1] == 3u)   /* string 0: the languages, the first */
        lang = (uint16_t)(b[2] | b[3] << 8);
    r = uh_ctl(addr, 0x80, 6, (uint16_t)(0x0300u | dd[15]), lang, (uint16_t)sizeof b, b, mps);
    if (r < 2 || b[1] != 3u)
        return;
    if ((uint32_t)r > b[0])
        r = b[0];
    for (i = 2; i + 1u < (uint32_t)r && n < UH_NAME_MAX; i += 2) {   /* UTF-16LE */
        uint32_t c = (uint32_t)(b[i] | b[i + 1u] << 8);
        if (c >= 0x20u)
            uh.name[n++] = c < 0x7Fu ? (char)c : '?';
    }
    while (n && uh.name[n - 1u] == ' ')
        n--;
    uh.name[n] = 0;
}

/* ---------------------------------------------------- enumeration --- */
static int uh_hub_probe(uint8_t addr, uint8_t mps, uint8_t cfgval);

/* the device at addr, its configuration read: a sound card with an input? Then its configuration and the stream's
 * alternate setting are selected and its rate asked for. A refusal is no failure: spk_take measures what comes */
static int uh_probe_audio(uint8_t addr, uint8_t mps, uint32_t total)
{
    static const uint8_t F441[3] = {0x44, 0xAC, 0x00}, F48[3] = {0x80, 0xBB, 0x00};
    uh_aud_t a;
    if (!uh_parse_uac(uh_cfg, total, &a))
        return 0;
    if (uh_ctl(addr, 0x00, 9, a.cfg, 0, 0, 0, mps) < 0 ||   /* SET_CONFIGURATION, SET_INTERFACE */
        uh_ctl(addr, 0x01, 11, a.alt, a.iface, 0, 0, mps) < 0)
        return 0;
    if (a.setf)                                         /* SET_CUR SAMPLING_FREQ_CONTROL, to the endpoint */
        uh_ctl_out(addr, 0x22, 1, 0x0100, (uint16_t)(0x80u | a.ep), a.r48 ? F48 : F441, 3);
    uh.in_ep = a.ep;
    uh.ch = a.ch;
    spk.r48 = a.r48;
    return 1;
}

/* The device at address 0 (just reset): give it an address, read its configuration, and if it is a sound
 * card with an input select that. 1 = found, 0 = no (including a hub below depth 0 and a device that fails). */
static int uh_probe(uint8_t depth)
{
    uint8_t d8[8], mps, cls, addr = uh.next_addr++;
    uint32_t total;
    int r;
    r = uh_ctl(0, 0x80, 6, 0x0100, 0, 8, d8, 8);        /* GET_DESCRIPTOR(device), first 8 bytes */
    if (r < 8)
        return 0;
    if (!depth)
        uh.answered = 1;
    mps = d8[7] == 16u || d8[7] == 32u || d8[7] == 64u ? d8[7] : 8u;
    cls = d8[4];
    if (uh_ctl(0, 0x00, 5, addr, 0, 0, 0, mps) < 0)     /* SET_ADDRESS */
        return 0;
    uh_wait(10);                                        /* the device settles to its new address */
    r = uh_ctl(addr, 0x80, 6, 0x0200, 0, 9, uh_cfg, mps);
    if (r < 9)
        return 0;
    total = (uint32_t)(uh_cfg[2] | uh_cfg[3] << 8);
    if (total > UH_CFG_MAX)
        total = UH_CFG_MAX;
    if (total > 9u) {
        r = uh_ctl(addr, 0x80, 6, 0x0200, 0, (uint16_t)total, uh_cfg, mps);
        if (r < 9)
            return 0;
        total = (uint32_t)r;
    }
    if (cls == 9u)                                      /* a hub */
        return depth == 0u ? uh_hub_probe(addr, mps, uh_cfg[5]) : 0;
    if (!uh_probe_audio(addr, mps, total))
        return 0;
    uh_name_read(addr, mps);
    uh.dev = addr;
    return 1;
}

/* Probe only this downstream port; keep the hub and the other devices configured. Each port reuses its
 * address on reconnect, so repeated hot-plugs cannot exhaust the USB address space. */
static int uh_hub_port_probe(uint8_t p, uint32_t st)
{
    uint8_t b[4], addr = uh.hub_addr, mps = uh.hub_mps;
    uint32_t t;
    if (!(st & 0x0001u) || (st & 0x0200u))              /* nothing there, or low speed */
        return 0;
    if (uh_ctl(addr, 0x23, 3, 4, p, 0, 0, mps) < 0)    /* SET_FEATURE(PORT_RESET) */
        return 0;
    t = fm1_ms;
    for (;;) {
        if (uh_ctl(addr, 0xA3, 0, 0, p, 4, b, mps) >= 4 && (b[2] & 0x10u))   /* C_PORT_RESET */
            break;
        if (fm1_ms - t > 500u)
            return 0;
        uh_wait(10);
    }
    uh_ctl(addr, 0x23, 1, 20, p, 0, 0, mps);            /* CLEAR_FEATURE(C_PORT_RESET) */
    if (uh_ctl(addr, 0xA3, 0, 0, p, 4, b, mps) < 4 || !(b[0] & 0x02u))   /* enabled? */
        return 0;
    uh_wait(20);                                        /* reset recovery */
    uh.next_addr = (uint8_t)(UH_FIRST_ADDR + p);
    return uh_probe(1);
}

/* Read and acknowledge connection changes, including disconnects and unsupported devices. An unresponsive
 * hub is left alone until root unplug/replug, rather than repeating a blocking control timeout forever. */
static int uh_hub_status(uint8_t p, uint8_t *b)
{
    if (uh_ctl(uh.hub_addr, 0xA3, 0, 0, p, 4, b, uh.hub_mps) < 4 ||
        ((b[2] & 1u) && uh_ctl(uh.hub_addr, 0x23, 1, 16, p, 0, 0, uh.hub_mps) < 0)) {
        uh.hub_addr = 0;
        return 0;
    }
    return 1;
}

/* Configure and power the root hub once. After the initial scan, idle polling uses connection-change bits. */
static int uh_hub_probe(uint8_t addr, uint8_t mps, uint8_t cfgval)
{
    uint8_t b[16], ports, p;                            /* (the hub descriptor is 9 bytes with <= 7 ports) */
    uint32_t good;
    if (uh_ctl(addr, 0x00, 9, cfgval, 0, 0, 0, mps) < 0)
        return 0;
    if (uh_ctl(addr, 0xA0, 6, 0x2900, 0, 9, b, mps) < 7)   /* hub descriptor */
        return 0;
    ports = b[2] > 7u ? 7u : b[2];
    good = (uint32_t)b[5] * 2u;                         /* bPwrOn2PwrGood, in 2 ms */
    for (p = 1; p <= ports; p++)
        uh_ctl(addr, 0x23, 3, 8, p, 0, 0, mps);         /* SET_FEATURE(PORT_POWER) */
    uh_wait((good < 100u ? 100u : good) + 100u);        /* power good, then the devices announce themselves */
    uh.hub_addr = addr;
    uh.hub_mps = mps;
    uh.hub_ports = ports;
    uh.hub_poll_port = 1;
    uh.hub_poll_ms = fm1_ms;
    for (p = 1; p <= ports; p++) {
        if (!uh_hub_status(p, b))
            return 0;
        if (uh_hub_port_probe(p, (uint32_t)(b[0] | b[1] << 8)))
            return 1;
    }
    return 0;
}

/* the card found: its endpoint on the host's EP1, isochronous, a packet every frame, into ep3rx (EP3 is the computer's,
 * idle now); then TIMER5 has the SIE */
static void uh_start_ep(void)
{
    sie_wr(S_FADDR, uh.dev);
    sie_wr(S_INDEX, 1);
    uh.line_idle = 0;
    fm1_usb_ep_rxbuf(1, ep3rx);
    sie_wr(S_RXMAXP, 0xFF);
    sie_wr(S_RXCSR1, 0x90);                             /* clear data toggle, flush */
    sie_wr(S_RXCSR2, 0);
    sie_wr(S_RXTYPE, 1u << 4 | uh.in_ep);               /* isochronous */
    sie_wr(S_RXINTERVAL, 1);
    sie_wr(S_RXCSR1, 0x20u);                            /* ReqPkt */
    fm1_usb_ep_enable(1u << 1);
    uh.fault = 0;
    spk.go = 0;                                         /* a new stream: primed, and its drift learned, again */
    spk.fresh = 1;
    spk.meas_n = 0;
    spk.starts++;
    spk.fill_lo = 0xFFFFFFFFu;
    spk.fill_hi = 0;
    uh.st = UH_CARD;
    uh.tried = 0;
    uh.rx_seen = spk.frames;
    uh.rx_ms = fm1_ms;
    RING_PUBLISH();
    spk.card = 1;
    RING_PUBLISH();
    uh.run = 1;
}

static void uh_session_end(void)
{
    uh.run = 0;
    spk.card = 0;                                       /* silence from the next take */
    RING_PUBLISH();
}

/* the controller's port as a host with nothing attached yet */
static void uh_host_up(void)
{
    usb.timeouts = 0;
    fm1_usb_reset();
    uh_wait(25);
    fm1_usb_host_attach(ep0buf);
    uh_wait(25);
    sie_wr(S_INTRUSBE, 0);
    sie_wr(S_INTRTX1E, 0);
    sie_wr(S_INTRTX2E, 0);
    sie_wr(S_INTRRX1E, 0);
    sie_wr(S_INTRRX2E, 0);
    fm1_usb_ep_enable(0x1Fu);
    sie_wr(S_FADDR, 0);
    sie_wr(S_DEVCTL, 0x03u);                            /* session + host request */
    uh.seen = 0;
    uh.line_idle = 0;
    uh.hub_addr = 0;
    uh.st = UH_LOOKING;
}

/* a device is on the line: reset the bus and find the sound card */
static void uh_connect(void)
{
    uint32_t t;
    int ok = 0;
    if (sie_rd(S_DEVCTL) & 0x20u) {                     /* low speed (FSDev is bit 6, LSDev bit 5) */
        uh.st = UH_LOW;
        uh.tried = 1;
        return;
    }
    /* A root reset of 50 ms (USB 2.0 TDRSTR), then the device's recovery. A device that does not answer its first request
     * at all is reset again with a longer recovery (100, 200, 400, 800, 1600 ms): an Elektron Digitone II answers nothing
     * after 30 ms of reset and 30 ms of recovery. One that answered and failed later is not reset again. (Melodee's
     * 6e615760 does the same for hubs slow to start.) */
    for (t = 0; t < UH_ROOT_TRIES; t++) {
        sie_wr(S_POWER, 0x08u);                         /* bus reset */
        uh_wait(50);
        sie_wr(S_POWER, 0);
        uh_wait(100u << t);
        uh.next_addr = UH_FIRST_ADDR;
        uh.answered = 0;
        if ((ok = uh_probe(0)) || uh.answered)
            break;
    }
    if (ok) {
        uh_start_ep();
    } else {
        uh.st = UH_NOTCARD;
        uh.tried = 1;
    }
}

/* Main loop. usb_host_switch requests the mode; this finds and keeps a sound card. */
static void usb_host_task(uint32_t now)
{
    if (usb.detached)
        return;
    if (uh.want != uh.on) {
        usb.up = 0;                                     /* TIMER5 leaves the SIE to this context */
        RING_PUBLISH();
        usb.config = 0;
        usb.suspended = 0;
        uh_session_end();
        uh.fault = 0;
        uh.tried = 0;
        if (uh.want) {
            uac_stream(0);
            spk_stream(0);
#if FELUCCA_OTA
            so_r = so_w;
            sx_collect = 0;
#endif
            usb.sx_on = 0;
            fm1_usb_off();
            uh.on = 1;
            RING_PUBLISH();
            uh_host_up();
            uh.retry_ms = now;
        } else {
            uh.on = 0;
            RING_PUBLISH();
            uh.st = UH_OFF;
            fm1_usb_off();
            usb_start();                                /* a device again, at once (usb_retry keeps trying) */
        }
        return;
    }
    if (!uh.on)
        return;
    if (uh.fault) {                                     /* stall, or the controller stopped answering (TIMER5 cleared run) */
        uh_session_end();
        uh.fault = 0;
        uh_host_up();
        uh.retry_ms = now + 500u;
        return;
    }
    if (uh.run) {                                       /* 2 s and nothing came: a card pulled out of a hub (the hub still
                                                         * holds the line), or one that stopped: look again */
        if (uh.rx_seen != spk.frames) {
            uh.rx_seen = spk.frames;
            uh.rx_ms = now;
        } else if ((uint32_t)(now - uh.rx_ms) >= 2000u) {
            uh.run = 0;
            RING_PUBLISH();
            uh.fault = 1;
        }
        return;
    }
    if ((int32_t)(now - uh.t_ms) < 20 || (int32_t)(now - uh.retry_ms) < 0)
        return;
    uh.t_ms = now;
    if (!fm1_usb_host_line()) {
        uh.seen = 0;
        if (uh.line_idle < 5u) uh.line_idle++;
        if (uh.line_idle >= 5u) {                       /* debounce root disconnect while idle too */
            uh.tried = 0;
            uh.hub_addr = 0;
            uh.st = UH_LOOKING;
        }
        return;
    }
    uh.line_idle = 0;
    if (uh.tried) {
        if (uh.hub_addr && uh.hub_ports && (uint32_t)(now - uh.hub_poll_ms) >= 100u) {
            uint8_t b[4], p = uh.hub_poll_port;
            uh.hub_poll_ms = now;
            uh.hub_poll_port = p == uh.hub_ports ? 1u : (uint8_t)(p + 1u);
            if (uh_hub_status(p, b) && (b[2] & 1u) && (b[0] & 1u) && !(b[1] & 2u)) {
                uh_wait(100);                          /* newly attached device settles before port reset */
                if (uh_hub_status(p, b) && uh_hub_port_probe(p, (uint32_t)(b[0] | b[1] << 8))) {
                    uh_start_ep();
                }
            }
        }
        return;                                        /* direct failures wait for root unplug/replug */
    }
    if (uh.seen < 5u) {                                 /* 100 ms of a steady line before the bus reset */
        uh.seen++;
        return;
    }
    uh.seen = 0;
    uh_connect();
}

/* ------------------------------------------------------ TIMER5 ISR --- */
static void uh_fail(void)
{
    uh.run = 0;
    uh.fault = 1;
}

/* the card's packet, if one is in: into the ring (mono: each sample both sides), and the next asked for. An
 * isochronous error is a lost packet, never a fault. INDEX is 1 */
static void uh_audio_rx(uint32_t csr)
{
    uint32_t n, i, f, w;
    if (!(csr & 0x01u)) {
        if (csr & 0x0Cu)
            spk.odd++;
        if ((csr & 0x0Cu) || !(csr & 0x20u))
            sie_wr(S_RXCSR1, 0x20u);
        return;
    }
    n = sie_rd(S_RXCOUNT1) | (sie_rd(S_RXCOUNT2) << 8);
    if (n > 1024u)
        n = 1024u;
    if (n & (2u * uh.ch - 1u))
        spk.odd++;
    f = n / (2u * uh.ch);
    fm1_usb_rx_sync();
    w = sp_w;
    if (SP_N - (w - sp_r) < f)
        spk.overruns++;
    else {
        for (i = 0; i < f; i++) {
            const uint8_t *b = ep3rx + 2u * uh.ch * i;
            uint32_t l = (uint32_t)b[0] | (uint32_t)b[1] << 8;
            sp_ring[(w + i) & (SP_N - 1u)] = l | (uh.ch == 2u ? (uint32_t)b[2] | (uint32_t)b[3] << 8 : l) << 16;
        }
        RING_PUBLISH();
        sp_w = w + f;
        spk.pkts++;
    }
    spk.frames += f;                                    /* (all that came: spk_take measures the card's rate by it) */
    sie_wr(S_RXCSR1, 0x10u);                            /* the packet released */
    sie_wr(S_RXCSR1, 0x20u);                            /* and the next asked for */
}

static void uh_poll(void)                               /* from usb_poll, outside the render; only while uh.run */
{
    uint32_t csr;
    if (!fm1_usb_host_line()) {
        /* EOP also drives SE0 briefly. Require 8 ms of idle samples, not one sample during a packet. */
        if (++uh.line_idle >= 16u)
            uh_fail();
        return;
    }
    uh.line_idle = 0;
    sie_wr(S_INDEX, 1);
    csr = sie_rd(S_RXCSR1);
    if (csr & 0x40u) {                                  /* RxStall: the endpoint is gone */
        uh_fail();
        return;
    }
    uh_audio_rx(csr);
}

/* TIMER5, nested in the render, as spk_service: a packet a millisecond into a one-packet buffer cannot wait for a
 * render to end. The receive alone; usb_poll never runs nested, so the two never interleave */
static void usb_host_audio_poll(void)
{
    uint32_t csr;
    if (!uh.run)
        return;
    sie_wr(S_INDEX, 1);
    csr = sie_rd(S_RXCSR1);
    if (!(csr & 0x40u))                                 /* (a stall: uh_poll's) */
        uh_audio_rx(csr);
}

/* ------------------------------------------- what usb.c asks --- */
static int uh_poll_host(void)
{
    if (!uh.on)
        return 0;
    if (uh.run)
        uh_poll();
    return 1;
}
static int uh_is_host(void) { return uh.on; }
static void uh_stop(void)
{
    uh_session_end();
    uh.want = uh.on = 0;
}
