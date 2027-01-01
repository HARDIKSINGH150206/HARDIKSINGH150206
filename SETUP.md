# Deploy your pixel workspace

This is an original, free alternative to the GitSkins Pixel Studio visual concept,
not the paid GitSkins artwork or template. All art is generated locally by Python.
No external hosted image service or personal access token is needed.

## Install in your existing GitHub profile repository

1. Back up your current README and its assets.
2. Extract the ZIP. Copy the contents of its root into your existing
   HARDIKSINGH150206/HARDIKSINGH150206 repository (do not create a nested folder).
   Keep any unrelated files and workflows already present.
3. On the default branch, replace README.md and add assets/, scripts/,
   .github/workflows/update-workspace.yml, profile.json and requirements.txt.
4. Commit and push. In GitHub, open Actions → Update pixel workspace → Run workflow.
   If Actions is disabled, enable it. The workflow requires contents: write
   for commits to the default branch; repository/organization policies or branch
   protection may prevent the bot from writing. Review these settings rather than
   disabling branch protections.
5. After the first successful run, reload your profile. The GitHub CDN may cache
   images for a while. The initial offline images display real project names but
   no simulated Git commands or weather readings.

## Customize

- **Name and accent:** profile.json, change name and accent (#RRGGBB).
- **Weather:** profile.json, city, latitude, longitude, timezone (city-level
  coordinates only). Open-Meteo supplies temperature, weather code and day/night.
- **Pet:** set pet to false if you do not want the cat.
- **Language shelf:** automatic primary languages from public non-fork repositories.
  skills is the fallback. Books represent selected languages, not total language usage.
- **Activity:** public GitHub events, most recent push head commit message when
  accessible, PR and creation events. The profile repo is excluded by default to
  prevent automatic image commits appearing on the monitor.
- **Bio, links, projects and achievements:** edit README.md.
- **Scene:** scripts/render.py defines the original pixel artwork.
- **Refresh frequency:** by default every 30 minutes, at minutes 17 and 47 UTC;
  schedules can be delayed, and GitHub may disable schedules after inactivity.

## Local preview

    python -m pip install -r requirements.txt
    python scripts/render.py --offline

This works without network access. Run without --offline to attempt live APIs.
Optional GITHUB_TOKEN is read from the environment, never saved. GitHub Actions
supplies its own scoped token.

## Bengaluru weather and lighting

Open-Meteo supplies the current day/night flag, temperature and weather code at each refresh. The fallback uses 06:00–18:00 local time when the weather service is unreachable. The wall clock shows the render time. The winter_months list in profile.json defaults to December, January and February. Night snow is decorative and takes visual priority over rain. Use [] to disable the seasonal override. Weather data by [Open-Meteo](https://open-meteo.com/).

## Show the latest Git command from Ubuntu

After pushing this kit to your profile repository, install GitHub CLI if needed and run the following from the extracted folder. Use the GitHub account that can set Actions variables and run workflows on HARDIKSINGH150206/HARDIKSINGH150206.

    gh auth login
    bash scripts/enable-room.sh bash

If you already authenticated, skip login. For Zsh replace the final bash with zsh. Open a new terminal and run git status. The first line on the monitor should show $ git status after the workflow and GitHub image cache refresh. Check the Actions tab for the run. The room shows a plain $ git prompt until the first sync.

The installer copies a shell function to ~/.config/hardik-room and appends a source line to ~/.bashrc or ~/.zshrc. Review scripts/git-room.sh before enabling. It runs Git normally, then uses gh to set ROOM_GIT_COMMAND and request a workflow run. This adds network latency after supported commands. The latest published subcommand wins across terminals. Only allowlisted Git subcommands are sent, including failed attempts, across all repositories including private ones. Arguments, branch names, credentials and local paths are excluded. Public GitHub activity, including publicly visible commit subjects, scrolls separately. Commands in GUI clients, other shells, Git aliases and direct executable calls may be skipped. Each refresh can create a commit with new images, increasing repository size over time.

Pause sharing with export ROOM_PAUSED=1 and resume with unset ROOM_PAUSED. For one private command use command git instead of git. To uninstall, delete ~/.config/hardik-room/git-room.sh and remove its source line from your shell startup file. Open a new shell. To clear the last displayed command run

    gh variable delete ROOM_GIT_COMMAND -R HARDIKSINGH150206/HARDIKSINGH150206
    gh workflow run update-workspace.yml -R HARDIKSINGH150206/HARDIKSINGH150206

Past images may remain in public Git history.
