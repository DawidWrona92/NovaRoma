/* Renders the reference layout with the original Nova Roma Canvas generators. */
"use strict";
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "../..");
const source = path.join(root, "prototyp/src");
const recipe = JSON.parse(fs.readFileSync(path.join(root, "godot/assets/painted_reference.json"), "utf8"));
const sourceFiles = fs.readdirSync(source).filter(name => name.endsWith(".js") && name < "90_").sort();
const engine = sourceFiles.map(name => fs.readFileSync(path.join(source, name), "utf8")).join("\n");
const prototypeMain = fs.readFileSync(path.join(source, "90_main.js"), "utf8");
const ribbonHelpers = prototypeMain.slice(prototypeMain.indexOf("function catmull"), prototypeMain.indexOf("function distToPath"));

function drawReference(scene, pixelsPerMeter, width, height) {
    const project = document.querySelector("canvas").getContext("2d");
    const metresPerTile = 2.6;
    const tile = value => value / metresPerTile;
    const [x, y, z] = scene.review.target;
    const scale = pixelsPerMeter * metresPerTile / (Math.SQRT2 * AX);
    const w = Math.ceil(width / scale), h = Math.ceil(height / scale);
    const ground = new Scene(w, h, w / 2 - AX * tile(x - z),
        h / 2 - AY * tile(x + z) + Math.cos(Math.PI / 6) * y * pixelsPerMeter / scale, {ground: true, R: 2});
    ground.decal("grass", "green", null);
    ground.decal("grassDetail", null, null, {alpha: 0.34});
    const [road] = scene.terrain.paths;
    ground.decal("dirt", "#8a6e40", [ribbon(road.points.map(p => p.map(tile)), tile(road.width), scene.seed)],
        {feather: 8, alpha: 0.96});
    project.imageSmoothingQuality = "high";
    project.drawImage(ground.pcv, 0, 0, w * scale, h * scale);
    const objects = [
        {sprite: BAKED.franks_hut(), at: scene.items[0].at},
        {sprite: BAKED.franks_temple(), at: [3.25, -2.35]},
        {sprite: TREES.oak(101, 1.12), at: scene.items[3].at},
        {sprite: bakeFigure(CAST.frankPeasant, "front", 0, 0.82), at: scene.review.person},
    ];
    const random = rng(scene.seed);
    const tufts = Array.from({length: 85}, (_, i) => ({
        sprite: bakeTuft(500 + i % 5, "green", 0.47),
        at: [random() * 27 - 13.5, random() * 22 - 11]
    })).filter(({at}) => Math.abs(at[1] - road.points[0][1]) > road.width * 0.6);
    const sorted = objects.concat(tufts).sort((a, b) => a.at[0] + a.at[1] - b.at[0] - b.at[1]);
    for (const layer of ["p", "u", "c"]) {
        for (const {sprite, at} of sorted) {
            if (!sprite[layer]) continue;
            const [sx, sy] = ground.P(...at.map(tile), 0);
            project.drawImage(sprite[layer], (sx - sprite.ax) * scale, (sy - sprite.ay) * scale,
                sprite.w * scale, sprite.h * scale);
        }
    }
}

function drawHut(width, height) {
    const ctx = document.querySelector("canvas").getContext("2d");
    const hut = BAKED.franks_hut();
    const scale = 52 * 2.6 / (Math.SQRT2 * AX);
    const sky = ctx.createLinearGradient(0, 0, 0, height);
    sky.addColorStop(0, "#7a9ec8");
    sky.addColorStop(1, "#b0c8da");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, width, height);
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(hut.c, width / 2 - hut.ax * scale, height / 2 + 123 - hut.ay * scale,
        hut.w * scale, hut.h * scale);
}

const html = (ppm, width, height, hut) => `<!doctype html><meta charset="utf-8"><style>body{margin:0}</style>
<canvas width="${width}" height="${height}"></canvas><script>
${engine}
${ribbonHelpers}
${hut ? `(${drawHut})(${width}, ${height})` : `(${drawReference})(${JSON.stringify(recipe)}, ${ppm}, ${width}, ${height})`};
window.done = true;
</script>`;

async function main() {
    const hut = process.argv.includes("--hut");
    const directory = process.argv.slice(2).find(arg => arg !== "--hut");
    const out = path.resolve(directory || path.join(root, hut ? "out/franks/hut" : "out/painted-rts"));
    fs.mkdirSync(out, {recursive: true});
    const {width, height, ppm, far} = hut ? {width: 480, height: 510} : recipe.review;
    const server = http.createServer((request, response) => {
        response.writeHead(200, {"content-type": "text/html; charset=utf-8"});
        response.end(html(request.url === "/far" ? ppm * far : ppm, width, height, hut));
    });
    await new Promise((resolve, reject) => {
        server.once("error", reject);
        server.listen(0, "127.0.0.1", resolve);
    });
    let browser;
    try {
        browser = await chromium.launch({executablePath: process.env.CHROMIUM || "/usr/bin/chromium"});
        const page = await browser.newPage({viewport: {width, height}});
        for (const zoom of hut ? ["hut"] : ["near", "far"]) {
            const errors = [];
            const track = error => errors.push(error.message);
            page.on("pageerror", track);
            await page.goto(`http://127.0.0.1:${server.address().port}/${zoom}`);
            if (errors.length) throw new Error(errors.join("\n"));
            await page.waitForFunction(() => window.done === true, null, {timeout: 30000});
            page.off("pageerror", track);
            await page.locator("canvas").screenshot({path: path.join(out, `original-${zoom}.png`)});
        }
    } finally {
        if (browser) await browser.close();
        server.close();
    }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
