# Building the gallery

The password comes only from the `GALLERY_PW` environment variable. Everything with student
names or work lives outside the repo or in the git-ignored `_build/` folder. This repo is
sometimes public, so never commit student files, name lists, Codio ids or the password.

**Pull first.** Late finishers were added straight to the published files on 2026-11-29, so a
rebuild from an older `_build/` drops them.

## Input folder (`_build/`)
- `raw/`: from `fetch_g7.py`; `report.json` plus `<studentId>/main.py`.
- `site/`: `index.html`, `runner.js`, `coi-serviceworker.js` and `py/` copied from the repo root,
  plus an empty `code/`.

## Steps (from the repo root)
```bash
pip install cryptography
export CODIO_MCP_DIR=/path/to/codio-mcp           # its .env holds the Codio credentials
python3 tools/fetch_g7.py _build/raw _build/codio.json
python3 tools/build_g7.py _build/raw _build/site
python3 tools/relabel.py _build/site/projects.json _build/raw/report.json _build/prefs.json _build/overrides.json
read -rs GALLERY_PW; export GALLERY_PW
python3 tools/encrypt_g7.py _build/site _build/out lock.json
```
`codio.json` is `{"course": id, "assignments": {"mild": id, "medium": id, "spicy": id}}`.
`prefs.json` is `{"Full Name": {"pref": "Preferred"}}`; `overrides.json` is `{"Full Name": "Nickname"}`
(`{}` if none).

`build_g7.py` makes each card preview by **running the student's code** with no input for up to
5 seconds and keeping what it printed. Code that doesn't parse shows as "Coming soon".

`encrypt_g7.py` **deletes its output folder first**. Give it `_build/out`, then copy the result
over the repo root. Passing the current `lock.json` keeps the same salt, so saved passwords still
work. For a brand-new gallery, leave it off.
