/* Standalone launcher for the Simplified Chinese build.
 * Passes the bundled original CD data and the player's existing profile to tnfs,
 * defaulting to Restomod '26. GPL-3.0-or-later. */
#include <mach-o/dyld.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>

static int dir_of_executable(char *out, size_t cap)
{
    uint32_t n = (uint32_t)cap;
    if (_NSGetExecutablePath(out, &n) != 0) return 0;
    char *slash = strrchr(out, '/');
    if (slash == NULL) return 0;
    *slash = '\0';
    return 1;
}

int main(int argc, char **argv)
{
    char exe[4096], res[4096], data[4096], game[4096], user[4096];
    if (!dir_of_executable(exe, sizeof exe)) { fputs("cannot locate executable\n", stderr); return 1; }
    snprintf(res, sizeof res, "%s/../Resources", exe);
    snprintf(data, sizeof data, "%s/original", res);
    snprintf(game, sizeof game, "%s/tnfs", exe);

    const char *home = getenv("HOME");
    if (home == NULL || home[0] == '\0') { fputs("HOME not set\n", stderr); return 1; }
    snprintf(user, sizeof user, "%s/Library/Application Support/Spirited Drive", home);
    struct stat st;
    if (stat(user, &st) != 0 || !S_ISDIR(st.st_mode)) {
        snprintf(user, sizeof user, "%s/Library/Application Support/NFSSE-ZH", home);
        mkdir(user, 0755);
    }

    /* argv[0] is the launcher itself; tnfs expects argv[0] to be its own path */
    char **args = calloc((size_t)argc + 9, sizeof *args);
    if (args == NULL) return 1;
    int at = 0;
    args[at++] = game;
    args[at++] = "--data";
    args[at++] = data;
    args[at++] = "--user";
    args[at++] = user;
    args[at++] = "--mode";
    args[at++] = "restomod";
    args[at++] = "--managed-updates";
    for (int i = 1; i < argc; i++) args[at++] = argv[i];
    args[at] = NULL;

    execv(game, args);
    perror("execv tnfs");
    free(args);
    return 1;
}
