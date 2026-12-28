/* The language of Windows: the texts of the setup and the starter. English and Turkish stand in the source, the others in words.h. */
#include "words.h"
#define COUNT(a) (int)(sizeof(a) / sizeof *(a))

/* -2 English, -1 Turkish, otherwise the place in LANGUAGES */
static int language(void) {
    static int known = -3;
    if (known != -3) return known;
    wchar_t wish[8] = L"";      /* EKSEN_LANG=de: as in the program itself, to try another language */
    if (GetEnvironmentVariableW(L"EKSEN_LANG", wish, 8) - 1u < 7u) {
        for (int i = 0; i < COUNT(CODES); i++)
            if (!wcscmp(CODES[i], wish)) return known = i;
        return known = wcscmp(wish, L"tr") ? -2 : -1;
    }
    LANGID id = GetUserDefaultUILanguage();
    known = PRIMARYLANGID(id) == LANG_TURKISH ? -1 : -2;
    for (int i = 0; i < COUNT(LANGUAGES); i++)
        if (PRIMARYLANGID(id) == LANGUAGES[i]) known = i;
    if (PRIMARYLANGID(id) == LANG_CHINESE && SUBLANGID(id) != SUBLANG_CHINESE_SIMPLIFIED && SUBLANGID(id) != SUBLANG_CHINESE_SINGAPORE) known = -2;    /* ours is the simplified one */
    return known;
}

static const wchar_t *t(const wchar_t *en, const wchar_t *tr) {
    int n = language();
    if (n == -1) return tr;
    if (n >= 0)
        for (int i = 0; i < COUNT(WORDS); i++)
            if (!wcscmp(WORDS[i][0], en)) return WORDS[i][n + 1];
    return en;
}
