"""Smoke test: draws every kind of field, multi-edits them, exports, and checks the resulting PDF.

Setup:   pip install playwright pymupdf   &&   python -m playwright install chromium
Run:     npm run build && python tests/smoke.py
Set CHROMIUM_PATH to use an existing Chromium instead of the one Playwright installs.
"""
import asyncio, os, sys, tempfile
from pathlib import Path
import pymupdf
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
APP = (ROOT / "dist" / "Rinfields.html").as_uri()
SAMPLE = str(ROOT / "sample" / "sample-form.pdf")
OUT = Path(tempfile.mkdtemp()) / "sample-form_fillable.pdf"

def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        check.failed = True
check.failed = False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        pg = await browser.new_page(viewport={"width": 1500, "height": 900}, accept_downloads=True)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(APP)
        await pg.set_input_files("#fileIn2", SAMPLE)
        await pg.wait_for_selector(".page canvas")
        await pg.wait_for_timeout(800)
        box = await pg.locator(".page").first.locator(".overlay").bounding_box()

        async def draw(tool, x0, y0, x1, y1, name, exp=None):
            await pg.click(f'.hgrp .palette button[data-value="{tool}"]')
            await pg.mouse.move(box["x"] + x0, box["y"] + y0); await pg.mouse.down()
            await pg.mouse.move(box["x"] + x1, box["y"] + y1, steps=4); await pg.mouse.up()
            await pg.fill("#pName", name)
            if exp: await pg.fill("#pExp", exp)
            await pg.evaluate("document.activeElement && document.activeElement.blur()")

        z = 1.25  # default zoom: 1 pt = 1.25 px
        await draw("text", 170*z, 128*z, 545*z, 144*z, "FullName")
        await draw("text", 170*z, 163*z, 545*z, 179*z, "DateOfBirth")
        await draw("checkbox", 50*z, 395*z, 62*z, 407*z, "Reading")
        await draw("radio", 50*z, 460*z, 62*z, 472*z, "ContactBy", "Email")
        await draw("radio", 180*z, 460*z, 192*z, 472*z, "ContactBy", "Phone")
        await draw("image", 50*z, 550*z, 260*z, 610*z, "Signature")
        check(await pg.locator(".fld").count() == 6, "six fields drawn")

        # multi-select with the Select tool, change kind for all, undo in one step
        await pg.click('.hgrp .palette button[data-value="select"]')
        await pg.mouse.move(box["x"] + 150*z, box["y"] + 120*z); await pg.mouse.down()
        await pg.mouse.move(box["x"] + 560*z, box["y"] + 190*z, steps=5); await pg.mouse.up()
        check("2 fields selected" in (await pg.inner_text("#propTitle")).lower(), "box-select picks the two text fields")
        await pg.click('#propForm .palette button[data-value="checkbox"]')
        kinds = await pg.eval_on_selector_all(".fld", "els => els.map(e => e.dataset.kind)")
        check(kinds.count("checkbox") == 3, "kind change applied to every selected field")
        await pg.click("#btnUndo")
        kinds = await pg.eval_on_selector_all(".fld", "els => els.map(e => e.dataset.kind)")
        check(kinds.count("text") == 2, "undo reverts the multi change in one step")

        # preview: type, tick, pick a radio
        await pg.click("#btnPreview")
        await pg.locator(".pv input[type=text]").first.fill("Test Person")
        check(await pg.locator(".pv input[type=text]").first.input_value() == "Test Person", "preview accepts typing")
        await pg.click("#btnPreview")

        async with pg.expect_download(timeout=15000) as dl:
            await pg.click("#btnExport")
        await (await dl.value).save_as(str(OUT))
        check(not errors, "no console errors" + (f": {errors}" if errors else ""))
        await browser.close()

    doc = pymupdf.open(str(OUT))
    widgets = {(w.field_name, w.field_type_string) for w in doc[0].widgets()}
    for want in [("FullName", "Text"), ("DateOfBirth", "Text"), ("Reading", "CheckBox"), ("ContactBy", "RadioButton"), ("Signature", "Button")]:
        check(want in widgets, f"exported PDF has {want[0]} ({want[1]})")
    states = sorted(s for w in doc[0].widgets() if w.field_name == "ContactBy" for s in w.button_states().get("normal", []) if s != "Off")
    check(states == ["Email", "Phone"], f"radio options keep their values {states}")

asyncio.run(main())
sys.exit(1 if check.failed else 0)
