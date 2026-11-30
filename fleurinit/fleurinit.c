/* SPDX-License-Identifier: GPL-3.0-or-later
 *
 * FleurInit — PID 1 for Fleuret Linux, in the BSD manner.
 *
 *   boot      run /etc/rc (or a single-user shell first, if asked)
 *   multi     keep the terminals in /etc/ttys alive
 *   signals   SIGUSR1 halt, SIGUSR2 power off, SIGINT reboot (also
 *             Ctrl-Alt-Del), SIGTERM single user, SIGHUP reread /etc/ttys
 *   shutdown  stop the terminals, run /etc/rc.shutdown, ask everyone else
 *             to leave, unmount, and hand the machine back to the kernel
 *
 * It never parses anything it does not have to and never blocks on
 * anything but its own signal set, so a misbehaving script can delay a
 * shutdown but cannot wedge PID 1.
 *
 * It only ever runs as PID 1. The tests run it as PID 1 of a PID
 * namespace (FLEURINIT_TEST=1 keeps its hands off the console and the
 * mount table there).
 *
 * La beauté est une force.
 */

#define _GNU_SOURCE
#include <ctype.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/swap.h>
#include <sys/time.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include <utmpx.h>

#define VERSION "0.1.0"
#define MAXTTYS 32
#define RESPAWN_FAST 5      /* a getty that dies within this many seconds ... */
#define RESPAWN_LIMIT 5     /* ... this many times in a row ...                */
#define RESPAWN_HOLD 60     /* ... is left alone for this long                 */

/* paths, overridable from the kernel command line (FLEURINIT_RC=...) or,
 * in tests, the environment */
static const char *rc_path = "/etc/rc";
static const char *rc_shutdown_path = "/etc/rc.shutdown";
static const char *ttys_path = "/etc/ttys";
static const char *shell_path = "/bin/sh";
static const char *sulogin_path = "/usr/bin/sulogin";
static int shutdown_timeout = 120;
static int test_mode = 0;

enum state { ST_BOOT, ST_SINGLE, ST_MULTI, ST_SHUTDOWN };
enum action { ACT_NONE, ACT_HALT, ACT_POWEROFF, ACT_REBOOT, ACT_SINGLE };

struct tty {
	char name[32];
	char cmd[512];
	int on;
	pid_t pid;
	time_t started;
	int quick_deaths;
	time_t hold_until;
};

static struct tty ttys[MAXTTYS];
static int nttys;
static enum state state = ST_BOOT;
static pid_t rc_pid = 0;        /* /etc/rc while booting */
static pid_t shell_pid = 0;     /* the single-user shell */
static sigset_t handled;
static enum action pending = ACT_NONE;   /* asked for while busy */

/* ------------------------------------------------------------------ log */

static void say(const char *fmt, ...)
{
	char buf[512];
	va_list ap;
	va_start(ap, fmt);
	vsnprintf(buf, sizeof buf, fmt, ap);
	va_end(ap);
	dprintf(2, "\342\232\234 fleurinit: %s\n", buf);
	int k = open("/dev/kmsg", O_WRONLY | O_CLOEXEC | O_NOCTTY);
	if (k >= 0) {
		dprintf(k, "<6>fleurinit: %s\n", buf);
		close(k);
	}
}

/* ------------------------------------------------------------- console */

static void console(void)
{
	/* no O_CLOEXEC: if the kernel gave us no console, this is fd 0 itself */
	int fd = open("/dev/console", O_RDWR | O_NOCTTY);
	if (fd < 0) {
		mkdir("/dev", 0755);
		mount("devtmpfs", "/dev", "devtmpfs", MS_NOSUID, "mode=0755");
		fd = open("/dev/console", O_RDWR | O_NOCTTY);
	}
	if (fd < 0)
		return;
	dup2(fd, 0);
	dup2(fd, 1);
	dup2(fd, 2);
	if (fd > 2)
		close(fd);
}

/* ---------------------------------------------------------------- utmp */

static void wtmp_record(short type, const char *line, const char *user)
{
	struct utmpx u;
	struct timeval tv;
	memset(&u, 0, sizeof u);
	u.ut_type = type;
	gettimeofday(&tv, NULL);
	u.ut_tv.tv_sec = tv.tv_sec;
	u.ut_tv.tv_usec = tv.tv_usec;
	strncpy(u.ut_line, line, sizeof u.ut_line - 1);
	strncpy(u.ut_user, user, sizeof u.ut_user - 1);
	strncpy(u.ut_id, "~~", sizeof u.ut_id);
	updwtmpx("/var/log/wtmp", &u);
}

/* a terminal's login has ended: mark its utmp entry dead, as login(1)
 * expects init to */
static void utmp_dead(pid_t pid)
{
	struct utmpx *u, dead;
	setutxent();
	while ((u = getutxent()) != NULL) {
		if (u->ut_pid != pid)
			continue;
		if (u->ut_type != USER_PROCESS && u->ut_type != LOGIN_PROCESS &&
		    u->ut_type != INIT_PROCESS)
			continue;
		dead = *u;
		dead.ut_type = DEAD_PROCESS;
		memset(dead.ut_user, 0, sizeof dead.ut_user);
		memset(dead.ut_host, 0, sizeof dead.ut_host);
		struct timeval tv;
		gettimeofday(&tv, NULL);
		dead.ut_tv.tv_sec = tv.tv_sec;
		dead.ut_tv.tv_usec = tv.tv_usec;
		setutxent();
		pututxline(&dead);
		updwtmpx("/var/log/wtmp", &dead);
		break;
	}
	endutxent();
}

/* --------------------------------------------------------------- spawn */

/* ctty: make the console the child's controlling terminal, so a
 * single-user shell has job control and Ctrl-C */
static pid_t spawn(char *const argv[], int ctty)
{
	pid_t pid = fork();
	if (pid < 0) {
		say("fork failed: %s", strerror(errno));
		return 0;
	}
	if (pid == 0) {
		sigprocmask(SIG_UNBLOCK, &handled, NULL);
		for (int s = 1; s < NSIG; s++)
			signal(s, SIG_DFL);
		setsid();
		if (ctty)
			ioctl(0, TIOCSCTTY, 1);
		execv(argv[0], argv);
		dprintf(2, "fleurinit: cannot run %s: %s\n", argv[0], strerror(errno));
		_exit(127);
	}
	return pid;
}

static pid_t run_script(const char *path, const char *arg)
{
	char *argv[] = { (char *)shell_path, (char *)path, (char *)arg, NULL };
	return spawn(argv, 0);
}

static void start_single(void)
{
	state = ST_SINGLE;
	say("single user: type exit to continue to multi user");
	if (access(sulogin_path, X_OK) == 0) {
		/* -e: let root in even when its password is locked (the installer
		 * locks it and gives the user sudo); -p: a login shell */
		char *argv[] = { (char *)sulogin_path, "-e", "-p", NULL };
		shell_pid = spawn(argv, 1);
	} else {
		char *argv[] = { (char *)shell_path, "-l", NULL };
		shell_pid = spawn(argv, 1);
	}
}

/* --------------------------------------------------------------- ttys */

/* /etc/ttys, BSD style:   name  "command"  type  on|off  [secure]
 * Lines starting with # are comments. */
static void read_ttys(void)
{
	FILE *f = fopen(ttys_path, "re");
	struct tty fresh[MAXTTYS];
	int n = 0;
	char line[1024];
	if (!f) {
		say("cannot read %s: %s", ttys_path, strerror(errno));
		return;
	}
	while (fgets(line, sizeof line, f) && n < MAXTTYS) {
		char *p = line, *name, *cmd;
		while (isspace((unsigned char)*p))
			p++;
		if (*p == '#' || *p == '\0')
			continue;
		name = p;
		while (*p && !isspace((unsigned char)*p))
			p++;
		if (!*p)
			continue;
		*p++ = '\0';
		while (isspace((unsigned char)*p))
			p++;
		if (*p != '"')
			continue;
		cmd = ++p;
		while (*p && *p != '"')
			p++;
		if (*p != '"')
			continue;
		*p++ = '\0';
		memset(&fresh[n], 0, sizeof fresh[n]);
		snprintf(fresh[n].name, sizeof fresh[n].name, "%.31s", name);
		snprintf(fresh[n].cmd, sizeof fresh[n].cmd, "%.511s", cmd);
		/* the status is the word after the type */
		char type[64] = "", status[16] = "";
		sscanf(p, "%63s %15s", type, status);
		fresh[n].on = strcmp(status, "on") == 0;
		n++;
	}
	fclose(f);
	/* keep running gettys whose line is unchanged; stop the rest */
	for (int i = 0; i < nttys; i++) {
		int kept = 0;
		for (int j = 0; j < n; j++) {
			if (!strcmp(ttys[i].name, fresh[j].name) &&
			    !strcmp(ttys[i].cmd, fresh[j].cmd) && fresh[j].on) {
				fresh[j].pid = ttys[i].pid;
				fresh[j].started = ttys[i].started;
				kept = 1;
			}
		}
		if (!kept && ttys[i].pid > 0)
			kill(ttys[i].pid, SIGHUP);
	}
	memcpy(ttys, fresh, sizeof(struct tty) * n);
	nttys = n;
}

static void start_ttys(void)
{
	time_t now = time(NULL);
	for (int i = 0; i < nttys; i++) {
		struct tty *t = &ttys[i];
		if (!t->on || t->pid > 0 || now < t->hold_until)
			continue;
		char exec_cmd[600];
		snprintf(exec_cmd, sizeof exec_cmd, "exec %s", t->cmd);
		char *argv[] = { (char *)shell_path, "-c", exec_cmd, NULL };
		t->pid = spawn(argv, 0);   /* a getty takes its own terminal */
		t->started = now;
	}
}

static void stop_ttys(int sig)
{
	for (int i = 0; i < nttys; i++)
		if (ttys[i].pid > 0)
			kill(ttys[i].pid, sig);
}

/* ------------------------------------------------------------- reaping */

static void child_exited(pid_t pid, int status);

static void reap(void)
{
	int status;
	pid_t pid;
	while ((pid = waitpid(-1, &status, WNOHANG)) > 0)
		child_exited(pid, status);
}

/* Wait up to `seconds` for `pid` to finish (0: for any children at all),
 * reaping everything that dies meanwhile. Returns 1 if it finished. */
static int wait_for(pid_t pid, int seconds)
{
	struct timespec end, now;
	clock_gettime(CLOCK_MONOTONIC, &end);
	end.tv_sec += seconds;
	for (;;) {
		int status;
		pid_t got;
		while ((got = waitpid(-1, &status, WNOHANG)) > 0) {
			child_exited(got, status);
			if (pid > 0 && got == pid)
				return 1;
		}
		if (got < 0 && errno == ECHILD)
			return 1;
		clock_gettime(CLOCK_MONOTONIC, &now);
		if (now.tv_sec > end.tv_sec ||
		    (now.tv_sec == end.tv_sec && now.tv_nsec >= end.tv_nsec))
			return 0;
		struct timespec nap = { 0, 50 * 1000 * 1000 };
		siginfo_t si;
		/* a request that arrives while we are busy is remembered */
		switch (sigtimedwait(&handled, &si, &nap)) {
		case SIGUSR1: pending = ACT_HALT; break;
		case SIGUSR2: case SIGPWR: pending = ACT_POWEROFF; break;
		case SIGINT: pending = ACT_REBOOT; break;
		default: break;
		}
	}
}

static void child_exited(pid_t pid, int status)
{
	if (pid == rc_pid) {
		rc_pid = 0;
		if (state != ST_BOOT)
			return;
		if (WIFEXITED(status) && WEXITSTATUS(status) == 0) {
			state = ST_MULTI;
			start_ttys();
		} else {
			say("/etc/rc failed (%s %d); dropping to single user",
			    WIFEXITED(status) ? "exit" : "signal",
			    WIFEXITED(status) ? WEXITSTATUS(status) : WTERMSIG(status));
			start_single();
		}
		return;
	}
	if (pid == shell_pid) {
		shell_pid = 0;
		if (state != ST_SINGLE)
			return;
		say("leaving single user");
		state = ST_BOOT;
		rc_pid = run_script(rc_path, "autoboot");
		return;
	}
	for (int i = 0; i < nttys; i++) {
		struct tty *t = &ttys[i];
		if (t->pid != pid)
			continue;
		t->pid = 0;
		utmp_dead(pid);
		time_t now = time(NULL);
		if (now - t->started < RESPAWN_FAST) {
			if (++t->quick_deaths >= RESPAWN_LIMIT) {
				say("%s is respawning too fast; resting it for %d s",
				    t->name, RESPAWN_HOLD);
				t->hold_until = now + RESPAWN_HOLD;
				t->quick_deaths = 0;
			}
		} else {
			t->quick_deaths = 0;
		}
		return;
	}
	/* anything else is an orphan we adopted: reaped, nothing more */
}

/* ------------------------------------------------------------ shutdown */

static int skip_fs(const char *type, const char *dir)
{
	static const char *api[] = { "proc", "sysfs", "devtmpfs", "devpts", "cgroup",
		"cgroup2", "securityfs", "debugfs", "tracefs", "pstore", "efivarfs",
		"bpf", "configfs", "fusectl", "mqueue", "hugetlbfs", "binfmt_misc",
		"autofs", "rpc_pipefs", "nsfs", NULL };
	for (int i = 0; api[i]; i++)
		if (!strcmp(type, api[i]))
			return 1;
	return !strcmp(dir, "/dev") || !strcmp(dir, "/proc") || !strcmp(dir, "/sys");
}

/* /proc/self/mounts writes space, tab, newline and backslash as \ooo */
static void unescape(char *s)
{
	char *o = s;
	for (; *s; s++) {
		if (s[0] == '\\' && s[1] >= '0' && s[1] <= '3' && s[2] >= '0' && s[2] <= '7' &&
		    s[3] >= '0' && s[3] <= '7') {
			*o++ = (char)(((s[1] - '0') << 6) | ((s[2] - '0') << 3) | (s[3] - '0'));
			s += 3;
		} else {
			*o++ = *s;
		}
	}
	*o = '\0';
}

static void unmount_all(void)
{
	/* swap first */
	FILE *f = fopen("/proc/swaps", "re");
	if (f) {
		char line[512], dev[256];
		if (fgets(line, sizeof line, f))   /* header */
			while (fgets(line, sizeof line, f))
				if (sscanf(line, "%255s", dev) == 1)
					swapoff(dev);
		fclose(f);
	}
	/* then file systems, newest mount first, a few passes */
	for (int pass = 0; pass < 3; pass++) {
		char *dirs[512], *types[512];
		int n = 0;
		f = fopen("/proc/self/mounts", "re");
		if (!f)
			return;
		char dev[512], dir[512], type[64], rest[1024];
		while (n < 512 && fscanf(f, "%511s %511s %63s %1023[^\n]", dev, dir, type, rest) == 4) {
			unescape(dir);
			dirs[n] = strdup(dir);
			types[n] = strdup(type);
			n++;
		}
		fclose(f);
		int left = 0;
		for (int i = n - 1; i >= 0; i--) {
			if (!skip_fs(types[i], dirs[i]) && strcmp(dirs[i], "/") != 0) {
				if (umount2(dirs[i], 0) != 0) {
					mount(NULL, dirs[i], NULL, MS_REMOUNT | MS_RDONLY, NULL);
					left++;
				}
			}
			free(dirs[i]);
			free(types[i]);
		}
		if (!left)
			break;
		sync();
	}
	mount(NULL, "/", NULL, MS_REMOUNT | MS_RDONLY, NULL);
}

static void go_down(enum action act)
{
	const char *what = act == ACT_HALT ? "halt" : act == ACT_POWEROFF ? "poweroff"
		: act == ACT_REBOOT ? "reboot" : "single";
	enum state was = state;
	state = ST_SHUTDOWN;
	say("%s", act == ACT_SINGLE ? "going to single user" : "standing down");

	stop_ttys(SIGHUP);
	stop_ttys(SIGTERM);
	if (shell_pid > 0)
		kill(shell_pid, SIGHUP);

	if (was != ST_BOOT || rc_pid == 0) {
		pid_t p = run_script(rc_shutdown_path, what);
		if (p > 0 && !wait_for(p, shutdown_timeout)) {
			say("/etc/rc.shutdown took more than %d s; carrying on", shutdown_timeout);
			kill(-p, SIGKILL);
		}
	} else {
		kill(-rc_pid, SIGTERM);
	}

	kill(-1, SIGTERM);          /* everyone but us; in a namespace, only it */
	wait_for(0, 5);
	kill(-1, SIGKILL);
	wait_for(0, 2);
	for (int i = 0; i < nttys; i++)
		ttys[i].pid = 0;
	rc_pid = shell_pid = 0;

	if (act == ACT_SINGLE && pending == ACT_NONE) {
		start_single();
		return;
	}
	if (act == ACT_SINGLE)
		act = pending;

	wtmp_record(RUN_LVL, "~", "shutdown");
	sync();
	if (!test_mode)
		unmount_all();
	sync();
	say("%s", act == ACT_REBOOT ? "à bientôt" : "bonne nuit");
	int how = act == ACT_HALT ? RB_HALT_SYSTEM : act == ACT_POWEROFF ? RB_POWER_OFF
		: RB_AUTOBOOT;
	reboot(how);
	/* in a PID namespace reboot() ends us; on real hardware it does not
	 * return. If it somehow does, wait quietly: PID 1 must never exit. */
	say("reboot(2) failed: %s", strerror(errno));
	for (;;)
		pause();
}

/* --------------------------------------------------------- command line */

static int wants_single(int argc, char **argv)
{
	for (int i = 1; i < argc; i++)
		if (!strcmp(argv[i], "single") || !strcmp(argv[i], "S") ||
		    !strcmp(argv[i], "-s") || !strcmp(argv[i], "1") ||
		    !strcmp(argv[i], "fleurinit.single"))
			return 1;
	char buf[4096] = "";
	int fd = open("/proc/cmdline", O_RDONLY | O_CLOEXEC);
	if (fd >= 0) {
		ssize_t n = read(fd, buf, sizeof buf - 1);
		if (n > 0)
			buf[n] = '\0';
		close(fd);
	}
	for (char *w = strtok(buf, " \n"); w; w = strtok(NULL, " \n"))
		if (!strcmp(w, "single") || !strcmp(w, "fleurinit.single"))
			return 1;
	return 0;
}

static void settings(void)
{
	const char *v;
	if ((v = getenv("FLEURINIT_RC"))) rc_path = v;
	if ((v = getenv("FLEURINIT_RC_SHUTDOWN"))) rc_shutdown_path = v;
	if ((v = getenv("FLEURINIT_TTYS"))) ttys_path = v;
	if ((v = getenv("FLEURINIT_SHELL"))) shell_path = v;
	if ((v = getenv("FLEURINIT_SULOGIN"))) sulogin_path = v;
	if ((v = getenv("FLEURINIT_SHUTDOWN_TIMEOUT"))) shutdown_timeout = atoi(v);
	if (getenv("FLEURINIT_TEST")) test_mode = 1;
}

static void nothing(int sig)
{
	(void)sig;
}

int main(int argc, char **argv)
{
	settings();
	if (getpid() != 1) {
		/* never as an ordinary process: shutting down signals everyone */
		fprintf(stderr, "fleurinit %s: this is PID 1's work.\n"
			"To stop the machine use halt, poweroff or reboot.\n", VERSION);
		return 1;
	}
	if (!test_mode)
		console();
	umask(022);
	if (chdir("/") != 0)
		say("chdir /: %s", strerror(errno));
	setenv("PATH", "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", 1);
	if (!getenv("TERM"))
		setenv("TERM", "linux", 1);

	sigemptyset(&handled);
	int sigs[] = { SIGCHLD, SIGTERM, SIGINT, SIGUSR1, SIGUSR2, SIGHUP, SIGPWR, 0 };
	for (int i = 0; sigs[i]; i++)
		sigaddset(&handled, sigs[i]);
	sigprocmask(SIG_BLOCK, &handled, NULL);
	/* The kernel drops signals PID 1 has no handler for. Ours stay blocked
	 * and are collected with sigtimedwait; the handler only has to exist. */
	struct sigaction sa;
	memset(&sa, 0, sizeof sa);
	sa.sa_handler = nothing;
	for (int i = 0; sigs[i]; i++)
		sigaction(sigs[i], &sa, NULL);
	if (!test_mode)
		reboot(RB_DISABLE_CAD);   /* Ctrl-Alt-Del arrives as SIGINT */

	say("FleurInit %s — la beauté est une force", VERSION);
	if (!test_mode)
		wtmp_record(BOOT_TIME, "~", "reboot");
	read_ttys();

	if (wants_single(argc, argv)) {
		start_single();
	} else {
		rc_pid = run_script(rc_path, "autoboot");
	}

	for (;;) {
		siginfo_t si;
		struct timespec tick = { 1, 0 };
		int sig = sigtimedwait(&handled, &si, &tick);
		if (pending != ACT_NONE) {      /* asked for during the last wait */
			enum action a = pending;
			pending = ACT_NONE;
			go_down(a);
			continue;
		}
		switch (sig) {
		case SIGCHLD:
			break;
		case SIGUSR1:
			go_down(ACT_HALT);
			break;
		case SIGUSR2:
		case SIGPWR:
			go_down(ACT_POWEROFF);
			break;
		case SIGINT:
			go_down(ACT_REBOOT);
			break;
		case SIGTERM:
			if (state == ST_MULTI || state == ST_BOOT)
				go_down(ACT_SINGLE);
			break;
		case SIGHUP:
			say("rereading %s", ttys_path);
			read_ttys();
			break;
		default:
			break;
		}
		reap();
		if (state == ST_MULTI)
			start_ttys();
	}
}
