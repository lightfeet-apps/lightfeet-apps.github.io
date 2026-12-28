#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export PORT=4321
echo 'Tähden jäljillä – lähiverkkopeli'
echo 'Käytä luotettua kodin Wi-Fi-verkkoa. Tämä peli ei käytä Supabasea.'
echo 'Salli tarvittaessa Node.js:n lähiverkkoyhteys. Lopeta painamalla Ctrl+C.'
if [[ ! -d node_modules/@electric-sql/pglite ]]; then
  npm ci --ignore-scripts --no-audit --no-fund
fi
node server.mjs --lan &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
for i in {1..40}; do
  kill -0 "$server" 2>/dev/null || exit 1
  if curl -fs "http://127.0.0.1:$PORT/christmas-quiz/" >/dev/null; then
    open "http://127.0.0.1:$PORT/christmas-quiz/"
    wait "$server"
    exit
  fi
  sleep 0.25
done
echo 'Käynnistys ei onnistunut.'; exit 1
