"""Scheduled script pulls that keep repeated reads out of the model (stdlib only).

Usage: python3 scheduled-pull.py archive OWNER/REPO OUTDIR [--api URL | --from-json FILE]
       python3 scheduled-pull.py gate STATE_DIR URL_OR_FILE...      (writes STATE_DIR/queue.json)
       python3 scheduled-pull.py gate-done STATE_DIR URL_OR_FILE...
       python3 scheduled-pull.py digest STATE_DIR FEED_URL_OR_FILE  (writes STATE_DIR/digest-queue.md)
       python3 scheduled-pull.py --self-test
archive: one grep-able markdown file of issues (public GitHub-style API); the agent greps it, never calls the API.
gate:    hash each page body; queue only changed pages, with a unified diff the agent reads instead of the page.
digest:  one line per NEW feed item; an empty queue means the agent reads nothing.
"""
import difflib, hashlib, json, os, re, sys, tempfile, urllib.request
import xml.etree.ElementTree as ET

BODY_MAX = 600  # shortcut: truncates issue bodies, raise it if your questions need full text


def fetch(src):
    if os.path.exists(src):
        return open(src, encoding="utf-8").read()
    req = urllib.request.Request(src, headers={"User-Agent": "scheduled-pull/1"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def norm(t):
    return "\n".join(l.rstrip() for l in t.replace("\r\n", "\n").split("\n")).strip() + "\n"


def render_issues(issues):
    out = []
    for i in sorted(issues, key=lambda i: i["number"]):
        labels = ",".join(l["name"] for l in i.get("labels", []))
        body = re.sub(r"\s+", " ", i.get("body") or "")[:BODY_MAX]
        out.append(f"## #{i['number']} {i['title']}\nstate: {i['state']} | labels: {labels} | updated: {i['updated_at']}\n{body}\n")
    return "\n".join(out)


def archive(repo, outdir, api="https://api.github.com", from_json=None):
    issues, page = [], 1
    if from_json:
        issues = json.load(open(from_json))
    else:  # shortcut: no auth, 60 req/h; stops at 10 pages, add a token and a page cap you choose
        while page <= 10:
            batch = json.loads(fetch(f"{api}/repos/{repo}/issues?state=all&per_page=100&page={page}"))
            issues += [i for i in batch if "pull_request" not in i]
            if len(batch) < 100:
                break
            page += 1
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, repo.replace("/", "_") + ".md")
    open(path, "w", encoding="utf-8").write(render_issues(issues))
    return path, len(issues)


def gate(state_dir, srcs):
    os.makedirs(os.path.join(state_dir, "snap"), exist_ok=True)
    sp = os.path.join(state_dir, "state.json")
    state = json.load(open(sp)) if os.path.exists(sp) else {}
    queue = []
    for s in srcs:
        text = norm(fetch(s))
        h = hashlib.sha256(text.encode()).hexdigest()[:12]
        key = hashlib.sha256(s.encode()).hexdigest()[:12]
        snap = os.path.join(state_dir, "snap", key + ".txt")
        old = state.get(s)
        if old and old["hash"] == h:
            continue
        before = open(snap, encoding="utf-8").read() if os.path.exists(snap) else ""
        diff = "".join(difflib.unified_diff(before.splitlines(True), text.splitlines(True), "before", "after"))
        dpath = os.path.join(state_dir, "snap", f"{key}-{h}.diff")
        open(dpath, "w", encoding="utf-8").write(diff)
        queue.append({"src": s, "new": h, "old": old["hash"] if old else None, "diff": dpath,
                      "diff_bytes": len(diff), "page_bytes": len(text), "pending_text": text})
    json.dump(queue, open(os.path.join(state_dir, "queue.json"), "w"), indent=1)
    return queue


def gate_done(state_dir, srcs):  # call after the agent has handled the diff, so state advances only then
    sp = os.path.join(state_dir, "state.json")
    state = json.load(open(sp)) if os.path.exists(sp) else {}
    qp = os.path.join(state_dir, "queue.json")
    queue = json.load(open(qp))
    for e in [e for e in queue if e["src"] in srcs]:
        key = hashlib.sha256(e["src"].encode()).hexdigest()[:12]
        open(os.path.join(state_dir, "snap", key + ".txt"), "w", encoding="utf-8").write(e["pending_text"])
        state[e["src"]] = {"hash": e["new"]}
    json.dump(state, open(sp, "w"))
    json.dump([e for e in queue if e["src"] not in srcs], open(qp, "w"), indent=1)


def items(xml):
    root = ET.fromstring(xml)
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("item", "entry"):
            def g(*names):  # first child by tag; never truth-test an Element (childless ones are falsy)
                return next((c for n in names for c in el if c.tag.split("}")[-1] == n), None)
            link, ident, t, d = g("link"), g("guid", "id"), g("title"), g("summary", "description", "content")
            url = (link.get("href") or link.text or "") if link is not None else ""
            yield ((ident.text if ident is not None else None) or url), (t.text or "").strip() if t is not None else "", url, \
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (d.text or "") if d is not None else ""))[:160].strip()


def digest(state_dir, feed):
    os.makedirs(state_dir, exist_ok=True)
    sp = os.path.join(state_dir, "seen.json")
    seen = set(json.load(open(sp))) if os.path.exists(sp) else set()
    new = [i for i in items(fetch(feed)) if i[0] not in seen]
    qp = os.path.join(state_dir, "digest-queue.md")
    open(qp, "w", encoding="utf-8").write("".join(f"- {t} <{u}> {d}\n" for _, t, u, d in new))
    json.dump(sorted(seen | {i[0] for i in new}), open(sp, "w"))
    return qp, len(new)


def self_test():
    d = tempfile.mkdtemp()
    iss = [{"number": 2, "title": "B", "state": "closed", "labels": [{"name": "bug"}], "updated_at": "2026-01-02", "body": "x" * 900},
           {"number": 1, "title": "A", "state": "open", "labels": [], "updated_at": "2026-01-01", "body": None}]
    jp = os.path.join(d, "i.json"); json.dump(iss, open(jp, "w"))
    p, n = archive("o/r", d, from_json=jp)
    t = open(p).read()
    assert n == 2 and t.index("#1 A") < t.index("#2 B") and "x" * 601 not in t
    page = os.path.join(d, "p.txt"); open(page, "w").write("a\nb\n")
    sd = os.path.join(d, "st")
    assert len(gate(sd, [page])) == 1
    gate_done(sd, [page])
    assert gate(sd, [page]) == []                    # unchanged: nothing for the agent
    open(page, "w").write("a\r\nb   \nc\n")          # CRLF and trailing space only change... plus one new line
    q = gate(sd, [page])
    assert len(q) == 1 and "+c" in open(q[0]["diff"]).read() and q[0]["diff_bytes"] < 200
    feed = os.path.join(d, "f.xml")
    open(feed, "w").write('<rss><channel><item><guid>1</guid><title>One</title><link>http://x/1</link><description>&lt;p&gt;hi&lt;/p&gt;</description></item></channel></rss>')
    assert digest(sd, feed)[1] == 1 and digest(sd, feed)[1] == 0
    assert open(os.path.join(sd, "digest-queue.md")).read() == ""   # empty queue, zero tokens
    open(feed, "w").write('<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>9</id><title>Nine</title><link href="http://x/9"/><summary>s</summary></entry></feed>')
    assert digest(sd, feed)[1] == 1 and "Nine <http://x/9> s" in open(os.path.join(sd, "digest-queue.md")).read()
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a[:1] == ["archive"] and len(a) >= 3:
        kw = {a[i][2:].replace("-", "_"): a[i + 1] for i in range(3, len(a) - 1, 2)}
        print("%s: %d issues" % archive(a[1], a[2], **kw))
    elif a[:1] == ["gate"] and len(a) >= 3:
        for e in gate(a[1], a[2:]):
            print(f"CHANGED {e['src']} diff={e['diff']} ({e['diff_bytes']}B vs page {e['page_bytes']}B)")
    elif a[:1] == ["gate-done"] and len(a) >= 3:
        gate_done(a[1], a[2:])
    elif a[:1] == ["digest"] and len(a) == 3:
        print("%s: %d new" % digest(a[1], a[2]))
    else:
        print(__doc__); sys.exit(2)
