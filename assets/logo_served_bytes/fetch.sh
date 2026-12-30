#!/bin/sh
# fetch.sh LABEL VERSION NAME : GET the served logo, print status, type, cache headers, sha
B=https://module-polygon.just-dna.life/api/v1/modules/test-sheep/test_logo_served
mkdir -p got; f=got/$1
curl -s -m 30 -D $f.h -o $f "$B/versions/$2/files/$3"
echo "$1 $(date -u +%H:%M:%SZ) $(head -1 $f.h | tr -d '\r') $(sha256sum $f | cut -c1-12) $(stat -c %s $f)B $(grep -iE '^(content-type|cache-control|etag|age|last-modified|x-content-type-options|cf-cache-status):' $f.h | tr -d '\r' | tr '\n' ' ')"
