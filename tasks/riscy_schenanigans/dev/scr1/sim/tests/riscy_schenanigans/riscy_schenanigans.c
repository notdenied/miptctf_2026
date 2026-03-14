#include "sc_print.h"

/*
 *   funct3=000: 0xdeadbeef
 *   funct3=001: 0xcafebabe
 *   funct3=010: 0x8badf00d
 *   funct3=011: 0x12345678
 */

static int test_const_loads(void)
{
    register unsigned int result __asm__("x10");
    const unsigned int expected[] = { 0xdeadbeef, 0xcafebabe, 0x8badf00d, 0x12345678 };

    result = 0;
    __asm__ volatile (".word 0x0000050B" : "+r"(result) : : );
    if (result != expected[0]) { sc_printf("FAIL const 0xdeadbeef\n"); return 1; }

    result = 0;
    __asm__ volatile (".word 0x0000150B" : "+r"(result) : : );
    if (result != expected[1]) { sc_printf("FAIL const 0xcafebabe\n"); return 1; }

    result = 0;
    __asm__ volatile (".word 0x0000250B" : "+r"(result) : : );
    if (result != expected[2]) { sc_printf("FAIL const 0x8badf00d\n"); return 1; }

    result = 0;
    __asm__ volatile (".word 0x0000350B" : "+r"(result) : : );
    if (result != expected[3]) { sc_printf("FAIL const 0x12345678\n"); return 1; }

    sc_printf("PASS: all 4 constant loads\n");
    return 0;
}

static int test_xor_alias(void)
{
    unsigned int a = 0x12345678;
    unsigned int b = 0x0F0F0F0F;
    unsigned int expected = a ^ b;
    unsigned int result;

    __asm__ volatile (
        "mv x11, %1\n\t"
        "mv x12, %2\n\t"
        ".word 0x00C5852B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(a), "r"(b) : "x10", "x11", "x12"
    );

    if (result != expected) {
        sc_printf("FAIL XOR alias: expected 0x%x, got 0x%x\n", expected, result);
        return 1;
    }
    sc_printf("PASS: XOR alias\n");
    return 0;
}

static int test_sll2(void)
{
    unsigned int val = 0x12345678;
    unsigned int expected = val << 2;
    unsigned int result;

    __asm__ volatile (
        "mv x11, %1\n\t"
        ".word 0x0005952B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(val) : "x10", "x11"
    );

    if (result != expected) {
        sc_printf("FAIL SLL2: expected 0x%x, got 0x%x\n", expected, result);
        return 1;
    }
    sc_printf("PASS: SLL by 2\n");
    return 0;
}

static int test_srl2(void)
{
    unsigned int val = 0x12345678;
    unsigned int expected = val >> 2;
    unsigned int result;

    __asm__ volatile (
        "mv x11, %1\n\t"
        ".word 0x0005A52B\n\t"
        "mv %0, x10"
        : "=r"(result) : "r"(val) : "x10", "x11"
    );

    if (result != expected) {
        sc_printf("FAIL SRL2: expected 0x%x, got 0x%x\n", expected, result);
        return 1;
    }
    sc_printf("PASS: SRL by 2\n");
    return 0;
}

int main(void)
{
    if (test_const_loads()) return 1;
    if (test_xor_alias())  return 1;
    if (test_sll2())       return 1;
    if (test_srl2())       return 1;
    sc_printf("All custom instruction tests PASSED\n");
    return 0;
}
