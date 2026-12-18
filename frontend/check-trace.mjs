import { chromium } from "playwright";
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || "msedge",
});
try {
  const page = await browser.newPage();
  await page.goto("http://localhost:3000");
  await page.getByPlaceholder("Operator token").fill(process.env.API_TOKEN);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("button", { name: /Lead inbox/ }).click();
  await page.getByPlaceholder("Search leads").fill("Live Clarification");
  await page
    .getByRole("button", { name: "Live Clarification", exact: true })
    .first()
    .click();
  await page.getByText("Workflow timeline").waitFor();
  const timeline = page
    .locator("section")
    .filter({ hasText: "Workflow timeline" });
  for (const detail of await timeline.locator("details").all()) {
    await detail.locator("summary").click();
    const t = JSON.parse(await detail.locator("pre").innerText());
    if (!t.model || !t.tokens || !t.ms || !t.version)
      throw Error("Incomplete trace");
    console.log(t.model, t.version, t.ms, t.tokens);
  }
  if ((await timeline.locator("details").count()) < 2)
    throw Error("Missing requalification");
  await page.getByRole("button", { name: /Evaluation/ }).click();
  await page.getByText(/live.*45 scenarios/).waitFor();
  console.log("Live evaluation visible");
} finally {
  await browser.close();
}
