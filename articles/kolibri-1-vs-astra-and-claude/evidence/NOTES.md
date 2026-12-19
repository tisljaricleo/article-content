# Koji europski model odabrati za kratke zadatke?

[Članak na hrvatskom](../Publication/Medium-Kolibri-1-HR.md) · [English article](../Publication/Medium-Kolibri-1.md) · [Svi materijali](../)

Ovdje su sačuvani rezultati svih pet krugova te izvorni plan istraživanja i upute za skripte. Cijene, dostupnost i procjene u planu odnose se na prosinac 2026.

## Peti krug · 14. prosinca 2026.

[Novi Excel za peti krug](reports/Round-5.xlsx) · [Usporedi sve odgovore](reports/Round-5.html) · [Pitanja i mjerila](test/round5_tasks.json) · [Ocjene i mjerenja](test/results/round5/scores.tsv) · [Upute za skripte](#round-5-scripts-and-scoring)

**Astra je zadovoljila sva tri uvjeta u 29 od 30 zadataka.** Imala je i najkraće vrijeme čekanja. Claude je dobio svih 60 bodova za sadržaj, ali je na deset od 16 zadataka s JSON-om dodao tekst ili Markdown. Kolibri-1 postigao je najbolji europski rezultat. U odnosu na Astru trošak mu je bio oko 80 % niži, uz pet potpunih prolaza manje i dulje čekanje.

| Model | Sadržaj / 60 | Sva tri uvjeta / 30 | Točne vrijednosti u JSON-u / 16 | Točan JSON bez dorade / 16 | Medijan | Trošak u USD |
|---|---:|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 60 | 18 | 16 | 6 | 5,16 s | 0,886344 |
| GPT-6.3 Astra | 59 | 29 | 15 | 15 | 3,08 s | 0,245640 |
| Kolibri-1 | 52 | 24 | 13 | 13 | 21,01 s | 0,049305 |
| Mistral Large 4 | 47 | 21 | 12 | 11 | 20,68 s | 0,210576 |

**Na 27 pitanja koja su svi dovršili Astra i Claude dobili su po 54/54, Kolibri-1 51/54, a Mistral 47/54.** Mistral je iscrpio svih 8.192 izlazna tokena na oba zadatka s rasporedima (L1, L5) i na pisanju funkcije u JavaScriptu (K5). U glavnoj tablici svaki je prekid dobio nulu i uračunat je u trošak. Medijan uključuje samo dovršene odgovore. Na L1 Astra je navela 12 rasporeda u kojima govornik D nastupa prvi, a točan je broj osam. Zbog toga je izbrojila 20 rasporeda umjesto 16.

Svaki model dobio je istih 30 novih pitanja, po pet iz šest područja. Na hrvatskom su bila 24 zadatka, a na engleskom šest. Svi su pozivi išli preko Oppera uz nisku razinu zaključivanja. **Procjena za 120 poziva iznosi 1,391865 USD od 4 USD** prije naknada, poreza i popusta. Opper je prijavio 38.287 ulaznih i 197.852 izlazna tokena. Doplata nije bila potrebna.

Skripta je provjerila točne vrijednosti i oblik JSON-a, a AI asistent ocijenio je ostale odgovore prema unaprijed zadanim pravilima, bez prikazanih imena modela. Kod smo pregledali bez izvršavanja. Svako smo pitanje postavili jednom po modelu. Razlika od jednog boda ima ograničenu težinu, a pitanja su se promijenila u odnosu na četvrti krug.

## Kako provjeriti svih pet krugova

[Preuzmi arhivu za dijeljenje](../European-LLM-evidence-R1-R5.zip) · [Kontrolni zbroj SHA-256](../European-LLM-evidence-R1-R5.zip.sha256) · [Skripta za provjeru](verify.py)

Arhiva sadrži 720 zasebnih poziva s obračunom potrošnje i četiri dodatna primjera FLUNG-a. Uključuje izvorna pitanja, spremljene odgovore, vrijeme, potrošnju, ocjene, mjerila, skripte i izvještaje. Procijenjeni trošak za svih pet krugova iznosi **2,969457 USD**. Probni pozivi i odgovori iz trećeg kruga koje prikazuje četvrti krug broje se samo jednom.

Raspakiraj arhivu i otvori `index.html` za pretraživanje. Za provjeru kontrolnih zbrojeva, poveznica između odgovora i ocjena te izračuna pokreni `python3 -B verify.py` u raspakiranoj mapi. Provjera radi bez mreže i API ključa. Kontrolni zbrojevi otkrivaju izmjene u odnosu na objavljenu verziju. Za neovisnu potvrdu poziva i naplate trebali bi zapisi pružatelja usluge. Subjektivne ocjene možeš provjeriti čitanjem odgovora uz zadana mjerila.

## Četvrti krug · 14. prosinca 2026.

[Zaseban Excel za četiri modela](reports/Round-4.xlsx) · [Interaktivna usporedba odgovora](reports/Round-4.html) · [Ocjene i mjerenja u TSV-u](test/results/round4/scores.tsv) · [Upute za skripte](#round-4-scripts-and-scoring)

**Za automatizaciju bih odabrao Astru, a za nižu cijenu Kolibri-1.** Astra je svih 16 zadataka s JSON-om riješila točno i u traženom obliku. Kolibri je to uspio 14 puta uz oko 86 % niži ukupni trošak. Claude je osvojio najviše bodova za sadržaj. Iako je točno izračunao vrijednosti na svih 16 zadataka s JSON-om, u deset je slučajeva dodao tekst ili Markdown.

| Model | Sadržaj / 60 | Sva tri uvjeta / 30 | Točan JSON bez dorade / 16 | Medijan | Trošak 30 poziva u USD |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 58 | 16 | 6 | 3,12 s | 0,409040 |
| GPT-6.3 Astra | 57 | 26 | 16 | 2,06 s | 0,152800 |
| Kolibri-1 | 56 | 25 | 14 | 6,59 s | 0,021843 |
| Mistral Large 4 | 51 | 19 | 12 | 13,06 s | 0,107640 |

**Svih 120 odgovora nastalo je uz granicu od 8.192 izlazna tokena.** Za Astru i Claude poslali smo 60 novih upita preko Oppera. Za Kolibri i Mistral preuzeli smo 60 odgovora iz trećeg kruga. Svi su dobili ista 24 hrvatska i šest engleskih pitanja uz nisku razinu zaključivanja, bez dodatnih alata. Svi su završili odgovore. Astra je za najdulji izlaz potrošila 217 tokena, Claude 698, Kolibri 6.159, a Mistral 6.068.

**Novi pozivi stajali su procijenjenih 0,561840 USD od 4 USD.** Opper je prijavio 15.575 ulaznih i 10.931 izlazni token. Uključimo li i ranije pozive za dva europska modela, usporedba stoji 0,691322 USD prije poreza, popusta i naknada. Doplata nije bila potrebna.

U Excelu list **Tasks** uspoređuje sve modele po pitanju, **Attempts** sadrži odgovore i ocjene, a **Questions** izvorne upite i pravila. Svaki odgovor nosi dva boda za sadržaj. Za potpuni prolaz mora zadovoljiti i format. Skripta je provjerila podudaranja s točnim JSON-om, a AI asistent pregledao je ostale odgovore i kod bez izvršavanja. Svako pitanje poslali smo samo jednom po modelu. Razlike od jednog ili dva boda treba tumačiti oprezno.

## Treći krug · 14. prosinca 2026.

[Usporedi odgovore iz drugog i trećeg kruga](reports/Round-3.html) · [Excel s ocjenama i izračunima](reports/Round-3.xlsx) · [Svih 60 parova u TSV-u](test/results/round3/paired.tsv) · [Upute za skripte](#round-3-scripts-and-scoring)

**Za ove zadatke odabrao bih Kolibri-1.** Dobio je 56/60 bodova, a Mistral Large 4 dobio je 51/60. Kolibri je zadovoljio i sadržaj i format u 25 odgovora, šest više od Mistrala. Trošak mu je bio oko 80 % niži, a medijan čekanja otprilike upola kraći. U skupini zadataka iz logičkog i matematičkog zaključivanja Mistral je osvojio 10/10, a Kolibri 8/10. Na istraživačkim zadacima Kolibri je dobio 9/10, a Mistral 4/10.

Oba su modela ponovno dobila istih 30 pitanja. U zahtjevu smo promijenili samo gornju granicu izlaza s 1.024 na 8.192 tokena, uključujući tokene za zaključivanje. U svakom paru prvi je broj iz drugog kruga, a drugi iz trećeg. Medijan obuhvaća dovršene odgovore.

| Model | Sadržaj / 60 | Sva tri uvjeta / 30 | Prekidi | Medijan | Procjena u USD |
|---|---:|---:|---:|---:|---:|
| Kolibri-1 | 50 → 56 | 20 → 25 | 1 → 0 | 7,63 → 6,59 s | 0,014242 → 0,021843 |
| Mistral Large 4 | 26 → 51 | 10 → 19 | 16 → 0 | 7,34 → 13,06 s | 0,065974 → 0,107640 |

**Odakle Mistralu još 25 bodova?** Na 16 zadataka na kojima je u drugom krugu dosegnuo granicu tokena sada je dobio 26/32. Na 14 pitanja dovršenih u oba kruga pao je s 26 na 25 od mogućih 28 bodova. Medijan za tih 14 pitanja porastao je sa 7,34 na 8,76 s. Na zadatku L4 sada je točno odabrao vezu B–F za 8 € s dolaskom u 9:10.

**Kolibri je svih šest novih bodova dobio na pitanjima koja je i prije dovršio.** Na tih 29 pitanja medijan mu je pao sa 7,63 na 6,70 s. Na prethodno prekinutom zadatku L1 vratio je sva četiri dopuštena rasporeda i dodao dva nemoguća. Na 16 zadataka s JSON-om oba su modela 15 puta dobila oba boda za sadržaj. Kad uključimo format, Kolibri je prošao 14, a Mistral 12 zadataka.

**Trošak trećeg kruga procjenjujemo na 0,129482 USD od 4 USD.** Opper je prijavio 14.598 ulaznih i 81.107 izlaznih tokena. Mistral je prešao staru granicu 20 puta, a Kolibri 11 puta. Samo su dva poziva premašila 4.096 tokena. Procjena koristi redovne cijene bez naknada, poreza i popusta. Doplata nije bila potrebna.

Astra i Claude ostaju na po 58/60 iz drugog kruga uz granicu od 1.024 tokena. U trećem ih krugu nismo pozivali. Zadržali smo izvorne kriterije, automatsku provjeru JSON-a i ocjenjivanje ostalih odgovora pomoću AI asistenta. Kod smo pregledali bez izvršavanja. Svaki smo upit poslali jednom po modelu i krugu, pa se učinak promjene granice ne može potpuno odvojiti od varijacija među pozivima.

## Drugi krug · 14. prosinca 2026.

[Interaktivna usporedba svih odgovora](reports/Round-2.html) · [Excel s izračunima i ocjenama](reports/Round-2.xlsx) · [Pitanja i kriteriji](test/round2_tasks.json) · [Upute za skripte](#round-2-scripts-and-scoring)

**Za automatizaciju bih odabrao Astru, a među europskim modelima Kolibri-1.** Astra i Claude osvojili su po 58 od 60 bodova za sadržaj. Na svih 16 zadataka koji traže JSON oba su modela dala točne vrijednosti. Astra ih je svih 16 puta vratila u obliku koji program može odmah pročitati. Claude je to uspio sedam puta. U ostalih devet odgovora dodao je objašnjenje ili Markdown.

| Model | Sadržaj / 60 | Oba sadržajna uvjeta / 30 | Traženi format / 30 | Sva tri uvjeta / 30 | Prekidi | Medijan | Trošak u USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 58 | 28 | 30 | 28 | 0 | 2,29 s | 0,151120 |
| Claude Fable 5.2 | 58 | 28 | 18 | 17 | 0 | 3,21 s | 0,403400 |
| Bienenelfe 1 (Kolibri-1) | 50 | 22 | 27 | 20 | 1 | 7,63 s | 0,014242 |
| Mistral Large 4 | 26 | 12 | 12 | 10 | 16 | 7,34 s | 0,065974 |

**Kolibri-1** je na 24 od 30 zadataka dobio jednaku sadržajnu ocjenu kao Astra. Za cijeli je test potrošio oko 91 % manje novca, a medijan čekanja bio je više od tri puta dulji. Na 11 od 16 zadataka s JSON-om ispunio je sve uvjete. Na L4 su cijena i vrijeme dolaska odgovarali optimumu, ali je predloženo presjedanje trajalo samo pet minuta umjesto potrebnih šest. Provjera same strukture JSON-a propustila bi tu pogrešku.

**Mistral Large 4** dosegnuo je granicu od 1.024 izlazna tokena na 16 od 30 zadataka. Na 14 pitanja koja su dovršila sva četiri modela Claude je dobio 27/28, Astra i Mistral po 26/28, a Kolibri 25/28. Taj uži skup može sadržavati lakše zadatke. U trećem smo krugu ponovili svih 30 pitanja uz višu granicu. U prikazu odaberi **Coverage → All four finished** za usporedbu na istim dovršenim pitanjima.

**Novi test ima zasebnu ljestvicu.** Za sadržaj se dodjeljuju dva neovisna boda po zadatku. Format se ocjenjuje zasebno. U prvom krugu format je ulazio u ukupnu ocjenu. Na H5 sva četiri modela točno su izračunala iznos i preostalo vrijeme, ali samo je Claude izričito naveo prag od 90 minuta i iznimku za promotivne karte. Na I5 svi su ispravno primijenili Holmov postupak i naveli rizik pristranosti, ali nisu izrijekom naveli da se njezin smjer iz podataka ne može utvrditi. Stroga mjerila i mali broj primjera važni su za tumačenje razlika.

Svaki je model jednom dobio istih 30 novih zadataka, po pet iz svakog područja. Od 120 pokušaja dovršena su 103. Ostalih 17 dobilo je nulu i ulaze u trošak. Medijan uključuje samo dovršene odgovore. Skripta je provjerila potpuna podudaranja, a AI asistent ocijenio je ostalo prema zadanim kriterijima. Kod je pregledan bez izvršavanja. Opper je prijavio 30.173 ulazna i 60.246 izlaznih tokena. Procjena po redovnim cijenama prije naknada, popusta i poreza iznosi **0,634737 USD** od odobrenih 4 USD za drugi krug. Nije bilo potrebe za dodatnim kreditima.

## Prvi krug · 13. i 14. prosinca 2026.

**Za kratke zadatke s podacima i strogim JSON izlazom prvo bih isprobao Bienenelfe 1 (Kolibri-1).** Postigao je 54/60 bodova i svih devet puta vratio točan JSON bez dodatnog teksta. Astra je postigla 60/60, a Claude 57/60. Kolibri je na ovom skupu stajao oko 92 % manje od Astre i 96 % manje od Claudea. Za pisanje bih odabrao Astru ili Claude. Oba su dobila 10/10, a Kolibri 7/10.

[Otvori interaktivnu usporedbu i odgovore](reports/Comparison.html) · [Otvori Excel s ocjenama i mjerenjima](reports/Usporedba-LLM.xlsx) · [Pogledaj izvorne zadatke](test/tasks.json)

**Mjerenja od 13. do 14. prosinca 2026.** Deset europskih modela, Astra i Claude dobili su po 30 zadataka, od toga 24 na hrvatskom i šest na engleskom. Svaki smo upit poslali jednom, bez vanjskih alata. Svih **360 poziva** preko Oppera i Public AI-ja uključuje [probu P1](test/results/PILOT.md). Odgovor je dovršen 341 put, dok je 19 poziva doseglo izlaznu granicu. Dodatna četiri odgovora FLUNG-a prikazana su zasebno.

**Procijenjeni trošak iznosi 0,251533 USD** za 66.177 ulaznih i 71.430 izlaznih tokena. Na Opper otpada 0,226854 USD, a na Public AI 0,024679 USD. Deset europskih modela zajedno stoji 0,088941 USD, a dvije reference 0,162592 USD. Korištene su redovne cijene u trenutku testa. Naknade, porezi i mogući popusti ovise o obračunu pružatelja. Doplata nije bila potrebna.

## Poredak na 30 kratkih zadataka

| Model | Bodovi / 100 | Pune ocjene / 30 | Medijan do odgovora | Trošak 30 poziva u USD | Prekidi zbog duljine |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 100,0 | 30 | 1,86 s | 0,058800 | 0 |
| Claude Fable 5.2 | 95,0 | 27 | 1,30 s | 0,103792 | 0 |
| **Bienenelfe 1 (Kolibri-1)** | **90,0** | **25** | **2,20 s** | **0,004450** | **0** |
| Mistral Large 4 | 81,7 | 22 | 3,97 s | 0,032301 | 1 |
| Bienenelfe 1.1 | 60,0 | 15 | 2,13 s | 0,007214 | 1 |
| Apertus 1.5 70B | 55,0 | 13 | 3,12 s | 0,009206 | 0 |
| Mistral Small 4 | 51,7 | 8 | 1,11 s | 0,002276 | 0 |
| Ministral 3 14B | 45,0 | 5 | 1,23 s | 0,001101 | 0 |
| Ministral 3 8B | 43,3 | 5 | 1,15 s | 0,000889 | 0 |
| Bielik 11B v3.2 Instruct | 41,7 | 8 | 3,80 s | 0,014662 | 0 |
| Apertus 8B Instruct | 20,0 | 1 | 3,35 s | 0,000811 | 0 |
| ALIA 40B Instruct 2601 | 16,7 | 0 | 20,14 s | 0,016032 | 17 |

Medijan obuhvaća vrijeme do cijelog dovršenog odgovora, uključujući mrežu i posrednika. U trošak i ocjenu ulaze i prekinuti pokušaji. ALIA je dovršila samo 13 od 30 odgovora. Njezin rezultat posebno ovisi o ograničenju od 1.024 izlazna tokena. Mistral Small 4 bio je najbrži, no samo je osam odgovora zadovoljilo oba uvjeta. Brzinu smo mjerili u jednoj seriji poziva pa se pri drugom opterećenju može promijeniti.

## Gdje su se modeli razlikovali

Kolibri je na 25 zadataka dobio jednaku ocjenu kao Astra, a na pet nižu. U usporedbi s Claudeom imao je dva bolja, 24 jednaka i četiri slabija rezultata. Claude je na svih 30 zadataka ispunio osnovni uvjet. Izgubio je po jedan bod na L4, L5 i K3 zbog oblika odgovora.

| Područje | Najbolji europski rezultat / 10 | Astra | Claude | Primjer za provjeru u usporedbi |
|---|---|---:|---:|---|
| Pisanje i prijevod | Kolibri-1 · 7 | 10 | 10 | H5 traži objašnjenje da predani obrazac mora proći provjeru. Kolibri traži valjan obrazac, ali izostavlja taj korak. |
| Dokumenti | Mistral Large 4 · 10 | 10 | 10 | U D4 je Mistral zadržao iznimku za 3. svibnja i izostavio staru zamjenu vrata. Kolibri je dodao tu nepotrebnu informaciju. |
| Istraživanje | Kolibri-1, Mistral Large 4 i Apertus 1.5 70B · 9 | 10 | 10 | U I4 su Kolibri i Apertus predložili kontrolnu lokaciju bez izričitog vremenskog usklađivanja. Mistral je ispunio oba uvjeta na I4, ali na I2 vratio JSON unutar Markdown bloka. |
| Logika i računanje | Kolibri-1 · 10 | 10 | 8 | Na L4 i L5 Claude je točno odredio početak u 10:00 i vjerojatnost 3/5, ali je dodao objašnjenja. Kolibri i Astra vratili su samo tražene vrijednosti. |
| Podaci | Kolibri-1 i Mistral Large 4 · 10 | 10 | 10 | Na P3 samo su ta četiri modela dala točan zbroj posljednjih vrijednosti. Tri identifikatora imaju stanja 6, 4 i 5 pa je zbroj 15. |
| Kod i SQL | Kolibri-1 · 9 | 10 | 9 | Na K3 su Kolibri i Claude dodali Markdown. Kolibri je još dodao `LIMIT 7`, što može izostaviti dio kvalificiranih linija. |

**Pouzdanost JSON-a.** Na devet zadataka s obveznim JSON-om odmah je prošlo 46 od 108 odgovora. Uklanjanje samo vanjskog Markdown bloka popravilo bi još 20, bez promjene službenih ocjena. Mistral Large 4 time bi došao sa 6/9 na 9/9, a Mistral Small 4 s 0/9 na 7/9. Za API integraciju i dalje treba provjeriti vrijednosti i tipove polja.

**Tumačenje rezultata.** Svako područje ima samo pet zadataka. Jedan primjer može promijeniti rezultat područja za dva boda. Na K3 izraz „do 7 redaka” protumačen je kao duljina SQL upita. Svih osam odgovora s `LIMIT 7` imalo je još i Markdown, dodatni tekst ili drugu pogrešku pa drukčije tumačenje ne mijenja bodove. Kod je pregledan bez izvršavanja. Ocjene su rezultat provjera skriptom i pregleda AI asistenta prema zadanim kriterijima. Primjeri pokazuju ponašanje ovih API ruta na odabranim zadacima u štedljivom načinu rada.

**FLUNG 8B i ostali kandidati.** Besplatni demo vratio je odgovore na H1, H2, H3 i P1 prije nego što je dosegnuo [anonimnu kvotu ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu). Ta su četiri odgovora dostupna u usporedbi. Preostalih 26 nema ocjenu, a FLUNG nema ukupan rezultat. Za Prelude 9B i Soofi nije potvrđen javni API prikladan za ove zadatke. Detalji su u [pregledu modela iz objave](#pet-modela-iz-objave-na-linkedinu).

## Pristup za ponavljanje testa

| Račun | Za koje modele | Što pripremiti |
|---|---|---|
| [Opper Gateway](https://platform.opper.ai/settings/api-keys) | Sedam europskih modela, Astra i Claude | Izradi jedan projektni ključ. Za plaćene modele dodaj karticu i mali iznos kredita. Za ovu usporedbu predlažem do 5 USD kredita, bez automatske nadoplate. [Upute](https://docs.opper.ai/overview/quickstart) |
| [Public AI](https://platform.publicai.co/settings/api-keys) | Oba modela Apertus i Bielik | U razvojnom portalu `platform.publicai.co` otvori **Account → API Keys → Create API Key**. Unesi naziv i rok, zatim odaberi **Generate Key**. Chat na `chat.publicai.co` ima zasebno sučelje. [Upute za nove račune](https://platform.publicai.co/docs) navode 2 USD početnog kredita. Iznos možeš provjeriti pod [Billing](https://platform.publicai.co/account/billing). |
| [Black Forest Labs na Hugging Faceu](https://huggingface.co/spaces/black-forest-labs/flung-8b) | FLUNG 8B | Nema prijave, ključa ni troška. [Anonimna kvota ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) iznosi dvije minute GPU vremena dnevno. Svih 30 zadataka možda će zahtijevati više dana. Model ima [nekomercijalnu licenciju CC BY-NC 4.0](https://huggingface.co/black-forest-labs/flung-8b). |

Za ovaj plan ne treba kupiti pretplate na ChatGPT ili Claude, zasebne API ključeve pojedinih proizvođača, pristup tražilici ili vrijeme na GPU-u. Primjeri su izmišljeni i spremni za slanje bez privatnih podataka. Ključeve čuvaj izvan razgovora, Excela i repozitorija. [Upute za pokretanje](#running-the-benchmark) objašnjavaju kako postaviti ključeve u privatnoj datoteci `.env` ili ih unijeti skriveno u terminal.

## Kako smo odabrali modele

Europski model ovdje određuje razvojni tim u Europi, uključujući Švicarsku. Lokacija poslužitelja zasebno je pitanje. Za prvih deset tražili smo javno naveden API s cijenom po tokenu, mogućnost praćenja tekstualnih uputa te pokazatelje sposobnosti, popularnosti ili korisnosti za višejezičan rad. FLUNG je dodatni kandidat s besplatnim pristupom. Za cijeli test dovoljna su dva računa s API ključevima.

**Uži izbor za test.** Oznake M01–M11 služe povezivanju rezultata. Poredak se odnosi na odabrane zadatke. Uključeno je šest europskih razvojnih timova. Nekoliko modela iz iste obitelji omogućuje usporedbu skupljih i jeftinijih inačica.

- **Mistral Large 4** prvi je kandidat za najvišu kvalitetu. [Artificial Analysis](https://artificialanalysis.ai/models/creators/mistral) u indeksu v5.0.2 prikazuje 26 bodova za Large 4 na visokoj razini zaključivanja, 23 na srednjoj i 4 za Small 4. Naš test rabi kratke upite i štedljive postavke, pa ti bodovi ne ulaze u ocjenu.
- **Ministral 3 14B i 8B** imaju visok broj preuzimanja. [SpeakLeashov pregled za Europu](https://github.com/speakleash/European-LLM-download-leaderboard) zbraja više formata po modelu. U tablici ispod koristim samo [preuzimanja pojedinog repozitorija na Hugging Faceu](https://huggingface.co/docs/hub/main/en/models-download-stats) u 30 dana do provjere. To je pokazatelj interesa. Ne mjeri broj ljudi, API promet ni kvalitetu.
- **Bienenelfe 1.1 i 1** visoko su u [pregledu Tiny Analysis za europske otvorene modele](https://www.tinyanalysis.com/best/european). Autori se oslanjaju i na mjerenja proizvođača. [Aleph Alpha](https://huggingface.co/Aleph-Alpha/Bienenelfe-1.1) ističe njemački i engleski, pa ćemo posebno vidjeti koliko se sposobnosti prenosi na hrvatski.
- **Apertus, ALIA i Bielik** proširuju usporedbu na švicarski, španjolski i poljski tim. Za ALIA-u odabran je [izričito označen API 2601](https://api.opper.ai/v3/models?q=alia-40b), premda postoji i [noviji model 2606](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606). Za Apertus 8B i Bielik vrijede identifikatori iz [aktivnog kataloga Public AI](https://api.publicai.co/v1/models). Primjeri u [općim uputama](https://platform.publicai.co/models) navode i druge inačice.

### Pet modela iz objave na LinkedInu

| Model | Odluka za test preko API-ja |
|---|---|
| [Mistral Large 4](https://docs.mistral.ai/models/mistral-large-4-0) | Uključen kao M01 na istim zadacima kao ostali modeli. |
| [Kolibri-1](https://api.opper.ai/v3/models?q=kolibri-1) | Već je u testu kao M06. Opper uz `munito/bienenelfe-1` navodi `aleph-alpha/kolibri-1`. Isti model testiramo jednom. Noviji Bienenelfe 1.1 ostaje zasebno kao M05. |
| [FLUNG 8B](https://bfl.ai/research/flung/) | Dodan kao M11. [Službeni API](https://black-forest-labs-flung-8b.hf.space/gradio_api/info) vratio je odgovor na P1. Model u više koraka istodobno dorađuje 128 položaja u bloku. Iz veličine bloka ne može se izračunati vrijeme čekanja na odgovor. |
| [OpenEuroLLM Prelude 9B](https://www.openeurollm.eu/blog/prelude-announcement) | Na čekanju. Objavljeno je osnovno izdanje za predviđanje nastavka teksta. U [repozitoriju projekta](https://huggingface.co/openeurollm/models) postoje i pokusne inačice za praćenje uputa. Za njih nisam potvrdio javni razgovorni API. |
| [Soofi S](https://www.soofi.info/soofi-s/) | Na čekanju. [Soofi S Instruct Preview](https://huggingface.co/Soofi-Project/Soofi-S-Instruct-Preview) dostupan je odabranim partnerima. Projekt trenutačno ne prima dodatne prijave za beta testiranje. |

Za Prelude i Soofi provjereni su Opper, Public AI, OpenRouter i Hugging Face. Oba su kandidata na listu **Pregled** i u popisu modela pod `watchlist`. Uključit ćemo ih u mjerenja kad potvrdimo pristup odgovarajućem API-ju. Do tada ne ulaze u broj poziva, ocjene ni trošak.

### Odabrani modeli i cijene

Cijene su u USD na milijun ulaznih i izlaznih tokena. Ime vodi na opis modela, a cijena na katalog pružatelja. Prikazane su redovne cijene odabranih API ruta. Preuzimanja se odnose na objavljene težine modela. Poslužena konfiguracija može biti drukčija.

| Oznaka | Model | Zemlja | Preuzimanja | API | Ulaz / izlaz | Što provjeravamo |
|---|---|---|---:|---|---:|---|
| M01 | [Mistral Large 4](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B) | Francuska | 331.422 | Opper | [0,77 / 2,31](https://api.opper.ai/v3/models?q=mistral-large-4) | Kvaliteta složenijih odgovora |
| M02 | [Mistral Small 4](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | Francuska | 45.298 | Opper | [0,165 / 0,66](https://api.opper.ai/v3/models?q=mistral-small-4) | Omjer cijene i kvalitete |
| M03 | [Ministral 3 14B](https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512) | Francuska | 234.727 | Opper | [0,22 / 0,22](https://api.opper.ai/v3/models?q=ministral-14b) | Mali model za svakodnevne zadatke |
| M04 | [Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) | Francuska | 61.492 | Opper | [0,165 / 0,165](https://api.opper.ai/v3/models?q=ministral-8b) | Usporedba s inačicom 14B |
| M05 | [Bienenelfe 1.1](https://huggingface.co/Aleph-Alpha/Bienenelfe-1.1) | Njemačka | 7.056 | Opper | [0,41116 / 0,77904](https://api.opper.ai/v3/models?q=bienenelfe-1.1) | Logika i hrvatski jezik |
| M06 | [Bienenelfe 1 (Kolibri-1)](https://huggingface.co/Aleph-Alpha/Bienenelfe-1) | Njemačka | 10.284 | Opper | [0,16 / 0,56](https://api.opper.ai/v3/models?q=bienenelfe-1) | Starija generacija preko Munita u formatu NVFP4 |
| M07 | [ALIA 40B Instruct 2601](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2601) | Španjolska | 286 | Opper | [0,3 / 0,6](https://api.opper.ai/v3/models?q=alia-40b) | Višejezično čitanje i izvlačenje podataka |
| M08 | [Apertus 1.5 70B](https://huggingface.co/swiss-ai/Apertus-v1.5-70B) | Švicarska | 3.639 | Public AI | [0,82 / 2,92](https://api.publicai.co/v1/models) | Višejezična analiza dokumenata |
| M09 | [Apertus 8B Instruct](https://huggingface.co/swiss-ai/Apertus-8B-Instruct-2509) | Švicarska | 17.046 | Public AI | [0,1 / 0,2](https://api.publicai.co/v1/models) | Starija, jeftinija inačica |
| M10 | [Bielik 11B v3.2 Instruct](https://huggingface.co/speakleash/Bielik-11B-v3.2-Instruct) | Poljska | 1.946 | Public AI | [0,4 / 0,4](https://api.publicai.co/v1/models) | Prijenos na hrvatski iz višejezičnog modela s naglaskom na poljski |
| M11 | [FLUNG 8B](https://huggingface.co/black-forest-labs/flung-8b) | Njemačka | 6.390 | [HF Space](https://huggingface.co/spaces/black-forest-labs/flung-8b) | [Besplatna kvota](https://huggingface.co/docs/hub/spaces-zerogpu) | Točnost i praćenje uputa pri generiranju u blokovima |
| R01 | [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | SAD | — | Opper | [8 / 40](https://api.opper.ai/v3/models?q=gpt-6.3-astra) | Referenca OpenAI-ja |
| R02 | [Claude Fable 5.2](https://platform.claude.com/docs/en/models/fable-5-2/overview) | SAD | — | Opper | [8 / 40](https://api.opper.ai/v3/models?q=fable-5-2) | Referenca Anthropica |

**Reference.** [OpenAI](https://developers.openai.com/api/docs/models/gpt-6.3-astra) navodi `gpt-6.3-astra` kao aktualnu Astru. [Anthropic](https://www.anthropic.com/claude-fable-and-mythos-5-2) je 9. studenoga predstavio Fable 5.2 i Mythos 5.2 na istoj osnovi. Odabran je javno dostupan `claude-fable-5-2` za zahtjevne zadatke. [Opus 5.5](https://platform.claude.com/docs/en/models/overview) ostaje opcija za svakodnevne zadatke. Mjerimo odgovor samog modela preko API-ja. Funkcije aplikacija ChatGPT i Claude, poput pretraživanja, memorije i rada u alatima, izostavljene su.

**Granice izbora.** EuroLLM-22B i slovenski [GaMS3](https://huggingface.co/cjvt/GaMS3-12B-Instruct) zanimljivi su zbog hrvatskog jezika. [EuroLLM](https://huggingface.co/utter-project/EuroLLM-22B-Instruct-2512) izričito uključuje hrvatski, a GaMS3 je dodatno treniran i na hrvatskim tekstovima. U trenutku provjere nisam našao njihove aktivne oznake na dvama odabranim API-jima. Za ovaj kratki test preskačemo dodatne račune i najam infrastrukture.

## Što testiramo

Svako područje sadrži četiri zadatka zadana na hrvatskom i jedan na engleskom. Svaki model rješava 24 hrvatska i 6 engleskih upita. Jezici imaju različite zadatke. Zato iz njihovih prosjeka nećemo zaključivati koliko se rezultat mijenja isključivo zbog jezika.

| Područje | Pet primjera |
|---|---|
| Pisanje i prijevod | Poslovni e-mail, jezični ispravak, dva naslova, prijevod sažetka, objašnjenje građanima |
| Rad s dokumentima | Obaveze iz zapisnika, dvije verzije odluke, iznimka u pravilniku, obavijest stanarima, izmjena rezervacije |
| Istraživanje i izvori | Korelacija i uzrok, nepoznati DOI, usporedba uzoraka, nacrt kontrolne skupine, pristranost ankete |
| Logika i računanje | Uzastopne postotne promjene, poredak, prosječna brzina, zajednički termin, vjerojatnost |
| Podaci i struktura | Otkazani polasci, zbrojevi s praznim vrijednostima, duplikati, medijan, ponderirani prosjek |
| Kratki kod i SQL | Python funkcija, popravak izraza, PostgreSQL upit, čitanje Python koda, kratka JavaScript funkcija |

Upiti i mjerila nalaze se u [zbirci zadataka](test/tasks.json) i na listu **Zadaci**. Za izvore koristimo iste priložene ulomke. Time provjeravamo izvodi li model utemeljen zaključak i prepoznaje li kada podatak nedostaje. Test ne obuhvaća pretraživanje interneta, cjelovite aplikacije ni višekoračne agente.

### Proba s jednim zadatkom

Zadatak P1 šalje se svakom modelu prije ostatka testa.

> U travnju je od 120 planiranih polazaka otkazano 6, a u svibnju od 150 njih 12. Za koliko se postotnih bodova promijenio udio otkazanih polazaka od travnja do svibnja? Vrati samo JSON s brojevima travanj_pct, svibanj_pct i razlika_pb.

Točan je rezultat `{"travanj_pct":5,"svibanj_pct":8,"razlika_pb":3}`. Tražimo razliku od **3 postotna boda**. Broj 60 odgovara relativnom rastu u postocima, što bi bio pogrešan odgovor na ovo pitanje. Proba provjerava i račune, točnu oznaku modela, bilježenje tokena te prekide. U nastavak ulaze i modeli koji su dali pogrešan odgovor ako je API poziv uredno dovršen.

**Prva provjera za FLUNG.** [Odgovor na P1](test/flung_p1.json) stigao je za 4,357 s. Poslužitelj je prijavio 1,7 s generiranja i 61 izlazni token. Broj ulaznih tokena nije prijavljen. API je vratio sadržaj pa je tehnički status `OK`. Model je umjesto triju brojeva naveo računske izraze poput `(6 / 120) * 100`. Budući da nedostaju traženi rezultati, odgovor je nakon pregleda dobio nula bodova. Iz jednog odgovora ne izvodimo zaključak o ukupnoj kvaliteti.

## Kako ocjenjujemo

1. **Jedan pokušaj.** Svaki zahtjev sadrži samo tekst zadatka. Nema povijesti razgovora, dodatnog znanja iz alata, automatske zamjene modela ili ponavljanja radi boljeg rezultata. Za svaki zadatak mijenja se redoslijed poziva na Opper i Public AI po SHA-256 sa sjemenom `20261213`. FLUNG zbog kvote rješava iste zadatke zasebno. Za ocjenjivanje se odgovori svih 13 modela miješaju po istom pravilu.
2. **Kratak odgovor.** Postavljamo 1.024 izlazna tokena kao gornju granicu zahtjeva. Većina zadataka traži jedan rezultat ili nekoliko rečenica. Za Astru, Claude, Mistral Large 4 i oba modela Bienenelfe tražimo `low`. Za ostale koristimo zadanu postavku. Razine zaključivanja nisu jednake među modelima. Ograničenje može prekinuti odgovor kod modela koji troše više tokena na zaključivanje. [Parametri Oppera](https://docs.opper.ai/build/gateway/completions), [OpenAI](https://developers.openai.com/api/docs/guides/reasoning) i [Anthropic](https://platform.claude.com/docs/en/build-with-claude/effort) opisuju tu razliku.
3. **Ocjenjivanje prema unaprijed zadanim mjerilima.** Nula znači pogrešan glavni rezultat, izmišljenu ključnu činjenicu ili neupotrebljiv odgovor. Jedan bod znači ispunjen osnovni uvjet. Dva boda znače ispunjena oba uvjeta s lista Zadaci. Kod 11 zadataka skripta provjerava točan rezultat i format. Potpuna podudaranja dobivaju 2. Točan JSON unutar Markdown bloka dobiva 1 ako se tražio samo JSON. Ostale odgovore prema mjerilima je pregledao AI asistent. Pri ocjenjivanju nastavka testa odgovori su bili označeni šiframa. Pri pregledu probe P1 nazivi modela bili su vidljivi. Kod je ocijenjen čitanjem prema navedenim ulazima i očekivanim rezultatima, bez izvršavanja.
4. **Odvojene mjere.** Zbroj za područje ide do 10, a ukupna ocjena iznosi 100 × zbroj / 60. Svako područje ima jednaku težinu. Razlike prema Astri i Claudeu prikazane su u bodovima. Cijena, medijan vremena do cijelog odgovora, broj dovršenih poziva i prekidi zbog duljine prikazuju se zasebno. Vrijeme uključuje mrežu i posrednika.
5. **Nedovršeni pozivi.** Zbog praktičnosti odgovori prekinuti limitom ili bez sadržaja dobivaju 0 uz zasebnu oznaku. Mrežna pogreška, nepotvrđena verzija ili nejasna naplata zaustavljaju daljnje pozive i ostaju bez ocjene do provjere. Ukupni rezultat objavljujemo tek nakon 30 ocjena. Nakon pet primjera u području jedan odgovor može promijeniti rezultat za 2 od 10 bodova. Male razlike provjeravamo čitanjem konkretnih odgovora.

**Kako čitati rezultate za FLUNG.** [Program za pristup demonstracijskom API-ju](test/flung.py) koristi najviše 64 koraka po bloku, rani prekid nakon četiri stabilna koraka, temperaturu 0,3, `top_p` 0,9 i sjeme 1973. Mjerimo vrijeme do cijelog odgovora, uključujući čekanje na GPU i prijenos prikaza generiranja. Kvaliteta se ocjenjuje po istim uvjetima. Trajanje i besplatna kvota prikazuju se zasebno pri tumačenju brzine i cijene komercijalnih API-ja.

## Procjena potrošnje prije testiranja

| Potrošnja po pozivu s naplatom | Opper | Public AI | Ukupno s FLUNG-om |
|---|---:|---:|---:|
| 300 ulaznih i 400 naplativih izlaznih tokena | 1,1872 USD | 0,0541 USD | **1,24 USD** |
| 500 ulaznih i 1.024 naplativa izlazna tokena | 2,8931 USD | 0,1279 USD | **3,02 USD** |

Obje su procjene prije naknada i poreza, uz redovne cijene, bez popusta, alata i ponovljenih poziva. Osnovna procjena za deset europskih modela s naplatom po tokenu iznosi 0,1374 USD. Za Astru i Claude iznosi po 0,552 USD. Za FLUNG koristimo samo besplatnu anonimnu kvotu, pa dodatnih 30 poziva dodaje 0 USD. Izlaz uključuje naplative tokene za zaključivanje. Stvarni obračun ovisi o pružatelju, duljini odgovora i postavkama. Iznos u tablici je procjena, a konačna potvrda su izvodi pružatelja.

Prema [Opperovu cjeniku](https://opper.ai/pricing), naknada za kupnju kredita na planu Gateway iznosi 3 %. Kupnja 5 USD kredita stoji 5,15 USD prije eventualnog PDV-a. To je primjer male doplate s rezervom. Ako je dostupna kupnja od 3 USD, i ona pokriva procijenjenu potrošnju Oppera u oba retka. Skripta prati procjenu potrošnje po cjeniku i staje prije poziva koji bi s predviđenom rezervom prešao 4 USD za tokene na oba računa zajedno. To nije čvrsta zaštita od naplate kod pružatelja. Automatsku nadoplatu ostavi isključenu.

## Running the benchmark

The commands below assume the current directory is `evidence/`. The saved results are complete. To reproduce the scores offline, run `python3 -B verify.py`. Use a separate working copy for new paid experiments.

### Set up your keys

1. For a separate live run, create a local `.env` file in the same folder as `verify.py` using the blank template below. All checks on the archived results work offline without API keys.
2. Enter each key after its `=` sign and save as plain text. Keep the file private. Git ignores `.env`.
3. From the project directory, run `python3 test/api_test.py check-keys`. This offline command checks for both settings without showing the values. The pilot verifies access with the providers.

```dotenv
OPPER_API_KEY=
PUBLICAI_API_KEY=
```

[Opper](https://platform.opper.ai/settings/api-keys) handles the OpenAI and Anthropic requests as well as seven European models. [Public AI](https://platform.publicai.co/settings/api-keys) handles both Apertus models and Bielik. FLUNG uses a free anonymous API.

The launcher and Python runner read the same project file, even when started from another folder. A nonempty exported environment variable takes precedence over its matching entry in `.env`. If a key is missing, an interactive run asks for it privately. Keys entered at the prompts stay in memory for that run.

### Run on macOS

Double-click [Run-Pilot.command](Run-Pilot.command) in Finder. The launcher checks the public prices and shows the estimated cost before asking for confirmation.

- Type **YES** to run the 12 pilot requests. Press Enter without typing anything to stop.
- After the pilot, check the results and balances. Type **CONTINUE** to send the remaining 348 requests or press Enter to finish for now. Reopening the launcher skips completed requests.
- FLUNG runs separately with the command below.

### Command line

The [runner](test/api_test.py) uses the Python 3 standard library. All inference runs on remote APIs. Review the [model list and prices](test/models.json) before starting a new study. Keep the chosen versions fixed during the run.

| Command from the project directory | Effect |
|---|---|
| `python3 test/api_test.py` | Display the offline plan and estimated costs. |
| `python3 test/api_test.py status` | Read saved results, completed pilot calls, remaining requests and estimated spend offline. |
| `python3 test/api_test.py check-keys` | Check the local settings without sending requests. |
| `python3 test/api_test.py catalog` | Check the public model catalogs, prices and FLUNG API schema. |
| `python3 test/api_test.py guided --send` | Run the same interactive flow as the Mac launcher. |
| `python3 test/api_test.py pilot --send` | Send up to 12 metered requests immediately. |
| `python3 test/api_test.py resume --send` | Send the remaining metered requests after a successful pilot. |
| `python3 test/api_test.py flung --send` | Use the free FLUNG quota for unsent tasks only. The command skips saved results and stops if the demo rejects a request. |
| `python3 test/api_test.py export` | Rebuild both TSV files from saved responses without sending requests. |
| `python3 test/report.py Comparison.html` | Build a new offline comparison from saved results and confirmed grades. This command uses no API credits. |

The pilot and resume commands use credit. If the public catalog omits a price, the runner checks the catalog again and stops if the price is still missing, exceeds the estimate or the model ID changed. The runner skips saved requests. If a call is interrupted, review its status and billing before resuming.

The original plan uses the same assumptions across models. The guided estimate now accounts for Bielik's 1,156 input tokens on P1 and leaves an extra 500 tokens for prompt variation in the higher usage estimate. The $4 estimated spending limit still applies. The runner preserves reviewed scores from `test/results/reviewed.json` only when the response hash, model and task match.

### Import into the existing workbook

The runner stores new JSON records and both TSV files in `test/results/`. The saved FLUNG P1 response remains in [test/flung_p1.json](test/flung_p1.json). Both TSV files have 390 rows without headers. Keep the original row order and save manual grades before importing again.

1. Paste `scores.tsv` as values into **Ocjene!B8:E397**. Adjust row heights for long answers. Column D contains suggested scores for exact matches and incomplete responses. Grade blank entries with the rubric on **Zadaci**. The ↵ symbol marks a line break.
2. Paste `measurements.tsv` as values into **Mjerenja!B8:H397**. The export uses the [workbook’s status labels](test/workbook_statuses.json) so the existing Croatian formulas still recognize empty responses.
3. Review totals, category scores, differences from the references, median response time and estimated costs on **Pregled**. Changing the assumptions on **Trošak** affects only the spreadsheet estimates.

### Review the saved run

The [interactive report](reports/Comparison.html) works offline. Filtering by language or task group changes the ranking table. Select a cell in the six-group table to open an example, then use the question buttons to review each score alongside the two reference answers. For equal scores the table puts models with more completed answers first, followed by lower cost and shorter median time.

Local response records, grade checksums and exports are in `test/results/`. The report and workbook contain the study prompts and answers. They can be opened without any keys. Keep the local `.env` file private.

## Round 2 scripts and scoring

The [Round 2 runner](test/round2.py) reads only the Opper credential for inference. It reuses the four model routes from Round 1, with low reasoning effort, no conversation history, no tools and a 1,024-token output limit. Each of the [30 new prompts](test/round2_tasks.json) has two content checks worth one point each. Format compliance earns a separate binary flag. The ranking uses the sum of content points divided by 60. An incomplete generation scores zero in both dimensions.

The [review tool](test/round2_report.py) checks exact matches for 16 JSON tasks. A correct answer in a single Markdown block receives both content points but fails the JSON format check. An AI reviewer assessed remaining completed answers by shuffled response ID using the prewritten checks. Each check is scored as a unit, so a missing qualification can lose a point even if the calculation is correct. Word counts include headings and count whitespace-separated items containing a letter or digit. Code is read without executing model-generated programs.

| Command from the project directory | Effect |
|---|---|
| `python3 test/round2.py` | Show saved calls, estimated spend and remaining reserve offline. |
| `python3 test/round2.py --catalog` | Verify only the four public Opper model prices and route identifiers. |
| `python3 test/round2.py --send` | Use Opper credits for unsent Round 2 prompts. A completed run sends nothing. |
| `python3 test/round2_report.py --inspect` | Display ungraded answers and their IDs without provider names. |
| `python3 test/round2_report.py --html Round-2.html` | Regenerate the interactive comparison and the scored TSV offline after all grades exist. |
| `python3 -m unittest discover -s test` | Run offline checks for all rounds. |

Each Round 2 response is saved in `test/results/round2/` before moving to the next question. The runner reserves 2,048 input tokens and 1,024 output tokens for the next call against the $4 Round 2 budget. It checks reported usage, stops on a credit error or unknown billing status and blocks automatic retries. Only the provider can enforce the final charge. Saved grades include a SHA-256 digest of the answer and the test version. The three characters in a review represent content check 1, content check 2 and format, in that order. The TSV also includes automatic grades.

## Round 3 scripts and scoring

The [Round 3 runner](test/round3.py) selects M01 (Mistral Large 4) and M06 (Kolibri-1, served as Bienenelfe 1) from the saved Round 2 schedule. It changes only the output allowance in each API request, from 1,024 to 8,192 tokens. It keeps the original prompts, low reasoning effort, model routes and task order. It uses `OPPER_API_KEY` from the environment or the project `.env` file. The $4 guard applies to new Round 3 calls only. The runner checks rates before a paid run and reserves 2,048 input tokens plus the full output allowance before sending each request. It stops on insufficient credit, unknown billing or a route mismatch. A pending or unresolved request blocks automatic resubmission.

| Command from the project directory | Effect |
|---|---|
| `python3 test/round3.py` | Inspect progress, estimated charges and the reserve for outstanding requests offline. |
| `python3 test/round3.py --catalog` | Check the two public Opper model listings without generating answers. |
| `python3 test/round3.py --send` | Send missing Round 3 requests only. A completed run sends nothing. |
| `python3 test/round3_report.py --inspect` | Show saved answers awaiting review with model labels hidden. |
| `python3 test/round3_report.py --html Round-3.html` | Build the interactive comparison and [paired TSV](test/results/round3/paired.tsv) offline from complete, scored results. |

The [comparison script](test/round3_report.py) reuses the Round 2 checks and links each new answer to the saved answer for the same task and model. It validates each new request and checks the hash of each individually reviewed response. The matched latency comparison includes only questions completed in both rounds for that model. The cutoff subset contains every question that ran out of tokens in Round 2. The HTML includes the two saved reference scores for context. Calls to Astra and Claude were confined to the earlier rounds.

## Round 4 scripts and scoring

The [Round 4 runner](test/round4.py) sends the same 30 prompts only to GPT-6.3 Astra and Claude Fable 5.2 through Opper. It reads `OPPER_API_KEY` from the environment or the project `.env`. The runner verifies the saved European runs, checks public prices and reserves the cost of 2,048 input and 8,192 output tokens before each paid request. It stops before the next request could exceed $4 or if Opper reports insufficient credit. It never retries an unresolved request automatically.

| Command from the project directory | Effect |
|---|---|
| `python3 test/round4.py` | Show saved progress and spend offline. |
| `python3 test/round4.py --catalog` | Check the two public route listings and prices. |
| `python3 test/round4.py --send` | Send outstanding Round 4 requests only. A completed run sends nothing. |
| `python3 test/round4_report.py --inspect` | List ungraded answers with model labels hidden. |
| `python3 test/round4_report.py --html Round-4.html` | Regenerate the 120-answer HTML comparison and TSV offline. |

The [four-model report](test/round4_report.py) verifies task coverage and the 8,192-token output limit. It includes only C identifiers from Round 3 and D identifiers from Round 4. All four use the original two content checks and independent format check. The budget covers D identifiers only. The Excel workbook is a separate snapshot of this dataset.

## Round 5 scripts and scoring

The [Round 5 runner](test/round5.py) uses [30 new questions](test/round5_tasks.json) across six areas. It sends each question once to each of the four models, in a deterministic rotating order. Each request uses low reasoning effort and an 8,192-token output allowance. The runner checks the Opper price list before a paid run and reserves 3,072 input tokens and the full output allowance before each request. It stops on insufficient credit, uncertain billing or a possible breach of the $4 round limit. It reads `OPPER_API_KEY` from the environment or the project `.env`.

| Command from the project directory | Effect |
|---|---|
| `python3 test/round5.py` | Show progress, estimated spend and cutoffs offline. |
| `python3 test/round5.py --catalog` | Check the four routes and prices without generating answers. |
| `python3 test/round5.py --send` | Send missing requests only. Unresolved requests block resubmission. A complete run makes no requests. |
| `python3 test/round5_report.py --inspect` | Inspect replies awaiting review by ID, with model names hidden. |
| `python3 test/round5_report.py --html Round-5.html` | Rebuild the interactive report and [score table](test/results/round5/scores.tsv) offline. |
| `python3 -B verify.py --local` | Verify local records, review links, scores, costs and tables for the five rounds. |

Round 5 records E001–E120 include request and answer digests. The [scoring script](test/round5_report.py) checks exact JSON values and records Markdown fences as format failures. Each answer receives one point per content check. Full credit for the task including format requires both content checks and the format rule. A cutoff earns zero. The review counts nonempty lines and whitespace-separated words that contain a letter, digit or underscore. Code was reviewed by inspection. The recorded [review decisions](test/results/round5/reviews.json) include response digests and explanations for deductions.

To review the complete release, extract the evidence ZIP into a separate folder and open `index.html` there. From that folder run `python3 -B verify.py` to check the manifest, the data and the five Excel and HTML reports offline. The archive README explains the scoring rules and what these checks can establish. Share the ZIP and its separate SHA-256 digest. Keep the project `.env` private.
