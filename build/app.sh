#!/bin/sh
npx esbuild src/app/main.ts --bundle --format=esm --target=es2022 --minify --outfile=public/app.js && npx esbuild src/app/worker.ts --bundle --format=esm --target=es2022 --minify --outfile=public/worker.js
