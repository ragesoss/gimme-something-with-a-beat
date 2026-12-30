# Session startup

At the start of each Codex session in this repository, sync the sibling
`../protonk` collection once before other work. Resolve the path from this
repository's root. The user has requested this as a standing task.

- For each checkout with a GitHub `Protonk/*` origin, update its clean
  checked-out branch from its matching origin upstream with
  `git pull --ff-only`. Leave unrelated directories and remotes alone.
- List public repos with `gh api --paginate 'users/Protonk/repos?sort=created&per_page=100'`.
  Clone missing repos created on or after 2026-12-27T22:51:14Z (the creation
  of `redsky`, already in the collection) using their default branches.
  This fixed cutoff excludes older projects outside the collection and
  lets later sessions retry missed clones.
- Preserve local work. Skip dirty, detached, divergent or untracked branches
  and occupied clone destinations. Never reset, stash, force or push.
- Verify branch status against upstream. Briefly report updates, new clones
  and any skips or errors, then continue with the session's requested work.

## Music projects

The maths here serves three sibling projects. When assessing research,
connect each promising idea to a musical question and a way to test it.

- **Ugly Duckling String Band** (`../dobro-transcription`) transcribes
  playing and accompanies a player. Distinguish what can be heard in time
  to respond from what can be recovered later from stored audio.
- **Mode Collapse** (`../ambient-synth`) generates and performs music.
  Its seeded performances and controlled edits let us change one musical
  decision and trace the consequences for the rest of the band.
- **Stray Signals** (`../stray-signals`) makes generative art playable.
  Look for beautiful visual demonstrations of mathematical ideas. Describe
  which audio signal would drive the maths, what the viewer could follow
  by eye and what would keep moving during a rest.

The [30 December review](research/protonk-2026-12-30.md) records the
Protonk revisions examined, the Freeboard comparison and three musical tests.
