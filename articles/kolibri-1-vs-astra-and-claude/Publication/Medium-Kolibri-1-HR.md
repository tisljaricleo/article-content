# Kolibri-1, Astra i Claude na istim zadacima — što smo dobili za 33 centa više?

*Kako se europski jezični modeli snalaze u svakodnevnom radu na hrvatskom? Da bismo to provjerili, u pet krugova poslali smo 720 upita putem API-ja uz procijenjeni trošak od 2,97 USD.*

Kolibri-1 točno je izračunao da najjeftinije putovanje stoji 8 eura i da putnik na odredište stiže u 09:10. Da je putnik krenuo predloženom rutom, za presjedanje bi mu nedostajala jedna minuta.

Modelu smo dali vozni red na hrvatskom i tražili najjeftiniju vezu uz uvjet da za svako presjedanje ostane barem šest minuta. Ovo je cijeli odgovor iz drugog kruga, u arhivi pod oznakom `B074`. U polju `put` su oznake odabranih polazaka, a u polju `dolazak` vrijeme dolaska na odredište.

```json
{"put":["A","C","F"],"eur":8,"dolazak":"09:10"}
```

Prema voznom redu, linija C stiže u 08:42, a F kreće u 08:47. Za presjedanje ostaje samo pet minuta. Kad smo uračunali sve popuste, pokazalo se i da putovanje tom rutom stoji 9 eura. Kolibri je točnu cijenu i vrijeme dolaska pripisao pogrešnoj ruti.

Kad smo ponovili upit i dopustili modelu da potroši više tokena, dobili smo drugi odgovor (`C038`).

```json
{"put":["B","F"],"eur":8,"dolazak":"09:10"}
```

Ovaj put putnik ima 17 minuta za presjedanje. Na odgovor smo čekali 31 sekundu. GPT-6.3 Astra pronašla je istu vezu za 1,89 sekundi (`D038`).

U tom se primjeru vidi sve što me zanimalo kad smo krenuli u istraživanje. Koliko možemo uštedjeti odabirom europskog modela? Koliko ćemo čekati na odgovor? I koje bi nam pogreške mogle promaknuti čak i kad provjeravamo rezultate?

## Prema čemu bih odabrao model

Krenuli smo s deset europskih modela i dva referentna. Četiri smo odabrali za zahtjevnije testove. Od trećeg do petog kruga svaki je dobio istih 60 zadataka, 48 na hrvatskom i 12 na engleskom. Svaki je put mogao potrošiti do 8.192 izlazna tokena.

**Svih 60 odgovora modela Kolibri-1 stajalo nas je oko sedam američkih centi.** Na 49 od tih 60 zadataka sva tri modela, Kolibri-1, GPT-6.3 Astra i Claude Fable 5.2, osvojila su oba boda za sadržaj.

![Bodovi za sadržaj od mogućih 120 i procijenjeni trošak za 60 poziva. Kolibri-1 osvojio je 108 bodova za 0,071 USD, Astra 116 za 0,398 USD, Claude 118 za 1,295 USD, a Mistral Large 4 osvojio je 98 za 0,318 USD.](Kolibri-HR.png)

Kolibri je bio **82,1 % jeftiniji od Astre**. Na 60 upita razlika je iznosila **0,327 USD**. Na ljestvici od 120 bodova zaostao je deset bodova za Claudeom uz **94,5 % niži trošak**. Postotke smo izračunali prije zaokruživanja iznosa u dolarima.

Kad biram model za aplikaciju, zanimaju me još dvije stvari. Koliko često mogu odmah upotrijebiti prvi odgovor? Koliko dugo korisnik čeka? Računali smo da je odgovor zadovoljio sve uvjete ako je ispunio oba kriterija za sadržaj i stigao u traženom obliku.

| Model | Sadržaj / 120 | Svi uvjeti / 60 | Medijan čekanja | Procjena za 60 poziva |
|---|---:|---:|---:|---:|
| Kolibri-1 | 108 | 49 | 13,08 s | 0,0711 USD |
| GPT-6.3 Astra | 116 | 55 | 2,82 s | 0,3984 USD |
| Claude Fable 5.2 | 118 | 34 | 4,12 s | 1,2954 USD |
| Mistral Large 4 | 98 | 40 | 14,68 s | 0,3182 USD |

Na osam zadataka Astra je zadovoljila sve uvjete, a Kolibri je barem jedan propustio. Na dva je bilo obrnuto. Kad se sve zbroji, Astra je imala šest potpuno uspješnih odgovora više, a medijan čekanja bio je kraći za nešto više od deset sekundi.

Claude je osvojio najviše bodova za sadržaj. Kako je onda moguće da je samo 34 puta zadovoljio sve uvjete?

## Claude je svaki put točno izračunao vrijednosti. Zašto smo mogli odmah upotrijebiti samo 12 odgovora?

U 32 od 60 zadataka tražili smo da model vrati samo JSON, format koji program može izravno pročitati. Tu smo uputu napisali u samom upitu. Putem API-ja nismo nametnuli strukturu odgovora. Svaki smo odgovor ocijenili onakav kakav je stigao, bez ponavljanja upita i naknadne obrade.

| Model | Točne vrijednosti / 32 | Točno i odmah upotrebljivo / 32 |
|---|---:|---:|
| GPT-6.3 Astra | 31 | 31 |
| Kolibri-1 | 28 | 27 |
| Mistral Large 4 | 27 | 23 |
| Claude Fable 5.2 | 32 | 12 |

U jednom je zadatku trebalo izračunati koliko su dugo dvije usluge istodobno bile nedostupne. Sva četiri modela dobila su isti rezultat. Bilo je osam takvih prekida u ukupnom trajanju od 47 minuta.

Claude je najprije objasnio kako je spojio vremenske intervale i zbrojio njihova preklapanja. Zatim je vratio točan JSON. Čovjeku koji provjerava račun takvo objašnjenje može biti korisno. Program koji očekuje JSON već na početku odgovora nailazi na riječ „Service” i tu staje.

U arhivi možete usporediti Claudeov odgovor `E115` i odgovor modela Kolibri-1 `E116`. Oba su dobila po dva boda za sadržaj. Samo je drugi zadovoljio i uvjet o obliku odgovora.

Koliko bi pomogla jednostavna dorada? Nakon ocjenjivanja izdvojili smo odgovore u kojima je cijeli sadržaj bio u jednom bloku koda u Markdownu. Uklonili smo oznake za početak i kraj bloka. Već je to bilo dovoljno da možemo upotrijebiti još četiri Claudeova odgovora, ukupno 16 od 32. Izvorne ocjene ostavili smo nepromijenjene.

Primjer s voznim redom pokazuje i drugu stranu problema. Program će bez poteškoća pročitati JSON s rutom koja ostavlja pet minuta za presjedanje. Da bi otkrio pogrešku, mora usporediti predloženu rutu s voznim redom.

## Kako se Kolibri snašao na hrvatskom

Na 48 zadataka na hrvatskom Kolibri je za sadržaj osvojio **91/96** bodova, Astra **94/96**, Claude **95/96**, a Mistral **81/96**.

Modeli su, među ostalim, trebali ispraviti zavaravajući naslov o posjetiteljima muzeja, utvrditi koje pravilo nabave ima prednost kad se iznimke preklapaju i provjeriti koje brojke potkrepljuje potpisano izvješće. Na engleskom smo zadali dvanaest drugih zadataka. Zbog toga ne možemo razlučiti koliko je na razliku u bodovima utjecao jezik, a koliko težina zadataka.

Za odabir modela više mi je pomogla podjela rezultata prema vrsti posla.

| Bodovi za sadržaj po području | Kolibri-1 | Astra | Claude | Mistral |
|---|---:|---:|---:|---:|
| Pisanje i prevođenje | 19 | 19 | 20 | 16 |
| Rad s dokumentima | 19 | 20 | 20 | 19 |
| Istraživanje i provjera izvora | 18 | 18 | 18 | 13 |
| Logika i računanje | 15 | 19 | 20 | 16 |
| Obrada podataka | 20 | 20 | 20 | 20 |
| Kratki programski zadaci i SQL | 17 | 20 | 20 | 14 |

Svaki redak obuhvaća deset zadataka na kojima se moglo osvojiti ukupno 20 bodova. **Astra je ukupno osvojila osam bodova više od Kolibrija. Sedam od tih osam bodova stekla je na zadacima iz logike i programiranja.** Na ista dva područja otpada i osam od deset bodova razlike između Claudea i Kolibrija.

U jednom je zadatku trebalo sastaviti najbolji raspored događanja. Kolibri je izračunao da je najveći mogući rezultat 39 bodova i pronašao dva rasporeda koja ga daju. Postojao je i treći s istim brojem bodova, a završavao je ranije. Upravo je raniji završetak odlučivao o pobjedniku. Kolibri je zato, unatoč točnom broju bodova, preporučio pogrešan raspored. Usporedite odgovore `E109`, `E110` i `E111`.

## Kako smo od 12 modela došli do četiri

Istraživanje smo proveli 13. i 14. prosinca 2026. U europsku skupinu uvrstili smo modele koje su razvili timovi iz Europe, uključujući Švicarsku, i kojima smo mogli pristupiti putem API-ja. Prema tom kriteriju znamo odakle je razvojni tim. Gdje se obrađuju podaci korisnika zasebno je pitanje.

Za početnu usporedbu koristili smo Opper i Public AI. Upite svim četirima finalistima slali smo preko Oppera. U katalogu koji smo spremili uz oznaku `munito/bienenelfe-1` stoji identifikator modela `aleph-alpha/kolibri-1`. Taj model u članku zovemo Kolibri-1. Bienenelfe 1.1 testirali smo zasebno.

Pripremili smo tri skupa po 30 zadataka, ukupno 90 različitih pitanja. U svakom smo skupu pokrili šest područja, a za svako smo pripremili četiri zadatka na hrvatskom i jedan na engleskom. Mijenjali smo redoslijed kojim smo slali upite modelima. Svaki je upit bio samostalan, bez povijesti razgovora, pretraživanja interneta i dodatnih alata. Za sva četiri finalista odabrali smo nisku razinu zaključivanja (`low`). Različiti pružatelji usluge tu postavku mogu različito tumačiti.

### Prvi krug · Koje europske modele vrijedi detaljnije ispitati?

Za probu smo svakom modelu dali isti zadatak. U travnju je otkazano 6 od 120 planiranih polazaka, a u svibnju 12 od 150. Koliko se promijenio udio otkazanih polazaka? Tražili smo da model u JSON-u vrati oba udjela, 5 % i 8 %, te porast od tri postotna boda.

Taj smo probni upit ubrojili u 30 kratkih zadataka koje je dobio svaki od 12 modela. U prvom krugu ocjena od nula do dva boda obuhvaćala je i sadržaj i pridržavanje uputa.

| Model | Ukupno bodova / 60 | Prekidi zbog granice tokena / 30 |
|---|---:|---:|
| GPT-6.3 Astra | 60 | 0 |
| Claude Fable 5.2 | 57 | 0 |
| Bienenelfe 1 (Kolibri-1) | 54 | 0 |
| Mistral Large 4 | 49 | 1 |
| Bienenelfe 1.1 | 36 | 1 |
| Apertus 1.5 70B | 33 | 0 |
| Mistral Small 4 | 31 | 0 |
| Ministral 3 14B | 27 | 0 |
| Ministral 3 8B | 26 | 0 |
| Bielik 11B v3.2 Instruct | 25 | 0 |
| Apertus 8B Instruct | 12 | 0 |
| ALIA 40B Instruct 2601 | 10 | 17 |

Kolibri je bio najbolji među europskim modelima. U svih devet zadataka u kojima smo tražili JSON vratio je točan odgovor koji smo mogli odmah upotrijebiti. Za nastavak testiranja odabrali smo Kolibri i Mistral Large 4 te ih usporedili s Astrom i Claudeom.

Sačuvali smo i četiri odgovora iz besplatne demonstracijske verzije modela FLUNG 8B. Tada smo iscrpili dostupnu kvotu pa taj model zbog nepotpunih rezultata nismo uvrstili u poredak.

### Drugi krug · Teži zadaci otkrili su problem u načinu testiranja

Zadržali smo granicu od 1.024 izlazna tokena i pripremili 30 težih zadataka. Od ovog smo kruga za sadržaj dodjeljivali po jedan bod za svaki od dva unaprijed zadana kriterija. Oblik odgovora ocjenjivali smo zasebno. Za potpuni uspjeh trebalo je zadovoljiti sva tri uvjeta. Zbog promjene načina ocjenjivanja bodove iz prvog kruga nismo pribrajali kasnijim ocjenama sadržaja.

Astra i Claude osvojili su po 58 od 60 bodova, Kolibri 50, a Mistral 26. Mistral je čak 16 puta potrošio sve raspoložive tokene prije nego što je dovršio odgovor.

Kad smo izdvojili 14 zadataka koje su dovršila sva četiri modela, Mistral i Astra imali su jednak rezultat, po 26 od 28 bodova. Moguće je da su u toj skupini prevladavali lakši zadaci. Ipak, rezultat nas je potaknuo da provjerimo što bi se dogodilo kad bismo povećali broj dopuštenih tokena.

### Treći i četvrti krug · Isti zadaci uz više raspoloživih tokena

U trećem smo krugu Kolibriju i Mistralu ponovno zadali svih 30 zadataka. Granicu smo podigli na 8.192 izlazna tokena. U četvrtom smo krugu isto učinili s Astrom i Claudeom. Za zajednički prikaz svih četiriju modela preuzeli smo odgovore europskih modela iz trećeg kruga. Svaki smo poziv brojali samo jednom.

| Model | Sadržaj uz 1.024 tokena | Sadržaj uz 8.192 tokena | Prekidi prije → poslije |
|---|---:|---:|---:|
| Kolibri-1 | 50/60 | 56/60 | 1 → 0 |
| Mistral Large 4 | 26/60 | 51/60 | 16 → 0 |
| GPT-6.3 Astra | 58/60 | 57/60 | 0 → 0 |
| Claude Fable 5.2 | 58/60 | 58/60 | 0 → 0 |

Mistral je na zadacima koje prvi put nije dovršio dobio 26 bodova više, a na ostalima bod manje. Kolibri je svih šest dodatnih bodova zaradio na zadacima koje je i prvi put dovršio. Među njima je bio i vozni red s početka članka.

Za svaku smo postavku imali po jedan pokušaj. Ne možemo znati koliko je pomoglo to što smo dopustili više tokena jer isti model i uz nepromijenjene postavke može na isti upit odgovoriti drukčije.

### Peti krug · Kako će proći na novim zadacima?

Sva četiri modela dobila su 30 novih zadataka uz istu granicu od 8.192 izlazna tokena. Trebalo je, među ostalim, razriješiti proturječne izmjene dokumenata, izračunati koliko su se preklapali prekidi u radu dviju usluga, sastaviti raspored uz niz ograničenja i napisati funkciju koja štedi memoriju.

| Model | Sadržaj / 60 | Svi uvjeti / 30 | Procijenjeni trošak |
|---|---:|---:|---:|
| Claude Fable 5.2 | 60 | 18 | 0,8863 USD |
| GPT-6.3 Astra | 59 | 29 | 0,2456 USD |
| Kolibri-1 | 52 | 24 | 0,0493 USD |
| Mistral Large 4 | 47 | 21 | 0,2106 USD |

Mistral je dosegnuo granicu tokena na dva zadatka s rasporedima i na posljednjem zadatku u JavaScriptu. Ostala tri modela dovršila su sve odgovore.

Medijan čekanja na Kolibrijev odgovor porastao je sa 6,59 sekundi na prethodnom skupu zadataka na 21,01 sekundu u ovom krugu. Prije nego što bih korisnicima obećao koliko će brzo dobiti odgovor, izmjerio bih to na zadacima koje će stvarno zadavati.

## Što smo dobili za 2,97 USD?

Opper i Public AI prijavili su koliko je tokena potrošeno na svaki upit. Broj ulaznih i izlaznih tokena pomnožili smo s pripadajućim cijenama koje smo zabilježili u vrijeme testiranja. Prije svakog slanja skripta je provjerila bi li sljedeći poziv uz najveću predviđenu potrošnju mogao premašiti proračun.

U procjenu smo uključili i prekinute odgovore te tokene za zaključivanje kad ih je pružatelj usluge obračunavao. Izostavili smo naknade, popuste, poreze i trošak rada potrebnog za provjeru i ispravljanje odgovora.

| Krug | Novi pozivi s obračunom potrošnje | Procijenjeni trošak |
|---|---:|---:|
| 1 | 360 | 0,2515 USD |
| 2 | 120 | 0,6347 USD |
| 3 | 60 | 0,1295 USD |
| 4 | 60 | 0,5618 USD |
| 5 | 120 | 1,3919 USD |
| **Ukupno** | **720** | **2,9695 USD** |

Da smo gledali samo cijenu milijuna tokena, pogrešno bismo procijenili koliko ćemo uštedjeti. Na istih 60 zadataka Kolibri je potrošio 122.027 izlaznih tokena, a Astra 7.098. Milijun izlaznih tokena za Kolibri je stajao 0,56 USD, a za Astru 40 USD. Kolibri je tako ostao jeftiniji iako je potrošio oko 17 puta više izlaznih tokena.

## Koji bih model odabrao za svoj posao?

Za noćnu obradu u kojoj treba uskladiti zapise iz više izvora prvo bih isprobao **Kolibri-1** i automatski usporedio rezultate s izvornim podacima. Sva četiri modela osvojila su 20 od 20 bodova za obradu podataka. Kolibri je svih deset odgovora vratio i u traženom obliku.

Za aplikaciju u kojoj korisnik čeka odgovor odabrao bih **Astru**. Na 60 upita Astra je stajala 33 centa više od Kolibrija. Za tu smo razliku dobili šest dodatnih odgovora koji su iz prve zadovoljili sve uvjete. Medijan čekanja bio je desetak sekundi kraći.

Za izvješće koje će netko detaljno čitati i provjeravati isprobao bih **Claude**. Osvojio je najviše bodova za sadržaj, a njegova sklonost objašnjavanju izračuna može olakšati provjeru. Prije nego što bih ga uključio u sustav koji automatski obrađuje JSON, ispitao bih kako se ponaša kad mu putem API-ja unaprijed zadamo obveznu strukturu odgovora.

U sljedećem bih pokusu izmjerio koliko stoji *provjeren* odgovor. Najprije bih poslao zadatke Kolibriju, zatim automatski provjerio rezultate i Astri proslijedio samo one zadatke čiji odgovori nisu prošli provjeru. Najviše bi me zanimalo koliko bi pogrešnih odgovora ipak prošlo sve provjere. Prvi bi na redu bio onaj put od osam eura.

## Kako možete provjeriti rezultate

Ovo je bilo malo istraživanje. Za svaki model, zadatak i odabrane postavke imali smo po jedan pokušaj. Skripta je provjeravala točna podudaranja s očekivanim odgovorima. Ostale je odgovore ocijenio AI asistent prema kriterijima koje smo odredili prije testiranja. Imena modela pri ocjenjivanju bila su skrivena, osim tijekom početne probe.

Programski kod pregledali smo bez izvršavanja. Za prekinute odgovore dodijelili smo nula bodova i uračunali njihov trošak. Medijan čekanja računali smo samo za dovršene odgovore. Izmjereno vrijeme uključuje i prijenos podataka mrežom te vrijeme obrade kod posrednika.

U [arhivi svih pet krugova](../European-LLM-evidence-R1-R5.zip) nalaze se zapisi o svih 720 poziva s obračunom potrošnje, četiri dodatna odgovora modela FLUNG, zadaci, kriteriji ocjenjivanja, obrazloženja ocjena, skripte i izvještaji. Pomoću [kontrolnog zbroja SHA-256](../European-LLM-evidence-R1-R5.zip.sha256) možete provjeriti odgovara li vaša kopija izvornoj arhivi.

Nakon raspakiravanja otvorite `index.html` i potražite oznake `B074` i `C038` ako želite usporediti dvije predložene rute. Za provjeru spremljenih podataka i izvještaja u raspakiranoj mapi pokrenite `python3 -B verify.py`.

Ako želite ponoviti izračun za 60 zajedničkih zadataka, otvorite mapu s [pratećom skriptom](compare.py) i pokrenite `python3 -B compare.py --json`. Skripta čita izvornu ZIP arhivu iz nadređene mape. Budući da se oznake zadataka ponavljaju u različitim skupovima, odgovore povezuje prema punom tekstu upita. Obje skripte rade bez interneta i ne šalju nove upite modelima.

Tim se provjerama može utvrditi slažu li se spremljeni podaci s izračunima i izvještajima. Za neovisnu potvrdu poziva i naplate trebali bi nam zapisi pružatelja usluge. Za svaku ocjenu možete pogledati odgovor i kriterije pa sami prosuditi biste li je promijenili.
