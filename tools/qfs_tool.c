/* QFS/SHPI inspection and patching tool for localized art labels.
 * usage:
 *   qfs_tool list <file.qfs>
 *   qfs_tool dump <file.qfs> <tag> <out.ppm>
 *   qfs_tool dumpall <file.qfs> <outdir>
 *   qfs_tool patch <file.qfs> <replacements.tsv> <out.qfs>
 *     replacements.tsv lines: TAG\tW\tH\tINDEX_DATA... (hex bytes, or @filename of raw indices)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#include "formats/qfs.h"
#include "formats/fsh.h"
#include "formats/shpi_build.h"

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    rewind(f);
    uint8_t *b = malloc((size_t)n ? (size_t)n : 1);
    if (!b || fread(b, 1, (size_t)n, f) != (size_t)n) { free(b); fclose(f); return NULL; }
    fclose(f);
    *size = (size_t)n;
    return b;
}

static int write_file(const char *path, const uint8_t *data, size_t size)
{
    FILE *f = fopen(path, "wb");
    if (!f) return 0;
    int ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    return ok;
}

static uint8_t *load_qfs(const char *path, size_t *size)
{
    size_t raw_size = 0;
    uint8_t *raw = read_file(path, &raw_size);
    if (!raw) return NULL;
    if (!qfs_is_compressed(raw, raw_size)) { *size = raw_size; return raw; }
    size_t unpacked = 0;
    if (qfs_decompressed_size(raw, raw_size, &unpacked) != QFS_OK) { free(raw); return NULL; }
    uint8_t *out = malloc(unpacked ? unpacked : 1);
    if (!out || qfs_decompress(raw, raw_size, out, unpacked) != QFS_OK) { free(out); free(raw); return NULL; }
    free(raw);
    *size = unpacked;
    return out;
}

static void write_ppm(const char *path, const uint8_t *pix, uint16_t w, uint16_t h, const uint8_t rgb[768])
{
    FILE *f = fopen(path, "wb");
    if (!f) return;
    fprintf(f, "P6\n%u %u\n255\n", w, h);
    for (uint32_t i = 0; i < (uint32_t)w * h; i++) {
        uint8_t p = pix[i];
        uint8_t c[3] = { rgb[p * 3], rgb[p * 3 + 1], rgb[p * 3 + 2] };
        fwrite(c, 1, 3, f);
    }
    fclose(f);
}

static const uint8_t *find_palette(const Fsh *fsh, uint8_t rgb[768])
{
    for (uint32_t i = 0; i < fsh->count; i++) {
        FshEntry e;
        if (fsh_entry(fsh, i, &e) != FSH_OK) continue;
        if (e.type == FSH_TYPE_PALETTE_6BIT || e.type == FSH_TYPE_PALETTE_8BIT ||
            (e.name[0] == '!' && (e.name[1] | 0x20) == 'p' && (e.name[2] | 0x20) == 'a' && (e.name[3] | 0x20) == 'l')) {
            if (e.payload_size >= 768 && fsh_palette_rgb(&e, rgb) == FSH_OK) return e.payload;
        }
    }
    for (int i = 0; i < 768; i++) rgb[i] = (uint8_t)(i / 3);
    return NULL;
}

static void cmd_list(const char *path)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { fprintf(stderr, "not SHPI\n"); free(bank); return; }
    printf("== %s : %u entries, %zu bytes ==\n", path, fsh.count, size);
    uint8_t rgb[768];
    find_palette(&fsh, rgb);
    for (uint32_t i = 0; i < fsh.count; i++) {
        FshEntry e;
        if (fsh_entry(&fsh, i, &e) != FSH_OK) continue;
        printf("%3u  %c%c%c%c  type=%02x  %5ux%-5u  misc=%d,%d,%d,%d  pay=%zu\n",
               i, e.name[0], e.name[1], e.name[2], e.name[3], e.type, e.width, e.height,
               e.misc[0], e.misc[1], e.misc[2], e.misc[3], e.payload_size);
    }
    printf("palette: ");
    for (int i = 0; i < 16; i++) printf("%02x%02x%02x ", rgb[i * 3], rgb[i * 3 + 1], rgb[i * 3 + 2]);
    printf("\n");
    free(bank);
}

static void cmd_dump(const char *path, const char *tag, const char *out)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { free(bank); return; }
    uint8_t rgb[768];
    find_palette(&fsh, rgb);
    uint32_t idx = 0;
    if (fsh_find(&fsh, tag, &idx) != FSH_OK) { fprintf(stderr, "tag %.4s not found\n", tag); free(bank); return; }
    FshEntry e;
    fsh_entry(&fsh, idx, &e);
    write_ppm(out, e.payload, e.width, e.height, rgb);
    printf("dumped %.4s %ux%u -> %s\n", tag, e.width, e.height, out);
    free(bank);
}

static void cmd_hist(const char *path, const char *tag)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { free(bank); return; }
    uint32_t idx = 0;
    if (fsh_find(&fsh, tag, &idx) != FSH_OK) { fprintf(stderr, "tag %.4s not found\n", tag); free(bank); return; }
    FshEntry e;
    fsh_entry(&fsh, idx, &e);
    int cnt[256] = { 0 }, minx = 9999, maxx = -1, miny = 9999, maxy = -1;
    for (uint32_t y = 0; y < e.height; y++)
        for (uint32_t x = 0; x < e.width; x++) {
            uint8_t p = e.payload[y * e.width + x];
            cnt[p]++;
            if (p != 0) {
                if ((int)x < minx) minx = (int)x;
                if ((int)x > maxx) maxx = (int)x;
                if ((int)y < miny) miny = (int)y;
                if ((int)y > maxy) maxy = (int)y;
            }
        }
    printf("%.4s %ux%u ink bbox x=%d..%d y=%d..%d\n", tag, e.width, e.height, minx, maxx, miny, maxy);
    for (int i = 0; i < 256; i++) if (cnt[i] > 4)
        printf("  idx %3d: %6d\n", i, cnt[i]);
    free(bank);
}

static void cmd_inspect(const char *path, const char *outdir)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { free(bank); return; }
    uint8_t rgb[768];
    find_palette(&fsh, rgb);
    char fn[1024];
    snprintf(fn, sizeof fn, "%s/palette.bin", outdir);
    write_file(fn, rgb, 768);
    FILE *meta = fopen((snprintf(fn, sizeof fn, "%s/meta.json", outdir), fn), "w");
    if (!meta) { free(bank); return; }
    fprintf(meta, "{\n  \"entries\": [\n");
    for (uint32_t i = 0; i < fsh.count; i++) {
        FshEntry e;
        if (fsh_entry(&fsh, i, &e) != FSH_OK) continue;
        fprintf(meta, "    {\"index\":%u,\"name\":\"%.4s\",\"type\":%u,\"w\":%u,\"h\":%u,\"misc\":[%d,%d,%d,%d]}%s\n",
                i, e.name, e.type, e.width, e.height, e.misc[0], e.misc[1], e.misc[2], e.misc[3],
                i + 1 < fsh.count ? "," : "");
        if (e.type == FSH_TYPE_BITMAP && (e.name[0] != '!' || (e.name[1] | 0x20) != 'p')) {
            char safe[5];
            for (int k = 0; k < 4; k++) safe[k] = e.name[k] == '/' ? '_' : e.name[k];
            safe[4] = 0;
            snprintf(fn, sizeof fn, "%s/%03u_%s.idx", outdir, i, safe);
            write_file(fn, e.payload, (size_t)e.width * e.height);
        }
    }
    fprintf(meta, "  ]\n}\n");
    fclose(meta);
    free(bank);
}

static void cmd_dumpall(const char *path, const char *outdir)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { free(bank); return; }
    uint8_t rgb[768];
    find_palette(&fsh, rgb);
    char out[1024];
    for (uint32_t i = 0; i < fsh.count; i++) {
        FshEntry e;
        if (fsh_entry(&fsh, i, &e) != FSH_OK) continue;
        if (e.type != FSH_TYPE_BITMAP || (e.name[0] == '!' && (e.name[1] | 0x20) == 'p')) continue;
        snprintf(out, sizeof out, "%s/%03u_%.4s.ppm", outdir, i, e.name);
        write_ppm(out, e.payload, e.width, e.height, rgb);
    }
    free(bank);
}

static uint8_t *parse_indices(const char *spec, size_t want)
{
    uint8_t *out = malloc(want ? want : 1);
    if (!out) return NULL;
    if (spec[0] == '@') {
        size_t n = 0;
        uint8_t *raw = read_file(spec + 1, &n);
        if (!raw || n < want) { free(raw); free(out); return NULL; }
        memcpy(out, raw, want);
        free(raw);
        return out;
    }
    size_t n = strlen(spec);
    if (n < want * 2) { free(out); return NULL; }
    for (size_t i = 0; i < want; i++) {
        unsigned v = 0;
        if (sscanf(spec + i * 2, "%2x", &v) != 1) { free(out); return NULL; }
        out[i] = (uint8_t)v;
    }
    return out;
}

static void cmd_patch(const char *path, const char *tsv, const char *outpath)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    ShpiHead head;
    if (!shpi_describe_head(bank, size, &head)) memset(&head, 0, sizeof head);
    ShpiDescEntry *entries = calloc(1024, sizeof *entries);
    size_t n = 0;
    ExchangeError err;
    if (!shpi_describe(bank, size, entries, 1024, &n, &err)) {
        fprintf(stderr, "shpi_describe: %s\n", err.message); free(entries); free(bank); return;
    }
    FILE *f = fopen(tsv, "r");
    if (!f) { fprintf(stderr, "no tsv\n"); free(entries); free(bank); return; }
    char line[65536];
    int changed = 0;
    while (fgets(line, sizeof line, f)) {
        char *tag = strtok(line, "\t\r\n");
        char *ws = strtok(NULL, "\t\r\n");
        char *hs = strtok(NULL, "\t\r\n");
        char *data = strtok(NULL, "\r\n");
        if (!tag || !ws || !hs || !data) continue;
        int w = atoi(ws), h = atoi(hs);
        char name[4] = { tag[0], tag[1], tag[2], tag[3] };
        uint32_t idx = 0;
        for (size_t i = 0; i < n; i++) {
            if (memcmp(entries[i].name, name, 4) == 0) { idx = (uint32_t)i; break; }
        }
        if (entries[idx].name[0] != name[0] || entries[idx].width != (uint16_t)w || entries[idx].height != (uint16_t)h) {
            fprintf(stderr, "mismatch %.4s want %dx%d got %ux%u\n", name, w, h, entries[idx].width, entries[idx].height);
            continue;
        }
        uint8_t *pix = parse_indices(data, (size_t)w * h);
        if (!pix) { fprintf(stderr, "bad pixels for %.4s\n", name); continue; }
        entries[idx].data = pix;
        entries[idx].block_size = SHPI_BLOCK_AUTO;
        entries[idx].tail = NULL;
        entries[idx].tail_len = 0;
        entries[idx].lead = NULL;
        entries[idx].lead_len = 0;
        changed++;
        fprintf(stderr, "patched %.4s (%dx%d)\n", name, w, h);
    }
    fclose(f);
    uint8_t *newbank = NULL;
    size_t newlen = 0;
    if (!shpi_build_head(&head, entries, n, &newbank, &newlen, &err)) {
        fprintf(stderr, "shpi_build: %s\n", err.message); free(entries); free(bank); return;
    }
    if (!write_file(outpath, newbank, newlen)) fprintf(stderr, "write failed\n");
    else fprintf(stderr, "wrote %s (%zu bytes, %d patches)\n", outpath, newlen, changed);
    free(newbank);
    free(entries);
    free(bank);
}

/* Replace a bitmap's indexed pixels in place, keeping every other byte of the
 * bank intact. For banks without a !PAL entry (e.g. CONTROL cards), which
 * shpi_build_head refuses to rebuild. */
static void cmd_patchraw(const char *path, const char *tsv, const char *outpath)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    Fsh fsh;
    if (fsh_open(&fsh, bank, size) != FSH_OK) { fprintf(stderr, "not SHPI\n"); free(bank); return; }
    FILE *f = fopen(tsv, "r");
    if (!f) { fprintf(stderr, "no tsv\n"); free(bank); return; }
    char line[65536];
    int changed = 0;
    while (fgets(line, sizeof line, f)) {
        char *tag = strtok(line, "\t\r\n");
        char *ws = strtok(NULL, "\t\r\n");
        char *hs = strtok(NULL, "\t\r\n");
        char *data = strtok(NULL, "\r\n");
        if (!tag || !ws || !hs || !data) continue;
        uint32_t idx = 0;
        if (fsh_find(&fsh, tag, &idx) != FSH_OK) { fprintf(stderr, "tag %.4s not found\n", tag); continue; }
        FshEntry e;
        if (fsh_entry(&fsh, idx, &e) != FSH_OK || e.type != FSH_TYPE_BITMAP) continue;
        size_t need = (size_t)e.width * e.height;
        uint8_t *pix = parse_indices(data, need);
        if (!pix) { fprintf(stderr, "bad pixels for %.4s\n", tag); continue; }
        memcpy((uint8_t *)e.payload, pix, need);
        free(pix);
        changed++;
        fprintf(stderr, "patched raw %.4s (%ux%u)\n", tag, e.width, e.height);
    }
    fclose(f);
    if (!write_file(outpath, bank, size)) fprintf(stderr, "write failed\n");
    else fprintf(stderr, "wrote %s (%zu bytes, %d patches)\n", outpath, size, changed);
    free(bank);
}

/* Decompress a QFS container into its raw SHPI bank (e.g. PAUSE.QFS -> PAUSE.FSH),
 * which the engine reads directly for the pause menu. */
static void cmd_raw(const char *path, const char *outpath)
{
    size_t size = 0;
    uint8_t *bank = load_qfs(path, &size);
    if (!bank) { fprintf(stderr, "cannot load %s\n", path); return; }
    if (!write_file(outpath, bank, size)) fprintf(stderr, "write failed\n");
    else fprintf(stderr, "wrote %s (%zu bytes)\n", outpath, size);
    free(bank);
}

int main(int argc, char **argv)
{
    if (argc < 3) { fprintf(stderr, "usage: qfs_tool list|dump|dumpall|hist|inspect|patch|patchraw|raw ...\n"); return 1; }
    if (strcmp(argv[1], "list") == 0) cmd_list(argv[2]);
    else if (strcmp(argv[1], "dump") == 0 && argc >= 5) cmd_dump(argv[2], argv[3], argv[4]);
    else if (strcmp(argv[1], "dumpall") == 0 && argc >= 4) cmd_dumpall(argv[2], argv[3]);
    else if (strcmp(argv[1], "hist") == 0 && argc >= 4) cmd_hist(argv[2], argv[3]);
    else if (strcmp(argv[1], "inspect") == 0 && argc >= 4) cmd_inspect(argv[2], argv[3]);
    else if (strcmp(argv[1], "patch") == 0 && argc >= 5) cmd_patch(argv[2], argv[3], argv[4]);
    else if (strcmp(argv[1], "patchraw") == 0 && argc >= 5) cmd_patchraw(argv[2], argv[3], argv[4]);
    else if (strcmp(argv[1], "raw") == 0 && argc >= 4) cmd_raw(argv[2], argv[3]);
    else { fprintf(stderr, "bad args\n"); return 1; }
    return 0;
}
