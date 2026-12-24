#!/bin/sh
set -e
node build/startfaces.ts
npx esbuild src/app/main.ts src/app/worker.ts src/app/start.ts src/app/product.ts src/app/about.ts src/app/made.ts --bundle --format=esm --target=es2022 --minify --outdir=public --log-level=warning
rm -f public/app.js; mv public/main.js public/app.js
