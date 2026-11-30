# SPDX-License-Identifier: GPL-3.0-or-later
# FleurInit: PID 1, halt/poweroff/reboot, shutdown and rcorder.

CC      ?= cc
CFLAGS  ?= -O2 -pipe
CFLAGS  += -Wall -Wextra -std=gnu11
# PID 1 is linked statically when the toolchain can, so it never depends
# on a library that an upgrade is halfway through replacing.
STATIC  ?= $(shell printf 'int main(void){return 0;}' | $(CC) -x c - -static -o /dev/null 2>/dev/null && echo -static)
PREFIX  ?= /usr
LIBDIR  ?= $(PREFIX)/lib/fleurinit
DESTDIR ?=

all: fleurinit halt rcorder

fleurinit: fleurinit.c
	$(CC) $(CFLAGS) $(STATIC) -o $@ $<

halt: halt.c
	$(CC) $(CFLAGS) -o $@ $<

rcorder: rcorder.c
	$(CC) $(CFLAGS) -o $@ $<

install: all
	install -d $(DESTDIR)$(LIBDIR) $(DESTDIR)$(PREFIX)/bin
	install -m755 fleurinit halt rcorder shutdown $(DESTDIR)$(LIBDIR)/
	for t in poweroff reboot; do ln -sf halt $(DESTDIR)$(LIBDIR)/$$t; done
	ln -sf $(LIBDIR)/rcorder $(DESTDIR)$(PREFIX)/bin/rcorder

check: all
	python3 -m unittest discover -s tests -v

clean:
	rm -f fleurinit halt rcorder

.PHONY: all install check clean
