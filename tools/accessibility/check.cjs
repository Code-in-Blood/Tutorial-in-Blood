// Opens every page of the built site in Chrome and fails on accessibility problems.
//
//     npm ci && npm test            needs Chrome; set CHROME to use another one
//
// For each page: axe (WCAG 2.2 A and AA, AAA text contrast, best practice) in light and
// dark mode, and no sideways scrolling at 320 pixels, also with wider text spacing.
// Then, on one chapter, a quiz is answered with the keyboard.
const fs = require('fs');
const path = require('path');
const {chromium} = require('playwright-core');

const root = path.resolve(__dirname, '../..');
const axe = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const pages = fs.readFileSync(path.join(root, 'sitemap.xml'), 'utf8').match(/(?<=Tutorial-in-Blood\/)[^<]*(?=<\/loc>)/g).concat('404.html');
const file = page => 'file://' + path.join(root, page.endsWith('.html') ? page : page + 'index.html');
const spacing = '* { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; } p { margin-bottom: 2em !important; }';
const problems = [];

async function look(browser, name, scheme) {
  const page = await browser.newPage({colorScheme: scheme, viewport: {width: 1280, height: 800}});
  await page.goto(file(name));
  await page.addStyleTag({path: path.join(root, 'assets/style.css')}); // 404.html links to it by its public address
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  await page.addScriptTag({content: axe});
  const found = await page.evaluate(() => axe.run(document, {
    runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'],
    rules: {'color-contrast-enhanced': {enabled: true}},
  }));
  for (const v of found.violations) {
    problems.push(`${name || 'home'} (${scheme}): ${v.id}, ${v.help}, ${v.nodes.length} times, first: ${v.nodes[0].html.slice(0, 160)}`);
  }
  if (scheme === 'light') {
    await page.setViewportSize({width: 320, height: 700});
    for (const css of ['', spacing]) {
      if (css) await page.addStyleTag({content: css});
      const width = await page.evaluate(() => document.documentElement.scrollWidth);
      if (width > 320) problems.push(`${name || 'home'}: ${width} pixels wide on a 320 pixel screen${css ? ' with wider text spacing' : ''}`);
    }
  }
  await page.close();
}

async function keyboard(browser) {
  const page = await browser.newPage();
  await page.goto(file('chapters/02-lending/'));
  await page.keyboard.press('Tab');
  if (await page.evaluate(() => document.activeElement.className) !== 'skip') problems.push('the first Tab does not reach the skip link');
  await page.locator('form.quiz input').first().focus();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  if (!(await page.locator('form.quiz .fb').first().textContent()).trim()) problems.push('a quiz cannot be answered with the keyboard');
  const focus = await page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle);
  if (focus === 'none') problems.push('the focused button has no outline');
  await page.close();
}

(async () => {
  const browser = await chromium.launch(process.env.CHROME ? {executablePath: process.env.CHROME} : {channel: 'chrome'});
  const jobs = pages.flatMap(name => ['light', 'dark'].map(scheme => () => look(browser, name, scheme)));
  jobs.push(() => keyboard(browser));
  await Promise.all(Array.from({length: 4}, async () => { for (let job; (job = jobs.shift());) await job(); }));
  await browser.close();
  console.log([...problems.sort(), `${pages.length} pages, ${problems.length} problems`].join('\n'));
  process.exit(problems.length ? 1 : 0);
})();
