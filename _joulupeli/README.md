# Tähden jäljillä

## Peli tällä Macilla

Avaa Finderissa **Pelaa.command** ja pidä pääteikkuna auki. Käytä luotettua kodin Wi-Fi-verkkoa. Vetäjän kone ja puhelimet tarvitsevat yhteyden toisiinsa. Mahdollinen vierasverkon laite-eristys estää sen. Käynnistin tarvitsee Node.js:n (testattu versiolla 26) ja avaa selaimeen osoitteen http://127.0.0.1:4321/joulupeli/.

1. Valitse **Pelinvetäjä** ja **Luo peli**. Näytä tietokoneen kuva televisiossa.
2. Skannaa puhelimilla QR-koodi. Jos käytät numeroita, avaa puhelimella ruudun osoite ja anna koodi sekä tiimin lempinimi. Älä käytä pelaajien henkilötietoja.
3. Tarkista tiimien nimet ääneen ja hyväksy vain tutut tiimit. Valitse **Aloita peli**. Liittyminen sulkeutuu.
4. Tiimit keskustelevat jokaisesta kysymyksestä ja lukitsevat yhteisen vastauksensa. Kun kaikki lukitsevat, vetäjä voi lukea selityksen ja jatkaa seuraavaan tehtävään.
5. Jos yhteys katkeaa, pidä sama välilehti auki tai lataa se uudelleen. Tiimin vieressä olevasta valikosta voit ohittaa tehtävän tiimin osalta tai poistaa tiimin. Aiemmin lukittu vastaus lasketaan, vaikka yhteys katkeaisi.
6. Sulje peli vasta tulosten katselun jälkeen. Pysäytä palvelin pääteikkunassa painamalla Control+C.

Harjoituspeli toimii verkkoyhteyden osalta paikallisesti ja käyttää salaamatonta HTTP:tä. Se tunnistaa vetäjän tietokoneen paikallisen osoitteen perusteella. Ainoastaan kyseisen koneen selain voi ottaa vetäjän roolin. Tietokanta on muistissa ja tyhjenee palvelimen sulkeutuessa. Raamattuviitteiden avaaminen verkossa vaatii internetin.

## Pelin kulku

Pelin 15 kysymystä muodostavat yhden joulukertomuksen. Kussakin tehtävässä on neljä vaihtoehtoa ja yksi oikea vastaus. Oikeasta vastauksesta saa yhden pisteen. Enimmäispistemäärä on 15 ja tasapisteillä sijoitus jaetaan.

Lue tarvittaessa johdanto, kysymys ja vaihtoehdot ääneen. Kun kaikki tiimit ovat lukinneet vastauksensa, peli näyttää oikean vastauksen, selityksen ja linkin Raamattu Kansalle -käännökseen. Kymmenennen vastauksen kohdalla voit avata **Juontovinkin** ennen seuraavaa kysymystä. Vinkki avautuu pelinvetäjän näytölle, joten se näkyy myös sitä seuraaville pelaajille.

Kun pelin tiedostot päivittyvät, käynnistä paikallinen palvelin uudelleen pelien välissä ja päivitä selaimet. Päivitä Supabase suorittamalla ensin `game.sql` ja sitten `private/cards.sql` ennen uuden käyttöliittymän julkaisua.

## Tiedostot

- `../joulupeli/` on GitHub Pagesiin tarkoitettu staattinen käyttöliittymä. Peli käyttää paikallisia fontteja.
- `game.sql` sisältää pelin säännöt, käyttöoikeudet ja Supabase Realtime -ilmoitukset.
- `private/cards.sql` sisältää yksityiset tehtävät, vastaukset ja jaeviitteet. **Säilytä siitä oma yksityinen varmuuskopio.** Git jättää kansion tarkoituksella pois, joten tuore klooni tarvitsee sen erikseen. Älä tarjoa tietovaraston juurta tavallisella tiedostopalvelimella.
- `local.mjs`, `server.mjs` ja `test.mjs` ajavat samaa SQL-logiikkaa paikallisessa PGlite-tietokannassa. Testit voi ajaa tästä kansiosta komennoilla `npm ci` ja `npm test`. Pelkkään yhden koneen testiin sopii `npm start`. Avaa yksi välilehti vetäjälle ja erilliset uudet välilehdet tiimeille.

## Verkkoversion käyttöönotto

1. Käytä erillistä Supabase-projektia. Suorita SQL Editorissa ensin `game.sql` ja sitten paikallinen `private/cards.sql`. Säilytä joulu-skeema yksityisenä. Tarkista että `public.joulu_signal` on mukana supabase_realtime-julkaisussa. Realtime välittää ilmoituksia, ja selaimet hakevat tilanteen myös säännöllisesti uudelleen.
2. Ota [anonyymit istunnot](https://supabase.com/docs/guides/auth/auth-anonymous) käyttöön tiimeille ja [GitHub OAuth](https://supabase.com/docs/guides/auth/social-sign-in/auth-github) vetäjälle. Aseta GitHubin OAuth-sovelluksen callback-osoitteeksi Supabasen näyttämä osoite. OAuth-salaisuus kuuluu vain Supabaseen. Lisää [sallittuihin paluuosoitteisiin](https://supabase.com/docs/guides/auth/redirect-urls) `https://lightfeetapps.com/joulupeli/` ja testausta varten väliaikaisesti paikallisen staattisen esikatselun tarkka osoite.
3. Aseta `../joulupeli/config.js`-tiedostoon projektin URL ja julkinen [publishable key](https://supabase.com/docs/guides/getting-started/api-keys). Älä tallenna service_role-avainta, salasanoja tai muita salaisuuksia julkaistaviin tiedostoihin.
4. Testaa ennen julkaisua staattisella palvelimella, joka jakaa ainoastaan `joulupeli/`-kansion. Esimerkiksi `python3 -m http.server 4322 --bind 127.0.0.1 --directory ../joulupeli` palvelee osoitteessa `http://127.0.0.1:4322/`. Käynnistimen lähiverkkoversio käyttää erillistä harjoitustietokantaa.
5. Kirjaudu kerran GitHubilla esikatselussa. Aluksi oikeuksia ei ole. Tarkista Supabasen Authentication → Users -näkymässä oikean GitHub-käyttäjän oma Supabase UUID. Lisää vain se komennolla `insert into joulu.owner(id) values ('TARKISTETTU-UUID')`. Lataa peli uudelleen. Pelkkä GitHub-kirjautuminen ei luo vetäjän oikeuksia.
6. Varmista vetäjä, kolmen tiimin hyväksyntä, hylätyn käyttäjän pääsyn esto, lukitus ja tulokset ennen julkaisua. Julkaise GitHub Pagesin normaalilla menetelmällä ja tarkista kirjautuminen sekä QR-koodin kohde osoitteessa `https://lightfeetapps.com/joulupeli/`. Poista väliaikainen paluuosoite.
7. Tarkista [maksuttoman projektin tila](https://supabase.com/pricing) ennen peli-iltaa ja herätä se tarvittaessa. Sulje peli lopuksi, jolloin tiiminimet ja pisteet poistuvat. Supabase Authin anonyymit käyttäjätietueet jäävät projektiin ja ne voidaan siivota erikseen. Pelihuone sulkeutuu kuudessa tunnissa, ja uuden pelin luonti tyhjentää edellisen pelin tiedot.

## Lähteet ja riippuvuudet

Kysymykset, vastaukset ja selitykset ovat pelinvetäjän toimittamasta aineistosta. Pelin jaeviitteet linkittävät [Raamattu Kansalle -käännökseen](https://www.bible.com/fi/versions/1745) (© 2012 Raamattu Kansalle ry). [Yhdistyksen ohje](https://raamattukansalle.fi/rk-raamattu/) koskee suoria lainauksia.

Kuvitus on luotu ImageGenillä hyväksytyn Betlehemin yö -luonnoksen pohjalta. Selaimessa käytetään Supabase JS 2.120.1 -kirjaston UMD-julkaisua, jonka loppuun on lisätty ES-moduulivienti, qrcode-generator 2.0.4 -kirjastoa sekä Alegreya- ja Nunito Sans -fontteja. Lisenssit ovat `../joulupeli/vendor/`-kansiossa.
