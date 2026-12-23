/* SPDX-License-Identifier: GPL-3.0-only */
/* AISLING FX-1's port as a host (usb_host.c) against pretend devices on a pretend SIE: sound cards of several kinds,
 * straight in and through a hub, and things that are no sound card. The registers are an array; sie_rd / sie_wr are
 * here, and answer as the controller does with the device attached. It proves the requests, their order, the ring and
 * the rate; it cannot prove the controller itself. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define RING_PUBLISH() __asm__ volatile("" ::: "memory")
#define FELUCCA_UAC 1
#define FELUCCA_SPK 1
#define FELUCCA_HOST 1
static volatile uint32_t fm1_ms;
static uint32_t regs[64], nregs, regadr[64];
static volatile uint32_t *fake_reg(uint32_t a)
{
    uint32_t i;
    for (i = 0; i < nregs; i++)
        if (regadr[i] == a)
            return &regs[i];
    if (nregs >= 64)
        abort();
    regadr[nregs] = a;
    return &regs[nregs++];
}
static void sie_wr(uint32_t r, uint32_t v);
static uint32_t sie_rd(uint32_t r);
static void world_ms(void);
static void fm1_delay_ms(uint32_t n) { while (n--) world_ms(); }
static void fm1_wdt_feed(void) { world_ms(); }
#include "usb.c"

#define CON0 0x11800u
/* ------------------------------------------------------- the devices --- */
struct dev {
    const uint8_t *cfg;
    uint32_t ncfg;
    int hub, low, dead;             /* dead: resets it ignores before it answers */
    double rate;                    /* what it really sends */
    int ch;
    /* state */
    int addr, conf, alt, setrate;
    uint32_t acc;
};
static struct dev *root, *child;    /* on the socket; on the hub's port 2 */
static int child_chg, child_reset, child_en;
static uint8_t sie[32], rsp[1100], pend[1024];
static uint32_t rsp_n, rsp_at, pend_n, wanted, no_room, set_addr = 0xFFFFu;
static uint8_t last_setup[8];
static double ph;
static int bad;
#define CHECK(c, ...) do { if (!(c)) { bad++; printf("  FAIL line %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

static struct dev *at(uint32_t a)
{
    if (root && !root->low && root->dead <= 0 && (uint32_t)root->addr == a)
        return root;
    if (root && root->hub && child && child_en && !child->low && (uint32_t)child->addr == a)
        return child;
    return 0;
}
static int setup(struct dev *d, const uint8_t *s)       /* 0 a stall */
{
    static const uint8_t HUBD[9] = {9, 0x29, 4, 0, 0, 25, 0, 0, 0xFF};
    uint16_t val = s[2] | s[3] << 8, idx = s[4] | s[5] << 8, len = s[6] | s[7] << 8;
    uint32_t i;
    memcpy(last_setup, s, 8);
    rsp_n = rsp_at = 0;
    if (s[0] == 0x80 && s[1] == 6 && val == 0x0100) {
        uint8_t dd[18] = {18, 1, 0, 2, d->hub ? 9 : 0, 0, 0, 64, 1, 2, 3, 4, 0, 1, 1, 2, 0, 1};
        memcpy(rsp, dd, rsp_n = 18);
    } else if (s[0] == 0x80 && s[1] == 6 && val == 0x0200)
        memcpy(rsp, d->cfg, rsp_n = d->ncfg);
    else if (s[0] == 0x80 && s[1] == 6 && val >> 8 == 3) {
        static const char NAME[] = "USB Audio Device";
        if (!(val & 255))
            memcpy(rsp, "\x04\x03\x09\x04", rsp_n = 4);
        else {
            for (i = 0; NAME[i]; i++)
                rsp[2 + 2 * i] = (uint8_t)NAME[i], rsp[3 + 2 * i] = 0;
            rsp[0] = (uint8_t)(rsp_n = 2 + 2 * i), rsp[1] = 3;
        }
    } else if (s[0] == 0 && s[1] == 5)
        set_addr = val;
    else if (s[0] == 0 && s[1] == 9)
        d->conf = val;
    else if (s[0] == 1 && s[1] == 11)
        d->alt = val;
    else if (s[0] == 0x22 && s[1] == 1)
        d->setrate = 1;                                 /* (its data follows) */
    else if (d->hub && s[0] == 0xA0)
        memcpy(rsp, HUBD, rsp_n = 9);
    else if (d->hub && s[0] == 0xA3) {
        uint32_t st = 0x100;
        if (idx == 2 && child)
            st |= 1 | (child_en ? 2 : 0) | (child->low ? 0x200 : 0);
        rsp[0] = (uint8_t)st, rsp[1] = (uint8_t)(st >> 8);
        rsp[2] = idx == 2 ? (child_chg ? 1 : 0) | (child_reset ? 0x10 : 0) : 0, rsp[3] = 0;
        rsp_n = 4;
    } else if (d->hub && s[0] == 0x23) {
        if (s[1] == 3 && val == 4 && idx == 2 && child)
            child_reset = child_en = 1, child->addr = child->conf = child->alt = 0;
        if (s[1] == 1 && val == 16 && idx == 2)
            child_chg = 0;
        if (s[1] == 1 && val == 20 && idx == 2)
            child_reset = 0;
    } else
        return 0;
    if (rsp_n > len)
        rsp_n = len;
    return 1;
}
static void sie_wr(uint32_t r, uint32_t v)
{
    struct dev *d = at(sie[S_FADDR]);
    if (r == S_POWER && (v & 8) && uh.on && root)
        root->addr = root->conf = root->alt = 0, root->dead--, child_en = 0;
    if (r == 17 && uh.on && sie[S_INDEX] == 0) {        /* CSR0 */
        uint32_t n;
        sie[17] = 0;
        if (v == 0x0A)
            sie[17] = !d ? 0x10 : setup(d, ep0buf) ? 0 : 0x04;
        else if (v == 0x20 || v == 0x60) {
            n = v == 0x60 ? 0 : rsp_n - rsp_at < 64 ? rsp_n - rsp_at : 64;
            memcpy(ep0buf, rsp + rsp_at, n);
            rsp_at += n;
            sie[S_COUNT0] = (uint8_t)n;
            sie[17] = 1;
            if (v == 0x60 && set_addr != 0xFFFFu) {
                if (d)
                    d->addr = (int)set_addr;
                set_addr = 0xFFFFu;
            }
        } else if (v == 0x02 && d && d->setrate == 1)
            d->setrate = ep0buf[0] | ep0buf[1] << 8 | ep0buf[2] << 16;
        return;
    }
    if (r == S_RXCSR1 && uh.on && sie[S_INDEX] == 1) {
        if (v == 0x10)
            pend_n = 0;
        if (v == 0x20)
            wanted = 1;
        return;
    }
    sie[r] = (uint8_t)v;
}
static uint32_t sie_rd(uint32_t r)
{
    if (r == S_DEVCTL && uh.on)
        return root && root->low ? 0x20 : 0x40;
    if (uh.on && sie[S_INDEX] == 1) {
        if (r == S_RXCSR1)
            return (pend_n ? 1 : 0) | (wanted ? 0x20 : 0);
        if (r == S_RXCOUNT1)
            return pend_n & 255;
        if (r == S_RXCOUNT2)
            return pend_n >> 8;
    }
    return r == 17 || r == S_COUNT0 ? sie[r] : uh.on ? 0 : sie[r];
}
static void world_ms(void)                              /* a frame: the card's packet, if it was asked for */
{
    struct dev *d;
    fm1_ms++;
    *fake_reg(CON0) = (*fake_reg(CON0) & ~(3u << 16)) | (root ? 2u << 16 : 0);
    if (!uh.on || !uh.run)
        return;
    d = at(sie[S_FADDR]);
    if (d && d->conf && d->alt && d->rate > 0) {
        uint32_t n = (d->acc += (uint32_t)(d->rate + 0.5)) / 1000u, i;
        int c;
        d->acc %= 1000u;
        if (pend_n || !wanted) {
            no_room++;
            ph += n * 1000.0 / d->rate;
            return;
        }
        for (i = 0; i < n; i++, ph += 1000.0 / d->rate) {
            int16_t v = (int16_t)lrint(sin(2 * M_PI * ph) * 16000.0);
            for (c = 0; c < d->ch; c++)
                memcpy(pend + 2 * (i * d->ch + c), &v, 2);
        }
        memcpy(ep3rx, pend, pend_n = n * 2 * d->ch);
        wanted = 0;
    }
}

/* ----------------------------------------------------- the FM-1's side --- */
static int16_t out[44100 * 20][2];
static long nout;
static double t_out;
static void run_ms(uint32_t ms, int rec)                /* TIMER5 twice a ms, now and then nested in a render; the takes */
{
    static uint32_t k;
    uint32_t end = fm1_ms + ms;
    while (fm1_ms < end) {
        world_ms();
        if (++k % 7 < 3)
            usb_host_audio_poll(), usb_host_audio_poll();
        else
            usb_poll(), usb_poll();
        usb_host_task(fm1_ms);
        usb_retry(fm1_ms);
        for (; t_out < fm1_ms; t_out += 512.0 / 44.1) {
            int b;
            for (b = 0; b < 2; b++) {
                int16_t d[512];
                spk_take(d, 256);
                if (rec && nout + 256 <= (long)(sizeof out / sizeof out[0]))
                    memcpy(out[nout], d, sizeof d), nout += 256;
            }
        }
    }
}
static void tone(const char *what)                      /* the last 6 s: 1 kHz, clean, both sides alike */
{
    long i, a = nout - 44100 * 6, zc = 0, diff = 0;
    double err = 0, sig = 0, f, w;
    for (i = a + 1; i < nout; i++)
        zc += (out[i - 1][0] < 0) != (out[i][0] < 0), diff += out[i][0] != out[i][1];
    f = zc / 2.0 / 6.0;
    w = 2 * M_PI * 1000.0 / 44100.0;
    for (i = a + 2; i < nout; i++) {
        double p = 2 * cos(w) * out[i - 1][0] - out[i - 2][0];
        err += (out[i][0] - p) * (out[i][0] - p), sig += (double)out[i][0] * out[i][0];
    }
    printf("  %s: %.2f Hz, residual %.1f dB, level %.0f\n", what, f, 10 * log10(err / sig), sqrt(sig / (nout - a)));
    CHECK(fabs(f - 1000) < 0.3 && 10 * log10(err / sig) < -55 && !diff && sig / (nout - a) > 1e8, "%s: the sound", what);
}

/* ------------------------------------------------- configurations --- */
#define IFACE(n, alt, ep, cls, sub) 9, 4, n, alt, ep, cls, sub, 0, 0
#define FMT1(ch, r) 11, 0x24, 2, 1, ch, 2, 16, 1, (r) & 255, (r) >> 8 & 255, (r) >> 16
#define FMT2(ch) 14, 0x24, 2, 1, ch, 2, 16, 2, 0x44, 0xAC, 0, 0x80, 0xBB, 0
#define EPIN(ep, mps) 9, 5, 0x80 | (ep), 5, (mps) & 255, (mps) >> 8, 1, 0, 0
#define EPOUT(ep, mps) 9, 5, ep, 9, (mps) & 255, (mps) >> 8, 1, 0, 0
#define HEAD(n) 9, 2, (n) & 255, (n) >> 8, 3, 1, 0, 0x80, 50
static const uint8_t C_ST[] = {HEAD(103), IFACE(0, 0, 0, 1, 1), IFACE(1, 0, 0, 1, 2), IFACE(1, 1, 1, 1, 2), FMT2(2),
    EPOUT(1, 200), IFACE(2, 0, 0, 1, 2), IFACE(2, 1, 1, 1, 2), FMT2(2), EPIN(2, 196), 3, 0xFF, 0};   /* out and in, both rates */
static const uint8_t C_MONO[] = {HEAD(47), IFACE(0, 0, 0, 1, 1), IFACE(1, 1, 1, 1, 2), FMT1(1, 48000), EPIN(4, 100)};
static const uint8_t C_441[] = {HEAD(47), IFACE(0, 0, 0, 1, 1), IFACE(1, 1, 1, 1, 2), FMT1(2, 44100), EPIN(4, 180)};
static const uint8_t C_MIDI[] = {HEAD(27), IFACE(0, 0, 0, 1, 1), IFACE(1, 0, 2, 1, 3)};
static const uint8_t C_HUB[] = {HEAD(25), IFACE(0, 0, 1, 9, 0), 7, 5, 0x81, 3, 1, 0, 12};
static uint8_t c_long[1000];

static struct dev mk(const uint8_t *c, uint32_t n, double rate, int ch)
{
    struct dev d;
    memset(&d, 0, sizeof d);
    d.cfg = c, d.ncfg = n, d.rate = rate, d.ch = ch;
    return d;
}
static void unplugged(void)
{
    root = child = 0;
    child_en = child_chg = child_reset = 0;
    run_ms(1500, 0);
    CHECK(uh.st == UH_LOOKING && !uh.run && !spk.card, "unplugged: st %d run %d", uh.st, uh.run);
}
static void card(const char *what, struct dev *d, int hub, int r48, uint32_t wait)
{
    static struct dev h;
    uint32_t dry, lost;
    h = mk(C_HUB, sizeof C_HUB, 0, 0);
    h.hub = 1;
    nout = 0;
    no_room = 0;
    if (hub)
        child = d, child_chg = 1, root = &h;
    else
        root = d;
    run_ms(wait, 0);
    CHECK(uh.st == UH_CARD && uh.run && spk.card, "%s: found: st %d", what, uh.st);
    CHECK(!strcmp(uh.name, "USB Audio Device"), "%s: its name \"%s\"", what, uh.name);
    CHECK(d->conf == 1 && d->alt == 1, "%s: selected", what);
    run_ms(4000, 0);
    dry = spk.underruns, lost = spk.overruns + no_room;
    run_ms(10000, 1);
    CHECK(spk.r48 == r48, "%s: 48 kHz? %d", what, spk.r48);
    CHECK(spk.underruns == dry && spk.overruns + no_room == lost, "%s: %u dry, %u lost", what, spk.underruns - dry,
          spk.overruns + no_room - lost);
    tone(what);
}

int main(void)
{
    struct dev a;
    uint32_t k;
    uh_aud_t u;
    /* the descriptors, cut at every length: never read past the end (each cut in its own block), never a wrong find */
    for (k = 0; k <= sizeof C_ST; k++) {
        uint8_t *p = malloc(k ? k : 1);
        memcpy(p, C_ST, k);
        CHECK(uh_parse_uac(p, k, &u) == (k >= 100), "cut at %u: %d", k, u.found);
        free(p);
    }
    CHECK(u.ep == 2 && u.iface == 2 && u.alt == 1 && u.ch == 2 && u.setf && !u.r48 && u.mps == 196, "the stereo input");
    CHECK(uh_parse_uac(C_MONO, sizeof C_MONO, &u) && u.ch == 1 && u.r48 && u.mps == 100, "the mono input");
    CHECK(!uh_parse_uac(C_MIDI, sizeof C_MIDI, &u), "a MIDI device");

    usb_start();
    run_ms(50, 0);
    CHECK(usb.up && !uh.on, "a device at the start");
    usb_host_switch(1);
    run_ms(300, 0);
    CHECK(uh.on && uh.st == UH_LOOKING, "a host, looking");

    a = mk(C_ST, sizeof C_ST, 44100, 2);
    card("stereo, both rates", &a, 0, 0, 1000);
    CHECK(a.setrate == 44100, "asked for 44,100: %d", a.setrate);
    unplugged();
    a = mk(C_MONO, sizeof C_MONO, 48000, 1);
    card("mono, 48 kHz only", &a, 0, 1, 1000);
    unplugged();
    a = mk(C_ST, sizeof C_ST, 48000, 2);
    card("says 44.1, sends 48", &a, 0, 1, 1000);
    unplugged();
    a = mk(C_441, sizeof C_441, 44145, 2);
    a.rate = 44145;
    card("a clock 0.1 % fast", &a, 0, 0, 1000);
    unplugged();
    a = mk(C_441, sizeof C_441, 44100, 2);
    a.dead = 3;
    card("slow to wake", &a, 0, 0, 3000);
    unplugged();
    a = mk(C_441, sizeof C_441, 44100, 2);
    card("through a hub", &a, 1, 0, 2000);
    child = 0, child_en = 0, child_chg = 1;             /* out of the hub, the hub still there; and back */
    run_ms(5000, 0);
    CHECK(!spk.card && uh.st == UH_NOTCARD, "out of the hub: st %d", uh.st);
    a = mk(C_441, sizeof C_441, 44100, 2);
    child = &a, child_chg = 1;
    run_ms(2000, 0);
    CHECK(uh.run && spk.card, "back in the hub: st %d", uh.st);
    unplugged();
    memcpy(c_long, C_441, sizeof C_441);                /* a long configuration, more after the card */
    c_long[2] = 1000 & 255, c_long[3] = 1000 >> 8;
    for (k = sizeof C_441; k + 7 <= 1000; k += 7)
        c_long[k] = 7, c_long[k + 1] = 0x25;
    a = mk(c_long, 1000, 44100, 2);
    card("a 1,000-byte configuration", &a, 0, 0, 1000);
    unplugged();

    a = mk(C_MIDI, sizeof C_MIDI, 0, 0);
    root = &a;
    run_ms(1000, 0);
    CHECK(uh.st == UH_NOTCARD && !uh.run, "MIDI: st %d", uh.st);
    unplugged();
    a = mk(C_441, sizeof C_441, 44100, 2);
    a.low = 1;
    root = &a;
    run_ms(1000, 0);
    CHECK(uh.st == UH_LOW, "low speed: st %d", uh.st);
    unplugged();

    a = mk(C_441, sizeof C_441, 44100, 2);              /* back to the computer while a card plays; and again */
    root = &a;
    run_ms(1000, 0);
    CHECK(uh.run, "playing before the switch");
    usb_host_switch(0);
    run_ms(20, 0);
    CHECK(!uh.on && !uh.run && !spk.card && usb.up && uh.st == UH_OFF, "a device again");
    nout = 0;
    run_ms(500, 1);
    for (k = 0; k < (uint32_t)nout && !out[k][0]; k++)
        ;
    CHECK(k == (uint32_t)nout, "silent with no computer");
    a = mk(C_441, sizeof C_441, 44100, 2);
    usb_host_switch(1);
    run_ms(1500, 0);
    CHECK(uh.run && spk.card, "a host again");
    usb_detach();                                       /* an update being written: the port is left alone for good */
    usb_host_switch(1);
    run_ms(500, 0);
    CHECK(!uh.on && !uh.run && !usb.up, "detached");
    printf(bad ? "usb-host: %d FAILED\n" : "usb-host: ok\n", bad);
    return bad != 0;
}
