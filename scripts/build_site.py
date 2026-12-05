# -*- coding: utf-8 -*-
"""Generates Lightfeet Apps root landing pages, PlusMinus support/marketing/FAQ/privacy
pages (EN, FI, SV, DE, ES, FR), and the unified root sitemap.xml for lightfeetapps.com.

Note: WakeUp pages under /wakeup/ are maintained directly in this repository and
are not overwritten by this script.
"""

import html
import json
import os
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://lightfeetapps.com"
CONTACT_EMAIL = "contact@lightfeetapps.com"
PLUSMINUS_EMAIL = "plusminus@lightfeetapps.com"
WAKEUP_TESTFLIGHT_URL = "https://testflight.apple.com/join/KdkHfMKe"
PLUSMINUS_TESTFLIGHT_URL = "https://testflight.apple.com/join/YYQWnY7Z"

THEME_VARS_CSS = """        :root {
            color-scheme: light dark;
            --in-oklab: ;
            --bg-color: #f3f6fc;
            --bg-image:
                radial-gradient(ellipse 68% 50% at 10% 6% var(--in-oklab), rgba(132, 182, 255, 0.28), transparent 70%),
                radial-gradient(ellipse 60% 48% at 92% 14% var(--in-oklab), rgba(255, 206, 158, 0.26), transparent 68%),
                radial-gradient(ellipse 55% 45% at 52% 96% var(--in-oklab), rgba(168, 206, 255, 0.20), transparent 72%),
                linear-gradient(165deg var(--in-oklab), #edf3ff 0%, #faf9f6 48%, #fff3e6 100%);
            --text: #151924;
            --text-secondary: #3b4252;
            --text-muted: #4b5362;
            --text-subtle: #525a6a;
            --link: #005ec4;
            --accent: #007aff;
            --accent-hover: #0066d6;
            --surface: rgba(255, 255, 255, 0.88);
            --surface-card: rgba(255, 255, 255, 0.86);
            --surface-strong: rgba(255, 255, 255, 0.94);
            --surface-subtle: rgba(240, 244, 250, 0.72);
            --surface-border: rgba(255, 255, 255, 0.92);
            --divider: rgba(24, 42, 74, 0.10);
            --card-shadow: 0 2px 6px rgba(24, 42, 74, 0.04), 0 14px 36px rgba(24, 42, 74, 0.08);
            --card-shadow-sm: 0 2px 6px rgba(24, 42, 74, 0.04), 0 10px 28px rgba(24, 42, 74, 0.07);
            --btn-sec-bg: #e8e8ed;
            --btn-sec-hover: #dcdce2;
            --btn-sec-text: #1d1d1f;
            --code-bg: #e6ecf5;
            --note-bg: #f4f7fc;
            --icon-border: rgba(24, 42, 74, 0.10);
            accent-color: var(--link);
        }

        @supports (background: linear-gradient(in oklab, white, black)) {
            :root {
                --in-oklab: in oklab;
            }
        }

        @media (prefers-color-scheme: dark) {
            :root {
                --bg-color: #0b101b;
                --bg-image:
                    radial-gradient(ellipse 68% 50% at 10% 6% var(--in-oklab), rgba(56, 118, 224, 0.24), transparent 70%),
                    radial-gradient(ellipse 60% 48% at 92% 14% var(--in-oklab), rgba(114, 78, 186, 0.20), transparent 68%),
                    radial-gradient(ellipse 55% 45% at 52% 96% var(--in-oklab), rgba(38, 96, 178, 0.18), transparent 72%),
                    linear-gradient(165deg var(--in-oklab), #0a0f1d 0%, #0e1424 52%, #131126 100%);
                --text: #f0f4fa;
                --text-secondary: #c5cedd;
                --text-muted: #a6b2c6;
                --text-subtle: #96a3b8;
                --link: #70b8ff;
                --accent: #0a6be0;
                --accent-hover: #1a7cf0;
                --surface: rgba(20, 27, 45, 0.82);
                --surface-card: rgba(20, 27, 45, 0.82);
                --surface-strong: rgba(24, 33, 54, 0.92);
                --surface-subtle: rgba(255, 255, 255, 0.05);
                --surface-border: rgba(255, 255, 255, 0.10);
                --divider: rgba(255, 255, 255, 0.12);
                --card-shadow: 0 2px 8px rgba(0, 0, 0, 0.32), 0 16px 40px rgba(0, 0, 0, 0.44);
                --card-shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.28), 0 12px 32px rgba(0, 0, 0, 0.38);
                --btn-sec-bg: rgba(255, 255, 255, 0.11);
                --btn-sec-hover: rgba(255, 255, 255, 0.18);
                --btn-sec-text: #f0f4fa;
                --code-bg: rgba(255, 255, 255, 0.10);
                --note-bg: rgba(112, 184, 255, 0.09);
                --icon-border: rgba(255, 255, 255, 0.16);
            }
        }"""

PLUSMINUS_EMAIL_SUBJECTS = {
    ("index", "en"): "PlusMinus Support",
    ("index", "fi"): "PlusMinus-tuki",
    ("index", "sv"): "PlusMinus Support",
    ("index", "de"): "PlusMinus Support",
    ("index", "es"): "Soporte de PlusMinus",
    ("index", "fr"): "Assistance PlusMinus",
    ("privacy", "en"): "PlusMinus Privacy",
    ("privacy", "fi"): "PlusMinus - Tietosuoja",
    ("privacy", "sv"): "PlusMinus Integritet",
    ("privacy", "de"): "PlusMinus Datenschutz",
    ("privacy", "es"): "Privacidad de PlusMinus",
    ("privacy", "fr"): "Confidentialité PlusMinus",
}
WAKEUP_LANGS = ["", "fi", "sv", "de", "es", "fr"]
SITE_LANGS = [
    {"code": "en", "name": "English", "dir": ""},
    {"code": "fi", "name": "Suomi", "dir": "fi"},
    {"code": "sv", "name": "Svenska", "dir": "sv"},
    {"code": "de", "name": "Deutsch", "dir": "de"},
    {"code": "es", "name": "Español", "dir": "es"},
    {"code": "fr", "name": "Français", "dir": "fr"},
]


def lang_nav_links(page_name: str, current_lang: str) -> str:
    """Build language switcher HTML for 6-language sections (Root and PlusMinus)."""
    parts = []
    for lang in SITE_LANGS:
        code = lang["code"]
        is_active = code == current_lang
        if current_lang == "en":
            if code == "en":
                href = page_name or "./"
            else:
                href = f"{lang['dir']}/{page_name}"
        elif code == "en":
            href = f"../{page_name}"
        elif is_active:
            href = page_name or "./"
        else:
            href = f"../{lang['dir']}/{page_name}"
        cls = ' class="active"' if is_active else ""
        parts.append(f'<a href="{href}"{cls}>{lang["name"]}</a>')
    return "\n            &middot;\n            ".join(parts)


def hreflang_links(section_prefix: str, page_name: str = "") -> str:
    """Build x-default + 6-language alternate hreflang link tags."""
    base = f"{BASE_URL}/{section_prefix}"
    lines = [f'    <link rel="alternate" hreflang="x-default" href="{base}{page_name}">']
    for lang in SITE_LANGS:
        lang_dir = f"{lang['dir']}/" if lang["dir"] else ""
        lines.append(
            f'    <link rel="alternate" hreflang="{lang["code"]}" href="{base}{lang_dir}{page_name}">'
        )
    return "\n".join(lines)


ROOT_DATA = {
    "en": {
        "title": "Lightfeet Apps – Apps for iPhone and iPad",
        "desc": "Focused, thoughtfully crafted apps for iPhone and iPad by Lightfeet Apps: WakeUp and PlusMinus.",
        "canonical": f"{BASE_URL}/",
        "heading": "Lightfeet Apps",
        "tagline": "Focused, thoughtfully crafted apps for iPhone and iPad.",
        "hero_sub": "Independent utility apps built natively for iOS and iPadOS &mdash; designed to handle everyday plans and personal budgets with clarity and respect for your privacy.",
        "apps_aria": "Apps",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "assets/icons/wakeup-icon.webp",
                "summary": "Flexible alarm clock for changing plans. Skip, adjust once, or pause repeating alarms without changing your regular schedule.",
                "highlights": [
                    "Reliable system alarms powered by Apple AlarmKit and Live Activities",
                    "Quick Adjust, Skip Next, and scheduled Pause without breaking routines",
                    "Categories, multi-alarm editing, countdowns, and custom alarm sounds",
                ],
                "primary_href": "wakeup/marketing.html",
                "primary_label": "About WakeUp",
                "previews": [
                    "wakeup/images/en/iphone/01-dismiss.webp",
                    "wakeup/images/en/iphone/03-time-dial.webp",
                ],
                "preview_aria": "View WakeUp screenshots and details",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "TestFlight Beta",
                "beta_note": "Limited public beta (up to 100 testers) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("wakeup/faq.html", "FAQ"),
                    ("wakeup/", "Support"),
                    ("wakeup/privacy.html", "Privacy Policy"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "assets/icons/plusminus-icon.webp",
                "summary": "Local-first monthly budget and live safe-to-spend view. See what you can spend right now without logging every purchase &mdash; set up manually or from a bank CSV.",
                "highlights": [
                    "Live Safe to Spend calculation until your next payday, including cash-flow bottlenecks",
                    "Optional debt tracking with linked repayments, payment comparison, and Plan analysis across 17 categories",
                    "Local bank CSV import with preview, daily food proration, double-deduction protection, and Files backups",
                ],
                "primary_href": "plusminus/marketing.html",
                "primary_label": "About PlusMinus",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "TestFlight Beta",
                "beta_note": "Limited public beta (up to 100 testers) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("plusminus/faq.html", "FAQ"),
                    ("plusminus/", "Support"),
                    ("plusminus/privacy.html", "Privacy Policy"),
                ],
            },
        ],
        "about_title": "Built with care for everyday life",
        "about_intro": "Lightfeet Apps creates small, dependable tools that solve one problem well without subscriptions, clutter, or unnecessary data collection.",
        "pillars": [
            (
                "Native to iPhone &amp; iPad",
                "Designed for iOS and iPadOS 26&ndash;27 with system integrations like AlarmKit and Live Activities, Light and Dark Mode, and full support for 6 languages.",
            ),
            (
                "Local-first &amp; private",
                "Your data stays on your device. PlusMinus works completely offline with zero analytics or tracking, and WakeUp keeps alarms local with optional opt-in analytics.",
            ),
            (
                "Open beta &amp; direct support",
                "Both apps are currently available in public TestFlight beta ahead of their App Store release, backed by detailed FAQs and direct email support.",
            ),
        ],
        "contact_label": "Contact:",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Language selection",
    },
    "fi": {
        "title": "Lightfeet Apps – Sovelluksia iPhonelle ja iPadille",
        "desc": "Huolellisesti viimeisteltyjä sovelluksia iPhonelle ja iPadille Lightfeet Appsilta: WakeUp ja PlusMinus.",
        "canonical": f"{BASE_URL}/fi/",
        "heading": "Lightfeet Apps",
        "tagline": "Huolellisesti viimeisteltyjä sovelluksia iPhonelle ja iPadille.",
        "hero_sub": "Itsenäisesti kehitettyjä iOS- ja iPadOS-hyötysovelluksia, jotka selkeyttävät arjen aikatauluja ja omaa taloutta yksityisyyttä kunnioittaen.",
        "apps_aria": "Sovellukset",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "../assets/icons/wakeup-icon.webp",
                "summary": "Joustava herätyskello muuttuviin suunnitelmiin. Ohita, säädä kerran tai tauota toistuvia herätyksiä muuttamatta normaalia aikatauluasi.",
                "highlights": [
                    "Luotettavat järjestelmäherätykset Applen AlarmKit-rajapinnalla ja Live-aktiviteeteilla",
                    "Pikamuokkaus, seuraavan ohitus ja tauotus rikkomatta vakiorutiinia",
                    "Kategoriat, usean herätyksen muokkaus, ajastin-näkymä ja omat herätysäänet",
                ],
                "primary_href": "../wakeup/fi/marketing.html",
                "primary_label": "Tietoa WakeUpista",
                "previews": [
                    "../wakeup/images/fi/iphone/01-dismiss.webp",
                    "../wakeup/images/fi/iphone/03-time-dial.webp",
                ],
                "preview_aria": "Katso WakeUpin kuvakaappaukset ja tiedot",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-beta",
                "beta_note": "Rajattu julkinen testi (enintään 100 testaajaa) &middot; iPhone ja iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../wakeup/fi/faq.html", "UKK"),
                    ("../wakeup/fi/", "Tuki"),
                    ("../wakeup/fi/privacy.html", "Tietosuojaseloste"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "../assets/icons/plusminus-icon.webp",
                "summary": "Paikallisesti toimiva kuukausibudjetti. Näe yhdellä silmäyksellä, paljonko sinulla on käytettävissä juuri nyt &mdash; ilman jokaisen ostoksen kirjaamista. Aloita käsin tai pankin CSV-tiedostosta.",
                "highlights": [
                    "Reaaliaikainen Käytettävissä nyt -laskenta seuraavaan palkkapäivään asti kassavirran tiukimman kohdan mukaan",
                    "Valinnainen velkojen seuranta liitetyillä lyhennyksillä, maksuerien vertailulla sekä 17 kategorian suunnitelma-analyysillä",
                    "Paikallinen pankin CSV-tuonti esikatselulla, päivittäinen ruoka-arvio, kaksoisvähennysten esto ja Tiedostot-varmuuskopiot",
                ],
                "primary_href": "../plusminus/fi/marketing.html",
                "primary_label": "Tietoa PlusMinusista",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-beta",
                "beta_note": "Rajattu julkinen testi (enintään 100 testaajaa) &middot; iPhone ja iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../plusminus/fi/faq.html", "UKK"),
                    ("../plusminus/fi/", "Tuki"),
                    ("../plusminus/fi/privacy.html", "Tietosuojaseloste"),
                ],
            },
        ],
        "about_title": "Suunniteltu selkeyteen ja yksityisyyteen",
        "about_intro": "Lightfeet Apps rakentaa selkeitä ja luotettavia työkaluja arjen tarpeisiin ilman turhaa monimutkaisuutta tai tarpeetonta tiedonkeruuta.",
        "pillars": [
            (
                "Natiivi iPhonelle ja iPadille",
                "Tehty iOS- ja iPadOS 26&ndash;27 -järjestelmille natiiveilla ominaisuuksilla, kuten AlarmKit ja Live-aktiviteetit, vaalealla ja tummalla teemalla sekä 6 kielellä.",
            ),
            (
                "Paikallinen ja yksityinen",
                "Tietosi pysyvät laitteellasi. PlusMinus toimii täysin ilman tilejä, pankkiyhteyksiä tai analytiikkaa, ja WakeUpissa valinnainen analytiikka on oletuksena pois päältä.",
            ),
            (
                "Avoin beta ja suora tuki",
                "Molemmat sovellukset ovat nyt julkisessa TestFlight-testissä ennen App Store -julkaisua. Kattavat UKK-ohjeet ja suora sähköpostituki auttavat tarvittaessa.",
            ),
        ],
        "contact_label": "Yhteystiedot:",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Kielivalinta",
    },
    "sv": {
        "title": "Lightfeet Apps – Appar för iPhone och iPad",
        "desc": "Fokuserade, omsorgsfullt skapade appar för iPhone och iPad från Lightfeet Apps: WakeUp och PlusMinus.",
        "canonical": f"{BASE_URL}/sv/",
        "heading": "Lightfeet Apps",
        "tagline": "Fokuserade, omsorgsfullt skapade appar för iPhone och iPad.",
        "hero_sub": "Oberoende nyttoappar byggda direkt för iOS och iPadOS &mdash; skapade för att ge klarhet i vardagens planer och ekonomi med respekt för din integritet.",
        "apps_aria": "Appar",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "../assets/icons/wakeup-icon.webp",
                "summary": "Flexibelt alarm för ändrade planer. Hoppa över, justera en gång eller pausa återkommande alarm utan att ändra ditt vanliga schema.",
                "highlights": [
                    "Tillförlitliga systemalarm med Apples AlarmKit och Live-aktiviteter",
                    "Snabbjustering, Hoppa över nästa och schemalagd paus utan att ändra rutinen",
                    "Kategorier, redigering av flera alarm, nedräkning och egna larmljud",
                ],
                "primary_href": "../wakeup/sv/marketing.html",
                "primary_label": "Om WakeUp",
                "previews": [
                    "../wakeup/images/sv/iphone/01-dismiss.webp",
                    "../wakeup/images/sv/iphone/03-time-dial.webp",
                ],
                "preview_aria": "Visa skärmbilder och mer om WakeUp",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-beta",
                "beta_note": "Begränsat publikt test (upp till 100 testare) &middot; iPhone och iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../wakeup/sv/faq.html", "FAQ"),
                    ("../wakeup/sv/", "Support"),
                    ("../wakeup/sv/privacy.html", "Integritetspolicy"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "../assets/icons/plusminus-icon.webp",
                "summary": "Lokal månadsbudget på din enhet. Se med en blick vad du har kvar att spendera just nu &mdash; utan att logga varje köp. Kom igång manuellt eller från bankens CSV-fil.",
                "highlights": [
                    "Beräkning av Kvar att spendera i realtid fram till nästa lön inklusive kassaflödets flaskhalsar",
                    "Valfri skulduppföljning med kopplade betalningar, betalningsjämförelse och plananalys över 17 kategorier",
                    "Lokal CSV-import från bank med förhandsvisning, daglig matbudgetfördelning, skydd mot dubbelavdrag och Filer-kopior",
                ],
                "primary_href": "../plusminus/sv/marketing.html",
                "primary_label": "Om PlusMinus",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-beta",
                "beta_note": "Begränsat publikt test (upp till 100 testare) &middot; iPhone och iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../plusminus/sv/faq.html", "FAQ"),
                    ("../plusminus/sv/", "Support"),
                    ("../plusminus/sv/privacy.html", "Integritetspolicy"),
                ],
            },
        ],
        "about_title": "Skapade för tydlighet och integritet",
        "about_intro": "Lightfeet Apps utvecklar fokuserade, pålitliga verktyg som löser ett konkret behov utan onödigt krångel eller datainsamling.",
        "pillars": [
            (
                "Byggda för iPhone och iPad",
                "Anpassade för iOS och iPadOS 26&ndash;27 med systemstöd som AlarmKit och Live-aktiviteter, ljust och mörkt läge samt fullt stöd för 6 språk.",
            ),
            (
                "Lokalt och privat i grunden",
                "Din data stannar på enheten. PlusMinus fungerar helt lokalt utan konton eller spårning, och WakeUp lagrar alarm på enheten med valfri analys avstängd som standard.",
            ),
            (
                "Publik beta och direkt support",
                "Båda apparna finns nu i publik TestFlight-beta inför lanseringen på App Store, med utförliga FAQ-guider och direkt e-postsupport.",
            ),
        ],
        "contact_label": "Kontakt:",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Språkval",
    },
    "de": {
        "title": "Lightfeet Apps – Apps für iPhone und iPad",
        "desc": "Fokussierte, sorgfältig gestaltete Apps für iPhone und iPad von Lightfeet Apps: WakeUp und PlusMinus.",
        "canonical": f"{BASE_URL}/de/",
        "heading": "Lightfeet Apps",
        "tagline": "Fokussierte, sorgfältig gestaltete Apps für iPhone und iPad.",
        "hero_sub": "Unabhängige Utility-Apps, nativ entwickelt für iOS und iPadOS &mdash; für klare Alltagsplanung und persönliche Budgets mit Respekt vor deiner Privatsphäre.",
        "apps_aria": "Apps",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "../assets/icons/wakeup-icon.webp",
                "summary": "Flexibler Wecker für wechselnde Pläne. Nächsten Wecker auslassen, einmalig anpassen oder pausieren, ohne deine normale Routine zu verändern.",
                "highlights": [
                    "Zuverlässige Systemwecker mit Apples AlarmKit und Live-Aktivitäten",
                    "Schnellanpassung, Nächsten auslassen und geplante Pause ohne Routineänderung",
                    "Kategorien, Mehrfachbearbeitung, Countdowns und eigene Wecktöne",
                ],
                "primary_href": "../wakeup/de/marketing.html",
                "primary_label": "Über WakeUp",
                "previews": [
                    "../wakeup/images/de/iphone/01-dismiss.webp",
                    "../wakeup/images/de/iphone/03-time-dial.webp",
                ],
                "preview_aria": "WakeUp-Screenshots und Details ansehen",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-Beta",
                "beta_note": "Begrenzter öffentlicher Test (bis zu 100 Tester) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../wakeup/de/faq.html", "FAQ"),
                    ("../wakeup/de/", "Support"),
                    ("../wakeup/de/privacy.html", "Datenschutzerklärung"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "../assets/icons/plusminus-icon.webp",
                "summary": "Lokales Monatsbudget auf deinem Gerät. Sieh auf einen Blick, was jetzt frei verfügbar ist &ndash; ohne jeden Einkauf einzutragen. Starte manuell oder per Bank-CSV.",
                "highlights": [
                    "Live-Berechnung des frei verfügbaren Betrags bis zum nächsten Gehalt inklusive Engpass-Prüfung",
                    "Optionale Schuldenübersicht mit verknüpften Raten, Ratenvergleich und Plan-Analyse über 17 Kategorien",
                    "Lokaler Bank-CSV-Import mit Vorschau, tägliche Essensbudget-Anteilung, Schutz vor Doppelabzug und Dateien-Backups",
                ],
                "primary_href": "../plusminus/de/marketing.html",
                "primary_label": "Über PlusMinus",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "TestFlight-Beta",
                "beta_note": "Begrenzter öffentlicher Test (bis zu 100 Tester) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../plusminus/de/faq.html", "FAQ"),
                    ("../plusminus/de/", "Support"),
                    ("../plusminus/de/privacy.html", "Datenschutzerklärung"),
                ],
            },
        ],
        "about_title": "Entwickelt für Klarheit und Datenschutz",
        "about_intro": "Lightfeet Apps entwickelt fokussierte, verlässliche Werkzeuge für den Alltag &ndash; ohne unnötigen Ballast oder überflüssige Datensammlung.",
        "pillars": [
            (
                "Nativ für iPhone &amp; iPad",
                "Entwickelt für iOS und iPadOS 26&ndash;27 mit Systemfunktionen wie AlarmKit und Live-Aktivitäten, hellem und dunklem Design sowie Unterstützung für 6 Sprachen.",
            ),
            (
                "Lokal und privat",
                "Deine Daten bleiben auf deinem Gerät. PlusMinus arbeitet komplett offline ohne Konten oder Tracking, und WakeUp speichert Wecker lokal mit rein optionaler Analyse.",
            ),
            (
                "Offene Beta &amp; direkter Support",
                "Beide Apps befinden sich vor dem App-Store-Release im öffentlichen TestFlight-Test &ndash; begleitet von ausführlichen FAQs und direktem E-Mail-Support.",
            ),
        ],
        "contact_label": "Kontakt:",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Sprachauswahl",
    },
    "es": {
        "title": "Lightfeet Apps – Apps para iPhone y iPad",
        "desc": "Apps centradas y cuidadas al detalle para iPhone y iPad de Lightfeet Apps: WakeUp y PlusMinus.",
        "canonical": f"{BASE_URL}/es/",
        "heading": "Lightfeet Apps",
        "tagline": "Apps centradas y cuidadas al detalle para iPhone y iPad.",
        "hero_sub": "Utilidades independientes creadas de forma nativa para iOS y iPadOS &mdash; pensadas para organizar tus horarios y tu presupuesto con claridad y privacidad.",
        "apps_aria": "Apps",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "../assets/icons/wakeup-icon.webp",
                "summary": "Despertador flexible para planes que cambian. Omite, ajusta una vez o pausa alarmas recurrentes sin cambiar tu horario habitual.",
                "highlights": [
                    "Alarmas del sistema fiables con AlarmKit de Apple y Actividades en vivo",
                    "Ajuste rápido, Omitir la siguiente y Pausa programada sin alterar tu rutina",
                    "Categorías, edición múltiple de alarmas, cuenta atrás y sonidos propios",
                ],
                "primary_href": "../wakeup/es/marketing.html",
                "primary_label": "Acerca de WakeUp",
                "previews": [
                    "../wakeup/images/es/iphone/01-dismiss.webp",
                    "../wakeup/images/es/iphone/03-time-dial.webp",
                ],
                "preview_aria": "Ver capturas y detalles de WakeUp",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "Beta en TestFlight",
                "beta_note": "Beta pública limitada (hasta 100 participantes) &middot; iPhone y iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../wakeup/es/faq.html", "Preguntas frecuentes"),
                    ("../wakeup/es/", "Soporte"),
                    ("../wakeup/es/privacy.html", "Política de privacidad"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "../assets/icons/plusminus-icon.webp",
                "summary": "Presupuesto mensual local en tu dispositivo. Ve de un vistazo lo que tienes disponible para gastar ahora &mdash; sin registrar cada compra. Configúralo a mano o desde un CSV bancario.",
                "highlights": [
                    "Cálculo en tiempo real de Disponible para gastar hasta el próximo cobro teniendo en cuenta picos de gastos",
                    "Seguimiento opcional de deudas con pagos vinculados, comparación de cuotas y Análisis del plan en 17 categorías",
                    "Importación CSV bancaria local con vista previa, prorrateo diario de comida, protección anti-doble cobro y copias en Archivos",
                ],
                "primary_href": "../plusminus/es/marketing.html",
                "primary_label": "Acerca de PlusMinus",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "Beta en TestFlight",
                "beta_note": "Beta pública limitada (hasta 100 participantes) &middot; iPhone y iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../plusminus/es/faq.html", "Preguntas frecuentes"),
                    ("../plusminus/es/", "Soporte"),
                    ("../plusminus/es/privacy.html", "Política de privacidad"),
                ],
            },
        ],
        "about_title": "Diseñadas con claridad y privacidad",
        "about_intro": "Lightfeet Apps crea herramientas sencillas y fiables para resolver necesidades concretas del día a día, sin complicaciones ni recopilación innecesaria de datos.",
        "pillars": [
            (
                "Nativas para iPhone y iPad",
                "Diseñadas para iOS y iPadOS 26&ndash;27 con integración de AlarmKit y Actividades en vivo, modo claro y oscuro, y soporte completo en 6 idiomas.",
            ),
            (
                "Locales y privadas por defecto",
                "Tus datos permanecen en tu dispositivo. PlusMinus funciona sin conexión, cuentas ni rastreo, y WakeUp guarda tus alarmas localmente con analítica desactivada salvo permiso expreso.",
            ),
            (
                "Beta abierta y soporte directo",
                "Ambas apps están abiertas en beta pública de TestFlight antes de llegar al App Store, con preguntas frecuentes detalladas y soporte directo por correo.",
            ),
        ],
        "contact_label": "Contacto:",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Selección de idioma",
    },
    "fr": {
        "title": "Lightfeet Apps – Apps pour iPhone et iPad",
        "desc": "Des apps ciblées et soigneusement conçues pour iPhone et iPad par Lightfeet Apps : WakeUp et PlusMinus.",
        "canonical": f"{BASE_URL}/fr/",
        "heading": "Lightfeet Apps",
        "tagline": "Des apps ciblées et soigneusement conçues pour iPhone et iPad.",
        "hero_sub": "Des utilitaires indépendants conçus nativement pour iOS et iPadOS &mdash; pensés pour simplifier vos horaires et votre budget avec clarté et respect de la vie privée.",
        "apps_aria": "Applications",
        "apps": [
            {
                "name": "WakeUp",
                "icon_src": "../assets/icons/wakeup-icon.webp",
                "summary": "Réveil flexible pour les imprévus. Ignorez, ajustez une fois ou mettez en pause des alarmes récurrentes sans modifier votre routine habituelle.",
                "highlights": [
                    "Alarmes système fiables avec AlarmKit d’Apple et les Activités en direct",
                    "Ajustement rapide, Ignorer la suivante et Pause programmée sans toucher à vos habitudes",
                    "Catégories, édition groupée d’alarmes, comptes à rebours et sons personnalisés",
                ],
                "primary_href": "../wakeup/fr/marketing.html",
                "primary_label": "À propos de WakeUp",
                "previews": [
                    "../wakeup/images/fr/iphone/01-dismiss.webp",
                    "../wakeup/images/fr/iphone/03-time-dial.webp",
                ],
                "preview_aria": "Voir les captures d’écran et les détails de WakeUp",
                "testflight_href": WAKEUP_TESTFLIGHT_URL,
                "testflight_label": "Bêta TestFlight",
                "beta_note": "Bêta publique limitée (jusqu’à 100 testeurs) &middot; iPhone et iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../wakeup/fr/faq.html", "FAQ"),
                    ("../wakeup/fr/", "Assistance"),
                    ("../wakeup/fr/privacy.html", "Politique de confidentialité"),
                ],
            },
            {
                "name": "PlusMinus",
                "icon_src": "../assets/icons/plusminus-icon.webp",
                "summary": "Budget mensuel local sur votre appareil. Voyez en un coup d’œil ce qui est disponible à dépenser maintenant &mdash; sans noter chaque achat. Configuration manuelle ou via CSV bancaire.",
                "highlights": [
                    "Calcul en temps réel du Disponible à dépenser jusqu’à la prochaine paie selon le point de trésorerie le plus serré",
                    "Suivi facultatif des dettes avec paiements associés, comparaison des mensualités et Analyse du plan sur 17 catégories",
                    "Import CSV bancaire local avec aperçu, prorata quotidien alimentaire, protection anti-double déduction et sauvegardes Fichiers",
                ],
                "primary_href": "../plusminus/fr/marketing.html",
                "primary_label": "À propos de PlusMinus",
                "testflight_href": PLUSMINUS_TESTFLIGHT_URL,
                "testflight_label": "Bêta TestFlight",
                "beta_note": "Bêta publique limitée (jusqu’à 100 testeurs) &middot; iPhone et iPad (iOS/iPadOS 26&ndash;27)",
                "links": [
                    ("../plusminus/fr/faq.html", "FAQ"),
                    ("../plusminus/fr/", "Assistance"),
                    ("../plusminus/fr/privacy.html", "Politique de confidentialité"),
                ],
            },
        ],
        "about_title": "Conçues pour la clarté et la confidentialité",
        "about_intro": "Lightfeet Apps crée des outils ciblés et fiables pour le quotidien, sans complexité superflue ni collecte de données inutile.",
        "pillars": [
            (
                "Natives sur iPhone et iPad",
                "Conçues pour iOS et iPadOS 26&ndash;27 avec AlarmKit et les Activités en direct, les modes clair et sombre, et une prise en charge complète en 6 langues.",
            ),
            (
                "Locales et privées par défaut",
                "Vos données restent sur votre appareil. PlusMinus fonctionne hors ligne sans compte ni suivi, et WakeUp garde les alarmes en local avec des statistiques purement facultatives.",
            ),
            (
                "Bêta ouverte et assistance directe",
                "Les deux apps sont actuellement proposées en bêta publique TestFlight avant leur sortie sur l’App Store, avec des FAQ détaillées et une assistance directe par e-mail.",
            ),
        ],
        "contact_label": "Contact :",
        "copyright": "&copy; 2026 Lightfeet Apps",
        "nav_aria": "Choix de la langue",
    },
}


PLUSMINUS_DATA = {
    "en": {
        "home_href": "../",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "PlusMinus Support – Help & Contact",
            "desc": "Get help with PlusMinus, the local-first budget app for iPhone and iPad, or contact PlusMinus support.",
            "heading": "PlusMinus Support",
            "thank_you": "Thank you for using PlusMinus.",
            "faq_card_title": "Check the FAQ first for quick answers",
            "faq_card_body": "Before sending an email, please check our Frequently Asked Questions (FAQ). You will find clear answers covering Safe to Spend, the difference between Live and Plan, Plan analysis, debt tracking and payment comparison, food budget proration, double-deduction protection, local CSV import, backups, and privacy.",
            "faq_card_action": "Browse Frequently Asked Questions (FAQ)",
            "card_title": "Troubleshooting & Good to know",
            "tips": [
                (
                    "Safe to Spend looks higher or lower than expected:",
                    "Make sure <strong>Balance</strong> matches your current balance, and review unpaid or overdue expenses in <strong>Live</strong>. Scheduled future income before your next primary payday is included automatically, while overdue and due-today income counts once marked received. Tap the info button beside Safe to Spend for the <strong>Spending calculation</strong>, or see <strong>Settings &rarr; Understanding PlusMinus &rarr; How Calculations Work</strong>."
                ),
                (
                    "Avoiding double-deductions when marking expenses paid:",
                    "When you tap <strong>Mark paid</strong>, PlusMinus asks whether to <strong>Subtract from balance</strong> or keep your balance unchanged because <strong>Balance already reflects this</strong>. If you update your balance manually first, quick reconciliation chips let you mark settled expenses without subtracting them twice, and <strong>Undo</strong> lets you reverse a mistake immediately."
                ),
                (
                    "Finding recurring income and bills from a bank CSV file:",
                    "Open <strong>Settings &rarr; Data &amp; Privacy &rarr; Find Income and Bills in CSV</strong> (or choose <strong>Start with CSV Import</strong> during initial setup) to scan 2&ndash;3 complete months of exported bank transactions (up to 2 MB) locally on your device. Check the detected format and sample rows in <strong>CSV Preview</strong>, then review and save only the items you want &mdash; raw transaction history is discarded and your <strong>Balance</strong> is entered separately."
                ),
                (
                    "Tracking debts without double-counting payments:",
                    "Add loans, credit cards, or consumer credit optionally in <strong>Plan &rarr; Debts</strong> and view your remaining balances in <strong>Live</strong>. Linked monthly repayment plans and one-time extra principal payments appear once among your ordinary expenses so debt balances never reduce Safe to Spend twice, and only the principal portion lowers the debt when marked paid. Use <strong>Compare payments</strong> to estimate payoff time, interest, fees, and annual savings without changing your saved budget."
                ),
                (
                    "Backups and moving to another device:",
                    "PlusMinus stores all budget data locally on your device. To move your budget or keep a copy, open <strong>Settings &rarr; Data &amp; Privacy &rarr; Backup &amp; Restore</strong> (or tap <strong>Create Backup</strong> on the reminder in <strong>Plan</strong>) to save a <code>.plusminusbackup</code> file via Files — including your tracked debts and history. You can restore a backup either from Settings or directly via <strong>Restore from Backup</strong> on the welcome screen during initial setup; restoring replaces all current budget data and restores the balance as it was when the backup was created, while keeping your app language and appearance unchanged."
                ),
            ],
            "contact_intro": "If you couldn't find an answer in the FAQ, experience an issue, or would like to share feedback, please contact:",
            "email_label": "Email:",
            "report_tip": "When reporting a problem, it may be helpful to include your device model (iPhone or iPad), iOS version, and a short description of the issue.",
            "about_link": "About PlusMinus",
            "faq_link": "FAQ",
            "privacy_link": "Privacy Policy",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Language selection",
        },
        "faq": {
            "title": "PlusMinus FAQ – Frequently Asked Questions",
            "site_nav_aria": "Site navigation",
            "desc": "Frequently asked questions and guides for PlusMinus on iPhone and iPad: Safe to Spend calculation, Live vs. Plan, Plan analysis, debt tracking and payment comparison, daily food budget proration, double-deduction protection, custom-month expenses, local bank CSV import, backups, privacy, and supported languages.",
            "back_label": "&larr; PlusMinus Support",
            "about_link": "About PlusMinus",
            "privacy_link": "Privacy Policy",
            "heading": "Frequently Asked Questions",
            "subtitle": "Help, calculation rules, and guides for PlusMinus.",
            "toc_title": "On this page",
            "toc_tip": 'Can\'t find what you\'re looking for? <a href="./">Contact PlusMinus Support &rarr;</a>',
            "back_to_top": "&uarr; Back to top",
            "nav_aria": "Language selection",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "How is Safe to Spend calculated?",
                    "intro": "<strong>Live</strong> answers one practical question: <em>How much money can I safely spend right now until my next primary payday?</em> It starts from a clear formula and automatically handles scheduled upcoming income:",
                    "bullets": [
                        "<strong>Balance:</strong> Your manually maintained checking or cash balance right now, shown with a relative last-updated timestamp.",
                        "<strong>Minus unpaid expenses:</strong> Unpaid recurring expenses and one-time expenses due before your next primary payday, plus any overdue unpaid expenses from the immediately preceding pay period.",
                        "<strong>Minus remaining food estimate:</strong> Your estimated remaining food budget for the active cash-flow horizon.",
                        "<strong>Tightest cash-flow point for upcoming income:</strong> Scheduled future income arriving before your next primary payday is checked at each checkpoint and at period end to pick the tightest point, so later expenses don't create false shortages and you never spend money early. See <a href=\"#faq-5\">How does upcoming income affect Safe to Spend?</a> for the full breakdown."
                    ],
                    "note": "<strong>Note:</strong> Monetary amounts round to the nearest cent so displayed lines match the total, while the automatic food estimate rounds up to a whole currency unit. Full calculation rules are available in <strong>Settings &rarr; Understanding PlusMinus &rarr; How Calculations Work</strong>."
                },
                {
                    "question": "What is the difference between Live and Plan?",
                    "intro": "PlusMinus separates day-to-day spending awareness from your long-term monthly baseline across two distinct tabs:",
                    "bullets": [
                        "<strong>Live:</strong> Covers right now until your next primary payday. It starts from your real <strong>Balance</strong>, evaluates unpaid expenses, remaining food, and any future scheduled incomes across the tightest cash-flow point, and tells you your current <strong>Safe to Spend</strong> alongside expandable <strong>Upcoming income</strong>, <strong>Unpaid expenses</strong>, and optional <strong>Debts</strong> lists. You can also tap any income or expense row in Live to edit it directly.",
                        "<strong>Plan:</strong> Shows your steady-state <strong>Left per month</strong> remainder (normalized monthly income minus normalized monthly expenses minus your monthly food budget), completely independent of today's bank balance or payday cycle length. It provides <strong>Plan analysis</strong> (with its <strong>Where your income goes</strong> breakdown across categories and food), collapsible <strong>Recurring Income</strong> and <strong>Debts</strong>, searchable <strong>Recurring Expenses</strong>, and searchable <strong>One-Time Events</strong> with list sorting."
                    ],
                    "note": "<strong>Why both views?</strong> A yearly insurance expense or shorter February pay period affects how much cash you can spend right now in <strong>Live</strong>, while <strong>Plan</strong> tells you whether your normal income covers your regular expenses over time."
                },
                {
                    "question": "How does the Food Budget work, and can I override it for the current period?",
                    "intro": "Instead of tracking every grocery receipt, PlusMinus models food as a single monthly estimate that automatically scales down as payday approaches:",
                    "bullets": [
                        "<strong>Automatic daily proration:</strong> PlusMinus calculates <code>Monthly Food Budget &times; (days remaining until next payday &divide; total days in the current payday cycle)</code>, rounded up to a whole currency unit. Today is included and payday is excluded.",
                        "<strong>Custom period override:</strong> In <strong>Live</strong>, tap <strong>Food estimate</strong> to set a fixed amount for the current period (including zero) if you already bought groceries in bulk or are traveling. Your monthly food budget in <strong>Plan</strong> stays unchanged.",
                        "<strong>Restoring automatic calculation:</strong> Open the <strong>Food estimate</strong> sheet and tap <strong>Restore automatic calculation</strong> at any time, or let it start a fresh reserve automatically on your next primary payday."
                    ],
                    "note": "<strong>Note:</strong> Secondary income dates never reset your food budget — only your <strong>Primary Payday</strong> anchors the cycle and starts a fresh food reserve."
                },
                {
                    "question": "How does PlusMinus prevent deducting the same expense twice?",
                    "intro": "Because you update your balance manually without a bank connection, PlusMinus includes built-in safeguards so paid expenses never reduce Safe to Spend twice:",
                    "bullets": [
                        "<strong>Two-button confirmation on Mark paid:</strong> When marking an expense paid, PlusMinus asks whether to <strong>Subtract [amount] from balance</strong> or keep your balance as-is because <strong>Balance already reflects this</strong> (with smart emphasis if you updated your balance within the last 5 minutes).",
                        "<strong>Quick reconciliation chips:</strong> After a manual balance update, quick chips let you mark recently due expenses as settled without subtracting them from your balance again.",
                        "<strong>Safe Undo:</strong> If you tap the wrong option, tap <strong>Undo</strong> right away to restore the expense and any automatic balance change cleanly."
                    ]
                },
                {
                    "question": "How does upcoming income affect Safe to Spend?",
                    "intro": "PlusMinus supports a single main paycheck, multiple recurring incomes on different dates, and scheduled one-time income:",
                    "bullets": [
                        "<strong>Future scheduled income (automatic cash-flow bottleneck):</strong> Active recurring and one-time income scheduled strictly after today (and after the current cycle's nominal primary payday when weekend shifting applies) and before your next primary payday is automatically factored into <strong>Safe to Spend</strong> via the tightest checkpoint &mdash; preventing false shortages from later expenses while never letting you spend money before it arrives.",
                        "<strong>Clear labels and exact breakdown:</strong> When upcoming income raises Safe to Spend above cash on hand alone, the hero overline updates to <code>SAFE TO SPEND &middot; CONSIDERING UPCOMING INCOME</code> (with a <code>Full-period estimate through &hellip;</code> footnote below when the limiting point ends earlier). Tap the info button for <strong>Spending calculation</strong> to inspect <strong>Income added to this calculation</strong>, <strong>Reserved for expenses before [date]</strong>, and the chronological <strong>After this, before payday</strong> event list.",
                        "<strong>Overdue and due-today income:</strong> Overdue and due-today incomes (both recurring and one-time) are never projected ahead of receipt &mdash; they appear as reminder rows and count only once marked <strong>Received</strong> (or reflected in <strong>Balance</strong>). You can also mark a missed income as <strong>Income cancelled</strong> without altering your balance.",
                        "<strong>No double-counting when received:</strong> Marking an included upcoming income <strong>Received</strong> and adding it to your <strong>Balance</strong> moves it cleanly into your balance without double-counting."
                    ]
                },
                {
                    "question": "How do Custom Months, Yearly, Weekly, Biweekly, and One-Time items work?",
                    "intro": "PlusMinus handles regular expenses, irregular schedules, and one-time entries across <strong>Plan</strong> and <strong>Live</strong>:",
                    "bullets": [
                        "<strong>Plan normalization:</strong> Weekly items normalize via <code>&times; 52 &divide; 12</code>, every 2 weeks via <code>&times; 26 &divide; 12</code>, <strong>Custom Months</strong> (such as January &amp; October or Quarterly presets) via <code>&times; selected months &divide; 12</code>, and yearly items via <code>&divide; 12</code>.",
                        "<strong>Live full deductions:</strong> Yearly and custom-month expenses are deducted in full during the pay period when they fall due. Recurring expenses can also omit a specific due day (<strong>No specific day</strong>) when needed.",
                        "<strong>One-Time items &amp; quick edits:</strong> One-time income and expenses (for example a tax refund or car repair) have an exact date and are excluded from your <strong>Plan</strong> baseline; in <strong>Plan</strong> they live in the searchable <strong>One-Time Events</strong> view with <strong>Open</strong>, <strong>Completed</strong>, and <strong>All</strong> filters. In <strong>Live</strong>, one-time expenses deduct in full when due, future one-time income before next payday enters the <strong>Safe to Spend</strong> cash-flow check without spending it early, and tapping any recurring or one-time row lets you edit it directly."
                    ]
                },
                {
                    "question": "How do categories and Plan analysis work?",
                    "intro": "Categories let you see where your monthly income goes in <strong>Plan</strong>:",
                    "bullets": [
                        "<strong>17 optional categories:</strong> Expenses can be assigned to 17 optional categories such as Housing, Utilities, Subscriptions, Insurance, Loans, Credit Cards &amp; Consumer Credit, and Transport. Category totals reflect planned monthly payments, not remaining debt balances.",
                        "<strong>Plan analysis:</strong> Tap <strong>Plan analysis</strong> below the monthly summary in <strong>Plan</strong> to open <strong>Where your income goes</strong>, comparing active recurring categories (plus Uncategorized and Food Budget) by monthly amount and share of monthly income."
                    ]
                },
                {
                    "question": "How does debt tracking work?",
                    "intro": "Optional debt tracking lets you follow loans, credit cards, and consumer credit alongside your budget without double-counting payments:",
                    "bullets": [
                        "<strong>Optional tracking in Plan &amp; Live:</strong> Add a debt under <strong>Plan &rarr; Debts</strong> in either <strong>Loans</strong> or <strong>Credit Cards &amp; Consumer Credit</strong> with its remaining principal, annual interest rate, optional fixed fee per monthly payment, and optional minimum principal repayment percentage. When you track debts, <strong>Live</strong> also shows a collapsible <strong>Debts</strong> overview (grouped by category) below <strong>Food estimate</strong> without adding extra deductions to Safe to Spend.",
                        "<strong>Linked payments without double-counting:</strong> From a debt's detail view, link up to one monthly repayment plan (<strong>Add Repayment Plan</strong>) and any number of one-time extra principal payments (<strong>Add Extra Principal Payment</strong>). The full payment counts once as an ordinary budget expense, while only the principal portion reduces the debt; one-time extra payments are 100% principal with no interest or fee. You can also tap linked payments in <strong>Live</strong> to edit or pause them (and delete one-time extra payments).",
                        "<strong>Marking paid, editing, and Undo:</strong> When marking a linked monthly payment paid, PlusMinus uses the planned principal by default and lets you adjust the total or principal under <strong>Paid a different amount?</strong>. <strong>Undo</strong> restores the debt principal regardless of your balance choice. Editing a debt's balance, interest rate, fee, or minimum percentage asks whether to <strong>Update Payment</strong> or <strong>Keep Current Payment</strong> for a linked monthly plan, and deleting a debt asks whether to keep or delete its linked expenses.",
                        "<strong>Transparent interest estimates:</strong> Each debt shows monthly and annual <strong>Interest estimates</strong> at its current balance and nominal rate. Interest is never accrued automatically, and manual principal corrections never change your <strong>Balance</strong>."
                    ]
                },
                {
                    "question": "How does Compare payments work for estimating debt payoff?",
                    "intro": "Inside any tracked debt, <strong>Compare payments</strong> lets you test how different monthly payments affect payoff time and total borrowing costs:",
                    "bullets": [
                        "<strong>Three comparison styles:</strong> Switch between <strong>Fixed monthly payment</strong>, <strong>Equal principal</strong>, and <strong>Minimum percentage</strong>. Changing styles only changes the simulation and never converts or edits your saved repayment plan.",
                        "<strong>Payoff time and cost breakdown:</strong> Compare your current plan against a hypothetical payment to see the number of monthly payments, estimated payoff date, total paid, total interest, first-year interest, total fees, combined interest and fees, and combined savings or added costs (including active unsettled future one-time extra payments). Expand <strong>Cost breakdown</strong> and <strong>Calculation assumptions</strong> for full figures.",
                        "<strong>Savings by year:</strong> When both payoff estimates complete, tap the first-year savings row to open <strong>Savings by year</strong> with selectable annual bars, cumulative savings, and an exact year-by-year breakdown.",
                        "<strong>Safe to explore:</strong> Testing payment comparisons is completely read-only and never changes your saved repayment plan, debt balance, or budget."
                    ]
                },
                {
                    "question": "How do Primary Payday and weekend payday shifting work?",
                    "intro": "Your <strong>Primary Payday</strong> in <strong>Settings &rarr; Budget Cycle</strong> anchors your pay cycles and food estimate resets:",
                    "bullets": [
                        "<strong>Days 1–31 with short-month handling:</strong> Choose your main payday from day 1 to 31. In shorter months (such as February or 30-day months), PlusMinus automatically clamps the date to the last day of that month.",
                        "<strong>Weekend shifting:</strong> Turn on <strong>Pay on Friday if payday falls on a weekend</strong> if your employer pays on the preceding Friday whenever the payday falls on Saturday or Sunday.",
                        "<strong>Cycle preview:</strong> In the <strong>Primary Payday</strong> picker, you can preview upcoming effective payday dates before saving."
                    ]
                },
                {
                    "question": "What are Coming Next Period, paying expenses early, and older unsettled expenses?",
                    "intro": "PlusMinus makes it easy to stay ahead of upcoming cycles and keep older periods tidy:",
                    "bullets": [
                        "<strong>Coming Next Period &amp; early payment:</strong> Expand <strong>Coming Next Period</strong> in <strong>Live</strong> to preview expenses due after your next primary payday. If you already paid a next-period expense early, mark it paid there with the same balance consistency check.",
                        "<strong>Older unsettled expenses (Mark older bills skipped):</strong> Unpaid expenses from before the previous cycle (up to 24 months old) are excluded from deducting against your current <strong>Safe to Spend</strong> and surfaced in a non-destructive catch-up banner with <strong>Mark older bills skipped</strong> (without changing your balance)."
                    ]
                },
                {
                    "question": "How does finding income and bills from a bank CSV file work?",
                    "intro": "PlusMinus can scan an exported CSV file of bank transactions locally on your device to help you set up recurring monthly income and bills without connecting to a bank:",
                    "bullets": [
                        "<strong>Where to open it:</strong> Choose <strong>Start with CSV Import</strong> on the welcome screen, or open <strong>Find Income and Bills in CSV</strong> during item setup or under <strong>Settings &rarr; Data &amp; Privacy</strong>.",
                        "<strong>Any bank, up to 2 MB:</strong> Export 2&ndash;3 complete months of transactions from your bank as a CSV file (no bank selection or login required) and confirm that the file amounts match your budget currency (no currency conversion is performed).",
                        "<strong>Interactive CSV Preview &amp; strict validation:</strong> Before analyzing, <strong>CSV Preview</strong> shows up to 10 sample transactions plus whole-file transaction, pending-reservation, zero-amount, and error counts. You can adjust encoding (UTF-8, Windows-1252, UTF-16 LE/BE), separator (semicolon, comma, tab, pipe), header and first transaction rows, column mappings (signed or separate debit/credit columns, fallback name, optional currency), date order, and decimal/thousands separators. Invalid rows are never silently skipped.",
                        "<strong>Review before saving:</strong> PlusMinus suggests consistent monthly patterns with matching transactions as temporary evidence. Each suggestion opens the regular income or expense editor so you can adjust details before saving, duplicates are prevented, saved items start at their next future date, your <strong>Balance</strong> is always entered separately, and all raw CSV data is discarded when you leave."
                    ]
                },
                {
                    "question": "Does PlusMinus connect to my bank, collect analytics, or sync automatically to the cloud?",
                    "intro": "No. PlusMinus is a local-first app without tracking:",
                    "bullets": [
                        "<strong>Stored on your device:</strong> Balances, incomes, expenses, tracked debts, payment history, and preferences stay locally on your iPhone or iPad. Even when you use <strong>Find Income and Bills in CSV</strong>, analysis runs purely on-device and raw transaction history is discarded without being saved.",
                        "<strong>No accounts or bank links:</strong> PlusMinus requires no account and never asks for bank credentials or Open Banking access.",
                        "<strong>Zero tracking or ads:</strong> There are no analytics SDKs, no advertising identifiers, and no automatic cloud sync in the background."
                    ]
                },
                {
                    "question": "How do Backup & Restore and Reset All Data work?",
                    "intro": "You can back up, restore, or erase your local budget data from Settings, from the first-plan reminder in Plan, or restore right on the welcome screen:",
                    "bullets": [
                        "<strong>Create Backup &amp; backup reminder:</strong> Open <strong>Settings &rarr; Data &amp; Privacy &rarr; Backup &amp; Restore</strong> and tap <strong>Create Backup</strong> to export a readable JSON archive (<code>.plusminusbackup</code>, not password-protected) containing your budget, tracked debts, and history to iCloud Drive, local storage, or any location in Files. Once you have at least one active recurring income and expense, <strong>Plan</strong> also shows a non-blocking backup reminder until you create/restore a backup or tap <strong>Dismiss Reminder</strong>.",
                        "<strong>Restore from Backup:</strong> Tap <strong>Restore from Backup</strong> in Settings or directly on the welcome screen during initial setup and select a valid <code>.plusminusbackup</code> file (up to 50 MB). Restoring replaces all current budget data (including debts) and restores the balance from when the backup was created, while keeping your app language and appearance unchanged.",
                        "<strong>Reset All Data:</strong> Under <strong>Settings &rarr; Data &amp; Privacy</strong>, <strong>Reset All Data</strong> uses a two-step confirmation to erase all local budget data (including tracked debts) and preferences on this device (including dismissed reminders and list sort preferences) and return to initial setup with Dark appearance and System Default language. Exported backup files and iOS system backups are not deleted."
                    ]
                },
                {
                    "question": "What languages, currencies, themes, and devices are supported?",
                    "intro": "PlusMinus adapts to your preferred language, currency, and appearance:",
                    "bullets": [
                        "<strong>Languages:</strong> Switchable directly inside <strong>Settings &rarr; Language</strong> between <strong>System Default</strong>, <strong>English</strong>, <strong>Suomi</strong> (Finnish), <strong>Svenska</strong> (Swedish), <strong>Deutsch</strong> (German), <strong>Espa&ntilde;ol</strong> (Spanish), and <strong>Fran&ccedil;ais</strong> (French) without restarting the app.",
                        "<strong>Currencies:</strong> Supports <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD,</strong> and <strong>JPY</strong> under <strong>Settings &rarr; Currency</strong>.",
                        "<strong>Appearance:</strong> Defaults to <strong>Dark</strong>, with <strong>System Default</strong>, <strong>Dark</strong>, and <strong>Light</strong> choices under <strong>Settings &rarr; Appearance</strong>.",
                        "<strong>Supported devices:</strong> Built for iPhone and iPad running <strong>iOS 26 or later</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Monthly Budget & Safe to Spend for iPhone and iPad",
            "desc": "Know what you can safely spend right now without logging every purchase. Local-first budgeting with optional debt tracking and payment comparison, bank CSV setup, payday cycle food proration, Plan analysis, and no bank connections.",
            "canonical": f"{BASE_URL}/plusminus/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "See what you can safely spend right now.",
            "subtitle": "Set your recurring income, recurring expenses, payday, and monthly food budget once — manually or from a bank CSV file. Glance at your balance to see what is available to spend without logging every coffee.",
            "section1_title": "How PlusMinus works",
            "features": [
                ("Live Safe to Spend", "Balance, unpaid expenses, remaining food estimate, and scheduled upcoming income evaluated at the tightest cash-flow point, with a step-by-step calculation breakdown."),
                ("Steady Monthly Plan", "Separate monthly overview normalizing weekly, biweekly, custom-month, and yearly expenses &mdash; with Plan analysis, search, and sorting &mdash; without today's balance getting in the way."),
                ("Debt Tracking", "Track loans, credit cards, and consumer credit with linked monthly repayment plans, one-time extra principal payments, interest estimates, and a Live balance overview without double-counting."),
                ("Compare Payments", "Test Fixed monthly payment, Equal principal, and Minimum percentage payoff scenarios with Savings by year &mdash; without changing your saved budget or plan."),
                ("Bank CSV Import", "Scan 2&ndash;3 months of transactions from any bank's CSV file on-device with live preview and custom format mapping to find recurring income and bills before saving."),
                ("Private & Local-First", "Everything stays on your device. No accounts, no bank logins, no analytics, and no tracking."),
            ],
            "section2_title": "Key features",
            "list_items": [
                "Step-by-step Spending calculation showing exact dates, reserves, upcoming income, and remaining period events",
                "Optional debt tracking for loans, credit cards, and consumer credit with linked monthly and extra principal payments",
                "Compare payments across Fixed monthly payment, Equal principal, and Minimum percentage with Savings by year",
                "Local CSV import (Find Income and Bills in CSV) with CSV Preview, format controls, and explicit review before saving",
                "Automatic daily food estimate with optional custom override for the current period",
                "Double-deduction protection when marking expenses paid or updating your balance",
                "Weekly, biweekly, monthly, custom-month, yearly, and one-time schedules editable from Plan or Live",
                "Plan analysis comparing monthly expenses across 17 categories and food, plus searchable, sortable Plan lists",
                "Weekend payday shifting to Friday, short-month handling, and Coming Next Period preview",
                "Manual backup and restore via Files (including on initial setup), 6 languages, 10 currencies, and Dark/Light Mode",
            ],
            "closing_title": "Coming to the App Store",
            "closing_body": "PlusMinus is designed for iPhone and iPad and is being prepared for release.",
            "testflight_btn": "Try via TestFlight",
            "beta_note": "Limited public beta (up to 100 testers) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "FAQ",
            "privacy_btn": "Privacy Policy",
            "support_btn": "Support",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Language selection",
            "featureList": [
                "Live Safe to Spend calculation until next primary payday with multi-income and one-time cash-flow bottleneck",
                "Optional debt tracking with linked monthly repayment plans, extra principal payments, and interest estimates",
                "Compare payments payoff simulator (Fixed monthly payment, Equal principal, Minimum percentage) with Savings by year",
                "Local bank CSV import (Find Income and Bills in CSV) with interactive CSV Preview and explicit review",
                "Normalized Target Monthly Budget plan and Plan analysis across 17 expense categories",
                "Automatic daily food budget proration with custom override",
                "Two-button double-deduction prevention when marking expenses paid",
                "Custom-month, yearly, weekly, biweekly, and one-time schedules",
                "Local-first storage with manual backup and restore via Files",
            ],
        },
        "privacy": {
            "title": "PlusMinus Privacy Policy",
            "desc": "Read the PlusMinus privacy policy: local-first budgeting on your device with no accounts, analytics, bank connections, or tracking.",
            "heading": "Privacy Policy for PlusMinus",
            "last_updated": "Last updated: December 5, 2026",
            "sections": [
                (
                    "Data on Your Device",
                    [
                        "PlusMinus is a local-first budgeting app. Your budget is not sent to the developer.",
                        "Balances, income, expenses, tracked debts, payment history, and budget settings are stored locally on your device. Language, appearance, list sort choices, and dismissed reminders are saved as local preferences.",
                    ],
                ),
                (
                    "Tracking and Data Collection",
                    [
                        "PlusMinus has no accounts, advertising, analytics, bank connections, or automatic cloud sync. The app does not collect personal data or track you across apps or websites.",
                    ],
                ),
                (
                    "Backups and Files",
                    [
                        "Creating a backup exports your budget, tracked debts, and payment history to the location you choose in Files. Backup files are readable and are not password protected. If you choose iCloud Drive or another provider, that provider stores the file under its own terms and privacy policy.",
                        "Your device's system backups may also include app data, depending on your Apple backup settings. PlusMinus does not control those backups.",
                    ],
                ),
                (
                    "Deleting Your Data",
                    [
                        "Use <strong>Reset All Data</strong> in <strong>Settings &rarr; Data &amp; Privacy</strong> to erase the budget and preferences stored by PlusMinus on this device. Exported files and system backups are not deleted; manage those separately in Files or your device's backup settings.",
                    ],
                ),
                (
                    "Children's Privacy",
                    [
                        "PlusMinus does not collect personal information from children or any other users.",
                    ],
                ),
                (
                    "Changes to This Privacy Policy",
                    [
                        "This Privacy Policy may be updated if the functionality or data practices of PlusMinus change. Any updates will be published on this page.",
                    ],
                ),
            ],
            "contact_heading": "Contact",
            "contact_intro": "If you have questions about this Privacy Policy, please contact:",
            "about_link": "About PlusMinus",
            "faq_link": "FAQ",
            "support_link": "PlusMinus Support",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Language selection",
        },
    },
    "fi": {
        "home_href": "../../fi/",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "PlusMinus-tuki – Ohjeet ja yhteystiedot",
            "desc": "Hanki apua PlusMinus-budjettisovellukseen iPhonella ja iPadilla tai ota yhteyttä PlusMinus-tukeen.",
            "heading": "PlusMinus-tuki",
            "thank_you": "Kiitos, että käytät PlusMinusta.",
            "faq_card_title": "Katso ensin usein kysytyt kysymykset (UKK)",
            "faq_card_body": "Ennen sähköpostin lähettämistä suosittelemme tutustumaan usein kysyttyihin kysymyksiin. Löydät sieltä selkeät ohjeet aiheista Käytettävissä nyt -laskenta, Tilanne- ja Kuukausi-näkymien erot, suunnitelman analyysi, velkojen seuranta ja maksuerien vertailu, ruokabudjetin suhteutus, kaksoisvähennysten esto, paikallinen CSV-tuonti, varmuuskopiot ja tietosuoja.",
            "faq_card_action": "Selaa usein kysyttyjä kysymyksiä (UKK)",
            "card_title": "Vianmääritys ja hyvä tietää",
            "tips": [
                (
                    "Käytettävissä nyt -summa näyttää odotettua suuremmalta tai pienemmältä:",
                    "Varmista, että <strong>Saldo</strong> vastaa tämänhetkistä saldoasi, ja tarkista maksamattomat tai myöhässä olevat menot <strong>Tilanne</strong>-näkymästä. Ennen seuraavaa pääpalkkapäivää tulevat ajastetut tulot huomioidaan automaattisesti, kun taas myöhässä olevat ja tänään erääntyvät tulot lasketaan mukaan vasta saaduksi kuittaamisen jälkeen. Avaa tarkka <strong>Käyttövaran laskelma</strong> summan vieressä olevasta infopainikkeesta tai katso säännöt kohdasta <strong>Asetukset &rarr; Tietoa laskennasta &rarr; Miten laskenta toimii</strong>."
                ),
                (
                    "Kaksoisvähennysten estäminen menoja kuitattaessa:",
                    "Kun napautat menossa <strong>Merkitse maksetuksi</strong>, PlusMinus kysyy, haluatko <strong>Vähentää saldosta</strong> vai pitää saldon ennallaan, koska <strong>Saldo sisältää tämän jo</strong>. Jos päivität saldosi ensin käsin, voit kuitata menot pikavalinnoilla muuttamatta saldoa uudelleen, ja <strong>Kumoa</strong>-painikkeella perut valinnan heti."
                ),
                (
                    "Toistuvien tulojen ja laskujen etsiminen pankin CSV-tiedostosta:",
                    "Avaa <strong>Asetukset &rarr; Tiedot ja yksityisyys &rarr; Etsi tulot ja laskut CSV-tiedostosta</strong> (tai valitse aloituksessa <strong>Aloita CSV-tuonnilla</strong>), niin voit tarkistaa 2&ndash;3 täyden kuukauden tilitapahtumat (enintään 2 Mt) paikallisesti laitteellasi. Tarkista tunnistettu muoto ja esimerkkirivit <strong>CSV-esikatselussa</strong> ja tallenna vain haluamasi erät &mdash; raakatapahtumia ei tallenneta ja <strong>Saldo</strong> syötetään erikseen."
                ),
                (
                    "Velkojen seuranta ilman maksuerien tuplavähennystä:",
                    "Lisää lainat, luottokortit tai kulutusluotot halutessasi kohdassa <strong>Kuukausi &rarr; Velat</strong> ja seuraa jäljellä olevia saldoja myös <strong>Tilanne</strong>-näkymässä. Velkaan liitetyt kuukausittaiset takaisinmaksusuunnitelmat ja ylimääräiset lyhennykset näkyvät menoissa yhden kerran, joten velkasaldot eivät vähennä Käytettävissä nyt -summaa kahteen kertaan, ja vain pääoman lyhennys pienentää velkaa maksetuksi merkittäessä. <strong>Vertaa maksueriä</strong> arvioi maksuajan, korot, kulut ja vuosittaiset säästöt muuttamatta tallennettua budjettiasi."
                ),
                (
                    "Varmuuskopiointi ja siirtäminen toiselle laitteelle:",
                    "PlusMinus tallentaa budjettitiedot paikallisesti laitteellesi. Voit tallentaa kopion tai siirtää tiedot avaamalla <strong>Asetukset &rarr; Tiedot ja yksityisyys &rarr; Varmuuskopiointi ja palautus</strong> (tai napauttamalla <strong>Luo varmuuskopio</strong> <strong>Kuukausi</strong>-näkymän muistutuksesta) ja tallentamalla <code>.plusminusbackup</code>-tiedoston Tiedostot-apin kautta &mdash; mukana myös seuratut velat ja niiden historia. Voit palauttaa varmuuskopion Asetuksista tai suoraan aloitusnäytön kohdasta <strong>Palauta varmuuskopiosta</strong>. Palauttaminen korvaa nykyiset budjettitiedot ja palauttaa saldon varmuuskopion luontihetken tilaan muuttamatta sovelluksen kieltä tai ulkoasua."
                ),
            ],
            "contact_intro": "Jos et löytänyt vastausta UKK-osiosta, kohtaat ongelman tai haluat antaa palautetta, ota yhteyttä:",
            "email_label": "Sähköposti:",
            "report_tip": "Ongelmatilanteesta ilmoittaessa on hyödyllistä mainita laitemalli (iPhone tai iPad), iOS-versio ja lyhyt kuvaus ongelmasta.",
            "about_link": "Tietoa PlusMinusista",
            "faq_link": "UKK",
            "privacy_link": "Tietosuojaseloste",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Kielivalinta",
        },
        "faq": {
            "title": "PlusMinus UKK – Usein kysytyt kysymykset",
            "desc": "Usein kysyttyjä kysymyksiä ja ohjeita PlusMinus-sovellukseen iPhonella ja iPadilla: Käytettävissä nyt -laskenta, Tilanne ja Kuukausi, suunnitelman analyysi, velkojen seuranta ja maksuerien vertailu, ruokabudjetin suhteutus, kaksoisvähennysten esto, paikallinen CSV-tuonti, varmuuskopiot, tietosuoja ja tuetut kielet.",
            "back_label": "&larr; PlusMinus-tuki",
            "site_nav_aria": "Sivuston navigaatio",
            "about_link": "Tietoa PlusMinusista",
            "privacy_link": "Tietosuojaseloste",
            "heading": "Usein kysytyt kysymykset",
            "subtitle": "Ohjeita, laskentasääntöjä ja vinkkejä PlusMinusin käyttöön.",
            "toc_title": "Aiheet tällä sivulla",
            "toc_tip": 'Etkö löytänyt vastausta kysymykseesi? <a href="./">Ota yhteyttä PlusMinus-tukeen &rarr;</a>',
            "back_to_top": "&uarr; Takaisin alkuun",
            "nav_aria": "Kielivalinta",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "Miten Käytettävissä nyt -summa lasketaan?",
                    "intro": "<strong>Tilanne</strong>-näkymä vastaa yhteen arjen tärkeimpään kysymykseen: <em>Paljonko voin turvallisesti käyttää juuri nyt ennen seuraavaa pääpalkkapäivää?</em> Laskelma lähtee selkeästä kaavasta ja mukautuu automaattisesti myös tuleviin tuloihin:",
                    "bullets": [
                        "<strong>Saldo:</strong> Käsin päivittämäsi tilin tai käteisen saldo tällä hetkellä, näkyvissä olevan päivitysajankohdan kanssa.",
                        "<strong>Miinus maksamattomat menot:</strong> Kaikki ennen seuraavaa pääpalkkapäivää erääntyvät maksamattomat toistuvat menot ja kertaluontoiset menot sekä edelliseltä jaksolta maksamatta jääneet menot.",
                        "<strong>Miinus arvioitu jäljellä oleva ruoka-arvio:</strong> Aktiivisen tarkastelujakson jäljellä oleville päiville suhteutettu ruokabudjetti.",
                        "<strong>Tiukin kassavirtakohta tulevilla tuloilla:</strong> Ennen seuraavaa pääpalkkapäivää tulevat ajastetut tulot tarkistetaan ennen kutakin tulopäivää ja jakson lopussa, ja laskelma valitsee tiukimman kohdan. Näin myöhemmät menot eivät aiheuta turhaa vajetta, eikä rahaa käytetä etukäteen. Katso tarkempi erittely kohdasta <a href=\"#faq-5\">Miten tulevat tulot vaikuttavat Käytettävissä nyt -summaan?</a>."
                    ],
                    "note": "<strong>Huomio:</strong> Rahasummat pyöristetään lähimpään senttiin niin, että rivit täsmäävät loppusummaan, ja automaattinen ruoka-arvio pyöristetään ylöspäin kokonaisiin rahayksiköihin. Kaikki laskentasäännöt löytyvät kohdasta <strong>Asetukset &rarr; Tietoa laskennasta &rarr; Miten laskenta toimii</strong>."
                },
                {
                    "question": "Mitä eroa on Tilanne- ja Kuukausi-näkymillä?",
                    "intro": "PlusMinus erottaa arjen käyttövaran ja pitkän aikavälin kuukausitasapainon kahdeksi selkeäksi välilehdeksi:",
                    "bullets": [
                        "<strong>Tilanne:</strong> Näyttää tilanteen juuri nyt seuraavaan pääpalkkapäivään saakka. Se lähtee todellisesta <strong>Saldosta</strong>, tarkastelee tällä jaksolla erääntyvät maksamattomat menot, jäljellä olevan ruoka-arvion ja tulevat ajastetut tulot tiukimman kassavirtakohdan mukaan ja kertoo paljonko on <strong>Käytettävissä nyt</strong> laajennettavien <strong>Tulevat tulot</strong>-, <strong>Maksamattomat menot</strong>- ja valinnaisen <strong>Velat</strong>-osion rinnalla. Voit myös muokata tuloja ja menoja suoraan napauttamalla niitä Tilanne-näkymässä.",
                        "<strong>Kuukausi:</strong> Näyttää tasatun kuukausitasapainon (<strong>Kuukaudessa jäljellä</strong>: tasatut kuukausitulot miinus tasatut kuukausimenot miinus kuukauden ruokabudjetti) täysin riippumattomana tämän päivän pankkisaldosta. Näkymästä löytyvät <strong>Suunnitelman analyysi</strong> (jonka <strong>Mihin tulosi menevät</strong> -erittely vertailee kategorioita ja ruokabudjettia), laajennettavat <strong>Toistuvat tulot</strong> ja <strong>Velat</strong>, haettavat <strong>Toistuvat menot</strong> sekä haettavat <strong>Kertaluontoiset tapahtumat</strong> lajitteluvaihtoehtoineen."
                    ],
                    "note": "<strong>Miksi kaksi näkymää?</strong> Esimerkiksi kerran vuodessa erääntyvä vakuutus tai lyhyempi palkkajakso vaikuttaa suoraan siihen, paljonko rahaa on käytettävissä nyt <strong>Tilanne</strong>-näkymässä, kun taas <strong>Kuukausi</strong> kertoo, riittävätkö normaalitulosi kattamaan säännölliset kulusi."
                },
                {
                    "question": "Miten ruokabudjetti toimii, ja voinko asettaa sille oman arvion?",
                    "intro": "Yksittäisten kauppaostosten tai kuittien kirjaamisen sijaan PlusMinus mallintaa ruokakulut yhtenä kuukausiarviona, joka pienenee automaattisesti palkkapäivän lähestyessä:",
                    "bullets": [
                        "<strong>Automaattinen päiväkohtainen suhteutus:</strong> PlusMinus laskee kaavalla <code>Kuukauden ruokabudjetti &times; (päiviä jäljellä seuraavaan palkkapäivään &divide; palkkajakson kokonaispäivät)</code> ja pyöristää tuloksen ylöspäin kokonaisiin rahayksiköihin. Tämä päivä lasketaan mukaan, palkkapäivää ei.",
                        "<strong>Oma arvio tälle jaksolle:</strong> Napauta <strong>Tilanne</strong>-näkymässä <strong>Ruoka-arvio</strong>-kohtaa ja aseta tälle jaksolle kiinteä summa (tarvittaessa nolla), jos olet esimerkiksi tehnyt ruokaostokset etukäteen tai olet matkalla. <strong>Kuukausi</strong>-näkymän kuukausibudjetti ei muutu.",
                        "<strong>Automaattisen laskennan palauttaminen:</strong> Voit palauttaa automaattisen laskennan milloin tahansa valinnasta <strong>Palauta automaattinen laskenta</strong>, tai antaa uuden ruokavarauksen alkaa automaattisesti seuraavana pääpalkkapäivänä."
                    ],
                    "note": "<strong>Huomio:</strong> Muiden tulojen maksupäivät eivät koskaan nollaa ruokabudjettia — vain <strong>Pääpalkkapäivä</strong> määrittää palkkajakson ja aloittaa uuden ruoka-arvion."
                },
                {
                    "question": "Miten PlusMinus estää saman menon vähentämisen kahteen kertaan?",
                    "intro": "Koska päivität saldosi itse ilman pankkiyhteyttä, PlusMinusissa on sisäänrakennettu suojaus kaksoisvähennyksiä vastaan:",
                    "bullets": [
                        "<strong>Kahden vaihtoehdon vahvistus:</strong> Kun merkitset menon maksetuksi (<strong>Merkitse maksetuksi</strong>), sovellus kysyy, vähennetäänkö summa saldosta (<strong>Vähennä [summa] saldosta</strong>) vai näkyykö se jo saldossa (<strong>Saldo sisältää tämän jo</strong>). Jos olet päivittänyt saldosi viimeisen 5 minuutin aikana, sovellus korostaa valmiiksi jälkimmäistä vaihtoehtoa.",
                        "<strong>Pikakuittaus saldopäivityksen jälkeen:</strong> Kun päivität saldosi käsin, näkyviin tulevilla pikavalinnoilla voit kuitata erääntyneitä menoja maksetuiksi muuttamatta saldoa uudelleen.",
                        "<strong>Helppo peruminen:</strong> Jos valitset vahingossa väärän vaihtoehdon, napauta heti <strong>Kumoa</strong> palauttaaksesi menon ja saldomuutoksen."
                    ]
                },
                {
                    "question": "Miten tulevat tulot vaikuttavat Käytettävissä nyt -summaan?",
                    "intro": "PlusMinus tukee sekä yhtä pääpalkkaa, useita eri päivinä saapuvia säännöllisiä tuloja että ajastettuja kertaluontoisia tuloja:",
                    "bullets": [
                        "<strong>Tulevat ajastetut tulot (automaattinen kassavirtapullonkaula):</strong> Aktiiviset säännölliset ja kertaluontoiset tulot, joiden maksupäivä on aidosti tulevaisuudessa (tämän päivän sekä viikonloppusiirron mahdollisen nimellisen palkkapäivän jälkeen) ennen seuraavaa pääpalkkapäivää, huomioidaan automaattisesti tiukimman kassavirtakohdan kautta. Näin jakson loppupuolen menot eivät aiheuta turhaa miinusta, mutta tulevaa tuloa ei voi koskaan kuluttaa etukäteen.",
                        "<strong>Selkeä otsake ja täsmäävä erittely:</strong> Kun tulevat tulot nostavat summaa pelkkään käteispohjaan verrattuna, päänäytön otsake tarkentuu muotoon <code>KÄYTETTÄVISSÄ &middot; TULEVAT TULOT HUOMIOITU</code> (ja alla näkyy tarvittaessa <code>Koko jakson arvio [päivämäärä] asti</code>). Infopainikkeesta avautuva <strong>Käyttövaran laskelma</strong> näyttää <strong>Laskelmaan lisättävät tulot</strong>, kohdan <strong>Menoihin varattu ennen [päivämäärä]</strong> sekä kronologisen <strong>Tämän jälkeen, ennen palkkapäivää</strong> -tapahtumalistauksen.",
                        "<strong>Myöhässä olevat ja tänään erääntyvät tulot:</strong> Myöhässä olevia tai tänään odotettuja tuloja (sekä säännöllisiä että kertaluontoisia) ei koskaan lasketa ennakkoon — ne näkyvät muistutuslistalla ja vaikuttavat vasta, kun kuittaat ne <strong>Saatu</strong>-napilla (tai päivität saldon). Saamatta jääneen tulon voi myös merkitä <strong>Tulo peruuntui</strong> -valinnalla ilman saldomuutosta.",
                        "<strong>Ei tuplalaskentaa kuittaamisen yhteydessä:</strong> Kun kuittaat mukana olleen tulevan tulon saaduksi ja lisäät sen <strong>Saldoon</strong>, summa siirtyy siististi saldoon ilman kaksinkertaista laskentaa."
                    ]
                },
                {
                    "question": "Miten valitut kuukaudet, vuosittaiset, viikoittaiset ja kertaluontoiset erät toimivat?",
                    "intro": "PlusMinus käsittelee säännölliset, harvemmin toistuvat ja kertaluontoiset erät erikseen <strong>Kuukausi</strong>- ja <strong>Tilanne</strong>-näkymissä:",
                    "bullets": [
                        "<strong>Kuukausitasaus (Kuukausi-välilehti):</strong> Viikoittaiset erät tasataan kertoimella <code>&times; 52 &divide; 12</code>, joka 2. viikko toistuvat <code>&times; 26 &divide; 12</code>, <strong>Valitut kuukaudet</strong> (esim. tammi- ja lokakuu tai neljännesvuosi) kertoimella <code>&times; valitut kuukaudet &divide; 12</code> ja vuosittaiset <code>&divide; 12</code>.",
                        "<strong>Täysi vähennys Tilanne-näkymässä:</strong> Vuosittaiset ja valittujen kuukausien menot vähennetään täysimääräisinä sen palkkajakson käyttövarasta, jonka aikana ne erääntyvät. Toistuville menoille voi halutessa valita myös <strong>Ei tarkkaa päivää</strong>.",
                        "<strong>Kertaluontoiset tulot ja menot sekä pikamuokkaus:</strong> Kertaluontoisilla erillä (esim. veronpalautus tai yksittäinen hankinta) on tarkka päivämäärä, eivätkä ne kuulu tasattuun <strong>Kuukausi</strong>-suunnitelmaan; <strong>Kuukausi</strong>-näkymässä ne hallitaan haettavassa <strong>Kertaluontoiset tapahtumat</strong> -näkymässä (<strong>Avoimet</strong>-, <strong>Käsitellyt</strong>- ja <strong>Kaikki</strong>-suodattimilla). <strong>Tilanne</strong>-näkymässä kertaluontoiset menot vähennetään erääntyessään, tulevat kertaluontoiset tulot huomioidaan kassavirtatarkistuksessa ilman etukäteiskulutusta, ja mitä tahansa tuloa tai menoa voi muokata suoraan riviä napauttamalla."
                    ]
                },
                {
                    "question": "Miten kategoriat ja Suunnitelman analyysi toimivat?",
                    "intro": "Kategorioiden avulla näet <strong>Kuukausi</strong>-välilehdellä, mihin kuukausittaiset tulosi jakautuvat:",
                    "bullets": [
                        "<strong>17 valinnaista kategoriaa:</strong> Menoille voi valita kategorian 17 vaihtoehdosta, kuten Asuminen, Sähkö &amp; vesi, Tilaukset, Vakuutukset, Lainat, Luottokortit ja kulutusluotot sekä Liikenne. Kategoriaerittely kuvaa suunniteltuja kuukausieriä, ei jäljellä olevia velkasaldoja.",
                        "<strong>Suunnitelman analyysi:</strong> Napauta <strong>Suunnitelman analyysi</strong> -riviä kuukausiyhteenvedon alta avataksesi <strong>Mihin tulosi menevät</strong> -erittelyn, joka vertailee aktiivisten toistuvien menojen kategorioita (sekä luokittelemattomia menoja ja ruokabudjettia) kuukausisummien ja tulo-osuuksien mukaan."
                    ]
                },
                {
                    "question": "Miten velkojen seuranta toimii?",
                    "intro": "Valinnaisen velkojen seurannan avulla voit seurata lainoja, luottokortteja ja kulutusluottoja budjettisi osana ilman maksuerien tuplalaskentaa:",
                    "bullets": [
                        "<strong>Valinnainen seuranta Kuukausi- ja Tilanne-näkymissä:</strong> Lisää velka kohdassa <strong>Kuukausi &rarr; Velat</strong> kategoriaan <strong>Lainat</strong> tai <strong>Luottokortit ja kulutusluotot</strong> ja syötä jäljellä oleva pääoma, vuotuinen nimelliskorko, valinnainen kiinteä kuukausikulu sekä valinnainen minimilyhennysprosentti. Kun seuraat velkoja, <strong>Tilanne</strong>-näkymässä näkyy lisäksi <strong>Ruoka-arvion</strong> alla laajennettava <strong>Velat</strong>-yhteenveto kategorioittain ilman ylimääräisiä vähennyksiä Käytettävissä nyt -summaan.",
                        "<strong>Velkaan liitetyt maksut ilman tuplalaskentaa:</strong> Velan tiedoista voit liittää enintään yhden kuukausittaisen takaisinmaksusuunnitelman (<strong>Lisää takaisinmaksusuunnitelma</strong>) sekä rajattomasti kertaluontoisia ylimääräisiä lyhennyksiä (<strong>Lisää ylimääräinen lyhennys</strong>). Koko maksuerä lasketaan kerran tavallisena budjettimenona, kun taas vain pääoman lyhennys pienentää velkaa; ylimääräinen lyhennys on 100 % pääomaa ilman korkoa tai kuluja. Liitettyjä maksuja voi muokata tai keskeyttää myös napauttamalla niitä <strong>Tilanne</strong>-näkymässä (ja kertaluontoisen ylimääräisen lyhennyksen voi poistaa sieltäkin).",
                        "<strong>Maksetuksi kuittaus, muokkaus ja Kumoa:</strong> Kun merkitset velkaan liitetyn kuukausierän maksetuksi, sovellus käyttää oletuksena suunniteltua lyhennystä, ja <strong>Maksoitko eri summan?</strong> -osiossa voit säätää sekä kokonaissummaa että lyhennystä. <strong>Kumoa</strong> palauttaa velan pääoman riippumatta saldovalinnastasi. Kun muokkaat velan saldoa, korkoa, kulua tai minimiprosenttia, sovellus kysyy, haluatko valita <strong>Päivitä maksuerä</strong> vai <strong>Säilytä nykyinen maksuerä</strong>; velkaa poistaessasi voit valita, säilytetäänkö vai poistetaanko siihen liitetyt menot.",
                        "<strong>Selkeät korkoarviot:</strong> Velan tiedoissa näkyvät kuukausittaiset ja vuosittaiset <strong>Korkoarviot</strong> nykyisellä pääomalla ja korolla. Korkoa ei kerrytetä automaattisesti, eivätkä manuaaliset pääomakorjaukset muuta <strong>Saldoasi</strong>."
                    ]
                },
                {
                    "question": "Miten Vertaa maksueriä toimii velan takaisinmaksun arvioinnissa?",
                    "intro": "Minkä tahansa seuratun velan tiedoista avautuvalla <strong>Vertaa maksueriä</strong> -työkalulla voit testata, miten eri maksuerät vaikuttavat maksuaikaan sekä korkoihin ja kuluihin:",
                    "bullets": [
                        "<strong>Kolme lyhennystapaa:</strong> Vaihda vapaasti vaihtoehtojen <strong>Kiinteä kuukausierä</strong>, <strong>Tasalyhennys</strong> ja <strong>Minimiprosentti</strong> välillä. Lyhennystavan valinta vaikuttaa vain vertailuun eikä muuta tallennettua takaisinmaksusuunnitelmaasi.",
                        "<strong>Maksuaika ja kuluerittely:</strong> Vertaa nykyistä suunnitelmaasi kokeiltavaan summaan ja näe maksuerien määrä, arvioitu maksuvalmistumispäivä, maksettu yhteensä, korot yhteensä, ensimmäisen 12 kuukauden korot, kulut yhteensä, korot ja kulut yhteensä sekä säästö tai lisäkustannus (mukaan lukien tulevat maksamattomat ylimääräiset lyhennykset). Tarkemmat luvut löytyvät osioista <strong>Kuluerittely</strong> ja <strong>Laskelman oletukset</strong>.",
                        "<strong>Säästöt vuosittain:</strong> Kun molemmat arviot valmistuvat, napauta ensimmäisen vuoden säästöriviä avataksesi <strong>Säästöt vuosittain</strong> -näkymän valittavine vuosipylväineen, kumulatiivisine säästöineen ja tarkan vuosierittelyn.",
                        "<strong>Turvallinen kokeilla:</strong> Vertailut ovat täysin suuntaa-antavia eivätkä koskaan muuta tallennettua takaisinmaksusuunnitelmaasi, velkasaldoasi tai budjettiasi."
                    ]
                },
                {
                    "question": "Miten Pääpalkkapäivä ja viikonloppujen siirto toimivat?",
                    "intro": "Kohdasta <strong>Asetukset &rarr; Budjettijakso</strong> asetettava <strong>Pääpalkkapäivä</strong> määrittää palkkajakson ja ruoka-arvion alun:",
                    "bullets": [
                        "<strong>Päivät 1–31 ja lyhyet kuukaudet:</strong> Valitse pääpalkkapäivä väliltä 1–31. Lyhyemmissä kuukausissa (kuten helmikuussa tai 30-päiväisissä kuukausissa) päivä siirtyy automaattisesti kuukauden viimeiseen päivään.",
                        "<strong>Siirto perjantaille viikonlopusta:</strong> Ota käyttöön <strong>Palkkapäivä on perjantai, jos se osuu viikonloppuun</strong>, jos palkkasi maksetaan edeltävänä perjantaina palkkapäivän osuessa lauantaille tai sunnuntaille.",
                        "<strong>Seuraavien palkkapäivien esikatselu:</strong> Näet valitsimesta suoraan tulevat todelliset palkkapäivät ennen tallennusta."
                    ]
                },
                {
                    "question": "Mitä tarkoittavat Seuraavalla jaksolla, etukäteen maksaminen ja Merkitse vanhat menot ohitetuiksi?",
                    "intro": "PlusMinus auttaa hallitsemaan myös tulevia ja vanhempia kuitattuja menoja selkeästi:",
                    "bullets": [
                        "<strong>Seuraavalla jaksolla ja etukäteismaksu:</strong> Avaamalla <strong>Seuraavalla jaksolla</strong> -osion <strong>Tilanne</strong>-näkymässä näet seuraavan palkkapäivän jälkeen erääntyvät menot ja voit kuitata ne maksetuksi etukäteen samalla saldotarkistuksella.",
                        "<strong>Vanhemmat kuittaamattomat menot (Merkitse vanhat menot ohitetuiksi):</strong> Edellistä jaksoa vanhemmat maksamattomat menot (enintään 24 kk taaksepäin) jätetään pois nykyisestä Käytettävissä nyt -laskelmasta, ja voit ohittaa ne erillisestä huomautuksesta valinnalla <strong>Merkitse vanhat menot ohitetuiksi</strong> ilman saldomuutosta."
                    ]
                },
                {
                    "question": "Miten toistuvien tulojen ja laskujen etsiminen pankin CSV-tiedostosta toimii?",
                    "intro": "PlusMinus voi lukea pankistasi viedyn tapahtuma-CSV:n paikallisesti laitteellasi ja auttaa löytämään säännölliset kuukausittaiset tulot ja laskut ilman pankkiyhteyttä:",
                    "bullets": [
                        "<strong>Mistä toiminto löytyy:</strong> Valitse käyttöönoton alussa <strong>Aloita CSV-tuonnilla</strong>, tai avaa <strong>Etsi tulot ja laskut CSV-tiedostosta</strong> joko tulojen ja laskujen lisäysvaiheessa tai kohdassa <strong>Asetukset &rarr; Tiedot ja yksityisyys</strong>.",
                        "<strong>Mikä tahansa pankki, enintään 2 Mt:</strong> Vie pankistasi 2&ndash;3 täyden kuukauden tilitapahtumat CSV-tiedostona (erillistä pankkivalintaa tai kirjautumista ei tarvita) ja vahvista, että tiedoston summat ovat budjettivaluutassasi (valuuttamuunnosta ei tehdä).",
                        "<strong>CSV-esikatselu ja tiukka tarkistus:</strong> Ennen ehdotusten muodostamista <strong>CSV-esikatselu</strong> näyttää enintään 10 tulkittua esimerkkiriviä sekä koko tiedoston tapahtuma-, katevaraus-, nollasumma- ja virhemäärät. Voit säätää merkistökoodausta (UTF-8, Windows-1252, UTF-16 LE/BE), erotinmerkkiä (puolipiste, pilkku, sarkain, pystyviiva), otsikko- ja ensimmäistä tapahtumariviä, sarakevalintoja (etumerkillinen summa tai erilliset veloitus-/hyvityssarakkeet, varanimi ja valinnainen valuutta), päivämääräjärjestystä sekä desimaali- ja tuhaterottimia. Virheellisiä rivejä ei ohiteta äänettömästi.",
                        "<strong>Tarkistus ennen tallennusta:</strong> PlusMinus ehdottaa säännöllisesti kuukausittain toistuvia tuloja ja menoja ja näyttää vastaavat tilitapahtumat tilapäisenä perusteena. Jokainen ehdotus avautuu tavallisessa muokkausnäkymässä, jossa voit muokata nimeä, summaa, aikataulua ja kategoriaa ennen tallennusta. Duplikaatit estetään, tallennetut erät alkavat seuraavasta tulevasta maksupäivästä, <strong>Saldo</strong> syötetään erikseen ja kaikki CSV-raakatiedot hävitetään näkymästä poistuttaessa."
                    ]
                },
                {
                    "question": "Yhdistyykö PlusMinus pankkiin, kerääkö se analytiikkaa tai synkronoiko se pilveen?",
                    "intro": "Ei. PlusMinus on paikallisesti laitteella toimiva sovellus ilman seurantaa:",
                    "bullets": [
                        "<strong>Tallennetaan laitteellesi:</strong> Saldot, tulot, menot, seuratut velat, maksuhistoria ja asetukset pysyvät paikallisesti iPhonellasi tai iPadillasi. Myös <strong>Etsi tulot ja laskut CSV-tiedostosta</strong> käsittelee tiedoston pelkästään laitteellasi eikä tallenna tilitapahtumahistoriaa.",
                        "<strong>Ei tilejä eikä pankkitunnuksia:</strong> Sovellus ei vaadi käyttäjätiliä eikä kysy pankkitunnuksia tai pankkiyhteyksiä.",
                        "<strong>Ei seurantaa tai mainoksia:</strong> Sovelluksessa ei ole mainoksia, analytiikka-SDK:ita eikä automaattista pilvisynkronointia taustalla."
                    ]
                },
                {
                    "question": "Miten Varmuuskopiointi ja palautus sekä Nollaa kaikki tiedot toimivat?",
                    "intro": "Voit varmuuskopioida, palauttaa tai poistaa paikalliset budjettitietosi Asetuksista, Kuukausi-näkymän muistutuksesta tai palauttaa suoraan aloitusnäytöltä:",
                    "bullets": [
                        "<strong>Luo varmuuskopio ja muistutus:</strong> Avaa <strong>Asetukset &rarr; Tiedot ja yksityisyys &rarr; Varmuuskopiointi ja palautus</strong> ja napauta <strong>Luo varmuuskopio</strong> tallentaaksesi luettavissa olevan JSON-tiedoston (<code>.plusminusbackup</code>, ei salasanasuojattu), joka sisältää budjettisi, seuratut velat ja historian iCloud Driveen, laitteelle tai muuhun Tiedostot-apin sijaintiin. Kun sinulla on vähintään yksi aktiivinen toistuva tulo ja meno, <strong>Kuukausi</strong>-näkymä näyttää lisäksi huomaamattoman varmuuskopiomuistutuksen, kunnes luot tai palautat varmuuskopion tai napautat <strong>Ohita muistutus</strong>.",
                        "<strong>Palauta varmuuskopiosta:</strong> Valitse <strong>Palauta varmuuskopiosta</strong> Asetuksista tai suoraan käyttöönoton aloitusnäytöltä ja avaa kelvollinen <code>.plusminusbackup</code>-tiedosto (enintään 50 Mt). Palautus korvaa kaikki nykyiset budjettitiedot (mukaan lukien velat) ja palauttaa saldon varmuuskopion luontihetken tilaan. Sovelluksen kieli ja ulkoasu pysyvät ennallaan.",
                        "<strong>Nollaa kaikki tiedot:</strong> Kohdassa <strong>Asetukset &rarr; Tiedot ja yksityisyys &rarr; Nollaa kaikki tiedot</strong> voit poistaa kaikki laitteelle tallennetut budjettitiedot (mukaan lukien velat) ja asetukset (mukaan lukien ohitetut muistutukset ja listojen lajittelut) kaksivaiheisen vahvistuksen jälkeen, jolloin sovellus palaa alkutilaan tummalla ulkoasulla ja järjestelmän oletuskielellä. Vietyjä varmuuskopioita tai laitteen järjestelmävarmuuskopioita ei poisteta."
                    ]
                },
                {
                    "question": "Mitä kieliä, valuuttoja, teemoja ja laitteita tuetaan?",
                    "intro": "PlusMinus mukautuu kieleesi, valuuttaasi ja laitteesi ulkoasuun:",
                    "bullets": [
                        "<strong>Kielet:</strong> Voit vaihtaa kielen suoraan kohdasta <strong>Asetukset &rarr; Kieli</strong> (<strong>Järjestelmän oletus</strong>, <strong>English</strong>, <strong>Suomi</strong>, <strong>Svenska</strong>, <strong>Deutsch</strong>, <strong>Espa&ntilde;ol</strong> tai <strong>Fran&ccedil;ais</strong>) ilman sovelluksen uudelleenkäynnistystä.",
                        "<strong>Valuutat:</strong> Tuettuina ovat <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD</strong> ja <strong>JPY</strong> kohdassa <strong>Asetukset &rarr; Valuutta</strong>.",
                        "<strong>Ulkoasu:</strong> Oletuksena <strong>Tumma</strong>; valittavissa <strong>Järjestelmän oletus</strong>, <strong>Tumma</strong> ja <strong>Vaalea</strong> kohdasta <strong>Asetukset &rarr; Ulkoasu</strong>.",
                        "<strong>Tuetut laitteet:</strong> Suunniteltu iPhonelle ja iPadille, joissa on <strong>iOS 26 tai uudempi</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Kuukausibudjetti ja käyttövara iPhonelle ja iPadille",
            "desc": "Näe yhdellä silmäyksellä, paljonko voit turvallisesti käyttää juuri nyt — ilman jokaisen ostoksen kirjaamista. Paikallinen budjettisovellus valinnaisella velkojen seurannalla, maksuerien vertailulla, CSV-tuonnilla, suunnitelman analyysillä ja ilman pankkiyhteyksiä.",
            "canonical": f"{BASE_URL}/plusminus/fi/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "Näe, paljonko voit turvallisesti käyttää juuri nyt.",
            "subtitle": "Määritä toistuvat tulot, menot, palkkapäivä ja kuukauden ruokabudjetti kerran — käsin tai pankin CSV-tiedostosta. Katso saldosi ja näe, paljonko sinulla on käytettävissä ilman jokaisen kahvin kirjaamista.",
            "section1_title": "Näin PlusMinus toimii",
            "features": [
                ("Käytettävissä juuri nyt", "Saldo, maksamattomat menot, ruoka-arvio ja tulevat ajastetut tulot tiukimman kassavirtakohdan mukaan askel askeleelta eriteltynä."),
                ("Tasainen kuukausisuunnitelma", "Erillinen kuukausinäkymä, joka tasaa viikoittaiset, valittujen kuukausien ja vuosittaiset menot sekä tarjoaa suunnitelman analyysin, haun ja lajittelun ilman että päivän saldo sotkee kokonaiskuvaa."),
                ("Velkojen seuranta", "Seuraa lainoja, luottokortteja ja kulutusluottoja liitetyillä kuukausierillä, ylimääräisillä lyhennyksillä, korkoarvioilla ja Tilanne-yhteenvedolla ilman tuplalaskentaa."),
                ("Vertaa maksueriä", "Vertaile Kiinteä kuukausierä-, Tasalyhennys- ja Minimiprosentti-malleja sekä vuosittaisia säästöjä muuttamatta tallennettua budjettiasi."),
                ("Pankin CSV-tuonti", "Lue 2&ndash;3 kuukauden tilitapahtumat pankkisi CSV-tiedostosta paikallisesti laitteellasi, tarkista esikatselu ja tallenna toistuvat tulot ja laskut ilman pankkitunnuksia."),
                ("Yksityinen ja paikallinen", "Kaikki tiedot pysyvät laitteellasi. Ei käyttäjätilejä, ei pankkiyhteyksiä, ei analytiikkaa eikä seurantaa."),
            ],
            "section2_title": "Keskeiset ominaisuudet",
            "list_items": [
                "Vaiheittainen Käyttövaran laskelma päivämäärineen, varauksineen, tulevine tuloineen ja jakson loppupuolen tapahtumineen",
                "Valinnainen velkojen seuranta lainoille, luottokorteille ja kulutusluotoille liitetyillä kuukausi- ja ylimääräisillä lyhennyksillä",
                "Vertaa maksueriä -työkalu (Kiinteä kuukausierä, Tasalyhennys, Minimiprosentti) ja Säästöt vuosittain -erittely",
                "Paikallinen CSV-tuonti (Etsi tulot ja laskut CSV-tiedostosta) esikatselulla, muotoasetuksilla ja tarkistuksella ennen tallennusta",
                "Automaattinen päiväkohtainen ruoka-arvio sekä oma kiinteä arvio tarvittaessa",
                "Kaksoisvähennysten esto menoja maksetuksi kuitatessa ja saldoa päivittäessä",
                "Viikoittaiset, joka 2. viikko, kuukausittaiset, valittujen kuukausien, vuosittaiset ja kertaluontoiset erät muokattavissa Kuukausi- tai Tilanne-näkymässä",
                "Suunnitelman analyysi 17 menokategorian ja ruokabudjetin kuukausijakaumasta sekä haettavat, lajiteltavat listat",
                "Palkkapäivän siirto perjantaille viikonlopusta, lyhyiden kuukausien käsittely ja Seuraavalla jaksolla -ennakko",
                "Manuaalinen varmuuskopiointi ja palautus Tiedostot-apin kautta (myös käyttöönotossa), 6 kieltä, 10 valuuttaa sekä tumma ja vaalea tila",
            ],
            "closing_title": "Tulossa App Storeen",
            "closing_body": "PlusMinus on suunniteltu iPhonelle ja iPadille ja sitä valmistellaan julkaisuun.",
            "testflight_btn": "Kokeile TestFlightissa",
            "beta_note": "Rajattu julkinen testi (enintään 100 testaajaa) &middot; iPhone ja iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "UKK",
            "privacy_btn": "Tietosuojaseloste",
            "support_btn": "Tuki",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Kielivalinta",
            "featureList": [
                "Käytettävissä nyt -laskenta seuraavaan pääpalkkapäivään sekä toistuvien ja kertaluontoisten tulojen kassavirtatuki",
                "Valinnainen velkojen seuranta liitetyillä kuukausittaisilla takaisinmaksusuunnitelmilla, ylimääräisillä lyhennyksillä ja korkoarvioilla",
                "Vertaa maksueriä -laskuri (Kiinteä kuukausierä, Tasalyhennys, Minimiprosentti) ja Säästöt vuosittain -erittely",
                "Paikallinen pankin CSV-tuonti (Etsi tulot ja laskut CSV-tiedostosta) esikatselulla ja tarkistuksella",
                "Tasattu kuukausibudjetti ja suunnitelman analyysi 17 kategoriassa",
                "Automaattinen päiväkohtainen ruoka-arvio ja oma jaksoarvio",
                "Kaksoisvähennysten esto kahden vaihtoehdon vahvistuksella",
                "Valitut kuukaudet, vuosittaiset, viikoittaiset ja kertaluontoiset erät",
                "Paikallinen tallennus sekä manuaalinen varmuuskopiointi ja palautus Tiedostot-apin kautta",
            ],
        },
        "privacy": {
            "title": "PlusMinusin tietosuojaseloste",
            "desc": "Lue PlusMinusin tietosuojaseloste: paikallisesti laitteella toimiva budjettisovellus ilman tilejä, analytiikkaa, pankkiyhteyksiä tai seurantaa.",
            "heading": "PlusMinusin tietosuojaseloste",
            "last_updated": "Viimeksi päivitetty: 5. joulukuuta 2026",
            "sections": [
                (
                    "Tiedot laitteellasi",
                    [
                        "PlusMinus on paikallisesti toimiva budjetointisovellus. Budjettitietojasi ei lähetetä sovelluksen kehittäjälle.",
                        "Saldot, tulot, menot, seuratut velat, maksuhistoria ja budjettiasetukset tallennetaan paikallisesti laitteellesi. Kieli, ulkoasu, listojen lajitteluvalinnat ja tiedot suljetuista muistutuksista tallennetaan paikallisina asetuksina.",
                    ],
                ),
                (
                    "Seuranta ja tietojen kerääminen",
                    [
                        "PlusMinus ei käytä käyttäjätilejä, mainontaa, analytiikkaa, pankkiyhteyksiä tai automaattista pilvisynkronointia. Sovellus ei kerää henkilötietoja eikä seuraa sinua sovellusten tai verkkosivustojen välillä.",
                    ],
                ),
                (
                    "Varmuuskopiot ja tiedostot",
                    [
                        "Kun luot varmuuskopion, budjettisi, seuratut velat ja maksuhistoriasi viedään Tiedostot-apissa valitsemaasi sijaintiin. Varmuuskopiotiedostot ovat luettavissa, eikä niitä ole suojattu salasanalla. Jos valitset iCloud Driven tai muun palveluntarjoajan, se säilyttää tiedoston omien ehtojensa ja tietosuojakäytäntönsä mukaisesti.",
                        "Myös laitteesi järjestelmän varmuuskopiot voivat sisältää sovelluksen tietoja Applen varmuuskopiointiasetustesi mukaan. PlusMinus ei hallitse näitä varmuuskopioita.",
                    ],
                ),
                (
                    "Tietojen poistaminen",
                    [
                        "Voit poistaa PlusMinusin tälle laitteelle tallentamat budjettitiedot ja asetukset valitsemalla <strong>Asetukset &rarr; Tiedot ja yksityisyys &rarr; Nollaa kaikki tiedot</strong>. Vietyjä tiedostoja tai järjestelmän varmuuskopioita ei poisteta; hallitse niitä erikseen Tiedostot-apissa tai laitteesi varmuuskopiointiasetuksissa.",
                    ],
                ),
                (
                    "Lasten yksityisyys",
                    [
                        "PlusMinus ei kerää henkilötietoja lapsilta tai muiltakaan käyttäjiltä.",
                    ],
                ),
                (
                    "Muutokset tähän tietosuojaselosteeseen",
                    [
                        "Tätä tietosuojaselostetta voidaan päivittää, jos PlusMinusin toiminnallisuus tai tietokäytännöt muuttuvat. Päivitykset julkaistaan tällä sivulla.",
                    ],
                ),
            ],
            "contact_heading": "Yhteystiedot",
            "contact_intro": "Jos sinulla on kysyttävää tästä tietosuojaselosteesta, ota yhteyttä:",
            "about_link": "Tietoa PlusMinusista",
            "faq_link": "UKK",
            "support_link": "PlusMinus-tuki",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Kielivalinta",
        },
    },
    "sv": {
        "home_href": "../../sv/",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "PlusMinus Support – Hjälp och kontakt",
            "desc": "Få hjälp med PlusMinus, den lokala budgetappen för iPhone och iPad, eller kontakta PlusMinus-supporten.",
            "heading": "PlusMinus Support",
            "thank_you": "Tack för att du använder PlusMinus.",
            "faq_card_title": "Kolla FAQ först för snabba svar",
            "faq_card_body": "Innan du skickar e-post, ta gärna en titt på våra vanliga frågor (FAQ). Där hittar du tydliga svar om Kvar att spendera, skillnaden mellan Läget och Plan, plananalys, skulduppföljning och betalningsjämförelse, proportionering av matbudget, skydd mot dubbelavdrag, lokal CSV-import, säkerhetskopior och integritet.",
            "faq_card_action": "Läs vanliga frågor (FAQ)",
            "card_title": "Felsökning och bra att veta",
            "tips": [
                (
                    "Kvar att spendera ser högre eller lägre ut än väntat:",
                    "Kontrollera att <strong>Saldo</strong> stämmer med ditt nuvarande saldo och se över obetalda eller förfallna utgifter i <strong>Läget</strong>. Planerade framtida inkomster före din nästa huvudsakliga lönedag räknas in automatiskt, medan förfallna och dagens inkomster räknas när de markerats som mottagna. Tryck på infoknappen bredvid Kvar att spendera för <strong>Beräkning</strong>, eller se <strong>Inställningar &rarr; Förstå PlusMinus &rarr; Så fungerar beräkningarna</strong>."
                ),
                (
                    "Undvika dubbelavdrag när utgifter markeras som betalda:",
                    "När du trycker på <strong>Markera som betald</strong> frågar PlusMinus om summan ska dras av (<strong>Dra av från saldot</strong>) eller lämnas oförändrad eftersom <strong>Detta ingår redan i saldot</strong>. Om du uppdaterar saldot manuellt först kan du snabbt kvittera förfallna utgifter utan att dra av dem två gånger, och med <strong>Ångra</strong> kan du direkt ta tillbaka ett misstag."
                ),
                (
                    "Hitta återkommande inkomster och räkningar från en CSV-fil:",
                    "Öppna <strong>Inställningar &rarr; Data och integritet &rarr; Hitta inkomster och räkningar i CSV</strong> (eller välj <strong>Börja med CSV-import</strong> vid start) för att skanna 2&ndash;3 hela månaders kontotransaktioner (upp till 2 MB) lokalt på din enhet. Kontrollera format och exempelrader i <strong>CSV-förhandsvisning</strong> och spara bara det du vill behålla &mdash; transaktionshistoriken raderas direkt och ditt <strong>Saldo</strong> anges separat."
                ),
                (
                    "Följa skulder utan att dubbelräkna betalningar:",
                    "Lägg till lån, kreditkort eller konsumentkrediter som tillval under <strong>Plan &rarr; Skulder</strong> och se dina återstående saldon i <strong>Läget</strong>. Kopplade återbetalningsplaner och extra amorteringar räknas med en gång bland dina vanliga utgifter så att skuldsaldon aldrig dras av två gånger från Kvar att spendera, och endast amorteringsdelen minskar skulden när den markeras som betald. Med <strong>Jämför betalningar</strong> kan du beräkna återbetalningstid, ränta, avgifter och årlig besparing utan att ändra din sparade budget."
                ),
                (
                    "Säkerhetskopior och byte av enhet:",
                    "PlusMinus lagrar alla budgetdata lokalt på din enhet. För att flytta din budget eller spara en kopia öppnar du <strong>Inställningar &rarr; Data och integritet &rarr; Säkerhetskopiering och återställning</strong> (eller trycker på <strong>Skapa säkerhetskopia</strong> i påminnelsen under <strong>Plan</strong>) för att spara en <code>.plusminusbackup</code>-fil via Filer &mdash; inklusive dina spårade skulder och historik. Du kan återställa från Inställningar eller direkt via <strong>Återställ från säkerhetskopia</strong> i välkomstvyn; återställning ersätter alla nuvarande budgetdata och återställer saldot till hur det såg ut när säkerhetskopian skapades, utan att ändra appens språk eller utseende."
                ),
            ],
            "contact_intro": "Om du inte hittade svaret i FAQ, stöter på ett problem eller vill lämna feedback, kontakta:",
            "email_label": "E-post:",
            "report_tip": "När du rapporterar ett fel hjälper det om du anger enhetsmodell (iPhone eller iPad), iOS-version och en kort beskrivning av problemet.",
            "about_link": "Om PlusMinus",
            "faq_link": "FAQ",
            "privacy_link": "Integritetspolicy",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Språkval",
        },
        "faq": {
            "title": "PlusMinus FAQ – Vanliga frågor",
            "site_nav_aria": "Webbplatsnavigering",
            "desc": "Vanliga frågor och guider för PlusMinus på iPhone och iPad: Kvar att spendera, Läget och Plan, plananalys, skulduppföljning och betalningsjämförelse, matbudget, skydd mot dubbelavdrag, valda månader, lokal CSV-import, säkerhetskopior, integritet och språk.",
            "back_label": "&larr; PlusMinus Support",
            "about_link": "Om PlusMinus",
            "privacy_link": "Integritetspolicy",
            "heading": "Vanliga frågor",
            "subtitle": "Hjälp, beräkningsregler och guider för PlusMinus.",
            "toc_title": "På den här sidan",
            "toc_tip": 'Hittar du inte det du söker? <a href="./">Kontakta PlusMinus Support &rarr;</a>',
            "back_to_top": "&uarr; Tillbaka till toppen",
            "nav_aria": "Språkval",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "Hur beräknas Kvar att spendera?",
                    "intro": "<strong>Läget</strong> svarar på en konkret vardagsfråga: <em>Hur mycket pengar kan jag tryggt spendera just nu fram till min nästa huvudsakliga lönedag?</em> Beräkningen utgår från en tydlig formel och hanterar automatiskt planerade kommande inkomster:",
                    "bullets": [
                        "<strong>Saldo:</strong> Ditt manuellt uppdaterade konto- eller kontantsaldo just nu, med relativ tidsstämpel för senaste uppdatering.",
                        "<strong>Minus obetalda utgifter:</strong> Obetalda återkommande utgifter och engångsutgifter som förfaller före din nästa huvudsakliga lönedag, samt obetalda förfallna utgifter från närmast föregående löneperiod.",
                        "<strong>Minus uppskattad kvarvarande matbudget:</strong> Din beräknade återstående matbudget för den aktiva kassaflödeshorisonten.",
                        "<strong>Snävaste kassaflödespunkten vid kommande inkomster:</strong> Planerade framtida inkomster före din nästa huvudsakliga lönedag kontrolleras före varje inkomstdatum och vid periodens slut för att välja den snävaste punkten, så senare utgifter inte skapar falska underskott och pengar aldrig spenderas i förväg. Se <a href=\"#faq-5\">Hur påverkar kommande inkomster Kvar att spendera?</a> för en fullständig genomgång."
                    ],
                    "note": "<strong>Obs!</strong> Belopp avrundas till närmaste öre/cent så att synliga rader summerar exakt till totalen, medan den automatiska matuppskattningen avrundas uppåt till en hel valutaenhet. Alla regler finns under <strong>Inställningar &rarr; Förstå PlusMinus &rarr; Så fungerar beräkningarna</strong>."
                },
                {
                    "question": "Vad är skillnaden mellan Läget och Plan?",
                    "intro": "PlusMinus skiljer vardagens spelrum från din långsiktiga månadsbalans i två tydliga flikar:",
                    "bullets": [
                        "<strong>Läget:</strong> Gäller från just nu fram till din nästa huvudsakliga lönedag. Den utgår från ditt verkliga <strong>Saldo</strong>, tar hänsyn till obetalda utgifter, kvarvarande matbudget och eventuella framtida planerade inkomster utifrån den snävaste kassaflödespunkten, och visar vad som finns <strong>Kvar att spendera</strong> tillsammans med utfällbara listor för <strong>Kommande inkomst</strong>, <strong>Obetalda utgifter</strong> och valfria <strong>Skulder</strong>. Du kan även trycka på valfri inkomst eller utgift i Läget för att redigera den direkt.",
                        "<strong>Plan:</strong> Visar ditt normaliserade månadsresultat (<strong>Kvar per månad</strong>: normaliserad månadsinkomst minus normaliserade månadsutgifter minus månatlig matbudget), helt oberoende av dagens kontosaldo eller löneperiodens längd. Här finns <strong>Plananalys</strong> (med översikten <strong>Vad din inkomst går till</strong> över kategorier och matbudget), utfällbara <strong>Återkommande inkomster</strong> och <strong>Skulder</strong>, sökbara <strong>Återkommande utgifter</strong> samt sökbara <strong>Engångshändelser</strong> med sortering."
                    ],
                    "note": "<strong>Varför två vyer?</strong> En årlig försäkringsutgift eller en kortare löneperiod påverkar hur mycket kontanter du kan använda just nu i <strong>Läget</strong>, medan <strong>Plan</strong> visar om dina normala inkomster täcker dina löpande utgifter över tid."
                },
                {
                    "question": "Hur fungerar matbudgeten och kan jag ändra den för den här perioden?",
                    "intro": "I stället för att registrera varje matkvitto modellerar PlusMinus matkostnader som en enda månadsuppskattning som automatiskt trappas ned fram till lönedagen:",
                    "bullets": [
                        "<strong>Automatisk daglig beräkning:</strong> PlusMinus beräknar <code>Månatlig matbudget &times; (återstående dagar till nästa lönedag &divide; totalt antal dagar i den aktuella löneperioden)</code>, avrundat uppåt till en hel valutaenhet. Idag ingår och lönedagen räknas inte med.",
                        "<strong>Egen uppskattning för den här perioden:</strong> Tryck på <strong>Matuppskattning</strong> i <strong>Läget</strong> för att ange ett fast belopp för innevarande period (inklusive noll) om du till exempel redan handlat mat i förväg eller ska resa bort. Din månatliga matbudget i <strong>Plan</strong> förblir oförändrad.",
                        "<strong>Återställa automatisk beräkning:</strong> Öppna <strong>Matuppskattning</strong> och tryck på <strong>Återställ automatisk beräkning</strong> när som helst, eller låt en ny matreserv börja automatiskt på nästa huvudsakliga lönedag."
                    ],
                    "note": "<strong>Obs!</strong> Datum för andra inkomster återställer aldrig din matbudget — bara din <strong>Huvudsakliga lönedag</strong> styr löneperioden och startar en ny matuppskattning."
                },
                {
                    "question": "Hur förhindrar PlusMinus att samma utgift dras av två gånger?",
                    "intro": "Eftersom du uppdaterar ditt saldo manuellt utan bankkoppling har PlusMinus inbyggda spärrar som hindrar dubbelavdrag:",
                    "bullets": [
                        "<strong>Tvåvalsbekräftelse vid Markera som betald:</strong> När du markerar en utgift som betald frågar PlusMinus om beloppet ska dras av (<strong>Dra av [belopp] från saldot</strong>) eller om saldot ska lämnas oförändrat eftersom <strong>Detta ingår redan i saldot</strong> (med smart rekommendation om du uppdaterade saldot inom de senaste 5 minuterna).",
                        "<strong>Snabbkvittering efter saldouppdatering:</strong> Efter en manuell saldouppdatering låter snabbval dig markera nyligen förfallna utgifter som betalda utan att dra av dem en gång till.",
                        "<strong>Enkel ångrafunktion:</strong> Om du råkar välja fel kan du direkt trycka på <strong>Ångra</strong> för att återställa både utgiften och saldot."
                    ]
                },
                {
                    "question": "Hur påverkar kommande inkomster Kvar att spendera?",
                    "intro": "PlusMinus stödjer en enskild huvudlön, flera återkommande inkomster på olika dagar samt planerade engångsinkomster:",
                    "bullets": [
                        "<strong>Framtida planerade inkomster (automatisk kassaflödesflaskhals):</strong> Aktiva återkommande inkomster och engångsinkomster med datum strikt efter idag (och efter periodens nominella lönedag vid helgjustering) och före nästa huvudsakliga lönedag räknas automatiskt in i <strong>Kvar att spendera</strong> via den snävaste kontrollpunkten &mdash; så senare utgifter inte skapar falska underskott samtidigt som du aldrig spenderar pengar i förväg.",
                        "<strong>Tydliga rubriker och exakt uppställning:</strong> När kommande inkomster höjer beloppet jämfört med enbart kontosaldot visas <code>KVAR ATT SPENDERA &middot; MED HÄNSYN TILL KOMMANDE INKOMSTER</code> (med raden <code>Prognos för hela perioden till &hellip;</code> under om den begränsande punkten infaller tidigare). Öppna <strong>Beräkning</strong> via infoknappen för att se <strong>Inkomster som läggs till i beräkningen</strong>, <strong>Reserverat för utgifter före [datum]</strong> och den kronologiska listan <strong>Efter detta, före lönedagen</strong>.",
                        "<strong>Förfallna och dagens inkomster:</strong> Förfallna eller dagens inkomster (både återkommande och engångs) räknas aldrig in i förväg &mdash; de visas som påminnelser och räknas först när du markerar dem som <strong>Mottagen</strong> (eller uppdaterar <strong>Saldo</strong>). En utebliven inkomst kan markeras som <strong>Inkomst inställd</strong> utan att ändra saldot.",
                        "<strong>Ingen dubbelräkning vid mottagande:</strong> När du markerar en medräknad kommande inkomst som <strong>Mottagen</strong> och lägger till den i <strong>saldot</strong> flyttas den sömlöst in i saldot utan dubbelräkning."
                    ]
                },
                {
                    "question": "Hur fungerar Valda månader, Årligen, Veckovis, Varannan vecka och Engångsposter?",
                    "intro": "PlusMinus hanterar regelbundna intervall, oregelbundna utgifter och engångsposter i <strong>Plan</strong> och <strong>Läget</strong>:",
                    "bullets": [
                        "<strong>Månadsnormalisering i Plan:</strong> Veckovisa poster normaliseras med <code>&times; 52 &divide; 12</code>, varannan vecka med <code>&times; 26 &divide; 12</code>, <strong>Valda månader</strong> (t.ex. januari &amp; oktober eller kvartalsvis) med <code>&times; valda månader &divide; 12</code>, och årliga med <code>&divide; 12</code>.",
                        "<strong>Fullt avdrag i Läget:</strong> Årliga utgifter och utgifter för valda månader dras av i sin helhet under den löneperiod då de förfaller. Återkommande utgifter kan vid behov sakna ett exakt förfallodatum (<strong>Ingen specifik dag</strong>).",
                        "<strong>Engångsposter och snabbredigering:</strong> Engångsinkomster och engångsutgifter (t.ex. skatteåterbäring eller bilreparation) har ett exakt datum och ingår inte i månadsbasen i <strong>Plan</strong>; i <strong>Plan</strong> samlas de i sökbara <strong>Engångshändelser</strong> med filtren <strong>Öppna</strong>, <strong>Hanterade</strong> och <strong>Alla</strong>. I <strong>Läget</strong> dras engångsutgifter av i sin helhet när de förfaller, framtida engångsinkomster före nästa lönedag ingår i kassaflödeskontrollen för <strong>Kvar att spendera</strong> utan att spenderas i förväg, och du kan trycka på valfri rad för att redigera den direkt."
                    ]
                },
                {
                    "question": "Hur fungerar kategorier och Plananalys?",
                    "intro": "Kategorier hjälper dig att se hur din månadsinkomst fördelas i <strong>Plan</strong>:",
                    "bullets": [
                        "<strong>17 valfria kategorier:</strong> Utgifter kan delas in i 17 valfria kategorier som Boende, El och vatten, Prenumerationer, Försäkringar, Lån, Kreditkort och konsumentkrediter samt Transport. Kategorisummorna visar planerade månadsbetalningar, inte kvarvarande skuldsaldon.",
                        "<strong>Plananalys:</strong> Tryck på <strong>Plananalys</strong> under månadssummeringen i <strong>Plan</strong> för att öppna <strong>Vad din inkomst går till</strong>, som jämför aktiva återkommande kategorier (samt Okategoriserat och Matbudget) efter månadsbelopp och andel av inkomsten."
                    ]
                },
                {
                    "question": "Hur fungerar skulduppföljning?",
                    "intro": "Valfri skulduppföljning låter dig följa lån, kreditkort och konsumentkrediter som en del av budgeten utan att betalningar räknas dubbelt:",
                    "bullets": [
                        "<strong>Valfri uppföljning i Plan och Läget:</strong> Lägg till en skuld under <strong>Plan &rarr; Skulder</strong> i kategorin <strong>Lån</strong> eller <strong>Kreditkort och konsumentkrediter</strong> med återstående kapital, årsränta, valfri fast månadsavgift och valfri minsta amorteringsprocent. När du följer skulder visar även <strong>Läget</strong> en utfällbar <strong>Skulder</strong>-översikt (grupperad per kategori) under <strong>Matuppskattning</strong> utan extra avdrag från Kvar att spendera.",
                        "<strong>Kopplade betalningar utan dubbelräkning:</strong> Från en skulds detaljvy kan du koppla högst en månatlig återbetalningsplan (<strong>Lägg till återbetalningsplan</strong>) samt valfritt antal extra engångsamorteringar (<strong>Lägg till extra amortering</strong>). Hela betalningen räknas en gång som en vanlig budgetutgift medan endast amorteringen minskar skulden; extra amorteringar består till 100 % av amortering utan ränta eller avgift. Du kan även trycka på kopplade betalningar i <strong>Läget</strong> för att redigera eller pausa dem (och ta bort extra amorteringar).",
                        "<strong>Markera betald, redigera och Ångra:</strong> När du markerar en kopplad månadsbetalning som betald används planerad amortering som standard, och under <strong>Betalade du ett annat belopp?</strong> kan du justera både totalbelopp och amortering. <strong>Ångra</strong> återställer skuldens kapital oavsett saldoval. Vid ändring av skuldsaldo, ränta, avgift eller minimiprocent frågar appen om du vill välja <strong>Uppdatera betalning</strong> eller <strong>Behåll nuvarande betalning</strong> för en kopplad månadsplan, och när du tar bort en skuld väljer du om kopplade utgifter ska behållas eller tas bort.",
                        "<strong>Tydliga ränteuppskattningar:</strong> Varje skuld visar månatliga och årliga <strong>Beräknade räntekostnader</strong> utifrån nuvarande saldo och ränta. Ränta läggs aldrig till automatiskt, och manuella korrigeringar av skuldsaldot ändrar aldrig ditt <strong>Saldo</strong>."
                    ]
                },
                {
                    "question": "Hur fungerar Jämför betalningar för att beräkna återbetalning?",
                    "intro": "I varje spårad skuld låter <strong>Jämför betalningar</strong> dig testa hur olika månadsbetalningar påverkar återbetalningstid och totala lånekostnader:",
                    "bullets": [
                        "<strong>Tre återbetalningssätt:</strong> Växla mellan <strong>Fast månadsbetalning</strong>, <strong>Rak amortering</strong> och <strong>Minsta procentandel</strong>. Valet påverkar endast simuleringen och ändrar aldrig din sparade återbetalningsplan.",
                        "<strong>Återbetalningstid och kostnadsöversikt:</strong> Jämför din nuvarande plan mot en testbetalning för att se antal månadsbetalningar, beräknat slutdatum, totalt betalat, total ränta, ränta första 12 månaderna, totala avgifter, sammanlagd ränta och avgifter samt besparing eller merkostnad (inklusive aktiva obetalda framtida extra amorteringar). Fullständiga siffror finns under <strong>Kostnadsöversikt</strong> och <strong>Antaganden för beräkningen</strong>.",
                        "<strong>Besparing per år:</strong> När båda beräkningarna är klara kan du trycka på raden för första årets besparing för att öppna <strong>Besparing per år</strong> med valbara årsstaplar, ackumulerad besparing och exakt årslista.",
                        "<strong>Tryggt att utforska:</strong> Jämförelser är helt skrivskyddade och ändrar aldrig din sparade återbetalningsplan, ditt skuldsaldo eller din budget."
                    ]
                },
                {
                    "question": "Hur fungerar Huvudsaklig lönedag och helgjustering?",
                    "intro": "Din <strong>Huvudsakliga lönedag</strong> under <strong>Inställningar &rarr; Budgetperiod</strong> styr lönecykler och återställning av matuppskattningen:",
                    "bullets": [
                        "<strong>Dag 1&ndash;31 med anpassning för korta månader:</strong> Välj din huvudsakliga lönedag mellan dag 1 och 31. Under kortare månader (som februari eller 30-dagarsmånader) anpassas datumet automatiskt till månadens sista dag.",
                        "<strong>Helgjustering till fredag:</strong> Aktivera <strong>Lön på fredag om lönedagen infaller på en helg</strong> om din lön betalas ut föregående fredag när lönedagen faller på lördag eller söndag.",
                        "<strong>Förhandsgranskning av perioder:</strong> I väljaren för <strong>Huvudsaklig lönedag</strong> ser du kommande faktiska lönedagar innan du sparar."
                    ]
                },
                {
                    "question": "Vad är Kommer nästa period, tidig betalning och Markera äldre räkningar som överhoppade?",
                    "intro": "PlusMinus gör det enkelt att ligga steget före kommande perioder och hålla äldre perioder prydliga:",
                    "bullets": [
                        "<strong>Kommer nästa period och tidig betalning:</strong> Expandera <strong>Kommer nästa period</strong> i <strong>Läget</strong> för att se utgifter som förfaller efter din nästa huvudsakliga lönedag. Har du redan betalat en sådan utgift i förväg kan du markera den som betald där med samma saldokontroll.",
                        "<strong>Äldre obetalda utgifter (Markera äldre räkningar som överhoppade):</strong> Obetalda utgifter från tidigare än föregående period (upp till 24 månader tillbaka) dras inte av från ditt nuvarande <strong>Kvar att spendera</strong> utan samlas i en tydlig banner med knappen <strong>Markera äldre räkningar som överhoppade</strong> (utan att ändra saldot)."
                    ]
                },
                {
                    "question": "Hur fungerar det att hitta inkomster och räkningar från en bank-CSV?",
                    "intro": "PlusMinus kan skanna en exporterad CSV-fil med kontotransaktioner lokalt på din enhet för att hjälpa dig lägga till återkommande månadsinkomster och räkningar utan bankkoppling:",
                    "bullets": [
                        "<strong>Var funktionen finns:</strong> Välj <strong>Börja med CSV-import</strong> i välkomstvyn, eller öppna <strong>Hitta inkomster och räkningar i CSV</strong> under steg 2 i guiden eller i <strong>Inställningar &rarr; Data och integritet</strong>.",
                        "<strong>Valfri bank, upp till 2 MB:</strong> Exportera 2&ndash;3 hela månaders transaktioner som en CSV-fil från din bank (inget bankval eller inloggning krävs) och bekräfta att filens belopp använder din budgetvaluta (ingen valutakonvertering görs).",
                        "<strong>CSV-förhandsvisning och noggrann validering:</strong> Före analys visar <strong>CSV-förhandsvisning</strong> upp till 10 tolkade transaktioner samt totalt antal transaktioner, reservationer, nollbelopp och eventuella fel i filen. Du kan justera teckenkodning (UTF-8, Windows-1252, UTF-16 LE/BE), avgränsare (semikolon, komma, tabb, vertikalstreck), rubrik- och första transaktionsrad, kolumnkopplingar (belopp med tecken eller separata debet-/kreditkolumner, reservnamn, valfri valuta), datumordning samt decimal- och tusentalsavgränsare. Felaktiga rader hoppas aldrig över i tysthet.",
                        "<strong>Granska innan du sparar:</strong> PlusMinus föreslår återkommande månadsposter med matchande transaktioner som tillfällig grund. Varje förslag öppnas i det vanliga redigeringsfönstret så att du kan justera namn, belopp, schema och kategori innan du sparar. Dubbletter blockeras, sparade poster börjar vid nästa framtida betalningsdag, <strong>Saldo</strong> anges separat och all rå CSV-data rensas när du lämnar vyn."
                    ]
                },
                {
                    "question": "Ansluter PlusMinus till min bank, samlar det in analysdata eller synkar det till molnet?",
                    "intro": "Nej. PlusMinus är en lokal app utan spårning:",
                    "bullets": [
                        "<strong>Lagras på din enhet:</strong> Saldon, inkomster, utgifter, spårade skulder, betalningshistorik och inställningar stannar lokalt på din iPhone eller iPad. Även <strong>Hitta inkomster och räkningar i CSV</strong> körs helt lokalt på enheten och sparar aldrig någon transaktionshistorik.",
                        "<strong>Inga konton eller bankkopplingar:</strong> PlusMinus kräver inget konto och ber aldrig om bankinloggningar eller Open Banking-åtkomst.",
                        "<strong>Ingen spårning eller reklam:</strong> Appen innehåller inga analys-SDK:er, inga reklamidentifierare och ingen automatisk molnsynkronisering i bakgrunden."
                    ]
                },
                {
                    "question": "Hur fungerar Säkerhetskopiering och återställning samt Nollställ alla data?",
                    "intro": "Du kan säkerhetskopiera, återställa eller radera dina lokala budgetdata i Inställningar, via påminnelsen i Plan eller återställa direkt i välkomstvyn:",
                    "bullets": [
                        "<strong>Skapa säkerhetskopia och påminnelse:</strong> Öppna <strong>Inställningar &rarr; Data och integritet &rarr; Säkerhetskopiering och återställning</strong> och tryck på <strong>Skapa säkerhetskopia</strong> för att exportera en läsbar JSON-fil (<code>.plusminusbackup</code>, inte lösenordsskyddad) med din budget, spårade skulder och historik till iCloud Drive, lokal lagring eller valfri plats i Filer. När du har minst en aktiv återkommande inkomst och utgift visar <strong>Plan</strong> även en diskret påminnelse tills du skapar/återställer en säkerhetskopia eller trycker på <strong>Avfärda påminnelsen</strong>.",
                        "<strong>Återställ från säkerhetskopia:</strong> Tryck på <strong>Återställ från säkerhetskopia</strong> i Inställningar eller direkt i välkomstvyn vid första start och välj en giltig <code>.plusminusbackup</code>-fil (upp till 50 MB). Återställning ersätter alla nuvarande budgetdata (inklusive skulder) och återställer saldot från när säkerhetskopian skapades, utan att ändra appens språk eller utseende.",
                        "<strong>Nollställ alla data:</strong> Under <strong>Inställningar &rarr; Data och integritet</strong> raderar <strong>Nollställ alla data</strong> med tvåstegsbekräftelse alla lokala budgetdata (inklusive spårade skulder) och inställningar på den här enheten (inklusive avfärdade påminnelser och listsortering) och återgår till startläget med Mörkt utseende och Systemstandard som språk. Exporterade säkerhetskopior och enhetens systemsäkerhetskopior raderas inte."
                    ]
                },
                {
                    "question": "Vilka språk, valutor, teman och enheter stöds?",
                    "intro": "PlusMinus anpassar sig efter ditt önskade språk, din valuta och ditt utseende:",
                    "bullets": [
                        "<strong>Språk:</strong> Kan bytas direkt under <strong>Inställningar &rarr; Språk</strong> mellan <strong>Systemstandard</strong>, <strong>English</strong>, <strong>Suomi</strong>, <strong>Svenska</strong>, <strong>Deutsch</strong>, <strong>Espa&ntilde;ol</strong> och <strong>Fran&ccedil;ais</strong> utan att starta om appen.",
                        "<strong>Valutor:</strong> Stöder <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD</strong> och <strong>JPY</strong> under <strong>Inställningar &rarr; Valuta</strong>.",
                        "<strong>Utseende:</strong> <strong>Mörkt</strong> som standard, med valen <strong>Systemstandard</strong>, <strong>Mörkt</strong> och <strong>Ljust</strong> under <strong>Inställningar &rarr; Utseende</strong>.",
                        "<strong>Enheter som stöds:</strong> Utvecklad för iPhone och iPad med <strong>iOS 26 eller senare</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Månadsbudget och Kvar att spendera för iPhone och iPad",
            "desc": "Se vad du tryggt kan spendera just nu utan att logga varje köp. Lokal budgetapp med valfri skulduppföljning och betalningsjämförelse, CSV-import, plananalys, automatisk matbudget och utan bankkoppling.",
            "canonical": f"{BASE_URL}/plusminus/sv/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "Se vad du tryggt kan spendera just nu.",
            "subtitle": "Ställ in återkommande inkomster, utgifter, lönedag och månatlig matbudget en gång &mdash; manuellt eller från bankens CSV-fil. Titta på saldot och se vad som är tillgängligt att spendera utan att logga varje kaffe.",
            "section1_title": "Så fungerar PlusMinus",
            "features": [
                ("Kvar att spendera i realtid", "Saldo, obetalda utgifter, kvarvarande matuppskattning och kommande planerade inkomster utvärderade vid den snävaste kassaflödespunkten, steg för steg."),
                ("Stabil månadsplan", "Separat månadsöversikt som normaliserar utgifter för varje vecka, varannan vecka, valda månader och årligen &mdash; med plananalys, sökning och sortering &mdash; utan att dagens saldo stör bilden."),
                ("Skulduppföljning", "Följ lån, kreditkort och konsumentkrediter med kopplade månadsbetalningar, extra amorteringar, ränteuppskattningar och saldoöversikt i Läget utan dubbelräkning."),
                ("Jämför betalningar", "Testa Fast månadsbetalning, Rak amortering och Minsta procentandel med Besparing per år &mdash; utan att ändra din sparade budget eller plan."),
                ("Import från bank-CSV", "Skanna 2&ndash;3 månaders kontotransaktioner från valfri banks CSV-fil lokalt på enheten med förhandsvisning och granskning innan du sparar."),
                ("Privat och lokal först", "Allt stannar på din enhet. Inga konton, inga bankinloggningar, ingen analys och ingen spårning."),
            ],
            "section2_title": "Viktiga funktioner",
            "list_items": [
                "Stegvis Beräkning med exakta datum, reserveringar, kommande inkomster och periodens återstående händelser",
                "Valfri skulduppföljning för lån, kreditkort och konsumentkrediter med kopplade månads- och engångsamorteringar",
                "Jämför betalningar med Fast månadsbetalning, Rak amortering och Minsta procentandel samt Besparing per år",
                "Lokal CSV-import (Hitta inkomster och räkningar i CSV) med CSV-förhandsvisning, formatval och granskning innan sparande",
                "Automatisk daglig matuppskattning med möjlighet till egen perioduppskattning",
                "Skydd mot dubbelavdrag när utgifter markeras som betalda eller saldot uppdateras",
                "Posttyper för varje vecka, varannan vecka, månadsvis, valda månader, årligen och engångsposter redigerbara i Plan eller Läget",
                "Plananalys över 17 kategorier och matbudget samt sökbara och sorterbara listor i Plan",
                "Helgjustering av lönedag till fredag, anpassning för korta månader och Kommer nästa period",
                "Manuell säkerhetskopiering och återställning via Filer (även vid start), 6 språk, 10 valutor samt mörkt och ljust läge",
            ],
            "closing_title": "Kommer snart till App Store",
            "closing_body": "PlusMinus är designat för iPhone och iPad och förbereds för lansering.",
            "testflight_btn": "Testa via TestFlight",
            "beta_note": "Begränsat publikt test (upp till 100 testare) &middot; iPhone och iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "FAQ",
            "privacy_btn": "Integritetspolicy",
            "support_btn": "Support",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Språkval",
            "featureList": [
                "Beräkning av Kvar att spendera till nästa huvudsakliga lönedag med stöd för flera och engångsinkomster",
                "Valfri skulduppföljning med kopplade månatliga återbetalningsplaner, extra amorteringar och ränteuppskattningar",
                "Jämför betalningar (Fast månadsbetalning, Rak amortering, Minsta procentandel) med Besparing per år",
                "Lokal CSV-import från banken (Hitta inkomster och räkningar i CSV) med förhandsvisning och manuell granskning",
                "Normaliserad månadsbudget och plananalys i 17 utgiftskategorier",
                "Automatisk daglig matuppskattning med egen periodöverskrivning",
                "Tvåvalsbekräftelse mot dubbelavdrag när utgifter betalas",
                "Stöd för valda månader, årligen, veckovis, varannan vecka och engångsposter",
                "Lokal lagring med manuell säkerhetskopiering och återställning via Filer",
            ],
        },
        "privacy": {
            "title": "Integritetspolicy för PlusMinus",
            "desc": "Läs PlusMinus integritetspolicy: lokal budgetering på din enhet utan konton, analys, bankkopplingar eller spårning.",
            "heading": "Integritetspolicy för PlusMinus",
            "last_updated": "Senast uppdaterad: 5 december 2026",
            "sections": [
                (
                    "Data på din enhet",
                    [
                        "PlusMinus är en budgetapp som lagrar allt lokalt i första hand. Din budget skickas inte till utvecklaren.",
                        "Saldon, inkomster, utgifter, spårade skulder, betalningshistorik och budgetinställningar lagras på din enhet. Språk, utseende, listsortering och avfärdade påminnelser sparas som lokala inställningar.",
                    ],
                ),
                (
                    "Spårning och datainsamling",
                    [
                        "PlusMinus har inga konton, ingen reklam, ingen analys, inga bankkopplingar eller någon automatisk molnsynkronisering. Appen samlar inte in personuppgifter och spårar dig inte mellan appar eller webbplatser.",
                    ],
                ),
                (
                    "Säkerhetskopior och filer",
                    [
                        "När du skapar en säkerhetskopia exporteras din budget, dina spårade skulder och din betalningshistorik till den plats du väljer i Filer. Säkerhetskopiefiler är läsbara och inte lösenordsskyddade. Om du väljer iCloud Drive eller en annan leverantör lagrar den leverantören filen enligt sina egna villkor och sin integritetspolicy.",
                        "Enhetens systemsäkerhetskopior kan även innehålla appdata beroende på dina inställningar för säkerhetskopiering hos Apple. PlusMinus styr inte över dessa säkerhetskopior.",
                    ],
                ),
                (
                    "Radera dina data",
                    [
                        "Använd <strong>Nollställ alla data</strong> i <strong>Inställningar &rarr; Data och integritet</strong> för att radera den budget och de inställningar som PlusMinus lagrar på den här enheten. Exporterade filer och systemsäkerhetskopior raderas inte; hantera dem separat i Filer eller i enhetens säkerhetskopieringsinställningar.",
                    ],
                ),
                (
                    "Barns integritet",
                    [
                        "PlusMinus samlar inte in personlig information från barn eller andra användare.",
                    ],
                ),
                (
                    "Ändringar i denna integritetspolicy",
                    [
                        "Denna integritetspolicy kan uppdateras om PlusMinus funktionalitet eller datahantering ändras. Eventuella uppdateringar publiceras på denna sida.",
                    ],
                ),
            ],
            "contact_heading": "Kontakt",
            "contact_intro": "Om du har frågor om denna integritetspolicy, vänligen kontakta:",
            "about_link": "Om PlusMinus",
            "faq_link": "FAQ",
            "support_link": "PlusMinus Support",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Språkval",
        },
    },
    "de": {
        "home_href": "../../de/",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "PlusMinus-Support – Hilfe und Kontakt",
            "desc": "Erhalte Hilfe zu PlusMinus, der lokalen Budget-App für iPhone und iPad, oder kontaktiere den PlusMinus Support.",
            "heading": "PlusMinus Support",
            "thank_you": "Vielen Dank, dass du PlusMinus nutzt.",
            "faq_card_title": "Schau zuerst in die FAQ für schnelle Antworten",
            "faq_card_body": "Bevor du eine E-Mail schreibst, wirf bitte einen Blick in unsere häufig gestellten Fragen (FAQ). Dort findest du klare Antworten zu Frei verfügbar, dem Unterschied zwischen Aktuell und Plan, der Plananalyse, der Schuldenübersicht und dem Ratenvergleich, der Essensbudget-Berechnung, dem Schutz vor doppeltem Abzug, dem lokalen CSV-Import, Backups und Datenschutz.",
            "faq_card_action": "Häufig gestellte Fragen (FAQ) ansehen",
            "card_title": "Fehlerbehebung &amp; Gut zu wissen",
            "tips": [
                (
                    "„Frei verfügbar“ wirkt höher oder niedriger als erwartet:",
                    "Stelle sicher, dass <strong>Saldo</strong> deinem aktuellen Kontostand entspricht, und prüfe offene oder überfällige Ausgaben unter <strong>Aktuell</strong>. Geplante zukünftige Einnahmen vor deinem nächsten Hauptzahltag werden automatisch einbezogen, während fällige und überfällige Einnahmen erst zählen, wenn du sie als erhalten markierst. Tippe auf die Info-Taste neben „Frei verfügbar“ für die <strong>Berechnung</strong> oder lies die Regeln unter <strong>Einstellungen &rarr; PlusMinus verstehen &rarr; So funktionieren die Berechnungen</strong>."
                ),
                (
                    "Doppelten Abzug beim Bezahlen von Ausgaben vermeiden:",
                    "Wenn du auf <strong>Als bezahlt markieren</strong> tippst, fragt PlusMinus, ob der Betrag <strong>vom Saldo abgezogen</strong> werden soll oder dein Kontostand unverändert bleibt, weil er <strong>bereits im Saldo berücksichtigt</strong> ist. Wenn du zuerst deinen Saldo manuell aktualisierst, helfen dir Schnell-Chips dabei, fällige Ausgaben ohne doppelten Abzug abzuhaken, und mit <strong>Widerrufen</strong> machst du ein Versehen sofort rückgängig."
                ),
                (
                    "Wiederkehrende Einnahmen und Rechnungen aus einer Bank-CSV finden:",
                    "Öffne <strong>Einstellungen &rarr; Daten &amp; Datenschutz &rarr; Einnahmen und Rechnungen in CSV finden</strong> (oder wähle beim Start <strong>Mit CSV-Import starten</strong>), um 2&ndash;3 volle Monate exportierter Kontoumsätze (bis zu 2 MB) lokal auf deinem Gerät zu prüfen. Kontrolliere Format und Beispielzeilen in der <strong>CSV-Vorschau</strong> und speichere nur gewünschte Posten &mdash; der Transaktionsverlauf wird nicht gespeichert und dein <strong>Saldo</strong> separat eingetragen."
                ),
                (
                    "Schulden im Blick behalten ohne Doppelzählung:",
                    "Erfasse Darlehen, Kreditkarten oder Konsumkredite optional unter <strong>Plan &rarr; Schulden</strong> und sieh dir deine offenen Restschulden auch unter <strong>Aktuell</strong> an. Verknüpfte monatliche Rückzahlungspläne und Sondertilgungen erscheinen einmalig bei deinen regulären Ausgaben, sodass Schuldenstände „Frei verfügbar“ nicht doppelt mindern; beim Markieren als bezahlt reduziert nur der Tilgungsanteil die Schuld. Mit <strong>Raten vergleichen</strong> schätzt du Laufzeit, Zinsen, Gebühren und jährliche Ersparnisse, ohne dein gespeichertes Budget zu ändern."
                ),
                (
                    "Backups und Umzug auf ein anderes Gerät:",
                    "PlusMinus speichert alle Budgetdaten lokal auf deinem Gerät. Um dein Budget zu sichern oder umzuziehen, öffne <strong>Einstellungen &rarr; Daten &amp; Datenschutz &rarr; Backup &amp; Wiederherstellung</strong> (oder tippe in <strong>Plan</strong> auf die Erinnerung <strong>Backup erstellen</strong>), um eine <code>.plusminusbackup</code>-Datei über „Dateien“ zu speichern &mdash; inklusive deiner erfassten Schulden und deren Verlauf. Du kannst ein Backup in den Einstellungen oder direkt über <strong>Aus Backup wiederherstellen</strong> auf dem Willkommensbildschirm einspielen; dabei werden alle aktuellen Budgetdaten ersetzt und der Saldo auf den Stand bei Backup-Erstellung zurückgesetzt, während App-Sprache und Erscheinungsbild unverändert bleiben."
                ),
            ],
            "contact_intro": "Wenn du in den FAQ keine Antwort gefunden hast, auf ein Problem stößt oder Feedback teilen möchtest, kontaktiere bitte:",
            "email_label": "E-Mail:",
            "report_tip": "Wenn du ein Problem meldest, ist es hilfreich, dein Gerätemodell (iPhone oder iPad), die iOS-Version und eine kurze Beschreibung anzugeben.",
            "about_link": "Über PlusMinus",
            "faq_link": "FAQ",
            "privacy_link": "Datenschutzerklärung",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Sprachauswahl",
        },
        "faq": {
            "title": "PlusMinus FAQ – Häufig gestellte Fragen",
            "site_nav_aria": "Seitennavigation",
            "desc": "Häufig gestellte Fragen und Anleitungen für PlusMinus auf iPhone und iPad: Frei verfügbar, Aktuell vs. Plan, Plananalyse, Schuldenübersicht und Ratenvergleich, Essensbudget, doppelter Abzug, bestimmte Monate, lokaler CSV-Import, Backups, Datenschutz und Sprachen.",
            "back_label": "&larr; PlusMinus Support",
            "about_link": "Über PlusMinus",
            "privacy_link": "Datenschutzerklärung",
            "heading": "Häufig gestellte Fragen",
            "subtitle": "Hilfe, Berechnungsregeln und Anleitungen für PlusMinus.",
            "toc_title": "Auf dieser Seite",
            "toc_tip": 'Nicht gefunden, wonach du suchst? <a href="./">PlusMinus Support kontaktieren &rarr;</a>',
            "back_to_top": "&uarr; Zurück nach oben",
            "nav_aria": "Sprachauswahl",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "Wie wird „Frei verfügbar“ berechnet?",
                    "intro": "<strong>Aktuell</strong> beantwortet eine praktische Frage: <em>Wie viel Geld kann ich bis zu meinem nächsten Hauptzahltag bedenkenlos ausgeben?</em> Die Berechnung folgt einer klaren Formel und berücksichtigt automatisch geplante kommende Einnahmen:",
                    "bullets": [
                        "<strong>Saldo:</strong> Dein manuell gepflegter Giro- oder Bargeldbestand im Moment, inklusive relativer Aktualisierungszeit.",
                        "<strong>Minus offene Ausgaben:</strong> Offene wiederkehrende und einmalige Ausgaben, die vor deinem nächsten Hauptzahltag fällig sind, sowie unbezahlte überfällige Ausgaben aus dem unmittelbar vorherigen Zeitraum.",
                        "<strong>Minus geschätztes verbleibendes Essensbudget:</strong> Dein geschätztes Restbudget für Essen im aktiven Cashflow-Horizont.",
                        "<strong>Engster Cashflow-Punkt bei kommenden Einnahmen:</strong> Geplante zukünftige Einnahmen vor deinem nächsten Hauptzahltag werden an jedem Stichtag sowie am Periodenende geprüft, um den engsten Punkt zu ermitteln – so lösen spätere Ausgaben keinen falschen Fehlbetrag aus und Geld wird nicht vorab ausgegeben. Siehe <a href=\"#faq-5\">Wie wirken sich kommende Einnahmen auf „Frei verfügbar“ aus?</a> für alle Details."
                    ],
                    "note": "<strong>Hinweis:</strong> Geldbeträge werden auf den nächsten Cent gerundet, sodass angezeigte Zeilen exakt aufgehen, während die automatische Essensschätzung auf eine ganze Währungseinheit aufrundet. Alle Regeln stehen unter <strong>Einstellungen &rarr; PlusMinus verstehen &rarr; So funktionieren die Berechnungen</strong>."
                },
                {
                    "question": "Was ist der Unterschied zwischen Aktuell und Plan?",
                    "intro": "PlusMinus trennt deinen alltäglichen Spielraum sauber von deiner langfristigen Monatsbasis in zwei Tabs:",
                    "bullets": [
                        "<strong>Aktuell:</strong> Deckt den Zeitraum von jetzt bis zu deinem nächsten Hauptzahltag ab. Es startet bei deinem echten <strong>Saldo</strong>, prüft offene Ausgaben, das verbleibende Essensbudget sowie zukünftige geplante Einnahmen am engsten Cashflow-Punkt und nennt dir deinen Betrag <strong>Frei verfügbar</strong> samt ausklappbaren Listen für <strong>Kommendes Einkommen</strong>, <strong>Offene Ausgaben</strong> und optionale <strong>Schulden</strong>. Durch Tippen auf eine Einnahme oder Ausgabe kannst du sie auch direkt aus Aktuell bearbeiten.",
                        "<strong>Plan:</strong> Zeigt deinen normalisierten Monatsüberschuss (<strong>Übrig pro Monat</strong>: normalisiertes Monatseinkommen minus normalisierte Monatsausgaben minus monatliches Essensbudget), völlig unabhängig vom heutigen Kontostand oder der Länge des aktuellen Zahlungszeitraums. Er bietet die <strong>Plananalyse</strong> (mit der Aufschlüsselung <strong>Wohin deine Einnahmen fließen</strong> nach Kategorien und Essensbudget), ausklappbare <strong>Wiederkehrende Einnahmen</strong> und <strong>Schulden</strong>, durchsuchbare <strong>Wiederkehrende Ausgaben</strong> sowie durchsuchbare <strong>Einmalige Buchungen</strong> mit Sortierung."
                    ],
                    "note": "<strong>Warum beide Ansichten?</strong> Eine jährliche Versicherungsausgabe oder ein kürzerer Februar-Zeitraum beeinflusst, wie viel Bargeld dir jetzt in <strong>Aktuell</strong> zur Verfügung steht, während <strong>Plan</strong> dir zeigt, ob dein normales Einkommen deine regulären Ausgaben dauerhaft deckt."
                },
                {
                    "question": "Wie funktioniert das Essensbudget, und kann ich es für diesen Zeitraum anpassen?",
                    "intro": "Statt jeden Supermarktbong einzutragen, behandelt PlusMinus Essen als ein einziges monatliches Budget, das bis zum Zahltag automatisch abnimmt:",
                    "bullets": [
                        "<strong>Automatische tägliche Anteilung:</strong> PlusMinus rechnet <code>Monatliches Essensbudget &times; (verbleibende Tage bis zum nächsten Zahltag &divide; Gesamttage im aktuellen Zahlungszeitraum)</code>, aufgerundet auf eine ganze Währungseinheit. Der heutige Tag zählt mit, der Zahltag nicht.",
                        "<strong>Eigene Schätzung für diesen Zeitraum:</strong> Tippe in <strong>Aktuell</strong> auf <strong>Essensschätzung</strong>, um für den aktuellen Zeitraum einen festen Betrag (auch null) festzulegen, wenn du zum Beispiel schon groß eingekauft hast oder verreist bist. Dein monatliches Essensbudget in <strong>Plan</strong> bleibt unverändert.",
                        "<strong>Automatische Berechnung wiederherstellen:</strong> Öffne die <strong>Essensschätzung</strong> und tippe jederzeit auf <strong>Automatische Berechnung wiederherstellen</strong>, oder lass am nächsten Hauptzahltag automatisch eine frische Rücklage starten."
                    ],
                    "note": "<strong>Hinweis:</strong> Termine weiterer Einnahmen setzen dein Essensbudget niemals zurück – nur dein <strong>Hauptzahltag</strong> verankert den Zeitraum und startet eine neue Essensschätzung."
                },
                {
                    "question": "Wie verhindert PlusMinus, dass dieselbe Ausgabe zweimal abgezogen wird?",
                    "intro": "Da du deinen Saldo manuell ohne Bankverbindung pflegst, schützt PlusMinus dich gezielt vor doppeltem Abzug:",
                    "bullets": [
                        "<strong>Zwei-Optionen-Abfrage bei Als bezahlt markieren:</strong> Wenn du eine Ausgabe als bezahlt markierst, fragt PlusMinus, ob der Betrag <strong>vom Saldo abgezogen</strong> werden soll oder dein Kontostand unverändert bleibt, weil er <strong>bereits im Saldo berücksichtigt</strong> ist (mit automatischer Empfehlung, wenn du deinen Saldo innerhalb der letzten 5 Minuten aktualisiert hast).",
                        "<strong>Schnellabgleich per Chip:</strong> Nach einer manuellen Saldoaktualisierung kannst du kürzlich fällige Ausgaben direkt per Chip als erledigt markieren, ohne sie erneut vom Saldo abzuziehen.",
                        "<strong>Sicheres Widerrufen:</strong> Wenn du die falsche Option antippst, nutze sofort <strong>Widerrufen</strong>, um Ausgabe und Saldoänderung sauber zurückzusetzen."
                    ]
                },
                {
                    "question": "Wie wirken sich kommende Einnahmen auf „Frei verfügbar“ aus?",
                    "intro": "PlusMinus unterstützt ein Hauptgehalt, mehrere wiederkehrende Einnahmen an verschiedenen Tagen sowie geplante Einmaleinnahmen:",
                    "bullets": [
                        "<strong>Zukünftige geplante Einnahmen (automatischer Cashflow-Engpass):</strong> Aktive wiederkehrende und einmalige Einnahmen mit Fälligkeit strikt nach heute (und bei Wochenendverschiebung nach dem nominellen Hauptzahltag des Zeitraums) sowie vor dem nächsten Hauptzahltag werden automatisch anhand des engsten Prüfpunkts einbezogen &mdash; spätere Ausgaben lösen keinen Fehlbetrag aus und du gibst nie Geld vor Eingang aus.",
                        "<strong>Klare Beschriftung und exakte Aufschlüsselung:</strong> Sobald kommendes Einkommen den Betrag über den reinen Kassenbestand hebt, wechselt die Überschrift zu <code>FREI VERFÜGBAR &middot; KOMMENDES EINKOMMEN BERÜCKSICHTIGT</code> (mit dem Hinweis <code>Prognose für den gesamten Zeitraum bis &hellip;</code> darunter, falls der Engpass früher endet). Tippe auf die Info-Taste für die <strong>Berechnung</strong>, um <strong>Hier addierte Einnahmen</strong>, <strong>Für Ausgaben vor dem [Datum] zurückgelegt</strong> und die chronologische Liste <strong>Danach, bis zum Zahltag</strong> einzusehen.",
                        "<strong>Überfällige und heute fällige Einnahmen:</strong> Überfällige oder heute erwartete Einnahmen (wiederkehrend wie einmalig) werden nie im Voraus eingerechnet &mdash; sie erscheinen als Erinnerung und zählen erst, wenn du sie als <strong>Erhalten</strong> markierst (oder in deinen <strong>Saldo</strong> übernimmst). Ausgefallene Einnahmen lassen sich ohne Saldoänderung als <strong>Einnahme ausgefallen</strong> markieren.",
                        "<strong>Keine Doppelzählung bei Erhalt:</strong> Wenn du eine einbezogene kommende Einnahme als <strong>Erhalten</strong> markierst und zum <strong>Saldo</strong> addierst, geht sie sauber ohne Doppelzählung in deinen Kontostand über."
                    ]
                },
                {
                    "question": "Wie funktionieren Bestimmte Monate, Jährlich, Wöchentlich, Alle 2 Wochen und Einmalig?",
                    "intro": "PlusMinus bildet regelmäßige Intervalle, unregelmäßige Rhythmen und einmalige Posten in <strong>Plan</strong> und <strong>Aktuell</strong> getrennt ab:",
                    "bullets": [
                        "<strong>Monatliche Normalisierung in Plan:</strong> Wöchentliche Posten werden mit <code>&times; 52 &divide; 12</code> normalisiert, zweiwöchentliche mit <code>&times; 26 &divide; 12</code>, <strong>Bestimmte Monate</strong> (z. B. Januar &amp; Oktober oder Quartalsvorlagen) mit <code>&times; ausgewählte Monate &divide; 12</code> und jährliche mit <code>&divide; 12</code>.",
                        "<strong>Voller Abzug in Aktuell:</strong> Jährliche Ausgaben und Ausgaben für bestimmte Monate werden in dem Zahlungszeitraum voll abgezogen, in dem sie fällig werden. Bei wiederkehrenden Ausgaben kann bei Bedarf auch <strong>Kein bestimmter Tag</strong> gewählt werden.",
                        "<strong>Einmalige Posten &amp; Direktbearbeitung:</strong> Einmalige Einnahmen und Ausgaben (z. B. eine Steuerrückzahlung oder Autoreparatur) erhalten ein genaues Datum und bleiben aus der Monatsbasis in <strong>Plan</strong> außen vor; in <strong>Plan</strong> findest du sie unter <strong>Einmalige Buchungen</strong> mit Suche und den Filtern <strong>Offen</strong>, <strong>Erledigt</strong> und <strong>Alle</strong>. In <strong>Aktuell</strong> werden einmalige Ausgaben bei Fälligkeit voll abgezogen, geplante zukünftige Einmaleinnahmen vor dem nächsten Zahltag fließen in die Cashflow-Prüfung von <strong>Frei verfügbar</strong> ein, ohne vorab ausgegeben zu werden, und jede wiederkehrende oder einmalige Zeile lässt sich dort direkt durch Tippen bearbeiten."
                    ]
                },
                {
                    "question": "Wie funktionieren Kategorien und die Plananalyse?",
                    "intro": "Kategorien zeigen dir in <strong>Plan</strong>, wie sich deine monatlichen Einnahmen verteilen:",
                    "bullets": [
                        "<strong>17 optionale Kategorien:</strong> Ausgaben lassen sich 17 optionalen Kategorien zuordnen, etwa Wohnen, Nebenkosten, Abos, Versicherungen, Darlehen, Kreditkarten &amp; Konsumkredite und Mobilität. Kategoriesummen zeigen geplante Monatszahlungen, nicht offene Schuldenstände.",
                        "<strong>Plananalyse:</strong> Tippe unter der Monatsübersicht in <strong>Plan</strong> auf <strong>Plananalyse</strong>, um <strong>Wohin deine Einnahmen fließen</strong> zu öffnen und aktive wiederkehrende Kategorien (sowie Ohne Kategorie und Essensbudget) nach Monatsbetrag und Einkommensanteil zu vergleichen."
                    ]
                },
                {
                    "question": "Wie funktioniert die Schuldenübersicht?",
                    "intro": "Mit der optionalen Schuldenübersicht verfolgst du Darlehen, Kreditkarten und Konsumkredite direkt in deinem Budget ohne doppelte Zählung:",
                    "bullets": [
                        "<strong>Optionale Erfassung in Plan &amp; Aktuell:</strong> Lege eine Schuld unter <strong>Plan &rarr; Schulden</strong> in der Kategorie <strong>Darlehen</strong> oder <strong>Kreditkarten &amp; Konsumkredite</strong> mit Restschuld, nominalem Jahreszins, optionaler fester Gebühr pro Monatsrate und optionalem Mindesttilgungs-Prozentsatz an. Sobald Schulden erfasst sind, zeigt auch <strong>Aktuell</strong> unterhalb der <strong>Essensschätzung</strong> eine ausklappbare Übersicht <strong>Schulden</strong> (nach Kategorie gruppiert), ohne zusätzliche Abzüge bei „Frei verfügbar“.",
                        "<strong>Verknüpfte Zahlungen ohne Doppelzählung:</strong> In der Detailansicht einer Schuld kannst du höchstens einen monatlichen Rückzahlungsplan (<strong>Rückzahlungsplan hinzufügen</strong>) sowie beliebig viele einmalige Sondertilgungen (<strong>Sondertilgung hinzufügen</strong>) verknüpfen. Die gesamte Rate zählt einmalig als normale Budgetausgabe, während nur der Tilgungsanteil die Schuld senkt; Sondertilgungen bestehen zu 100 % aus Tilgung ohne Zinsen oder Gebühren. Verknüpfte Zahlungen lassen sich auch per Tipp in <strong>Aktuell</strong> bearbeiten oder pausieren (Sondertilgungen können dort ebenfalls gelöscht werden).",
                        "<strong>Als bezahlt markieren, bearbeiten und Widerrufen:</strong> Beim Markieren einer verknüpften Monatsrate als bezahlt verwendet PlusMinus standardmäßig die geplante Tilgung; unter <strong>Einen anderen Betrag bezahlt?</strong> kannst du Gesamtbetrag und Tilgung anpassen. <strong>Widerrufen</strong> stellt die Restschuld unabhängig von deiner Saldo-Auswahl wieder her. Wenn du Restschuld, Zinssatz, Gebühr oder Mindestprozentsatz änderst, fragt PlusMinus für einen verknüpften Monatsplan nach <strong>Rate aktualisieren</strong> oder <strong>Aktuelle Rate beibehalten</strong>; beim Löschen einer Schuld entscheidest du, ob verknüpfte Ausgaben behalten oder gelöscht werden.",
                        "<strong>Transparente Zinsschätzungen:</strong> Jede Schuld zeigt monatliche und jährliche <strong>Geschätzte Zinsen</strong> bei aktuellem Stand und Zinssatz. Zinsen werden nie automatisch aufgeschlagen, und manuelle Schuldenkorrekturen verändern niemals deinen <strong>Saldo</strong>."
                    ]
                },
                {
                    "question": "Wie funktioniert „Raten vergleichen“ zur Rückzahlungs-Schätzung?",
                    "intro": "In jeder erfassten Schuld zeigt dir <strong>Raten vergleichen</strong>, wie sich unterschiedliche Monatsraten auf Laufzeit und Gesamtkosten auswirken:",
                    "bullets": [
                        "<strong>Drei Rückzahlungsarten:</strong> Wechsle zwischen <strong>Feste Monatsrate</strong>, <strong>Feste Tilgung</strong> und <strong>Mindestprozentsatz</strong>. Die Auswahl gilt nur für die Simulation und verändert niemals deinen gespeicherten Rückzahlungsplan.",
                        "<strong>Laufzeit und Kostenübersicht:</strong> Vergleiche deinen aktuellen Plan mit einer Testrate und sieh Anzahl der Monatsraten, geschätztes Rückzahlungsdatum, Gesamtzahlung, Gesamtzinsen, Zinsen in den ersten 12 Monaten, Gesamtgebühren, kombinierte Zinsen und Gebühren sowie Ersparnis oder Mehrkosten (inklusive aktiver offener zukünftiger Sondertilgungen). Alle Details stehen unter <strong>Kostenübersicht</strong> und <strong>Annahmen zur Berechnung</strong>.",
                        "<strong>Ersparnis nach Jahr:</strong> Sobald beide Berechnungen vorliegen, öffnet ein Tipp auf die Ersparnis im ersten Jahr <strong>Ersparnis nach Jahr</strong> mit auswählbaren Jahresbalken, kumulierter Ersparnis und exakter Jahresliste.",
                        "<strong>Gefahrlos ausprobieren:</strong> Vergleiche sind rein schreibgeschützt und verändern weder deinen Rückzahlungsplan noch deinen Schuldenstand oder dein Budget."
                    ]
                },
                {
                    "question": "Wie funktionieren Hauptzahltag und die Verschiebung aufs Wochenende?",
                    "intro": "Dein <strong>Hauptzahltag</strong> unter <strong>Einstellungen &rarr; Budgetzeitraum</strong> verankert deine Zahlungszeiträume und die Zurücksetzung des Essensbudgets:",
                    "bullets": [
                        "<strong>Tage 1&ndash;31 mit Monatslängen-Anpassung:</strong> Wähle deinen Hauptzahltag von Tag 1 bis 31. In kürzeren Monaten (z. B. Februar oder Monate mit 30 Tagen) wird das Datum automatisch auf den letzten Tag des Monats gekürzt.",
                        "<strong>Wochenendverschiebung auf Freitag:</strong> Aktiviere <strong>Am Freitag auszahlen, wenn der Zahltag auf ein Wochenende fällt</strong>, wenn dein Gehalt bei einem Samstag oder Sonntag bereits am vorherigen Freitag eingeht.",
                        "<strong>Vorschau der nächsten Zahltage:</strong> Direkt in der Auswahl für den <strong>Hauptzahltag</strong> siehst du die nächsten effektiven Zahltage vor dem Speichern."
                    ]
                },
                {
                    "question": "Was sind Im nächsten Zeitraum, vorzeitiges Bezahlen und Ältere Rechnungen als übersprungen markieren?",
                    "intro": "PlusMinus hilft dir, vorauszuschauen und vergangene Zeiträume aufgeräumt zu halten:",
                    "bullets": [
                        "<strong>Im nächsten Zeitraum &amp; vorzeitiges Bezahlen:</strong> Klappe in <strong>Aktuell</strong> den Bereich <strong>Im nächsten Zeitraum</strong> auf, um Ausgaben nach deinem nächsten Hauptzahltag anzusehen. Wenn du eine davon schon vorab bezahlt hast, hake sie dort mit demselben Saldoabgleich ab.",
                        "<strong>Ältere offene Ausgaben (Ältere Rechnungen als übersprungen markieren):</strong> Unbezahlte Ausgaben von vor dem vorherigen Zeitraum (bis zu 24 Monate zurück) verringern nicht dein aktuelles <strong>Frei verfügbar</strong>, sondern erscheinen in einem Hinweisbanner mit der Aktion <strong>Ältere Rechnungen als übersprungen markieren</strong> (ohne deinen Saldo zu verändern)."
                    ]
                },
                {
                    "question": "Wie funktioniert das Finden von Einnahmen und Rechnungen aus einer Bank-CSV?",
                    "intro": "PlusMinus kann eine aus deinem Online-Banking exportierte CSV-Datei lokal auf deinem Gerät auswerten und wiederkehrende monatliche Einnahmen sowie Rechnungen ganz ohne Bankverbindung vorschlagen:",
                    "bullets": [
                        "<strong>Wo du die Funktion findest:</strong> Wähle beim ersten Start <strong>Mit CSV-Import starten</strong> oder öffne <strong>Einnahmen und Rechnungen in CSV finden</strong> in Schritt 2 der Einrichtung bzw. unter <strong>Einstellungen &rarr; Daten &amp; Datenschutz</strong>.",
                        "<strong>Jede Bank, bis zu 2 MB:</strong> Exportiere 2&ndash;3 vollständige Monate deiner Kontoumsätze als CSV-Datei (ohne Bankauswahl oder Login) und bestätige, dass die Beträge deiner Budgetwährung entsprechen (es erfolgt keine Währungsumrechnung).",
                        "<strong>Interaktive CSV-Vorschau &amp; strenge Prüfung:</strong> Vor der Analyse zeigt die <strong>CSV-Vorschau</strong> bis zu 10 erkannte Beispielbuchungen sowie Gesamtzahlen für Buchungen, vorgemerkte Reservierungen, Nullbeträge und Fehler. Du kannst Zeichencodierung (UTF-8, Windows-1252, UTF-16 LE/BE), Trennzeichen (Semikolon, Komma, Tab, senkrechter Strich), Kopf- und erste Datenzeile, Spaltenzuordnung (vorzeichenbehafteter Betrag oder getrennte Soll-/Haben-Spalten, Ausweichname, optionale Währung), Datumsreihenfolge sowie Dezimal- und Tausendertrennzeichen anpassen. Fehlerhafte Zeilen werden niemals stillschweigend übersprungen.",
                        "<strong>Prüfen vor dem Speichern:</strong> PlusMinus schlägt regelmäßige monatliche Muster samt passender Einzelumsätze als temporären Nachweis vor. Jeder Vorschlag öffnet den gewohnten Editor zum Anpassen vor dem Speichern; Duplikate werden verhindert, gespeicherte Posten starten beim nächsten zukünftigen Termin, dein <strong>Saldo</strong> wird stets separat eingetragen und alle CSV-Rohdaten werden beim Verlassen verworfen."
                    ]
                },
                {
                    "question": "Verbindet sich PlusMinus mit meiner Bank, erfasst es Analysen oder synchronisiert es in die Cloud?",
                    "intro": "Nein. PlusMinus ist eine lokale App ohne Tracking:",
                    "bullets": [
                        "<strong>Speicherung auf deinem Gerät:</strong> Kontostände, Einnahmen, Ausgaben, erfasste Schulden, Zahlungsverlauf und Einstellungen bleiben lokal auf deinem iPhone oder iPad. Auch <strong>Einnahmen und Rechnungen in CSV finden</strong> arbeitet ausschließlich lokal auf dem Gerät und speichert keine Transaktionshistorie.",
                        "<strong>Keine Konten oder Bankverbindungen:</strong> PlusMinus erfordert keinen Account und fragt niemals nach Bankzugängen oder Open-Banking-Zugriff.",
                        "<strong>Kein Tracking und keine Werbung:</strong> Es gibt keine Analyse-SDKs, keine Werbe-IDs und keine automatische Cloud-Synchronisierung im Hintergrund."
                    ]
                },
                {
                    "question": "Wie funktionieren Backup &amp; Wiederherstellung sowie Alle Daten zurücksetzen?",
                    "intro": "Du kannst deine lokalen Budgetdaten in den Einstellungen, über die Erinnerung in Plan oder direkt beim ersten Start sichern, wiederherstellen oder zurücksetzen:",
                    "bullets": [
                        "<strong>Backup erstellen &amp; Erinnerung:</strong> Öffne <strong>Einstellungen &rarr; Daten &amp; Datenschutz &rarr; Backup &amp; Wiederherstellung</strong> und tippe auf <strong>Backup erstellen</strong>, um eine lesbare JSON-Datei (<code>.plusminusbackup</code>, nicht passwortgeschützt) mit deinem Budget, erfassten Schulden und Verlauf in iCloud Drive, lokal oder an einem beliebigen Ort in „Dateien“ zu speichern. Sobald mindestens eine aktive wiederkehrende Einnahme und Ausgabe vorhanden sind, zeigt <strong>Plan</strong> zudem eine dezente Backup-Erinnerung, bis du ein Backup erstellst/wiederherstellst oder auf <strong>Erinnerung ausblenden</strong> tippst.",
                        "<strong>Aus Backup wiederherstellen:</strong> Tippe in den Einstellungen oder direkt auf dem Willkommensbildschirm der Ersteinrichtung auf <strong>Aus Backup wiederherstellen</strong> und wähle eine gültige <code>.plusminusbackup</code>-Datei (bis zu 50 MB). Dabei werden alle aktuellen Budgetdaten (inklusive Schulden) ersetzt und der Saldo vom Erstellungszeitpunkt des Backups wiederhergestellt; App-Sprache und Erscheinungsbild bleiben unverändert.",
                        "<strong>Alle Daten zurücksetzen:</strong> Unter <strong>Einstellungen &rarr; Daten &amp; Datenschutz</strong> löscht <strong>Alle Daten zurücksetzen</strong> nach doppelter Bestätigung alle lokalen Budgetdaten (inklusive Schulden) und Einstellungen auf diesem Gerät (inklusive ausgeblendeter Erinnerungen und Listensortierungen) und kehrt mit dunklem Erscheinungsbild und Systemstandard-Sprache zur Ersteinrichtung zurück. Exportierte Backupdateien und System-Backups von iOS werden nicht gelöscht."
                    ]
                },
                {
                    "question": "Welche Sprachen, Währungen, Erscheinungsbilder und Geräte werden unterstützt?",
                    "intro": "PlusMinus passt sich an deine bevorzugte Sprache, Währung und Optik an:",
                    "bullets": [
                        "<strong>Sprachen:</strong> Direkt unter <strong>Einstellungen &rarr; Sprache</strong> umschaltbar zwischen <strong>Systemstandard</strong>, <strong>English</strong>, <strong>Suomi</strong>, <strong>Svenska</strong>, <strong>Deutsch</strong>, <strong>Espa&ntilde;ol</strong> und <strong>Fran&ccedil;ais</strong> – ohne App-Neustart.",
                        "<strong>Währungen:</strong> Unterstützt <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD</strong> und <strong>JPY</strong> unter <strong>Einstellungen &rarr; Währung</strong>.",
                        "<strong>Erscheinungsbild:</strong> Standardmäßig <strong>Dunkel</strong>, wählbar zwischen <strong>Systemstandard</strong>, <strong>Dunkel</strong> und <strong>Hell</strong> unter <strong>Einstellungen &rarr; Erscheinungsbild</strong>.",
                        "<strong>Unterstützte Geräte:</strong> Entwickelt für iPhone und iPad mit <strong>iOS 26 oder neuer</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Monatsbudget & Frei verfügbar für iPhone und iPad",
            "desc": "Sieh auf einen Blick, was du aktuell sicher ausgeben kannst, ohne jeden Einkauf einzutragen. Lokale Budget-App mit optionaler Schuldenübersicht und Ratenvergleich, CSV-Import, Plananalyse, Essensbudget-Anteilung und ohne Bankverbindung.",
            "canonical": f"{BASE_URL}/plusminus/de/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "Sieh, was du aktuell sicher ausgeben kannst.",
            "subtitle": "Lege wiederkehrende Einnahmen, Ausgaben, deinen Zahltag und dein monatliches Essensbudget einmal fest &ndash; manuell oder per Bank-CSV. Ein Blick auf deinen Saldo zeigt dir, was frei verfügbar ist, ohne jeden Kaffee zu notieren.",
            "section1_title": "So funktioniert PlusMinus",
            "features": [
                ("Frei verfügbar in Echtzeit", "Saldo, offene Ausgaben, geschätztes Restbudget für Essen und geplante kommende Einnahmen am engsten Cashflow-Punkt bewertet, Schritt für Schritt nachvollziehbar."),
                ("Monatsplan", "Getrennte Monatsübersicht, die wöchentliche, zweiwöchentliche, jährliche und für bestimmte Monate geplante Ausgaben glättet &mdash; inklusive Plananalyse, Suche und Sortierung &mdash; ohne dass der heutige Saldo stört."),
                ("Schuldenübersicht", "Verfolge Darlehen, Kreditkarten und Konsumkredite mit verknüpften Monatsraten, Sondertilgungen, Zinsschätzungen und Aktuell-Übersicht ohne Doppelzählung."),
                ("Raten vergleichen", "Teste Feste Monatsrate, Feste Tilgung und Mindestprozentsatz inklusive Ersparnis nach Jahr &mdash; ohne dein gespeichertes Budget zu verändern."),
                ("Bank-CSV-Import", "Werte 2&ndash;3 Monate Kontoumsätze aus einer beliebigen Bank-CSV lokal auf dem Gerät mit Live-Vorschau und Formatwahl aus, und prüfe Vorschläge vor dem Speichern."),
                ("Privat &amp; lokal zuerst", "Alles bleibt auf deinem Gerät. Keine Konten, keine Bank-Logins, keine Analysen und kein Tracking."),
            ],
            "section2_title": "Wichtige Funktionen",
            "list_items": [
                "Schrittweise Berechnung mit genauen Daten, Rücklagen, kommenden Einnahmen und weiteren Ereignissen bis zum Zahltag",
                "Optionale Schuldenübersicht für Darlehen, Kreditkarten und Konsumkredite mit verknüpften Monats- und Sondertilgungen",
                "Raten vergleichen für Feste Monatsrate, Feste Tilgung und Mindestprozentsatz samt Ersparnis nach Jahr",
                "Lokaler CSV-Import (Einnahmen und Rechnungen in CSV finden) mit CSV-Vorschau, Formateinstellungen und manueller Prüfung",
                "Automatische tägliche Essensbudget-Anteilung mit optionaler eigener Schätzung für den Zeitraum",
                "Schutz vor doppeltem Abzug beim Bezahlen von Ausgaben und Aktualisieren des Saldos",
                "Rhythmen für wöchentlich, alle 2 Wochen, monatlich, bestimmte Monate, jährlich und einmalig &ndash; direkt in Plan oder Aktuell bearbeitbar",
                "Plananalyse über 17 Ausgabenkategorien und das Essensbudget sowie durchsuchbare, sortierbare Plan-Listen",
                "Zahltagsverschiebung auf Freitag am Wochenende, Monatslängen-Anpassung und Vorschau „Im nächsten Zeitraum“",
                "Manuelles Backup und Wiederherstellung über „Dateien“ (auch beim Start), 6 Sprachen, 10 Währungen sowie Dunkel- und Hellmodus",
            ],
            "closing_title": "Demnächst im App Store",
            "closing_body": "PlusMinus wurde für iPhone und iPad entwickelt und wird für die Veröffentlichung vorbereitet.",
            "testflight_btn": "Über TestFlight testen",
            "beta_note": "Begrenzter öffentlicher Test (bis zu 100 Tester) &middot; iPhone &amp; iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "FAQ",
            "privacy_btn": "Datenschutzerklärung",
            "support_btn": "Support",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Sprachauswahl",
            "featureList": [
                "Echtzeit-Berechnung von „Frei verfügbar“ bis zum nächsten Hauptzahltag mit Cashflow-Prüfung für mehrere und einmalige Einnahmen",
                "Optionale Schuldenübersicht mit verknüpften Rückzahlungsplänen, Sondertilgungen und Zinsschätzungen",
                "Ratenvergleich (Feste Monatsrate, Feste Tilgung, Mindestprozentsatz) inklusive Ersparnis nach Jahr",
                "Lokaler Bank-CSV-Import (Einnahmen und Rechnungen in CSV finden) mit interaktiver CSV-Vorschau und Prüfung vor dem Speichern",
                "Normalisierter Monatsbudget-Plan und Plananalyse über 17 Ausgabenkategorien",
                "Automatische tägliche Essensbudget-Anteilung mit eigener Zeitraum-Anpassung",
                "Zwei-Optionen-Schutz vor doppeltem Abzug beim Bezahlen von Ausgaben",
                "Zeitpläne für bestimmte Monate, jährlich, wöchentlich, alle 2 Wochen und einmalig",
                "Lokale Speicherung mit manuellem Backup und Wiederherstellung über Dateien",
            ],
        },
        "privacy": {
            "title": "Datenschutzerklärung für PlusMinus",
            "desc": "Lies die Datenschutzerklärung von PlusMinus: lokale Budgetierung auf deinem Gerät ohne Konten, Analysen, Bankverbindungen oder Tracking.",
            "heading": "Datenschutzerklärung für PlusMinus",
            "last_updated": "Zuletzt aktualisiert: 5. Dezember 2026",
            "sections": [
                (
                    "Daten auf deinem Gerät",
                    [
                        "PlusMinus ist eine lokal funktionierende Budget-App. Dein Budget wird nicht an Entwickler:innen gesendet.",
                        "Kontostände, Einnahmen, Ausgaben, erfasste Schulden, Zahlungsverlauf und Budgeteinstellungen werden auf deinem Gerät gesichert. Sprache, Erscheinungsbild, Listensortierungen und ausgeblendete Erinnerungen werden als lokale Einstellungen gesichert.",
                    ],
                ),
                (
                    "Tracking und Datenerhebung",
                    [
                        "PlusMinus hat keine Konten, Werbung, Analysen, Bankverbindungen oder automatische Cloud-Synchronisierung. Die App erhebt keine personenbezogenen Daten und verfolgt dich nicht über Apps oder Websites hinweg.",
                    ],
                ),
                (
                    "Backups und Dateien",
                    [
                        "Beim Erstellen eines Backups werden dein Budget, erfasste Schulden und dein Zahlungsverlauf an den von dir in „Dateien“ ausgewählten Speicherort exportiert. Backupdateien sind lesbar und nicht passwortgeschützt. Wenn du iCloud Drive oder einen anderen Anbieter wählst, sichert dieser Anbieter die Datei gemäß seinen eigenen Nutzungsbedingungen und seiner Datenschutzerklärung.",
                        "System-Backups deines Geräts können je nach deinen Apple-Backup-Einstellungen auch App-Daten enthalten. PlusMinus hat keine Kontrolle über diese Backups.",
                    ],
                ),
                (
                    "Löschen deiner Daten",
                    [
                        "Verwende <strong>Alle Daten zurücksetzen</strong> in <strong>Einstellungen &rarr; Daten &amp; Datenschutz</strong>, um das von PlusMinus auf diesem Gerät gesicherte Budget und die Einstellungen zu löschen. Exportierte Dateien und System-Backups werden nicht gelöscht; verwalte diese separat in „Dateien“ oder in den Backup-Einstellungen deines Geräts.",
                    ],
                ),
                (
                    "Datenschutz für Kinder",
                    [
                        "PlusMinus erhebt keine personenbezogenen Daten von Kindern oder anderen Nutzer:innen.",
                    ],
                ),
                (
                    "Änderungen dieser Datenschutzerklärung",
                    [
                        "Diese Datenschutzerklärung kann aktualisiert werden, wenn sich die Funktionen oder Datenpraktiken von PlusMinus ändern. Alle Aktualisierungen werden auf dieser Seite veröffentlicht.",
                    ],
                ),
            ],
            "contact_heading": "Kontakt",
            "contact_intro": "Wenn du Fragen zu dieser Datenschutzerklärung hast, kontaktiere bitte:",
            "about_link": "Über PlusMinus",
            "faq_link": "FAQ",
            "support_link": "PlusMinus Support",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Sprachauswahl",
        },
    },
    "es": {
        "home_href": "../../es/",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "Soporte de PlusMinus – Ayuda y contacto",
            "desc": "Obtén ayuda con PlusMinus, la app de presupuestos local para iPhone y iPad, o ponte en contacto con el soporte de PlusMinus.",
            "heading": "Soporte de PlusMinus",
            "thank_you": "Gracias por usar PlusMinus.",
            "faq_card_title": "Consulta primero las preguntas frecuentes (FAQ)",
            "faq_card_body": "Antes de enviar un correo electrónico, revisa nuestras preguntas frecuentes. Encontrarás respuestas claras sobre Disponible para gastar, la diferencia entre Actual y Plan, el análisis del plan, el seguimiento de deudas y la comparación de cuotas, el prorrateo del presupuesto de comida, la protección frente a deducciones dobles, la importación local de CSV, las copias de seguridad y la privacidad.",
            "faq_card_action": "Ver preguntas frecuentes (FAQ)",
            "card_title": "Solución de problemas e información útil",
            "tips": [
                (
                    "El importe Disponible para gastar parece más alto o más bajo de lo esperado:",
                    "Asegúrate de que <strong>Saldo</strong> coincide con tu saldo actual y revisa los gastos pendientes o vencidos en <strong>Actual</strong>. Los ingresos futuros programados antes de tu próximo día de cobro principal se incluyen automáticamente, mientras que los ingresos vencidos y previstos para hoy cuentan cuando los marcas como recibidos. Toca el botón de información junto a Disponible para ver el <strong>Cálculo del disponible</strong>, o consulta <strong>Ajustes &rarr; Funcionamiento de PlusMinus &rarr; Cómo funcionan los cálculos</strong>."
                ),
                (
                    "Evitar deducciones dobles al marcar gastos como pagados:",
                    "Cuando tocas <strong>Marcar como pagado</strong>, PlusMinus te pregunta si debe <strong>Restar del saldo</strong> o mantener el saldo sin cambios porque <strong>El saldo ya lo refleja</strong>. Si primero actualizas tu saldo manualmente, los chips de conciliación rápida te permiten marcar gastos vencidos sin volver a restarlos, y <strong>Deshacer</strong> revierte cualquier error al instante."
                ),
                (
                    "Encontrar ingresos y facturas recurrentes desde un CSV bancario:",
                    "Abre <strong>Ajustes &rarr; Datos y privacidad &rarr; Buscar ingresos y facturas en CSV</strong> (o elige <strong>Empezar importando un CSV</strong> en la configuración inicial) para analizar 2&ndash;3 meses completos de movimientos exportados (hasta 2 MB) localmente en tu dispositivo. Revisa el formato y las filas de muestra en la <strong>Vista previa del CSV</strong> y guarda solo lo que quieras &mdash; el historial de transacciones se descarta y tu <strong>Saldo</strong> se introduce por separado."
                ),
                (
                    "Seguir deudas sin descontar los pagos dos veces:",
                    "Añade préstamos, tarjetas de crédito o créditos al consumo de forma opcional en <strong>Plan &rarr; Deudas</strong> y consulta los saldos pendientes también en <strong>Actual</strong>. Los planes de pagos mensuales y las amortizaciones extra vinculados se incluyen una sola vez entre tus gastos normales para que los saldos de deudas nunca reduzcan Disponible para gastar dos veces; al marcar un pago como pagado, solo la amortización del capital reduce la deuda. Con <strong>Comparar cuotas</strong> puedes estimar el plazo, los intereses, las comisiones y el ahorro anual sin modificar tu presupuesto guardado."
                ),
                (
                    "Copias de seguridad y cambio a otro dispositivo:",
                    "PlusMinus almacena todos los datos del presupuesto de forma local en tu dispositivo. Para mover tu presupuesto o guardar una copia, abre <strong>Ajustes &rarr; Datos y privacidad &rarr; Copia de seguridad y restauración</strong> (o toca <strong>Crear copia de seguridad</strong> en el recordatorio de <strong>Plan</strong>) para guardar un archivo <code>.plusminusbackup</code> mediante Archivos &mdash; incluidas tus deudas registradas y su historial. Puedes restaurar una copia desde Ajustes o directamente mediante <strong>Restaurar desde copia de seguridad</strong> en la pantalla de bienvenida; al restaurar se reemplazan todos los datos actuales del presupuesto y se restablece el saldo tal como estaba cuando se creó la copia de seguridad, manteniendo sin cambios el idioma y el aspecto de la app."
                ),
            ],
            "contact_intro": "Si no encontraste respuesta en las preguntas frecuentes, tienes un problema o quieres enviarnos comentarios, escribe a:",
            "email_label": "Correo electrónico:",
            "report_tip": "Al informar de un problema, resulta útil indicar el modelo de dispositivo (iPhone o iPad), la versión de iOS y una breve descripción del fallo.",
            "about_link": "Acerca de PlusMinus",
            "faq_link": "Preguntas frecuentes",
            "privacy_link": "Política de privacidad",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Selección de idioma",
        },
        "faq": {
            "title": "PlusMinus FAQ – Preguntas frecuentes",
            "site_nav_aria": "Navegación del sitio",
            "desc": "Preguntas frecuentes y guías de PlusMinus para iPhone y iPad: Disponible para gastar, Actual vs. Plan, análisis del plan, seguimiento de deudas y comparación de cuotas, presupuesto de comida, prevención de cobro doble, meses seleccionados, importación local de CSV, copias de seguridad, privacidad e idiomas.",
            "back_label": "&larr; Soporte de PlusMinus",
            "about_link": "Acerca de PlusMinus",
            "privacy_link": "Política de privacidad",
            "heading": "Preguntas frecuentes",
            "subtitle": "Ayuda, reglas de cálculo y guías para PlusMinus.",
            "toc_title": "En esta página",
            "toc_tip": '¿No encuentras lo que buscas? <a href="./">Contactar con el soporte de PlusMinus &rarr;</a>',
            "back_to_top": "&uarr; Volver arriba",
            "nav_aria": "Selección de idioma",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "¿Cómo se calcula Disponible para gastar?",
                    "intro": "<strong>Actual</strong> responde a una pregunta práctica: <em>¿Cuánto dinero puedo gastar con tranquilidad ahora mismo hasta mi próximo día de cobro principal?</em> Parte de una fórmula clara y contempla automáticamente los ingresos futuros programados:",
                    "bullets": [
                        "<strong>Saldo:</strong> Tu saldo bancario o en efectivo actualizado manualmente ahora mismo, junto con la fecha relativa de su última actualización.",
                        "<strong>Menos gastos pendientes:</strong> Los gastos recurrentes pendientes y los gastos puntuales que vencen antes de tu próximo día de cobro principal, además de los gastos pendientes vencidos del ciclo de cobro inmediatamente anterior.",
                        "<strong>Menos estimación de comida restante:</strong> Tu presupuesto de comida restante estimado para el horizonte de flujo de caja activo.",
                        "<strong>Punto más ajustado del flujo de caja con ingresos próximos:</strong> Los ingresos futuros programados antes de tu próximo día de cobro principal se evalúan en cada punto de control y al final del ciclo para elegir el punto más ajustado, de modo que los gastos posteriores no generen déficits falsos ni gastes dinero por adelantado. Consulta <a href=\"#faq-5\">¿Cómo afectan los ingresos próximos a Disponible para gastar?</a> para ver el desglose completo."
                    ],
                    "note": "<strong>Nota:</strong> Los importes se redondean al céntimo más cercano para que las líneas visibles cuadren con el total, mientras que la estimación automática de comida se redondea al alza a una unidad monetaria entera. Todas las reglas están en <strong>Ajustes &rarr; Funcionamiento de PlusMinus &rarr; Cómo funcionan los cálculos</strong>."
                },
                {
                    "question": "¿Cuál es la diferencia entre Actual y Plan?",
                    "intro": "PlusMinus separa el margen del día a día de tu referencia mensual estable en dos pestañas distintas:",
                    "bullets": [
                        "<strong>Actual:</strong> Abarca desde ahora mismo hasta tu próximo día de cobro principal. Parte de tu <strong>Saldo</strong> real, evalúa los gastos pendientes, la comida restante y cualquier ingreso futuro programado según el punto más ajustado del flujo de caja, y muestra tu importe <strong>Disponible para gastar</strong> junto con listas desplegables de <strong>Ingresos próximos</strong>, <strong>Gastos pendientes</strong> y el resumen opcional de <strong>Deudas</strong>. También puedes tocar cualquier ingreso o gasto en Actual para editarlo directamente.",
                        "<strong>Plan:</strong> Muestra tu margen mensual normalizado (<strong>Restante al mes</strong>: ingresos mensuales normalizados menos gastos mensuales normalizados menos tu presupuesto mensual de comida), totalmente independiente del saldo bancario de hoy o de la duración del ciclo. Incluye <strong>Análisis del plan</strong> (con su desglose <strong>A dónde van tus ingresos</strong> por categorías y comida), secciones desplegables de <strong>Ingresos recurrentes</strong> y <strong>Deudas</strong>, <strong>Gastos recurrentes</strong> con búsqueda y <strong>Movimientos puntuales</strong> con búsqueda y ordenación."
                    ],
                    "note": "<strong>¿Por qué dos vistas?</strong> Un seguro anual o un febrero más corto afecta al efectivo disponible hoy en <strong>Actual</strong>, mientras que <strong>Plan</strong> te confirma si tus ingresos habituales cubren tus gastos periódicos a largo plazo."
                },
                {
                    "question": "¿Cómo funciona el presupuesto de comida y puedo ajustarlo para este período?",
                    "intro": "En lugar de registrar cada ticket del supermercado, PlusMinus modela la comida como una única estimación mensual que disminuye automáticamente conforme se acerca el cobro:",
                    "bullets": [
                        "<strong>Prorrateo diario automático:</strong> PlusMinus calcula <code>Presupuesto mensual de comida &times; (días restantes hasta el próximo día de cobro &divide; días totales del ciclo de cobro actual)</code>, redondeado al alza a una unidad monetaria entera. Se incluye el día de hoy y se excluye el día de cobro.",
                        "<strong>Estimación personalizada para este período:</strong> En <strong>Actual</strong>, toca <strong>Estimación de comida</strong> para fijar un importe fijo para el período en curso (incluido cero) si ya hiciste una compra grande o estás de viaje. Tu presupuesto mensual de comida en <strong>Plan</strong> no cambia.",
                        "<strong>Restaurar el cálculo automático:</strong> Abre la hoja de <strong>Estimación de comida</strong> y toca <strong>Restaurar el cálculo automático</strong> en cualquier momento, o deja que empiece una nueva reserva automáticamente en tu próximo día de cobro principal."
                    ],
                    "note": "<strong>Nota:</strong> Las fechas de ingresos secundarios nunca restablecen el presupuesto de comida — solo tu <strong>Día de cobro principal</strong> ancla el ciclo e inicia una nueva reserva."
                },
                {
                    "question": "¿Cómo evita PlusMinus restar el mismo gasto dos veces?",
                    "intro": "Como actualizas tu saldo manualmente sin conexión bancaria, PlusMinus incorpora controles para que un gasto pagado nunca se descuente dos veces:",
                    "bullets": [
                        "<strong>Confirmación de dos opciones al marcar como pagado:</strong> Al tocar <strong>Marcar como pagado</strong>, PlusMinus pregunta si quieres <strong>Restar [importe] del saldo</strong> o dejar el saldo igual porque <strong>El saldo ya lo refleja</strong> (destacando esta opción si actualizaste tu saldo en los últimos 5 minutos).",
                        "<strong>Chips de conciliación rápida:</strong> Tras una actualización manual del saldo, los chips rápidos te permiten marcar como saldados los gastos vencidos recientemente sin volver a restarlos del saldo.",
                        "<strong>Deshacer seguro:</strong> Si te equivocas de opción, toca <strong>Deshacer</strong> al instante para restaurar tanto el gasto como cualquier cambio automático de saldo."
                    ]
                },
                {
                    "question": "¿Cómo afectan los ingresos próximos a Disponible para gastar?",
                    "intro": "PlusMinus admite una nómina principal, varios ingresos recurrentes en distintas fechas e ingresos puntuales programados:",
                    "bullets": [
                        "<strong>Ingresos futuros programados (cuello de botella automático):</strong> Los ingresos activos recurrentes y puntuales programados estrictamente después de hoy (y después del día de cobro nominal del ciclo actual cuando se aplica el adelanto por fin de semana) y antes del próximo día de cobro principal se incluyen automáticamente en <strong>Disponible para gastar</strong> mediante el punto más ajustado &mdash; evitando déficits falsos por gastos posteriores sin gastar dinero por adelantado.",
                        "<strong>Etiquetas claras y desglose exacto:</strong> Cuando los ingresos próximos elevan la cifra respecto al efectivo disponible, el título se actualiza a <code>DISPONIBLE &middot; CONSIDERANDO LOS PRÓXIMOS INGRESOS</code> (con la línea <code>Estimación del período completo hasta el &hellip;</code> debajo si el punto limitante llega antes). Toca el botón de información para abrir <strong>Cálculo del disponible</strong> y revisar <strong>Ingresos añadidos a este cálculo</strong>, <strong>Reservado para gastos anteriores al [fecha]</strong> y la lista cronológica <strong>Después, antes del día de cobro</strong>.",
                        "<strong>Ingresos vencidos y de hoy:</strong> Los ingresos vencidos o previstos para hoy (tanto recurrentes como puntuales) nunca se proyectan por adelantado &mdash; aparecen como recordatorios y cuentan solo cuando los marcas como <strong>Recibido</strong> (o los reflejas en tu <strong>Saldo</strong>). Un ingreso no recibido puede marcarse como <strong>Ingreso cancelado</strong> sin cambiar el saldo.",
                        "<strong>Sin doble cómputo al recibirlos:</strong> Al marcar un ingreso próximo incluido como <strong>Recibido</strong> y sumarlo al <strong>saldo</strong>, pasa limpiamente a tu saldo sin contarse dos veces."
                    ]
                },
                {
                    "question": "¿Cómo funcionan Meses seleccionados, Anual, Semanal, Cada 2 semanas y Puntual?",
                    "intro": "PlusMinus gestiona frecuencias periódicas, intervalos irregulares y elementos puntuales por separado en <strong>Plan</strong> y <strong>Actual</strong>:",
                    "bullets": [
                        "<strong>Normalización en Plan:</strong> Los conceptos semanales se normalizan mediante <code>&times; 52 &divide; 12</code>, los quincenales mediante <code>&times; 26 &divide; 12</code>, <strong>Meses seleccionados</strong> (como enero y octubre o trimestrales) mediante <code>&times; meses seleccionados &divide; 12</code> y los anuales mediante <code>&divide; 12</code>.",
                        "<strong>Deducción íntegra en Actual:</strong> Los gastos anuales y de meses seleccionados se descuentan íntegramente durante el ciclo en el que vencen. En gastos recurrentes también es posible elegir <strong>Sin día específico</strong>.",
                        "<strong>Elementos puntuales y edición rápida:</strong> Los ingresos y gastos de tipo <strong>Puntual</strong> (por ejemplo una devolución fiscal o una reparación del coche) tienen una fecha exacta y quedan fuera de la base mensual de <strong>Plan</strong>; en <strong>Plan</strong> se gestionan en <strong>Movimientos puntuales</strong> con búsqueda y los filtros <strong>Pendientes</strong>, <strong>Completados</strong> y <strong>Todos</strong>. En <strong>Actual</strong>, los gastos puntuales se descuentan íntegramente al vencer, los ingresos puntuales futuros antes del próximo día de cobro participan en la comprobación de flujo de caja de <strong>Disponible para gastar</strong> sin gastarse por adelantado, y tocar cualquier fila recurrente o puntual permite editarla al instante."
                    ]
                },
                {
                    "question": "¿Cómo funcionan las categorías y el Análisis del plan?",
                    "intro": "Las categorías te muestran en <strong>Plan</strong> cómo se distribuyen tus ingresos mensuales:",
                    "bullets": [
                        "<strong>17 categorías opcionales:</strong> Los gastos pueden asignarse a 17 categorías opcionales como Vivienda, Suministros, Suscripciones, Seguros, Préstamos, Tarjetas de crédito y crédito al consumo y Transporte. Los totales por categoría reflejan cuotas mensuales planificadas, no saldos pendientes de deuda.",
                        "<strong>Análisis del plan:</strong> Toca <strong>Análisis del plan</strong> bajo el resumen mensual en <strong>Plan</strong> para abrir <strong>A dónde van tus ingresos</strong>, que compara los gastos recurrentes activos por categoría (más Sin categoría y Presupuesto de comida) por importe mensual y porcentaje sobre ingresos."
                    ]
                },
                {
                    "question": "¿Cómo funciona el seguimiento de deudas?",
                    "intro": "El seguimiento opcional de deudas te permite llevar el control de préstamos, tarjetas de crédito y créditos al consumo dentro de tu presupuesto sin duplicar pagos:",
                    "bullets": [
                        "<strong>Seguimiento opcional en Plan y Actual:</strong> Añade una deuda en <strong>Plan &rarr; Deudas</strong> dentro de <strong>Préstamos</strong> o <strong>Tarjetas de crédito y crédito al consumo</strong> con su capital pendiente, tipo de interés nominal anual, comisión fija mensual opcional y porcentaje mínimo de amortización opcional. Cuando sigues deudas, <strong>Actual</strong> muestra también una sección desplegable <strong>Deudas</strong> (agrupada por categoría) debajo de <strong>Estimación de comida</strong> sin añadir deducciones extra a Disponible para gastar.",
                        "<strong>Pagos vinculados sin doble cómputo:</strong> Desde el detalle de una deuda puedes vincular como máximo un plan de pagos mensual (<strong>Añadir plan de pagos</strong>) y todas las amortizaciones extra puntuales que quieras (<strong>Añadir amortización extra</strong>). El pago completo cuenta una sola vez como un gasto normal del presupuesto, mientras que solo la amortización del capital reduce la deuda; las amortizaciones extra son 100 % capital sin intereses ni comisiones. También puedes tocar los pagos vinculados en <strong>Actual</strong> para editarlos o pausarlos (y eliminar amortizaciones extra).",
                        "<strong>Marcar como pagado, editar y Deshacer:</strong> Al marcar un pago mensual vinculado como pagado, PlusMinus aplica por defecto la amortización planificada y permite ajustar el total o el capital en <strong>¿Has pagado un importe diferente?</strong>. <strong>Deshacer</strong> restaura el capital de la deuda con independencia de tu elección sobre el saldo. Al editar el capital, interés, comisión o porcentaje mínimo de una deuda, la app pregunta si prefieres <strong>Actualizar cuota</strong> o <strong>Mantener cuota actual</strong> para su plan mensual; al eliminar una deuda puedes elegir si conservar o eliminar sus gastos vinculados.",
                        "<strong>Intereses estimados transparentes:</strong> Cada deuda muestra <strong>Intereses estimados</strong> mensuales y anuales según el saldo y tipo actuales. Los intereses nunca se acumulan automáticamente y los ajustes manuales de capital nunca alteran tu <strong>Saldo</strong>."
                    ]
                },
                {
                    "question": "¿Cómo funciona Comparar cuotas para estimar la liquidación de una deuda?",
                    "intro": "Dentro de cualquier deuda registrada, <strong>Comparar cuotas</strong> te permite comprobar cómo distintas cuotas mensuales influyen en el plazo y el coste total:",
                    "bullets": [
                        "<strong>Tres tipos de amortización:</strong> Alterna entre <strong>Cuota mensual fija</strong>, <strong>Amortización constante</strong> y <strong>Porcentaje mínimo</strong>. Cambiar de modo solo afecta a la simulación y nunca convierte ni modifica tu plan de pagos guardado.",
                        "<strong>Plazo y desglose de costes:</strong> Compara tu plan actual con una cuota hipotética para ver número de pagos mensuales, fecha estimada de liquidación, total pagado, intereses totales, intereses de los primeros 12 meses, comisiones totales, intereses y comisiones combinados y ahorro o coste adicional (incluidas amortizaciones extra futuras activas y pendientes). Encontrarás todo el detalle en <strong>Desglose de costes</strong> y <strong>Supuestos del cálculo</strong>.",
                        "<strong>Ahorro por año:</strong> Cuando ambas estimaciones se completan, toca la fila de ahorro del primer año para abrir <strong>Ahorro por año</strong> con barras anuales seleccionables, ahorro acumulado y lista exacta año por año.",
                        "<strong>Seguro para probar:</strong> Las comparaciones son de solo lectura y nunca modifican tu plan de pagos guardado, el saldo de la deuda ni tu presupuesto."
                    ]
                },
                {
                    "question": "¿Cómo funcionan el Día de cobro principal y el ajuste por fin de semana?",
                    "intro": "Tu <strong>Día de cobro principal</strong> en <strong>Ajustes &rarr; Ciclo del presupuesto</strong> marca el inicio y reinicio de tus ciclos y del presupuesto de comida:",
                    "bullets": [
                        "<strong>Días 1&ndash;31 con ajuste en meses cortos:</strong> Elige tu día principal de cobro del 1 al 31. En meses más cortos (como febrero o meses de 30 días), PlusMinus ajusta la fecha automáticamente al último día del mes.",
                        "<strong>Adelanto al viernes en fin de semana:</strong> Activa <strong>Pasar el día de cobro al viernes si cae en fin de semana</strong> si cobras el viernes anterior cuando tu día de cobro cae en sábado o domingo.",
                        "<strong>Vista previa del ciclo:</strong> En el selector de <strong>Día de cobro principal</strong> puedes consultar los próximos días efectivos de cobro antes de guardar."
                    ]
                },
                {
                    "question": "¿Qué son Próximo período, el pago anticipado y Marcar facturas antiguas como omitidas?",
                    "intro": "PlusMinus te ayuda a anticiparte al siguiente ciclo y mantener limpios los períodos anteriores:",
                    "bullets": [
                        "<strong>Próximo período y pago anticipado:</strong> Despliega <strong>Próximo período</strong> en <strong>Actual</strong> para previsualizar los gastos que vencen después de tu próximo día de cobro principal. Si ya pagaste uno por adelantado, márcalo ahí mismo con la misma comprobación de saldo.",
                        "<strong>Gastos antiguos sin saldar (Marcar facturas antiguas como omitidas):</strong> Los gastos impagados anteriores al ciclo previo (hasta 24 meses atrás) no se descuentan de tu <strong>Disponible para gastar</strong> actual y se muestran en un aviso específico con el botón <strong>Marcar facturas antiguas como omitidas</strong> (sin modificar tu saldo)."
                    ]
                },
                {
                    "question": "¿Cómo funciona la búsqueda de ingresos y facturas desde un CSV bancario?",
                    "intro": "PlusMinus puede analizar localmente en tu dispositivo un archivo CSV de movimientos exportado de tu banco para ayudarte a configurar ingresos y facturas mensuales recurrentes sin conexión bancaria:",
                    "bullets": [
                        "<strong>Dónde abrirlo:</strong> Elige <strong>Empezar importando un CSV</strong> en la bienvenida, o abre <strong>Buscar ingresos y facturas en CSV</strong> en el paso 2 de la configuración o en <strong>Ajustes &rarr; Datos y privacidad</strong>.",
                        "<strong>Cualquier banco, hasta 2 MB:</strong> Exporta 2&ndash;3 meses completos de movimientos bancarios en formato CSV (sin seleccionar banco ni iniciar sesión) y confirma que los importes coinciden con la moneda de tu presupuesto (no se realiza conversión de divisas).",
                        "<strong>Vista previa del CSV y validación estricta:</strong> Antes de analizar, la <strong>Vista previa del CSV</strong> muestra hasta 10 transacciones de ejemplo y los totales del archivo (transacciones, retenciones pendientes, importes cero y errores). Puedes ajustar la codificación (UTF-8, Windows-1252, UTF-16 LE/BE), el separador (punto y coma, coma, tabulación, barra vertical), la fila de encabezado y primera fila de datos, las columnas (importe con signo o débito/crédito separados, nombre alternativo y moneda opcional), el orden de fecha y los separadores decimal y de miles. Nunca se omiten filas inválidas en silencio.",
                        "<strong>Revisión antes de guardar:</strong> PlusMinus propone patrones mensuales coherentes con sus movimientos correspondientes como referencia temporal. Cada sugerencia abre el editor estándar para ajustar los datos antes de guardar; se evitan duplicados, los elementos guardados empiezan en su próxima fecha futura, tu <strong>Saldo</strong> se introduce aparte y los datos brutos del CSV se descartan al salir."
                    ]
                },
                {
                    "question": "¿PlusMinus se conecta a mi banco, recopila analíticas o sincroniza en la nube?",
                    "intro": "No. PlusMinus es una app local y sin rastreo:",
                    "bullets": [
                        "<strong>Guardado en tu dispositivo:</strong> Saldos, ingresos, gastos, deudas registradas, historial de pagos y preferencias permanecen localmente en tu iPhone o iPad. Incluso al usar <strong>Buscar ingresos y facturas en CSV</strong>, el análisis se ejecuta solo en el dispositivo y no se guarda ningún historial de movimientos.",
                        "<strong>Sin cuentas ni enlaces bancarios:</strong> PlusMinus no requiere ninguna cuenta y nunca solicita credenciales bancarias ni acceso Open Banking.",
                        "<strong>Cero rastreo ni anuncios:</strong> No hay SDK de analítica, identificadores publicitarios ni sincronización automática en la nube en segundo plano."
                    ]
                },
                {
                    "question": "¿Cómo funcionan Copia de seguridad y restauración y Restablecer todos los datos?",
                    "intro": "Puedes hacer copias de seguridad, restaurar o borrar los datos locales de tu presupuesto desde Ajustes, desde el recordatorio en Plan o restaurar directamente desde la pantalla de bienvenida:",
                    "bullets": [
                        "<strong>Crear copia de seguridad y recordatorio:</strong> Abre <strong>Ajustes &rarr; Datos y privacidad &rarr; Copia de seguridad y restauración</strong> y toca <strong>Crear copia de seguridad</strong> para exportar un archivo JSON legible (<code>.plusminusbackup</code>, sin contraseña) con tu presupuesto, deudas registradas e historial a iCloud Drive, almacenamiento local o cualquier ubicación de Archivos. Cuando tienes al menos un ingreso y un gasto recurrente activos, <strong>Plan</strong> también muestra un recordatorio discreto hasta que crees o restaures una copia o toques <strong>Descartar recordatorio</strong>.",
                        "<strong>Restaurar desde copia de seguridad:</strong> Toca <strong>Restaurar desde copia de seguridad</strong> en Ajustes o directamente en la pantalla de bienvenida durante la configuración inicial y selecciona un archivo <code>.plusminusbackup</code> válido (hasta 50 MB). Al restaurar se reemplazan todos los datos actuales del presupuesto (incluidas las deudas) y se restablece el saldo desde el momento de la copia, manteniendo sin cambios el idioma y el aspecto de la app.",
                        "<strong>Restablecer todos los datos:</strong> En <strong>Ajustes &rarr; Datos y privacidad</strong>, <strong>Restablecer todos los datos</strong> utiliza una confirmación en dos pasos para borrar todo el presupuesto (incluidas las deudas) y preferencias locales en este dispositivo (incluidos los recordatorios descartados y la ordenación de listas) y volver a la configuración inicial con aspecto Oscuro e idioma Predeterminado del sistema. Las copias exportadas y las copias del sistema iOS no se eliminan."
                    ]
                },
                {
                    "question": "¿Qué idiomas, monedas, aspectos y dispositivos son compatibles?",
                    "intro": "PlusMinus se adapta a tu idioma, moneda y aspecto preferidos:",
                    "bullets": [
                        "<strong>Idiomas:</strong> Cambia directamente en <strong>Ajustes &rarr; Idioma</strong> entre <strong>Predeterminado del sistema</strong>, <strong>English</strong>, <strong>Suomi</strong>, <strong>Svenska</strong>, <strong>Deutsch</strong>, <strong>Espa&ntilde;ol</strong> y <strong>Fran&ccedil;ais</strong> sin reiniciar la app.",
                        "<strong>Monedas:</strong> Compatible con <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD</strong> y <strong>JPY</strong> en <strong>Ajustes &rarr; Moneda</strong>.",
                        "<strong>Aspecto:</strong> <strong>Oscuro</strong> por defecto, con opciones <strong>Predeterminado del sistema</strong>, <strong>Oscuro</strong> y <strong>Claro</strong> en <strong>Ajustes &rarr; Aspecto</strong>.",
                        "<strong>Dispositivos compatibles:</strong> Diseñada para iPhone y iPad con <strong>iOS 26 o posterior</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Presupuesto mensual y Disponible para gastar para iPhone y iPad",
            "desc": "Ve de un vistazo lo que puedes gastar ahora sin registrar cada compra. Presupuesto local con seguimiento opcional de deudas y comparación de cuotas, importación de CSV bancario, análisis del plan, prorrateo diario de comida y sin conexiones bancarias.",
            "canonical": f"{BASE_URL}/plusminus/es/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "Ve cuánto puedes gastar con tranquilidad ahora mismo.",
            "subtitle": "Configura una sola vez tus ingresos recurrentes, gastos, día de cobro y presupuesto mensual de comida &mdash; a mano o desde un CSV bancario. Mira tu saldo para ver lo que tienes disponible sin anotar cada café.",
            "section1_title": "Cómo funciona PlusMinus",
            "features": [
                ("Disponible en tiempo real", "Saldo, gastos pendientes, estimación de comida restante e ingresos próximos programados evaluados en el punto más ajustado del flujo de caja, explicados paso a paso."),
                ("Plan mensual estable", "Resumen mensual independiente que normaliza gastos semanales, quincenales, anuales y de meses seleccionados &mdash; con análisis del plan, búsqueda y ordenación &mdash; sin que el saldo de hoy enturbie la foto."),
                ("Seguimiento de deudas", "Controla préstamos, tarjetas de crédito y créditos al consumo con cuotas mensuales vinculadas, amortizaciones extra, intereses estimados y vista en Actual sin doble cómputo."),
                ("Comparar cuotas", "Prueba escenarios de Cuota mensual fija, Amortización constante y Porcentaje mínimo con Ahorro por año &mdash; sin cambiar tu presupuesto guardado."),
                ("Importación de CSV bancario", "Analiza 2&ndash;3 meses de movimientos desde el CSV de cualquier banco en tu propio dispositivo con vista previa en vivo y revisión antes de guardar."),
                ("Privado y local ante todo", "Todo permanece en tu dispositivo. Sin cuentas, sin accesos bancarios, sin analíticas y sin rastreo."),
            ],
            "section2_title": "Funciones principales",
            "list_items": [
                "Cálculo del disponible paso a paso con fechas exactas, reservas, ingresos próximos y eventos restantes del ciclo",
                "Seguimiento opcional de deudas para préstamos, tarjetas y créditos al consumo con pagos mensuales y amortizaciones extra",
                "Comparar cuotas en Cuota mensual fija, Amortización constante y Porcentaje mínimo con Ahorro por año",
                "Importación local de CSV (Buscar ingresos y facturas en CSV) con vista previa, ajuste de formato y revisión manual",
                "Prorrateo diario automático de comida con ajuste opcional para el período actual",
                "Protección contra deducciones dobles al marcar gastos pagados o actualizar el saldo",
                "Frecuencias semanales, cada 2 semanas, mensuales, de meses seleccionados, anuales y puntuales editables desde Plan o Actual",
                "Análisis del plan en 17 categorías y comida, además de listas buscables y ordenables en Plan",
                "Adelanto al viernes si el cobro cae en fin de semana, ajuste de meses cortos y vista de Próximo período",
                "Copia de seguridad y restauración manual con Archivos (también al iniciar), 6 idiomas, 10 monedas y modo oscuro/claro",
            ],
            "closing_title": "Próximamente en el App Store",
            "closing_body": "PlusMinus está diseñada para iPhone y iPad y se está preparando para su lanzamiento.",
            "testflight_btn": "Probar en TestFlight",
            "beta_note": "Beta pública limitada (hasta 100 participantes) &middot; iPhone y iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "Preguntas frecuentes",
            "privacy_btn": "Política de privacidad",
            "support_btn": "Soporte",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Selección de idioma",
            "featureList": [
                "Cálculo en tiempo real de Disponible para gastar hasta el próximo día de cobro principal con soporte de múltiples ingresos e ingresos puntuales",
                "Seguimiento opcional de deudas con planes de pagos mensuales vinculados, amortizaciones extra e intereses estimados",
                "Comparador de cuotas (Cuota mensual fija, Amortización constante, Porcentaje mínimo) con Ahorro por año",
                "Importación local de CSV bancario (Buscar ingresos y facturas en CSV) con vista previa interactiva y revisión antes de guardar",
                "Plan mensual normalizado y Análisis del plan en 17 categorías de gastos",
                "Prorrateo diario automático de comida con ajuste personalizado del período",
                "Confirmación en dos opciones para evitar deducciones dobles al pagar gastos",
                "Frecuencias de meses seleccionados, anual, semanal, cada 2 semanas y puntual",
                "Almacenamiento local con copia de seguridad y restauración manual en Archivos",
            ],
        },
        "privacy": {
            "title": "Política de privacidad de PlusMinus",
            "desc": "Lee la política de privacidad de PlusMinus: presupuesto local en tu dispositivo sin cuentas, analíticas, conexiones bancarias ni rastreo.",
            "heading": "Política de privacidad de PlusMinus",
            "last_updated": "Última actualización: 5 de diciembre de 2026",
            "sections": [
                (
                    "Datos en tu dispositivo",
                    [
                        "PlusMinus es una app de presupuestos centrada en el almacenamiento local. Tu presupuesto no se envía a quien desarrolla la app.",
                        "Los saldos, los ingresos, los gastos, las deudas registradas, el historial de pagos y los ajustes del presupuesto se almacenan en tu dispositivo. El idioma, el aspecto, las preferencias de ordenación y los recordatorios descartados se guardan como preferencias locales.",
                    ],
                ),
                (
                    "Seguimiento y recopilación de datos",
                    [
                        "PlusMinus no tiene cuentas, publicidad, análisis, conexiones bancarias ni sincronización automática en la nube. La app no recopila datos personales ni te rastrea en otras apps o sitios web.",
                    ],
                ),
                (
                    "Copias de seguridad y archivos",
                    [
                        "Al crear una copia de seguridad, se exportan tu presupuesto, tus deudas registradas y tu historial de pagos a la ubicación que elijas en Archivos. Los archivos de copia de seguridad son legibles y no están protegidos con contraseña. Si eliges iCloud Drive u otro proveedor, dicho proveedor almacena el archivo según sus propios términos y política de privacidad.",
                        "Las copias de seguridad del sistema de tu dispositivo también pueden incluir datos de la app, según tus ajustes de copia de seguridad de Apple. PlusMinus no controla esas copias de seguridad.",
                    ],
                ),
                (
                    "Eliminación de tus datos",
                    [
                        "Usa <strong>Restablecer todos los datos</strong> en <strong>Ajustes &rarr; Datos y privacidad</strong> para borrar el presupuesto y las preferencias almacenados por PlusMinus en este dispositivo. Los archivos exportados y las copias de seguridad del sistema no se eliminan; gestiónalos por separado en Archivos o en los ajustes de copias de seguridad del dispositivo.",
                    ],
                ),
                (
                    "Privacidad de los menores",
                    [
                        "PlusMinus no recopila información personal de menores ni de ningún otro usuario.",
                    ],
                ),
                (
                    "Cambios en esta política de privacidad",
                    [
                        "Esta política de privacidad puede actualizarse si cambian las funciones o las prácticas de datos de PlusMinus. Cualquier actualización se publicará en esta página.",
                    ],
                ),
            ],
            "contact_heading": "Contacto",
            "contact_intro": "Si tienes preguntas sobre esta política de privacidad, ponte en contacto con:",
            "about_link": "Acerca de PlusMinus",
            "faq_link": "Preguntas frecuentes",
            "support_link": "Soporte de PlusMinus",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Selección de idioma",
        },
    },
    "fr": {
        "home_href": "../../fr/",
        "home_label": "Lightfeet Apps",
        "index": {
            "title": "Assistance PlusMinus – Aide et contact",
            "desc": "Obtenez de l’aide pour PlusMinus, l’app de budget local sur iPhone et iPad, ou contactez l’assistance PlusMinus.",
            "heading": "Assistance PlusMinus",
            "thank_you": "Merci d’utiliser PlusMinus.",
            "faq_card_title": "Consultez d’abord la FAQ pour des réponses rapides",
            "faq_card_body": "Avant d’envoyer un e-mail, parcourez notre Foire aux questions (FAQ). Vous y trouverez des réponses claires sur Disponible à dépenser, la différence entre Actuel et Plan, l’analyse du plan, le suivi des dettes et la comparaison des mensualités, le prorata du budget alimentation, la protection contre la double déduction, l’importation CSV locale, les sauvegardes et la confidentialité.",
            "faq_card_action": "Consulter la Foire aux questions (FAQ)",
            "card_title": "Dépannage et informations utiles",
            "tips": [
                (
                    "Le montant Disponible à dépenser semble plus élevé ou plus bas que prévu :",
                    "Vérifiez que <strong>Solde</strong> correspond à votre solde actuel et passez en revue les dépenses impayées ou en retard dans <strong>Actuel</strong>. Les revenus futurs prévus avant votre prochain jour de paie principal sont inclus automatiquement, tandis que les revenus en retard ou attendus aujourd’hui comptent une fois marqués comme reçus. Touchez le bouton d’information à côté de Disponible à dépenser pour le <strong>Calcul du disponible</strong>, ou consultez <strong>Réglages &rarr; Comprendre PlusMinus &rarr; Fonctionnement des calculs</strong>."
                ),
                (
                    "Éviter les doubles déductions lorsque vous marquez une dépense payée :",
                    "Lorsque vous touchez <strong>Marquer comme payée</strong>, PlusMinus vous demande s’il faut <strong>Soustraire du solde</strong> ou laisser le solde inchangé parce que <strong>Déjà pris en compte dans le solde</strong>. Si vous mettez d’abord votre solde à jour manuellement, des raccourcis de rapprochement permettent de valider les dépenses échues sans les soustraire une seconde fois, et <strong>Annuler</strong> corrige aussitôt une erreur."
                ),
                (
                    "Rechercher des revenus et factures récurrents dans un fichier CSV bancaire :",
                    "Ouvrez <strong>Réglages &rarr; Données et confidentialité &rarr; Rechercher des revenus et des factures dans un CSV</strong> (ou choisissez <strong>Commencer par importer un CSV</strong> au démarrage) pour analyser 2&ndash;3 mois complets d’opérations exportées (jusqu’à 2 Mo) localement sur votre appareil. Vérifiez le format et l’aperçu des lignes dans <strong>Aperçu du CSV</strong> et enregistrez uniquement ce que vous souhaitez &mdash; l’historique des transactions n’est pas conservé et votre <strong>Solde</strong> est saisi séparément."
                ),
                (
                    "Suivre vos dettes sans compter deux fois les paiements :",
                    "Ajoutez facultativement vos prêts, cartes de crédit ou crédits à la consommation dans <strong>Plan &rarr; Dettes</strong> et consultez leurs soldes restants dans <strong>Actuel</strong>. Les plans de remboursement mensuels et les remboursements supplémentaires du capital associés apparaissent une seule fois parmi vos dépenses ordinaires afin que les soldes de dettes ne réduisent jamais deux fois Disponible à dépenser ; seul le capital remboursé diminue la dette lorsqu’un paiement est marqué comme effectué. Utilisez <strong>Comparer les mensualités</strong> pour estimer la durée, les intérêts, les frais et les économies annuelles sans modifier votre budget enregistré."
                ),
                (
                    "Sauvegardes et changement d’appareil :",
                    "PlusMinus conserve toutes vos données budgétaires localement sur votre appareil. Pour transférer votre budget ou garder une copie, ouvrez <strong>Réglages &rarr; Données et confidentialité &rarr; Sauvegarde et restauration</strong> (ou touchez <strong>Créer une sauvegarde</strong> dans le rappel de <strong>Plan</strong>) pour enregistrer un fichier <code>.plusminusbackup</code> via Fichiers &mdash; incluant vos dettes suivies et leur historique. Vous pouvez restaurer depuis Réglages ou directement via <strong>Restaurer à partir d’une sauvegarde</strong> sur l’écran d’accueil ; la restauration remplace toutes les données budgétaires actuelles et rétablit le solde tel qu’il était lors de la création de la sauvegarde, sans modifier la langue ni l’apparence de l’app."
                ),
            ],
            "contact_intro": "Si vous n’avez pas trouvé de réponse dans la FAQ, rencontrez un problème ou souhaitez partager votre avis, contactez :",
            "email_label": "E-mail :",
            "report_tip": "Lors du signalement d’un problème, il est utile d’indiquer le modèle de votre appareil (iPhone ou iPad), la version d’iOS et une brève description du souci.",
            "about_link": "À propos de PlusMinus",
            "faq_link": "FAQ",
            "privacy_link": "Politique de confidentialité",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Choix de la langue",
        },
        "faq": {
            "title": "PlusMinus FAQ – Foire aux questions",
            "desc": "Questions fréquentes et guides pour PlusMinus sur iPhone et iPad : Disponible à dépenser, Actuel et Plan, analyse du plan, suivi des dettes et comparaison des mensualités, budget alimentation, double déduction, mois sélectionnés, importation CSV locale, sauvegardes, confidentialité et langues.",
            "back_label": "&larr; Assistance PlusMinus",
            "site_nav_aria": "Navigation du site",
            "about_link": "À propos de PlusMinus",
            "privacy_link": "Politique de confidentialité",
            "heading": "Foire aux questions",
            "subtitle": "Aide, règles de calcul et guides pour PlusMinus.",
            "toc_title": "Sur cette page",
            "toc_tip": 'Vous ne trouvez pas ce que vous cherchez ? <a href="./">Contacter l’assistance PlusMinus &rarr;</a>',
            "back_to_top": "&uarr; Haut de page",
            "nav_aria": "Choix de la langue",
            "copyright": "PlusMinus &copy; 2026",
            "items": [
                {
                    "question": "Comment est calculé le montant Disponible à dépenser ?",
                    "intro": "<strong>Actuel</strong> répond à une question pratique : <em>De combien puis-je disposer sereinement dès maintenant jusqu’à mon prochain jour de paie principal ?</em> Le calcul part d’une formule limpide et gère automatiquement les revenus futurs prévus :",
                    "bullets": [
                        "<strong>Solde :</strong> Le solde de votre compte ou de vos espèces mis à jour manuellement à cet instant, avec un horodatage relatif de la dernière mise à jour.",
                        "<strong>Moins les dépenses impayées :</strong> Les dépenses récurrentes impayées et les dépenses ponctuelles arrivant à échéance avant votre prochain jour de paie principal, ainsi que les dépenses impayées en retard du cycle de paie immédiatement précédent.",
                        "<strong>Moins l’estimation alimentation restante :</strong> Votre budget alimentation restant estimé sur l’horizon de trésorerie actif.",
                        "<strong>Point de trésorerie le plus serré avec des revenus à venir :</strong> Les revenus futurs prévus avant votre prochain jour de paie principal sont évalués à chaque échéance et en fin de cycle pour retenir le point le plus serré, afin d’éviter de faux déficits dus aux dépenses ultérieures sans dépenser l’argent d’avance. Consultez <a href=\"#faq-5\">Quel est l’impact des revenus à venir sur Disponible à dépenser ?</a> pour le détail complet."
                    ],
                    "note": "<strong>Remarque :</strong> Les montants sont arrondis au centime le plus proche pour que les lignes affichées correspondent au total, tandis que l’estimation alimentation automatique est arrondie à l’unité monétaire supérieure. Toutes les règles figurent sous <strong>Réglages &rarr; Comprendre PlusMinus &rarr; Fonctionnement des calculs</strong>."
                },
                {
                    "question": "Quelle est la différence entre Actuel et Plan ?",
                    "intro": "PlusMinus sépare clairement votre marge de manœuvre immédiate de votre référence mensuelle régulière dans deux onglets distincts :",
                    "bullets": [
                        "<strong>Actuel :</strong> Couvre la période de maintenant jusqu’à votre prochain jour de paie principal. Cet onglet part de votre vrai <strong>Solde</strong>, examine les dépenses impayées, l’alimentation restante et les éventuels revenus futurs prévus au point de trésorerie le plus serré pour afficher votre <strong>Disponible à dépenser</strong> avec les listes dépliables <strong>Revenus à venir</strong>, <strong>Dépenses impayées</strong> et l’aperçu facultatif <strong>Dettes</strong>. Vous pouvez aussi toucher n’importe quel revenu ou dépense dans Actuel pour le modifier directement.",
                        "<strong>Plan :</strong> Affiche votre reste mensuel normalisé (<strong>Reste par mois</strong> : revenus mensuels normalisés moins dépenses mensuelles normalisées moins votre budget alimentation mensuel), totalement indépendant du solde du jour ou de la durée du cycle de paie. Il donne accès à l’<strong>Analyse du plan</strong> (avec sa répartition <strong>Où vont vos revenus</strong> par catégorie et alimentation), aux sections dépliables <strong>Revenus récurrents</strong> et <strong>Dettes</strong>, aux <strong>Dépenses récurrentes</strong> avec recherche et aux <strong>Opérations ponctuelles</strong> avec recherche et tri."
                    ],
                    "note": "<strong>Pourquoi deux vues ?</strong> Une dépense d’assurance annuelle ou un mois de février plus court influe directement sur le cash disponible aujourd’hui dans <strong>Actuel</strong>, tandis que <strong>Plan</strong> vérifie si vos revenus habituels couvrent vos dépenses régulières dans la durée."
                },
                {
                    "question": "Comment fonctionne le budget alimentation et puis-je le modifier pour ce cycle ?",
                    "intro": "Plutôt que de saisir chaque ticket de caisse, PlusMinus modélise l’alimentation comme une estimation mensuelle unique qui décroît automatiquement à mesure que la paie approche :",
                    "bullets": [
                        "<strong>Prorata quotidien automatique :</strong> PlusMinus calcule <code>Budget alimentation mensuel &times; (jours restants jusqu’au prochain jour de paie &divide; nombre total de jours du cycle de paie en cours)</code>, arrondi à l’unité monétaire supérieure. Aujourd’hui est inclus et le jour de paie est exclu.",
                        "<strong>Estimation personnalisée pour cette période :</strong> Dans <strong>Actuel</strong>, touchez <strong>Estimation alimentation</strong> pour fixer un montant fixe pour le cycle en cours (y compris zéro) si vous avez déjà fait le plein de courses ou si vous voyagez. Votre budget mensuel dans <strong>Plan</strong> ne change pas.",
                        "<strong>Rétablir le calcul automatique :</strong> Ouvrez la fiche <strong>Estimation alimentation</strong> et touchez <strong>Rétablir le calcul automatique</strong> à tout moment, ou laissez une nouvelle réserve démarrer automatiquement à la prochaine paie principale."
                    ],
                    "note": "<strong>Remarque :</strong> Les dates de revenus secondaires ne réinitialisent jamais votre budget alimentation — seul votre <strong>Jour de paie principal</strong> délimite le cycle et réinitialise l’estimation."
                },
                {
                    "question": "Comment PlusMinus évite-t-il de déduire deux fois la même dépense ?",
                    "intro": "Comme vous mettez à jour votre solde manuellement sans connexion bancaire, PlusMinus intègre plusieurs garde-fous contre les doubles déductions :",
                    "bullets": [
                        "<strong>Confirmation à deux choix sur Marquer comme payée :</strong> Lorsque vous marquez une dépense comme payée, PlusMinus demande s’il faut <strong>Soustraire [montant] du solde</strong> ou garder le solde tel quel parce que <strong>Déjà pris en compte dans le solde</strong> (avec mise en avant intelligente si vous avez mis à jour votre solde dans les 5 dernières minutes).",
                        "<strong>Raccourcis de rapprochement rapide :</strong> Après une mise à jour manuelle du solde, des pastilles rapides permettent de valider les dépenses récemment échues sans les soustraire de nouveau de votre solde.",
                        "<strong>Annulation sûre :</strong> En cas d’erreur, touchez aussitôt <strong>Annuler</strong> pour rétablir proprement la dépense et tout ajustement automatique du solde."
                    ]
                },
                {
                    "question": "Quel est l’impact des revenus à venir sur Disponible à dépenser ?",
                    "intro": "PlusMinus gère un salaire principal unique, plusieurs revenus récurrents à des dates différentes ainsi que des revenus ponctuels prévus :",
                    "bullets": [
                        "<strong>Revenus futurs prévus (goulot de trésorerie automatique) :</strong> Les revenus récurrents et ponctuels actifs prévus strictement après aujourd’hui (et après le jour de paie nominal du cycle en cours en cas d’avance au vendredi) et avant le prochain jour de paie principal sont pris en compte automatiquement via le point de contrôle le plus serré &mdash; évitant de faux déficits dus aux dépenses ultérieures sans jamais dépenser d’argent à l’avance.",
                        "<strong>Libellés clairs et détail exact :</strong> Lorsque des revenus à venir relèvent le disponible par rapport à la seule trésorerie en main, le titre passe à <code>DISPONIBLE &middot; REVENUS À VENIR PRIS EN COMPTE</code> (avec la mention <code>Estimation de la période complète jusqu’au &hellip;</code> dessous si le point contraignant arrive plus tôt). Touchez le bouton d’information pour ouvrir le <strong>Calcul du disponible</strong> et consulter <strong>Revenus ajoutés à ce calcul</strong>, <strong>Réservé aux dépenses avant le [date]</strong> et la liste chronologique <strong>Ensuite, avant le jour de paie</strong>.",
                        "<strong>Revenus en retard et prévus aujourd’hui :</strong> Les revenus en retard ou attendus aujourd’hui (récurrents comme ponctuels) ne sont jamais anticipés &mdash; ils figurent en rappel et comptent uniquement une fois marqués comme <strong>Reçu</strong> (ou intégrés dans votre <strong>Solde</strong>). Un revenu annulé peut être marqué comme <strong>Revenu annulé</strong> sans modifier votre solde.",
                        "<strong>Aucun double comptage à la réception :</strong> Lorsque vous marquez un revenu à venir inclus comme <strong>Reçu</strong> et l’ajoutez au <strong>solde</strong>, il rejoint votre solde sans être compté deux fois."
                    ]
                },
                {
                    "question": "Comment fonctionnent Mois sélectionnés, Annuel, Hebdomadaire, Toutes les 2 semaines et Ponctuel ?",
                    "intro": "PlusMinus gère séparément les fréquences régulières, les échéances espacées et les éléments ponctuels dans <strong>Plan</strong> et <strong>Actuel</strong> :",
                    "bullets": [
                        "<strong>Normalisation dans Plan :</strong> Les éléments hebdomadaires sont normalisés via <code>&times; 52 &divide; 12</code>, toutes les 2 semaines via <code>&times; 26 &divide; 12</code>, <strong>Mois sélectionnés</strong> (comme janvier &amp; octobre ou trimestriels) via <code>&times; mois sélectionnés &divide; 12</code>, et les éléments annuels via <code>&divide; 12</code>.",
                        "<strong>Déduction intégrale dans Actuel :</strong> Les dépenses annuelles et des mois sélectionnés sont déduites en entier durant le cycle où elles arrivent à échéance. Pour les dépenses récurrentes, il est aussi possible de choisir <strong>Aucun jour précis</strong>.",
                        "<strong>Éléments ponctuels et édition directe :</strong> Les revenus et dépenses de type <strong>Ponctuel</strong> (par exemple un remboursement fiscal ou une réparation auto) ont une date précise et restent exclus de la base mensuelle de <strong>Plan</strong> ; dans <strong>Plan</strong>, ils figurent dans <strong>Opérations ponctuelles</strong> avec recherche et filtres <strong>En attente</strong>, <strong>Traitées</strong> et <strong>Toutes</strong>. Dans <strong>Actuel</strong>, les dépenses ponctuelles sont déduites intégralement à échéance, les revenus ponctuels futurs avant le prochain jour de paie participent au contrôle de trésorerie de <strong>Disponible à dépenser</strong> sans être dépensés d’avance, et toucher une ligne récurrente ou ponctuelle permet de la modifier directement."
                    ]
                },
                {
                    "question": "Comment fonctionnent les catégories et l’Analyse du plan ?",
                    "intro": "Les catégories vous montrent dans <strong>Plan</strong> comment se répartissent vos revenus mensuels :",
                    "bullets": [
                        "<strong>17 catégories facultatives :</strong> Les dépenses peuvent être classées parmi 17 catégories facultatives telles que Logement, Eau et énergie, Abonnements, Assurance, Prêts, Cartes de crédit et crédit à la consommation et Transport. Les totaux par catégorie reflètent les mensualités planifiées, et non les soldes de dettes restants.",
                        "<strong>Analyse du plan :</strong> Touchez <strong>Analyse du plan</strong> sous le résumé mensuel dans <strong>Plan</strong> pour ouvrir <strong>Où vont vos revenus</strong>, qui compare les dépenses récurrentes actives par catégorie (plus Sans catégorie et Budget alimentation) par montant mensuel et part des revenus."
                    ]
                },
                {
                    "question": "Comment fonctionne le suivi des dettes ?",
                    "intro": "Le suivi facultatif des dettes permet de suivre vos prêts, cartes de crédit et crédits à la consommation dans votre budget sans double comptage :",
                    "bullets": [
                        "<strong>Suivi facultatif dans Plan et Actuel :</strong> Ajoutez une dette sous <strong>Plan &rarr; Dettes</strong> dans <strong>Prêts</strong> ou <strong>Cartes de crédit et crédit à la consommation</strong> avec son capital restant, son taux d’intérêt nominal annuel, des frais fixes mensuels facultatifs et un pourcentage minimal de remboursement du capital facultatif. Dès qu’une dette est suivie, <strong>Actuel</strong> affiche aussi un aperçu dépliable <strong>Dettes</strong> (groupé par catégorie) sous <strong>Estimation alimentation</strong> sans déduction supplémentaire sur Disponible à dépenser.",
                        "<strong>Paiements associés sans double comptage :</strong> Depuis la fiche d’une dette, associez au plus un plan de remboursement mensuel (<strong>Ajouter un plan de remboursement</strong>) et autant de remboursements supplémentaires ponctuels que souhaité (<strong>Ajouter un remboursement supplémentaire du capital</strong>). Le paiement complet compte une seule fois comme une dépense budgétaire ordinaire, tandis que seul le capital remboursé réduit la dette ; un remboursement supplémentaire est composé à 100 % de capital, sans intérêts ni frais. Vous pouvez aussi toucher les paiements associés dans <strong>Actuel</strong> pour les modifier ou les suspendre (et supprimer un remboursement supplémentaire).",
                        "<strong>Marquer payée, modifier et Annuler :</strong> Lorsqu’une mensualité associée est marquée payée, PlusMinus applique par défaut le capital prévu et permet d’ajuster le total ou le capital dans <strong>Vous avez payé un autre montant&nbsp;?</strong>. <strong>Annuler</strong> rétablit le capital de la dette quel que soit le choix appliqué au solde. Modifier le capital, le taux, les frais ou le pourcentage minimal demande s’il faut <strong>Mettre à jour la mensualité</strong> ou <strong>Conserver la mensualité actuelle</strong> du plan mensuel ; supprimer une dette permet de choisir de conserver ou de supprimer les dépenses associées.",
                        "<strong>Estimations d’intérêts transparentes :</strong> Chaque dette affiche des <strong>Intérêts estimés</strong> mensuels et annuels au solde et au taux actuels. Les intérêts ne s’accumulent jamais automatiquement et les corrections manuelles du capital ne modifient jamais votre <strong>Solde</strong>."
                    ]
                },
                {
                    "question": "Comment fonctionne Comparer les mensualités pour estimer le remboursement ?",
                    "intro": "Dans toute dette suivie, <strong>Comparer les mensualités</strong> vous permet de simuler l’impact de différents versements sur la durée et le coût total :",
                    "bullets": [
                        "<strong>Trois modes de remboursement :</strong> Basculez entre <strong>Mensualité fixe</strong>, <strong>Amortissement constant</strong> et <strong>Pourcentage minimal</strong>. Changer de mode s’applique uniquement à la simulation et ne modifie jamais votre plan de remboursement enregistré.",
                        "<strong>Durée et détail des coûts :</strong> Comparez votre plan actuel à un versement hypothétique pour voir le nombre de mensualités, la date estimée de remboursement complet, le total payé, les intérêts totaux, les intérêts des 12 premiers mois, les frais totaux, le cumul intérêts et frais ainsi que les économies ou coûts supplémentaires (y compris les remboursements supplémentaires futurs actifs et impayés). Retrouvez toutes les valeurs dans <strong>Détail des coûts</strong> et <strong>Hypothèses de calcul</strong>.",
                        "<strong>Économies par année :</strong> Lorsque les deux estimations aboutissent, touchez la ligne d’économies de la première année pour ouvrir <strong>Économies par année</strong> avec barres annuelles sélectionnables, économies cumulées et détail exact par année.",
                        "<strong>Simulation sans risque :</strong> Les comparaisons sont en lecture seule et ne modifient jamais votre plan enregistré, votre dette ni votre budget."
                    ]
                },
                {
                    "question": "Comment fonctionnent le Jour de paie principal et le décalage du week-end ?",
                    "intro": "Votre <strong>Jour de paie principal</strong> dans <strong>Réglages &rarr; Cycle budgétaire</strong> rythme vos cycles de paie et la réinitialisation de l’estimation alimentation :",
                    "bullets": [
                        "<strong>Jours 1&ndash;31 avec adaptation aux mois courts :</strong> Choisissez votre jour de paie principal entre 1 et 31. Lors des mois plus courts (comme février ou les mois de 30 jours), PlusMinus cale automatiquement la date sur le dernier jour du mois.",
                        "<strong>Décalage au vendredi en cas de week-end :</strong> Activez <strong>Avancer au vendredi si la paie tombe un week-end</strong> si votre employeur vous verse le salaire le vendredi précédent lorsque le jour de paie tombe un samedi ou un dimanche.",
                        "<strong>Aperçu du cycle :</strong> Dans le sélecteur de <strong>Jour de paie principal</strong>, vous pouvez prévisualiser les prochaines dates de paie effectives avant d’enregistrer."
                    ]
                },
                {
                    "question": "Que sont À venir pour la prochaine période, le paiement anticipé et Marquer les factures anciennes comme ignorées ?",
                    "intro": "PlusMinus vous aide à anticiper les cycles suivants tout en gardant les anciens cycles bien ordonnés :",
                    "bullets": [
                        "<strong>À venir pour la prochaine période et paiement anticipé :</strong> Dépliez <strong>À venir pour la prochaine période</strong> dans <strong>Actuel</strong> pour voir les dépenses échues après votre prochain jour de paie principal. Si vous avez déjà payé l’une d’elles à l’avance, marquez-la payée ici avec la même vérification du solde.",
                        "<strong>Anciennes dépenses non réglées (Marquer les factures anciennes comme ignorées) :</strong> Les dépenses impayées antérieures au cycle précédent (jusqu’à 24 mois en arrière) ne sont pas déduites de votre <strong>Disponible à dépenser</strong> actuel et apparaissent dans un bandeau dédié avec l’action <strong>Marquer les factures anciennes comme ignorées</strong> (sans modifier votre solde)."
                    ]
                },
                {
                    "question": "Comment fonctionne la recherche de revenus et de factures depuis un CSV bancaire ?",
                    "intro": "PlusMinus peut analyser localement sur votre appareil un fichier CSV d’opérations exporté depuis votre banque afin de vous aider à configurer vos revenus et factures mensuels récurrents sans connexion bancaire :",
                    "bullets": [
                        "<strong>Où y accéder :</strong> Choisissez <strong>Commencer par importer un CSV</strong> dès l’accueil, ou ouvrez <strong>Rechercher des revenus et des factures dans un CSV</strong> à l’étape 2 de la configuration ou sous <strong>Réglages &rarr; Données et confidentialité</strong>.",
                        "<strong>Toute banque, jusqu’à 2 Mo :</strong> Exportez 2&ndash;3 mois complets de mouvements bancaires au format CSV (aucune sélection de banque ni connexion requise) et confirmez que les montants correspondent à la devise de votre budget (aucune conversion de devise n’est effectuée).",
                        "<strong>Aperçu du CSV et validation stricte :</strong> Avant l’analyse, <strong>Aperçu du CSV</strong> affiche jusqu’à 10 opérations détectées ainsi que les totaux du fichier (opérations, réservations en attente, montants nuls et erreurs). Vous pouvez ajuster l’encodage (UTF-8, Windows-1252, UTF-16 LE/BE), le séparateur (point-virgule, virgule, tabulation, barre verticale), la ligne d’en-tête et la première ligne de données, le mappage des colonnes (montant signé ou débit/crédit séparés, nom de secours, devise facultative), l’ordre de date et les séparateurs décimal et de milliers. Aucune ligne invalide n’est ignorée silencieusement.",
                        "<strong>Vérifier avant d’enregistrer :</strong> PlusMinus propose des schémas mensuels réguliers accompagnés des transactions correspondantes à titre temporaire. Chaque suggestion ouvre l’éditeur habituel pour ajuster les détails avant enregistrement ; les doublons sont bloqués, les éléments enregistrés commencent à leur prochaine échéance future, votre <strong>Solde</strong> est toujours saisi séparément et toutes les données CSV brutes sont supprimées dès que vous quittez l’écran."
                    ]
                },
                {
                    "question": "PlusMinus se connecte-t-elle à ma banque, collecte-t-elle des statistiques ou synchronise-t-elle dans le cloud ?",
                    "intro": "Non. PlusMinus est une app locale et sans suivi :",
                    "bullets": [
                        "<strong>Stocké sur votre appareil :</strong> Soldes, revenus, dépenses, dettes suivies, historique des paiements et réglages restent localement sur votre iPhone ou iPad. Même avec <strong>Rechercher des revenus et des factures dans un CSV</strong>, l’analyse reste uniquement sur l’appareil et aucun historique de transactions n’est enregistré.",
                        "<strong>Aucun compte ni connexion bancaire :</strong> PlusMinus ne demande aucun compte et n’exige jamais vos identifiants bancaires ni un accès Open Banking.",
                        "<strong>Zéro pistage ni publicité :</strong> L’app n’intègre aucun SDK analytique, aucun identifiant publicitaire et aucune synchronisation cloud automatique en arrière-plan."
                    ]
                },
                {
                    "question": "Comment fonctionnent Sauvegarde et restauration ainsi que Réinitialiser toutes les données ?",
                    "intro": "Vous pouvez sauvegarder, restaurer ou effacer vos données budgétaires locales depuis Réglages, depuis le rappel dans Plan ou restaurer directement depuis l’écran d’accueil :",
                    "bullets": [
                        "<strong>Créer une sauvegarde et rappel :</strong> Ouvrez <strong>Réglages &rarr; Données et confidentialité &rarr; Sauvegarde et restauration</strong> et touchez <strong>Créer une sauvegarde</strong> pour exporter une archive JSON lisible (<code>.plusminusbackup</code>, non protégée par mot de passe) contenant votre budget, vos dettes suivies et leur historique vers iCloud Drive, le stockage local ou n’importe quel dossier de Fichiers. Dès que vous avez au moins un revenu et une dépense récurrents actifs, <strong>Plan</strong> affiche également un rappel discret jusqu’à ce que vous créiez ou restauriez une sauvegarde ou touchiez <strong>Ignorer le rappel</strong>.",
                        "<strong>Restaurer à partir d’une sauvegarde :</strong> Touchez <strong>Restaurer à partir d’une sauvegarde</strong> dans Réglages ou directement sur l’écran d’accueil de la configuration initiale et sélectionnez un fichier <code>.plusminusbackup</code> valide (jusqu’à 50 Mo). La restauration remplace toutes les données budgétaires actuelles (dettes comprises) et rétablit le solde tel qu’il était lors de la sauvegarde, tout en conservant la langue et l’apparence actuelles de l’app.",
                        "<strong>Réinitialiser toutes les données :</strong> Sous <strong>Réglages &rarr; Données et confidentialité</strong>, <strong>Réinitialiser toutes les données</strong> efface après double confirmation toutes les données budgétaires (dettes comprises) et préférences locales sur cet appareil (y compris les rappels ignorés et le tri des listes) et revient à la configuration initiale avec l’apparence Sombre et la langue Par défaut du système. Les sauvegardes exportées et les sauvegardes système iOS ne sont pas supprimées."
                    ]
                },
                {
                    "question": "Quels sont les langues, devises, thèmes et appareils pris en charge ?",
                    "intro": "PlusMinus s’adapte à votre langue, à votre devise et à votre thème préférés :",
                    "bullets": [
                        "<strong>Langues :</strong> Modifiable directement dans <strong>Réglages &rarr; Langue</strong> entre <strong>Par défaut du système</strong>, <strong>English</strong>, <strong>Suomi</strong>, <strong>Svenska</strong>, <strong>Deutsch</strong>, <strong>Espa&ntilde;ol</strong> et <strong>Fran&ccedil;ais</strong> sans redémarrer l’app.",
                        "<strong>Devises :</strong> Prend en charge <strong>EUR, USD, GBP, SEK, NOK, DKK, CHF, CAD, AUD</strong> et <strong>JPY</strong> dans <strong>Réglages &rarr; Devise</strong>.",
                        "<strong>Apparence :</strong> <strong>Sombre</strong> par défaut, avec les options <strong>Par défaut du système</strong>, <strong>Sombre</strong> et <strong>Clair</strong> dans <strong>Réglages &rarr; Apparence</strong>.",
                        "<strong>Appareils compatibles :</strong> Conçue pour iPhone et iPad sous <strong>iOS 26 ou ultérieur</strong>."
                    ]
                },
            ],
        },
        "marketing": {
            "title": "PlusMinus – Budget mensuel et Disponible à dépenser sur iPhone et iPad",
            "desc": "Voyez en un coup d’œil ce que vous pouvez dépenser maintenant sans noter chaque achat. Budget local avec suivi facultatif des dettes et comparaison des mensualités, import CSV bancaire, analyse du plan, prorata alimentaire et sans connexion bancaire.",
            "canonical": f"{BASE_URL}/plusminus/fr/marketing.html",
            "hero_title": "PlusMinus",
            "tagline": "Voyez ce que vous pouvez dépenser sereinement maintenant.",
            "subtitle": "Configurez une fois vos revenus récurrents, dépenses, jour de paie et budget alimentation mensuel &mdash; manuellement ou depuis un fichier CSV bancaire. Consultez votre solde pour voir ce qui est disponible sans noter chaque café.",
            "section1_title": "Comment fonctionne PlusMinus",
            "features": [
                ("Disponible en temps réel", "Solde, dépenses impayées, estimation alimentation restante et revenus à venir prévus évalués au point de trésorerie le plus serré, détaillés étape par étape."),
                ("Plan mensuel régulier", "Vue mensuelle distincte qui lisse dépenses hebdomadaires, bimensuelles, annuelles et de mois sélectionnés &mdash; avec analyse du plan, recherche et tri &mdash; sans que le solde du jour brouille la vision."),
                ("Suivi des dettes", "Suivez prêts, cartes de crédit et crédits à la consommation avec mensualités associées, remboursements supplémentaires, intérêts estimés et aperçu dans Actuel sans double comptage."),
                ("Comparer les mensualités", "Testez Mensualité fixe, Amortissement constant et Pourcentage minimal avec Économies par année &mdash; sans modifier votre budget enregistré."),
                ("Import CSV bancaire", "Analysez 2&ndash;3 mois d’opérations depuis le CSV de n’importe quelle banque localement sur votre appareil avec aperçu en direct et validation avant enregistrement."),
                ("Privée et locale avant tout", "Tout reste sur votre appareil. Aucun compte, aucun identifiant bancaire, aucune analyse et aucun suivi."),
            ],
            "section2_title": "Fonctionnalités principales",
            "list_items": [
                "Calcul du disponible étape par étape avec dates exactes, réserves, revenus à venir et événements restants",
                "Suivi facultatif des dettes (prêts, cartes et crédits à la consommation) avec mensualités et remboursements supplémentaires",
                "Comparer les mensualités selon Mensualité fixe, Amortissement constant et Pourcentage minimal avec Économies par année",
                "Import CSV local (Rechercher des revenus et des factures dans un CSV) avec aperçu, réglages de format et validation manuelle",
                "Prorata quotidien automatique du budget alimentation avec personnalisation facultative pour le cycle",
                "Protection contre les doubles déductions au paiement des dépenses et à la mise à jour du solde",
                "Fréquences hebdomadaire, toutes les 2 semaines, mensuelle, mois sélectionnés, annuelle et ponctuelle modifiables dans Plan ou Actuel",
                "Analyse du plan sur 17 catégories et l’alimentation, plus des listes avec recherche et tri dans Plan",
                "Avance au vendredi en cas de week-end, adaptation aux mois courts et aperçu À venir pour la prochaine période",
                "Sauvegarde et restauration manuelles via Fichiers (y compris au démarrage), 6 langues, 10 devises et mode sombre/clair",
            ],
            "closing_title": "Bientôt sur l'App Store",
            "closing_body": "PlusMinus est conçue pour iPhone et iPad et est en cours de préparation pour sa sortie.",
            "testflight_btn": "Essayer sur TestFlight",
            "beta_note": "Bêta publique limitée (jusqu’à 100 testeurs) &middot; iPhone et iPad (iOS/iPadOS 26&ndash;27)",
            "faq_btn": "FAQ",
            "privacy_btn": "Politique de confidentialité",
            "support_btn": "Assistance",
            "copyright": "&copy; 2026 PlusMinus",
            "nav_aria": "Choix de la langue",
            "featureList": [
                "Calcul en temps réel du Disponible à dépenser jusqu’au prochain jour de paie principal avec gestion des revenus récurrents et ponctuels",
                "Suivi facultatif des dettes avec plans de remboursement mensuels associés, remboursements supplémentaires du capital et intérêts estimés",
                "Simulateur Comparer les mensualités (Mensualité fixe, Amortissement constant, Pourcentage minimal) avec Économies par année",
                "Import CSV bancaire local (Rechercher des revenus et des factures dans un CSV) avec aperçu interactif et validation manuelle",
                "Budget mensuel prévisionnel normalisé et Analyse du plan sur 17 catégories de dépenses",
                "Prorata quotidien automatique du budget alimentation avec surcharge manuelle par cycle",
                "Confirmation à deux choix anti-double déduction lors du paiement des dépenses",
                "Fréquences mois sélectionnés, annuelle, hebdomadaire, toutes les 2 semaines et ponctuelle",
                "Stockage local avec sauvegarde et restauration manuelles via Fichiers",
            ],
        },
        "privacy": {
            "title": "Politique de confidentialité de PlusMinus",
            "desc": "Consultez la politique de confidentialité de PlusMinus : budget local sur votre appareil sans compte, statistique, connexion bancaire ni suivi.",
            "heading": "Politique de confidentialité de PlusMinus",
            "last_updated": "Dernière mise à jour : 5 décembre 2026",
            "sections": [
                (
                    "Données sur votre appareil",
                    [
                        "PlusMinus est une app de gestion budgétaire locale avant tout. Votre budget n’est pas envoyé au développeur.",
                        "Les soldes, les revenus, les dépenses, les dettes suivies, l’historique des paiements et les réglages du budget sont stockés sur votre appareil. La langue, l’apparence, les préférences de tri des listes et les rappels ignorés sont enregistrés comme préférences locales.",
                    ],
                ),
                (
                    "Suivi et collecte de données",
                    [
                        "PlusMinus ne comporte ni compte, ni publicité, ni outil d’analyse, ni connexion bancaire, ni synchronisation cloud automatique. L’app ne collecte pas de données personnelles et ne vous suit pas sur d’autres apps ou sites web.",
                    ],
                ),
                (
                    "Sauvegardes et Fichiers",
                    [
                        "La création d’une sauvegarde exporte votre budget, vos dettes suivies et votre historique des paiements vers l’emplacement de votre choix dans Fichiers. Les fichiers de sauvegarde sont lisibles et non protégés par mot de passe. Si vous choisissez iCloud Drive ou un autre fournisseur, celui-ci stocke le fichier selon ses propres conditions et sa politique de confidentialité.",
                        "Les sauvegardes système de votre appareil peuvent également inclure des données de l’app, selon vos réglages de sauvegarde Apple. PlusMinus ne contrôle pas ces sauvegardes.",
                    ],
                ),
                (
                    "Suppression de vos données",
                    [
                        "Utilisez <strong>Réinitialiser toutes les données</strong> dans <strong>Réglages &rarr; Données et confidentialité</strong> pour effacer le budget et les préférences stockés par PlusMinus sur cet appareil. Les fichiers exportés et les sauvegardes système ne sont pas supprimés ; gérez-les séparément dans Fichiers ou dans les réglages de sauvegarde de votre appareil.",
                    ],
                ),
                (
                    "Confidentialité des enfants",
                    [
                        "PlusMinus ne collecte aucune information personnelle auprès des enfants ni d’aucun autre utilisateur.",
                    ],
                ),
                (
                    "Modifications de cette politique de confidentialité",
                    [
                        "Cette politique de confidentialité peut être mise à jour si les fonctionnalités ou les pratiques de PlusMinus évoluent. Toute mise à jour sera publiée sur cette page.",
                    ],
                ),
            ],
            "contact_heading": "Contact",
            "contact_intro": "Pour toute question concernant cette politique de confidentialité, veuillez contacter :",
            "about_link": "À propos de PlusMinus",
            "faq_link": "FAQ",
            "support_link": "Assistance PlusMinus",
            "copyright": "PlusMinus &copy; 2026",
            "nav_aria": "Choix de la langue",
        },
    },
}


def build_root_index(lang_code: str) -> str:
    d = ROOT_DATA[lang_code]
    lang_links = lang_nav_links("", lang_code)
    root_prefix = "" if lang_code == "en" else "../"

    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "Lightfeet Apps",
            "url": d["canonical"],
            "inLanguage": lang_code,
            "description": d["desc"],
            "publisher": {
                "@type": "Organization",
                "name": "Lightfeet Apps",
                "url": f"{BASE_URL}/",
                "email": CONTACT_EMAIL,
            },
        },
        ensure_ascii=False,
        indent=8,
    )

    cards_html = []
    for app in d["apps"]:
        secondary = "\n                    &middot;\n                    ".join(
            f'<a href="{href}">{label}</a>' for href, label in app["links"]
        )
        highlights_li = "\n                    ".join(
            f"<li>{item}</li>" for item in app["highlights"]
        )
        highlights_block = f"""
                <ul class="app-highlights">
                    {highlights_li}
                </ul>"""
        preview_block = ""
        if app.get("previews"):
            preview_imgs = "\n                    ".join(
                f'<img src="{src}" alt="" width="590" height="1280" fetchpriority="high">'
                for src in app["previews"]
            )
            preview_block = f"""
                <a class="app-preview" href="{app["primary_href"]}" aria-label="{html.escape(app["preview_aria"])}">
                    {preview_imgs}
                </a>"""
        cards_html.append(
            f"""            <article class="app-card">
                <div class="app-header">
                    <img class="app-icon" src="{app["icon_src"]}" alt="" width="48" height="48">
                    <h2>{app["name"]}</h2>
                </div>
                <p>{app["summary"]}</p>{highlights_block}{preview_block}
                <div class="app-actions">
                    <a class="button" href="{app["primary_href"]}">{app["primary_label"]}</a>
                    <a class="button secondary" href="{app["testflight_href"]}" target="_blank" rel="noopener noreferrer">{app["testflight_label"]}</a>
                </div>
                <p class="beta-note">{app["beta_note"]}</p>
                <p class="app-links">
                    {secondary}
                </p>
            </article>"""
        )
    cards_block = "\n\n".join(cards_html)

    pillars_html = "\n".join(
        f"""                <div class="pillar">
                    <h3>{title}</h3>
                    <p>{body}</p>
                </div>"""
        for title, body in d["pillars"]
    )

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <title>{d["title"]}</title>
    <meta name="description" content="{html.escape(d["desc"])}">
    <meta name="robots" content="index, follow">
    <link rel="icon" href="{root_prefix}favicon.svg" type="image/svg+xml">
    <link rel="canonical" href="{d["canonical"]}">
{hreflang_links("")}
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Lightfeet Apps">
    <meta property="og:title" content="{html.escape(d["title"])}">
    <meta property="og:description" content="{html.escape(d["desc"])}">
    <meta property="og:url" content="{d["canonical"]}">
    <meta property="og:locale" content="{lang_code}">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{html.escape(d["title"])}">
    <meta name="twitter:description" content="{html.escape(d["desc"])}">
    <script type="application/ld+json">
{ld_json}
    </script>
    <style>
{THEME_VARS_CSS}

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            min-height: 100vh;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background-color: var(--bg-color);
            background-image: var(--bg-image);
            background-attachment: fixed;
            color: var(--text);
            line-height: 1.6;
        }}

        .container {{
            position: relative;
            z-index: 1;
            max-width: 860px;
            margin: 0 auto;
            padding: 80px 24px 60px;
        }}

        .hero {{
            text-align: center;
            padding: 20px 0 44px;
        }}

        h1 {{
            font-size: 48px;
            margin: 0 0 12px;
            letter-spacing: -1.2px;
        }}

        .tagline {{
            font-size: 21px;
            color: var(--text-secondary);
            max-width: 620px;
            margin: 0 auto 12px;
            line-height: 1.45;
        }}

        .hero-sub {{
            font-size: 16px;
            color: var(--text-muted);
            max-width: 640px;
            margin: 0 auto;
            line-height: 1.55;
        }}

        .apps-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            align-items: stretch;
        }}

        .app-card {{
            background: var(--surface);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 22px;
            padding: 32px;
            box-shadow: var(--card-shadow);
            display: flex;
            flex-direction: column;
        }}

        .app-header {{
            display: flex;
            align-items: center;
            gap: 14px;
            margin-bottom: 12px;
        }}

        .app-icon {{
            width: 48px;
            height: 48px;
            border-radius: 12px;
            border: 1px solid var(--icon-border);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
            flex-shrink: 0;
            display: block;
        }}

        .app-header h2 {{
            margin: 0;
            font-size: 28px;
            color: var(--text);
        }}

        .app-card > p {{
            margin: 0 0 14px;
            font-size: 16px;
            color: var(--text-secondary);
        }}

        .app-highlights {{
            margin: 0 0 20px;
            padding-left: 18px;
            font-size: 14.5px;
            line-height: 1.5;
            color: var(--text-muted);
            flex-grow: 1;
        }}

        .app-highlights li + li {{
            margin-top: 6px;
        }}

        .app-preview {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin: 0 0 20px;
            padding: 12px;
            border-radius: 16px;
            background: #0c0d14;
            text-decoration: none;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}

        .app-preview:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.16);
        }}

        .app-preview:focus-visible {{
            outline: 2px solid var(--link);
            outline-offset: 2px;
        }}

        .app-preview img {{
            display: block;
            width: 100%;
            height: auto;
            border-radius: 10px;
        }}

        .app-actions {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-bottom: 12px;
        }}

        .button {{
            display: inline-block;
            padding: 12px 18px;
            border-radius: 12px;
            text-decoration: none;
            background: var(--accent);
            color: #ffffff;
            font-weight: 600;
            font-size: 15px;
        }}

        .button:hover {{
            background: var(--accent-hover);
        }}

        .button.secondary {{
            background: var(--btn-sec-bg);
            color: var(--btn-sec-text);
        }}

        .button.secondary:hover {{
            background: var(--btn-sec-hover);
        }}

        .app-card .beta-note {{
            margin: 0 0 14px;
            font-size: 13px;
            line-height: 1.45;
            color: var(--text-muted);
            flex-grow: 0;
        }}

        .app-links {{
            margin: 0;
            font-size: 14px;
            color: var(--text-muted);
        }}

        .app-links a {{
            color: var(--link);
            text-decoration: none;
        }}

        .app-links a:hover {{
            text-decoration: underline;
        }}

        .about-section {{
            margin-top: 24px;
            background: var(--surface);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 22px;
            padding: 32px;
            box-shadow: var(--card-shadow);
        }}

        .about-section h2 {{
            margin: 0 0 10px;
            font-size: 24px;
            color: var(--text);
        }}

        .about-intro {{
            margin: 0 0 22px;
            font-size: 16px;
            color: var(--text-secondary);
        }}

        .pillars-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
        }}

        .pillar {{
            padding: 18px;
            border-radius: 16px;
            background: var(--surface-subtle);
        }}

        .pillar h3 {{
            margin: 0 0 8px;
            font-size: 16px;
            color: var(--text);
        }}

        .pillar p {{
            margin: 0;
            font-size: 14.5px;
            line-height: 1.5;
            color: var(--text-secondary);
        }}

        footer {{
            text-align: center;
            margin-top: 56px;
            font-size: 14px;
            color: var(--text-muted);
        }}

        .contact-line {{
            margin: 0 0 18px;
        }}

        .contact-line a {{
            color: var(--link);
        }}

        .lang-nav {{
            margin-bottom: 12px;
            font-size: 13px;
        }}

        .lang-nav a {{
            color: var(--text-muted);
            text-decoration: none;
            padding: 2px 4px;
        }}

        .lang-nav a:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        .lang-nav a.active {{
            font-weight: 600;
            color: var(--text);
        }}

        .copyright {{
            margin: 0;
            color: var(--text-subtle);
            font-size: 13px;
        }}

        @media (prefers-reduced-motion: reduce) {{
            .app-preview {{
                transition: none;
            }}

            .app-preview:hover {{
                transform: none;
            }}
        }}

        @media (forced-colors: active) {{
            .app-card,
            .about-section,
            .pillar {{
                border: 1px solid CanvasText;
            }}
        }}

        @media (max-width: 640px) {{
            .container {{
                padding: 48px 16px 40px;
            }}

            h1 {{
                font-size: 38px;
            }}

            .tagline {{
                font-size: 18px;
            }}

            .apps-grid,
            .pillars-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>

    <main class="container">

        <section class="hero">
            <h1>{d["heading"]}</h1>
            <p class="tagline">{d["tagline"]}</p>
            <p class="hero-sub">{d["hero_sub"]}</p>
        </section>

        <section class="apps-grid" aria-label="{d["apps_aria"]}">
{cards_block}
        </section>

        <section class="about-section" aria-labelledby="about-heading">
            <h2 id="about-heading">{d["about_title"]}</h2>
            <p class="about-intro">{d["about_intro"]}</p>
            <div class="pillars-grid">
{pillars_html}
            </div>
        </section>

        <footer>
            <p class="contact-line">
                {d["contact_label"]}
                <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>
            </p>
            <nav class="lang-nav" aria-label="{d["nav_aria"]}">
            {lang_links}
            </nav>
            <p class="copyright">{d["copyright"]}</p>
        </footer>

    </main>

</body>
</html>
"""


def build_pm_index(lang_code: str) -> str:
    pm = PLUSMINUS_DATA[lang_code]
    d = pm["index"]
    prefix = "" if lang_code == "en" else f"{lang_code}/"
    asset_prefix = "../" if lang_code == "en" else "../../"
    canonical = f"{BASE_URL}/plusminus/{prefix}"
    lang_links = lang_nav_links("", lang_code)

    tips_html = []
    for title, body in d["tips"]:
        tips_html.append(
            f"""        <p>
            <strong>{title}</strong>
            {body}
        </p>"""
        )
    tips_block = "\n\n".join(tips_html)

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <title>{d["title"]}</title>
    <meta name="description" content="{html.escape(d["desc"])}">
    <meta name="robots" content="index, follow">
    <link rel="icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png" type="image/png">
    <link rel="apple-touch-icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png">
    <link rel="canonical" href="{canonical}">
{hreflang_links("plusminus/")}
    <style>
{THEME_VARS_CSS}

        html {{
            min-height: 100%;
            background-color: var(--bg-color);
            background-image: var(--bg-image);
            background-attachment: fixed;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            max-width: 700px;
            margin: 60px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: var(--text);
        }}

        h1 {{
            font-size: 32px;
            margin-bottom: 8px;
        }}

        .card {{
            background: var(--surface-card);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 16px;
            padding: 24px;
            margin: 28px 0;
            box-shadow: var(--card-shadow-sm);
        }}

        .card h2 {{
            margin: 0 0 12px;
            font-size: 19px;
            color: var(--text);
        }}

        .card p {{
            margin: 0 0 14px;
            font-size: 15px;
            line-height: 1.5;
            color: var(--text-secondary);
        }}

        .card p:last-child {{
            margin-bottom: 0;
        }}

        .faq-card {{
            background: var(--surface-strong);
            border: 1.5px solid var(--accent);
            box-shadow: 0 2px 8px rgba(0, 122, 255, 0.12);
        }}

        .faq-card h2 {{
            color: var(--link);
        }}

        .faq-card-link {{
            display: inline-block;
            font-weight: 600;
            color: var(--link);
            text-decoration: none;
        }}

        .faq-card-link:hover {{
            text-decoration: underline;
        }}

        code {{
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 13px;
            background: var(--code-bg);
            padding: 1px 5px;
            border-radius: 4px;
        }}

        a {{
            color: var(--link);
        }}

        footer {{
            margin-top: 50px;
            font-size: 14px;
            color: var(--text-muted);
        }}

        .links-nav {{
            margin: 40px 0 20px;
        }}

        .lang-nav {{
            margin-bottom: 12px;
            font-size: 13px;
        }}

        .lang-nav a {{
            color: var(--text-muted);
            text-decoration: none;
            padding: 2px 4px;
        }}

        .lang-nav a:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        .lang-nav a.active {{
            font-weight: 600;
            color: var(--text);
        }}

        .copyright {{
            margin: 0;
            color: var(--text-subtle);
            font-size: 13px;
        }}

        @media (forced-colors: active) {{
            .card {{
                border: 1px solid CanvasText;
            }}
        }}
    </style>
</head>
<body>

    <main>

    <h1>{d["heading"]}</h1>

    <p>
        {d["thank_you"]}
    </p>

    <div class="card faq-card">
        <h2>{d["faq_card_title"]}</h2>
        <p>
            {d["faq_card_body"]}
        </p>
        <p>
            <a href="faq.html" class="faq-card-link">{d["faq_card_action"]} &rarr;</a>
        </p>
    </div>

    <div class="card">
        <h2>{d["card_title"]}</h2>

{tips_block}
    </div>

    <p>
        {d["contact_intro"]}
    </p>

    <p>
        <strong>{d["email_label"]}</strong>
        <a href="mailto:{PLUSMINUS_EMAIL}?subject={quote(PLUSMINUS_EMAIL_SUBJECTS[('index', lang_code)])}">
            {PLUSMINUS_EMAIL}
        </a>
    </p>

    <p>
        {d["report_tip"]}
    </p>

    <p class="links-nav">
        <a href="marketing.html">{d["about_link"]}</a>
        &middot;
        <a href="faq.html">{d["faq_link"]}</a>
        &middot;
        <a href="privacy.html">{d["privacy_link"]}</a>
        &middot;
        <a href="{pm["home_href"]}">{pm["home_label"]}</a>
    </p>

    </main>

    <footer>
        <nav class="lang-nav" aria-label="{d["nav_aria"]}">
            {lang_links}
        </nav>
        <p class="copyright">{d["copyright"]}</p>
    </footer>

</body>
</html>
"""


def build_pm_faq(lang_code: str) -> str:
    pm = PLUSMINUS_DATA[lang_code]
    d = pm["faq"]
    prefix = "" if lang_code == "en" else f"{lang_code}/"
    asset_prefix = "../" if lang_code == "en" else "../../"
    canonical = f"{BASE_URL}/plusminus/{prefix}faq.html"
    lang_links = lang_nav_links("faq.html", lang_code)

    toc_items = []
    faq_blocks = []
    for idx, item in enumerate(d["items"], 1):
        toc_items.append(f'            <li><a href="#faq-{idx}">{item["question"]}</a></li>')

        bullets_html = "\n".join(f'            <li>{b}</li>' for b in item["bullets"])
        note_html = ""
        if item.get("note"):
            note_html = f"""
        <div class="note">
            {item["note"]}
        </div>"""

        faq_blocks.append(
            f"""    <div class="faq-item" id="faq-{idx}">
        <h2>{item["question"]}</h2>
        <p>{item["intro"]}</p>
        <ul>
{bullets_html}
        </ul>{note_html}
        <a href="#top" class="back-to-top">{d["back_to_top"]}</a>
    </div>"""
        )

    toc_list = "\n".join(toc_items)
    items_block = "\n\n".join(faq_blocks)

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <title>{d["title"]}</title>
    <meta name="description" content="{html.escape(d["desc"])}">
    <meta name="robots" content="index, follow">
    <link rel="icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png" type="image/png">
    <link rel="apple-touch-icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png">
    <link rel="canonical" href="{canonical}">
{hreflang_links("plusminus/", "faq.html")}
    <style>
{THEME_VARS_CSS}

        @media (prefers-reduced-motion: no-preference) {{
            html {{
                scroll-behavior: smooth;
            }}
        }}

        html {{
            min-height: 100%;
            background-color: var(--bg-color);
            background-image: var(--bg-image);
            background-attachment: fixed;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            max-width: 700px;
            margin: 60px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: var(--text);
        }}

        h1 {{
            font-size: 32px;
            margin-bottom: 8px;
        }}

        .subtitle {{
            font-size: 18px;
            color: var(--text-muted);
            margin-top: 0;
            margin-bottom: 32px;
        }}

        .toc {{
            background: var(--surface-card);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 16px;
            padding: 22px 28px;
            margin-bottom: 36px;
            box-shadow: var(--card-shadow-sm);
        }}

        .toc-title {{
            margin: 0 0 14px;
            font-size: 13px;
            font-weight: 600;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .toc ol {{
            margin: 0;
            padding-left: 20px;
        }}

        .toc li {{
            margin-bottom: 8px;
            font-size: 15px;
            line-height: 1.45;
        }}

        .toc li:last-child {{
            margin-bottom: 0;
        }}

        .toc a {{
            color: var(--link);
            text-decoration: none;
        }}

        .toc a:hover {{
            text-decoration: underline;
        }}

        .top-nav {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 28px;
            font-size: 14px;
        }}

        .top-nav a {{
            color: var(--link);
            text-decoration: none;
        }}

        .top-nav a:hover {{
            text-decoration: underline;
        }}

        .top-nav .back-link {{
            font-weight: 600;
        }}

        .top-nav-links {{
            color: var(--text-subtle);
        }}

        .toc-contact-tip {{
            margin: 18px 0 0;
            padding-top: 14px;
            border-top: 1px solid var(--divider);
            font-size: 14px;
            color: var(--text-secondary);
            line-height: 1.45;
        }}

        .toc-contact-tip a {{
            font-weight: 600;
            color: var(--link);
            text-decoration: none;
        }}

        .toc-contact-tip a:hover {{
            text-decoration: underline;
        }}

        .faq-item {{
            background: var(--surface-card);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 24px;
            scroll-margin-top: 24px;
            box-shadow: var(--card-shadow-sm);
        }}

        .faq-item h2 {{
            margin: 0 0 16px;
            font-size: 20px;
            color: var(--text);
        }}

        .faq-item p {{
            margin: 0 0 12px;
            font-size: 16px;
            line-height: 1.6;
        }}

        ol, ul {{
            padding-left: 20px;
            margin: 0 0 16px;
        }}

        ol li, ul li {{
            margin-bottom: 8px;
            font-size: 16px;
            line-height: 1.5;
        }}

        code {{
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 14px;
            background: var(--code-bg);
            padding: 1px 5px;
            border-radius: 4px;
        }}

        .note {{
            background: var(--note-bg);
            border-left: 4px solid var(--accent);
            border-radius: 8px;
            padding: 12px 16px;
            font-size: 14px;
            color: var(--text-secondary);
            margin-top: 16px;
        }}

        .back-to-top {{
            display: inline-block;
            margin-top: 14px;
            font-size: 13px;
            color: var(--text-subtle);
            text-decoration: none;
            font-weight: 500;
        }}

        .back-to-top:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        a {{
            color: var(--link);
        }}

        footer {{
            margin-top: 50px;
            font-size: 14px;
            color: var(--text-muted);
        }}

        .links-nav {{
            margin: 40px 0 20px;
        }}

        .lang-nav {{
            margin-bottom: 12px;
            font-size: 13px;
        }}

        .lang-nav a {{
            color: var(--text-muted);
            text-decoration: none;
            padding: 2px 4px;
        }}

        .lang-nav a:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        .lang-nav a.active {{
            font-weight: 600;
            color: var(--text);
        }}

        .copyright {{
            margin: 0;
            color: var(--text-subtle);
            font-size: 13px;
        }}

        @media (forced-colors: active) {{
            .toc,
            .faq-item {{
                border: 1px solid CanvasText;
            }}
        }}
    </style>
</head>
<body id="top">

    <nav class="top-nav" aria-label="{d["site_nav_aria"]}">
        <a href="./" class="back-link">{d["back_label"]}</a>
        <span class="top-nav-links">
            <a href="marketing.html">{d["about_link"]}</a>
            &middot;
            <a href="privacy.html">{d["privacy_link"]}</a>
            &middot;
            <a href="{pm["home_href"]}">{pm["home_label"]}</a>
        </span>
    </nav>

    <main>

    <h1>{d["heading"]}</h1>
    <p class="subtitle">{d["subtitle"]}</p>

    <nav class="toc" aria-label="{d["toc_title"]}">
        <h2 class="toc-title">{d["toc_title"]}</h2>
        <ol>
{toc_list}
        </ol>
        <p class="toc-contact-tip">
            {d["toc_tip"]}
        </p>
    </nav>

{items_block}

    <p class="links-nav">
        <a href="marketing.html">{d["about_link"]}</a>
        &middot;
        <a href="privacy.html">{d["privacy_link"]}</a>
        &middot;
        <a href="./">{pm["privacy"]["support_link"]}</a>
        &middot;
        <a href="{pm["home_href"]}">{pm["home_label"]}</a>
    </p>

    </main>

    <footer>
        <nav class="lang-nav" aria-label="{d["nav_aria"]}">
            {lang_links}
        </nav>
        <p class="copyright">{d["copyright"]}</p>
    </footer>

</body>
</html>
"""


def build_pm_marketing(lang_code: str) -> str:
    pm = PLUSMINUS_DATA[lang_code]
    d = pm["marketing"]
    asset_prefix = "../" if lang_code == "en" else "../../"
    lang_links = lang_nav_links("marketing.html", lang_code)

    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "MobileApplication",
            "name": "PlusMinus",
            "url": d["canonical"],
            "description": d["desc"],
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "iOS",
            "inLanguage": [lang["code"] for lang in SITE_LANGS],
            "featureList": d["featureList"],
        },
        indent=8,
        ensure_ascii=False,
    )

    feature_cards = "\n\n".join(
        f"""                <article class="feature">
                    <h3>{title}</h3>
                    <p>{body}</p>
                </article>"""
        for title, body in d["features"]
    )

    list_items = "\n".join(f"                <li>{item}</li>" for item in d["list_items"])

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">

    <title>{d["title"]}</title>

    <meta name="description" content="{html.escape(d["desc"])}">
    <meta name="robots" content="index, follow">

    <link rel="icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png" type="image/png">
    <link rel="apple-touch-icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png">
    <link rel="canonical" href="{d["canonical"]}">
{hreflang_links("plusminus/", "marketing.html")}

    <meta property="og:type" content="website">
    <meta property="og:site_name" content="PlusMinus">
    <meta property="og:title" content="{html.escape(d["title"])}">
    <meta property="og:description" content="{html.escape(d["desc"])}">
    <meta property="og:url" content="{d["canonical"]}">
    <meta property="og:locale" content="{lang_code}">

    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{html.escape(d["title"])}">
    <meta name="twitter:description" content="{html.escape(d["desc"])}">

    <script type="application/ld+json">
    {ld_json}
    </script>
    <style>
{THEME_VARS_CSS}

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            min-height: 100vh;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background-color: var(--bg-color);
            background-image: var(--bg-image);
            background-attachment: fixed;
            color: var(--text);
        }}

        .container {{
            max-width: 860px;
            margin: 0 auto;
            padding: 80px 24px;
        }}

        .hero {{
            text-align: center;
            padding: 40px 0 70px;
        }}

        h1 {{
            font-size: 56px;
            margin: 0 0 16px;
            letter-spacing: -1.5px;
        }}

        .tagline {{
            font-size: 26px;
            color: var(--text-secondary);
            max-width: 680px;
            margin: 0 auto;
            line-height: 1.4;
        }}

        .subtitle {{
            font-size: 19px;
            color: var(--text-muted);
            max-width: 680px;
            margin: 20px auto 0;
            line-height: 1.6;
        }}

        .section {{
            background: var(--surface);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 22px;
            padding: 36px;
            margin-bottom: 24px;
            box-shadow: var(--card-shadow);
        }}

        h2 {{
            margin-top: 0;
            font-size: 28px;
        }}

        h3 {{
            margin: 0 0 10px;
            font-size: 21px;
        }}

        p {{
            font-size: 18px;
            line-height: 1.6;
            color: var(--text-secondary);
        }}

        .feature-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }}

        .feature {{
            padding: 22px;
            border-radius: 16px;
            background: var(--surface-subtle);
        }}

        .feature p {{
            margin: 0;
            font-size: 16px;
        }}

        .compact-list {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 12px 32px;
            padding-left: 22px;
            margin-bottom: 0;
        }}

        .compact-list li {{
            font-size: 17px;
            line-height: 1.5;
        }}

        .links {{
            display: flex;
            gap: 16px;
            flex-wrap: wrap;
            margin-top: 24px;
        }}

        .button {{
            display: inline-block;
            padding: 13px 18px;
            border-radius: 12px;
            text-decoration: none;
            background: var(--accent);
            color: white;
            font-weight: 600;
        }}

        .button:hover {{
            background: var(--accent-hover);
        }}

        .secondary {{
            background: var(--btn-sec-bg);
            color: var(--btn-sec-text);
        }}

        .secondary:hover {{
            background: var(--btn-sec-hover);
        }}

        .beta-cta {{
            margin-top: 24px;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 10px;
        }}

        .hero .beta-cta {{
            margin-top: 28px;
        }}

        .beta-cta .beta-note {{
            margin: 0;
            font-size: 14px;
            line-height: 1.5;
            color: var(--text-muted);
        }}

        .closing {{
            text-align: center;
        }}

        .closing p {{
            max-width: 620px;
            margin: 0 auto;
        }}

        .closing .links {{
            justify-content: center;
        }}

        footer {{
            text-align: center;
            padding: 40px 0 10px;
            color: var(--text-muted);
            font-size: 14px;
        }}

        .lang-nav {{
            margin-bottom: 12px;
            font-size: 13px;
        }}

        .lang-nav a {{
            color: var(--text-muted);
            text-decoration: none;
            padding: 2px 4px;
        }}

        .lang-nav a:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        .lang-nav a.active {{
            font-weight: 600;
            color: var(--text);
        }}

        .home-nav {{
            margin-bottom: 14px;
            font-size: 13px;
        }}

        .home-nav a {{
            color: var(--link);
            text-decoration: none;
        }}

        .home-nav a:hover {{
            text-decoration: underline;
        }}

        .copyright {{
            margin: 0;
            color: var(--text-subtle);
            font-size: 13px;
        }}

        @media (forced-colors: active) {{
            .section {{
                border: 1px solid CanvasText;
            }}
        }}

        @media (max-width: 600px) {{
            .container {{
                padding: 40px 16px;
            }}

            h1 {{
                font-size: 42px;
            }}

            .tagline {{
                font-size: 22px;
            }}

            .section {{
                padding: 26px;
            }}

            .feature-grid,
            .compact-list {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>

<body>

    <main class="container">

        <section class="hero">
            <h1>{d["hero_title"]}</h1>

            <p class="tagline">
                {d["tagline"]}
            </p>

            <p class="subtitle">
                {d["subtitle"]}
            </p>

            <div class="beta-cta">
                <a class="button" href="{PLUSMINUS_TESTFLIGHT_URL}" target="_blank" rel="noopener noreferrer">{d["testflight_btn"]}</a>
                <p class="beta-note">{d["beta_note"]}</p>
            </div>
        </section>

        <section class="section">
            <h2>{d["section1_title"]}</h2>

            <div class="feature-grid">
{feature_cards}
            </div>
        </section>

        <section class="section">
            <h2>{d["section2_title"]}</h2>

            <ul class="compact-list">
{list_items}
            </ul>
        </section>

        <section class="section closing">
            <h2>{d["closing_title"]}</h2>

            <p>
                {d["closing_body"]}
            </p>

            <div class="beta-cta">
                <a class="button" href="{PLUSMINUS_TESTFLIGHT_URL}" target="_blank" rel="noopener noreferrer">{d["testflight_btn"]}</a>
                <p class="beta-note">{d["beta_note"]}</p>
            </div>

            <div class="links">
                <a class="button secondary" href="faq.html">
                    {d["faq_btn"]}
                </a>

                <a class="button secondary" href="privacy.html">
                    {d["privacy_btn"]}
                </a>

                <a class="button secondary" href="./">
                    {d["support_btn"]}
                </a>
            </div>
        </section>

        <footer>
            <p class="home-nav">
                <a href="{pm["home_href"]}">{pm["home_label"]}</a>
            </p>
            <nav class="lang-nav" aria-label="{d["nav_aria"]}">
            {lang_links}
            </nav>
            <p class="copyright">{d["copyright"]}</p>
        </footer>

    </main>

</body>
</html>
"""


def build_pm_privacy(lang_code: str) -> str:
    pm = PLUSMINUS_DATA[lang_code]
    d = pm["privacy"]
    prefix = "" if lang_code == "en" else f"{lang_code}/"
    asset_prefix = "../" if lang_code == "en" else "../../"
    canonical = f"{BASE_URL}/plusminus/{prefix}privacy.html"
    lang_links = lang_nav_links("privacy.html", lang_code)

    sections_html = []
    for title, paras in d["sections"]:
        p_blocks = "\n\n".join(f"    <p>\n        {p}\n    </p>" for p in paras)
        sections_html.append(f"    <h2>{title}</h2>\n\n{p_blocks}")
    sections_block = "\n\n".join(sections_html)

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <title>{d["title"]}</title>
    <meta name="description" content="{html.escape(d["desc"])}">
    <meta name="robots" content="noindex, follow">
    <link rel="icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png" type="image/png">
    <link rel="apple-touch-icon" href="{asset_prefix}assets/icons/plusminus-icon-180.png">
    <link rel="canonical" href="{canonical}">
{hreflang_links("plusminus/", "privacy.html")}
    <style>
{THEME_VARS_CSS}

        html {{
            min-height: 100%;
            background-color: var(--bg-color);
            background-image: var(--bg-image);
            background-attachment: fixed;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            max-width: 700px;
            margin: 60px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: var(--text);
        }}

        h1 {{
            font-size: 32px;
        }}

        h2 {{
            margin-top: 32px;
        }}

        a {{
            color: var(--link);
        }}

        footer {{
            margin-top: 50px;
            font-size: 14px;
            color: var(--text-muted);
        }}

        .lang-nav {{
            margin-bottom: 12px;
            font-size: 13px;
        }}

        .lang-nav a {{
            color: var(--text-muted);
            text-decoration: none;
            padding: 2px 4px;
        }}

        .lang-nav a:hover {{
            color: var(--link);
            text-decoration: underline;
        }}

        .lang-nav a.active {{
            font-weight: 600;
            color: var(--text);
        }}

        .policy-card {{
            background: var(--surface-card);
            -webkit-backdrop-filter: blur(12px);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            border-radius: 20px;
            padding: 36px 40px;
            box-shadow: var(--card-shadow-sm);
        }}
        .policy-card h1 {{
            margin-top: 0;
        }}
        .policy-card p:last-child {{
            margin-bottom: 0;
        }}
        .links-nav {{
            margin: 28px 0 20px;
        }}
        @media (max-width: 600px) {{
            .policy-card {{
                padding: 26px 22px;
            }}
        }}
        @media (forced-colors: active) {{
            .policy-card {{
                border: 1px solid CanvasText;
            }}
        }}
        .copyright {{
            margin: 0;
            color: var(--text-subtle);
            font-size: 13px;
        }}
    </style>
</head>
<body>

    <main>

    <article class="policy-card">

    <h1>{d["heading"]}</h1>

    <p>
        <strong>{d["last_updated"]}</strong>
    </p>

{sections_block}

    <h2>{d["contact_heading"]}</h2>

    <p>
        {d["contact_intro"]}
    </p>

    <p>
        <a href="mailto:{PLUSMINUS_EMAIL}?subject={quote(PLUSMINUS_EMAIL_SUBJECTS[('privacy', lang_code)])}">
            {PLUSMINUS_EMAIL}
        </a>
    </p>

    </article>

    <p class="links-nav">
        <a href="marketing.html">{d["about_link"]}</a>
        &middot;
        <a href="faq.html">{d["faq_link"]}</a>
        &middot;
        <a href="./">{d["support_link"]}</a>
        &middot;
        <a href="{pm["home_href"]}">{pm["home_label"]}</a>
    </p>

    </main>

    <footer>
        <nav class="lang-nav" aria-label="{d["nav_aria"]}">
            {lang_links}
        </nav>
        <p class="copyright">{d["copyright"]}</p>
    </footer>

</body>
</html>
"""


def build_sitemap() -> str:
    urls = []

    # Root landing pages (6)
    for lang in SITE_LANGS:
        prefix = f"{lang['dir']}/" if lang["dir"] else ""
        urls.append((f"{BASE_URL}/{prefix}", "2026-12-05"))

    # WakeUp pages under /wakeup/ (18; privacy pages are noindex)
    for page in ["", "faq.html", "marketing.html"]:
        lastmod = "2026-11-30" if page == "" else "2026-11-27"
        for lang in WAKEUP_LANGS:
            prefix = f"{lang}/" if lang else ""
            urls.append((f"{BASE_URL}/wakeup/{prefix}{page}", lastmod))

    # PlusMinus pages under /plusminus/ (18; privacy pages are noindex)
    for page in ["", "faq.html", "marketing.html"]:
        lastmod = "2026-12-05"
        for lang in SITE_LANGS:
            prefix = f"{lang['dir']}/" if lang["dir"] else ""
            urls.append((f"{BASE_URL}/plusminus/{prefix}{page}", lastmod))

    entries = "\n".join(
        f"""    <url>
        <loc>{xml_escape(loc)}</loc>
        <lastmod>{lastmod}</lastmod>
    </url>"""
        for loc, lastmod in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def write_output(rel_path: str, content: str) -> None:
    full_path = os.path.join(REPO_ROOT, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)


def main() -> None:
    # 1. Root landing pages (EN, FI, SV, DE, ES, FR)
    for lang in SITE_LANGS:
        rel_path = "index.html" if not lang["dir"] else os.path.join(lang["dir"], "index.html")
        write_output(rel_path, build_root_index(lang["code"]))

    # 2. PlusMinus pages (EN, FI, SV, DE, ES, FR)
    for lang in SITE_LANGS:
        code = lang["code"]
        subdir = "plusminus" if not lang["dir"] else os.path.join("plusminus", lang["dir"])
        write_output(os.path.join(subdir, "index.html"), build_pm_index(code))
        write_output(os.path.join(subdir, "faq.html"), build_pm_faq(code))
        write_output(os.path.join(subdir, "marketing.html"), build_pm_marketing(code))
        write_output(os.path.join(subdir, "privacy.html"), build_pm_privacy(code))

    # 3. Unified sitemap.xml
    write_output("sitemap.xml", build_sitemap())
    print("Generated 6 root pages, 24 PlusMinus pages, and sitemap.xml successfully.")


if __name__ == "__main__":
    main()
