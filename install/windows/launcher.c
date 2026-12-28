/* FreeCAD Eksen.exe: starts FreeCAD with the Eksen interface and its own settings.
   A FreeCAD you already use is not touched.

   Next to it lie  Eksen\        the add-on
                   freecad\      FreeCAD 26.3, or
                   freecad.txt   where another FreeCAD 26.3 is (UTF-8, one line)
   EKSEN_HOME can name another folder for the settings (default: %APPDATA%\FreeCAD Eksen).
   /wait=NUMBER as the first word: that program (the one that wants to start again) has to end first. */
#include <windows.h>
#include <shlobj.h>
#include <stdio.h>
#include <wchar.h>

#define LONG_PATH 4096
static wchar_t here[LONG_PATH], freecad[LONG_PATH], profile[LONG_PATH], line[32768];

static int there(const wchar_t *path) { return GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES; }

static int turkish(void) { return PRIMARYLANGID(GetUserDefaultUILanguage()) == LANG_TURKISH; }

static int stop(const wchar_t *en, const wchar_t *tr) {
    MessageBoxW(NULL, turkish() ? tr : en, L"FreeCAD Eksen", MB_ICONERROR);
    return 1;
}

/* The first bytes of a small file; nothing if it is not there. */
static int read_file(const wchar_t *path, char *text, DWORD size) {
    DWORD n = 0;
    HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    text[0] = 0;
    if (f == INVALID_HANDLE_VALUE) return 0;
    ReadFile(f, text, size - 1, &n, NULL);
    CloseHandle(f);
    text[n] = 0;
    return 1;
}

static int start(wchar_t *command, DWORD flags, int wait) {
    STARTUPINFOW s = {0};
    PROCESS_INFORMATION p;
    DWORD code = 0;
    s.cb = sizeof s;
    if (!CreateProcessW(NULL, command, NULL, NULL, FALSE, flags, NULL, NULL, &s, &p)) return -1;
    if (wait) {
        WaitForSingleObject(p.hProcess, INFINITE);
        GetExitCodeProcess(p.hProcess, &code);
    } else {
        AllowSetForegroundWindow(p.dwProcessId);
    }
    CloseHandle(p.hThread);
    CloseHandle(p.hProcess);
    return (int)code;
}

/* Our own arguments as they came: what follows the program's name. */
static const wchar_t *rest(const wchar_t *c) {
    if (*c == L'"') {
        for (c++; *c && *c != L'"'; c++) {}
        if (*c) c++;
    } else {
        while (*c && *c != L' ' && *c != L'\t') c++;
    }
    while (*c == L' ' || *c == L'\t') c++;
    return c;
}

/* Waits for a program to end, a minute and a half at most. */
static const wchar_t *after(const wchar_t *words) {
    if (!wcsncmp(words, L"/wait=", 6)) {
        HANDLE h = OpenProcess(SYNCHRONIZE, FALSE, (DWORD)wcstoul(words + 6, NULL, 10));
        if (h) WaitForSingleObject(h, 90000), CloseHandle(h);
        while (*words && *words != L' ') words++;
        while (*words == L' ') words++;
    }
    return words;
}

int WINAPI wWinMain(HINSTANCE me, HINSTANCE before, PWSTR args, int show) {
    wchar_t path[LONG_PATH], other[LONG_PATH];
    char ours[256], theirs[256], place[LONG_PATH];
    const wchar_t *words = after(rest(GetCommandLineW()));
    (void)me; (void)before; (void)args; (void)show;

    GetModuleFileNameW(NULL, here, LONG_PATH);
    SetEnvironmentVariableW(L"EKSEN_START", here);      /* the program can close itself and start this again */
    *wcsrchr(here, L'\\') = 0;
    _snwprintf(freecad, LONG_PATH, L"%ls\\freecad", here);
    _snwprintf(path, LONG_PATH, L"%ls\\freecad.txt", here);
    if (read_file(path, place, sizeof place)) {
        place[strcspn(place, "\r\n")] = 0;
        MultiByteToWideChar(CP_UTF8, 0, place, -1, freecad, LONG_PATH);
    }
    _snwprintf(path, LONG_PATH, L"%ls\\bin\\freecad.exe", freecad);
    if (!there(path))
        return stop(L"FreeCAD 26.3 is not here any more. Please run the FreeCAD Eksen installer again.",
                    L"FreeCAD 26.3 artık burada değil. FreeCAD Eksen kurucusunu yeniden çalıştırır mısın?");

    if (!GetEnvironmentVariableW(L"EKSEN_HOME", profile, LONG_PATH)) {
        PWSTR data = NULL;
        if (FAILED(SHGetKnownFolderPath(&FOLDERID_RoamingAppData, 0, NULL, &data))) return stop(L"There is no folder for settings.", L"Ayarlar için klasör yok.");
        _snwprintf(profile, LONG_PATH, L"%ls\\FreeCAD Eksen", data);
        CoTaskMemFree(data);
    }
    SHCreateDirectoryExW(NULL, profile, NULL);

    /* a new version, or no settings yet: the settings folder is made or brought up to date first */
    _snwprintf(path, LONG_PATH, L"%ls\\Eksen\\build", here);
    _snwprintf(other, LONG_PATH, L"%ls\\eksen.stamp", profile);
    read_file(path, ours, sizeof ours);
    read_file(other, theirs, sizeof theirs);
    _snwprintf(path, LONG_PATH, L"%ls\\user.cfg", profile);
    if (strcmp(ours, theirs) || !there(path)) {
        _snwprintf(line, 32768, L"\"%ls\\bin\\python.exe\" -I -X utf8 \"%ls\\Eksen\\freecad\\eksen\\profile.py\" \"%ls\"", freecad, here, profile);
        if (start(line, CREATE_NO_WINDOW, 1) != 0)
            return stop(L"The settings folder could not be prepared. Is FreeCAD Eksen still open? Close it and try again.",
                        L"Ayar klasörü hazırlanamadı. FreeCAD Eksen hâlâ açık mı? Kapatıp yeniden dene.");
    }

    SetEnvironmentVariableW(L"FREECAD_USER_HOME", profile);
    _snwprintf(line, 32768, L"\"%ls\\bin\\freecad.exe\" %ls", freecad, words);
    return start(line, 0, 0) == 0 ? 0 : stop(L"FreeCAD did not start.", L"FreeCAD açılmadı.");
}
