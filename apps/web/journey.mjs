import { chromium } from "@playwright/test"
import assert from "node:assert/strict"
const root = "http://localhost:3000"
const output = process.env.CAPTURE_DIR

async function run(){
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH})
  const page = await browser.newPage({viewport:{width:1440,height:1000}})
  page.setDefaultTimeout(9000)
  await page.route("**/*", route => {
    const origin = new URL(route.request().url()).origin
    return [root,"http://127.0.0.1:8765"].includes(origin) ? route.continue() : route.abort()
  })
  const snap = async name => {
    await page.waitForTimeout(850)
    if(output) await page.screenshot({path:output+"/"+name+".png"})
  }
  try {
    await page.goto(root+"/history")
    await page.waitForURL(root+"/auth")
    await page.locator('[type=email]').fill('fixture@example.invalid')
    await page.locator('[type=password]').fill('loopback-fixture')
    await page.locator('[type=submit]').click()
    await page.waitForURL(root+"/dashboard")
    await page.getByPlaceholder("Sample 07").waitFor()
    await page.getByText("Loading assessments…").waitFor({state:"hidden"})
    await page.waitForTimeout(3500)
    await snap("empty")
    for (const [key,value] of Object.entries({"Sample 07":"Sample 07","e.g. 65":"42","e.g. 175":"172","e.g. 70":"68","e.g. 110001":"600001","e.g. 2.5":"2.5","e.g. 350":"350","e.g. 98":"97"})){
      await page.getByPlaceholder(key,{exact:true}).fill(value)
    }
    for (const [key,value] of [["Select gender","Female"],["Select status","Non-smoker"]]){
      await page.getByText(key,{exact:true}).first().click()
      await page.getByRole("option",{name:value,exact:true}).click()
    }
    await page.locator('[type=submit]').scrollIntoViewIfNeeded()
    await snap("assessment")
    assert.equal(page.url(),root+"/dashboard")
    const result = page.waitForResponse(r=>r.url().endsWith("/predict") && r.request().method()==="POST")
    await page.locator('[type=submit]').click()
    assert.equal((await result).status(),200)
    await page.getByText("Respiratory model score").waitFor()
    await page.waitForTimeout(4500)
    await page.getByText("Weather unavailable.",{exact:false}).scrollIntoViewIfNeeded()
    await snap("score")
    await page.getByText("Explain this prediction").click()
    await page.getByText("Measurements",{exact:true}).last().click()
    await page.getByText(/Local glossary/).waitFor()
    await snap("glossary")
    const api = "http://127.0.0.1:8765"
    const headers = {Authorization:"Bearer fixture"}
    const rows = await (await page.request.get(api+"/history",{headers})).json()
    const patient_id = rows[0].patient_id
    for(const [fev1,pef,spo2] of [[2.9,410,98],[2.7,365,96],[0.65,75,76],[2.8,390,98]]) {
      const res = await page.request.post(api+"/predict",{headers,data:{
        patient_id,patient_name:"Sample 07",age:42,gender:"Female",smoking:"Non-smoker",
        height:172,weight:68,zip_code:"600001",fev1,pef,spo2}})
      assert.equal(res.status(),200)
    }
    await page.goto(root+"/history")
    await page.getByText("Sample 07",{exact:true}).first().click()
    await snap("history")
    await page.goto(root+"/anomalies")
    await page.getByText("Outlier",{exact:true}).first().waitFor()
    await snap("flags")
    await page.route(api+"/history",r=>r.fulfill({status:503,json:{detail:"Unavailable"}}))
    await page.goto(root+"/history")
    await page.getByText(/History unavailable/).waitFor({timeout:20000})
    await page.unroute(api+"/history")
    await page.setViewportSize({width:390,height:844})
    await page.goto(root+"/dashboard")
    await page.getByPlaceholder("Sample 07").waitFor()
    await snap("phone")
    console.log("Session, intake, score, glossary and history passed")
  } catch(e) {
    console.log(page.url().split("?")[0],String(e).slice(0,280))
    await snap("failure")
    process.exitCode=1
  } finally {await browser.close()}
}
run()
