# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Lecture material, not software: slides and notes for "Skalierbare Systeme" at DHBW Karlsruhe, written in pandoc Markdown and compiled to PDF with LaTeX. The default branch is the year of the next run (`2027` since December 2026). The branch of a finished run (`2026`) is not changed anymore; all work lands on the default branch. `TODO.md` is the working plan: session table with dates and lecturers, the AI-engineering thread, cross references between sessions, conventions and open points. Read it before changing content. Sessions 1 to 4 have been held and are the pattern for new or reworked sessions: structure, density, diagrams, exercises. The tooling is shared with the Web Engineering lecture (github.com/DHBW-KA-Webengineering/Lecture_Webengineering), which is the pattern for tooling questions not covered here.

## Build

Requires PowerShell 7 (`pwsh`, the script uses `ForEach-Object -Parallel`), pandoc, TeX Live with lualatex and the metropolis beamer theme, and the `pandoc-plantuml` filter. CI uses the container `ghcr.io/lukaspanni/pandoc-builder` and installs the theme with tlmgr.

```powershell
./build.ps1 Material/Slides/01_Grundlagen_Systemdesign.md   # one file -> build/Slides/01_Grundlagen_Systemdesign.pdf
./build.ps1                                                 # everything, plus build/script.pdf and build.zip
```

- Files under `Material/Slides/` are built as beamer slides with `--slide-level 2`; everything else under `Material/` as a plain PDF. The output folder mirrors the parent folder name.
- The full run concatenates all slide files into `build/script.pdf` through a temporary `Material/Slides/99_Script.md`, which it deletes afterwards. Do not create a file with that name.
- The script fails hard if any PDF does not compile and prints the pandoc/LaTeX log for each failure.
- The CI container renders diagrams with PlantUML 1.2020.2 (the Ubuntu package), usually older than a local install. It rejects newer syntax (write `-[hidden]right-`, not `-right[hidden]-`) and draws the old default skin (yellow boxes, red lines), which is how the released PDFs look. A diagram that builds locally can still fail in CI.
- There is no lint or test. The CI workflow (`.github/workflows/create-release.yml`) builds on every push and is the compile check when the toolchain is not installed locally. On the default branch it also publishes `build.zip` as a GitHub release, which is where students download the PDFs.

## How a slide file works

- `#` is a section and produces a title slide (`section-titles: true`), `##` is one slide, `###` is a block heading inside a slide. Keep a slide at seven bullets or fewer; metropolis at 12pt overflows beyond that.
- Every session file starts with the same frontmatter (copy `template_Slides.md`). A time plan comment is not required (dropped in December 2026); a 4-VE session has 180 content minutes, session 7 has 90.
- HTML comments are the author-note channel (`<!-- TODO(Lu): ... -->`); pandoc drops them from the PDF. Put a blank line before a comment so it does not attach to the preceding list. Keep comments inside a slide: a comment before the first heading, or between a `#` heading and its first `##` slide, is built as an empty frame.
- Arrows are written as `\rightarrow{}`, as in the sibling lecture. Image paths are relative to the Markdown file (`rebase_relative_paths`), media lives in `Material/Slides/media/`. ```` ```plantuml ```` blocks are rendered by the filter.
- The `author` field names the one lecturer who holds the session; only session 7 names both.

## Content conventions

- Slide and note content is German with the English technical terms the field uses. README, `TODO.md`, comments and commit messages are English.
- One file per session, numbered `NN_Topic.md` in session order. Each content session ends with a summary and a pointer to the next session. An "AI Engineering" section is optional and goes in where it fits the topic.
- Exercises and worked examples are part of every content session, not an add-on. Two forms are established: short "Aufgabe" slides (5 minutes, alone then in pairs, as in sessions 2 and 4) and a large design task with the sequence Aufgabe, Ziel, Besprechung, "eine mögliche Lösung", "die Entscheidungen dahinter" (20 minutes, as in sessions 3 and 5). Budget them on top of the slides; plan slides at roughly 2 minutes each.
- A session carries a running example (a growing webshop in 1, Cal.com in 2 and 4, the Anmeldesystem in 3 and 5) and shows it in diagrams; a session without pictures is not finished. Prefer PlantUML blocks over images because they are versioned and rebuilt. Data charts, which PlantUML cannot draw, come from a script per session (`tools/charts_NN.py`, Python standard library plus `rsvg-convert`): it writes `media/NN_<name>.svg` and `.pdf`, both are committed, and the slide includes the PDF. Change a chart in the script, run it, then build and look at the slide.
- Framing of the whole lecture: the job market changes through AI, so juniors must do more than write code. Content is pitched at what juniors need in their first years; no session is a full course on its topic.
- Each topic has one owning session; other sessions reference it as "(Vertiefung in Vorlesung N)" or "(Bezug Vorlesung N)". When moving content, fix these references and the cross-reference list in `TODO.md`.
- The three module-handbook references on the "Literatur: Modulhandbuch" slide in session 1 are fixed; anything else is "weiterführende Literatur".
