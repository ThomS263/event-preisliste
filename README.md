<img src="event_preisliste/static/logo.svg" width="80" alt="">

# Event-Preisliste

[Gemeinsame Projektübersicht](https://thoms263.github.io/) · [Live-Sandbox](https://thoms263.github.io/event-preisliste/)

Eine selbst gehostete, mobilfreundliche Preisliste für Adventmärkte, Feuerwehrfeste, Vereinsfeste und andere Veranstaltungen. Für jedes Event wird eine eigene öffentliche Seite mit QR-Code erzeugt.

**[Live-Sandbox](https://thoms263.github.io/event-preisliste/)** · **[CasaOS-Installation](INSTALLATION.md)** · **[Home Assistant/HACS](docs/HOME_ASSISTANT.md)** · **[Wiki-Vorlage](docs/WIKI-VORLAGE.md)** · **[CasaOS-YAML direkt öffnen](https://raw.githubusercontent.com/ThomS263/event-preisliste/v1.3.0/Apps/EventPreisliste/docker-compose.yml)**

## Ein Blick in die App

![Veranstaltungsübersicht mit Adventmarkt und Feuerwehrfest](docs/screenshots/veranstaltungen.png)

Die Handyansicht zeigt die Angebote für Gäste. Im Admin-Panel können Veranstalter Preise und Kennzeichnungen bearbeiten. Beide Aufnahmen zeigen Beispieldaten.

<a href="docs/screenshots/handy.png"><img src="docs/screenshots/handy.png" width="215" alt="Preisliste des Adventmarkts auf dem Handy"></a>
<a href="docs/screenshots/verwaltung.png"><img src="docs/screenshots/verwaltung.png" width="580" alt="Professionelles Verwaltungs-Dashboard"></a>
<a href="docs/screenshots/verwaltung-handy.png"><img src="docs/screenshots/verwaltung-handy.png" width="220" alt="Verwaltung auf dem Handy"></a>
<a href="docs/screenshots/staende-handy.png"><img src="docs/screenshots/staende-handy.png" width="220" alt="Stand auswählen auf dem Handy"></a>
<a href="docs/screenshots/standverwaltung-handy.png"><img src="docs/screenshots/standverwaltung-handy.png" width="220" alt="Standverwaltung auf dem Handy"></a>

<a href="docs/screenshots/event-bearbeiten.png"><img src="docs/screenshots/event-bearbeiten.png" width="800" alt="Event, Preisliste, Plan und QR-Code bearbeiten"></a>

## Funktionen

- Eingeschränkte Standbetreiberkonten: Betreiber ändern nur Status, Preise und Verfügbarkeit ihres eigenen Standes.
- Artikelbilder mit sicherer Größen- und Formatprüfung sowie automatische WebP-Optimierung.
- Datenschutzfreundliche Besucherstatistik ohne IP-Speicherung und nachvollziehbarer Preisänderungsverlauf.

- mehrere Veranstaltungen getrennt verwalten
- mehrere Stände pro Veranstaltung mit eigener Art, Farbe, Beschreibung und Artikeln
- große Standauswahl für Besucher mit kombinierter Suche und Filterung
- Standbilder, Öffnungszeiten, Kontakt, Live-Status und Verknüpfung mit dem Lageplan
- Favoriten, Stand-QR-Codes und druckfertige Stand-Schilder
- Drag-and-drop-Sortierung sowie deutsche und englische Stand- und Artikeltexte
- Titel, Untertitel, Datum, Ort und Farbe pro Event
- Artikel nach Kategorien mit Beschreibung und Europreis
- Event zunächst als Entwurf vorbereiten und später veröffentlichen
- eigener QR-Code zum Herunterladen und Ausdrucken
- interaktiver Geländeplan mit hochgeladenem Planbild und anklickbaren Punkten für Stände, Essen, Getränke, WC, Eingang, Information und Erste Hilfe
- große, schnelle Handyansicht ohne App und ohne externe Schriftarten
- persistente SQLite-Daten im Docker-Volume
- Adminbereich mit Passwort, Same-Origin-Schutz und Sicherheitsheadern
- zentrales Admin-Panel mit Übersicht, Eventbearbeitung, Öffnungszeiten, Preisbearbeitung, Ausverkauft-Status, Kennzeichnungen und Allergenen
- Artikelsuche, installierbare PWA und Offline-Zwischenspeicher
- zeitgesteuerte Veröffentlichung und Eventvorlagen zum Duplizieren
- zeitgesteuerte einzelne Angebote sowie Vollbildansicht für Lagepläne
- Touch-Sortierung der Stände auf Smartphones
- automatische tägliche Datenbanksicherungen und geprüfte ZIP-Wiederherstellung
- CSV-Import/-Export und ZIP-Sicherung
- Adminpasswortwechsel, Login-Rate-Limit und automatische Sicherheitsprüfungen
- sichere Ersteinrichtung im Browser ohne Terminalbefehl
- Docker-Healthcheck und eingeschränkte Containerrechte

## Schnellstart

```bash
git clone https://github.com/ThomS263/event-preisliste.git
cd event-preisliste
cp .env.example .env
# In .env unbedingt ein eigenes starkes Adminpasswort setzen.
docker compose up -d --build --wait
```

Danach `http://SERVER-IP:8090/admin/login` öffnen, anmelden und das erste Event erstellen. Für korrekte QR-Codes außerhalb des Heimnetzes in `.env` eine erreichbare HTTPS-Adresse als `EVENT_PUBLIC_URL` eintragen.

## Aktualisieren

```bash
cd event-preisliste
git pull --ff-only origin main
docker compose up -d --build --wait
```

Die Daten liegen im lokalen Verzeichnis `data/` und bleiben bei Updates erhalten. Vor Updates diesen Ordner sichern.

## CasaOS

Die fertige CasaOS-Konfiguration verwendet das veröffentlichte Multi-Arch-Image für AMD64 und ARM64. Sie legt eine App-Kachel auf Port 8090 an und speichert alle Daten dauerhaft unter `/DATA/AppData/event-preisliste/data`. Die genaue Schritt-für-Schritt-Anleitung steht in [INSTALLATION.md](INSTALLATION.md).

## Home Assistant und HACS

Die Integration ist im offiziellen HACS-Standardkatalog enthalten. In HACS nach **Event-Preisliste** suchen, installieren und Home Assistant neu starten. Danach unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** „Event-Preisliste“ auswählen.

Die Einrichtung benötigt die erreichbare Serveradresse und den nur lesbaren **Home-Assistant-Statustoken** aus der Event-Verwaltung. Das ist weder das Adminpasswort noch ein GitHub- oder Home-Assistant-Token. Die Integration zeigt Erreichbarkeit, Version, Veranstaltungen, Angebote, Stände, Kartenpunkte und ausverkaufte Angebote an, kann aber keine Daten verändern. Weitere Hinweise stehen in [docs/HOME_ASSISTANT.md](docs/HOME_ASSISTANT.md).

## Entwicklung und Tests

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
```

## Interaktiven Plan einrichten

1. Veranstaltung in der Verwaltung öffnen.
2. Unter **Interaktiver Plan** ein PNG-, JPEG- oder WebP-Bild bis 2 MB hochladen.
3. Auf die gewünschte Position im Plan tippen.
4. Name, Art und Beschreibung eingeben und **Punkt hinzufügen** wählen.
5. Auf der öffentlichen Eventseite können Gäste die nummerierten Punkte antippen.

## Admin-Panel

Unter `/admin/login` werden alle Veranstaltungen zentral verwaltet. Das Dashboard zeigt Events, veröffentlichte Events, Artikel und Planpunkte. In jedem Event gibt es Bereiche für Eventdaten, Preise, Plan und QR-Code. Artikel können nachträglich geändert, als ausverkauft markiert und mit Kennzeichnungen wie `vegan` sowie Allergencodes versehen werden.

Besucher können im **Kassenmodus** Artikel antippen, Mengen ändern und eine Summe berechnen; es findet ausdrücklich keine Zahlung statt und die Berechnung verlässt das Gerät nicht. Stand-QR-Codes öffnen direkt den gewählten Stand. Angebote lassen sich zeitgesteuert ein- und ausblenden. Der PWA-Cache hält bereits besuchte Preislisten, Bilder und Lagepläne auch bei schwacher oder unterbrochener Verbindung verfügbar. Vollständige CSV-Dateien enthalten Übersetzungen, Zeitfenster und Sichtbarkeit. Die Verwaltung erzeugt außerdem A4-Preislisten und einzelne Standschilder mit QR-Code.

## Mögliche nächste Schritte

- optionale Bestell- oder Reservierungsfunktion
- Statistik über häufig aufgerufene Stände ohne personenbezogene Daten
- zusätzliche Sprachen neben Deutsch und Englisch

## Lizenz

GNU Affero General Public License v3.0 (`AGPL-3.0-only`).
