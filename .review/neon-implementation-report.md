# Lightfeet Apps – Toteutuksen loppuraportti (riippumatonta katselmointia varten)

Tämä raportti dokumentoi `lightfeetapps.com`-sivuston sisältö-, brändi-identiteetti-, lokalisointi- ja SEO-uudistuksen kokonaisuudessaan riippumatonta katselmointia varten. Alkuperäinen, muuttamaton tehtävänanto löytyy tiedostosta [original-task.md](original-task.md).

---

## 1. Katselmointikonteksti ja Git-viitetiedot

| Kenttä | Arvo |
|---|---|
| **Repositorio** | `lightfeet-apps.github.io` (`https://lightfeetapps.com/`) |
| **Haara** | `main` |
| **Lähtötilanteen Git-commit (baseline ennen toteutusta)** | `cc9dcd8abc4595cb89f153c7947d977abb847595` (`2026-12-05 19:52:53 +0200` — *Neon updated PlusMinus pages*) |
| **Toteutuksen Git-commit (nykyinen HEAD)** | `56dc0e8a0a85e6d7de1e0ee8232279987ed3dd56` (`2026-12-05 21:21:23 +0200` — *Gemini Neon Xhigh full site audit and fixes*, käyttäjän tekemä commit toteutuksen jälkeen) |
| **Katselmointi-diff** | `git diff cc9dcd8abc4595cb89f153c7947d977abb847595..56dc0e8a0a85e6d7de1e0ee8232279987ed3dd56` |
| **Muutosten laajuus** | 44 muutettua tiedostoa (`+4305 / -1580` riviä), 0 lisättyä/poistettua lähdekooditiedostoa |
| **Koskemattomat tiedostot** | Kaikki 12 `privacy.html`-tietosuojaselostetta (6 WakeUp + 6 PlusMinus), `robots.txt`, `CNAME`, `README.md`, `favicon.svg`, `assets/icons/*`, `wakeup/images/*` |

### Toteutusprosessi ja omistajan lisävahvistukset

1. Alkuperäinen tehtävä käynnistettiin `/plan`-komennolla käyttäen [original-task.md](original-task.md) -tiedostossa olevaa tehtävänantoa.
2. Ennen lähdekoodimuutoksia laadittiin koko sivuston kartoitukseen perustuva toteutussuunnitelma, jonka omistaja hyväksyi.
3. Toteutus ja automaattinen + visuaalinen validointi suoritettiin kaikilla kuudella tuetulla kielellä (`en`, `fi`, `sv`, `de`, `es`, `fr`).
4. Toteutuksen jälkeen esiin nostettu avoin ristiriita (WakeUp UKK #15 sanoi torkkuajaksi `5–30 min`, kun UKK #16 sanoi `1–30 min`) vahvistettiin omistajalta: **`wakeUp torkku on 1-30min`**. Tämän perusteella WakeUp UKK #15 (sekä näkyvä HTML että `FAQPage` JSON-LD) päivitettiin muotoon `1–30` (`1 à 30` ranskaksi) kaikilla 6 kielellä ennen commitia `56dc0e8`.

---

## 2. Yhteenveto alkuperäisen sisällön merkittävimmistä ongelmista (baseline `cc9dcd8`)

- **Kapea ja vanheneva brändiasemointi:** Etusivu sitoi Lightfeet Appsin vain nykyiseen kahteen sovellukseen (*"everyday plans and personal budgets"*). About-osion pilarit sitoivat brändin väliaikaiseen beta-vaiheeseen (*"Open beta & direct support"*) ja WakeUpin teknologiaan (`AlarmKit`, `iOS and iPadOS 26–27`).
- **Kieliversioristiriita ja rajoittava hinnoittelulupaus:** Vain englanninkielinen etusivu lupasi *"without subscriptions"*; muissa viidessä kieliversiossa tätä lupausta ei ollut, ja koko brändille annettu tilauksettomuuslupaus rajoitti tarpeettomasti tulevien sovellusten hinnoittelumalleja.
- **PlusMinusin turvallisuustakuuriski ja kehittäjäjargoni:** Aiempi pääviesti *"See what you can safely spend right now."* (`turvallisesti`, `tryggt`, `sicher`, `bedenkenlos`, `con tranquilidad`, `sereinement`) saattoi antaa perusteettoman mielikuvan taloudellisesta turvallisuustakuusta eikä erottanut PlusMinusta riittävän nopeasti perinteisistä menneiden kuittien kuluseurantasovelluksista. Etusivu ja markkinointisivut sisälsivät kuluttajalle raskasta teknistä sanastoa (*Local-first*, *cash-flow bottlenecks*, *daily food proration*, *double-deduction protection*, *normalized*).
- **WakeUpin niukat ominaisuuskortit ja UI-termiristiriidat:** Kolme pääkorttia olivat yksirivisiä ilman konkreettisia arjen esimerkkejä, mukautettava 1–30 min torkkuaika puuttui markkinointilistalta, tekniikka (`AlarmKit`) esitettiin ennen käyttäjähyötyä, ja ei-englanninkielisillä sivuilla oli useita virheitä suhteessa sovelluksen lokalisoituihin kuvakaappauksiin (`wakeup/images/`):
  - kääntämätön `Quick Adjust` kaikilla 5 muulla tukisivulla (`fi`, `sv`, `de`, `es`, `fr`);
  - väärät tai harhaanjohtavat ohitustermit (`fi`: *hylkää* / *kuittauspainike*, `sv`: *stäng av det*, `de`: *ausschalten* / *Beenden-Taste*, `es`: *descártala* / *botón de descartar*, `fr`: *désactivez-la* / *bouton d'annulation*);
  - merkitys- ja kielivirheet (`de`: *powered by Apples AlarmKit*, `fr`: *optimisées par AlarmKit*, `sv`: *larm* vs. *alarm*, `fi`: *Live-aktiviteetit* vs. Applen virallinen *Live-toiminnot*);
  - WakeUp UKK #15:n ja #16:n välinen ristiriita torkkuajassa (`5–30 min` vs. `1–30 min`).
- **Virheellinen tiimikokomielikuva:** WakeUpin tukisivujen metatiedoissa (`en`, `fi`, `de`, `es`, `fr`) viitattiin tiimiin (*support team*, *tukitiimi*, *Support-Team*, *equipo de soporte*, *équipe d'assistance*).
- **Kirjoitus- ja tyylivirheet:** Saksankielisessä PlusMinus UKK #3:ssa esiintyi `"Supermarktbong"` (oikein `"Supermarktbon"`), ja markkinointiteksteissä esiintyi toistuvasti kaavamaisia `&mdash;` / `&ndash;` -ajatusviivoja.
- **SEO-, jaettavuus- ja saavutettavuuspuutteet:**
  - Kaikilta 24 indeksoitavalta tuki- ja UKK-sivulta puuttuivat Open Graph- ja Twitter Card -metatiedot kokonaan.
  - `og:locale` käytti pelkkää kielikoodia (`en`, `fi`…) ilman aluetunnusta ja ilman `og:locale:alternate`-tunnisteita.
  - `og:site_name` ja alatunnisteen tekijänoikeus vaihtelivat sivuttain (`© 2026 Lightfeet Apps`, `© 2026 WakeUp`, `© 2026 PlusMinus`).
  - UKK- ja PlusMinus-markkinointisivujen `meta description` -tekstit olivat ylipitkiä (219–321 merkkiä).
  - Käyttöjärjestelmävaatimus oli ristiriitainen (`iOS/iPadOS 26–27` vs. `iOS 26 or later`).
  - `MobileApplication` JSON-LD listasi vain `"operatingSystem": "iOS"` eikä linkittynyt `Lightfeet Apps` -organisaatioon; kaikilta 12 UKK-sivulta puuttui `FAQPage` JSON-LD.
  - `sitemap.xml`:stä puuttuivat `xhtml:link rel="alternate" hreflang="..."` -kieliversiolinkit.
  - Aktiivisilta kielivalintalinkeiltä puuttui `aria-current="page"`.

---

## 3. Brändistrategia, Tone of Voice ja sovellusten ydinviestit

### Brändin lopullinen slogan ja arvolupaus

- **Brändislogan (EN):** **Thoughtful apps. Simpler everyday life.**
- **Täydentävä alaotsikko (EN):** Native apps for iPhone and iPad, built for simplicity and privacy. Lightfeet Apps is an independent studio crafting dependable tools for everyday life.
- **Perustelu:** Slogan tukee *Lightfeet*-nimeä (keveys, vaivattomuus), välittää harkitun suunnittelun ja arjen hyödyn, toimii luontevasti transcreatoituna kaikilla kuudella kielellä ja skaalautuu tuleviin sovelluksiin ilman sitoutumista nykyiseen kahteen sovellukseen, OS-versioon, beta-vaiheeseen tai tiettyyn hinnoittelumalliin.
- **Kolme ajatonta *About Lightfeet Apps* -pilaria:**
  1. **Thoughtful simplicity** – Keskittyneitä työkaluja todellisiin arjen tarpeisiin ilman turhaa monimutkaisuutta.
  2. **Built for privacy** – Tiedot pysyvät laitteella ilman tilejä tai mainoksia; erottelee rehellisesti PlusMinusin nolla-analytiikan ja WakeUpin oletuksena pois päältä olevan valinnaisen anonyymin käyttöanalytiikan.
  3. **Native experience** – Natiivisti Applen alustoille suunniteltu käyttökokemus vaalealla ja tummalla teemalla kuudella kielellä; studioesittelyssä reilu hinnoittelu ja suora tuki.

### Valittu Tone of Voice

Rauhallinen, selkeä, täsmällinen ja helposti lähestyttävä itsenäisen Apple-sovellusstudion ääni. Käyttäjän saama konkreettinen hyöty kerrotaan aina ennen teknistä toteutustapaa. Markkinointi- ja etusivuteksteistä on karsittu ylisanat, tekoälymäiset täytefraasit, kehittäjäjargoni, tarpeettomat ajatusviivat, kilpailijoiden vähättely, keinotekoinen kiireellisyys ja perusteettomat takuulupaukset.

### WakeUp – Keskeinen markkinointiviesti

- **Pääviesti (EN):** **Change the next alarm. Keep your schedule.** *(Säilytetty, koska se kiteyttää tuotteen tärkeimmän erottautumistekijän napakasti ja mieleenpainuvasti.)*
- **Sisältöparannukset:**
  - Alaotsikko ja kolme pääkorttia tuovat esiin konkreettiset arjen tilanteet (pidempään nukkuminen huomenna, aikaisempi herätys tai 20 minuuttia lisäunta, loma ja vapaapäivät) sekä automaattisen paluun normaaliin aikatauluun.
  - Ominaisuuslista kääntää tekniikan käyttäjähyödyiksi (herätykset soivat äänettömällä, Keskity-tiloissa ja sovelluksen ollessa suljettu, vasta sen jälkeen maininta Applen AlarmKitistä), lisää yksilöllisen 1–30 min torkkuajan (tai torkun poiskytkennän) ja kuvaa yksityisyyden täsmällisesti (paikallinen tallennus, ei tiliä, ei seurantaa, valinnainen anonyymi analytiikka pois päältä oletuksena).
  - UKK #15:n torkkuaika yhtenäistettiin omistajan vahvistuksella arvoon **1–30 min** (yhtenevä UKK #16:n ja markkinointisivun kanssa).

### PlusMinus – Keskeinen markkinointiviesti

- **Uusi pääviesti (EN):** **Plan ahead. See what’s left to spend.**
- **Perustelu:** Korvaa aiemman *"See what you can safely spend right now."* -muotoilun, poistaa perusteettoman taloudellisen turvallisuustakuun vaikutelman, luo rinnakkaisen kahden virkkeen rytmin WakeUpin pääviestin kanssa ja tekee heti selväksi, että PlusMinus on **eteenpäin katsova kuukausibudjetin suunnittelija**, ei menneiden kuittien kuluseurantasovellus.
- **Sisältöparannukset:**
  - Kuusi ominaisuuskorttia ja kymmenen kohdan ominaisuuslista on kirjoitettu selkeiksi käyttäjähyödyiksi (tavoitebudjetin suunnittelu toistuvista tuloista ja laskuista, maksamatta olevien menojen ja tulevien tulojen huomiointi, automaattisesti palkkapäivää kohti mukautuva jäljellä oleva ruokabudjetti, selkeä vahvistus laskuja maksetuksi merkattaessa).
  - Paikallinen pankin CSV-tuonti kuvataan täsmällisesti valinnaiseksi apuvälineeksi toistuvien tulojen ja laskujen tunnistamiseen suoraan laitteella — **ilman pankkiyhteyttä tai pankkitunnuksia**.

---

## 4. Merkittävät toteutuspäätökset ja niiden perustelut

1. **Teknisen arkkitehtuurin säilyttäminen:** `scripts/build_site.py` generoi edelleen 6 etusivua, 24 PlusMinus-sivua ja `sitemap.xml`:n; 24 `wakeup/`-sivua päivitettiin suoraan staattisina HTML-tiedostoina. `wakeup/`-sivuja ei siirretty generaattoriin tehtävän kohdan 12 (*"Älä tee tarpeettomia teknisiä refaktorointeja"*) mukaisesti.
2. **Tietosuojaselosteiden (`privacy.html`) ehdoton koskemattomuus:** Kaikki 12 `privacy.html`-tiedostoa (6 WakeUp + 6 PlusMinus) jätettiin täysin koskemattomiksi (bittitasolla identtisiksi baseline-commitiin `cc9dcd8` nähden) tehtävän kohdan 11 mukaisesti. Tämän vuoksi `build_site.py`:ssä `lang_nav_links(..., include_aria_current=False)` säilytti PlusMinus `privacy.html` -sivujen alkuperäisen tulosteen muuttumattomana.
3. **Tulevaisuuskestävä käyttöjärjestelmävaatimus:** Kaikki rajatut `iOS/iPadOS 26–27` -merkinnät etu- ja markkinointisivuilla yhtenäistettiin muotoon `iOS & iPadOS 26 or later` (lokalisoituna kaikille 6 kielelle) sekä `MobileApplication` JSON-LD:ssä muotoon `"operatingSystem": "iOS 26 or later, iPadOS 26 or later"`, yhdenmukaiseksi UKK-sivujen aiemman muotoilun kanssa.
4. **Brändin yhtenäistäminen alatunnisteessa ja metatiedoissa:** Kaikilla 42 indeksoitavalla sivulla `og:site_name` yhtenäistettiin arvoon `Lightfeet Apps` ja alatunnisteen tekijänoikeus muotoon `© 2026 Lightfeet Apps` (aiempien `© 2026 WakeUp` / `© 2026 PlusMinus` -muotojen sijaan).
5. **Rajoittavan hinnoittelulupauksen poisto:** Englanninkieliseltä etusivulta poistettiin yksinään esiintynyt *"without subscriptions"* -lupaus, jotta kaikki 6 kieliversiota antavat samat lupaukset eikä koko brändin tulevia hinnoittelumalleja sidota pysyvästi. PlusMinusin oma kertamaksu- / tilauksettomuuskuvaus säilytettiin PlusMinusin omilla sivuilla nykyisen dokumentaation mukaisesti.
6. **PlusMinus UKK:n käyttöliittymätermien säilyttäminen vs. markkinointikieli:** Markkinointisivuilla ja etusivuilla tekninen jargoni ja *"safely/turvallisesti"* -takuusanat korvattiin selkeillä käyttäjähyödyillä. UKK- ja tukisivuilla pehmennettiin johdantoväittämiä, mutta säilytettiin sovelluksen käyttöliittymätermien (kuten *Safe to Spend*, *Live*, *Plan*, *Käytettävissä nyt*, *Tilanne*, *Kuukausi*) tarkat nimet, jotta käyttöohjeet vastaavat sovelluksessa näkyviä näkymiä.
7. **Etusivun toimintopainikkeiden pieni CSS-hienosäätö (`scripts/build_site.py`):** Ensimmäisen selain-QA-kierroksen perusteella PlusMinus-kortin ensisijainen painike rivitti toissijaisen TestFlight-painikkeen toiselle riville `fi`-, `sv`- ja `fr`-etusivuilla työpöytänäkymässä (`1280×800`). Korjattiin sallitun pienen CSS-säädön puitteissa (`.app-actions` `gap: 10px` → `8px`; `.button` `padding: 12px 18px` → `11px 14px`, `font-size: 15px` → `14.5px`, `white-space: nowrap;`) sekä tiivistämällä espanjan toissijainen CTA muotoon `Beta TestFlight`. Tulos vahvistettiin toisella selainkierroksella yksiriviseksi kaikilla 6 kielellä.
8. **Visuaalisen sivupohjan ja navigaation säilyttäminen:** Sivuston ulkoasu, värit, typografia, korttirakenne ja alatunnisteen kielivalitsin säilytettiin ennallaan. Yläreunan navigaatiopalkkia ei lisätty, vaan se kirjattiin jatkokehitysehdotuksiin.

---

## 5. Kaikki kuusi käsiteltyä kieltä ja kieliversiokohtaiset parannukset

Kaikki kuusi tuettua kieltä (`en`, `fi`, `sv`, `de`, `es`, `fr`) transcreatoitiin itsenäisinä markkinointikokonaisuuksina englanninkielisen referenssin pohjalta säilyttäen samat tosiasialliset ominaisuus- ja tietosuojalupaukset:

| Kieli | Brändislogan | WakeUp-pääviesti | PlusMinus-pääviesti | Keskeiset kielikohtaiset parannukset |
|---|---|---|---|---|
| **English (`en`)** | Thoughtful apps. Simpler everyday life. | Change the next alarm. Keep your schedule. | Plan ahead. See what’s left to spend. | Poistettu rajoittava *"without subscriptions"*, *"support team"*, *"safely"* -takuu sekä kehittäjäjargoni (*Local-first*, *bottlenecks*, *proration*, *double-deduction*). WakeUp UKK #15 päivitetty `(1–30 minutes)`. |
| **Suomi (`fi`)** | Harkittuja sovelluksia. Yksinkertaisempaa arkea. | Muuta seuraavaa herätystä. Säilytä aikataulusi. | Suunnittele eteenpäin. Näe, paljonko on käytettävissä. | Yhtenäistetty Applen virallinen **Live-toiminnot** kaikkialle (*Live-aktiviteetit* poistettu); korjattu *hylkää* → **Ohita**, *kuittauspainike* → **ohituspainike**, *Pikamuokkaus* / *Quick Adjust* → **pikasäätö**, poistettu *tukitiimi* ja *turvallisesti*. WakeUp UKK #15 päivitetty `(1–30 min)`. |
| **Svenska (`sv`)** | Genomtänkta appar. Enklare vardag. | Ändra nästa alarm. Behåll ditt schema. | Planera framåt. Se vad du har kvar att spendera. | Yhtenäistetty **alarm** (*larm* korvattu tukisivulta ja UKK #9:stä), *stäng av det* → **Avfärda**, *Quick Adjust* → **snabbjustering**, poistettu *tryggt spendera* ja *proportionering*/*dubbelavdrag* markkinoinnista. WakeUp UKK #15 päivitetty `(1–30 minuter)`. |
| **Deutsch (`de`)** | Durchdachte Apps. Ein einfacherer Alltag. | Ändere den nächsten Wecker. Behalte deinen Zeitplan. | Plane voraus. Sieh, was frei verfügbar ist. | Korjattu kirjoitusvirhe *Supermarktbong* → **Supermarktbon** (PlusMinus UKK #3); poistettu *powered by*, *Support-Team*, *sicher ausgeben* / *bedenkenlos* ja *Quick Adjust*; korjattu *ausschalten* / *Beenden-Taste* → **Auslassen** / **Auslassen-Taste**. WakeUp UKK #15 päivitetty `(1–30 Minuten)`. |
| **Español (`es`)** | Apps bien pensadas. Un día a día más sencillo. | Cambia la próxima alarma. Mantén tu horario. | Planifica tu mes. Ve cuánto tienes disponible. | Korjattu *descártala* / *botón de descartar* → **Omitir**, *Quick Adjust* → **ajuste rápido**, *actividades en vivo* → **Actividades en vivo**, poistettu *equipo de soporte* ja *con tranquilidad*; tiivistetty etusivun CTA `Beta TestFlight` yksiriviseen tasaukseen. WakeUp UKK #15 päivitetty `(1–30 minutos)`. |
| **Français (`fr`)** | Des apps bien pensées. Un quotidien plus simple. | Modifiez la prochaine alarme. Gardez votre rythme. | Anticipez votre mois. Voyez ce qui reste disponible. | Korjattu *désactivez-la* / *bouton d'annulation* → **Ignorer**, merkitysvirhe *optimisées par AlarmKit* → **grâce à AlarmKit d’Apple**, *Quick Adjust* → **ajustement rapide**, poistettu *équipe d'assistance* ja *sereinement*. WakeUp UKK #15 päivitetty `(1 à 30 minutes)`. |

---

## 6. SEO-, jaettavuus- ja saavutettavuusparannukset

- **`<title>` ja `meta description` (42 indeksoitavaa sivua):**
  - `<title>`-pituudet: **27–58 merkkiä** luonnollisilla kielikohtaisilla hakutermeillä (ilman keyword stuffingia).
  - `meta description` -pituudet: **128–160 merkkiä** (aiemmin jopa 219–321 merkkiä UKK- ja PlusMinus-sivuilla).
- **Open Graph & Twitter Cards (42/42 indeksoitavaa sivua):**
  - Lisätty kaikille 24 indeksoitavalle tuki- ja UKK-sivulle (joilta ne puuttuivat kokonaan) sekä päivitetty kaikille etu- ja markkinointisivuille.
  - `og:site_name="Lightfeet Apps"` yhtenäisesti kaikkialla.
  - `og:locale` standardimuodossa (`en_US`, `fi_FI`, `sv_SE`, `de_DE`, `es_ES`, `fr_FR`) + 5 × `og:locale:alternate` jokaisella 42 indeksoitavalla sivulla.
- **Structured Data (30 JSON-LD-lohkoa, 0 keksittyä arvostelua/arvosanaa):**
  - **6 etusivua:** `@graph` sisältäen `Organization` (`Lightfeet Apps`, logo, `contact@lightfeetapps.com`) ja `WebSite`.
  - **12 markkinointisivua (6 WakeUp + 6 PlusMinus):** `MobileApplication` päivitetty kentillä `"operatingSystem": "iOS 26 or later, iPadOS 26 or later"`, `author`/`publisher`-linkitys `Lightfeet Apps` -organisaatioon sekä hyötylähtöiset `featureList`-listat.
  - **12 UKK-sivua (6 WakeUp + 6 PlusMinus):** Lisätty validi `FAQPage` JSON-LD suoraan kunkin sivun kysymyksistä ja vastauksista.
- **Sitemap (`sitemap.xml`):**
  - Lisätty `xmlns:xhtml="http://www.w3.org/1999/xhtml"` ja 7 `xhtml:link rel="alternate" hreflang="..."` -merkintää (`x-default`, `en`, `fi`, `sv`, `de`, `es`, `fr`) kaikille 42 indeksoitavalle URL:lle (`lastmod: 2026-12-05`, 0 `noindex`-sivua).
- **Saavutettavuus:**
  - `aria-current="page"` lisätty aktiiviselle kielilinkille kaikilla 42 indeksoitavalla sivulla.
  - Otsikkohierarkia (`<h1>` tasan 1 kpl per sivu, ei tasohyppyjä) ja selkeät kuvakaappausten `alt`-tekstit (ilman ajatusviivoja) tarkistettu.

---

## 7. Muutetut ja muuttumattomat tiedostot

### Muutetut tiedostot (44 kpl, `cc9dcd8..56dc0e8`)

| Ryhmä | Tiedostot | Rivimuutokset (`+ / -`) |
|---|---|---|
| **Generaattori & sitemap (2)** | `scripts/build_site.py`, `sitemap.xml` | `scripts/build_site.py` (+564/-456), `sitemap.xml` (+314/-19) |
| **Etusivut (6)** | `index.html`, `fi/index.html`, `sv/index.html`, `de/index.html`, `es/index.html`, `fr/index.html` | Kukin +60/-44 (`es/index.html` +62/-46) |
| **PlusMinus Support (6)** | `plusminus/{,fi/,sv/,de/,es/,fr/}index.html` | Kukin +22…23 / -8…9 |
| **PlusMinus FAQ (6)** | `plusminus/{,fi/,sv/,de/,es/,fr/}faq.html` | Kukin +148…149 / -5…6 |
| **PlusMinus Marketing (6)** | `plusminus/{,fi/,sv/,de/,es/,fr/}marketing.html` | Kukin +61…63 / -46…48 |
| **WakeUp Support (6)** | `wakeup/{,fi/,sv/,de/,es/,fr/}index.html` | Kukin +19…26 / -5…12 |
| **WakeUp FAQ (6)** | `wakeup/{,fi/,sv/,de/,es/,fr/}faq.html` | Kukin +171…178 / -4…11 |
| **WakeUp Marketing (6)** | `wakeup/{,fi/,sv/,de/,es/,fr/}marketing.html` | Kukin +80…83 / -62…65 |

### Muuttumattomat tiedostot

- Kaikki 12 tietosuojaselostetta: `wakeup/{,fi/,sv/,de/,es/,fr/}privacy.html` ja `plusminus/{,fi/,sv/,de/,es/,fr/}privacy.html` (vahvistettu `git diff --name-only cc9dcd8..56dc0e8 | grep privacy` → 0 osumaa).
- `robots.txt`, `CNAME`, `README.md`, `favicon.svg`, `assets/icons/*`, `wakeup/images/*`.

---

## 8. Suoritetut testit, validoinnit ja niiden tulokset

### 1. Sivuston generointi
- **Komento:** `python3 scripts/build_site.py`
- **Tulos:** Läpäisty virheettä (regeneroi 6 etusivua, 24 PlusMinus-sivua ja `sitemap.xml`; PlusMinus `privacy.html` -tiedostoihin ei tullut diffiä).

### 2. Automaattinen Python-validointi (54 HTML-sivua + `sitemap.xml`)
- **Tulos:** **0 virhettä, 0 varoitusta**
- Tarkistetut kohteet:
  - `html[lang]`, `rel="canonical"` ja 7 `hreflang`-linkkiä (`x-default` + 6 kieltä): **54/54 läpäisty**.
  - Sisäiset suhteelliset linkit ja kuvapolut: **0 rikkinäistä linkkiä tai kuvaa**.
  - Otsikkohierarkia (täsmälleen yksi `<h1>`, ei tasohyppyjä): **54/54 läpäisty**.
  - Indeksoitavien sivujen `<title>` (27–58 merkkiä), `meta description` (128–160 merkkiä), `og:site_name="Lightfeet Apps"`, `og:locale` (`xx_YY`), 5 × `og:locale:alternate`, Twitter Cards, `aria-current="page"` ja `© 2026 Lightfeet Apps`: **42/42 läpäisty**.
  - JSON-LD-validointi (`json.loads`, skeematyypit): **30/30 validia lohkoa** (6 × `Organization+WebSite`, 12 × `MobileApplication`, 12 × `FAQPage`), **0 keksittyä `@type: Review` / `aggregateRating` -kenttää**.
  - `sitemap.xml` XML-validointi: **42/42 URL:ää** täsmää indeksoitaviin sivuihin, **7 `xhtml:link`-vaihtoehtoa** per URL, **0 `noindex`-sivua**.
  - Regressiotarkistus: **0 osumaa** poistetuille/korjatuille virheille (`support team`, `tukitiimi`, `without subscriptions`, `Supermarktbong`, `26–27`, kääntämätön `Quick Adjust` ei-englanninkielisillä sivuilla).

### 3. WakeUp UKK #15 -jälkitarkistus (`5–30` → `1–30`)
- Koko repositorion tekstihaku: **0** jäljelle jäänyttä `5–30` / `5-30` / `5 à 30` -esiintymää.
- Kaikki 6 `wakeup/**/faq.html`-tiedostoa: validi `FAQPage` JSON-LD (18 kysymys-vastausparia per kieli), ja päivitetty torkkuväli (`(1–30 minutes)`, `(1–30 min)`, `(1–30 minuter)`, `(1–30 Minuten)`, `(1–30 minutos)`, `(1 à 30 minutes)`) esiintyy täsmälleen kahdesti jokaisessa tiedostossa (HTML-listakohta `#faq-15` + JSON-LD-lohko).

### 4. Visuaalinen ja interaktiivinen selain-QA (`1280×800` työpöytä & `390×844` mobiili)
- Suoritettiin paikallista HTTP-palvelinta (`python3 -m http.server 8765`, sammutettu testin jälkeen) vasten sisäänrakennetulla selaintyökalulla kaikilla 6 kielellä (`en`, `fi`, `sv`, `de`, `es`, `fr`):
  - **Kierros 1:** Paljasti PlusMinus-kortin TestFlight-painikkeen rivittymisen toiselle riville `fi`-, `sv`- ja `fr`-etusivuilla työpöydällä.
  - **Korjaus ja kierros 2:** CSS-säädön ja espanjan `Beta TestFlight` -tiivistyksen jälkeen kaikki 6 etusivua, WakeUp- ja PlusMinus-sivut läpäisivät tarkistuksen: **0 konsolivirhettä**, **0 epäonnistunutta verkkopyyntöä**, **0 rikkinäistä kuvaa**, **0 vaakasuuntaista ylivuotoa**, yksiriviset ja samalla korkeudella olevat etusivun CTA-painikkeet kaikilla 6 kielellä sekä toimivat WakeUp iPad-välilehti, kuvan suurennusikkuna (lightbox), alatunnisteen kielenvaihtaja ja UKK-ankkurilinkit.
  - *Huomio ajoituksesta:* Selain-QA tehtiin ennen viimeistä 1-merkin numerokorjausta (`5→1`) WakeUp UKK #15:ssä; kyseinen yksimerkkimuutos ei muuttanut tekstin pituutta ja validoitiin skriptillä sekä JSON-LD-parserilla.

---

## 9. Tunnetut rajoitteet, vahvistamattomat väittämät ja suorittamattomat tarkistukset

### Rajoitteet ja vahvistamattomat faktat

1. **iOS-sovellusten lähdekoodi ei ollut saatavilla tässä työtilassa:**
   - Työtilassa on vain verkkosivuston lähdekoodi (`lightfeet-apps.github.io`) sekä WakeUpin 6-kieliset kuvakaappaukset (`wakeup/images/`). Kummankaan iOS-sovelluksen Swift- tai `.xcstrings`-lähdekoodeja ei voitu tarkistaa.
   - **WakeUp:** Keskeiset UI-termit (*Dismiss/Ohita/Avfärda/Auslassen/Omitir/Ignorer*, pikasäätö, tauotus, kategoriat, omat äänet, yksityisyysasetus) pystyttiin varmentamaan 6-kielisistä kuvakaappauksista ja torkkuajan pituus (`1–30 min`) vahvistettiin suoraan omistajalta.
   - **PlusMinus (vahvistettava sovelluksen lähdekoodista):** PlusMinusilla ei ole kuvakaappauksia tässä repositoriossa. Kaikki PlusMinusin ominaisuusväittämät (mm. `Live`- ja `Plan`-näkymät, ruokabudjetin automaattinen mukautuminen, pankin CSV-tuonnin paikallinen toiminta ilman pankkiyhteyttä, nolla-analytiikka, kertamaksuhinta / ilmainen kokeilu sekä lokalisoidut UI-termit UKK-sivuilla) perustuvat yksinomaan tämän repositorion aiempaan `scripts/build_site.py` -sisältöön ja tietosuojaselosteisiin.
2. **Käyttöjärjestelmävaatimus (`iOS & iPadOS 26 or later`):**
   - Päivitys yhdenmukaisti sivuston aiemman ristiriidan (`26–27` vs. `26 or later`) ja hyväksyttiin toteutussuunnitelmassa, mutta todellista Xcode `IPHONEOS_DEPLOYMENT_TARGET`-asetusta ei voitu varmistaa sovellusten projekteista.
3. **Julkaisutilanne ja TestFlight-linkit:**
   - Linkit (`https://testflight.apple.com/join/KdkHfMKe`, `https://testflight.apple.com/join/YYQWnY7Z`) ja *"Coming to the App Store"* / avoin TestFlight-beta -tila säilytettiin ennallaan, mutta TestFlight-kutsujen live-saatavuutta ei testattu ulkoista verkkoa vasten.
4. **WakeUpin ranskankielinen kuvakaappaus (`wakeup/images/fr/iphone/01-dismiss.webp`):**
   - Kuvan sisään poltettu markkinointiteksti katkeaa kesken (*"Changement de programme ? Votre alarme"* — verbi *"s’adapte."* puuttuu). Kuvia ei muokattu tehtävän rajauksen mukaisesti.
5. **Tietosuojaselosteiden (`privacy.html`, 12 kpl) rajaus:**
   - Koska juridisia tietosuojaselosteita ei muokattu, niiden alatunnisteissa on edelleen sovelluskohtainen tekijänoikeus (`WakeUp © 2026` / `PlusMinus © 2026`) eikä niiden aktiivisessa kielilinkissä ole `aria-current="page"`-attribuuttia.
6. **Ei `AGENTS.md`-tiedostoa repositoriossa:**
   - Projektin juurihakemistossa ei ollut `AGENTS.md`-tiedostoa; projektikohtaiset ohjeet luettiin tiedostosta `README.md`.

### Suorittamattomat ulkoiset tarkistukset

- Live-tuotantoympäristön (`https://lightfeetapps.com`) GitHub Pages -julkaisu, HTTP/TLS-reititys ja indeksointi (muutoksia ei pushata eikä julkaista automaattisesti).
- Ulkoiset SEO- ja jakovalidoijat (Google Rich Results Test, Schema Markup Validator, Facebook Sharing Debugger, X Card Validator, LinkedIn Post Inspector, Google Search Console).
- Ulkoisten linkkien (`testflight.apple.com`, `mailto:`-osoitteet) live-tarkistus.
- Selain-QA:n uudelleenajo lopullisen 1-merkin WakeUp UKK #15 (`5→1`) -muutoksen jälkeen (varmennettu sen sijaan automaattisella Python- ja JSON-LD-tarkistuksella).

---

## 10. Jatkokehitysehdotukset tärkeysjärjestyksessä

1. **PlusMinusin lokalisoidut kuvakaappaukset ja `1200×630` Open Graph -kuvat (Korkea):** Etusivulla WakeUp-kortissa on kaksi kuvakaappausta, mutta PlusMinus-kortissa ei ole vielä kuvia (jättää ~320 px pystysuuntaista tyhjää tilaa työpöydällä). Dedikoidut `og:image`-kuvat Lightfeet Apps -etusivulle ja PlusMinusille parantavat linkkien esikatseluja sosiaalisessa mediassa.
2. **Ranskankielisen WakeUp-kuvakaappauksen korjaus (Korkea):** Generoi `wakeup/images/fr/iphone/01-dismiss.webp` uudelleen, jotta katkennut otsikko (*"Changement de programme ? Votre alarme"*) korjaantuu.
3. **Kevyt ylänavigaatio ja kielivalitsin sivun yläosaan (Keskitaso):** Nykyisin linkki Lightfeet Apps -etusivulle ja kielivalitsin ovat vasta alatunnisteessa; hillitty yläpalkki parantaa kansainvälisen ensikertalaisen navigoitavuutta erityisesti mobiilissa.
4. **WakeUp-sivujen hallinta yhteisestä datalähteestä (Matala):** Pitkällä aikavälillä 24 `wakeup/`-sivun siirtäminen `scripts/build_site.py`:n tai vastaavan generaattorin piiriin vähentää manuaalista synkronointiriskiä 6 kieliversion välillä.
5. **App Store -julkaisupäivitys (Ajankohtainen julkaisun yhteydessä):** Korvaa TestFlight-painikkeet ja *"Coming to the App Store"* -osiot virallisilla App Store -linkeillä sekä lisää `offers` / `downloadUrl` -kentät `MobileApplication` JSON-LD -tietoihin.
