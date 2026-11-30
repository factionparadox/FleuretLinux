/* SPDX-License-Identifier: GPL-3.0-or-later
 *
 * halt, poweroff, reboot, shutdown — ask FleurInit to stand the machine
 * down. One program, named by how it is called.
 *
 *   halt [-f] [-p]           stop the machine (-p: and power it off)
 *   poweroff [-f]            power off
 *   reboot [-f]              start again
 *   shutdown [-h|-P|-H|-r] [now|+minutes|hh:mm] [message]
 *
 * -f skips the orderly shutdown: sync and go, straight to the kernel.
 * Normally the request is a signal to PID 1, which runs /etc/rc.shutdown
 * and unmounts before the end.
 */

#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/reboot.h>
#include <time.h>
#include <unistd.h>

enum act { HALT, POWEROFF, REBOOT };

static const char *me = "halt";

static void usage(void)
{
	if (!strcmp(me, "shutdown"))
		fprintf(stderr, "usage: shutdown [-h|-P|-H|-r] [-f] [now|+minutes|hh:mm] [message]\n");
	else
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

static int parse_when(const char *w)
{
	if (!strcmp(w, "now"))
		return 0;
	if (w[0] == '+')
		return atoi(w + 1) * 60;
	int hh, mm;
	if (sscanf(w, "%d:%d", &hh, &mm) == 2) {
		time_t now = time(NULL);
		struct tm t = *localtime(&now);
		int target = hh * 3600 + mm * 60;
		int cur = t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec;
		int d = target - cur;
		return d < 0 ? d + 86400 : d;
	}
	return -1;
}

int main(int argc, char **argv)
{
	const char *b = strrchr(argv[0], '/');
	me = b ? b + 1 : argv[0];
	enum act act = !strcmp(me, "poweroff") ? POWEROFF : !strcmp(me, "reboot") ? REBOOT : HALT;
	int force = 0, opt;
	const char *opts = !strcmp(me, "shutdown") ? "hPHrfc" : "fpnw";
	if (!strcmp(me, "shutdown"))
		act = POWEROFF;
	while ((opt = getopt(argc, argv, opts)) != -1) {
		switch (opt) {
		case 'f': force = 1; break;
		case 'p': case 'P': case 'h': act = POWEROFF; break;
		case 'H': act = HALT; break;
		case 'r': act = REBOOT; break;
		case 'n': case 'w': break;   /* accepted for compatibility */
		case 'c':
			fprintf(stderr, "shutdown: to cancel, stop the waiting shutdown with Ctrl-C\n");
			return 1;
		default: usage();
		}
	}
	int delay = 0;
	if (!strcmp(me, "shutdown") && optind < argc) {
		delay = parse_when(argv[optind]);
		if (delay < 0)
			usage();
		optind++;
	}
	if (geteuid() != 0) {
		fprintf(stderr, "%s: only root can do that (try sudo %s)\n", me, me);
		return 1;
	}
	const char *verb = act == REBOOT ? "reboot" : act == POWEROFF ? "power off" : "halt";
	if (delay > 0) {
		printf("\342\232\234 The system will %s in %d min%s%s\n", verb, (delay + 59) / 60,
		       optind < argc ? ": " : ".", optind < argc ? argv[optind] : "");
		fflush(stdout);
		sleep(delay);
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
	int sig = act == REBOOT ? SIGINT : act == POWEROFF ? SIGUSR2 : SIGUSR1;
	if (kill(1, sig) != 0) {
		fprintf(stderr, "%s: %s\n", me, strerror(errno));
		return 1;
	}
	return 0;
}
