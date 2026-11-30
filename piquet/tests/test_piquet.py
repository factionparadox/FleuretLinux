#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""End-to-end tests: a real piquet daemon against real unit files,
relocated under a temporary PIQUET_ROOT. Run with: python3 -m unittest -v"""

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PIQUET = os.path.join(os.path.dirname(HERE), "piquet")
PY = sys.executable


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(textwrap.dedent(text).lstrip())
    os.chmod(path, mode)


class PiquetTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="piquet-")
        self.units = self.root + "/usr/lib/systemd/system"
        self.out = self.root + "/out"
        os.makedirs(self.out)
        os.makedirs(self.root + "/run/piquet")
        self.env = dict(os.environ, PIQUET_ROOT=self.root)
        self.daemon = None

    def tearDown(self):
        if self.daemon and self.daemon.poll() is None:
            self.daemon.send_signal(signal.SIGTERM)
            try:
                self.daemon.wait(15)
            except subprocess.TimeoutExpired:
                self.daemon.kill()
        shutil.rmtree(self.root, ignore_errors=True)

    # ---- helpers --------------------------------------------------------
    def unit(self, name, text):
        write(self.units + "/" + name, text)

    def pq(self, *args, check=True):
        r = subprocess.run([PY, PIQUET] + list(args), env=self.env,
                           capture_output=True, text=True, timeout=60)
        if check and r.returncode != 0:
            self.fail("piquet %s -> %d\n%s%s" % (" ".join(args), r.returncode,
                                                  r.stdout, r.stderr))
        return r

    def start_daemon(self):
        self.daemon = subprocess.Popen([PY, PIQUET, "daemon"], env=self.env)
        for _ in range(200):
            if os.path.exists(self.root + "/run/piquet/control.sock"):
                r = self.pq("status", check=False)
                if r.returncode == 0:
                    return
            time.sleep(0.05)
        self.fail("daemon did not come up")

    def state(self, name):
        import socket
        s = socket.socket(socket.AF_UNIX)
        s.connect(self.root + "/run/piquet/control.sock")
        s.sendall(json.dumps({"cmd": "status", "units": [name]}).encode() + b"\n")
        data = b""
        while not data.endswith(b"\n"):
            data += s.recv(65536)
        s.close()
        return json.loads(data)["units"][0]

    def wait_for(self, fn, timeout=10, msg="condition"):
        end = time.time() + timeout
        while time.time() < end:
            if fn():
                return
            time.sleep(0.05)
        self.fail("timed out waiting for " + msg)

    def script(self, name, body):
        path = self.root + "/bin/" + name
        write(path, "#!" + PY + "\n" + textwrap.dedent(body), 0o755)
        return path

    # ---- tests ----------------------------------------------------------
    def test_simple_start_stop(self):
        self.unit("sleeper.service", """
            [Unit]
            Description=Sleeps

            [Service]
            ExecStart=/bin/sleep 300
            """)
        self.start_daemon()
        self.pq("start", "sleeper")
        st = self.state("sleeper.service")
        self.assertEqual(st["state"], "active")
        pid = st["pid"]
        os.kill(pid, 0)
        self.pq("stop", "sleeper")
        self.assertEqual(self.state("sleeper.service")["state"], "inactive")
        self.wait_for(lambda: not os.path.exists("/proc/%d" % pid)
                      or open("/proc/%d/stat" % pid).read().split()[2] == "Z",
                      msg="sleeper to die")

    def test_boot_order_and_requires(self):
        log = self.out + "/order"
        for n, after in (("a", ""), ("b", "a.service"), ("c", "b.service")):
            self.unit(n + ".service", """
                [Unit]
                Description=%s
                After=%s
                Requires=%s

                [Service]
                Type=oneshot
                RemainAfterExit=yes
                ExecStart=/bin/sh -c 'echo %s >> %s'

                [Install]
                WantedBy=multi-user.target
                """ % (n, after, after, n, log))
        # only c is enabled; a and b are pulled in by Requires=
        self.pq("enable", "c")
        self.start_daemon()
        self.wait_for(lambda: os.path.exists(log) and
                      len(open(log).read().split()) == 3, msg="three units")
        self.assertEqual(open(log).read().split(), ["a", "b", "c"])
        self.assertEqual(self.state("c.service")["state"], "exited")

    def test_environment_and_specifiers(self):
        write(self.root + "/etc/default/greeting", 'GREETING="bonjour"\n# comment\n')
        out = self.out + "/env"
        self.unit("env.service", """
            [Service]
            Type=oneshot
            Environment=NAME=fleuret "QUOTED=with space"
            EnvironmentFile=%s
            EnvironmentFile=-/does/not/exist
            ExecStart=/bin/sh -c 'echo "$GREETING $NAME $QUOTED %%n %%p" > %s'
            """ % ("/etc/default/greeting", out))
        self.start_daemon()
        self.pq("start", "env")
        self.assertEqual(open(out).read().strip(),
                         "bonjour fleuret with space env.service env")

    def test_restart_on_failure(self):
        counter = self.out + "/count"
        self.unit("flaky.service", """
            [Service]
            ExecStart=/bin/sh -c 'echo x >> %s; n=$(wc -l < %s); [ $n -ge 3 ] && exec sleep 300; exit 1'
            Restart=on-failure
            RestartSec=0.2
            """ % (counter, counter))
        self.start_daemon()
        self.pq("start", "flaky")
        self.wait_for(lambda: os.path.exists(counter) and
                      len(open(counter).read().split()) >= 3, msg="3 tries")
        self.wait_for(lambda: self.state("flaky.service")["state"] == "active",
                      msg="flaky to settle")
        self.assertGreaterEqual(self.state("flaky.service")["restarts"], 2)

    def test_gives_up_restarting_too_quickly(self):
        self.unit("crash.service", """
            [Service]
            ExecStart=/bin/false
            Restart=always
            RestartSec=0.05
            """)
        self.start_daemon()
        self.pq("start", "crash", check=False)
        self.wait_for(lambda: self.state("crash.service")["result"] ==
                      "restarting too quickly", msg="give up")

    def test_notify(self):
        notifier = self.script("notifier", """
            import os, socket, time
            time.sleep(0.5)
            s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
            s.sendto(b"READY=1\\nSTATUS=en garde", os.environ["NOTIFY_SOCKET"])
            time.sleep(300)
            """)
        self.unit("notify.service", """
            [Service]
            Type=notify
            ExecStart=%s
            """ % notifier)
        self.start_daemon()
        t = time.time()
        self.pq("start", "notify")
        self.assertGreaterEqual(time.time() - t, 0.4)  # waited for READY=1
        st = self.state("notify.service")
        self.assertEqual(st["state"], "active")
        self.assertEqual(st["result"], "running")

    def test_forking_with_pidfile(self):
        pidfile = self.root + "/run/forker.pid"
        forker = self.script("forker", """
            import os, sys, time
            if os.fork():
                sys.exit(0)
            os.setsid()
            if os.fork():
                sys.exit(0)
            open(%r, "w").write(str(os.getpid()))
            time.sleep(300)
            """ % pidfile)
        self.unit("forker.service", """
            [Service]
            Type=forking
            PIDFile=/run/forker.pid
            ExecStart=%s
            """ % forker)
        self.start_daemon()
        self.pq("start", "forker")
        st = self.state("forker.service")
        self.assertEqual(st["state"], "active")
        pid = int(open(pidfile).read())
        self.assertEqual(st["pid"], pid)
        self.pq("stop", "forker")
        self.wait_for(lambda: not os.path.exists("/proc/%d" % pid), msg="daemon gone")

    def test_conditions_skip(self):
        out = self.out + "/ran"
        self.unit("cond.service", """
            [Unit]
            ConditionPathExists=/nope/never
            [Service]
            Type=oneshot
            ExecStart=/bin/touch %s
            """ % out)
        self.start_daemon()
        self.pq("start", "cond")
        self.assertFalse(os.path.exists(out))
        self.assertTrue(self.state("cond.service")["result"].startswith("condition"))

    def test_dropin_resets_list(self):
        out = self.out + "/dropin"
        self.unit("drop.service", """
            [Service]
            Type=oneshot
            ExecStart=/bin/sh -c 'echo original > %s'
            """ % out)
        write(self.root + "/etc/systemd/system/drop.service.d/override.conf", """
            [Service]
            ExecStart=
            ExecStart=/bin/sh -c 'echo override > %s'
            """ % out)
        self.start_daemon()
        self.pq("start", "drop")
        self.assertEqual(open(out).read().strip(), "override")

    def test_template_instance(self):
        self.unit("greet@.service", """
            [Service]
            Type=oneshot
            ExecStart=/bin/sh -c 'echo %%i > %s/%%i'
            """ % self.out)
        self.start_daemon()
        self.pq("start", "greet@lys.service")
        self.assertEqual(open(self.out + "/lys").read().strip(), "lys")

    def test_shutdown_reverse_order(self):
        log = self.out + "/stops"
        for n, after in (("first", ""), ("second", "first.service")):
            self.unit(n + ".service", """
                [Unit]
                After=%s
                [Service]
                ExecStart=/bin/sleep 300
                ExecStop=/bin/sh -c 'echo %s >> %s'
                [Install]
                WantedBy=multi-user.target
                """ % (after, n, log))
            self.pq("enable", n)
        self.start_daemon()
        self.wait_for(lambda: self.state("second.service")["state"] == "active",
                      msg="both up")
        self.daemon.send_signal(signal.SIGTERM)
        self.daemon.wait(20)
        self.assertEqual(open(log).read().split(), ["second", "first"])

    def test_masked_and_never(self):
        os.makedirs(self.root + "/etc/systemd/system", exist_ok=True)
        self.unit("masked.service", "[Service]\nExecStart=/bin/true\n")
        os.symlink("/dev/null", self.root + "/etc/systemd/system/masked.service")
        self.start_daemon()
        r = self.pq("start", "masked", check=False)
        self.assertNotEqual(r.returncode, 0)
        r = self.pq("start", "systemd-logind", check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_socket_accept_yes(self):
        """Like polkit-agent-helper: one instance per connection on stdio."""
        self.unit("echo.socket", """
            [Socket]
            ListenStream=/run/echo/echo.sock
            Accept=yes
            RemoveOnStop=yes
            [Install]
            WantedBy=sockets.target
            """)
        self.unit("echo@.service", """
            [Service]
            Type=oneshot
            ExecStart=/bin/sh -c 'read line; echo "salut $line %i"'
            StandardInput=socket
            StandardOutput=socket
            """)
        self.pq("enable", "echo.socket")
        self.start_daemon()
        import socket
        for n in (1, 2):
            c = socket.socket(socket.AF_UNIX)
            c.settimeout(10)
            c.connect(self.root + "/run/echo/echo.sock")
            c.sendall(b"lys\n")
            data = b""
            while True:
                chunk = c.recv(100)
                if not chunk:
                    break
                data += chunk
            c.close()
            self.assertEqual(data.decode().strip(), "salut lys %d" % n)

    def test_socket_accept_no(self):
        """The service inherits fd 3 with LISTEN_FDS/LISTEN_PID set."""
        server = self.script("server", """
            import os, socket
            assert os.environ["LISTEN_FDS"] == "1", os.environ
            assert int(os.environ["LISTEN_PID"]) == os.getpid()
            s = socket.socket(fileno=3)
            while True:
                c, _ = s.accept()
                c.sendall(b"en garde " + os.environ["LISTEN_FDNAMES"].encode())
                c.close()
            """)
        self.unit("guard.socket", """
            [Socket]
            ListenStream=/run/guard.sock
            """)
        self.unit("guard.service", """
            [Service]
            ExecStart=%s
            """ % server)
        self.start_daemon()
        self.pq("start", "guard.socket")
        self.assertEqual(self.state("guard.socket")["state"], "listening")
        import socket
        c = socket.socket(socket.AF_UNIX)
        c.settimeout(10)
        c.connect(self.root + "/run/guard.sock")
        self.assertEqual(c.recv(100), b"en garde guard")
        c.close()
        self.wait_for(lambda: self.state("guard.service")["state"] == "active",
                      msg="guard activated")

    def test_verify(self):
        self.unit("odd.service", """
            [Service]
            ExecStart=/bin/true
            ProtectSystem=strict
            Frobnicate=yes
            """)
        r = self.pq("verify", "odd", check=False)
        self.assertIn("Frobnicate", r.stdout)
        self.assertNotIn("ProtectSystem", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
