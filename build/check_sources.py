"""Opens every link in data/sources.json and reports failures. Changes nothing."""
import json, os, pathlib, sys, urllib.parse, urllib.request
S = json.loads((pathlib.Path(__file__).resolve().parents[1] / "data" / "sources.json").read_text(encoding="utf-8"))
bad, seen = [], {}
for key, v in S.items():
    url = urllib.parse.quote(v[0], safe=":/?=&%#()_.-")
    if url not in seen:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            with urllib.request.urlopen(req, timeout=40) as r: seen[url] = str(r.status)
        except Exception as e: seen[url] = str(getattr(e, "code", type(e).__name__))
    if seen[url] != "200": bad.append(f"| {key} | {seen[url]} | {v[0]} |")
report = f"## Source links: {len(S) - len(bad)} of {len(S)} opened\n\n" + ("A failure can be a block on automated requests. Open each one in a browser before changing anything.\n\n| Key | Result | Link |\n|---|---|---|\n" + "\n".join(bad) if bad else "All links opened.")
print(report)
if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(report + "\n")
sys.exit(1 if {"404", "410"} & set(seen.values()) else 0)  # blocks and timeouts are listed, not failed
