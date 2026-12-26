# Záznamník

Nahrávejte zvuk i video z webových stránek přímo v prohlížeči. Zdarma, bez registrace a instalace. Nahrávky zůstávají u vás.

Pro přednášky a školení můžete nahrávat jen zvuk a [pořizovat klíčové snímky obrazu do PDF](#gemini-notebook-a-další-nástroje-ai-ke-zpracování-záznamů) pro Gemini Notebook a další nástroje AI.

[**Spustit Záznamník**](https://zaznamnik.manena.info/) · [Jak to funguje?](https://zaznamnik.manena.info/jak-to-funguje/)

Na stránce [Jak to funguje?](https://zaznamnik.manena.info/jak-to-funguje/#ukazka) najdete krátkou animovanou ukázku nahrávání přednášky se zvukovou detekcí a automatickými snímky.

## Propagační materiály

Chcete Záznamník doporučit dalším lidem? Na samostatné stránce [**Propagace Záznamníku**](https://zaznamnik.manena.info/propagace/) najdete propagační materiály, které můžete volně sdílet, například na sociálních sítích. Videa lze přehrát přímo na stránce nebo stáhnout jako MP4, a to i z mobilního zařízení.

Stránka slouží jako samostatné místo pro současné i budoucí propagační materiály. Záměrně na ni nevede odkaz z hlavní stránky aplikace a nenahrazuje původní animovaný návod.

- [Přehrát nebo stáhnout video na šířku (16:9, MP4)](https://zaznamnik.manena.info/propagace/#video-sirka)
- [Přehrát nebo stáhnout video na výšku pro Shorts a Reels (9:16, MP4)](https://zaznamnik.manena.info/propagace/#video-vyska)

[Zdrojové soubory a postup generování videí](propagace/).

## První záznam

1. V Chromu nebo Edge na počítači si v nové kartě nebo okně otevřete stránku, kterou chcete nahrávat. Přehrávání pozastavte.
2. Vraťte se do Záznamníku. Vyberte **Pouze zvuk** nebo **Obraz a zvuk**.
3. Pro první test nastavte v části **Časovač a pokročilé nastavení** limit 0,5 minuty.
4. Klikněte na **Vybrat kartu a nahrávat**, vyberte kartu s přehrávačem, zapněte **Sdílet zvuk karty** a potvrďte sdílení.
5. Na vybrané kartě spusťte přehrávání. Ukazatel zvuku by měl reagovat. Po skončení si zkontrolujte stažený WebM.

Aplikace nepoužívá mikrofon. Nahrávejte jen obsah, ke kterému máte oprávnění. Některé služby zachycení obsahu omezují.

## Jakou kvalitu vybrat?

| Co nahráváte | Nastavení | Odhad za hodinu ve WebM |
| --- | --- | ---: |
| Přednáška nebo rozhovor s dobře srozumitelným hlasem | Pouze zvuk + Úsporný zvuk pro řeč (32 kb/s) | 14 MB |
| Hudba nebo hůře srozumitelná řeč | Pouze zvuk (96 kb/s) | 43 MB |
| Video včetně zvuku | Obraz a zvuk (1,8 Mb/s pro obraz) | 853 MB |

Volbu **Úsporný zvuk pro řeč** najdete v části **Časovač a pokročilé nastavení**. Skutečná velikost se může lišit. Pokud chcete nahrávat potichu, v podporovaném prohlížeči zapněte **Ztlumit poslech během nahrávání**. Zvuk v přehrávači nechte zapnutý a ověřte, že ukazatel v Záznamníku reaguje.

## Ořez obrazu

V režimu **Obraz a zvuk** zaškrtněte pod nastavením automatických snímků volbu **Nahrávat pouze vybranou oblast**. Vyberte zdrojovou kartu se zvukem, tažením v náhledu vyznačte obdélník. Osm žlutých úchytů slouží ke změně rozměrů, tažením uvnitř výřez posunete. Můžete také zadat souřadnice v pixelech. Výběr potvrďte. Nahrává se pouze vybraný obraz a celý zvuk sdílené karty, ve WebM. Ruční i automatické snímky se pořizují ze stejného výřezu. Ořez probíhá lokálně před zakódováním.

Při zapnutém ořezu se pod tlačítkem pro zahájení nahrávání zobrazí žluté upozornění. Pokud vás prohlížeč po potvrzení sdílení přepne na zdrojovou kartu, vraťte se do Záznamníku. Když je při čekání na výběr oblasti karta Záznamníku na pozadí, její název se dočasně změní na **Vraťte se do Záznamníku**. Pokud máte obě stránky ve viditelných samostatných oknech, oblast můžete vybrat přímo v okně Záznamníku.

Pokud se rozlišení změní během výběru, výřez se přizpůsobí. Zkontrolujte jej před potvrzením. Při nahrávání nechte Záznamník viditelný, ideálně v samostatném okně vedle zdroje, a neměňte velikost ani rozložení jeho obsahu. Při změně rozlišení zdroje během záznamu se záznam ukončí a uloží. Ořez zvyšuje nároky na výkon; nejprve doporučuji krátký test. Bitový tok zůstává stejný, skutečná velikost se může lišit.

## Gemini Notebook a další nástroje AI ke zpracování záznamů

V obou režimech nahrávání můžete během záznamu kliknout na **Pořídit snímek**. Zaškrtnutím **Automaticky pořizovat snímky při změně obrazu** před nahráváním nebo v jeho průběhu zapnete snímání při významné, ustálené změně obrazu (například nový slide prezentace). Ruční snímky lze pořizovat i při zapnuté automatice. Počítadlo zobrazuje počet dosud pořízených snímků. Drobné změny, jako pohyb kurzoru, se automatika snaží ignorovat; při animacích nebo na pozadí nemusí zachytit každou změnu. Nejde o snímání v pevném intervalu.

Pro zpracování záznamu pomocí AI zvolte **Pouze zvuk**, případně zvuk převeďte do WAV podle požadavků zvoleného nástroje.

Po ukončení záznamu můžete rozbalit **Prohlédnout a upravit snímky**. Náhledy s časovými údaji se zobrazují po 12; mezi stránkami přecházíte tlačítky **Předchozí** a **Další**. Nechtěné snímky odstraňte tlačítkem **Smazat**, případně použijte **Vrátit poslední smazaný snímek**.

Kliknutím na **Stáhnout snímky jako PDF** získáte chronologický přehled ponechaných snímků: jeden snímek na stránku s časem od začátku nahrávky. Úprava snímků nemění uložený WebM ani WAV.

Chcete-li omezit snímky na část karty i při nahrávání samotného zvuku, zaškrtněte **Ukládat snímky pouze z vybrané oblasti**. Po výběru karty se podle potřeby vraťte do Záznamníku, vyznačte výřez a potvrďte jej. Stejné upozornění k návratu jako při [ořezu obrazu](#ořez-obrazu) se zobrazí i v tomto režimu. Ruční i automatické snímky se omezí na tuto oblast, WebM obsahuje pouze zvuk. Pro tento výřez platí stejné požadavky na neměnné rozlišení zdroje jako při ořezu videa.

Snímky se zpracovávají místně a do exportu zůstávají pouze v paměti, nikoli v pracovní kopii WebM. Uložte PDF před zavřením karty, obnovením jiné kopie nebo dalším záznamem. Snímání se zastaví při 500 snímcích či 100 MB obrázků; nahrávání zvuku či videa pokračuje.

## Tipy k delšímu nahrávání

- Limit **0** ponechá nahrávání bez pevného časového omezení. Délku záznamu omezuje hlavně dostupné místo a paměť počítače.
- Volby **Začít až při prvním zvuku** a **Ukončit po tichu** se řídí hlasitostí. Ticho uvnitř přednášky může ukončit nahrávání. Zvuk začátku může být krátce oříznut. Na pozadí mohou časovače reagovat později.
- Volba **Zabránit automatickému zhasnutí obrazovky** funguje pouze při viditelné stránce. Po spuštění přehrávání se vraťte k Záznamníku a zkontrolujte úroveň zvuku. Pokud se přehrávání zastaví, zobrazte obě okna vedle sebe. Při návratu na kartu aplikace znovu požádá o udržení zapnuté obrazovky. Systém může požadavek odmítnout. Při delším záznamu doporučuji dočasně vypnout automatické uspávání počítače a po skončení obnovit původní nastavení.

## Pracovní kopie a obnova záznamu

- Během záznamu se data přibližně po pěti sekundách připisují do jediného pracovního souboru WebM v místním úložišti prohlížeče (OPFS). Zobrazená kvóta prohlížeče je odhad. Počítejte s místem i pro export. Při pomalém zápisu, nedostatku místa nebo chybě může záznam skončit dříve.
- Po přerušení otevřete Záznamník na stejné adrese ve stejném profilu a vyberte pracovní kopii. Obnovuje se uložená část. Konec může chybět a neuzavřený soubor nemusí jít přehrát všude. Vymazání dat webu, anonymní režim či uvolnění úložiště prohlížečem mohou kopie odstranit.
- Po běžném stažení zůstává pracovní kopie v prohlížeči. Po kontrole ji ručně smažte, zvlášť na sdíleném počítači. Volba **Uložit jako…** v podporovaném prohlížeči po dokončení zápisu a ověření velikosti pracovní kopii odstraní.
- Bez pracovní kopie se celý záznam hromadí v paměti. Používejte pouze pro krátké testy.

## Formáty a soukromí

Zvuk se ukládá jako Opus, video jako VP8 s Opusem. Volitelný převod do WAV (mono, 16 kHz, 16 bitů, asi 115 MB za hodinu) zpracovává celý soubor v paměti. Vstup může mít nejvýše 500 MB. U delších nahrávek si nejprve uložte WebM.

Záznamník zpracovává nahrávky přímo v prohlížeči a nikam je neodesílá. Na sdíleném počítači po kontrole staženého souboru smažte pracovní kopii a zkontrolujte složku se staženými soubory.

## Použití offline

Po prvním načtení a uložení do mezipaměti můžete Záznamník i nápovědu otevřít bez připojení ve stejném prohlížeči a profilu. V Chromu nebo Edge si můžete Záznamník také nainstalovat jako webovou aplikaci (PWA). Pro nahrávání bez internetu musí být dostupný i samotný zdroj zvuku nebo videa.

## Nasazení

Cloudflare Pages • větev `main` • framework None • build `exit 0` • výstupní adresář `public` • kořen repozitáře beze změny. Bez proměnných prostředí a backendu. Doménu zaznamnik.manena.info připojte v Custom domains.

Pro lokální vývoj spusťte `python -m http.server 8000 --directory public` a otevřete http://localhost:8000. Na webu je nutné HTTPS. Při změnách statických souborů zvyšte verzi cache v public/sw.js. Pro přechod na novou verzi zavřete všechny karty aplikace až po uložení nahrávky.

## Kontrola nasazení

V Cloudflare Pages otevřete **Deployments** a porovnejte krátký identifikátor produkčního commitu s posledním commitem na větvi `main`. Pokud se liší, ověřte přístup aplikace Cloudflare Workers & Pages k repozitáři `vmanena/zaznamnik` a automatické nasazování větve `main`.

Po úspěšném nasazení otevřete [produkční adresu Pages](https://zaznamnik.pages.dev/) v novém soukromém okně. Zkontrolujte, že se zobrazí tlačítko **Vybrat kartu a nahrávat**. Pro běžné nahrávání s možností obnovy používejte standardní okno.

## Automatické kontroly

[Kontroly Záznamníku](https://github.com/vmanena/zaznamnik/actions/workflows/kontroly.yml) se spouštějí při pushi, u pull requestů a ručně přes **Run workflow**. Běží nezávisle na Cloudflare Pages. Případná chyba sama nezastaví nasazení.

Kontroluje se syntaxe JavaScriptu a zvýšení čísla cache v `public/sw.js` při změně souborů v `public/`. Test v Chromiu používá generovaný tón a obraz místo výběru skutečné karty. Ověří oba režimy WebM, ořez obrazu včetně rozměrů a barev, převod do WAV, ruční a automatické snímání a export PDF, obnovení pracovní kopie po zavření karty, dostupnost nápovědy a nahrávání v PWA bez připojení.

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

## Licence

[![Licence WTFPL](public/wtfpl-badge.svg)](https://wtfpl.cz/)

Záznamník je vydán pod licencí [WTFPL v2](LICENSE).

Stručně řečeno, dělejte si s ním, co chcete. :-)

Pokud vás zajímá, jak tahle licence funguje, připravil jsem k ní český web [wtfpl.cz](https://wtfpl.cz/).

Písmo Inter má vlastní [licenci SIL Open Font License](public/Inter-LICENSE.txt).
