#include <stddef.h>

int main(void)
{
    wchar_t lower[] = L"þ";
    wchar_t upper[] = L"Þ";
    return !(sizeof(lower) == 2 * sizeof(wchar_t) && lower[0] == 0xfe &&
             lower[1] == 0 && upper[0] == 0xde && upper[1] == 0);
}
