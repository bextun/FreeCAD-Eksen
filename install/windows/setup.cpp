// FreeCAD-Eksen-Setup.exe: one window, one button. For one person, without an administrator.
//   /S              no window (the exit code tells: 0 is good; the log is in %TEMP%\FreeCAD-Eksen-setup.log)
//   /remove         takes the program out; the settings and the designs stay
//   /from=FOLDER    takes FreeCAD's archive from there if it is there, instead of fetching it
//   /update=NUMBER  the program itself asks for this: waits until that process has ended, installs without a click, and starts the program again
// What it does: 1. a FreeCAD 26.3 that is installed already is used as it is; else the official archive is fetched from
// FreeCAD's own release page and checked. 2. Eksen, the start program and the shortcuts are put next to it.
#ifndef UNICODE
#define UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <bcrypt.h>
#include <gdiplus.h>
#include <propkey.h>
#include <shlobj.h>
#include <shlwapi.h>
#include <shobjidl.h>
#include <stdarg.h>
#include <stdio.h>
#include <wchar.h>
#include <winhttp.h>

#include <utility>

#include "language.h"
#include "freecad.h"    // FREECAD_VERSION, FREECAD_FILE, FREECAD_PAGE, FREECAD_SUM, FREECAD_SIZE, EKSEN_VERSION: made by build.sh

using namespace Gdiplus;

#define NAME L"FreeCAD Eksen"
#define ID L"io.github.bextun.FreeCADEksen"
#define UNINSTALL L"Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\FreeCAD Eksen"
#define PATHS 4096
enum { PICTURE = 2, ADDON, SEVENZIP, LAUNCHER, FONT_TEXT, FONT_STRONG, CUBE };        // as in app.rc
enum { WM_NEWS = WM_APP + 1 };
enum State { READY, WORKING, DONE, FAILED, REMOVE, REMOVED };

// ---------------------------------------------------------------- texts

// ---------------------------------------------------------------- what the window shows; written by the worker
static CRITICAL_SECTION lock;
static wchar_t news[300];
static double part = -1;                 // 0 to 1; below 0: no bar
static volatile State state = READY;
static volatile bool cancelled;
static HWND window, button;
static bool silent;
static DWORD updating;             // the process that has to end first
static wchar_t from[PATHS], self[PATHS], folder[PATHS];
static HANDLE logfile = INVALID_HANDLE_VALUE;

static void note(const wchar_t *format, ...) {
    wchar_t w[2000];
    char a[6000];
    va_list v;
    va_start(v, format);
    _vsnwprintf(w, 1990, format, v);
    va_end(v);
    w[1990] = 0;
    wcscat(w, L"\r\n");
    DWORD n = WideCharToMultiByte(CP_UTF8, 0, w, -1, a, sizeof a, NULL, NULL);
    if (logfile != INVALID_HANDLE_VALUE && n) WriteFile(logfile, a, n - 1, &n, NULL);
}

static void say(double p, const wchar_t *format, ...) {
    va_list v;
    va_start(v, format);
    EnterCriticalSection(&lock);
    _vsnwprintf(news, 299, format, v);
    part = p;
    LeaveCriticalSection(&lock);
    va_end(v);
    if (window) PostMessageW(window, WM_NEWS, 0, 0);
}

static wchar_t trouble[300];
static bool fail(const wchar_t *en, const wchar_t *tr) {
    if (!trouble[0]) wcsncpy(trouble, t(en, tr), 299);
    note(L"FAILED %ls (error %lu)", en, GetLastError());
    return false;
}

// ---------------------------------------------------------------- files
static wchar_t *join(wchar_t *out, const wchar_t *a, const wchar_t *b) {
    _snwprintf(out, PATHS - 1, L"%ls\\%ls", a, b);
    return out;
}

static bool there(const wchar_t *p) { return GetFileAttributesW(p) != INVALID_FILE_ATTRIBUTES; }

static bool known(REFKNOWNFOLDERID id, wchar_t *out) {
    PWSTR p = NULL;
    bool ok = SUCCEEDED(SHGetKnownFolderPath(id, 0, NULL, &p));
    if (ok) wcsncpy(out, p, PATHS - 1);
    CoTaskMemFree(p);
    return ok;
}

// Deletes a folder with all that is in it. A link is taken away, never followed.
static int expected, gone;      // while the program is removed: how many files there are, and how many are gone
static bool wipe(const wchar_t *dir) {
    wchar_t p[PATHS];
    WIN32_FIND_DATAW d;
    DWORD a = GetFileAttributesW(dir);
    if (a == INVALID_FILE_ATTRIBUTES) return true;
    if (!(a & FILE_ATTRIBUTE_DIRECTORY)) {
        if (expected && ++gone % 200 == 0) say(gone < expected ? 1 - (double)gone / expected : 0, t(L"Removing …", L"Kaldırılıyor …"));
        SetFileAttributesW(dir, FILE_ATTRIBUTE_NORMAL);
        return DeleteFileW(dir);
    }
    if (!(a & FILE_ATTRIBUTE_REPARSE_POINT)) {
        HANDLE h = FindFirstFileW(join(p, dir, L"*"), &d);
        if (h != INVALID_HANDLE_VALUE) {
            do if (wcscmp(d.cFileName, L".") && wcscmp(d.cFileName, L"..")) wipe(join(p, dir, d.cFileName)); while (FindNextFileW(h, &d));
            FindClose(h);
        }
    }
    return RemoveDirectoryW(dir);
}

// Moves a folder. Fresh programs are often held for a moment by a virus scanner: then once more.
static bool settle(const wchar_t *a, const wchar_t *b) {
    for (int i = 0; i < 40 && !cancelled; i++) {
        if (MoveFileW(a, b)) return true;
        if (GetLastError() != ERROR_ACCESS_DENIED && GetLastError() != ERROR_SHARING_VIOLATION) break;
        Sleep(500);
    }
    return false;
}

static bool resource(int id, const void **data, DWORD *size) {
    HRSRC r = FindResourceW(NULL, MAKEINTRESOURCEW(id), RT_RCDATA);
    if (!r) return false;
    *size = SizeofResource(NULL, r);
    *data = LockResource(LoadResource(NULL, r));
    return *data != NULL;
}

static bool write_file(const wchar_t *path, const void *data, DWORD size) {
    HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, 0, NULL);
    DWORD n = 0;
    if (f == INVALID_HANDLE_VALUE) return false;
    bool ok = WriteFile(f, data, size, &n, NULL) && n == size;
    CloseHandle(f);
    return ok;
}

static bool unpack_resource(int id, const wchar_t *path) {
    const void *d;
    DWORD n;
    return resource(id, &d, &n) && write_file(path, d, n);
}

// ---------------------------------------------------------------- SHA-256
struct Sum {
    BCRYPT_ALG_HANDLE a = NULL;
    BCRYPT_HASH_HANDLE h = NULL;
    Sum() {
        if (BCryptOpenAlgorithmProvider(&a, BCRYPT_SHA256_ALGORITHM, NULL, 0) == 0) BCryptCreateHash(a, &h, NULL, 0, NULL, 0, 0);
    }
    ~Sum() {
        if (h) BCryptDestroyHash(h);
        if (a) BCryptCloseAlgorithmProvider(a, 0);
    }
    void add(const void *d, DWORD n) { BCryptHashData(h, (PUCHAR)d, n, 0); }
    bool is(const char *want) {
        UCHAR b[32];
        char x[65];
        if (!h || BCryptFinishHash(h, b, 32, 0) != 0) return false;
        for (int i = 0; i < 32; i++) sprintf(x + 2 * i, "%02x", b[i]);
        return !strcmp(x, want);
    }
};

static bool right_file(const wchar_t *path) {
    static BYTE b[1 << 20];
    HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN, NULL);
    DWORD n;
    Sum s;
    if (f == INVALID_HANDLE_VALUE) return false;
    while (ReadFile(f, b, sizeof b, &n, NULL) && n) s.add(b, n);
    CloseHandle(f);
    return s.is(FREECAD_SUM);
}

// ---------------------------------------------------------------- fetching: goes on where it stopped if the line breaks
static bool fetch(const wchar_t *path) {
    static BYTE b[1 << 18];
    const double MB = 1048576.0;
    unsigned long long have = 0, last = 0;
    Sum sum;
    HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, 0, NULL);
    if (f == INVALID_HANDLE_VALUE) return fail(L"The download cannot be written to the disk.", L"İndirilen dosya diske yazılamıyor.");
    HINTERNET net = WinHttpOpen(L"FreeCAD-Eksen-Setup", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, NULL, NULL, 0);
    if (!net) net = WinHttpOpen(L"FreeCAD-Eksen-Setup", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, NULL, NULL, 0);
    WinHttpSetTimeouts(net, 15000, 15000, 30000, 30000);
    bool ok = false, disk = true;
    for (int tries = 0; tries < 8 && !ok && !cancelled && disk; tries++) {
        if (tries) {
            say((double)have / FREECAD_SIZE, t(L"The connection broke. Trying again …", L"Bağlantı koptu. Yeniden deneniyor …"));
            for (int i = 0; i < 10 * tries && !cancelled; i++) Sleep(200);
        }
        URL_COMPONENTS u = {};
        wchar_t host[256], where[2048], range[64];
        u.dwStructSize = sizeof u;
        u.lpszHostName = host, u.dwHostNameLength = 256, u.lpszUrlPath = where, u.dwUrlPathLength = 2048;
        WinHttpCrackUrl(FREECAD_PAGE FREECAD_FILE, 0, 0, &u);
        HINTERNET c = WinHttpConnect(net, host, u.nPort, 0);
        HINTERNET r = c ? WinHttpOpenRequest(c, L"GET", where, NULL, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, WINHTTP_FLAG_SECURE) : NULL;
        _snwprintf(range, 64, L"Range: bytes=%llu-", have);
        DWORD code = 0, size = sizeof code, n = 0;
        if (r && WinHttpSendRequest(r, have ? range : WINHTTP_NO_ADDITIONAL_HEADERS, (DWORD)-1, NULL, 0, 0, 0) && WinHttpReceiveResponse(r, NULL)
            && WinHttpQueryHeaders(r, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, NULL, &code, &size, NULL) && code == (have ? 206u : 200u)) {
            tries = have ? tries : 0;
            while (!cancelled && WinHttpReadData(r, b, sizeof b, &n) && n) {
                DWORD w = 0;
                if (!WriteFile(f, b, n, &w, NULL) || w != n) { disk = false; break; }
                sum.add(b, n);
                have += n;
                if (have - last > 1 << 20) {
                    last = have;
                    say((double)have / FREECAD_SIZE, t(L"Getting FreeCAD %ls … %.0f of %.0f MB", L"FreeCAD %ls indiriliyor … %.0f / %.0f MB"), FREECAD_VERSION, have / MB, FREECAD_SIZE / MB);
                }
            }
            ok = have >= FREECAD_SIZE;
        }
        note(L"try %d: code %lu, %llu bytes, error %lu", tries, code, have, GetLastError());
        if (r) WinHttpCloseHandle(r);
        if (c) WinHttpCloseHandle(c);
    }
    WinHttpCloseHandle(net);
    CloseHandle(f);
    if (cancelled) return false;
    if (!disk) return fail(L"The disk is full.", L"Disk dolu.");
    if (!ok) return fail(L"FreeCAD could not be fetched. Is there a connection to the internet?", L"FreeCAD indirilemedi. İnternet bağlantısı var mı?");
    return sum.is(FREECAD_SUM) ? true : fail(L"The download is damaged. Please try again.", L"İnen dosya bozuk. Yeniden dener misin?");
}

// ---------------------------------------------------------------- 7zr, whose percentages become our bar
static bool unpack(const wchar_t *tool, const wchar_t *archive, const wchar_t *into, const wchar_t *text) {
    wchar_t line[3 * PATHS];
    SECURITY_ATTRIBUTES sa = {sizeof sa, NULL, TRUE};
    HANDLE in, out;
    if (!CreatePipe(&in, &out, &sa, 0)) return false;
    SetHandleInformation(in, HANDLE_FLAG_INHERIT, 0);
    STARTUPINFOW s = {};
    PROCESS_INFORMATION p;
    s.cb = sizeof s, s.dwFlags = STARTF_USESTDHANDLES, s.hStdOutput = out, s.hStdError = out;
    _snwprintf(line, 3 * PATHS - 1, L"\"%ls\" x -y -bso0 -bsp1 -o\"%ls\" \"%ls\"", tool, into, archive);
    BOOL ran = CreateProcessW(NULL, line, NULL, NULL, TRUE, CREATE_NO_WINDOW, NULL, NULL, &s, &p);
    CloseHandle(out);
    if (!ran) { CloseHandle(in); return false; }
    char b[512];
    DWORD n, code = 1;
    int number = 0, digits = 0;
    while (ReadFile(in, b, sizeof b, &n, NULL) && n) {
        if (cancelled) TerminateProcess(p.hProcess, 9);
        for (DWORD i = 0; i < n; i++) {
            if (b[i] >= '0' && b[i] <= '9') number = number * 10 + b[i] - '0', digits++;
            else {
                if (b[i] == '%' && digits && number <= 100 && text) say(number / 100.0, L"%ls %d%%", text, number);
                number = digits = 0;
            }
        }
    }
    WaitForSingleObject(p.hProcess, INFINITE);
    GetExitCodeProcess(p.hProcess, &code);
    CloseHandle(p.hThread), CloseHandle(p.hProcess), CloseHandle(in);
    note(L"unpacked %ls: %lu", archive, code);
    return code == 0;
}

// ---------------------------------------------------------------- a FreeCAD 26.3 that is here already
static bool is_ours(const wchar_t *dir) {
    wchar_t p[PATHS], python[PATHS];
    DWORD zero, n = GetFileVersionInfoSizeW(join(p, dir, L"bin\\freecad.exe"), &zero);
    if (!n || !there(join(python, dir, L"bin\\python.exe"))) return false;
    BYTE *d = (BYTE *)malloc(n);
    VS_FIXEDFILEINFO *v = NULL;
    UINT size;
    bool ok = GetFileVersionInfoW(p, 0, n, d) && VerQueryValueW(d, L"\\", (void **)&v, &size) && v
              && HIWORD(v->dwFileVersionMS) == FREECAD_MAJOR && LOWORD(v->dwFileVersionMS) == FREECAD_MINOR;
    if (v) note(L"%ls is version %d.%d", dir, HIWORD(v->dwFileVersionMS), LOWORD(v->dwFileVersionMS));
    free(d);
    return ok;
}

static bool find_freecad(wchar_t *out) {
    const KNOWNFOLDERID *roots[] = {&FOLDERID_ProgramFiles, &FOLDERID_UserProgramFiles};
    wchar_t root[PATHS], p[PATHS];
    WIN32_FIND_DATAW d;
    for (auto id : roots) {
        if (!known(*id, root)) continue;
        HANDLE h = FindFirstFileW(join(p, root, L"FreeCAD*"), &d);
        if (h == INVALID_HANDLE_VALUE) continue;
        bool found = false;
        do found = wcscmp(d.cFileName, NAME) && is_ours(join(out, root, d.cFileName)); while (!found && FindNextFileW(h, &d));
        FindClose(h);
        if (found) return true;
    }
    return false;
}

// ---------------------------------------------------------------- shortcuts and the list of installed programs
static bool shortcut(const wchar_t *place, const wchar_t *target) {
    IShellLinkW *l = NULL;
    IPropertyStore *s = NULL;
    IPersistFile *f = NULL;
    bool ok = false;
    if (FAILED(CoCreateInstance(CLSID_ShellLink, NULL, CLSCTX_INPROC_SERVER, IID_IShellLinkW, (void **)&l))) return false;
    l->SetPath(target);
    l->SetDescription(t(L"FreeCAD with a clear, modern interface", L"Sade ve modern arayüzlü FreeCAD"));
    if (SUCCEEDED(l->QueryInterface(IID_IPropertyStore, (void **)&s))) {    // so that the task bar puts the window under this icon
        PROPVARIANT v;
        PropVariantInit(&v);
        v.vt = VT_LPWSTR;
        if (SUCCEEDED(SHStrDupW(ID, &v.pwszVal)) && SUCCEEDED(s->SetValue(PKEY_AppUserModel_ID, v))) s->Commit();
        PropVariantClear(&v);
        s->Release();
    }
    if (SUCCEEDED(l->QueryInterface(IID_IPersistFile, (void **)&f))) {
        ok = SUCCEEDED(f->Save(place, TRUE));
        f->Release();
    }
    l->Release();
    return ok;
}

static void set(const wchar_t *key, const wchar_t *name, const wchar_t *value) {
    RegSetKeyValueW(HKEY_CURRENT_USER, key, name, REG_SZ, value, (DWORD)((wcslen(value) + 1) * sizeof(wchar_t)));
}

static void set(const wchar_t *key, const wchar_t *name, DWORD value) { RegSetKeyValueW(HKEY_CURRENT_USER, key, name, REG_DWORD, &value, sizeof value); }

static void announce(const wchar_t *program, bool own) {
    wchar_t v[PATHS + 40], p[PATHS];
    set(UNINSTALL, L"DisplayName", NAME);
    set(UNINSTALL, L"DisplayVersion", EKSEN_VERSION);
    set(UNINSTALL, L"DisplayIcon", program);
    set(UNINSTALL, L"Publisher", L"bextun");
    set(UNINSTALL, L"URLInfoAbout", L"https://github.com/bextun/FreeCAD-Eksen");
    set(UNINSTALL, L"InstallLocation", folder);
    _snwprintf(v, PATHS + 39, L"\"%ls\" /remove", join(p, folder, L"Uninstall.exe"));
    set(UNINSTALL, L"UninstallString", v);
    wcscat(v, L" /S");
    set(UNINSTALL, L"QuietUninstallString", v);
    set(UNINSTALL, L"NoModify", 1);
    set(UNINSTALL, L"NoRepair", 1);
    set(UNINSTALL, L"EstimatedSize", own ? 1840000 : 6000);
    // "Open with" for FreeCAD's files; what opens them now stays as it is
    _snwprintf(v, PATHS + 39, L"\"%ls\" \"%%1\"", program);
    set(L"Software\\Classes\\FreeCADEksen.Document", NULL, t(L"FreeCAD design", L"FreeCAD tasarımı"));
    set(L"Software\\Classes\\FreeCADEksen.Document\\shell\\open\\command", NULL, v);
    _snwprintf(v, PATHS + 39, L"%ls,0", program);
    set(L"Software\\Classes\\FreeCADEksen.Document\\DefaultIcon", NULL, v);
    set(L"Software\\Classes\\.FCStd\\OpenWithProgids", L"FreeCADEksen.Document", L"");
    SHChangeNotify(SHCNE_ASSOCCHANGED, SHCNF_IDLIST, NULL, NULL);
}

static void places(wchar_t *menu, wchar_t *desk) {
    wchar_t p[PATHS];
    known(FOLDERID_Programs, p), join(menu, p, NAME L".lnk");
    known(FOLDERID_Desktop, p), join(desk, p, NAME L".lnk");
}

// ---------------------------------------------------------------- the work
static bool install() {
    wchar_t temp[PATHS], tool[PATHS], archive[PATHS], fresh[PATHS], fc[PATHS], other[PATHS], p[PATHS], q[PATHS], program[PATHS];
    bool own = false;
    join(fc, folder, L"freecad");
    join(program, folder, NAME L".exe");
    SHCreateDirectoryExW(NULL, folder, NULL);
    join(temp, folder, L"setup.tmp");
    wipe(temp);
    if (!CreateDirectoryW(temp, NULL) || !unpack_resource(SEVENZIP, join(tool, temp, L"7zr.exe")) || !unpack_resource(ADDON, join(archive, temp, L"eksen.7z")))
        return fail(L"The program's folder cannot be written.", L"Programın klasörüne yazılamıyor.");

    // FreeCAD
    if (is_ours(fc)) own = true, note(L"FreeCAD is here from last time");
    else if (find_freecad(other)) note(L"using %ls", other);
    else {
        own = true;
        ULARGE_INTEGER room;
        if (GetDiskFreeSpaceExW(folder, &room, NULL, NULL) && room.QuadPart < 3000000000ULL) return fail(L"3 GB of free space is needed.", L"3 GB boş yer gerekli.");
        bool given = from[0] && there(join(archive, from, FREECAD_FILE)) && right_file(archive);
        if (!given && !fetch(join(archive, temp, L"freecad.7z"))) return false;
        say(0, t(L"Unpacking FreeCAD …", L"FreeCAD açılıyor …"));
        join(fresh, temp, L"fc");
        if (!unpack(tool, archive, fresh, t(L"Unpacking FreeCAD …", L"FreeCAD açılıyor …"))) return cancelled ? false : fail(L"FreeCAD could not be unpacked.", L"FreeCAD açılamadı.");
        WIN32_FIND_DATAW d;
        HANDLE h = FindFirstFileW(join(p, fresh, L"FreeCAD*"), &d);     // the archive holds one folder
        if (h != INVALID_HANDLE_VALUE) join(q, fresh, d.cFileName), wcscpy(fresh, q), FindClose(h);
        wipe(fc);
        if (!is_ours(fresh) || !settle(fresh, fc)) return cancelled ? false : fail(L"FreeCAD could not be put in its place.", L"FreeCAD yerine konamadı.");
    }

    // Eksen
    say(1, t(L"Adding Eksen …", L"Eksen ekleniyor …"));
    join(archive, temp, L"eksen.7z"), join(fresh, temp, L"new");
    if (!unpack(tool, archive, fresh, NULL)) return fail(L"Eksen could not be unpacked.", L"Eksen açılamadı.");
    wipe(join(p, folder, L"Eksen"));
    if (!settle(join(q, fresh, L"Eksen"), p) || !unpack_resource(LAUNCHER, program))
        return fail(L"Is FreeCAD Eksen still open? Close it and try again.", L"FreeCAD Eksen açık mı? Kapatıp yeniden dene.");
    MoveFileExW(join(q, fresh, L"LICENSE"), join(p, folder, L"LICENSE.txt"), MOVEFILE_REPLACE_EXISTING);
    MoveFileExW(join(q, fresh, L"NOTICE.md"), join(p, folder, L"NOTICE.txt"), MOVEFILE_REPLACE_EXISTING);
    join(p, folder, L"freecad.txt");
    if (own) DeleteFileW(p);
    else {
        char a[PATHS * 3];
        int n = WideCharToMultiByte(CP_UTF8, 0, other, -1, a, sizeof a, NULL, NULL);
        write_file(p, a, n - 1);
    }
    join(p, folder, L"Uninstall.exe");
    if (_wcsicmp(p, self)) CopyFileW(self, p, FALSE);
    places(p, q);
    bool again = there(p);      // an update leaves the desktop as it is
    if (!shortcut(p, program)) return fail(L"The entry in the start menu could not be made.", L"Başlat menüsüne eklenemedi.");
    if (!again) shortcut(q, program);
    announce(program, own);
    wipe(temp);
    return true;
}

static bool remove_all() {
    wchar_t menu[PATHS], desk[PATHS];
    places(menu, desk);
    if (!there(folder)) return fail(L"FreeCAD Eksen is not installed here.", L"FreeCAD Eksen burada kurulu değil.");
    wchar_t p[PATHS];
    expected = there(join(p, folder, L"freecad")) ? 28500 : 250;
    say(1, t(L"Removing …", L"Kaldırılıyor …"));
    const wchar_t *ours[] = {NAME L".exe", L"Eksen", L"freecad.txt", L"LICENSE.txt", L"NOTICE.txt", L"setup.tmp", L"freecad"};     // the start program first: is it still in use?
    for (auto name : ours) if (!wipe(join(p, folder, name))) return fail(L"Is FreeCAD Eksen still open? Close it and try again.", L"FreeCAD Eksen açık mı? Kapatıp yeniden dene.");
    DeleteFileW(menu), DeleteFileW(desk);
    RegDeleteTreeW(HKEY_CURRENT_USER, UNINSTALL);
    RegDeleteTreeW(HKEY_CURRENT_USER, L"Software\\Classes\\FreeCADEksen.Document");
    RegDeleteKeyValueW(HKEY_CURRENT_USER, L"Software\\Classes\\.FCStd\\OpenWithProgids", L"FreeCADEksen.Document");
    DeleteFileW(join(p, folder, L"Uninstall.exe"));
    RemoveDirectoryW(folder);       // only if nothing else lies in it
    return true;
}

static DWORD WINAPI work(void *) {
    CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    trouble[0] = 0;
    bool removing = state == REMOVE;
    state = WORKING;
    say(removing ? 1 : 0, t(L"One moment …", L"Bir saniye …"));
    if (HANDLE h = updating ? OpenProcess(SYNCHRONIZE, FALSE, updating) : NULL) {
        note(L"%ls closes: %lu", NAME, WaitForSingleObject(h, 90000));
        CloseHandle(h);
    }
    bool ok = removing ? remove_all() : install();
    if (!ok) {
        wchar_t p[PATHS];
        if (!removing) wipe(join(p, folder, L"setup.tmp"));
        state = FAILED;
        say(-1, L"%ls", trouble[0] ? trouble : t(L"Stopped.", L"Durduruldu."));
    } else {
        state = removing ? REMOVED : DONE;
        say(-1, removing ? t(L"Removed. Your designs and settings are still there.", L"Kaldırıldı. Tasarımların ve ayarların duruyor.")
                         : t(L"Done. It is in the start menu and on the desktop.", L"Bitti. Başlat menüsünde ve masaüstünde."));
    }
    note(ok ? L"good" : L"not good");
    CoUninitialize();
    return ok ? 0 : 1;
}

// ---------------------------------------------------------------- the window
static const int W = 640, H = 400;
static double k = 1;        // pixels for one unit
static Bitmap *picture, *cube;
static PrivateFontCollection *fonts;
static bool hot;
static ITaskbarList3 *bar;

static int dpi_of(HWND w) {
    typedef UINT(WINAPI * F)(HWND);
    F f = (F)(void *)GetProcAddress(GetModuleHandleW(L"user32"), "GetDpiForWindow");
    if (f && w) return f(w);
    HDC d = GetDC(NULL);
    int n = GetDeviceCaps(d, LOGPIXELSX);
    ReleaseDC(NULL, d);
    return n;
}

static void words(Graphics &g, const wchar_t *s, const wchar_t *family, float px, Color c, RectF r, StringAlignment a = StringAlignmentNear) {
    FontFamily own(family, fonts), other(L"Segoe UI");
    FontFamily local(language() >= 0 && FAMILIES[language()] ? FAMILIES[language()] : L"");      // letters that Inter does not have
    Font f(local.IsAvailable() ? &local : own.IsAvailable() ? &own : other.IsAvailable() ? &other : FontFamily::GenericSansSerif(), (REAL)(px * k), FontStyleRegular, UnitPixel);
    StringFormat o(StringFormat::GenericTypographic());
    if (a == StringAlignmentCenter) {       // a button: a long word gets smaller
        RectF size;
        g.MeasureString(s, -1, &f, PointF(0, 0), &o, &size);
        if (size.Width > r.Width - 24 * k && px > 9) return words(g, s, family, px - .5f, c, r, a);
    }
    SolidBrush b(c);
    o.SetAlignment(a);
    o.SetLineAlignment(StringAlignmentCenter);
    g.DrawString(s, -1, &f, r, &o, &b);
}

static void pill(Graphics &g, RectF r, Color c) {
    if (r.Width < r.Height) r.Width = r.Height;
    GraphicsPath p;
    p.AddArc(r.X, r.Y, r.Height, r.Height, 90, 180);
    p.AddArc(r.GetRight() - r.Height, r.Y, r.Height, r.Height, 270, 180);
    p.CloseFigure();
    SolidBrush b(c);
    g.FillPath(&b, &p);
}

static const wchar_t *label() {
    switch (state) {
    case READY: return t(L"Install", L"Kur");
    case WORKING: return t(L"Cancel", L"Vazgeç");
    case DONE: return t(L"Start", L"Başlat");
    case FAILED: return t(L"Try again", L"Yeniden dene");
    case REMOVE: return t(L"Remove", L"Kaldır");
    default: return t(L"Close", L"Kapat");
    }
}

// The cube is whole when nothing is going on. While the setup works it fills up from below.
static void draw_cube(Graphics &g, double full) {
    const REAL s = (REAL)k, w = cube->GetWidth(), h = cube->GetHeight();
    const RectF r(400 * s, 86 * s, 172 * s, 194 * s);
    if (full < 1) {
        ColorMatrix faint = {{{1, 0, 0, 0, 0}, {0, 1, 0, 0, 0}, {0, 0, 1, 0, 0}, {0, 0, 0, .14f, 0}, {0, 0, 0, 0, 1}}};
        ImageAttributes a;
        a.SetColorMatrix(&faint);
        g.DrawImage(cube, r, 0, 0, w, h, UnitPixel, &a);
    }
    if (full > 0) {
        g.SetClip(RectF(r.X - 2, r.GetBottom() - (REAL)(r.Height * full), r.Width + 4, (REAL)(r.Height * full) + 2));
        g.DrawImage(cube, r, 0, 0, w, h, UnitPixel);
        g.ResetClip();
    }
}

static void paint(HDC dc) {
    Graphics g(dc);
    RectF all(0, 0, (REAL)(W * k), (REAL)(H * k));
    g.SetInterpolationMode(InterpolationModeHighQualityBicubic);
    g.SetPixelOffsetMode(PixelOffsetModeHalf);
    g.SetSmoothingMode(SmoothingModeAntiAlias);
    g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
    g.DrawImage(picture, all);
    wchar_t text[300];
    EnterCriticalSection(&lock);
    wcscpy(text, news);
    double p = part;
    LeaveCriticalSection(&lock);
    REAL s = (REAL)k;
    draw_cube(g, state == REMOVED || (state == WORKING && p < 0) ? 0 : state == WORKING ? p : 1);
    words(g, text, L"Inter", 13.5f, state == FAILED ? Color(255, 255, 141, 128) : Color(255, 190, 197, 203), RectF(184 * s, 322 * s, 420 * s, 40 * s));
    if (p >= 0) {
        pill(g, RectF(44 * s, 376 * s, 552 * s, 5 * s), Color(255, 47, 52, 56));
        if (p > 0) pill(g, RectF(44 * s, 376 * s, (REAL)(552 * s * (p > 1 ? 1 : p)), 5 * s), Color(255, 76, 147, 255));
    }
}

static LRESULT CALLBACK button_proc(HWND w, UINT m, WPARAM a, LPARAM b, UINT_PTR, DWORD_PTR) {
    if (m == WM_MOUSEMOVE && !hot) {
        TRACKMOUSEEVENT e = {sizeof e, TME_LEAVE, w, 0};
        TrackMouseEvent(&e);
        hot = true;
        InvalidateRect(w, NULL, FALSE);
    }
    if (m == WM_MOUSELEAVE) hot = false, InvalidateRect(w, NULL, FALSE);
    if (m == WM_ERASEBKGND) return 1;
    return DefSubclassProc(w, m, a, b);
}

static void draw_button(DRAWITEMSTRUCT *d) {
    int w = d->rcItem.right, h = d->rcItem.bottom;
    HDC dc = CreateCompatibleDC(d->hDC);
    HBITMAP bmp = CreateCompatibleBitmap(d->hDC, w, h);
    HGDIOBJ old = SelectObject(dc, bmp);
    {
        Graphics g(dc);
        g.SetSmoothingMode(SmoothingModeAntiAlias);
        g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
        POINT at = {0, 0};
        MapWindowPoints(d->hwndItem, window, &at, 1);
        g.TranslateTransform((REAL)-at.x, (REAL)-at.y);     // the picture goes on under the round corners
        g.SetInterpolationMode(InterpolationModeHighQualityBicubic);
        g.DrawImage(picture, RectF(0, 0, (REAL)(W * k), (REAL)(H * k)));
        g.ResetTransform();
        bool quiet = state == WORKING, down = d->itemState & ODS_SELECTED;
        Color back = quiet ? (hot ? Color(255, 58, 64, 69) : Color(255, 47, 52, 56)) : down ? Color(255, 198, 204, 209) : hot ? Color(255, 255, 255, 255) : Color(255, 242, 244, 245);
        RectF r(1, 1, (REAL)w - 2, (REAL)h - 2);
        if (d->itemState & ODS_FOCUS && !(d->itemState & ODS_NOFOCUSRECT)) pill(g, RectF(0, 0, (REAL)w, (REAL)h), Color(255, 76, 151, 255)), r.Inflate((REAL)-k, (REAL)-k);
        pill(g, r, back);
        words(g, label(), L"Inter SemiBold", 14.5f, quiet ? Color(255, 242, 244, 245) : Color(255, 14, 16, 18), RectF(0, 0, (REAL)w, (REAL)h), StringAlignmentCenter);
    }
    BitBlt(d->hDC, 0, 0, w, h, dc, 0, 0, SRCCOPY);
    SelectObject(dc, old), DeleteObject(bmp), DeleteDC(dc);
}

static void press() {
    wchar_t p[PATHS];
    static bool removing = false;
    switch (state) {
    case REMOVE: removing = true;       // fall through
    case READY: CloseHandle(CreateThread(NULL, 0, work, NULL, 0, NULL)); break;
    case FAILED:
        state = removing ? REMOVE : READY, cancelled = false;
        CloseHandle(CreateThread(NULL, 0, work, NULL, 0, NULL));
        break;
    case WORKING: cancelled = true; break;
    case DONE:
        ShellExecuteW(NULL, L"open", join(p, folder, NAME L".exe"), NULL, folder, SW_SHOWNORMAL);
        DestroyWindow(window);
        break;
    default: DestroyWindow(window);
    }
}

static void fit(HWND w, const RECT *r) {
    k = dpi_of(w) / 96.0;
    RECT o = {0, 0, (LONG)(W * k), (LONG)(H * k)};
    AdjustWindowRectEx(&o, GetWindowLongW(w, GWL_STYLE), FALSE, 0);
    SetWindowPos(w, NULL, r ? r->left : 0, r ? r->top : 0, o.right - o.left, o.bottom - o.top, SWP_NOZORDER | (r ? 0 : SWP_NOMOVE));
    SetWindowPos(button, NULL, (int)(44 * k), (int)(322 * k), (int)(124 * k), (int)(40 * k), SWP_NOZORDER);
}

static LRESULT CALLBACK proc(HWND w, UINT m, WPARAM a, LPARAM b) {
    switch (m) {
    case WM_ERASEBKGND: return 1;
    case WM_PAINT: {
        PAINTSTRUCT s;
        HDC d = BeginPaint(w, &s), dc = CreateCompatibleDC(d);
        HBITMAP bmp = CreateCompatibleBitmap(d, (int)(W * k), (int)(H * k));
        HGDIOBJ old = SelectObject(dc, bmp);
        paint(dc);
        BitBlt(d, 0, 0, (int)(W * k), (int)(H * k), dc, 0, 0, SRCCOPY);
        SelectObject(dc, old), DeleteObject(bmp), DeleteDC(dc);
        EndPaint(w, &s);
        return 0;
    }
    case WM_DRAWITEM: draw_button((DRAWITEMSTRUCT *)b); return TRUE;
    case WM_COMMAND: if (HIWORD(a) == BN_CLICKED) { if (LOWORD(a) == IDCANCEL) SendMessageW(w, WM_CLOSE, 0, 0); else press(); } return 0;
    case WM_NEWS: {
        SetWindowTextW(button, label());
        InvalidateRect(w, NULL, FALSE), InvalidateRect(button, NULL, FALSE);
        if (bar) {
            bar->SetProgressState(w, state == FAILED ? TBPF_ERROR : part < 0 ? TBPF_NOPROGRESS : TBPF_NORMAL);
            if (part >= 0) bar->SetProgressValue(w, (ULONGLONG)(part * 1000), 1000);
        }
        if (updating && state == DONE) updating = 0, press();
        return 0;
    }
    case WM_DPICHANGED: fit(w, (RECT *)b); return 0;
    case WM_CLOSE:
        if (state == WORKING) {
            if (MessageBoxW(w, t(L"Stop the installation?", L"Kurulum durdurulsun mu?"), NAME, MB_YESNO | MB_ICONQUESTION) != IDYES) return 0;
            cancelled = true;
            return 0;
        }
        DestroyWindow(w);
        return 0;
    case WM_DESTROY: PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(w, m, a, b);
}

static int run_window(HINSTANCE me) {
    GdiplusStartupInput in;
    ULONG_PTR token;
    GdiplusStartup(&token, &in, NULL);
    const void *d;
    DWORD n;
    fonts = new PrivateFontCollection;
    for (int id : {FONT_TEXT, FONT_STRONG}) if (resource(id, &d, &n)) fonts->AddMemoryFont(d, n);
    for (auto [id, to] : {std::pair{PICTURE, &picture}, std::pair{CUBE, &cube}})
        if (resource(id, &d, &n)) *to = Bitmap::FromStream(SHCreateMemStream((const BYTE *)d, n));

    WNDCLASSEXW c = {sizeof c};
    c.lpfnWndProc = proc, c.hInstance = me, c.lpszClassName = L"EksenSetup", c.hCursor = LoadCursorW(NULL, IDC_ARROW);
    c.hIcon = LoadIconW(me, MAKEINTRESOURCEW(1));
    c.hIconSm = (HICON)LoadImageW(me, MAKEINTRESOURCEW(1), IMAGE_ICON, GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON), 0);
    RegisterClassExW(&c);
    window = CreateWindowExW(0, c.lpszClassName, NAME, WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX, CW_USEDEFAULT, CW_USEDEFAULT, W, H, NULL, NULL, me, NULL);
    button = CreateWindowExW(0, L"BUTTON", label(), WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_OWNERDRAW, 0, 0, 10, 10, window, (HMENU)IDOK, me, NULL);
    SetWindowSubclass(button, button_proc, 1, 0);
    typedef HRESULT(WINAPI * Dark)(HWND, DWORD, LPCVOID, DWORD);
    Dark dark = (Dark)(void *)GetProcAddress(LoadLibraryW(L"dwmapi"), "DwmSetWindowAttribute");
    BOOL yes = TRUE;
    COLORREF caption = RGB(20, 23, 26);
    if (dark) dark(window, 20, &yes, sizeof yes), dark(window, 35, &caption, sizeof caption);     // a dark title bar in our colour
    k = dpi_of(window) / 96.0;
    RECT o;
    MONITORINFO mi = {sizeof mi};
    fit(window, NULL);
    GetWindowRect(window, &o);
    GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &mi);
    SetWindowPos(window, NULL, (mi.rcWork.left + mi.rcWork.right - o.right + o.left) / 2, (mi.rcWork.top + mi.rcWork.bottom - o.bottom + o.top) / 2, 0, 0, SWP_NOSIZE | SWP_NOZORDER);
    CoCreateInstance(CLSID_TaskbarList, NULL, CLSCTX_INPROC_SERVER, IID_ITaskbarList3, (void **)&bar);
    SetFocus(button);
    ShowWindow(window, SW_SHOW);
    if (updating) press();
    MSG m;
    while (GetMessageW(&m, NULL, 0, 0) > 0)
        if (!IsDialogMessageW(window, &m)) TranslateMessage(&m), DispatchMessageW(&m);
    return state == DONE || state == REMOVED ? 0 : 1;
}

int WINAPI wWinMain(HINSTANCE me, HINSTANCE, PWSTR line, int) {
    wchar_t p[PATHS], q[PATHS];
    InitializeCriticalSection(&lock);
    CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    GetModuleFileNameW(NULL, self, PATHS);
    int n;
    wchar_t **words = CommandLineToArgvW(GetCommandLineW(), &n);
    for (int i = 1; i < n; i++) {
        if (!_wcsicmp(words[i], L"/S")) silent = true;
        else if (!_wcsicmp(words[i], L"/remove")) state = REMOVE;
        else if (!_wcsnicmp(words[i], L"/from=", 6)) wcsncpy(from, words[i] + 6, PATHS - 1);
        else if (!_wcsnicmp(words[i], L"/update=", 8)) updating = wcstoul(words[i] + 8, NULL, 10);
    }
    (void)line;
    if (!known(FOLDERID_LocalAppData, p)) return 2;
    join(folder, p, L"Programs\\" NAME);
    GetTempPathW(PATHS, p);
    join(q, p, L"FreeCAD-Eksen-setup.log");
    logfile = CreateFileW(q, GENERIC_WRITE, FILE_SHARE_READ, NULL, CREATE_ALWAYS, 0, NULL);
    note(L"FreeCAD Eksen %ls into %ls", EKSEN_VERSION, folder);

    // A program cannot delete itself: the one in the program's folder starts a copy of itself and ends.
    size_t inside = wcslen(folder);
    if (state == REMOVE && !_wcsnicmp(self, folder, inside)) {
        STARTUPINFOW s = {};
        PROCESS_INFORMATION i;
        s.cb = sizeof s;
        join(q, p, L"FreeCAD-Eksen-remove.exe");
        if (CopyFileW(self, q, FALSE)) {
            CloseHandle(logfile);
            wchar_t c[PATHS + 40];
            _snwprintf(c, PATHS + 39, L"\"%ls\" /remove%ls", q, silent ? L" /S" : L"");
            if (CreateProcessW(NULL, c, NULL, NULL, FALSE, 0, NULL, p, &s, &i)) return 0;
        }
    }
    if (state == REMOVE) Sleep(300);     // the other one ends

    HANDLE one = CreateMutexW(NULL, TRUE, L"FreeCADEksenSetup");
    if (one && GetLastError() == ERROR_ALREADY_EXISTS) return 3;
    if (silent) return (int)work(NULL);
    if (state == REMOVE) say(-1, t(L"Your designs and settings stay.", L"Tasarımların ve ayarların kalır."));
    else if (find_freecad(q) || is_ours(join(q, folder, L"freecad"))) say(-1, t(L"Ready in a few seconds. No administrator needed.", L"Birkaç saniye sürer. Yönetici izni gerekmez."));
    else say(-1, t(L"FreeCAD %ls comes with it (%.0f MB). No administrator needed.", L"FreeCAD %ls birlikte iner (%.0f MB). Yönetici izni gerekmez."), FREECAD_VERSION, FREECAD_SIZE / 1048576.0);
    return run_window(me);
}
