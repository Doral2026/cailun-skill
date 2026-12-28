const path = require('path');
const fs = require('fs');
const {bundle} = require('@remotion/bundler');
const {getCompositions, renderStill, renderMedia, openBrowser} = require('@remotion/renderer');

const mode = process.argv[2] || 'stills';
const projDir = path.resolve(__dirname, '../..');
const stillsDir = path.join(projDir, 'qc/stills');
const outDir = path.join(projDir, '02_最终输出');
fs.mkdirSync(stillsDir, {recursive: true});
fs.mkdirSync(outDir, {recursive: true});

(async () => {
  const serveUrl = await bundle({
    entryPoint: path.resolve(__dirname, 'src/index.ts'),
    publicDir: path.resolve(__dirname, 'public'),
    onProgress: () => {},
  });
  console.log('BUNDLED:', serveUrl);

  const chromePath = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  let browser;
  let browserExecutable;
  try {
    browserExecutable = chromePath;
    browser = await openBrowser('chrome', {
      browserExecutable,
      chromiumOptions: {gl: 'swiftshader'},
    });
  } catch (err) {
    console.log('System Chrome unavailable, using Remotion bundled headless-shell:', err.message);
    browserExecutable = undefined;
    browser = await openBrowser('chrome-headless-shell', {
      chromiumOptions: {gl: 'swiftshader'},
    });
  }

  const comps = await getCompositions(serveUrl, {
    puppeteerInstance: browser,
    ...(browserExecutable ? {browserExecutable} : {}),
    logLevel: 'error',
  });
  const comp = comps.find((c) => c.id === 'CailunPromo9x16');
  if (!comp) throw new Error('Composition CailunPromo9x16 not found');

  if (mode === 'stills') {
    const frames = [
      ['s01', 285],
      ['s02', 760],
      ['s03', 1485],
      ['s04', 2200],
      ['s05', 2620],
      ['s06', 2985],
    ];
    for (const [name, f] of frames) {
      const out = path.join(stillsDir, `${name}_f${f}.png`);
      await renderStill({
        composition: comp,
        serveUrl,
        puppeteerInstance: browser,
        ...(browserExecutable ? {browserExecutable} : {}),
        frame: f,
        output: out,
        imageFormat: 'png',
        overwrite: true,
        logLevel: 'error',
      });
      console.log('STILL OK:', out);
    }
  } else if (mode === 'video') {
    const outMp4 = path.join(outDir, '蔡伦Skill_9x16_成片.mp4');
    let lastPct = -1;
    await renderMedia({
      composition: comp,
      serveUrl,
      puppeteerInstance: browser,
      ...(browserExecutable ? {browserExecutable} : {}),
      codec: 'h264',
      audioCodec: 'aac',
      pixelFormat: 'yuv420p',
      crf: 18,
      outputLocation: outMp4,
      concurrency: 4,
      overwrite: true,
      logLevel: 'error',
      onProgress: ({progress}) => {
        const pct = Math.floor(progress * 100);
        if (pct >= lastPct + 10 || pct === 100) {
          lastPct = pct;
          console.log(`RENDER ${pct}%`);
        }
      },
    });
    console.log('VIDEO OK:', outMp4);
  }

  await browser.close({silent: true});
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
