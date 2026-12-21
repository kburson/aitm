// Exercise installed assets in a real browser without an external origin.
import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {createInterface} from "node:readline";
import {once} from "node:events";
import {readFileSync} from "node:fs";
import {dirname,basename,join} from "node:path";
import {pathToFileURL} from "node:url";
import {createHash} from "node:crypto";
import {chromium} from "playwright-core";

import {previewMetrics} from "../src/aitm_viewer/static/metrics.js";

const browser = await chromium.launch({executablePath: process.env.CHROME_PATH});
const demo = spawn(process.env.VIEWER_PYTHON, ["-m","aitm_viewer","--demo"], {stdio:["ignore","pipe","inherit"]});
const lines = createInterface({input:demo.stdout});
const errors = [];
try {
  const [url] = await Promise.race([once(lines,"line"),once(demo,"exit").then(()=>{throw Error("Viewer did not start");})]);
  assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/[\w-]+\/$/);
  const page = await browser.newPage({viewport:{width:1340,height:850}});
  page.setDefaultTimeout(5000);
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request", r=>{if(!r.url().startsWith(url) && !r.url().startsWith("file:"))errors.push("Unexpected request")});
  await page.goto(url);
  await page.locator("#board-list button").first().waitFor();
  assert.equal(await page.locator("#board-list button").count(),10);
  if(process.env.CAPTURE) await page.screenshot({path:process.env.CAPTURE});
  await page.locator("#search").fill("Coastal observations");
  assert.equal(await page.locator("#board-list button").count(),1);
  await page.locator("#board-list button").first().press("Enter");
  await page.locator("dialog[open]").waitFor();
  assert.match(await page.locator("dialog").textContent(),/Partial/);
  assert.match(await page.locator("dialog code").filter({hasText:"Discuss AITM story"}).textContent(),/Discuss AITM story 101/);
  await page.keyboard.press("Escape");
  await page.locator("#clear").click();
  await page.locator("#flow").click();
  await page.getByText("Cumulative flow",{exact:true}).waitFor();
  await page.setViewportSize({width:390,height:844});
  await page.locator("#board").click();
  await page.locator("#board-list button").first().waitFor();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(process.env.CAPTURE) await page.screenshot({path:process.env.CAPTURE+".mobile.png"});
  await page.getByRole("button",{name:"#107 Map channel depths"}).press("Enter");
  const dialog = page.locator("dialog");
  assert.match(await dialog.textContent(),/1 agent-hour/);
  assert.ok(await dialog.evaluate(node=>node.scrollWidth<=node.clientWidth));
  const intervals=dialog.locator(".lane-time summary");
  assert.equal(await intervals.count(),4);
  await intervals.first().focus();
  for (const item of await intervals.all()) {
    assert.ok(await item.evaluate(node=>node===document.activeElement));
    await page.keyboard.press("Enter");
    assert.match(await item.evaluate(node=>node.parentElement.innerText),/→/);
    await page.keyboard.press("Tab");
  }
  if(process.env.CAPTURE) {
    await dialog.evaluate(node=>node.scrollTop=0);
    await page.screenshot({path:process.env.CAPTURE+".timeline.png"});
  }
  await page.keyboard.press("Escape");
  for(const file of process.argv.slice(2)){
    const folder=dirname(file);
    const hash=name=>createHash("sha256").update(readFileSync(join(folder,name))).digest("hex");
    const manifest=JSON.parse(readFileSync(join(folder,"manifest.json")));
    assert.equal(hash("manifest.json"),basename(folder));
    for(const name of ["index.html","preview.json"]) assert.equal(hash(name),manifest.files[name]);
    await page.goto(pathToFileURL(file).href);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const disclosure=page.locator("details:visible > summary").first();
    const opened=()=>disclosure.evaluate(node=>node.parentElement.open);
    const prior=await opened();
    await disclosure.press("Enter");
    assert.equal(await opened(),!prior);
    assert.ok((await page.locator("body").textContent()).includes(manifest.planning_sha));
    const obj=JSON.parse(readFileSync(join(folder,"preview.json")));
    assert.equal(obj.planning_sha,manifest.planning_sha);
    const links=page.locator("a");
    assert.equal(obj.stories.length,1);
    assert.equal(obj.stories[0].id,139);
    const real="https://github.com/kburson/aitm/issues/139";
    const target=obj.stories[0].url;
    assert.equal(await links.count(),target===null?0:1);
    if(target!==null) {
      assert.equal(await links.getAttribute("href"),target);
      assert.equal(await links.getAttribute("rel"),"noreferrer");
    }
    if(obj.visibility==="synthetic") {
      assert.equal(obj.issue_namespace,manifest.channel.issue_namespace);
      assert.equal(obj.issue_namespace,target===null?null:"321");
      assert.ok(target===null || target==="https://github.com/synthetic-scope/map-fixture/issues/139");
      for(const name of ["index.html","preview.json","manifest.json"])
        assert.ok(!readFileSync(join(folder,name),"utf8").includes(real));
    } else {
      assert.equal(obj.visibility,"local-review");
      assert.equal(target,real);
    }
    const mapped=previewMetrics(obj);
    assert.deepEqual(mapped.stories,obj.stories.map(({metrics})=>({metrics})));
    assert.equal(mapped.timing_through_utc,obj.timing_through_utc);
    assert.equal(mapped.usage_through_utc,obj.usage_through_utc);
    const changed=structuredClone(obj);
    changed.stories[0].metrics.actual.value=Number.MAX_SAFE_INTEGER+1;
    assert.throws(()=>previewMetrics(changed),/metric/);
    if(obj.verification_pin) {
      assert.equal(obj.stories[0].metrics.actual.value,1208);
      assert.ok((await page.locator("body").textContent()).includes("2026-11-12T00:17:47.654Z"));
    }
  }
  assert.deepEqual(errors,[]);
  console.log("Private browser smoke passed");
} finally {
  lines.close();
  demo.kill();
  await browser.close();
}
