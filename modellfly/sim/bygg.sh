# bygg.sh: lager ut/ (utvikling, data som filer)
cd "$(dirname "$0")" && npx esbuild src/spill.js --bundle --outfile=ut/spill.js --log-level=warning ${MIN:+--minify} --target=es2019 && sed 's#<!--SKRIPT-->#<script src="spill.js"></script>#' src/side.html > ut/index.html && ln -sfn ../data ut/data
