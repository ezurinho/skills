# Tools

Small Python tools for the skills library. No extra packages are needed.

Keep the files in this folder together. `find_skill.py` and `check_skills.py`
both use `skill_meta.py` to read the front matter.

## Find a skill

`find_skill.py` looks for a word in the name, description, tags, author or
risk:

```bash
python tools/find_skill.py security
python tools/find_skill.py "code review" --limit 5
python tools/find_skill.py --risk critical --tag security
python tools/find_skill.py --author renat --limit 10
python tools/find_skill.py web --json
```

Every word in the search must match. Words are not case sensitive.

| Flag | What it does |
| --- | --- |
| `--risk RISK` | Only skills with this risk value. |
| `--tag TAG` | Only skills with this tag. |
| `--author NAME` | Only skills with this author. |
| `--limit N` | How many skills to show. Default is 20. Use 0 for all. |
| `--json` | Print JSON instead of text. |
| `--root DIR` | Search another folder. Default is the repo root. |

Text output shows the folder name, the risk and the first 160 characters of
the description. Results with the word in the name come first, then results
with the word in tags, then the rest.

You can use filters with no word. For example,
`python tools/find_skill.py --risk high --limit 10` lists high risk skills.

## Check the library

`check_skills.py` reads every `SKILL.md` and checks the front matter:

- Front matter starts and ends with `---`.
- `name` matches the folder name.
- `description` is there and fits on one line.
- `risk` is `low`, `medium`, `high` or `critical`.
- `date_added` is a real date like `2026-03-06`.
- `tags` and `tools` are lists.

Missing fields and empty lists are warnings. Bad values and broken front
matter are errors. The tool exits with code 1 when there are errors, and 0
when there are no errors.

```bash
python tools/check_skills.py
python tools/check_skills.py --show 20
python tools/check_skills.py --root path/to/skills
```

The summary shows counts for clean skills, files with errors, files with
warnings, and a count for each problem type. `--show N` prints the first N
issues (default 5). Use `--show 0` to hide them.

## Tests

```bash
python tools/test_tools.py
```

The tests build small temp folders with good and broken skills. They do not
touch the real library.

## Speed

Both tools read only `SKILL.md` files. They parse the simple front matter by
hand, with no YAML library. On 16,220 skills, `check_skills.py` runs in about
10 seconds.
