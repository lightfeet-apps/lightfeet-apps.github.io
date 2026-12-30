# Raamattuvisat · Bible Quizzes

[Valitse visa](https://lightfeetapps.com/bible-quiz/) tai [avaa Tähden jäljillä](https://lightfeetapps.com/bible-quiz/christmas/). Jokainen seurue voi luoda oman pelin. Kirjautumista tai yhteistä salasanaa ei tarvita.

Vanhat osoitteet `/joulupeli/` ja `/christmas-quiz/` ohjaavat suoraan jouluvisaan ja säilyttävät QR-linkin pelikoodin. Kummankin ohjaussivu kuuluu julkaisuun.

## Peli-ilta

1. Valitse visa tietokoneella, paina **Luo peli** ja näytä ruutu kaikille. Käyttäkää yhtä puhelinta tiimiä kohti. Vetäjäkin voi osallistua oman tiiminsä puhelimella.
2. Skannaa puhelimella pelin QR-koodi tai avaa pelisivu ja kirjoita kuusinumeroinen pelikoodi. Anna tiimille lempinimi. Vältä henkilötietoja.
3. Tarkista tiimien nimet ääneen ja hyväksy vain tutut tiimit. Valitse **Aloita peli**. Liittyminen sulkeutuu ja hyväksymättömät pyynnöt raukeavat.
4. Kaksikielisissä visoissa jokainen laite voi vaihtaa kieltä painikkeilla **FI** ja **EN**. Valittu vaihtoehto, lukitus ja pisteet säilyvät. Keskustelkaa yhdessä ja lukitkaa yksi neljästä vaihtoehdosta. Nopeus ei vaikuta pisteisiin.
5. Kun kaikki ovat vastanneet, näette oikean vastauksen, selityksen, raamatunkohdan ja pisteen saaneet tiimit. Tähden jäljillä -visan kymmenennen kysymyksen jälkeen vetäjä voi avata juontovinkin yhteiselle näytölle. Vetäjä siirtyy seuraavaan kysymykseen.
6. Oikeasta vastauksesta saa yhden pisteen. Joulu- ja pääsiäisvisan enimmäistulos on 15 ja tasapisteillä sijoitus jaetaan. **Sulje peli** poistaa kyseisen huoneen, tiimit ja tulokset.

## Keskeytykset

Verkkopeliin voi palata avaamalla sivun samalla laitteella ja samassa selainprofiilissa. Yhdessä profiilissa on yksi rooli, myös eri välilehdillä. Älä tyhjennä sivuston tietoja kesken pelin. Yksityinen selaus voi hävittää istunnon ikkunoiden sulkeutuessa.

Yhteyskatkon jälkeen peli hakee tilanteen automaattisesti. Tarvittaessa päivitä sivu. Vetäjä voi odottaa, ohittaa yksittäisen tehtävän tiimin valikosta tai poistaa tiimin. Aiemmin lukittu vastaus lasketaan yhteyskatkosta huolimatta. Poistuminen vie tiimin pisteet eikä käynnistyneeseen peliin pääse takaisin uutena tiiminä.

Kaikilla visoilla on yhteensä 20 huonepaikkaa. Kun raja tulee vastaan, yritä myöhemmin uudelleen. Huone vanhenee kuuden tunnin kuluttua luomisesta. Ennen pelin alkua aula sulkeutuu 30 minuutin toimettomuuden jälkeen. Tiimin liittyminen, poistuminen tai vetäjän tekemä tiimimuutos käynnistää aulan 30 minuutin ajan alusta. Selaimen automaattinen päivitys ei jatka aikaa. Vanhentuneet paikat vapautuvat heti. Tietokanta siivoaa vanhentuneet rivit uuden pelin luonnin yhteydessä ja päivittäin.

## Paikallinen harjoittelu ja testaus

Säilytä yksityiset varmuuskopiot tiedostoista `private/cards-v2.json` ja `private/easter.json`. Git ohittaa koko `private/`-kansion, joten tuore klooni tarvitsee kysymyspankin erikseen. Älä jaa koko tietovarastoa tiedostopalvelimella.

- Macilla **Pelaa.command** käynnistää harjoituspelin osoitteessa [127.0.0.1](http://127.0.0.1:4321/bible-quiz/). Pidä pääteikkuna auki. Lopeta painamalla Control+C. Käytä luotettua kotiverkkoa, sillä liikenne kulkee salaamattomana. Puhelimet tarvitsevat yhteyden vetäjän koneeseen. Pelin voi luoda vain vetäjän koneen paikallisosoitteessa.
- Aja tämän kansion sisällä `npm ci` ja `npm start` yhden koneen harjoitteluun. Avaa [harjoituspeli](http://127.0.0.1:4318/bible-quiz/) ja tiimeille omat uudet välilehdet. Harjoittelussa tunniste on välilehtikohtainen. PGlite-tietokanta tyhjenee palvelimen sulkeutuessa. Raamattuviitteiden avaaminen vaatii internetin.
- `npm test` testaa pelisäännöt ja käyttöoikeudet. `npm run test:load` simuloi paikallisesti viisi ja kymmenen huonetta, joissa on vetäjä ja kolme tiimiä. Ajat eivät sisällä verkkoliikennettä. Testattu Node.js-versiolla 26.

## Pääsiäisvisa

[Hän ei ole täällä](https://lightfeetapps.com/bible-quiz/easter/) ja [He Is Not Here](https://lightfeetapps.com/bible-quiz/en/easter/) käyttävät samaa huonetta ja vastausavainta. Tiedoston `private/easter.json` jokaisessa kysymyksessä on `fi`- ja `en`-kentät. Viimeisen kysymyksen `extra` sisältää kolme erillistä lisäviitettä kummallakin kielellä.

## Uuden visan lisääminen

- `../bible-quiz/catalog.mjs` sisältää julkiset nimet, kuvat, keston, kysymysmäärän ja osioiden viimeiset kysymysnumerot. Valikko näyttää pelilinkin vain niillä kielillä, jotka on lueteltu visan `languages`-kentässä.
- Lisää visalle molemmilla kielillä myös `topic` (kysymysmäärän perään tuleva teksti) ja `searchDescription` (hakutuloksen kuvaus). Aja projektin juuresta `node _joulupeli/build-pages.mjs`. Se tuottaa molemmat valikot sekä pelattavien visojen HTML-sivut osoitteisiin `/bible-quiz/<tunnus>/` ja `/bible-quiz/en/<tunnus>/`. Muokkaa sivupohjia generaattorissa.
- Lisää uuden pelattavan visan polku tiedoston `scripts/build_site.py` funktioon `build_sitemap`, päivitä muuttuneiden sivujen päivämäärät ja aja `python3 scripts/build_site.py`. Jätä uudelleenohjaukset ja pelikohtaiset kutsut pois sivukartasta. QR-koodit käyttävät muotoa `#peli=123456`. Myös vanhat `?peli=123456`-kutsut toimivat.
- Lisää yksityinen kysymyssarja tiedostoon `private/<tunnus>.json`. Jouluvisan alkuperäinen tiedosto on edelleen `private/cards-v2.json`. Pidä yhteinen oikea vastaus ja samat vaihtoehtojen järjestykset molemmissa kielissä. Aseta `playable: true` kun kaikki `languages`-kentässä mainitut kieliversiot ovat valmiit testiin.
- Asennus rakentaa jokaiselle pelattavalle visalle oman kysymyssarjan. Asenna se ensin tietokantaan. Varmista ennen julkaisua, että tunnus ja kysymysmäärä täsmäävät. Valikon näkyvyys ei poista jo asennettuja kysymyksiä. Asennus ei poista ylimääräisiä rivejä, jos lyhennät sarjaa.
- Tietokannan vanhat nimet ja selaimen istuntoavaimet säilyvät yhteensopivuuden vuoksi. Huoneen `quiz` määrää kysymykset ja `total` niiden määrän. Vanhoilla selaimilla oletuksena on `christmas`. Jokainen pelikoodi kuuluu yhteen huoneeseen.

## Supabase ja GitHub Pages

1. Ota [anonyymit istunnot](https://supabase.com/docs/guides/auth/auth-anonymous) käyttöön Supabasessa. Peli käyttää niitä sekä vetäjille että tiimeille. Tarkista projektin tila ja käyttörajat ennen peli-iltaa.
2. Suorita `npm run build:install` ja aja syntyvä yksityinen `private/install-v2.sql` Supabasen SQL Editorissa pelien välissä. Se yhdistää tiedoston `game-v2.sql` ja pelattavien visojen kaksikieliset kysymyssarjat. Älä julkaise asennustiedostoa. Pidä `joulu`-skeema yksityisenä. Tarkista, että jouluvisan `select public.joulupeli_v2_ready()` palauttaa arvon `true` ja `public.joulu_signal_v2` kuuluu julkaisuun `supabase_realtime`.
3. Aseta tiedostoon `../bible-quiz/config.js` projektin URL ja julkinen [publishable key](https://supabase.com/docs/guides/getting-started/api-keys). Palvelinavaimet ja salaisuudet eivät kuulu selaimeen. Selaimet saavat Realtime-ilmoituksia ja hakevat oman pelitilanteensa myös säännöllisesti. Palvelin tarkistaa roolin, hyväksynnän ja huoneen. Huoneeseen mahtuu 8 tiimiä odottavat pyynnöt mukaan lukien. Istunto saa yrittää minuutissa neljä kertaa luontia ja kahdeksan kertaa liittymistä.
4. Testaa erillisillä selainprofiileilla. Komento `python3 -m http.server 4322 --bind 127.0.0.1 --directory ../bible-quiz` jakaa vain käyttöliittymän [esikatseluun](http://127.0.0.1:4322/). Esikatselu käyttää määritettyä Supabase-projektia. Testaa kaksi samanaikaista huonetta, molemmat kielet, QR-koodi, hyväksyntä, paluu peliin, lukitus ja tulokset. Sulje omat testihuoneet.
5. Julkaise käyttöliittymä GitHub Pagesiin ja tarkista verkkoversio. Varmista myös, että vanha osoite välittää pelikoodin uuteen osoitteeseen.
6. Voit keskeyttää uusien pelien luonnin komennolla `update joulu.settings_v2 set enabled=false where singleton`. Käynnissä olevia pelejä voi jatkaa. Salli uusien pelien luonti uudelleen komennolla `update joulu.settings_v2 set enabled=true where singleton`.

## Ylläpito ja seuranta

Käytä visoille omaa Supabase-projektia. Asennus ajastaa [Supabase Cronilla](https://supabase.com/docs/guides/cron) tehtävän `bible-quiz-maintenance` päivittäin kello 03.15 UTC. Tehtävä poistaa koko projektin vähintään 30 päivää käyttämättömät anonyymit Auth-tilit. Se tarkistaa tilin ja istuntojen aikaleimat sekä pelijäsenyydet. Pysyvät tilit säilyvät. Pelkällä paikallisella harjoituspalvelimella ei ole Auth-tilejä eikä ajastusta.

Suorita seuraavat kyselyt ylläpitäjänä Supabasen SQL Editorissa. Tilastot kattavat kaikki visat yhteensä ja sisältävät myös testipelit. Liittymiset ovat onnistuneita liittymispyyntöjä. Tilastoihin tallentuvat vain päivä, tapahtumalaji ja lukumäärä. Yli 90 päivää vanhat tilastot poistuvat päivittäisessä siivouksessa.

```sql
select count(*) as active_rooms from joulu.rooms_v2 r where joulu.open_v2(r);

select day_utc, event, amount from joulu.usage_v2
order by day_utc desc, event;

select j.active, j.schedule, d.start_time, d.status
from cron.job j left join cron.job_run_details d using (jobid)
where j.jobname='bible-quiz-maintenance'
order by d.start_time desc limit 7;
```

`created`, `joined`, `started` ja `finished` kuvaavat huoneen luontia, liittymistä, pelin alkua ja palkintokorokkeelle siirtymistä. `room_limit` ja `team_limit` kertovat täyden kapasiteetin takia estetyistä yrityksistä. `anonymous_removed` kertoo siivottujen käyttäjätilien määrän. Tarkista lisäksi Supabasen Usage-näkymästä yhteydet ja tiedonsiirto.

## Turnstile

Luo [Cloudflare Turnstile](https://developers.cloudflare.com/turnstile/get-started/) -varmennus verkkotunnukselle `lightfeetapps.com`. Vie vain julkinen Site Key tiedoston `../bible-quiz/config.js` asetukseen `turnstileSiteKey`. Arvo `null` jättää varmennuksen pois käytöstä selaimessa. Julkaise selaintuki ennen [Supabase Authin CAPTCHA-asetuksen](https://supabase.com/docs/guides/auth/auth-captcha) aktivointia. Aseta Secret Key vain Supabasen hallintapaneeliin. Testaa uusi vetäjä ja tiimi eri selainprofiileissa. Supabase tarkistaa varmennuksen uuden anonyymin istunnon luonnissa. Paikallinen harjoituspalvelin toimii ilman Cloudflarea.

## Lähteet ja riippuvuudet

Kysymykset ja selitykset perustuvat pelinvetäjän toimittamaan aineistoon. Jaeviitteet linkittävät valitun kielen mukaan käännökseen [Raamattu Kansalle 2012](https://www.bible.com/fi/versions/1745) tai [New King James Version](https://www.bible.com/versions/114).

Betlehemin yö ja pääsiäisaamun kuvitus on tehty sisäänrakennetulla ImageGen-työkalulla. [Pääsiäiskuvan ohje](kuvitus.md). Selaimessa käytetään Supabase JS 2.120.1 -kirjaston UMD-julkaisua, jonka loppuun on lisätty ES-moduulivienti, qrcode-generator 2.0.4 -kirjastoa sekä Alegreya- ja Nunito Sans -fontteja. Lisenssit ovat `../bible-quiz/vendor/`-kansiossa.
