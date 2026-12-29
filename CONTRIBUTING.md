# Contributing to AI Engineering Interview Notes

Thanks for helping make the learning material clearer, more accurate and easier to reproduce. Useful corrections, original exercises, and small reference-fixture improvements are welcome.

## Start with a focused contribution

- **Source-backed correction:** identify the subject, file and page/heading. Describe the issue and cite the primary reference that supports the correction.
- **Practice exercise:** add a concise original scenario to an existing Markdown guide, including an expected result, failure case and explanation. Keep solutions separate where practical.
- **Runnable regression test:** extend an existing standard-library Python fixture with a deterministic positive or negative control; explain what the test proves.
- **Accessibility:** report or fix a specific legibility, navigation, or diagram-label issue with the affected PDF page or offline workbench view.

## Open a reviewable PR

1. Open an issue explaining the problem first for larger changes. For a small factual correction, a focused PR is fine.
2. Fork the repository, create a topic branch, and change only the relevant files. Do not overwrite existing expanded PDFs using the historical short-edition builders.
3. From the repo root, run `python -m unittest discover -s practice -v` and `python -m practice.labs` if your change affects the exercises or reference code. Include the actual output and Python version.
4. Describe expected vs observed behavior, your source, and any limitations. If a PDF changes, provide before/after page references and check the actual rendered page. Never invent benchmark results or interview claims.
5. Open a pull request with one clear goal. Disclose substantial AI assistance and review the final material yourself.

Please do not submit copied paid courses, proprietary interview questions, private data, generated question dumps, or unrelated links. Only contribute material you have the right to share; this guide does not grant a new license to the repository's existing material.

## First useful test

Pick one notebook or practice fixture, follow the existing instructions on your own machine, and share what worked or where you got stuck. A precise failing reproduction is more useful than a generic compliment. No account, paid model, or confidential information is needed for the offline Python fixtures.

Maintainer: [Harshit Shah (@tashudev)](https://github.com/tashudev).
