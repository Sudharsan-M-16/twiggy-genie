#!/bin/bash
# Only restore into a freshly created throwaway cluster on the same host.
set -euo pipefail
archive=$(find /root/twiggy-backups -name 'snapshot-*.dump' -type f | sort | tail -1)
test -s "$archive"
check=$(cat <<'CHECK'
set -euo pipefail
test "$PGHOST" = localhost
test "$PGPORT" -ne 5432
test "$(psql -Atc "show cluster_name")" = "16/regress"
pg_restore --single-transaction --no-owner --no-privileges --dbname=postgres
counts=$(psql -At -v ON_ERROR_STOP=1 <<'SQL'
select count(*) from restaurants where source like 'official-%';
select count(*) from dishes where source like 'official-%';
select version_num from alembic_version;
SQL
)
echo "$counts"
test "$counts" = "$(printf '120\n3000\nf5ab97b22051')"
CHECK
)
runuser -u postgres -- pg_virtualenv -t bash -c "$check" <"$archive"
