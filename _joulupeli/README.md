# Tähden jäljillä · Following the Star

[Avaa jouluvisa](https://lightfeetapps.com/christmas-quiz/). Jokainen seurue voi luoda oman pelin. Kirjautumista tai yhteistä salasanaa ei tarvita.

Vanha osoite `/joulupeli/` ohjaa uuteen osoitteeseen ja säilyttää QR-linkin pelikoodin.

## Peli-ilta

1. Avaa peli tietokoneella, valitse **Luo peli** ja näytä ruutu kaikille. Käyttäkää yhtä puhelinta tiimiä kohti. Vetäjäkin voi osallistua oman tiiminsä puhelimella.
2. Skannaa puhelimella pelin QR-koodi tai avaa pelisivu ja kirjoita kuusinumeroinen pelikoodi. Anna tiimille lempinimi. Vältä henkilötietoja.
3. Tarkista tiimien nimet ääneen ja hyväksy vain tutut tiimit. Valitse **Aloita peli**. Liittyminen sulkeutuu ja hyväksymättömät pyynnöt raukeavat.
4. Jokainen laite voi vaihtaa kieltä painikkeilla **FI** ja **EN**. Valittu vaihtoehto, lukitus ja pisteet säilyvät. Keskustelkaa yhdessä ja lukitkaa yksi neljästä vaihtoehdosta. Nopeus ei vaikuta pisteisiin.
5. Kun kaikki ovat vastanneet, näette oikean vastauksen, selityksen, raamatunkohdan ja pisteen saaneet tiimit. Kymmenennen kysymyksen jälkeen vetäjä voi avata juontovinkin yhteiselle näytölle. Vetäjä siirtyy seuraavaan kysymykseen.
6. Oikeasta vastauksesta saa yhden pisteen. Enimmäistulos on 15 ja tasapisteillä sijoitus jaetaan. **Sulje peli** poistaa kyseisen huoneen, tiimit ja tulokset.

## Keskeytykset

Verkkopeliin voi palata avaamalla sivun samalla laitteella ja samassa selainprofiilissa. Yhdessä profiilissa on yksi rooli, myös eri välilehdillä. Älä tyhjennä sivuston tietoja kesken pelin. Yksityinen selaus voi hävittää istunnon ikkunoiden sulkeutuessa.

Yhteyskatkon jälkeen peli hakee tilanteen automaattisesti. Tarvittaessa päivitä sivu. Vetäjä voi odottaa, ohittaa yksittäisen tehtävän tiimin valikosta tai poistaa tiimin. Aiemmin lukittu vastaus lasketaan yhteyskatkosta huolimatta. Poistuminen vie tiimin pisteet eikä käynnistyneeseen peliin pääse takaisin uutena tiiminä.

Huone vanhenee kuusi tuntia luomisesta. Vanhentuneet huoneet siivotaan uuden pelin luonnin yhteydessä. Supabase Authin anonyymit käyttäjätietueet jäävät projektiin ja ne voidaan siivota erikseen.

## Paikallinen harjoittelu ja testaus

Säilytä yksityinen varmuuskopio tiedostosta `private/cards-v2.json`. Git ohittaa koko `private/`-kansion, joten tuore klooni tarvitsee kysymyspankin erikseen. Älä jaa koko tietovarastoa tiedostopalvelimella.

- Macilla **Pelaa.command** käynnistää harjoituspelin osoitteessa [127.0.0.1](http://127.0.0.1:4321/christmas-quiz/). Pidä pääteikkuna auki. Lopeta painamalla Control+C. Käytä luotettua kotiverkkoa, sillä liikenne kulkee salaamattomana. Puhelimet tarvitsevat yhteyden vetäjän koneeseen. Pelin voi luoda vain vetäjän koneen paikallisosoitteessa.
- Aja tämän kansion sisällä `npm ci` ja `npm start` yhden koneen harjoitteluun. Avaa [harjoituspeli](http://127.0.0.1:4318/christmas-quiz/) ja tiimeille omat uudet välilehdet. Harjoittelussa tunniste on välilehtikohtainen. PGlite-tietokanta tyhjenee palvelimen sulkeutuessa. Raamattuviitteiden avaaminen vaatii internetin.
- `npm test` testaa pelisäännöt ja käyttöoikeudet. `npm run test:load` simuloi paikallisesti viisi ja kymmenen huonetta, joissa on vetäjä ja kolme tiimiä. Ajat eivät sisällä verkkoliikennettä. Testattu Node.js-versiolla 26.

## Supabase ja GitHub Pages

1. Ota [anonyymit istunnot](https://supabase.com/docs/guides/auth/auth-anonymous) käyttöön Supabasessa. V2 käyttää niitä sekä vetäjille että tiimeille. GitHub OAuthia ei tarvita. Tarkista projektin tila ja käyttörajat ennen peli-iltaa.
2. Suorita `npm run build:install` ja aja syntyvä yksityinen `private/install-v2.sql` Supabasen SQL Editorissa pelien välissä. Se yhdistää tiedoston `game-v2.sql` ja 15 kaksikielistä kysymystä. Älä julkaise asennustiedostoa. Pidä `joulu`-skeema yksityisenä. Tarkista, että `select public.joulupeli_v2_ready()` palauttaa arvon `true` ja `public.joulu_signal_v2` kuuluu julkaisuun `supabase_realtime`.
3. Aseta tiedostoon `../christmas-quiz/config.js` projektin URL ja julkinen [publishable key](https://supabase.com/docs/guides/getting-started/api-keys). Palvelinavaimet ja salaisuudet eivät kuulu selaimeen. Selaimet saavat Realtime-ilmoituksia ja hakevat oman pelitilanteensa myös säännöllisesti. Palvelin tarkistaa roolin, hyväksynnän ja huoneen. Huoneeseen mahtuu 24 tiimiä odottavat pyynnöt mukaan lukien. Istunto saa yrittää minuutissa neljä kertaa luontia ja kahdeksan kertaa liittymistä.
4. Testaa erillisillä selainprofiileilla. Komento `python3 -m http.server 4322 --bind 127.0.0.1 --directory ../christmas-quiz` jakaa vain käyttöliittymän [esikatseluun](http://127.0.0.1:4322/). Esikatselu käyttää määritettyä Supabase-projektia. Testaa kaksi samanaikaista huonetta, molemmat kielet, QR-koodi, hyväksyntä, paluu peliin, lukitus ja tulokset. Sulje omat testihuoneet.
5. Julkaise käyttöliittymä GitHub Pagesiin ja tarkista verkkoversio. Vain päivityksessä vanhasta yhden huoneen versiosta aja lopuksi `cutover.sql`, kun vanha peli on päättynyt. Se estää vanhaa sivua luomasta uutta peliä ja pyytää päivittämään sivun.
6. Jos vanha versio on yhä asennettuna, palautuksen voi käynnistää komennolla `update joulu.settings_v2 set enabled=false where singleton`. Uusien v2-pelien luonti pysähtyy. Aktiivisia v2-pelejä voi jatkaa. Muut selaimet saavat päivityksessä vanhan käyttöliittymän, joka edellyttää aiempaa GitHub-kirjautumista ja vetäjäasetuksia. Käynnistä v2 uudelleen vanhojen pelien päätyttyä asettamalla `enabled=true`.

## Lähteet ja riippuvuudet

Kysymykset ja selitykset perustuvat pelinvetäjän toimittamaan aineistoon. Jaeviitteet linkittävät valitun kielen mukaan käännökseen [Raamattu Kansalle 2012](https://www.bible.com/fi/versions/1745) tai [New King James Version](https://www.bible.com/versions/114).

Kuvitus on luotu ImageGenillä hyväksytyn Betlehemin yö -luonnoksen pohjalta. Selaimessa käytetään Supabase JS 2.120.1 -kirjaston UMD-julkaisua, jonka loppuun on lisätty ES-moduulivienti, qrcode-generator 2.0.4 -kirjastoa sekä Alegreya- ja Nunito Sans -fontteja. Lisenssit ovat `../christmas-quiz/vendor/`-kansiossa.
