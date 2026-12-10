# Changelog

## [5.2.0] - 2026-12-10

- **Added:** Lang indrukken of rechtsklikken op een `📸`-knop opent een lijst met je open tabbladen; de gekozen tab wordt vastgelegd en in hetzelfde veld gezet. Een korte klik blijft een screenshot van CRS maken.
- **Added:** De gekozen tab wordt voor de opname geactiveerd en daarna herstelt de extensie het tabblad met de sidebar plus de vensterfocus. De sidebar van het gekozen tabblad wordt tijdens de opname verborgen, zodat die niet in beeld komt.
- **Fixed:** Het template stuurde berichten naar een hardgecodeerde `https://crs.gw.dfnld.nl`-origin. De origin komt nu van de gastpagina (via het inhoudsscript, met het document-referrer als terugval), zodat de sidebar ook buiten CRS berichten kan uitwisselen.
- **Changed:** Het privacybeleid beschrijft dat een screenshot ook uit een zelfgekozen tab mag komen, dat daarvoor lokaal tabtitels en URL's worden gelezen om de keuzelijst te vullen, en dat het beeld alleen lokaal in de template/draft belandt.

## [5.1.1] - 2026-12-10

- **Changed:** De extensie wordt niet meer bij de Chrome Web Store ingediend. De inleverchecklist (`CHROME_STORE_SUBMISSION.md`) en de handmatige uploadworkflow (`.github/workflows/deploy.yml`) zijn verwijderd; de git-geschiedenis bewaart beide.
- **Fixed:** `homepage_url` wees naar de verouderde branch `chrome-store/compliance`; die branch is opgeruimd en de homepage verwijst nu naar de repository zelf.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.1.1`.

## [5.1.0] - 2026-12-10

- **Fixed:** Geplakte screenshots verdwijnen niet meer zodra de opmaak wordt gefilterd. Het filter accepteert nu PNG-, JPEG-, WebP-, GIF-, BMP- en AVIF-afbeeldingen als data-URL én `https`- en `http`-bronnen; alleen PNG-data-URL's overleefden voorheen.
- **Changed:** Plakken filtert alleen nog kleur. Vet, cursief, onderstreept, doorgehaald, koppen, lijsten, lettertype en -grootte, tabelranden, celpadding, kolombreedtes en uitlijning blijven behouden in de velden, de preview en de gekopieerde Teams-output.
- **Changed:** Tekst-, achtergrond- en randkleuren worden nog steeds verwijderd, ook uit CSS-shorthands. Scripts, iframes, formulieren en `on*`-attributen blijven geblokkeerd.
- **Changed:** Een geplakte veilige `http`- of `https`-link blijft zoals in v5.0.10 volledige URL-tekst; de filterwijziging raakt het linkgedrag niet.
- **Fixed:** Een screenshot in de Notitie van Ticketcontrole Verzoek blijft nu staan wanneer CRS een notitie aanlevert. Zo'n screenshot markeert de notitie als handmatig gewijzigd, zodat een CRS-update de afbeelding niet meer stil overschrijft; bij een afwijkende CRS-notitie verschijnt het bestaande conflictvenster.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.1.0`.

## [5.0.11] - 2026-08-03

- **Added:** Onderaan de template verschijnt een subtiele, aanklikbare updatebel wanneer GitHub een nieuwere stabiele release heeft dan de gebruikte versie. De bel opent de nieuwste GitHub-release in een nieuw tabblad.
- **Changed:** De updatecontrole leest alleen de publieke releasetag van GitHub, gebruikt geen inloggegevens of referrer en blijft bij netwerkfouten, ongeldige versies en prereleases onzichtbaar.
- **Changed:** Privacybeleid en Chrome Web Store-informatie beschrijven nu de anonieme, alleen-lezen updatecontrole.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.11`.

## [5.0.10] - 2026-08-03

- **Fixed:** Een geplakte veilige `http`- of `https`-link blijft nu als volledige URL-tekst staan, ook wanneer de oorspronkelijke link een ander label had.
- **Changed:** De URL blijft gewone, niet-klikbare tekst. Andere schema's, zoals `javascript:` en `mailto:`, voegen geen bestemmings-URL toe.
- **Added:** De README en release notes bevatten nu een gebruik-op-eigen-risico-disclaimer; voor zover wettelijk toegestaan aanvaardt de maker geen aansprakelijkheid.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.10`.

## [5.0.9] - 2026-08-03

- **Changed:** Geplakte rich text behoudt alleen de structuur en kleurvrije layout van tabellen, zoals kolombreedtes, celpadding, uitlijning en randbreedte/-stijl.
- **Fixed:** Tekst-, achtergrond- en randkleuren uit geplakte inhoud worden verwijderd, ook wanneer ze in CSS-shorthands staan.
- **Changed:** Inline opmaak buiten tabelelementen wordt niet meer gekopieerd. Onveilige HTML, externe afbeeldingen en actieve links blijven verwijderd.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.9`.

## [5.0.8] - 2026-07-21

- **Fixed:** Regelafbrekingen uit het CRS-notitieveld worden nu zichtbaar weergegeven in de Notitie van Ticketcontrole Verzoek. De preview was al correct; het contenteditable invoerveld zelf volgde deze afbrekingen nog niet.
- **Fixed:** Nieuwe regels blijven behouden bij de synchronisatie terug naar CRS, ook wanneer een CRS-notitie en handmatig ingevoerde Enter-regels door elkaar staan. Een gelijke CRS-echo opent geen onterecht conflictvenster.
- **Changed:** Alleen het Ticketcontrole-notitieveld gebruikt deze weergavecorrectie; andere templatevelden blijven ongewijzigd.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.8`.

## [5.0.7] - 2026-07-21

- **Fixed:** De notitie in Ticketcontrole Verzoek synchroniseert nu met het CRS-notitieveld `#IWMEMO_SCRIPT_EIGENINPUT`.
- **Changed:** Synchronisatie werkt op gewone invoer en bundelt snelle wijzigingen gedurende 300 ms. Enter en Ctrl+Enter krijgen geen aparte synchronisatielogica; de bestaande sneltoetsen blijven ongewijzigd.
- **Fixed:** Alleen Ticketcontrole Verzoek mag naar CRS schrijven. Berichtbron, origin, structuur en maximale notitielengte worden gevalideerd, en programmatische CRS-writes echoen niet terug naar de template.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.7`.

## [5.0.6] - 2026-07-20

- **Fixed:** CRS-actiepagina's leveren de klantcode via het inputveld `#IWEDIT_KLANTCODE` in plaats van via een klantcode-span. Template Helper leest nu ook de waarde van dit veld, zodat dezelfde klantdraft zichtbaar blijft in Acties.
- **Fixed:** De bestaande Scripting- en Ticket-aliases blijven actief. Als Acties tijdelijk tegelijk een afwijkende klantcode toont, wordt voor de veiligheid geen klantdraft geopend.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.6`.

## [5.0.5] - 2026-07-20

- **Fixed:** CRS-ticketpagina's leveren de klantcode via `.ut_CUSTOMER_ID`, terwijl scriptingpagina's `.ut_DFI_EL_PARTY_ID` gebruiken. Beide DOM-velden zijn nu aliases voor dezelfde klantcontext, zodat dezelfde klantdraft zichtbaar blijft bij wisselen tussen Scripting en Ticket.
- **Fixed:** De bestaande scriptingselector en klantcodeformaten blijven ondersteund, inclusief klantcodes van vijf cijfers. Als beide aliases tijdelijk verschillende waarden tonen, wordt voor de veiligheid geen klantdraft geopend.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.5`.

## [5.0.4] - 2026-07-20

- **Fixed:** Drafts worden nu binnen dezelfde CRS-browsertab afzonderlijk per bevestigd klantnummer bewaard. Na wisselen tussen klanten komen tekstvelden en screenshots alleen terug bij de bijbehorende klantcontext.
- **Fixed:** Tijdelijke CRS-pagina's zonder klantnummer tonen geen eerdere klantgegevens en kunnen geen klantdraft automatisch of via `Wissen` verwijderen.
- **Changed:** Een v5.0.3-draft wordt alleen naar de nieuwe klantgebonden opslagindeling gemigreerd wanneer het klantnummer exact overeenkomt.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.4`.

## [5.0.3] - 2026-07-17

- **Fixed:** CRS wist bij het openen van een ander formulier zijn volledige `sessionStorage`, waardoor het draft-ID en de paneelstatus van Template Helper verloren gingen. Deze tabstatus staat nu per echte Chrome-tab in extensie-eigen `chrome.storage.session`, buiten het bereik van CRS-scripts.
- **Fixed:** Eerder opgeslagen tekstvelden en screenshots worden na navigatie via de linker CRS-navigatie weer aan hetzelfde draft-ID gekoppeld en voor dezelfde klant hersteld.
- **Changed:** De beperkte Chrome-permission `storage` is toegevoegd voor het extensie-eigen draft-ID en de open/ingeklapte status. Klantgegevens en template-inhoud blijven lokaal in IndexedDB en worden niet in deze tabstatus opgeslagen.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.3`.

## [5.0.2] - 2026-07-17

- **Fixed:** De open of ingeklapte status van het Template Helper-paneel blijft nu per CRS-browsertab behouden na een volledige paginareload of navigatie via de linker CRS-navigatie.
- **Fixed:** Bij dezelfde klant en dezelfde browsertab wordt na zo'n reload hetzelfde draft-ID gebruikt, zodat eerder ingevoerde tekstvelden en screenshots automatisch uit de lokale draft worden hersteld.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.2`.

## [5.0.1] - 2026-07-17

- **Fixed:** Template Helper wordt nu op iedere ondersteunde CRS-pagina automatisch geladen, zonder afhankelijkheid van een CRS-menu-item, `Profiel`-knop of scriptnotitieveld.
- **Changed:** Het paneel start ingeklapt, zodat alleen het bestaande blauwe uitsteekseltje zichtbaar is. Dit uitsteekseltje klapt het reeds geladen paneel uit zonder het iframe opnieuw te maken.
- **Fixed:** Na een dynamische vervanging van de CRS-pagina-inhoud wordt het ingeklapte paneel automatisch opnieuw opgebouwd met dezelfde browsertab-draft.
- **Fixed:** Wanneer CRS binnen hetzelfde document naar een andere klantcontext wisselt, ververst het iframe automatisch de klantprefill zonder dat een startknop nodig is.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.1`.

## [5.0.0] - 2026-07-17

- **Fixed:** `Vraag maken` staat nu als vraagtekenknop in de vaste blauwe CRS-zijbalk, direct boven `Profiel`. Bij een uitgeklapte zijbalk verschijnt ook het label `Vraag maken`.
- **Fixed:** De knop blijft beschikbaar op CRS-schermen zonder scriptnotitie en wordt na dynamische CRS-redraws automatisch hersteld. Bij elke klik leest de extensie de actuele klantcontext opnieuw uit.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `5.0.0`.

## [4.3.3] - 2026-07-17

- **Fixed:** Een draft van dezelfde klant blijft nu bewaard wanneer CRS tijdelijk geen klantcontext kan leveren of de template niet kan laden. De tijdelijke pagina toont geen eerdere klantgegevens en kan de bewaarde draft niet automatisch overschrijven of verwijderen.
- **Fixed:** `Wissen` verwijdert de bewaarde draft nu ook expliciet tijdens zo'n tijdelijke contextloze pagina.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `4.3.3`.

## [4.3.2] - 2026-07-17

- **Fixed:** Brede rich-texttabellen blijven nu binnen het voorbeeldvak. De horizontale scrollbar verschijnt alleen bij de betreffende tabel, zodat de sidebar en preview niet horizontaal uitrekken.
- **Changed:** De Teams/clipboard-output behoudt de oorspronkelijke tabel zonder preview-specifieke wrapper of scrollbarstijl.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `4.3.2`.

## [4.3.1] - 2026-07-17

- **Added:** Veilig geplakte rich text uit CRS en Teams behoudt nu tabellen, celopmaak, lijsten en nadruk in alle rich-text velden. Onveilige HTML, externe afbeeldingen en actieve links worden verwijderd.
- **Added:** Elk rich-text veld heeft nu een screenshotknop, inclusief `Vastloper`, `Gewenste uitkomst`, `Bron`, `Vervolgstap` en alle TCC-velden.
- **Fixed:** Screenshot-separators worden alleen verwijderd wanneer ze door de extensie zijn gemaakt. Dat voorkomt extra witruimte en houdt handmatig ingevoegde regeleinden intact.
- **Fixed:** Opgeslagen screenshots uit oudere drafts ruimen hun oude ongemarkeerde separator weer op bij verwijderen.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `4.3.1`.

## [4.3.0] - 2026-07-17

- **Added:** V&A- en TCC-drafts blijven nu tijdelijk bewaard binnen dezelfde CRS-browsertab, inclusief rich text, wachtrij, checkboxen en screenshots.
- **Added:** Drafts worden alleen hersteld voor dezelfde klantcontext. Een ander klantnummer, of een overgang tussen wel en geen klantnummer, wist de oude draft om gegevens niet bij de verkeerde klant te tonen.
- **Changed:** Herstelde drafts worden veilig gevalideerd en geschoond; oude drafts verlopen automatisch na 24 uur.
- **Changed:** Het label `Waar loop je vast` verduidelijkt nu dat het om het script gaat, inclusief de Engelse vertaling.
- **Changed:** De technische manifestversie en de zichtbare releaseversie zijn beide `4.3.0`.

## [4.2.RC1] - 2026-07-16

- **Added:** Live CRS-to-TCC note synchronization now updates an unchanged template note automatically and asks the user whether to use CRS or retain the template note when local edits conflict.
- **Added:** Compact screenshot buttons now capture the visible CRS window, temporarily hide the template sidebar, and add the image directly to V&A customer question, V&A answer, or TCC screenshots. Each captured screenshot has a top-right remove control that is excluded from preview and Teams clipboard output.
- **Fixed:** CRS screenshot capture now has the Chrome permission required for the CRS-sidebar workflow and displays an actionable error when Chrome denies capture.
- **Changed:** The technical manifest version is `4.2.1`; the displayed and release version is `4.2.RC1`.

## [4.2.0] - 2026-07-16

- **Added:** Introduced Ticket Check Chat (TCC) request and answer templates alongside the existing V&A templates, with a persistent V&A/TCC domain switch and the existing request/answer switch reused within each domain.
- **Added:** TCC request supports CRS-prefilled customer number and note plus required screenshots; TCC answer supports one optional check item, ticket additions, and a localized `Akkoord`/`Approved` toggle that defaults to no.
- **Added:** TCC fields participate in live preview, Teams clipboard output, clear/reset behavior, and the existing language-translation workflow. Empty TCC answer content renders as `-`.

## [4.1.2] - 2026-07-03

- **Fixed:** Plain `Enter` in rich-text fields (`Klantvraag`, `Vastloper`, `Gewenste uitkomst`, `Antwoord`, `Bron`, `Vervolgstap`) no longer creates nested `<div>` blocks that stack extra blank lines when read back as text. `Enter` now inserts a single `<br>` line break, matching `Shift+Enter` behavior exactly, so line breaks stay stable through editing, translation, and clipboard output.
- **Fixed:** Pasting multi-line plain text no longer produces `<div>`-per-line structure; pasted line breaks are now inserted as `<br>` for consistency with typed input.
- **Changed:** Bumped release version to `4.1.2`.

## [4.1.1]

- **Changed:** Bumped release version to `4.1.1`.
- **Added:** Hardened Google Translate integration with proactive payload splitting, request throttling, queued execution, retry/backoff, and temporary cooldown handling for `429` and network failures.
- **Added:** Guardrails for translate-request sizing and per-run request caps to avoid endpoint abuse and prevent UI crashes on large input.
- **Added:** Implemented optional Microsoft/Azure Translator provider path (disabled by default; Google remains active).
- **Added:** Added optional Azure Translator configuration keys via `localStorage` (`provider`, `key`, `region`, `endpoint`).

- **Added:** Introduced a persistent language toggle (`NL/EN`) in the template UI for Dutch and English moderators.
- **Changed:** Localized form labels, placeholders, help text, rules, toasts, and generated clipboard output based on the selected language.
- **Changed:** Standardized persistence so theme mode, template mode, and language mode are all remembered between sessions.
- **Added:** Added a `Translate filled fields` action that uses Google Translate to convert form content to the currently selected template language (`NL/EN`).
- **Changed:** Language switch now handles full form translation and content translation in one action; removed the separate translate button.
- **Added:** Expanded supported interface languages to `NL`, `EN`, `DE`, `AR`, and `HI`, with language cycling on the main language switch.
- **Changed:** Set light mode as the default visual theme while still restoring the user's last saved theme preference (`light`/`dark`) on startup.
- **Changed:** Simplified standard UI text resources to `NL` and `EN` only; selecting any other language now keeps labels/toasts in English while translating only the filled form content to the selected target language.
- **Docs:** Updated release notes to include both Dutch and English versions, plus explicit upgrade instructions to remove older extension installs before installing v4.1.0.
- **Docs:** Clarified in release notes that with `EN` as the only active language, a short press on the language button always translates filled content from any source language to English.
- **Docs:** Rewrote root README as bilingual (Dutch + English) with a complete feature inventory covering both legacy and new functionality.
- **Docs:** Updated release notes to explicitly link to the root README for full feature documentation.
- **Fixed:** Language switching no longer changes template mode; switching language now keeps the current `Vraag`/`Antwoord` mode stable.
- **Docs:** Updated v4.1.1 release notes to explicitly include the template mode stability bugfix in both Dutch and English sections.
- **Docs:** Expanded README feature coverage to reflect historical core features explicitly (including CRS button injection, drag-to-dock sidebar behavior, dock persistence, and pop-out workflow).
- **Docs:** Added additional explicit README feature bullets for template-mode stability during language switching, minimum-one-language enforcement, iframe clipboard permission behavior, and sidebar context refresh on repeated `Vraag maken` clicks.
- **Docs:** Extended README with remaining user-facing behaviors: real-time preview updates, mode-aware validation, plain-text paste normalization, clipboard fallback flow, and language-menu close interactions (`Escape` + outside click).
- **Changed:** Expanded extension host permissions to include optional Azure Translator endpoint access.

## [3.1.4] - 2026-04-30
- **Changed:** Neutralized Chrome Web Store-facing metadata and sidebar branding to avoid implying official company publication while preserving the existing moderator workflow.
- **Docs:** Added guidance for using the Chrome Developer Dashboard public key instead of generating an arbitrary manifest key.

## [3.1.3] - 2026-04-30
- **Changed:** Prepared a Chrome Web Store compliance build by removing the external logo request, unused fallback injection permissions, legacy packaged scripts, and unsafe URL autofill HTML insertion.
- **Docs:** Updated the privacy policy and added Chrome Web Store submission notes for the compliance build.

## [3.1.2] - 2026-04-30
- **Added:** Remembered the last selected template mode so moderators can keep opening new customers directly in the answer template.

## [3.1.1] - 2026-04-30
- **Changed:** Capitalized the form labels and copied template headings, and updated the queue option to `Internet en Vaste Telefonie`.

## [3.1.0] - 2026-04-30
- **Changed:** Shortened the initial question template title to `Vraag Template` and fixed queue option capitalization for `Televisie en Radio` and `Wijzigen of Opzeggen`.

## [3.0.0] - 2026-04-28
- **Major:** Promoted sidebar docking to the default extension behavior. Drag the blue sidebar header to dock the template left, right, top, or bottom.
- **Added:** Top docking support, including matching open/close tab placement and remembered dock position.
- **Changed:** Removed the separate experimental docking ZIP. The normal release ZIP now contains the docking behavior.
- **Build:** Removed the legacy unversioned standalone release artifact and kept the release folder version-only for standalone HTML output.

## [2.1.10] - 2026-04-28
- **Functionaliteit Mijlpaal:** Het kopiëren van screenshots / afbeeldingen is voortaan niet meer gelimiteerd aan de velden `Klantvraag`, `Vastloper`, `Uitkomst` en `Antwoord`. Vanaf nu zijn de invoervelden **Bron** en **Vervolgstap** óók omgezet naar zogenaamde contenteditable 'Rich Text' vakken! 
  - Je kunt nu dus direct een screenshot droppen in de *Bron* en *Vervolgstap* velden.
  - De code houdt op de achtergrond slim rekening met de format formattering hiervan naar het klembord.
  - Placedholders ("Uit welk systeem komt..." / "Wat verwacht je nu...") zijn minimalistisch en onveranderd gehouden op verzoek.

## [2.1.9] - 2026-04-28
- **Hotfix Klembord:** Kopiëren werkte helemaal niet meer omdat Chrome's Clipboard Permissies in de extensie botsten met de iFrame-weergave. 
  - De 'Moderne' manier heeft nu `allow="clipboard-write"` gekregen in het iFrame, zodat de error "Clipboard API block" niet meer voorkomt.
  - En de 'Fallback' methode faalde omdat we in de vorige update per ongeluk het klembord-tekstvakje niet goed meer laadden. Dat is nu ook weer helemaal teruggezet én behoudt de lichte-modus-styling fix. 

## [2.1.8] - 2026-04-24
- Toegevoegd: Duidelijke waarschuwing / tip in de instellingen dat je altijd `Ctrl+V` moet gebruiken bij het plakken in Teams om afbeeldingen en opmaak te behouden.

## [2.1.7] - 2026-04-24
- Bugfix: Prevent copying white background to clipboard in Light Mode by stripping inline styles.

## [2.1.6] - 2026-04-24
- Fixed double blank lines appearing below values when copy-pasting to Teams by removing `div` wrappers.

## [2.1.5] - 2026-04-24
- Fixed formatting: removed redundant blank lines between labels and values in generated example output.
