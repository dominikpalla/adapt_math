#!/usr/bin/env bash
# Nasazení adaptivního enginu na produkci (spouští se na serveru po git pull):
#
#   ssh -t moodlepalla@moodlefim.uhk.cz "cd ~/adapt_math && git pull && bash scripts/deploy_engine.sh"
#
# 1. přečte DATABASE_URL ze systemd jednotky (sudo, nic nevypisuje),
# 2. plná záloha pg_dump + JSON záloha math_tasks do ~/adaptmath_backups/,
# 3. doplní knowledge_vector z anotace (jen prázdné vektory, viz scripts/fill_knowledge_vectors.py),
# 4. restartuje službu a ověří, že /learn i /tasks odpovídají.
set -euo pipefail
cd "$(dirname "$0")/.."

BACKUP_DIR="$HOME/adaptmath_backups"
TS="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

DATABASE_URL="$(sudo systemctl show adaptmath -p Environment --value | tr ' ' '\n' | sed -n 's/^DATABASE_URL=//p')"
if [ -z "$DATABASE_URL" ]; then
    echo "DATABASE_URL se nepodařilo přečíst ze služby adaptmath." >&2
    exit 1
fi
export DATABASE_URL

echo "== 1/4 Záloha DB"
pg_dump "$DATABASE_URL" -Fc -f "$BACKUP_DIR/adaptmath_${TS}_pred_vahami.dump"
ls -l "$BACKUP_DIR/adaptmath_${TS}_pred_vahami.dump"

echo "== 2/4 Váhy nanečisto"
.venv/bin/python scripts/fill_knowledge_vectors.py --backup-dir "$BACKUP_DIR" --plan "$BACKUP_DIR/plan_vahy_${TS}.json"

echo "== 3/4 Zápis vah (JSON záloha math_tasks jde do $BACKUP_DIR)"
.venv/bin/python scripts/fill_knowledge_vectors.py --commit --backup-dir "$BACKUP_DIR" --plan "$BACKUP_DIR/plan_vahy_${TS}.json"

echo "== 4/4 Restart a kontrola"
sudo systemctl restart adaptmath
for i in $(seq 1 20); do
    if curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:5000/learn | grep -q 200; then break; fi
    sleep 1
done
echo "  /learn → $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:5000/learn)"
echo "  /tasks → $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:5000/tasks) (302 = přesměrování na přihlášení)"
echo "Hotovo. Zálohy: $BACKUP_DIR (adaptmath_${TS}_pred_vahami.dump, math_tasks_full_*.json)"
