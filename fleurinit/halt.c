/* SPDX-License-Identifier: GPL-3.0-or-later
 *
 * halt, poweroff, reboot — ask FleurInit to stand the machine down. One
 * program, named by how it is called. It sends PID 1 a signal and that
 * is all it does; `shutdown` (a script) adds the waiting and the warning.
 *
 *   halt [-f] [-p]           stop the machine (-p: and power it off)
 *   poweroff [-f]            power off
 *   reboot [-f]              start again
 *
 * -f skips the orderly shutdown: sync and go, straight to the kernel.
 */

#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/reboot.h>
#include <unistd.h>

enum act { HALT, POWEROFF, REBOOT };

static const char *me = "halt";

static void usage(void)
{
	fprintf(stderr, "usage: %s [-f]%s\n", me, strcmp(me, "halt") ? "" : " [-p]");
	exit(2);
}

static int pid1_is_fleurinit(void)
{
	/* by the program PID 1 is running, whatever name it was started under */
	char exe[256];
	ssize_t n = readlink("/proc/1/exe", exe, sizeof exe - 1);
	if (n <= 0)
		return 0;
	exe[n] = '\0';
	const char *b = strrchr(exe, '/');
	return !strncmp(b ? b + 1 : exe, "fleurinit", 9);
}

int main(int argc, char **argv)
{
	const char *b = strrchr(argv[0], '/');
	me = b ? b + 1 : argv[0];
	enum act act = !strcmp(me, "poweroff") ? POWEROFF : !strcmp(me, "reboot") ? REBOOT : HALT;
	int force = 0, opt;
	while ((opt = getopt(argc, argv, "fpnw")) != -1) {
		switch (opt) {
		case 'f': force = 1; break;
		case 'p': act = POWEROFF; break;
		case 'n': case 'w': break;   /* accepted for compatibility */
		default: usage();
		}
	}
	if (geteuid() != 0) {
		fprintf(stderr, "%s: only root can do that (try sudo %s)\n", me, me);
		return 1;
	}
	if (force) {
		sync();
		reboot(act == REBOOT ? RB_AUTOBOOT : act == POWEROFF ? RB_POWER_OFF : RB_HALT_SYSTEM);
		fprintf(stderr, "%s: %s\n", me, strerror(errno));
		return 1;
	}
	if (!pid1_is_fleurinit()) {
		fprintf(stderr, "%s: PID 1 is not FleurInit; use -f to go straight to the kernel\n", me);
		return 1;
	}
	if (kill(1, act == REBOOT ? SIGINT : act == POWEROFF ? SIGUSR2 : SIGUSR1) != 0) {
		fprintf(stderr, "%s: %s\n", me, strerror(errno));
		return 1;
	}
	return 0;
}
