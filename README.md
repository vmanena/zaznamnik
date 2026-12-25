# Záznamník

Nahrávejte zvuk i video z webových stránek přímo v prohlížeči. Zdarma, bez registrace a v soukromí.

[Jak to funguje?](https://zaznamnik.manena.info/jak-to-funguje/)

## První záznam

1. V Chromu nebo Edge na počítači si v nové kartě nebo okně otevřete stránku, kterou chcete nahrávat. Přehrávání pozastavte.
2. Vraťte se do Záznamníku. Zvolte zvuk nebo obraz se zvukem.
3. Pro první test nastavte v pokročilém nastavení limit 0,5 minuty.
4. Klikněte na **Vybrat kartu a nahrávat**, zvolte kartu s videem a povolte sdílení zvuku karty.
5. Spusťte video. Ukazatel zvuku by měl reagovat. Po skončení si zkontrolujte stažený WebM.

Aplikace nepoužívá mikrofon. Nahrávejte jen obsah, ke kterému máte oprávnění. Některé služby zachycení obsahu omezují.

## Dlouhé záznamy a obnova

- Limit 0 ponechá nahrávání bez pevného časového omezení. Hodina zvuku při 96 kb/s zabere přibližně 43 MB, v režimu **Úsporný zvuk pro řeč** při 32 kb/s asi 14 MB, s videem při 1,8 Mb/s celkem asi 853 MB. Skutečná velikost se liší.
- Během záznamu se data přibližně po pěti sekundách připisují do jediného pracovního WebM v OPFS. Zobrazená kvóta prohlížeče je odhad. Počítejte s místem i pro export. Při pomalém zápisu, nedostatku místa nebo chybě může záznam skončit dříve.
- Po přerušení otevřete Záznamník na stejné adrese ve stejném profilu a vyberte pracovní kopii. Obnovuje se uložená část. Konec může chybět a neuzavřený soubor nemusí jít přehrát všude. Vymazání dat webu, anonymní režim či uvolnění úložiště prohlížečem mohou kopie odstranit.
- Po běžném stažení zůstává pracovní kopie v prohlížeči. Po kontrole ji ručně smažte, zvlášť na sdíleném počítači. Volba **Uložit jako…** v podporovaném prohlížeči po dokončení zápisu a ověření velikosti pracovní kopii odstraní.
- Bez pracovní kopie se celý záznam hromadí v paměti. Používejte pouze pro krátké testy.
- Automatický začátek i konec se řídí hlasitostí. Ticho uvnitř přednášky může ukončit nahrávání. Zvuk začátku může být krátce oříznut. Na pozadí mohou časovače reagovat později.
- Volba **Zabránit automatickému zhasnutí obrazovky** funguje pouze při viditelné stránce. Po spuštění přehrávání se vraťte k Záznamníku a zkontrolujte úroveň zvuku. Pokud se přehrávání zastaví, zobrazte obě okna vedle sebe. Při návratu na kartu aplikace znovu požádá o udržení zapnuté obrazovky. Systém může požadavek odmítnout. Při delším záznamu doporučuji dočasně vypnout automatické uspávání počítače a po skončení obnovit původní nastavení.

## Formáty a soukromí

Zvuk se ukládá jako Opus, video jako VP8 s Opusem. Volitelný převod do WAV (mono, 16 kHz, 16 bitů, asi 115 MB za hodinu) zpracovává celý soubor v paměti. Vstup může mít nejvýše 500 MB. U delších nahrávek si nejprve uložte WebM.

Záznamník zpracovává nahrávky přímo v prohlížeči a nikam je neodesílá. Na sdíleném počítači po kontrole staženého souboru smažte pracovní kopii a zkontrolujte složku se staženými soubory.

## Nasazení

Cloudflare Pages • větev `main` • framework None • build `exit 0` • výstupní adresář `public` • kořen repozitáře beze změny. Bez proměnných prostředí a backendu. Doménu zaznamnik.manena.info připojte v Custom domains.

Pro lokální vývoj spusťte `python -m http.server 8000 --directory public` a otevřete http://localhost:8000. Na webu je nutné HTTPS. Při změnách statických souborů zvyšte verzi cache v public/sw.js. Pro přechod na novou verzi zavřete všechny karty aplikace až po uložení nahrávky.

Web lze v podporovaných prohlížečích instalovat jako PWA. Odkaz v zápatí vytvoří samostatné HTML se systémovým písmem bez nutnosti instalace. Úložiště místního souboru se může lišit od webu.

Písmo Inter je součástí webu včetně [licence SIL OFL](public/Inter-LICENSE.txt).

## Kontrola nasazení

V Cloudflare Pages otevřete **Deployments** a porovnejte krátký identifikátor produkčního commitu s posledním commitem na větvi `main`. Pokud se liší, ověřte přístup aplikace Cloudflare Workers & Pages k repozitáři `vmanena/zaznamnik` a automatické nasazování větve `main`.

Po úspěšném nasazení otevřete [produkční adresu Pages](https://zaznamnik.pages.dev/) v novém soukromém okně. Zkontrolujte, že se zobrazí tlačítko **Vybrat kartu a nahrávat**. Pro běžné nahrávání s možností obnovy používejte standardní okno.

## Automatické kontroly

[Kontroly Záznamníku](https://github.com/vmanena/zaznamnik/actions/workflows/kontroly.yml) se spouštějí při pushi, u pull requestů a ručně přes **Run workflow**. Běží nezávisle na Cloudflare Pages. Případná chyba sama nezastaví nasazení.

Kontroluje se syntaxe JavaScriptu a zvýšení čísla cache v `public/sw.js` při změně souborů v `public/`. Test v Chromiu používá generovaný tón a obraz místo výběru skutečné karty. Ověří oba režimy WebM, převod do WAV, obnovení pracovní kopie po zavření karty, dostupnost PWA bez připojení a nahrávání v offline HTML.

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
