#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#include <unistd.h>
#include <sys/mman.h>

typedef void (*init3_fn)(int, char **, char **);

static volatile uint32_t g_state = 0;
static volatile uint32_t g_marks = 0;
static jmp_buf g_jb;
static uint8_t *g_rules = NULL;
static size_t g_rules_len = 0;

static uint32_t xs32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

static void xor_dec(char *out, const uint8_t *in, size_t n, uint8_t key) {
    for (size_t i = 0; i < n; ++i) out[i] = (char)(in[i] ^ key);
    out[n] = '\0';
}

static const uint8_t s_usage[] = {
    0xa4, 0xa2, 0xb0, 0xb6, 0xb4, 0xeb, 0xf1, 0xf4, 0xa2,
    0xf1, 0xed, 0xb7, 0xbd, 0xb0, 0xb6, 0xef, 0xdb
};

static const uint8_t s_ok[] = { 0x07, 0x03 };
static const uint8_t s_nope[] = { 0x18, 0x19, 0x06, 0x13 };

static const uint8_t s_fake_prefix[] = {
    0xff, 0xfb, 0xe2, 0xe6, 0xf1, 0xe6, 0xf4, 0xe9
};

static const uint8_t s_real_prefix[] = {
    0x18, 0x1c, 0x05, 0x01, 0x2e
};

static void print_usage(const char *a) {
    char b[32];
    xor_dec(b, s_usage, sizeof(s_usage), 0xd1);
    fprintf(stderr, b, a);
}

static void print_ok(void) {
    char b[8];
    xor_dec(b, s_ok, sizeof(s_ok), 0x68);
    puts(b);
}

static void print_nope(void) {
    char b[8];
    xor_dec(b, s_nope, sizeof(s_nope), 0x76);
    puts(b);
}

static void get_fake_prefix(char out[9]) {
    xor_dec(out, s_fake_prefix, sizeof(s_fake_prefix), 0x92);
}

static void get_real_prefix(char out[6]) {
    xor_dec(out, s_real_prefix, sizeof(s_real_prefix), 0x55);
}

static uint8_t rol8(uint8_t x) {
    return (uint8_t)((x << 1) | (x >> 7));
}

static uint8_t ror8(uint8_t x, unsigned n) {
    return (uint8_t)((x >> n) | (x << (8 - n)));
}

static uint32_t rol32(uint32_t x, unsigned n) {
    return (x << n) | (x >> (32 - n));
}

static const uint8_t enc_rules[] = {
    0x9e, 0x29, 0x55, 0x56, 0xd4, 0x6a, 0xe4, 0xde,
    0xae, 0x53, 0xaf, 0xfc, 0x24, 0x44, 0x1f, 0xd2,
    0x4a, 0xad, 0xa9, 0xd2, 0x14, 0x5a, 0x0f, 0xd4,
    0x0f, 0x7d, 0xd2, 0xd5, 0x42, 0x7d, 0xf0, 0x9a,
    0x1b, 0x3f, 0xa0, 0x59, 0x9f, 0x67, 0x0d, 0x76,
    0xad, 0xbb, 0x43, 0xce, 0x97, 0x3a, 0xcd, 0xc0,
    0x3f, 0xcc, 0x90, 0x78, 0x83, 0x42, 0xa2, 0x30,
    0xff, 0x25, 0xcf, 0x37, 0x6d, 0xe9, 0xb3, 0x8a,
    0xd7, 0xc6, 0xfa, 0x38, 0x54, 0x85, 0x6f, 0x83,
    0x24, 0x35, 0xf2, 0xee, 0xb7, 0x6a, 0xf4, 0xfa,
    0x5d, 0x8d, 0x34, 0xc7, 0x1a, 0x2d, 0xb1, 0x53,
    0x82, 0xb0, 0x0c, 0x41
};

static void decrypt_rules(void) {
    if (g_rules) return;
    if (g_marks != 0x0fu || g_state != 0x698b95c7u) _exit(23);

    g_rules_len = sizeof(enc_rules);
    g_rules = (uint8_t *)malloc(g_rules_len);
    if (!g_rules) _exit(24);

    uint32_t s = (uint32_t)g_state;
    for (size_t i = 0; i < g_rules_len; ++i)
        g_rules[i] = enc_rules[i] ^ (uint8_t)(xs32(&s) & 0xffu);
}

__attribute__((noinline, noclone))
static int real_check(const char *s) {
    char prefix[6];
    get_real_prefix(prefix);
    decrypt_rules();

    size_t n = strlen(s);
    if (n != 23) return 0;
    if (memcmp(s, prefix, 5) != 0) return 0;
    if (s[22] != '}') return 0;

    for (size_t off = 0; off < g_rules_len; off += 4) {
        uint8_t op   = g_rules[off + 0];
        uint8_t idx  = g_rules[off + 1];
        uint8_t imm  = g_rules[off + 2];
        uint8_t want = g_rules[off + 3];
        uint8_t ch   = (uint8_t)s[idx];
        uint8_t got  = 0;

        switch (op & 3u) {
            case 0: got = (uint8_t)(ch ^ imm); break;
            case 1: got = (uint8_t)(ch + imm); break;
            case 2: got = (uint8_t)(ch - imm); break;
            default: got = (uint8_t)(rol8(ch) ^ imm); break;
        }

        if (got != want) return 0;
    }

    return 1;
}

__attribute__((noinline, noclone))
static int placeholder(const char *s) {
    static const uint8_t enc_tbl[27] = {
        0x53, 0xdc, 0xe5, 0xf8, 0x5d, 0x7a, 0x64, 0xad,
        0x1f, 0xe5, 0xef, 0xa4, 0xea, 0x44, 0x89, 0x83,
        0xe8, 0xd0, 0xf9, 0xae, 0xe1, 0x43, 0x8f, 0x8f,
        0xb0, 0x87, 0x43
    };
    static const uint8_t grp_ck[4] = { 0x0a, 0x7a, 0x67, 0x61 };
    static const int grp_start[4] = { 0, 7, 14, 21 };
    static const int grp_end[4]   = { 7, 14, 21, 27 };

    char prefix[9];
    get_fake_prefix(prefix);

    if (strlen(s) != 36) return 0;
    if (memcmp(s, prefix, 8) != 0) return 0;
    if (s[35] != '}') return 0;

    const uint8_t *b = (const uint8_t *)s + 8;

    for (int g = 0; g < 4; g++) {
        uint8_t ck = 0xa5u;
        for (int i = grp_start[g]; i < grp_end[g]; i++) {
            ck = (uint8_t)(ck + b[i]);
            ck = ror8((uint8_t)(ck ^ b[i]), 3);
        }
        if (ck != grp_ck[g]) return 0;
    }

    uint32_t s0 = 0x13371337u;
    uint32_t s1 = 0xcafebabeu;

    for (int i = 0; i < 27; i++) {
        uint32_t shift = (uint32_t)(i & 3) << 3;
        uint8_t expect = enc_tbl[i] ^ (uint8_t)(s0 >> shift);
        if (b[i] != expect) return 0;
        uint32_t t = (s0 ^ ((uint32_t)b[i] * 0x9e3779b9u)) & 0xffffffffu;
        s0 = (s1 + rol32(t, 5)) & 0xffffffffu;
        s1 = (t ^ (s1 * 0x6b43a9b5u)) & 0xffffffffu;
    }

    return ((s0 ^ s1) & 0xffffffffu) == 0x0e7aee81u;
}

int main(int argc, char **argv);

static void patch_call_in_main(void) {
    uint8_t *p = (uint8_t *)(uintptr_t)main;
    uintptr_t page = (uintptr_t)p & ~(uintptr_t)0xfffu;

    if (mprotect((void *)page, 0x3000, PROT_READ | PROT_WRITE | PROT_EXEC) != 0)
        _exit(40);

    for (size_t i = 0; i < 512; i++) {
        if (p[i] == 0xe8) {
            int32_t rel;
            memcpy(&rel, &p[i + 1], sizeof(rel));
            uintptr_t target = (uintptr_t)(&p[i] + 5) + (uintptr_t)(intptr_t)rel;
            if (target == (uintptr_t)placeholder) {
                int32_t nr = (int32_t)((intptr_t)real_check - (intptr_t)(&p[i] + 5));
                memcpy(&p[i + 1], &nr, sizeof(nr));
                return;
            }
        }
    }

    _exit(41);
}

static void preinit_stage(int argc, char **argv, char **envp) {
    (void)argc;
    (void)argv;
    (void)envp;
    g_state = 0x13572468u ^ 0x42424242u;
    g_marks = 0x01u;
}

__attribute__((used, section(".preinit_array")))
static init3_fn preinit_slot = preinit_stage;

__attribute__((constructor(201)))
static void ctor_seed(void) {
    g_state ^= 0x11111111u;
    g_marks ^= 0x02u;
}

static void bounce_once(void) {
    longjmp(g_jb, 1);
}

__attribute__((constructor(202)))
static void ctor_bounce(void) {
    if (setjmp(g_jb) == 0) {
        g_state ^= 0x22222222u;
        g_marks ^= 0x04u;
        bounce_once();
    } else {
        g_state ^= 0x0badc0deu;
        g_marks ^= 0x08u;
    }
}

__attribute__((constructor(203)))
static void ctor_patch_final(void) {
    if (g_marks != 0x0fu || g_state != 0x698b95c7u) _exit(31);
    patch_call_in_main();
}

int main(int argc, char **argv) {
    if (argc != 2) {
        print_usage(argv[0]);
        return 1;
    }

    if (placeholder(argv[1])) {
        print_ok();
        return 0;
    }

    print_nope();
    return 1;
}

