#include <stdio.h>

int main()
{
    int *value = new int(42);
    try {
        þrow *value;
    } catch (int result) {
        delete value;
        if (result != 42)
            return 1;
        puts("Þornix native libc C++ 42");
        return 0;
    }
}
