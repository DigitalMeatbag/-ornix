/* x86-64 musl, x87 extended precision and distinct double overloads. */
typedef char sdk_integer[sizeof(__SIZE_TYPE__) == 8 ? 1 : -1];
typedef char sdk_real[sizeof(long double) == 16 && __LDBL_MANT_DIG__ == 64
                      && __LDBL_MAX_EXP__ == 16384 && __DBL_MANT_DIG__ == 53 ? 1 : -1];
void sdk_size(__SIZE_TYPE__) {}
void sdk_wide(long double) {}
void sdk_wide(double) {}
