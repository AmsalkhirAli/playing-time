# Playing Time

A small offline web app (PWA) to track and fairly share playing time during youth soccer matches.

- **Team**: team name, players, match format (periods, minutes, players on the pitch).
- **Game**: opponent and date, then pick who's playing (Playing / Late / Not playing), the lineup, substitutions, score and goal scorers.
- **Stats**: minutes per player and per period, bench time, timeline, match log, share summary.
- **History**: finished games and season totals (games, minutes, goals per player).

Open the GitHub Pages link on your phone and add it to your home screen.
All data stays on the phone (browser storage); nothing is sent anywhere.

When you change `index.html`, bump `CACHE` in `sw.js` (e.g. `playing-time-v5`) so installed phones get the update.
