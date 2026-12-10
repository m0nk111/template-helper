# v5.1.0 Release Notes

## Nederlandse uitleg
Deze release notes bevatten eerst de Nederlandse versie en daarna de Engelse versie. Deze release gebruikt Chrome-manifestversie `5.1.0` en toont `5.1.0` als zichtbare versie.

## Nederlandse versie

### Changelog v5.1.0
- **Screenshots blijven staan:** Een geplakt bericht met een screenshot houdt zijn afbeelding nu in het invoerveld, in de preview en in de gekopieerde Teams-output. Voorheen overleefde alleen een PNG-data-URL het filter en verdwenen JPEG-, WebP-, GIF-, BMP- en AVIF-afbeeldingen en `https`-, `http`- en `blob`-bronnen.
- **Alleen kleur wordt gefilterd:** Vet, cursief, onderstreept, doorgehaald, koppen, lijsten, lettertype en -grootte, tabelranden, celpadding, kolombreedtes en uitlijning worden niet meer weggefilterd.
- **Wat weg blijft:** tekst-, achtergrond- en randkleuren (ook in CSS-shorthands), scripts, iframes, formulieren en `on*`-attributen.
- **Links ongewijzigd:** een geplakte veilige `http`- of `https`-link blijft volledige URL-tekst, zoals sinds v5.0.10.
- **Notitie met screenshot:** een screenshot in de Notitie van Ticketcontrole Verzoek blijft staan wanneer CRS een notitie aanlevert. Een afwijkende CRS-notitie opent het bestaande conflictvenster in plaats van de afbeelding stil te wissen.

### Installatie Instructies
1. Download het `.zip` bestand en pak het uit
2. Ga in Chrome naar `chrome://extensions/`
3. Zet rechtsboven de slider op Developer mode (Ontwikkelaarsmodus) aan
4. Klik op Load unpacked (Uitgepakte extensie laden)
5. Selecteer de uitgepakte map

Of download `standalone-template-v[versie].html` en open dit direct in je browser.

### Volledig feature-overzicht
Alle huidige features staan in de root README:
https://github.com/m0nk111/template-helper/blob/v5.1.0/README.md

### Disclaimer
Gebruik deze tool volledig op eigen risico. Voor zover wettelijk toegestaan aanvaardt de maker geen enkele aansprakelijkheid voor schade, gegevensverlies, fouten of andere gevolgen die voortvloeien uit het gebruik of het niet kunnen gebruiken van deze tool. Controleer inhoud altijd zelf voordat je deze verstuurt of verwerkt.

### Probleem ontdekt?
Heb je een probleem ontdekt? Het makkelijkste is om hier op GitHub even een issue aan te maken. Op die manier kunnen we het probleem gestructureerd onderzoeken en oplossen!

---
*Deze tool is gebouwd in samenwerking met Mark B. (m0nk111) en Davey G. (windhoos).*

## English version

### Changelog v5.1.0
- **Screenshots stay put:** A pasted message that contains a screenshot now keeps its image in the input field, in the preview, and in the copied Teams output. Previously only a PNG data URL survived the filter; JPEG, WebP, GIF, BMP, and AVIF images and `https`, `http`, and `blob` sources disappeared.
- **Color is the only thing filtered:** Bold, italic, underline, strikethrough, headings, lists, font family and size, table borders, cell padding, column widths, and alignment are no longer stripped.
- **Still removed:** text, background, and border colors (including in CSS shorthands), scripts, iframes, forms, and `on*` attributes.
- **Links unchanged:** a pasted safe `http` or `https` link still becomes full URL text, as since v5.0.10.
- **Note with a screenshot:** a screenshot in the Ticket Check Request note field survives a CRS note update. A differing CRS note opens the existing conflict dialog instead of silently wiping the image.

### Installation Instructions
1. Download the `.zip` file and extract it
2. Open `chrome://extensions/` in Chrome
3. Enable the **Developer mode** toggle in the top-right corner
4. Click **Load unpacked**
5. Select the extracted folder

Or download `standalone-template-v[version].html` and open it directly in your browser.

### Complete Feature Overview
For the complete feature set, see the root README:
https://github.com/m0nk111/template-helper/blob/v5.1.0/README.md

### Disclaimer
Use this tool entirely at your own risk. To the fullest extent permitted by law, the creator accepts no liability for damage, data loss, errors, or other consequences arising from use or inability to use this tool. Always review content before sending or processing it.

### Found an issue?
If you discovered an issue, the easiest way is to open an issue on GitHub. That helps us investigate and solve it in a structured way.

---
*This tool was built in collaboration with Mark B. (m0nk111) and Davey G. (windhoos).*
