# Záznamník

Nahrávejte zvuk i video z webových stránek přímo v prohlížeči. Zdarma, bez registrace a v soukromí.

## První záznam

1. V desktopovém Chromu nebo Edge otevřete stránku s videem a pozastavte ji.
2. V jiné kartě otevřete Záznamník. Zvolte zvuk nebo obraz se zvukem.
3. Pro první test nastavte v pokročilém nastavení limit 0,5 minuty.
4. Klikněte na **Vybrat kartu a nahrávat**, zvolte kartu s videem a povolte sdílení zvuku karty.
5. Spusťte video. Ukazatel zvuku by měl reagovat. Po skončení si zkontrolujte stažený WebM.

Aplikace nepoužívá mikrofon. Nahrávejte jen obsah, ke kterému máte oprávnění. Některé služby zachycení obsahu omezují.

## Dlouhé záznamy a obnova

- Limit 0 ponechá nahrávání bez pevného časového omezení. Hodina zvuku při 96 kb/s zabere přibližně 43 MB, s videem při 1,8 Mb/s celkem asi 853 MB. Skutečná velikost se liší.
- Během záznamu se data přibližně po pěti sekundách připisují do jediného pracovního WebM v OPFS. Zobrazená kvóta prohlížeče je odhad. Počítejte s místem i pro export. Při pomalém zápisu, nedostatku místa nebo chybě může záznam skončit dříve.
- Po přerušení otevřete Záznamník na stejné adrese ve stejném profilu a vyberte pracovní kopii. Obnovuje se uložená část. Konec může chybět a neuzavřený soubor nemusí jít přehrát všude. Vymazání dat webu, anonymní režim či uvolnění úložiště prohlížečem mohou kopie odstranit.
- Po běžném stažení zůstává pracovní kopie v prohlížeči. Po kontrole ji ručně smažte, zvlášť na sdíleném počítači. Volba **Uložit jako…** v podporovaném prohlížeči po dokončení zápisu a ověření velikosti pracovní kopii odstraní.
- Bez pracovní kopie se celý záznam hromadí v paměti. Používejte pouze pro krátké testy.
- Automatický začátek i konec se řídí hlasitostí. Ticho uvnitř přednášky může ukončit nahrávání. Zvuk začátku může být krátce oříznut. Na pozadí mohou časovače reagovat později.
- Volba **Zabránit automatickému zhasnutí obrazovky** funguje pouze při viditelné stránce. Po spuštění přehrávání se vraťte k Záznamníku a zkontrolujte úroveň zvuku. Pokud se přehrávání zastaví, zobrazte obě okna vedle sebe. Při návratu na kartu aplikace znovu požádá o udržení zapnuté obrazovky. Systém může požadavek odmítnout. Při delším záznamu doporučuji dočasně vypnout automatické uspávání počítače a po skončení obnovit původní nastavení.

## Přepis a soukromí

Zvuk se ukládá jako Opus, video jako VP8 s Opusem. Volitelný WAV má 16 kHz, mono a 16 bitů. Převod a experimentální přepis zpracovávají celé soubory v paměti do vstupní velikosti 500 MB. I menší soubor může překročit možnosti zařízení. Pro dlouhé přednášky preferujte samotný zvuk.

Přepis do češtiny, slovenštiny nebo angličtiny lze upravit a stáhnout jako TXT. Po spuštění přepisu se z jsDelivr a Hugging Face načítá Transformers.js 3.8.1, běhové prostředí a vícejazyčný Whisper Base (výchozí) nebo Tiny. Tyto služby uvidí síťový požadavek včetně IP adresy. Aplikace nahrávku nikam neposílá. Před použitím přepis ověřte.

## Nasazení

Cloudflare Pages • větev `main` • framework None • build `exit 0` • výstupní adresář `public` • kořen repozitáře beze změny. Bez proměnných prostředí a backendu. Doménu zaznamnik.manena.info připojte v Custom domains.

Pro lokální vývoj spusťte `python -m http.server 8000 --directory public` a otevřete http://localhost:8000. Na webu je nutné HTTPS. Při změnách statických souborů zvyšte verzi cache v public/sw.js. Pro přechod na novou verzi zavřete všechny karty aplikace až po uložení nahrávky.

Web lze v podporovaných prohlížečích instalovat jako PWA. Odkaz v zápatí vytvoří samostatné HTML se systémovým písmem bez nutnosti instalace. Pro načtení modelu počítejte s připojením. Úložiště místního souboru se může lišit od webu.

Písmo Inter je součástí webu včetně [licence SIL OFL](public/Inter-LICENSE.txt).

## Kontrola nasazení

V Cloudflare Pages otevřete **Deployments** a porovnejte krátký identifikátor produkčního commitu s posledním commitem na větvi `main`. Pokud se liší, ověřte přístup aplikace Cloudflare Workers & Pages k repozitáři `vmanena/zaznamnik` a automatické nasazování větve `main`.

Po úspěšném nasazení otevřete [produkční adresu Pages](https://zaznamnik.pages.dev/) v novém soukromém okně. Zkontrolujte, že se zobrazí tlačítko **Vybrat kartu a nahrávat**. Pro běžné nahrávání s možností obnovy používejte standardní okno.

## Automatické kontroly

[Kontroly Záznamníku](https://github.com/vmanena/zaznamnik/actions/workflows/kontroly.yml) se spouštějí při pushi, u pull requestů a ručně přes **Run workflow**. Běží nezávisle na Cloudflare Pages. Případná chyba sama nezastaví nasazení.

Kontroluje se syntaxe JavaScriptu a zvýšení čísla cache v `public/sw.js` při změně souborů v `public/`. Test v Chromiu používá generovaný tón a obraz místo výběru skutečné karty. Ověří oba režimy WebM, převod do WAV, obnovení pracovní kopie po zavření karty, dostupnost PWA bez připojení a nahrávání v offline HTML. Nestahuje model Whisper ani netestuje jeho přesnost.

Pro místní běh použijte Python 3.11 nebo novější, Node.js, Git a FFmpeg včetně ffprobe. V kořeni repozitáře s aktivním virtuálním prostředím spusťte:

```sh
python -m pip install playwright==1.55.0
python -m playwright install chromium
node --check public/app.js
node --check public/sw.js
python tests/cache.py
python tests/browser.py
```

Kontrola cache standardně porovnává pracovní strom s rodičem posledního commitu. Pro kontrolu dosud necommitovaných změn nastavte proměnnou prostředí `BASE` na `HEAD`.
