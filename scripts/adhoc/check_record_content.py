"""Check public ingredient documentation fields (card pilot, 2026-12-12).

Read source ingredient records and optionally compare to the built Pages release.
Report only catalogue counts and documentation section presence.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from functools import partial
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

import yaml

from mediaingredientmech.synonym_policy import is_resolving_synonym

ROOT = Path(__file__).resolve().parents[2]


def layout_probe(site):
    from playwright.sync_api import expect, sync_playwright

    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        page = chrome.new_page(viewport={"width": 320, "height": 844})
        page.goto(site)
        expect(page.locator(".ingredient-card").first).to_be_visible(timeout=20000)
        print(page.evaluate("""() => {
            const all = [...document.querySelectorAll('body *')];
            const over = all.filter(e => e.scrollWidth > e.clientWidth+1).map(e => [e.tagName,e.id,e.className,e.clientWidth,e.scrollWidth]);
            const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const spill = [];
            while (walk.nextNode()) {
              const n=walk.currentNode; if (!n.textContent.trim() || !n.parentElement.offsetWidth) continue;
              const r=new Range(); r.selectNodeContents(n);
              if (r.getBoundingClientRect().right > innerWidth) spill.push([n.parentElement.tagName,n.parentElement.className,Math.round(r.getBoundingClientRect().right)]);
            }
            return [innerWidth, document.documentElement.scrollWidth, over.slice(0,30), spill.slice(0,15)];
        }"""))
        chrome.close()


class ContentHTML(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.sections = []
        self.present = set()
        self.aliases = []
        self.in_alias = False
        self.column = 0
        self.current = ""
        self.strips = {}
        self.feed(text)

    def handle_starttag(self, tag, values):
        a = dict(values)
        if tag == "section":
            self.sections.append(a.get("id", ""))
            self.present.add(a.get("id", ""))
        if (
            tag == "a"
            and "evidence" in self.sections
            and a.get("href", "").startswith(
                ("https://pubmed.ncbi.nlm.nih.gov/", "https://doi.org/")
            )
        ):
            self.present.add("evidence-citation")
        if tag == "tr":
            self.column = 0
        if tag == "td":
            self.column += 1
            self.in_alias = self.column == 1 and "synonyms" in self.sections
            if self.in_alias:
                self.aliases.append("")
        if tag == "a" and a.get("href", "").startswith("ingredient/"):
            self.current = a["href"]
            self.strips[self.current] = ""
        if self.current and a.get("data-feature"):
            self.strips[self.current] += {
                "present": "+",
                "missing": "-",
                "inapplicable": "/",
                "unassessed": "?",
            }[a["data-state"]]

    def handle_data(self, text):
        if self.in_alias:
            self.aliases[-1] += text

    def handle_endtag(self, tag):
        if tag == "section" and self.sections:
            self.sections.pop()
        if tag == "td":
            self.in_alias = False
        if tag == "li":
            self.current = ""


def browser(site, rows, profile, snapshots):
    from playwright.sync_api import expect, sync_playwright

    by_id = {r["record_id"]: r for r in rows}
    mixed = {
        rid
        for rid, r in by_id.items()
        if r["content_vector"][0] == "+" and r["content_vector"][1] == "-"
    }
    by_page = {r["detail_page"]: r["record_id"] for r in rows}

    def records(cards):
        return [
            by_page[href]
            for href in cards.locator(".ingredient-title").evaluate_all(
                "a=>a.map(e=>e.getAttribute('href'))"
            )
        ]

    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        for width in (1280, 390, 320):
            page = chrome.new_page(viewport={"width": width, "height": 844})
            errors = []
            page.on("pageerror", lambda error, seen=errors: seen.append(str(error)))
            page.goto(site + "?content-aliases=present&content-rejected=missing")
            cards = page.locator(".ingredient-card")
            expect(cards).to_have_count(len(mixed), timeout=30000)
            assert set(records(cards)) == mixed
            first = cards.first
            expect(first.locator(".mech-content-strip")).to_have_attribute("role", "img")
            if snapshots:
                snapshots.mkdir(parents=True, exist_ok=True)
                first.scroll_into_view_if_needed()
                page.screenshot(path=snapshots / f"ingredient-cards-{width}.png")
            page.select_option("#sort-by", "name-desc")
            assert cards.locator(".ingredient-title").evaluate_all(
                "a=>a.every((e,i)=>!i||a[i-1].textContent.localeCompare(e.textContent)>=0)"
            )
            target = by_id[records(cards)[0]]
            page.locator("#search").fill(target["preferred_term"])
            link = page.locator(f'a.ingredient-title[href="{target["detail_page"]}"]')
            expect(link).to_be_visible()
            link.click()
            expect(page).to_have_url(urljoin(site, target["detail_page"]))
            page.go_back()
            expect(link).to_be_visible()
            page.reload()
            expect(link).to_be_visible()
            page.goto(site + "?content-citations=unassessed")
            expect(page.locator("#results-status")).to_have_text(
                f"Showing 0 of {len(rows)} ingredients"
            )
            page.goto(site + "?content-citations=inapplicable")
            expect(cards).to_have_count(sum(r["content_vector"][2] == "/" for r in rows))
            page.get_by_role("button", name="Clear search and filters").press("Enter")
            expect(cards).to_have_count(len(rows))
            expect(page.locator("#search")).to_be_focused()
            if width == 1280:
                actual = cards.evaluate_all(
                    """cards => cards.map(card => [
                    card.querySelector('.ingredient-title').getAttribute('href'),
                    [...card.querySelectorAll('.mech-content-strip [data-feature]')].map(c =>
                      ({present:'+',missing:'-',unassessed:'?',inapplicable:'/'})[c.dataset.state]).join('')])"""
                )
                assert dict(actual) == {r["detail_page"]: r["content_vector"] for r in rows}
            assert not errors, errors
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), page.evaluate(
                """() => [...document.querySelectorAll('body *')].map(e => [e.tagName, e.id, e.className,
                    Math.round(e.getBoundingClientRect().width),Math.round(e.getBoundingClientRect().right)])
                    .filter(el => el[4] > innerWidth).sort((a,b) => b[4]-a[4]).slice(0,8)"""
            )
            print(width, "px;", len(mixed), "mixed matches")
            page.close()
        error = chrome.new_page()
        error.route("**/data/ingredients.json", lambda r: r.fulfill(status=503), times=1)
        error.goto(site + "?content-citations=present")
        retry = error.get_by_role("button", name="Retry loading ingredients")
        expect(retry).to_be_visible()
        retry.click()
        expect(error.locator(".ingredient-card")).to_have_count(
            sum(r["content_vector"][2] == "+" for r in rows)
        )
        error.route("**/record-facets.js", lambda r: r.abort())
        error.reload()
        expect(error.locator("#content-unavailable")).to_be_visible()
        expect(error.locator("#content-unavailable")).to_have_attribute("role", "status")
        expect(error.locator("#results-status")).to_have_text(
            "Content-filtered results are unavailable."
        )
        error.get_by_role("button", name="Clear search and filters").click()
        expect(error.locator(".ingredient-card")).to_have_count(len(rows))
        saved = rows[0]

        def serve_fixture(data, route):
            route.fulfill(json=data)

        for case, vector in (
            ("invalid-profile", saved["content_vector"]),
            ("invalid-vector", "!"),
            ("unknown", "?--"),
        ):
            sample = chrome.new_page()
            mock = {
                "ingredients": [dict(saved, content_vector=vector)],
                "metadata": {
                    "total_ingredients": 1,
                    "mapped_count": int(saved["mapping_status"] == "MAPPED"),
                    "unmapped_count": int(saved["mapping_status"] == "UNMAPPED"),
                    "content_profile": (
                        {**profile, "version": 99} if case == "invalid-profile" else profile
                    ),
                },
            }
            sample.route("**/data/ingredients.json", partial(serve_fixture, mock))
            sample.goto(site + "?content-aliases=unassessed")
            cards = sample.locator(".ingredient-card")
            if case == "unknown":
                expect(cards).to_have_count(1)
                expect(cards.locator('[data-feature="aliases"]')).to_have_attribute(
                    "data-state", "unassessed"
                )
                sample.goto(site + "?content-aliases=missing")
                expect(sample.locator("#results-status")).to_have_text("Showing 0 of 1 ingredients")
            else:
                expect(sample.locator("#content-unavailable")).to_be_visible()
                expect(sample.locator("#results-status")).to_have_text(
                    "Content-filtered results are unavailable."
                )
                sample.get_by_role("button", name="Clear search and filters").click()
                expect(cards).to_have_count(1)
                sample.locator("#search").fill("no-such-ingredient")
                expect(cards).to_have_count(0)
            sample.close()
        for suffix in ("#results-status", "#status=MAPPED"):
            error.goto(site + "?origin=test&content-future=present" + suffix)
            expect(error.locator("#results-status")).to_have_text(
                "Content-filtered results are unavailable."
            )
            error.get_by_role("button", name="Clear search and filters").click()
            expect(error).to_have_url(
                site + "?origin=test" + (suffix if suffix == "#results-status" else "")
            )
            expect(error.locator(".ingredient-card")).to_have_count(len(rows))
        static = chrome.new_page(java_script_enabled=False, viewport={"width": 320, "height": 844})
        static.goto(urljoin(site, "records/index.html"))
        expect(static.locator(".mech-content-strip")).to_have_count(len(rows))
        assert static.evaluate("document.documentElement.scrollWidth <= innerWidth")
        static.locator('[data-content-filter="citations"]').select_option("present")
        static.get_by_role("button", name="Filter in browser").click()
        assert "content-citations=present" in static.url
        restored = chrome.new_page()
        restored.goto(site + "?content-future=present")
        expect(restored.locator("#content-unavailable")).to_be_visible()
        expect(restored.locator("#results-status")).to_have_text(
            "Content-filtered results are unavailable."
        )
        restored.get_by_role("button", name="Clear search and filters").click()
        expect(restored.locator("#content-unavailable")).to_be_hidden()
        expect(restored.locator(".ingredient-card")).to_have_count(len(rows))
        restored.goto(static.url)
        expect(restored.locator(".ingredient-card")).to_have_count(
            sum(r["content_vector"][2] == "+" for r in rows)
        )
        restored.goto(site + "?content-citations=unassessed")
        restored.get_by_role("button", name="Clear search and filters").click()
        expect(
            restored.locator('select[name="content-citations"] option[value="unassessed"]')
        ).to_have_count(0)
        chrome.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=Path)
    parser.add_argument("--site", help="Served browser.html for Chrome acceptance")
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--layout", help="Inspect narrow-screen element geometry at this URL")
    args = parser.parse_args()
    if args.site and not args.pages:
        parser.error("--site requires --pages")
    if args.screenshots and not args.site:
        parser.error("--screenshots requires --site")
    if args.layout:
        return layout_probe(args.layout)
    states = {}
    resolving = {}
    detail_names = {}
    for path in sorted((ROOT / "data/ingredients").glob("*/*.yaml")):
        if path.parent.name not in ("mapped", "unmapped"):
            continue
        doc = yaml.load(path.read_bytes(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        mapping = doc.get("ontology_mapping")
        evidence = (mapping or {}).get("evidence") or []
        synonyms = [
            s for s in doc.get("synonyms") or [] if s and str(s.get("synonym_text") or "").strip()
        ]
        aliases = any(is_resolving_synonym(row) for row in synonyms)
        rejected = (
            "+" if any(row.get("synonym_type") == "REJECTED_LABEL" for row in synonyms) else "-"
        )
        cited = (
            "+"
            if any(
                str(row.get(k) or "").strip() for row in evidence if row for k in ("pmid", "doi")
            )
            else "-"
        )
        vector = ("+" if aliases else "-") + rejected + (cited if mapping else "/")
        states[doc["mim_id"]] = (path.parent.name, vector)
        resolving[doc["mim_id"]] = {s["synonym_text"] for s in synonyms if is_resolving_synonym(s)}
        detail_names[doc["mim_id"]] = {
            s["synonym_text"] for s in synonyms if s.get("synonym_type") != "REJECTED_LABEL"
        }
    for i, key in enumerate(("aliases", "rejected-labels", "publication")):
        print(key, dict(Counter(v[i] for _, v in states.values())))
    print("Source records", len(states))
    if args.pages:
        raw = json.loads((args.pages / "data/ingredients.json").read_bytes())
        rows = raw["ingredients"]
        assert len(rows) == len(states) and {r["record_id"] for r in rows} == states.keys()
        fallback = ContentHTML((args.pages / "records/index.html").read_text()).strips
        assert len(fallback) == len(states)
        for r in rows:
            rid = r["record_id"]
            vector = states[rid][1]
            assert (
                r["content_vector"] == vector == fallback[r["detail_page"].removeprefix("records/")]
            )
            detail = ContentHTML((args.pages / r["detail_page"]).read_text())
            assert set(r["synonyms"]) == resolving[rid] and resolving[rid] <= set(detail.aliases)
            assert set(detail.aliases) == detail_names[rid]
            assert ("rejected-labels" in detail.present) == (vector[1] == "+")
            assert ("evidence-citation" in detail.present) == (vector[2] == "+")
        print("All source, browser and static index vectors and record links verified.")
        if args.site:
            browser(args.site, rows, raw["metadata"]["content_profile"], args.screenshots)


if __name__ == "__main__":
    main()
