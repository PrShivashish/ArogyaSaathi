"""Exercise the existing educational UI using only its fictional examples."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

site = "https://prshivashish-arogyasaathi.static.hf.space/"
lab = "https://prshivashish-arogyasaathi-lab.static.hf.space/"
if "--local" in sys.argv:
    site = (Path(__file__).resolve().parents[1] / "frontend").as_uri() + "/"


def test_view(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(site + "index.html", wait_until="domcontentloaded")
    expect(page.locator('a[href="' + lab + '"]').first).to_be_attached()
    toggle = page.locator(".nav-toggle")
    if toggle.is_visible():
        toggle.click()
        page.locator('.nav-links a[href^="#"]').first.click()
        toggle.click()
        expect(page.locator(".nav-links")).to_be_visible()
    page.goto(site + "predict.html")
    requests = []
    page.on("request", lambda request: requests.append(request.resource_type))
    result = page.locator("#result")
    submit = page.locator("#heartForm [type=submit]")
    submit.click()
    expect(result).to_be_hidden()
    for case in ("0", "1"):
        page.locator('[data-case="' + case + '"]').click()
        submit.click()
        expect(result).to_be_visible()
        expect(page.locator("#comparison")).to_contain_text("Fixed examples")
        score = page.locator("#gaugeLabel").inner_text().split(": ")[1]
        expect(page.locator("#comparison")).to_contain_text(("A " if case == "0" else "B ") + score)
        print(width, case, score)
        page.locator("#age").fill("999")
        submit.click()
        expect(result).to_be_hidden()
        page.locator("#resetBtn").click()
        expect(page.locator("#age")).to_have_value("")
    assert not requests, requests
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for size in (390, 1536):
            test_view(browser, size)
        browser.close()
