# Decision log

Key decisions for this project, in the order they were made. Each entry records the options considered, the choice, and the reasoning, so a decision can be revisited if circumstances change.

**Development environment:** Windows, VS Code, uv, Python 3.13.

---

## 1. Project: soft sensor for a froth flotation plant
*2026-12-16*

**Options considered**
- Fault detection on the Tennessee Eastman Process (a simulated chemical plant benchmark)
- Soft sensor for an iron ore flotation plant (real plant data, March–September 2017)
- Gas identification with sensor drift monitoring (UCI Gas Sensor Array Drift dataset)

**Decision:** Flotation soft sensor: predict % silica in the concentrate from process measurements.

**Why**
- Real plant data, not a simulation.
- The data is messy (variables recorded at different rates, a column that can leak the target), so the data pipeline has real work to do.
- Lab results arrive at least an hour after the process measurements. This gives a realistic way to monitor the deployed model: compare each prediction with the lab value when it arrives.

**Trade-offs**
- Weaker for research comparison than the Tennessee Eastman benchmark, since there is no standard train/test split.
- The dataset is widely used on Kaggle. This project's contribution is the engineering around the model: pipeline, packaging, serving and monitoring.

**Data source:** The original Kaggle upload (`edumagalhaes/quality-prediction-in-a-mining-process`, version 1: one CSV file, 183.77 MB), released by the uploader under CC0 1.0 (public domain dedication). A re-upload on Mendeley Data shows CC BY-NC 3.0; this project uses the original. The data itself is not stored in this repository.

## 2. Environment and package management: uv
*2026-12-16*

**Options considered:** pip + venv; uv; conda (Miniforge/Anaconda)

**Decision:** uv

**Why:** It records the exact version of every dependency in a lock file (`uv.lock`), so the same environment can be rebuilt for testing, packaging and Docker. It also installs and manages the Python version itself.

**Trade-off:** Newer than pip and conda; most tutorials use pip commands.

## 3. Python version: 3.13
*2026-12-16*

**Options considered:** 3.12, 3.13, 3.14, 3.15

**Checked on 2026-12-16:** whether 39 libraries commonly used for data processing, modelling, experiment tracking, serving, monitoring and testing have prebuilt packages for each version, on Windows and on Linux (for Docker).
- 3.12, 3.13, 3.14: all 39 available.
- 3.15: 36 of 39 (TensorFlow, CatBoost and ONNX Runtime missing).

**Decision:** 3.13

**Why:** The same library support as 3.12 and 3.14, with a year more real-world use than 3.14.

**Trade-off:** 3.13 now receives security fixes only, with no further bugfix releases. Support ends October 2029.

**Consequence:** Deployments set the Python version explicitly (for example, in the Docker image) rather than relying on a hosting platform's default.

## 4. Project layout: src package
*2026-12-16*

**Options considered:** flat application (`uv init --app`), src-layout package (`--package`), library (`--lib`)

**Decision:** src-layout package

**Why:** The code is installed as the package `softgauge`, so tests, the API server and the Docker image all import it the same way. This avoids code that only works when run from the project folder.

**Trade-off:** One extra folder level.

## 5. Name: softgauge
*2026-12-16*

**Why:** A soft sensor is a gauge made of software. The name describes the job rather than one target, so it still fits if the project later predicts other quality variables or uses data from other plants.

**Checked:** The name is free on PyPI. The WIPO Global Brand Database shows two earlier "SOFTGAUGE" marks in Nice class 9 (a US application that ended in 1995 and a Singapore registration that expired in 2005); neither is active. A translator check found no other meaning, and a Google search for "softgauge github" showed no project with this name on the first page.

## 6. Line endings: LF everywhere
*2026-12-16*

**Decision:** A `.gitattributes` rule (`* text=auto eol=lf`) stores and checks out text files with LF line endings on every machine.

**Why:** The project is developed on Windows but will run in Linux containers, where CRLF line endings can break scripts. A rule inside the repository applies the same way on every machine, regardless of local Git settings.

## 7. Commit messages: Conventional Commits
*2026-12-16*

**Decision:** Commit messages follow the Conventional Commits specification: `<type>[optional scope]: <description>`, for example `feat(pipeline): …` or `fix(api): …`.

**Why:** A consistent, structured history that is easy to scan, and that tools can read to generate changelogs.

## 8. Configuration: dataset definitions in a file, machine settings from the environment
*2026-12-17*

**Options considered:** constants in code; searching parent folders for the project; settings from the environment and a local `.env` file via pydantic-settings

**Decision**
- What the data is (Kaggle handle, pinned version, file name, SHA-256 checksum, licence) lives in `src/softgauge/datasets.toml`, shipped inside the package.
- Values that differ between machines (currently the data folder) are read with pydantic-settings from `SOFTGAUGE_`-prefixed environment variables, or from a local `.env` file that is not committed. `.env.example` documents them, and `--data-dir` overrides both.

**Why:** Configuration stays separate from code. The data folder must be an absolute path, so a command never depends on the folder it is run from, and a missing setting stops with an error instead of a guessed default.

**Trade-off:** One more dependency (pydantic-settings: 7 packages, about 9 MB installed). Commands run from a subfolder need `--data-dir` or the environment variable.

## 9. Dependencies grouped by where they are needed
*2026-12-17*

**Decision:** Packages the project needs at run time go in `dependencies`. Packages needed only for specific tasks go in dependency groups: kagglehub (dataset download) is in the `data` group, which is installed by default for development (`default-groups`) and left out of images that only serve predictions.

**Why:** Every dependency adds size, possible version conflicts and security exposure to deployed images. Before a dependency is added, its support for Python 3.13 on Windows and Linux, and the number and size of packages it brings, are checked.

**Trade-off:** Group membership has to be kept correct. A module that imports a group-only package (such as `softgauge.data`) can't run in an install without that group.