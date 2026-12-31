#!/bin/bash
set -e
TMP_BK="/tmp/bk_sah_$$.tar.gz"
sh -c "date -Is > /tmp/bk_meta_$$.txt && uptime >> /tmp/bk_meta_$$.txt"
sh -c "df -h / >> /tmp/bk_meta_$$.txt && free -m >> /tmp/bk_meta_$$.txt"
tar -czf "$TMP_BK" /tmp/bk_meta_$$.txt 2>/dev/null
sha256sum "$TMP_BK" > /dev/null
rm -f "$TMP_BK" "/tmp/bk_meta_$$.txt"
