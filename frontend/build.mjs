// Compiles StyleX styles into ONE static CSS file: static/css/app.css
// Run `npm run build` once, or `npm run watch` while developing.
import { build, context } from "esbuild";
import { writeFileSync, mkdirSync, existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { transform as lightningTransform } from "lightningcss";
import * as stylexPlugin from "esbuild-plugin-stylex";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const watch = process.argv.includes("--watch");
const outDir = join(root, "static", "css");
mkdirSync(outDir, { recursive: true });

// Entry: the stylex-based style modules plus the app component styles.
const entry = join(here, "src", "styles", "index.js");

const common = {
  entryPoints: [entry],
  bundle: true,
  write: false,
  format: "esm",
  target: ["es2020"],
  plugins: [
    stylexPlugin.default({
      unstable_moduleResolution: { type: "commonJS", rootDir: root },
      // Emit compiled CSS to a virtual file we pick up in onEnd.
      filename: "app.css",
    }),
  ],
  outfile: join(outDir, "_unused.js"),
};

function minifyCss(css) {
  const { code } = lightningTransform({
    code: Buffer.from(css),
    minify: true,
    targets: { chrome: 95 << 16, firefox: 95 << 16, safari: 15 << 16 },
  });
  return code.toString();
}

function finalise(cssText) {
  const minified = minifyCss(cssText);
  // Hashed filename so caches bust automatically when styles change.
  const hash = Buffer.from(minified).toString("base64").replace(/[^a-z0-9]/gi, "").slice(-10).toLowerCase();
  // Keep a stable name that Django references, plus the hashed copy.
  writeFileSync(join(outDir, "app.css"), minified);
  writeFileSync(join(outDir, `app.${hash}.css`), minified);
  console.log(`StyleX CSS written: static/css/app.css (${minified.length} bytes)`);
}

const plugin = {
  name: "collect-css",
  setup(b) {
    b.onEnd((result) => {
      const css = (result.outputFiles || [])
        .filter((f) => f.path.endsWith(".css"))
        .map((f) => f.text)
        .join("\n");
      if (css) finalise(css);
    });
  },
};

const options = { ...common, plugins: [...common.plugins, plugin] };

if (watch) {
  const ctx = await context(options);
  await ctx.watch();
  console.log("Watching StyleX sources…");
} else {
  await build(options);
}