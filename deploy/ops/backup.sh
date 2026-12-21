#!/bin/bash
# Host-side only. Keep each snapshot private until owner retention review.
set -euo pipefail
umask 077
dir=/root/twiggy-backups
install -d -m 700 "$dir"
# Avoid consuming the last 3 GiB of space required by the live system.
free=$(df -Pk "$dir" | awk 'NR==2{print $4}')
size=$(runuser -u postgres -- psql -Atc "select pg_database_size('twiggy')/1024")
((free > 3145728 + size))
dest="$dir/snapshot-$(date -u +%Y%m%dT%H%M%SZ).dump"
set -C
runuser -u postgres -- pg_dump -Fc twiggy >"$dest.partial"
pg_restore --file=/dev/null "$dest.partial"
mv -n "$dest.partial" "$dest"
