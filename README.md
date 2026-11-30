# Team Delegate (formerly Playing Time)

A small offline web app (PWA) to track and fairly share playing time during youth soccer matches.

- **Team**: team name, players, match format (periods, minutes, players on the pitch).
- **Game**: opponent and date, then pick who's playing (Playing / Late / Not playing), the lineup, substitutions, score and goal scorers.
- **Stats**: minutes per player and per period, bench time, timeline, match log, share summary.
- **History**: finished games and season totals (games, minutes, goals per player).
- **Languages**: English, Nederlands, Français (switch on the Team tab; first start follows the phone's language).

Open the GitHub Pages link on your phone and add it to your home screen.
All data stays on the phone (browser storage); nothing is sent anywhere.

When you change `index.html`, bump `CACHE` in `sw.js` (e.g. `playing-time-v6`). Installed apps check for a new version each time they are opened and switch to it straight away when no clock is running.
Texts live in the `L` table in `index.html` (one block per language).
