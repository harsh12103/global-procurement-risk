"""Run: pip install playwright; playwright install chromium; python smoke_test.py."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get("DASHBOARD_CHROMIUM"), args=["--no-sandbox"])
    page = browser.new_page(viewport={"width":1280, "height":1040})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((root/"index.html").as_uri())
    assert page.locator("#queue tr").count()==6
    assert "(87%)" in page.locator("#finding").inner_text()
    assert "$97,536" in page.locator("#queue").inner_text()
    assert "2 / 6" in page.locator("#kpis").inner_text()
    assert "Natural gas" in page.locator("#queue tr").first.inner_text()
    page.screenshot(path=str(root/"dashboard-preview.png"))
    page.locator("#category").select_option("Metals")
    assert page.locator("#queue tr").count()==4
    assert "0 / 4" in page.locator("#kpis").inner_text()
    page.locator("#month").select_option("2022-08")
    page.locator("#commodity").select_option("Copper")
    assert "Copper" in page.locator("#trend-title").inner_text()
    assert "2022-08" in page.locator("#trend-title").inner_text()
    page.locator("#mult").fill("0")
    assert "0%" == page.locator("#multVal").inner_text()
    assert "No selected input" in page.locator("#finding").inner_text()
    assert all("$0" in r for r in page.locator("#queue tr").all_inner_texts())
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert not errors, errors
    print("Passed: default values, category, month, trend selector, zero multiplier, mobile width and browser error check.")
