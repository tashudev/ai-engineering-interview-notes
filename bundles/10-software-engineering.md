# Software engineering

Start here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions.

## Start from zero: mental vocabulary
- **Git:** version control system. A commit is a snapshot and parent link. Branches are references to commits. A pull request proposes a reviewable merge; not the same thing as a git pull.
- **Test types:** a unit tests small logic, integration checks interacting components, and end-to-end (E2E) tests a full workflow. Regression tests guard against known bugs; neither counts nor coverage alone prove quality.
- **Container:** an isolated running instance of an image, commonly sharing the host kernel. Image layers package code and dependencies; persistent data must outlive the instance.
- **CI/CD:** Continuous Integration runs checks on changes. Continuous Delivery makes releases deployable; Continuous Deployment automatically releases eligible changes. Staged rollouts and observation reduce risk.
- **Shell:** interprets command syntax, starts programs with arguments, working directory and environment. PATH identifies executable search locations; exit status indicates success/failure.
**Learn in this order:** terminal -> Git -> debug/test -> containers -> safe release. Use a throwaway local repository and never commit secrets.

<!-- study-experiments:start -->

## Illustrated study experiments

### How can two developers change the same code?

A Git branch is a name pointing to a commit.

[Read the related chapter in the 2027 expanded notebook](../notebooks/10-software-engineering.pdf#page=6)

**Meaning:** A commit records a snapshot and parent(s); branches name commit tips. A merge combines histories and may need conflict resolution. Rebase rewrites feature commits onto a new base; avoid rewriting a shared branch blindly.

**Interview question:** what happens in a merge conflict?

**Practice answer:** Git cannot automatically reconcile overlapping changes. I inspect both edits, keep the intended behavior, test the combined result and commit the resolution. I avoid force-pushing shared work without agreement.

**Try it:** Create a local practice branch, modify a text line on both branches, then merge and resolve. Use git status, git diff and git log --graph to explain the state.

**Deep dive:**
- [Pro Git branching](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell) — commit graphs.
- [Pro Git merging](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging) — conflict resolution.

### A bug fix is not finished at green output

An API calculates 10% discount; rounding is wrong.

[Read the related chapter in the 2027 expanded notebook](../notebooks/10-software-engineering.pdf#page=19)

**Meaning:** A regression is a previously working behavior that breaks. Reproduce with a minimal input, specify the rule, write a failing test, fix the cause and rerun related tests. Monetary arithmetic needs explicit precision and rounding rules.

**Interview question:** how do you debug reliably?

**Practice answer:** I reproduce a failing case and narrow the cause using evidence. I write a regression test, change the smallest responsible logic, and check nearby edge cases. A unit test isolates logic, integration tests boundaries, and E2E tests the user flow.

**Try it:** Try 0 discount, 100% discount and fractional cents. Decide whether the business rounds each line or the final total before choosing expected results.

**Deep dive:**
- [Python decimal](https://docs.python.org/3/library/decimal.html) — exact decimal arithmetic.
- [Python unittest](https://docs.python.org/3/library/unittest.html) — regression cases.

### It works on my machine. Why not yours?

Package runtime and dependencies in a container image.

[Read the related chapter in the 2027 expanded notebook](../notebooks/10-software-engineering.pdf#page=37)

**Meaning:** An image packages executable code, libraries and metadata. A container runs the image with isolated processes/filesystem views, sharing the host kernel in common setups. Configuration and data often live outside the image.

**Interview question:** image vs container?

**Practice answer:** An image is a reproducible build artifact; a container is a running instance. I pin dependencies, keep secrets out of images, and use volumes or external storage for persistent data. I test the same artifact across environments.

**Try it:** Change one source file: a Docker build may reuse dependency layers if the Dockerfile and inputs allow. Never assume cache correctness without pinned inputs.

**Deep dive:**
- [Docker overview](https://docs.docker.com/get-started/docker-overview/) — images and containers.
- [Docker volumes](https://docs.docker.com/engine/storage/volumes/) — persistent data.

### A passed test is not a safe deployment

Release a service without forgetting rollback.

[Read the related chapter in the 2027 expanded notebook](../notebooks/10-software-engineering.pdf#page=29)

**Meaning:** Continuous integration (CI) runs checks on changes. Continuous delivery/deployment automates release steps after gates. A staged rollout and production monitoring can limit blast radius; tests cannot prove every real-world case.

**Interview question:** explain CI/CD in practical terms

**Practice answer:** I use CI to run lint, unit and integration checks and build a versioned artifact. I promote only after appropriate review, monitor latency and errors during rollout, and keep a rollback/recovery plan.

**Try it:** If a schema migration is irreversible, rolling back app code may not be enough. Design compatible migrations and rehearse recovery before deploying.

**Deep dive:**
- [GitHub Actions](https://docs.github.com/en/actions) — CI workflows.
- [Google SRE release engineering](https://sre.google/sre-book/release-engineering/) — safe releases.

### Why does a command fail in one folder?

The shell passes commands to programs with a context.

[Read the related chapter in the 2027 expanded notebook](../notebooks/10-software-engineering.pdf#page=34)

**Meaning:** A shell starts commands with arguments, a working directory and environment variables. Relative paths start at the working directory. PATH helps locate executables. Exit status typically reports success (0) or failure.

**Interview question:** how do you diagnose a failed command?

**Practice answer:** I check the actual error and exit code, current directory, path to the executable, environment and arguments. I reproduce the smallest command and avoid changing dependencies until I know what failed.

**Try it:** In a practice directory, run pwd and ls (or Windows equivalents); inspect Python's version and run a known script. Never paste tokens into shell history or logs.

**Deep dive:**
- [GNU Bash manual](https://www.gnu.org/software/bash/manual/bash.html) — shell and environment.
- [Python argparse](https://docs.python.org/3/library/argparse.html) — command arguments.
