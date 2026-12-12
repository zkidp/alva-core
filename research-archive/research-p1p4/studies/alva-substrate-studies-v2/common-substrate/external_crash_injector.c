#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/fs.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

static int (*real_fsync_fn)(int);
static int (*real_rename_fn)(const char *, const char *);
static int (*real_renameat_fn)(int, const char *, int, const char *);
static int (*real_renameat2_fn)(int, const char *, int, const char *, unsigned int);
static bool generation_replaced;

static const char *boundary(void) { return getenv("ALVA_EXTERNAL_CRASH_BOUNDARY"); }
static const char *store(void) { return getenv("ALVA_EXTERNAL_CRASH_STORE"); }

static bool enabled(const char *name) {
    const char *value = boundary();
    return value && strcmp(value, name) == 0;
}

static bool within_store(const char *path) {
    const char *root = store();
    return root && path && strncmp(path, root, strlen(root)) == 0;
}

static bool ends_with(const char *value, const char *suffix) {
    size_t a = value ? strlen(value) : 0, b = strlen(suffix);
    return a >= b && strcmp(value + a - b, suffix) == 0;
}

static void marker_and_exit(const char *name) {
    const char *marker = getenv("ALVA_EXTERNAL_CRASH_MARKER");
    if (marker) {
        int fd = (int)syscall(SYS_openat, AT_FDCWD, marker, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (fd >= 0) {
            syscall(SYS_write, fd, name, strlen(name));
            syscall(SYS_write, fd, "\n", 1);
            syscall(SYS_fsync, fd);
            syscall(SYS_close, fd);
        }
    }
    _exit(86);
}

static void fd_path(int fd, char *buffer, size_t size) {
    char link[64];
    snprintf(link, sizeof(link), "/proc/self/fd/%d", fd);
    ssize_t count = readlink(link, buffer, size - 1);
    if (count < 0) buffer[0] = '\0'; else buffer[count] = '\0';
}

static void absolute_at(int dirfd, const char *path, char *buffer, size_t size) {
    if (!path) { buffer[0] = '\0'; return; }
    if (path[0] == '/') { snprintf(buffer, size, "%s", path); return; }
    char base[4096];
    if (dirfd == AT_FDCWD) {
        if (!getcwd(base, sizeof(base))) { buffer[0] = '\0'; return; }
    } else {
        fd_path(dirfd, base, sizeof(base));
    }
    size_t base_len = strlen(base), path_len = strlen(path);
    if (base_len + 1 + path_len + 1 > size) { buffer[0] = '\0'; return; }
    memcpy(buffer, base, base_len);
    buffer[base_len] = '/';
    memcpy(buffer + base_len + 1, path, path_len + 1);
}

static void after_rename(const char *old_path, const char *new_path) {
    if (!within_store(old_path) || !within_store(new_path)) return;
    if (ends_with(old_path, ".air.tmp") && ends_with(new_path, ".air")) {
        generation_replaced = true;
    }
    if (ends_with(old_path, "/current.tmp") && ends_with(new_path, "/current")
            && enabled("after_current_replace")) {
        marker_and_exit("after_current_replace");
    }
}

int fsync(int fd) {
    if (!real_fsync_fn) real_fsync_fn = dlsym(RTLD_NEXT, "fsync");
    int result = real_fsync_fn(fd);
    if (result != 0) return result;
    char path[4096];
    fd_path(fd, path, sizeof(path));
    if (!within_store(path)) return result;
    if (enabled("after_generation_fsync") && ends_with(path, ".air.tmp"))
        marker_and_exit("after_generation_fsync");
    if (enabled("after_generation_replace") && generation_replaced && strcmp(path, store()) == 0)
        marker_and_exit("after_generation_replace");
    if (enabled("after_current_fsync") && ends_with(path, "/current.tmp"))
        marker_and_exit("after_current_fsync");
    return result;
}

int rename(const char *old_path, const char *new_path) {
    if (!real_rename_fn) real_rename_fn = dlsym(RTLD_NEXT, "rename");
    int result = real_rename_fn(old_path, new_path);
    if (result == 0) after_rename(old_path, new_path);
    return result;
}

int renameat(int oldfd, const char *old_path, int newfd, const char *new_path) {
    if (!real_renameat_fn) real_renameat_fn = dlsym(RTLD_NEXT, "renameat");
    int result = real_renameat_fn(oldfd, old_path, newfd, new_path);
    if (result == 0) {
        char old_abs[4096], new_abs[4096];
        absolute_at(oldfd, old_path, old_abs, sizeof(old_abs));
        absolute_at(newfd, new_path, new_abs, sizeof(new_abs));
        after_rename(old_abs, new_abs);
    }
    return result;
}

int renameat2(int oldfd, const char *old_path, int newfd, const char *new_path, unsigned int flags) {
    if (!real_renameat2_fn) real_renameat2_fn = dlsym(RTLD_NEXT, "renameat2");
    int result;
    if (real_renameat2_fn) result = real_renameat2_fn(oldfd, old_path, newfd, new_path, flags);
    else result = (int)syscall(SYS_renameat2, oldfd, old_path, newfd, new_path, flags);
    if (result == 0) {
        char old_abs[4096], new_abs[4096];
        absolute_at(oldfd, old_path, old_abs, sizeof(old_abs));
        absolute_at(newfd, new_path, new_abs, sizeof(new_abs));
        after_rename(old_abs, new_abs);
    }
    return result;
}
