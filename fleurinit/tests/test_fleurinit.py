#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""FleurInit, rcorder and rc.subr, tested for real.

FleurInit runs as PID 1 of a fresh PID namespace (unshare --pid), with
its own /proc, so its signals, reaping and kill(-1) are the real thing
and can touch nothing outside. When it calls reboot(2) the kernel ends
the namespace: with SIGINT for halt and power off, SIGHUP for reboot.
Needs root. Run with: make check"""

import os
import shutil
import signal
import subprocess
import tempfile
import textwrap
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
REPO = os.path.dirname(SRC)
ROOT = os.geteuid() == 0 and shutil.which("unshare") is not None


def setUpModule():
    subprocess.run(["make", "-s", "-C", SRC], check=True)


def write(path, text, mode=0o755):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(textwrap.dedent(text).lstrip())
    os.chmod(path, mode)


@unittest.skipUnless(ROOT, "needs root and unshare")
class InitTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="fleurinit-")
        self.log = self.d + "/log"
        for tool in ("halt", "poweroff", "reboot"):
            os.symlink(SRC + "/halt", self.d + "/" + tool)
        write(self.d + "/getty", """
            #!/bin/sh
            echo "getty $1" >> %s
            sleep ${GETTY_LIFE:-0.2}
            """ % self.log)
        write(self.d + "/ttys", """
            # name  command  type  status
            tty1  "%s/getty tty1"  linux  on
            tty2  "%s/getty tty2"  linux  off
            """ % (self.d, self.d), 0o644)
        write(self.d + "/rc.shutdown", """
            echo "rc.shutdown $1" >> %s
            """ % self.log)
        write(self.d + "/rc.final", """
            echo "rc.final $1, $(pgrep -x sleep | wc -l) stragglers" >> %s
            """ % self.log)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def rc(self, body):
        write(self.d + "/rc", "D=%s\nLOG=%s\necho \"rc $1\" >> $LOG\n" % (self.d, self.log)
              + textwrap.dedent(body))

    def boot(self, *args, stdin="", timeout=40, env=None):
        e = dict(os.environ, FLEURINIT_TEST="1", FLEURINIT_RC=self.d + "/rc",
                 FLEURINIT_RC_SHUTDOWN=self.d + "/rc.shutdown",
                 FLEURINIT_RC_FINAL=self.d + "/rc.final",
                 FLEURINIT_TTYS=self.d + "/ttys", FLEURINIT_SULOGIN="/nonexistent")
        e.update(env or {})
        t = time.time()
        r = subprocess.run(["unshare", "--pid", "--mount", "--fork", "--mount-proc",
                            "--kill-child", SRC + "/fleurinit"] + list(args),
                           env=e, input=stdin, capture_output=True, text=True, timeout=timeout)
        self.took = time.time() - t
        self.out = r.stdout + r.stderr
        try:
            with open(self.log) as f:
                self.lines = f.read().split("\n")[:-1]
        except OSError:
            self.lines = []
        return r.returncode

    def ended_by(self, code, sig):
        self.assertIn(code, (-sig, 128 + sig), "ended with %s\n%s\n%s" % (code, self.out, self.lines))

    # ------------------------------------------------------------------
    def test_boot_gettys_and_poweroff(self):
        self.rc("""
            (trap 'echo "daemon got TERM" >> $LOG; exit 0' TERM; while :; do sleep 0.1; done) &
            (sleep 1.5; $D/poweroff) &
            exit 0
            """)
        self.ended_by(self.boot(), signal.SIGINT)
        self.assertEqual(self.lines[0], "rc autoboot")
        self.assertIn("getty tty1", self.lines)            # started
        self.assertGreater(self.lines.count("getty tty1"), 1)   # and respawned
        self.assertNotIn("getty tty2", self.lines)         # off means off
        self.assertIn("rc.shutdown poweroff", self.lines)
        # everyone else is asked to leave after rc.shutdown has run
        self.assertGreater(self.lines.index("daemon got TERM"),
                           self.lines.index("rc.shutdown poweroff"))
        # rc.final runs last, when the daemons and gettys (all of which
        # sleep in these tests) are gone
        self.assertEqual(self.lines[-1], "rc.final poweroff, 0 stragglers")

    def test_reboot_and_halt(self):
        for tool, sig in (("reboot", signal.SIGHUP), ("halt", signal.SIGINT)):
            if os.path.exists(self.log):
                os.unlink(self.log)
            self.rc("(sleep 0.5; $D/%s) &\n" % tool)
            self.ended_by(self.boot(), sig)
            self.assertIn("rc.shutdown " + tool, self.lines)

    def test_respawn_too_fast_is_rested(self):
        self.rc("(sleep 4; $D/poweroff) &\n")
        self.boot(env={"GETTY_LIFE": "0"})
        # five quick deaths, then left alone: not hundreds of spawns
        self.assertEqual(self.lines.count("getty tty1"), 5)
        self.assertIn("respawning too fast", self.out)

    def test_sighup_rereads_ttys(self):
        self.rc("""
            (sleep 1; sed -i '/^tty2/s/off$/on/' $D/ttys
             kill -HUP 1; sleep 1.5; $D/poweroff) &
            """)
        self.boot(env={"GETTY_LIFE": "30"})
        self.assertEqual(self.lines.count("getty tty1"), 1)   # kept, not restarted
        self.assertIn("getty tty2", self.lines)

    def test_failed_rc_drops_to_single_user_then_boots(self):
        self.rc("""
            if [ ! -e $D/second ]; then : > $D/second; exit 1; fi
            (sleep 0.5; $D/poweroff) &
            """)
        code = self.boot(stdin="echo single-user shell >> %s\nexit\n" % self.log)
        self.ended_by(code, signal.SIGINT)
        self.assertEqual(self.lines[:3], ["rc autoboot", "single-user shell", "rc autoboot"])
        self.assertNotIn("getty tty1", self.lines[:2])     # no logins until rc succeeds

    def test_single_on_the_command_line(self):
        self.rc("(sleep 0.5; $D/poweroff) &\n")
        self.boot("single", stdin="echo single-user shell >> %s\nexit\n" % self.log)
        self.assertEqual(self.lines[:2], ["single-user shell", "rc autoboot"])

    def test_sigterm_goes_single_and_back(self):
        self.rc("""
            if [ ! -e $D/second ]; then
                : > $D/second
                (trap 'echo "daemon got TERM" >> $LOG; exit 0' TERM; while :; do sleep 0.1; done) &
                (sleep 0.8; kill -TERM 1) &
            else
                (sleep 0.5; $D/reboot) &
            fi
            """)
        code = self.boot(stdin="echo single-user shell >> %s\nexit\n" % self.log,
                         env={"GETTY_LIFE": "30"})
        self.ended_by(code, signal.SIGHUP)
        # going to single user leaves the file systems alone: no rc.final
        want = ["rc autoboot", "rc.shutdown single", "daemon got TERM", "single-user shell",
                "rc autoboot", "rc.shutdown reboot", "rc.final reboot, 0 stragglers"]
        got = [x for x in self.lines if not x.startswith("getty")]
        self.assertEqual(got, want)

    def test_hung_rc_shutdown_cannot_wedge_the_machine(self):
        write(self.d + "/rc.shutdown", "echo \"rc.shutdown $1\" >> %s\nsleep 300\n" % self.log)
        self.rc("(sleep 0.5; $D/poweroff) &\n")
        self.ended_by(self.boot(env={"FLEURINIT_SHUTDOWN_TIMEOUT": "2"}), signal.SIGINT)
        self.assertIn("took more than 2 s", self.out)
        self.assertLess(self.took, 20)

    def test_stubborn_process_is_killed(self):
        self.rc("(trap '' TERM; sleep 300) &\n(sleep 0.5; $D/poweroff) &\n")
        self.ended_by(self.boot(), signal.SIGINT)
        self.assertLess(self.took, 20)

    def test_orphans_are_reaped(self):
        # a double fork leaves a child for PID 1; it must not stay a zombie
        self.rc("""
            (sh -c 'sleep 0.3 & exit 0') 
            sleep 1
            grep -c '^State:.*Z' /proc/[0-9]*/status 2>/dev/null | grep -vc ':0$' >> $LOG
            (sleep 0.3; $D/poweroff) &
            """)
        self.boot()
        self.assertEqual(self.lines[1], "0", self.lines)

    def test_refuses_to_run_outside_pid_1(self):
        r = subprocess.run([SRC + "/fleurinit"], env=dict(os.environ, FLEURINIT_TEST="1"),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("PID 1", r.stderr)

    def test_halt_will_not_signal_another_init(self):
        r = subprocess.run([self.d + "/reboot"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not FleurInit", r.stderr)


class ShutdownTest(unittest.TestCase):
    """shutdown only parses and waits; the stopping is poweroff's job."""

    def run_(self, *args):
        return subprocess.run(["sh", SRC + "/shutdown"] + list(args), capture_output=True, text=True)

    def test_bad_arguments(self):
        for args in (["-x"], ["tomorrow"], ["+soon"], ["25:99"]):
            self.assertEqual(self.run_(*args).returncode, 2, args)


class RcorderTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="rcorder-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def script(self, name, header):
        write(self.d + "/" + name, "#!/bin/sh\n" + "".join("# %s\n" % h for h in header))
        return self.d + "/" + name

    def order(self, *args):
        files = sorted(os.path.join(self.d, f) for f in os.listdir(self.d))
        r = subprocess.run([SRC + "/rcorder"] + list(args) + files, capture_output=True,
                           text=True, timeout=10)
        self.err = r.stderr
        return [os.path.basename(x) for x in r.stdout.split()]

    def test_require_before_and_alphabetical_ties(self):
        self.script("zebra", ["PROVIDE: zebra"])
        self.script("apple", ["PROVIDE: apple", "REQUIRE: zebra"])
        self.script("mango", ["PROVIDE: mango"])
        self.script("early", ["PROVIDE: early", "BEFORE: zebra"])
        self.assertEqual(self.order(), ["early", "zebra", "apple", "mango"])

    def test_keywords(self):
        self.script("a", ["PROVIDE: a", "KEYWORD: shutdown"])
        self.script("b", ["PROVIDE: b", "REQUIRE: a", "KEYWORD: nostart"])
        self.script("c", ["PROVIDE: c", "REQUIRE: b", "KEYWORD: shutdown"])
        self.assertEqual(self.order("-s", "nostart"), ["a", "c"])
        self.assertEqual(self.order("-k", "shutdown"), ["a", "c"])

    def test_missing_provider_and_cycle_do_not_stop_the_boot(self):
        self.script("a", ["PROVIDE: a", "REQUIRE: b ghost"])
        self.script("b", ["PROVIDE: b", "REQUIRE: a"])
        self.assertEqual(sorted(self.order()), ["a", "b"])
        self.assertIn("ghost", self.err)
        self.assertIn("circular", self.err)

    def test_fleuret_boot_order(self):
        shutil.rmtree(self.d)
        shutil.copytree(REPO + "/rc/rc.d", self.d)
        shutil.copy(REPO + "/live/rc.d-live", self.d + "/live")
        o = self.order()
        self.assertEqual(self.err, "")
        for first, then in (("kernfs", "udev"), ("udev", "fsck"), ("fsck", "root"),
                            ("root", "mountlocal"), ("mountlocal", "FILESYSTEMS"),
                            ("FILESYSTEMS", "hostname"), ("sysusers", "tmpfiles"),
                            ("cleartmp", "tmpfiles"), ("tmpfiles", "BASE"),
                            ("BASE", "dbus"), ("dbus", "elogind"),
                            ("elogind", "piquet"), ("live", "DAEMON"), ("piquet", "LOGIN"),
                            ("console", "LOGIN")):
            self.assertLess(o.index(first), o.index(then), "%s before %s: %s" % (first, then, o))
        self.assertNotIn("live", self.order("-s", "live"))
        down = self.order("-k", "shutdown")[::-1]
        self.assertLess(down.index("piquet"), down.index("dbus"))
        self.assertEqual(down[-1], "udev")


class RcSubrTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="rcsubr-")
        os.makedirs(self.d + "/etc/defaults")
        write(self.d + "/etc/defaults/rc.conf", 'garde_enable="NO"\n', 0o644)
        write(self.d + "/etc/rc.conf", "", 0o644)
        write(self.d + "/garded", """
            #!/bin/sh
            sleep 300 >/dev/null 2>&1 &
            echo $! > %s/garde.pid
            """ % self.d)
        write(self.d + "/garde", """
            #!/bin/sh
            # PROVIDE: garde
            . %s/rc/rc.subr
            name=garde
            rcvar=garde_enable
            command=%s/garded
            pidfile=%s/garde.pid
            load_rc_config $name
            run_rc_command "$1"
            """ % (REPO, self.d, self.d))
        self.env = dict(os.environ, RC_ETC=self.d + "/etc")

    def tearDown(self):
        self.run_("onestop")
        shutil.rmtree(self.d, ignore_errors=True)

    def run_(self, *args, script="garde"):
        return subprocess.run([self.d + "/" + script] + list(args), env=self.env,
                              capture_output=True, text=True, timeout=30)

    def sysrc(self, *args):
        return subprocess.run(["sh", REPO + "/rc/sysrc", "-f", self.d + "/etc/rc.conf"] + list(args),
                              env=self.env, capture_output=True, text=True)

    def test_disabled_then_enabled(self):
        r = self.run_("start")
        self.assertIn('garde_enable="YES"', r.stderr)
        self.assertFalse(os.path.exists(self.d + "/garde.pid"))
        self.assertNotEqual(self.run_("status").returncode, 0)
        self.assertEqual(self.run_("faststart").stderr, "")      # silent at boot

        self.assertEqual(self.sysrc("garde_enable=YES").stdout.strip(), "garde_enable: NO -> YES")
        self.assertEqual(self.run_("enabled").returncode, 0)
        self.assertEqual(self.run_("start").returncode, 0)
        pid = int(open(self.d + "/garde.pid").read())
        os.kill(pid, 0)
        self.assertIn(str(pid), self.run_("status").stdout)
        self.assertIn("already running", self.run_("start").stdout)
        self.assertEqual(self.run_("stop").returncode, 0)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        self.assertEqual(self.run_("rcvar").stdout.strip(), "garde_enable=YES")

    def test_onestart_ignores_rcvar(self):
        self.assertEqual(self.run_("onestart").returncode, 0)
        self.assertTrue(os.path.exists(self.d + "/garde.pid"))

    def test_sysrc_quotes_and_removes(self):
        self.sysrc('hostname=le salon "bleu"')
        r = subprocess.run(["sh", "-c", '. %s/etc/rc.conf; printf %%s "$hostname"' % self.d],
                           capture_output=True, text=True)
        self.assertEqual(r.stdout, 'le salon "bleu"')
        self.sysrc("hostname=trianon")
        self.assertEqual(open(self.d + "/etc/rc.conf").read().count("hostname="), 1)
        self.sysrc("-x", "hostname")
        self.assertNotIn("hostname", open(self.d + "/etc/rc.conf").read())


if __name__ == "__main__":
    unittest.main(verbosity=2)
