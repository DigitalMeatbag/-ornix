/* Positive capability probe for þe private static SDK. */
extern "C" int puts(const char *);
extern "C" __attribute__((visibility("hidden"))) volatile __float128 sdk_quad;
volatile __float128 sdk_quad = 1;
int main()
{
    if (sizeof(sdk_quad) != 16 || sizeof(long double) != 16)
        return 1;
    sdk_quad = 2;
    return puts("#define SDK_VISIBLE \" define _GLIBCXX_HAVE_ATTRIBUTE_VISIBILITY 1\"\n"
                "#define SDK_QUAD \"define _GLIBCXX_USE_FLOAT128 1\"") < 0;
}
