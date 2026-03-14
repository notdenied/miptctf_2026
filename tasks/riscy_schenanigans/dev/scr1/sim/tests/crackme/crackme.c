#include "sc_print.h"

#define FLAG_WORDS 8

static const unsigned int expected[FLAG_WORDS] = {
    0xd301b563,
    0xa2765350,
    0x6ddf9ecc,
    0xf18ba091,
    0x2fcfe658,
    0x40c87e2d,
    0x292e330f,
    0x828cd02f,
};

static unsigned char flag_buf[FLAG_WORDS * 4] __attribute__((aligned(4))) = {
    'm','i','p','t','{',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',
    ' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ',' ','}'
};

static inline unsigned int custom_load(unsigned int funct3)
{
    register unsigned int r __asm__("x10") = 0;
    switch (funct3 & 3) {
        case 0: __asm__ volatile (".word 0x0000050B" : "+r"(r) : : ); break;
        case 1: __asm__ volatile (".word 0x0000150B" : "+r"(r) : : ); break;
        case 2: __asm__ volatile (".word 0x0000250B" : "+r"(r) : : ); break;
        case 3: __asm__ volatile (".word 0x0000350B" : "+r"(r) : : ); break;
    }
    return r;
}

static inline unsigned int custom_xor(unsigned int a, unsigned int b)
{
    unsigned int result;
    __asm__ volatile (
        "mv x11, %1\n\t"
        "mv x12, %2\n\t"
        ".word 0x00C5852B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(a), "r"(b) : "x10", "x11", "x12"
    );
    return result;
}

static inline unsigned int custom_sll2(unsigned int x)
{
    unsigned int result;
    __asm__ volatile (
        "mv x11, %1\n\t"
        ".word 0x0005952B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(x) : "x10", "x11"
    );
    return result;
}

static inline unsigned int custom_srl2(unsigned int x)
{
    unsigned int result;
    __asm__ volatile (
        "mv x11, %1\n\t"
        ".word 0x0005A52B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(x) : "x10", "x11"
    );
    return result;
}

static unsigned int mix(unsigned int x)
{
    return custom_xor(custom_sll2(x), custom_srl2(x));
}

static void feistel_round(unsigned int *L, unsigned int *R)
{
    unsigned int fR = mix(*R & 0xFFFF);
    unsigned int newL = *R & 0xFFFF;
    unsigned int newR = (*L ^ fR) & 0xFFFF;
    *L = newL;
    *R = newR;
}

static void transform(unsigned int *words)
{
    for (int i = 0; i < FLAG_WORDS; i++) {
        words[i] = custom_xor(words[i], custom_load(i % 4));
    }

    for (int i = 0; i < FLAG_WORDS; i++) {
        unsigned int L = words[i] >> 16;
        unsigned int R = words[i] & 0xFFFF;
        feistel_round(&L, &R);
        feistel_round(&L, &R);
        words[i] = (L << 16) | R;
    }

    for (int i = 1; i < FLAG_WORDS; i++) {
        words[i] = custom_xor(words[i], words[i - 1]);
    }

    for (int i = 0; i < FLAG_WORDS; i++) {
        words[i] = custom_xor(words[i], custom_load((FLAG_WORDS - 1 - i) % 4));
    }
}

int main(void)
{
    unsigned int words[FLAG_WORDS];
    int i;

    for (i = 0; i < FLAG_WORDS; i++) {
        unsigned char *p = &flag_buf[i * 4];
        words[i] = (unsigned int)p[0] | ((unsigned int)p[1] << 8) |
                   ((unsigned int)p[2] << 16) | ((unsigned int)p[3] << 24);
    }

    transform(words);

    for (i = 0; i < FLAG_WORDS; i++) {
        if (words[i] != expected[i]) {
            sc_printf("hell nah");
            return 1;
        }
    }

    sc_printf("yeah here we go");
    return 0;
}
