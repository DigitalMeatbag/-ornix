#include <limits.h>
#include <stdalign.h>
#include <stdckdint.h>
int main(void)
{
    volatile unsigned max = UINT_MAX;
    volatile int min = INT_MIN;
    unsigned n;
    int signed_result;
    if (!ckd_add(&n, max, 1) || n || !ckd_mul(&n, max, 2) || n != max - 1)
        return 1;
    if (!ckd_sub(&signed_result, min, 1) || signed_result != INT_MAX)
        return 1;
    if (ckd_add(&n, 3, 4) || n != 7 || ckd_mul(&n, n, 6) || n != 42)
        return 1;
    return alignof(long) != 8 || ckd_sub(&n, n, 1) || n != 41;
}
