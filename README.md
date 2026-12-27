# Skalierbare Systeme

Content (slides & notes) for the lecture "Skalierbare Systeme" @ DHBW Karlsruhe by Lukas Panni and Silas Schnurr. The default branch `2027` is the working state for the next run; branch `2026` holds the material as held in winter semester 2026.

To download pre-built PDFs, head over to [Releases](https://github.com/dhbw-ka-scalable-systems/lecture/releases).
The latest version can be downloaded [here](https://github.com/dhbw-ka-scalable-systems/lecture/releases/latest/download/build.zip).

Please report any issue with notes or slides as an issue.
For general questions use [Discussions](https://github.com/dhbw-ka-scalable-systems/lecture/discussions) instead.

## Structure

Each session is four lecture units of slides with a running example, diagrams and short exercises worked on during the session. The PDFs are the slides shown in class, including the exercise tasks and one possible solution each.

- `Material/Slides/NN_Topic.md`: one file per session, built to beamer slides
- `Material/Notes/`: notes, built to plain PDFs
- `tools/charts_NN.py`: generates the data charts of session NN into `Material/Slides/media/` (run by hand, output is committed)
- `TODO.md`: session plan, conventions and open points
- `template_Slides.md`, `template_Notes.md`: starting points for new files

## Building locally

Requires pandoc, a TeX Live with lualatex and the metropolis beamer theme, and the `pandoc-plantuml` filter. On CI the container `ghcr.io/lukaspanni/pandoc-builder` provides all of this.

```powershell
./build.ps1                                                # everything, plus build/script.pdf and build.zip
./build.ps1 Material/Slides/01_Grundlagen_Systemdesign.md  # a single file
```

Licensed under CC BY-SA 4.0, see `LICENSE`.
