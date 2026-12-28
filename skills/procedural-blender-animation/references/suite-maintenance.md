# Maintaining this skill suite

Read this before adding or changing a lesson.

## Checks
- Documentation check via `terminal`: `python3 "<pilot_skill_dir>/scripts/validate_suite.py" --skills-root "<skills_dir>" --report "<new_report.json>"`. Resolve the paths from the current installation. It verifies files, required fields, local links, orphan documents and Python syntax; it does not validate a film.
- In the published repository, also run its test suite and wait for the result BEFORE pushing: it enforces rules the validator does not see (maximum size of a `SKILL.md`, English text without accented letters, rules that must stay written where agents look for them).
- The contract, manifest, vehicle and Blender audit tools state their own scope in their headers. `scripts/blender_recipe_check.py` re-checks the cited Blender recipes on the installed version without rendering; cite only API it names.
- After a push of the published suite, update the changelog and publish a tagged release: a changelog alone does not appear among the releases.

## Adding a craft skill
- Add its name to `NAMES` in `scripts/validate_suite.py`; give it a workbench reference and a handoff template (required for every specialist); add it to the table of `references/agent-contract.md` and to the "Craft skills" list of the pilot's `SKILL.md`.
- Write links to another skill as `<skill>/references/<file>.md`: a bare `references/...` link is resolved in the current skill and fails.
- Name every new reference, template or script in at least one Markdown file of the suite, otherwise nobody finds it and the validator reports an orphan.
- After an overhaul, have a fresh agent plan, read-only, three films unrelated to each other (character, mechanism, landscape) and fix the contradictions and biases it finds.

## Compare the suite with an outside repository
To find what is missing, what is already covered and what is worth taking. Compare first, without changing anything.
1. **Clone and read the real content**, not only the README: skill, references, scripts, attached archives, their review of their own defects.
2. **Read both versions of this suite**, the installed skills and the published repository: they can diverge. Comparing with one alone reports as missing something that already exists; say what is not published.
3. **Before writing "missing here"**, search for the notion in the whole suite, scripts included, in every language it is written in. Distinguish absent, advised without a tool, and tooled.
4. **Licence** of the repository and of each archive: without a licence, or with one incompatible with this suite's, take the idea and rewrite it; never copy the code.
5. **Run their tests, then their tools on one of your scenes**, read-only and without disturbing a running render. A refusal tells you about their assumptions. Confirm any reported defect with an independent measurement, and give the version of the scene measured.
6. **Check where model, rig and motion come from** (documentation, bone names, scene properties): the starting point often explains the priorities. Separate what is written from what is inferred.
7. **Record the result:** ideas ranked by what they change in the image, what is left aside and why, what is already covered, limits of the examination.

## Keep the suite agnostic
- **Stranger test, before each important release:** a fresh agent, without access to the README, the history or the projects, reads the whole suite and must guess which films were produced, quoting sentences, then plan three unrelated subjects. Rewrite by property whatever it guesses with certainty; it also lists the rules that contradict each other. Repeat with another agent after the correction, and stop when only general categories of the craft remain.
- Before publishing, run the validator with `--forbid "name1,name2"` (recent projects, brands, characters, private tools; texts and file names are checked), then **reread the added sentences**: a word search does not see a recipe that describes a film without naming it (the exact sequence of its states, a threshold measured on it, a look valid for its subject only). No project name is written in a script of the suite, not even as a forbidden pattern.
- Every lesson must be reusable in any project: no character, brand or project name, no personal path, no value tuned on one film, no detail specific to an operating system or to the agent tool in use.
- No personal preference: a sentence that states one person's taste, habits, reporting style or past remarks is dropped, or reworded as a general craft rule.
- A lesson is worded by **property** (translucent, viscous, thin and flexible, polished, articulated, granular), never by subject. Test: does the sentence still help for a character, an engine, a landscape and a piece of clothing? If not, go back to the cause.
- A subject can serve as an example in parentheses, provided at least two from different domains are given, and the lists of examples do not all return to the same domain from one file to the next.
- No file, title or prerequisite carries the name of a subject. File each lesson in the skill of the craft it concerns (modelling, lookdev, physics, directing, finishing, review); do not create a file per type of subject or per project.
- A number tuned on a project stays in that project; here, give the method to find it, or a starting point announced as such.
- Never present a generative image or video pass over rendered frames as a solution: this is a 3D suite. Image generation keeps its place for references, framing studies and textures.

## Keep the suite light
- The pilot's `SKILL.md` stays around 2,600 words and always under the size limit of the tests: working order, gates and links. All detail goes to `references/`.
- Before adding a rule, look for the one it replaces. A lesson repeated by hand several times becomes a tested script.
- Try every script on a subject unrelated to the project that gave birth to it, failures included. Try each case in a fresh folder: leftovers of an earlier trial give false failures and false successes. For a process stop, count the processes really remaining a few seconds later, launched directly and through a shell: a correct exit code does not prove that the children are dead.
