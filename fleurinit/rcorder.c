/* SPDX-License-Identifier: GPL-3.0-or-later
 *
 * rcorder — print rc.d scripts in dependency order, after FreeBSD's.
 *
 *   rcorder [-k keyword]... [-s keyword]... file...
 *
 * Each script declares, in comment lines near its top:
 *   # PROVIDE: name ...      what it brings up
 *   # REQUIRE: name ...      what must be up first
 *   # BEFORE:  name ...      what it must come before
 *   # KEYWORD: word ...      for -k (keep only) and -s (skip) filtering
 *
 * Requirements nobody provides are reported and ignored; cycles are
 * reported and broken, so a mistake in one script never stops the boot.
 * Among scripts that are free to go, the order is alphabetical, so the
 * result is the same every time.
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAXF 1024
#define MAXW 64

struct script {
	char *path;
	char *provide[MAXW]; int np;
	char *require[MAXW]; int nr;
	char *before[MAXW]; int nb;
	char *keyword[MAXW]; int nk;
	int done, onstack, keep;
};

static struct script s[MAXF];
static int n;
static char *keep_kw[MAXW], *skip_kw[MAXW];
static int nkeep, nskip;

static void words(char *line, char **out, int *count)
{
	for (char *w = strtok(line, " \t\r\n"); w && *count < MAXW; w = strtok(NULL, " \t\r\n"))
		out[(*count)++] = strdup(w);
}

static void parse(struct script *sc)
{
	FILE *f = fopen(sc->path, "re");
	char line[1024];
	if (!f) {
		fprintf(stderr, "rcorder: %s: cannot read\n", sc->path);
		return;
	}
	while (fgets(line, sizeof line, f)) {
		char *p = line;
		if (*p != '#')
			continue;
		p++;
		while (*p == ' ' || *p == '\t')
			p++;
		if (!strncmp(p, "PROVIDE:", 8))
			words(p + 8, sc->provide, &sc->np);
		else if (!strncmp(p, "REQUIRE:", 8))
			words(p + 8, sc->require, &sc->nr);
		else if (!strncmp(p, "BEFORE:", 7))
			words(p + 7, sc->before, &sc->nb);
		else if (!strncmp(p, "KEYWORD:", 8))
			words(p + 8, sc->keyword, &sc->nk);
	}
	fclose(f);
	if (sc->np == 0) {    /* a script that provides nothing provides its name */
		const char *b = strrchr(sc->path, '/');
		sc->provide[sc->np++] = strdup(b ? b + 1 : sc->path);
	}
}

static int has_kw(struct script *sc, const char *kw)
{
	for (int i = 0; i < sc->nk; i++)
		if (!strcmp(sc->keyword[i], kw))
			return 1;
	return 0;
}

static int provides(struct script *sc, const char *name)
{
	for (int i = 0; i < sc->np; i++)
		if (!strcmp(sc->provide[i], name))
			return 1;
	return 0;
}

/* does a come before b because of BEFORE? */
static int before(struct script *a, struct script *b)
{
	for (int i = 0; i < a->nb; i++)
		if (provides(b, a->before[i]))
			return 1;
	return 0;
}

static void visit(int i);

static void visit_requirements(int i)
{
	struct script *sc = &s[i];
	for (int r = 0; r < sc->nr; r++) {
		int found = 0;
		for (int j = 0; j < n; j++) {
			if (j != i && provides(&s[j], sc->require[r])) {
				found = 1;
				visit(j);
			}
		}
		if (!found)
			fprintf(stderr, "rcorder: requirement '%s' in %s has no providers\n",
				sc->require[r], sc->path);
	}
	for (int j = 0; j < n; j++)
		if (j != i && before(&s[j], sc))
			visit(j);
}

static void visit(int i)
{
	struct script *sc = &s[i];
	if (sc->done)
		return;
	if (sc->onstack) {
		fprintf(stderr, "rcorder: circular dependency at %s, breaking it\n", sc->path);
		return;
	}
	sc->onstack = 1;
	visit_requirements(i);
	sc->onstack = 0;
	if (!sc->done) {
		sc->done = 1;
		if (sc->keep)
			printf("%s\n", sc->path);
	}
}

static int by_path(const void *a, const void *b)
{
	return strcmp(((const struct script *)a)->path, ((const struct script *)b)->path);
}

int main(int argc, char **argv)
{
	int opt;
	while ((opt = getopt(argc, argv, "k:s:")) != -1) {
		if (opt == 'k' && nkeep < MAXW)
			keep_kw[nkeep++] = optarg;
		else if (opt == 's' && nskip < MAXW)
			skip_kw[nskip++] = optarg;
		else {
			fprintf(stderr, "usage: rcorder [-k keyword] [-s keyword] file ...\n");
			return 2;
		}
	}
	for (int i = optind; i < argc && n < MAXF; i++) {
		if (access(argv[i], R_OK) != 0)
			continue;
		memset(&s[n], 0, sizeof s[n]);
		s[n].path = argv[i];
		n++;
	}
	qsort(s, n, sizeof s[0], by_path);
	for (int i = 0; i < n; i++) {
		parse(&s[i]);
		int keep = 1;
		if (nkeep) {
			keep = 0;
			for (int k = 0; k < nkeep; k++)
				if (has_kw(&s[i], keep_kw[k]))
					keep = 1;
		}
		for (int k = 0; k < nskip; k++)
			if (has_kw(&s[i], skip_kw[k]))
				keep = 0;
		s[i].keep = keep;
	}
	/* Ordering still follows the skipped scripts' dependencies, so a kept
	 * script never moves ahead of something it needs. */
	for (int i = 0; i < n; i++)
		visit(i);
	return 0;
}
