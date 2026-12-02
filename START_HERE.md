# QTAI: files ready for your GitHub upload

The material is prepared. No new Codex task was created and nothing was uploaded or published by this handover.

## First look at the material

The workbook, slides, optional notebook and complete teaching ZIP are alongside this file. To inspect the website locally, open `UPLOAD/doc/web/index.html`, expand the first course, and select “Explore the course material”. The course itself is at `UPLOAD/doc/web/courses/quantum-introduction/index.html`.

## Upload to the existing QTAI repository

`UPLOAD/` contains files arranged exactly as they belong in the QTAI repository. `QTAI-website-ready.zip` contains the same files, starting at the repository root.

1. Unzip `QTAI-website-ready.zip` into a temporary folder, or use the existing `UPLOAD/` directory.
2. Merge these contents into your existing QTAI checkout, preserving the directory hierarchy. Do not replace or delete the entire existing `doc` folder. Do not upload the ZIP itself as the website; GitHub Pages needs the extracted files.
3. Include the updated `doc/web/index.html` and the complete `doc/web/courses/quantum-introduction/` directory. The package also contains the local assets, editable sources and verification tools.
4. Review the changes and commit/push them when you want to publish. The existing repository already has `.github/workflows/jekyll-gh-pages.yml`; this package does not alter it. Its push trigger targets `main`.
5. After the GitHub Pages deployment finishes successfully, open the company website, expand the first course and follow “Explore the course material”.

Company page:
https://mhjensen.github.io/QTAI/doc/web/index.html#courses

Course address AFTER a successful deployment:
https://mhjensen.github.io/QTAI/doc/web/courses/quantum-introduction/index.html

The intended course URL is not a claim that it is currently live.

## Important: the two index files have different jobs

`index.html` at the repository root redirects to the company homepage in `doc/web/index.html`.

`doc/web/courses/quantum-introduction/index.html` is the course overview. Its relative links require it to stay in that folder together with the lessons, CSS, JavaScript and downloads.

The current original checkout's root `index.html` contained a copy of the course overview. Moving that page alone to the root breaks those relative links. The upload package includes the original root redirect and keeps the course overview in its correct subfolder. Your current original root file has NOT been changed; an exact backup is provided here as `existing-root-index-backup.html`.

## Optional: finish through another Codex task

Select `/Users/mhjensen/PublicationsCV/QTAI` as the task's working folder and paste the text from `START_CODEX_TASK.txt`. It asks for local integration and verification, leaving the GitHub upload to you.

## Checks completed

The course numerical checks and notebook execution passed. The slides and workbook were compiled and visually reviewed. The upload directory passed local file/anchor checks. Browser layout QA and live GitHub publication remain unverified because this session could not access them.
